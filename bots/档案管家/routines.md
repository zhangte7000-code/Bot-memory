# 档案管家 定时任务

来源：2026-12-14 只读导出（档案管家-2026-12-14.md）。webhook 地址、webhook key、Authorization 不写。

## 定时任务（1）

- 名称：团队数据每周同步
- id：automation-1796202501654
- 是否启用：启用
- 触发：每周日约 21:30 Asia/Shanghai，cron `CRON_TZ=Asia/Shanghai 30 21 * * 0`，flexible，可提前或延后 15 分钟
- 投递：本 Bot 与用户的聊天
- 完整提示词：

```text
每周日晚把团队在共享电脑 /workspace 下积累的资料同步一次（用户 2026-12-02 确认的方案）。先读 /workspace/sync-state/SYNC-PROCEDURE.md，按里面的流程和脚本做；那份文件以外的规则以下面为准。

1. Obsidian（Mac「TonydeMacBook Pro」上的库 /Users/tony/Library/Mobile Documents/iCloud~md~obsidian/Documents/Tony/）：知识库/ ← /workspace/knowledge-base；家庭/养护手册/ ← /workspace/household-care-manual（含说明书原件）；家庭/装修预算/ ← /workspace/renovation-budget；工作/笔记/ ← /workspace/notes；订阅与账单/ ← /workspace/subscriptions；个人信息/ ← /workspace/personal-information 的当前 vault（跳过 vault-backup-*、zip、_checksums-*、source-import 等归档快照）。
2. GitHub：只把知识库同步进私有仓库 zhangte7000-code/Archive，用 cloud agent 提交，不在共享电脑 clone；提交后核对仓库里文件确实在。
3. 规则：只同步与上次清单相比新增或修改的文件，只增改不删（来源已删除的文件列出来让用户决定）；没有变化就不写 Mac、不提交。每次先扫描待同步文件，含密码、验证码、恢复码、完整卡号、API 密钥、token、cookie 或 1Password 内容的整份跳过，只记路径不记值。写 Mac 的操作会弹审批卡，由用户在聊天里点；Mac 不在线或卡片没被批准就跳过，下次补。不改其他 Bot 的资料，只读。
4. 每次在 /workspace/sync-state/ 记日志（时间用 Asia/Shanghai）并更新清单。

结果在这个聊天里用三行以内中文告诉用户：同步了哪些、跳过了什么、有什么需要他决定；没有任何变化时什么都不发。
```
