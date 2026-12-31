# Changelog

## 0.1.3

- 默认输出策略改为：译文 ≤ 200 字符时弹窗显示，超过则写入缓存文件并调用 `winc` 命令行在新文档（新标签页）中打开，长文本不再被弹窗 4 KiB 截断。
- 新增设置项「弹窗显示的最大译文长度（字符）」（`popupLimit`，默认 200，0 表示总是新文档），可按需修改。
- 新增 `winc` 进程权限说明（用于在新标签页打开长译文）；找不到 `winc` 命令时回退为弹窗输出全文。

## 0.1.2

- 新增翻译引擎设置：默认使用免密钥的 MyMemory；可切换为必应翻译（官方 Azure Translator API），切换后必须填写自己的 API Key，否则给出配置提示而不翻译。
- MyMemory 引擎：自动判断源语言，按 480 字符分段（接口单次上限 500 字符），支持填写联系邮箱提高每日额度。
- 必应翻译引擎：保留官方 Azure Translator API、API Key（secret）/Region/Endpoint 设置，仅选择该引擎时显示这些设置项。

## 0.1.1

- 改用官方 Azure Translator API（原 Bing Translator），由用户在插件设置中填写自己的 API Key、Region 与 Endpoint。
- 仅使用 Python 标准库 `urllib`，不再依赖 `curl_cffi`，也不再在首次运行时自动从 PyPI 安装依赖。
- 译文改为输出到新文档，避免弹窗只显示末尾 4 KiB 导致长译文丢失开头。

## 0.1.0

- 初始版本：选中文本右键翻译为中文/英文。
