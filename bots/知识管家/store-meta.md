# 知识管家 — store 非秘密元数据

来源：`/home/box/agent-data/agents/5e04be2d-f52e-4253-bc10-e2e316dea8f4/store.db` 的 kv 表（只读）。
未写入 store.db / shm / wal，也未写入 transcript_entries。
metadata 中 blobEncryptionKey 已省略。

## 实际存在的 kv 键

- `metadata`
- `hiddenEntryRepairVersion`

## 备注

- metadata parse err: JSONDecodeError

## metadata

本次 metadata 未能解析为 JSON；未写入任何疑似密钥字段。
