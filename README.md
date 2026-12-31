# Winc 必应翻译插件

为 [Winc](https://winc.si) 编辑器提供划词翻译：选中文本后右键，即可翻译为中文或英文，译文输出到新文档。

## 功能

- 右键选中文本 → 「翻译为中文（必应）」/「翻译为英文（必应）」
- 默认译文 ≤ 200 字符在弹窗显示，超过 200 字符自动在新文档（新标签页）打开，阈值可在设置中修改（0 表示总是新文档）
- 自动识别源语言；超过分段上限自动切分后逐段/批量翻译
- 仅使用 Python 标准库 `urllib`，无需安装任何第三方依赖

## 翻译引擎

- **MyMemory（默认，免密钥）**：开箱即用；单次请求上限 500 字符（自动按 480 字符分段）；匿名约 1000 词/天，填邮箱约 5000 词/天。
- **必应翻译 / Azure Translator（可选，需密钥）**：官方 Azure Translator API（原 Bing Translator），需要在插件设置中填写自己的 `API Key`（免费层 F0 每月 200 万字符）；可选填 `Region` 与 `Endpoint`。**选中该引擎后必须填写密钥**，未填写时会提示先配置，不会静默回退到 MyMemory。

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入：

```
https://github.com/jtf-1998/winc_translation.git
```

（Gitee 镜像：`https://gitee.com/QiLi1998/winc_translation.git`）

选择 `必应翻译（bing-translate）` 安装，启用并授权运行 `python3 scripts/bing_translate.py` 与 `winc`。

## 配置

**设置 → 插件 → 必应翻译**：

| 设置项 | 适用范围 | 说明 |
| --- | --- | --- |
| 翻译引擎 | 全部 | `MyMemory（免费，无需密钥）`（默认）或 `必应翻译 / Azure Translator（需 API Key）` |
| 弹窗显示的最大译文长度（字符） | 全部 | 默认 `200`：译文 ≤ 该值弹窗显示，超过则在新文档打开；`0` 表示总是新文档 |
| MyMemory 联系邮箱（可选） | MyMemory | 作为 `de` 参数发送，用于提高每日免费额度 |
| Azure Translator API Key | 必应翻译 | 必填；Azure 门户 Translator 资源「密钥和终结点」中的 KEY 1/KEY 2，保存在系统凭据存储中 |
| 资源区域（Region） | 必应翻译 | 如 `eastasia`；Global 资源留空 |
| 终结点（Endpoint） | 必应翻译 | 默认 `https://api.cognitive.microsofttranslator.com`；Azure 中国区 `https://api.translator.azure.cn` |

## 目录结构

```
plugins/bing-translate/     Winc 插件目录
  plugin.json               插件清单
  scripts/bing_translate.py 翻译脚本（标准库实现，双引擎）
  locales/                  中英文界面文案
```

## 说明

- 选中的文本会发送到所选引擎的服务器（MyMemory 或你配置的 Azure 终结点），请勿用于涉密内容。
- 许可证：MIT
