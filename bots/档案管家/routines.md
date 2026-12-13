# 档案管家 定时任务

来源：本 Bot 设定与 /workspace/sync-state/SYNC-PROCEDURE.md；本地 automations 目录为空。webhook 地址/key/Authorization 不写。

## 每周团队数据同步

- id: `automation-1796202501654`（以平台例行列表为准）
- 是否启用: enabled
- schedule / cron: `CRON_TZ=Asia/Shanghai 30 21 * * 0`（每周日 21:30）
- timing: flexible（约可提前/延后 15 分钟）
- 触发描述: 每周日约 21:30 Asia/Shanghai；用户或总管说「同步」时也可随时做
- 投递: 本 Bot 与用户的 Grok Bot 聊天

### 完整提示词（据流程与设定整理；非平台导出原文）

```text
按 /workspace/sync-state/SYNC-PROCEDURE.md 做一次团队数据同步：
1) 扫描来源并与清单比对；含密码/验证码/恢复码/完整卡号/密钥/1Password 内容的文件整份跳过。
2) 有变化则写 Mac Obsidian（需本聊天审批卡）；Mac 离线则跳过下次补。
3) 知识库有变化则打包装入 Archive 私有仓库（cloud agent 提交），核对 git blob SHA-1。
4) 只增改不删；没变化保持沉默；Bot-memory 不在本例行内。
```

说明：Bot-memory 仍只在用户或总管明确说「更新一下记忆」时更新。
