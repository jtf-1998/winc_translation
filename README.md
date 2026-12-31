# Winc 必应翻译插件

为 [Winc](https://winc.si) 编辑器提供划词翻译：选中文本后右键，即可翻译为中文或英文，译文以弹窗显示。

## 功能

- 右键选中文本 → 「翻译为中文（必应）」/「翻译为英文（必应）」
- 调用必应翻译（网页版接口，免 API Key），自动识别源语言
- 超过 900 字符自动分段翻译并拼接
- 首次使用自动创建独立 Python 环境并安装依赖，无需手工配置

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入：

```
https://gitee.com/QiLi1998/winc-bing-translate.git
```

选择 `必应翻译（bing-translate）` 安装，启用并授权运行 `python3 scripts/bing_translate.py` 即可。

也可以直接下载本仓库的 ZIP，在「添加插件」中选择 ZIP 压缩包安装。

## 使用要求

- Linux 或 macOS，`PATH` 中有 `python3`
- 首次使用需联网：自动创建 `~/.local/share/winc-translate/venv` 并安装 `curl-cffi`（需要系统有 `uv` 或可用的 `python3 -m venv`；首次下载依赖可能耗时 1–2 分钟）
- 能访问 `cn.bing.com` / `www.bing.com`

## 目录结构

```
plugins/bing-translate/     Winc 插件目录
  plugin.json               插件清单
  scripts/bing_translate.py 翻译脚本（自包含，首次运行自动装依赖）
  locales/                  中英文界面文案
```

## 说明

- 必应翻译网页版接口为非官方免费接口，微软页面改版后可能需要更新脚本。
- 选中文本会发送到必应服务器，请勿用于涉密内容。
- 运行日志：`~/.local/share/winc-translate/runtime.log`

## 许可

MIT
