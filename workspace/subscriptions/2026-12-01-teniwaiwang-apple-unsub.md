# teniwaiwang@gmail.com Apple 营销通讯退订结果

- **操作日期：** 2026-12-01
- **时区：** Asia/Shanghai（UTC+8）
- **账户：** teniwaiwang@gmail.com（命名空间 `user-Gmail--teniwaiwang-gmail-com`，未使用默认 `user-Gmail`）
- **范围：** 仅 `from:insideapple.apple.com` 的营销通讯。未取消任何付费订阅；未处理其他邮箱；未退订 `no_reply@email.apple.com` 及任何收据、续期、账单、账号通知；未触碰银行邮件；未改标签、删除、过滤或移动邮件；未发送任何邮件（包括 mailto: 退订）；未打开需要填表或再确认的 HTML 退订页。

---

## 检索结果

查询：`from:insideapple.apple.com newer_than:90d`（`search_emails`，idsOnly 完整计数无下一页）。

近 90 天共 **46** 封，发件地址与封数：

| 发件人 | 近 90 天封数 | 最新主题（样本） |
| --- | ---: | --- |
| News@insideapple.apple.com | 20 | Final hours for a gift card up to $300. |
| applecard@insideapple.apple.com | 13 | Your credit limit offer is ready to preview. |
| applepay@insideapple.apple.com | 8 | Support (RED). Use Apple Pay at Apple. |
| applegiftcard@insideapple.apple.com | 2 | Gifting season is on. |
| applefitnessplus@insideapple.apple.com | 1 | Start your free 3-month trial. |
| applenewsplus@insideapple.apple.com | 1 | Enjoy 3 free months of Apple News+ |
| applemusic@insideapple.apple.com | 1 | For you: 1 free month of Apple Music |
| **合计** | **46** | 与体检报告中的约 46 封一致 |

另检索 `from:insideapple.apple.com older_than:90d` 以补全发件地址，发现近 90 天未出现、但仍属同一营销域的：

| 发件人 | 说明 |
| --- | --- |
| applecash@insideapple.apple.com | 更早样本（2026-08-03、2026-07-20），主题如「Split. Pay. Request. All in Messages.」，同样是营销。 |

收据类发件人 `no_reply@email.apple.com` **不在** `insideapple.apple.com` 域内，已排除，未读取其退订头，也未对其做任何退订。

---

## 逐个发件人结果

### News@insideapple.apple.com

- **近 90 天封数：** 20
- **判定：** 营销通讯（最新主题：「⏰ Final hours for a gift card up to $300.」），不是收据或账号账单。
- **依据邮件：** Message ID `1a22cb3c26cc81d5`，邮件日期 2026-11-30（来源 UTC 邮件，约 2026-11-30 21:45 Asia/Shanghai）
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIgY2o5xGO7xSxXe5p3RPTbGCT9cn4Xev2v8%2F4JC55wZrW%2BQVJ48FQkGyOWOPz%2BdFsJ3hKaQCPsX1BqTYsAK2IXYdyUBuywZlgifold7EE%2BRY7xZIVL3yVKDor%2BQwvGe6DEvfB%2FvndtW4MqJTASujhslT1jgEPyEL4x%2F%2Fb%2Br2BttTWy5OOfhE5STa%2F4juOmPosVYe4O2dCdBqEn86lJvAfZH0CKKV3BMbh1x50zidEdX76j5A8W7pg5xSE0Dv6J5VegD7gQnWwBok1kVoq10vy2LuvagdZDXPa6lktf1U8ZaTTvtq3c1C%2FKDanLNuBOP2M2l0LKN8rSFICan6aXq6RR3EOZc8AaeKViiJvLCW6iOAI3aLdav7IeKyD%2BOxmZNnKvzlSbl4qfN%2FtwKdqRjeHYy3%2BqgvWAase3ZLL72InO348AW8YhqM6OTPWaR4d%2FpKc0QE91Wss6KhbAukLt7WbFVBo0lYAlOyu4AFjdDkCS7mOHJRbLdS1HkU%2FdygOnfDhwixgJQFiCc%2F1T2Hqgu7feY%3D/b39f9bdb96`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:47 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applecard@insideapple.apple.com

- **近 90 天封数：** 13
- **判定：** 营销通讯（最新主题：「Your credit limit offer is ready to preview.」），不是收据或账号账单。
- **依据邮件：** Message ID `1a21f2be65c2e46b`，邮件日期 2026-11-27（约 2026-11-28 06:41 Asia/Shanghai）
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIh1mXMcMdR16M5zdqFV%2FPSnmFFlBvBHn%2BPJHaQNW4tL6S4zJpDoP%2FJUtnf5EPZJgr3%2BDdb5360T0wF%2BjQtguDpXDtWkFerEH8xFqhhM7XMSaKOJmf7rJnuejpntT7b0mEu3a1L1eLjRKh0nxkjhvhPMVciqHL4o4zvnJ5G%2BLk%2BysMYEDQXh%2Fd8iE3O%2FRIPxbJzWiuOnS4NZ4hBmtMWlA6GdxA5pesSXj%2FCy1wbCaIB8uroDWVqr9t0z647Tld1VPGhWYsNzTOYSjZFkbZnlbaIMVG13mEUuxBalikdJiMmDSZ59tIdMf4QCWNApoIN0nmnoP5M3ITBhenOn15Coh6YeQdXI0BYO9WQ6l0gcskJWqgYbAZ70rY0f0PNLFwIHHAMK0irEWCPVD3GNUkqV3IYoW4X0Q1LFeQ9ADf7cL%2FjOMzEzcM8UsqAubihJClC1zlE6E4RJ2SmxPKwPKYjEOGk%2FYLAlKHv5shhZysnntzqGXRbZLSH5SxBuQlxElTDRO0Q975h80RmP3dmkHP4%2BhajE%3D/5cfe7ef272`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:48 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applepay@insideapple.apple.com

