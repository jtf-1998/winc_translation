# Changelog

## 0.1.6

- 翻译引擎设置中恢复「必应翻译（Azure Translator，需 API Key）」的显示名称与说明，便于用户辨认该引擎；插件名称、命令与右键菜单仍保持中性名称「文本翻译」/「翻译为中文」「翻译为英文」。

## 0.1.5

- 全面去除非中性的服务标识：插件 id 改为 `qili1998.text-translate`，插件目录改为 `plugins/text-translate`，脚本改为 `scripts/translate.py`，缓存目录改为 `~/.cache/winc-text-translate`；文档与文案统一使用「文本翻译」/「Azure Translator」。
- `User-Agent` 更新为 `winc-text-translate/0.1.5`。

## 0.1.4

- 插件显示名与菜单改为中性名称：「文本翻译」/「翻译为中文」「翻译为英文」；默认引擎仍为免密钥的 MyMemory，Azure Translator 作为可选引擎在设置中选择。
- 更新请求的 `User-Agent` 版本号为 0.1.4。

## 0.1.3

- 默认输出策略：译文 ≤ 200 字符时弹窗显示，超过则写入缓存文件并调用 `winc` 命令行在新文档（新标签页）中打开。
- 新增设置项「弹窗显示的最大译文长度（字符）」（`popupLimit`，默认 200，0 表示总是新文档）。
- 新增 `winc` 进程权限说明（用于在新标签页打开长译文）；找不到 `winc` 命令时回退为弹窗输出全文。

## 0.1.2

- 新增翻译引擎设置：默认使用免密钥的 MyMemory；可切换为 Azure Translator（官方翻译 API），切换后必须填写自己的 API Key，否则给出配置提示而不翻译。
- MyMemory 引擎：自动判断源语言，按 480 字符分段（接口单次上限 500 字符），支持填写联系邮箱提高每日额度。
- Azure Translator 引擎：API Key（secret）/Region/Endpoint 设置仅在选中该引擎时显示。

## 0.1.1

- 改用官方 Azure Translator API，由用户在插件设置中填写自己的 API Key、Region 与 Endpoint。
- 仅使用 Python 标准库 `urllib`，无第三方依赖，也不在运行时自动安装依赖。
- 译文输出到新文档，避免弹窗只显示末尾 4 KiB 导致长译文丢失开头。

## 0.1.0

- 初始版本：选中文本右键翻译为中文/英文。
