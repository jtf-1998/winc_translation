#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Winc 必应翻译插件脚本：从标准输入读取选中文本，调用官方 Azure Translator API
（原 Bing Translator）翻译后输出译文。仅使用 Python 标准库。

通过环境变量读取配置（由 Winc 插件设置传入）：
  AZURE_TRANSLATOR_KEY       Azure Translator 订阅密钥（必填）
  AZURE_TRANSLATOR_REGION    资源区域，例如 eastasia；全局资源可留空
  AZURE_TRANSLATOR_ENDPOINT  终结点，默认 https://api.cognitive.microsofttranslator.com
"""
import os
import re
import sys
import json
import time
import urllib.error
import urllib.parse
import urllib.request

TARGETS = {"zh-Hans": "中文", "en": "英文"}
MAX_CHUNK = 900          # 单段字符上限
MAX_BATCH_CHARS = 40000  # 单次请求总字符上限（Azure 单请求上限 50000）
MAX_BATCH_ITEMS = 100    # 单次请求段数上限（Azure 上限 1000）
DEFAULT_ENDPOINT = "https://api.cognitive.microsofttranslator.com"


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
        "User-Agent": "winc-bing-translate/0.1.1",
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


def describe_http_error(e):
    detail = ""
    try:
        raw = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(raw)
            err = j.get("error") or {}
            detail = "：%s %s" % (err.get("code", ""), err.get("message", ""))
        except Exception:
            detail = "：" + raw[:200]
    except Exception:
        pass
    if e.code in (401, 403):
        return "Azure 翻译密钥无效或无权限（HTTP %s）%s\n请在 设置 → 插件 → 必应翻译 检查 API Key 与区域(Region)是否正确。" % (e.code, detail)
    if e.code == 404:
        return "翻译终结点或区域不正确（HTTP 404）%s\n请检查 Endpoint 与 Region 设置。" % detail
    if e.code == 429:
        return "已超出 Azure 翻译配额或请求过于频繁（HTTP 429）%s\n请稍后重试或检查免费层额度。" % detail
    return "翻译服务返回错误（HTTP %s）%s" % (e.code, detail)


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "zh-Hans"
    if target not in TARGETS:
        print("不支持的目标语言: %s" % target)
        return
    key = (os.environ.get("AZURE_TRANSLATOR_KEY") or "").strip()
    region = (os.environ.get("AZURE_TRANSLATOR_REGION") or "").strip()
    endpoint = (os.environ.get("AZURE_TRANSLATOR_ENDPOINT") or "").strip() or DEFAULT_ENDPOINT
    if not key:
        print("尚未配置 Azure 翻译密钥。\n\n"
              "请在 Winc 中打开：设置 → 插件 → 必应翻译，填写 Azure Translator 的 API Key\n"
              "（可选填写 Region 资源区域，如 eastasia；使用自定义终结点时可填 Endpoint）。\n\n"
              "首次使用可在 Azure 门户创建 Translator 资源（有免费层 F0），"
              "然后复制「密钥和终结点」中的 Key 与区域。\n"
              "详见插件 README。")
        return
    text = sys.stdin.read()
    if not text.strip():
        print("没有选中任何文本。")
        return
    text = text.strip()
    chunks = split_text(text)
    results = []
    try:
        for batch in make_batches(chunks):
            results.append(translate_batch(batch, target, key, region, endpoint))
            if len(chunks) > 1:
                time.sleep(0.1)
    except urllib.error.HTTPError as e:
        log("translate failed: HTTP %s" % e.code)
        print(describe_http_error(e))
        return
    except urllib.error.URLError as e:
        log("translate failed: URLError %s" % e.reason)
        print("翻译失败：无法连接翻译服务（%s）。\n请检查网络连接或 Endpoint 设置。" % e.reason)
        return
    except Exception as e:
        log("translate failed: %s" % e)
        print("翻译失败：%s" % e)
        return
    print("".join(results))


if __name__ == "__main__":
    main()
