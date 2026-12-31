# 必应翻译（Winc 插件）

在 Winc 编辑器中选中文本后右键，菜单顶部会出现：

- **翻译为中文（必应）**
- **翻译为英文（必应）**

译文会输出到一个**新文档**（未命名标签页）中，长文本不会被截断，方便复制或继续编辑。

## 翻译引擎

在 **设置 → 插件 → 必应翻译 → 翻译引擎** 中选择：

| 引擎 | 是否需要密钥 | 说明 |
| --- | --- | --- |
| **MyMemory（默认）** | 不需要 | 免费公开接口 `api.mymemory.translated.net`，开箱即用。单次查询上限 500 字符（插件自动按 480 字符分段）；匿名按 IP 每天约 1000 词额度，填写联系邮箱后约 5000 词/天。译文来自翻译记忆库 + 机器翻译，适合日常/技术短句。 |
| **必应翻译 / Azure Translator** | **必须填写 API Key** | 官方 Azure Translator API（原 Bing Translator），质量更稳定。首次使用需到 [Azure 门户](https://portal.azure.com) 创建 Translator 资源（有免费层 F0，每月 200 万字符），并在插件设置中填写 API Key（可选 Region、Endpoint）。选择此引擎但未填密钥时不会翻译，会在新文档中提示先配置密钥。 |

### MyMemory 设置（引擎为 MyMemory 时显示）

- **MyMemory 联系邮箱（可选）**：填写后作为 `de` 参数发送给 MyMemory，用于把每日免费额度从约 1000 词提高到约 5000 词；留空则不发送。

### 必应翻译设置（引擎为 Azure 时才显示）

- **Azure Translator API Key**（`secret` 类型，保存在系统凭据存储中，必填）
- **资源区域（Region）**：如 `eastasia`，Global 资源留空（区域不匹配会返回 401）
- **终结点（Endpoint）**：默认 `https://api.cognitive.microsofttranslator.com`；Azure 中国区（世纪互联）填 `https://api.translator.azure.cn`

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入 Git 地址：

```
https://github.com/jtf-1998/winc_translation.git
```

（Gitee 镜像：`https://gitee.com/QiLi1998/winc_translation.git`）

选择 `bing-translate` 安装，启用并授权运行 `python3 scripts/bing_translate.py`。安装后默认即可使用 MyMemory 翻译，无需任何配置。

## 运行要求

- Linux 或 macOS，`PATH` 中有 `python3`（仅使用 Python 标准库 `urllib`，**不需要安装任何第三方依赖**）
- 能访问 `api.mymemory.translated.net`（或所配置的 Azure 翻译终结点）

## 说明

- 选中文本会发送到所选引擎的服务器（MyMemory 或你配置的 Azure 终结点），请勿用于涉密内容。
- 插件不记录翻译内容；Azure 密钥保存在系统凭据存储中。
- 许可证：MIT
