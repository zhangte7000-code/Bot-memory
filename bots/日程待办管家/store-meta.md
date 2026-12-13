# 日程待办管家 — store 非秘密元数据

来源：`/home/box/agent-data/agents/019e9c6e-f414-405b-b1f5-6ea81137ef9e/store.db` 的 kv 表（只读）。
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

# 日程待办管家 — store 非秘密元数据

来源：`/home/box/agent-data/agents/019e9c6e-f414-405b-b1f5-6ea81137ef9e/store.db` 的 kv 表（只读打开）。
未写入 `store.db`、`store.db-shm`、`store.db-wal` 本身，也未写入 `transcript_entries` 或聊天记录。
`metadata` 中若含 `blobEncryptionKey` 字段，已整项省略，未写入其值。

## 实际存在的 kv 键

- `metadata`

## metadata（已省略 blobEncryptionKey）

- `agentId`: 019e9c6e-f414-405b-b1f5-6ea81137ef9e
- `latestRootBlobId`: （空）
- `name`: New Agent
- `mode`: default
- `isRunEverything`: False
- `createdAt`: 1796067286045（2026-12-01 03:34:46 Asia/Shanghai）
