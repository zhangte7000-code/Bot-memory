# Bot-memory

Grok Bot 个人生活助理团队的私有备份与迁移仓库（zhangte7000-code/Bot-memory，private）。

最近一次准备：2026-12-14 01:17:00 Asia/Shanghai（清理失效席位 · 用 2026-12-14 只读导出更新 8 个当前目录；**未提交**）。

## 分工（2026-12-14）

- **本仓库**：各 Bot 的设定、人设、例行、长期记忆、store 非秘密元数据，以及 team/ 总览。
- **Archive 仓库**：知识库与各 Bot 积累的资料（养护手册、笔记、订阅、个人信息元数据、简报正文、工作记录等），按所属 Bot 分目录。
- 仓库里既有的旧 workspace/ 快照**保留不删**（本次包不更新、不删除该目录）。

## 本次准备要点

- 8 个当前 Bot 的 memory.md / routines.md 已换成 2026-12-14 只读导出原文。
- 家庭管家：家庭养护手册库显示 26 条，导出读到 25 条；缺 1 条已写明读不到，未补写。
- 三个失效文件夹 bots/个人信息管家、bots/订阅与账单管家、bots/记忆管家：**本次提交先保留**，等核对齐全后再删。本准备树故意不含删除这三目录的指令。
- workspace/：**不要删除**。

## 目录

```
README.md
team/
bots/<Bot名>/   profile.md profile.json settings.json routines.md memory.md store-meta.md
workspace/      （历史快照，保留；本准备包不含）
updates/
```

## 排除

密码、验证码、恢复码、完整卡号、API 密钥、钱包秘密、Cookie、session、token、1Password 密码库内容；webhook URL/key/Authorization；store.db 整库与 blobEncryptionKey。
「1Password」作为服务名出现不等于密码库内容。
