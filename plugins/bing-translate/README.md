# 必应翻译（Winc 插件）

在 Winc 编辑器中选中文本后右键，菜单顶部会出现：

- **翻译为中文（必应）**
- **翻译为英文（必应）**

译文以弹窗形式显示。支持英文→中文、中文→英文及自动识别语种；单次选区超过 900 字符时自动分段翻译并拼接。

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入本仓库的 Git 地址：

```
https://gitee.com/QiLi1998/winc-bing-translate.git
```

选中 `bing-translate` 插件并安装，按提示启用并授权「运行 `python3 scripts/bing_translate.py`」。

## 运行要求

- Linux 或 macOS（需要 PATH 中有 `python3`，推荐 3.9+）
- 首次使用时脚本会自动在 `~/.local/share/winc-translate/venv` 创建独立虚拟环境并安装
  `curl-cffi`，因此首次翻译需要联网且系统有 `uv` 或 `python3-venv`（`python3 -m venv`）
- 翻译本身需要能访问 `cn.bing.com` / `www.bing.com`

## 说明

- 使用必应翻译网页版接口（免 API Key），属于非官方接口，必应页面改版后可能需要更新脚本。
- 选中的文本会发送到必应服务器；请勿用于涉密内容。
- 脚本日志位于 `~/.local/share/winc-translate/runtime.log`。

## 许可

MIT
