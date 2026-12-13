# 个人信息与账单管家 — store 非秘密元数据

来源：`/home/box/agent-data/agents/522e9976-a4b6-429c-a042-e1ce384b51bf/store.db` 的 kv 表（只读）。
未写入 store.db / shm / wal，也未写入 transcript_entries。
metadata 中 blobEncryptionKey 已省略。

## 实际存在的 kv 键

- `metadata`
- `hiddenEntryRepairVersion`

## 备注

- metadata parse err: JSONDecodeError

## metadata

本次 metadata 未能解析为 JSON；未写入任何疑似密钥字段。


### 附：2026-12-01 快照 metadata（对照）

# 个人信息管家 — store 非秘密元数据

来源：`/home/box/agent-data/agents/522e9976-a4b6-429c-a042-e1ce384b51bf/store.db` 的 kv 表（只读打开）。
未写入 `store.db`、`store.db-shm`、`store.db-wal` 本身，也未写入 `transcript_entries` 或聊天记录。
`metadata` 中若含 `blobEncryptionKey` 字段，已整项省略，未写入其值。

## 实际存在的 kv 键

- `metadata`
- `hiddenEntryRepairVersion`

## metadata（已省略 blobEncryptionKey）

- `agentId`: 522e9976-a4b6-429c-a042-e1ce384b51bf
- `latestRootBlobId`: （空）
- `name`: New Agent
- `mode`: default
- `isRunEverything`: False
- `createdAt`: 1795541188158（2026-11-25 01:26:28 Asia/Shanghai）

## hiddenEntryRepairVersion

1

### 附：订阅与账单管家 2026-12-01 快照 metadata（对照）

# 订阅与账单管家 — store 非秘密元数据

来源：`/home/box/agent-data/agents/a86c6912-83a6-49c9-a95a-1073426e9bc2/store.db` 的 kv 表（只读打开）。
未写入 `store.db`、`store.db-shm`、`store.db-wal` 本身，也未写入 `transcript_entries` 或聊天记录。
`metadata` 中若含 `blobEncryptionKey` 字段，已整项省略，未写入其值。

## 实际存在的 kv 键

- `metadata`

## metadata（已省略 blobEncryptionKey）

- `agentId`: a86c6912-83a6-49c9-a95a-1073426e9bc2
- `latestRootBlobId`: （空）
- `name`: New Agent
- `mode`: default
- `isRunEverything`: False
- `createdAt`: 1796067286055（2026-12-01 03:34:46 Asia/Shanghai）

## 2026-12-14 本地可读性核对

核对时间：2026-12-14 01:09:51 Asia/Shanghai。只读打开 /home/box/agent-data/agents/522e9976-a4b6-429c-a042-e1ce384b51bf/store.db。

- 表：automation_completion_inbox、blobs、kv、transcript_entries。blobs 均为 0 条。
- kv 可见键：metadata、hiddenEntryRepairVersion（Manager 另有 unreadState）。metadata 为 hex 编码 JSON；已解析非秘密字段，未写入 blobEncryptionKey。
- 长期记忆正文不在本地 store.db（无记忆表；blobs 空）。当前正式记忆仍依赖既有导出 / 交接稿；未向各 Bot 重新索取导出，未编造。
- 本地 automations 目录：仅 Manager 存在且为空；其余无 automations 目录。

