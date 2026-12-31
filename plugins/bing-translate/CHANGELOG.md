# Changelog

## 0.1.1

- 改用官方 Azure Translator API（原 Bing Translator），由用户在插件设置中填写自己的 API Key、Region 与 Endpoint。
- 仅使用 Python 标准库 `urllib`，不再依赖 `curl_cffi`，也不再在首次运行时自动从 PyPI 安装依赖。
- 译文改为输出到新文档，避免弹窗只显示末尾 4 KiB 导致长译文丢失开头。

## 0.1.0

- 初始版本：选中文本右键翻译为中文/英文。
