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
