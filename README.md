# Bot-memory

Grok Bot 个人生活助理团队的私有备份与迁移仓库（zhangte7000-code/Bot-memory，private）。

最近一次准备：2026-12-14 00:07:25 Asia/Shanghai。

## 分工（2026-12-14 更正）

- **本仓库**：各 Bot 的设定、人设、例行、长期记忆、store 非秘密元数据，以及 team/ 总览。
- **Archive 仓库**：知识库与各 Bot 积累的资料（养护手册、笔记、订阅、个人信息元数据、简报正文、工作记录等），按所属 Bot 分目录。
- 仓库里既有的旧 `workspace/` 快照**保留不删**（本次包不更新、不删除该目录）。

## 目录

```
README.md
team/
bots/<Bot名>/   profile.md profile.json settings.json routines.md memory.md store-meta.md
workspace/      （历史快照，保留；新资料改放 Archive）
updates/
```

## 排除

密码、验证码、恢复码、完整卡号、API 密钥、钱包秘密、Cookie、session、token、1Password；webhook URL/key/Authorization；store.db 整库与 blobEncryptionKey。

