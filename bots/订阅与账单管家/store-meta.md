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