- **近 90 天封数：** 8
- **判定：** 营销通讯（最新主题：「Support (RED). Use Apple Pay at Apple.」），不是收据或账号账单。
- **依据邮件：** Message ID `1a22d00524f6c7e2`，邮件日期 2026-11-30（约 2026-11-30 23:24 Asia/Shanghai）
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIuh5JuQQF9qfBX%2BZdCakmW%2FQD27D82mjFSpZZmZmSm2NhvS1FEqdbiTy5HJHo5ZVkvHFmAnFmcxdB1g0sHzqzNhwVbM7OWM%2FvVmXVEaSDGqaWcyPAwixvuujpqR2K33n5LwBQs8%2FiYLyGb34IBu7mMSjPPBqHuPHNlrt082F9cea0EB3ovSfDWcYNP7QtWJ%2FhSgCAyLdetY3zQ%2BhfyFY7Rw7sed8bGQfss6RjyajlHImFMBpKTDEPbEw0POHj4zDapSgK%2Boj0PtvSXr2tutNGK8%2Fppju3xkphHhXzFHZdaNx6EQfimv3IMVGEOApOOxpWxp%2BKi9IdfLb9lF4BqcDqcr7Vfbq8vWgdiDt3g1CmA6nFL%2BNIP3VMJ8F2c9vNupum%2B2GCdARTk8KyvUVSmjAzZWcYGFd3OUPkePs6rUQdzsjX%2FHIiSrnZBwn6CCKJYBfW98sMfnx0jvJlzT%2FmqWjUfMUD7XMvES2azrre6H0rMNbl3V%2B2V8pPYCOnWsFHjADasGdfp2M%2FbIFeJHH1sACNVk%3D/b76d0dc586`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:49 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applegiftcard@insideapple.apple.com

- **近 90 天封数：** 2
- **判定：** 营销通讯（最新主题：「Gifting season is on.」），不是收据或账号账单。
- **依据邮件：** Message ID `1a2043ff89e957aa`，邮件日期 2026-11-22（约 2026-11-23 01:13 Asia/Shanghai）
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIuSEaod8V3bsU1%2FH9F3mgS1SOPd3e74nDuI19lLnVsAKzCE8IKNsAxfZHhkkLbYUiozTMpMCxWFeDGYGpT1JB5Hoy3BzKsREIZXd%2BcaRQpnjc%2F5WMyjOlT2ox6BF1Ikxma%2BlCEVlN6tAZmlAxOSsB5ONmXQGM0cCHzULmzn1UtI0pC3usZvkI0V%2BhInsLrla6P39pEynS%2BL0O6919oRjrqLezgGPXzVGCABl2TNrML2K0JD92ItPJhv4s5PNqULzBV882xpc%2FThHXnpkTxC7fbTsgR1jn%2Bj0Vu1M7eKC65ug%2Btj7a6w%2FOkFCCnMYnGiQBDnXKSd7HW%2F5KLGAEzOcGMu%2F5Vq0DLFQzkgX2%2FR7JVpiBKEHpPkHKPNoXhGuLNiQI0sV8eXsQyVk1jCRM3VIfC2tx96iRIDuCO5ttiZRAFiP5v4KzDksfz9p%2FMX19nkzE5ShJ%2FBwBzWj%2FzFIrDLLZXGnEg61Ix6C0AdZ6Ui1uNcb%2F8PhMHH62fIUK%2FVrkNM%2B4DX%2BOxs%2BHEzJylBMDK5C98E%3D/dfb504cbf1`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:50 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applenewsplus@insideapple.apple.com

