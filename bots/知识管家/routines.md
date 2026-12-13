# 知识管家 定时任务

来源：2026-12-14 只读导出（知识管家-2026-12-14.md）。webhook 地址、webhook key、Authorization 不写。

## 二、定时任务（2 个）

### 1. 名称：每周日知识库整理

状态：启用
触发：cron `0 20 * * 0`，时区 Asia/Shanghai，flexible（可提前或延后最多 15 分钟）
完整提示词：

```text
每周日整理用户这一周新增的收藏，写成知识卡片，存入 /workspace/knowledge-base/。这个例行只整理，不做任何同步（同步由记忆管家在周日 21:30 负责）。卡片和汇报一律用简体中文，英文只保留专有名词和原文引用。规则见 /workspace/handoffs/knowledge-base-setup.md，样例深度见 /workspace/knowledge-base/T4-Code.md，已处理的来源记录在 /workspace/knowledge-base/sources.md，先读它避免重复。

1. 用用户的 X 插件只读拉取 X 书签（@CryptTonyZ），找出处理记录里没有的新书签。
2. Chrome「GIthub项目」文件夹（用户 Mac 上 Chrome Default Profile 书签栏）：读 Mac 文件需要用户批准，这一步不在例行里自动做，除非用户另有安排。用户发来或指定的其他新来源也一并处理。
3. 每条新内容写一张卡片，按分类放进对应文件夹，更新总索引 INDEX.md 和处理记录。打开项目/官网核实 star、许可证、价格等，查不到写「未核实」，绝不编造。邀请码、资格绕过、改区低价订阅只记主题和原链接。只读收藏，不增删书签、不发帖、不点赞。不推送仓库，不写 Mac。
4. 有新卡片时，用 WakeParent 向这个对话简短汇报：新增几张、各在什么分类、一两条亮点。没有新内容就什么都不发，安静结束。
```

### 2. 名称：每周日知识库同步

状态：已暂停（同步已改由档案管家负责；系统只允许用户自己删除定时例行）
触发：cron `0 21 * * 0`，时区 Asia/Shanghai，flexible（可提前或延后最多 15 分钟）
完整提示词：

```text
每周日把 /workspace/knowledge-base/ 同步到两个地方。规则：有变化才同步；只增改不删除（目标里有而本地没有的文件保留不动）；不要碰其他仓库或其他文件夹。

1. GitHub 私有仓库 zhangte7000-code/Knowledge：先确认仓库已经存在（用户会自己建空仓库）；不存在就跳过，不要自己建。存在时把知识库内容同步进去，只在有变化时提交，提交信息写明日期和新增/修改的文件数。
2. Mac 本地 Obsidian：目标是用户 Mac（TonydeMacBook Pro）上 /Users/tony/Library/Mobile Documents/iCloud~md~obsidian/Documents/Tony/知识库/，只写这个子文件夹。写 Mac 每次要用户在聊天里批准，所以这一步由这个对话来做：先看本周知识库有没有变化，有变化就用 WakeParent 请这个对话把变化的文件写到 Mac 的这个文件夹（只增改不删，Mac 离线就跳过，下次补上），并附上 GitHub 同步结果。
3. 结果汇报：有同步内容或出问题时，经 WakeParent 回到这个对话简短汇报（GitHub 提交了多少文件、Obsidian 是否需要写入）。两边都没有变化就什么都不发，安静结束。
```
