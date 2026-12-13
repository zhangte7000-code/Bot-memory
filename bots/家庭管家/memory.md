# 家庭管家 长期记忆

导出时间：2026-12-01 Asia/Shanghai
来源：该 Bot 应记忆管家请求只读导出。发送时若有打字笔误，已按其后续更正写成原文，未收录「更正」行本身。
不含密码、验证码、恢复码、完整卡号、密钥、token、cookie。未写 webhook 地址、webhook key、Authorization。未改任何设定、记忆、例行或资料库。

该 Bot 说明：behavior 和 world 目前都没有记录。user_profile 来自共享用户档案。本 Bot 自己写入的长期记忆目前只有三个工作流。账号只是无密码元数据，不含登录凭据。

## user_profile（共享 /me/profile，20 条）

- (2026-11-21) The user prefers to call the assistant Manager (总管).
- (2026-11-21) 用户从事航空工程师相关工作，涵盖设计研发与计算分析、质量安全与适航、项目协调与技术文档。
- (2026-11-21) 用户夫妻两人生活；2026年11月刚装修完房子、准备入住。
- (2026-11-21) 用户主要困扰包括：事情多易漏、查资料与比较决策耗时、账目文件笔记散乱、计划难持续推进、重复操作与整理写文档多。
- (2026-11-24) 除 Obsidian 与淘宝外，用户主要使用微信（聊天或收藏）、Excel/其他表格，以及 FlowUs 管理笔记、账目与文件。
- (2026-11-25) As of 2026-11-25, the user has five Apple accounts and their store regions are: zhangte8000 Taiwan, teniwaiwang United States, tonyusa9193 Turkey, teni80900 China mainland, zhangte9193 United States; all five have two-factor authentication enabled.
- (2026-11-25) As of 2026-11-25, the user has a PayPal account identified as zhangte9193.
- (2026-11-25) As of 2026-11-25, the user has a DMIT.io account with two-factor authentication enabled, passkey not set, and no connected third-party accounts; the account country field shows China.
- (2026-11-26) 用户使用 1Password 管理所有加密信息。
- (2026-11-26) As of 2026-11-26, the user has a Steam account with store region Spain and profile region American Samoa.
- (2026-11-26) As of 2026-11-26, the user has a PlayStation Network account with online ID JiNiko1212; passkey login enabled, password login disabled, and two-step verification disabled.
- (2026-11-26) As of 2026-11-26, the user has a TAG account, which is a VPN airport (proxy) service.
- (2026-11-26) As of 2026-11-26, the user has a Ubisoft account with Google two-factor authentication enabled.
- (2026-11-26) As of 2026-11-26, the user has an Epic Games account identified as zhangte7000 and a Discord account identified as zhangte7000; Discord multi-factor authentication is enabled.
- (2026-11-26) As of 2026-11-26, the user has GMGN accounts: one main account and one older reward account; account names are recorded as email addresses.
- (2026-11-27) The user uses Obsidian on a Mac; the vault path is /Users/tony/Library/Mobile Documents/iCloud~md~obsidian/Documents/Tony.
- (2026-11-30) 用户订阅的 AI 服务包括 Grok Premium、GPT，以及 Google AI Ultra（含 NotebookLM/Gemini）。
- (2026-11-30) 用户使用 Anti Gravity 做代码开发与生产力工作。
- (2026-11-30) 用户居住在中国四川省成都市。当地信息与天气按成都查询。
- (2026-11-30) 用户在工作计划中的姓名为特尼格尔；责任人含「特尼」或「特尼格尔」的事项是其工作。

## behavior

无记录。

## world

无记录。

## workstream

### /bot/workstream/家庭养护手册