- **近 90 天封数：** 1
- **判定：** 营销通讯（最新主题：「Enjoy 3 free months of Apple News+」），不是收据或账号账单。
- **依据邮件：** Message ID `1a22515bdabede98`，邮件日期 2026-11-29（约 2026-11-29 10:15 Asia/Shanghai）
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIsqSJq4ZMZy%2BhyYeTre%2FkOjPXNjaj8F6Z0eQ%2B%2FisocboGjNG1lltcrkCTLuNqi0Y1cuvGOgsxBi6fgBcprwg7eA%2Feocnt5rnBVsn7qKiMep1EG3kxCdLN%2BlC6FJyLys1gdD6Vb8jIEaGW8MW8pe1bZmHcDBZtbrmAyQLKG%2FsE1HycpSvsLQRJnSKx2LRDlwTtgITKioZ2mpYutHB3vGofnro16W4mjDo0ndshAXivRJtMFitnTCZEgjT7aGzwE4nfL3373DAOM34EBNxnf3TndHNvSmQluGL0dM2I%2FH4LxAm59lRClG43IxVQwiaVWUSCZtut8e9qPVv12t0XuECfE7VbqmT7Kkvh4b2RVrXqNZFSHlnnpviUWK6Sf%2F0DJxsUzkN4tnhSUrsMIJX6f%2FAgZNFDiP5raUUoPqQjbY2HYKGw9qlSyc%2F%2BzFJLAUq0XjHeVM%2Bg76oAF8ad%2BlxoeJ2utWEaZAWWqjWfJnEovAyWQE0%2Bs22z7UvkCSPT7XT8XkcYizV%2F3lU%2FWP%2FHUgA86hHbvU%3D/f9c52e0121`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:51 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applemusic@insideapple.apple.com

- **近 90 天封数：** 1
- **判定：** 营销通讯（最新主题：「For you: 1 free month of Apple Music」），不是收据或账号账单。
- **依据邮件：** Message ID `1a204091d0869113`，邮件日期 2026-11-22（约 2026-11-22 16:13 Asia/Shanghai）
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIj3UXvd%2B1JjoEJb8aBkqw7%2FfxE0YXIFXE4LrkS0g8%2FLw3ZGP8zydhI359I2zgz6Y%2B9ciHMwMmtfVZyCObUlKdeMh7gITpq%2BwS8xDURSuXcMdYbGZA8C0EhaonWG07lFDf73kg2sSQKhBC0QAjHyMgU5XbS7yJD0%2FT%2BsV8oFfDMwMEhcc7YTsEuviM8SUJXoi7mlmFrHL10PNw9bZSL7ixlDJ2QoQbdc3F1V1mnUgXH3bcMndW6bWMx8XkKUyJK%2FdLPhuzuPyA6N0lr%2BNZYFHqbYqVDobq2EzdmOvGxPc4uuaMWTNNOic9tArI3ogkLb9FHx6xc9aDBD%2F9XXXcwUP9SheL7Kbi1gZNqOe%2FxqrOX7D6OgC2LtSOh0dozlyzUF7Er7FGOtFHSEFEvZdeZBrsFAFwMdikeViVAQhNXk%2FtXdgISkEn0BTZnVn29ny8nFjr%2BZABf%2F9felVXsU2cwNw%2BWlKPgjOF8UiXz5kgjx5BQNgfi9s8YgLVMre35wEZ0bs0%2F3GnBxCaq9Swc%2BoO6WU5rA%3D/415bad0f4c`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:52 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applecash@insideapple.apple.com

