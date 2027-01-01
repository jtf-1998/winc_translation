#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Winc 文本翻译插件脚本：从标准输入读取选中文本，翻译后输出译文。
仅使用 Python 标准库。

通过环境变量读取配置（由 Winc 插件设置传入）：
  TRANSLATE_ENGINE           翻译引擎：mymemory（默认，免密钥）或 azure（必应翻译 / Azure Translator 官方 API，需密钥）
  POPUP_LIMIT                译文不超过该字符数时弹窗显示（默认 200）；超过则在新文档打开；0 表示总是新文档
  MYMEMORY_EMAIL             MyMemory 可选联系邮箱（提高每日免费额度）
  AZURE_TRANSLATOR_KEY       Azure Translator 订阅密钥（引擎为 azure 时必填）
  AZURE_TRANSLATOR_REGION    资源区域，例如 eastasia；全局资源可留空
  AZURE_TRANSLATOR_ENDPOINT  终结点，默认 https://api.cognitive.microsofttranslator.com
"""
import os
import sys
import json
import time
import html
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request

TARGETS = {"zh-Hans": "中文", "en": "英文"}
MAX_CHUNK = 900            # Azure 单段字符上限
MAX_BATCH_CHARS = 40000    # Azure 单次请求总字符上限（官方上限 50000）
MAX_BATCH_ITEMS = 100      # Azure 单次请求段数上限（官方上限 1000）
MYMEMORY_CHUNK = 480       # MyMemory 单次查询上限 500 字符，留出余量
MYMEMORY_ENDPOINT = "https://api.mymemory.translated.net/get"
DEFAULT_ENDPOINT = "https://api.cognitive.microsofttranslator.com"
DEFAULT_POPUP_LIMIT = 200
ENGINES = ("mymemory", "azure")
CACHE_DIR = os.path.expanduser("~/.cache/winc-text-translate")


def log(msg):
    print(msg, file=sys.stderr)


def split_text(text, limit=MAX_CHUNK):
    """按换行/句末切分，保证每段不超过 limit 字符。"""
    if len(text) <= limit:
        return [text]
    chunks, cur = [], ""
    for line in text.splitlines(keepends=True):
        while len(line) > limit:
            if cur:
                chunks.append(cur)
                cur = ""
            cut = max(line.rfind(p, 0, limit) for p in
                      (". ", "! ", "? ", "。", "！", "？", "；", "; ", ", ", " "))
            cut = cut + 1 if cut > limit // 3 else limit
            chunks.append(line[:cut])
            line = line[cut:]
        if len(cur) + len(line) > limit and cur:
            chunks.append(cur)
            cur = ""
        cur += line
    if cur:
        chunks.append(cur)
    return [c for c in chunks if c]


# ---------------------------------------------------------------------------
# MyMemory（免密钥，默认引擎）
# ---------------------------------------------------------------------------
def detect_source_lang(text):
    """粗略判断源语言代码（MyMemory 的 langpair 需要明确的源语言）。"""
    counts = {"kana": 0, "hangul": 0, "cjk": 0, "cyrillic": 0, "arabic": 0,
              "thai": 0, "devanagari": 0, "greek": 0, "hebrew": 0}
    for ch in text:
        c = ord(ch)
        if 0x3040 <= c <= 0x30FF or 0x31F0 <= c <= 0x31FF:
            counts["kana"] += 1
        elif 0xAC00 <= c <= 0xD7AF or 0x1100 <= c <= 0x11FF or 0x3130 <= c <= 0x318F:
            counts["hangul"] += 1
        elif (0x4E00 <= c <= 0x9FFF or 0x3400 <= c <= 0x4DBF or 0xF900 <= c <= 0xFAFF):
            counts["cjk"] += 1
        elif 0x0400 <= c <= 0x04FF:
            counts["cyrillic"] += 1
        elif 0x0600 <= c <= 0x06FF:
            counts["arabic"] += 1
        elif 0x0E00 <= c <= 0x0E7F:
            counts["thai"] += 1
        elif 0x0900 <= c <= 0x097F:
            counts["devanagari"] += 1
        elif 0x0370 <= c <= 0x03FF:
            counts["greek"] += 1
        elif 0x0590 <= c <= 0x05FF:
            counts["hebrew"] += 1
    if counts["kana"]:
        return "ja"
    if counts["hangul"]:
        return "ko"
    if counts["cjk"]:
        return "zh-CN"
    for key, code in (("cyrillic", "ru"), ("arabic", "ar"), ("thai", "th"),
                      ("devanagari", "hi"), ("greek", "el"), ("hebrew", "he")):
        if counts[key]:
            return code
    return "en"


def mymemory_translate_chunk(chunk, target, email):
    dst = "zh-CN" if target == "zh-Hans" else "en"
    src = detect_source_lang(chunk)
    if src == dst:
        return chunk
    params = {"q": chunk, "langpair": "%s|%s" % (src, dst)}
    if email:
        params["de"] = email
    url = MYMEMORY_ENDPOINT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "User-Agent": "winc-text-translate/0.1.5",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")[:200]
        except Exception:
            pass
        if e.code in (403, 429):
            raise RuntimeError(
                "MyMemory 免费接口暂时不可用（HTTP %s，可能超出每日额度或请求过于频繁）：%s\n"
                "可在插件设置填写联系邮箱提高额度，或在 设置 → 插件 → 文本翻译 切换为必应翻译（Azure Translator）"
                "（需填写自己的 Azure API 密钥）。" % (e.code, body.strip()))
        raise RuntimeError("MyMemory 返回错误（HTTP %s）：%s" % (e.code, body.strip()))
    try:
        data = json.loads(raw)
    except Exception:
        raise RuntimeError("MyMemory 返回了无法解析的内容")
    status = str(data.get("responseStatus", ""))
    translated = ""
    rd = data.get("responseData") or {}
    if isinstance(rd, dict):
        translated = rd.get("translatedText") or ""
    upper = translated.upper()
    if (status != "200" or not translated or "MYMEMORY WARNING" in upper
            or "QUOTA" in upper and "EXCEEDED" in upper):
        msg = translated or raw[:200]
        raise RuntimeError("MyMemory 翻译失败（%s）：%s" % (status or "?", msg))
    return html.unescape(translated)


def mymemory_translate(text, target, email):
    chunks = split_text(text, MYMEMORY_CHUNK)
    out = []
    for i, chunk in enumerate(chunks):
        out.append(mymemory_translate_chunk(chunk, target, email))
        if i < len(chunks) - 1:
            time.sleep(0.15)
    return "".join(out)


# ---------------------------------------------------------------------------
# 必应翻译（Azure Translator）：微软官方翻译 API（需用户自己的密钥）
# ---------------------------------------------------------------------------
def make_batches(chunks):
    batches, cur, cur_len = [], [], 0
    for c in chunks:
        if cur and (cur_len + len(c) > MAX_BATCH_CHARS or len(cur) >= MAX_BATCH_ITEMS):
            batches.append(cur)
            cur, cur_len = [], 0
        cur.append(c)
        cur_len += len(c)
    if cur:
        batches.append(cur)
    return batches


def translate_batch(batch, target, key, region, endpoint):
    url = endpoint.rstrip("/") + "/translate?" + urllib.parse.urlencode(
        {"api-version": "3.0", "to": target})
    body = json.dumps([{"Text": t} for t in batch], ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json; charset=UTF-8",
        "Accept": "application/json",
        "Ocp-Apim-Subscription-Key": key,
        "User-Agent": "winc-text-translate/0.1.5",
    }
    if region:
        headers["Ocp-Apim-Subscription-Region"] = region
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if not isinstance(payload, list) or len(payload) != len(batch):
        raise RuntimeError("翻译接口返回格式异常")
    out = []
    for item in payload:
        try:
            out.append(item["translations"][0]["text"])
        except Exception:
            raise RuntimeError("翻译接口返回内容缺少译文")
    return "".join(out)


def azure_translate(text, target, key, region, endpoint):
    chunks = split_text(text)
    results = []
    batches = make_batches(chunks)
    for i, batch in enumerate(batches):
        try:
            results.append(translate_batch(batch, target, key, region, endpoint))
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                raw = e.read().decode("utf-8", "replace")
                try:
                    err = json.loads(raw).get("error") or {}
                    detail = "：%s %s" % (err.get("code", ""), err.get("message", ""))
                except Exception:
                    detail = "：" + raw[:200]
            except Exception:
                pass
            if e.code in (401, 403):
                raise RuntimeError("必应翻译（Azure Translator）密钥无效或无权限（HTTP %s）%s\n"
                                   "请在 设置 → 插件 → 文本翻译 检查 API Key 与区域(Region)是否正确。"
                                   % (e.code, detail))
            if e.code == 404:
                raise RuntimeError("必应翻译（Azure Translator）终结点或区域不正确（HTTP 404）%s\n请检查 Endpoint 与 Region 设置。" % detail)
            if e.code == 429:
                raise RuntimeError("已超出 Azure 翻译配额或请求过于频繁（HTTP 429）%s\n请稍后重试或检查免费层额度。" % detail)
            raise RuntimeError("必应翻译（Azure Translator）服务返回错误（HTTP %s）%s" % (e.code, detail))
        except urllib.error.URLError as e:
            raise RuntimeError("无法连接必应翻译（Azure Translator）服务（%s）。\n请检查网络连接或 Endpoint 设置。" % e.reason)
        if i < len(batches) - 1:
            time.sleep(0.1)
    return "".join(results)


def _cleanup_old_files(max_age_sec=7 * 86400):
    try:
        now = time.time()
        for name in os.listdir(CACHE_DIR):
            if not name.startswith("translation-"):
                continue
            fp = os.path.join(CACHE_DIR, name)
            if os.path.isfile(fp) and now - os.path.getmtime(fp) > max_age_sec:
                os.remove(fp)
    except Exception:
        pass


def open_in_new_document(text, target):
    """把长译文写入缓存文件并调用 Winc 命令行在新标签页打开；返回 (是否成功, 文件路径)。"""
    os.makedirs(CACHE_DIR, exist_ok=True)
    _cleanup_old_files()
    suffix = "zh" if target == "zh-Hans" else "en"
    base = os.path.join(CACHE_DIR, "translation-%s-%s" % (time.strftime("%Y%m%d-%H%M%S"), suffix))
    path, n = base + ".txt", 2
    while os.path.exists(path):
        path = "%s-%d.txt" % (base, n)
        n += 1
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    winc = shutil.which("winc")
    if not winc and os.path.exists("/usr/bin/winc"):
        winc = "/usr/bin/winc"
    if not winc:
        log("winc CLI not found; cannot open new document")
        return False, path
    try:
        r = subprocess.run([winc, path], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        if r.returncode == 0:
            return True, path
        log("winc CLI exited with %s" % r.returncode)
    except Exception as e:
        log("winc CLI failed: %s" % e)
    return False, path


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "zh-Hans"
    if target not in TARGETS:
        print("不支持的目标语言: %s" % target)
        return
    engine = (os.environ.get("TRANSLATE_ENGINE") or "mymemory").strip().lower()
    if engine not in ENGINES:
        log("unknown engine %r, fallback to mymemory" % engine)
        engine = "mymemory"
    email = (os.environ.get("MYMEMORY_EMAIL") or "").strip()
    key = (os.environ.get("AZURE_TRANSLATOR_KEY") or "").strip()
    region = (os.environ.get("AZURE_TRANSLATOR_REGION") or "").strip()
    endpoint = (os.environ.get("AZURE_TRANSLATOR_ENDPOINT") or "").strip() or DEFAULT_ENDPOINT

    if engine == "azure" and not key:
        print("当前翻译引擎为「必应翻译（Azure Translator）」，但尚未填写 API 密钥。\n\n"
              "请打开 Winc 的 设置 → 插件 → 文本翻译，填写 Azure Translator 的「API Key」\n"
              "（可选填写资源区域 Region，如 eastasia；使用自定义终结点时可填 Endpoint），\n"
              "或将翻译引擎改回「MyMemory（免密钥）」后重试。\n\n"
              "Azure 门户创建 Translator 资源（有免费层 F0）后，可在「密钥和终结点」复制 Key 与区域。")
        return

    limit_raw = (os.environ.get("POPUP_LIMIT") or "").strip()
    try:
        popup_limit = int(limit_raw) if limit_raw != "" else DEFAULT_POPUP_LIMIT
    except ValueError:
        popup_limit = DEFAULT_POPUP_LIMIT
    if popup_limit < 0:
        popup_limit = 0

    text = sys.stdin.read()
    if not text.strip():
        print("没有选中任何文本。")
        return
    text = text.strip()
    try:
        if engine == "azure":
            result = azure_translate(text, target, key, region, endpoint)
        else:
            result = mymemory_translate(text, target, email)
    except Exception as e:
        log("translate failed: %s" % e)
        print("翻译失败：%s" % e)
        return

    if popup_limit > 0 and len(result) <= popup_limit:
        print(result)
        return

    ok, path = open_in_new_document(result, target)
    if ok:
        if popup_limit > 0:
            print("译文共 %d 字符，超过弹窗显示上限（%d 字符），已在新文档中打开。\n%s"
                  % (len(result), popup_limit, path))
        else:
            print("弹窗显示已关闭（上限为 0），译文已在新文档中打开。\n%s" % path)
    else:
        # 无法调用 Winc 命令行时退回直接输出全文
        print("译文共 %d 字符，超过弹窗显示上限（%d 字符），且未能调用 winc 命令打开新文档，以下为译文：\n\n%s"
              % (len(result), popup_limit, result))


if __name__ == "__main__":
    main()
