# 知识管家 定时任务

来源：对话记录整理（本地 automations 为空；未向该 Bot 索取新导出）。webhook 不写。

## 每周日知识整理

- 是否启用: enabled（2026-12-02 由每日改为每周日）
- schedule / cron: `CRON_TZ=Asia/Shanghai 0 20 * * 0`
- 触发: 每周日约 20:00；用户说「整理」时随时
- 说明: 知识库同步交档案管家；卡片只放 /workspace/knowledge-base/

### 提示词摘要（非平台导出原文）

```text
整理收藏与待入库链接，写成知识库卡片到 /workspace/knowledge-base/，更新 INDEX.md / sources.md。
不要自己推 GitHub 或写 Obsidian。发给用户的消息一律简体中文。
```

完整平台导出提示词：本次读不到。