- **近 90 天封数：** 0（近 90 天无新信；补查更早邮件时列入，以免遗漏同域营销）
- **判定：** 营销通讯（最新主题：「Split. Pay. Request. All in Messages.」），不是收据或账号账单。
- **依据邮件：** Message ID `19fc82df99b04072`，邮件日期 2026-08-03
- **头字段：** `List-Unsubscribe-Post: List-Unsubscribe=One-Click`；`List-Unsubscribe` 为单一 https URL（无 mailto）。
- **一键退订 URL：** `https://unsub.apple.com/c/O9PPc%2FOX85PLkRqc%2FhMKIn2wYoVk3Qg5SlU49kjhMEXN575lD2XBhgQZ%2FB4W3hyttTC5s0L9fRXao%2BwT%2BH7u2BkoDTet%2BEpzVQ7YvtLCiLTvVFz1lXMzF7yn0WPdlaiQDxmPQZmJ2SVe2UU7cW%2FIoxNmJgggdg%2B%2FosJLnopvO1NOuKHQY%2Flnn3%2FSo9I5%2FuEN5FPrkaLGMH3i1UMh2S0HEQcmwE5sUYZ2W%2FmqVMHNBz6VfhOK8VGNxDLcpMzwerY8calcM2aGCuKZtYsyJlHgOf5Ou5E0nWHCSsrGxIWP9vdTOH8mBWUQtVIWsEtiyPFXFXSOtOHMYoPs1jpC%2BxJW3ngElHBb8Nj2aQzJpArG75ADj4BpoMmpX91EEgrZJf6FQ7ilqsuOMZ%2BCpuw5uaQkOhDdnjJmgQA5tpQOaz1GnuXpoZt7%2B2420SuGk8p0BbEKTvy%2F6K5ktsfuhEspC1bNc9zRrAlKN8aSMnCGX1bTkRQ5JZ6vpNsHTX00wLvNWRTgtQu5dTZpc1Iuosy7ZYFh1PRkziMl004Kv2rCWd5NUrDZG%2B6GagZuMPwDGCqfKMOY/771bc1b160`
- **操作：** 于 2026-12-01 04:23 Asia/Shanghai 向该 URL 发送 HTTP POST（RFC 8058：`Content-Type: application/x-www-form-urlencoded`，正文 `List-Unsubscribe=One-Click`）。未发邮件，未打开需填表页面，未跟随重定向（响应无 Location）。
- **HTTP 状态：** 200 OK（`Server: Apple`；响应头 Date：Mon, 30 Nov 2026 20:23:53 GMT，合 Asia/Shanghai 2026-12-01 04:23 左右）
- **响应要点：** `Content-Type: application/json;charset=utf-8`，`Content-Length: 2`，正文为空白（空格+换行），无错误 JSON，无重定向。按规范视为一键退订已被接受。
- **结果：** **已退订（一键 POST 成功）**


### applefitnessplus@insideapple.apple.com

- **近 90 天封数：** 1
- **判定：** 营销/促销试用邀请（主题：「Start your free 3-month trial。」）。正文说明因购买符合条件的 Apple 设备而收到此信，但仍属 Fitness+ 推销，不是收据或扣费通知。
- **依据邮件：** Message ID `1a2252801686431f`，2026-11-29
- **头字段：** 该封 RAW 邮件头中 **没有** `List-Unsubscribe`，也 **没有** `List-Unsubscribe-Post`。
- **正文：** 全文无「Unsubscribe / 退订 / opt-out」链接；仅有 Fitness+ 试用与商店、隐私政策、Apple 账户等链接。
- **操作：** **未执行退订。** 按要求，不打开需要填表或再确认的 HTML 退订页（本封也找不到此类链接），不发送 mailto 退订邮件。
- **结果：** **未能退订。** 原因：不具备 RFC 8058 一键退订头，正文也无可用的一键 URL。若仍要退订，需以后用浏览器在 Apple 邮件偏好或其他官方渠道处理（本次不做）。

---

## 明确保留、未做退订

- `no_reply@email.apple.com` 及一切 Apple 收据、续期、账单、到期/账单问题通知
- 一切 Google 收据与账号通知
- 银行账单（本箱近 90 天检索未作为退订对象；未到其他邮箱操作）
- 其他 6 个 Gmail 账户（包括 zhangte8000 的 Apple News、teni80900 的 Apple Developer）一律未退订
- 未取消 Claude Pro、Grok、iCloud、1Password、哔哩、Google AI 等任何订阅

---

## 汇总

| 结果 | 发件人 |
| --- | --- |
| 一键退订成功（HTTP 200） | News@、applecard@、applepay@、applegiftcard@、applenewsplus@、applemusic@、applecash@（共 7 个，其中 applecash@ 来自 90 天以前的补查） |
| 未能退订（无 RFC 8058 头、无正文退订链接） | applefitnessplus@insideapple.apple.com（1 封） |
| 未处理（保留） | no_reply@email.apple.com 及所有收据/账单/账号通知；其他邮箱 |

Apple 侧退订可能不会立刻停止已在队列中的信件，效果通常在后续发送周期体现。本次未改邮箱内已有邮件。

*报告结束。*