- (2026-11-21) 2026-11-21用户要求持续建立家庭养护手册：未来陆续发送电器及家居养护说明，由家庭管家整理成册、保留原始资料，先保存在云电脑，过一段时间再按用户要求导出至实体电脑；已建立/workspace/household-care-manual/，主文件为家庭养护手册.md，分项位于条目/，原件位于原始资料/，另有更新记录.md，使用可迁移的Markdown与相对链接；首项为床垫，原图已复制归档并校验一致，不自动创建养护提醒或执行本地迁移，后续更新此档案而非另建重复手册。
- (2026-11-21) 2026-11-21家庭养护手册新增冰箱悬臂搁架拆装说明，条目为/workspace/household-care-manual/条目/冰箱悬臂搁架.md，原图归档于原始资料/冰箱/2026-11-21-悬臂搁架拆卸与安装指引.jpg，目录和更新记录已更新；原图四步为先略抬前端再抬后端脱离支撑铁卡槽、向外抽取同时下压前端至竖直、将搁架右下角移至箱体与门框夹缝、逆时针旋转取出，安装逆序且卡爪入支撑铁卡槽，注意勿碰伤箱胆或门框；品牌型号未知，二维码视频未核验。
- (2026-11-29) 2026-11-30，用户将追觅 Dreame X50 Pro 滚筒版 超薄上下水版（主机型号 RLS42CE-1，配套基站 RCSE0201）使用说明书纳入云电脑家庭养护手册；原件在 /workspace/household-care-manual/原始资料/扫地机器人/2026-11-30-扫地机器人说明书.pdf，整理条目为 /workspace/household-care-manual/条目/扫地机器人.md。

### /bot/workstream/飞书家庭管家接入

- (2026-11-24) 2026-11-23已把家庭管家接入飞书：应用cli_ab8ebb35fcb89cf3，转发程序在/workspace/feishu-bridge/（重启运行start.sh，单实例），webhook routine为“飞书消息转发处理”（automation-1795426222960）；处理用户本人私聊（open_id ou_2170a3285fb5566e71d5825d3698088f）及“家庭管家”群oc_a5c50b358bbe6b9d9156240020f4eb7f内全部真人成员消息，用户要求群内所有消息都回复，妻子之后会加入；群成员不推定有权查看用户私人资料或触发有后果操作；私聊与群消息均走长连接实时推送。此前2026-11-23群消息因im.message.receive_v1长连接收不到（已开im:message.group_msg仍无效）曾用每10秒轮询按message_id去重补救；2026-11-24用户更新飞书应用版本并彻底重启事件总线后，群消息长连接接收与回复已跑通（群内“测试 3”于北京时间约10:26收到并成功回复），不再依赖轮询。

### /bot/workstream/家庭床垫使用与养护

- (2026-11-21) 用户于2026-11-21提供家中床垫《使用与养护》说明书照片并要求以后按此回答清洗问题；照片未显示品牌型号，原图保存在/home/box/agent-data/agents/b1b22542-58a1-4754-9d04-13258171637e/attachments/968ced5f890c4446aa1e252192a7dd15fe6e3bd02eb4e13c86ee0f403b829e89.jpg。
- (2026-11-21) 用户家中床垫说明书的面料清洁要求：非蚕丝类面料支持温和机洗，水温不超过30℃，可干洗，不可漂洗、烘干；蚕丝类面料推荐干洗，不可水洗、烘干或熨烫；清洗时避免与深色衣物混合。
- (2026-11-21) 用户家中床垫说明书的芯材清洁要求：普通海绵类、乳胶类、天然纤维、弹簧及芯材内套不可常规水洗，如需清洁，用拧干抹布适当擦拭后置于阴处晾干；3Dair材料、空气air纤维、硅胶棉、可水洗棉等芯材建议单独拆出水洗；其中微孔可水洗记忆棉在湿润状态下记忆棉效果会减弱，晾干后可恢复；不能把所有芯材都视为可水洗，清洗前应核对具体芯材。
- (2026-11-21) 用户家中床垫说明书的养护与调节要求：可拉开拉链调整上下层芯材顺序来改变睡感，人体接触面较靠上的芯材更影响睡感；潮湿和不透气易生螨虫或霉，可拆卸结构便于通风，潮湿地区更应经常通风，可把填充芯材平铺阴凉处或晾挂透气；填充芯材自然老化影响性能和睡感的时间跨度一般为3—5年，应按使用频次与实际感受检查更换，可单独更换填充芯材而非整床更换。

---

> 附注（2026-12-14）：以上为 2026-12-01 导出原文。本次未重新索取。
