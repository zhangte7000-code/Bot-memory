# feishu-bridge（说明，不含源码与登录态）

## 用途

这是跑在共享电脑 `/workspace/feishu-bridge` 上的飞书（Lark）消息转发程序，配合家庭管家的例行「飞书消息转发处理」使用，方便和家里人一起用飞书沟通。本仓库只保留这份说明与目录结构，不复制可能内嵌凭证的源代码，也不保存登录态或运行态数据。

## 顶层代码与脚本（仅文件名与职责概述）

顶层可见的程序文件：

- `bridge.py`：主进程。负责处理进线事件、失败重试，以及（在开启时）轮询群消息；把需要交给家庭管家处理的内容写入入站队列，并把出站回复发出去。
- `common.py`：公共路径与小工具（日志、原子写入 JSON、发送出站文件等），以及飞书相关的身份与群标识常量。具体常量值不在本说明中列出；若家庭管家的例行提示词或记忆导出中带有工作所需的 `open_id` / `chat_id` / app id，则按导出保留（它们不是 token）。
- `send_reply.py`：命令行入口，把一条回复写入出站队列并触发发送。
- `start.sh`：启动脚本。若检测到转发程序已在运行则退出，否则以后台方式启动 `bridge.py`。

以上文件的源码本身不入库（其中可能含接口地址或凭证）。也不复制 `__pycache__/`。

## 目录结构（名称级）

```
feishu-bridge/
  bridge.py
  common.py
  send_reply.py
  start.sh
  auth-qrcode.png          # 登录二维码，不入库
  backups/                 # 仅记录文件名，不入库：bridge.py.20261124-100300.cst
  inbound_queue/           # 入站队列，不入库
  outbox/                  # 出站队列，不入库
  sent/                    # 已发送记录，不入库
  logs/                    # 日志，不入库（含 auth-complete.json、auth-login.json 等）
  state/                   # 运行态，不入库（含 bridge.lock、dedupe.sqlite3、replied/）
  __pycache__/             # 不入库
```

## 明确不写入本仓库的内容

- `auth-qrcode.png`，以及任何登录二维码、auth 日志、token、cookie、session。
- `logs/auth-*`、`logs/auth-complete.json`、`logs/auth-login.json`，以及其他日志。
- `state/`（含 `bridge.lock`、`dedupe.sqlite3`、`replied/`）。
- `sent/`、`inbound_queue/`、`outbox/`。
- `bridge.py`、`common.py`、`send_reply.py`、`start.sh` 源码，以及 `backups/` 中的源码备份（此处只记下文件名 `bridge.py.20261124-100300.cst`）。
- `__pycache__/`。

家庭管家侧该例行的触发方式、启用状态与提示词（已去掉 webhook 地址、webhook key、Authorization）见 `bots/家庭管家/routines.md`。
