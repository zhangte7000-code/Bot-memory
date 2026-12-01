# 个人信息库维护说明

最后更新：2026-11-25 01:51（Asia/Shanghai）

## 这套库是什么

这是一份可携带的 Markdown 账号元数据库，用来回答「我有哪些账号、某个平台该用哪一个、账号上记了哪些非密码信息」。

- **盒内副本**（当前工作副本）：`/workspace/personal-information/vault/`
- **只读原件**（不进入可下载 zip）：`/workspace/personal-information/source-import-20261125/`
- **本地副本**：把 `vault/` 文件夹拷进 Mac 上已有的 Obsidian 库，或单独作为一个库打开。拷贝后两边不会自动同步。
- **问 Bot**：把问题交给个人管家或总管，由 Bot 查阅盒内这份库来回答。
- **自己看**：打开本地 Obsidian 或任意 Markdown 编辑器即可。图片使用相对路径，并放在默认可折叠的 callout 里，避免首页被图片淹没。

没有建立每周检查或其他例行任务（用户已取消定期检查）。本库也不宣称与 Obsidian、NotebookLM / Gemini Notebook、FlowUs 或云端盒之间存在自动双向同步。

## 安全规则（必须遵守）

- 只记录账号元数据：平台、账号、用途、地区（分类记录）、安全设置状态、关联项、来源与待确认项。
- **永远不写入**密码、验证码、恢复码/备用验证码的码值、二维码私钥、会话密钥。
- 若新截图里出现上述内容：原件只放进 `source-import-…/`，不要复制到 `vault/attachments/`，先做遮盖后再放入展示图；笔记里最多写「已配置 / 可见数量」，不写码值。
- 不代为登录、不改密码。需要登录时只对用户说「请接管」。
- 不从密码管理器或浏览器密码库复制任何内容到本库的文件里。
- 含电话、邮箱的原始安全页截图视为敏感来源，只留在盒内只读目录。

## 目录结构

```
vault/
  00-首页.md                 # 索引，不含大图
  README.md                  # 本说明
  accounts/                  # 一账号一篇
  attachments/redacted/      # 已遮盖的展示图（相对路径引用）
  meta/来源追踪.md
  templates/账号模板.md
```

## 如何增量补充（推荐流程）

1. 把新的截图或说明放到新的 `source-import-YYYYMMDD/`（不要覆盖旧批次），并在 `meta/来源追踪.md` 追加一条。
2. 先核对文件名。若用户再次声明「文件名 = Gmail 前缀」，按此补 `@gmail.com`；若文件名不是邮箱前缀，账号先标「未知」，不要猜人名。
3. 只记截图上实际看到的字段。没看到的写「截图未见」，不要填猜测值。
4. **地区必须分栏**：截图显示地区或登录活动地点、用户陈述的 Google 账号所属国家/地区（须标注陈述时间，并注明未经实时核验）、Google Play 账单地区、Apple 商店区、以及最终目标地区，均须分开，绝不混用。用户陈述的所属地区不等于 Play 账单区或付款资料地区。组合目标与单账号已指定目标也要分开；未逐一指定时，不得把当前地区当作最终已指定目标。已指定目标后，仍须与当前现状分栏，不得把目标写成已经改完或已经核验。
5. 在 `accounts/` 用模板新建或更新对应笔记，并回写 `00-首页.md` 的表格。
6. 若有新的无密码联系方式（邮箱、电话）需要长期保存，先在 Vault 联系人里查找再按需更新；不要写入 durable memory，也不要生成密码。
7. 更新盒内副本后，如需本地可看，再把更新过的 `vault/` 文件拷到 Mac Obsidian。这是一次手动拷贝，不是同步。
8. 若用户只要自己看的干净包，重新打包 `vault/` 和 `recommendation.md`，**不要**把 `source-import-*` 或未遮盖原图打进去。

## 字段约定

见 [templates/账号模板.md](templates/账号模板.md)。关键点：

- 「观察日期」是整理日，不是账号实时状态。
- 来源要同时记录文件名和用户对该文件名含义的声明。
- 侧栏里的「AI Pro / AI Ultra / Google One」只记「截图当时可见的菜单项」，不升级成完整订阅结论。

## 图片如何不显得难看

Obsidian 支持把图片放进**默认可折叠的 callout**，首页只保留表格和链接，账号页默认收起示意图：

```markdown
> [!note]- 设置状态示意截图（默认折叠）
> ![说明](../attachments/redacted/example-security-redacted.jpg)
```

官方说明：[Embed files](https://help.obsidian.md/embeds)、[Attachments](https://help.obsidian.md/attachments)、[Callouts（折叠）](https://help.obsidian.md/callouts)。也可用标准 Markdown 相对路径，方便在 Obsidian 之外打开。把附件目录设在库内（例如本库的 `attachments/redacted/`），整个文件夹拷走后图片链接仍然有效。

## 与其他笔记软件的关系

比较结论见 `/workspace/personal-information/recommendation.md`。简要地说：以本 Markdown 库为长期底稿；Obsidian 做本地阅读；NotebookLM / Gemini Notebook 和 FlowUs 如需使用，只能作为这份底稿的**单向导入副本**，不能代替底稿，也不能假定会自动写回。
