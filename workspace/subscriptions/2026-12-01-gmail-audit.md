# Gmail 订阅与收件箱只读体检报告

- **检查日期：** 2026-12-01
- **时区：** Asia/Shanghai（UTC+8）。下文日期时间凡未另标时区的，均为 Asia/Shanghai。邮件原文里的 PST、GMT-8、UTC 等已换算或同时注明。
- **范围与方法：** 只读检查已接通的 7 个独立 Gmail 账户。未退订、未删除、未改标签、未创建或修改过滤、未移动邮件、未点击退订链接。Finance 接入器（user-Finance-xai）当时为未鉴权状态，本报告仅依据邮件，不以财务账户对账。
- **敏感信息：** 不含密码、验证码或完整卡号；若邮件只露出卡号末 4 位，才予以摘录。一次性礼品卡/点卡卡密未写入本报告。
- **计数方法：** 体量数字来自 Gmail `search_emails`（`idsOnly`，每页最多 500）。近 90 天各类查询返回数均低于 500 且无下一页，故为该查询下的完整消息数，不是抽样估算。`resultSizeEstimate` 与实返条数一致。发件人排行：先对各账户近 90 天邮件取信封（至少前 50 封，小邮箱基本覆盖全部），再用 `from:` 查询做精确计数。近 12 个月未做全量逐封清点；更早的订阅线索若出现在检索中，已在订阅部分单独说明。
- **邮件来源标识：** 下列 Message ID 可在对应 Gmail 账户中定位该封邮件（需先切换到该账户）。不提供可能串到错误账户的通用链接。

---

## 账户 1：zhangte7000@gmail.com

- 命名空间：`user-Gmail`
- 账户规模（此前 get_me）：6633 封 / 6550 线程

### 1. 订阅清单

#### 在续（有收据来源）

| 服务 | 套餐 | 价格 | 下次扣费日 | 自动续 | 来源 |
| --- | --- | --- | --- | --- | --- |
| X Subscription / Grok xAI（同一笔订阅的两封邮件） | Premium（月付） | 本期已付 **USD $15.00**；正文写明下期起为 **USD $30.00/月** | **2026-12-17**（须在 2026-12-16 前取消才不会扣 $30） | 是 | 见下 |

**来源 A（欢迎函/发票说明）**

- 发件人：X Subscription `<noreply@x.ai>`
- 主题：Welcome to The X Subscription
- 邮件日期：2026-11-17 13:50（来源 UTC `2026-11-17T05:50:33Z`）
- Message ID：`1a1e80e9d1c5623d`
- 正文要点：Plan Premium；Invoice date Nov 17, 2026；Invoice reference 978FAA3C91；Billing period Nov 17, 2026 – Dec 17, 2026；Amount charged 15.00 USD；“Your monthly X Subscription automatically renews on Dec 17, 2026 for 30.00 USD monthly unless you cancel by Dec 16, 2026.”

**来源 B（Stripe 收据）**

