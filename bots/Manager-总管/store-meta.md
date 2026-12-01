# Manager · 总管 — store 非秘密元数据

来源：`/home/box/agent-data/agents/2d3ea32a-2f70-4c40-85ff-f071996d9bef/store.db` 的 kv 表（只读打开）。
未写入 `store.db`、`store.db-shm`、`store.db-wal` 本身，也未写入 `transcript_entries` 或聊天记录。
`metadata` 中若含 `blobEncryptionKey` 字段，已整项省略，未写入其值。

## 实际存在的 kv 键

- `metadata`
- `hiddenEntryRepairVersion`
- `unreadState`

## metadata（已省略 blobEncryptionKey）

- `agentId`: 2d3ea32a-2f70-4c40-85ff-f071996d9bef
- `latestRootBlobId`: （空）
- `name`: New Agent
- `mode`: default
- `isRunEverything`: False
- `createdAt`: 1794894693300（2026-11-17 13:51:33 Asia/Shanghai）

## hiddenEntryRepairVersion

1

## unreadState

```json
{
  "lastActivityAt": 0,
  "lastUnreadActivityAt": 0,
  "lastViewedAt": 1796058130933,
  "isManuallyUnread": false,
  "unreadCount": 0
}
```
