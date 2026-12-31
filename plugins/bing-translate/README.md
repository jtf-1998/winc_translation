# 必应翻译（Winc 插件）

在 Winc 编辑器中选中文本后右键，菜单顶部会出现：

- **翻译为中文（必应）**
- **翻译为英文（必应）**

译文会输出到一个**新文档**（未命名标签页）中，长文本不会被截断，方便复制或继续编辑。支持自动识别源语言；超过 900 字符自动分段并合并为一次批量请求翻译。

翻译调用**官方 Azure Translator API（原 Bing Translator）**，需要填写你自己的 Azure 订阅密钥。

## 安装

在 Winc 中打开 **设置 → 插件 → 添加插件**，填入 Git 地址：

```
https://github.com/jtf-1998/winc_translation.git
```

（Gitee 镜像：`https://gitee.com/QiLi1998/winc_translation.git`）

选择 `bing-translate` 安装，启用并授权运行 `python3 scripts/bing_translate.py`。

## 配置（必填）

1. 在 [Azure 门户](https://portal.azure.com) 创建 **Translator** 资源（有免费层 F0，每月 200 万字符）。
2. 在资源的「密钥和终结点」页面复制 **KEY 1**（或 KEY 2）和 **区域/位置**（如 `eastasia`；全球资源可留空）。
3. 在 Winc 中打开 **设置 → 插件 → 必应翻译**，填写：
   - **Azure Translator API Key**：粘贴订阅密钥（`secret` 类型，保存在系统凭据存储中）
   - **资源区域（Region）**：如 `eastasia`；Global 资源留空（区域不匹配会返回 401）
   - **终结点（Endpoint）**：默认 `https://api.cognitive.microsofttranslator.com`；Azure 中国区（世纪互联）填 `https://api.translator.azure.cn`

未配置密钥时，执行翻译会在新文档中提示如何配置。

## 运行要求

- Linux 或 macOS，`PATH` 中有 `python3`（仅使用 Python 标准库 `urllib`，**不需要安装任何第三方依赖**）
- 能访问所配置的 Azure 翻译终结点；翻译会产生 Azure 翻译配额消耗

## 说明

- 选中文本会发送到你配置的 Azure Translator 终结点；请勿用于涉密内容。
- 插件不记录、不上传密钥以外的其他信息。
- 许可证：MIT