- 发件人：Grok xAI `<receipts+acct_1PksddHJohyvID2c@stripe.com>`
- 主题：Your Grok xAI receipt [#1179-2145]
- 邮件日期：2026-11-17 13:50（来源 UTC `2026-11-17T05:50:32Z`）
- Message ID：`1a1e80e99fd4faec`
- 正文要点：Amount paid $15.00；Date paid November 16, 2026 at 9:50:28 PM PST（合 2026-11-17 13:50 Asia/Shanghai）。该收据未重复写出下期 $30 与自动续条款，下期条款以欢迎函为准。

#### 已结束或未在本邮箱见到成功续费（有来源，不计入在续合计）

| 服务 | 状态 | 价格 | 说明与来源 |
| --- | --- | --- | --- |
| Google AI Pro（由 Jio 提供，5 TB） | **已到期** | 本邮箱未见付款金额 | 欢迎函：Google One `<googleone-noreply@google.com>`，主题「张，欢迎使用 Google AI Pro」，2026-09-06，ID `1a077aded8ce8ebd`（正文几乎为页脚，无价格）。到期通知：同一发件人，主题「张，您的 Google AI Pro 方案已到期」，2026-11-25 09:49（UTC `2026-11-25T01:49:42Z`），ID `1a21064f8ff2519e`。正文写明「由 Jio 提供的 Google AI Pro (5 TB) 方案已到期」。 |
| ChatGPT Pro 100 / ChatGPT Plus | **至少 Pro 100 已取消**；本邮箱**无付款收据**，价格不能从本箱确认 | 不确定（本箱无收据） | 2026-07-21 ChatGPT `<noreply@email.openai.com>` 主题「Welcome to ChatGPT Plus」，ID `19f824378e735a39`（欢迎函，未见金额）。2026-11-02 OpenAI `<noreply@tm.openai.com>` 主题「我们希望了解你为何取消 ChatGPT Pro 100 订阅」，ID `1a19b600d5b8b8e5`（取消后问卷，不是账单）。本箱近 2 年 `from:(openai.com OR stripe.com)` 检索未见 OpenAI/ChatGPT 付款收据。与 teniwaiwang@ 邮箱中的 Apple ChatGPT 记录可能相关，见跨账户汇总。 |
| RioLU.443 精灵学院（VPN/机场类服务） | **不确定是否仍有效** | **不确定**（邮件未写价格） | 到期通知：`RioLU.443 精靈學院 <noreply@notify.riolu.work>`，主题「在 RioLU.443 精靈學院 的服务即将到期」，2026-11-03 13:15（UTC `2026-11-03T05:15:54Z`），ID `1a19fd5e0821fe5f`。正文只写「你的服务将在24小时内到期……请尽快续费」，无套餐、无价格。此后 2026-11-28 同一域名发来线路恢复/客户端更换通知（ID `1a220305b3b93ec7`），不能证明已经续费。本箱未找到该服务的付款收据。 |
| WgetCloud（流量包） | **很可能已停** | 邮件只写 280GB 流量，**未写价格** | `WgetCloud <cod@wgetcloud.email>`，多封「WgetCloud-流量重置」，订单号 W2310031014ADTV。最近一封 2024-08-28，ID `19199b923f06f88f`，正文「下次重置时间：无」。更早几封（2024-04 至 2024-07）曾写下次重置日。2024-08 之后未见新邮件，不按在续订阅计。 |

#### 一次性订单（不算订阅）

近 2 年 `category:purchases` 在排除 GMGN 后共 14 封，其中一次性购买包括：Pockyt 礼品卡到账、SEAGM 礼品卡订单（如 2026-11-14 两笔支付摘要，金额分别 ¥280.06、¥14.07，发件人 `donotreply@mail.seagm.com`）、16688 发卡订单（2026-11-17，实付 ¥28.78）。这些不是自动续费订阅，不列入订阅合计。GMGN「充值成功」为交易充值，不是订阅。2016 年旧 Apple 收据（小额 App 购买）也不计入当前订阅。

#### 本箱检索过但未见订阅收据的服务

Steam、PlayStation、DMIT.io、Epic Games（仅有登录/密码/政策邮件，无购买或订阅收据）、Cursor（仅 2026-11-23「检测到未识别设备」，无账单）、Adobe、Spotify、Netflix、PayPal 付款收据：均未在本箱近 2 年检索中见到订阅/收据邮件。

### 2. 收件箱体检

近 90 天（约 2026-09-02 起）完整计数：

| 类别 | 封数 |
| --- | --- |
| 全部邮件 | 300 |
| category:updates | 220 |
| category:promotions | 31 |
| 其余（主收件箱/社交/论坛等，差减） | 约 49 |

账户历史总量 6633 封，远大于近 90 天 300 封，说明大量旧邮件仍留在箱中，但本报告发件人排行以近 90 天为准。

**近 90 天主要发件人（精确 `from:` 计数或前 50 封信封中的突出项）：**

| 发件域/地址 | 近 90 天封数 | 类型与建议 |
| --- | --- | --- |
| `gmgn.ai` | 31 | 以「充值成功」为主，兼有推广。若仍在使用该服务，建议**保留**交易通知；推广信可之后再考虑退订或过滤。 |
| `accounts.google.com` | 37 | 安全提醒（含与其他账户相关的安全通知）。**建议保留**。 |
| `openai.com` | 13 | 多为产品/功能介绍，另有登录与取消问卷。产品宣传**可考虑退订**；登录/安全类**保留**。 |
| Ubisoft、EA、Discord、Twitch、TradingView 登录/安全 | 前 50 封中 Ubisoft 7、EA 4、Discord/Twitch 若干 | 账户与安全通知，**建议保留**。TradingView 另有促销（如 Cyber Monday），促销可退订、登录提醒保留。 |
| Facebook、Tumblr、beehiiv（FOMO）、OpenRouter 欢迎/营销 | 各 1–3 封量级 | 社交通知或营销。好友推荐、Tumblr、beehiiv 等**可考虑退订**；不影响账单。 |
| Anthropic 账户通知 | 2（含访问暂停/审核决定） | 账户通知，**建议保留**。 |
| RioLU / 精灵学院 | 近 90 天 2 封业务通知（另 1 封为验证码，此处不摘录内容） | 服务状态通知，在确认是否仍使用前**建议保留**。 |

**整理建议（仅建议，尚未执行）：** 本箱近 90 天广告分类并不大（31 封），更大噪音在更新类与营销通讯。优先可退订的是 OpenAI 产品通讯、TradingView 促销、beehiiv、Tumblr、Facebook 推荐。不要退订 Google 安全提醒、游戏/Discord 安全通知、Stripe/x.ai 收据。历史 6000+ 封旧邮件如需减负，可之后按发件人设标签或归档，而不是删除账单线索。

---

## 账户 2：zhangte9193@gmail.com

- 命名空间：`user-Gmail--zhangte9193-gmail-com`
- 账户规模：1576 封 / 1497 线程

### 1. 订阅清单

**未发现可确认的在续付费订阅。** 近 2 年 `category:purchases` 在排除 GMGN 后剩 10 封，均为交易所/钱包类通知，不是订阅收据。

| 项目 | 结论 | 来源 |
| --- | --- | --- |
| PayPal 账户 | 2026-11-25 起开通并绑卡、完成验证，**未见任何 PayPal 付款或自动扣费收据**，不能当成订阅 | 例如 `service@intl.paypal.com`，主题「欢迎您使用PayPal」（2026-11-25，ID `1a210cd1c32c0f7f`）、「特尼格尔，您已将卡添加到您的PayPal账户」（2026-11-27，ID `1a21ba513789e12b`）等 |
| Apple 账户 | 2026-11-25 前后新验证/审核，有 App Store 欢迎函与 **Apple Music 1 个月免费** 推销，**未见付费订阅收据** | Apple 账户审核已完成（2026-11-28）；`Apple Music <applemusic@insideapple.apple.com>`「For you: 1 free month of Apple Music」（2026-11-26）。免费优惠不等于已开通付费订阅。 |
| Bybit / OKX / Binance / GMGN | 交易、登录、充值/提现或营销，**不是订阅** | 例：Bybit 卡申请获批（2026-11-29，ID `1a228dfaf43e5167`）；币安支付明细 2026-09-04（ID `1a06d64ec1c56b8c`）等 |

对 stripe、x.ai、openai、steam、dmit、cursor、PlayStation、Adobe、Spotify、Netflix、Google Play/One 账单发件人的近 2 年检索，未发现订阅收据。

### 2. 收件箱体检

近 90 天完整计数：全部 125 封；updates 50；promotions 36。

**近 90 天主要发件人（精确计数）：**

| 发件域 | 封数 | 建议 |
| --- | --- | --- |
| `gmgn.ai` | 41 | 含充值成功与促销（如「送您50U体验永续合约」）。交易通知**保留**；促销**可考虑退订**。 |
| `binance.com` | 40 | 登录/提现/充值等安全与资金通知为主，兼有「邀请叠叠乐」类营销。资金与登录**必须保留**；邀请/营销可退订。 |
| `bybit.com` | 10 | 账户与登录通知**保留**；`marketing@mail.bybit.com`（如领奖推销）**可考虑退订**。 |
| `okx.com` | 8 | 安全与提币保护等，**建议保留**。 |
| `paypal.com` | 约 6（由合计差减，量级与绑卡欢迎函一致） | 账户通知，**建议保留**。 |

**整理建议：** 本箱没有需要立即处理的付费订阅。整理重点是交易所营销信（Bybit marketing、币安邀请、GMGN 促销）与 Apple Music 免费试用广告。不要退订登录、提现、充值、PayPal 账户邮件。

---

## 账户 3：teni80900@gmail.com

- 命名空间：`user-Gmail--teni80900-gmail-com`
- 账户规模：2460 封 / 2299 线程

### 1. 订阅清单

#### 在续（有收据来源）

**（1）iCloud+ 200 GB，月付 ¥21.00**

- 套餐：包含 200 GB 储存空间的 iCloud+（月度）
- 价格：¥21.00/月（小计 ¥19.81 + 增值税 6% ¥1.19）
- 下次扣费日：2026-12-26
- 自动续：是（正文：「自2026年12月26日起，你的订阅将以 ¥21.00/月的价格自动续期，直到取消为止。」）
- 邮箱：teni80900@gmail.com
- 来源：云上贵州 `<no_reply@icloud.gzdata.com.cn>`，主题「iCloud+ 订阅发票」，2026-11-26 00:42（UTC `2026-11-25T16:42:11Z`），Message ID `1a213c5ec2f828a9`。订单号 MVL9QQYYF8。付款方式为支付宝（地址已掩码，不在此展开）。同主题月度发票在 10-25、09-25、08-25 等日期也有，模式稳定。

**（2）哔哩哔哩「高档充电P8-1连续包月」，¥10.00/月**

- 下次扣费日：2026-12-21
- 自动续：是（续期通知：「自2026年11月20日起，你的订阅将以 ¥10.00/月的价格自动续期。」收据写明「2026年12月21日续期」。）
- 来源 A：Apple `<no_reply@email.apple.com>`，主题「Apple 提供的收据」，2026-11-21 05:11（UTC `2026-11-20T21:11:00Z`），ID `1a1facc601479379`，订单号 MVL9QH7V5Q，金额 ¥10.00。
- 来源 B：同一发件人，主题「你的订阅续期」，2026-11-15 11:02（UTC `2026-11-15T03:02:53Z`），ID `1a1dd286304f28eb`。

说明：2026-10 还曾同时存在「高档充电P9-1连续包月」¥15.00（10-06 确认订阅 ID `1a111cbd02bc9559`；10-07 收据 ID `1a11829aae0b2124`）。2026-10-22 到期通知（ID `1a16312ca5c3d3d6`）写明 P9-1「将于11月6日到期」，之后未见 P9-1 新收据。当前在续的是 P8-1，不把已到期的 P9-1 计入合计。10 月一度可能两档并存，属历史重复，现已结束。

**（3）1Password: Password Manager，个人按月订阅，¥38.00/月**

- 下次扣费日：2026-12-08
- 自动续：是（Apple「你的订阅续期」模板 + 收据写明「2026年12月08日续期」）
- 来源 A：Apple `<no_reply@email.apple.com>`，主题「Apple 提供的收据」，2026-11-08 22:09（UTC `2026-11-08T14:09:06Z`），ID `1a1bb7dce8b28cc1`，订单号 MVL9NX6B53，¥38.00。
- 来源 B：同一发件人，主题「你的订阅续期」，写明 1Password 个人订阅 ¥38.00/月，2026-11-02，ID `1a19c49c946dd561`。8 月、9 月、10 月同期亦有续期通知与收据，模式稳定。

#### 已取消、不在扣费（有来源）

**Google AI Plus (400 GB) / Google One 试用——已取消**

- 2026-11-27 开通试用，试用期至 2026-12-27；若未取消则将按 **USD $4.99/月** 自动扣费。付款方式摘录：Visa 末四位 7835。订单号 SOP.3313-7749-9157-29476。
- 来源：Google Play `<googleplay-noreply@google.com>`，主题「您的Google Play订单收据(2026年11月27日)」，2026-11-28 13:10（UTC `2026-11-28T05:10:01Z`），ID `1a2208f73f5f857b`。试用当日收费 $0.00。
- 随后已取消：同一发件人，主题「系统将取消您订阅的“Google One”」，2026-11-28 13:12（UTC `2026-11-28T05:12:39Z`），ID `1a22091dbcceeb5c`，正文「系统将于 2026年12月27日取消……」。Google One `<googleone-noreply@google.com>` 主题「您已取消 Google AI Plus 方案」，同日 ID `1a220c8d2bf5e2dc`（正文几乎为页脚；主题与取消函一致）。**不应再计入 $4.99 月付合计。**

#### 一次性购买（不算订阅）

- 喜马拉雅「会员促销套餐」App 内购买，¥158.00，2026-11-06 收据（邮件 2026-11-05/06，ID `1a1adc1cbc77bde2`）。收据标注「App 内购买项目」，**无续期日**，按一次性计。
- 英雄联盟手游点券：2026-09-23 ¥78.00（ID `1a0cfb2eb3cc1385`）、2026-09-29 ¥328.00（ID `1a0ed078e73557d1`），均为一次性内购。

近一年 Apple 收据/续期邮件呈稳定月周期（约每月 8 日 1Password、20 日哔哩、25 日 iCloud），未见尚未列入的第三种在续 Apple 订阅；9 月另两笔为游戏点券。

### 2. 收件箱体检

近 90 天完整计数：全部 143 封；updates 140；promotions **仅 1 封**。本箱营销很少，更新/通知类占绝对多数。

**近 90 天主要发件人：**

| 发件人 | 封数 | 建议 |
| --- | --- | --- |
| 招商银行 `ccsvc@message.cmbchina.com`（多为「每日信用管家」）及同域其他地址 | **95**（`from:cmbchina.com`） | **账单/账户通知，建议保留。** 若觉得过频，应在招商银行 App 里关闭「每日信用管家」，不要用邮箱退订以免漏掉账单或风控通知。另有利率优惠券等少量营销，可与日更通知区分处理。 |
| Apple / 云上贵州（`from:(apple.com OR icloud.gzdata.com.cn)`） | 35（其中 `insideapple.apple.com` 开发者通讯 **9**） | 收据、续期、iCloud 发票：**保留**。`developer@insideapple.apple.com` 活动/「开发者你好」类通讯**可考虑退订或之后过滤**，不影响订阅管理。 |
| 浦发银行 `estmtservice@eb.spdb.com.cn` | 前 50 封中可见信用卡电子账单 | **建议保留**。 |
| Google 账户安全、Google Play/One 账单 | 若干 | **建议保留**。 |
| 1Password `hello@1password.com` 登录警报 | 有 | **建议保留**。 |

**整理建议：** 近 90 天最大体量是招行每日信用管家（95/143）。不要退订银行与 Apple 收据。可退订的主要是 Apple Developer 通讯（9 封/90 天）。本箱 promotions 几乎为空，不必按广告分类批量清理。

---

## 账户 4：teniwaiwang@gmail.com

- 命名空间：`user-Gmail--teniwaiwang-gmail-com`
- 账户规模：533 封 / 526 线程

### 1. 订阅清单

#### 在续（有收据来源）

**（1）Google AI Pro (5 TB)，年付 USD $99.99**

- 下次扣费日：2027-11-26（收据写明「2027年11月26日续期」）
- 自动续：收据以「续期」表述，视为会续；正文未出现「直到取消为止」完整句，若需 100% 确认可在 Apple 订阅页核对。
- 来源：Apple `<no_reply@email.apple.com>`，主题「Apple 提供的收据」，2026-11-26，ID `1a2183bd6e13e74e`，订单号 MM64GDQ14T，金额 $99.99。付款显示为账户余额。

**（2）Google AI Plus，月付（优惠期 USD $1.29，之后 USD $4.99）**

- 2026-11-26 确认：前 3 个月 $1.29/月，之后 $4.99/月；「自2027年2月26日起，你的订阅项目将以 $4.99/月的价格自动续期，直到你取消为止。」
- 下次扣费日（优惠期）：2026-12-26（收据写明「2026年12月26日续期」，金额 $1.29）
- 自动续：是
- 来源 A：Apple，主题「你的订阅已确认」，2026-11-26，ID `1a21749708d5297d`。
- 来源 B：Apple，主题「Apple 提供的收据」，2026-11-26，ID `1a21805ed6df5e4f`，订单号 MM64GDLSMM，$1.29。

**注意：** 同一 Apple 账户、同一天既买了 **Google AI Pro 年付 $99.99** 又开了 **Google AI Plus 月付**，可能重叠。请在 Apple 订阅页确认是否都需要保留（见跨账户与待确认清单）。

#### 即将到期（自动续很可能已关）

**Claude Pro - Monthly，USD $20.00/月——将于 2026-12-02 到期**

- 2026-11-02 曾确认并写明「自2026年12月2日起……以 $20.00/月的价格自动续期，直到你取消为止。」收据（2026-11-03，订单号 MM64BH03Z5，ID `1a1a2a8584b9ae6f`）写明「2026年12月2日续期」，$20.00。
- 但 2026-11-30 的邮件主题为「你的订阅即将到期」（Apple 在关闭自动续后使用的模板），正文：「Claude Pro - Monthly（1 个月）- $20.00/月 - 将于12月2日到期」，并请「若要续期……请查看你的订阅」。
- 来源：Apple `<no_reply@email.apple.com>`，2026-11-30 18:30（UTC `2026-11-30T10:30:00Z`），ID `1a22c011ffee0ae4`。
- **按最新邮件：2026-12-02 到期后将不再自动扣 $20。** 若仍需要 Claude Pro，须在到期前于 Apple 订阅页手动续期。今日为 2026-12-01，时间窗口已很短。不把 $20 计入在续合计。

#### 不确定或已中断（有来源，不计入在续合计）

| 服务 | 状态 | 来源 |
| --- | --- | --- |
| Google「20 TB」（1 个月）方案更改，US$99.99 | 2026-11-18/19 收据（ID `1a1f32702bb670b3`，订单号 MM64FK0FVQ）为「方案更改」，**未写续期日**。8 天后出现 Google AI Pro (5 TB) 年付收据，**很可能已被替换**。不计入在续。 | Apple，2026-11-19 |
| Google AI Plus 试用 US$0.49（1 month Trial） | 2026-11-18/19 收据 ID `1a1f326e1a9e18cf`，订单号 MM64FK0DX0。随后 11-26 转为 $1.29 优惠月付（见上），此试用视为已被后续方案取代。 | Apple，2026-11-19 |
| ChatGPT Plus，USD $19.99/月 | 2026-07-19 确认（ID `19f7c760355b2ead`）写明自 2026-08-19 起 $19.99/月自动续；2026-07-20 收据（ID `19f7d44ef5efeaf3`，订单号 MM63Y4LB03）写明「2026年8月19日续期」。**此后至检查日，本箱未见 ChatGPT Plus 新收据。** 用户也可能关闭了续期收据邮件，故**是否仍在续不确定**，不计入合计。 | Apple |
| ChatGPT Pro 100，USD $100.00/月 | **付款失败，可能未续上。** 未见成功扣费收据。2026-10-24 Apple 主题「账单问题」，ID `1a16baa62ac7ba11`，正文大意：付款方式出现问题，此订阅可能无法续期。与 zhangte7000@ 2026-11-02「取消 ChatGPT Pro 100」问卷相符。不计入合计。 | Apple，2026-10-24 |
| X Premium (Annual)，USD $114.99/年 | 2024-11-19 有购买收据与确认；2025-10-20 续期通知（ID `19a024bede8154b0`）写明自 **2025-11-18** 起以 $114.99/年自动续期。随后 2025-11-09、11-23、11-27、12-17 及 2026-01-16 多次「账单问题」（付款方式/余额）。**未见 2025-11 或 2026 年成功续费收据。** 很可能已因付款失败中断。不计入合计。 | Apple |

本箱 `category:purchases` 共 13 封（2 年内全部已列出，无下一页），另用关键词补到了未归入 purchases 的 2026-10-24 账单问题。

### 2. 收件箱体检

近 90 天完整计数：全部 84 封；updates 41；promotions 37。

**近 90 天主要发件人：**

| 发件人 | 封数 | 建议 |
| --- | --- | --- |
| `from:apple.com` 合计 | 56 | 其中 **`insideapple.apple.com` 营销 46 封**（Apple News、Apple Music、Fitness+、News+、Gift Card、Apple Card、Apple Pay 等）。这类**可考虑批量退订**，不影响已购订阅。`no_reply@email.apple.com` 的收据、确认、到期和账单问题**必须保留**。 |
| Google 账户安全 / Gemini 通知 | 若干 | **保留**。 |
| `gmgn.ai` | 前 25 封中 3 封 | 交易/促销，处理原则同其他箱。 |

**整理建议：** 本箱近 90 天超过一半是 Apple 官方营销（46/84）。这是 7 个账户里最适合「退订营销、保留收据」的箱子。不要退订账单问题与收据。

---

## 账户 5：tonyusa9193@gmail.com

- 命名空间：`user-Gmail--tonyusa9193-gmail-com`
- 账户规模：34 封 / 29 线程（近 90 天亦为 34 封，邮件几乎全是近期的）

### 1. 订阅清单

#### 有价格来源、视为月付方案（下次扣费日未写明）

**Google AI Plus (Monthly)，土耳其区 App Store，₺199.99**

- 2026-11-24 由「100 GB 月付」方案更改而来，收据金额 ₺199.99（含 20% VAT ₺33.33）。
- 下次扣费日：**不确定**（方案更改收据未写 renew 日期）。
- 自动续：**不确定**（未见 “until cancelled” 或续期日；作为月度订阅方案更改，通常会续，但正文未写，故不臆断）。
- 来源：Apple `<no_reply@email.apple.com>`，主题「Your receipt from Apple.」，发票日期 24 Nov 2026，邮件 2026-11-25，ID `1a2100f22e73a91a`，订单号 MV6N59Z6V8。付款显示 Store Credit。
- 关联：同日 100 GB 月付先有收费收据 ₺84.99（ID `1a20c6498e25b9a3`，订单 MV6N58BY6T），随即贷记/冲回 -₺83.12（Credit Note，ID `1a2100ede4e74d14`）。**100 GB 方案已结束，不计入在续。**

更早的 2026-11-14 Apple 确认「Google - More ways to search / 30 GB」，1 个月免费试用至 2026-12-14，之后 ₺37,99/月直到取消（ID `1a1db2155553f2ae`）。随后 11-24 已改为 100 GB 再改为 Google AI Plus，**30 GB 试用应已由方案更改取代**，不把 ₺37,99 计入合计。

#### 已退款/取消的试用（有来源）

**Google AI Ultra (20 TB) + YouTube Premium Individual Add On（Google Play 试用）——已退款**

- 收据：Google Play `<googleplay-noreply@google.com>`，主题「您的Google Play订单收据(2026年11月17日)」，ID `1a1ea7b42b2fc168`，订单号 **SOP.3353-0664-3994-39410**。当日 $0.00。条款曾写：自 2026-12-17 起 US$11.99/月；自 2027-11-17 起 US$111.98/月（对应 Ultra 正常价 US$99.99/月 + YouTube 附加 US$11.99/月）；Ultra 12 个月试用，YouTube 附加 1 个月试用。付款方式摘录：Mastercard 末四位 7882。
- 退款：同一发件人，主题「您的 Google Play 退款已获批准」，2026-11-18，ID `1a1ee8cb5feb4026`，商品正是上述两项，交易 ID 与收据订单号相同，退款金额 US$0.00。
- **不计入在续，也不把 $11.99 / $111.98 加入合计。** 同日另有 YouTube「Welcome to your new YouTube Premium family plan」（ID `1a1ea56cf9c4a780`）。因付费方试用已退款，家庭组成员资格是否仍有效**不确定**（zhangte8000@、hallermankutchera@ 也收到过类似欢迎函）。

#### 一次性购买（不算订阅）

Balatro（iOS App），₺264,99，2026-11-27 Apple 收据，ID `1a21ef51e9acc128`，订单号 MV6N5MWZF3。一次性买断，不是订阅。

### 2. 收件箱体检

近 90 天：全部 34 封；promotions 1 封。几乎全是 Apple 收据/确认与 Google 账户、Gemini、Play 账单。

**建议：** 以**保留**为主。仅见少量 Apple Music / App Store 欢迎或推销，可单独退订，不影响订阅与安全通知。体量很小，不必做过滤。

---

## 账户 6：zhangte8000@gmail.com

- 命名空间：`user-Gmail--zhangte8000-gmail-com`
- 账户规模：149 封 / 138 线程

### 1. 订阅清单

**未发现由本邮箱付款的订阅收据。**

唯一与购买分类相关的是 2026-11-19 YouTube `<noreply-purchases@youtube.com>`「Welcome to your new YouTube Premium family plan」，ID `1a1f2440ce173e77`。正文提示仅家庭组管理员可分享会员。本箱没有 Google Play/Apple 扣费收据，该用户更像是家庭成员而非付款人。结合 tonyusa9193@ 上 Ultra+YouTube 试用已退款，**当前是否仍享有 YouTube Premium 不确定**，不计入付费订阅。

对其余常见订阅发件人未再发现收据（本箱近 2 年 purchases 仅上述 1 封）。

### 2. 收件箱体检

近 90 天：全部 27 封；promotions 0。前 25 封中 `News@insideapple.apple.com` 占 9 封，其余多为 Google 账户安全、Gemini、YouTube 欢迎函等。

**建议：** 可退订 Apple News 营销（`News@insideapple.apple.com`）；Google 安全通知**保留**。历史总量 149，近 90 天不多。

---

## 账户 7：hallermankutchera@gmail.com

- 命名空间：`user-Gmail--hallermankutchera-gmail-com`
- 账户规模：35 封 / 27 线程（近 90 天亦为 35 封）

### 1. 订阅清单

**无在续付费订阅。**

- 2026-11-16 曾试用 **Google AI Ultra (30 TB) (Google One)**，试用至 2026-12-16，若不取消则将按 **5 500,00 Kč/月** 自动扣费。订单号 SOP.3361-5243-2130-62187。当日收费 0,00 Kč。
  - 来源：Google Play `<googleplay-noreply@google.com>`，主题「Your Google Play Order Receipt from Nov 16, 2026」，2026-11-17，ID `1a1e6e56f34baa9d`。
- 2026-11-18 已批准退款 CZK 0.00，同一交易 ID。来源：同一发件人，主题「Your Google Play refund has been approved」，ID `1a1edbefeb2c437f`。
- **试用已退款，不把 5 500 Kč 计入合计。**
- 另有 2026-11-17 YouTube Premium family plan 欢迎函（ID `1a1e8e16794d3132`），情况同 zhangte8000@：非付款收据，状态不确定。

### 2. 收件箱体检

近 90 天：全部 35 封；promotions 3。前 25 封以 `no-reply@accounts.google.com`（14）和 `google-gemini-noreply@google.com`（5）为主，属账户与产品通知。

**建议：** **保留** Google 安全与账户通知。箱具体量很小，无需过滤。3 封 promotions 可逐封看是否退订，不影响账单。

---

## 跨账户汇总

### 账户核对

已按 7 个独立命名空间分别检索，未把默认 `user-Gmail` 与其他账户重复计算。Finance 未鉴权，未做银行/卡片对账。

### 有来源的在续/已排期扣费项目（独立条目）

共 **7 条**（Google AI Plus 在两个不同 Apple 区账户各 1 条，按独立扣费源分开计）：

| # | 服务 | 邮箱 | 周期与价格 | 下次扣费 | 自动续 |
| --- | --- | --- | --- | --- | --- |
| 1 | X Subscription Premium / Grok | zhangte7000@gmail.com | 下期 **USD $30.00/月**（本期已付 $15） | 2026-12-17 | 是 |
| 2 | iCloud+ 200 GB | teni80900@gmail.com | **CNY ¥21.00/月** | 2026-12-26 | 是 |
| 3 | 哔哩哔哩高档充电 P8-1 | teni80900@gmail.com | **CNY ¥10.00/月** | 2026-12-21 | 是 |
| 4 | 1Password 个人月付 | teni80900@gmail.com | **CNY ¥38.00/月** | 2026-12-08 | 是 |
| 5 | Google AI Pro (5 TB) | teniwaiwang@gmail.com | **USD $99.99/年** | 2027-11-26 | 是（收据写明续期） |
| 6 | Google AI Plus（美区 Apple，优惠期） | teniwaiwang@gmail.com | 现 **USD $1.29/月**；自 2027-02-26 起 **USD $4.99/月** | 2026-12-26 | 是 |
| 7 | Google AI Plus（土耳其区 Apple） | tonyusa9193@gmail.com | **TRY ₺199.99/月**（方案更改收据） | 不确定 | 不确定（正文未写） |

### 可确认的月付 / 年付合计

只累加上表中邮件**明确写出价格**的项目，不做汇率换算，缺价格的不加。

- **月付（按当前/即将执行的标价）：**
  - USD：**$31.29/月** = $30.00（Grok/X，自 2026-12-17）+ $1.29（Google AI Plus 优惠期）。自 **2027-02-26** 起，若 Plus 仍在，月付 USD 将变为 **$34.99**（$30 + $4.99）。
  - CNY：**¥69.00/月** = ¥21 + ¥10 + ¥38
  - TRY：**₺199.99/月**（下次扣费日未在收据写明，价格本身有收据；若随后取消则不应再计）
- **年付：** USD **$99.99/年**（Google AI Pro 5 TB，2027-11-26）

未计入合计的例子：Claude Pro $20（将到期）、已取消的 Google AI Plus 试用 $4.99、已退款 Ultra 试用、付款失败的 ChatGPT Pro 100 $100、可能已停的 X Premium 年付 $114.99、无价格的 RioLU、无后续收据的 ChatGPT Plus $19.99、一次性游戏/点券/礼品卡。

### 跨账户重复或重叠（请人工确认）

- **Google AI 多头：** teniwaiwang@ 同一天既有 Pro 年付 $99.99 又有 Plus 月付；tonyusa9193@ 另有土耳其区 Plus ₺199.99；teni80900@ 的 Plus 试用已取消；zhangte7000@ 的 Jio Pro 已到期。存在重复开通同一类服务的风险。
- **X / Grok：** zhangte7000@ 刚开通 Premium（下期 $30/月）。teniwaiwang@ 的 X Premium 年付 $114.99 很可能已因 2025 年底账单问题中断，但未见到明确「已取消」函，建议在 Apple 订阅页确认，避免两处同时扣费或误以为仍有效。
- **ChatGPT：** teniwaiwang@ 的 Plus（7 月）与 Pro 100（10 月账单失败），以及 zhangte7000@ 的 Plus 欢迎函与 Pro 100 取消问卷，指向同一产品线已中断或迁转，**当前无成功收据证明仍在付费**。
- **YouTube Premium 家庭组：** 三个邮箱在 2026-11-17–19 收到欢迎函，但付款箱 tonyusa9193@ 的 Ultra+YouTube 试用已退款，成员资格现状不确定。

### 常见服务检索结果（提示项，未见收据则未写成在续订阅）

| 服务 | 结果 |
| --- | --- |
| Steam、PlayStation、DMIT.io、Epic 付费订阅、Cursor 账单、Adobe、Spotify、Netflix | 7 箱均未见订阅/收据（Epic/Cursor 仅有安全或登录类邮件） |
| PayPal | 仅 zhangte9193@ 开户/绑卡，无扣费收据 |
| TAG 名称本身 | 未见以 TAG 为名的账单；最接近的是 zhangte7000@ 的 **RioLU.443 精灵学院**，无价格收据 |
| Apple 不同区店 | 已观察到：teni80900@ 为中国区（人民币/支付宝）、teniwaiwang@ 为美元账户、tonyusa9193@ 为土耳其区（里拉）、zhangte9193@ 为新 Apple 账户尚无付费收据 |

---

## 给总管 / 用户的待确认整理建议清单

以下均**尚未执行**。请确认后再决定是否退订、是否关闭订阅、或之后再设过滤/标签。

### A. 订阅方面（优先，涉及即将扣费或可能重复）

1. **Claude Pro（teniwaiwang@，Apple）**将于 **2026-12-02 到期**且最新邮件显示不再自动续。若还需要，需在到期前到 Apple 订阅页续期；若不需要，可忽略，不必再操作。
2. **Grok / X Premium（zhangte7000@）**将于 **2026-12-17** 按 **$30/月** 自动续（须在 12-16 前取消才不会扣）。确认是否保留。
3. **核对 Google AI 是否多头付费：** teniwaiwang@ 的 Pro 年付 + Plus 月付是否都要；tonyusa9193@ 土耳其区 Plus ₺199.99 是否为重复。
4. **确认已中断项目：** ChatGPT Plus / Pro 100、X Premium 年付（teniwaiwang@）、RioLU 精灵学院是否仍使用（11-03 到期提醒后无付款收据）。
5. **YouTube Premium 家庭组**在试用退款后是否仍有效；若无效，成员邮箱里的欢迎函可忽略。
6. **1Password（12-08）、哔哩 P8-1（12-21）、iCloud+（12-26）**均为 teni80900@ 中国区 Apple/云上贵州在续月付，若要调整请在续期日前至少一天操作。

### B. 收件箱整理（退订 / 保留 / 之后再过滤）

**建议保留（不要退订）：** 所有收据、账单、续期、取消确认、银行信用卡账单与「每日信用管家」、Google/Apple/PayPal/交易所的登录与资金通知、1Password 登录警报、Anthropic 账户通知、RioLU 服务通知（在确认停用前）。

**建议考虑退订（用户确认后再做）：**

1. **teniwaiwang@** 的 Apple 营销通讯（`insideapple.apple.com`，近 90 天 46 封：News、Music、Fitness+、News+、Card、Pay 等）——本体检中收益最大的退订项，不影响收据。
2. **zhangte8000@** 的 `News@insideapple.apple.com`。
3. **teni80900@** 的 Apple Developer 通讯（近 90 天 9 封）。招行每日信用管家不要邮箱退订，如需减少请改银行 App 设置。
4. **zhangte7000@** 的 OpenAI 产品宣传、TradingView 促销、beehiiv、Tumblr、Facebook 好友推荐。
5. **zhangte9193@** 的 Bybit marketing、币安邀请类、GMGN 促销（保留充值/登录/提现）。

**之后可再设过滤/标签（此次不做）：** 按发件人给「收据/账单」「银行」「交易所安全」「营销」打标签；zhangte7000@ 历史 6000+ 封旧邮件可考虑归档方案，但不要删除可能含收据的旧信。

---

*报告结束。本文件仅供决策，不含任何已执行的清理操作。*
