#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Winc 必应翻译插件脚本：从标准输入读取选中文本，调用必应翻译后输出译文。

首次运行会在 ~/.local/share/winc-translate/venv 创建独立 Python 环境并安装
curl_cffi（用于模拟浏览器指纹访问必应翻译接口）。
"""
import os
import re
import sys
import time
import json
import shutil
import hashlib
import subprocess

TARGETS = {"zh-Hans": "中文", "en": "英文"}
MAX_CHUNK = 900
UA_VERSION = "143.0.3650.66"
DATA_DIR = os.path.expanduser("~/.local/share/winc-translate")
VENV_DIR = os.path.join(DATA_DIR, "venv")
VENV_PY = os.path.join(VENV_DIR, "bin", "python")
LOGFILE = os.path.join(DATA_DIR, "runtime.log")


def log(msg):
    print(msg, file=sys.stderr)
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(LOGFILE, "a", encoding="utf-8") as f:
            f.write(time.strftime("[%Y-%m-%d %H:%M:%S] ") + msg + "\n")
    except Exception:
        pass


def _has_curl_cffi():
    try:
        import curl_cffi  # noqa: F401
        return True
    except Exception:
        return False


def _venv_has_curl_cffi():
    if not os.path.exists(VENV_PY):
        return False
    try:
        r = subprocess.run([VENV_PY, "-c", "import curl_cffi"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
        return r.returncode == 0
    except Exception:
        return False


def _run(cmd, timeout=600):
    log("run: " + " ".join(cmd))
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=timeout)
    out = r.stdout.decode("utf-8", "replace")
    if out.strip():
        log(out[-2000:])
    if r.returncode != 0:
        raise RuntimeError("命令失败(%s): %s\n%s" % (r.returncode, " ".join(cmd), out[-500:]))


def bootstrap_runtime():
    """创建独立 venv 并安装 curl_cffi，返回可用的 venv python 路径。"""
    os.makedirs(DATA_DIR, exist_ok=True)
    if _venv_has_curl_cffi():
        return VENV_PY
    if os.path.isdir(VENV_DIR) and not os.path.exists(VENV_PY):
        shutil.rmtree(VENV_DIR, ignore_errors=True)

    uv = shutil.which("uv")
    if not os.path.exists(VENV_PY):
        if uv:
            _run([uv, "venv", VENV_DIR])
        else:
            py = shutil.which("python3") or sys.executable
            _run([py, "-m", "venv", VENV_DIR])

    if uv:
        _run([uv, "pip", "install", "--python", VENV_PY, "curl_cffi"])
    else:
        _run([VENV_PY, "-m", "pip", "install", "--quiet", "curl_cffi"])

    if not _venv_has_curl_cffi():
        raise RuntimeError("依赖安装完成但仍无法导入 curl_cffi")
    return VENV_PY


def ensure_runtime():
    """如果当前解释器没有 curl_cffi，则切换到 venv 解释器重新执行自身。"""
    if _has_curl_cffi():
        return
    vpy = bootstrap_runtime()
    if os.path.realpath(sys.executable) != os.path.realpath(vpy):
        os.execv(vpy, [vpy, os.path.abspath(__file__)] + sys.argv[1:])


def sec_ms_gec():
    ticks = int((time.time() + 11644473600) * 10_000_000)
    ticks -= ticks % 3_000_000_000
    s = "%d6A5AA1D4EAFF4E9FB37E23D68491D6F4" % ticks
    return hashlib.sha256(s.encode()).hexdigest().upper()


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


def fetch_auth(session):
    for host in ("https://cn.bing.com", "https://www.bing.com"):
        try:
            r = session.get(host + "/translator", timeout=20)
            if r.status_code != 200:
                continue
            html = r.text
            ig = re.search(r'IG:"([A-Fa-f0-9]+)"', html)
            iid = re.search(r'data-iid="([^"]+)"', html)
            abuse = re.search(
                r'params_AbusePreventionHelper\s*=\s*\[\s*(\d+)\s*,\s*"([^"]+)"\s*,\s*(\d+)\s*\]',
                html)
            if ig and iid and abuse:
                return {"host": host, "ig": ig.group(1), "iid": iid.group(1),
                        "key": abuse.group(1), "token": abuse.group(2)}
        except Exception as e:
            log("fetch page failed on %s: %s" % (host, e))
    return None


def bing_translate(text, target):
    from curl_cffi import requests
    session = requests.Session(impersonate="chrome131")
    auth = fetch_auth(session)
    if not auth:
        raise RuntimeError("无法获取必应翻译页面凭据，请检查网络连接")

    def call(chunk, auth):
        headers = {
            "Referer": auth["host"] + "/translator",
            "Origin": auth["host"],
            "sec-ms-gec": sec_ms_gec(),
            "sec-ms-gec-version": "1-" + UA_VERSION,
            "Accept-Encoding": "identity",
        }
        data = {
            "fromLang": "auto-detect", "to": target, "text": chunk,
            "token": auth["token"], "key": auth["key"],
        }
        url = ("%s/ttranslatev3?isVertical=1&IG=%s&IID=%s&SFX=4"
               % (auth["host"], auth["ig"], auth["iid"]))
        res = session.post(url, data=data, headers=headers, timeout=25)
        if res.status_code != 200:
            raise RuntimeError("HTTP %s" % res.status_code)
        payload = res.json()
        # 业务错误包在 HTTP 200 里：205=token 过期，400=文本超长/语言码非法
        if isinstance(payload, dict) and payload.get("statusCode") not in (None, 200):
            raise RuntimeError("必应返回错误 %s" % payload.get("statusCode"))
        return payload[0]["translations"][0]["text"]

    out = []
    for chunk in split_text(text):
        try:
            out.append(call(chunk, auth))
        except Exception as e:
            log("retry auth after error: %s" % e)
            auth = fetch_auth(session)
            if not auth:
                raise RuntimeError("重新获取必应翻译凭据失败")
            out.append(call(chunk, auth))
        time.sleep(0.15)
    return "".join(out)


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "zh-Hans"
    if target not in TARGETS:
        print("不支持的目标语言: %s" % target)
        return
    try:
        ensure_runtime()
        text = sys.stdin.read()
        if not text.strip():
            print("没有选中任何文本。")
            return
        result = bing_translate(text.strip(), target)
        print(result)
    except Exception as e:
        log("translate failed: %s" % e)
        if not _has_curl_cffi():
            print("翻译不可用：首次使用需要联网安装依赖（curl_cffi）失败。\n"
                  "请确认系统已安装 uv 或 python3-venv，并且网络可以访问 PyPI，然后重试。\n"
                  "详情：%s" % e)
        else:
            print("翻译失败：%s\n请检查网络连接后重试。" % e)


if __name__ == "__main__":
    main()
