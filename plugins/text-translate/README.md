# 文本翻译（Winc 插件）

在 Winc 编辑器中选中文本后右键，菜单顶部会出现：

- **翻译为中文**
- **翻译为英文**

## 输出方式（默认：200 字符内弹窗，超过输出到新文档）

- 译文长度 **≤ 200 字符**：以弹窗显示译文。
- 译文长度 **> 200 字符**：写入缓存文件并调用 Winc 命令行 `winc <文件>` 在新标签页（新文档）中打开，避免弹窗 4 KiB 截断导致长译文丢失开头。
- 阈值可在 **设置 → 插件 → 文本翻译 → 弹窗显示的最大译文长度（字符）** 修改：默认 `200`；设为 `0` 表示总是输出到新文档；改大（如 `10000`）可让更多文本走弹窗。
- 长译文缓存位于 `~/.cache/winc-text-translate/translation-<时间>-<语言>.txt`，超过 7 天的旧文件会在下次保存时自动清理。
- 如果系统找不到 `winc` 命令行（例如未安装命令行的 macOS），长译文会直接回退为弹窗输出全文。

## 翻译引擎

在 **设置 → 插件 → 文本翻译 → 翻译引擎** 中选择：

| 引擎 | 是否需要密钥 | 说明 |
| --- | --- | --- |
| **MyMemory（默认）** | 不需要 | 免费公开接口 `api.mymemory.translated.net`，开箱即用。单次查询上限 500 字符（插件自动按 480 字符分段）；匿名按 IP 每天约 1000 词额度，填写联系邮箱后约 5000 词/天。译文来自翻译记忆库 + 机器翻译，适合日常/技术短句。 |
| **必应翻译（Azure Translator）** | **必须填写 API Key** | 微软官方 Azure Translator API，质量更稳定。首次使用需到 [Azure 门户](https://portal.azure.com) 创建 Translator 资源（有免费层 F0，每月 200 万字符），并在插件设置中填写 API Key（可选 Region、Endpoint）。选择此引擎但未填密钥时不会翻译，会在新文档/提示中说明先配置密钥。 |

### MyMemory 设置（引擎为 MyMemory 时显示）

- **MyMemory 联系邮箱（可选）**：填写后作为 `de` 参数发送给 MyMemory，用于把每日免费额度从约 1000 词提高到约 5000 词；留空则不发送。

### 必应翻译（Azure Translator）设置（引擎选必应翻译时才显示）

- **Azure Translator API Key**（`secret` 类型，保存在系统凭据存储中，必填）
- **资源区域（Region）**：如 `eastasia`，Global 资源留空（区域不匹配会返回 401）
- **终结点（Endpoint）**：默认 `https://api.cognitive.microsofttranslator.com`；Azure 中国区（世纪互联）填 `https://api.translator.azure.cn`

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入 Git 地址：

```
https://github.com/jtf-1998/winc_translation.git
```

（Gitee 镜像：`https://gitee.com/QiLi1998/winc_translation.git`）

选择 `文本翻译（text-translate）` 安装，启用并授权运行 `python3 scripts/translate.py` 与 `winc`。安装后默认即可使用 MyMemory 翻译，无需任何配置。

## 运行要求

- Linux 或 macOS，`PATH` 中有 `python3`（仅使用 Python 标准库 `urllib`，**不需要安装任何第三方依赖**）
- 能访问 `api.mymemory.translated.net`（或所配置的 Azure 翻译终结点）

## 说明

- 选中文本会发送到所选引擎的服务器（MyMemory 或你配置的 Azure 终结点），请勿用于涉密内容。
- 插件不记录翻译内容；Azure 密钥保存在系统凭据存储中。
- 许可证：MIT
