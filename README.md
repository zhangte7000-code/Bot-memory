# Bot-memory

这是 Grok Bot 个人生活助理团队的私有备份与迁移仓库（GitHub：`zhangte7000-code/Bot-memory`，private）。

用途：把各 Bot 的设定、长期记忆，以及共享电脑上的资料库，按最大尺度保存为 Markdown 与资料快照，便于日后迁到其他软件或重建团队。本仓库不保存密码、验证码、恢复码、完整卡号、API 密钥、钱包秘密、登录 Cookie / session / token，以及密码库（1Password）内容。

最近一次更新：2026-12-01 17:45:56 Asia/Shanghai（第一份全量快照）。详见 `updates/2026-12-01-全量快照.md`。

## 目录结构

```
README.md
team/                          团队总览、交接规则、用户已定的长期规则、共享用户档案
bots/<Bot名>/
  profile.md                   名字、title、完整人设，以及 Bot id
  profile.json                 源文件原样备份
  settings.json                源文件原样备份
  routines.md                  定时任务；无任务则写「无定时任务」
  memory.md                    该 Bot 的长期记忆（读不到则注明）
  store-meta.md                store.db kv 中的非秘密元数据
workspace/
  household-care-manual/       家庭说明书与养护手册
  notes/                       笔记资料
  renovation-budget/           装修预算
  subscriptions/               订阅体检
  personal-information/
    vault/                     不含密码的账号元数据主库
    vault-backup-*/            主库历史快照
  feishu-bridge/               仅说明与目录结构（不含源码与登录态）
updates/                       每次更新日志
```

Bot 目录名与 id：

| 目录 | 显示名 | id |
| --- | --- | --- |
| bots/Manager-总管 | Manager · 总管 | 2d3ea32a-2f70-4c40-85ff-f071996d9bef |
| bots/日程待办管家 | 日程待办管家 | 019e9c6e-f414-405b-b1f5-6ea81137ef9e |
| bots/简报管家 | 简报管家 | 4e77e4b6-4163-4338-bf2f-152637a430f5 |
| bots/个人信息管家 | 个人信息管家 | 522e9976-a4b6-429c-a042-e1ce384b51bf |
| bots/订阅与账单管家 | 订阅与账单管家 | a86c6912-83a6-49c9-a95a-1073426e9bc2 |
| bots/家庭管家 | 家庭管家 | b1b22542-58a1-4754-9d04-13258171637e |
| bots/工作助理 | 工作助理 | bcf496d5-88c6-410d-b11c-d2f9b9416164 |
| bots/记忆管家 | 记忆管家 | 45ece007-9a78-4a8b-8532-75b75c45915d |

## 排除规则

以下内容故意不写入本仓库（只记路径，不写秘密值）：

- 1Password 及任何密码库内容；密码、验证码、恢复码、完整卡号、API 密钥、钱包秘密、登录 Cookie、session、token。
- `/home/box/agent-data` 下的 `box-secrets.json`、`host-secrets.json`、`chrome-cookie-*.json`、`teach-queue-key.json`、`gateway.json` 等密钥文件。
- 各 Bot 的 `store.db` / `store.db-shm` / `store.db-wal` 整库，以及其中的 `blobEncryptionKey` 字段；不写入 `transcript_entries` 或聊天记录。
- 飞书转发程序的登录态与运行态：`auth-qrcode.png`、`logs/auth-*`、token / cookie / session、`state/`、`sent/`、`inbound_queue`、`outbox`、`bridge.lock`、`dedupe.sqlite3`，以及可能内嵌凭证的源码与备份。
- `/workspace/personal-information/` 下除 `vault/` 与 `vault-backup-*` 以外的内容：`_checksums-*`、zip 包、`obsidian-export*`、`source-import*`、`_briefs`、`MANIFEST.json`、`recommendation.md`。
- `/workspace/apple-account-signin.png`。
- `.env` 文件；经密钥扫描判定含有真实秘密值的整份文件（不打码后保留）。

账号元数据中的邮箱、用户名等标识符可以保留。写「密码存在 1Password / 不记录密码」这类政策语句可以保留。

提交或打包前会再扫描一遍待写文本，有真实秘密值的文件整份跳过，并在 `updates/` 日志中只记录路径。
