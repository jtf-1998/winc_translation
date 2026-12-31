# Winc 必应翻译插件

为 [Winc](https://winc.si) 编辑器提供划词翻译：选中文本后右键，即可翻译为中文或英文，译文输出到新文档。

## 功能

- 右键选中文本 → 「翻译为中文（必应）」/「翻译为英文（必应）」
- 调用**官方 Azure Translator API**（原 Bing Translator，免 Key 网页接口不再使用），由用户填写自己的订阅密钥
- 自动识别源语言；超过 900 字符自动分段并批量翻译
- 译文输出到新文档，长文本不会被弹窗截断
- 仅使用 Python 标准库 `urllib`，无需安装任何第三方依赖

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入：

```
https://github.com/jtf-1998/winc_translation.git
```

（Gitee 镜像：`https://gitee.com/QiLi1998/winc_translation.git`）

选择 `必应翻译（bing-translate）` 安装，启用并授权运行 `python3 scripts/bing_translate.py`。

## 配置

在 **设置 → 插件 → 必应翻译** 中填写：

| 设置项 | 说明 |
| --- | --- |
| Azure Translator API Key | Azure Translator 资源的 KEY 1/KEY 2（保存在系统凭据存储中） |
| 资源区域（Region） | 如 `eastasia`；Global 资源留空 |
| 终结点（Endpoint） | 默认 `https://api.cognitive.microsofttranslator.com`；Azure 中国区 `https://api.translator.azure.cn` |

Azure 门户创建 **Translator** 资源（免费层 F0 每月 200 万字符）后可在「密钥和终结点」获取以上信息。

## 目录结构

```
plugins/bing-translate/     Winc 插件目录
  plugin.json               插件清单
  scripts/bing_translate.py 翻译脚本（标准库实现）
  locales/                  中英文界面文案
```

## 说明

- 选中的文本会发送到所配置的 Azure Translator 终结点，请勿用于涉密内容。
- 许可证：MIT
