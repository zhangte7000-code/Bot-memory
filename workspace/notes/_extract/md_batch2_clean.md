
========== FILE: E:\01_FADEC\04_FADEC_Test\FADEC_TONY_NEW_窗口交接_20261021.md ==========
mtime=2026-10-21 09:44 size=11.5KB
# FADEC TONY 新窗口交接

交接日期：2026-10-21（Asia/Shanghai）。用途：让下一窗口直接继续FADEC开发板模型集成后的联调，不要从旧V3或V5重新开始。

## 1. 接手结论

**当前交付工程是 `E:/01_FADEC/04_FADEC_Test/fadec tony new`。新模型集成和电脑端验证已完成；下一步是板上运行、SCI-A/SCI-C联调、20ms时序核对，以及未映射外部输入的来源核对。**

本轮用户只要求总结交接，没有授权新的ECB代码修改。本轮仅复核文件并生成本交接文档，未修改工程源代码。

用户要求把 `APU_MODEL_C` 中稳定运行的发动机、风门和ESC模型接进V5框架，另建 `fadec tony new`，不再使用V5模型逻辑。用户明确同意保留V5电气反馈公式、既有通信及故障注入功能。

## 2. 先读这些已有资料

以下 `P` 均指 `E:/01_FADEC/04_FADEC_Test/fadec tony new`。详细协议、完整接口表、转换公式与参数表已在工程内，避免按聊天印象重写：

1. [开始使用.md](<E:/01_FADEC/04_FADEC_Test/fadec tony new/开始使用.md>)：导入、烧录、SCI-A单独测试、SCI-C示例及CCS观察量。
2. [开发板工程交接说明.md](<E:/01_FADEC/04_FADEC_Test/fadec tony new/开发板工程交接说明.md>)：完整接口映射、单位、执行周期、平台移植与验证边界。
3. [外部输入初值与映射.md](<E:/01_FADEC/04_FADEC_Test/fadec tony new/model_board/外部输入初值与映射.md>)：所有外部配置输入、初值来源及未映射项。
4. [verification/final_validation.json](<E:/01_FADEC/04_FADEC_Test/fadec tony new/verification/final_validation.json>)：2026-10-20构建和回归证据；注意第6节列出的次日复核差异。

阅读之后再按需要打开代码，不必重新搜索全部FADEC历史目录。

## 3. 版本脉络与用户最终决定

- V2：SCI-C接收中断、接收诊断计数、偶校验；FPGA每20ms发请求。
- V3：增加SCI-A上位机故障注入；新增油温/油压反馈后回包扩成71字节。此前V3已在板上看到SCI-A有效帧与ACK计数增长，这不能代替NEW版本板测。
- V4：纠正离散位顺序，第一信号为bit0。后续版本保留该约定。
- V5：更换模型后补回油温/油压默认值、单位换算及已有注入链路。
- **NEW：以V5通信/注入框架为基础，发动机、风门、ESC改用APU_MODEL_C的逻辑。**

源模型根目录：`E:/01_FADEC/04_FADEC_Test/APU_MODEL_C`，三个生成代码目录实际位于其内部同名 `APU_MODEL_C` 子目录。用户提供的原始依赖头为外层 `APU_MODEL_C/solver_zc.h`，已经补入NEW并通过TI编译。

参数来源：用户截图明确了发动机8项、ESC7项非零参数。剩余输入用户最后回复：

> 有其他赋值 应该是从fadec 那边给 初值都保持那个0 什么的吧

按此实现：15项截图参数照值初始化；其余68项外部输入初始化为0/FALSE。**用户只确认了初值，没有确认这些量的动态字段映射。** 现有16字节请求没有映射的输入会一直保持初值，除非后续明确连线/字段或手工赋值。不要宣称已经把这些量全部从FADEC接过来了，也不要再次要求用户把这68项初值逐一确认。

容易混淆、必须遵守的已确认事项：

- 油温默认1030是 **mV**，不是Ω；油压默认16也是mV。上位机输入油温℉、油压psia，按确认的标定表反算原始mV。
- NG输入百分比，100%对应17600Hz；EGT上位机输入℃，标定表温度列是℉，还涉及有效冷端温度补偿。
- 四个NG/EGT通道分别独立注入；加油温、油压、风门A/B/C共9通道，可多选且每路独立持续时间。
- 注入覆盖发送副本，模型仍按请求计算。到期/取消后下一次回包恢复基线：NG/EGT/风门恢复模型值，油温/油压恢复1030mV/16mV。
- NEW按一次20ms请求执行APU四次5ms、风门一次20ms、ESC一次20ms。没有有效SCI-C请求时模型不步进，SCI-A服务和注入计时仍工作。

## 4. 最短代码入口

|文件（相对P）|要解决的问题|
|---|---|
|`user/main.c`|请求→模型→发送副本注入→回包的调用顺序；周期耗时计数|
|`model_board/model_adapter.c`|接收结构体如何进入新模型、模型输出如何进入71字节反馈|
|`model_board/model_parameters.c`|15项给定参数和68项零初值；在生成模型initialize之后设置|
|`model_board/model_generated/`|APU_MODEL_20261020、APU_DOOR、ESC_with422_2021b移植代码|
|`model_board/board_feedback.c`|用户授权保留的V5电气反馈公式|
|`model_board/fault_injection.c`|单位转换、9通道覆盖、独立期限及恢复|
|`user/sci_a_injection.c`|SCI-A中断、解析、ACK与计时|
|`user/DebugCmdHandle.c`|SCI-C完整帧解析和验证|
|`testcase/TestcasePacket.h`|输出字段顺序及离散位打包|

原生成目标是Windows x86-64；C28x COFF的int/double位宽不同。已做int32→long、real_T→64位long double、无F浮点常量加L、sqrt/fabs/cos/acos对应long-double函数等移植。**不要为了能编译或提速直接把模型全部改成float。** 再生成入口为 `P/verification/prepare_model_port.py`，原稿与哈希见 `P/provenance/APU_MODEL_C_original`、`P/verification/model_port_manifest.json`。

接收16字节/回包71字节、115200/8E1、大端、bit0优先等协议沿用前版，具体偏移和SUM8范围以交接说明和代码为准。不要误用旧67/68字节回包或带固定00的旧Excel。

## 5. 已交付产物和验证层次

- [Flash/fadec_tony_new.out](<E:/01_FADEC/04_FADEC_Test/fadec tony new/Flash/fadec_tony_new.out>)：280975字节；SHA256 `6a57d43ffb69d2e859c0cbd65823bf8969e67c7756e645584a88fa7c2ba7a8e2`。
- [host/FADEC_TONY_NEW_故障注入.exe](<E:/01_FADEC/04_FADEC_Test/fadec tony new/host/FADEC_TONY_NEW_故障注入.exe>)：NEW工程自带上位机；源码在同目录FaultInjector.cs。不要误改用户曾打开的共享 `04_FADEC_Test/host/FaultInjector.cs`。
- CCS8 + TI C2000 18.1.4.LTS全量编译链接通过，保留继承的code_start入口提示#10063-D。
- Windows实际C代码回归5523项断言通过；原始模型与移植模型分别运行5000个20ms周期，对照记录的135000个数值（含周期序号）一致。
- 上位机协议自测通过。主机测试采用Windows binary64数学库包装以适配TinyCC，**不是MCU数值/实时性或物理串口的验证**。

各项详细证据及日志索引就在 `P/verification/final_validation.json`。`available_sources_compile.json`是早期10文件单编译报告，已标为historical/superseded；不要把它误认成当前未完成状态。

## 6. 2026-10-21只读复核结果（优先于旧文字中的“原版本未改动”）

本次重新读取磁盘并计算哈希：

- NEW的out和上位机EXE均与final_validation.json记录一致。
- NEW的20个移植文件与model_port_manifest.json一致；原始APU_MODEL_C生成源文件也与source_manifest.json一致。
- NEW的8个通信/注入继承文件仍与当前V5一致。
- NEW有效源码目录中没有修改时间晚于最终out的C/H/ASM/CMD/CS文件。时间检查仅是辅助证据，不是全部源码的重新构建证明。
- **V5有1个文件已偏离2026-10-20留档哈希：`E:/01_FADEC/04_FADEC_Test/fadec tony 10.16v5/model_board/model_generated/APUPlantV3.c`，修改时间2026-10-20 18:43:41。** 晚于NEW最后验证时间18:14:55；本会话没有这次后续修改的内容或原因，不推断修改者，也未覆盖它。NEW不使用此模型文件；若将来要比较/迁回V5，应先查看该差异。

NEW的修改前副本：`P/provenance/before_parameter_completion_20261020_175953`、`P/provenance/before_math_port_fix_20261020_180811`；初始V5框架留档为 `P/provenance/v5_framework_original`。

## 7. 下一窗口如何接续

1. 确认用户现在是在测试NEW版本，以及实际烧录的out路径；目前没有NEW版本已经上板成功的证据。如果用户已给出结果，直接接着分析，不重复要求确认。
2. 按开始使用.md先检查SCI-A命令/ACK、通道值及到期恢复，再检查SCI-C有效请求/回包。仅连接SCI-A时不能把“没有SCI-C回包计数”当作注入失败。
3. CCS优先看 `g_model_inputs`、`g_model_outputs`、`g_model_tx_outputs` 三个结构体；模型内部看三个模型的 `_U/_Y`。完整变量清单在开始使用.md。
4. 重点看 `g_modelLastTicks`、`g_cycleLastEstimateTicks`、`g_cycleOver20ms`。150MHz下ticks÷150000是毫秒。64位软件数学运算有额外成本；必须测完整通信和计算是否赶上20ms。不要在逐字节RX ISR里反复打断点来判断整帧接收。
5. 对用户真正需要动态驱动而当前未映射的量，要求具体字段/RS422位定义或原稳定环境连线，核对后再连接。不要猜测将BldSrvCmd这样的单bit命令直接当成新模型模拟量电流或BSV_CMD。
6. 有代码变更时先做副本，再改NEW；按变更范围使用现有验证脚本，不要无变化重复全部验证，更不要覆盖V5后续修改。

可复用命令（PowerShell，P替换为上述完整工程路径）：

```powershell
& 'C:/Program Files/nodejs/node.exe' 'E:/01_FADEC/04_FADEC_Test/fadec tony new/verification/build_ccs.cjs'
& 'C:/Users/teni8/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' 'E:/01_FADEC/04_FADEC_Test/fadec tony new/verification/check_new_integration.py'
```

前者在NEW生成Flash产物和构建日志；后者下载固定哈希的临时TinyCC做真实C回归和源模型对照，退出清理临时目录。执行前读脚本确认当前工具路径。当前环境只读，写文件/构建需要工具的授权执行通道；已有用户授权的例行工作不要重复问许可。

## 8. 本轮IDE上下文不等于新任务

用户目前打开：

- `E:/02_ECB/00-ECB/01-软件代码/ECB_MIRROR/SRC/driver/Driver_Timer.c`
- `E:/02_ECB/00-ECB/01-软件代码/ECB_MIRROR/SRC/SC513_debugPrint.c`
- 旧V3的 `verification/final_validation.json`

本轮只核对前两个ECB文件存在，没有分析、修改或得出结论。不要自动把下一任务切到ECB，也不要用V3验证文件评估NEW。

## 9. 用户工作约定

- 所有用户可见回复以“tony老师”开头，中文表达，适度emoji方便阅读。
- 源文件修改前先建副本；讨论未定时不改源文件。已授权范围内自主完成，不反复索要确认。
- 先检查错误前提、逻辑跳跃及缺失信息；数值、单位和结论尽量核实来源。不要为了附和用户而虚构映射或验证结果。
- 明确区分源码编译、PC回归和板上运行；不把任何一层说成另一层完成。
- 完成任务后清理本次产生的无用临时目录/缓存，保留源稿、备份、失败记录及有用验证证据。
- 不擅自调用子代理；当前没有用户要求并行代理工作。

## 10. Suggested skills / 建议技能

- 日常C代码阅读、CCS构建和联调可直接使用现有工具及上述脚本，不必强行套技能。
- `handoff`：下一次需要窗口交接时使用，入口 `C:/Users/teni8/.agents/skills/handoff/SKILL.md`。
- `spreadsheets:Spreadsheets` 或 `officecli`：仅当用户要求更改/核查协议Excel时使用；当前报文未变，不需要为了交接重写Excel。

## 给下一窗口的启动语

“请先读本交接文档及其中列出的工程资料，以fadec tony new为当前工程。软件集成已完成，下一步继续板上联调；注意68项输入只设了初值，动态映射未确认。先根据我提供的现场现象定位问题，任何源文件修改先备份。”


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 11.03v8\README.md ==========
mtime=2026-11-03 15:25 size=4.7KB
# 模型板 V8 / 上位机 V10：启动采集
日期：2026-11-03。由当前模型板 V7（已含 StartSeqNem）和上位机 V8 复制修改，原目录保留。

## 按这个顺序使用
1. 使用新模型板工程 fadec tony 11.03v8，加载 Flash/fadec_tony_11_03v8.out，并让模型板程序运行。使用 CCS 时需处于 Run 状态。此时先不要启动 FADEC。
2. 打开上位机 FADEC_TONY_V10_启动采集.exe，点击“准备采集”。未连接串口、没有收到数据，也可以提前准备。记录文件此时已经建立。
3. 选择模型板的 SCI-A 串口并连接。也可以先连接再点击“准备采集”。
4. 必须看到“采集已就绪 · 可以启动 FADEC”，再启动 FADEC。该提示要求收到板端开启采集的确认，不能仅凭串口显示“已连接”判断。
5. FADEC 首个有效请求完成后，数据自动入队、上传并写入文件，不需要再次点击开始。启动之前写入 0 行是正常的。
6. 试验结束后点“停止采集”，再“保存 CSV…”。暂停期间不记录；不要在需要连续记录的启动阶段暂停。
7. 中途断开串口会结束本次记录并保留待保存文件。重新试验前保存本次数据并重新“准备采集”，不要把自动重连视为无缝续录。

## 为什么需要配套模型板 V8
旧 V7 每 20 ms 读取最新快照，即使 FADEC 也是 20 ms 周期，仍不能凭周期相同证明一一对应。
新 V8 在每个有效 SCI-C 请求完成模型计算及回包尝试后，把完整输入、模型输出、注入后输出放入发送队列。
定时器只负责租约与发送唤醒，不再定时重复采样或覆盖最新值。没有 FADEC 请求时不产生空采样帧，准备状态由采集 ACK 确认。

队列有 8 个槽位，可用 7 帧，生产者是主循环、消费者是 SCI-A 发送 ISR。先写完整帧，再提交队头。
满队列时不阻塞模型、不覆盖旧帧，增加丢帧计数，并在下一帧通过序号缺口体现。
这是有容量边界的连续采集，不是断线后无限缓存或补传系统。必须在启动 FADEC 前确认就绪。

## 接口与记录
- FADEC ↔ 模型板 SCI-C 不变：115200、8E1；请求 25 字节、回包 71 字节。
- 请求仍在 DiscOutByte2 后携带 StartSeqNem（整帧偏移 23，从 0 计数），LEN=00 13，SUM8 在偏移 24。
- 模型板 ↔ 上位机 SCI-A 不变：115200、8E1；遥测仍为 197 字节，数据区 191 字节。
- 内部遥测协议标识改为 4，表示每次有效交换产生一条记录；数据字段和位置沿用标识 3。
- 采集控制仍为 0x22，ACK 仍为 0x23，标称周期字段仍返回 20 ms。开启 ACK 的 enabled=1 是准备完成的必要条件。
- 周期序号 sample_sequence 每次尝试记录递增，包括队列满时；model_step 仍来自实际模型步数。
- board_sample_ms 和 model_commit_ms 取本次记录的提交时间，source_age_ms 通常为 0；该字段不代表串口传输延迟。
- CSV 保留原 113 列，追加第 114 列 model_cycle_gap_before。sample_gap_before 表示遥测序号缺口，新列表示相邻有效逐周期记录之间缺少的模型步数。第一条记录没有前项可比较，应结合 model_step 查看起始周期。
- V10 可显示并记录旧标识 1/2/3，但会标明旧板端快照模式，不显示逐周期准备完成的提示。
- V8 旧上位机不支持标识 4。新板端请搭配 V10。
- V10 使用独立配置目录；首次没有 V10 配置时读取 V8 配置作为初值，后续保存写入 V10，原 V8 配置不修改。

“每周期”指被模型板接受的有效 0x0A 请求及该次回包尝试。无效校验、错误长度或其他类型的原始握手报文，不属于当前字段采集范围。
sci_c_tx_success 表示本地发送函数结果，不能独立证明 FADEC 已收到回包。

## 验证结果和边界
通过：TI C2000 编译链接；实际 C 模型/适配/注入回归；实际 SCI-C 解析和 SCI-A 遥测；启动第 1～50 周期到 C# 和 CSV 的逐条对齐；20 种启动相位；平均 20 ms 的 18/22 ms 周期抖动；队列饱和、控制 ACK 优先、停止与租约超时；上位机准备、就绪、旧协议、暂停、断开、缺口和界面回归。
传输测试同时运行过标称 115200 和按当前 37.5 MHz LSPCLK 分频得到的约 114329 bit/s，正常负载未丢帧；故意过载时能够报告缺口。
50 Hz 的 197 字节帧占用较高，台架上仍需观察 g_telemetryDropped、g_sciaAckDropped 和周期缺口。
未执行硬件烧录、真实串口收发、FADEC 闭环或实际 MCU 时间预算验证。PC 测试不等于硬件不丢帧保证。

验证总表及原文件哈希核对见模型板 verification/v8_v10/validation.json。
离线预览图和 first50_cycles.csv 都是测试数据，不是台架记录。


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 11.03v8\开始使用.md ==========
mtime=2026-11-03 15:25 size=4.7KB
# 模型板 V8 / 上位机 V10：启动采集
日期：2026-11-03。由当前模型板 V7（已含 StartSeqNem）和上位机 V8 复制修改，原目录保留。

## 按这个顺序使用
1. 使用新模型板工程 fadec tony 11.03v8，加载 Flash/fadec_tony_11_03v8.out，并让模型板程序运行。使用 CCS 时需处于 Run 状态。此时先不要启动 FADEC。
2. 打开上位机 FADEC_TONY_V10_启动采集.exe，点击“准备采集”。未连接串口、没有收到数据，也可以提前准备。记录文件此时已经建立。
3. 选择模型板的 SCI-A 串口并连接。也可以先连接再点击“准备采集”。
4. 必须看到“采集已就绪 · 可以启动 FADEC”，再启动 FADEC。该提示要求收到板端开启采集的确认，不能仅凭串口显示“已连接”判断。
5. FADEC 首个有效请求完成后，数据自动入队、上传并写入文件，不需要再次点击开始。启动之前写入 0 行是正常的。
6. 试验结束后点“停止采集”，再“保存 CSV…”。暂停期间不记录；不要在需要连续记录的启动阶段暂停。
7. 中途断开串口会结束本次记录并保留待保存文件。重新试验前保存本次数据并重新“准备采集”，不要把自动重连视为无缝续录。

## 为什么需要配套模型板 V8
旧 V7 每 20 ms 读取最新快照，即使 FADEC 也是 20 ms 周期，仍不能凭周期相同证明一一对应。
新 V8 在每个有效 SCI-C 请求完成模型计算及回包尝试后，把完整输入、模型输出、注入后输出放入发送队列。
定时器只负责租约与发送唤醒，不再定时重复采样或覆盖最新值。没有 FADEC 请求时不产生空采样帧，准备状态由采集 ACK 确认。

队列有 8 个槽位，可用 7 帧，生产者是主循环、消费者是 SCI-A 发送 ISR。先写完整帧，再提交队头。
满队列时不阻塞模型、不覆盖旧帧，增加丢帧计数，并在下一帧通过序号缺口体现。
这是有容量边界的连续采集，不是断线后无限缓存或补传系统。必须在启动 FADEC 前确认就绪。

## 接口与记录
- FADEC ↔ 模型板 SCI-C 不变：115200、8E1；请求 25 字节、回包 71 字节。
- 请求仍在 DiscOutByte2 后携带 StartSeqNem（整帧偏移 23，从 0 计数），LEN=00 13，SUM8 在偏移 24。
- 模型板 ↔ 上位机 SCI-A 不变：115200、8E1；遥测仍为 197 字节，数据区 191 字节。
- 内部遥测协议标识改为 4，表示每次有效交换产生一条记录；数据字段和位置沿用标识 3。
- 采集控制仍为 0x22，ACK 仍为 0x23，标称周期字段仍返回 20 ms。开启 ACK 的 enabled=1 是准备完成的必要条件。
- 周期序号 sample_sequence 每次尝试记录递增，包括队列满时；model_step 仍来自实际模型步数。
- board_sample_ms 和 model_commit_ms 取本次记录的提交时间，source_age_ms 通常为 0；该字段不代表串口传输延迟。
- CSV 保留原 113 列，追加第 114 列 model_cycle_gap_before。sample_gap_before 表示遥测序号缺口，新列表示相邻有效逐周期记录之间缺少的模型步数。第一条记录没有前项可比较，应结合 model_step 查看起始周期。
- V10 可显示并记录旧标识 1/2/3，但会标明旧板端快照模式，不显示逐周期准备完成的提示。
- V8 旧上位机不支持标识 4。新板端请搭配 V10。
- V10 使用独立配置目录；首次没有 V10 配置时读取 V8 配置作为初值，后续保存写入 V10，原 V8 配置不修改。

“每周期”指被模型板接受的有效 0x0A 请求及该次回包尝试。无效校验、错误长度或其他类型的原始握手报文，不属于当前字段采集范围。
sci_c_tx_success 表示本地发送函数结果，不能独立证明 FADEC 已收到回包。

## 验证结果和边界
通过：TI C2000 编译链接；实际 C 模型/适配/注入回归；实际 SCI-C 解析和 SCI-A 遥测；启动第 1～50 周期到 C# 和 CSV 的逐条对齐；20 种启动相位；平均 20 ms 的 18/22 ms 周期抖动；队列饱和、控制 ACK 优先、停止与租约超时；上位机准备、就绪、旧协议、暂停、断开、缺口和界面回归。
传输测试同时运行过标称 115200 和按当前 37.5 MHz LSPCLK 分频得到的约 114329 bit/s，正常负载未丢帧；故意过载时能够报告缺口。
50 Hz 的 197 字节帧占用较高，台架上仍需观察 g_telemetryDropped、g_sciaAckDropped 和周期缺口。
未执行硬件烧录、真实串口收发、FADEC 闭环或实际 MCU 时间预算验证。PC 测试不等于硬件不丢帧保证。

验证总表及原文件哈希核对见模型板 verification/v8_v10/validation.json。
离线预览图和 first50_cycles.csv 都是测试数据，不是台架记录。


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 11.02v7\协议变更_V7_V8.md ==========
mtime=2026-11-03 09:17 size=3.8KB
# V7 板端 / V8 上位机协议变更
更新：2026-11-03。按授权直接更新现有 V7/V8，不更改工程名、软件版本名或可执行文件名。
改前文件保存在板端 verification/startseq_20261103/before；此前协议说明一并保留。

## 本次新增 StartSeqNem
FADEC → SCI-C → V7 接收解析 → SCI-A 遥测 → V8 顶部对照显示与 CSV。
StartSeqNem 为无符号 8 位通信值（0～255），位于 DiscOutByte2 后面，仅用于观测，不参与模型计算。
截图中的发送结构体不在这两个工程内；FADEC 发送端必须同步增加此字节并更新 LEN/SUM8。
C28x 接收结构使用 Uint16 StartSeqNem 保存低 8 位，串口始终只发送一个 8 位字节，不能按结构体 sizeof 直接发送。

## SCI-C 接收：TYPE 0x0A
以下为整帧从 0 开始的字节偏移。多字节高字节在前，float32 为 IEEE754 原始位。

| 偏移 | 字节数 | 字段 |
|---:|---:|---|
| 0 | 2 | HEAD：EB 90 |
| 2 | 1 | TYPE：0A |
| 3 | 2 | LEN：00 13，数据区 19 字节 |
| 5 | 4 | RS422SendBuf |
| 9 | 4 | FuelCmd，mA |
| 13 | 4 | SpdReal，Hz |
| 17 | 4 | EGTReal，mV |
| 21 | 1 | DiscOutByte1 |
| 22 | 1 | DiscOutByte2 |
| 23 | 1 | StartSeqNem，0～255 |
| 24 | 1 | SUM8：整帧字节 3～23 求和取低 8 位 |

整帧 25 字节。旧 24 字节、16 字节请求均拒收，不能将缺少字段解释为 0。
离散位沿用 bit0-first，第二离散字节 bit6/7 仍须为 0。
FuelCmd 必须为有限非负数；SpdReal/EGTReal 允许负数及 NaN/Inf，仅用于诊断。
长度、类型、校验或保留位不合法时，不提交部分输入、不推进模型，保留上次完整快照。

编码示例：RS422=0x89ABCDEF，FuelCmd=11.625，SpdReal=969.280334，EGTReal=1.23225，离散 0D 24，StartSeqNem=173（AD）：
```text
EB 90 0A 00 13 89 AB CD EF 41 3A 00 00 44 72 51 F1 3F 9D BA 5E 0D 24 AD 48
```
这是合成校验示例，不是台架记录。

## SCI-C 回传：TYPE 0x0B
仍为 71 字节、数据区 65 字节。原 RS422、30 个 uint16 模拟量、离散字节及编码换算保持原状。

## SCI-A 遥测：TYPE 0x24
115200、8E1；20 ms / 50 Hz。内部协议标识为 3，与工程 V7、软件 V8 的名称无关。
数据区 191 字节（00 BF），整帧 197 字节；在原 190 字节数据区末尾追加一个字节。

| 整帧偏移 | 数据区偏移 | 字节数 | 字段 |
|---:|---:|---:|---|
| 5 | 0 | 1 | 内部协议标识 03 |
| 187 | 182 | 4 | SpdReal，Hz |
| 191 | 186 | 4 | EGTReal，mV |
| 195 | 190 | 1 | StartSeqNem |
| 196 | — | 1 | SUM8：整帧字节 3～195 |

采集 ACK 0x23 的整帧偏移 12 返回协议标识 3。其他控制、注入及 ACK 帧形不变。
更新后的 V8 同时支持 188 字节/标识1、196字节/标识2、197字节/标识3。
旧帧缺少 StartSeqNem 时显示“未提供”，CSV 留空；零值显示为 0。未更新的旧 V8 不支持标识3。

## 上位机与记录
顶部“FADEC 回传与本地模型对照”第三行显示 StartSeqNem 原始十进制值，不推定枚举含义。
CSV 保留原 112 列顺序，追加第 113 列 FADEC.StartSeqNem。
该值与模型输入、SpdReal/EGTReal 属于同一次有效请求的已提交快照；数据过期沿用“旧数据”提示。
TX 对照仍是编码前数值，不能单独证明数据已抵达 FADEC。

## 验证及使用
板端产物：Flash/fadec_tony_11_02v7.out。
上位机产物：原 V8 目录下 FADEC_TONY_V8_双端对照.exe。
验证记录：板端 verification/startseq_20261103。
通过 TI C2000 编译链接、实际 C 解析及遥测测试、0～255 全值测试、坏校验/旧长度拒收、C→C#→CSV、V8 自测和离线界面预览。
50 Hz、115200 8E1 下纯遥测约占串口发送能力 94.1%；原正常控制 ACK 负载模拟通过，实际 MCU 时序仍需台架确认。
未执行烧录、真实串口、FADEC 闭环或硬件时序验证。


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 11.03v8\开发板工程交接说明.md ==========
mtime=2026-10-20 17:07 size=13.8KB
# FADEC TONY 10.16 V5 使用说明

## V5离散位修正（2026-10-19）

本工程由V3独立复制，只调整SCI-C报文中离散信号的位对应关系及保留位检查，按当前Config_EICAS/user/isr.c的bit0优先方式对齐。V3源文件保持不变。模型算法、模拟量字段顺序/倍率、16字节请求与71字节应答、115200/8E1、SCI-A注入协议均沿用V3。

|bit|请求字节13：DiscOutByte1|请求字节14：DiscOutByte2|回包字节69：DiscInByte|
|---|---|---|---|
|0|FuelValue1|RTL|BldVlvClsd|
|1|FuelValue2|TappedCmd|ExciterDiag1|
|2|StartOutput|StarterEnable|ExciterDiag2|
|3|Exciter|IDA_CMD_A|IDA_POS_C|
|4|AntiSurgeValue|IDA_CMD_B|IDA_POS_B|
|5|BldSrvCmd|IDA_CMD_C|IDA_POS_A|
|6|OilPumpVlv|保留，发0|BldAirReq|
|7|28VExcite|保留，发0|OilFiltImpendBypass|

第一个信号对应bit0，不改变多字节数据的高字节先发规则。请求第二离散字节的bit7/bit6必须为0；原V3检查bit1/bit0，V5已同步改正。FADEC接收端对BldAirReq/OFIB的逻辑取反不在本次板端位序修正范围内。

最少测试：发送 `EB 90 0A 00 0A 00 00 00 00 00 00 00 00 04 04 12`，只有StartOutput和StarterEnable为1，其他输入为0。观察g_model_inputs.discrete[2]与[10]为1。风门只强制A=1、B=C=0时，回包DiscInByte的风门位掩码应满足 `(byte69 & 0x38) == 0x20`，其余离散位由模型决定，不要求整字节等于0x20。

FADEC发送TYPE仍须为0x0A。旧Config_EICAS快照的0xFF不会被本工程接受。原V3协议Excel的离散位顺序属于旧定义；本V5对接请使用上表。旧测试帧的20/20不再表示StartOutput和StarterEnable。

SCI-A控制掩码仍为bit0～8对应9路注入通道；这是控制命令的掩码，与回包DiscInByte的8个位是不同字段。

更新：2026-10-19。工程路径：E:\01_FADEC\04_FADEC_Test\fadec tony 10.16v5。
本V5由V3独立复制；V3源文件未修改。工程版本为V5，内部生成模型名称仍为FADECSystemV3。

## 交付内容与关系
- SCI-C连接FADEC/FPGA：请求16字节、应答71字节，115200、8E1。
- SCI-A连接电脑上位机：控制帧88字节、ACK18字节，同样115200、8E1。
- 主循环在无SCI-C请求时仍处理SCI-A指令和到期恢复。
- 原模型持续运行；g_model_outputs保存正常输出，g_model_tx_outputs保存实际用于回包的输出。
- 九个独立注入通道：NG1、NG2、EGT1、EGT2、OilTemp、OilSystemPress、IDA_POS_A/B/C。
- 同一控制帧内所选通道全部验证通过才提交。未选通道保留原设置，重复设置从新指令接收时重新计时。
- 每路时长1～86400000毫秒。有效指令在开发板确认时开始计时；不以请求次数代替真实持续时间。
- Timer0提供1ms计时；CCS暂停CPU时计时也暂停。Timer1仍保留V2测时用途。
- NG/EGT/风门到期后恢复当前正常模型输出；油温/油压恢复1030mV和16mV。
- 修改目标传感器的回包值，不修改发动机动态状态或ESC内部转速，因此属于传感器故障注入。

## SCI-A接口已核实（2026-10-19）
当前程序使用F28335 GPIO28=SCIRXDA、GPIO29=SCITXDA，均mux=1；与用户提供的DSPF28335NOTE V1.0原理图和lab10-SCIA_RS232_PC例程一致，固件引脚配置无需修改。
JMP3、JMP4都短接2—3脚。板卡型号文字正向、DB9在左时，两者均短接靠DB9的两个针；手册第85页图3.69、3.70给出了电路及方向。
JMP3的2脚为XA19/GPIO29，3脚接SCITXDA；JMP4的2脚为XZCS6/GPIO28，3脚接SCIRXDA。1—2脚位置用于外部存储器路径，不能与SCI-A同时使用。当前Flash map中ZONE6A、ZONE6B、ZONE7B均使用0字，未链接分配这些外部存储器区域。
SCI-A和SCI-C的DB9均经过U6 MAX3232，为RS232；SCI-B连接MAX3485，才是板载RS485。SCI-A连接电脑使用USB转RS232和交叉串口线：板端DB9 pin2=RX、pin3=TX、pin5=GND。S2保持现有Flash启动配置；运行时SCI-A注入不需要SCI-A Boot。
SCI-C原有GPIO62/63及GPIO61设置保持继承V2。本轮只核对资料和同步文档，未改C/H/ASM/CMD源码、烧录文件或对端接法。

## 第一次运行
1. CCS导入本目录工程，名称fadec tony 10.16v5，Flash配置。加载Flash/fadec_tony_10_16v5.out。
2. 确认SCI-A连线和转换器类型后运行CPU。打开host/FADEC_TONY_V5_故障注入.exe，选SCI-A对应COM口并连接。
3. 勾选需要的通道，输入目标值和持续秒数，点击“发送所选注入”。需要时点击“取消所选”或“全部恢复”。
4. ACK确认的是控制指令处理结果；“已成功发送含注入数据的SCI-C帧”增加，才证明开发板实际发送过注入回包。它不等于对方已经解码成功。
5. 关闭上位机或断开串口不会提前取消已经开始的注入；板端仍按到期时间恢复。需要立即停止时先点击“全部恢复”，确认板端当前注入为“无”。

EGT使用界面中的“FADEC有效冷端温度℉”，必须与FADEC实际值一致。77℉只是界面默认值，不是始终正确的冷端条件。
修改冷端设置后，需重新发送所选EGT通道才更新其换算结果。

## SCI-C新回包
字节偏移从EB开始计0：
- 0～1：EB 90；2：TYPE=0B；3～4：LEN=00 41。
- 5～8：RS422RevBuf。
- 9～64：继承V2的28项uint16，顺序与V2实际model_adapter.c一致。
- 61～62：I_FSVFdbkV；63～64：I_FSVFdbkI。
- 65～66：OilTemp，uint16，原始mV×10，默认10300，即28 3C。
- 67～68：OilSystemPress，uint16，原始mV×1000，默认16000，即3E 80。
- 69：DiscInByte，bit0～7为BldVlvClsd、ExciterDiag1、ExciterDiag2、IDA_POS_C、IDA_POS_B、IDA_POS_A、BldAirReq、OilFiltImpendBypass。
- 70：SUM8，字节3～69求和取低8位。不包含TYPE。
全部多字节字段高字节先。没有固定00。对方必须同步接收71字节并增加两个字段。
协议Excel：03_航电联调/04_数据组包/RS485收发帧定义_v0.3.1_20261019.xlsx。

## 换算、精度与边界
- 转速：100%=17600Hz；输入110%输出19360Hz。可编码范围0～65535Hz。
- EGT：输入℃，转℉后反查用户EGT表，得到修正mV，再减ColdJnTempmV。ColdJnTempmV=有效冷端℉×27.3/1250。
  冷端超出[-75,250]℉按77℉处理；非有限值拒绝。EGT表外按端点线性外推，但最终原始mV必须非负且可编码为uint16×1000。
- 油温：输入℉，换℃后反查毫伏标定表。原始量为mV；用户已更正此前的mV说明，以最新图纸及确认结果为准。
  表覆盖-200～850℃，即-328～1562℉，对应185.20～3904.81mV。只在表内注入，超范围拒绝整批指令。
  选择倍率10：0.1mV分辨率，最大原始编码范围6553.5mV。倍率100会使标定上限溢出uint16。
  使用用户图纸最后点3904.81mV，而非旧参考KCG代码误写的3094.81。
- 油压：输入压力数值，按给定表反算mV：10+PSI/145.0377/0.0375。表覆盖10～50mV、0～1.5MPa、0～217.55655PSI。
  选择倍率1000：0.001mV分辨率，最大可编码65.535mV。界面标签psia，直接使用甲方标定基准，不自行添加大气压；集成方需确认压力参考一致。
- uint16采用float32乘倍率后向零截尾。正常模型非法/溢出输出沿用V2置0计数；注入越界、NaN、Inf或非法时长会整批拒绝，保留已有注入。
- 风门三路分别指定0或1，不自动判定组合是否合法，便于构造故障场景。

## CCS观察变量
|表达式|意义|
|---|---|
|g_sciaInitResult|SCI-A初始化成功为1|
|g_sciaRxIsrEntered|进入过SCI-A接收ISR后锁存为1|
|g_sciaRxIsrCount / g_sciaRxBytes|中断次数/接收字节|
|g_sciaValidFrames|完整且校验通过的控制帧数，包含查询|
|g_sciaRxErrors / g_sciaQueueOverflows|硬件错误/接收队列溢出|
|g_sciaBadFrames / g_sciaTimeouts|帧格式或校验错误/半帧超时|
|g_injectActiveMask|当前注入通道掩码|
|g_injectChannels[4].target / .raw|油温目标℉/换算mV|
|g_injectChannels[5].target / .raw|油压目标PSI/换算mV|
|g_model_tx_outputs.analog[28]|实际回包油温，单位mV|
|g_model_tx_outputs.analog[29]|实际回包油压，单位mV|
|g_model_outputs.analog[28] / [29]|正常默认值1030mV/16mV|
|g_injectFramesApplied|成功发送过注入值的SCI-C帧数|
|g_injectLastTxMask|最近一次成功发送的SCI-C帧所用掩码；不是当前活动掩码|
|g_injectClockMs|Timer0毫秒计数，CPU运行时增加|
|g_modelRequests / g_modelReplies|有效SCI-C请求/成功应答数|

mask bit0～8依次为NG1、NG2、EGT1、EGT2、OilTemp、OilSystemPress、IDA_POS_A、IDA_POS_B、IDA_POS_C。
全部选中为0x01FF；油温+油压为0x0030。

## 最少三步上板检查
1. 无注入时，由FPGA发正常16字节请求，确认回包71字节、LEN=0041；偏移65处为28 3C、67处为3E 80，SUM8正确。
2. 多选注入5秒。例如NG1=110%、油温=300℉、油压=50PSI；确认活动掩码、实际回包计数增加，NG1=19360Hz、油温约1567.712mV（编码15677）、油压约19.193mV（编码19193）。
   EGT900℃在有效冷端77℉时约35.593822mV（编码35593）；仅在对方冷端确为77℉时使用这个预期值。
3. CPU保持运行超过5秒，确认活动掩码归零，下一个回包中油温恢复1030mV、油压恢复16mV，其他通道恢复实时模型输出。也可提前点击“全部恢复”核对取消。

## 代码入口与后续再生成
- user/main.c：SCI-C主循环、正常输出/发送副本分离、注入覆盖与成功发送计数。
- model_board/model_generated/FADECSystemV3.h/.c：新增OilTemp和OilSystemPress输出，初始化及每步默认赋值。
- model_board/model_adapter.h/.c：30路模拟量、mV×10和mV×1000编码。
- testcase/TestcasePacket.h：4字节RS422→60字节模拟量→1字节离散量。
- model_board/fault_injection.h/.c：九通道换算、指令整批提交、独立计时恢复。
- user/sci_a_injection.h/.c：SCI-A ISR字节队列、帧解析、非阻塞ACK发送、Timer0计时。
- firmware/DSP2833x_Sci.h：补充原工程缺少的SciaRegs extern声明。
- host/FaultInjector.cs：Windows Forms上位机源码，可用.NET Framework 4 csc编译，不依赖Python或浏览器。
本次基于V2现有C代码实现，未修改Simulink的.slx源模型。将来重新生成代码时，必须把两个油信号输出及默认值正式补回模型，或重新应用本次C扩展。缺少.slx不妨碍本次C工程编译与调试，但不能声称已更新模型源文件。

## 继承功能的验证记录与边界
- verification/ccs_build_result.json及ccs831_1814_build.log：CCS8.3 / TI C2000 18.1.4.LTS目标编译与链接。
- 保留原入口code_start导致的链接提示warning #10063-D，与V2入口设计一致。
- verification/host_self_test.json：上位机88字节命令、18字节ACK及校验错误拒绝金样。
- verification/protocol_checks.json：独立解码命令、校验字段顺序与float32参考换算，并核对V2源文件SHA-256。
- verification/host_preview.png：实际Windows Forms窗口排版预览。
- 本轮没有连接开发板烧录，没有运行MCU上的注入算法、SCI-A中断或到期恢复实测；也未验证外部FADEC解码、保护逻辑或半双工实线时序。
- 原V2每个有效请求只推进一次10ms模型数值步长；FPGA实际20ms周期时模型时间比墙钟慢，此项本轮未修改。

- 独立Python构建入口也已包含新增源文件并通过编译；日志见verification/standalone_build.log。
- SCI-A路由和跳线已由型号一致的厂家原理图、手册和例程确认；剩余是实板检查接线、RX中断、完整命令/ACK及持续时间到期恢复。

## 2026-10-19油温单位更正
油温原始量最终确认为mV，默认1030mV；完整标定范围185.20～3904.81mV。数值表、倍率10、71字节回包和示例编码保持不变。此前Ω单位版本已备份，现使用协议v0.3.1。
MAX3232器件依据：https://www.ti.com/lit/ds/symlink/max3232.pdf 。该器件资料只能确认电平转换类型，不能证明本板GPIO路由。

- 已将继承的.launches调试配置改为fadec tony 10.16v5.launch，所有工程、目标配置、符号源与.out路径均指向V5，避免CCS调试仍加载V2。配置XML已解析检查，未连接实板执行调试启动。


## 本轮硬件资料核实证据
用户资料目录：E:/BaiduNetdiskDownload/YXDSP-F28335一体板。
- 原理图来自“3 原理图及封装库.rar/一体板.pdf”，图内型号为DSPF28335NOTE V1.0，图纸日期2019/9/23；只读副本保存在verification/board_reference/DSPF28335NOTE_V1.0_原理图.pdf。
- “1 开发板用户手册/CCS6.0用户手册/CCS6.0 F28335一体板用户手册V1.0.pdf”实际115页。SCI-A在第85—87页，跳线图为第85页图3.70；第47页说明外部SRAM使用JMP3/JMP4的1—2脚。此前网上另一版本的页码不适用于这份本地文件。
- 厂家“2 开发例程/DSP例程（ccs6.0以上可用）/lab10-SCIA_RS232_PC.zip”中的SRC/DSP2833x_Sci.c启用GPIO28/29；GPIO35/36备选配置被注释。
- 点击上位机查询后，g_sciaRxIsrEntered锁存为1、g_sciaRxIsrCount/g_sciaRxBytes增加表示进过接收ISR；g_sciaValidFrames增加表示收到校验通过的控制帧。ACK及界面实际回包计数分别证明命令处理和SCI-C发送；仍不能代替FADEC端解码结果。
- 本轮没有实板收发验证；没有因文档修改重复编译。原有.out和.exe及源文件SHA256已核对保持不变。

## V5本次验证

完整CCS 8.3 / TI C2000 18.1.4.LTS构建通过，Flash/fadec_tony_10_16v5.out为本次生成文件。实际C接收/解码与回包打包逻辑的16852项本机测试通过；覆盖全部16384种输入离散组合、256种输出离散字节、保留位检查、头/类型/长度/校验及FADEC位表对照。SCI-A上位机协议自检通过。V3的85个C/H/ASM/CMD源文件SHA256均保持不变。详见verification/final_validation.json。未执行本次V5实板烧录或FADEC端运行验证。


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 10.26v6\README.md ==========
mtime=2026-10-26 13:45 size=6.7KB
# FADEC TONY V6 模型监控、采集与故障注入

日期：2026-10-26。由当前台架 V5 复制升版。V5 工程及原 V3 上位机均未修改。

## 先打开这两个文件

- 新上位机：`FADEC_TONY_V6_模型监控.exe`。
- 新固件：`E:/01_FADEC/04_FADEC_Test/fadec tony 10.26v6/Flash/fadec_tony_10_26v6.out`。
- 完整 CCS 工程：`E:/01_FADEC/04_FADEC_Test/fadec tony 10.26v6`。导入时选择项目 `fadec tony 10.26v6` 和 Flash 配置。

本次只完成了本机编译和回归验证，没有连接、停止或烧录开发板。完整采集需要运行 V6；原 V5 的 SCI-A 只有故障注入状态回包，无法提供完整模型数据。新版上位机连接 V5 时，仍可使用故障注入，但会提示采集未就绪。

## 操作顺序

1. 在 CCS 加载上面的 V6 .out 并运行 CPU，保持原来的 SCI-A / SCI-C 接线。
2. 关闭旧上位机的串口连接，打开新版程序，选择同一个 SCI-A COM 口。参数仍为 115200、8E1、无流控。一个 COM 口由一个上位机占用。
3. 连接后自动开始实时监视。模型仍需收到有效 SCI-C 请求才运算；没有请求时，窗口会显示尚未就绪或模型结果未更新。
4. 点击 **开始采集**，开始记录此后收到的样本。
5. 点击 **暂停采集**，保留已采数据并暂停记录；点击 **继续采集** 接着记录。暂停期间实时显示和故障注入继续工作。
6. 点击 **停止采集**，结束本次记录并弹出 CSV 保存窗口。取消保存会保留数据，可以稍后点击 **保存 CSV…**。保存前不允许开始新的记录，避免覆盖本次数据。
7. 故障注入操作在 **故障注入 · 原有功能** 页：选择、发送、取消、全部恢复、查询和原有参数单位均保留。

筛选只影响表格显示，CSV 始终保存全部变量。停止记录后实时监视仍然继续。

## 看到和保存的内容

- 16 项模型输入：`FADECSystemV3_U` 的全部字段。
- 41 项模型输出：`FADECSystemV3_Y` 的全部字段。
- 39 项注入后值：对应 `g_model_tx_outputs`。这是编码前的发送副本，和 CCS 观察值一致；后续原 V5 编码仍会缩放、截断，非法或越界字段仍按原逻辑归零。CSV 的 `invalid_output_fields` 与 `sci_c_tx_success` 分别记录编码异常数量和本次 SCI-C 发送函数结果。
- `ESC_TAP_REQ`、`ESC_Wrap_Around_Test_422` 这两项模型输出原本不在 SCI-C 回包中，因此没有对应 TX 列。
- 油温 OilTemp 和油压 OilSystemPress 在模型中是 **mV**；转速是 **Hz**，EGT 是 **mV**。保留原值，不把它们冒充为故障注入页面上的 °F、psia、%、°C。

采样由板端 1 ms Timer0 时基每 20 ms 调度，取最近一组已完整运算并完成发送尝试的输入/输出快照。输入、模型输出、注入后值属于同一个模型步。界面每 100 ms 刷新，CSV 记录每个实际收到的采样帧。模型没运算时不会凭空推进模型或编造新结果。

CSV 是 UTF-8 BOM 格式，共 **110 列**：14 项时间/状态信息 + 16 输入 + 41 模型输出 + 39 注入后值。浮点数用可往返还原的文本精度，RS422 字保留为十六进制。

| CSV 列 | 含义 |
|---|---|
| pc_received_utc | 电脑收到完整采样帧的 UTC 时间；包括 USB/串口传输延迟 |
| record_segment | 暂停后继续时增加，用于区分主动暂停 |
| sample_sequence / board_sample_ms | 板端采样序号和采样时刻 |
| model_commit_ms / source_age_ms | 该完整模型结果发布时刻及其距采样的时间 |
| model_step / fresh_model_step | 模型步号及相对上一采样帧是否有新模型步 |
| model_available | 0 表示尚无完整模型结果，此时变量列为空，不填造零值 |
| board_reset | 检测到板端序号/时间回退 |
| sample_gap_before | 相邻接收采样帧之间的缺口，可能来自板端拥塞、串口损坏或电脑漏收 |
| injection_mask_hex | 此模型步实际应用的故障注入掩码 |

## 防止采集与故障注入报文互相打乱

新版使用一条 SCI-A 连接和统一的发送调度。旧命令/ACK 的字节格式保留；新增采集帧使用独立类型。发送时必须把一帧发完再切换下一帧，故障注入 ACK 在帧边界优先，不能插入采样帧中间。采集不会向 SCI-C 写入另一路信号，也不会修改模型值或注入算法。

188 字节采样帧 × 50 次/秒 = 9400 字节/秒。按 115200 / 8E1 计算，采样本身约占发送带宽 89.8%；加常规状态查询和采集续租 ACK 约 90.1%。拥塞时优先保障控制确认，采集队列满则丢弃新的采样帧并计数，窗口和 CSV 显示缺口。不能承诺任意发送负载下都零漏采。正在发送的一帧不能被抢断，因此优先处理不等于零等待。

采集发送默认关闭；新版连接后开启，并每秒续租。上位机异常退出后，板端约 3 秒停止采集发送，故障注入到期恢复仍按原逻辑处理。

## 临时数据与保存

采集中使用有界队列和后台写盘，不将整段记录一直堆在内存里。临时文件位于 `%TEMP%/FADEC_TONY_V6_Records/`，后缀为 `.csv.part`。成功保存后清理对应临时文件。取消保存不会删数据；关闭程序时选择不保存会保留临时文件，并显示其位置。正常停止后遗留的 .csv.part 可复制并改为 .csv；异常掉电时最后尚未刷盘的数据可能丢失。

## 已验证和待上台验证的边界

- TI C2000 18.1.4.LTS 编译通过，唯一链接提示为沿用的 `code_start` 入口设置。
- 当前 V5 的 206 个文件和原上位机 2 个文件 SHA-256 与任务开始时一致。
- V6 的整个 model_board 目录内容与 V5 一致；原 SCI-C 接收、发送、打包和故障注入算法文件一致。板端原有源码改动仅在 main.c、sci_a_injection.c/.h，另增 model_telemetry.c/.h。
- 原实际模型/故障注入 C 回归 234 项断言通过。
- 正常负载模拟：5 秒收到 250 个采样帧和 5 个原状态 ACK，采样缺口为 0。
- 过载模拟：50 Hz 采样同时每秒 100 个旧状态查询，500 个 ACK 全部完整；采样收到 232 帧、丢弃 18 帧，所有输出帧校验正确。此为模拟 UART FIFO 的 PC 测试。
- 上位机 206 项检查通过，包括实际 C 报文交叉解码、分包/混合帧、CSV 完整列数、开始/暂停/继续/停止路径和重启识别；两个界面已渲染检查。

**尚未做实板烧录、串口长时间运行、20 ms 实际抖动或 FADEC 闭环验证。** 第一次上台应确认原 SCI-C 回包计数、故障注入及到期恢复正常，并观察 `g_sciaAckDropped`、`g_telemetryDropped`、`g_sciaRxErrors` 和原通信溢出计数。PC 测试和编译不能替代实板时序验证。

详细协议、校验清单和日志位于 V6 工程 `verification/v6/`。


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 10.16v5\V5补齐记录.md ==========
mtime=2026-10-20 17:07 size=1.8KB
# V5补齐记录（2026-10-20）

已在完整备份后修改V5；备份目录：`E:\01_FADEC\04_FADEC_Test\fadec tony 10.16v5_backup_20261020_170231`。

- 保留V5模型1.19的Wfvalid、延迟及锁存逻辑，不以V4模型覆盖。
- 补回FADECSystemV3_Y.OilTemp和OilSystemPress两个mV输出。初始化清零之后及每个模型步结束时分别赋1030.0F、16.0F。
- 恢复V4的输出单位转换：11路支路电流A→mA、燃油反馈电压mV→V。IOV3的公式与V4一致，转换只执行一次。
- 故障注入、SCI-A中断/解析、主循环输出副本替换原本已完整继承V4；核对一致并通过实际C测试，不重复叠加。
- SCI-C协议仍为16字节请求/71字节回包、bit0优先、偶校验。油温和油压默认线上整数分别为10300、16000。
- 重新生成V5专用.out、调试配置、上位机程序；V4不变。

## 使用

CCS导入本目录V5工程，加载`Flash/fadec_tony_10_16v5.out`。上位机入口：`host/FADEC_TONY_V5_故障注入.exe`，原有SCI-A接线和115200/8E1参数保持。

Expressions：`g_model_outputs.analog[28]`应为1030mV，`[29]`为16mV；注入后的发送值看`g_model_tx_outputs`同下标。持续时间结束后，下一次SCI-C请求回包恢复默认值；转速/EGT/风门恢复当时模型计算结果。

## 验证

CCS8.3/TI18.1.4全量编译和链接通过；只有继承的code_start入口警告。234项Windows实际模型/适配器/注入C断言通过，覆盖初始化、100次模型步默认值、线上倍率、单位转换、V5燃油门控、9路组合注入、到期恢复、取消和非法持续时间拒绝。上位机协议自检通过。

这是编译和PC侧代码验证，尚未替您烧录或进行板端联调。MATLAB重新生成模型后，需保留这两个扩展输出和单位转换，避免再次丢失。


========== FILE: E:\01_FADEC\04_FADEC_Test\fadec tony 10.26v6\host\使用说明.md ==========
mtime=2026-10-26 13:45 size=6.7KB
# FADEC TONY V6 模型监控、采集与故障注入

日期：2026-10-26。由当前台架 V5 复制升版。V5 工程及原 V3 上位机均未修改。

## 先打开这两个文件

- 新上位机：`FADEC_TONY_V6_模型监控.exe`。
- 新固件：`E:/01_FADEC/04_FADEC_Test/fadec tony 10.26v6/Flash/fadec_tony_10_26v6.out`。
- 完整 CCS 工程：`E:/01_FADEC/04_FADEC_Test/fadec tony 10.26v6`。导入时选择项目 `fadec tony 10.26v6` 和 Flash 配置。

本次只完成了本机编译和回归验证，没有连接、停止或烧录开发板。完整采集需要运行 V6；原 V5 的 SCI-A 只有故障注入状态回包，无法提供完整模型数据。新版上位机连接 V5 时，仍可使用故障注入，但会提示采集未就绪。

## 操作顺序

1. 在 CCS 加载上面的 V6 .out 并运行 CPU，保持原来的 SCI-A / SCI-C 接线。
2. 关闭旧上位机的串口连接，打开新版程序，选择同一个 SCI-A COM 口。参数仍为 115200、8E1、无流控。一个 COM 口由一个上位机占用。
3. 连接后自动开始实时监视。模型仍需收到有效 SCI-C 请求才运算；没有请求时，窗口会显示尚未就绪或模型结果未更新。
4. 点击 **开始采集**，开始记录此后收到的样本。
5. 点击 **暂停采集**，保留已采数据并暂停记录；点击 **继续采集** 接着记录。暂停期间实时显示和故障注入继续工作。
6. 点击 **停止采集**，结束本次记录并弹出 CSV 保存窗口。取消保存会保留数据，可以稍后点击 **保存 CSV…**。保存前不允许开始新的记录，避免覆盖本次数据。
7. 故障注入操作在 **故障注入 · 原有功能** 页：选择、发送、取消、全部恢复、查询和原有参数单位均保留。

筛选只影响表格显示，CSV 始终保存全部变量。停止记录后实时监视仍然继续。

## 看到和保存的内容

- 16 项模型输入：`FADECSystemV3_U` 的全部字段。
- 41 项模型输出：`FADECSystemV3_Y` 的全部字段。
- 39 项注入后值：对应 `g_model_tx_outputs`。这是编码前的发送副本，和 CCS 观察值一致；后续原 V5 编码仍会缩放、截断，非法或越界字段仍按原逻辑归零。CSV 的 `invalid_output_fields` 与 `sci_c_tx_success` 分别记录编码异常数量和本次 SCI-C 发送函数结果。
- `ESC_TAP_REQ`、`ESC_Wrap_Around_Test_422` 这两项模型输出原本不在 SCI-C 回包中，因此没有对应 TX 列。
- 油温 OilTemp 和油压 OilSystemPress 在模型中是 **mV**；转速是 **Hz**，EGT 是 **mV**。保留原值，不把它们冒充为故障注入页面上的 °F、psia、%、°C。

采样由板端 1 ms Timer0 时基每 20 ms 调度，取最近一组已完整运算并完成发送尝试的输入/输出快照。输入、模型输出、注入后值属于同一个模型步。界面每 100 ms 刷新，CSV 记录每个实际收到的采样帧。模型没运算时不会凭空推进模型或编造新结果。

CSV 是 UTF-8 BOM 格式，共 **110 列**：14 项时间/状态信息 + 16 输入 + 41 模型输出 + 39 注入后值。浮点数用可往返还原的文本精度，RS422 字保留为十六进制。

| CSV 列 | 含义 |
|---|---|
| pc_received_utc | 电脑收到完整采样帧的 UTC 时间；包括 USB/串口传输延迟 |
| record_segment | 暂停后继续时增加，用于区分主动暂停 |
| sample_sequence / board_sample_ms | 板端采样序号和采样时刻 |
| model_commit_ms / source_age_ms | 该完整模型结果发布时刻及其距采样的时间 |
| model_step / fresh_model_step | 模型步号及相对上一采样帧是否有新模型步 |
| model_available | 0 表示尚无完整模型结果，此时变量列为空，不填造零值 |
| board_reset | 检测到板端序号/时间回退 |
| sample_gap_before | 相邻接收采样帧之间的缺口，可能来自板端拥塞、串口损坏或电脑漏收 |
| injection_mask_hex | 此模型步实际应用的故障注入掩码 |

## 防止采集与故障注入报文互相打乱

新版使用一条 SCI-A 连接和统一的发送调度。旧命令/ACK 的字节格式保留；新增采集帧使用独立类型。发送时必须把一帧发完再切换下一帧，故障注入 ACK 在帧边界优先，不能插入采样帧中间。采集不会向 SCI-C 写入另一路信号，也不会修改模型值或注入算法。

188 字节采样帧 × 50 次/秒 = 9400 字节/秒。按 115200 / 8E1 计算，采样本身约占发送带宽 89.8%；加常规状态查询和采集续租 ACK 约 90.1%。拥塞时优先保障控制确认，采集队列满则丢弃新的采样帧并计数，窗口和 CSV 显示缺口。不能承诺任意发送负载下都零漏采。正在发送的一帧不能被抢断，因此优先处理不等于零等待。

采集发送默认关闭；新版连接后开启，并每秒续租。上位机异常退出后，板端约 3 秒停止采集发送，故障注入到期恢复仍按原逻辑处理。

## 临时数据与保存

采集中使用有界队列和后台写盘，不将整段记录一直堆在内存里。临时文件位于 `%TEMP%/FADEC_TONY_V6_Records/`，后缀为 `.csv.part`。成功保存后清理对应临时文件。取消保存不会删数据；关闭程序时选择不保存会保留临时文件，并显示其位置。正常停止后遗留的 .csv.part 可复制并改为 .csv；异常掉电时最后尚未刷盘的数据可能丢失。

## 已验证和待上台验证的边界

- TI C2000 18.1.4.LTS 编译通过，唯一链接提示为沿用的 `code_start` 入口设置。
- 当前 V5 的 206 个文件和原上位机 2 个文件 SHA-256 与任务开始时一致。
- V6 的整个 model_board 目录内容与 V5 一致；原 SCI-C 接收、发送、打包和故障注入算法文件一致。板端原有源码改动仅在 main.c、sci_a_injection.c/.h，另增 model_telemetry.c/.h。
- 原实际模型/故障注入 C 回归 234 项断言通过。
- 正常负载模拟：5 秒收到 250 个采样帧和 5 个原状态 ACK，采样缺口为 0。
- 过载模拟：50 Hz 采样同时每秒 100 个旧状态查询，500 个 ACK 全部完整；采样收到 232 帧、丢弃 18 帧，所有输出帧校验正确。此为模拟 UART FIFO 的 PC 测试。
- 上位机 206 项检查通过，包括实际 C 报文交叉解码、分包/混合帧、CSV 完整列数、开始/暂停/继续/停止路径和重启识别；两个界面已渲染检查。

**尚未做实板烧录、串口长时间运行、20 ms 实际抖动或 FADEC 闭环验证。** 第一次上台应确认原 SCI-C 回包计数、故障注入及到期恢复正常，并观察 `g_sciaAckDropped`、`g_telemetryDropped`、`g_sciaRxErrors` 和原通信溢出计数。PC 测试和编译不能替代实板时序验证。

详细协议、校验清单和日志位于 V6 工程 `verification/v6/`。


========== FILE: E:\01_FADEC\03_航电联调\05_开发版工程\FADEC_CCS\FADEC_CCS\README_交付与运行说明.md ==========
mtime=2026-10-09 10:03 size=8.2KB
# FADEC 四模块典型输出 CCS 工程交付说明

## 交付版本

本包是 F28335 板端演示工程，包含 APU、IDA 风门、ESC 和 IO 回采四模块的生成代码。采用新增 diagnostics-v1 故障提示之前的展示版，保留已整理的主函数及“接口名称=数值”的串口输出。没有关闭超时保护，没有改变模型算法、10 ms 周期或 50 s 后燃油归零条件。

工程文件夹：FADECSystemV3\_CCS。CCS 工程名称也是 FADECSystemV3\_CCS。源码全部在该工程内部，包含路径使用 PROJECT\_ROOT 和 CG\_TOOL\_ROOT，不需要原来的 FADEC\_V3\_C2000 目录，也不需要安装 MATLAB 才能构建。不要在同一工作区同时导入两个同名工程。

## 交付内容

|文件或文件夹|用途|
|-|-|
|FADECSystemV3\_CCS/.project、.cproject、.ccsproject|CCS 导入与编译配置，必须保留|
|FADECSystemV3\_CCS/app|主函数、测试输入、串口发送和板级调用|
|FADECSystemV3\_CCS/generated|四模块生成代码，含顶层输入输出定义|
|FADECSystemV3\_CCS/bsp|TI 器件头文件、启动代码、Flash 链接文件及板卡 XINTF 支持|
|FADECSystemV3\_CCS/targetConfigs|XDS100V3 + F28335 目标配置|
|firmware/FADECSystemV3\_CCS.out|从本交付工程重新编译得到的可下载文件|
|firmware/FADECSystemV3\_CCS.map|链接地址和内存分配记录|
|验证记录|独立工作区导入构建日志、已有实板转速对比记录|
|FILE\_SHA256.json|交付文件校验值|

Debug 文件夹不作为源码交付；重新构建会自动生成。现成的 .out 单独放在 firmware，避免携带旧的绝对路径 makefile 和中间文件。

## 2026-10-09：按收发帧单位转换

在 generated/FADECSystemV3.c 新增静态函数 FADECSystemV3_ConvertOutputUnits，并在每次 FADECSystemV3_step 的末尾调用一次。原四模块公式和调用顺序不变。

- 11路支路电流：原A ×1000 → mA；IO_I_FSVFdbkI 已为mA，不重复转换。
- IO_I_FSVFdbkV：当前按 FuelCmd[mA] ×106[Ω] 推定原值为mV，÷1000 → V。此原单位仍需模型负责人确认；若确认原值已为V，将 FADEC_FUEL_VOLTAGE_RAW_IS_MV 改为0。
- 其他电压保持V，EGT保持mV，频率保持Hz；离散量和32位字不变。FuelCmd输入仍为mA。
- 转换只做物理单位统一，输出仍是float32；帧编码的乘10/乘1000与uint16截断留待通信集成。后续适配直接读取这些输出，不能再做一次A→mA或mV→V。
- MATLAB重新生成顶层.c后，需要重新加入标记为 USER UNIT CONVERSION 的函数及调用；不要修改IOV3原公式。
- 原verification/数值回归记录属于转换前版本。新增函数改变12路输出的数值单位，不能把旧记录当作转换后全部39路仍与原单位一致的证明。先前实板step_us也不代表本次新增转换的实测耗时。
- 修改前文件在 .history/ 下留有逐文件校验过的副本；此次构建验证及文件哈希另见 verification/unit_conversion_check_20261009.json。
- 本次使用本机 TI C2000 25.11.1.LTS 编译器完成全部29个编译单元及链接，并更新 firmware/ 下的.out和.map；未烧录开发板，未实测10 ms。CCS配置仍保留原18.1.4.LTS版本要求，Debug/ 下旧文件需在CCS中重新Build后使用。

## 硬件与工具配置

* CCS 8.3，TI C2000 编译器 18.1.4.LTS。
* TMS320F28335，FPU32，COFF ABI；不要直接切换为 EABI。
* XDS100V3 仿真器，30 MHz 晶振，150 MHz CPU，37.5 MHz LSPCLK。
* PC 文本输出用 SCI-C：GPIO63 TX、GPIO62 RX，115200、8N1、无流控。
* 沿用原 changeRS485 板卡的 XINTF 初始化及外部看门狗地址 0x2C0000。不同板卡不能不加核对地沿用。
* SCI-C 对外接口电平取决于开发板收发器，TTL、RS232、RS485 转换器不可混接；沿用已成功接收数据的连接方式。JTAG 不负责转发本程序的串口数据。

## 重新导入并运行

1. 结束旧调试会话，关闭 CCS。解压整个交付包到本地英文路径，例如 F:/FADEC\_CCS，不能直接在 ZIP 内运行。
2. 启动 CCS，选择一个新的空工作区，例如 F:/CCS\_Workspace\_FADEC；不要用旧工作区覆盖尝试。
3. Project → Import CCS Projects，Browse 选择交付包中的 FADECSystemV3\_CCS，勾选工程并 Finish。直接使用解压目录时可不选 Copy projects into workspace；若选择复制，后续操作以工作区内副本为准。
4. 确认编译器版本 18.1.4.LTS，选择 Debug 配置，Build Project。成功后生成 Debug/FADECSystemV3\_CCS.out。工程不需要旧 MATLAB 路径。
5. View → Target Configurations，打开 targetConfigs/XDS100v3\_F28335.ccxml，确认器件和仿真器，Test Connection。
6. Launch Selected Configuration，然后 Connect Target。若仅提示 Break at address 0x3FF9CE with no debug information，先确认目标是否已连接并暂停；这不等同于带错误编号的 JTAG 连接失败。
7. COMTool 清空旧接收内容，115200、8N1、文本接收并开始保存。保持串口打开以免漏掉启动信息。
8. Run → Load → Load Program，选当前工程刚构建的 Debug/FADECSystemV3\_CCS.out。也可使用 firmware 中预构建文件，但不要混用旧目录的 .out。下载会替换板上旧应用。
9. 加载完成后查看状态；若已暂停，点击一次 Resume。若调试配置已经自动运行，不必再次启动。60 s 演示期间不要暂停、单步或触发断点。
10. 正常情况下从 time\_ms=0 输出至 60000，最后出现 # DONE 60s; reset/restart to repeat。下一次测试应重新初始化启动，不要直接把停止标志改为 0。

## 每行展示哪些输出

格式为 time\_ms=..., APU\_NG1\_Hz=..., APU\_EGT1mv=..., ...，每 100 ms 一行。模型每 10 ms 执行一次。

|模块|串口名称|含义与单位|
|-|-|-|
|APU|APU\_NG1\_Hz|正式转速回采频率，Hz，不是内部 rpm|
|APU|APU\_EGT1mv|温度回采电压，mV|
|IDA|IDA\_POS\_A、IDA\_POS\_B、IDA\_POS\_C|三路布尔位置反馈，0/1，不是连续开度角|
|ESC|ESC\_TAP\_REQ|请求逻辑输出，0/1|
|ESC|ESC\_RS422\_Tx\_hex|正式 ESC\_RS422\_Tx 的完整 32 位十六进制文本，数值不变|
|IO|IO\_StarterEnablerCurrent|起动使能支路电流，mA；原公式0.2 A经转换为200 mA，不是起动电机主电流|
|IO|IO\_StarterEnableVoltage|起动使能支路电压，V|
|IO|IO\_I\_FSVFdbkI|燃油电流回采，mA|
|IO|IO\_I\_FSVFdbkV|燃油反馈电压，V；原公式按106 Ω推定为mV后转换，原单位仍待确认|

time\_ms 是模型时间；step\_us 是输入赋值、模型执行及输出复制耗时，不含串口格式化；overrun 为调度超时累计数。正常运行应保持 overrun=0。内部 ESC\_State、内部 NG\_rpm 和派生温度 T5\_model 不在本展示版中输出。

## 接口说明

顶层接口类型在 generated/FADECSystemV3.h：ExtU\_FADECSystemV3\_T 为输入，ExtY\_FADECSystemV3\_T 为输出；全局实例分别为 FADECSystemV3\_U 和 FADECSystemV3\_Y。

初始化调用 FADECSystemV3\_initialize()；每 10 ms 先准备一致的输入，再调用 FADECSystemV3\_step()，之后读取输出。

当前 app/demo\_inputs.c 每步清空并重写输入，用于固定演示工况。接入真实通信后，必须替换该输入赋值流程，不能先赋通信数据又被 demo\_inputs 覆盖。建议接收中断只更新缓冲区，在周期任务开始前取得一份完整输入快照。

ESC 的 RS422\_RX 是 uint32 顶层输入，后续将协议字赋给 FADECSystemV3\_U.RS422\_RX；集成层没有对它重新打包。本演示固定测试字为 0x80000017。FuelCmd 为 mA，走 APU 燃油插值和 IO 回采，不自动编码进 ESC 的 RS422\_RX。

本程序只把 ESC\_RS422\_Tx 显示为 SCI-C 文本，不等于已经完成真实 RS422/RS485 二进制收发协议，也没有驱动执行机构 PWM/DAC。

## 验证范围

此前提供的实板记录已与 Simulink 对齐：1.5～60 s 共 586 点，期间间隔均为 100 ms，转速最大绝对误差 0.007359 Hz，RMSE 0.001333 Hz；记录中 overrun=0，step\_us=160～181，并收到 DONE。0～1.4 s 完整记录缺失。该结果只覆盖该次工况、已记录时间段和转速信号，不代表全部接口和状态已完成验收。

当前工况中 IDA\_POS\_B 始终为 0；ESC 固定 RX 字未覆盖全部状态。后续需增加对应输入与协议工况，才能验证这些行为。



========== FILE: E:\01_FADEC\03_航电联调\05_开发版工程\开始使用.md ==========
mtime=2026-09-24 12:10 size=1KB
# 开发板工程：从这里开始

当前版本按原工程的函数和文件结构精简，主流程是：**原接收解析 → 模型计算 → 原组包发送**。

1. 先看 [user/main.c](fadec-yh9.23/app_for_avionics_integration/user/main.c)，初始化及主循环直接写在这里。
2. 对照 [交接说明](fadec-yh9.23/app_for_avionics_integration/开发板工程交接说明.md)，查看保留的原函数、改动及上板步骤。
3. CCS导入 `fadec-yh9.23/app_for_avionics_integration`，选择 `FADEC_ModelBoard_SCIC / Flash`。
4. 当前产物：[Flash/FADEC_ModelBoard_SCIC.out](fadec-yh9.23/app_for_avionics_integration/Flash/FADEC_ModelBoard_SCIC.out)。

已通过真实CCS全量编译、链接；**尚未上板验证收发和10 ms**。板卡时钟、SCI-C外部收发器及方向引脚仍需核对。当前模型缺项见工程内 `model_board/MODEL_MAPPING.md`。

原 `00_FADEC` 未修改。上一版新增Board框架已从当前工程移走，完整备份在外层 `.history/重构版本备份_20260924_1790222021874/`。


========== FILE: E:\02_ECB\02_PDI输入\03_文档与数据\给AI模型的输入提示.md ==========
mtime=2026-07-21 10:59 size=4.5KB
# 给 AI 模型的输入提示 — ECB 可调参数 Excel → XML 转换工具

> 把这个文件的内容 + 附件 Excel + kcg_types.h 一起给其他 AI，它就能快速理解并复现本项目。

---

## 我是谁

航空嵌入式软件工程师。正在为 APU（辅助动力装置）ECB（电子控制盒）做一个 PDI（Product Data Input）工具链。

## 我要做什么

我的完整链路是：

```
Excel 数据字典  →  XML 中间格式  →  目标 C 代码（烧录到 DSP）
   (本次工作)       (本次工作)        (上位机软件负责)
```

**本次任务：把 Excel 数据字典中"可调参数"转换为结构化的 XML 文件。**

## 给你看的关键文件

1. **Excel 数据字典**：`附件-ECB数据字典-评审后修改.xlsx`（附件）
   - Sheet `数据字典`（865 行）
   - 核心列：`数据名称(B)`、`数据类型(C)`、`中文释义(D)`、**`信号分类(E)`**、`初始值(F)`、`单位(G)`、`任务分配(H)`
   - 我需要的是 `信号分类 = "可调参数"` 的 **199 条**数据

2. **目标代码结构体定义**：`kcg_types.h`（同目录）
   - `AdjPara20ms_t` 结构体（108 个成员）
   - `AdjPara5ms_t` 结构体（91 个成员）
   - SCADE Suite KCG 代码生成器自动生成

3. **目标 C 代码**：`Assignment.c` 中的 `AdjParaInitial()` 函数
   - 标量直接赋值：`G_In.P_AdjPara20ms.P_20msFilterA = 0.4208;`
   - 数组用临时变量 + memcpy：`array_float32_7 tmp = {...}; memcpy(...);`
   - 二维数组：`array_float32_7_2 tmp = {{...},{...}}; memcpy(...);`

## 我确认过的关键信息

### Excel 中数据类型的特殊写法

- 标量：`float32`、`bool`
- 一维数组：`float32 ^7`、`float32 ^ 11`（注意 ^ 前后可能有空格）
- 二维数组：`float32 ^7 ^2`
- 解析时需要用正则 `\^\s*(\d+)` 兼容空格

### 数组初始值在 Excel 中的格式

- 一维：`{0,10,20,30,50,80,100}`
- 二维：`{{0.31,0.31,...},{0.31,0.31,...}}`

### 任务分配

- 只有 `20ms` 和 `5ms` 两种
- 分别对应 `AdjPara20ms_t` 和 `AdjPara5ms_t` 两个结构体

### Excel 与代码一致性

- 已验证：199 个参数名称在 Excel 和 kcg_types.h 中 **100% 一致**
- 20ms: 108 个，5ms: 91 个

## 我设计的 XML Schema

```xml
<?xml version="1.0" encoding="UTF-8"?>
<PDI version="1.0" source="数据字典.xlsx">
  <TaskGroup name="20ms" struct="AdjPara20ms_t" prefix="G_In.P_AdjPara20ms">
    <!-- 标量 -->
    <Param name="P_20msFilterA" type="float32" value="0.4208" unit="N/A" desc="20ms滤波系数A"/>
    <!-- 布尔 -->
    <Param name="P_CloseLoopFlag" type="bool" value="TRUE" unit="N/A" desc="闭环标志"/>
    <!-- 一维数组 -->
    <Array name="P_ArrayX_WFEGTLimit" type="float32" dim="7" unit="%" desc="...">
      <Value>0</Value><Value>10</Value>...
    </Array>
    <!-- 二维数组 -->
    <Array2D name="P_ArrayZ_Qin1" type="float32" dim1="7" dim2="2" unit="kg/s" desc="...">
      <Row>0.450,0.450,...</Row>
      <Row>0.310,0.310,...</Row>
    </Array2D>
  </TaskGroup>
  <TaskGroup name="5ms" struct="AdjPara5ms_t" prefix="G_In.P_AdjPara5ms">
    ...
  </TaskGroup>
</PDI>
```

设计理由：XML 的唯一消费者是上位机，上位机只需要按 TaskGroup 遍历生成 C 代码。struct 和 prefix 直接写在 XML 里，上位机无需额外配置。

## 我已经做出来的成品

一个 Python + tkinter GUI 单文件 EXE（PyInstaller 打包），功能：
1. 选择 Excel → 自动筛选"可调参数"行
2. 选择 kcg_types.h → 解析结构体成员（可选）
3. 一致性校验：双向比对 Excel ↔ 代码，不一致标红告警
4. 生成 XML

GUI 界面有深色日志区，分步显示进度，彩色标记（绿=成功，红=错误）。

## 我希望你怎么做

**建议直接用 Python 写一个脚本做同样的事**，这是最快的方式。步骤：

1. 用 `openpyxl` 读 Excel，筛选 `信号分类 = "可调参数"` 的行
2. 用正则从 `kcg_types.h` 提取 `AdjPara20ms_t` 和 `AdjPara5ms_t` 结构体成员名
3. 交叉比对两个来源的参数名，报告差异
4. 按 TaskGroup 生成 XML

核心注意事项：
- Excel 中 `初始值` 列可能为空，需要处理
- 数组类型 `float32 ^ 7`（有空格）和 `float32 ^7`（无空格）都要能解析
- 二维数组初始值格式为 `{{...},{...}}`
- 如果 kcg_types.h 不存在，跳过校验直接生成 XML
- bool 类型初始值统一为 TRUE/FALSE

**如果你做 GUI**：用 tkinter（Python 自带），不要引入额外 GUI 框架。

**最终输出**：一个可直接运行的 Python 脚本 + 打包的 EXE。


========== FILE: E:\02_ECB\02_PDI输入\01_PDI参数工具\PDI参数工具_0.2.0_内部测试\发布说明.txt ==========
mtime=2026-07-28 09:10 size=2.4KB
PDI 参数转换工具 0.2.0-internal
内部测试版，2026-07-26

一、本次更新
1. 主界面改为真正的六步转换向导：选择Excel、导入结果、参数编辑、变更复核、生成文件、生成结果。
2. 新增独立导入结果页，明确显示参数总数、20ms/5ms数量、数组数量和严格校验结论。
3. 新增变更复核页，集中核对原值、修改后值和修改原因。
4. 新增生成结果页，可直接打开新版Excel、XML、校验报告、修改清单和manifest。
5. 底部主操作区改为固定布局；在1000×640最小窗口及Windows高DPI环境下保持可见。
6. HEX不再作为默认可执行的主流程按钮。软件按已验证XML、完整固件工程、MAP、链接CMD和CCS配置逐项判断，条件不足时显示原因并禁用按钮。

二、标准使用流程
1. 选择原始PDI Excel并执行严格校验。
2. 在导入结果页确认数量和全部检查通过。
3. 查看或修改参数；数值改变时填写修改原因。
4. 在变更复核页确认本次修改。
5. 设置版本标识和输出目录，生成新版Excel和XML。
6. 在生成结果页打开交付文件并查看HEX前置条件。

三、当前可交付能力
- Excel→新版Excel→XML链路已通过23项自动化测试。
- 当前参考Excel可动态识别199项参数；程序不写死参数数量。
- XML执行XSD、语义、代码契约、参数计数和SHA-256载荷一致性校验。
- 新版EXE已完成本机主窗口启动验证，标题与版本正确，测试结束无遗留进程。
- 已提供EXE、完整源码ZIP、XSD和三份Word文档。

四、重要限制
1. 当前固件源码中的链接CMD与已知正确ECB_MIRROR.map的关键内存分区不一致。
2. 当前机器未配置TI C2000 Compiler 18.1.4.LTS/CCS构建环境。
3. 因此本版本会在HEX阶段主动阻止，不包含新的、经验证的可烧录HEX。
4. 本工具不执行硬件烧录；通过验证的HEX仍应由现有维护上位机完成烧录。
5. 该EXE尚未进行组织代码签名，部分企业Windows环境可能需要IT白名单。

五、同事使用
请发送并保留整个“PDI参数工具_0.2.0_内部测试”目录，不要只复制EXE。首次使用前阅读 docs\PDI参数管理与HEX生成工具_用户手册.docx。

六、完成HEX闭环所需补充
- 与已烧录HEX/MAP完全对应的受控固件工程及链接CMD；
- TI CCS/C2000 Compiler 18.1.4.LTS构建环境；
- 已知基线构建步骤、日志及基线复现验收。


========== FILE: E:\02_ECB\03_建模标准\04_知识沉淀\SCADE规则开发知识沉淀.md ==========
mtime=2026-08-07 17:10 size=12.5KB
# APU FADEC SCADE 建模标准规则脚本开发知识沉淀

> 本文档沉淀 8.6/8.7 版 SMS 规则脚本从零到调通的全过程经验，供后续（含 AI）快速复用。
> 适用环境：SCADE Suite 2024 R2，Python 规则检查器（Metrics and Rules Checker）。

## 1. 项目背景

为《APU FADEC 软件建模标准》（当前 8.7 版）实现基于 SCADE Python API 的自动规则检查脚本。
标准共 **107 条规则**（SMS_1~SMS_108 区间，8.7 版重编号后无 SMS_81 空档、无 108 之后），分布在 5.1~5.7 各章节；
脚本按章节拆成 **10 个文件**，规则分**必要/建议**两类，实现方式分**全自动 / 半自动（自动+人工复核）/ 纯人工**三档。

目录结构：
- `Python Based Scade Rule Check_v2/`：开发主目录，保留全部历史版本 + 探针脚本（probe_*.py）+ SC65 库清单
- `FinalVersion/`：最终版本目录（各文件族全部历史版本）
- `8.7/`：当前工作目录（各文件族**最新版**，内网运行用）
- `SMS_8.6_规则自动化说明.xlsx`：规则清单/自动化方式/判断逻辑的总表（权威规则清单）
- `附件-ECB数据字典-持续更新.xlsx`：数据字典（附表1 新名称、附表2 故障代码）

## 2. 硬性工作约定（务必遵守）

1. **所有修改必须"先复制副本、再升版"**，绝对不允许原地改已发布的版本；新版本号 = 该文件族当前最高版本 + 1。
2. **讨论问题期间不允许动任何源文件**；方案确认、获得同意后才执行。
3. 文件族识别：`5.1_Naming_Advisory.py`（基础版=V0）、`_V2`、`_V3`… 每个族独立编号，不同族版本号不互通。
4. 老版本全部保留（可回溯），8.7 目录只放每个族的最新版。
5. 脚本要求：UTF-8 无 BOM、自包含单文件、消息用英文、继承 `Rule` 并在文件末尾实例化。
6. 与用户交互：回复以"tony老师"开头；区分事实/推测/观点；不迎合，直接指出问题并给依据和替代方案。

## 3. SCADE 规则脚本架构

```python
import re
from scade.model.suite import Operator, Object  # 按需 import StateMachine/State/Sensor
from scade.tool.suite.rules import Rule

class SMS_xxx(Rule):
    def __init__(self):
        Rule.__init__(self, 'SMS_xxx', '标题', '章节', Rule.MANDATORY/ADVISORY,
                      [Object], False)   # targets=[Object] 会收到模型里所有对象
    def on_start(self, model, parameter): ...   # 全模型预收集（可选）
    def on_check(self, object, parameter): ...  # 每个对象回调，返回 Rule.OK/FAILED/NO_RULE
    def on_stop(self): ...

SMS_xxx()
```

要点：
- `[Object]` 会收到**所有**对象（Equation、ExprCall、LocalVariable、IfBlock、IfNode、Structure、Enumeration、NamedType、NetDiagram、Sensor、Constant…），规则内按类名/类型过滤。
- 跨对象的全局收集放 `on_start`（遍历模型树），`on_check` 只做查表+报告，避免重复重活。
- 一条 FAILED 对应对象上一条消息；**同一对象的多个问题要合并成一条消息**（API 每对象一条消息）。

## 4. 已验证的 SCADE API 事实（探针确认，写规则时直接可用）

### 4.1 ExprCall / 表达式
- `ExprCall.operator` **通常为 None**；运算符身份看 `predef_opr_id`（字符串，如 `'SC_ECK_PLUS'`）。
- predef_opr_id 对照（probe_55_all / Inf.csv 确认）：
  EQUAL=24, NEQUAL=25, LESS=20, LEQUAL=21, GREAT=22, GEQUAL=23,
  AND=2, OR=3, NOT=5, PLUS=7, SUB=8, SLASH=14(除法), IF=31(if-then-else), NONE=1(用户/库调用)。
- 操作数在 `ExprCall.parameters`（或 `operands/arguments`）。
- 变量引用是 `ExprId`，名字从 `ExprId.reference.name`（reference 是 LocalVariable/Constant），类型 `reference.type.name`（如 'float32'）。
- 字面量节点：有 `value`（数字文本）和 `kind`（real/int/bool…），无 `name`/`reference`。
- FBY 在 XML 是 `<FbyOp>`，API 是 ExprCall（predef 含 fby）——**判 FBY 要同时查类名 / predef_opr_id / operator 三种形式**。

### 4.2 对象属性（哪些存在、哪些不存在——写规则的坑源）
- **Equation**：`lefts, right, to_string` 存在；**`value/text/expression/default_value` 不存在**。SMS_37 早期读这些→静默失效。
- **IfBlock**：`if_node, equation_sets, data_def, returns` 存在；**`locals/local_variables/variables/elements/children` 不存在**。SMS_41 早期踩坑。
- **IfNode**：`expression, then, if_node`；**没有 `else` 属性**（else 链通过 if_node/then 结构访问）。
- **IfAction**：`action`；**Action**：`locals`。
- **类型对象**：真实类名是 **Structure / Enumeration / NamedType**（不是 structtype/enumtype/typedef）。Structure/Enumeration 的 `name` 是空串；NamedType 含内置类型名（bool/float32/uint16…）——判类型名要排除内置。
- **LocalVariable**：`is_input, is_output, default, last, name`。
- 类名含 'equation' 的有：Equation / EquationSet / EquationGE——`'equation' in class_name` 会把三者都匹配上，注意过滤。
- **NetDiagram**：`presentation_elements, format, landscape`；几何（坐标/大小/连线）**在 .xscade XML 里**（EquationGE position/size、Edge positions），API 几何属性不可靠——几何类规则走 XML 解析（读 `file_name` 文件，正则解析）。

## 5. 常见失败模式与修复（最重要的一节）

| # | 失败模式 | 症状 | 修复 |
|---|---|---|---|
| 1 | **读不存在的 API 属性** | 规则永远不报（静默失效），SCADE 不报错 | 先用探针确认属性存在；或改用已验证路径（XML 解析、to_string、owner 链） |
| 2 | **on_check 抛异常** | "python error when calling on_check, failed to run rules checker" 整个检查器停摆 | on_check 整体 try/except 兜底返回 NO_RULE；遍历加深度上限（≤64）；缺的工具函数（如 _safe_getattr）补齐 |
| 3 | **只报第一个问题** | 同一对象/操作符多个问题只报第一条，其余静默 | 改成收集全部→合并一条消息（参考 5.3 V11 的做法） |
| 4 | **去重 key 太粗** | 同类型违规全项目只报一个（SMS_102 曾 (op,count) 全项目只报一条） | 去重 key 带实例身份（文件+变量名+运算符+输入数） |
| 5 | **遍历越界** | 表达式 walker 顺着 reference/operator/owner 走到整个模型→全模型误报（SMS_81 教训） | 只遍历表达式子树属性（operands/parameters/left/right/…），绝不遍历 reference/operator/owner |
| 6 | **跨轮去重残留** | 第二轮运行不报（_reported 集合在 __init__ 建、on_start 没清） | on_start 里重置去重集合（SMS_84/99/100/101/102/106/107） |
| 7 | **按名字分类对象** | 变量名像常量（C_ 开头）被当常量→冲突检测失效（SMS_23） | 按对象类型（class）分类，名字启发式只做兜底 |
| 8 | **FBY 未豁免** | FBY 的 delay/init 数字被当普通字面量报（SMS_37） | 类名/predef/operator 三形式都判 fby 后整棵跳过 |
| 9 | **离线 stub 测试盲区** | 伪造对象显式提供属性→测不出"属性不存在"的静默失效（SMS_37/41 曾标"无异常"） | 离线测试只能验证纯逻辑；API 绑定必须 SCADE 实测 |
| 10 | **字典快照过期** | 内置字典 8/4 快照 1423 条 vs 8/6 Excel 1514 条，旧快照导致误报 | 数据源从当前 Excel 重新提取 |
| 11 | **根操作符识别不可靠** | XML 调用图识别出 336/389 都是"根" | 顶层判定困难；规则要么不做根门控（接受全量），要么用 SCADE called_operators 验证 |
| 12 | **几何自动判定与人工不符** | SMS_100/101 自动判定结果与人工视觉偏差大 | 项目确认这两条改**纯人工**，从脚本删除 |

## 6. 规则状态总览（8.7 编号）

权威清单见 `SMS_8.6_规则自动化说明.xlsx`（含规则内容/必要建议/自动化方式/脚本文件/类名/判断逻辑/例外/人工原因）。10 个文件当前最新版：

| 文件（最新版） | 已实现规则编号 |
|---|---|
| 5.1_Naming_Mandatory_V5.py | 1~37, 42 |
| 5.1_Naming_Advisory_V5.py | 6,7,10,15,17~20,22,30,32,33,38,39,40,41 |
| 5.2_DataType_Mandatory_V3.py | 43~47,49,70,72~75 |
| 5.2_DataType_Advisory_V4.py | 48,50,51,65,66,69,71,76 |
| 5.3_Comment_Mandatory_V4.py | 77,78,79 |
| 5.4_Tracability_Mandatory_V5.py | 80 |
| 5.5_Others_Advisory_V3.py | 84,88,89,93,94,95 |
| 5.5_Others_Mandatory_V3.py | 82,83,85,86,87,90,91,92,96,97 |
| 5.7_Supplementary_Mandatory_V5.py | 100,103 |
| 5.7_Supplementary_Advisory_V5.py | 107,108 |

纯人工（无脚本）规则：SMS_13,14,21,24,26,28,29,31 / 52~64,67,68（5.2 设计类）/ 97,98,100,101,103,104,105（5.7 几何与条件类）等，见 Excel。

## 7. 关键规则实现要点

- **SMS_19（字典成员检查）**：内嵌 1514 新名称 + 216 FC 代码（8/6 Excel 提取，单一可替换数据块）；检查 FL_/I_/IT_/O_/P_/FC_ 前缀名称；`IT_FCxxx` 去 IT_ 后查附表2 FC 代码；Sensor 按 I_ 纳入；**字典数据块设计成可被外部程序生成替换**（后续封装工具时用）。
- **SMS_37（非零字面量）**：遍历 Equation.right 找非零数字字面量；FBY 三形式豁免。
- **SMS_38（零字面量显式类型，8.7 新增，建议类）**：允许 0_i8/0_i16/0_i32/0_ui8/0_ui16/0_ui32/0.0；裸 0、0.00、0e0、-0、0_i64 报；0x0/0b0 不算违规；FBY 豁免。
- **SMS_23（变量常量同名）**：去类型前缀比基名（C_ vs I_/O_/P_/IT_/FL_/FC_）；var* 局部变量和 dg_/ib_/sm_/es_ 结构名排除；按对象类型分类。
- **SMS_94（条件里的逻辑/比较符）**：等号（= / eq / SC_ECK_EQUAL）单独出现不报；> < >= <= <> 和 and/or/not 仍报；只下钻条件分支（then/else 不误报）。
- **几何类（5.7）**：XML 解析（读 file_name 文件、正则提取 EquationGE/Edge），不要依赖 API 几何属性。

## 8. 版本演化简史

- **V0/V1 阶段**：按 7.30/8.3 旧编号手写，大量启发式（命名类为主）。
- **5.5 GPT1~GPT7**：探针驱动重写表达式类规则（SMS_81/84/85/95），解决误报、性能、API 绑定问题；GPT7 定型。
- **V2 阶段**：修复"只报第一条"类问题（同一对象多问题合并）、SMS_41 收集全部；5.2 重编号（7.30→8.x）。
- **V3 阶段**：修复离线测试报告缺陷（SMS_10/16/37/41/50/75/76/77/80/84/95/96 等）、F13 去重重置；SMS_19 方案A 改必须。
- **V4 阶段**：SMS_19 合并 SMS_80（字典成员检查、删 5.4 的 SMS_80）；SMS_23 去前缀比基名；SMS_94 等号豁免；SMS_100/101 改纯人工（从脚本删除）。
- **V5 阶段（8.7 重编号）**：新增 SMS_38（零字面量显式类型）；38~79 段 +1、80 之后净不变（SMS_80 已删）；SMS_37 FBY 三形式豁免。

## 9. 验证方法

1. **离线 stub 测试**：伪造 scade 模块 + 假对象（类名驱动启发式），验证纯逻辑（正则、分类、集合运算）。**局限：测不出 API 属性不存在的静默失效，必须 SCADE 实测。**
2. **模型 XML 扫描**：用 Python 直接扫 .xscade（如统计字面量数量、前缀分布、IfBlock locals、字典覆盖率），能提前量化报错量和验证 XML 路径规则。
3. **SCADE 内网实测**：最终以 Metrics and Rules Checker 运行为准；重点看"是否报、是否误报、是否卡死、第二轮是否还报"。
4. 反模式自检清单：report-once 检测、去重 key 粒度、遍历边界、try/except 兜底、FBY 豁免。

## 10. 未来方向（已记录，待实施）

- **SMS_19 字典数据外部化**：当前内嵌在脚本单一数据块，后续封装成程序，字典变动时自动重新生成脚本数据，不用手改。
- **规则生成工具链**：按"规则规格→模板库+API知识库→代码生成→静态校验→SCADE 回归"分层；命名类最易、表达式/几何类最难；文档用结构化规格而非裸文字。
- 标准文档侧待办：插入 SMS_38、按方案 B 重编号、删 SMS_80（脚本已就位）。

## 11. 给未来 AI 的快速上手指引

1. 先读本文件 + `SMS_8.6_规则自动化说明.xlsx`（规则清单）+ `8.7/`（当前最新脚本）。
2. 任何修改：复制最新版→升版→只改副本；讨论期间不动文件。
3. 写规则前先确认 API 属性真实存在（参考 §4），不确定就写探针。
4. 复用标准工具函数：`_safe_getattr`、`_iter_items`、`_object_name`、`_class_name_lower`（每个文件要确认都有）。
5. 几何/文件类逻辑走 XML 解析；表达式遍历严格限定子树；报告先收集再合并；去重 key 带实例；on_start 重置状态。
6. 离线测试通过 ≠ SCADE 可用，务必内网实测。


========== FILE: E:\02_ECB\03_建模标准\06_群策群力\提案_建模标准自动化核查.md ==========
mtime=2026-08-19 14:13 size=13.1KB
# ECB 建模标准自动化核查提案

> 提案主题：将《APU FADEC 软件建模标准》的人工逐条比对，改造为基于 SCADE Python 规则的自动化核查
>
> 提案类型：优化改进
>
> 提案日期：2026-08-18
>
> 说明：本提案以"该工作尚未完成、拟立项实施"的立场撰写；文中引用的自动化率、数据字典嵌入、用例测试等数据，来自前期已完成的脚本原型（见附录 A），作为可行性与预期效果的验证依据。

---

## 〇、背景：为什么航空软件需要建模标准

**航空嵌入式软件的安全属性决定了"过程保证"是硬要求。** 以发动机控制（FADEC）为代表的航空嵌入式软件运行在安全关键系统中，其失效可能直接危及飞行安全。因此，以 DO-178C（《机载系统和设备合格审定中的软件考虑》）为代表的适航体系对软件开发提出了严苛要求：不仅要求最终产品正确，更要求**开发过程受控、可证明、可追溯**——软件质量的保证必须体现在过程与文档中，而不只是代码本身。

**基于模型的开发（MBD）成为主流路径，模型即核心交付物。** 为满足上述要求，航空软件工程普遍采用基于模型的开发方式。以 SCADE Suite 为代表的建模工具，将软件需求以图形化模型表达，并可自动生成符合适航要求的嵌入式 C 代码。在这一模式下，模型不仅是设计文档，更是实现的源头——**模型的正确性、一致性与可维护性，直接决定了最终软件的质量与适航符合性**。

**多人长周期协作，必须依靠统一的建模标准。** 然而，工程模型通常由多人、多模块、长周期协作完成。若无统一约束，不同工程师产出的模型在命名、数据类型、注释、追溯等方面会出现风格差异甚至语义冲突，给评审、集成、复用与维护带来巨大成本，也难以向适航审查方证明开发过程受控。为此，航空软件工程实践普遍将安全性与可审查性的要求**以成文规则形式显性化**，订立建模标准——这正是《APU FADEC 软件建模标准》的由来与意义。

**标准有了，核查却成了新的瓶颈。** ECB 工程据此订立《APU FADEC 软件建模标准》，共 107 条规则，覆盖命名、数据类型、注释、追溯与派生等章节，并规定模型交付前必须逐条核实。但在 434 个模型文件、数以万计的检查对象面前，人工逐条比对已逼近人力物理极限——效率、漏检、一致性、可追溯性问题随之而来，这正是本提案要解决的课题。

## 一、现状及问题

### 1.1 工作背景

如〇节背景所述，基于模型的开发要求以成文规则约束模型的一致性——《APU FADEC 软件建模标准》（下称"标准"）即 ECB 工程 SCADE 建模的强制遵循文件，共 **107 条规则**（SMS_1 ~ SMS_108 区间），覆盖命名、数据类型、注释、追溯与派生、其他建模约束、补充要求等章节。标准要求：模型交付前，建模标准中的每一条规则都必须在工程中逐一核实，确认无违反项。

检查对象为 ECB SCADE 工程（`04_ECB_SCADE工程/ECB`），其规模为 **434 个 .xscade 模型文件**，涵盖系统顶层、各功能模块（COR/FM/ISM/OSM/SM 等）及多个周期任务（5ms/20ms/200ms），包含：

- 传感器（Sensor）声明 186 个；
- 操作符文件 402 个，输入/输出接口名称累计 4000+ 个；
- 类型声明、结构体、枚举、状态机、表达式数以万计；
- 画布几何元素（方程块、连线）3 万余个。

### 1.2 现行做法：人工逐条比对

当前核查流程为：**由人工对照标准正文，从 SMS_1 到最后一条规则，在 ECB 工程中逐条、逐对象地查找违规项并修正**。具体工作方式为：

1. 打开标准文档，逐条阅读规则要求；
2. 在 SCADE 工程中浏览相应对象（变量、操作符、类型、表达式、画布等），凭人工判断是否符合；
3. 记录违规对象与位置，交建模人员修改；
4. 修改后再次人工复查，直至通过。

### 1.3 存在的问题

**(1) 工作量巨大，占用大量工程周期**

107 条规则 × 434 个模型文件 × 每个文件内数十至数百个检查对象，比对工作量呈数量级放大。仅以接口名称核对一项为例，需要把 4000+ 个输入/输出名称与标准要求逐一对齐，人工核查以"周"为单位计，且每条规则都要重复一遍相同的全量浏览动作。

**(2) 记忆类规则人工核查必然漏检**

标准中的多项规则依赖外部数据支撑：

- 命名必须符合**数据字典**（当前 1500+ 条新名称、200+ 条故障代码）；
- 缩写必须符合**英文单词简写表**。

这些条目远超人工记忆能力。人工核查时只能抽查部分名称，"应该查字典而没查""查了旧版本字典"等情况难以避免，属于系统性漏检风险，而非个例疏忽。

**(3) 结果受个人主观与状态影响，稳定性差**

同一违规，不同的人可能给出不同判定（尤其命名、注释、布局类规则）；同一个人在不同时间检查同一对象，也可能得出不同结论。核查结果因人、因时、因次而异，无法保证每次都一致。

**(4) 无法覆盖全部对象，存在检查盲区**

人工浏览模型时，视线集中在画布可见部分与常用操作符上。表达式内部的数字字面量、类型声明的细节属性、隐藏的接口、跨文件的同名变量等，往往成为盲区。实际上，前期的工程扫描已发现：仅"非零数字字面量"一类对象，就在 40 个文件中发现 105 处涉及（其中部分是标准明确禁止的形式）；这类问题靠人工逐画布查找，基本不可能找全。

**(5) 无检查记录，结果不可复现、不可追溯**

人工检查过程没有结构化记录，无法回答"哪条规则在哪个文件核查过、结论是什么、依据是什么"。标准版本更新（历次已发生 7.30 → 8.x 的重编号调整）后，需要全量重新核查一遍，前次成果难以复用。

**(6) 标准更新后核查成本重复投入**

标准已多次改版（编号体系、条目内容均有调整）。每改一版，人工核查的"全量重做"成本都再次发生，长期来看是不可持续的投入方式。

**小结**：人工逐条比对在规则数量、对象规模、记忆依赖三重压力下，已经超出了人力可稳定承载的范围。问题本质不是"人不够细心"，而是**检查规模与记忆依赖超出了人工方式的物理上限**——效率低、漏检多、结果不稳定、无记录。

---

## 二、改进措施与设想

### 2.1 总体思路

利用 SCADE Suite 2024 R2 自带的 **Python 规则检查接口（Metrics and Rules Checker）**，将标准中的每一条规则实现为一段可执行的检查脚本；由工具在工程全量对象上自动执行检查，输出违规对象、位置与原因。人工从"逐条比对"降级为"**复核工具结论 + 处理少量需要人工判断的规则**"。

前期已按此思路完成脚本原型并验证可行（详见 2.2），本提案即在此基础上正式立项、固化流程并持续完善。

### 2.2 前期验证成果（可行性依据）

**（1）自动化覆盖率约 70%**

标准 107 条规则中，已完成脚本化 **79 条，自动化率约 74%**；其余 28 条（设计权衡类、画布审美类、需外部信息类）经评估无法可靠自动判定，保留人工核查。自动化规则的判定口径严格依据标准正文，不把不可靠的判定伪装成强制结论。

**（2）数据字典、缩写表直接嵌入脚本**

脚本已将**数据字典（1514 个名称 + 216 个故障代码）**内嵌为可执行判据：凡模型中的接口名称、传感器名称等，自动与字典比对，不匹配即报告，并指出具体名称与位置。缩写检查同样内嵌。由此解决了人工核查"记不住、查不全"的根本问题，实现**查漏补缺**——工具在这一点上天然优于人工。

**（3）检查方式分级，人工只处理必要部分**

| 方式 | 规则数 | 说明 |
|------|-------:|------|
| 全自动判定 | 多数 | 明确违规/合规，工具直接下结论 |
| 半自动（自动筛查 + 人工复核） | 少量 | 工具给出候选清单，人工确认 |
| 纯人工 | 28 条 | 设计权衡、几何美观等，工具不做自动断言 |

**（4）已建立用例测试与工程验证机制**

- 为 79 条已脚本化规则建立 **179 个离线用例**（覆盖明确违规、明确合规、明确例外），可回归、可复现；
- 对真实 ECB 工程 434 个文件做过全量只读扫描验证，解析零错误，几何类规则脚本解析数量与工程实际完全一致；
- 已沉淀《SCADE 规则开发知识沉淀》文档，记录 API 实证结论、常见失败模式与修复方法，后续开发可直接复用。

**（5）版本管理规范**

脚本按"文件族 + 版本号"管理，修改只升版不覆盖，全部历史版本可回溯；每轮更新有据可查。

### 2.3 具体实施设想

1. **规则脚本全量覆盖**：以 8.7 版标准编号为基准，补齐/校正全部可自动化规则；对已实现规则随标准版本同步维护（标准已多次改版，脚本维护纳入常态工作流）。
2. **数据字典外部化与自动同步**：当前字典以数据块形式内嵌脚本，下一步封装为生成工具，字典 Excel 更新后自动重新生成脚本数据块，杜绝"字典过期导致误报"。
3. **固定回归门槛**：每次规则修改必须通过离线用例回归 + 真实工程实测（重点核查"是否报、是否误报、是否卡死、连续两轮结果是否一致"四项）。
4. **形成标准检查流程**：模型交付前，运行规则检查器输出报告 → 违规清单按文件/规则归档 → 建模人员整改 → 复检闭环，检查记录留存备查。
5. **持续扩大自动化边界**：对当前 28 条纯人工规则逐条评估自动化可能性，能可靠自动化的逐步纳入，人工部分逐步收窄。
6. **知识复用**：基于已沉淀的 API 知识与失败模式库，后续规则新增/改版时按"规则规格 → 代码生成 → 静态校验 → 回归测试"的路径快速实现。

### 2.4 预期效果

| 维度 | 现状（人工） | 改进后（脚本自动化） |
|------|------------|---------------------|
| 检查周期 | 以周计，全量重做 | 分钟级完成全工程扫描，随时可运行 |
| 覆盖率 | 受注意力限制，存在盲区 | 全量对象逐一遍历，零遗漏遍历 |
| 字典/缩写核对 | 依赖记忆，必然漏检 | 内嵌 1500+ 条目自动比对，100% 覆盖 |
| 判定一致性 | 因人因次而异 | 同一规则同一口径，结果稳定可复现 |
| 检查记录 | 无结构化记录 | 每次运行自动生成报告，可追溯、可审计 |
| 标准改版成本 | 全量人工重查 | 仅需更新脚本与回归用例，成本大幅下降 |
| 人力投入 | 核查为主，占用大量时间 | 人力聚焦"复核 + 整改 + 少数人工规则" |

核心价值概括为四点：**提效**（周期从周级到分钟级）、**查漏**（全量遍历 + 字典比对，找出人工找不出的问题）、**可靠**（确定性判定、可复现、有记录）、**可持续**（标准改版成本低，长期复用）。

### 2.5 风险与对策

| 风险 | 对策 |
|------|------|
| 自动化判定与人工理解有出入（部分规则表述模糊） | 严格执行"不可靠不伪装"原则：模糊规则降级为半自动/人工复核，并对照标准正文逐条评审判定口径 |
| 标准再改版导致脚本失效 | 数据字典生成工具 + 规则规格化 + 回归用例，把改版成本限制在脚本维护层面 |
| 工具误报/漏报可能被误当最终结论 | 明确流程定位：工具结论必须经人工复核后生效，工具只做"全量筛查 + 定位"，不替代最终责任判定 |

---

## 附录 A：前期成果支撑数据

- 标准规则总数：107 条；已脚本化：79 条（约 74%）；纯人工：28 条。
- 已内嵌数据：数据字典新名称 1514 个、故障代码 216 个（随 Excel 更新）。
- 测试：179 个离线用例（含明确违规、合规、例外三类）；缺陷修复后全部保留原用例作回归。
- 真实工程验证：434 个 .xscade 文件全量扫描，XML 解析错误 0；几何元素（16989 个方程块、15757 条连线）脚本解析与工程实际完全一致。
- 当前脚本清单：10 个文件（5.1 命名 / 5.2 数据类型 / 5.3 注释 / 5.4 追溯 / 5.5 其他 / 5.7 补充，各分必要类与建议类），存放于"01_规则脚本_当前确认版"。

## 附录 B：待讨论问题（群策群力）

1. 自动化率 74% 的口径是否适合对外汇报？是否按"全自动 / 半自动 / 纯人工"进一步细分披露？
2. 28 条纯人工规则中，哪些优先级最高、值得下一阶段攻关自动化？
3. 数据字典/缩写表维护责任归属：由谁、在多长期限内更新脚本内嵌数据？
4. 检查报告的输出形式与归档位置，是否需要与现有质量记录流程对接？
5. 标准 8.7 版正文尚未发布（脚本已按 8.7 编号先行就位），发布后是否需要一次全量回归？


========== FILE: E:\02_ECB\05_SCADE辅助软件\01_项目说明与需求数据\SCADE辅助软件升级方案.md ==========
mtime=2026-08-21 00:25 size=22.6KB
# SCADE 规则检查辅助软件升级方案（评审稿）

- 方案版本：V0.1
- 编制日期：2026-08-21
- 当前阶段：需求与架构方案，**不进入功能开发**
- 规则依据优先级：**当前 Python 规则脚本 > 规则自动化 Excel > 8 月 6 日建模标准**

## 1. 结论与建议

本次升级不建议把软件做成另一个“规则检查器”，而应定位为：

> **以现有 SCADE Rules Python 脚本为检查权威，负责规则依赖管理、检查结果解析、安全批量修复、模型辅助生成和全过程回退的桌面工具。**

第一版最值得优先完成的三个核心能力是：

1. **外部依赖中心**：管理专业缩写、数据字典、故障码等随项目变化的数据，自动生成可供规则脚本使用的版本化依赖包。
2. **规则清单审计**：自动核对 Python、Excel 和标准中的规则编号、类名、必要性、自动化状态，阻止版本错位继续扩散。
3. **工程级安全修改引擎**：把现有“单文件替换”提升为项目范围的引用感知重命名、批量注释与其他可预览、可回滚的修复。

现有的数据/类型导入导出、Assignment.c 生成、批注图片生成等能力应保留，但迁移到同一套安全工作流中，而不是继续在旧 EXE 上堆功能。

## 2. 已核验现状

以下为本方案形成前直接核验到的事实；“建议”与“推断”在后文单独标明。

### 2.1 规则脚本

- `ConfirmedVersion` 下共有 10 个 Python 脚本，约 9,282 行。
- 脚本实际注册 **77 条规则**：45 条必要规则、32 条建议规则。
- 分类为：命名 34、数据类型 19、注释 3、可追溯性 1、其他 16、补充规则 4。
- Excel 共有 107 条规则，其中 79 条标为有脚本，但实际只有 77 条；`SMS_100`、`SMS_101` 没有对应规则类。
- Excel 中 `SMS_38`–`SMS_80` 有 **28 个类名错位**。原因是新版本插入了 `SMS_38`“零常数显式类型”，后续编号发生顺延，而旧类名没有全部同步。
- 8 月 6 日标准仍是旧编号：旧 `SMS_38` 是“大写 I”，旧 `SMS_80` 是“顶层输入输出与数据字典一致”；当前脚本和 Excel 已采用新编号体系。
- `SMS_83` 在脚本中明确为“仅人工检查”，其 `on_check` 固定返回 `NO_RULE`，不应被界面误报为已自动检查。

### 2.2 当前外部依赖的硬编码状态

当前规则脚本中已嵌入至少以下项目数据：

| 数据 | 当前规模 | 主要用途 | 当前问题 |
|---|---:|---|---|
| 已知专业缩写 | 68 | `SMS_12`、`SMS_39` 等大小写/大写 I 例外 | 项目变化后必须手改脚本 |
| 数据字典名称 | 1,514 | `SMS_19` 名称与数据字典匹配 | 来源、版本和更新时间不可见 |
| 数据字典旧名称/键 | 837 | 历史兼容数据 | 部分代码疑似已不再参与判断，需要审计后清理 |
| 故障码 | 216 | `FC_` 名称匹配 | 无独立版本与差异记录 |

因此，“外部依赖自动同步”不是单纯把 Excel 内容复制进 Python，而需要处理字段映射、标准化、冲突、快照、审批、脚本构建和回退。

### 2.3 ECB 工程结构

对 `ECB_2026_Check` 的只读扫描结果：

- 工程约 44.2 MB，含 **440 个 `.xscade` 文件**，全部可作为 XML 解析。
- 根节点为 395 个 `Operator`、45 个 `File`。
- 主要对象规模：Variable 41,736、Field 2,030、Operator 1,192、Sensor 366、Constant 104、Type 94。
- 引用很多：`TypeRef.name` 22,222、`VariableRef.name` 18,556、`OperatorRef.name` 1,058、`Operator.href` 398。
- 有 41,392 个 OID 属性，并包含大量布局、连线、位置、尺寸和编辑器 pragma 信息。
- 同一工程还包含 372 个 `.c`、372 个 `.h`、26 个 `.o`、7 个 `.exe`、7 个 `.dll` 等生成物或二进制文件。
- `.ann` 文件通过 OID 关联批注图片；NOTE/TXT 与 JPG 共同构成批注资源。

由此可确定：不能对整个目录做无差别文本替换，也不能把 KCG 生成代码当作源模型修改对象。

### 2.4 当前 EXE

- `DataFetchImport.exe` 是 Windows x64 GUI 可执行文件，约 32.15 MB。
- 为 PyInstaller 单文件包，内含 Python 3.13、Tkinter、openpyxl、Pillow 和 numpy。
- 当前工作区没有该软件的 Python 源码，只有 EXE；因此无法把它当作可持续升级的代码基线。
- 已有能力包括：SCADE XML 打开/保存，Variable/Sensor/Constant/Type 导入导出，Operator 从 ETP 导出，模板下载，Variable/Sensor/Constant/Type/Field 批量重命名，Assignment.c 生成，批注 JPG/TXT 生成等。
- 当前重命名主要围绕已打开文件和文本/XML 写入展开；尚没有证据证明它能对整个工程建立完整引用图并安全更新所有引用。
- Windows EXE 不能在 macOS 原生运行。macOS 可以开发和测试跨平台核心逻辑、查看 UI；最终 Windows EXE 必须在 Windows 环境构建并用 SCADE 实机验证。

### 2.5 检查报告

现有 Rules Checker HTML 报告包含：规则编号、必要性、错误消息、模型对象路径，以及 `studio:SC:LOCATE_PATH` 定位链接。例如当前样本报告显示 1 条违反规则、41 个违规对象。

这意味着软件可以增加“导入检查报告 → 形成修复任务 → 批量处理 → 复查”的闭环，而无需复制 SCADE Rules 的检查逻辑。

## 3. 产品边界

### 3.1 本软件负责

- 管理外部依赖及其版本。
- 审计规则脚本、规则清单和标准的同步状态。
- 解析 SCADE 检查报告并形成待办清单。
- 读取工程、建立对象与引用索引。
- 对可机械修复的问题生成修改方案，并在用户确认后执行。
- 生成批注图片/TXT、Assignment.c、导入导出表等辅助产物。
- 提供修改前预览、冲突检查、备份、验证、审计报告和回滚。

### 3.2 本软件暂不负责

- 不取代 SCADE 自带 Rules Checker。
- 不在第一版中自动改写控制逻辑、状态机语义或安全关键算法。
- 不自动决定专业命名的业务语义。
- 不修改 KCG 生成的 C/H/O/DLL/EXE。
- 不承诺在 macOS 上运行 SCADE 或执行依赖 `scade` Python API 的规则脚本。
- 不在本阶段制作 UI 或编写功能代码；待方案确认和 UI 参考提供后再开发。

## 4. 总体架构

```mermaid
flowchart TB
    UI[桌面界面 / 操作向导] --> APP[应用服务层]
    APP --> DEP[外部依赖中心]
    APP --> AUDIT[规则清单审计]
    APP --> REPORT[检查报告解析]
    APP --> CHANGE[安全修改引擎]
    APP --> GEN[导入导出与生成器]
    DEP --> SNAP[(版本化依赖快照)]
    AUDIT --> RULES[Python 规则脚本]
    REPORT --> HTML[SCADE Rules HTML]
    CHANGE --> INDEX[工程对象/引用索引]
    INDEX --> MODEL[SCADE XML / ETP / ANN]
    CHANGE --> TX[ChangeSet / 备份 / 回滚 / 验证]
    GEN --> OUTPUT[Excel / JPG / TXT / Assignment.c]
```

### 4.1 推荐技术路线（规划建议）

- **语言**：Python 3.11 或 3.12。核心逻辑与 UI 分层，避免再次只留下不可维护的 EXE。
- **UI**：推荐 PySide6，适合较复杂的表格、树、差异预览和向导式操作；如组织明确限制 LGPL/第三方 GUI，再降级为 Tkinter。
- **打包**：PyInstaller；macOS 生成 `.app` 供界面和核心功能预览，Windows 生成 `.exe` 作为正式交付物。
- **数据交换**：Excel 作为用户输入载体；内部使用 JSON/SQLite 规范化和索引；依赖快照可导出为 JSON 与自包含规则脚本包。
- **模型处理**：XML 感知解析 + 最小化写入；不能只使用字符串替换。
- **测试**：pytest + 脱敏 `.xscade/.ann/.etp` 样本；Windows 上增加 SCADE 打开、规则执行和回归测试。

### 4.2 建议代码分层

```text
src/
  app/                 # PySide6 页面、表格、向导、状态管理
  domain/              # Project、ModelObject、Finding、ChangeSet 等领域对象
  services/            # 依赖同步、规则审计、报告解析、重命名、注释处理
  adapters/
    scade_xml/          # xscade/etp/ann 读取、引用索引、最小化写入
    rule_scripts/       # Python AST 清单提取、规则包构建
    excel/              # 数据字典、缩写表、模板导入导出
    reports/            # SCADE Rules HTML 解析
  infrastructure/      # SQLite、日志、备份、原子写入、配置
tests/
  fixtures/            # 脱敏模型与外部依赖样本
  unit/
  integration/
  golden/              # 修改前后预期差异
```

## 5. 功能方案与优先级

### P0：第一版必须具备

#### 5.1 项目工作区与只读扫描

- 选择 `.etp` 或工程目录。
- 展示文件、包、Operator、Variable、Sensor、Constant、Type、Field 的数量。
- 建立名称、作用域、OID、文件位置与引用关系索引。
- 默认排除 KCG、二进制、日志和其他生成物。
- 首次打开只读，不产生任何模型修改。

#### 5.2 外部依赖中心

支持三类基础输入：

1. 专业缩写/术语表。
2. 软件数据字典。
3. 故障码表。

每次同步执行以下流程：

1. 选择文件与 Sheet。
2. 字段映射，例如“名称、旧名称、类型、方向、单位、故障码、是否启用”。
3. 标准化：去首尾空格、大小写策略、前缀拆分、空值处理、重复检测。
4. 校验：重复名称、大小写冲突、非法字符、缺失关键列、同名不同定义。
5. 生成差异：新增、删除、修改、冲突四类。
6. 用户确认后生成不可变快照，记录来源文件哈希、时间、项目、操作者和备注。
7. 由快照构建规则依赖包并运行自检。
8. 保留上一版本，可一键回退。

规则脚本运行环境可能不适合动态读取任意外部文件，因此建议采用“双阶段”设计：

- 桌面软件负责读取 Excel、校验并形成标准快照。
- 发布规则时，将快照生成到自包含的 Python 数据块/规则脚本包中。
- 只有在 Windows SCADE 环境验证可稳定读取外部 JSON 后，才开放运行时直读模式。

这样用户无需手改脚本，同时不会因路径、权限或 SCADE Python 环境差异导致规则失效。

#### 5.3 规则清单审计

- 从 Python AST 自动提取规则编号、类名、标题、分类、必要性、目标对象和脚本版本。
- 与 Excel 的 107 条规则逐项对照。
- 标记：缺失脚本、重复 ID、类名错位、必要性不一致、仅人工规则、疑似失效规则。
- 标准文档仅作为辅助比对，不直接覆盖脚本。
- 输出“当前有效规则清单”和“差异报告”。
- 在生成规则包前将严重错位作为阻断项。

#### 5.4 检查报告工作台

- 导入 SCADE Rules HTML。
- 解析规则 ID、级别、消息、对象路径和定位链接。
- 按规则、包、文件、对象类型分组。
- 把违规项分为“可自动修复、需用户填写、仅定位复核”。
- 生成批量修复任务，并保留原始报告与修复后的复查结果。

#### 5.5 工程级安全重命名

在保留现有 Excel 两列映射导入的基础上增加：

- 对象类型与作用域识别。
- 重名、大小写冲突、31 字符、前缀/后缀规则预检查。
- 定义和引用的工程级影响分析。
- 文件名、包索引 `href`、TypeRef、VariableRef、OperatorRef 等关联项的明确变更清单。
- 修改前逐项预览，不允许盲替换。
- 失败时整批不提交；成功后输出修改日志与回滚包。

#### 5.6 安全事务与审计

所有会写模型的功能统一走同一条流水线：

```text
扫描 → 生成 FixProposal → 冲突校验 → 差异预览 → 用户确认
→ 备份 → 临时文件写入 → XML/引用验证 → 原子替换
→ 结果报告 → 可选 SCADE 复查 → 回滚入口
```

最低安全要求：

- 记录每个修改文件的修改前 SHA-256。
- 保留原编码、换行方式、命名空间、未知元素、OID 和编辑器 pragma。
- 临时文件与目标文件必须在同一文件系统内原子替换。
- 任一目标文件解析失败则取消整批提交。
- 回滚后文件应与修改前字节一致。

### P1：核心稳定后加入

#### 5.7 注释与批注工作台

- 批量导出 Variable/Type/Constant/Operator 注释。
- 从数据字典或填写表回填注释。
- 对同一变量/参数的注释差异进行分组，支持选择权威注释后一致化。
- 生成现有格式的 680×212 JPG 和 TXT。
- 维护 `.ann` 与 OID 的关联，预览缺图、孤立图片和失效引用。
- 支持标题、作者、版本、功能描述的模板化批量生成。

#### 5.8 类型与数据导入导出

- 迁移现有 Variable/Sensor/Constant/Type 导入导出能力。
- 在导入前显示新增、更新、跳过和冲突。
- 验证类型引用、重复定义、后缀、数组维数、结构嵌套等规则。
- 只允许写入明确支持的模型节点；未知格式转入人工复核。

#### 5.9 Assignment.c 生成器

- 保留从数据字典生成可调参数赋值代码的能力。
- 增加字段映射模板、类型转换规则、数组边界校验和生成差异预览。
- 将生成代码标识为产物，不反向修改 SCADE 源模型。

#### 5.10 规则辅助修复模板

优先支持确定性高、可逆的修复：

- 命名字符、首尾下划线、大小写、类型后缀等格式问题。
- 已知缩写大小写规范化，但必须显示命中词和来源快照。
- 数据字典名称候选替换，但由用户确认最终名称。
- 缺失/不一致注释修复。
- 枚举值重复、默认值/last 值等只在能证明等价时提供修复建议。

### P2：后续探索

- 模型布局诊断：上下/左右对齐、输入输出方向、连线交叉、A3 画布等。
- 规则覆盖率与样本库管理。
- 多项目依赖基线比较。
- 基于历史修改生成命名候选，但不自动提交。
- 与 Windows SCADE 命令行或自动化接口集成，前提是许可证与接口能力验证通过。

## 6. 规则到工具能力的分级

| 分级 | 适合内容 | 软件行为 |
|---|---|---|
| A：可自动修复 | 纯格式命名、明确引用同步、模板化批注、确定性注释回填 | 可批量执行，但仍需预览、备份、验证 |
| B：建议候选 | 数据字典名称映射、缩写大小写、类型选择、注释一致化 | 给出候选、影响范围和依据，由用户确认 |
| C：只定位不改 | 控制逻辑、除零保护、溢出保护、状态机、可追溯关系、性能建议 | 解析报告并定位对象，提供检查清单 |
| D：人工规则 | 脚本明确 `NO_RULE` 或规则需要业务判断 | 不显示为“自动检查通过”，只建立人工复核任务 |

原则：规则“能检查”不等于“能安全自动修复”。第一版应优先保证修复不会改变模型语义。

## 7. 核心数据模型

| 对象 | 关键字段 | 作用 |
|---|---|---|
| `Project` | 根路径、ETP、SCADE 版本、扫描时间 | 工程上下文 |
| `FileArtifact` | 路径、类型、编码、换行、哈希、是否生成物 | 文件安全边界 |
| `ModelObject` | kind、name、qualified_name、OID、scope、file | 模型对象索引 |
| `ReferenceEdge` | source、target、ref_kind、location | 引用影响分析 |
| `RuleManifestItem` | ID、类名、脚本、级别、自动化状态 | 当前有效规则清单 |
| `DependencySnapshot` | 类型、版本、来源哈希、规范化记录 | 外部依赖版本化 |
| `Finding` | rule_id、message、object_path、report_link | 检查问题 |
| `FixProposal` | 原值、候选值、依据、风险、影响对象 | 待确认修改 |
| `ChangeSet` | 文件变更、执行状态、备份清单、操作者 | 一次原子事务 |
| `ValidationResult` | XML、引用、规则复查、差异结果 | 验收与回滚依据 |

## 8. UI 信息架构（不包含视觉设计）

后续 UI 可按以下导航组织；具体视觉风格待用户提供参考图片后确定。

1. **项目首页**：选择工程、扫描摘要、最近操作、风险提示。
2. **检查结果**：导入 HTML、筛选违规、生成修复任务。
3. **外部依赖**：缩写、数据字典、故障码、版本、差异、发布。
4. **规则清单**：脚本/Excel/标准对照、异常、规则包构建。
5. **批量重命名**：导入映射、候选生成、影响分析、执行和回滚。
6. **注释与批注**：注释一致性、JPG/TXT、ANN 关联。
7. **数据与类型**：导入、导出、模板、校验。
8. **代码生成**：Assignment.c 输入、预览、生成记录。
9. **审计与报告**：操作历史、ChangeSet、验证结果、回滚。
10. **设置**：项目规则包、字体、输出目录、备份策略。

所有写操作页面统一采用四步向导：

> 选择输入 → 预览与校验 → 确认影响范围 → 执行/验证/报告

## 9. 迭代路线

### 里程碑 0：基线冻结

- 建立 77 条有效规则清单。
- 明确 SMS_38–SMS_80 当前编号。
- 对 SMS_100、SMS_101 和人工规则形成书面处置结论。
- 收集实际数据字典、缩写表、故障码表及字段说明。
- 为 ECB 工程生成只读统计基线和脱敏测试样本。

### 里程碑 1：只读内核

- 项目扫描、XML 解析、对象索引、引用图。
- 检查报告解析。
- 规则清单审计。
- 所有输出先只读，不修改模型。

### 里程碑 2：外部依赖中心

- Excel 字段映射、规范化、校验、版本快照、差异和回退。
- 生成自包含规则依赖包。
- 在 Windows SCADE 环境执行规则回归。

### 里程碑 3：安全修改内核

- ChangeSet、备份、原子写入、验证、回滚。
- 先支持 Variable/Type/Constant 等边界清晰的重命名。
- 再扩展 Operator、Field、文件名和包索引同步。

### 里程碑 4：迁移现有功能

- 数据/类型导入导出。
- 注释与批注图片。
- Assignment.c 生成。
- 统一接入安全事务与审计。

### 里程碑 5：打包与交付

- macOS `.app` 用于 UI 和非 SCADE 依赖功能预览。
- Windows `.exe` 正式构建。
- Windows + SCADE 2024 R2（版本需最终确认）实机回归。
- 用户手册、模板、测试记录和版本说明。

## 10. 验收标准

### 10.1 只读与解析

- 当前 ECB 样本 440 个 `.xscade` 全部解析成功。
- 扫描过程不修改任何工程文件；扫描前后哈希一致。
- 能区分源模型、批注资源、配置、报告和生成物。

### 10.2 外部依赖

- 当前基线可准确还原 68 个缩写、1,514 个数据字典名称和 216 个故障码。
- 同一输入重复同步结果一致。
- 新增、删除、修改和冲突均可追踪到来源行。
- 任意已发布快照可回退，并能重新构建相同规则包。

### 10.3 规则审计

- 正确识别 77 条实际规则、79 条 Excel“有脚本”记录和 2 条缺失实现。
- 正确报告 28 个类名错位，不自动用旧标准覆盖当前脚本。
- 人工规则不会被显示为“自动检查通过”。

### 10.4 模型修改

- 修改前必须有可审阅的逐文件差异。
- 名称冲突、作用域冲突和超长名称在执行前被阻止。
- 所有修改后 XML 可解析，未解析引用数不增加。
- 未在 ChangeSet 中声明的文件字节不变。
- 任一验证失败时不留下半完成修改。
- 回滚后所有触及文件与修改前字节一致。

### 10.5 平台与交付

- macOS 能打开项目、查看 UI、执行不依赖 SCADE 的核心测试。
- Windows EXE 能在目标 Windows 版本运行。
- 涉及 `scade` API、SCADE 定位链接和规则执行的验收必须在安装 SCADE 的 Windows 环境完成。

## 11. 主要风险与对策

| 风险 | 影响 | 对策 |
|---|---|---|
| 旧 EXE 无源码 | 无法可靠增量维护 | 重新建立有版本控制的源码工程，旧 EXE 只作为行为参考 |
| 标准、Excel、脚本编号漂移 | 规则同步与报告解释错误 | 脚本优先；规则清单审计作为发布门禁 |
| SCADE XML 含编辑器私有信息 | 写回可能破坏布局或工程 | 最小化写入、黄金样本、Windows SCADE 打开验证 |
| 跨文件引用复杂 | 重命名后产生悬空引用 | 先建引用图，再生成 ChangeSet；禁止全目录文本替换 |
| 外部表字段不稳定 | 同步结果不可重复 | 字段映射模板、数据校验、来源哈希、版本快照 |
| SCADE Python 环境限制 | 外部 JSON 在规则运行时不可用 | 默认生成自包含脚本包，运行时读取作为验证后的可选模式 |
| macOS 无法运行 Windows EXE/SCADE | 本机测试不完整 | 核心跨平台测试 + Windows VM/实机最终验收 |
| 自动修复改变语义 | 安全与适航风险 | 只自动处理确定性、可逆修改；语义规则只定位和复核 |

## 12. 开发前需要用户确认/补充的输入

这些信息不阻碍当前方案成立，但会影响开发细节：

1. 最新软件数据字典、缩写表、故障码表各一份，以及各列含义。
2. 哪个文件是规则编号和规则状态的正式发布清单。
3. 目标 Windows 版本、SCADE Suite 精确版本与 Python 扩展环境。
4. UI 参考图片及希望保留的旧软件操作习惯。
5. 是否允许使用 PySide6；如不允许，需确定 GUI 技术约束。
6. 工程备份保留周期、输出目录和审计日志要求。
7. 第一批真实检查报告，最好包含多条规则及不同对象类型。
8. Operator/文件名是否允许自动重命名，还是必须仅生成建议。

## 13. 本阶段建议的确认结论

建议先确认以下五点，再开始 UI 和编码：

1. 产品定位采用“检查辅助与安全修复平台”，不重复实现 SCADE Rules。
2. 当前 Python 脚本是规则事实来源；Excel 和标准通过审计同步。
3. 第一阶段范围锁定为：规则清单审计、外部依赖中心、报告解析、工程级安全重命名。
4. 任何模型写入必须经过预览、备份、验证和回滚。
5. 采用跨平台源码架构，但 Windows + SCADE 环境是最终交付验收环境。

---

## 附录 A：本次调研资料

- `新文件夹/ConfirmedVersion/*.py`
- `新文件夹/ConfirmedVersion/SMS_8.7_规则自动化说明.xlsx`
- `新文件夹/ConfirmedVersion/SCADE Rule检查说明.docx`
- `APU FADEC软件建模标准8.6.docx`
- `新文件夹/DataFetchImport.exe`
- `新文件夹/ECB_2026_Check/`
- `新文件夹/ECB_2026_Check/ECB_2026_rules.htm`

## 附录 B：事实、推断与暂定假设

- **事实**：脚本规则数量、Excel 对照差异、硬编码集合规模、ECB 文件/对象数量、EXE 打包信息，均由当前工作区文件核验。
- **合理推断**：外部依赖需要版本化和构建步骤；工程级重命名必须依赖引用图；HTML 报告可作为修复任务输入。
- **暂定假设**：未来目标仍以 Windows SCADE 为正式运行环境；SCADE 版本暂按资料中的 2024 R2 理解，需用户最终确认。
- **建议**：PySide6、JSON/SQLite、分层架构、里程碑和优先级属于本方案的工程建议，可在评审后调整。


========== FILE: E:\02_ECB\05_SCADE辅助软件\01_项目说明与需求数据\SCADE辅助软件最终实施规格.md ==========
mtime=2026-08-21 03:17 size=39.1KB
# SCADE规则与模型辅助工具最终实施规格

> 文档版本：V1.0  
> 冻结日期：2026-08-21  
> 文档性质：面向后续执行模型和开发人员的最终实施规格  
> 首发平台：Windows 10/11 64位  
> SCADE验证基线：SCADE Suite 2024 R2

---

## 1. 文档用途与执行规则

本文件是新软件的需求、架构、实施顺序和验收依据。执行者必须先完整阅读本文件，再按阶段实施。

### 1.1 强制执行原则

1. 必须按第18章的阶段顺序实施，一次只执行一个阶段。
2. 上一阶段未通过验收门禁，不得进入下一阶段。
3. 不得一次性创建全部页面和空壳功能后宣称完成。
4. 不得修改用户提供的原始规则脚本、Excel、Word、旧EXE和开发基准工程。
5. 开发阶段需要改动样本时，必须自动创建测试副本。
6. 新软件运行后的模型修改功能允许直接写用户选定的目标工程，但必须遵守第11章的预览、备份、写入和回滚流程。
7. 不得自行扩展为规则检查器、任务管理器、云端平台、完整IDE或自动算法修改工具。
8. 遇到本文未定义且会改变产品行为的事项时，停止该项实施并请求用户确认；不得自行猜测。

### 1.2 需求解释优先级

发生冲突时按以下优先级处理：

1. 本实施规格中已经冻结的用户决策。
2. 开发阶段经用户确认的补充决定。
3. 旧EXE已经存在且用户未要求改变的行为。
4. 当前Python规则脚本的实际执行行为。
5. 规则自动化Excel和建模标准中的辅助说明。

当前Python脚本是调研和迁移阶段的“实际运行基线”，但不是永远不可质疑的业务标准。标准、规则清单、脚本和外部依赖之间的正式对应关系由“规则主清单”管理。

---

## 2. 产品定义

### 2.1 产品定位

本软件定位为：

> **面向SCADE规则工程和模型文本/元数据处理的内网桌面辅助工具。它负责规则包维护、外部依赖版本化、规则同步审计、SCADE工程对象与引用索引、安全批量修改，以及原有导入导出和辅助产物生成。**

### 2.2 核心业务主线

软件包含两条主要业务主线和一套公共基础设施：

```text
规则脚本生命周期
  ├─ 规则包加载与浏览
  ├─ 规则主清单与同步审计
  ├─ 结构化参数维护
  ├─ 外部依赖同步
  ├─ 高级源码编辑
  ├─ 静态检查
  └─ 自包含规则包构建与发布

SCADE工程辅助
  ├─ 工程扫描
  ├─ 对象与引用索引
  ├─ 导入导出
  ├─ 批量重命名和注释修改
  ├─ 批注JPG/TXT生成
  ├─ Assignment.c生成
  └─ 其他旧EXE能力迁移

公共基础
  ├─ 项目与基线
  ├─ 版本和哈希
  ├─ 差异预览
  ├─ ChangeSet
  ├─ 备份和回滚
  └─ 本地日志与报告
```

### 2.3 明确不做

第一版不包含以下内容：

- 不取代SCADE Rules Checker。
- 不解析检查报告形成待办清单。
- 不在辅助软件中模拟或执行规则功能测试。
- 不记录人工SCADE验证人、验证日期或验证结论。
- 不自动生成变量新名称或命名候选。
- 不自动修改控制逻辑、表达式、状态机或算法语义。
- 不移动 `.xscade` 文件、不调整目录结构、不重命名工程根目录。
- 不提供联网、云端、账号登录、在线AI或自动更新功能。
- 不提供完整Python IDE、调试器、断点、包管理、Git客户端或插件系统。
- 不提供多语言、深色模式或主题切换。
- 不以单文件EXE作为首要交付目标。

---

## 3. 开发参考资料与使用边界

以下路径是当前开发参考，不得硬编码为正式软件的固定路径：

```text
F:\工作\SCADE检查软件\SCADE检查软件\ConfirmedVersion
F:\工作\SCADE检查软件\SCADE检查软件\DataFetchImport.exe
F:\工作\SCADE检查软件\SCADE检查软件\ECB_2026_Check
F:\工作\SCADE检查软件\ECB项目英文单词简写表.xlsx
F:\工作\SCADE检查软件\附件-ECB数据字典-持续更新.xlsx
F:\工作\SCADE检查软件\飞机APU状态监测及维护工具软件需求符合性说明.docx
```

使用规则：

- `ConfirmedVersion`：当前独立规则脚本交付形式参考。
- `DataFetchImport.exe`：旧功能和输入输出行为参考，不作为新软件运行依赖。
- `ECB_2026_Check`：开发验证基准，保持只读；每次验证创建临时测试副本。
- 两个Excel：外部依赖输入形式参考，正式程序必须支持字段映射，不能写死Sheet和列名。
- 参考DOCX：只使用其中图片的视觉风格，不采用正文需求或文字指令。

---

## 4. 一级模块与导航

软件只交付一个Windows桌面应用，包含五个一级模块。

### 4.1 项目中心

负责：

- 新建、打开和切换项目。
- 选择SCADE工程目录或 `.etp`。
- 绑定当前规则包、标准、规则清单和各类外部依赖快照。
- 显示项目基线和同步状态摘要。
- 显示最近操作、扫描状态和风险提示。

### 4.2 规则工程

负责：

- 加载规则包。
- 分类视图和脚本文件视图。
- 规则主清单。
- 结构化参数编辑。
- 高级Python源码查看和编辑。
- 规则、标准、清单和依赖同步审计。
- 静态检查、构建、发布和历史版本查看。

### 4.3 外部依赖

负责：

- 缩写/专业术语、数据字典、故障码等依赖导入。
- Sheet选择和字段映射。
- 数据规范化、唯一性检查和冲突检查。
- 草稿编辑、差异查看、版本快照和导出新Excel副本。
- 依赖快照发布和历史版本查看。

### 4.4 SCADE工程工具

负责：

- 工程扫描、对象浏览和引用影响查看。
- 旧EXE全部功能迁移。
- 界面表格录入和Excel导入式批量重命名。
- 注释和文本/元数据修改。
- `.xscade` 文件改名及引用同步。
- 批注、Assignment.c和导入导出产物生成。
- 修改方案、差异预览和执行。

### 4.5 版本与备份

负责：

- 项目基线、规则包、脚本、标准、测试清单和依赖快照的版本记录。
- ChangeSet历史。
- 备份目录、容量和数量统计。
- 整批回滚。
- Markdown、JSON和Excel报告访问。

---

## 5. 技术架构

### 5.1 固定技术路线

- 开发语言：Python 3.12。
- 桌面UI：PySide6。
- 打包：PyInstaller onedir或等效单目录方式；可再制作安装包。
- 内部数据库：SQLite。
- 可移植清单和快照：JSON。
- 表格交换：Excel `.xlsx`。
- 模型处理：XML语义解析、引用索引、最小化写入。
- 测试：pytest，配合脱敏/备份样本和黄金结果。
- 正式平台：Windows 10/11 64位。
- SCADE基线：SCADE Suite 2024 R2。

发布前必须完成PySide6/LGPL及其他第三方组件的组织合规核查。

### 5.2 分层结构

```text
src/
  app/                    # PySide6页面、对话框、状态管理
  domain/                 # 项目、规则、依赖、模型、ChangeSet领域对象
  services/               # 业务用例和编排
  adapters/
    rule_scripts/         # AST提取、受控区域、构建器
    excel/                # Excel导入导出和字段映射
    scade_xml/            # xscade/etp/ann读取、索引和写入
    legacy_outputs/       # JPG/TXT/Assignment.c等兼容生成器
  infrastructure/
    database/             # SQLite仓储
    filesystem/           # 哈希、临时写入、备份、恢复
    tasks/                # 后台任务、进度和取消
    logging/              # 本地日志和报告
  resources/              # 图标、样式、静态资源

tests/
  fixtures/               # 脱敏或测试副本样本
  unit/
  integration/
  golden/                 # 旧EXE和新软件结果基线
```

### 5.3 架构约束

- UI不得直接读写模型、Excel或SQLite，必须调用服务层。
- 文件写入必须统一经过ChangeSet服务。
- 规则包构建必须与UI解耦，可被命令行测试调用。
- SCADE适配器不得依赖固定项目路径。
- 旧功能迁移必须复用公共导入、校验、预览和报告能力，不能各自实现一套写入逻辑。

---

## 6. 核心数据模型

| 对象 | 必要字段 | 用途 |
|---|---|---|
| `Project` | id、name、root_path、etp_path、created_at | 项目上下文 |
| `ProjectBaseline` | project_id、version、rule_package_id、standard_id、dependency_ids | 绑定当前生效版本 |
| `VersionScheme` | artifact_type、template、validation_rule | 用户可配置版本规律 |
| `RulePackage` | version、status、manifest_hash、created_at | 规则包草稿/正式版本 |
| `RuleScript` | path、category、script_version、sha256、status | 单个Python脚本 |
| `RuleManifestItem` | rule_id、title、level、standard_ref、script、class_name、parameters、dependencies | 规则主清单 |
| `StandardBaseline` | version、path、sha256、active | 当前及历史标准 |
| `RuleListBaseline` | version、path、sha256、active | 当前及历史规则清单 |
| `DependencySnapshot` | type、version、records、source_hash、status | 不可变依赖快照 |
| `MappingTemplate` | dependency_type、sheet_rule、column_mapping、version | Excel字段映射 |
| `ModelObject` | kind、name、qualified_name、scope、oid、file | 工程对象索引 |
| `ReferenceEdge` | source、target、ref_kind、file、location | 引用关系 |
| `ChangeSet` | id、project、status、proposals、file_hashes、backup_id | 一次批量修改 |
| `BackupSet` | id、directory、files、size、created_at | 本次触及文件的备份 |
| `AuditEvent` | action、windows_user、time、artifact、result | 本地操作记录 |

正式发布的规则包和依赖快照不可原地修改。任何变动必须形成新草稿和新版本。

---

## 7. 版本与基线规则

### 7.1 独立版本维度

必须分别管理：

- 软件版本。
- 规则包版本。
- 单个规则脚本版本。
- 外部依赖快照版本。
- 标准基线版本。
- 规则清单版本。
- 项目基线版本。

### 7.2 用户版本号和系统标识

用户可以为每个项目和产物类型选择版本模板，例如：

```text
V1.0
V1.1
2026.08.21
2026.08.21-01
ECB-V1.2
V1.2-RC1
```

内置模板至少支持：

1. `V{MAJOR}.{MINOR}`。
2. `{DATE}-{SEQUENCE}`。
3. 使用项目、日期、主次版本、阶段和序号的受控自定义模板。

软件负责校验格式并建议下一版本；用户可在模板范围内调整。正式发布后不得修改版本模板而不留记录。

每个版本还必须由系统生成：

- 不可修改的唯一ID。
- 创建/发布时间。
- Windows当前用户名。
- 文件或清单SHA-256。

### 7.3 规则包与脚本版本联动

- 每次正式发布规则包，规则包整体版本必须升级。
- 只有内容变化的脚本升级自身版本。
- 未变化脚本保持文件名、内容和哈希不变。
- 外部依赖内嵌数据变化导致脚本内容变化时，该脚本属于已变化。
- 规则包清单记录每个脚本的独立版本和哈希。

### 7.4 当前生效版本

每个项目：

- 只能有一个当前生效标准。
- 每类外部依赖只能有一个当前生效快照。
- 只能有一个当前生效规则包。
- 历史版本保留可查看和切换。

---

## 8. 规则工程详细规格

### 8.1 规则包导入

- 用户选择类似 `ConfirmedVersion` 的规则目录。
- 导入后原始目录保持只读。
- 软件自动提取脚本路径、编码、类、规则ID、标题、必要性和版本信息。
- 首次导入缺少软件清单的旧规则包时，状态为“未知”，经审计后形成受控草稿。

### 8.2 双视图导航

必须提供：

**规则分类视图**

```text
5.1 命名规则
  ├─ 必要规则
  └─ 建议规则
5.2 数据类型
5.3 注释
5.4 可追溯性
5.5 其他
5.7 补充规则
```

**脚本文件视图**

显示规则包内所有独立 `.py` 文件。点击规则显示规则详情和对应源码；点击文件显示完整源码。

### 8.3 结构化编辑模式

普通用户主要修改：

- 字符长度等量化阈值。
- 前后缀和大小写策略。
- 规则必要性、标题、标准章节和实现状态等元数据。
- 规则引用的外部依赖快照。

普通模式只能写规则包工作副本中的受控区域，例如：

```python
# <MANAGED-PARAMETERS rule="SMS_XX">
MAX_NAME_LENGTH = 31
# </MANAGED-PARAMETERS>

# <MANAGED-DEPENDENCY name="KNOWN_ABBREVIATIONS">
KNOWN_ABBREVIATIONS = frozenset([...])
# </MANAGED-DEPENDENCY>
```

受控区域之外的源码必须保持不变。

### 8.4 高级源码编辑

高级编辑器只提供：

- Python语法高亮。
- 行号。
- 搜索和替换。
- 跳转到规则类。
- 撤销和重做。
- 修改标记。
- 保存前语法检查。
- 修改前后差异。

不提供调试、断点、包管理、Git、插件和复杂智能补全。

首次进入高级编辑必须弹窗：

> **警告：高级源码编辑仅供具备Python和SCADE规则开发能力的人员使用。非开发人员请勿修改源码。错误修改可能导致规则漏检、误报或无法加载。保存源码不等于发布，所有修改仍需通过静态检查和差异确认。**

用户必须勾选“我已理解上述风险”才能进入。高级页面持续显示风险标识。

受控区域默认只读。若用户强制修改，必须警告该区域可能在下一次构建时被覆盖。

### 8.5 外部编辑识别

- 软件通过哈希检测磁盘脚本被外部编辑器修改。
- 状态标记为“外部修改”。
- 不自动覆盖。
- 用户可选择“接受为新草稿”或“恢复当前受控版本”。
- 接受后重新执行全部静态检查。
- 正式发布包的外部修改只能导入为新草稿，不能原地成为正式版。

### 8.6 规则主清单

规则主清单是标准、规则清单、脚本和外部依赖之间的唯一同步桥梁。每项至少包含：

- 规则编号、名称、分类、必要/建议。
- 标准版本和章节引用。
- 对应脚本、类名和脚本版本。
- 结构化参数。
- 使用的依赖类型和快照版本。
- 自动实现、人工规则或未实现状态。
- 备注。

Word标准只记录版本、路径、哈希和章节关联。软件不得自动解释自然语言并修改Python。

### 8.7 静态检查

软件只提供以下静态检查：

- Python AST/编译语法检查。
- 编码、换行和文件结构检查。
- 受控区域标记完整性和唯一性检查。
- 规则ID、类名和必要元数据的重复/缺失检查。
- 规则主清单与脚本的一致性检查。
- 禁止残留辅助软件内部路径、JSON路径或额外运行时模块依赖。
- 生成数据能否形成合法Python常量。
- 版本、清单和文件哈希一致性检查。

界面只能显示“静态检查通过/失败”，不得显示“规则功能验证通过”。

### 8.8 构建和发布

维护阶段可以集中管理参数和依赖；发布阶段必须生成类似 `ConfirmedVersion` 的独立、自包含 `.py` 文件集合。

最终规则脚本：

- 不引用辅助软件SQLite。
- 不读取外部Excel或JSON。
- 不依赖辅助软件生成的额外Python模块。
- 所有必需数据和导入内容都已嵌入对应脚本。
- 可以由SCADE按当前独立脚本方式加载。

发布流程：

```text
原始规则包（只读）
→ 创建工作副本
→ 修改受控参数/依赖或高级源码
→ 差异预览
→ 静态检查
→ 构建自包含脚本目录
→ 再次静态检查
→ 用户确认
→ 发布新规则包
```

---

## 9. 外部依赖详细规格

### 9.1 依赖类型

首版至少支持：

- 专业缩写和术语。
- 英文单词替换/缩写。
- 特殊下标类变量。
- 软件数据字典。
- 故障码。

数据模型应允许以后增加新的依赖类型，但第一版不建设任意插件机制。

### 9.2 Excel导入和映射模板

禁止写死Sheet名称和列名。首次导入流程：

```text
选择Excel
→ 选择Sheet
→ 目标字段映射
→ 显示样例值
→ 校验
→ 保存映射模板
```

再次导入相同结构时自动建议模板；列结构变化时停止导入并要求重新确认。映射模板本身需要版本记录。

### 9.3 数据校验

至少检查：

- 必填字段。
- 外部依赖Excel中的名称唯一性；重复立即报错。
- 大小写冲突。
- 空白和不可见字符。
- 非法字符。
- 同名不同义。
- 一个旧名称对应多个新名称。
- 无效字段映射。
- 来源文件结构异常或缺失工作表。

SCADE中同一个变量被多次引用属于正常情况，不作为名称重复错误。

对于内部结构不完全规范但可读取有效Sheet的Excel，适配器应提供兼容读取并明确警告，不得静默丢行。

### 9.4 草稿编辑和Excel回写

- 允许在软件中编辑依赖草稿。
- 每条人工修改记录操作者、时间和原因。
- 软件内修改不得直接覆盖来源Excel。
- 需要回写时导出新的Excel副本，由用户决定是否替换外部文件。

### 9.5 差异和发布

每次同步显示：新增、修改、删除、冲突。

必须分两次确认：

1. 用户批准生成不可变依赖快照。
2. 用户批准将该快照用于构建并发布新规则包。

任何变化都不能自动进入正式规则包。删除、同名不同义、大小写冲突和一对多映射必须单独确认。

### 9.6 同步状态

统一使用七种状态：

| 状态 | 含义 |
|---|---|
| 已同步 | 版本、清单和哈希一致 |
| 有新版本 | 存在更新标准、清单或依赖，当前规则包仍使用旧版 |
| 草稿未发布 | 修改已保存但未正式发布 |
| 外部修改 | 内容变化但版本号未变化 |
| 冲突 | 存在不能自动处理的变化 |
| 来源缺失 | 来源文件无法访问 |
| 未知 | 首次导入或缺少清单 |

同步判断必须同时依据版本号和SHA-256，不得只看文件名。

---

## 10. 规则同步审计

### 10.1 审计对象

审计同时比较：

- Python脚本实际内容。
- 软件内部规则主清单。
- 导入的规则清单Excel。
- 当前标准版本、哈希和章节关联。
- 当前外部依赖快照。
- 当前规则包发布清单。

### 10.2 审计项

至少识别：

- 规则ID缺失、重复或错位。
- 类名、标题、必要性和分类不一致。
- Excel标记有脚本但实际未实现。
- 脚本存在但规则主清单缺失。
- 人工规则被错误标记为自动实现。
- 受控参数与规则主清单不一致。
- 规则包使用旧依赖快照。
- 标准或规则清单文件已经变化。
- 脚本被外部修改。
- 规则包版本、脚本版本和哈希不一致。

### 10.3 标准变化处理

标准文件变化只生成提示和规则变更建议。用户确认后，才允许修改工作副本中的规则参数或源码。Word不得直接覆盖Python。

### 10.4 输出

- 人类阅读：同步审计报告 `.md`。
- 机器记录：同步审计结果 `.json`。
- 表格清单：规则对照表 `.xlsx`。

---

## 11. SCADE工程处理与安全写入

### 11.1 工程扫描

用户选择工程目录或 `.etp`。扫描必须：

- 识别 `.xscade`、`.etp`、`.ann` 和相关源资源。
- 默认排除生成的C/H/O/DLL/EXE、日志和临时产物。
- 解析对象类型、名称、作用域、OID、文件和引用。
- 记录文件编码、换行和SHA-256。
- 扫描本身不得写入工程。

### 11.2 工程对象浏览器

用户可：

- 按文件、Operator、对象类型和作用域浏览。
- 搜索Variable、Sensor、Constant、Type、Field、Operator等。
- 查看定义位置、OID、注释和所在文件。
- 查看“谁引用它”和“它引用谁”。
- 在修改前查看影响文件和引用数量。

对象浏览器保持只读，不提供算法编辑。

### 11.3 批量重命名

输入方式：

- 界面表格录入“原名称→新名称”。
- Excel导入“原名称→新名称”。

软件不得自动生成新名称或命名候选。

执行前必须检查：

- 输入完整性和重复映射。
- 新名称格式。
- 新名称冲突。
- 对象类型和作用域。
- 定义和所有引用。
- 受影响文件。
- 文件名和 `href` 关系。

支持对象名称和 `.xscade` 文件名修改。文件只能在原目录内改名；禁止移动文件和修改目录层级。

### 11.4 注释和文本修改

只接受明确输入：

- 用户在表格填写新注释。
- Excel导入“对象→新注释”。
- 用户明确映射数据字典字段作为注释来源。

软件不得自行生成、润色或解释专业注释。

### 11.5 自动修改边界

允许自动执行：

- 名称、注释和其他明确文本/元数据修改。
- 定义与引用同步。
- 文件改名及明确路径引用同步。
- 批注资源和明确支持的数据节点处理。

禁止自动执行：

- 控制逻辑和表达式修改。
- 状态机和状态转换修改。
- 算法、除零、溢出、精度和时序逻辑修改。
- 模型结构重构。
- 需求追溯关系的业务判断。

### 11.6 ChangeSet流程

所有写操作统一执行：

```text
扫描并记录哈希
→ 生成FixProposal/ChangeSet
→ 冲突检查
→ 差异预览
→ 用户确认
→ 备份本次涉及文件
→ 在同文件系统临时文件中生成修改结果
→ XML和引用校验
→ 写入前再次核对目标文件哈希
→ 逐文件替换
→ 结果校验和报告
```

所有写操作必须预览。批量任务可以先显示汇总，再按文件和对象展开；不得提供永久跳过预览的设置。

### 11.7 并发变化处理

工程允许频繁升版和修改。每次基于用户当前选择的目标版本重新扫描。

哈希检查只防止同一次扫描到提交之间目标文件被其他程序改变：

- 写入前发现目标文件哈希变化，停止整个ChangeSet。
- 显示变化文件，要求重新扫描。
- 不提供强制覆盖。

SCADE可以保持打开。辅助软件写入后，由SCADE自身弹窗并重新加载修改后的工程。软件不得自动关闭SCADE。

### 11.8 跨文件提交事实边界

Windows文件系统不能保证多个文件作为一个真正原子事务同时提交。实现必须：

- 提交前完成全部暂存和校验。
- 单文件使用临时文件和原子替换能力。
- 使用事务日志记录提交进度。
- 中途失败时执行补偿回滚。
- 下次启动检测未完成事务并恢复。

不得在界面或文档中承诺“多文件绝对原子提交”。

### 11.9 结果验收原则

- 未触及文件必须字节不变。
- 触及文件必须能解析。
- 目标对象和引用必须正确。
- 不相关XML节点、OID、布局和注释必须保持不变。
- 不要求整个被修改XML与旧EXE输出逐字节一致。
- Excel、TXT、Assignment.c比较结构和有效内容。
- JPG比较尺寸、格式和视觉结果，不要求压缩后二进制完全相同。

---

## 12. 备份、清理与回滚

### 12.1 备份目录

- 用户可设置全局默认备份目录。
- 每个项目可以覆盖全局目录。
- 每个ChangeSet建立独立目录。

推荐结构：

```text
用户选择的备份目录/
  项目名/
    20260821-153012_批量重命名_CS0001/
      manifest.json
      files/
      change-report.md
```

### 12.2 清理策略

同时支持：

- 备份批次数量阈值。
- 备份总容量阈值。

阈值由用户配置或关闭。任一达到后只提示，不自动删除。用户进入清理页面按项目、时间和容量选择并确认删除。

### 12.3 回滚规则

- 提交前允许增删ChangeSet内的修改项。
- 提交后只能整批回滚整个ChangeSet。
- 不允许只恢复其中一个文件。
- 回滚前显示全部影响文件。
- 回滚形成新的操作记录。
- 若目标文件在提交后又被其他程序修改，停止自动回滚并提示冲突，不盲目覆盖。

---

## 13. 旧EXE功能迁移

### 13.1 总原则

旧EXE中用户未明确要求改变的功能，其输入、输出、格式和有效行为保持兼容；界面和操作流程可以重新设计。

旧EXE没有源码，因此迁移属于行为兼容重建，不是对旧EXE增量开发。

### 13.2 当前已知功能基线

至少包括：

- SCADE XML打开和保存。
- Variable导入和导出。
- Sensor导入和导出。
- Constant导入和导出。
- Type导入和导出。
- Field相关处理。
- 从ETP读取或导出Operator信息。
- Variable、Sensor、Constant、Type、Field批量重命名。
- Excel映射导入。
- 导入导出模板生成。
- Assignment.c生成。
- 批注JPG和TXT生成。
- 相关模型内容批量写入。

### 13.3 功能盘点门禁

开发迁移前必须：

1. 在隔离目录复制并运行旧EXE。
2. 逐页登记页面、按钮、输入、输出、默认值和错误提示。
3. 使用测试文件记录每项功能的黄金输入输出。
4. 将盘点结果与当前已知清单合并。
5. 由用户确认最终迁移清单。

未经盘点确认的旧行为不得猜测实现。

### 13.4 开发验证工程

`ECB_2026_Check` 作为只读基准。每次验证自动复制到独立测试目录：

```text
ECB_2026_Check（只读基准）
→ test_runs/测试编号/旧EXE副本
→ test_runs/测试编号/新软件副本
→ 结果比较
```

测试结束后允许清理测试副本，不得污染基准工程。

---

## 14. UI与交互规范

### 14.1 视觉方向

参考DOCX内嵌图片的视觉语言，但不复制其中正文需求或文字。

固定风格：

- 深航空蓝标题栏、导航和模块栏。
- 白色和浅灰工作区。
- 蓝色主按钮。
- 绿色只表示成功、连接或启用。
- 橙色表示警告。
- 红色表示错误、冲突和破坏性操作。
- 采用现代桌面布局和克制的半拟物立体效果。
- 面板使用轻微投影。
- 按钮默认略微凸起，按下时轻微内凹。
- 输入框、日志和只读区域可使用浅内阴影。
- 弹窗与主窗口形成明确景深。
- 不使用过重金属纹理、强烈高光或妨碍阅读的装饰。

首页可使用简化航空线稿或航空元素；规则、表格和源码工作页以内容可读性优先。

### 14.2 布局和缩放

- 主要设计尺寸：1920×1080。
- 最低支持：1366×768。
- 支持Windows 100%、125%、150%、200%缩放。
- 左右面板可拖动调整。
- 小屏允许折叠面板，不通过极小字体塞入内容。
- 支持最大化，并记忆窗口位置和尺寸。

### 14.3 语言和主题

- 中文UI。
- 规则ID、Python源码、文件名和SCADE对象类型保留英文。
- 不做多语言切换。
- 只有一套蓝白浅色工业主题。
- 不做深色模式和用户自定义主题。

### 14.4 风险操作交互

以下操作必须有明确确认：

- 进入高级源码编辑。
- 发布正式规则包。
- 发布正式依赖快照。
- 执行模型写入。
- 整批回滚。
- 删除备份。

确认弹窗必须说明影响对象和后果，不能只显示“是否确定”。

### 14.5 后台任务

扫描、Excel导入、规则包构建、批量修改、备份和生成器必须后台运行：

- 显示当前阶段、处理数量和总体进度。
- 界面保持响应。
- 支持安全取消。
- 取消后不留下半成品。
- 写入阶段在安全点取消，不得在单文件写入中途强行停止。
- 记录耗时，性能指标在目标设备实测后确定。

### 14.6 账号和权限

- 不做登录、密码和角色系统。
- 风险功能使用警告和确认。
- 日志记录Windows当前用户名，只作操作信息，不作为认证。

---

## 15. 报告与文件格式

| 用途 | 格式 |
|---|---|
| 同步审计、发布说明、修改报告 | Markdown |
| 快照、清单、ChangeSet、回滚信息 | JSON |
| 规则清单、依赖差异、重命名映射、导入导出表 | Excel |
| 旧功能产物 | JPG、TXT、Assignment.c及原兼容格式 |

默认不生成DOCX或PDF。

每次模型修改至少产生：

```text
change-report.md
changeset.json
```

需要表格结果时再生成相应 `.xlsx`。

---

## 16. 本地数据、离线与打包

### 16.1 离线要求

- 软件在内网本地运行。
- 不上传工程、脚本、数据库、日志或Excel。
- 不调用云端API或在线AI。
- 不要求登录。
- 软件、规则包和依赖更新均由用户手动导入。

### 16.2 数据位置

- 程序安装目录只放程序和只读资源。
- SQLite、项目配置、日志、导出和备份放在用户数据目录或用户选择目录。
- SQLite损坏或辅助软件丢失时，已发布的自包含规则脚本仍能独立使用。
- 项目基线、规则包清单和依赖快照支持JSON导出。

### 16.3 交付形式

正式交付优先采用安装包或单目录应用：

```text
SCADE辅助工具/
  SCADE辅助工具.exe
  runtime/
  resources/
```

用户只启动一个主EXE。单文件便携版不是第一优先级。

---

## 17. 全局验收标准

### 17.1 项目和版本

- 可以创建、打开和切换项目。
- 可以绑定一个当前标准、一个当前规则包和每类一个当前依赖快照。
- 用户版本模板可配置，系统唯一ID、时间和哈希不可修改。
- 七种同步状态判断正确。

### 17.2 规则工程

- 能加载现有独立Python规则目录且不修改原目录。
- 分类视图和文件视图均可用。
- 普通模式只改受控区域。
- 高级模式具有风险警告和基础编辑能力。
- 外部修改能够识别并导入为新草稿。
- 静态检查能够发现语法、清单、受控区域和外部依赖问题。
- 发布结果为SCADE可加载的独立、自包含Python脚本集合。

### 17.3 外部依赖

- 支持字段映射模板。
- 外部依赖Excel名称重复时阻断导入。
- 能显示新增、修改、删除和冲突。
- 软件内编辑不覆盖源Excel。
- 快照发布和规则包发布分别确认。
- 历史快照可查看和重新构建。

### 17.4 模型索引和修改

- 当前开发基准工程能够完成扫描。
- 扫描前后工程文件哈希不变。
- 对象浏览和引用影响可查看。
- 界面录入和Excel导入均可形成重命名ChangeSet。
- 文件改名只发生在原目录，所有相关引用同步。
- 所有写入经过预览、备份、暂存校验和提交。
- 并发变化能够在写入前阻断。
- 失败不会留下无法恢复的部分修改。
- 整批回滚能够恢复本次ChangeSet。

### 17.5 旧功能

- 完成旧EXE功能盘点并经用户确认。
- 迁移清单中的每项功能均有黄金样例。
- 新软件输出在有效内容和行为上兼容旧EXE。
- 用户未要求变化的尺寸、字段、命名和格式保持兼容。

### 17.6 UI和打包

- 五个一级模块完整可用，不是空页面。
- 视觉符合蓝白航空工业和轻量立体风格。
- 1366×768至1920×1080及高DPI下可用。
- 耗时任务不阻塞界面。
- 在Windows 10/11 64位安装和启动。
- 无网络连接时全部核心功能正常。

---

## 18. 分阶段执行任务包

执行者一次只能实施一个阶段。每个阶段结束必须提交完成说明、测试结果、遗留问题和下一阶段是否满足入口条件。

### 阶段0：基线盘点与冻结

**目标**

- 建立新源码工程。
- 只读盘点旧EXE、规则脚本、Excel和开发基准工程。
- 固化旧功能迁移清单、文件格式和黄金样例。

**必须输出**

- `docs/legacy-feature-inventory.md`
- `docs/rule-baseline.md`
- `docs/external-dependency-schema.md`
- `docs/scade-fixture-baseline.md`
- `tests/golden/` 样例说明

**禁止**

- 不实现正式业务功能。
- 不修改任何用户原文件。
- 不直接修改 `ECB_2026_Check` 基准。

**验收门禁**

- 旧功能清单经用户确认。
- 规则包和依赖输入结构记录完整。
- 开发验证副本机制可重复使用。

### 阶段1：应用骨架、项目和本地数据

**目标**

- 建立分层代码结构、PySide6主窗口、五个一级导航和SQLite基础。
- 实现项目、版本模板、基础设置和后台任务框架。

**必须输出**

- 可启动的Windows开发版。
- 项目创建/打开/切换。
- SQLite迁移机制。
- 后台任务、进度和取消基础组件。
- 蓝白主题令牌和基础控件。

**禁止**

- 不用空按钮假装后续功能完成。
- 不在UI层直接访问数据库或文件。

**验收门禁**

- 五个模块可导航。
- 项目数据重启后保持。
- 后台示例任务不阻塞UI。

### 阶段2：版本、外部依赖和同步状态

**目标**

- 完成版本模板、依赖Excel导入、字段映射、草稿、差异、快照和七状态模型。

**必须输出**

- 缩写、数据字典和故障码适配器。
- 映射模板管理。
- 唯一性和冲突校验。
- 快照JSON导入导出。
- 新Excel副本导出。

**禁止**

- 不写死Sheet和列名。
- 不覆盖源Excel。
- 不自动发布快照。

**验收门禁**

- 老版本示例Excel可通过映射导入。
- 重复名称能够阻断。
- 同一输入重复构建产生一致快照。
- 历史快照不可原地修改。

### 阶段3：规则工程、审计和自包含构建

**目标**

- 完成规则包导入、双视图、规则主清单、受控区域、高级编辑、静态检查和规则包发布。

**必须输出**

- Python AST提取器。
- 规则主清单编辑和审计。
- 结构化参数编辑。
- 高级编辑风险门禁。
- 外部修改检测。
- 将依赖内容内嵌到独立脚本的构建器。
- 发布清单和哈希。

**禁止**

- 不实现功能测试或模拟SCADE规则结果。
- 不让最终脚本读取SQLite、Excel、JSON或辅助模块。
- 不直接修改原始规则目录。

**验收门禁**

- 现有规则包可只读导入。
- 受控参数变化只修改受控区域。
- 构建结果是独立、自包含脚本集合。
- 全部静态检查通过后才允许发布。

### 阶段4：SCADE只读扫描、对象和引用索引

**目标**

- 完成工程扫描、对象索引、引用图和用户可见浏览器。

**必须输出**

- `.etp/.xscade/.ann` 只读适配器。
- 生成物排除规则。
- 对象搜索、定义和引用查看。
- 文件编码、换行和哈希记录。
- 索引缓存和失效机制。

**禁止**

- 不写模型。
- 不修改算法或提供算法编辑。

**验收门禁**

- 开发基准所有目标模型文件可扫描。
- 扫描前后哈希一致。
- 典型对象的定义和引用可追踪。
- UI在扫描期间保持响应。

### 阶段5：ChangeSet、安全写入和文本修改

**目标**

- 建立统一写入引擎，先完成名称、注释、文件名和引用同步。

**必须输出**

- FixProposal和ChangeSet。
- 界面录入与Excel重命名导入。
- 差异预览。
- 备份目录配置。
- 暂存、验证、提交日志和补偿回滚。
- 并发哈希复核。
- 整批回滚。

**禁止**

- 不移动文件或目录。
- 不自动生成新名称。
- 不修改控制逻辑和算法。
- 不承诺多文件绝对原子提交。

**验收门禁**

- 定义和全部引用同步。
- 未触及文件字节不变。
- 故意制造中途失败时可以恢复。
- SCADE打开状态下外部修改能够触发其重新加载流程。

### 阶段6：旧EXE全部功能迁移

**目标**

- 按阶段0确认清单逐项迁移全部旧功能。

**必须输出**

- Variable/Sensor/Constant/Type/Field等导入导出。
- Operator/ETP相关功能。
- 模板生成。
- Assignment.c生成。
- 批注JPG/TXT生成。
- 盘点清单中的其他全部功能。

所有涉及模型写入的旧功能必须接入阶段5的ChangeSet机制。

**禁止**

- 不以“功能类似”替代黄金样例验证。
- 不为单个旧功能建立绕过安全流程的写入代码。

**验收门禁**

- 迁移清单逐项通过。
- 旧EXE和新软件黄金样例结果在有效内容上兼容。
- 用户未要求改变的格式保持不变。

### 阶段7：UI完善、回归、打包和交付

**目标**

- 完成正式视觉、完整回归、许可证清单、安装包/单目录交付和使用说明。

**必须输出**

- 正式Windows应用。
- 安装或单目录包。
- 第三方许可证清单。
- 用户操作说明。
- 版本说明和已知限制。
- 全阶段回归结果。

**禁止**

- 不增加未经确认的新模块。
- 不以视觉完成代替功能验收。

**验收门禁**

- 全局验收标准通过。
- 无网络环境可运行。
- 高DPI和目标分辨率可用。
- 开发基准回归通过。

---

## 19. 执行者交付协议

每个阶段的执行者必须在结束时提供：

1. 本阶段实际完成项。
2. 新增和修改的文件清单。
3. 执行过的测试及结果。
4. 与本规格存在的任何偏差。
5. 尚未完成或被阻塞的事项。
6. 是否满足下一阶段入口条件。

以下情况必须停止并请求确认：

- 旧EXE行为无法判断。
- Excel字段含义无法确定。
- SCADE文件写入会改变未知节点或产生大面积非目标差异。
- 需要修改控制逻辑或算法才能完成需求。
- 需要增加联网、账号、插件、目录移动或其他非目标能力。
- 用户原文件与开发基线不一致且会改变实现结论。

不得以“代码可以运行”替代业务验收，不得以“页面已经存在”替代功能完成，不得跳过阶段门禁。

---

## 20. 最终交付清单

项目最终至少交付：

- 完整、可维护、有版本控制的源码。
- Windows安装包或单目录应用。
- SQLite初始化和迁移脚本。
- 规则包清单、依赖快照和项目基线JSON格式说明。
- Excel字段映射模板说明。
- 旧EXE功能盘点和黄金样例。
- 单元测试、集成测试和回归结果。
- 用户操作说明。
- 第三方组件和许可证清单。
- 版本说明、已知限制和备份恢复说明。

---

## 附录A：冻结决策摘要

- 一个软件、五个模块。
- Windows 10/11 64位、SCADE 2024 R2、Python 3.12、PySide6。
- 内网离线，无账号、云端和在线AI。
- 中文UI、固定蓝白航空工业浅色主题、适度立体效果。
- 结构化规则编辑为主，高级源码编辑为辅并带警告。
- 原始规则包只读，工作副本编辑，发布新版本。
- 用户版本格式可配置，系统同时保存唯一ID、时间和哈希。
- 维护阶段集中管理依赖，发布时内嵌为独立、自包含Python脚本。
- 不做规则功能测试和SCADE验证登记，只做静态检查。
- 标准通过规则主清单关联，不自动解释自然语言。
- 外部依赖草稿可编辑，不覆盖源Excel。
- 依赖快照与规则包分别确认发布。
- 名称修改只接受人工填写或Excel明确映射，不生成候选。
- 支持对象和文件名修改，不允许移动文件和目录。
- 自动修改只覆盖名称、注释和明确文本/元数据，不改算法。
- 新软件运行时允许直接写目标工程，但必须预览、备份、校验和回滚。
- 备份目录可选，数量和容量双阈值，只提示不自动清理。
- 提交后整批回滚ChangeSet。
- SCADE可以保持打开并在外部写入后自行重新加载。
- 旧EXE未明确改变的功能和格式保持兼容。
- 最终采用分阶段任务包和验收门禁，不允许一次性实施全部功能。

## 附录B：当前调研基线提示

以下数据只作为阶段0复核起点，不得替代重新盘点：

- 当前规则目录约有10个Python规则脚本。
- 当前脚本实际注册规则数量与旧Excel清单存在差异，需要规则主清单审计。
- 当前外部依赖数据存在硬编码在规则脚本中的情况。
- 开发样本包含数百个 `.xscade` 文件及大量跨文件引用。
- 旧EXE为PyInstaller桌面应用，当前没有可持续维护的源码基线。

执行者必须在阶段0重新核验这些事实，并将准确结果写入基线文档。


========== FILE: E:\02_ECB\05_SCADE辅助软件\99_历史资料\legacy-feature-inventory.md ==========
mtime=2026-08-21 03:38 size=3.7KB
# 旧 EXE 功能盘点（阶段 0 草案）

## 1. 盘点范围

本清单对应实施规格第 13 章和第 18 章阶段 0。旧软件没有可维护源码，不能仅凭文件名推断完整行为；本文件区分“已知功能基线”“静态证据”和“尚未观察到的 UI 行为”。

原始参考文件：

- `SCADE检查软件/DataFetchImport.exe`
- `SCADE检查软件/ECB_2026_Check_rules.htm`
- `SCADE检查软件/ConfirmedVersion/`
- `SCADE检查软件/ECB_2026_Check/`

旧 EXE 原文件 SHA-256：

```text
C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F
```

## 2. 当前已知功能基线

以下项目来自历史方案对话和实施规格，属于“迁移前待逐项验证”的已知基线，不等于已经完成 UI 盘点：

| 编号 | 功能 | 盘点状态 | 需要记录的黄金结果 |
|---|---|---|---|
| L-01 | 打开和保存 SCADE XML | 待观察 | 输入工程、保存路径、保存后结构和错误提示 |
| L-02 | Variable 导入 | 待观察 | 输入模板、字段、目标文件、有效/无效提示 |
| L-03 | Variable 导出 | 待观察 | 输出文件名、Sheet、列、空值和编码 |
| L-04 | Sensor 导入/导出 | 待观察 | 同上，并记录对象类型差异 |
| L-05 | Constant 导入/导出 | 待观察 | 同上，并记录初始值和数据类型 |
| L-06 | Type 导入/导出 | 待观察 | 枚举、结构体、数组和嵌套类型结果 |
| L-07 | Field 相关处理 | 待观察 | 输入、输出、字段定位和引用结果 |
| L-08 | 从 ETP 读取或导出 Operator 信息 | 待观察 | ETP 选择、Operator 字段和输出格式 |
| L-09 | Variable/Sensor/Constant/Type/Field 批量重命名 | 待观察 | 映射表、冲突处理、引用同步和文件变化 |
| L-10 | Excel 映射导入 | 待观察 | Sheet/列选择、重复值、缺列和错误提示 |
| L-11 | 导入导出模板生成 | 待观察 | 模板文件名、Sheet、列、默认值 |
| L-12 | Assignment.c 生成 | 待观察 | 生成路径、文本结构、编码和覆盖行为 |
| L-13 | 批注 JPG/TXT 生成 | 待观察 | 尺寸、格式、命名、文字和输出目录 |
| L-14 | 相关模型内容批量写入 | 待观察 | 写入对象、引用、备份/失败行为和结果 |

## 3. 隔离运行记录

运行时间：2026-08-21 03:33:49（本地时间）。

运行副本：

```text
test_runs/stage0_legacy_probe_20260821_033349/DataFetchImport.exe
```

结果：

- 副本启动成功，进程保持响应。
- 进程没有暴露非空主窗口标题。
- Windows UI Automation 未找到该进程的顶层窗口：`UIA_WINDOW_NOT_FOUND`。
- 探测完成后只终止了隔离副本进程，未触及原 EXE、原工程或原 Excel。
- 当前结果不能证明旧 EXE 没有界面，也不能证明任何按钮、字段或默认值；它只说明本次自动化探测没有取得 UI 控件树。

## 4. 盘点缺口与门禁

以下内容仍缺少可复核证据：

1. 每一页的页面名称、按钮名称和可用条件。
2. 每个输入框、下拉框、文件选择器的默认值和校验规则。
3. 每个功能的有效输入、无效输入、输出文件和错误提示。
4. 旧 EXE 的窗口交互与输出覆盖规则。
5. 每项功能对应的黄金输入输出样例。

因此本清单目前是“阶段 0 草案”，不能宣称旧功能清单已完成用户确认。未经确认的行为不得在新软件中猜测实现；阶段 1 可以建立基础工程，但阶段 6 旧功能迁移必须等待本清单闭环。

## 5. 隔离验证约束

- 旧 EXE 只能从 `test_runs/<测试编号>/` 的副本运行。
- `ECB_2026_Check` 作为只读基准；验证操作使用独立副本。
- 不连接外部设备，不联网，不打开用户正式工程进行试错。
- 每项黄金样例记录输入哈希、输出清单和比较标准。



========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\00_项目管理\项目目录与版本管理说明_V1.0_20260922.md ==========
mtime=2026-09-22 16:29 size=7.6KB
# ECB编码标准检查器 项目目录与版本管理说明

| 属性 | 内容 |
|---|---|
| 版本 | V1.0 |
| 日期 | 2026-09-22 |
| 适用目录 | E:\02_ECB\04_编码标准\03_编码标准检查器 |
| 用途 | 统一方案、需求、设计、源码、测试、构建和检查结果的存放与版本管理 |

## 1 当前阅读入口

- [当前需求规格说明书 V1.0](../02_需求/ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md)
- [历史自动化实施方案](../01_方案/自动化检查方案_20260922/ECB_MIRROR_C99自动化检查实施方案.md)
- [历史规则与代码基线快照](../01_方案/自动化检查方案_20260922/规则与代码基线快照.json)

先阅读需求，再结合方案开展设计。当前需求已纳入桌面EXE界面、代码版本确认、按小标题选规则、规则浏览、问题复核、历史对比和报告功能。旧方案中的命令行优先交付安排不再作为当前产品界面的验收要求。

旧快照是当时输入的历史记录。当前Excel已发生备注变化，不能仅因文件名相同就将旧快照认定为现行标准；实施时应重新导入和确认版本。

## 2 当前实际目录

```text
03_编码标准检查器/
├─ 00_项目管理/
│  └─ 项目目录与版本管理说明_V1.0_20260922.md
├─ 01_方案/
│  └─ 自动化检查方案_20260922/
│     ├─ ECB_MIRROR_C99自动化检查实施方案.md
│     └─ 规则与代码基线快照.json
└─ 02_需求/
   └─ ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md
```

用户移入的方案目录已整组移入01_方案，原两个文件内容不变。其原有外层日期目录承担历史版本标识，不为了补文件名后缀而改写原文。

根目录仅放编号分类目录。日常文件放到对应目录内，不把脚本、截图、临时日志、发布包混放在根目录。

## 3 后续目录约定

以下是预留的职责划分，尚未产生内容的目录不提前创建。

| 编号目录 | 存放内容 | 边界 |
|---|---|---|
| 00_项目管理 | 目录说明、决策记录、变更记录、阶段交付索引 | 不放业务源码或大批运行日志 |
| 01_方案 | 可行性分析、技术路线、方案版本及其配套历史快照 | 方案与需求分别维护 |
| 02_需求 | 需求规格、需求变更和必要附件 | 保留历史版本，不原位覆盖 |
| 03_设计 | 界面设计、数据模型、接口、规则映射、检查器设计 | 原型与设计证据随相应版本归档 |
| 04_源码 | 检查器工程源码、受控配置、依赖锁定文件 | 编译缓存不长期堆积在源码目录 |
| 05_测试 | 测试计划、用例、受控样例和验收记录 | 样例代码与真实待检工程区分 |
| 06_构建 | 编译、中间文件、可重建缓存及临时验证输出 | 可清理产物，不当作发布档案 |
| 07_发布 | EXE安装包或便携包、版本说明、使用和部署文档 | 正式版本独立目录，不覆盖旧包 |
| 08_检查结果 | 工具运行任务、代码/规则快照、报告、复核及证据 | 与开发测试记录区分，保留输入身份 |

目录编号一经使用保持稳定，不因新增功能反复重排。新类别先确定职责，再顺延编号；能归入现有类别的内容不另建顶级目录。

## 4 日期与版本命名

### 4.1 文档

采用：
`主题名称_V主版本.次版本_YYYYMMDD.扩展名`。

示例：
- ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md
- ECB编码标准检查器_软件需求规格说明书_V1.1_20260922.md
- ECB编码标准检查器_软件需求规格说明书_V1.2_20260923.md

日期始终位于基本文件名末尾。使用实际保存新版本的日期，不从工作簿原始文件名推断日期。同一天多次形成可交付版本时增加次版本号，不能覆盖同名文件。禁止使用“最终版”“最终版2”“最新版”等无法可靠排序的名称。

小幅修订采用次版本增长；范围、架构或使用方式发生较大变化时可提升主版本。变化大小由项目决策记录说明，不让文件保存次数机械决定产品主版本。

### 4.2 多文件交付

同一版本包含多个配套文件时，建立带日期的版本目录：
`主题名称_V1.0_YYYYMMDD/`。

目录内文件可以采用稳定职责名，外层目录代表共同版本。不要同时在多层重复创建不同含义的日期副本，以免找不到权威版本。原方案已采用“自动化检查方案_20260922”历史目录，按原样归档。

### 4.3 发布包和检查报告

发布目录示例：
`07_发布/ECB编码标准检查器_V1.0.0_YYYYMMDD/`。

检查任务目录示例：
`08_检查结果/ECB_MIRROR_运行唯一编号_YYYYMMDD_HHMMSS/`。

报告名同时标识项目、任务和日期时间，避免同一天多次检查相互覆盖。工具产品版本、被检代码版本、规则版本和报告导出时间分别记录，不能混为一个“版本”。

### 4.4 源码文件

源码保持正常工程文件名，不给每个.py/.c/.h等文件都追加日期，以免破坏导入、包含和构建关系。源码的不同版本由版本管理提交或明确的阶段归档管理；阶段交付目录和包仍加日期。源码版本管理方式在设计阶段确定，不在本次文档整理中擅自初始化或迁移仓库。

## 5 文件变更规则

1. 修改已有源文件、方案或需求前，先创建新副本或新版本文件，再在副本上修改；未经明确同意不直接覆盖原文件。
2. 方案讨论阶段只记录讨论和提案，不修改待检工程源文件。
3. 新文件首次创建无需另造一份空白备份；交付后需要变更时按新版本规则处理。
4. 新版文档保留需求ID、变更记录和受影响范围。删除或拆分需求时记录去向，不能静默复用旧ID表达另一项要求。
5. 同一内容导出多种格式时，指明受控源版本，保证内容一致，避免各格式独立编辑后产生分歧。
6. 已批准的偏离、历史检查结论和输入快照不因新版本导入而被覆盖。
7. 分类移动文件时先确认源与目标都属于本工作目录，检查目标重名，必要时核对内容指纹。移动后更新新版本索引，历史正文保持原样。
8. 当前入口以最新项目管理说明及其明确指向的文档为准，不建立会反复被覆盖的“最新版本.docx”副本。

## 6 临时文件与清理

开发工具需要的临时文件集中放在06_构建下的当前任务目录，并标记任务用途。测试必需的固定样例放05_测试，不当作临时垃圾删除。

任务完成后静默清理本次产生且确认无用的空文件夹、临时截图、渲染缓存和中间文件。不要预建大量空目录。删除或移动前确认绝对路径在本项目负责范围内。

以下内容不得作为普通缓存清理：原工程、原Excel、历史需求/方案、发布包、正式报告、必要原始日志、规则/代码快照、复核和偏离证据。

首次运行工具形成大量结果后，再确定检查证据保留期限和清理方式；未确定前不自动删除历史任务。

## 7 本次整理记录

| 日期 | 操作 | 结果 |
|---|---|---|
| 2026-09-22 | 创建00_项目管理、01_方案、02_需求 | 仅创建当前有内容的分类目录 |
| 2026-09-22 | 整组移动原自动化检查方案目录 | 方案与JSON快照内容指纹保持不变 |
| 2026-09-22 | 新建需求规格说明书V1.0 | 73项功能/非功能要求，26项验收场景 |
| 2026-09-22 | 新建本说明V1.0 | 明确后续目录、日期后缀和历史版本保留方法 |

本次没有开始检查器编码开发，没有修改待检源码和规则工作簿。



========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\01_方案\自动化检查方案_20260922\ECB_MIRROR_C99自动化检查实施方案.md ==========
mtime=2026-09-22 10:50 size=37.4KB
# ECB_MIRROR 编码规范自动化检查实施方案

tony老师，本方案以指定工作簿第三张工作表“优化后规则”为项目标准，面向 ECB_MIRROR 中除 KCG_Code 外的代码。可将本文及同目录的“规则与代码基线快照.json”直接交给其他模型实施。

日期：2026-09-22。当前交付为实施设计和只读核查结果；尚未安装分析器、运行目标编译、实施检查系统或判定工程整体合规。

## 1. 推荐路线与预期成果

推荐采用“受控规则库 + 工程配置适配 + 多种检查器 + 统一结果与人工证据”的本地命令行系统。先用一个命令生成报告，后续接入持续集成。第一版不做网页平台，不自动修复业务源码。

完整流程：

```mermaid
flowchart TD
  A[Excel 优化后规则] --> B[原文快照与规则登记表]
  C[源码及 CCS 工程配置] --> D[文件清单与真实编译环境]
  B --> E[规则与检查器映射]
  D --> F[目标平台校准]
  F --> G[文本和预处理检查]
  F --> H[结构和跨文件检查]
  F --> I[TI 编译器及数据流分析]
  E --> G
  E --> H
  E --> I
  G --> J[统一诊断与覆盖情况]
  H --> J
  I --> J
  K[人工审核、需求和测试证据] --> J
  J --> L[HTML、Excel、JSON 报告及准入判定]
```

成功标准是：每条规则都有明确检查方法、适用边界、执行状态和证据；所有范围内文件都有去向；能够稳定发现已实现范围内的违规，并明确显示未覆盖部分。不能把“323 条均已登记”写成“323 条均可全自动判定”。

## 2. 已核实的输入基线

### 2.1 标准文件

路径：`E:\02_ECB\04_编码标准\01_编码标准\规则总表C99_9.15.xlsx`。

- 工作表顺序：规则总表、合并核对、优化后规则。
- “优化后规则”使用区域 A1:AC324，29 列，323 条规则。
- “规范级别”列统计：必须 277 条，建议 46 条。
- 规则覆盖 17 个章节。当前编号 1～323 唯一；规则标题、规则说明、规范级别均非空；该工作表无公式。
- 文件 SHA-256：`f2111f905a2632938bc299b4edc1012726b17c5640c7f0d4b375ce11d08fbd27`。
- 这些是本次读取的版本信息，不保证文件以后不再变化。实施开始必须重新核对哈希。

执行依据使用 G 列“规则标题”、H 列“规则说明”、M 列“规范级别”。I/J 列正反例帮助解释边界。D/E/N/O/Z 等列保留来源和追溯。F 列“原文”、U～Y 列“建议……”以及问题和讨论列是参考、历史或待澄清信息，不能自动覆盖现行标题和正文。发现实际矛盾时登记问题，不擅改标准。

表内有“第15行”“第308行”等历史交叉引用，不能直接解释成当前优化页行号。通过 Z 列“原总表行号”和来源编号解析；无法唯一定位时标为未解析引用。

### 2.2 代码与工程

路径：`E:\02_ECB\00-ECB\01-软件代码\ECB_MIRROR`。

| 路径 | C 文件 | H 文件 | 其他 |
|---|---:|---:|---|
| SRC 根目录 | 12 | 8 | — |
| SRC/driver | 18 | 0 | — |
| SRC/firmware | 12 | 0 | 5 个 .asm |
| INCLUDE | 0 | 50 | — |
| SRC/libraries 及子目录 | 0 | 3 | 3 个 .lib |
| CMD | 0 | 0 | 3 个 .cmd |
| 合计，排除 KCG_Code | 42 | 61 | 见各项 |

42 个 C 文件为 15,561 物理行，61 个头文件为 18,907 物理行，共 34,468 行，包含注释和空行。这不是有效代码行数，也不是实际参与某次构建的文件数。

另外，KCG_Code 内有 262 个 C 文件、267 个头文件，作为生成代码排除规则诊断。归档压缩包不自动解包扫描；避免把历史版本重复纳入现行源码。

工程文件显示：
- 目标 TMS320F28335，C2000/C28x，小端。
- CCS 元数据版本 8.3.0，编译工具版本 18.1.4.LTS。
- Debug 和 Release 两套配置；COFF 输出，fpu32。
- 工程文件未见显式 C99 设置。这只能说明“未在这些工程文件中找到”，还须查真实命令、响应文件及 C2000_C_OPTION 等相关环境配置。
- Release 包含旧的 D:\MyWork\Projects\ECB\SVN\ECB_MIRROR 绝对路径，必须确认实际构建如何解析。
- Debug/Release 的链接脚本排除项不同，不能只读 .ccsproject 中单个 linkerCommandFile 字段便认定实际链接文件。
- 本次未得到可执行的真实编译日志，未运行编译和链接。

### 2.3 已发现、对方案有直接影响的情况

1. SRC/main.c 第28～30行包含模型头文件和 kcg_types.h，第856行调用 ECB_A_Integ。排除 KCG 诊断不等于删除 KCG 依赖。
2. INCLUDE/DSP2833x_Device.h 第36～46行将项目整数、浮点别名映射到 int/long/float/long double；分析器必须知道目标实际位宽。
3. SRC/firmware/DSP2833x_GlobalVariableDefs.c 存在 DATA_SECTION 和 volatile 寄存器对象。不能让“补初始化”逻辑给寄存器映射对象自动写零。
4. 严格 UTF-8 解码失败的范围内文件共3个：INCLUDE/Driver_A825.h、INCLUDE/Driver_FPGA.h、SRC/firmware/DSP2833x_EPwm.c。这里只确认不是有效的严格 UTF-8 字节序列，未确认其原编码，也未做转换。
5. “优化后规则”第313行，编号312，SCS_01_122 仍没有模块函数数量上限。只能采集数量并列为阈值待定，不能生成合格/不合格阈值结论。
6. SRC/includes.h 第31行包含 stdio.h；是否属于生产配置、使用了哪些功能，还需实际构建和调用证据。方案应区分存在性提示、使用路径和最终规则判定。

## 3. 检查范围和 KCG 边界

建立 scope 配置与文件清单，默认包含全部非 KCG 的 .c/.h，不因文件位于 firmware、INCLUDE 或 libraries 而静默排除。TI 原厂文件和第三方文件同样在用户指定范围内，但单独标注所有者，便于决定修复、版本替换或偏离处理。

建议划分四种角色：
- report_and_analyze：全部非 KCG 的 .c/.h。
- dependency_only：KCG_Code 的头文件、必要接口摘要及工具链标准头文件；需要时读取生成函数实现以理解边界，但不对生成文件出规范违规单。
- auxiliary_review：.asm、.cmd、工程配置、库和目标配置。只应用与其有关的接口、隔离、布局、工具配置、初始化等规则，不强套 C 格式规则。
- excluded_artifact：压缩包、日志、备份、编译产物和无关表格，记录排除理由。

规则：
1. 按规范化后的目录边界匹配 SRC/KCG_Code/**，兼容 Windows 大小写与分隔符，禁止用“路径含 kcg 字符串”来排除所有文件。
2. 单独登记“物理存在”“参与 Debug”“参与 Release”“独立头文件”“暂未纳入构建”的状态。没参加构建的范围内文件仍接受原始文本检查；语义检查缺少上下文时明确列出。
3. KCG 头文件必须保留正确声明、结构体和宏；不要用空头文件消除解析错误。
4. 无模型函数行为摘要时，跨越模型的副作用、数据范围、回调和递归分析标记不完整，不能假设外部调用没有副作用。
5. 诊断记录宏的定义位置和展开位置。由手写调用点触发的问题可报告在手写代码中；仅发生在 KCG 定义内的问题归依赖风险，不混入非 KCG 违规统计。
6. KCG/第三方库的版本和哈希纳入结果有效性判断。它们变化后，相关手写代码的历史结论需要重新检查。

## 4. 先解决的判定前提

以下问题登记到 decisions.yaml，不需要阻塞与其无关的检查器开发。

| 项目 | 当前处理 | 后续确认方式 |
|---|---|---|
| SCS_01_122 缺上限 | BLOCKED_SPEC；只输出函数数 | 找完整来源或由规范负责人决定 |
| “模块”的范围与模块名前缀 | 模块映射待确认，不由模型猜名称 | 建 modules.yaml，列模块与文件 |
| “有意义”“清楚”“业务阈值”等语义 | 自动筛选候选，人工审核 | 领域词表、接口说明及审核记录 |
| 工具版本、真实 C99 模式 | 工程元数据与执行证据分开 | 工具版本输出、构建日志、模式探针 |
| Debug/Release 哪些属于交付配置 | 两者均登记；有效性分别报告 | 项目配置清单 |
| 硬件对象、错误返回、有效布尔类型 | 从真实定义及接口契约建清单 | 硬件手册、调用路径、模块负责人核对 |
| LLR/SDD 需求标识和文档模板 | 可检查字段存在；真实性待证据 | 需求导出表、SDD、函数头模板 |
| TI/第三方规则偏离 | 默认检查，不默认豁免 | 受控偏离申请与审批 |

现行标准已经规定 C99 向零截断，不能因为旧“待讨论”列仍写着疑问就重新当作待选择语义。要验证实现及算法使用方式，而非让实施模型重新选择取整方向。

## 5. 将323条规则变成受控规则库

### 5.1 原文保存和稳定编号

导入程序按工作表名称“优化后规则”和表头定位，不只用 sheet index=2。读取时验证表结构、重复编号、空正文、级别值、隐藏行和合并单元格，不把筛选隐藏行自动删掉。

原始快照必须逐字保留标题、正文、正反例及来源信息。另建立独立登记表，给每条规则分配稳定系统 ID，例如 ECB-C99-00012。首次绑定当前编号12，以后即使表格插行，也通过版本映射保持 ID；不能每次重新按行号编号。

当前323条父规则必须全部有处理记录。有复合要求的规则拆为子检查项，但保留同一父规则，不能丢掉正文中的条件和例外。检查器数和规范条数是不同的统计量。

### 5.2 规则登记表字段

必需字段：
- rule_id、parent_rule_id、source_sheet、source_excel_row、source_number；
- original_id、source_name、original_table_row、source_text_hash；
- title、body、positive_example、negative_example、standard_level；
- applicability、prerequisites、exceptions、atomic_requirements；
- automation_class、checker_ids、semantic_mapping、target_dependencies；
- test_cases、limitations、decision_refs、review_status、implementation_status。

automation_class 使用以下类别，不预先编造各类占比：

| 类别 | 含义 | 代表规则 |
|---|---|---|
| A | 明确文本/词法要求，可确定判定 | 编号8 UTF-8、59行长、62禁止Tab、160十六进制前缀 |
| B | 需要语法树、预处理或跨文件索引 | 12头文件对象定义、115头文件保护、231大括号、319变长修改类型 |
| C | 可自动发现部分问题，完整结论依赖数据流或契约 | 190初始化路径、199除零、271错误返回、285边界、321 restrict |
| D | 人工、文档或运行验证为主 | 16名称用途、97需求追溯语义、208浮点阈值、300库验证 |
| E | 规则或配置缺失，暂不能完成判定 | 312函数数量阈值 |

一个父规则可同时包含 A/B 与 C/D 子项。父规则不能因某个容易检查的子项通过就整体通过。

例如编号98可检查 TRACE 字段格式与需求 ID 是否存在；编号97还需确认代码确实实现对应需求。编号87可统计注释候选行比例，但“有效说明注释”仍需复核，不能把所有注释自动视为有效说明。

### 5.3 工具规则映射

按“项目规则原文 → 工具诊断真实含义 → 正反例验证”建立映射；关系允许等价、子集、候选提示、不适用四种。

本表来源包含 MISRA C:2004，并进行了 C99 改写。Cppcheck 的 MISRA addon 面向 MISRA C:2012；即使编号或标题相近，也不能直接当作项目规则已经覆盖。开源 addon 的覆盖也不能预设完整。[Cppcheck 手册](https://cppcheck.sourceforge.io/manual.html)

尤其不能恢复旧 C90 限制，错误禁止标准已允许的 // 注释、static inline、局部混合声明等。表内保留的项目限制，如变长数组禁令，则必须继续执行。

## 6. 工具组合与选择原则

| 组件 | 主要职责 | 使用限制 |
|---|---|---|
| Python 编排与规则导入 | 清单、哈希、配置、调用检查器、统一报告 | 不用正则自行模拟完整 C 语义 |
| C 词法/预处理检查层 | 文件字节、注释、标记、宏、条件编译、格式 | 注释/字符串/续行必须正确区分 |
| TI cl2000 18.1.4.LTS 或项目实际批准版本 | 真实目标编译诊断、类型与扩展行为校准 | 先复现实际配置，不擅自升级工具链 |
| TI MISRA 诊断适配器 | 复用经过语义核对的旧版 MISRA 检查 | 不把原始 MISRA 全部警告直接视为项目违规 |
| Cppcheck + 经验证的 C28x 平台/库配置 | 缺陷候选、部分类型和数据流检查 | 每个依赖目标语义的功能需探针验证 |
| Clang LibTooling/AST 定制检查 | 函数、声明、控制结构、指针级数、项目规则 | 替代目标下 AST 只能用于已确认不受影响的子检查 |
| 文档/契约审核层 | TRACE、需求存在性、pragma登记、人工证据 | 字段存在不证明内容正确 |
| 报告层 | JSON事实记录、HTML阅读、Excel核对、可选SARIF | 不让格式化报告改变检查结论 |

TI 18.1 系列官方手册提供 C99 模式和 MISRA C:2004 检查选项；默认 C 模式与显式 C99 不同。实施时以实际18.1.4版本输出和匹配手册复核。[TI 编译器手册 §6.3、§6.13](https://www.ti.com/lit/ug/spru514p/spru514p.pdf)

Clang LibTooling 可开发基于 AST 的独立工具，编译数据库用于提供每个文件的分析参数。[LibTooling 文档](https://clang.llvm.org/docs/LibTooling.html) [编译数据库规范](https://clang.llvm.org/docs/JSONCompilationDatabase.html)

不要把 clang-format --dry-run 的所有差异直接映射成规范违规。格式器有自身策略，只能辅助实现已与正文逐项对齐的版式检查。[clang-format 配置文档](https://clang.llvm.org/docs/ClangFormatStyleOptions.html)

若 Cppcheck/Clang 无法满足目标相关语义需求，可评估支持该 TI 方言和数据模型的商业分析器。先用同一套小样和探针试用，检查跨文件分析、目标支持、结果导出、离线部署及许可证条件，再决定采购。购买工具不能替代项目自定义规则映射。

## 7. C28x目标适配是第一技术关口

### 7.1 数据模型必须验证

18.1系列手册的 C28x 模型与普通 Windows/Linux 主机不同：char、short、int 为16位，long为32位，long long为64位；float/double为32位，long double为64位，指针存储为32位。sizeof 的“字节”为16位，因此 sizeof(int)=1。[TI 手册 §6.4](https://www.ti.com/lit/ug/spru514p/spru514p.pdf)

这意味着：
- 不可按主机的32位 int 判定溢出、提升、移位和转换。
- sizeof、数组元素数、通信协议8位字节数必须分开。
- 不能通过修改 __SIZEOF_INT__ 等预定义宏让主机 Clang 真正改变内建类型系统。
- 不能把源码 int 统一改成 short 来“适配”，这样会改变语义。
- kcg_uint8、kcg_float64 等别名必须沿当前有效定义解析，不能从名称推断位宽。观察到的默认别名需要进一步核对实际预处理分支，不能直接宣布接口有错。

### 7.2 原始构建与标准模式分开记录

保留 build-original，用于复现现行工程；另在副本/独立分析配置中形成 analysis-c99，用于检验标准要求。若现行构建实际是C89，报告规则基线差异，不能默默给分析器加C99选项后宣布生产工程符合C99。

涉及 --strict_ansi、interrupt、asm 和内联语义时建立扩展登记与兼容性测试。不能为了通过纯C99解析直接删除中断和汇编语义。

### 7.3 探针与失败降级

在独立测试目录生成小程序，由目标编译器与分析器对照；允许编译时断言或查看汇编/符号，不必一开始连接硬件。

至少覆盖：
1. CHAR_BIT、sizeof、整数上下限、plain char符号性；
2. int/unsigned int提升和混合运算、字面量类型、移位边界；
3. double/long double、指针和枚举的实际大小；
4. static inline、结构体/位域布局、volatile和中断扩展；
5. C99标准模式标识及小型特性用例；
6. 编译期可判定边界案例，验证分析器真的采用预期平台。

Cppcheck允许自定义平台XML；其中尺寸配置需要遵循其字段语义，并用探针证明16位字节路径有效。配置文件能够加载不等于所有检查器都正确处理。[Cppcheck 平台配置](https://cppcheck.sourceforge.io/manual.html)

若某类探针失败：仅禁用相应语义结论，将受影响检查标为不支持/待复核，继续可靠的文本和结构检查。不得回退主机默认配置却保留“完整通过”。

## 8. 建立真实编译上下文

1. 解析 .cproject/.ccsproject/.project，列出配置、源文件排除项、include搜索顺序、宏、语言选项、库、链接脚本。
2. 在工程副本中获取一次真实构建命令或现有完整日志，记录实际编译器路径与版本、响应文件、必要环境选项。只采集影响构建的环境变量，避免导出无关敏感信息。
3. 保存 native_commands.json，原样记录真实参数；生成 analysis_compile_commands.json，逐项记录从TI参数到分析参数的转换和损失。TI命令不能原样交给Clang期待兼容。
4. 用数组保存命令参数，避免路径含空格/中文时拼接出错误命令。
5. 对旧绝对路径只在副本的适配配置中重映射；缺目录、缺头文件、缺库都明确报告。
6. 不把所有宏统一定义成1。每套有效产品配置单独分析，保留未激活分支的词法/预处理检查；未做语义分析的分支可见。
7. 头文件通过包含它的翻译单元分析并记录配置；未被包含的头文件用隔离检查入口验证，入口不能引入虚构业务声明。
8. 所有临时目标文件、预处理输出、缓存、CCS元数据都写到独立运行目录。分析路径使用副本或只读源目录，不在原工程生成 Debug/Release。

第一版两个配置都建立清单。若某个配置无法还原，应分别显示该配置失败及缺失原因，不能用另一个配置成功抵消。

## 9. 定制规则的实施方式和易错点

| 项目规则编号 | 实施方法 | 必须覆盖的边界 |
|---|---|---|
| 8、59、62 | 严格UTF-8、物理行字符计数、Tab扫描 | 换行符不计行长；不能按UTF-8字节数计算字符；BOM策略单列 |
| 31、32、37、38、42～44 | 文件名及词法/AST标识符检查 | 名称空间、系统保留名、标准类型例外；拼音和用途不能纯正则定论 |
| 12、13 | 头文件AST检查对象定义和函数定义 | extern声明允许；暂定定义禁止；static inline自动局部变量允许；其static局部对象禁止 |
| 89、90、95、96 | 原始注释和续行标记检查 | //合法；行尾反斜杠危险；注释掉代码先提示；停用分支需原因和交付状态 |
| 97、98、105、106 | 注释字段+需求表关联 | 形式、标识有效性、语义实现关系分别判定 |
| 108、111～115 | include及头文件保护检查 | .c包含、绝对路径、模块自身头文件、保护宏唯一性；不是只找一个ifndef |
| 116、120、124、125～128、323 | 预处理事件与宏展开结构 | 字符串/注释不触发；#和##例外；非活动分支也查指令结构；零形参宏合法 |
| 137～145、158、200～203 | 原始类型+有效类型+目标提升模型 | 不用变量名推断；不直接替换为MISRA2012 essential type定义 |
| 169～172 | 位域定义+目标布局证据 | 模拟器布局不能代表目标；跨存储单元须看真实布局 |
| 174～180、252～258 | 跨文件符号索引 | 同名静态函数与外部符号区别；声明定义、参数名及所属模块 |
| 183、225 | volatile访问及硬件/异步对象清单 | volatile不等于原子；寄存器别名、多次读取、ISR访问范围 |
| 190～195 | AST显式初始化+数据流+启动证据 | 参数/extern不是定义；硬件映射例外；置零不自动证明语义正确 |
| 199、285、286、294 | 范围/路径分析+缓冲区契约 | 分母为变量、跨函数长度、错误路径和未知外部调用 |
| 207、215、216 | 类型化表达式检查 | kcg_bool可能是整数别名；需受控有效布尔类型/对象集合 |
| 230～250 | AST控制流检查 | switch内break与退出外层循环的break区别；注释/字符串不参与 |
| 241 | switch子句结构 | 有处理语句的子句需末尾无条件break；共享空case、无动作default按正文区分 |
| 271、272 | 返回状态契约+调用点数据流 | (void)不能满足错误处理；赋值后从未判断仍不合规 |
| 274、275 | 全工程调用图和入口集合 | ISR、向量表、函数指针、汇编调用、模型回调；未知边不视为无边 |
| 278、281、282、283 | 声明及类型链检查 | typedef藏起的指针级数和数组类型；数组声明与定义区别 |
| 301～310 | 解析后的库调用、宏和调用图 | 注释中的函数名不算调用；包装函数/函数指针/预编译库不得漏记 |
| 311、313、314、315、316 | 多种行数、CFG和嵌套/参数统计 | 物理行、可执行行、代码行分开；复杂度不得用if次数代替 |
| 319、320 | 完整声明类型链检查 | VLA typedef、指向VLA指针、参数中的变长修改类型；const对象并非C99整型常量表达式 |
| 321、322 | 接口约束+调用路径和容量证据 | restrict不等于指针值互异；static数组形参是调用前最小容量约束 |

类型转换规则中的“基础类型”“复杂表达式”“有效布尔值”需要明确解释手册与反例测试。若表内描述不足，应登记可复核的解释提案，不悄悄套用其他标准版本。

复杂度规则编号314指定CFG公式 M=E-N+2。检查器应保存 E、N、M 及CFG生成配置，锁定短路、switch、不可达块的处理方式。新工具若只能提供另一种“复杂度”指标，先以辅助指标展示，不能直接拿它与15比较。

## 10. 测试策略：验证检查器，而不是追求报警数量

每个正式检查器至少有合法例、违规例、边界例和“应忽略”例。复杂规则增加宏、多文件、条件编译、目标类型及等价写法测试。测试样例应满足无关规则，或明确只断言目标规则，避免噪声掩盖错误。

必须有以下回归：
- 注释/字符串中出现 malloc、goto、if，不应当作代码违规。
- extern对象声明和static inline自动局部变量不被编号12误判。
- 在头文件static inline中定义static局部对象应被编号12发现。
- //注释合法；其行尾反斜杠按编号89报告。
- 有意义的(void)返回值忽略与错误状态未检查区分。
- 16位int边界、移位、sizeof单位、typedef后的真实类型。
- KCG文件自身不报规范违规；手写代码对KCG接口的错误调用仍可报告。
- 一个头文件被多个C文件包含时，诊断按位置和配置合理去重。
- 缺头文件、解析失败、超时、工具退出异常不会变成“零问题通过”。
- 不存在检查实例与“检查器没有运行”区分。
- 增量检查修改头文件或宏后，重新检查受影响翻译单元。
- 手工审核/偏离对应源码或规则变更后失效，不能自动沿用。

至少安排两类独立检查：根据规范构造的样例测试，以及从工程副本抽取的实际片段人工复核。不能只测试实现代码自己生成的预期结果。

建议MVP验收门槛：已承诺实现的规则，其规定样例全部通过；保留一组未用于调参的复核样例，对确定性违规报告建议达到不低于95%的准确率。这个95%是拟定工程指标，需要确认，并不证明真实项目召回率或安全性。误报、漏报分别统计，不合成一个模糊“准确度”。

## 11. 第一批实施范围与试点

先选6个C文件作为解析和结果试点：
- SRC/main.c：大量全局、模型接口和入口。
- SRC/APU_IO_DataParse.c：协议字段和类型转换。
- SRC/Fifo.c：缓冲区及索引。
- SRC/driver/Driver_A429.c：驱动与通信。
- SRC/driver/Driver_FPGA.c：硬件地址和寄存器访问。
- SRC/firmware/DSP2833x_GlobalVariableDefs.c：寄存器对象和pragma。

同时纳入它们实际包含的头文件。文件选择用于覆盖不同结构，不代表已发现这些文件违反哪些语义规则。

建议第一批交付约25～35条确定性规则，具体名单在规则登记后冻结。优先选：
- UTF-8、80字符、Tab；
- 文件名、部分确定性标识符形式；
- 头文件保护、包含.c、绝对include路径；
- goto、continue、控制结构大括号、无参数(void)；
- 头文件定义、指针级数、固定参数要求；
- 字面量后缀、八进制等词法要求；
- VLA/柔性数组/可变参数宏；
- 文件行数和函数参数数量。

这是实施目标，不是已经实现或已经验证的覆盖数。随后扩展跨文件符号、CFG、类型转换，最后处理跨函数数据流和证据闭环。不要先承诺“所有规则自动通过”，再用弱关键词检查补齐数量。

## 12. 统一结果模型和报告

### 12.1 先区分执行与结论

执行状态：not_run、running、completed、failed、timeout、unsupported。
结论状态：
- PASS_IN_SCOPE：所有已声明必需子检查完成，适用范围完整，证据足够。
- FAIL：有可确认的违反，给出证据。
- REVIEW_REQUIRED：只能发现候选、需要业务/人工判断。
- NOT_CHECKED：尚未检查。
- BLOCKED：缺规则定义、配置或依赖。
- NOT_APPLICABLE：经适用性判断且有理由，不等于工具不支持。
- DEVIATION_APPROVED：保留违规和经批准偏离，不能改成普通PASS。

对数据流等不完备分析，未发现问题通常只能写“已分析范围内未发现问题”，不自动升级为完整规则PASS。可以将自动子检查标为完成、父规则继续待审核。

### 12.2 finding记录

最少保存：
run_id、rule_id、子检查ID、规范级别、风险优先级、结论类别、引擎诊断ID、引擎版本、文件相对路径、行列、函数名、源代码哈希、配置、证据位置/路径、原始与展开位置、中文解释、修复建议、审核人、审核状态、偏离编号。

“规范级别”与“风险优先级”分别记录，不把所有必须规则都等同为最高安全风险。

位置使用源代码字节偏移或稳定token锚点，并记录报告列号是字节列还是字符列，避免中文注释导致定位漂移。稳定指纹不能只依赖行号；使用规则+文件+符号+规范化局部片段等组合。规则版本、分析参数、依赖改变时重新验证。

### 12.3 输出

一个运行目录中交付：
1. report.html：概览、文件问题、规则覆盖、未完成原因、筛选和源码定位。
2. report.xlsx：纯值核对工作簿。建议4页：检查概览、问题明细、规则覆盖、人工复核与偏离。附源规则行号，保持标准章节顺序。
3. findings.json：机器可读结果和来源证据。
4. coverage.json：每条规则和每个文件/配置的执行与结论状态。
5. run_manifest.json：源码/标准/依赖哈希、工具版本、命令配置、时间和错误。
6. 原始工具日志；可选生成SARIF，不能为了SARIF丢失项目特有字段。

报告首页至少显示：本次应检查/已读取文件数，各配置的应分析/成功/失败翻译单元数，323条规则的状态分布、必须/建议违规数、未完成清单、偏离数量。

必须分开“规则登记完成率”“自动检查实现范围”“本次执行完成情况”。不输出没有可靠分母的“总体合规率”。

## 13. 增量检查、历史问题和准入

采用两个模式：
- 开发增量模式：针对变更及受影响依赖检查新增违规，保留历史问题，不要求一次清完多年代码。
- 基线/发布审核模式：全范围、所有批准交付配置执行，收集人工证据，检查偏离有效性。

增量通过只代表约定范围内没有新增阻断项，不代表项目整体符合标准。头文件、宏、工具版本、规则库或接口契约变化可能影响大量文件，必须按依赖图扩大检查；缺依赖图时回退全量。

建议命令返回码：
- 0：所选模式的准入条件满足；
- 1：规则违规触发准入失败；
- 2：配置、解析、工具或输入错误导致检查不完整；
- 3：本模式必需的人工审核/规则决策尚未完成。

详细状态始终写报告；如果同时有多个问题，按固定优先级返回最关键失败码，不能隐藏其他问题。

项目整体“完成审核”的条件包括：必须规则都得到适用结论，检查无缺项，未解决违规与未知状态已清零，或进入项目允许且有效批准的偏离流程；建议项逐项记录处理结果。存在偏离时明确报告“含批准偏离”，不写“全部规则满足”。

历史基线仅用于识别新增问题，不是批准偏离。偏离至少绑定规则、文件/符号范围、原因、影响、补偿措施、批准人、有效版本/到期条件。宽泛的文件夹通配压制应被检查。

## 14. 人工证据如何与自动检查衔接

人工审核不是留一个空备注栏：
- 每条需要审核的规则自动生成具体任务，列文件、函数、候选位置和缺失材料。
- 需求追溯：导入LLR/SDD目录，校验TRACE引用，再审核实现对应关系。
- pragma和扩展：列全部使用点，对照登记表、目标手册、构建选项。
- 错误返回：维护函数契约，区分状态和业务数据；错误路径设计由工程人员确认。
- 异步访问：建立ISR、DMA/硬件、共享对象清单；检查volatile后仍需并发和原子性证据。
- 位域/硬件：依赖真实布局与寄存器资料。
- 浮点容差、时序和初始化：关联单元测试、集成/HIL或目标运行结果。
- 库：对3个现存二进制库记录版本、实际链接情况、用途、验证材料。没有源码时不声称已对内部实现做源码检查。

审核记录绑定源码、标准、工具配置及相关依赖版本。任何相关输入变化后重新打开任务。模型可生成候选解释与检查器，但不能自行批准偏离、编造需求关联或代替目标运行证据。

## 15. 建议工程结构与接口

建议在独立目录创建，例如：
`E:\02_ECB\04_编码标准\ECB_C99_Checker`。

```text
ECB_C99_Checker/
  README.md
  pyproject.toml
  configs/
    project.yaml
    scope.yaml
    modules.yaml
    build_profiles/
    target_platform/
    contracts/
    decisions.yaml
  rules/
    source_snapshot/
    registry.yaml
    mappings/
  src/ecb_check/
    import_rules.py
    inventory.py
    build_context.py
    runner.py
    adapters/
    checkers/
    results.py
    reporting/
    gate.py
  tests/
    positive/
    negative/
    boundaries/
    target_probes/
    integration/
  evidence/
    reviews/
    deviations/
  baselines/
  runs/
```

以下是拟实现的CLI接口，不是现成工具，实施模型需要开发并测试：
```powershell
ecb-check inventory --config configs/project.yaml
ecb-check import-rules --config configs/project.yaml
ecb-check calibrate-target --profile Debug
ecb-check scan --profile Debug --mode full
ecb-check scan --profile Release --mode full
ecb-check report --run <run-id>
ecb-check gate --run <run-id> --policy development
ecb-check gate --run <run-id> --policy release
```

不必为每条规则建立独立程序。用一个解析过程提取符号、类型、控制结构、注释、include和宏事件，再由多个检查器复用。检查器必须声明所需事实；缺少事实时返回未完成，禁止以空集合代表“没有违规”。

JSON Schema约束配置和结果；工具版本锁定；日志记录真实错误。性能优化在可靠性和第一轮全量报告之后做。

## 16. 分阶段任务与验收

| 阶段 | 主要工作 | 必交付 | 通过条件 |
|---|---|---|---|
| P0 基线 | 读取规则、清单、哈希、规则决策表 | 323条登记、103个C/H清单、范围配置 | 原文可追溯；KCG边界明确；无静默漏项 |
| P1 工程与平台 | 恢复真实命令、配置、目标探针 | 原始/分析命令、ABI证据、限制清单 | 试点文件获得可用上下文；不支持项明确 |
| P2 首批检查 | 实施约25～35条确定性规则 | 检查器、正反例、6文件试点报告 | 测试通过；误报定位可复核；不写源文件 |
| P3 全范围扩展 | 42C/61H与头文件依赖、两配置、跨文件规则 | 全量报告、解析失败和未覆盖表 | 每文件/配置有去向；语义失败不假通过 |
| P4 语义与证据 | 数据流、CFG、契约、需求、偏离 | 深层分析报告与审核任务 | 已实现范围校准通过，待审项清晰 |
| P5 日常运行 | 增量、全量、准入、结果归档 | 一键脚本、部署和操作说明 | 同输入可复现；变更使历史证据正确失效 |

P1目标适配失败时，P2中不依赖目标语义的规则仍可继续；P3/P4相应语义结论必须保持未完成。不要为赶阶段把未知结果改为通过。

投入预估仅供安排：有相关静态分析经验的工程师配合模型，P0约1～2人日，P1约3～7人日，P2约4～7人日，P3～P5约12～24人日；合计约20～40人日。另需规范/嵌入式负责人约3～6人日分散评审。这不是报价或承诺，深层跨过程分析、缺失工具链和硬件证据可能显著增加时间。应以P1试点结果重新估算；已有商业工具可能缩短部分适配工作，但增加许可及评估成本。

## 17. 实施验收清单

- [ ] 原Excel和原ECB_MIRROR均未被修改；前后哈希核对。
- [ ] 当前版本323条全部登记，277必须/46建议与来源一致。
- [ ] 103个非KCG C/H文件全部入清单；5个汇编、3个链接脚本、3个库有独立处理说明。
- [ ] KCG不产生范围内规范违规，但真实依赖可解析。
- [ ] Debug/Release与实际产品配置对应，失败配置单独可见。
- [ ] 未把主机数据模型当作C28x；目标探针有结果。
- [ ] 每条已实现规则有语义映射、样例及限制说明。
- [ ] 解析失败、缺文件、超时、未运行、阈值缺失不会产生PASS。
- [ ] 312号规则阈值未确认前只统计、不判限值。
- [ ] 同一问题合理去重，规则及来源追溯不丢失。
- [ ] 报告能回答“哪里违反了哪条规则、依据是什么、还有什么没检查”。
- [ ] 两次同输入运行的实质诊断一致，时间戳等易变字段除外。
- [ ] 审核和偏离不因简单重跑被覆盖，输入变化会使相关记录失效。
- [ ] 没有自动修改、重命名、格式化、编码转换或批量修复源工程。
- [ ] 运行结束仅清理本次独立目录内确认无用的临时文件，保留报告和必要证据。

## 18. 可直接交给实施模型的任务指令

你要实现一个面向Windows、TI F28335/C28x工程的本地编码规范检查系统。先完整阅读本方案与“规则与代码基线快照.json”，再读取实际输入核对哈希。唯一项目规范是指定Excel的“优化后规则”工作表中的规则标题、规则说明和规范级别。当前基线323条，但不能把该数字硬编码为永远不变的规则总量；版本变化时先报告差异。

检查对象是 ECB_MIRROR 中除 SRC/KCG_Code 外的代码，不能未经确认额外排除TI firmware、INCLUDE或libraries。KCG仅排除规范诊断，保留真实接口依赖。分别登记汇编、链接脚本、库和工程配置的适用要求。

必须保护源文件：所有要调整的工程、源码或标准先创建副本；方案讨论期间不得修改原文件。实现检查系统写到独立新目录，缓存、测试和构建输出也写到该目录。不要自动修复业务代码，不要为了通过解析修改业务类型、注释掉硬件访问或删除宏。

先完成P0，再做P1目标适配，并实施P2的一批检查器和试点。登记323条规则不等于实现323条。每条规则要有自动/部分自动/人工/受阻的真实状态；对复合规则逐项拆分。SCS_01_122缺阈值时不得自填数字。MISRA版本差异和C99项目改写必须以本表为准。

从真实TI构建恢复参数，不要把普通Clang的默认类型模型冒充C28x。先验证CHAR_BIT、sizeof、整数提升和浮点类型等；任何无法校准的语义检查必须标为未完成，不得“零报警即通过”。保留原始构建与C99标准检查配置的差异。

优先交付CLI、规则登记、目标探针、约25～35条经过正反例验证的检查器、6文件试点报告；随后扩展到全范围、跨文件与人工证据。不先开发网站、不先做大规模自动修复。一个检查器完成后运行对应验证，再提交可审查结果。

最终交付源代码、锁定的依赖/版本、README、一键运行方式、HTML与Excel报告、JSON明细、覆盖表、原始日志、已知限制及待决策清单。报告必须区分实际违规、候选问题、没检查、工具失败、规则缺失和批准偏离。不能编造“已经满足全部规范”的结论。

每阶段汇报已完成内容、真实执行命令、输入版本、测试证据、限制与下一步。遇到局部阻塞先完成其他独立工作，再提出具体缺失信息；不要在未做核查前笼统要求用户补全所有材料。

## 19. 交付文件与本次检查边界

- 本文：完整实施设计、任务拆分与验收要求。
- 规则与代码基线快照.json：323条原始规则的全部列值、源行号、标准哈希、文件清单与哈希、工程元数据。它是输入快照，不是违规报告，也不是已经审核通过的检查器映射。
- 当前仅确认本方案中明确标注的目录、字段、文本和配置内容；未声称源码已通过语义分析、目标构建或运行测试。

已有源码和规则均保持原样。今后若标准或源码变化，先更新基线和差异记录，再复用本方案。



========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\01_方案\UI改版实施方案_V1.0_20261016.md ==========
mtime=2026-10-16 12:20 size=31.8KB
# ECB 编码标准检查器 UI 改版实施方案

- 版本：V1.0
- 日期：2026-10-16
- 项目：E:/02_ECB/04_编码标准/03_编码标准检查器
- 本轮交付：实施方案；尚未改造软件界面。
- 下一阶段交付：在原型副本上完成可操作、可离线查看的三页 UI 样稿，并保留原有演示流程。

> tony老师，本方案将主界面、问题复核、结果总览统一在同一套 Arco 风格下。首页突出下一步操作；复核页借鉴 SonarQube 的代码与证据组织；结果页借鉴 Tabler 的摘要与图表排版。三个页面属于同一套软件，不采用三套互不一致的皮肤。

## 1. 🎯 目标、依据与阶段边界

### 1.1 用户已经明确的目标

1. 当前 UI 过于粗糙，希望先改进界面；正式检查能力后续考虑。
2. 主界面简洁清晰，打开后知道当前项目和下一步操作。
3. 代码审查/复核页面专业，代码、问题及规则依据能够联系起来阅读。
4. 结果页面有清楚的可视化，能够理解问题分布、检查完整性和复核进展。
5. 本轮先形成方案，由用户另开对话执行。

用户参考了 Arco Pro，上一轮建议以其统一视觉语言作为基础。本方案据此制定实施默认值；具体像素、组件拆分与布局断点属于执行时可调整的设计选择，不等于用户逐项指定了技术细节。

### 1.2 本阶段完成什么

- 在旧原型完整副本中实现三个重点页面：主界面、问题复核、结果总览。
- 三个重点页面可导航、可操作，使用明确标注的演示数据。
- 原有规则浏览、检查任务、历史记录、演示说明等入口继续可达，并统一基本样式。
- 保留原型已有的规则选择、模拟任务、停止/继续、复核、历史和导出演示。
- 提供截图、使用说明及验证记录，方便用户评价实际阅读和操作体验。

本阶段不要求接入真实检查引擎、扫描真实工程、更新正式规则基线、建立账号系统、实现生产级历史比对或打包正式 EXE。也不修改 Excel 标准、被检查工程源码、原始需求文档和参考图册。

这里的“功能后续考虑”指正式检查能力后续实现；UI 样稿仍需要必要的导航、筛选与状态联动，避免交付只有外观的静态截图。

### 1.3 执行优先级

| 优先级 | 内容 |
| --- | --- |
| P0 | 副本保护；三页完整；统一风格；内容可读；状态和统计真实表达；离线可查看 |
| P1 | 三栏折叠/调整；图表筛选联动；已有演示流程回归；截图及验收记录 |
| 后续 | 深色主题；正式前端框架迁移；复杂编辑器；真实引擎；生产级性能与 EXE |

默认先完成浅色主题。不要为了深色切换、动效或大型组件框架推迟三页主流程。

## 2. 📂 现有材料与读取顺序

以下材料均位于项目根目录下，执行前核对实际存在的版本。

| 顺序 | 路径 | 用途 |
| --- | --- | --- |
| 1 | 00_项目管理/项目目录与版本管理说明_V1.0_20260922.md | 目录、版本和历史保护约定 |
| 2 | 02_需求/ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md | 功能语义和边界，重点看第 10～14 节 |
| 3 | 03_设计/界面演示_V0.1_20260922/启动演示.html | 现有可操作 HTML 原型入口 |
| 4 | 03_设计/界面演示_V0.1_20260922/使用与评审说明_V0.1_20260922.md | 演示数据与未实现能力说明 |
| 5 | 03_设计/界面演示_V0.1_20260922/01_资源/ | 当前页面、样式、状态和交互实现 |
| 6 | 03_设计/UI参考调研_V1.0_20261015/打开UI参考图册.html | 已保存的 UI 参考及图片来源 |

原型资源的主要职责如下：

| 文件 | 当前职责与改版关注点 |
| --- | --- |
| app.js | 状态、导航、规则快照、样例问题及本地保存 |
| views.js | 页面内容与布局，三页改造的主要入口 |
| app.css | 视觉样式，适合提取统一颜色、字号、间距 |
| actions.js | 选择、模拟执行、停止/继续、复核和重置 |
| rules-data.js | 历史规则快照，保留原文及身份，不顺带更新规则 |
| report.js / export.js | 原有报告展示与导出，保持入口及内容可用 |

截至方案编写时，原型包含 11 个文件，属于 HTML/CSS/JavaScript 演示，不是正式 EXE。原有路由为项目与版本、规则浏览、检查任务、问题复核、历史与报告、演示说明。

参考图册属于资料集合，并非已改造的软件。图册中较早的综合推荐不作为本轮执行结论；本轮按“Arco 统一风格 + SonarQube 复核组织 + Tabler 结果排版”实施，保留图册原文件。

### 2.1 在线视觉依据

这些链接用于理解设计语言和信息组织，运行原型不得依赖在线站点：

- Arco Pro 官方项目：https://github.com/arco-design/arco-design-pro-vue
- Arco Pro 工作台参考：https://vue-pro.arco.design/dashboard/workplace
- SonarQube 问题复核说明：https://docs.sonarsource.com/sonarqube-server/user-guide/issues/reviewing
- Tabler 官方项目：https://github.com/tabler/tabler
- Tabler 演示：https://preview.tabler.io

不要把 Arco 工作台的热门内容、推广、公告、访问量等模块搬入检查器。不要将参考项目的品牌标志作为本软件标志。若直接引入第三方代码、图标或字体，核对其许可并保留所需声明。

## 3. 🛡️ 副本与实施方式

### 3.1 先复制，再修改

1. 列出原型文件并记录 SHA-256。
2. 完整复制 03_设计/界面演示_V0.1_20260922。
3. 新目录建议为 03_设计/界面演示_V0.2_YYYYMMDD，日期取实际执行日。
4. 如果目标目录已经存在，先判断是否为用户要求继续的版本；不要覆盖现有成果。需要新版本时递增版本或使用明确的新后缀。
5. 样式、页面、交互和新增数据均只写入副本。
6. 完成后重新校验原型文件，确认没有变化。

保留原始报告样例，不将其改名后冒充新界面的新检查结果。源目录、原始需求、规则标准和 UI 图册均不在本阶段修改范围内。

### 3.2 推荐技术路线

默认沿用现有 HTML/CSS/JavaScript，在副本中重构布局和样式，借鉴 Arco 的设计语言。这样能保留现有演示交互，并继续提供简单的本地打开方式。

采用 Arco 风格不等于必须立即引入完整 Arco Pro/Vue 工程。正式前端架构和 EXE 容器后续结合引擎、离线部署和维护成本确定。

如执行者有充分理由引入组件库，应在交付说明中解释收益、增加的依赖与启动方式，并满足离线交付要求。不要把安装开发环境作为用户观看样稿的前提；不要依赖 CDN、在线字体或远程接口才能显示核心页面。

### 3.3 本地保存必须隔离

旧原型的 localStorage 键为 ecb-checker-demo-v01。新副本使用独立命名，例如 ecb-checker-demo-v02，并在数据结构变化时记录 schema 版本。

- 不读取旧记录后无提示覆盖其结构。
- 新原型的“清空演示记录”只能清理新版本自己的数据。
- 不使用 localStorage.clear()。
- 旧原型和新原型应能独立打开，互不破坏记录。
- 本地保存只是演示便利，不等于正式审计存储或账号认证。

## 4. 🎨 统一视觉规则

### 4.1 整体气质

中文桌面工具，清楚、克制、专业。浅灰背景、白色内容面板、适量蓝色强调；通过字号、留白、分隔和对齐组织信息，不依靠大量彩色卡片制造层次。

以下是实施起点，可通过实际截图微调：

| 元素 | 建议默认值 |
| --- | --- |
| 主色 | 蓝色，例如 #165DFF |
| 页面背景 | 浅灰，例如 #F5F7FA |
| 正文/辅助文字 | 深灰/中灰；辅助信息保持清晰可读 |
| 中文正文字号 | 14～16 px；重要状态不使用过小字号 |
| 页面标题 | 22～26 px；避免每个区块都使用大标题 |
| 代码字号 | 13～14 px 等宽字体，可按可读性调整 |
| 间距 | 以 8 px 为基础，常用 8/16/24 px |
| 圆角 | 6～8 px；阴影轻量，优先使用边框 |
| 表格与列表 | 行高适中、对齐统一、悬停与选中态明确 |
| 图标 | 同一套线性风格，配合文字；产品内不混用大量 emoji |

文档中的 emoji 便于阅读，不要求产品按钮都使用 emoji。

### 4.2 一套外壳，三种信息密度

- 固定位置的应用名称、项目/任务上下文、主导航。
- 页标题、面包屑、按钮高度、状态标签、提示条与弹窗风格一致。
- 首页留白多；复核页密度高；结果页摘要和图表分区清楚。
- 不在进入复核页时突然切换深色皮肤或另一套导航。
- 复核页允许折叠主导航，优先给代码和证据留空间。
- 常规技术日志放在可展开区域，避免占据首页核心位置。

### 4.3 状态视觉语义

| 语义 | 表达方式 |
| --- | --- |
| 主要操作、当前选择 | 蓝色 |
| 待复核、缺条件、需要注意 | 黄/橙色标签，并写清原因 |
| 已确认不符合 | 红色文字/图标提示，不将整页染红 |
| 未执行、尚未接入 | 灰色标签，仍保持可读 |
| 任务流程已完成 | 可使用完成图标，同时列出未执行/受阻等情况 |
| 检查符合 | 只有有依据的检查结论才可使用，不从任务结束推导 |

所有状态必须同时有文字。规范级别“必须/建议”等与问题严重程度是不同维度，不自行映射为“致命/严重/轻微”。

## 5. 🏠 主界面：明确当前状态和下一步

### 5.1 页面目标

打开后能快速回答：当前是什么项目、采用什么版本、是否已有任务、下一步应做什么。

### 5.2 建议布局

~~~text
┌─────────────────────────────────────────────────────┐
│ 应用名称                 项目/任务上下文   演示标识  │
├────────┬────────────────────────────────────────────┤
│ 主导航 │ 项目概览                    [开始/继续任务]│
│        │ 项目名称 · 代码版本 · 规则快照              │
│        │                                            │
│        │ 当前项目与检查准备                         │
│        │ 版本确认 / 已选规则 / 本次范围 / 未确认项   │
│        │                                            │
│        │ 最近任务                                  │
│        │ 时间 任务 范围 执行状态 复核状态 [查看结果] │
│        │                                            │
│        │ 简要说明 / 可展开的演示与能力边界           │
└────────┴────────────────────────────────────────────┘
~~~

### 5.3 必须展示

- 项目名称、代码版本/快照身份、规则快照日期。
- 当前规则选择和检查范围；内容缺失时写“未确认”，不补造版本。
- 根据实际状态显示主操作：准备检查、开始演示任务、继续演示任务或查看最近结果。
- 最近任务列表，进入任务后能继续复核或看结果。
- 清楚但不过度抢眼的“UI 演示 / 模拟结果”标识。

首页不放大量统计卡、排行榜和趋势图。最多保留少量直接影响操作的信息，例如“已选规则”“最近任务状态”“待复核问题”，且明确各数字对应哪次任务。

### 5.4 首次使用和有记录时的区别

- 无任务：显示检查准备流程和主操作，不用满屏“0”模拟仪表盘。
- 有任务：突出最近任务和继续入口。
- 任务停止：显示已保留部分结果及继续条件。
- 版本或规则发生变化：提示需重新确认，不能直接沿用旧结果作为当前结果。

## 6. 🔍 问题复核：代码居中，证据联动

### 6.1 页面目标

让用户围绕一条问题完成“定位 → 阅读代码 → 理解规则 → 判断 → 记录”的过程。

### 6.2 建议布局

~~~text
┌────────────────────────────────────────────────────────────┐
│ 问题复核  任务/版本/范围                [结果总览] [筛选]  │
├──────────────┬──────────────────────────┬──────────────────┤
│ 问题队列     │ 文件路径 / 位置 / 只读   │ 规则与判断依据   │
│ 搜索与筛选   │                          │ 规则编号和标题   │
│              │ 代码上下文               │ 规范级别与正文   │
│ 问题摘要     │ 行号 / 语法区分          │ 报告原因与证据   │
│ 规则/文件    │ 当前问题范围高亮         │ 修改建议与条件   │
│ 复核状态     │                          │                  │
│              │ 文件级问题显示文件证据   │ 人工复核与记录   │
│              │ 不虚构代码行             │ 状态/理由/保存   │
├──────────────┴──────────────────────────┴──────────────────┤
│ 当前筛选数量 / 任务提示 / 上一条与下一条                    │
└────────────────────────────────────────────────────────────┘
~~~

### 6.3 布局和操作要求

- 宽窗口参考比例：问题队列 24%、代码 48%、证据 28%，仅作为起点。
- 问题队列和证据面板可折叠；宽窗口支持调整至少一个分栏宽度。
- 较窄窗口优先保留代码，将证据改为抽屉或标签页；不要强行压缩三栏。
- 面板内长内容独立滚动，避免出现多个无意义的嵌套滚动条。
- 中文规则正文换行；长路径可缩略，但必须能查看完整路径。
- 代码保持只读；长行可横向滚动，不能被裁掉。
- 当前选中问题、代码范围、规则详情和复核表单来自同一问题身份。
- 切换问题前若有未保存修改，提示保存或放弃；不静默丢失理由。
- 筛选后选中项不在列表时，切换到有效项或显示空态，不能保留错配证据。
- 同一问题可以关联多处位置；没有关联位置数据时不要制造链接。
- 文件命名样例属于文件级问题，可重点展示路径、名称和规则依据；不要为美观虚构行号。代码密集的样例可使用现有 79 号规则演示，但仍须标注历史样例身份。

### 6.4 队列和筛选

队列主要显示：问题摘要、规则编号、文件/位置、复核状态。完整长字段放入详情。

优先支持当前样例能够驱动的筛选：文本、规则/分类、规范级别、复核状态、文件。没有真实模块映射时，不从任意路径猜测正式模块归属。

筛选条显示有效筛选条件及“清除筛选”，并区分“该任务没有问题”和“当前筛选没有匹配问题”。

### 6.5 复核区的语义

机器诊断、人工判断、整改进度、偏离信息分开呈现。不可因将问题标为“误报”或“已批准偏离”而删除原始诊断。

现有原型把若干状态放在同一 review 字段中。改版可以保留兼容字段，但应增加清晰的展示映射，或在新副本中拆分演示字段；旧记录不应被静默转换。原始样例的机器结果保持可追溯。

- 误报：需要理由。
- 已修改待复检：仍保留问题，不能直接显示已通过。
- 偏离：表达为记录外部审批结果；演示记录明确标注，不把按钮设计成软件自行批准。
- 人员、时间、理由和证据分别展示；本地填写人员不等于身份认证。
- 建议区展示修改方向或安全的样例预览，不提供直接改写真实源码的动作。
- 保存只更新演示复核记录，不改写检查时的代码和规则快照。

## 7. 📊 结果总览：每张图回答一个问题

### 7.1 页面目标

让用户看懂本次检查范围、执行完整性、问题分布和人工复核进展，并能进入相应明细。

### 7.2 建议布局

~~~text
┌──────────────────────────────────────────────────────┐
│ 结果总览   任务选择                         [导出]  │
│ 项目 · 代码版本 · 规则快照 · 本次范围 · 演示标识      │
│ 结论提示：演示任务结束；仍有未接入/待复核等情况        │
├──────────────────────────────────────────────────────┤
│ 选中规则 | 执行状态摘要 | 发现的问题 | 待复核问题     │
├───────────────────────────┬──────────────────────────┤
│ 问题分布：规则分类/文件    │ 规则执行情况             │
│ 横向条形图，可进入明细     │ 状态条 + 数量 + 原因     │
├───────────────────────────┼──────────────────────────┤
│ 人工复核进展              │ 历史记录/比较条件        │
│ 状态分布 + 列表入口       │ 无可比数据时显示说明     │
├──────────────────────────────────────────────────────┤
│ 关键问题 / 未完成事项 / 明细入口                      │
└──────────────────────────────────────────────────────┘
~~~

### 7.3 图表优先级和交互

| 视图 | 回答的问题 | 推荐表现 | 点击后的行为 |
| --- | --- | --- | --- |
| 问题分布 | 问题集中在哪类规则或哪些文件 | 横向条形图，显示数值 | 进入问题复核并带入筛选 |
| 执行完整性 | 哪些规则执行了，哪些还没有 | 状态条、数量表和原因 | 打开相应规则执行明细 |
| 复核进展 | 哪些问题还需要人判断 | 横向状态条或简洁分布图 | 进入对应复核状态的问题 |
| 历史记录 | 以前运行过什么 | 任务列表 | 查看该次结果 |
| 可比变化 | 与可比任务相比发生了什么 | 数字摘要/简单变化图 | 展示对应明细及比较范围 |

首版重点做好前三项。历史比较没有实现时，明确显示边界，保留历史任务查看即可。不要为了填满页面制造趋势曲线、修复率或所谓质量评分。

图表必须有文字数量和可查看明细，不只能靠颜色辨认。规则执行受阻不等于产生一条代码问题，点击受阻段应进入规则/任务明细，而不是显示空的问题列表。

### 7.4 统计口径

1. 每个结果页面绑定一条明确的任务记录；筛选数、图表数和导出范围标明一致的任务与口径。
2. 选中规则数、任务处理进度、实际执行情况、发现问题数、人工复核情况是不同指标。
3. 执行状态的统计按每条规则记录的一个主执行状态计数，确保互斥；待复核等附加维度另列，不混进同一总数反复相加。
4. 问题数量默认按稳定问题 ID 去重。一个问题关联多条规则时，区分“问题数”和“规则命中数”。
5. 图表采用 Top N 时，提供“其他”或完整列表，不能让图形合计与总数不一致。
6. 未执行、尚未接入、部分完成、受阻、需要重新验证、不适用等按真实记录显示；缺少数据的维度写“暂无记录”，不能当作零。
7. “发现 0 个问题”不代表已执行全部规则，也不代表工程符合全部规范。
8. 不展示无可靠分母的“总体合规率”。可以展示有明确分母的任务处理进度，但名称和说明必须准确。
9. 历史任务只有在代码、规则、范围、配置、引擎等比较条件满足时才能比较。“本次未再发现”也不自动等于已证明修复。
10. 只有一条任务时显示历史空态，不生成示意趋势冒充已发生历史。

这些约束对应原需求 FR-REP-05、FR-REP-06、FR-HIS-02、FR-ISS-06。图表数量不需要多；每张图的口径和去向清楚才有价值。

## 8. 🧭 其他入口与已有演示行为

三个重点页面不是删减其他功能入口的理由。

| 原有内容 | 新版安排 | 保留的最小行为 |
| --- | --- | --- |
| 项目与版本 | 主界面的准备区或独立子页 | 填写版本、确认上下文，变化后重新确认 |
| 规则浏览 | 独立入口，使用统一外壳 | 分类/搜索、单条详情、规则选择 |
| 检查任务 | 独立入口或主流程中的任务页 | 启动、进度、停止、满足条件时继续、日志 |
| 问题复核 | 三个重点页面之一 | 切换问题、代码/规则联动、记录复核 |
| 历史与报告 | 结果总览 + 历史列表 | 切换任务、查看原结果、原有导出 |
| 演示说明/设置 | 保留入口，样式统一 | 能力边界、本地记录说明、仅清空本版数据 |
| 规则变化演示 | 演示说明或辅助区 | 保留现有变化/恢复演示及失效提示 |

新导航可以调整名称与分组，但不得留下点击无反应的可用按钮。未实现动作应禁用并给出原因；不要用“成功”提示代替真实动作。

导出继续沿用已有 HTML/Excel 演示能力。仅因界面改版不要求扩大报告格式；需要适配统计字段时，在副本中同步调整显示和导出，确保含义一致。不要声称导出演示报告就是正式检查报告。

## 9. 🧾 已核实的旧原型限制与容易误改的位置

### 9.1 历史规则快照

旧使用说明记载 2026-09-22 的历史快照，包含 323 条规则、17 个章节。它不应被展示为当前正式标准的规则总数。

本阶段默认保留该快照并标明日期。最新标准有独立维护过程；不要为做 UI 顺带导入、删改、合并或重新编号规则。后续若要求接入最新基线，再核对当时的正式 Excel 与交接文件。

旧需求及演示包含 312 号规则“阈值缺失”情形，这只作为旧版本材料中的情形处理。未经核对，不能写成当前正式标准仍然存在的缺陷。

### 9.2 模拟任务和样例

旧 app.js 中有 33～38、79 号规则对应的 7 个样例定义；样例定义数不等于每次任务的问题数。任务只对所选规则生成相应样例。样例路径使用 demoSamples，不是当前工程扫描结果。

旧任务可能产生：样例不符合、需人工判断、条件缺失、尚未接入、映射待验证、未执行等状态。当前没有依据把其余规则默认计为“通过”。

优先复用现有样例。若为了展示空态、长文本或分布需要增加数据，应单独设置“UI 展示数据集”，标明为模拟，并与已有任务记录隔离。不要随意填入数百条工程问题、真实人员审批或虚假执行耗时。

### 9.3 旧 coverage() 的含义

旧 coverage(run) 按结果状态不是 waiting 进行计数，包含尚未接入、条件缺失等已处理状态。因此它最多表达演示流程处理进度，不能直接命名为“已执行规则比例”“检查通过率”或“合规率”。

新版要么重命名并说明其含义，要么按实际状态分别计算执行摘要。任务状态 done 同样只表示该演示流程结束，不代表所选规则全部实际执行。

### 9.4 历史与复核状态

旧原型可保存和重新查看任务，但这不等于已经实现了正式历史差异分析、规则能力校准和生产级审计链。

原型中的人员、理由、偏离记录仅在本地演示。新 UI 不应通过徽章、勾选或绿色状态，把这些演示内容包装成正式审批证据。

### 9.5 代码与规则文本安全显示

保留原有文本转义策略。代码片段、文件路径、规则正文和复核理由按数据渲染，不能作为 HTML 或脚本执行。复制、筛选和布局改造不得破坏此边界。

## 10. 🛠️ 执行步骤与阶段产物

### 步骤 1：读取与复制

- 阅读本方案、第 2 节入口和适用的 AGENTS.md。
- 观察旧原型主要流程，确认已存在的功能与限制。
- 记录原型清单/哈希，复制为新版本。
- 确定新存储键，保持旧数据独立。

产物：完整原型副本、原始文件校验记录。

### 步骤 2：统一外壳与数据口径

- 建立颜色、字体、间距、按钮、标签、卡片和表格的统一样式。
- 统一导航及任务/版本上下文。
- 确定演示标识、统计口径和状态文字。
- 保持原有关键数据与事件可复用，避免仅为视觉改版重写全部逻辑。

产物：所有入口使用一致外壳，三页都有可识别的结构。

### 步骤 3：完成主界面

- 完成首次使用、有历史任务、停止待继续等状态。
- 主操作能进入对应流程。
- 不添加与代码检查无关的运营内容。

产物：可操作主界面及首张截图。

### 步骤 4：完成问题复核

- 问题、代码、规则、复核表单关联正确。
- 完成长文本、文件级问题、代码级问题与筛选空态。
- 完成面板折叠/调整和小窗口适配。

产物：复核页面及包含代码样例的截图。

### 步骤 5：完成结果总览

- 摘要与图表来自同一任务数据。
- 图表点击进入正确的规则明细或问题筛选。
- 历史不足、不具可比性、未完成任务分别表达。
- 保留并核对已有导出入口。

产物：结果总览及截图。

### 步骤 6：回归与交付

- 执行第 11 节中的关键操作和视觉检查。
- 对照原型哈希确认源文件未修改。
- 将实际完成、已验证、未验证和后续能力分开记录。
- 清理本次产生的空文件夹、无用缓存及临时构建产物；保留交付文件、证据和必要问题记录。

产物：演示入口、截图、使用说明、变更与验收记录。

执行中可以自行确定正常的组件、样式和布局细节。遇到影响正式规则语义、检查结论、真实源码修改、外部上传或任务范围的歧义时，再向用户明确具体问题；不要为字号、间距等常规选择反复停下。

## 11. ✅ 验收清单

以下是下一对话的执行验收要求，编写本方案时尚未执行这些 UI 检查。

### 11.1 视觉与阅读

| 检查项 | 通过标准 |
| --- | --- |
| 统一性 | 三页共用导航、按钮、字体、配色和状态语义 |
| 首页 | 项目与下一步突出；无任务时有清晰引导 |
| 复核页 | 代码/文件证据为主体，规则可读，面板不会挤压到不可用 |
| 结果页 | 概要和图表有明确口径，明细可达 |
| 长内容 | 中文长规则、长路径、长代码行不遮挡关键操作 |
| 窗口变化 | 主要操作始终可达，无非预期全页横向溢出 |
| 状态表达 | 不仅靠颜色；演示、未知、未执行、受阻等明显可辨 |
| 基本操作 | 键盘焦点可见；标签和按钮可读，不仅依赖悬停 |

建议至少检查一个较宽桌面窗口与一个较窄窗口。可用参考尺寸为 1920×1080、1440×900、1366×768；记录的是实际可用浏览器内容区及缩放状态，不把物理屏幕分辨率当成内容区宽度。

具备条件时检查 Windows 125%/150% 显示缩放。浏览器缩放或响应式模拟只能作为相应层面的验证，不能声称等同于所有 Windows DPI 环境。

### 11.2 关键流程

1. 新版本首次打开，没有旧记录污染。
2. 确认项目/版本 → 浏览并选择规则 → 启动演示任务。
3. 运行中可查看已产生结果；停止后保留部分结果。
4. 输入未变时继续；改变版本/规则等后不会错误继续。
5. 切换问题时，问题、位置、规则和复核表单保持一致。
6. 筛选、清除筛选、无匹配结果都可正常使用。
7. 误报理由校验、复核保存和再次打开记录有效。
8. “已修改待复检”不变成已经通过；偏离不删除原诊断。
9. 结果统计与当前任务明细可核对，图表入口使用正确筛选。
10. 历史任务可重新打开；无可比历史时不生成假变化。
11. 原有 HTML/Excel 演示导出可触发并检查基本内容；未实际检查的格式明确标为未验证。
12. 清空新版本数据后，旧版本记录仍保留。
13. 核心页面断网可查看，没有外部资源缺失。
14. 原型源目录哈希保持不变。

不要求为每个 CSS 细节编写自动测试。统计、状态转换或导出数据结构若发生实质修改，可增加少量针对具体风险的验证。不要用语法检查通过替代实际页面检查。

### 11.3 证据要求

- 至少保存首页、复核页、结果总览各一张实际渲染截图。
- 复核页截图应能看清问题、位置和规则的对应关系。
- 记录浏览器/预览方式、实际窗口大小、缩放、任务样例与主要检查结果。
- 原型语法或静态链接检查、实际浏览器视觉检查、交互检查分开记录。
- 如果当前工具不允许打开本地页面或没有合适渲染环境，遵守工具限制，不绕过限制；完成可以进行的检查，明确列出未验证项和用户手动验证方法。
- 截图应来自新原型，不用参考站点截图冒充实现结果。
- 不声称完成真实 TI C28x 检查、硬件验证、工程合规或正式 EXE 部署验证。

## 12. 📦 下一阶段交付结构

建议在新副本目录中形成以下内容；只创建确有内容的目录：

~~~text
03_设计/
└─ 界面演示_V0.2_YYYYMMDD/
   ├─ 启动演示.html
   ├─ 01_资源/                         # 新界面的本地资源
   ├─ 02_报告样例/                     # 标明版本与演示来源
   ├─ 03_界面截图/
   │  ├─ 01_主界面.png
   │  ├─ 02_问题复核.png
   │  └─ 03_结果总览.png
   ├─ 使用与评审说明_V0.2_YYYYMMDD.md
   ├─ UI改版变更与验收记录_V0.2_YYYYMMDD.md
   └─ 原始文件校验_V0.2_YYYYMMDD.json
~~~

说明文档应包含启动方法、建议评审顺序、实际完成内容、演示数据边界、已验证项目、未验证项目和下一步工作。旧版说明若保留在副本中，注明其历史身份，避免多个文档都自称当前入口。

最终向用户提供可点击的启动入口、三张截图及验证记录，先展示成果，再说明必要的限制。不要只交付新一轮参考图片集合。

## 13. 📌 本方案编写时的状态与给下一对话的指令

### 已完成

- 已查看现有原型的页面、状态和动作实现及相关需求。
- 已建立 UI 参考图册；本方案给出更新后的统一方向。
- 已核对原型中的模拟执行、历史规则快照、统计和复核语义风险。
- 已形成三页设计、执行步骤、保留功能和验收要求。

### 尚未完成

- 尚未复制并改造 V0.2 原型。
- 尚无新 UI 的截图或实际交互验证。
- 尚未接入真实检查引擎、最新规则基线或正式 EXE。
- 方案中的布局比例、尺寸和视口范围属于实施建议，需用真实渲染结果检验。

### 下一对话的起始任务

读取本文件与第 2 节列出的入口，先完整复制原型，再在副本中实施三个可操作页面。使用 Arco 统一风格，首页简洁，复核页突出代码和规则证据，结果页展示可靠统计并可进入明细。保留原有演示入口与主要交互，明确标注模拟数据。完成后按第 11、12 节验证并交付。

本轮只编写方案，不执行 UI 改造。下一对话收到用户的执行指令后，可直接按方案完成常规实现，不需要再次把整体方向重新讨论一遍。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\02_需求\ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md ==========
mtime=2026-09-22 16:27 size=37.1KB
# ECB编码标准检查器 软件需求规格说明书

| 文档属性 | 内容 |
|---|---|
| 文档编号 | ECB-CHK-SRS |
| 文档版本 | V1.0 |
| 日期 | 2026-09-22 |
| 文档用途 | 约束检查器开发、界面设计、测试及交付验收 |
| 当前阶段 | 需求文档初版；未开始检查器实现 |
| 产品形式 | 可在目标Windows电脑上双击运行的桌面EXE安装包或便携包 |
| 开发工作目录 | E:\02_ECB\04_编码标准\03_编码标准检查器 |
| 需求来源 | 用户提出的五项功能、随后确认的补充功能及前期只读核查 |
| 关联方案 | ../01_方案/自动化检查方案_20260922/ECB_MIRROR_C99自动化检查实施方案.md |

## 1 文档目的与适用顺序

本产品帮助用户选择明确版本的代码和编码标准，按章节、小标题或单条规则执行检查，理解规则出处，定位不符合项，组织复核，并保存可追溯的报告。用户通过图形界面完成正常操作，不需要安装Python、输入命令或手工编辑配置文件。

本需求文档规定“产品必须具备什么能力以及如何验收”；检查算法和工具适配方式由后续设计文档落实。已有自动化方案继续作为技术研究参考。其中“先交付命令行、第一版不做界面”的交付安排，由本文件的桌面界面要求替代。已有方案和历史快照保持原样，不改写历史记录。

发生不一致时按以下顺序处理：
1. 用户后续明确确认的变更及对应新版本需求；
2. 本需求文档；
3. 技术方案和设计文档。
编码规则自身的执行内容，以选定版本Excel的“优化后规则”工作表为准。需求文档不得改变编码规则正文或降低规则级别。

本文件中的“必须”是产品验收要求。“后续增强”不属于第一版必交付功能。“待确认”项目不允许实施模型自行补值并冒充已确定要求。

## 2 产品目标与第一版边界

### 2.1 第一版必须具备

- 项目选择、版本识别、工作区状态展示、用户确认和输入快照。
- 规则导入、完整浏览、来源追溯、搜索、分组及单条选择。
- 检查方案保存、环境检测、进度、停止、已完成结果保存。
- 问题列表、代码定位、规则详情、判断依据和固定修改建议。
- 人工复核、误报处理、偏离记录、修改后复查。
- 历史记录、结果对比、分批检查进度与结果有效性管理。
- HTML和Excel报告导出；报告重新打开后仍可查看当次规则和证据。
- 清晰标识未实现、部分支持、需人工判断和运行受阻的规则。
- EXE打包、依赖检测、部署说明和目标电脑运行验证。

第一版的界面功能按本文件完整交付，规则检查器可以分批实现。实际已实现规则必须以“能力清单+样例验证+真实运行记录”验收。导入323条规则，不代表已实现323条检查器。

### 2.2 后续增强

- 可选模型辅助解释及业务相关修改建议。
- 经单独设计的补丁生成、修改预览和人工确认后应用。
- PDF正式归档报告，以及需要特定模板时的Word报告。
- 多人协作、服务端账号、远程检查、在线平台。
- 额外版本管理系统和更多硬件平台的深度适配。

第一版不提供自动批量修复、自动提交代码或自动更新工作副本。检查功能以只读分析为主。后续若加入修改能力，必须遵守先创建副本、确认方案后执行的约束。

## 3 已核查输入与已知限制

以下信息是2026-09-22的核查结果，用于设计和测试示例，不得硬编码为产品只能接受这些文件或数量。

### 3.1 标准输入

路径：`E:\02_ECB\04_编码标准\01_编码标准\规则总表C99_9.15.xlsx`。

| 项目 | 当前值 |
|---|---|
| 工作表 | 优化后规则，当前位于第三张 |
| 使用区域 | A1:AC324 |
| 规则数 | 323 |
| 规范级别 | 必须277条，建议46条 |
| 分类 | 17个章节，71个“章节+小标题”分组 |
| 当前工作簿SHA-256 | 44ff4aff551bb407b9387fd77e1910aa1f0b34371a6c995ff40ee4e0192bea74 |
| 现行执行字段 | 规则标题、规则说明、规范级别 |
| 示例字段 | 正例、反例 |
| 追溯字段 | 原编号、来源、来源文件、原总表行号等 |

原始方案所附快照对应较早的同日工作簿哈希。与该快照比较，当前优化页编号11、29的“待讨论”备注变化，执行正文未变。因此旧快照保留为历史输入，不当作当前标准版本。

示例：
- 文件命名分组包含编号33～38，共6条。
- 编号79是“分号前不得留空格，非行末分号后必须留一个空格”，来源FADEC，原编号SCS_01_026；其Excel物理行号为80。
- 编号312、SCS_01_122缺少模块函数数量上限。阈值确认前只能统计数量，不能给出阈值符合性结论。

### 3.2 代码输入

路径：`E:\02_ECB\00-ECB\01-软件代码\ECB_MIRROR`。

- 排除SRC/KCG_Code后，有42个C文件、61个头文件。
- 另有5个汇编文件、3个链接脚本、3个二进制库，按适用规则分别处理。
- 工程元数据指向TI TMS320F28335/C28x、编译工具18.1.4.LTS，含Debug和Release配置。
- 未通过真实构建命令核实当前C99模式及全部有效参数。
- KCG代码不纳入规范违规输出，但其真实头文件、类型和必要接口行为仍是手写代码分析依赖。

### 3.3 版本管理现状

SVN工作副本根目录为`E:\02_ECB\00-ECB\01-软件代码`；版本元数据位于该目录的.svn中，不在ECB_MIRROR根目录内。

本地元数据记录ECB_MIRROR工作副本基线为r336，其目录最后变更修订为r309。103个非KCG C/H文件均有受控记录。此结果来自只读元数据核查，未使用SVN客户端完整验证未提交状态，未查询服务器最新版本，也未确认对应的产品发布版本名称。

实现时优先通过受支持的SVN客户端接口取得信息。直接解析wc.db仅可用于受控诊断回退，不能将其内部结构当成长期稳定的产品接口。

## 4 用户角色与主要使用流程

用户角色是职责划分，第一版不要求建设账号和权限服务器：
- 检查使用者：选择输入、浏览规则、执行检查和导出报告。
- 复核人员：判断疑似问题、记录误报理由、核对整改结果。
- 规则或项目负责人：确认规则解释、阈值、适用范围及偏离。
- 开发维护人员：实现检查器、维护规则映射、验证目标平台和工具版本。

主流程：
```text
选择项目
  → 识别代码版本与工作区状态
  → 选择并确认规则版本
  → 浏览规则并选择检查范围
  → 环境与能力预检
  → 确认本次检查任务
  → 执行与查看进度
  → 查看问题、依据与建议
  → 复核或整改后重新检查
  → 对比历史结果并导出报告
```

规则浏览、历史记录和既有报告应可以独立进入，不强制用户先启动新的检查任务。

## 5 项目选择与代码版本需求

**FR-PRJ-01 项目选择**  
必须支持选择本地代码目录、记录项目名称和最近使用项目。默认可填入本项目路径，用户可以改选。读取失败或路径不存在时显示具体原因，不跳转为“零问题”。

**FR-PRJ-02 版本识别**  
必须支持SVN、Git和无版本控制的普通目录。识别时向上寻找工作副本根目录，不能因ECB_MIRROR自身没有.svn而认定没有版本控制。显示“选择的检查目录”和“版本管理根目录”，不得因此扩大检查到上级其他项目。

**FR-PRJ-03 版本信息展示**  
SVN展示工作副本基线或混合修订范围、仓库身份/相对路径和最后变更信息；Git展示提交标识、可用的分支/标签和工作区状态。普通目录显示“无版本控制”。产品版本名称、用户备注与工具识别字段分别保存，手填名称不能覆盖自动识别信息。

**FR-PRJ-04 本地变更识别**  
必须展示修改、新增、未受控、删除和冲突等状态。范围内尚未受控的C/H文件默认仍进入清单，不因未提交而漏检。检测失败时显示“工作区状态未确认”，不能默认写“干净”。

**FR-PRJ-05 版本确认**  
开始检查前必须展示项目、目录、版本、本地变化摘要、输入快照标识、规则版本和构建配置，由用户确认。存在本地修改时允许检查当前工作区，但需明确确认该状态；不能标注成纯提交版本。相同已确认快照下切换规则组可以复用确认结果，输入变化后必须更新提示。

**FR-PRJ-06 固定输入快照**  
检查必须绑定固定输入内容。可使用隔离副本等实现，但必须检测快照采集期间的变化，不能混合变化前后的文件。记录全部直接输入及相关头文件、库、配置等依赖的内容指纹。用户在检查期间修改原工程，不得改变运行中的快照。

**FR-PRJ-07 保持源工程完整**  
不得自动执行SVN更新、回退、提交、Git切换/提交、格式化、编码转换或文件重命名。临时文件、构建输出和缓存写入受控工作目录，不写入待检查源目录或原Excel。

## 6 规则库导入与版本需求

**FR-RUL-01 工作簿导入**  
默认按“优化后规则”工作表名称和表头读取。工作表不存在、必需字段缺失或编号重复时给出可定位错误，保留未成功导入状态。不能只按“第三张工作表”读取，也不能硬编码规则总数323。

**FR-RUL-02 原文与执行依据**  
规则标题、规则说明、规范级别作为现行依据；正反例作为解释材料。原文、问题、待讨论、处理建议和建议字段保留追溯作用，不自动替换现行规则。表内冲突或无法解释的内容登记待决策。

**FR-RUL-03 分类与顺序**  
必须按工作簿现有“分配章节→小标题→规则”组织，并保持原顺序。同一章在表中后续出现的补充小标题应正确归入，不因位置不连续而遗漏。隐藏、筛选和空白格式行不得导致静默漏导。

**FR-RUL-04 稳定标识**  
对每条规则维护稳定内部身份及其版本，界面主要显示项目规则编号。插行或重新排序后不能仅按Excel行号认定规则身份。编号、来源原编号和物理行号分别保存。映射不明确时要求核对，不自动错配旧结果。

**FR-RUL-05 规则版本与差异**  
导入后保存原始文件指纹及规则内容快照。支持比较新增、删除、执行内容变化和备注变化。文件版本变化与执行语义变化分开标识；未知变化按需要复核处理，不直接复用旧结论。

**FR-RUL-06 检查能力登记**  
每条规则展示“可自动判定、部分自动、人工为主、暂不支持、定义待补充”等能力。显示关键前提和限制。导入成功不代表检查实现成功；缺少检查器的规则也必须在界面和报告中可见。

## 7 规则浏览与来源追溯需求

**FR-VIEW-01 三栏浏览**  
左侧为章节/小标题树，中间为规则列表，右侧为详情。窗口较窄时允许切换为分栏或详情页，但不能丢失正文、来源或选择状态。浏览规则不自动改变勾选状态，勾选规则不自动执行检查。

**FR-VIEW-02 搜索与筛选**  
支持按项目编号、标题/正文关键词、来源原编号和来源名称搜索，并按章节、级别、检查能力筛选。输入“79”可以定位项目编号79，来源检索“R17”必须结合来源展示，不能错误合并同号规则。

**FR-VIEW-03 规则详情**  
必须展示编号、章节、小标题、标题、正文、必须/建议、正例、反例、来源名称、来源文件及原编号。代码示例保持换行和缩进。可折叠展示原文、优化说明、合并关系和原总表行号，避免一次铺开全部29列。

**FR-VIEW-04 追溯完整性**  
合并或改写规则须区分当前项目要求、主来源及其他关联来源。提供打开已关联参考工作簿/PDF的入口；只有定位信息已核实才承诺跳转具体行或页。来源文件不可用或定位未完成时明确提示，不能伪造路径、页码或原文。

**FR-VIEW-05 示例与依据质量**  
原表无示例时显示“原表未提供”，不得显示为空白通过项。后来生成的示例和解释须标明补充性质及版本。具有出处不等于适用于当前项目；存在适用性或阈值问题时保留待确认状态。

**FR-VIEW-06 结果联动**  
从任一问题可直接查看该次检查使用的规则全文和来源；返回问题时保留筛选与选中状态。历史问题默认显示历史规则版本，查看当前版差异为单独操作。

## 8 规则与代码选择需求

**FR-SEL-01 选择粒度**  
必须支持章节全选、小标题全选、多小标题组合和单条规则勾选；父节点显示全选/部分选择/未选。选择范围可随时查看和清空。小标题是默认推荐操作粒度，不限制单条检查。

**FR-SEL-02 范围预览**  
启动前展示已选章节/小标题、规则数、自动/部分自动/人工/不支持项及所需前提。不可运行项不得偷偷去掉；用户可以运行其中可执行部分，其余保留为未完成。

**FR-SEL-03 代码范围独立选择**  
代码范围与规则范围分开设置，支持全工程、模块/目录或具体文件。默认排除SRC/KCG_Code的规范诊断。显示最终文件清单和排除理由，不因文件来自TI或第三方而额外静默排除。

**FR-SEL-04 分析上下文**  
文件名唯一性、外部声明、调用关系等检查可能读取选择范围外的依赖和索引。界面区分“输出问题的范围”和“分析需要读取的上下文”。输出范围内问题涉及范围外实体时，可显示关联位置；上下文不足时结论不完整。

**FR-SEL-05 KCG边界**  
KCG原始头文件、类型及必要行为摘要可参与分析，但KCG文件自身不产生本项目范围内的规范违规单。手写调用点的接口问题仍需报告。宏定义位置和展开位置应区分，不能因包含了KCG头文件而忽略手写调用问题。

**FR-SEL-06 检查方案保存**  
支持保存命名的检查组合，包括项目、代码范围、规则选择、构建配置和输出偏好。再次打开时重新核对当前输入和规则身份，不盲目复用旧版本。方案名称可由用户填写，例如“文件命名检查”。

**FR-SEL-07 结论范围**  
仅执行文件命名6条规则时，结论必须明确限定于这6条及所选代码、配置，其他规则显示未检查。禁止以局部无报警生成“代码符合全部规范”。

## 9 检查环境与执行需求

**FR-RUN-01 环境预检**  
必须检测必要引擎、工具版本、头文件路径、构建参数、规则映射和目标平台支持情况。环境错误与代码违规分别呈现，给出下一步处理方法。局部依赖缺失只阻塞依赖它的检查，不妨碍独立文本检查。

**FR-RUN-02 目标与语言配置**  
必须核对TI C28x目标的数据模型、语言模式和工程实际构建。不得以主机默认类型模型替代目标模型；未通过校准的类型、范围和布局结论标为未完成。现行构建与分析用C99配置存在差异时必须显示，不能静默掩盖。

**FR-RUN-03 配置管理**  
登记Debug、Release及项目批准的其他有效配置，用户可选本次配置。每个文件在各配置中的参与情况单独记录；未激活分支、缺上下文头文件和未纳入构建源码的检查情况可见。禁止通过“所有宏都设为1”假造完整分析。

**FR-RUN-04 执行进度**  
展示当前阶段、已完成/待处理文件、规则或检查批次、发现问题数量及异常。耗时估计没有可靠历史数据时显示待估算，不显示虚假精确倒计时。运行期间仍可浏览规则和已产生结果。

**FR-RUN-05 停止与继续**  
必须支持用户停止任务、保留已经完成且有效的结果，并将任务标记为部分完成或已停止。保存检查批次完成点，支持在输入和配置未变化时继续未完成批次；不要求任意时刻冻结并恢复第三方分析器内部状态。中止中的未完成批次应重跑。

**FR-RUN-06 异常处理**  
缺文件、解析失败、引擎崩溃、超时、权限问题等必须分别记录。失败批次不得算为成功，也不得把空结果解释为没有违规。任务取消或异常结束后仍可保存部分报告，并醒目标记不完整。

**FR-RUN-07 缓存有效性**  
缓存必须依赖规则语义、检查器版本、代码及依赖、目标参数和接口契约等有效输入。修改头文件、宏、规则正文或分析配置后，相关结论失效。不能只依据文件时间或SVN修订号复用。

**FR-RUN-08 能力边界**  
对只能发现部分问题的数据流或语义检查，无报警不等于完全满足规则。没有适用实例、未执行、暂不支持和分析失败必须区分。缺阈值的312号规则保持定义待补充，只提供数量事实。

## 10 问题显示与修改建议需求

**FR-ISS-01 问题列表**  
列表至少包含问题标识、文件、行号或位置、函数/符号、规则编号、标题、规范级别、问题摘要、确定性类别及复核状态。文件命名问题允许文件级位置，不虚构行号。

**FR-ISS-02 三方证据联动**  
选择问题时联动显示问题详情、检查时代码片段和规则详情。代码片段支持语法区分、行号和问题范围高亮；提供前后文、宏展开/定义位置及其他关联位置，确保用户能理解为什么报错。

**FR-ISS-03 判定解释**  
对确定性问题明确说明实际内容、规则要求和不满足之处。对于推测性问题标为“疑似，待复核”并列出缺失条件。不得以模糊“可能有问题”替代已可确定的判断，也不得将推测包装成事实。

**FR-ISS-04 查找与汇总**  
支持按文件/模块、规则/小标题、规范级别、问题类型、配置和处理状态筛选排序。列表可大规模分页或虚拟化。汇总数量必须与当前筛选及去重口径一致。

**FR-ISS-05 定位和历史片段**  
支持打开源文件所在目录及跳转已配置编辑器。历史结果保存检查时的片段和文件指纹；当前文件变化时提示位置可能过期，不能默认旧行号仍准确。列号计数方式在实现中保持一致，处理中文、Tab和不同编码。

**FR-ISS-06 去重与追溯**  
同一头文件被多个翻译单元包含时合理合并重复诊断，并保留涉及配置和原始证据。一个代码问题对应多条规则时不得丢失规则关联，统计区分问题位置数与规则命中数。

**FR-ADV-01 固定修改建议**  
必须为首批已实现、具有确定修改方向的规则提供中文说明及必要示例。空格、Tab等可直接生成固定建议；涉及接口或作用域时说明需要同步检查的声明、调用或依赖。

**FR-ADV-02 建议预览**  
能够安全生成具体文本建议时，显示检查时片段与建议片段；不能安全确定时仅给修改方向、条件和人工注意点。建议与诊断分别记录，生成建议不改变问题状态，也不等于已经修复。

**FR-ADV-03 不确定修改约束**  
不得自行选择浮点容差、协议字段含义、错误处理策略或硬件初始化值。文件重命名建议必须提醒相关include/构建引用可能受影响。复杂建议可写“需要工程判断”，不编造业务结论。

**FR-ADV-04 模型辅助扩展**  
第一版预留扩展能力即可，不依赖外部模型才能完成检查、浏览、固定建议和报告。以后启用模型时，用户主动触发，明确使用的数据范围，标识模型建议；模型不能自行批准偏离或改变正式结论。

## 11 人工复核与偏离需求

**FR-REV-01 状态分离**  
机器诊断、人工复核、整改进度与偏离状态分开记录。支持未复核、确认违规、误报、待判断、已修改待复查及申请偏离等状态，不能用一个“已处理”掩盖具体结果。

**FR-REV-02 复核记录**  
记录人员标识、时间、理由、关联证据及版本。第一版人员标识可以本地填写，不声称已完成身份认证。误报需要理由；不能直接删除原始诊断。支持批量处理，但需保留每条受影响问题和操作记录。

**FR-REV-03 整改复查**  
人工可标记“已修改待复查”；只有相关规则实际重新执行且输入有效，才能记录“本次未再发现”。规则被取消选择、工具失败或代码退出检查范围，不能自动算作已修复。

**FR-REV-04 偏离管理**  
偏离须绑定规则、文件/符号、原因、影响、补偿措施、审批证据和有效范围。系统记录外部批准结果，不由模型自行批准；第一版无账号系统时不以填写姓名代替真实审批证据。已批准偏离仍保留原问题，显示“含批准偏离”，不改为普通符合。

**FR-REV-05 人工检查任务**  
为无法全自动完成的规则生成具体审核项，列出候选位置、缺失需求/接口/测试资料和完成条件。仅有TRACE字段不证明需求实现正确；仅有volatile也不证明并发安全。相关输入变化后重新打开受影响任务。

## 12 历史结果与分批检查需求

**FR-HIS-01 历史记录**  
每次任务自动保存任务身份、输入版本、规则选择、执行配置、状态和结果。程序重启后可重新打开，不依赖原工具进程仍在运行。

**FR-HIS-02 历史对比**  
支持选择两次检查，显示新增、仍存在、本次未再发现和无法比较的问题。先比较代码、规则、范围、配置和引擎差异；只有满足比较条件的记录才能判断变化。某条规则没运行不能导致其旧问题被列为已消失。

**FR-HIS-03 分批进度**  
按章节和小标题展示当前基线下未检查、部分完成、发现问题、待人工复核、完成等状态。允许累积不同任务检查的不同规则，但需验证代码快照、规则语义和运行配置等兼容性。

**FR-HIS-04 失效管理**  
代码、依赖、规则或工具变化后，相关历史结论标为需要重新检查。允许复用经依赖验证未受影响的计算结果，但必须保留来源和验证过程，不能简单拼接不同版本结果生成整体合规结论。

**FR-HIS-05 稳定定位**  
问题身份不能仅由行号组成；插入注释或调整无关位置后，应尽可能识别同一问题。若无法可靠匹配，显示待关联，不能强行归为新增或修复。

## 13 报告导出需求

**FR-REP-01 导出入口**  
任务完成、部分完成或异常终止后均可导出。用户选择保存目录和格式，失败时显示原因；导出操作不覆盖旧报告，除非明确选择覆盖。报告文件名包含项目、任务标识和日期时间。

**FR-REP-02 HTML阅读报告**  
必须生成可离线打开的HTML报告，包含概览、问题列表、代码片段、规则依据、筛选或目录导航和未完成原因。默认自包含，避免报告脱离原工程后打不开必要内容。

**FR-REP-03 Excel问题台账**  
必须导出便于筛选复核的Excel，至少包含检查概览、问题明细、规则覆盖、人工复核与偏离。问题表包含代码位置、规则编号、标题、判断依据、建议和处理状态。规则排序保持标准章节顺序；单元格不能截断或丢掉关键证据。源代码文本须按文本写入，避免被当作公式执行。

**FR-REP-04 报告身份与证据**  
必须包含代码版本与快照、工作区状态、标准版本、选择范围、构建配置、工具/检查器版本、开始结束时间、执行状态和复核信息。报告保存当次规则及必要代码片段，不随当前Excel或源码修改而变化。

**FR-REP-05 结论表达**  
区分“所选范围检查完成”“未发现确定性违规”“发现违规”“存在未完成检查”“含批准偏离”等结论。必须规则仍有未知、受阻或待审核时，不生成整体符合结论。建议项与必须项分别统计。

**FR-REP-06 完整性与统计**  
报告分别展示选中规则数、已执行、部分完成、未执行、不支持、需复核、受阻及不适用情况。不得使用没有可靠分母的“总体合规率”；规则登记率、执行完成情况和违规数量不能互相替代。

**FR-REP-07 保存与再次查看**  
历史报告应能再次打开或基于原始结果重新导出，不重新扫描当前代码。重新导出保留原检查时间，另记导出时间。外部引用不可用时仍保留已保存的核心依据。

**FR-REP-08 后续格式**  
PDF和Word列为增强功能。PDF优先用于概览、重点问题和归档；大量问题以HTML/Excel明细为主。未实现格式不得显示为可用成功导出功能。

## 14 界面与非功能要求

**NFR-01 中文桌面操作**  
正常操作通过中文GUI完成。界面中的规范级别、状态和错误说明使用一致术语；技术日志放在可展开详情，不要求用户理解命令行参数才能操作。

**NFR-02 界面结构**  
至少提供项目与版本、规则库、检查任务、问题复核、历史与报告、设置等入口。规则浏览和问题详情可复用同一规则组件。代码默认只读。图标和颜色须配合文字，不能仅靠颜色表达结果。

**NFR-03 响应与大结果集**  
分析在后台运行，界面保持可操作。采用足够的数据分页/虚拟化支持万条量级测试问题列表的筛选和详情查看。此数量是界面测试数据规模，不代表当前工程已有该数量违规。冷启动、全量与增量耗时应实测并记录，性能上限在试点后确定。

**NFR-04 可复现与可审计**  
同一输入、规则及工具配置应得到一致的实质结果，时间戳等易变字段除外。记录解释映射、缓存来源、异常和人工操作。日志不得覆盖原始运行证据。

**NFR-05 本地运行与数据处理**  
基本功能离线可用；已有本地版本元数据不足时显示限制，不强制联网更新。源码、规则和报告默认不上传外部服务。模型功能以后单独启用，不能静默传输代码。

**NFR-06 数据安全与完整性**  
Excel、源码、日志和规则说明均按数据处理，不执行其中宏、命令或HTML脚本。HTML报告转义代码与规则文本；外部文件打开操作只打开已核对路径。异常退出后不得把半写入结果冒充完整报告。

**NFR-07 EXE交付**  
交付Windows桌面EXE安装包或便携包，用户不需要安装Python或开发环境。外部编译器/分析器依赖明确列出，按允许的分发方式处理，并提供发现/配置向导。检查器EXE启动成功不等于所有检查能力可用。

**NFR-08 部署验证**  
在未安装本产品开发环境的目标测试电脑或干净测试环境中验证启动、导入、浏览、运行可用规则、停止、历史恢复和导出。记录系统版本、架构、工具依赖及测试结果。最低Windows版本和兼容矩阵在技术设计阶段确认。

**NFR-09 目录与版本管理**  
遵守00_项目管理中的目录约定。开发源码、测试数据、构建产物、发布包、运行结果分别管理，禁止散落在根目录。文档按版本号和日期另存，不覆盖历史文档。

**NFR-10 清理与保留**  
只清理本次产生且确认不再需要的空目录和临时垃圾。已导出的报告、运行证据、源快照和复核记录按保留策略管理，不能被“清缓存”误删。清理范围不得越出本工具负责的目录。

**NFR-11 检查器可扩展**  
新规则、新引擎和目标配置可以扩展，但必须维护能力登记、版本和回归样例。升级后评估旧缓存及历史证据的适用性，不能无提示改变旧报告内容。

## 15 最小数据与状态约定

这些是逻辑对象要求，不预先指定数据库或开发框架。

| 对象 | 必需内容 |
|---|---|
| 项目 | 名称、检查目录、版本管理根目录、用户产品版本、目标配置 |
| 代码快照 | 文件清单、内容指纹、受控/未受控状态、依赖及采集完整性 |
| 规则版本 | 来源文件指纹、规则原文、分类、级别、稳定身份、执行语义版本 |
| 检查方案 | 规则选择、代码范围、配置和输出偏好 |
| 运行任务 | 输入身份、工具版本、开始结束时间、进度、状态、异常 |
| 规则执行记录 | 子检查项、所需前提、适用范围、能力和完成情况 |
| 问题 | 代码位置、规则关联、实际证据、诊断类型、配置及稳定指纹 |
| 修改建议 | 固定/结构/模型来源、适用条件、片段、版本、未确定因素 |
| 复核与偏离 | 人员、时间、理由、证据、输入绑定、有效范围和变化历史 |
| 报告 | 原始任务身份、导出格式、范围、结论及导出时间 |

状态至少分三层：
1. 任务执行：待运行、运行中、停止中、完成、部分完成、失败。
2. 规则结论：未检查、已满足限定条件、发现违规、待复核、受阻、暂不支持、不适用。部分完成可作为执行状态，不自动映射为满足。
3. 问题处理：未复核、确认违规、误报、待判断、已修改待复查、复查未再发现、偏离处理中、已有有效偏离。

父规则包含多个子要求时，必须汇总所有必需子项。“工具成功退出”“检查某个子项成功”“整个规则满足”是不同事件。

## 16 验收场景与追踪

以下均为待实施验收场景，不表示本次已经运行这些测试。正式测试文档补充测试数据、步骤、预期与执行记录。

| 场景 | 验收要求 | 关联需求 |
|---|---|---|
| AT-01 上级SVN识别 | 选择ECB_MIRROR，识别上级工作副本；不把检查范围扩大到其他项目 | FR-PRJ-01～03 |
| AT-02 本地变化确认 | 在测试副本修改、新建、删除文件；正确显示状态及确认对象；无法检测时不显示干净 | FR-PRJ-04～05 |
| AT-03 普通目录和Git | 无VCS目录可建立快照；Git目录能区分提交与工作区内容 | FR-PRJ-02～06 |
| AT-04 采集中修改文件 | 发现采集变化并处理，运行结果不混用两个输入版本 | FR-PRJ-06 |
| AT-05 输入保护 | 运行前后原工程和原Excel内容指纹不变；构建/缓存不写入源目录 | FR-PRJ-07 |
| AT-06 规则导入 | 当前表完整导入323条；错误表头、缺工作表、重复编号有明确错误 | FR-RUL-01～04 |
| AT-07 编号79浏览 | 搜索79显示分号空格规则、FADEC/SCS_01_026、正反例；不误取Excel第79行 | FR-VIEW-01～03 |
| AT-08 来源和无示例 | 可定位来源则打开；缺来源或缺示例明确显示；不虚构内容 | FR-VIEW-04～06 |
| AT-09 文件命名选择 | 选择该小标题仅选中33～38；支持改单条；报告范围限定6条 | FR-SEL-01～02、07 |
| AT-10 上下文与KCG | 范围内文件重名检查能读取其他必要文件；KCG依赖可用但不混入违规统计 | FR-SEL-03～05 |
| AT-11 检查方案重用 | 保存组合后重启恢复；规则版本改变时正确提示并核对 | FR-SEL-06 |
| AT-12 工具或依赖缺失 | 环境失败与违规分开；独立检查可运行；失败项不产生PASS | FR-RUN-01～03、06 |
| AT-13 目标校准 | C28x与主机模型边界用例有正确能力结论，失败时阻止相应语义通过 | FR-RUN-02、08 |
| AT-14 停止和继续 | 停止保留完成批次；相同输入可继续；变更输入后不误恢复旧任务 | FR-RUN-04～06 |
| AT-15 缓存失效 | 修改头文件、规则正文或工具配置后相关检查重跑；备注变化可区别处理 | FR-RUL-05、FR-RUN-07 |
| AT-16 问题联动 | 文件、行列、片段、规则、原因可联动；重复头文件诊断有清晰去重依据 | FR-ISS-01～06 |
| AT-17 固定建议 | 对编号79显示合理空格建议；不修改源码，不把生成建议标成修复 | FR-ADV-01～03 |
| AT-18 复核和整改 | 误报保留理由；已修改待复查不等于修复；规则未执行不能关闭旧问题 | FR-REV-01～03 |
| AT-19 偏离和人工任务 | 偏离有证据和版本绑定；内容变化使相关记录需复核；不改成普通符合 | FR-REV-04～05 |
| AT-20 分批汇总 | 同一基线多个分组可累计；不同基线或不兼容配置不能无条件合并 | FR-HIS-01～05 |
| AT-21 阈值缺失 | 编号312显示定义待补充，可统计函数数，不自行设置上限 | FR-RUN-08 |
| AT-22 双格式报告 | HTML离线阅读；Excel可筛选；内容与原始结果一致；失败任务报告标记不完整 | FR-REP-01～07 |
| AT-23 历史报告 | 修改现行规则/代码后，旧报告仍显示当次内容和时间 | FR-VIEW-06、FR-HIS-01、FR-REP-04、07 |
| AT-24 部署与大列表 | 干净目标环境运行完整主流程；万条模拟问题列表仍可浏览筛选 | NFR-01～03、07～08 |
| AT-25 目录与清理 | 产物位于编号目录；不覆盖历史版本；只清理确认无用的任务临时内容 | NFR-09～10 |
| AT-26 异常与内容处理 | 引擎崩溃、导出失败、特殊代码文本不导致假通过或公式/脚本执行 | FR-RUN-06、NFR-05～06 |

五项原始需求追踪：
- U-01 选择代码库时确认版本：第5章，AT-01～05。
- U-02 以小标题为主要检查粒度：第8章，AT-09～11、20。
- U-03 查看规则及其出处：第6～7章，AT-06～08、23。
- U-04 显示不符合项并判断建议能力：第10～11章，AT-16～19。
- U-05 保存易读报告：第13章，AT-22～23。
- U-06 后续确认的补充功能：第9、11、12、14章，相关验收场景。
- U-07 编号目录和日期版本管理：NFR-09～10及目录管理说明，AT-25。

## 17 分阶段交付和完成条件

### 17.1 需求与设计阶段

交付本需求文档、目录管理说明；随后创建界面设计、数据模型、工具适配和检查器能力规划。需求未决项明确列出，不以默认值掩盖。当前阶段不等于已经完成软件设计和开发。

### 17.2 可用版本阶段

交付完整主界面流程、版本与规则快照、规则浏览/选择、运行管理、问题/复核、历史、HTML/Excel报告以及EXE包。首批检查器由能力规划明确，原方案提出约25～35条仅作规划参考，最终名单在实现前登记，不能只凑数量。

用户可以查看全部规则；对首批以外规则显示真实能力状态，并生成适当的人工或待开发项。界面功能验收与检查器覆盖验收分别进行。

### 17.3 扩展与稳定阶段

逐步增加跨文件、类型和数据流检查，完善目标校准、人工证据和配置覆盖。每批新增检查器均提供合法例、违规例、边界例、应忽略例和实际工程抽样复核。

### 17.4 软件交付完成条件

- 本版必需功能按AT场景验证，失败项与限制有明确记录。
- 发布包可在约定目标环境运行，依赖、安装/便携使用方式清晰。
- 源码、测试、版本说明、使用说明和检查器能力清单齐全。
- 所有范围内文件/规则有处理去向，未支持项可见。
- 未把软件交付完成解释为被检工程已经完全合规。
- 目录清楚，历史版本可追溯，源文件不受检查过程修改。

## 18 待确认事项和决策边界

| 编号 | 待确认事项 | 未确认时的处理 |
|---|---|---|
| D-01 | SCS_01_122的函数数量上限 | 仅统计，保持规则定义待补充 |
| D-02 | 最低Windows版本、架构与目标部署机器 | 设计阶段形成兼容矩阵，再做部署验收 |
| D-03 | 产品发布版本命名、哪些构建配置属于正式交付 | 用户可填写；不从压缩包名或Debug/Release名称自行推定 |
| D-04 | 冷启动/全量/增量耗时及资源指标 | 试点实测后确定，不承诺未经测量的秒数 |
| D-05 | 模块映射、词汇表、有效布尔类型、错误返回及硬件接口契约 | 独立配置和核对；相关语义结论保持待复核 |
| D-06 | LLR/SDD、复核人员、偏离审批依据与证据保留期限 | 支持记录和导入；资料不足不伪造完成 |
| D-07 | 分析器、编译器获取方式及可分发依赖 | 明确依赖后确定打包形式；不默认把全部工具塞入单一EXE |
| D-08 | 首批实际检查器名单及每条适用边界 | 在开发能力清单中冻结后逐条验收 |

上述事项不阻塞规则浏览、分组选择、版本确认、报告框架等独立能力的开发。实施模型不得擅自批准规则阈值、业务判断或偏离。

## 19 引用和版本记录

内部输入：
- 当前规则工作簿“优化后规则”工作表，以及第3章记录的当前指纹。
- ECB_MIRROR工程配置、源码清单和上级SVN本地元数据。
- 已归档的自动化实施方案与历史规则/代码快照。
- 用户在本任务中确认的桌面工具功能和目录管理要求。

工具语义参考：
- SVN本地信息：https://svnbook.red-bean.com/en/1.8/svn.ref.svn.c.info.html
- SVN工作副本状态：https://svnbook.red-bean.com/en/1.8/svn.ref.svn.c.status.html
- TI 18.1系列C28x编译器手册：https://www.ti.com/lit/ug/spru514p/spru514p.pdf

| 版本 | 日期 | 变更内容 |
|---|---|---|
| V1.0 | 2026-09-22 | 建立桌面EXE检查器需求，纳入五项核心功能、补充能力、状态模型、26项验收场景及目录管理约束 |

后续变更在副本上另存新版本，说明新增、修改和删除的需求ID以及对实现、测试、缓存和历史报告的影响。已发布文档保留原内容，不在原文件上无记录覆盖。



========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\03_设计\V1.5修改建议_20261105\NormCheck_V1.5修改建议_V1.0_20261105.md ==========
mtime=2026-11-05 16:47 size=33.5KB
# NormCheck V1.5.0 修改建议(供执行模型使用)

| 属性 | 内容 |
|---|---|
| 文档版本 | V1.0 |
| 日期 | 2026-11-05 |
| 基线程序 | NormCheck V1.4.0:`04_源码/NormCheck_V1.4.0_20261026`、`07_发布/V1.4.0_20261026` |
| 目标版本 | NormCheck V1.5.0 |
| 状态 | 建议稿,已由 tony老师 同意交由执行模型实施;执行中遇到本文未覆盖的取舍须停下来询问 |
| 编写依据 | 对 V1.4 源码、本机 V1.4 真实运行记录、ECB_MIRROR 工程的只读核对(见第 1 节,均可复核) |

文中路径如无特别说明,均相对于检查器项目根目录 `E:/02_ECB/04_编码标准/03_编码标准检查器`。

---

## 0. 执行者必读:硬性约束

以下约束优先于本文其他内容。任何一条与实施便利冲突时,以约束为准,并在回报中说明。

### 0.1 文件与数据保护

1. **不修改 V1.4 任何文件**:包括源码、发布包、测试记录和构建目录。V1.5 在完整副本上实施:
   - 复制 `04_源码/NormCheck_V1.4.0_20261026` → `04_源码/NormCheck_V1.5.0_<实施日期YYYYMMDD>`
   - 复制前后逐文件计算 SHA-256,对照结果写入 `05_测试/V1.5.0_<日期>/01_基线与复制核对.json`
2. **V1.5 副本内的修改也须留痕**,沿用 V1.4 的做法(参见 `05_测试/V1.4.0_20261026/source_edit_backups/` 与 `source_edit_journal.jsonl`):
   - 修改已有文件前,把旧内容备份到 `05_测试/V1.5.0_<日期>/source_edit_backups/<阶段>/`
   - 在 `source_edit_journal.jsonl` 中追加记录:文件、修改前后 SHA-256、目的、对应本文编号
3. **待检工程只读**:`E:/02_ECB/00-ECB/01-软件代码/ECB_MIRROR` 下任何文件都不得写入、格式化或"顺手修复"。
4. **冻结规则库不改**:不修改 `app/data/` 下的 `rules.json`、`standard.json`、`execution_contracts.json`、`provenance.json`、`excel-baseline.json`;不改 388 条规则的编号、正文、能力等级(A/B/M),也不改 rule_hash。`engine.py` 中 `_catalog()` 的 388 条校验保持不变。
5. **用户数据目录不动**:`%LOCALAPPDATA%/NormCheck/` 下已有的 `v1.2`、`v1.3`、`v1.4` 目录不得写入。V1.5 使用新目录 `v1.5`。测试与基线运行一律使用临时数据目录(放在 `05_测试/V1.5.0_<日期>/runtime/` 下),不使用用户默认目录。

### 0.2 结论与报告的真实性

6. 检查器的核心原则保持不变:**证据不足时输出受阻(BLOCKED)或待审(NEEDS_REVIEW),不得为了提高"通过率"而输出通过(PASS_IN_SCOPE)**。本文的引擎修改只缩小误伤范围,不降低判定标准。拿不准的情形一律保留原保守行为,并记入"待确认"。
7. 回报时分开写"已执行并通过""已执行但失败""未执行"。未运行的测试不得写成通过,打包成功不能代替功能验证。失败必须附原始输出。
8. 不扩大范围:本文"不做"清单(第 2.2 节)中的事项不得实施。发现新问题只记录,不擅自修复。

### 0.3 停止点

共 3 个停止点(第 3、4、5 节末尾标有 🛑)。到达停止点时,按第 11 节格式回报,**等 tony老师 确认后再继续**。

---

## 1. 现状依据(只读核对结果)

### 1.1 宏展开使 22 条版式规则整文件受阻 ⚠️(本轮最主要的问题)

- **代码位置**:`app/engine.py:219-226`

  ```python
  if number in {53,54,55,57,58,59,60,61,62,63,64,65,66,67,68,69,71,72,73,75,95,189}:
      expanded={f.path:f.expanded_lines for f in cfiles if f.expanded_lines}
      for path in expanded:automatic.block(path+': 宏展开引入语法,原文布局判据需要核对宏调用和定义。')
      for finding in automatic.findings:
          if finding['line'] in expanded.get(finding['file'],set()):finding['certainty']='candidate'
  ```

- **机制**:`expanded_lines` 由 `app/detectors/cmodel.py:280-322` 逐行计算。对每一行,用 SequenceMatcher 比较原文记号与预处理后记号,两者不同就把该行记入 `expanded`。上面这段代码只要某文件的 `expanded` 非空,就调用 `block()` 把整条规则的 `complete` 置为 False。
- **后果**:
  - 非宏行上的确定违规仍会以 `definite` 输出,规则状态仍是 VIOLATION。这部分没有丢失。
  - 丢失的是两样东西:①无违规时只能得到 BLOCKED,永远得不到"本范围通过";②用户看不到"哪几行、因为什么宏"需要人工看,只有一句笼统的原因。
- **真实数据**(本机 `%LOCALAPPDATA%/NormCheck/v1.4/runs/run_20261027_114101_8ee3e6926b.json`,只读):
  - 检查范围是 `SRC/Timer.c`(195 行),规则 SQS_052–058
  - 结果:052 通过(词法规则,不在上述集合中),053/054/055/057/058 受阻,056 待审,问题数 0
  - 受阻原因只有一条:`SRC/Timer.c: 宏展开引入语法…`
- **触发行**:Timer.c 第 71、92、94、165、168 行的 `EALLOW; EDIS; EINT; DINT; EINT;`
  - 定义在 `ECB_MIRROR/INCLUDE/DSP2833x_Device.h:131-136`:`#define EINT asm(" clrc INTM")`、`#define DINT asm(" setc INTM")`、`#define EALLOW asm(" EALLOW")`、`#define EDIS asm(" EDIS")`
  - 这些宏都展开为单条 `asm(...)` 表达式,不引入大括号、case 或控制关键字,不影响这一行的缩进层级判断
  - TI C2000 工程普遍使用这类宏,所以这 22 条规则在真实工程上几乎都会受阻
- **集合内 22 条规则的标题**(取自 `rules.json`):
  - 053 每级缩进 4 空格|054 最外层从第 1 列|055 块内增加一级缩进|057 case 标签一致缩进|058 case 处理代码多缩进一级
  - 059 右大括号独占一行并对齐|060 函数体大括号各占一行|061 控制结构左大括号另起一行|062 else / do-while 的 while 位置
  - 063 二元/三目运算符两侧空格|064 一元运算符紧邻|065 指针 `*` 紧邻名称|066 成员访问/下标/函数名与括号间无空格|067 圆括号内侧无空格|068 逗号前后空格|069 分号前后空格
  - 071 相邻 case 之间空行|072 每行一条语句|073 控制语句与执行语句分行|075 空语句独占一行
  - 095 函数头注释用 Doxygen|189 空指针统一用 NULL

### 1.2 注释里的三字符序列使整个文件无法建立语法树

- **代码位置**:`app/detectors/cmodel.py:140-144`,`188-190`
  - 只要全文(包括注释和字符串)正则匹配到 `??=`、`??/`、`??(` 等,就写入 `phase_errors`,并合并进 `lex_errors`
  - 第 188 行:`lex_errors` 非空时直接 `return`,这个文件不建立 AST,所有依赖 AST 的规则都受阻
  - 续行(反斜杠加换行)走同一套逻辑
- **ECB 实际影响**(只读统计 `ECB_MIRROR/SRC`,共 582 个 .c/.h 文件;INCLUDE 50 个):
  - 含反斜杠续行:0 个
  - 含三字符样式:1 个,即 `SRC/driver/Driver_PTTemp.c:31` 的注释 `//通过三个GPIO信号进行调整(???)`。其中 `??)` 是三字符序列(会被转换为 `]`),但它位于 `//` 注释内,不影响代码
- **风险提示**:`??/` 会转换为 `\`。在 `//` 注释行末出现时,会把下一行拼接进注释,改变代码。这种情形必须继续阻断。
- SQS_155"代码必须避免使用三字符序列"是另一条规则,它对三字符的检出不能受本项修改影响。

### 1.3 工程路径迁移后头文件找不到

- `ECB_MIRROR/.cproject` 中有 11 处写死的原开发机路径,如 `D:\MyWork\Projects\ECB\SVN\ECB_MIRROR\INCLUDE`,而工程实际位于 `E:\02_ECB\00-ECB\01-软件代码\ECB_MIRROR`。
- `app/configuration.py:173-180` 已经能为每个不存在的目录推算迁移建议(`suggestions`),但标注为"尚未采用"。前端在完整配置中显示"可能的路径修复",需要用户逐项采用。
- 10-26 的真实运行(`run_20261026_145234_c8b13b0d90.json`)在包含目录缺失的情况下启动了:
  - 警告中出现多条 `包含目录不存在:D:\MyWork\...`
  - SQS_046、SQS_048 因 `cannot open source file "ECB_A_Integ.h"` / `"CommonTypes.h"` 受阻
  - 10-27 那次运行中这些警告消失,推测用户已手动采用了建议
- 问题在于:建议入口藏在完整配置里;开始检查前没有醒目提醒;编译器的英文错误原样展示。

### 1.4 V1.4 未做功能测试,本机当前无可用 Python

- `07_发布/V1.4.0_20261026/交付说明_V1.4.0.md` 明确写着:只做了哈希、语法解析、静态核对和打包;单元测试、GUI、真实工程检查都没有运行;A01–A35 全部为"未执行,待用户验收"。
- 本机 `python` / `python3` 只指向 Windows 商店的占位程序,`06_构建/V1.4.0_20261026/tools` 中也没有 `python.exe`。`BUILD_INFO.json` 记录的构建环境是 Python 3.12.14。
- 本机有 Node(`C:/Program Files/nodejs/node`),也有 TI 编译器 `D:/CCS/ccsv8/tools/compiler/ti-cgt-c2000_18.1.4.LTS/bin/cl2000.exe`,与 `app/configuration.py:13` 的 `DEFAULT_COMPILER` 一致。
- 测试框架:Python 用 `unittest`(`tests/test_*.py`);前端逻辑测试是 `tests/ui_*logic.test.js`,用 `node:vm` 加载 `app/web/app.js`。

### 1.5 前端主文件可维护性差

- `app/web/app.js` 有 236 KB,只有 547 行,最长一行 6891 个字符。V1.3→V1.4 的大部分改动靠脚本对这个文件做字符串替换完成。
- 后果是难以审查、难以定位,修改时容易误伤相邻逻辑。

### 1.6 已确认、待实施的首页与退出方案

`03_设计/首页简化讨论_20261029/01_首页与退出交互调整方案_已确认待实施.md`(下称"10-29 方案")已由 tony老师 确认:
- H01–H11:首页
- E01–E06:退出交互
- 第 4 节:首次导入不显示 F28335
- U01–U14:验收场景

---

## 2. 目标与范围

### 2.1 本轮做(按执行顺序)

| 阶段 | 编号 | 内容 | 优先级 |
|---|---|---|---|
| P0 | B1–B3 | 环境恢复、V1.4 测试基线、真实工程受阻原因普查 | 必做,先行 |
| P1 | E1 | 宏展开改为按规则、按行判定,替代整文件受阻 | 必做,核心 |
| P1 | E2 | 注释中的无害三字符序列不再阻断整个文件的 AST | 必做 |
| P1 | E3 | 运行摘要和报告中加入"受阻原因排行" | 建议做 |
| P2 | W1 | `app.js` 纯排版格式化(语义零变化) | 必做,P3/P4 改前端前完成 |
| P3 | C1 | 路径迁移:整体采用、首页提示、开始前确认、错误中文化 | 必做 |
| P3 | C2 | 首次导入时显示工程声明的平台(10-29 方案第 4 节) | 必做 |
| P4 | H/E | 按 10-29 方案实施首页 H01–H11 与退出 E01–E06 | 必做,可另起一轮 |
| P5 | V1 | 版本号、数据目录、构建、发布与交付文档 | 必做 |

### 2.2 本轮不做

- 不新增规则、不改规则文本和能力等级、不新增检测器
- 不拆分 `app.js` 为多个模块(W1 只做格式化)
- 不改报告版式,只在 E3 增加一个小节
- 不做 Word 标准导入或升版(V1.3 起已搁置)
- 不改续行(反斜杠加换行)的阻断逻辑。ECB 当前没有触发,本轮只在普查中统计
- 不改 SQS_095、SQS_189 的宏展开处理(理由见 E1-3)
- 不迁移 V1.4 的任务、草稿和数据

---

## 3. P0 环境与基线

### B1 恢复 Python 环境

1. 安装 Python 3.12.x x64(与 `BUILD_INFO.json` 的 3.12.14 尽量一致),安装到固定目录,不依赖 WindowsApps 占位程序。在 `06_构建/V1.5.0_<日期>/venv` 建立虚拟环境。
2. 先读 `launcher.py:30-45`,确认运行时如何把 `06_构建/V1.4.0_20261026/tools` 加入搜索路径,并核对该目录已经包含哪些包。
3. 缺少的运行依赖,按 `07_发布/V1.4.0_20261026/BUILD_INFO.json` 中 `runtime_dependencies` 的**精确版本**装入 venv(reportlab 4.4.9、openpyxl 3.1.5、pycparser、Pillow 12.3.0、charset-normalizer 3.5.2、et-xmlfile 2.0.0、bottle 0.13.4 等)。版本与记录不一致或无法获取时,如实记录,不要随手换新版本。
4. 把实际解释器路径、版本和 `pip freeze` 写入 `05_测试/V1.5.0_<日期>/00_环境记录.json`。

### B2 在 V1.4 原样副本上跑测试基线

在**未修改的** V1.5 副本上(刚复制完、尚未改动时)运行:

```powershell
cd 04_源码/NormCheck_V1.5.0_<日期>
<venv>\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
node tests/ui_logic.test.js
node tests/ui_v11_logic.test.js
node tests/ui_v12_logic.test.js
```

- 测试运行前先读 `tests/` 下的文件头,确认是否需要环境变量、TI 编译器或特定工作目录,并照做。
- 把结果(用例数、通过、失败、错误、跳过,失败用例名和原始输出)写入 `05_测试/V1.5.0_<日期>/02_V1.4测试基线.json`。
- **V1.4 基线中失败的用例不得在本步修复或删除**,只记录。之后判断是否是 V1.5 引入的回归时,以这份基线为准。
- 若 `test_versions.py` 等测试断言版本号为 1.4.0,在 P5 改版本号时同步更新,并记入修改日志。

### B3 真实工程受阻原因普查("修改前"数据)

1. 先阅读 `tests/run_real_acceptance.py` 和 `tests/run_engine_validation.py`,复用它们创建快照和运行引擎的方式。
2. 新增脚本 `tests/run_block_census.py`,做以下事情:
   - 对 ECB_MIRROR(只读)执行全部 388 条规则。范围为工程根目录下的全部 C 与汇编源文件,配置使用 `.cproject` 中的一个构建配置(先用 Debug;Release 若存在也单独跑一次)。数据目录指向临时目录。
   - 包含路径按 1.3 节的迁移建议显式传入 overrides,并在输出中注明"普查时已人工采用路径迁移"。
   - 输出 `05_测试/V1.5.0_<日期>/03_受阻普查_V1.4.json`,内容包括:
     - 规则状态分布
     - 按"去掉路径前缀后的原因文本"分组的受阻原因排行:每类原因涉及的规则数、文件数,并给 3 个示例
     - 每条规则的状态与首要受阻原因
     - 运行耗时
3. 报告中单独列出因 1.1 节宏展开原因受阻的规则数和文件数,以及因 1.2 节三字符原因无 AST 的文件。

🛑 **停止点 1**:回报环境、测试基线和普查结果。若普查显示的最大受阻来源与本文判断差异很大(例如宏展开只占很小比例),请 tony老师 决定是否调整 P1 的优先级。

---

## 4. P1 引擎修改

### E1 宏展开:按规则、按行判定

#### E1-1 目标

在不降低判定标准的前提下,把"文件里有宏展开 → 整条规则受阻"细化为:
- 只有宏展开真正影响本条判据的那些行才不确定
- 不确定的行逐行列出,交给人工核对
- 其余行正常判定

#### E1-2 cmodel 增加"展开记号"信息

- **位置**:`app/detectors/cmodel.py`,在 280-322 行计算 `expanded` 的同一循环中。
- **做法**:现有逻辑对每个原始行 `(path, line)` 已经算出 SequenceMatcher 的 opcodes。在此基础上,额外记录该行**由展开新增或替换出来的预处理记号值集合**,即 opcodes 中非 `equal` 段落里 `pp_tokens[c:d]` 的值:
  - 新增属性 `self.expansion_tokens: dict[int, frozenset[str]]`,键为行号,值为记号集合
  - 新增属性 `self.expansion_macros: dict[int, list[str]]`,即原文中被替换掉的记号(`raw_tokens[a:b]`),用于提示"宏 EALLOW"
- **要求**:
  - 与 `_semantic_cache` 保持一致。缓存元组要扩展字段,同时检查 `preprocess_cache.py` 和 `test_frozen_cache_v12.py` 对缓存结构的假设
  - 不改变现有 `expanded_lines` 的含义和取值,确保其他使用方不受影响
  - 无预处理(`SimpleNamespace` 分支,`engine.py:164`)时两个新属性取空字典

#### E1-3 规则分类表(新增模块常量,建议放在 `engine.py` 或新建 `app/detectors/layout_macro.py`)

| 类别 | 规则 | 判据依赖 | 本行"受影响"的条件(展开记号与下列集合有交集) |
|---|---|---|---|
| 缩进/对齐 | 053 054 055 057 058 059 060 061 062 071 | 原文行首空白,加上由大括号/case/控制结构决定的层级 | `{` `}` `case` `default` `:` `switch` `if` `else` `for` `while` `do` |
| 语句分行 | 072 073 075 | 一行内的语句数或声明数、控制语句与执行体的关系 | 上一行的集合,再加 `;` `,` |
| 记号间距 | 063 064 065 066 067 068 069 | 原文同一行相邻记号之间的空白 | 见 E1-4 的特殊处理 |
| 保持原行为 | 095 189 | 095 依赖函数定义识别;189 中 `NULL` 本身就是宏,每一处使用都会被记为展开 | 不改,保留整文件阻断 |

**执行者须逐条核对**:
1. 阅读 `app/detectors/checks_structure.py` 中这 22 条规则各自的谓词实现,确认上表的"判据依赖"与代码一致。
2. 实现方式与上表不符时,以代码为准修正表格,并在 `05_测试/V1.5.0_<日期>/E1_规则分类核对.md` 中逐条写明依据(谓词函数名与行号)。
3. 无法确认的规则,**移入"保持原行为"类**。

#### E1-4 记号间距类(063–069)的特殊处理

- 这类规则检查的是原文书写的空白。展开新增的记号(例如 `EALLOW` 展开出的 `asm`、`(`)在原文中不存在。`cmodel.py:300-303` 会把这些记号的列号回退映射到原文的宏标识符列,判据可能因此在"虚构的记号对"上报错。例如 066"函数名与括号间无空格"可能误报 `asm (`。
- **要求**:
  - 这 7 条规则只在"两个记号都是原文记号(opcode 为 `equal` 的匹配对)"的相邻对上判定
  - 涉及展开记号的记号对不判定,计入排除对象数
  - 原文中宏调用本身的书写,例如 `EALLOW ;` 中分号前的空格,属于原文记号对,照常判定
  - 若谓词无法按记号对区分(例如基于 AST 节点列号推算),该规则按原逻辑只把受影响行标为不确定,不得放宽

#### E1-5 engine 判定逻辑改写(替换 `engine.py:219-226`)

对 E1-3 中非"保持原行为"类的规则,对每个文件执行:
1. 根据该规则类别的记号集合,从 `expansion_tokens` 求出**受影响行**集合。只在 `expanded_lines` 中出现、但展开记号与集合无交集的行,视为中性行。
2. 落在受影响行上的发现:`certainty` 改为 `candidate`(与现状相同)。
3. 中性行上的发现:保持 `definite`。
4. **受影响行不再调用 `automatic.block()`**,改为写入该子检查的新字段 `uncertain_locations`。每项包含:
   - `file`、`line`
   - `macros`:来自 `expansion_macros`
   - `reason`:例如"宏 BEGIN 展开引入 `{`,本行缩进层级须人工核对原文"
5. 规则状态,在现有 `auto_status` 推导上增加一条:
   - 有确定发现 → VIOLATION(不变)
   - 存在其他 `limitations`(AST 不完整、预处理失败等)→ BLOCKED(不变)
   - 否则,有 candidate 发现或 `uncertain_locations` 非空 → **NEEDS_REVIEW**。原因文本写成"已判定 N 个对象;M 行受宏展开影响,须人工核对(见不确定位置列表)"
   - 否则 → PASS_IN_SCOPE
6. 第 205-246 行的规则级汇总(result['status'])要同步上述逻辑,确保 `uncertain_locations` 非空时不会落到 PASS_IN_SCOPE。
7. 在 `coverage_scope` 中增加 `macro_expanded_lines`(该规则受影响行数)和 `macro_neutral_lines`(中性行数),便于报告展示。

#### E1-6 下游适配

- 用 grep 查找 `missing_prerequisites`、`subchecks`、`limitations` 的使用方(`service.py`、`workflow.py`、`reports.py`、`app.js`),确认新增字段不破坏序列化、比较和导出。
- **复核页**:规则级复核项展示 `uncertain_locations` 列表(文件:行、宏名、原因),可点击定位到代码。现有代码查看组件若能按行定位,就复用。
- **报告**:HTML/PDF 的规则明细中列出不确定位置(超过 50 条时只列前 50 条,并注明总数和完整列表所在的 ZIP 附件);Excel 台账增加对应列或子表。
- **比较**:V1.4 与 V1.5 的任务比较时,同一规则状态可能因引擎判据调整而改变。先阅读现有比较逻辑(用 grep 找 `compare`):若未检查 `engine_version` 是否一致,就增加醒目提示"两次检查的引擎版本不同,状态变化可能来自判据调整,不代表代码变化"。不得把这类变化算作"问题已消失"。

#### E1-7 单元测试(新增 `tests/test_engine_macro_layout_v15.py`)

先阅读 `tests/test_service.py`、`test_frozen_cache_v12.py`、`test_engine_scope.py`,查明现有测试如何在不调用 TI 编译器的情况下构造预处理结果。若做不到,就把测试标记为需要编译器,并在缺少编译器时 `skipTest`,同时说明原因。

| 用例 | 输入 | 期望 |
|---|---|---|
| T1 | 函数体内 `EALLOW;`(`#define EALLOW asm(" EALLOW")`),缩进正确 | 053/055 为 PASS_IN_SCOPE;`uncertain_locations` 为空 |
| T2 | 同上,但 `EALLOW;` 缩进 3 个空格 | 053 为 VIOLATION,发现为 definite |
| T3 | `#define BEGIN {` 与 `#define END }` 构成代码块,无其他违规 | 053/055/059 为 NEEDS_REVIEW,不确定位置包含 BEGIN/END 所在行;**不得为 PASS** |
| T4 | 宏展开出 `case 1:` | 057/058 为 NEEDS_REVIEW |
| T5 | `#define INIT2() a = 1; b = 2` 单行使用 | 072 为 NEEDS_REVIEW |
| T6 | `EALLOW;`,检查 066 | 不对 `asm`/`(` 报"函数名与括号间空格" |
| T7 | `EALLOW ;`(原文分号前有空格),检查 069 | 069 为 VIOLATION(原文记号对照常判定) |
| T8 | 使用 `NULL`,检查 189 | 行为与 V1.4 完全一致 |
| T9 | 文件同时有中性宏和 AST 不完整 | 仍为 BLOCKED |
| T10 | 回归 | B2 基线中通过的用例全部仍然通过;若某个已有用例断言"含宏即 BLOCKED",修改断言须在日志中写明对应 E1 条款 |

#### E1-8 真实工程验收

- 对 `SRC/Timer.c` 单独运行 SQS_052–058:
  - 053/054/055/057/058 不再出现"宏展开引入语法"的受阻原因
  - 结果应为 PASS_IN_SCOPE、VIOLATION 或 NEEDS_REVIEW(附具体行)之一
  - 第 71/92/94/165/168 行应判为中性行
- 重跑 B3 普查,输出 `03_受阻普查_V1.5.json`,并给出与 V1.4 的逐规则状态对比表。**每一条由 BLOCKED 变为 PASS_IN_SCOPE 的规则,都抽查至少一个文件,人工确认其中确实没有违规**,抽查记录写入 `E1_抽查记录.md`。

### E2 注释中的无害三字符序列

- **位置**:`app/detectors/cmodel.py:140-144`
- **改法**:
  1. 先用现有 `tokenize(self.text)` 得到 comment 记号的位置范围。
  2. 对每处三字符匹配,判断是否完全落在 comment 记号内部,且不是 `??/`。
  3. 全部满足时,不写入 `phase_errors`,改为写入新属性 `self.phase_notes`,例如"第 31 行注释中含三字符序列 `??)`,编译第 1 阶段会转换,但仍在注释内,不影响代码"。
  4. 出现以下任一情形,保持现有阻断:`??/`;三字符位于字符串或字符常量内;位于代码中;位于 `/* */` 注释中但转换后会产生 `*/`(理论上不可能,仍需在代码注释中写明这一点)。
- **约束**:SQS_155 的检出不受影响。先读 `checks_c.py` 中 155 的实现,确认它不依赖 `phase_errors` 是否存在;若有依赖,要保证改动后它仍能检出注释内的三字符。
- **测试**:
  - `// 调整(???)` → 文件建立 AST,155 仍报告
  - `// 路径 ??/` 后接代码行 → 仍阻断
  - `"a??!b"` → 仍阻断
- **真实工程验收**:`SRC/driver/Driver_PTTemp.c` 能建立 AST(普查结果中该文件不再出现 Trigraph 受阻原因)。

### E3 受阻原因排行(建议做)

- 在运行摘要(先用 grep 找 `service.py` 中生成 `mandatory_pass`、`workflow_summary` 的位置)中增加 `block_reasons`,结构为 `[{reason, rule_count, file_count, rule_ids[:20], suggestion}]`。原因文本按"去掉开头的 `路径: `"归一。
- `suggestion` 用固定映射给出下一步,未命中的显示"见规则明细":

  | 原因关键字 | 下一步提示 |
  |---|---|
  | `cannot open source file`、`包含目录不存在` | 核对头文件路径配置 |
  | `宏展开` | 在复核页查看不确定位置 |
  | `缺少 … contract`、`缺少 … review` | 补充规则材料 |
  | `预处理`、`目标探针` | 核对编译器与构建配置 |

- 结果页增加"受阻原因排行"卡片(前 10 项,点击筛选出对应规则);报告的总览部分增加同名小节。
- 这一项只是统计和展示,不改变任何规则状态。

🛑 **停止点 2**:回报 E1/E2/E3 的改动清单、测试结果、Timer.c 与普查前后对比、抽查记录。tony老师 确认后再进入前端修改。

---

## 5. P2–P4 前端与配置

### W1 `app.js` 纯格式化(先于 C1/C2/H/E)

1. 用固定版本的 prettier(例如 `npx prettier@3.3.3`,版本写进记录)格式化 `app/web/app.js`。如有需要,对 `app/web/assets/v05/*.js` 中被当前页面实际加载的文件同样处理。先读 `index.html`,确认实际加载了哪些文件。
2. **语义等价校验**(必须):
   - 用固定版本的 acorn(例如 `acorn@8.12.1`)分别解析格式化前后的文件,去掉 `start`/`end`/`loc`/`range`/`raw` 后比较 AST JSON,结果必须完全一致
   - 记录两边 AST 的 SHA-256
   - 再跑一遍 B2 中的 node 测试,结果应与基线相同
3. 历史文档(V1.4 交付说明、`docs/requirements_traceability.md`)中的 `app.js:行号` 会失效。**不改写旧文档**,只在 V1.5 交付说明中注明"V1.5 起 app.js 已格式化,V1.4 文档行号仅对 V1.4 有效"。
4. 格式化单独作为一次修改记录,不与功能修改混在一起。

### C1 路径迁移

1. **整体采用**:`configuration.py` 在现有逐项 `suggestions` 之外,增加 `suggestion_groups`。按"旧根路径 → 新根路径"分组,例如 `D:\MyWork\Projects\ECB\SVN\ECB_MIRROR` → `E:\02_ECB\00-ECB\01-软件代码\ECB_MIRROR`,每组列出包含的条目,以及每一项新路径是否存在。
2. **前端**:完整配置的"可能的路径修复"区域增加"按根路径整体迁移(N 项)"按钮。
   - 点击后弹出预览:旧→新逐项列表,并标出不存在的项
   - 确认后**复用现有逐项采用的同一代码路径**,写入配置草稿,随后走原有"保存核验"流程
   - 不静默替换,不跳过核验
3. **首页提示**:首页右侧配置摘要中,若存在不存在的包含目录,显示待处理项"头文件路径 N 项不存在,可整体迁移",点击直达上述区域。与 10-29 方案 H04"多个构建配置需要选择时,在该区域处理"的就近原则一致。
4. **开始前确认**:规则页启动检查时,若当前确认的配置中仍有不存在的包含目录,弹出确认框:
   - 提示语:"N 个包含目录不存在,依赖头文件的规则将受阻。"
   - 按钮:[先修复路径](默认焦点)和 [仍然开始]
   - 用户选择"仍然开始"时,把这一选择写入任务的 `selection_confirmation` 和 `warnings`
   - 这不是硬阻断:独立的词法类检查仍有价值
5. **错误中文化**:把预处理错误中的 `cannot open source file "X"` 解析为"找不到头文件 X(请核对包含路径配置)",同时在详情中保留编译器原文。其他英文错误保持原样,不臆译。
6. **测试**:
   - 服务层:临时目录构造含绝对旧路径的 `.cproject`,检查分组结果、整体采用后的草稿内容和核验结果
   - 前端逻辑:开始前确认框的出现条件,以及"仍然开始"的记录

### C2 首次导入时显示平台

按 10-29 方案第 4 节实施:
- 工程元数据(`.ccsproject` 与 `.cproject` 各构建配置)对目标的声明一致时,首次导入即显示 `TMS320F28335`,同时显示"构建配置待选择";不得把工程称为"独立源码"
- 不同构建配置的目标冲突时,列出冲突并要求选择
- **不得自动选中 Debug 或 Release**
- 文字上区分"工程声明的平台"与"已核验的目标模型"
- 先阅读 `configuration.py:150-165`(含"目标未识别;仅进行独立源码检查"的分支)和 `storage.py` 的首次导入流程,确认平台为空是从哪里来的,再动手修改

### H/E 首页与退出(10-29 方案)

- 严格按 10-29 方案的 H01–H11、E01–E06 实施,**不重新讨论其中已确认的决定**。
- Windows 原生选择窗口复用 `app/native_dialogs.py` 中已有的能力:先读该文件,确认已有哪些文件和文件夹选择接口;缺少"选择多个 C 文件"时再补充。
- 10-29 方案第 6 节"后续细节"中的 1–4 项**不得自行定案**:
  - 汇编文件能否通过同一入口选择:按原有能力保留,不删除
  - 产品版本输入:从首页移除后,不在别处新增必填项
  - 其他细节:列入待确认,回报时提出
- 验收场景 U01–U14 中,能用前端逻辑测试覆盖的状态部分(按钮文案、出现条件、取消时保留原选择、无编辑时直接退出等)写成 node 测试;实际窗口效果留给 tony老师 验收。

🛑 **停止点 3**:回报 W1 等价校验、C1/C2/H/E 的改动与测试。tony老师 确认后再进入 P5 打包。

---

## 6. P5 版本、构建与交付

### 6.1 版本号与目录(已核对的位置,改前再 grep 一遍 `1.4.0`、`v1.4`、`V1.4` 确认没有遗漏)

| 文件 | 位置 | 修改 |
|---|---|---|
| `app/engine.py` | 23 行 `engine_version` | `'1.5.0'` |
| `app/storage.py` | 6 行 `VERSION` | `"1.5.0"` |
| `launcher.py` | 19、32、37 行 | 版本、数据目录 `v1.5`、tools 目录(指向 V1.5 构建目录,或沿用经核对的 V1.4 tools,二者选一并记录) |
| `app/server.py` | 178 行 | 默认数据目录 `v1.5` |
| `build.py` | 19、20、23、354 行 | 构建目录、发布目录、版本、文档名 |
| `app/web/index.html`、`app/desktop.py`、`app/legacy_data.py` | grep 结果 | 按含义更新。`legacy_data.py` 须把 `v1.4` 纳入"只读、不得写入的旧数据目录"保护范围:先读该文件现有对 v1.2/v1.3 的处理方式,再照做 |
| `tests/test_versions.py` | 相关断言 | 同步 |

### 6.2 构建与发布

- 构建目录:`06_构建/V1.5.0_<日期>`;发布目录:`07_发布/V1.5.0_<日期>`。不覆盖 V1.4。
- 按 `build.py` 原流程打包,生成 `BUILD_INFO.json`、`SHA256SUMS.txt`、`build_manifest.json`。
- 打包后至少运行一次 `packaging/smoke_check.py`(先读它需要什么参数),结果写入测试目录。

### 6.3 交付文档(放在 `docs/`,并按 build.py 复制到发布目录)

- `交付说明_V1.5.0.md`:逐项列出 E1/E2/E3/W1/C1/C2/H/E 的实施位置,以及每项"已自动测试 / 未测试 / 待人工验收"
- `接口与数据变更_V1.5.0.md`:新增的 `uncertain_locations`、`macro_expanded_lines`、`macro_neutral_lines`、`block_reasons`、`suggestion_groups`、`phase_notes` 等字段;规则状态变化规则;比较页的引擎版本提示
- `用户验收清单_V1.5.0.md`:合并第 7 节中需要 tony老师 人工操作的项目,以及 10-29 方案的 U01–U14

---

## 7. 验收总表

| 编号 | 项目 | 方法 | 预期 | 执行方 |
|---|---|---|---|---|
| A01 | 复制完整性 | 逐文件 SHA-256 | V1.5 初始副本与 V1.4 一致;V1.4 前后无变化 | 执行模型 |
| A02 | 测试基线 | B2 | 记录 V1.4 原始通过/失败情况 | 执行模型 |
| A03 | E1 单元测试 | T1–T10 | 全部符合期望 | 执行模型 |
| A04 | E2 单元测试 | 三类用例 | 全部符合期望 | 执行模型 |
| A05 | 回归 | 全量 unittest + node | 相对 A02 没有新增失败 | 执行模型 |
| A06 | Timer.c | E1-8 | 不再出现宏展开整文件受阻 | 执行模型 + tony老师 复看 |
| A07 | 普查对比 | B3 前后 | 给出逐规则对比与抽查记录;BLOCKED→PASS 的规则均已抽查 | 执行模型 + tony老师 复看 |
| A08 | W1 等价 | AST 比较 | 完全一致 | 执行模型 |
| A09 | 路径整体迁移 | 在 GUI 中导入 ECB_MIRROR | 一次确认完成 11 项迁移,核验通过 | tony老师 |
| A10 | 开始前确认 | 故意保留一个缺失目录后开始 | 出现确认框,记录选择 | tony老师 |
| A11 | 首次导入平台 | 导入 ECB_MIRROR | 显示 F28335 与"构建配置待选择" | tony老师 |
| A12 | 复核页不确定位置 | 打开含 NEEDS_REVIEW 的规则 | 列出文件:行与宏名,可定位 | tony老师 |
| A13 | 报告 | 导出 HTML/PDF/Excel | 有"受阻原因排行"与不确定位置;中文字体正常 | tony老师 |
| A14 | 跨版本比较 | V1.4 任务对 V1.5 任务 | 显示引擎版本不同的提示 | tony老师 |
| A15 | 首页与退出 | 10-29 方案 U01–U14 | 见该方案 | tony老师 |
| A16 | 旧数据保护 | 启动 V1.5 后检查 v1.4 目录 | v1.4 目录无任何写入(修改时间与哈希不变) | 执行模型 |

---

## 8. 风险与对策

| 风险 | 说明 | 对策 |
|---|---|---|
| 放宽过头导致漏报 | 中性行判断错误,会把受宏影响的行当作已确认 | 记号集合按规则分类;拿不准的规则归入"保持原行为";BLOCKED→PASS 逐条抽查(E1-8) |
| 间距类规则误报 | 展开记号的列号回退映射到宏标识符 | E1-4 只在原文记号对上判定,T6/T7 覆盖 |
| 状态口径变化 | 用户看到同一代码 V1.4 受阻、V1.5 通过 | 比较页提示引擎版本不同;交付说明写清规则 |
| 缓存结构变化 | `_semantic_cache`、预处理缓存的元组字段增加 | 同步检查 `preprocess_cache.py` 与缓存测试;V1.5 使用新数据目录,不复用旧缓存 |
| 环境差异 | 本机 Python 与当初构建环境不同 | B1 记录精确版本;打包前做 smoke_check |
| 格式化 diff 过大 | 后续审查困难 | W1 单独提交、单独记录,以 AST 等价作证明 |
| 执行模型过度声称 | 把未执行写成已通过 | 0.2 节约束;回报中必须附测试原始输出和证据文件路径 |

---

## 9. 交付物清单

- `04_源码/NormCheck_V1.5.0_<日期>/`(含新增测试与 `tests/run_block_census.py`)
- `05_测试/V1.5.0_<日期>/`:
  - `00_环境记录.json`、`01_基线与复制核对.json`、`02_V1.4测试基线.json`
  - `03_受阻普查_V1.4.json`、`03_受阻普查_V1.5.json`、普查对比
  - `E1_规则分类核对.md`、`E1_抽查记录.md`、W1 等价校验记录
  - 全量测试结果、`source_edit_backups/`、`source_edit_journal.jsonl`
- `06_构建/V1.5.0_<日期>/`、`07_发布/V1.5.0_<日期>/`
- `docs/` 下三份 V1.5 文档

---

## 10. 回退

- V1.5 验收不通过时,直接使用保留的 `07_发布/V1.4.0_20261026/NormCheck.exe`。V1.4 的数据目录未被触碰,可以继续使用。
- 不得把 V1.5 目录覆盖到 V1.4,也不得把 v1.5 数据复制到 v1.4 数据目录。

---

## 11. 停止点回报格式

每个停止点回报以下内容:
1. **已完成**:编号、改动文件(含行号范围)、对应修改日志条目
2. **测试**:命令、用例总数、通过/失败/跳过数;失败附原始输出;与基线对比
3. **证据文件**:路径列表
4. **未执行或未完成**:逐项说明原因
5. **待确认**:本文没有覆盖、需要 tony老师 决定的事项,每项给出选项和建议
6. **下一阶段计划**:简要说明


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\03_设计\V1.5修改建议_20261105\NormCheck_V1.5修改建议_补充_V1.1_20261106.md ==========
mtime=2026-11-06 10:42 size=7.6KB
# NormCheck V1.5.0 修改建议 · 补充 V1.1

| 属性 | 内容 |
|---|---|
| 日期 | 2026-11-06 |
| 关系 | 补充并部分取代《NormCheck_V1.5修改建议_V1.0_20261105.md》(下称"原文")。两者冲突时以本文为准;本文未提到的内容,继续按原文执行 |
| 依据 | P0 停止点 1 回报(`05_测试/V1.5.0_20261106/` 下证据)及 tony老师 2026-11-06 的确认 |

## 1. 原文更正

1. **原文 1.1 节**:宏展开不是全工程最大的受阻来源。普查显示,全工程只有 4 条规则(054/057/060/189)处于 BLOCKED,其余 18 条已是 VIOLATION;而且这 4 条同时被"语法树不完整"阻断。E1 的收益主要体现在文件级的判定放开和不确定行列表,不能指望规则级出现"受阻→通过"。
2. **原文 1.2 节**:"反斜杠续行 0 个"有误。`INCLUDE/DSP2833x_Device.h`、`INCLUDE/DSP2833x_SWPrioritizedIsrLevels.h`、`SRC/main.c` 中都有宏续行(生成代码 `kcg_types.h` 也有)。
3. **原文 1.3 节**:Debug 配置使用可移植路径,只有 Release 配置含 `D:\MyWork` 绝对路径。C1 照常实施,验收改用 Release 配置。
4. **原文漏掉的最大受阻来源**:语法树不完整,影响 132 条规则。已定位的原因有:
   - TI 头文件经 `_ti_config.h` 引入的 `__attribute__((noreturn))`,而 `cmodel.py:364-365` 只放行 `format` 和 `malloc` 两种属性
   - TI `stdarg.h` 中 `va_arg` 展开为 `__va_argref(type)`
   - 14 个头文件没有被任何翻译单元包含

## 2. 已确认的决定

| # | 决定 |
|---|---|
| D1 | Python 使用 `06_构建/V1.5.0_20261106/python312`(3.12.14,来源已记录在环境记录中) |
| D2 | 先修复 92 个过期测试(新阶段 T1) |
| D3 | 语法树不完整问题纳入本轮,作为 E4,在 E1/E2 之前执行 |
| D4 | 续行有条件放行:只放行预处理指令行(`#define` 等)中的续行;普通代码行中的续行保持阻断 |
| D5 | KCG 生成代码维持只作上下文,不纳入诊断 |
| D6 | 验收同时看规则级状态变化和文件级放开数(规则 × 文件对) |
| D7 | 新增代码评审与精简阶段 R1(第 4 节) |
| D8 | P4(首页与退出)和 C1 中首页提示部分移出本轮,并入下一轮 UI 改版。W1(app.js 格式化)保留 |

## 3. 新的执行顺序与停止点

```text
T1 修测试 → R1 评审与精简(结果须与 V1.4 完全一致)→ 🛑停止点 2a
→ E4 语法适配 → E2 三字符 + 指令续行 → E1 宏展开按行 → E3 受阻原因排行 → 普查对比 → 🛑停止点 2b
→ W1 格式化 → C1(不含首页提示)+ C2 → 🛑停止点 3 → P5 版本、构建、交付
```

所有修改仍在 `04_源码/NormCheck_V1.5.0_20261106` 中进行,原文第 0 节的约束全部有效。

### T1 修复过期测试

- **范围**:`test_service.py`、`test_service_v11.py`、`test_service_v12.py`、`test_versions.py` 中因缺少 `snapshot_id` 或范围、选择确认令牌而在 setUp 阶段出错的用例;另有 2 个单独错误(`debug` 构建配置不存在、`PermissionError`/`ValueError` 不一致)。
- **方法**:先读 `app/preparation.py` 和 `service.py`,弄清 V1.4 的正确调用顺序,再更新测试的辅助函数,让测试遵循 V1.4 的新流程。
- **只改测试,不改产品代码**,也不放宽断言。如果确认是产品代码的 bug(例如 `PermissionError` 那一项),只记录,在停止点 2a 提出,不在 T1 中修。
- **前端测试**:`ui_v11_logic.test.js`、`ui_v12_logic.test.js` 的模拟环境已与 V1.4 的 `app.js` 不兼容。评估修复代价:能用少量改动修好的(补全 DOM 模拟)就修;不能的,写明原因并保持现状。下一轮 UI 改版会重写前端测试。
- **验收**:Python 用例全部通过,或每个剩余失败都有明确的产品缺陷记录。

### R1 代码评审与精简

**目标**:让后端代码更精炼、易读,**行为与 V1.4 完全一致**。

**范围**:`app/*.py`、`app/detectors/*.py`、`launcher.py`、`build.py`。不含 `app/web/`(前端只做 W1 格式化),不含 `app/data/`(冻结数据)。

**评审先行**:先通读全部范围,输出 `05_测试/V1.5.0_20261106/R1_代码评审.md`,列出问题。每项写明位置(文件:行)、类别、建议,以及精简后预计减少的行数。类别包括:
- 死代码
- 重复逻辑(例如多个 detector 中相同的遍历或阻断模式)
- 过长函数
- 过度防御或重复校验
- 一行塞多条语句导致难读(参照 `engine.py` 中 `;` 连接的长行)
- 命名不清
- 可用标准库替代的手写实现
- 疑似 bug(**只记录,不在 R1 修**)

**精简规则**:
1. 只做语义等价的修改,不改任何判定逻辑、状态推导、输出字段、错误文案或持久化格式。
2. 每个文件(或一组紧密相关的文件)单独作为一次修改,备份并记日志,改完立即跑全量 unittest。
3. 不确定是否等价的修改不做,列入评审文档的"建议但未做"。
4. 不为了精简引入新依赖。
5. 涉及缓存结构(`_semantic_cache`、`preprocess_cache.py`)和持久化 JSON 结构的代码,只做排版和局部可读性改动,不动数据结构。

**等价性证明**(必须全部满足):
- T1 修好后的全量 unittest 全部通过
- 用 `tests/run_block_census.py --label R1` 重跑 Debug 普查,与 `03_受阻普查_V1.4.json` 逐规则比较:**状态、发现位置(文件、行、列、certainty)、受阻原因文本完全一致**。只允许耗时不同。另写一个比较脚本 `tests/compare_census.py` 自动比对,输出差异清单;差异为 0 才算通过
- 统计精简前后各文件的行数和字符数,写入评审文档

**停止点 2a 回报**:T1 结果、评审文档摘要(问题数、已做和未做的项)、行数变化、普查等价比较结果、疑似 bug 清单。

### E4 TI 语法适配(新增,在 E1 之前)

1. **`__attribute__((noreturn))`**:在 `cmodel.py` 中 `normalize_ti_extensions` 的属性白名单里加入 `noreturn`(以及 `__noreturn__` 写法)。先读 361-375 行附近的现有实现,用同样的方式处理:去除属性,同时保留原始位置映射。先核对 TI 头文件中所有 `__attribute__` 的实际用法(用 grep 查 `D:/CCS/.../include`),列出清单。清单中其他属性只有在确认不影响本工具所做的判定时才放行;拿不准的保持现状。
2. **`__va_argref(type)`**:为 pycparser 提供可解析的替代写法。例如把 `__va_argref(T)` 改写为一个保持括号与列号映射的常量表达式,并记录该位置为"TI 内建,已替换"。要求:
   - 替换只发生在 TI 系统头文件的展开结果中
   - 不影响工程源码中任何真实标识符
   - 类型相关规则在这些位置上不得给出确定结论,应标为候选或排除
3. **孤立头文件**:没有被任何翻译单元包含的头文件,受阻原因改写为可理解的中文,例如"该头文件未被当前构建配置中的任何 .c 文件包含,无法建立语法上下文"。**不改变它们的状态**。
4. **测试**:每一项各有正例和反例。用 `run_block_census.py` 对比 E4 前后,检查受阻原因 1–4 类的变化。

### E2 补充:指令续行

- 在原文 E2(注释中的三字符)之外,增加:如果所有反斜杠续行都出现在预处理指令行中(用 `CFile.directive_lines` 判断),就不写入 `phase_errors`。
- 普通代码行、字符串或注释中的续行,保持阻断。
- **测试**:
  - 宏定义续行 → 文件能建立语法树
  - 代码行续行 → 仍阻断
  - `//` 注释以 `\` 结尾 → 仍阻断

### 普查对比(停止点 2b)

- 按 D6,同时给出:
  - 规则级状态变化表
  - 规则 × 文件对的放开数(原因消失的对数,按原因分组)
- 对所有新出现的 VIOLATION 和 PASS_IN_SCOPE,各抽查至少 3 例,人工核对源码后写入抽查记录。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\使用说明_V1.7.0.md ==========
mtime=2026-11-20 11:56 size=21.9KB
# NormCheck 编码标准审查工具 V1.7.0 使用说明

适用版本：V1.7.0 独立桌面版。请同时阅读发布包内的《交付说明_V1.7.0.md》和《启动说明.md》。

本说明按 V1.7.0 的实际界面与行为编写（源码归档中保留历史版本说明，独立发布包仅随包提供 V1.7.0 文档）。

## 🎯 0. 产品定位（请先读）

**本工具用于辅助人工审查，不作为审定证据；结论由人工复核签字。**

- 工具给出的“发现问题”“待人工核实”“限定范围满足”“受阻”等状态，都是对本次范围、本次配置、本次规则的机器判断，帮助审查人员找位置、排优先级、留记录。
- 它不能替代目标硬件验证、目标编译与链接、组织规定的审批流程，也不能证明软件整体符合编码标准。
- 报告里的结论需要审查人员逐项复核后签字；复核记录、偏离批准和证据由人填写。
- “限定范围满足”只表示：在报告写明的文件范围、配置和规则前提下没有发现问题，它不是“合格”。

## 🆕 0.1 V1.7.0 的主要变化（普通用户视角：全流程交互减负）

V1.7.0 在保持规则引擎与审计安全红线 100% 不变的前提下，重点围绕“引导更清晰、确认更聚焦、日常复查与批量复核更高效”对全链路交互进行了全面减负：

| 方面 | V1.7.0 体验升级 |
| --- | --- |
| 左侧边栏精简与常驻五步条 | 移除左下角冗余的“本地检查状态盒”与“本地草稿按钮”，`软件概览` 与 `使用说明` 紧邻 `界面主题` 排布（`800×560` 小窗亦无截断）；版本号移至页脚与“软件概览”页（“查看本地草稿”保留在“软件概览”内）。工作区顶部常驻可点的五步流程条（① 选择工程 → ② 确认配置 → ③ 选择代码 → ④ 选择规则 → ⑤ 检查与复核），当前步骤与前置条件一目了然。 |
| 首页就地确认与一键迁移 | 选定构建配置（如 `Debug`）后，首页右侧配置卡就地显示主按钮 **“确认此配置”**，无需打开配置弹窗和打对勾即可确认；若所选配置（如 `Release`）包含旧电脑绝对路径，卡片就地显示 **“一键迁移 N 项路径并确认”**，一键替换已存在路径并完成确认。 |
| 自动全工程默认范围与孤立头批处理 | 确认配置后，系统自动以全工程源码作为默认检查范围，并将未参与当前构建的孤立头文件保守预绑为“仅文本检查”，不再反复弹出目录选择窗或逐项弹窗；同时在首页保留 **“[调整孤立头策略]”**（支持 `全部设为仅文本检查` / `全部排除` / `全部尝试完整检查` 批量操作）与 **“选择代码 ▾”**（选文件夹 / 多选 C 文件）入口。 |
| 规则页默认全选与 0 弹窗直启 | 规则选择页默认全选全部 **388 条**规则，顶部提供 5 枚预设胶囊（`全部 388 条`、`仅必须项（329）`、`仅 C 规则（313）`、`仅汇编规则（75）`、`清空`）；视图筛选（语言/章节/小标题/等级/分类/能力/关键词）与实际勾选状态彻底解耦，切换筛选不再清空已选；左侧章/节树支持多章累加勾选；正常路径点击 **“开始检查（已选 N 条）”** 0 弹窗、0 对勾直启（存在未修复缺失包含目录等安全风险时仍严格弹窗拦截）。 |
| 差异感知一键复查 | 在“检查任务”页或历史任务卡片提供 **“🔄 重新采集并一键复查”**（`POST /api/rechecks/quick`）。若仅源码改动而配置、规则、孤立头清单、外部证据与命名约定未变，1 次点击直接重采快照并启动复查任务；若存在配置/规则/孤立头等关键差异，则中止自动启动并列出清晰中文差异清单交由人工核对。 |
| 结果总览零门卫拦截 | 取消进入“结果总览”时的强制门卫弹窗，0 弹窗直进；页顶展示醒目的琥珀色审计提醒横幅，实时提示当前待复核条数并提供“立即前往问题复核”快捷按钮。 |
| 复核工作台三栏同框与键盘流 | 在 `1440×900` 首屏即可同时看到左队列、中源码与右内联处置区；单行顶栏输入框自动记住 **默认复核人**（跨任务持久化）；支持 `J`/`↓`、`K`/`↑` 切条、`C` 一键确认并自动跳下一条、`F` 右侧内联展开误报理由框（不遮挡源码）、`U` 标记待核实、`D` 标记已记录偏离、`V` 勾选/取消、`Shift+Click` 连续区间批选，并支持 **“按关联宏 / 头文件根因聚合”** 一键勾整组与通俗化工程文案。 |
| 版本与数据隔离 | 版本号升为 `1.7.0`，默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.7`，V1.6 及更早数据目录（`v1.2`–`v1.6` 及 `ECBChecker`）均纳入只读保护。 |

> **实测减负效果（以 `ECB_MIRROR` 为例）**：首次导入→选 Debug→全工程检查从 V1.6.0 的 14–18 次点击 / 3 弹窗 / 2 对勾降至 **5 次点击 / 0 网页弹窗 / 0 对勾**；Release 路径迁移从 10–12 次点击降至 **2 次点击**；一键复查仅需 **1 次点击**。

## ⚠️ 0.2 已知限制（请在使用和引用结果时说明）

1. **未参与构建的头文件只做文本类检查。** 没有被当前构建配置中任何 `.c` 文件包含的头文件（ECB 工程里有 14 个：9 个 `DSP2833x_*` 头文件，以及 `IQmathLib.h`、`RS485Sim.h`、`SFO.h`、`SFO_V5.h`、`macro_libmathext.h`）缺乏语法上下文。对这些文件：不依赖语法的规则（命名、词法间距、注释、宏名长度等）照常检查并保留全部发现；依赖语法树的规则（含 `STRUCTURAL_TEXT_B` 14 条、`SQS_108`、`SQS_378` 等）记为“未检查（未参与当前构建，仅做文本类检查）”，既不算通过，也不阻断。一旦这些头文件被构建包含，下次检查会自动按完整检查处理。
2. **“限定范围满足”的范围。** 报告里这类结论的范围不含上述仅文本检查头文件的语法类判定；规则说明、结果总览和报告范围列均会写明“未做语法检查的仅文本检查头文件 N 个”。其中标注为“空成立”的情况只表示范围内没有这类写法，不表示做过相应的合规验证。
3. **SQS_162 位域类型保持严格读法。** 规则要求位域显式写 `unsigned int` 或 `signed int`；`Uint16` 之类 typedef 别名不算显式写出。发现信息里会附加固定说明，是否按组织约定豁免由人工判断。
4. **自定义 `--data-dir` 路径不要过长。** 建议将自定义 `--data-dir` 控制在 **125 个字符以内**（超出时启动日志会给出中文告警），以免触发 Windows `MAX_PATH` 限制。使用默认目录 `%LOCALAPPDATA%/NormCheck/v1.7` 没有此问题。
5. **报告体积与产物位置。** 导出 HTML / PDF / XLSX 主报告时，导出目录不再额外生成约 440 MB 的 `report-data.json`；同一份完整冻结任务 JSON 保存在同目录证据包 `NormCheck_Evidence_<export_id>.zip` 内的 `records/run.json`（连同 `records/report-model.json` 与明细台账 `ledgers/*.tsv`）。第八节“逐项建议与当前正式意见”（及 Excel `当前意见` 页签）仅渲染已提交的正式复核意见。
6. 其他边界沿用标准原则：不代替目标硬件验证；需要人工材料或外部证据的规则保持“待人工核实/受阻”。

首次使用按页面顶部常驻五步条顺序操作：**① 选择工程 → ② 确认配置 → ③ 选择代码 → ④ 选择规则 → ⑤ 检查与复核**。

## 🖥️ 1. 打开软件与保存位置

1. 双击发布包内的 `NormCheck.exe`，等待独立窗口打开。正常使用不需要命令行，也不需要安装 Python 或 Node.js。
2. 首次启动会解压内嵌运行文件，可能略慢。请勿反复双击；同一数据目录已有运行实例时，再次启动会自动唤回原窗口。
3. 若提示缺少 WebView2 或 .NET 运行库，按发布包内 `prerequisites/运行库安装说明.md` 处理。检查器不会静默安装运行库，也不会自动改用外部浏览器运行主界面。
4. 运行库要求、离线部署、数据位置、启动日志和回退方式，见同目录 [启动说明.md](启动说明.md)。

默认工作数据保存在 `%LOCALAPPDATA%/NormCheck/v1.7`，包含工程记录、代码快照、历史任务、正式复核记录、本地草稿和报告。本版独立保存：V1.6 及更早版本（`v1.2`、`v1.3`、`v1.4`、`v1.5`、`v1.6` 及 `ECBChecker`）的数据目录只读保护，本版不会写入、迁移或混入旧任务；用 `--data-dir` 指向旧版目录会被拒绝。

左侧底部“界面主题”可切换“白天”“黑夜”或“跟随系统”；页脚展示当前版本号 `V1.7.0`。普通检查在本地进行；与目标相关的语义检查仍需本机可用且匹配的目标编译器、头文件和实际工程配置。

## 📁 2. 第 ① 步：选择工程

在“工作首页”点击 **“选择工程目录”**（已有工程时原位变为 **“更换工程”**），通过 Windows 原生文件夹窗口选中工程根目录。

- 取消原生选择窗口会保留当前工程不变。
- 导入后首页只读展示工程名称、实际路径、代码快照与版本控制修订信息（例如 `代码修订：SVN r336` 或 Git 修订与工作区改动状态）。
- 如需切换之前导入过的工程，可在“检查任务”页的 **“已保存工程”** 列表中打开。
- 导入和检查只读采集快照，绝不改写原工程。

## ⚙️ 3. 第 ② 步：识别、迁移与确认配置

导入工程后，首页右侧显示简洁配置卡；需要逐项核对与编辑时可点击“完整配置”打开配置窗口。

**重要：软件不会自动替用户选择 Debug 或 Release。** 当工程包含多个构建配置且尚未选择时，首页与配置窗口明确显示：
- **工程声明的平台**：例如 `TMS320F28335`（仅来自 `.ccsproject` / `.cproject` 工程文件声明，尚未经编译器核验）；
- **构建配置**：显示 **“构建配置待选择”**。

### 就地确认与一键迁移（V1.7.0 新增减负）
1. 在下拉框中选择本次审查对应的构建配置（如 `Debug` 或 `Release`），程序会自动读取所选配置并调用本机工具链校验。
2. 当所选配置无失效包含路径错误时，首页右侧配置卡就地显示主按钮 **“确认此配置”**，点击即可完成配置确认。
3. 当工程保存了旧电脑上的失效绝对路径（如 `Release` 配置下的旧工作区路径）时，首页配置卡就地提示迁移信息并提供主按钮 **“一键迁移 N 项路径并确认”**，点击即按新工程根路径自动替换已存在的包含目录并完成校验与确认（若仍有目录不存在，也可点击“完整配置”逐项调整）。
4. 切回已有或新配置会自动清除旧确认状态并重新计算校验。

### 完整配置窗口与目标数据模型（只读）
- 只有工具链探针实际核验通过后，才列出 `char`、`int`、`long`、`long long` 的位宽与上下界；未核验时明确标为“未核验”。
- 修改任意可编辑配置后，原确认立即失效；如将值改回与原配置一致，软件会自动消除脏状态提示。修改后须先点击“保存修改并校验”，再确认配置。
- 点击“查看识别依据”可核对来源、原始声明、目录存在状态与文件指纹。
- **开始检查前缺失包含目录提醒**：若仍有包含目录不存在，点击“开始检查”时仍会弹出提醒，默认选项为“先修复路径”；若人工选择“仍然开始”，本次确认会记录在任务与主报告第二节中，相关缺头文件规则会报中文原因并受阻。

## 📂 4. 第 ③ 步：默认全工程范围与孤立头文件策略

在 V1.7.0 中，完成配置确认后系统会**自动以全工程源码建立默认检查范围**，并将未参与当前构建的孤立头文件保守预绑为 **“仅文本检查（text_only）”**，无需用户再次选目录或面对弹窗：

- 首页范围卡清晰展示：`已默认纳入全工程 N 个源码文件`，以及 `含 M 个未参与当前构建的头文件默认仅做文本检查`。
- 如需调整孤立头文件策略，可点击 **“[调整孤立头策略]”** 打开列表，支持一键批量切换：
  - **全部设为仅文本检查（默认，推荐）**：不依赖语法的规则照常检查并保留全部发现；依赖语法树的规则记为“未检查（不是通过）”。
  - **全部排除（不检查）**：完全不检查，报告列出清单并写明“未检查，不是通过”。
  - **全部尝试完整检查**：依赖语法树的规则会因缺少语法上下文而受阻。
- 如需缩小至特定目录或指定 `.c`/`.h` 文件，随时可点击首页 **“选择代码 ▾”** 菜单（选文件夹含子文件夹 / 多选 C 文件 / 查看当前代码与上下文清单）。取消原生选择窗口会保留当前范围不变。

## 📚 5. 第 ④ 步：选择规则、预设胶囊与 0 弹窗直启

点击顶部五步条或首页 **“下一步：选择规则 →”** 进入“规则选择”页：
1. **默认全选 388 条**：首次加载工作区时默认已勾选全部 **388 条**规则，开箱即可全量审查。
2. **顶部预设胶囊一键切换**：提供 `全部 388 条`、`仅必须项（329）`、`仅 C 规则（313）`、`仅汇编规则（75）`、`清空` 5 枚预设胶囊，按需一键切换集合。
3. **视图筛选与实际勾选彻底解耦**：切换语言（C / 汇编）、章节、小标题、等级、判据分类、执行能力或输入关键词搜索，**仅改变右侧列表视图，绝不清空或覆盖已选规则**。
4. **左树多章累加勾选**：在左侧标准章/节树勾选不同章节或小节复选框，可实现多章累加勾选与取消；单条复选框可逐条微调。
5. **0 弹窗直启检查**：核对选定数量后，直接点击 **“开始检查（已选 N 条）”** 即可后台生成选择绑定令牌并直接启动检查任务（0 确认弹窗、0 `#selection-ack` 对勾）；若存在未修复且未确认的缺失包含目录等风险，仍按安全红线弹窗拦截提示。

可“保存检查方案”以便复用；加载方案时须重新解析并人工确认。对于需要人工外部证据的规则，可在规则详情或检查任务中点击“填写本条检查证据”，按条填写审核人、来源编号、可冻结正文与结论并保存核验。

## ▶️ 6. 第 ⑤ 步：运行检查、一键复查与复核工作台

### 运行检查、任务控制与一键复查
- 任务创建后自动展示实时阶段与已返回规则数，不生成假进度。运行中支持**暂停检查**、**取消检查**与**继续检查**（使用原快照与原配置，不允许跨引擎版本或变更基线混合续跑）。
- **🔄 重新采集并一键复查**：修改工程代码后，在“检查任务”页点击“重新采集并一键复查”，系统自动重新采集源码并逐项比对快照、构建配置、规则标准、孤立头清单、外部证据与命名约定：
  - 若**仅源码内容变化**且其余基线均一致，**1 次点击**直接建立新快照并启动复查任务；
  - 若**配置、规则、孤立头清单或外部证据发生变化**，自动停止启动并展示逐条中文差异原因，引导人工核对后再启动。

### 问题复核工作台（三栏同框 + 内联处置 + 单键流）
进入“问题复核”，`1440×900` 首屏即可同时显示 **左队列 + 中源码 + 右内联处置**：
- **单行顶栏记住默认复核人**：在顶部复核人输入框填写姓名或工号后自动记忆（`settings.default_reviewer`），后续复核与重开软件自动沿用。
- **单键快捷流与右侧内联处置**：所有快捷处置均在右侧卡片内联完成，**不弹窗、不遮挡中间源码**：
  - `J` / `↓`：下一条问题；`K` / `↑`：上一条问题；
  - `C`：确认问题（0 弹窗提交并自动跳至下一条）；
  - `F`：右侧内联展开“标记误报”理由框（支持填写理由后快捷提交）；
  - `U`：标记“待人工核实”；`D`：标记“已记录偏离”；
  - `V`：勾选/取消当前队列项；支持 **`Shift+Click` 连续区间批选**，配合批量处置栏一键处理多条。
- **关联宏 / 头文件根因聚合**：队列上方“聚合方式”可切换为 **“按关联宏 / 头文件根因聚合”**，自动将同一头文件（如 `IQmathLib.h`）或同一关联宏引起的大批问题聚合成组，支持点击 **“一键勾整组（N 项）”** 集中批处理。
- **E1 不确定位置定位**：存在受宏展开或 TI 内建桩化影响的位置时，展示“不确定位置列表”，点击行号直接打开源码并高亮对应行，点“回到原记录”即可返回。
- **在 VS Code 中打开**：可在软件设置中配置本机已安装的编辑器 `.exe` 路径（仅允许本地已存在 `.exe`，拒绝网络 UNC 路径及 `cmd.exe`/`powershell.exe` 等系统命令宿主）。
- **复核与修复副本**：提交正式复核会追加审计事件，不改写原始诊断；有修复建议时可先预览再生成独立修复副本，整改后导入新副本复查。

## 📊 7. 历史任务与外部只读对比（U15）

在“检查任务”页：
- 顶部提供 **“已保存工程”** 入口，可随时切换此前导入过的工程。
- 选中本地历史任务可使用“比较 / 累计任务”，区分新增、仍存在、本次未再发现、待关联与未检查范围。
- **外部历史任务只读对比**：点击“加载外部历史任务文件（只读）”，通过原生文件对话框选择任意历史版本（如 V1.4 / V1.5 / V1.6）或备份目录中的 `run_*.json`，与当前任务只读对比。程序会清晰标出“外部任务只读对比（未写入本地任务库）”及引擎版本/指纹差异提示，绝不写入本地 `runs/`。

## 📄 8. 结果总览、受阻排行（E3）与导出报告

进入“结果总览”：
- **0 门卫弹窗直进**：取消进入结果页前的拦截弹窗，改为页顶展示琥珀色审计进度提醒横幅（`.results-audit-banner`），明确提示当前待复核数量与“立即前往问题复核”快捷入口。
- 页面展示 **E3“受阻原因排行（前 10 项）”** 卡片（排行、受阻原因、影响规则数、涉及文件数、处理建议）；点击任意项的“筛选受阻规则”按钮即可一键筛出对应受阻规则。
- 规则明细范围列同步标注 **G2 仅文本检查头文件数**（如 `含仅文本检查头文件 14 个（语法类未检查）`）。
- 可选定外部“报告目录”或直接保存到内置目录，点击 **“导出 HTML”“导出 PDF”或“导出 Excel”**，等待提示“报告与证据包已生成并保存”。
- 每次导出生成对应主报告与证据包 `NormCheck_Evidence_<export_id>.zip`（内含 `records/run.json`、`records/report-model.json`、`ledgers/*.tsv`），不生成冗余 `report-data.json`。第二节完整记录缺失包含目录确认与告警；第八节（及 Excel `当前意见` 页签）仅列出已提交的正式复核意见。

## 🚪 9. 退出程序

点击顶部“退出程序”或窗口右上角 `×`：
1. **无未提交编辑且无运行中任务**：不弹窗，直接保存状态并干净退出。
2. **有未提交编辑（草稿）**：弹出简洁双按钮对话框“是否保存当前编辑内容并退出？”：
   - **保存草稿并退出**：落盘草稿后退出，下次打开可在“软件概览 → 查看本地草稿”恢复；
   - **不保存并退出**：回滚放弃本次未提交草稿后退出，下次启动不再残留；
   - 点击右上角 `×` 或按 `Esc` 可取消退出，继续留在当前页面。
3. **有运行中任务**：弹出独立提示，可选择 **“继续运行”** 留在任务页，或 **“停止任务并退出”** 停止任务并保存已有结果后退出。

## 🧭 10. 常见情况与处理方向

| 现象 | 先检查什么 |
| --- | --- |
| 首页没有“确认此配置”或按钮灰色 | 检查是否尚未选择构建配置（多配置工程下软件不自动替用户选 Debug/Release）；选定配置后如有错误会列出具体原因。 |
| 切到 Release 后提示“一键迁移 N 项路径并确认” | 工程保存了旧电脑的包含目录绝对路径；直接点主按钮一键按当前工程根路径替换并确认，或点“完整配置”手动调整。 |
| 想缩小检查范围到单个目录或 `.c` 文件 | 首页默认已纳入全工程，可点击 **“选择代码 ▾”** 重新选文件夹或多选 C 文件。 |
| “一键复查”没有直接开始而是弹出差异清单 | 配置、规则版本、孤立头清单、外部证据或命名约定相对原任务发生了变化，按差异提示核对后再启动，确保审查基线可追溯。 |
| 提示“路径过长”或日志告警超过 125 字符 | 自定义 `--data-dir` 过长；改用较短目录或直接使用默认目录 `%LOCALAPPDATA%/NormCheck/v1.7`。 |
| 设置编辑器路径被拒绝 | 仅接受本机已存在的 `.exe` 文件，不支持 UNC 网络路径、脚本或系统命令宿主。 |
| 导出目录里找不到 `report-data.json` | V1.6 起已移除冗余落盘；同一份冻结任务 JSON 位于同目录 `NormCheck_Evidence_<export_id>.zip` 内的 `records/run.json`。 |
| 第八节或 `当前意见` 页签为空 | 正常现象：第八节仅渲染已提交的正式复核意见；全部待复核问题见第五节台账与证据包 `ledgers/*.tsv`。 |
| 指向 V1.6 或更早数据目录启动被拒 | V1.6 及更早目录受只读保护；请使用默认 `v1.7` 或指定新目录。跨版本对比请用“检查任务”页的外部只读对比入口。 |

## 📌 11. 使用与验收边界

本说明对应 NormCheck V1.7.0。打包版 `NormCheck.exe` 已完成依赖自检、WebView2/.NET 探针、无界面冒烟及 `ECB_MIRROR` 端到端冒烟与 HTML/PDF/XLSX 导出验证；实测数据与验收项见《交付说明_V1.7.0.md》和《用户验收清单_V1.7.0.md》。再次强调：**本工具辅助人工审查，不作为审定证据，结论由人工复核签字。**


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.6.0_20261118\使用说明_V1.6.0.md ==========
mtime=2026-11-19 14:35 size=20.1KB
# NormCheck 编码标准审查工具 V1.6.0 使用说明

适用版本：V1.6.0 独立桌面版。请同时阅读发布包内的《交付说明_V1.6.0.md》和《启动说明.md》。

本说明按 V1.6.0 的实际界面与行为编写（源码归档中保留历史版本说明，独立发布包仅随包提供 V1.6.0 文档）。

## 🎯 0. 产品定位（请先读）

**本工具用于辅助人工审查，不作为审定证据；结论由人工复核签字。**

- 工具给出的“发现问题”“待人工核实”“限定范围满足”“受阻”等状态，都是对本次范围、本次配置、本次规则的机器判断，帮助审查人员找位置、排优先级、留记录。
- 它不能替代目标硬件验证、目标编译与链接、组织规定的审批流程，也不能证明软件整体符合编码标准。
- 报告里的结论需要审查人员逐项复核后签字；复核记录、偏离批准和证据由人填写。
- “限定范围满足”只表示：在报告写明的文件范围、配置和规则前提下没有发现问题，它不是“合格”。

## 🆕 0.1 V1.6.0 的主要变化（普通用户视角）

| 方面 | 变化 |
| --- | --- |
| 首页简化为五步引导 | 首页采用“① 选择工程 → ② 确认配置 → ③ 选择代码 → ④ 选择规则 → ⑤ 检查与复核”五步流程条，去掉手输路径、产品版本输入框和首页历史下拉，主路径清晰明了。 |
| 更简洁可靠的退出流程 | 无未提交编辑且无运行任务时直接退出；有未提交编辑时弹出简洁双按钮“不保存并退出 / 保存草稿并退出”；运行中任务单独提示“继续运行 / 停止任务并退出”；彻底消除超长目录或异常状态下的退出卡死。 |
| 报告大幅瘦身、PDF/Excel 稳定可用 | 不再额外落盘约 440 MB 的冗余 `report-data.json`（完整冻结记录统一保存在同目录证据包 ZIP 的 `records/run.json`）；第八节仅渲染已提交的正式复核意见。ECB 全量任务 HTML 从 ~50 MB 降至 ~16.4 MB（约 16 秒），PDF 仅 ~379 KB（49 页，约 19 秒），彻底消除 PDF 假死隐患。 |
| 前端闭环视图补齐 | 复核页新增 **E1“不确定位置列表”**并支持点击行号直接定位高亮源码；结果总览新增 **E3“受阻原因排行”**卡片并支持一键筛选受阻规则；首页与结果页同步明示 **G2 仅文本检查头文件**数量。 |
| 跨版本只读对比（U15） | “检查任务”页支持“加载外部历史任务文件（只读）”，可直接选取 V1.4/V1.5 的 `run_*.json` 与当前任务对比而不写入本地 `runs/`，同时避免旧任务文件锁死当前数据目录。 |
| 检测器与边界精度提升 | 修复 `SQS_378` 单选崩溃、`resolve_decl` 跨头文件行号比较错误（波及 26 条规则）、C `enum` 常量类型误报、TI 汇编第 1 列 `*` 注释、`SQS_069` `for (;;)` 死结、`SQS_165` `bool` 误报、`SQS_181/182/234` 误报及 `SQS_090/092` 漏检；补齐 E2 配置模式续行阻断与 `phase_notes` 落盘、E4 `__va_argref` 保守提示、G2 全部 AST 规则未检查记录。 |
| 版本与数据隔离 | 版本号升为 `1.6.0`，默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.6`，V1.5 及更早数据目录均纳入只读保护。 |

## ⚠️ 0.2 已知限制（请在使用和引用结果时说明）

1. **未参与构建的头文件只做文本类检查。** 没有被当前构建配置中任何 `.c` 文件包含的头文件（ECB 工程里有 14 个：9 个 `DSP2833x_*` 头文件，以及 `IQmathLib.h`、`RS485Sim.h`、`SFO.h`、`SFO_V5.h`、`macro_libmathext.h`）缺乏语法上下文。对这些文件：不依赖语法的规则（命名、词法间距、注释、宏名长度等）照常检查并保留全部发现；依赖语法树的规则（含 `STRUCTURAL_TEXT_B` 14 条、`SQS_108`、`SQS_378` 等）记为“未检查（未参与当前构建，仅做文本类检查）”，既不算通过，也不阻断。一旦这些头文件被构建包含，下次检查会自动按完整检查处理。
2. **“限定范围满足”的范围。** 报告里这类结论的范围不含上述仅文本检查头文件的语法类判定；规则说明、结果总览和报告范围列均会写明“未做语法检查的仅文本检查头文件 N 个”。其中标注为“空成立”的情况只表示范围内没有这类写法，不表示做过相应的合规验证。
3. **SQS_162 位域类型保持严格读法。** 规则要求位域显式写 `unsigned int` 或 `signed int`；`Uint16` 之类 typedef 别名不算显式写出。发现信息里会附加固定说明，是否按组织约定豁免由人工判断。
4. **自定义 `--data-dir` 路径不要过长。** 虽然 V1.6 已大幅缩短内部草稿与临时路径长度，但在未启用 Windows 长路径策略的电脑上，仍建议将自定义 `--data-dir` 控制在 **125 个字符以内**（超出时启动日志会给出中文告警）。使用默认目录 `%LOCALAPPDATA%/NormCheck/v1.6` 没有此问题。
5. **报告体积与产物位置。** 对 ECB 工程全量 388 条规则（26,143 条发现、0 条正式复核意见）：
   - **HTML 主报告**：约 **16.4 MB**（导出约 **16 秒**）；
   - **PDF 主报告**：约 **379 KB**、49 页（导出约 **19 秒**）；
   - **Excel（XLSX）主报告**：约 **2.25 MB**、12 个工作表（导出约 **33 秒**）；
   - **证据包 ZIP**（`NormCheck_Evidence_<export_id>.zip`）：约 **12.8 MB**，内含完整冻结原始记录 `records/run.json`、`records/report-model.json` 及全部明细台账 `ledgers/*.tsv`。
   - 导出目录不再额外生成约 440 MB 的 `report-data.json`。第八节“逐项建议与当前正式意见”仅渲染已提交的正式复核意见。
6. 其他边界沿用标准原则：不代替目标硬件验证；需要人工材料或外部证据的规则保持“待人工核实/受阻”。

首次使用按首页五步顺序操作：**① 选择工程 → ② 确认配置 → ③ 选择代码（含未参与构建头文件处理）→ ④ 选择规则与补充证据 → ⑤ 运行检查、复核问题并导出报告**。

## 🖥️ 1. 打开软件与保存位置

1. 双击发布包内的 `NormCheck.exe`，等待独立窗口打开。正常使用不需要命令行，也不需要安装 Python 或 Node.js。
2. 首次启动会解压内嵌运行文件，可能略慢。请勿反复双击；同一数据目录已有运行实例时，再次启动会自动唤回原窗口。
3. 若提示缺少 WebView2 或 .NET 运行库，按发布包内 `prerequisites/运行库安装说明.md` 处理。检查器不会静默安装运行库，也不会自动改用外部浏览器运行主界面。
4. 运行库要求、离线部署、数据位置、启动日志和回退方式，见同目录 [启动说明.md](启动说明.md)。

默认工作数据保存在 `%LOCALAPPDATA%/NormCheck/v1.6`，包含工程记录、代码快照、历史任务、正式复核记录、本地草稿和报告。本版独立保存：V1.5 及更早版本（`v1.2`、`v1.3`、`v1.4`、`v1.5` 及 `ECBChecker`）的数据目录只读保护，本版不会写入、迁移或混入旧任务；用 `--data-dir` 指向旧版目录会被拒绝。

左侧底部“界面主题”可切换“白天”“黑夜”或“跟随系统”。普通检查在本地进行；与目标相关的语义检查仍需本机可用且匹配的目标编译器、头文件和实际工程配置。

## 📁 2. 第 ① 步：选择工程

在“工作首页”点击 **“选择工程目录”**（已有工程时原位变为 **“更换工程”**），通过 Windows 原生文件夹窗口选中工程根目录。

- 取消原生选择窗口会保留当前工程不变。
- 导入后首页只读展示工程名称、实际路径、代码快照与版本控制修订信息（例如 `代码修订：SVN r336` 或 Git 修订与工作区改动状态）；首页不再要求手工填写“产品版本”输入框。
- 如需切换之前导入过的工程，可在“检查任务”页的 **“已保存工程”** 列表中打开。
- 导入和检查只读采集快照，绝不改写原工程。

## ⚙️ 3. 第 ② 步：识别与确认配置

导入工程后，首页右侧显示简洁配置卡；点击“完整配置”可打开完整工程配置窗口逐项核对与调整。

**重要：软件不会自动替用户选择 Debug 或 Release。** 当工程包含多个构建配置且尚未选择时，首页与配置窗口明确显示：
- **工程声明的平台**：例如 `TMS320F28335`（仅来自 `.ccsproject` / `.cproject` 工程文件声明，尚未经编译器核验）；
- **构建配置**：显示 **“构建配置待选择”**。

请主动在下拉框中选择本次审查对应的构建配置（如 `Debug` 或 `Release`）并点击“重新读取所选配置”，软件随后才会调用本机工具链校验并取得经核验的目标数据模型。各配置声明的平台不一致时会逐项列出，须先选定配置。切换配置会撤销原配置确认。没有可识别工程配置时，按受限独立源码展示需要补充的内容，不假定为完整目标工程。

| 配置项 | 用途与核对要点 |
| --- | --- |
| 构建配置 | 决定采用哪组工程声明、头文件目录和宏定义。Debug 与 Release 可能走不同代码分支。 |
| 目标平台 | 说明面向的处理器系列；整数位宽与浮点模型由工具链探针实际核验，不按主机平台臆测。 |
| 编译器与版本（只读） | 显示实际读取的本机编译器版本（如 `TI C2000 18.1.4`），供核对工程声明。 |
| 编译器程序路径 | 指向实际用于校验与预处理的编译器程序（当前 TI C2000 使用 `cl2000.exe`）。 |
| 语言模式 | 当前 TI 适配支持 C89/C90 和 C99；未识别时须核对后选择。 |
| 头文件搜索目录 | 按填写顺序查找头文件，每行一个目录；目录存在不代表版本正确，须核对用途。 |
| 预定义宏 | 影响条件编译分支和宏展开；每行 `NAME` 或 `NAME=VALUE`。 |

### 目标数据模型（只读）与修改校验

- 只有工具链探针实际核验通过后，才列出 `char`、`int`、`long`、`long long` 的位宽与上下界；未核验时明确标为“未核验”。
- 修改任意可编辑配置后，原确认立即失效；如将值改回与原配置一致，软件会自动消除脏状态提示。修改后须先点击“保存修改并校验”，再确认配置。
- 点击“查看识别依据”可核对来源、原始声明、目录存在状态与文件指纹。

### 人工确认旧路径修复建议

当工程保存了旧电脑上的失效绝对路径时，配置窗口顶部会提示“可按根路径一键迁移 N 项”，点击“查看路径修复”展开对应区块：
1. 对照“原根路径 → 新根路径”及每一项“原路径 → 建议路径”。
2. 可逐项点击“采用此路径并校验”，或先“预览迁移”再“按根路径整体迁移”（只替换新位置存在的项，保持原搜索顺序）。
3. 路径建议不会自动采用，核对目录数量（如“包含目录 12 个，其中 12 个存在”）后再确认配置。

**开始检查前缺失包含目录提醒**：若仍有包含目录不存在，点击“开始检查”时会弹出提醒，默认选项为“先修复路径”；若人工选择“仍然开始”，本次确认会记录在任务与主报告第二节中，相关缺头文件规则会报中文原因并受阻。

确认核对无误后，勾选确认项并点击 **“确认配置”**，五步流程条步进至第 ③ 步。

## 📂 4. 第 ③ 步：选择代码范围与未参与构建头文件

配置确认后，点击首页 **“选择代码 ▾”** 菜单：
- **选择文件夹（含子文件夹）**：通过 Windows 原生文件夹选择器选定目录范围；
- **选择 C 文件（支持多选）**：通过 Windows 原生文件选择器（默认过滤 `C/H 源码 (*.c;*.h)`，可切换全部支持源码）选取指定文件；
- **查看当前代码与上下文清单**：查看本次检查文件、仅上下文文件（如自动生成代码目录 `SRC/KCG_Code`）及仅文本检查头文件明细。

取消原生选择窗口会保留当前范围不变。当所选范围内存在**未参与当前构建的头文件**（未被当前配置中任何 `.c` 文件包含）时，会弹出确认窗口供逐项三选一：

| 选择 | 含义 |
| --- | --- |
| 仅文本检查（预选，建议） | 不依赖语法的规则照常检查并保留全部发现；依赖语法树的规则对这些文件记为“未检查”，不算通过也不阻断。 |
| 排除（不检查） | 完全不检查，报告列出清单并写明“未检查，不是通过”。 |
| 完整检查（语法类将受阻） | 依赖语法树的规则会因缺少语法上下文而受阻。 |

点击“保存并确认代码范围”后，首页范围卡片与底部摘要会清晰标注仅文本检查头文件数量（如 `14 个未参与当前构建的头文件仅做文本检查`），若后续将某头文件从“仅文本检查”改回“完整检查”，系统会自动清除旧标记并更新 `scope_hash`/`source_hash`。此时底部唯一主按钮 **“下一步：选择规则 →”** 启用。

## 📚 5. 第 ④ 步：选择规则与补充证据

点击“下一步：选择规则 →”进入“规则选择”页：
1. “全选全部规则”清除筛选并选中当前标准全部 388 条规则。
2. 切换语言、章节、小标题、等级、判据分类或执行能力会按当前筛选条件替换已选范围；左侧树勾选整组会替换或移除该组；单条复选框微调单条规则。
3. **关键词搜索仅定位列表，不改已选范围**；如需以搜索结果作为范围，点击“以当前列表替换”。
4. 核对“范围筛选 / 列表显示 / 已选”计数后，点击“确认检查范围”。

可“保存检查方案”以便复用；加载方案时须重新解析并人工确认。对于需要人工外部证据的规则，可在规则详情或检查任务中点击“填写本条检查证据”，按条填写审核人、来源编号、可冻结正文与结论并保存核验。

## ▶️ 6. 第 ⑤ 步：运行检查、复核问题与整改副本

### 运行检查与任务控制
- 在“检查任务”页点击“开始检查”（可先运行“运行前检查”）。启动时会重新采集源码并核对已确认基线；任务创建后自动展示实时阶段与已返回规则数，不生成假进度。
- 运行中支持**暂停检查**、**取消检查**，已暂停或标记可恢复的任务支持**继续检查**（使用原快照与原配置，不允许跨引擎版本或变更基线混合续跑）。

### 问题复核与 E1 不确定位置定位
进入“问题复核”，可按状态、目录、小标题、等级筛选并排序：

| 结果 | 阅读方式 |
| --- | --- |
| 发现问题 | 存在规则判据对应的诊断，仍需结合代码与证据人工复核。 |
| 待人工核实 / 候选诊断 | 需人工核对（含宏展开或 TI 内建桩化引起的不确定位置），不应直接视作已确认违规。 |
| 限定范围满足 | 仅在记录写明的范围、前提与完成度内满足；不含仅文本检查头文件的语法判定。 |
| 受阻 | 缺少前提或外部证据，没有发现不代表满足。 |
| 不适用 / 未执行 | 有明确不适用依据或未形成完整执行结论。 |

- **E1 不确定位置列表**：当规则存在受宏展开或 TI 内建桩化影响的位置时，复核页展示“不确定位置列表”（文件、行号按钮、关联宏、原因）；点击行号按钮（如 `第 230 行`）直接在代码区打开对应文件并高亮目标行，点“回到原记录”即可返回。
- **在 VS Code 中打开**：可在软件设置中配置本机已安装的编辑器 `.exe` 路径（出于本机安全策略，仅允许本地已存在 `.exe`，拒绝网络 UNC 路径及 `cmd.exe`/`powershell.exe` 等系统命令宿主）。
- **复核与修复副本**：提交正式复核会追加审计事件，不改写原始诊断；有修复建议时可先预览再生成独立修复副本，整改后导入新副本复查。

## 📊 7. 历史任务与外部只读对比（U15）

在“检查任务”页：
- 顶部提供 **“已保存工程”** 入口，可随时切换此前导入过的工程。
- 选中本地历史任务可使用“比较 / 累计任务”，区分新增、仍存在、本次未再发现、待关联与未检查范围。
- **外部历史任务只读对比**：点击“加载外部历史任务文件（只读）”，通过原生文件对话框选择任意历史版本（如 V1.4/V1.5）或备份目录中的 `run_*.json`，与当前任务只读对比。程序会清晰标出“外部任务只读对比（未写入本地任务库）”及引擎版本/指纹差异提示，绝不写入本地 `runs/`。

## 📄 8. 结果总览、受阻排行（E3）与导出报告

进入“结果总览”：
- 页面顶部展示 **E3“受阻原因排行（前 10 项）”** 卡片（排行、受阻原因、影响规则数、涉及文件数、处理建议）；点击任意项的“筛选受阻规则”按钮即可一键筛出对应受阻规则。
- 规则明细范围列同步标注 **G2 仅文本检查头文件数**（如 `含仅文本检查头文件 14 个（语法类未检查）`）。
- 可选定外部“报告目录”或直接保存到内置目录，点击 **“导出 HTML”“导出 PDF”或“导出 Excel”**，等待提示“报告与证据包已生成并保存”。
- 每次导出生成对应主报告与证据包 `NormCheck_Evidence_<export_id>.zip`（内含 `records/run.json`、`records/report-model.json`、`ledgers/*.tsv`），不再生成冗余 `report-data.json`。第二节完整记录缺失包含目录确认与告警；第八节（及 Excel `当前意见` 页签）仅列出已提交的正式复核意见。

## 🚪 9. 退出程序

点击顶部“退出程序”或窗口右上角 `×`：
1. **无未提交编辑且无运行中任务**：不弹窗，直接保存状态并干净退出。
2. **有未提交编辑（草稿）**：弹出简洁双按钮对话框“是否保存当前编辑内容并退出？”：
   - **保存草稿并退出**：落盘草稿后退出，下次打开可在侧栏“本地草稿”恢复；
   - **不保存并退出**：回滚放弃本次未提交草稿后退出，下次启动不再残留；
   - 点击右上角 `×` 或按 `Esc` 可取消退出，继续留在当前页面。
3. **有运行中任务**：弹出独立提示，可选择 **“继续运行”** 留在任务页，或 **“停止任务并退出”** 停止任务并保存已有结果后退出。

## 🧭 10. 常见情况与处理方向

| 现象 | 先检查什么 |
| --- | --- |
| “下一步：选择规则 →”或“开始检查”为灰色 | 检查首页五步流程条：是否已选择构建配置并完成配置确认、是否已确认代码范围（含孤立头文件处理）、是否已确认规则范围。 |
| 显示“构建配置待选择” | 多配置工程下软件不自动替用户选 Debug/Release；请在配置下拉框手动选择并重新读取配置。 |
| 提示“路径过长”或日志告警超过 125 字符 | 自定义 `--data-dir` 过长；改用较短目录或直接使用默认目录 `%LOCALAPPDATA%/NormCheck/v1.6`。 |
| 设置编辑器路径被拒绝 | 仅接受本机已存在的 `.exe` 文件，不支持 UNC 网络路径、脚本或系统命令宿主。 |
| 导出目录里找不到 `report-data.json` | V1.6 起已移除冗余 440 MB 落盘；同一份冻结任务 JSON 位于同目录 `NormCheck_Evidence_<export_id>.zip` 内的 `records/run.json`。 |
| 第八节或 `当前意见` 页签为空 | 正常现象：V1.6 第八节仅渲染已提交的正式复核意见；全部待复核问题见第五节台账与证据包 `ledgers/*.tsv`。 |
| 指向 V1.5 数据目录启动被拒 | V1.5 及更早目录受只读保护；请使用默认 `v1.6` 或指定新目录。跨版本对比请用“检查任务”页的外部只读对比入口。 |

## 📌 11. 使用与验收边界

本说明对应 NormCheck V1.6.0。打包版 `NormCheck.exe` 已完成依赖自检、WebView2/.NET 探针、无界面冒烟及 `ECB_MIRROR` 端到端 HTML/PDF/XLSX 导出验证；实测数据与验收项见《交付说明_V1.6.0.md》和《用户验收清单_V1.6.0.md》。再次强调：**本工具辅助人工审查，不作为审定证据，结论由人工复核签字。**


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.5.0_20261106\使用说明_V1.5.0.md ==========
mtime=2026-11-12 13:56 size=29.8KB
# NormCheck 编码标准审查工具 V1.5.0 使用说明

适用版本：V1.5.0 独立桌面版。请同时阅读交付包中的《交付说明_V1.5.0.md》。

本说明以 V1.2 使用说明为底稿，按 V1.5.0 的实际行为更新。旧版说明保留在 `使用说明_V1.2.0.md`、`使用说明_V1.1.0.md` 和 `docs/使用说明_V1.0.0.md`。

## 🎯 0. 产品定位（请先读）

**本工具用于辅助人工审查，不作为审定证据；结论由人工复核签字。**

- 工具给出的“发现问题”“待人工核实”“限定范围满足”“受阻”等状态，都是对本次范围、本次配置、本次规则的机器判断，帮助审查人员找位置、排优先级、留记录。
- 它不能替代目标硬件验证、目标编译与链接、组织规定的审批流程，也不能证明软件整体符合编码标准。
- 报告里的结论需要审查人员逐项复核后签字；复核记录、偏离批准和证据由人填写。
- “限定范围满足”只表示：在报告写明的文件范围、配置和规则前提下没有发现问题。它不是“合格”。

## 🆕 0.1 V1.5 的主要变化（普通用户视角）

| 方面 | 变化 |
| --- | --- |
| 更少的误受阻 | 宏展开、三字符序列、续行符、TI 编译器专用写法等情况，原来会让整条规则或整个文件“受阻”；现在只把受影响的行降为“待人工核实”，其余位置照常判定。 |
| 更少的误报 | 修正了几类会误报的情况：结构体/联合体/枚举声明被当成“缺少类型”、注释被当成分号前空格、同一头文件在不同源文件里空行数不同被当成“展开不一致”等。 |
| 受阻原因看得懂 | 受阻规则会写明真实原因（例如“头文件未被任何源文件包含”“缺少头文件”），报告有“受阻原因排行”。 |
| 旧路径迁移 | 工程里保存了旧电脑上的绝对路径时，可以“按根路径整体迁移”并预览；开始检查前如果仍有不存在的包含目录会提醒。 |
| 工程声明的平台 | 首次导入、尚未选择构建配置时，显示“工程声明的平台”（来自工程文件，未经编译器核验），不再误称“独立源码”。 |
| 未参与构建的头文件 | 新增“仅文本检查”处理：不被任何源文件包含的头文件，不依赖语法的规则照常检查，需要语法的规则记为“未检查”。 |
| 位域规则 SQS_162 | 判据不变；对 `Uint16` 这类别名位域，发现信息里增加固定说明。 |
| 界面与错误提示 | 修复若干界面缺陷；无效路径、数据目录过长等情况给出中文原因。 |
| 版本与数据目录 | 版本号 1.5.0；默认数据目录改为 `%LOCALAPPDATA%/NormCheck/v1.5`，不改写 V1.4 及更早的数据。 |

## ⚠️ 0.2 已知限制（请在使用和引用结果时说明）

1. **未参与构建的头文件只做文本类检查。** 没有被当前构建配置中任何 `.c`/汇编文件包含的头文件（ECB 工程里有 14 个：9 个 `DSP2833x_*` 头文件，以及 `IQmathLib.h`、`RS485Sim.h`、`SFO.h`、`SFO_V5.h`、`macro_libmathext.h`），没有语法上下文。对这些文件：不依赖语法的规则（命名、空格、注释、宏名长度等）照常检查并保留全部发现；需要语法树的规则记为“未检查（未参与当前构建，仅做文本类检查）”，既不算通过，也不阻断。因此这些头文件里的寄存器结构体、位域、联合体等语法类构造，本版没有被语法类规则检查。以后只要这些头文件被构建包含，下次检查会自动按完整检查处理。
2. **“限定范围满足”的范围。** 报告里这类结论的范围不含上述头文件的语法类检查；规则说明和范围列会写明“未做语法检查的仅文本检查头文件 N 个”。其中标注为“空成立”的情况（例如工程里根本没有 `goto`、`register`）只表示范围内没有这类写法，不表示做过相应的合规验证。
3. **SQS_162 位域类型保持严格读法。** 规则要求位域显式写 `unsigned int` 或 `signed int`；`Uint16` 之类 typedef 别名不算显式写出。ECB 工程中有 577 处这样的发现，全部在 `DSP2833x_*` 头文件。发现信息里会说明“位域类型为 typedef 别名（如 Uint16），本条要求显式写出 unsigned int 或 signed int”，是否按组织约定豁免由人工判断。
4. **数据目录路径不要太长。** 目标数据模型探测需要把 TI 头文件复制到数据目录，草稿文件名也较长；数据目录路径过长（约 140 个字符以上）时探测或草稿会失败，页面会提示“路径过长”。使用默认位置 `%LOCALAPPDATA%/NormCheck/v1.5` 没有这个问题；用 `--data-dir` 指定目录时请选短路径。
5. **报告体积和导出时间。** 对 ECB 工程这样的规模（388 条规则、约 2 万条发现），HTML 报告约 50 MB，伴随的 `report-data.json` 约 440 MB，导出约需 2 分钟；请预留磁盘空间，导出时耐心等待“报告已保存”。
6. 其他限制沿用 V1.2 说明末节：不代替目标硬件验证；需要人工材料或外部证据的规则保持“待人工核实/受阻”。

首次使用可按这条顺序操作：**打开软件 → 导入工程 → 核对版本和配置 → 确认工程、标准与配置 → 选择代码范围（含未参与构建的头文件）→ 选择规则和补充证据 → 开始检查 → 复核问题 → 保存报告**。

## 🖥️ 1. 打开软件与保存位置

1. 双击交付包内的 `NormCheck.exe`，等待独立窗口打开。正常使用不需要打开命令行，也不需要安装 Python 或 Node.js。
2. 首次启动会解压内部文件，可能比后续启动慢。不要反复双击；同一工作空间已有实例时，再次启动会尝试唤回原窗口。
3. 若提示缺少 WebView2 或 .NET 运行库，按交付包中的运行库安装说明处理。检查器不会静默安装运行库，也不会自动改用外部浏览器运行主界面。
4. 运行库要求、离线安装、数据位置、启动日志和部署限制，见 [独立桌面版部署与启动说明](docs/packaging.md)。发布包对应文件名为 `启动说明.md`。

默认工作数据保存在 `%LOCALAPPDATA%/NormCheck/v1.5`，包括工程记录、代码快照、历史任务、复核记录和报告。本版独立保存：V1.4 及更早版本的数据目录只读保护，本版不会写入、迁移或混入旧任务，也不会沿用旧配置确认。用 `--data-dir` 指定目录时，指向旧版数据目录会被拒绝。

左侧底部“界面主题”可切换“白天”“黑夜”或“跟随系统”。输入框、下拉框和多行文本区使用同色系但与卡片区分的填充底色；只读与禁用状态仍可辨认。

普通检查在本地进行。与目标有关的语义检查仍需要可用且匹配的目标编译器、头文件和实际工程配置；这些项目材料不会因为软件已经打包为 EXE 就自动具备。

## 📁 2. 导入目录或指定文件

在“工作首页”的“1 · 工程与代码基线”中选择一种方式：

| 入口 | 操作方式 |
| --- | --- |
| 选择本地目录 | 在系统选择窗口中选中工程目录。 |
| 选择代码文件 | 在系统选择窗口中选择需要检查的代码文件；可多选。 |
| 读取路径 | 在“工程目录或文件绝对路径”中填写路径，再点击“读取路径”。 |

取消系统选择窗口会保留当前工程。正在导入时，请等待“工程已读取并识别配置”的提示后再操作。

导入后先核对以下内容：

1. 工程名称和实际路径是否正确。
2. “待检查文件”数量是否符合本次范围。
3. 点击“查看文件范围”，分清“待检查”和“仅上下文”的文件。上下文文件用于解释代码关系，不等于已经逐条检查。
4. 核对代码快照、采集时间及输入指纹。重新采集工程会重新读取文件并撤销已有确认。

导入和检查不会改写原工程。需要人工整改时，先复制工程，再修改和检查新副本。不要把检查器保存的历史快照误当成正在编辑的工作目录。

## 🏷️ 3. 核对产品版本与工作区状态

“产品版本”会尝试从当前 Git/SVN 工作区修订信息自动填写，也允许填写自己的发布名称。界面分别保存并展示：

- **检测版本**：软件实际取得的版本控制修订信息。
- **用户产品版本**：本次工程使用的产品或发布名称。
- **产品版本来源**：自动读取、仅取得本地基线修订，或人工填写。
- **工作区状态**：是否发现本地修改，或者当前无法确认。

如果只能读取本地版本元数据，界面可能有修订号，但修改状态仍未核验。**“未知”或“未核验”不能当成“没有修改”。** 没有识别到修订时，产品版本可留待人工填写，不会虚构版本号。

人工修改产品版本后，代码范围确认立即失效。核对后点击“确认工程、标准与配置”保存；输入框中改过文字并不代表已经保存。重新导入其他工程时，软件不会把上一工程自动读出的版本当作新工程的人工版本。

## ⚙️ 4. 核对 Debug / Release 与每项配置

导入后，“2 · 识别与确认配置”会读取工程中可识别的构建配置，并尝试校验本机工具链。存在可识别的 Debug 时会优先采用它；不应因此认定 Debug 就是本次需要检查的配置。请主动核对下拉框，按实际用途选择 Debug、Release 或其他已经识别的配置。

切换配置会重新读取相关值，并撤销原配置确认。没有可识别工程配置时，按独立源码检查展示需要补充的内容，不会自动假定为完整目标工程。

工程有多个构建配置而你还没选择时，首页和配置窗口显示“工程声明的平台：……”：这是工程文件（`.ccsproject`、`.cproject`）的声明，构建配置显示“构建配置待选择”，尚未由编译器核验为目标模型。各配置声明的平台不一致时会逐项列出，并要求先选择配置；软件不会自动选 Debug 或 Release。选定配置并重新读取后，才取得经编译器核验的目标模型。

| 配置项 | 用途与核对要点 |
| --- | --- |
| 构建配置 | 决定本次采用哪组工程声明、包含目录和宏。Debug 与 Release 可能使用不同代码分支。 |
| 目标平台 | 说明代码面向的处理器系列。目标名称本身不能证明整数宽度、字节宽度或浮点模型；相关模型由工具链核验。 |
| 编译器与版本（读取结果） | 显示实际读取的本机编译器版本，供核对工程声明。此项只读。 |
| 编译器程序路径 | 指向实际用于校验和预处理的编译器程序。目前目标适配使用 TI C2000 的 `cl2000.exe`。 |
| 语言模式 | 决定采用的 C 语法模式。当前 TI 适配支持 C89/C90 和 C99；未识别时需要核对后选择。 |
| 头文件搜索目录 | 按填写顺序查找头文件。目录存在不代表内容和版本一定正确，还要核对用途；每行一个目录。 |
| 预定义宏 | 影响条件编译分支和宏展开。每行一个，填写 `NAME` 或 `NAME=VALUE`；只写 `NAME` 时按值 `1` 处理。 |

每项均提供中文用途和简短摘要，例如“包含目录 11 个，其中 11 个存在”。点击“查看识别依据”可查看上次识别的来源、原始声明、逐项目录状态，以及适用时的实际编译器版本与文件指纹。

### 目标数据模型只读摘要

配置区还显示“目标数据模型（只读）”。只有实际取得并核验工具链探针时，才列出 `char`、`int`、`long`、`long long` 的位宽；不会按常见电脑默认填入 8 位、32 位或 64 位。

“查看详细范围与来源”提供各整数类型的位宽、最小值、最大值、普通 `char` 的符号性、探针工具链版本和来源。该区域只读，不允许人工填写“已核验”标记。未取得模型时明确显示“未核验”，相关整数语义检查受限。

修改配置后，这里会立即标为“待重新核验”；保留的数值属于上次探针结果。保存并校验后，再确认当前配置。若某个范围未提供可精确显示的值，软件会明确标出，不显示经过四舍五入的巨大整数。

### 修改、冲突与未识别项

- 修改任何可编辑配置后，该项立即显示“待保存，需重新校验”；原确认失效。先点击“保存修改并校验”，再阅读返回的结果。
- “查看识别依据”保留的是上次识别记录。编辑后尚未重新保存时，不要把旧记录当作新输入已验证。
- 工具链版本不一致、目标声明冲突、配置不存在或不支持的语言模式等明确异常，需要先处理，才能确认配置。
- 缺少编译器、尚未确认目标或部分解析条件不足时，程序可能保留有限检查能力。相关语义检查会保留为受阻或未完成；不能把能够启动任务理解为所有目标条件都已满足。
- “重新读取工程配置”会重新采用工程声明进行识别。此前的人工覆盖需要重新核对；不要把它当作单纯刷新页面。

规则规定的固定阈值沿用标准。首页不提供通用阈值 JSON 或通用证据 JSON 输入。

## 🛠️ 5. 人工确认旧路径修复建议

若工程中保存了失效的旧路径（例如旧电脑上的 `D:\...\工程名\INCLUDE`），而软件在新位置找到了同名目录，会显示“可能的路径修复”。配置窗口顶部也会出现一行提示“可按根路径一键迁移 N 项”，点“查看路径修复”会展开并定位到该区块。

1. 对照“原根路径”“新根路径”，以及每一项“原路径→建议路径”和建议原因。
2. 确认建议目录确实对应相同用途、正确工具链或正确头文件版本。
3. 逐项采用：点击“采用此路径并校验”。整体迁移：先点“预览迁移”核对每一项，再点“按根路径整体迁移”。整体迁移只替换新位置存在的项，其余保持原样。两种方式都会重新校验，并保留尚未处理的建议。
4. 再次核对目录顺序和存在状态（页面显示“包含目录 N 个，其中 M 个存在”），确认没有把同名但用途不同的头文件目录替换进来。

路径建议属于推测，不会自动采用。采用建议会保持原搜索优先顺序；若存在重复目录，保留先出现的有效位置。路径已经被手工改动时，应先保存当前修改，再重新读取建议。

**开始检查前的提醒。** 如果仍有包含目录不存在，点击“开始检查”时会弹出“N 个包含目录不存在，依赖头文件的规则将受阻”。可选“先修复路径”（直接带你到路径修复区块，默认选项）或“仍然开始”。选择“仍然开始”会写入任务记录，相关规则会因缺少头文件而受阻，并且报错信息会写成“找不到头文件 X（请核对包含路径配置）”。

### 选择代码范围与“未参与当前构建的头文件”

确认配置后点击“选择代码范围”：勾选本次要检查的文件；未勾选的文件仍作为分析上下文保留。工程里生成代码目录（如 `SRC/KCG_Code`）只作上下文，不进入检查。

对话框下方可能出现“未参与当前构建的头文件（N 个）”：它们没有被当前构建配置中的任何源文件包含，无法建立语法上下文。每个文件三选一：

| 选择 | 含义 |
| --- | --- |
| 仅文本检查（预选，建议） | 不依赖语法的规则照常检查并保留全部发现；需要语法的规则对这些文件记“未检查”，不算通过也不阻断。 |
| 排除（不检查） | 完全不检查，报告列出清单并写明“未检查，不是通过”。 |
| 完整检查（语法类将受阻） | 需要语法的规则会因缺少语法上下文而受阻。 |

这一步需要你点击“保存并确认代码范围”明确确认；选择写入任务记录。报告的“范围与配置”一节会列出这些文件和处理方式。

## ✅ 6. 确认工程、标准与配置

核对完成后，逐项勾选：

1. 已核对所选配置、自动填写值、来源与异常处理。
2. 已核对本次代码范围、版本和本地改动。
3. 已核对当前标准和规则来源。

然后点击“确认工程、标准与配置”。软件将确认与当前配置指纹关联保存。按钮灰色时，先查看是否仍有配置错误、未保存修改、正在识别，或者有确认项尚未勾选。

更换工程、重新采集、切换构建配置、修改配置或加载检查方案后，需要重新核对。软件不会仅因曾经确认过同名工程就自动沿用旧确认。

## 📚 7. 选择规则与检查方案

进入“规则选择”后，先确定检查范围，再对单条规则微调：

1. “全选全部规则”会清除所有筛选和关键词，选中当前标准中的全部规则。
2. 修改语言、章节、小标题、等级、判据分类或执行能力，会按当前筛选条件**替换原已选范围**。切换语言或章节会清理不适用的下级条件。
3. 左侧树勾选整组或点击带箭头的组名，会把检查范围替换为该组；取消整组勾选会从当前范围移除该组。
4. 单条复选框只调整该条规则。列表、详情与左侧树会同步显示选中、未选中或部分选择；勾选不会重建整个页面。
5. **关键词只定位列表，不改变已选范围。** 如果确实要检查搜索到的规则，点击“以当前列表替换”。
6. 查看“范围筛选 / 列表显示 / 已选”的数量，核对实际勾选后点击“确认检查范围”。

“查看条文”用于阅读完整判据，“查看来源”用于核对原始条文、工作簿位置和来源版本。必要的列表刷新会保留页面和树内滚动位置、展开状态与输入焦点；本机实际窗口已核对勾选保持滚动位置与展开状态。

内置目录有 388 条规则标识。**目录中有这条规则，不等于它已经具备完整自动判断能力。** 需要人工材料、外部证据或未满足目标条件的规则会分别保留状态。

重复使用的范围可“保存检查方案”。加载方案后，明确选择保持当前工程与配置，或恢复方案工程与配置；两种方式都要重新解析并人工确认。方案标准版本不一致时，还要重新核对规则。

如需换用新的规则工作簿，通过“标准版本管理”先查看导入差异和未映射规则，再填写复核人与切换依据后激活。切换标准不会改写旧任务保存的规则版本。

## 📝 8. 按具体规则填写证据

规则详情和检查任务中，已登记外部证据要求的规则提供“填写本条检查证据”入口。

1. 确认当前工程、构建配置和规则编号。
2. 填写材料审核人、本条审核理由和本条审核结论；新表单默认“待判断”。
3. 对每种所需材料，填写来源或文档编号、可冻结核对的正文、材料子项判断及理由。
4. 勾选已核对材料来源、适用范围和各子项判断，再点击“保存材料并核验”。
5. 阅读返回的未完成项。材料可以保存为尚未完成的证据，但不能因此得到符合结论。

只填写一个文件路径，不能证明材料内容。软件会把材料与当前代码、规则和配置指纹关联；这些指纹及保存时间由程序记录，不要求用户手填。

代码、规则或配置变化后，旧材料可能显示过期。旧正文会保留供核对，需要重新审阅适用范围和判断。证据表单服务于当前工程的后续检查，不会改写历史任务。

## ▶️ 9. 运行前检查与开始检查

“检查任务”页面最上方显示当前任务，其后依次为正在查看的历史任务（如有）、待启动范围和历史列表。

1. 在“待启动的检查范围”核对工程、规则数量、构建配置与确认状态，可先使用“运行前检查”阅读异常和提醒。
2. 点击“开始检查”后，立即显示“正在核对启动条件”或“正在建立任务并采集代码”。启动期间按钮禁用，请等待当前请求结束。
3. 软件在启动时重新采集源文件并核对已确认基线。若代码、配置或工程元数据变化，应按提示重新确认。
4. 创建成功后，页面自动显示当前任务，不需要先到历史列表点击“打开任务”。
5. 若相同范围已有未结束任务，软件打开该记录，不重复创建。响应中断时先刷新列表；再次开始会复用未确认请求的身份，避免同一次启动生成多条任务。
6. 任务已经结束后，再次开始会建立新的任务；这与继续已有任务不同。

进度分为两部分：**当前真实执行阶段**与**已返回的规则执行记录**。阶段有真实处理总数时显示实际计数；尚无总数时只显示阶段、当前对象与可取得的耗时，不生成假进度。

规则记录计数不表示合规比例。“任务已完成”表示本次执行流程结束，也不代表每条规则都已经完整满足。

查看历史任务不会替换当前活动任务的进度。历史卡上的暂停、继续、取消操作针对该卡对应的任务；进入复核或结果页面时读取所选任务的完整记录。

## ⏸️ 10. 暂停、取消、继续与退出

| 操作或状态 | 行为与边界 |
| --- | --- |
| 暂停检查 | 运行中可请求暂停，已有规则记录保留。当前处理阶段可能需要到可停止位置才能响应。 |
| 继续检查 | 已暂停或部分完成的任务可继续。已取消或失败的任务，仅在记录标记为可恢复时开放继续入口。 |
| 取消检查 | 请求停止后先显示“停止中”，已有记录保留。取消不等于删除任务，也不等于全部规则已检查。 |
| 关闭窗口 / 退出程序 | 先停止检查并保存已有状态，再关闭独立窗口与本地服务；不以保留后台服务作为默认退出方式。 |
| 再次打开 | 从“历史任务”打开原任务；存在可继续条件时，使用“继续检查”。不要把新建任务误当成恢复旧任务。 |

继续任务会使用原任务保存的代码快照和配置，并重新核对续跑条件。引擎、规则版本、外部头文件或目标模型不一致时，程序会拒绝混合续跑并说明原因；应保留旧任务，建立新任务重新确认。不能通过继续按钮让旧任务改用当前已修改的工作目录。

失败时先阅读任务错误信息，确认是工具链、路径、解析条件还是执行错误。可恢复标记只表示允许尝试续跑，不保证原因已经消失。若同一错误仍存在，先处理原因；涉及输入、配置或执行条件变化时建立新任务。

## 🔎 11. 复核问题与在副本中整改

进入“问题复核”，按状态、模块或相对目录、规则小标题、规则等级进行筛选；可按位置或规则排序。一个规则可能产生多个诊断位置，也可能只留下需要人工核对的规则记录。

先区分以下结果：

| 结果 | 阅读方式 |
| --- | --- |
| 发现问题 | 存在本次规则判据对应的诊断，仍需结合代码和证据复核。 |
| 候选诊断 / 待人工复核 | 需要人工判断，不应直接当作已经确认违规。 |
| 限定范围满足 | 仅在记录中说明的输入、前提和完成范围内满足；仅文本检查的头文件不在语法类规则的范围内（规则说明中会写明“未检查，不是通过”）。 |
| 受阻 | 缺少前提或证据（原因写在规则记录和报告“受阻原因排行”里）；没有诊断不代表满足。 |
| 不适用 | 当前规则在本次范围下有不适用依据。 |
| 未执行 / 暂不支持 | 没有形成该项完整执行结论。 |

代码工具栏按“在 VS Code 中打开”“展开全文”“定位信息”提供操作。软件概览中可以设置 VS Code 程序路径。打开的是实际文件位置；若当前文件与检查快照不同，先核对差异，再决定如何整改。没有实际代码位置的人工审核项不会生成虚构行号。

复核时填写复核人、处理状态和判断依据；有效偏离还需要批准证据、影响、补偿措施和适用范围。保存复核记录会追加记录，不替换原始诊断。批量复核前，先确认选中的每项确实适用同一判断。

有可用修复建议时，先“预览修改建议”，再生成修复副本。软件不会直接覆盖原工程。已有修复可生成新的撤销副本，原工程和已有修复副本均保留。随后“导入副本复查”，重新核对版本、配置和规则范围，再建立检查任务。

## 📊 12. 历史比较与结果累计

历史标题使用该任务保存的规则或章节范围与工程或文件对象；列表同时显示已有标签、构建配置、时间和任务标识。旧任务的名称与范围不随当前标准变化而重算。标签用于区分工作背景，不代替规则结论。

V1.5 使用独立数据目录。旧版原记录保留，可在旧版中查看；本版不自动迁移或混入旧版任务续跑。检测到旧目录时，首页与历史区提供数据位置说明。

在“检查任务”的历史列表中选择任务，使用“比较 / 累计任务”。

- 比较会区分新增、仍存在、本次未再发现、待关联和未检查范围。
- 行号变化但代码关系明确时，可以关联同一问题；对应不唯一的记录保留为待关联，不能直接认定已修复。
- 只有输入与配置满足累计条件的任务，才能合并查看同一基线的分批进度。
- 未运行的规则不会被当成问题已消失；“本次未再发现”也不代替目标验证。

章节和小标题统计中的“部分执行”与结果状态可能交叉，不能把这些列相加当成总通过数。

## 📄 13. 保存、打开与重读报告

在“结果总览”中：

1. 确认当前任务名称、时间和规则执行范围。
2. 如需复制到指定位置，点击“选择报告目录”。不指定时，报告保存在检查器自己的数据目录。
3. 点击“导出 HTML”“导出 PDF”或“导出 Excel”。等待“报告已保存”和实际路径显示。
4. 点击“打开已保存报告”，由电脑上对应的本地查看程序打开。HTML、PDF 和 Excel 是否能打开，取决于该电脑的文件关联程序。
5. 之后仍可在“本任务已导出报告”中查看导出时间、路径和数据指纹，再次打开或下载。

每次导出保存独立的报告数据。后续复核不会改写已经导出的文件；需要包含新复核记录时，重新导出一份。ECB 这样规模的工程，HTML 约 50 MB、伴随的 `report-data.json` 约 440 MB，导出约需 2 分钟。程序不会覆盖指定目录中同名的既有报告，会另存新名称。

“打开已保存报告”使用程序已登记的内部报告副本。自行移动内部导出文件可能导致无法再次打开；指定报告目录中的外部副本可通过文件管理器查看。报告读取失败时，先核对保存提示与路径，不要把点击导出按钮本身当作导出成功。

## 🧭 14. 常见情况与处理方向

| 现象 | 先检查什么 |
| --- | --- |
| “开始检查”为灰色 | 是否有工程和选中规则；工程、标准、配置、规则范围是否均已确认；是否仍在导入、保存配置或建立任务；是否已有本次会话中相同范围的未结束任务。 |
| 有修订号，但工作区显示未知 | 可能只取得本地版本元数据，尚不能证明工作区没有改动。展开版本检测信息，人工核对。 |
| 工具链版本与工程不一致 | 核对选择的 Debug/Release 和实际编译器路径，避免仅修改名称掩盖版本冲突。 |
| 头文件目录存在，检查仍受阻 | 核对目录顺序、头文件版本、实际编译器和配置；“目录存在”只证明路径存在。 |
| 改了宏，结果似乎没有变化 | 先确认已经保存并校验、重新确认并建立新任务；旧任务和旧报告保持原配置。再核对该宏是否影响实际参与文件。 |
| 没有报错却仍待审核 | 阅读具体规则所需的人工或外部证据，不能把缺少诊断当成符合。 |
| 继续任务被拒绝 | 阅读具体版本或执行条件差异，保留旧记录后建立新任务。 |
| 报告保存成功但打不开 | 核对电脑的对应文件查看程序与文件关联；使用保存路径手动打开，或查看部署说明。 |
| 提示“路径过长”或“目标数据模型探测失败” | 用 `--data-dir` 指定的数据目录太长；改用较短的目录，或使用默认位置。这不是工具链发生了变化。 |
| 导入时提示“路径无效” | 路径含不可见字符或 Windows 不允许的字符（如 `?`、`<`、`>`）；重新输入。 |
| 头文件被报“未检查（仅做文本类检查）” | 这些头文件没有被当前构建包含；见 0.2 第 1 条和第 5 节。 |
| 主窗口无法启动 | 按部署说明查看运行库与启动日志，不删除已有工作数据来代替排查。 |

## 📌 15. 使用与验收边界

本说明解释 V1.5.0 的操作方法与状态含义。打包后的 EXE 已用 ECB 工程在本机做过端到端冒烟验证（导入、迁移路径、确认、范围、全部规则、导出 HTML），数字和限制见《交付说明_V1.5.0.md》。没有在干净虚拟机或另一台电脑复验，也不代表目标硬件符合性已获确认。

源码、规则、工具链与证据的来源均应随检查任务保留。软件给出的限定结论、候选诊断和人工复核记录，不能替代目标硬件验证或组织要求的批准流程。再次强调：本工具辅助人工审查，不作为审定证据，结论由人工复核签字。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.2.0_20261022\使用说明_V1.2.0.md ==========
mtime=2026-10-22 17:02 size=21.6KB
# NormCheck 编码标准审查工具 V1.2.0 使用说明

适用版本：V1.2.0 独立桌面版。交付日期：2026-10-22。请同时阅读交付包中的《交付验收说明》。

本说明按 V1.2 实现、自动回归和本机独立窗口验收编写；旧版说明保留在 `使用说明_V1.1.0.md` 和 `docs/使用说明_V1.0.0.md`。本轮更新规则范围、任务进度、启动防重和界面交互，复核流程和报告内容沿用既有实现。

首次使用可按这条顺序操作：**打开软件 → 导入工程 → 核对版本和配置 → 确认工程、标准与配置 → 选择规则和补充证据 → 开始检查 → 复核问题 → 保存报告**。

## 🖥️ 1. 打开软件与保存位置

1. 双击交付包内的 `NormCheck.exe`，等待独立窗口打开。正常使用不需要打开命令行，也不需要安装 Python 或 Node.js。
2. 首次启动会解压内部文件，可能比后续启动慢。不要反复双击；同一工作空间已有实例时，再次启动会尝试唤回原窗口。
3. 若提示缺少 WebView2 或 .NET 运行库，按交付包中的运行库安装说明处理。检查器不会静默安装运行库，也不会自动改用外部浏览器运行主界面。
4. 运行库要求、离线安装、数据位置、启动日志和部署限制，见 [独立桌面版部署与启动说明](docs/packaging.md)。发布包对应文件名为 `启动说明.md`。

默认工作数据保存在 `%LOCALAPPDATA%/NormCheck/v1.2`，包括工程记录、代码快照、历史任务、复核记录和报告。本版独立保存，旧版原记录保留，可在旧版查看；本轮不自动迁移、混入旧任务或沿用旧配置确认。

左侧底部“界面主题”可切换“白天”“黑夜”或“跟随系统”。输入框、下拉框和多行文本区使用同色系但与卡片区分的填充底色；只读与禁用状态仍可辨认。

普通检查在本地进行。与目标有关的语义检查仍需要可用且匹配的目标编译器、头文件和实际工程配置；这些项目材料不会因为软件已经打包为 EXE 就自动具备。

## 📁 2. 导入目录或指定文件

在“工作首页”的“1 · 工程与代码基线”中选择一种方式：

| 入口 | 操作方式 |
| --- | --- |
| 选择本地目录 | 在系统选择窗口中选中工程目录。 |
| 选择代码文件 | 在系统选择窗口中选择需要检查的代码文件；可多选。 |
| 读取路径 | 在“工程目录或文件绝对路径”中填写路径，再点击“读取路径”。 |

取消系统选择窗口会保留当前工程。正在导入时，请等待“工程已读取并识别配置”的提示后再操作。

导入后先核对以下内容：

1. 工程名称和实际路径是否正确。
2. “待检查文件”数量是否符合本次范围。
3. 点击“查看文件范围”，分清“待检查”和“仅上下文”的文件。上下文文件用于解释代码关系，不等于已经逐条检查。
4. 核对代码快照、采集时间及输入指纹。重新采集工程会重新读取文件并撤销已有确认。

导入和检查不会改写原工程。需要人工整改时，先复制工程，再修改和检查新副本。不要把检查器保存的历史快照误当成正在编辑的工作目录。

## 🏷️ 3. 核对产品版本与工作区状态

“产品版本”会尝试从当前 Git/SVN 工作区修订信息自动填写，也允许填写自己的发布名称。界面分别保存并展示：

- **检测版本**：软件实际取得的版本控制修订信息。
- **用户产品版本**：本次工程使用的产品或发布名称。
- **产品版本来源**：自动读取、仅取得本地基线修订，或人工填写。
- **工作区状态**：是否发现本地修改，或者当前无法确认。

如果只能读取本地版本元数据，界面可能有修订号，但修改状态仍未核验。**“未知”或“未核验”不能当成“没有修改”。** 没有识别到修订时，产品版本可留待人工填写，不会虚构版本号。

人工修改产品版本后，代码范围确认立即失效。核对后点击“确认工程、标准与配置”保存；输入框中改过文字并不代表已经保存。重新导入其他工程时，软件不会把上一工程自动读出的版本当作新工程的人工版本。

## ⚙️ 4. 核对 Debug / Release 与每项配置

导入后，“2 · 识别与确认配置”会读取工程中可识别的构建配置，并尝试校验本机工具链。存在可识别的 Debug 时会优先采用它；不应因此认定 Debug 就是本次需要检查的配置。请主动核对下拉框，按实际用途选择 Debug、Release 或其他已经识别的配置。

切换配置会重新读取相关值，并撤销原配置确认。没有可识别工程配置时，按独立源码检查展示需要补充的内容，不会自动假定为完整目标工程。

| 配置项 | 用途与核对要点 |
| --- | --- |
| 构建配置 | 决定本次采用哪组工程声明、包含目录和宏。Debug 与 Release 可能使用不同代码分支。 |
| 目标平台 | 说明代码面向的处理器系列。目标名称本身不能证明整数宽度、字节宽度或浮点模型；相关模型由工具链核验。 |
| 编译器与版本（读取结果） | 显示实际读取的本机编译器版本，供核对工程声明。此项只读。 |
| 编译器程序路径 | 指向实际用于校验和预处理的编译器程序。目前目标适配使用 TI C2000 的 `cl2000.exe`。 |
| 语言模式 | 决定采用的 C 语法模式。当前 TI 适配支持 C89/C90 和 C99；未识别时需要核对后选择。 |
| 头文件搜索目录 | 按填写顺序查找头文件。目录存在不代表内容和版本一定正确，还要核对用途；每行一个目录。 |
| 预定义宏 | 影响条件编译分支和宏展开。每行一个，填写 `NAME` 或 `NAME=VALUE`；只写 `NAME` 时按值 `1` 处理。 |

每项均提供中文用途和简短摘要，例如“包含目录 11 个，其中 11 个存在”。点击“查看识别依据”可查看上次识别的来源、原始声明、逐项目录状态，以及适用时的实际编译器版本与文件指纹。

### 目标数据模型只读摘要

配置区还显示“目标数据模型（只读）”。只有实际取得并核验工具链探针时，才列出 `char`、`int`、`long`、`long long` 的位宽；不会按常见电脑默认填入 8 位、32 位或 64 位。

“查看详细范围与来源”提供各整数类型的位宽、最小值、最大值、普通 `char` 的符号性、探针工具链版本和来源。该区域只读，不允许人工填写“已核验”标记。未取得模型时明确显示“未核验”，相关整数语义检查受限。

修改配置后，这里会立即标为“待重新核验”；保留的数值属于上次探针结果。保存并校验后，再确认当前配置。若某个范围未提供可精确显示的值，软件会明确标出，不显示经过四舍五入的巨大整数。

### 修改、冲突与未识别项

- 修改任何可编辑配置后，该项立即显示“待保存，需重新校验”；原确认失效。先点击“保存修改并校验”，再阅读返回的结果。
- “查看识别依据”保留的是上次识别记录。编辑后尚未重新保存时，不要把旧记录当作新输入已验证。
- 工具链版本不一致、目标声明冲突、配置不存在或不支持的语言模式等明确异常，需要先处理，才能确认配置。
- 缺少编译器、尚未确认目标或部分解析条件不足时，程序可能保留有限检查能力。相关语义检查会保留为受阻或未完成；不能把能够启动任务理解为所有目标条件都已满足。
- “重新读取工程配置”会重新采用工程声明进行识别。此前的人工覆盖需要重新核对；不要把它当作单纯刷新页面。

规则规定的固定阈值沿用标准。首页不提供通用阈值 JSON 或通用证据 JSON 输入。

## 🛠️ 5. 人工确认旧路径修复建议

若工程中保存了失效的旧路径，而软件找到可能的替代位置，会显示“可能的路径修复”。

1. 对照“原路径”“建议路径”和建议原因。
2. 确认建议目录确实对应相同用途、正确工具链或正确头文件版本。
3. 只对已经核对的一项点击“采用此路径并校验”。软件会重新校验，并保留其他尚未处理的建议。
4. 再次核对目录顺序和存在状态，确认没有把同名但用途不同的头文件目录替换进来。

路径建议属于推测，不会自动采用。采用建议会保持原搜索优先顺序；若存在重复目录，保留先出现的有效位置。路径已经被手工改动时，应先保存当前修改，再重新读取建议。

## ✅ 6. 确认工程、标准与配置

核对完成后，逐项勾选：

1. 已核对所选配置、自动填写值、来源与异常处理。
2. 已核对本次代码范围、版本和本地改动。
3. 已核对当前标准和规则来源。

然后点击“确认工程、标准与配置”。软件将确认与当前配置指纹关联保存。按钮灰色时，先查看是否仍有配置错误、未保存修改、正在识别，或者有确认项尚未勾选。

更换工程、重新采集、切换构建配置、修改配置或加载检查方案后，需要重新核对。软件不会仅因曾经确认过同名工程就自动沿用旧确认。

## 📚 7. 选择规则与检查方案

进入“规则选择”后，先确定检查范围，再对单条规则微调：

1. “全选全部规则”会清除所有筛选和关键词，选中当前标准中的全部规则。
2. 修改语言、章节、小标题、等级、判据分类或执行能力，会按当前筛选条件**替换原已选范围**。切换语言或章节会清理不适用的下级条件。
3. 左侧树勾选整组或点击带箭头的组名，会把检查范围替换为该组；取消整组勾选会从当前范围移除该组。
4. 单条复选框只调整该条规则。列表、详情与左侧树会同步显示选中、未选中或部分选择；勾选不会重建整个页面。
5. **关键词只定位列表，不改变已选范围。** 如果确实要检查搜索到的规则，点击“以当前列表替换”。
6. 查看“范围筛选 / 列表显示 / 已选”的数量，核对实际勾选后点击“确认检查范围”。

“查看条文”用于阅读完整判据，“查看来源”用于核对原始条文、工作簿位置和来源版本。必要的列表刷新会保留页面和树内滚动位置、展开状态与输入焦点；本机实际窗口已核对勾选保持滚动位置与展开状态。

内置目录有 388 条规则标识。**目录中有这条规则，不等于它已经具备完整自动判断能力。** 需要人工材料、外部证据或未满足目标条件的规则会分别保留状态。

重复使用的范围可“保存检查方案”。加载方案后，明确选择保持当前工程与配置，或恢复方案工程与配置；两种方式都要重新解析并人工确认。方案标准版本不一致时，还要重新核对规则。

如需换用新的规则工作簿，通过“标准版本管理”先查看导入差异和未映射规则，再填写复核人与切换依据后激活。切换标准不会改写旧任务保存的规则版本。

## 📝 8. 按具体规则填写证据

规则详情和检查任务中，已登记外部证据要求的规则提供“填写本条检查证据”入口。

1. 确认当前工程、构建配置和规则编号。
2. 填写材料审核人、本条审核理由和本条审核结论；新表单默认“待判断”。
3. 对每种所需材料，填写来源或文档编号、可冻结核对的正文、材料子项判断及理由。
4. 勾选已核对材料来源、适用范围和各子项判断，再点击“保存材料并核验”。
5. 阅读返回的未完成项。材料可以保存为尚未完成的证据，但不能因此得到符合结论。

只填写一个文件路径，不能证明材料内容。软件会把材料与当前代码、规则和配置指纹关联；这些指纹及保存时间由程序记录，不要求用户手填。

代码、规则或配置变化后，旧材料可能显示过期。旧正文会保留供核对，需要重新审阅适用范围和判断。证据表单服务于当前工程的后续检查，不会改写历史任务。

## ▶️ 9. 运行前检查与开始检查

“检查任务”页面最上方显示当前任务，其后依次为正在查看的历史任务（如有）、待启动范围和历史列表。

1. 在“待启动的检查范围”核对工程、规则数量、构建配置与确认状态，可先使用“运行前检查”阅读异常和提醒。
2. 点击“开始检查”后，立即显示“正在核对启动条件”或“正在建立任务并采集代码”。启动期间按钮禁用，请等待当前请求结束。
3. 软件在启动时重新采集源文件并核对已确认基线。若代码、配置或工程元数据变化，应按提示重新确认。
4. 创建成功后，页面自动显示当前任务，不需要先到历史列表点击“打开任务”。
5. 若相同范围已有未结束任务，软件打开该记录，不重复创建。响应中断时先刷新列表；再次开始会复用未确认请求的身份，避免同一次启动生成多条任务。
6. 任务已经结束后，再次开始会建立新的任务；这与继续已有任务不同。

进度分为两部分：**当前真实执行阶段**与**已返回的规则执行记录**。阶段有真实处理总数时显示实际计数；尚无总数时只显示阶段、当前对象与可取得的耗时，不生成假进度。

规则记录计数不表示合规比例。“任务已完成”表示本次执行流程结束，也不代表每条规则都已经完整满足。

查看历史任务不会替换当前活动任务的进度。历史卡上的暂停、继续、取消操作针对该卡对应的任务；进入复核或结果页面时读取所选任务的完整记录。

## ⏸️ 10. 暂停、取消、继续与退出

| 操作或状态 | 行为与边界 |
| --- | --- |
| 暂停检查 | 运行中可请求暂停，已有规则记录保留。当前处理阶段可能需要到可停止位置才能响应。 |
| 继续检查 | 已暂停或部分完成的任务可继续。已取消或失败的任务，仅在记录标记为可恢复时开放继续入口。 |
| 取消检查 | 请求停止后先显示“停止中”，已有记录保留。取消不等于删除任务，也不等于全部规则已检查。 |
| 关闭窗口 / 退出程序 | 先停止检查并保存已有状态，再关闭独立窗口与本地服务；不以保留后台服务作为默认退出方式。 |
| 再次打开 | 从“历史任务”打开原任务；存在可继续条件时，使用“继续检查”。不要把新建任务误当成恢复旧任务。 |

继续任务会使用原任务保存的代码快照和配置，并重新核对续跑条件。引擎、规则版本、外部头文件或目标模型不一致时，程序会拒绝混合续跑并说明原因；应保留旧任务，建立新任务重新确认。不能通过继续按钮让旧任务改用当前已修改的工作目录。

失败时先阅读任务错误信息，确认是工具链、路径、解析条件还是执行错误。可恢复标记只表示允许尝试续跑，不保证原因已经消失。若同一错误仍存在，先处理原因；涉及输入、配置或执行条件变化时建立新任务。

## 🔎 11. 复核问题与在副本中整改

进入“问题复核”，按状态、模块或相对目录、规则小标题、规则等级进行筛选；可按位置或规则排序。一个规则可能产生多个诊断位置，也可能只留下需要人工核对的规则记录。

先区分以下结果：

| 结果 | 阅读方式 |
| --- | --- |
| 发现问题 | 存在本次规则判据对应的诊断，仍需结合代码和证据复核。 |
| 候选诊断 / 待人工复核 | 需要人工判断，不应直接当作已经确认违规。 |
| 限定范围满足 | 仅在记录中说明的输入、前提和完成范围内满足。 |
| 受阻 | 缺少前提或证据；没有诊断不代表满足。 |
| 不适用 | 当前规则在本次范围下有不适用依据。 |
| 未执行 / 暂不支持 | 没有形成该项完整执行结论。 |

代码工具栏按“在 VS Code 中打开”“展开全文”“定位信息”提供操作。软件概览中可以设置 VS Code 程序路径。打开的是实际文件位置；若当前文件与检查快照不同，先核对差异，再决定如何整改。没有实际代码位置的人工审核项不会生成虚构行号。

复核时填写复核人、处理状态和判断依据；有效偏离还需要批准证据、影响、补偿措施和适用范围。保存复核记录会追加记录，不替换原始诊断。批量复核前，先确认选中的每项确实适用同一判断。

有可用修复建议时，先“预览修改建议”，再生成修复副本。软件不会直接覆盖原工程。已有修复可生成新的撤销副本，原工程和已有修复副本均保留。随后“导入副本复查”，重新核对版本、配置和规则范围，再建立检查任务。

## 📊 12. 历史比较与结果累计

历史标题使用该任务保存的规则或章节范围与工程或文件对象；列表同时显示已有标签、构建配置、时间和任务标识。旧任务的名称与范围不随当前标准变化而重算。标签用于区分工作背景，不代替规则结论。

V1.2 使用独立数据目录。旧版原记录保留，可在旧版中查看；本版不自动迁移或混入旧版任务续跑。检测到旧目录时，首页与历史区提供数据位置说明。

在“检查任务”的历史列表中选择任务，使用“比较 / 累计任务”。

- 比较会区分新增、仍存在、本次未再发现、待关联和未检查范围。
- 行号变化但代码关系明确时，可以关联同一问题；对应不唯一的记录保留为待关联，不能直接认定已修复。
- 只有输入与配置满足累计条件的任务，才能合并查看同一基线的分批进度。
- 未运行的规则不会被当成问题已消失；“本次未再发现”也不代替目标验证。

章节和小标题统计中的“部分执行”与结果状态可能交叉，不能把这些列相加当成总通过数。

## 📄 13. 保存、打开与重读报告

在“结果总览”中：

1. 确认当前任务名称、时间和规则执行范围。
2. 如需复制到指定位置，点击“选择报告目录”。不指定时，报告保存在检查器自己的数据目录。
3. 点击“导出 HTML”“导出 PDF”或“导出 Excel”。等待“报告已保存”和实际路径显示。
4. 点击“打开已保存报告”，由电脑上对应的本地查看程序打开。HTML、PDF 和 Excel 是否能打开，取决于该电脑的文件关联程序。
5. 之后仍可在“本任务已导出报告”中查看导出时间、路径和数据指纹，再次打开或下载。

每次导出保存独立的报告数据。后续复核不会改写已经导出的文件；需要包含新复核记录时，重新导出一份。程序不会覆盖指定目录中同名的既有报告，会另存新名称。

“打开已保存报告”使用程序已登记的内部报告副本。自行移动内部导出文件可能导致无法再次打开；指定报告目录中的外部副本可通过文件管理器查看。报告读取失败时，先核对保存提示与路径，不要把点击导出按钮本身当作导出成功。

## 🧭 14. 常见情况与处理方向

| 现象 | 先检查什么 |
| --- | --- |
| “开始检查”为灰色 | 是否有工程和选中规则；工程、标准、配置、规则范围是否均已确认；是否仍在导入、保存配置或建立任务；是否已有本次会话中相同范围的未结束任务。 |
| 有修订号，但工作区显示未知 | 可能只取得本地版本元数据，尚不能证明工作区没有改动。展开版本检测信息，人工核对。 |
| 工具链版本与工程不一致 | 核对选择的 Debug/Release 和实际编译器路径，避免仅修改名称掩盖版本冲突。 |
| 头文件目录存在，检查仍受阻 | 核对目录顺序、头文件版本、实际编译器和配置；“目录存在”只证明路径存在。 |
| 改了宏，结果似乎没有变化 | 先确认已经保存并校验、重新确认并建立新任务；旧任务和旧报告保持原配置。再核对该宏是否影响实际参与文件。 |
| 没有报错却仍待审核 | 阅读具体规则所需的人工或外部证据，不能把缺少诊断当成符合。 |
| 继续任务被拒绝 | 阅读具体版本或执行条件差异，保留旧记录后建立新任务。 |
| 报告保存成功但打不开 | 核对电脑的对应文件查看程序与文件关联；使用保存路径手动打开，或查看部署说明。 |
| 主窗口无法启动 | 按部署说明查看运行库与启动日志，不删除已有工作数据来代替排查。 |

## 📌 15. 使用与验收边界

本说明解释 V1.2 的操作方法与状态含义。最终 EXE 已在当前 Windows 电脑完成独立窗口、任务控制、真实工程检查及打包流程验收，具体范围见《交付验收说明》。本轮没有在干净虚拟机或另一台电脑复验，也不代表目标硬件符合性已获确认。

源码、规则、工具链与证据的来源均应随检查任务保留。软件给出的限定结论、候选诊断和人工复核记录，不能替代目标硬件验证或组织要求的批准流程。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16\差异与验证边界_11.16.md ==========
mtime=2026-11-16 18:21 size=4.4KB
# 差异与验证边界（11.16）

已按用户指定的新基线制作副本。以下条目需要在现场回答或回归时保留，不能用“已通过”覆盖差异。

## HLR-2066

用户已确认采用需求600ms。TC060_CASE014/015写500ms，保留为CASE差异，不声明二者一致。

## HLR-3070

新增直接差分检查；结合3074的百分比/errNdot比例一起重跑。

## HLR-3074

新增检查严格采用TC公式图片中的errNdot=(SPT-Ndot)*100。首点P=5.45、EngineSpd=0、FuelCmdLast=100时预期312；本地模型公式/参数存在差异。

## HLR-3075

新增表值检查。需求Kp=[1,2,3]、Ki=[3,7,1]；本地可读模型表为Kp=[1.35,1.35,1.35]、Ki=[5,5,5]，需核实运行模型。

## HLR-3124

需求KpSpd表为[20,40]；本地可读模型常量KP=[1,1]、KI=[2,2]且连接与探针命名有交叉，补充脚本坚持需求预期。

## HLR-3125

需求KiSpd表为[30,80]；本地模型参数不同，需与实际仿真版本核实。

## HLR-3123

新增直接PI/限幅检查，预期按需求表；本地模型参数不同，不能沿用旧通过报告。

## HLR-4705

新增C_StartState且StartSpdInStart=0的缺失工况。需重跑关注零指令分支和变化率状态，不能沿用旧通过结果。

## HLR-1537

TC107_CASE003第405行：AirSpdData=100、AltData=28727时0.264。原脚本0.246已在副本改为0.264，必须重跑确认。

## HLR-5074

本根节点直接输入I_A429MachData，最终MachData还受0.99限幅；现有CHECK不能单独证明接收解析层的0..4限幅。需另引用接口层证据。

## HLR-1497

原脚本没有直接CHECK MissMatchNum；保留反馈序列和WrapAroundTestSequence检查。Door按用户要求不补充，累计次数/60ms采样点需引用其他模型证据。

## HLR-1483

Door本根节点没有FADECState/FC195输入；按用户确认在其他模型验证前提。此处只证明本节点输入/输出序列。

## HLR-1496

Door状态与FC195前提由其他模型验证；本脚本保留六种控制指令的输出顺序。

## HLR-3722

TC073_CASE019的FC195=TRUE前提本根节点不能设置；按用户确认由其他模型验证。

## HLR-4383

本批只直接展示FuelVlv1/2和Exciter输出；同需求的其余离散输出属于本清单之外的节点，需引用对应模块证据。

## HLR-3058

新增RateLmtLiteDel直接检查及调用参数说明。目标9为常量，单靠常量稳态CHECK不能证明完整双向1pph/s变化率，需要算法/调用分析证据。

## HLR-3049

TC078_CASE009 DESCRIPTION写温差>100且FALSE；同CASE第551-553行写温差<100且FALSE。按需求和执行步骤核对，并保留该文档差异。

## HLR-3120

TC078_CASE002 DESCRIPTION写NBPTActive=TRUE，正文第131-132行写FALSE；父脚本保留正文条件，补充脚本分别检查真假分支。

## HLR-3138

TC417_CASE003是分析用例，且第47行误写HLR-3128；按CASE顶部HLR-3138及初值原文10核对，新增独立Record可观察检查。

## HLR-3127

TC417_CASE002为初值分析，结合FuelCtrLoopSelServoCmd的初值定义和补充脚本首次FuelCmd=0核对。

## HLR-4652

TC417_CASE001为初值分析，父脚本首次增加EGT0=0的CHECK，并需结合初值定义审查。

## HLR-3122

HLR3122文字将upper/lower分别写为-0.2/+0.2，顺序颠倒。新增脚本采用变化率区间[-0.2,+0.2]%/s，即20ms每拍0.004个百分点；本地模型C_SPDRL=0.002，还需结合模型内部百分比/归一化单位核实。

## 修改与保留

- 10份原3s执行命令的顺序保留；唯一替换的既有CHECK是MachData 0.246 -> 0.264。
- Starter增加C_StartState/零指令/两个零输出检查；FuelCommand增加初始EGT0检查和Disable输出关断检查。
- Fuel补充8份独立根节点脚本，使中间量、表值、选择条件、复位和积分边界直接可见。
- Door仅补充说明与追溯标识，没有改动SET/CHECK/cycle。
- 原stp复制后更新Scenario引用并使用新OID；Flight原入口指向不存在于本次基线的FlightNumberProcessed-1.sss，新入口已指向实际新版文件。

## 说明

“有工况定位”仅表示能找到相关SET/CHECK，不等于CASE的全部HIL动作、接口解析、维护字或等级判断均由本根节点验证。本批仅按需求清单涉及的模块部分核对，跨模块条目明确保留其他模型证据入口。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16\查阅指南_11.16.md ==========
mtime=2026-11-16 18:21 size=4.1KB
# 11.16 审查查阅指南

本批包含18份3s：10份基线副本、8份Fuel子模块补充。所有3s使用UTF-8（无BOM）、CRLF换行，沿用SSM::set/check/cycle及Scenario Description / Trace / TC格式。原始文件未改。

## 现场回答的四步

1. 双击打开“审查索引_11.16.html”，输入需求完整编号或末尾编号，也可以输入TC/CASE或模块名。
2. 先读需求原文；再打开对应TC Excel的第三个sheet（III Test Cases），按页面标出的CASE开始行定位，说明其中哪部分属于该需求。
3. 在索引中展开相应工况。先展示SET及前文保持的输入，再展示CHECK和cycle。点击3s文件链接或在编辑器中搜索方括号里的工况编号即可定位；行号用于辅助。
4. 最后展示这份_11.16脚本实际重跑后的结果。旧的.txt报告属于原脚本，本次没有执行仿真，不能用旧Passed证明新增或改动后的检查通过。

推荐表述：“这条需求要求……，追溯对应TCxxx_CASEyyy中的……验证点。这里先设置……，执行……拍，再检查……。所需前置输入来自本段/前面第……行。这个版本的重跑结果是……。”

## 例：HLR-3662

搜索3662，可定位TC048_CASE001和CASE005。CASE005的相关点是从PowerUp转Watch后停止接收Label373，5s超时前非TIMEOUT，超时后TIMEOUT。打开FlightNumberProcessed_11.16.sss对应工况，先展示FADECState及I_Label373NotRecvFlag的SET，再展示FltNum1Status的CHECK和249/1拍的时序；不要只展示最后一个C_TIMEOUT。

## 运行新版脚本

“3s文件”下已提供对应_11.16.stp入口，Scenario引用均指向_11.16.sss。导入对应节点的新版.stp，或在SCADE Test中选择同一根节点后导入新版.sss。不要直接运行仍指向旧文件的原.stp。

Fuel补充目录中的8个文件分别以对应子节点为根节点运行；ManifoldFillCold与ManifoldFillWarm必须各自从新Record的初始状态运行，不能直接串接两段累计积分。Ndot与PI序列也应从各自Record初始状态开始。

## 已确认的处理及需带到审查的差异

- HLR-3631是comment；HLR-4661不存在；六条删除说明和一条中间变量说明保留记录，不编造CASE。
- HLR-2066按用户确认采用600ms，TC060_CASE014/015的500ms记录为CASE差异。不能回答为“完全一致”。
- Door不补充FADECState/FC195输入；该部分按用户确认由其他模型验证。本根节点未直接CHECK MissMatchNum，累计次数及60ms比较点需引用对应证据。
- HLR-4383同时包含多路输出。本批直接展示FuelVlv1/2、Exciter；其他输出应打开对应模块的证据，不能拿单个输出代替全部。
- TC078_CASE009和CASE002存在DESCRIPTION/执行步骤冲突，具体行号见“差异与验证边界_11.16.md”。
- Mach的0.246已按TC107_CASE003改为0.264。起动机新增Start状态零指令检查，均需重点重跑。
- Ndot和稳态PI补充检查采用需求/CASE预期，本地可读模型参数与需求表不同。若运行模型相同，预计会暴露差异；应核实模型版本/参数或用例依据，不能直接把CHECK改成模型当前输出。
- TC417的三个CASE为ANALYSIS。动态初值CHECK是辅助证据，仍需展示相应初值定义。

## 单位与时序

- 本地模型C_TIMECIRCLE=20ms、C_TIMECIRCLE_SEC=0.02s。cycle的拍数和持续时间应按这套配置解释。
- EngineSpd输入1.0代表100%转速；SteadyState的EngineSpdCmd探针使用百分数。
- FuelCommand的I_FsvFdbkI输入使用A，O_FSVCmd使用mA；例如0.5A是500mA。
- Exciter和FuelVlv回采电流输入使用mA，5A与1.07A分别对应5000与1070。压力为psia，温度按需求中的华氏度解释。

## 本次验证到哪一层

已检查18份脚本的指令形式、根节点输入/输出/探针名称、结构体字段数、追溯信息完整性和15份.stp的文件引用；已核对原件哈希。没有运行SCADE仿真，也没有对模型作修改。每条CASE的定位不是全CASE端到端覆盖证明；查看索引中的差异和输入来源后再回答。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16\核对记录\材料核对与待确认_11.16.md ==========
mtime=2026-11-16 18:14 size=5.7KB
> 第一轮记录存档：基线、3631/4661及FC179时间已由用户确认，当前交付与差异以“查阅指南_11.16.md”和“差异与验证边界_11.16.md”为准。

# 11.16 材料核对与待确认事项

当前阶段：已核对需求原文与 TC/CASE 追溯；3s 基线尚待用户指定。尚未生成或修改任何 .sss，本记录不代表 SET/CHECK 一致性已完成，也不代表仿真通过。

## 已核实范围

- 来源：新的/需求清单.xlsx 的 Sheet1，第 2–17 行。
- 16 个模块，159 条模块与需求记录，145 个不同需求号。
- 329 条不同需求与 CASE 映射，29 份 TC 表，169 个不同 CASE。
- HLR_TC_Matrix 的空白需求号行继承上一个需求号；映射与 TC_HLR_Matrix 交叉核对一致。
- 169 个目标 CASE 均在对应第三工作表中找到，CASE 顶部的 HLR TESTED 均包含相应需求号。
- HLR-3162 在高级需求.xlsx 第 1929 行，原编号含尾部空格，仅在读取匹配时去除空格，未修改 Excel。

## 需要确认

1. 当前已仿真通过的 3s 位于哪个目录，或各模块分别用哪一个文件？新的 目录没有 .sss。附近 FADEC测试、sim_tnge、根目录存在多个不同版本，不能根据日期或文件名直接决定。
2. FuelCtrLoopSelServoCmd 下的 HLR-3631 是否填错？高级需求.xlsx 第 1200 行为 [COM] 的 Label213/StaticAirTempStatus 功能输出说明，是否需求=False，且没有 CASE。
3. StartSequenceEnableFuelCmd 下的 HLR-4661 在当前高级需求.xlsx 中未找到，正反追溯均未找到。需确认正确编号或是否从范围排除。

## 清单中不作为独立测试需求的条目

| 需求号末尾 | 高级需求.xlsx 行号 | 原文 |
|---|---:|---|
| 3097 | 2277 | [COM]删除。 |
| 3107 | 2290 | [COM]删除。 |
| 4580 | 2323 | [COM]删除。 |
| 4666 | 2281 | [COM]删除 |
| 4667 | 2288 | [COM]中间变量：起动供油Tmp值FuelCmdStartTmp。 |
| 4793 | 1887 | [COM]删除。 |
| 4794 | 1892 | [COM]删除。 |

上述条目为六条删除说明和一条中间变量说明，保留在材料核对记录中，不能编造 CASE 或标成测试通过。

## 候选脚本的已发现问题示例

以下仅针对列出的候选文件；最终基线确定后需重新核实。

文件：sim_tnge/StarterSpeedCommand/StarterSpeedCommandControl_11.5.sss。

- 第 40–44 行把 TC080_CASE008 标给 Start 状态、StartSpdInStart=0.1、O_StartSpeedCommand=0.100、O_StrSpdCmdCrk=0.001 的工况。全文件没有设置 Start 状态且该输入为 0 的工况；因此尚不能说明 CASE008 第（2）项所要求的 O_StarterSpeedCommand<=0 且 Start 状态时 O_StrSpdCmdCrk=0 已验证。
- 第 121–126 行对应 HLR-4384 的 Disable 状态关断，但 TC 注释写 TC080_CASE005。追溯表对应的是 TC078_CASE031，需要按真实工况改正注释。
- 多处只有空的 Scenario Description 标题，后续应写清该段输入条件、时序和预期输出。

## 必须保留的核对边界

- 一条需求可能对应多个 CASE，每个 CASE 也可能包含多条需求。只选本条需求对应的验证点，但其成立所需的全部前置条件和输入必须核对。
- SET 与 CHECK 需成对对应，不能仅检查 CASE 编号或输出值是否出现。
- 计时、上一拍状态、锁存、复位、单位、结构体字段位置，以及继承自前文的输入均计入核对。
- HLR-4383 覆盖多路离散输出。FuelVlv、Exciter 等局部脚本只能证明各自输出，完整需求的其余输出需定位到对应模块脚本。
- HLR-4384 包括 O_FSVCmd 和 O_StarterSpeedCommand 两个模拟输出，分别定位到 FuelCommand 与 StarterSpeedCommandControl。
- TC417_CASE001/002/003 是初值分析用例，不能凭空伪造输入 SET；要说明相应初始化与可观察变量。
- 用例中的图片公式仍需在具体工况核对时读取，不能只依据 DESCRIPTION 推断公式。
- 修改只在副本中进行，文件名在扩展名前追加 _11.16；原始 Excel、模型与 .sss 均保留。
- 新副本的静态核对与重新仿真结果分开记录。

## 后续审查指南的固定查阅顺序

1. 通过需求号查下方材料索引，打开高级需求.xlsx 对应行，说明需求要求。
2. 打开对应 TC 的 III Test Cases 工作表，搜索 CASE 编号，查看 DESCRIPTION 及对应 HLR 的步骤。
3. 通过最终指南的脚本名、Scenario 标识及行号，定位到 11.16 副本。
4. 先展示 SET/复位/计时，再展示 CHECK，说明每项条件如何对应 CASE。
5. 展示该副本实际重跑后的结果；尚未重跑时明确说明待仿真。

## 模块索引

| 模块 | 清单行 | 需求记录数 | 清单给出的脚本名 |
|---|---:|---:|---|
| FlightNumberProcessed | 2 | 17 | FlightNumberProcessed.sss |
| MachNumberValueProcessed | 3 | 9 | MachNumberValueProcessed.sss |
| FuelCommand | 4 | 12 | FuelCommand.SSS |
| FuelCtrLoopSelServoCmd | 5 | 10 | FuelCommand.SSS |
| IgnitionCommand | 6 | 5 | FuelCommand.SSS |
| LightOffCheck | 7 | 1 | FuelCommand.SSS |
| ManifoldFillCommand | 8 | 7 | FuelCommand.SSS |
| StarterSpeedCommandControl | 9 | 5 | StarterSpeedCommandControl.SSS |
| StartFuelCommandSelection | 10 | 14 | FuelCommand.SSS |
| StartPIControlEGT | 11 | 4 | FuelCommand.SSS |
| StartPIControlNdot | 12 | 4 | FuelCommand.SSS |
| StartSequenceEnableFuelCmd | 13 | 15 | FuelCommand.SSS |
| SteadyStatePIControlSpeed | 14 | 7 | FuelCommand.SSS |
| DoorNotPinnedOpenAtWatch | 15 | 9 | DoorNotPinnedOpenAtWatch.sss<br>WrapAroundTestSequence 3.sss<br>WrapAroundTestSequence 4.sss<br>WrapAroundTestSequence 5.sss |
| ExciterControl | 16 | 8 | ExciterControl.sss |
| FuelVlv1_2Control | 17 | 32 | FuelVlv1_2Control.sss |


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_仅三项说明\差异与验证边界_11.16.md ==========
mtime=2026-11-16 18:21 size=4.4KB
# 差异与验证边界（11.16）

已按用户指定的新基线制作副本。以下条目需要在现场回答或回归时保留，不能用“已通过”覆盖差异。

## HLR-2066

用户已确认采用需求600ms。TC060_CASE014/015写500ms，保留为CASE差异，不声明二者一致。

## HLR-3070

新增直接差分检查；结合3074的百分比/errNdot比例一起重跑。

## HLR-3074

新增检查严格采用TC公式图片中的errNdot=(SPT-Ndot)*100。首点P=5.45、EngineSpd=0、FuelCmdLast=100时预期312；本地模型公式/参数存在差异。

## HLR-3075

新增表值检查。需求Kp=[1,2,3]、Ki=[3,7,1]；本地可读模型表为Kp=[1.35,1.35,1.35]、Ki=[5,5,5]，需核实运行模型。

## HLR-3124

需求KpSpd表为[20,40]；本地可读模型常量KP=[1,1]、KI=[2,2]且连接与探针命名有交叉，补充脚本坚持需求预期。

## HLR-3125

需求KiSpd表为[30,80]；本地模型参数不同，需与实际仿真版本核实。

## HLR-3123

新增直接PI/限幅检查，预期按需求表；本地模型参数不同，不能沿用旧通过报告。

## HLR-4705

新增C_StartState且StartSpdInStart=0的缺失工况。需重跑关注零指令分支和变化率状态，不能沿用旧通过结果。

## HLR-1537

TC107_CASE003第405行：AirSpdData=100、AltData=28727时0.264。原脚本0.246已在副本改为0.264，必须重跑确认。

## HLR-5074

本根节点直接输入I_A429MachData，最终MachData还受0.99限幅；现有CHECK不能单独证明接收解析层的0..4限幅。需另引用接口层证据。

## HLR-1497

原脚本没有直接CHECK MissMatchNum；保留反馈序列和WrapAroundTestSequence检查。Door按用户要求不补充，累计次数/60ms采样点需引用其他模型证据。

## HLR-1483

Door本根节点没有FADECState/FC195输入；按用户确认在其他模型验证前提。此处只证明本节点输入/输出序列。

## HLR-1496

Door状态与FC195前提由其他模型验证；本脚本保留六种控制指令的输出顺序。

## HLR-3722

TC073_CASE019的FC195=TRUE前提本根节点不能设置；按用户确认由其他模型验证。

## HLR-4383

本批只直接展示FuelVlv1/2和Exciter输出；同需求的其余离散输出属于本清单之外的节点，需引用对应模块证据。

## HLR-3058

新增RateLmtLiteDel直接检查及调用参数说明。目标9为常量，单靠常量稳态CHECK不能证明完整双向1pph/s变化率，需要算法/调用分析证据。

## HLR-3049

TC078_CASE009 DESCRIPTION写温差>100且FALSE；同CASE第551-553行写温差<100且FALSE。按需求和执行步骤核对，并保留该文档差异。

## HLR-3120

TC078_CASE002 DESCRIPTION写NBPTActive=TRUE，正文第131-132行写FALSE；父脚本保留正文条件，补充脚本分别检查真假分支。

## HLR-3138

TC417_CASE003是分析用例，且第47行误写HLR-3128；按CASE顶部HLR-3138及初值原文10核对，新增独立Record可观察检查。

## HLR-3127

TC417_CASE002为初值分析，结合FuelCtrLoopSelServoCmd的初值定义和补充脚本首次FuelCmd=0核对。

## HLR-4652

TC417_CASE001为初值分析，父脚本首次增加EGT0=0的CHECK，并需结合初值定义审查。

## HLR-3122

HLR3122文字将upper/lower分别写为-0.2/+0.2，顺序颠倒。新增脚本采用变化率区间[-0.2,+0.2]%/s，即20ms每拍0.004个百分点；本地模型C_SPDRL=0.002，还需结合模型内部百分比/归一化单位核实。

## 修改与保留

- 10份原3s执行命令的顺序保留；唯一替换的既有CHECK是MachData 0.246 -> 0.264。
- Starter增加C_StartState/零指令/两个零输出检查；FuelCommand增加初始EGT0检查和Disable输出关断检查。
- Fuel补充8份独立根节点脚本，使中间量、表值、选择条件、复位和积分边界直接可见。
- Door仅补充说明与追溯标识，没有改动SET/CHECK/cycle。
- 原stp复制后更新Scenario引用并使用新OID；Flight原入口指向不存在于本次基线的FlightNumberProcessed-1.sss，新入口已指向实际新版文件。

## 说明

“有工况定位”仅表示能找到相关SET/CHECK，不等于CASE的全部HIL动作、接口解析、维护字或等级判断均由本根节点验证。本批仅按需求清单涉及的模块部分核对，跨模块条目明确保留其他模型证据入口。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_仅三项说明\查阅指南_11.16.md ==========
mtime=2026-11-16 18:50 size=4.1KB
# 11.16 审查查阅指南

本批包含18份3s：10份基线副本、8份Fuel子模块补充。所有3s使用UTF-8（无BOM）、CRLF换行，沿用SSM::set/check/cycle及Scenario Description / Trace / TC格式。原始文件未改。

## 现场回答的四步

1. 双击打开“审查索引_11.16.html”，输入需求完整编号或末尾编号，也可以输入TC/CASE或模块名。
2. 先读需求原文；再打开对应TC Excel的第三个sheet（III Test Cases），按页面标出的CASE开始行定位，说明其中哪部分属于该需求。
3. 在索引中展开相应工况。先展示SET及前文保持的输入，再展示CHECK和cycle。点击3s文件链接，在编辑器中按索引行号定位，或搜索对应的Scenario Description、Trace和TC。
4. 最后展示这份_11.16脚本实际重跑后的结果。旧的.txt报告属于原脚本，本次没有执行仿真，不能用旧Passed证明新增或改动后的检查通过。

推荐表述：“这条需求要求……，追溯对应TCxxx_CASEyyy中的……验证点。这里先设置……，执行……拍，再检查……。所需前置输入来自本段/前面第……行。这个版本的重跑结果是……。”

## 例：HLR-3662

搜索3662，可定位TC048_CASE001和CASE005。CASE005的相关点是从PowerUp转Watch后停止接收Label373，5s超时前非TIMEOUT，超时后TIMEOUT。打开FlightNumberProcessed_11.16.sss对应工况，先展示FADECState及I_Label373NotRecvFlag的SET，再展示FltNum1Status的CHECK和249/1拍的时序；不要只展示最后一个C_TIMEOUT。

## 运行新版脚本

“3s文件”下已提供对应_11.16.stp入口，Scenario引用均指向_11.16.sss。导入对应节点的新版.stp，或在SCADE Test中选择同一根节点后导入新版.sss。不要直接运行仍指向旧文件的原.stp。

Fuel补充目录中的8个文件分别以对应子节点为根节点运行；ManifoldFillCold与ManifoldFillWarm必须各自从新Record的初始状态运行，不能直接串接两段累计积分。Ndot与PI序列也应从各自Record初始状态开始。

## 已确认的处理及需带到审查的差异

- HLR-3631是comment；HLR-4661不存在；六条删除说明和一条中间变量说明保留记录，不编造CASE。
- HLR-2066按用户确认采用600ms，TC060_CASE014/015的500ms记录为CASE差异。不能回答为“完全一致”。
- Door不补充FADECState/FC195输入；该部分按用户确认由其他模型验证。本根节点未直接CHECK MissMatchNum，累计次数及60ms比较点需引用对应证据。
- HLR-4383同时包含多路输出。本批直接展示FuelVlv1/2、Exciter；其他输出应打开对应模块的证据，不能拿单个输出代替全部。
- TC078_CASE009和CASE002存在DESCRIPTION/执行步骤冲突，具体行号见“差异与验证边界_11.16.md”。
- Mach的0.246已按TC107_CASE003改为0.264。起动机新增Start状态零指令检查，均需重点重跑。
- Ndot和稳态PI补充检查采用需求/CASE预期，本地可读模型参数与需求表不同。若运行模型相同，预计会暴露差异；应核实模型版本/参数或用例依据，不能直接把CHECK改成模型当前输出。
- TC417的三个CASE为ANALYSIS。动态初值CHECK是辅助证据，仍需展示相应初值定义。

## 单位与时序

- 本地模型C_TIMECIRCLE=20ms、C_TIMECIRCLE_SEC=0.02s。cycle的拍数和持续时间应按这套配置解释。
- EngineSpd输入1.0代表100%转速；SteadyState的EngineSpdCmd探针使用百分数。
- FuelCommand的I_FsvFdbkI输入使用A，O_FSVCmd使用mA；例如0.5A是500mA。
- Exciter和FuelVlv回采电流输入使用mA，5A与1.07A分别对应5000与1070。压力为psia，温度按需求中的华氏度解释。

## 本次验证到哪一层

已检查18份脚本的指令形式、根节点输入/输出/探针名称、结构体字段数、追溯信息完整性和15份.stp的文件引用；已核对原件哈希。没有运行SCADE仿真，也没有对模型作修改。每条CASE的定位不是全CASE端到端覆盖证明；查看索引中的差异和输入来源后再回答。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_仅三项说明\核对记录\材料核对与待确认_11.16.md ==========
mtime=2026-11-16 18:14 size=5.7KB
> 第一轮记录存档：基线、3631/4661及FC179时间已由用户确认，当前交付与差异以“查阅指南_11.16.md”和“差异与验证边界_11.16.md”为准。

# 11.16 材料核对与待确认事项

当前阶段：已核对需求原文与 TC/CASE 追溯；3s 基线尚待用户指定。尚未生成或修改任何 .sss，本记录不代表 SET/CHECK 一致性已完成，也不代表仿真通过。

## 已核实范围

- 来源：新的/需求清单.xlsx 的 Sheet1，第 2–17 行。
- 16 个模块，159 条模块与需求记录，145 个不同需求号。
- 329 条不同需求与 CASE 映射，29 份 TC 表，169 个不同 CASE。
- HLR_TC_Matrix 的空白需求号行继承上一个需求号；映射与 TC_HLR_Matrix 交叉核对一致。
- 169 个目标 CASE 均在对应第三工作表中找到，CASE 顶部的 HLR TESTED 均包含相应需求号。
- HLR-3162 在高级需求.xlsx 第 1929 行，原编号含尾部空格，仅在读取匹配时去除空格，未修改 Excel。

## 需要确认

1. 当前已仿真通过的 3s 位于哪个目录，或各模块分别用哪一个文件？新的 目录没有 .sss。附近 FADEC测试、sim_tnge、根目录存在多个不同版本，不能根据日期或文件名直接决定。
2. FuelCtrLoopSelServoCmd 下的 HLR-3631 是否填错？高级需求.xlsx 第 1200 行为 [COM] 的 Label213/StaticAirTempStatus 功能输出说明，是否需求=False，且没有 CASE。
3. StartSequenceEnableFuelCmd 下的 HLR-4661 在当前高级需求.xlsx 中未找到，正反追溯均未找到。需确认正确编号或是否从范围排除。

## 清单中不作为独立测试需求的条目

| 需求号末尾 | 高级需求.xlsx 行号 | 原文 |
|---|---:|---|
| 3097 | 2277 | [COM]删除。 |
| 3107 | 2290 | [COM]删除。 |
| 4580 | 2323 | [COM]删除。 |
| 4666 | 2281 | [COM]删除 |
| 4667 | 2288 | [COM]中间变量：起动供油Tmp值FuelCmdStartTmp。 |
| 4793 | 1887 | [COM]删除。 |
| 4794 | 1892 | [COM]删除。 |

上述条目为六条删除说明和一条中间变量说明，保留在材料核对记录中，不能编造 CASE 或标成测试通过。

## 候选脚本的已发现问题示例

以下仅针对列出的候选文件；最终基线确定后需重新核实。

文件：sim_tnge/StarterSpeedCommand/StarterSpeedCommandControl_11.5.sss。

- 第 40–44 行把 TC080_CASE008 标给 Start 状态、StartSpdInStart=0.1、O_StartSpeedCommand=0.100、O_StrSpdCmdCrk=0.001 的工况。全文件没有设置 Start 状态且该输入为 0 的工况；因此尚不能说明 CASE008 第（2）项所要求的 O_StarterSpeedCommand<=0 且 Start 状态时 O_StrSpdCmdCrk=0 已验证。
- 第 121–126 行对应 HLR-4384 的 Disable 状态关断，但 TC 注释写 TC080_CASE005。追溯表对应的是 TC078_CASE031，需要按真实工况改正注释。
- 多处只有空的 Scenario Description 标题，后续应写清该段输入条件、时序和预期输出。

## 必须保留的核对边界

- 一条需求可能对应多个 CASE，每个 CASE 也可能包含多条需求。只选本条需求对应的验证点，但其成立所需的全部前置条件和输入必须核对。
- SET 与 CHECK 需成对对应，不能仅检查 CASE 编号或输出值是否出现。
- 计时、上一拍状态、锁存、复位、单位、结构体字段位置，以及继承自前文的输入均计入核对。
- HLR-4383 覆盖多路离散输出。FuelVlv、Exciter 等局部脚本只能证明各自输出，完整需求的其余输出需定位到对应模块脚本。
- HLR-4384 包括 O_FSVCmd 和 O_StarterSpeedCommand 两个模拟输出，分别定位到 FuelCommand 与 StarterSpeedCommandControl。
- TC417_CASE001/002/003 是初值分析用例，不能凭空伪造输入 SET；要说明相应初始化与可观察变量。
- 用例中的图片公式仍需在具体工况核对时读取，不能只依据 DESCRIPTION 推断公式。
- 修改只在副本中进行，文件名在扩展名前追加 _11.16；原始 Excel、模型与 .sss 均保留。
- 新副本的静态核对与重新仿真结果分开记录。

## 后续审查指南的固定查阅顺序

1. 通过需求号查下方材料索引，打开高级需求.xlsx 对应行，说明需求要求。
2. 打开对应 TC 的 III Test Cases 工作表，搜索 CASE 编号，查看 DESCRIPTION 及对应 HLR 的步骤。
3. 通过最终指南的脚本名、Scenario 标识及行号，定位到 11.16 副本。
4. 先展示 SET/复位/计时，再展示 CHECK，说明每项条件如何对应 CASE。
5. 展示该副本实际重跑后的结果；尚未重跑时明确说明待仿真。

## 模块索引

| 模块 | 清单行 | 需求记录数 | 清单给出的脚本名 |
|---|---:|---:|---|
| FlightNumberProcessed | 2 | 17 | FlightNumberProcessed.sss |
| MachNumberValueProcessed | 3 | 9 | MachNumberValueProcessed.sss |
| FuelCommand | 4 | 12 | FuelCommand.SSS |
| FuelCtrLoopSelServoCmd | 5 | 10 | FuelCommand.SSS |
| IgnitionCommand | 6 | 5 | FuelCommand.SSS |
| LightOffCheck | 7 | 1 | FuelCommand.SSS |
| ManifoldFillCommand | 8 | 7 | FuelCommand.SSS |
| StarterSpeedCommandControl | 9 | 5 | StarterSpeedCommandControl.SSS |
| StartFuelCommandSelection | 10 | 14 | FuelCommand.SSS |
| StartPIControlEGT | 11 | 4 | FuelCommand.SSS |
| StartPIControlNdot | 12 | 4 | FuelCommand.SSS |
| StartSequenceEnableFuelCmd | 13 | 15 | FuelCommand.SSS |
| SteadyStatePIControlSpeed | 14 | 7 | FuelCommand.SSS |
| DoorNotPinnedOpenAtWatch | 15 | 9 | DoorNotPinnedOpenAtWatch.sss<br>WrapAroundTestSequence 3.sss<br>WrapAroundTestSequence 4.sss<br>WrapAroundTestSequence 5.sss |
| ExciterControl | 16 | 8 | ExciterControl.sss |
| FuelVlv1_2Control | 17 | 32 | FuelVlv1_2Control.sss |


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_工况逐段对齐\差异与验证边界_11.16.md ==========
mtime=2026-11-16 20:17 size=4.4KB
# 差异与验证边界（11.16）

已按用户指定的新基线制作副本。以下条目需要在现场回答或回归时保留，不能用“已通过”覆盖差异。

## HLR-2066

用户已确认采用需求600ms。TC060_CASE014/015写500ms，保留为CASE差异，不声明二者一致。

## HLR-3070

新增直接差分检查；结合3074的百分比/errNdot比例一起重跑。

## HLR-3074

新增检查严格采用TC公式图片中的errNdot=(SPT-Ndot)*100。首点P=5.45、EngineSpd=0、FuelCmdLast=100时预期312；本地模型公式/参数存在差异。

## HLR-3075

新增表值检查。需求Kp=[1,2,3]、Ki=[3,7,1]；本地可读模型表为Kp=[1.35,1.35,1.35]、Ki=[5,5,5]，需核实运行模型。

## HLR-3124

需求KpSpd表为[20,40]；本地可读模型常量KP=[1,1]、KI=[2,2]且连接与探针命名有交叉，补充脚本坚持需求预期。

## HLR-3125

需求KiSpd表为[30,80]；本地模型参数不同，需与实际仿真版本核实。

## HLR-3123

新增直接PI/限幅检查，预期按需求表；本地模型参数不同，不能沿用旧通过报告。

## HLR-4705

新增C_StartState且StartSpdInStart=0的缺失工况。需重跑关注零指令分支和变化率状态，不能沿用旧通过结果。

## HLR-1537

TC107_CASE003第405行：AirSpdData=100、AltData=28727时0.264。原脚本0.246已在副本改为0.264，必须重跑确认。

## HLR-5074

本根节点直接输入I_A429MachData，最终MachData还受0.99限幅；现有CHECK不能单独证明接收解析层的0..4限幅。需另引用接口层证据。

## HLR-1497

主Door实际6次不匹配；3/4/5文件现直接CHECK已有MissMatchNum探针，明确TC009的次数前提。但这些反馈序列不等于TC073_CASE055/061/062/063的指定反馈/累计值，故不再贴1497对应CASE。按用户确认不扩充Door缺失前提测试，此项指定CASE仍需外部证据。

## HLR-1483

Door本根节点没有FADECState/FC195输入；按用户确认在其他模型验证前提。此处只证明本节点输入/输出序列。

## HLR-1496

Door状态与FC195前提由其他模型验证；本脚本保留六种控制指令的输出顺序。

## HLR-3722

TC073_CASE019的FC195=TRUE前提本根节点不能设置；按用户确认由其他模型验证。

## HLR-4383

本批只直接展示FuelVlv1/2和Exciter输出；同需求的其余离散输出属于本清单之外的节点，需引用对应模块证据。

## HLR-3058

新增RateLmtLiteDel直接检查及调用参数说明。目标9为常量，单靠常量稳态CHECK不能证明完整双向1pph/s变化率，需要算法/调用分析证据。

## HLR-3049

TC078_CASE009 DESCRIPTION写温差>100且FALSE；同CASE第551-553行写温差<100且FALSE。按需求和执行步骤核对，并保留该文档差异。

## HLR-3120

TC078_CASE002 DESCRIPTION写NBPTActive=TRUE，正文第131-132行写FALSE；父脚本保留正文条件，补充脚本分别检查真假分支。

## HLR-3138

TC417_CASE003是分析用例，且第47行误写HLR-3128；按CASE顶部HLR-3138及初值原文10核对，新增独立Record可观察检查。

## HLR-3127

TC417_CASE002为初值分析，结合FuelCtrLoopSelServoCmd的初值定义和补充脚本首次FuelCmd=0核对。

## HLR-4652

TC417_CASE001为初值分析，父脚本首次增加EGT0=0的CHECK，并需结合初值定义审查。

## HLR-3122

HLR3122文字将upper/lower分别写为-0.2/+0.2，顺序颠倒。新增脚本采用变化率区间[-0.2,+0.2]%/s，即20ms每拍0.004个百分点；本地模型C_SPDRL=0.002，还需结合模型内部百分比/归一化单位核实。


## 本次逐段对齐修订

本目录现为23份3s、20份STP。增加5份真正PowerUp状态的TC060_CASE001/002/009/021/028独立脚本；原Run过流段保留O_FuelVlv保护检查，不再贴要求PowerUp的故障CASE。关键输入在各段显式SET；重复设置相同输入不增加cycle，也不复位节点内部状态。

Flight/Mach的CASE005前增加Watch正常接收步骤；正常接收段显式采用Watch；Flight的SSM=2透传条件显式设置。TC060_CASE016的短故障改为480ms。Door仅增加已有次数探针CHECK，没有增加FADECState/FC195输入。起动脚本首段显式设置PowerUp/零指令。

旧交付目录保留；本次所有改动仅在新副本中。23份新版未进行SCADE仿真，旧报告不适用于本批改动。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_工况逐段对齐\查阅指南_11.16.md ==========
mtime=2026-11-16 20:17 size=5.5KB
# 11.16 工况逐段对齐版查阅指南

本目录为本次新副本：23份3s、20份STP入口。原目录和10份原始3s未改。18份已有交付脚本逐段重排，另有5份TC060上电状态独立脚本。请使用本目录中的新版文件。

## 现场查阅

1. 打开“审查索引_11.16.html”，输入需求尾号（如3666），或TC049_CASE005。
2. 展示需求原文及其来源行；再打开索引所列TC Excel的第三个sheet“III Test Cases”，定位CASE起始行及该需求对应验证点。一个CASE有多个需求，只说明本需求对应部分。
3. 打开对应3s行号：先看紧邻的三行Scenario Description / Trace / TC，再展示下面的SET、CHECK和cycle。不同状态、SSM、反馈或输出分支已分段。当前输入在各段显式SET；计时、锁存、积分、差分仍按同一文件前后顺序执行。
4. 最后展示新版脚本实际重跑的报告。旧Passed只属于旧文件；本次仅完成静态核对，未运行SCADE。

可按这句话回答：“这条需求要求……；追溯对应TC…CASE…中的这一项。这里SET……，经过……拍，在这一行CHECK……；此前的计时/锁存准备在同一文件这些行。新版重跑结果是……。”

## 3666的具体位置

需求原文在《高级需求.xlsx》TempDeriveExcel第1676行；追溯对应TC049_CASE001与CASE005。

- CASE001：先PowerUp复位、Watch正常接收，再转IBIT停止接收Label374。对应3s局部块起始行：61, 87, 113；明确SET `C_IBITState`、`I_Label374NotRecvFlag true`，检查FltNum2Status从VALID变为TIMEOUT。
- CASE005：先PowerUp复位，增加Watch正常接收且VALID的一拍，再在Watch停止接收。对应块起始行：191, 217, 243；明确SET `C_WatchState`、`I_Label374NotRecvFlag true`。该段已不再误标为IBIT工况。
- 两段均有249拍等待、随后一拍VALID、再一拍TIMEOUT的检查。需要同时展示停收SET、前后状态和计时边界，不能只指最后的TIMEOUT。

## 从哪里运行

用“3s文件”内对应的新版STP入口，或在同一根节点中导入新版SSS。5份 `FuelVlv1_2Control_TC060_CASE…_11.16.sss` 必须各自在新仿真/新Record初始状态运行，用来验证TC060_CASE001、002、009、021、028要求的PowerUp状态，不与主文件串接。

Fuel补充目录的8份文件各自在对应子节点独立运行；每份文件必须从头执行，文件内的差分、PI、限幅和积分前值不能跳过。ManifoldFillCold和ManifoldFillWarm也分别从初始状态运行。StartPIControlNdot的数学链和检查都在自己的文件内，查这部分无需借父FuelCommand的CHECK代替。

## 本次调整

- Trace/TC紧邻本组工况，3s中没有说明正文、编号标题或其他备注，只有规定的三行注释。
- 原FuelCommand里未直接CHECK的PI、填充、选择器等Trace已移至实际子节点检查；Watch、PowerUp、IBIT、Shutdown和Disable分别标实际分支。原有辅助分支采用其真实需求号，如4850/4853/4854/4855，不冒充2023。
- 航班号和Mach的Watch停收前显式增加正常接收一拍；IBIT/Watch计时分别匹配CASE001/005；航班号透传分支显式设置SSM=2。
- 燃油阀SBITFinished=true采用5070；Start指令true/false、过流保护、备份关车前后500ms分开。TC060上电故障不再用Run状态冒充。CASE016不足500ms的两路故障采用480ms。
- Door未新增FADECState/FC195输入条件。仅在已有3/4/5反馈序列中增加现有MissMatchNum探针的直接CHECK，明确TC009的次数前提。主Door反馈共6次不匹配，不再冒充CASE073_013的零不匹配点，也不再贴1497的四条不同反馈CASE。

## 必须保留的边界

- HLR2066：用户确认用600ms；CASE014/015写500ms，差异写在本目录外部记录，不放入3s。
- HLR5074：本节点CHECK最终MachData不能证明解析层0..4限制，已去掉不成立的Trace。需引用接口层模型证据。
- HLR1497：现有反馈序列不等于CASE073_055/061/062/063规定的反馈/累计值，未在3s里贴这些CASE；仍需其他模型的对应证据。Door的FADECState/FC195前提按用户确认由其他模型验证。
- HLR4383：本批只有FuelVlv1/2及Exciter输出，其余输出由相应模块验证。
- Ndot、稳态PI等补充脚本按需求/CASE公式和表值检查；本地V7.3.2可读模型存在参数/公式差异。零起动指令、Mach0.264点也需重跑。不能把CHECK改成当前模型输出以掩盖差异。
- TC417三个CASE是ANALYSIS；动态初值观察是辅助证据，还需展示初值定义。详细差异见“差异与验证边界_11.16.md”。

## 时间与单位

本地周期为20ms。COUNTTIME首个条件成立采样记作相对0ms；5000ms对应第251个连续成立采样，前一采样为4980ms。600ms同理对应第31个采样。`cycle N`后下一组CHECK的位置应结合首个成立采样计算；没有`sustain`的CHECK只用于其声明的采样点，不能宣称对整个等待区间逐拍检查。

FuelCommand的回采电流使用A、O_FSVCmd使用mA；Exciter/FuelVlv回采电流使用mA。EngineSpd=1.0代表100%；稳态EngineSpdCmd探针使用百分数。压力为psia。

## 验证范围

已静态核对23份SSS的三行格式与相邻位置、指令/接口、结构体字段数、关键状态及SSM条件、追溯编号、当前行号、20份STP的引用与唯一OID；10份原始脚本哈希未变。没有运行SCADE仿真，没有修改模型。定位和局部匹配不等于所有CASE的全部HIL步骤或全系统输出都已验证。


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_工况逐段对齐\核对记录\局部追溯位置_11.16.md ==========
mtime=2026-11-16 20:17 size=49.4KB
# 局部追溯位置（11.16）

以下是当前脚本中实际标记的位置，不代表每个CASE全部步骤的覆盖。

| 需求 | CASE | 3s及局部块起始行 |
|---|---|---|
|392|TC059_CASE001|FuelVlv1_2Control_11.16.sss:1；FuelVlv1_2Control_11.16.sss:33；FuelVlv1_2Control_11.16.sss:54；FuelVlv1_2Control_11.16.sss:78；FuelVlv1_2Control_11.16.sss:100|
|392|TC059_CASE022|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|392|TC059_CASE009|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|392|TC059_CASE014|FuelVlv1_2Control_11.16.sss:1；FuelVlv1_2Control_11.16.sss:33；FuelVlv1_2Control_11.16.sss:54；FuelVlv1_2Control_11.16.sss:78；FuelVlv1_2Control_11.16.sss:100|
|448|TC065_CASE001|ExciterControl_11.16.sss:380|
|448|TC065_CASE003|ExciterControl_11.16.sss:277；ExciterControl_11.16.sss:292；ExciterControl_11.16.sss:307；ExciterControl_11.16.sss:322；ExciterControl_11.16.sss:337；ExciterControl_11.16.sss:352|
|1398|TC022_CASE001|MachNumberValueProcessed_11.16.sss:190；MachNumberValueProcessed_11.16.sss:205；MachNumberValueProcessed_11.16.sss:220；MachNumberValueProcessed_11.16.sss:235|
|1398|TC022_CASE007|MachNumberValueProcessed_11.16.sss:175；MachNumberValueProcessed_11.16.sss:250；MachNumberValueProcessed_11.16.sss:325；MachNumberValueProcessed_11.16.sss:340|
|1398|TC022_CASE005|MachNumberValueProcessed_11.16.sss:265；MachNumberValueProcessed_11.16.sss:280；MachNumberValueProcessed_11.16.sss:295；MachNumberValueProcessed_11.16.sss:310|
|1424|TC073_CASE013|DoorNotPinnedOpenAtWatch_11.16.sss:302；DoorNotPinnedOpenAtWatch_11.16.sss:317；DoorNotPinnedOpenAtWatch_11.16.sss:332|
|1425|TC073_CASE021|DoorNotPinnedOpenAtWatch_11.16.sss:347；DoorNotPinnedOpenAtWatch_11.16.sss:362；DoorNotPinnedOpenAtWatch_11.16.sss:377；DoorNotPinnedOpenAtWatch_11.16.sss:392；DoorNotPinnedOpenAtWatch_11.16.sss:407；DoorNotPinnedOpenAtWatch_11.16.sss:422；DoorNotPinnedOpenAtWatch_11.16.sss:437；DoorNotPinnedOpenAtWatch_11.16.sss:452；DoorNotPinnedOpenAtWatch_11.16.sss:467；DoorNotPinnedOpenAtWatch_11.16.sss:482；DoorNotPinnedOpenAtWatch_11.16.sss:542；DoorNotPinnedOpenAtWatch_11.16.sss:557；DoorNotPinnedOpenAtWatch_11.16.sss:572；DoorNotPinnedOpenAtWatch_11.16.sss:587；DoorNotPinnedOpenAtWatch_11.16.sss:602；DoorNotPinnedOpenAtWatch_11.16.sss:632|
|1425|TC073_CASE026|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1427|TC073_CASE026|DoorNotPinnedOpenAtWatch_11.16.sss:497；DoorNotPinnedOpenAtWatch_11.16.sss:512|
|1433|TC073_CASE035|DoorNotPinnedOpenAtWatch_11.16.sss:527；DoorNotPinnedOpenAtWatch_11.16.sss:617|
|1483|TC073_CASE013|DoorNotPinnedOpenAtWatch_11.16.sss:1；DoorNotPinnedOpenAtWatch_11.16.sss:17|
|1496|TC073_CASE013|DoorNotPinnedOpenAtWatch_11.16.sss:32；DoorNotPinnedOpenAtWatch_11.16.sss:47；DoorNotPinnedOpenAtWatch_11.16.sss:62；DoorNotPinnedOpenAtWatch_11.16.sss:77；DoorNotPinnedOpenAtWatch_11.16.sss:92；DoorNotPinnedOpenAtWatch_11.16.sss:107；DoorNotPinnedOpenAtWatch_11.16.sss:122；DoorNotPinnedOpenAtWatch_11.16.sss:137；DoorNotPinnedOpenAtWatch_11.16.sss:152；DoorNotPinnedOpenAtWatch_11.16.sss:167；DoorNotPinnedOpenAtWatch_11.16.sss:182；DoorNotPinnedOpenAtWatch_11.16.sss:197；DoorNotPinnedOpenAtWatch_11.16.sss:212；DoorNotPinnedOpenAtWatch_11.16.sss:227；DoorNotPinnedOpenAtWatch_11.16.sss:242；DoorNotPinnedOpenAtWatch_11.16.sss:257；DoorNotPinnedOpenAtWatch_11.16.sss:272；DoorNotPinnedOpenAtWatch_11.16.sss:287|
|1497|TC009_CASE006|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC073_CASE013|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC073_CASE063|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC073_CASE061|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC073_CASE055|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC009_CASE008|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC009_CASE007|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1497|TC073_CASE062|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|1517|TC107_CASE002|MachNumberValueProcessed_11.16.sss:738；MachNumberValueProcessed_11.16.sss:752；MachNumberValueProcessed_11.16.sss:766；MachNumberValueProcessed_11.16.sss:780；MachNumberValueProcessed_11.16.sss:794；MachNumberValueProcessed_11.16.sss:808；MachNumberValueProcessed_11.16.sss:822；MachNumberValueProcessed_11.16.sss:836；MachNumberValueProcessed_11.16.sss:850；MachNumberValueProcessed_11.16.sss:864；MachNumberValueProcessed_11.16.sss:878；MachNumberValueProcessed_11.16.sss:892；MachNumberValueProcessed_11.16.sss:906；MachNumberValueProcessed_11.16.sss:920；MachNumberValueProcessed_11.16.sss:934；MachNumberValueProcessed_11.16.sss:948；MachNumberValueProcessed_11.16.sss:962；MachNumberValueProcessed_11.16.sss:976|
|1517|TC089_CASE005|MachNumberValueProcessed_11.16.sss:485；MachNumberValueProcessed_11.16.sss:500；MachNumberValueProcessed_11.16.sss:514；MachNumberValueProcessed_11.16.sss:528；MachNumberValueProcessed_11.16.sss:542；MachNumberValueProcessed_11.16.sss:556；MachNumberValueProcessed_11.16.sss:570；MachNumberValueProcessed_11.16.sss:584；MachNumberValueProcessed_11.16.sss:598；MachNumberValueProcessed_11.16.sss:612；MachNumberValueProcessed_11.16.sss:626；MachNumberValueProcessed_11.16.sss:640；MachNumberValueProcessed_11.16.sss:654；MachNumberValueProcessed_11.16.sss:668；MachNumberValueProcessed_11.16.sss:682；MachNumberValueProcessed_11.16.sss:696；MachNumberValueProcessed_11.16.sss:710；MachNumberValueProcessed_11.16.sss:724；MachNumberValueProcessed_11.16.sss:738；MachNumberValueProcessed_11.16.sss:752；MachNumberValueProcessed_11.16.sss:766；MachNumberValueProcessed_11.16.sss:780；MachNumberValueProcessed_11.16.sss:794；MachNumberValueProcessed_11.16.sss:808；MachNumberValueProcessed_11.16.sss:822；MachNumberValueProcessed_11.16.sss:836；MachNumberValueProcessed_11.16.sss:850；MachNumberValueProcessed_11.16.sss:864；MachNumberValueProcessed_11.16.sss:878；MachNumberValueProcessed_11.16.sss:892；MachNumberValueProcessed_11.16.sss:906；MachNumberValueProcessed_11.16.sss:920；MachNumberValueProcessed_11.16.sss:934；MachNumberValueProcessed_11.16.sss:948；MachNumberValueProcessed_11.16.sss:962；MachNumberValueProcessed_11.16.sss:976|
|1517|TC107_CASE001|MachNumberValueProcessed_11.16.sss:485；MachNumberValueProcessed_11.16.sss:500；MachNumberValueProcessed_11.16.sss:514；MachNumberValueProcessed_11.16.sss:528；MachNumberValueProcessed_11.16.sss:542；MachNumberValueProcessed_11.16.sss:556；MachNumberValueProcessed_11.16.sss:570；MachNumberValueProcessed_11.16.sss:584；MachNumberValueProcessed_11.16.sss:598；MachNumberValueProcessed_11.16.sss:612；MachNumberValueProcessed_11.16.sss:626；MachNumberValueProcessed_11.16.sss:640；MachNumberValueProcessed_11.16.sss:654；MachNumberValueProcessed_11.16.sss:668；MachNumberValueProcessed_11.16.sss:682；MachNumberValueProcessed_11.16.sss:696；MachNumberValueProcessed_11.16.sss:710；MachNumberValueProcessed_11.16.sss:724|
|1537|TC107_CASE003|MachNumberValueProcessed_11.16.sss:990；MachNumberValueProcessed_11.16.sss:1004；MachNumberValueProcessed_11.16.sss:1018；MachNumberValueProcessed_11.16.sss:1032；MachNumberValueProcessed_11.16.sss:1046；MachNumberValueProcessed_11.16.sss:1060；MachNumberValueProcessed_11.16.sss:1074；MachNumberValueProcessed_11.16.sss:1088；MachNumberValueProcessed_11.16.sss:1102；MachNumberValueProcessed_11.16.sss:1116；MachNumberValueProcessed_11.16.sss:1130；MachNumberValueProcessed_11.16.sss:1144；MachNumberValueProcessed_11.16.sss:1158；MachNumberValueProcessed_11.16.sss:1172；MachNumberValueProcessed_11.16.sss:1186；MachNumberValueProcessed_11.16.sss:1200；MachNumberValueProcessed_11.16.sss:1214；MachNumberValueProcessed_11.16.sss:1228；MachNumberValueProcessed_11.16.sss:1242；MachNumberValueProcessed_11.16.sss:1256；MachNumberValueProcessed_11.16.sss:1270；MachNumberValueProcessed_11.16.sss:1284；MachNumberValueProcessed_11.16.sss:1298；MachNumberValueProcessed_11.16.sss:1312；MachNumberValueProcessed_11.16.sss:1326；MachNumberValueProcessed_11.16.sss:1340；MachNumberValueProcessed_11.16.sss:1354；MachNumberValueProcessed_11.16.sss:1368；MachNumberValueProcessed_11.16.sss:1382；MachNumberValueProcessed_11.16.sss:1396；MachNumberValueProcessed_11.16.sss:1410；MachNumberValueProcessed_11.16.sss:1424|
|1537|TC089_CASE007|MachNumberValueProcessed_11.16.sss:990；MachNumberValueProcessed_11.16.sss:1004；MachNumberValueProcessed_11.16.sss:1018；MachNumberValueProcessed_11.16.sss:1032；MachNumberValueProcessed_11.16.sss:1046；MachNumberValueProcessed_11.16.sss:1060；MachNumberValueProcessed_11.16.sss:1074；MachNumberValueProcessed_11.16.sss:1088；MachNumberValueProcessed_11.16.sss:1102；MachNumberValueProcessed_11.16.sss:1116；MachNumberValueProcessed_11.16.sss:1130；MachNumberValueProcessed_11.16.sss:1144；MachNumberValueProcessed_11.16.sss:1158；MachNumberValueProcessed_11.16.sss:1172；MachNumberValueProcessed_11.16.sss:1186；MachNumberValueProcessed_11.16.sss:1200；MachNumberValueProcessed_11.16.sss:1214；MachNumberValueProcessed_11.16.sss:1228；MachNumberValueProcessed_11.16.sss:1242；MachNumberValueProcessed_11.16.sss:1256；MachNumberValueProcessed_11.16.sss:1270；MachNumberValueProcessed_11.16.sss:1284；MachNumberValueProcessed_11.16.sss:1298；MachNumberValueProcessed_11.16.sss:1312；MachNumberValueProcessed_11.16.sss:1326；MachNumberValueProcessed_11.16.sss:1340；MachNumberValueProcessed_11.16.sss:1354；MachNumberValueProcessed_11.16.sss:1368；MachNumberValueProcessed_11.16.sss:1382；MachNumberValueProcessed_11.16.sss:1396；MachNumberValueProcessed_11.16.sss:1410；MachNumberValueProcessed_11.16.sss:1424|
|1540|TC089_CASE004|MachNumberValueProcessed_11.16.sss:355；MachNumberValueProcessed_11.16.sss:370；MachNumberValueProcessed_11.16.sss:385；MachNumberValueProcessed_11.16.sss:428；MachNumberValueProcessed_11.16.sss:442；MachNumberValueProcessed_11.16.sss:456；MachNumberValueProcessed_11.16.sss:470|
|1544|TC089_CASE004|MachNumberValueProcessed_11.16.sss:400；MachNumberValueProcessed_11.16.sss:414|
|1551|TC009_CASE008|WrapAroundTestSequence 5_11.16.sss:1|
|1551|TC009_CASE006|WrapAroundTestSequence 3_11.16.sss:1|
|1551|TC009_CASE007|WrapAroundTestSequence 4_11.16.sss:1|
|1759|TC060_CASE001|FuelVlv1_2Control_TC060_CASE001_11.16.sss:1|
|1759|TC060_CASE009|FuelVlv1_2Control_TC060_CASE009_11.16.sss:1|
|1759|TC060_CASE002|FuelVlv1_2Control_TC060_CASE002_11.16.sss:1|
|1760|TC060_CASE028|FuelVlv1_2Control_TC060_CASE028_11.16.sss:1|
|1760|TC060_CASE021|FuelVlv1_2Control_TC060_CASE021_11.16.sss:1|
|1760|TC060_CASE022|FuelVlv1_2Control_11.16.sss:1；FuelVlv1_2Control_11.16.sss:33；FuelVlv1_2Control_11.16.sss:54；FuelVlv1_2Control_11.16.sss:78；FuelVlv1_2Control_11.16.sss:100|
|1760|TC060_CASE024|FuelVlv1_2Control_11.16.sss:350；FuelVlv1_2Control_11.16.sss:379；FuelVlv1_2Control_11.16.sss:399；FuelVlv1_2Control_11.16.sss:418；FuelVlv1_2Control_11.16.sss:437|
|1760|TC060_CASE023|FuelVlv1_2Control_11.16.sss:217；FuelVlv1_2Control_11.16.sss:241；FuelVlv1_2Control_11.16.sss:261；FuelVlv1_2Control_11.16.sss:285；FuelVlv1_2Control_11.16.sss:307|
|1761|TC060_CASE011|FuelVlv1_2Control_11.16.sss:350；FuelVlv1_2Control_11.16.sss:379|
|1761|TC060_CASE010|FuelVlv1_2Control_11.16.sss:1721|
|1761|TC060_CASE012|FuelVlv1_2Control_11.16.sss:1775|
|2023|TC078_CASE019|FuelCommand_11.16.sss:1；FuelCommand_11.16.sss:31；FuelCommand_11.16.sss:61|
|2026|TC078_CASE002|FuelCommand_11.16.sss:1511；FuelCommand_11.16.sss:1540；FuelCommand_11.16.sss:1569；FuelCommand_11.16.sss:1598；FuelCommand_11.16.sss:1627；FuelCommand_11.16.sss:2454；FuelCommand_11.16.sss:2581|
|2026|TC078_CASE003|FuelCommand_11.16.sss:1656；FuelCommand_11.16.sss:2475；FuelCommand_11.16.sss:2496；FuelCommand_11.16.sss:2517|
|2026|TC078_CASE008|FuelCommand_11.16.sss:525；FuelCommand_11.16.sss:554；FuelCommand_11.16.sss:583；FuelCommand_11.16.sss:1337；FuelCommand_11.16.sss:2152；FuelCommand_11.16.sss:2173；FuelCommand_11.16.sss:2237|
|2026|TC078_CASE001|FuelCommand_11.16.sss:1453|
|2026|TC078_CASE012|FuelCommand_11.16.sss:293；FuelCommand_11.16.sss:351；FuelCommand_11.16.sss:409；FuelCommand_11.16.sss:438；FuelCommand_11.16.sss:467；FuelCommand_11.16.sss:496|
|2026|TC078_CASE009|FuelCommand_11.16.sss:641；FuelCommand_11.16.sss:670；FuelCommand_11.16.sss:699；FuelCommand_11.16.sss:728；FuelCommand_11.16.sss:757；FuelCommand_11.16.sss:786；FuelCommand_11.16.sss:815；FuelCommand_11.16.sss:844；FuelCommand_11.16.sss:873；FuelCommand_11.16.sss:902；FuelCommand_11.16.sss:931；FuelCommand_11.16.sss:960；FuelCommand_11.16.sss:989；FuelCommand_11.16.sss:1018；FuelCommand_11.16.sss:1047；FuelCommand_11.16.sss:1076；FuelCommand_11.16.sss:1105；FuelCommand_11.16.sss:1134；FuelCommand_11.16.sss:1163；FuelCommand_11.16.sss:1192；FuelCommand_11.16.sss:1221；FuelCommand_11.16.sss:1250；FuelCommand_11.16.sss:1279；FuelCommand_11.16.sss:1308；FuelCommand_11.16.sss:1366；FuelCommand_11.16.sss:1714|
|2026|TC078_CASE007|FuelCommand_11.16.sss:2258|
|2026|TC078_CASE006|FuelCommand_11.16.sss:1424|
|2027|TC078_CASE033|FuelCommand_11.16.sss:206；FuelCommand_11.16.sss:264；FuelCommand_11.16.sss:322；FuelCommand_11.16.sss:380；FuelCommand_11.16.sss:612；FuelCommand_11.16.sss:1482；FuelCommand_11.16.sss:1685；FuelCommand_11.16.sss:1979；FuelCommand_11.16.sss:2088；FuelCommand_11.16.sss:2194；FuelCommand_11.16.sss:2279；FuelCommand_11.16.sss:2345；FuelCommand_11.16.sss:2411；FuelCommand_11.16.sss:2538；FuelCommand_11.16.sss:2623；FuelCommand_11.16.sss:2750；FuelCommand_11.16.sss:2877；FuelCommand_11.16.sss:3004；FuelCommand_11.16.sss:3110；FuelCommand_11.16.sss:3174；FuelCommand_11.16.sss:3305；FuelCommand_11.16.sss:3371；FuelCommand_11.16.sss:3441；FuelCommand_11.16.sss:3549；FuelCommand_11.16.sss:3657；FuelCommand_11.16.sss:3765；FuelCommand_11.16.sss:3850；FuelCommand_11.16.sss:3935；FuelCommand_11.16.sss:4020；FuelCommand_11.16.sss:4105；FuelCommand_11.16.sss:4190|
|2046|TC080_CASE006|StarterSpeedCommandControl_11.16.sss:29|
|2046|TC080_CASE005|StarterSpeedCommandControl_11.16.sss:1；StarterSpeedCommandControl_11.16.sss:11；StarterSpeedCommandControl_11.16.sss:20；StarterSpeedCommandControl_11.16.sss:38；StarterSpeedCommandControl_11.16.sss:146；StarterSpeedCommandControl_11.16.sss:155；StarterSpeedCommandControl_11.16.sss:164；StarterSpeedCommandControl_11.16.sss:173|
|2066|TC060_CASE014|FuelVlv1_2Control_11.16.sss:878；FuelVlv1_2Control_11.16.sss:911|
|2066|TC060_CASE016|FuelVlv1_2Control_11.16.sss:1135|
|2066|TC060_CASE015|FuelVlv1_2Control_11.16.sss:1009|
|2316|TC079_CASE043|FuelCommand_11.16.sss:3808；FuelCommand_11.16.sss:3829|
|2316|TC079_CASE044|FuelCommand_11.16.sss:3700；FuelCommand_11.16.sss:3722；FuelCommand_11.16.sss:3744|
|2316|TC079_CASE022|FuelCommand_11.16.sss:3414|
|2411|TC079_CASE018|FuelCommand_11.16.sss:3484；FuelCommand_11.16.sss:3506；FuelCommand_11.16.sss:3528|
|2411|TC079_CASE022|FuelCommand_11.16.sss:3414|
|2411|TC079_CASE019|FuelCommand_11.16.sss:3592；FuelCommand_11.16.sss:3614；FuelCommand_11.16.sss:3636|
|2429|TC079_CASE051|FuelCommand_11.16.sss:4148；FuelCommand_11.16.sss:4169|
|2429|TC079_CASE050|FuelCommand_11.16.sss:4063；FuelCommand_11.16.sss:4084|
|2429|TC079_CASE022|FuelCommand_11.16.sss:3414|
|2429|TC079_CASE048|FuelCommand_11.16.sss:3893；FuelCommand_11.16.sss:3914|
|2429|TC079_CASE049|FuelCommand_11.16.sss:3978；FuelCommand_11.16.sss:3999|
|2441|TC079_CASE022|FuelCommand_11.16.sss:3414|
|2441|TC079_CASE055|FuelCommand_11.16.sss:4233；FuelCommand_11.16.sss:4254|
|2469|TC079_CASE001|FuelCommand_11.16.sss:2666；FuelCommand_11.16.sss:2687；FuelCommand_11.16.sss:2708；FuelCommand_11.16.sss:2729|
|2481|TC079_CASE030|FuelCommand_11.16.sss:3153|
|2481|TC079_CASE025|FuelCommand_11.16.sss:3047；FuelCommand_11.16.sss:3068；FuelCommand_11.16.sss:3089|
|2523|TC079_CASE009|FuelCommand_11.16.sss:2793；FuelCommand_11.16.sss:2814；FuelCommand_11.16.sss:2835；FuelCommand_11.16.sss:2856|
|2523|TC079_CASE010|FuelCommand_11.16.sss:2920；FuelCommand_11.16.sss:2941；FuelCommand_11.16.sss:2962；FuelCommand_11.16.sss:2983|
|2572|TC066_CASE001|ExciterControl_11.16.sss:530；ExciterControl_11.16.sss:546；ExciterControl_11.16.sss:559；ExciterControl_11.16.sss:572；ExciterControl_11.16.sss:585；ExciterControl_11.16.sss:598；ExciterControl_11.16.sss:611|
|2572|TC066_CASE002|ExciterControl_11.16.sss:624|
|2574|TC066_CASE004|ExciterControl_11.16.sss:93；ExciterControl_11.16.sss:650；ExciterControl_11.16.sss:666；ExciterControl_11.16.sss:679；ExciterControl_11.16.sss:692；ExciterControl_11.16.sss:705；ExciterControl_11.16.sss:718|
|2574|TC066_CASE005|ExciterControl_11.16.sss:744；ExciterControl_11.16.sss:758；ExciterControl_11.16.sss:775|
|3033|TC078_CASE010|ManifoldFillCold_11.16.sss:23|
|3033|TC078_CASE012|ManifoldFillCold_11.16.sss:14|
|3033|TC078_CASE009|ManifoldFillWarm_11.16.sss:14；ManifoldFillWarm_11.16.sss:23|
|3034|TC078_CASE009|ManifoldFillWarm_11.16.sss:1|
|3034|TC078_CASE010|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3034|TC078_CASE012|ManifoldFillCold_11.16.sss:1|
|3035|TC078_CASE012|ManifoldFillCold_11.16.sss:1；ManifoldFillCold_11.16.sss:14|
|3035|TC078_CASE009|ManifoldFillWarm_11.16.sss:1；ManifoldFillWarm_11.16.sss:14；ManifoldFillWarm_11.16.sss:23|
|3035|TC078_CASE010|ManifoldFillCold_11.16.sss:23|
|3049|TC078_CASE012|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3049|TC013_CASE023|FuelCommand_11.16.sss:525；FuelCommand_11.16.sss:554；FuelCommand_11.16.sss:583；FuelCommand_11.16.sss:1337；FuelCommand_11.16.sss:2066；FuelCommand_11.16.sss:2131|
|3049|TC078_CASE009|FuelCommand_11.16.sss:2214；FuelCommand_11.16.sss:2431；FuelCommand_11.16.sss:2558；FuelCommand_11.16.sss:2643；FuelCommand_11.16.sss:2770；FuelCommand_11.16.sss:2897；FuelCommand_11.16.sss:3024；FuelCommand_11.16.sss:3130；FuelCommand_11.16.sss:3194；FuelCommand_11.16.sss:3325；FuelCommand_11.16.sss:3391；FuelCommand_11.16.sss:3461；FuelCommand_11.16.sss:3569；FuelCommand_11.16.sss:3677；FuelCommand_11.16.sss:3785；FuelCommand_11.16.sss:3870；FuelCommand_11.16.sss:3955；FuelCommand_11.16.sss:4040；FuelCommand_11.16.sss:4125；FuelCommand_11.16.sss:4210|
|3049|TC013_CASE035|FuelCommand_11.16.sss:2044|
|3049|TC078_CASE010|FuelCommand_11.16.sss:1999；FuelCommand_11.16.sss:2108；FuelCommand_11.16.sss:2214；FuelCommand_11.16.sss:2299；FuelCommand_11.16.sss:2322；FuelCommand_11.16.sss:2365；FuelCommand_11.16.sss:2388；FuelCommand_11.16.sss:2431；FuelCommand_11.16.sss:2558；FuelCommand_11.16.sss:2643；FuelCommand_11.16.sss:2770；FuelCommand_11.16.sss:2897；FuelCommand_11.16.sss:3024；FuelCommand_11.16.sss:3130；FuelCommand_11.16.sss:3194；FuelCommand_11.16.sss:3325；FuelCommand_11.16.sss:3391；FuelCommand_11.16.sss:3461；FuelCommand_11.16.sss:3569；FuelCommand_11.16.sss:3677；FuelCommand_11.16.sss:3785；FuelCommand_11.16.sss:3870；FuelCommand_11.16.sss:3955；FuelCommand_11.16.sss:4040；FuelCommand_11.16.sss:4125；FuelCommand_11.16.sss:4210|
|3049|TC013_CASE021|FuelCommand_11.16.sss:1395；FuelCommand_11.16.sss:2022|
|3057|TC078_CASE010|IgnitionCommand_11.16.sss:1；IgnitionCommand_11.16.sss:32|
|3057|TC078_CASE011|IgnitionCommand_11.16.sss:12|
|3058|TC078_CASE011|IgnitionCommand_11.16.sss:12|
|3058|TC078_CASE010|IgnitionCommand_11.16.sss:1|
|3059|TC078_CASE009|IgnitionCommand_11.16.sss:22|
|3060|TC078_CASE011|IgnitionCommand_11.16.sss:12|
|3061|TC078_CASE010|IgnitionCommand_11.16.sss:1|
|3070|TC078_CASE008|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3070|TC078_CASE007|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3071|TC078_CASE007|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3071|TC078_CASE008|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3074|TC078_CASE007|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3074|TC078_CASE008|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3075|TC078_CASE008|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3075|TC078_CASE007|StartPIControlNdot_11.16.sss:1；StartPIControlNdot_11.16.sss:22；StartPIControlNdot_11.16.sss:42；StartPIControlNdot_11.16.sss:62；StartPIControlNdot_11.16.sss:82；StartPIControlNdot_11.16.sss:102；StartPIControlNdot_11.16.sss:122；StartPIControlNdot_11.16.sss:142；StartPIControlNdot_11.16.sss:162；StartPIControlNdot_11.16.sss:182；StartPIControlNdot_11.16.sss:202；StartPIControlNdot_11.16.sss:222|
|3083|TC078_CASE008|StartPIControlEGT_11.16.sss:1；StartPIControlEGT_11.16.sss:18；StartPIControlEGT_11.16.sss:34；StartPIControlEGT_11.16.sss:50；StartPIControlEGT_11.16.sss:66；StartPIControlEGT_11.16.sss:82|
|3084|TC078_CASE008|StartPIControlEGT_11.16.sss:1；StartPIControlEGT_11.16.sss:18；StartPIControlEGT_11.16.sss:34；StartPIControlEGT_11.16.sss:50；StartPIControlEGT_11.16.sss:66；StartPIControlEGT_11.16.sss:82|
|3086|TC078_CASE008|StartPIControlEGT_11.16.sss:1；StartPIControlEGT_11.16.sss:18；StartPIControlEGT_11.16.sss:34；StartPIControlEGT_11.16.sss:50；StartPIControlEGT_11.16.sss:66；StartPIControlEGT_11.16.sss:82|
|3088|TC078_CASE008|StartPIControlEGT_11.16.sss:1；StartPIControlEGT_11.16.sss:18；StartPIControlEGT_11.16.sss:34；StartPIControlEGT_11.16.sss:50；StartPIControlEGT_11.16.sss:66；StartPIControlEGT_11.16.sss:82|
|3096|TC078_CASE007|StartFuelCommandSelection_11.16.sss:236；StartFuelCommandSelection_11.16.sss:258；StartFuelCommandSelection_11.16.sss:280；StartFuelCommandSelection_11.16.sss:302；StartFuelCommandSelection_11.16.sss:324；StartFuelCommandSelection_11.16.sss:346；StartFuelCommandSelection_11.16.sss:368；StartFuelCommandSelection_11.16.sss:390；StartFuelCommandSelection_11.16.sss:412|
|3096|TC078_CASE008|StartFuelCommandSelection_11.16.sss:20；StartFuelCommandSelection_11.16.sss:42；StartFuelCommandSelection_11.16.sss:64；StartFuelCommandSelection_11.16.sss:86；StartFuelCommandSelection_11.16.sss:108；StartFuelCommandSelection_11.16.sss:130；StartFuelCommandSelection_11.16.sss:152；StartFuelCommandSelection_11.16.sss:174；StartFuelCommandSelection_11.16.sss:196|
|3098|TC078_CASE008|StartFuelCommandSelection_11.16.sss:20；StartFuelCommandSelection_11.16.sss:42；StartFuelCommandSelection_11.16.sss:64；StartFuelCommandSelection_11.16.sss:86；StartFuelCommandSelection_11.16.sss:108；StartFuelCommandSelection_11.16.sss:130；StartFuelCommandSelection_11.16.sss:152；StartFuelCommandSelection_11.16.sss:174；StartFuelCommandSelection_11.16.sss:196|
|3099|TC078_CASE007|StartFuelCommandSelection_11.16.sss:236；StartFuelCommandSelection_11.16.sss:258；StartFuelCommandSelection_11.16.sss:280；StartFuelCommandSelection_11.16.sss:302；StartFuelCommandSelection_11.16.sss:324；StartFuelCommandSelection_11.16.sss:346；StartFuelCommandSelection_11.16.sss:368；StartFuelCommandSelection_11.16.sss:390；StartFuelCommandSelection_11.16.sss:412|
|3100|TC078_CASE008|StartFuelCommandSelection_11.16.sss:20；StartFuelCommandSelection_11.16.sss:42；StartFuelCommandSelection_11.16.sss:64；StartFuelCommandSelection_11.16.sss:86；StartFuelCommandSelection_11.16.sss:108；StartFuelCommandSelection_11.16.sss:130；StartFuelCommandSelection_11.16.sss:152；StartFuelCommandSelection_11.16.sss:174；StartFuelCommandSelection_11.16.sss:196|
|3100|TC078_CASE007|StartFuelCommandSelection_11.16.sss:236；StartFuelCommandSelection_11.16.sss:258；StartFuelCommandSelection_11.16.sss:280；StartFuelCommandSelection_11.16.sss:302；StartFuelCommandSelection_11.16.sss:324；StartFuelCommandSelection_11.16.sss:346；StartFuelCommandSelection_11.16.sss:368；StartFuelCommandSelection_11.16.sss:390；StartFuelCommandSelection_11.16.sss:412|
|3101|TC078_CASE007|StartFuelCommandSelection_11.16.sss:1；StartFuelCommandSelection_11.16.sss:218；StartFuelCommandSelection_11.16.sss:434|
|3102|TC078_CASE008|StartFuelCommandSelection_11.16.sss:20；StartFuelCommandSelection_11.16.sss:42；StartFuelCommandSelection_11.16.sss:64；StartFuelCommandSelection_11.16.sss:86；StartFuelCommandSelection_11.16.sss:108；StartFuelCommandSelection_11.16.sss:130；StartFuelCommandSelection_11.16.sss:152；StartFuelCommandSelection_11.16.sss:174；StartFuelCommandSelection_11.16.sss:196|
|3103|TC078_CASE007|StartFuelCommandSelection_11.16.sss:236；StartFuelCommandSelection_11.16.sss:258；StartFuelCommandSelection_11.16.sss:280；StartFuelCommandSelection_11.16.sss:302；StartFuelCommandSelection_11.16.sss:324；StartFuelCommandSelection_11.16.sss:346；StartFuelCommandSelection_11.16.sss:368；StartFuelCommandSelection_11.16.sss:390；StartFuelCommandSelection_11.16.sss:412|
|3104|TC078_CASE007|StartFuelCommandSelection_11.16.sss:236；StartFuelCommandSelection_11.16.sss:258；StartFuelCommandSelection_11.16.sss:280；StartFuelCommandSelection_11.16.sss:302；StartFuelCommandSelection_11.16.sss:324；StartFuelCommandSelection_11.16.sss:346；StartFuelCommandSelection_11.16.sss:368；StartFuelCommandSelection_11.16.sss:390；StartFuelCommandSelection_11.16.sss:412；StartFuelCommandSelection_11.16.sss:452；StartFuelCommandSelection_11.16.sss:472|
|3105|TC078_CASE008|StartFuelCommandSelection_11.16.sss:20；StartFuelCommandSelection_11.16.sss:42；StartFuelCommandSelection_11.16.sss:64；StartFuelCommandSelection_11.16.sss:86；StartFuelCommandSelection_11.16.sss:108；StartFuelCommandSelection_11.16.sss:130；StartFuelCommandSelection_11.16.sss:152；StartFuelCommandSelection_11.16.sss:174；StartFuelCommandSelection_11.16.sss:196|
|3106|TC078_CASE008|StartFuelCommandSelection_11.16.sss:20；StartFuelCommandSelection_11.16.sss:42；StartFuelCommandSelection_11.16.sss:64；StartFuelCommandSelection_11.16.sss:86；StartFuelCommandSelection_11.16.sss:108；StartFuelCommandSelection_11.16.sss:130；StartFuelCommandSelection_11.16.sss:152；StartFuelCommandSelection_11.16.sss:174；StartFuelCommandSelection_11.16.sss:196|
|3106|TC078_CASE007|StartFuelCommandSelection_11.16.sss:236；StartFuelCommandSelection_11.16.sss:258；StartFuelCommandSelection_11.16.sss:280；StartFuelCommandSelection_11.16.sss:302；StartFuelCommandSelection_11.16.sss:324；StartFuelCommandSelection_11.16.sss:346；StartFuelCommandSelection_11.16.sss:368；StartFuelCommandSelection_11.16.sss:390；StartFuelCommandSelection_11.16.sss:412；StartFuelCommandSelection_11.16.sss:452；StartFuelCommandSelection_11.16.sss:472|
|3120|TC078_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3120|TC078_CASE003|SteadyStatePIControlSpeed_11.16.sss:38；SteadyStatePIControlSpeed_11.16.sss:56|
|3120|TC078_CASE001|SteadyStatePIControlSpeed_11.16.sss:1；SteadyStatePIControlSpeed_11.16.sss:20；SteadyStatePIControlSpeed_11.16.sss:74；SteadyStatePIControlSpeed_11.16.sss:92；SteadyStatePIControlSpeed_11.16.sss:110；SteadyStatePIControlSpeed_11.16.sss:128|
|3122|TC078_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3122|TC078_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3122|TC078_CASE003|SteadyStatePIControlSpeed_11.16.sss:38；SteadyStatePIControlSpeed_11.16.sss:56|
|3123|TC078_CASE003|SteadyStatePIControlSpeed_11.16.sss:38；SteadyStatePIControlSpeed_11.16.sss:56|
|3123|TC078_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3123|TC078_CASE001|SteadyStatePIControlSpeed_11.16.sss:1；SteadyStatePIControlSpeed_11.16.sss:20；SteadyStatePIControlSpeed_11.16.sss:74；SteadyStatePIControlSpeed_11.16.sss:92；SteadyStatePIControlSpeed_11.16.sss:110；SteadyStatePIControlSpeed_11.16.sss:128|
|3124|TC078_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3124|TC078_CASE001|SteadyStatePIControlSpeed_11.16.sss:1；SteadyStatePIControlSpeed_11.16.sss:20；SteadyStatePIControlSpeed_11.16.sss:74；SteadyStatePIControlSpeed_11.16.sss:92；SteadyStatePIControlSpeed_11.16.sss:110；SteadyStatePIControlSpeed_11.16.sss:128|
|3124|TC078_CASE003|SteadyStatePIControlSpeed_11.16.sss:38；SteadyStatePIControlSpeed_11.16.sss:56|
|3125|TC078_CASE003|SteadyStatePIControlSpeed_11.16.sss:38；SteadyStatePIControlSpeed_11.16.sss:56|
|3125|TC078_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3125|TC078_CASE001|SteadyStatePIControlSpeed_11.16.sss:1；SteadyStatePIControlSpeed_11.16.sss:20；SteadyStatePIControlSpeed_11.16.sss:74；SteadyStatePIControlSpeed_11.16.sss:92；SteadyStatePIControlSpeed_11.16.sss:110；SteadyStatePIControlSpeed_11.16.sss:128|
|3126|TC078_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3126|TC078_CASE003|SteadyStatePIControlSpeed_11.16.sss:38；SteadyStatePIControlSpeed_11.16.sss:56|
|3126|TC078_CASE001|SteadyStatePIControlSpeed_11.16.sss:1；SteadyStatePIControlSpeed_11.16.sss:20；SteadyStatePIControlSpeed_11.16.sss:74；SteadyStatePIControlSpeed_11.16.sss:92；SteadyStatePIControlSpeed_11.16.sss:110；SteadyStatePIControlSpeed_11.16.sss:128|
|3127|TC417_CASE002|FuelCtrLoopSelServoCmd_11.16.sss:1|
|3138|TC417_CASE003|FuelCtrLoopSelServoCmd_11.16.sss:1|
|3140|TC078_CASE012|FuelCtrLoopSelServoCmd_11.16.sss:17|
|3141|TC078_CASE009|FuelCtrLoopSelServoCmd_11.16.sss:32|
|3142|TC078_CASE008|FuelCtrLoopSelServoCmd_11.16.sss:47|
|3142|TC078_CASE007|FuelCtrLoopSelServoCmd_11.16.sss:47|
|3143|TC078_CASE006|FuelCtrLoopSelServoCmd_11.16.sss:62；FuelCtrLoopSelServoCmd_11.16.sss:77|
|3145|TC078_CASE013|FuelCtrLoopSelServoCmd_11.16.sss:137|
|3145|TC078_CASE003|FuelCtrLoopSelServoCmd_11.16.sss:122|
|3145|TC078_CASE002|FuelCtrLoopSelServoCmd_11.16.sss:107|
|3145|TC078_CASE001|FuelCtrLoopSelServoCmd_11.16.sss:92|
|3146|TC078_CASE007|FuelCtrLoopSelServoCmd_11.16.sss:47|
|3147|TC078_CASE009|FuelCtrLoopSelServoCmd_11.16.sss:32|
|3162|TC060_CASE017|FuelVlv1_2Control_11.16.sss:1906；FuelVlv1_2Control_11.16.sss:2037|
|3162|TC060_CASE018|FuelVlv1_2Control_11.16.sss:2168|
|3162|TC060_CASE020|FuelVlv1_2Control_11.16.sss:1494|
|3573|TC059_CASE004|FuelVlv1_2Control_11.16.sss:350；FuelVlv1_2Control_11.16.sss:437|
|3573|TC059_CASE008|FuelVlv1_2Control_11.16.sss:460|
|3574|TC059_CASE003|FuelVlv1_2Control_11.16.sss:530；FuelVlv1_2Control_11.16.sss:554|
|3576|TC059_CASE012|FuelVlv1_2Control_11.16.sss:484；FuelVlv1_2Control_11.16.sss:507|
|3576|TC059_CASE005|FuelVlv1_2Control_11.16.sss:1588|
|3577|TC059_CASE009|FuelVlv1_2Control_11.16.sss:147|
|3577|TC059_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3577|TC059_CASE008|FuelVlv1_2Control_11.16.sss:460|
|3577|TC059_CASE005|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3577|TC059_CASE013|FuelVlv1_2Control_11.16.sss:605；FuelVlv1_2Control_11.16.sss:626；FuelVlv1_2Control_11.16.sss:645；FuelVlv1_2Control_11.16.sss:664；FuelVlv1_2Control_11.16.sss:683|
|3577|TC059_CASE004|FuelVlv1_2Control_11.16.sss:350；FuelVlv1_2Control_11.16.sss:437|
|3577|TC059_CASE011|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3577|TC059_CASE006|FuelVlv1_2Control_11.16.sss:122|
|3577|TC059_CASE010|FuelVlv1_2Control_11.16.sss:170|
|3577|TC059_CASE007|FuelVlv1_2Control_11.16.sss:194；FuelVlv1_2Control_11.16.sss:328|
|3577|TC059_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3577|TC059_CASE012|FuelVlv1_2Control_11.16.sss:484；FuelVlv1_2Control_11.16.sss:507|
|3577|TC059_CASE003|FuelVlv1_2Control_11.16.sss:530；FuelVlv1_2Control_11.16.sss:554；FuelVlv1_2Control_11.16.sss:578；FuelVlv1_2Control_11.16.sss:702；FuelVlv1_2Control_11.16.sss:721；FuelVlv1_2Control_11.16.sss:1546|
|3581|TC060_CASE010|FuelVlv1_2Control_11.16.sss:1588；FuelVlv1_2Control_11.16.sss:1721|
|3635|TC065_CASE001|ExciterControl_11.16.sss:119；ExciterControl_11.16.sss:380|
|3635|TC065_CASE003|ExciterControl_11.16.sss:1；ExciterControl_11.16.sss:15；ExciterControl_11.16.sss:28；ExciterControl_11.16.sss:41；ExciterControl_11.16.sss:54；ExciterControl_11.16.sss:67；ExciterControl_11.16.sss:80；ExciterControl_11.16.sss:106；ExciterControl_11.16.sss:132；ExciterControl_11.16.sss:145；ExciterControl_11.16.sss:158；ExciterControl_11.16.sss:171；ExciterControl_11.16.sss:184；ExciterControl_11.16.sss:264；ExciterControl_11.16.sss:277；ExciterControl_11.16.sss:292；ExciterControl_11.16.sss:307；ExciterControl_11.16.sss:322；ExciterControl_11.16.sss:337；ExciterControl_11.16.sss:352；ExciterControl_11.16.sss:367；ExciterControl_11.16.sss:421；ExciterControl_11.16.sss:462；ExciterControl_11.16.sss:517；ExciterControl_11.16.sss:637；ExciterControl_11.16.sss:731；ExciterControl_11.16.sss:788；ExciterControl_11.16.sss:829；ExciterControl_11.16.sss:884；ExciterControl_11.16.sss:911|
|3635|TC065_CASE002|ExciterControl_11.16.sss:93；ExciterControl_11.16.sss:197；ExciterControl_11.16.sss:212；ExciterControl_11.16.sss:225；ExciterControl_11.16.sss:238；ExciterControl_11.16.sss:251|
|3646|TC036_CASE005|MachNumberValueProcessed_11.16.sss:97；MachNumberValueProcessed_11.16.sss:110；MachNumberValueProcessed_11.16.sss:123|
|3646|TC036_CASE001|MachNumberValueProcessed_11.16.sss:32；MachNumberValueProcessed_11.16.sss:45；MachNumberValueProcessed_11.16.sss:58|
|3647|TC036_CASE002|MachNumberValueProcessed_11.16.sss:149|
|3648|TC036_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3648|TC036_CASE001|MachNumberValueProcessed_11.16.sss:17；MachNumberValueProcessed_11.16.sss:84；MachNumberValueProcessed_11.16.sss:136；MachNumberValueProcessed_11.16.sss:162|
|3662|TC048_CASE001|FlightNumberProcessed_11.16.sss:61；FlightNumberProcessed_11.16.sss:87；FlightNumberProcessed_11.16.sss:113|
|3662|TC048_CASE005|FlightNumberProcessed_11.16.sss:191；FlightNumberProcessed_11.16.sss:217；FlightNumberProcessed_11.16.sss:243|
|3663|TC048_CASE002|FlightNumberProcessed_11.16.sss:337|
|3663|TC048_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3664|TC048_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3664|TC048_CASE001|FlightNumberProcessed_11.16.sss:35；FlightNumberProcessed_11.16.sss:165；FlightNumberProcessed_11.16.sss:303；FlightNumberProcessed_11.16.sss:371|
|3666|TC049_CASE001|FlightNumberProcessed_11.16.sss:61；FlightNumberProcessed_11.16.sss:87；FlightNumberProcessed_11.16.sss:113|
|3666|TC049_CASE005|FlightNumberProcessed_11.16.sss:191；FlightNumberProcessed_11.16.sss:217；FlightNumberProcessed_11.16.sss:243|
|3667|TC049_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3667|TC049_CASE002|FlightNumberProcessed_11.16.sss:337|
|3668|TC049_CASE001|FlightNumberProcessed_11.16.sss:35；FlightNumberProcessed_11.16.sss:165；FlightNumberProcessed_11.16.sss:303；FlightNumberProcessed_11.16.sss:371|
|3668|TC049_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3670|TC050_CASE005|FlightNumberProcessed_11.16.sss:191；FlightNumberProcessed_11.16.sss:217；FlightNumberProcessed_11.16.sss:243|
|3670|TC050_CASE001|FlightNumberProcessed_11.16.sss:61；FlightNumberProcessed_11.16.sss:87；FlightNumberProcessed_11.16.sss:113|
|3671|TC050_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3671|TC050_CASE002|FlightNumberProcessed_11.16.sss:337|
|3672|TC050_CASE002|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3672|TC050_CASE001|FlightNumberProcessed_11.16.sss:35；FlightNumberProcessed_11.16.sss:165；FlightNumberProcessed_11.16.sss:303；FlightNumberProcessed_11.16.sss:371|
|3722|TC073_CASE019|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|3722|TC073_CASE013|DoorNotPinnedOpenAtWatch_11.16.sss:302；DoorNotPinnedOpenAtWatch_11.16.sss:317；DoorNotPinnedOpenAtWatch_11.16.sss:332|
|3755|TC060_CASE031|FuelVlv1_2Control_11.16.sss:1254；FuelVlv1_2Control_11.16.sss:1274；FuelVlv1_2Control_11.16.sss:1294|
|3755|TC060_CASE030|FuelVlv1_2Control_11.16.sss:1214；FuelVlv1_2Control_11.16.sss:1234|
|3761|TC066_CASE008|ExciterControl_11.16.sss:897|
|3761|TC066_CASE009|ExciterControl_11.16.sss:924|
|4366|TC078_CASE013|FuelCommand_11.16.sss:1743；FuelCommand_11.16.sss:1774；FuelCommand_11.16.sss:1805；FuelCommand_11.16.sss:1834；FuelCommand_11.16.sss:1863；FuelCommand_11.16.sss:1921；FuelCommand_11.16.sss:1950；FuelCommand_11.16.sss:2601|
|4383|TC065_CASE004|ExciterControl_11.16.sss:394；ExciterControl_11.16.sss:408|
|4383|TC057_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC059_CASE027|FuelVlv1_2Control_11.16.sss:1566|
|4383|TC076_CASE010|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC061_CASE012|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC074_CASE004|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC071_CASE008|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC073_CASE053|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC067_CASE009|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC075_CASE007|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC063_CASE017|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4383|TC069_CASE015|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4384|TC078_CASE031|FuelCommand_11.16.sss:4275；StarterSpeedCommandControl_11.16.sss:182|
|4645|TC060_CASE010|FuelVlv1_2Control_11.16.sss:1588；FuelVlv1_2Control_11.16.sss:1721|
|4646|TC060_CASE010|FuelVlv1_2Control_11.16.sss:1721|
|4649|TC078_CASE009|ManifoldFillWarm_11.16.sss:1|
|4649|TC078_CASE012|ManifoldFillCold_11.16.sss:1|
|4649|TC078_CASE010|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4650|TC078_CASE009|FuelCommand_11.16.sss:2214；FuelCommand_11.16.sss:2431；FuelCommand_11.16.sss:2558；FuelCommand_11.16.sss:2643；FuelCommand_11.16.sss:2770；FuelCommand_11.16.sss:2897；FuelCommand_11.16.sss:3024；FuelCommand_11.16.sss:3130；FuelCommand_11.16.sss:3194；FuelCommand_11.16.sss:3325；FuelCommand_11.16.sss:3391；FuelCommand_11.16.sss:3461；FuelCommand_11.16.sss:3569；FuelCommand_11.16.sss:3677；FuelCommand_11.16.sss:3785；FuelCommand_11.16.sss:3870；FuelCommand_11.16.sss:3955；FuelCommand_11.16.sss:4040；FuelCommand_11.16.sss:4125；FuelCommand_11.16.sss:4210|
|4650|TC078_CASE010|FuelCommand_11.16.sss:1999；FuelCommand_11.16.sss:2108；FuelCommand_11.16.sss:2214；FuelCommand_11.16.sss:2299；FuelCommand_11.16.sss:2322；FuelCommand_11.16.sss:2365；FuelCommand_11.16.sss:2388；FuelCommand_11.16.sss:2431；FuelCommand_11.16.sss:2558；FuelCommand_11.16.sss:2643；FuelCommand_11.16.sss:2770；FuelCommand_11.16.sss:2897；FuelCommand_11.16.sss:3024；FuelCommand_11.16.sss:3130；FuelCommand_11.16.sss:3194；FuelCommand_11.16.sss:3325；FuelCommand_11.16.sss:3391；FuelCommand_11.16.sss:3461；FuelCommand_11.16.sss:3569；FuelCommand_11.16.sss:3677；FuelCommand_11.16.sss:3785；FuelCommand_11.16.sss:3870；FuelCommand_11.16.sss:3955；FuelCommand_11.16.sss:4040；FuelCommand_11.16.sss:4125；FuelCommand_11.16.sss:4210|
|4650|TC078_CASE012|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4651|TC054_CASE055|FuelCommand_11.16.sss:2601|
|4652|TC417_CASE001|FuelCommand_11.16.sss:1|
|4659|TC059_CASE002|FuelVlv1_2Control_11.16.sss:217；FuelVlv1_2Control_11.16.sss:241；FuelVlv1_2Control_11.16.sss:261；FuelVlv1_2Control_11.16.sss:285；FuelVlv1_2Control_11.16.sss:307|
|4659|TC059_CASE015|FuelVlv1_2Control_11.16.sss:217；FuelVlv1_2Control_11.16.sss:241；FuelVlv1_2Control_11.16.sss:261；FuelVlv1_2Control_11.16.sss:285；FuelVlv1_2Control_11.16.sss:307|
|4662|TC078_CASE008|StartFuelCommandSelection_11.16.sss:1；StartFuelCommandSelection_11.16.sss:218；StartFuelCommandSelection_11.16.sss:434|
|4702|TC080_CASE008|StarterSpeedCommandControl_11.16.sss:56；StarterSpeedCommandControl_11.16.sss:65；StarterSpeedCommandControl_11.16.sss:74；StarterSpeedCommandControl_11.16.sss:83；StarterSpeedCommandControl_11.16.sss:92；StarterSpeedCommandControl_11.16.sss:101；StarterSpeedCommandControl_11.16.sss:110；StarterSpeedCommandControl_11.16.sss:119；StarterSpeedCommandControl_11.16.sss:128；StarterSpeedCommandControl_11.16.sss:137|
|4705|TC080_CASE008|StarterSpeedCommandControl_11.16.sss:47|
|4769|TC060_CASE035|FuelVlv1_2Control_11.16.sss:1354；FuelVlv1_2Control_11.16.sss:1374；FuelVlv1_2Control_11.16.sss:1394|
|4769|TC060_CASE034|FuelVlv1_2Control_11.16.sss:1314；FuelVlv1_2Control_11.16.sss:1334|
|4770|TC060_CASE038|FuelVlv1_2Control_11.16.sss:1414；FuelVlv1_2Control_11.16.sss:1434|
|4770|TC060_CASE039|FuelVlv1_2Control_11.16.sss:1454；FuelVlv1_2Control_11.16.sss:1474|
|4772|TC060_CASE037|FuelVlv1_2Control_11.16.sss:1354；FuelVlv1_2Control_11.16.sss:1374；FuelVlv1_2Control_11.16.sss:1394|
|4772|TC060_CASE036|FuelVlv1_2Control_11.16.sss:1314；FuelVlv1_2Control_11.16.sss:1334|
|4774|TC060_CASE033|FuelVlv1_2Control_11.16.sss:1254；FuelVlv1_2Control_11.16.sss:1274；FuelVlv1_2Control_11.16.sss:1294|
|4774|TC060_CASE032|FuelVlv1_2Control_11.16.sss:1214；FuelVlv1_2Control_11.16.sss:1234|
|4775|TC060_CASE041|FuelVlv1_2Control_11.16.sss:1454；FuelVlv1_2Control_11.16.sss:1474|
|4775|TC060_CASE040|FuelVlv1_2Control_11.16.sss:1414；FuelVlv1_2Control_11.16.sss:1434|
|4781|TC066_CASE006|ExciterControl_11.16.sss:801；ExciterControl_11.16.sss:815|
|4781|TC066_CASE007|ExciterControl_11.16.sss:842；ExciterControl_11.16.sss:856；ExciterControl_11.16.sss:870|
|4782|TC065_CASE006|ExciterControl_11.16.sss:434；ExciterControl_11.16.sss:448|
|4782|TC065_CASE007|ExciterControl_11.16.sss:475；ExciterControl_11.16.sss:489；ExciterControl_11.16.sss:503|
|4795|TC059_CASE016|FuelVlv1_2Control_11.16.sss:530；FuelVlv1_2Control_11.16.sss:554|
|4796|TC059_CASE011|FuelVlv1_2Control_11.16.sss:1683|
|4797|TC059_CASE024|FuelVlv1_2Control_11.16.sss:1683|
|4798|TC059_CASE024|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4798|TC059_CASE017|FuelVlv1_2Control_11.16.sss:350；FuelVlv1_2Control_11.16.sss:437|
|4798|TC059_CASE026|FuelVlv1_2Control_11.16.sss:762；FuelVlv1_2Control_11.16.sss:783；FuelVlv1_2Control_11.16.sss:802；FuelVlv1_2Control_11.16.sss:821；FuelVlv1_2Control_11.16.sss:840|
|4798|TC059_CASE025|FuelVlv1_2Control_11.16.sss:484；FuelVlv1_2Control_11.16.sss:507|
|4798|TC059_CASE021|FuelVlv1_2Control_11.16.sss:460|
|4798|TC059_CASE023|FuelVlv1_2Control_11.16.sss:170|
|4798|TC059_CASE019|FuelVlv1_2Control_11.16.sss:122|
|4798|TC059_CASE015|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4798|TC059_CASE018|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4798|TC059_CASE022|FuelVlv1_2Control_11.16.sss:147|
|4798|TC059_CASE014|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|4798|TC059_CASE020|FuelVlv1_2Control_11.16.sss:194；FuelVlv1_2Control_11.16.sss:328|
|4798|TC059_CASE016|FuelVlv1_2Control_11.16.sss:530；FuelVlv1_2Control_11.16.sss:554；FuelVlv1_2Control_11.16.sss:578；FuelVlv1_2Control_11.16.sss:721；FuelVlv1_2Control_11.16.sss:859；FuelVlv1_2Control_11.16.sss:878；FuelVlv1_2Control_11.16.sss:1546|
|4846|TC079_CASE033|FuelCommand_11.16.sss:3217；FuelCommand_11.16.sss:3240；FuelCommand_11.16.sss:3263；FuelCommand_11.16.sss:3284|
|4846|TC079_CASE041|FuelCommand_11.16.sss:3348|
|4963|TC112_CASE004|FlightNumberProcessed_11.16.sss:439|
|4963|TC112_CASE005|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4963|TC112_CASE003|FlightNumberProcessed_11.16.sss:405|
|4963|TC112_CASE002|FlightNumberProcessed_11.16.sss:337|
|4963|TC112_CASE001|FlightNumberProcessed_11.16.sss:269|
|4964|TC112_CASE013|FlightNumberProcessed_11.16.sss:405|
|4964|TC112_CASE014|FlightNumberProcessed_11.16.sss:439|
|4964|TC112_CASE012|FlightNumberProcessed_11.16.sss:337|
|4964|TC112_CASE015|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4964|TC112_CASE011|FlightNumberProcessed_11.16.sss:269|
|4965|TC112_CASE011|FlightNumberProcessed_11.16.sss:269|
|4965|TC112_CASE012|FlightNumberProcessed_11.16.sss:337|
|4965|TC112_CASE014|FlightNumberProcessed_11.16.sss:439|
|4965|TC112_CASE013|FlightNumberProcessed_11.16.sss:405|
|4965|TC112_CASE015|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4966|TC112_CASE009|FlightNumberProcessed_11.16.sss:439|
|4966|TC112_CASE007|FlightNumberProcessed_11.16.sss:337|
|4966|TC112_CASE010|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4966|TC112_CASE006|FlightNumberProcessed_11.16.sss:269|
|4966|TC112_CASE008|FlightNumberProcessed_11.16.sss:405|
|4967|TC112_CASE007|FlightNumberProcessed_11.16.sss:337|
|4967|TC112_CASE010|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4967|TC112_CASE009|FlightNumberProcessed_11.16.sss:439|
|4967|TC112_CASE008|FlightNumberProcessed_11.16.sss:405|
|4967|TC112_CASE006|FlightNumberProcessed_11.16.sss:269|
|4968|TC112_CASE008|FlightNumberProcessed_11.16.sss:405|
|4968|TC112_CASE010|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4968|TC112_CASE009|FlightNumberProcessed_11.16.sss:439|
|4968|TC112_CASE007|FlightNumberProcessed_11.16.sss:337|
|4968|TC112_CASE006|FlightNumberProcessed_11.16.sss:269|
|4969|TC112_CASE003|FlightNumberProcessed_11.16.sss:405|
|4969|TC112_CASE005|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4969|TC112_CASE002|FlightNumberProcessed_11.16.sss:337|
|4969|TC112_CASE004|FlightNumberProcessed_11.16.sss:439|
|4969|TC112_CASE001|FlightNumberProcessed_11.16.sss:269|
|4970|TC112_CASE005|FlightNumberProcessed_11.16.sss:473；FlightNumberProcessed_11.16.sss:507；FlightNumberProcessed_11.16.sss:541|
|4970|TC112_CASE004|FlightNumberProcessed_11.16.sss:439|
|4970|TC112_CASE002|FlightNumberProcessed_11.16.sss:337|
|4970|TC112_CASE003|FlightNumberProcessed_11.16.sss:405|
|4970|TC112_CASE001|FlightNumberProcessed_11.16.sss:269|
|4978|TC059_CASE023|FuelVlv1_2Control_11.16.sss:170|
|4978|TC059_CASE010|FuelVlv1_2Control_11.16.sss:170|
|5038|TC059_CASE021|FuelVlv1_2Control_11.16.sss:460|
|5038|TC059_CASE017|FuelVlv1_2Control_11.16.sss:350；FuelVlv1_2Control_11.16.sss:437|
|5042|TC059_CASE025|FuelVlv1_2Control_11.16.sss:484；FuelVlv1_2Control_11.16.sss:507|
|5042|TC059_CASE012|FuelVlv1_2Control_11.16.sss:484；FuelVlv1_2Control_11.16.sss:507|
|5069|TC059_CASE005|FuelVlv1_2Control_11.16.sss:1588|
|5069|TC059_CASE018|FuelVlv1_2Control_11.16.sss:1588|
|5070|TC059_CASE001|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|5070|TC059_CASE009|FuelVlv1_2Control_11.16.sss:147|
|5070|TC059_CASE022|FuelVlv1_2Control_11.16.sss:147|
|5070|TC059_CASE014|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|5074|TC089_CASE004|未在本批脚本中标记该CASE；不得作为已覆盖证据|
|5081|TC080_CASE008|StarterSpeedCommandControl_11.16.sss:47；StarterSpeedCommandControl_11.16.sss:56；StarterSpeedCommandControl_11.16.sss:65；StarterSpeedCommandControl_11.16.sss:74；StarterSpeedCommandControl_11.16.sss:83；StarterSpeedCommandControl_11.16.sss:92；StarterSpeedCommandControl_11.16.sss:101；StarterSpeedCommandControl_11.16.sss:110；StarterSpeedCommandControl_11.16.sss:119；StarterSpeedCommandControl_11.16.sss:128；StarterSpeedCommandControl_11.16.sss:137|


========== FILE: E:\01_FADEC\05_FADEC补充覆盖率\新的\审查核对_11.16_工况逐段对齐\核对记录\材料核对与待确认_11.16.md ==========
mtime=2026-11-16 18:14 size=5.7KB
> 第一轮记录存档：基线、3631/4661及FC179时间已由用户确认，当前交付与差异以“查阅指南_11.16.md”和“差异与验证边界_11.16.md”为准。

# 11.16 材料核对与待确认事项

当前阶段：已核对需求原文与 TC/CASE 追溯；3s 基线尚待用户指定。尚未生成或修改任何 .sss，本记录不代表 SET/CHECK 一致性已完成，也不代表仿真通过。

## 已核实范围

- 来源：新的/需求清单.xlsx 的 Sheet1，第 2–17 行。
- 16 个模块，159 条模块与需求记录，145 个不同需求号。
- 329 条不同需求与 CASE 映射，29 份 TC 表，169 个不同 CASE。
- HLR_TC_Matrix 的空白需求号行继承上一个需求号；映射与 TC_HLR_Matrix 交叉核对一致。
- 169 个目标 CASE 均在对应第三工作表中找到，CASE 顶部的 HLR TESTED 均包含相应需求号。
- HLR-3162 在高级需求.xlsx 第 1929 行，原编号含尾部空格，仅在读取匹配时去除空格，未修改 Excel。

## 需要确认

1. 当前已仿真通过的 3s 位于哪个目录，或各模块分别用哪一个文件？新的 目录没有 .sss。附近 FADEC测试、sim_tnge、根目录存在多个不同版本，不能根据日期或文件名直接决定。
2. FuelCtrLoopSelServoCmd 下的 HLR-3631 是否填错？高级需求.xlsx 第 1200 行为 [COM] 的 Label213/StaticAirTempStatus 功能输出说明，是否需求=False，且没有 CASE。
3. StartSequenceEnableFuelCmd 下的 HLR-4661 在当前高级需求.xlsx 中未找到，正反追溯均未找到。需确认正确编号或是否从范围排除。

## 清单中不作为独立测试需求的条目

| 需求号末尾 | 高级需求.xlsx 行号 | 原文 |
|---|---:|---|
| 3097 | 2277 | [COM]删除。 |
| 3107 | 2290 | [COM]删除。 |
| 4580 | 2323 | [COM]删除。 |
| 4666 | 2281 | [COM]删除 |
| 4667 | 2288 | [COM]中间变量：起动供油Tmp值FuelCmdStartTmp。 |
| 4793 | 1887 | [COM]删除。 |
| 4794 | 1892 | [COM]删除。 |

上述条目为六条删除说明和一条中间变量说明，保留在材料核对记录中，不能编造 CASE 或标成测试通过。

## 候选脚本的已发现问题示例

以下仅针对列出的候选文件；最终基线确定后需重新核实。

文件：sim_tnge/StarterSpeedCommand/StarterSpeedCommandControl_11.5.sss。

- 第 40–44 行把 TC080_CASE008 标给 Start 状态、StartSpdInStart=0.1、O_StartSpeedCommand=0.100、O_StrSpdCmdCrk=0.001 的工况。全文件没有设置 Start 状态且该输入为 0 的工况；因此尚不能说明 CASE008 第（2）项所要求的 O_StarterSpeedCommand<=0 且 Start 状态时 O_StrSpdCmdCrk=0 已验证。
- 第 121–126 行对应 HLR-4384 的 Disable 状态关断，但 TC 注释写 TC080_CASE005。追溯表对应的是 TC078_CASE031，需要按真实工况改正注释。
- 多处只有空的 Scenario Description 标题，后续应写清该段输入条件、时序和预期输出。

## 必须保留的核对边界

- 一条需求可能对应多个 CASE，每个 CASE 也可能包含多条需求。只选本条需求对应的验证点，但其成立所需的全部前置条件和输入必须核对。
- SET 与 CHECK 需成对对应，不能仅检查 CASE 编号或输出值是否出现。
- 计时、上一拍状态、锁存、复位、单位、结构体字段位置，以及继承自前文的输入均计入核对。
- HLR-4383 覆盖多路离散输出。FuelVlv、Exciter 等局部脚本只能证明各自输出，完整需求的其余输出需定位到对应模块脚本。
- HLR-4384 包括 O_FSVCmd 和 O_StarterSpeedCommand 两个模拟输出，分别定位到 FuelCommand 与 StarterSpeedCommandControl。
- TC417_CASE001/002/003 是初值分析用例，不能凭空伪造输入 SET；要说明相应初始化与可观察变量。
- 用例中的图片公式仍需在具体工况核对时读取，不能只依据 DESCRIPTION 推断公式。
- 修改只在副本中进行，文件名在扩展名前追加 _11.16；原始 Excel、模型与 .sss 均保留。
- 新副本的静态核对与重新仿真结果分开记录。

## 后续审查指南的固定查阅顺序

1. 通过需求号查下方材料索引，打开高级需求.xlsx 对应行，说明需求要求。
2. 打开对应 TC 的 III Test Cases 工作表，搜索 CASE 编号，查看 DESCRIPTION 及对应 HLR 的步骤。
3. 通过最终指南的脚本名、Scenario 标识及行号，定位到 11.16 副本。
4. 先展示 SET/复位/计时，再展示 CHECK，说明每项条件如何对应 CASE。
5. 展示该副本实际重跑后的结果；尚未重跑时明确说明待仿真。

## 模块索引

| 模块 | 清单行 | 需求记录数 | 清单给出的脚本名 |
|---|---:|---:|---|
| FlightNumberProcessed | 2 | 17 | FlightNumberProcessed.sss |
| MachNumberValueProcessed | 3 | 9 | MachNumberValueProcessed.sss |
| FuelCommand | 4 | 12 | FuelCommand.SSS |
| FuelCtrLoopSelServoCmd | 5 | 10 | FuelCommand.SSS |
| IgnitionCommand | 6 | 5 | FuelCommand.SSS |
| LightOffCheck | 7 | 1 | FuelCommand.SSS |
| ManifoldFillCommand | 8 | 7 | FuelCommand.SSS |
| StarterSpeedCommandControl | 9 | 5 | StarterSpeedCommandControl.SSS |
| StartFuelCommandSelection | 10 | 14 | FuelCommand.SSS |
| StartPIControlEGT | 11 | 4 | FuelCommand.SSS |
| StartPIControlNdot | 12 | 4 | FuelCommand.SSS |
| StartSequenceEnableFuelCmd | 13 | 15 | FuelCommand.SSS |
| SteadyStatePIControlSpeed | 14 | 7 | FuelCommand.SSS |
| DoorNotPinnedOpenAtWatch | 15 | 9 | DoorNotPinnedOpenAtWatch.sss<br>WrapAroundTestSequence 3.sss<br>WrapAroundTestSequence 4.sss<br>WrapAroundTestSequence 5.sss |
| ExciterControl | 16 | 8 | ExciterControl.sss |
| FuelVlv1_2Control | 17 | 32 | FuelVlv1_2Control.sss |


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V10_启动采集_20261103\使用说明.md ==========
mtime=2026-11-03 15:25 size=4.7KB
# 模型板 V8 / 上位机 V10：启动采集
日期：2026-11-03。由当前模型板 V7（已含 StartSeqNem）和上位机 V8 复制修改，原目录保留。

## 按这个顺序使用
1. 使用新模型板工程 fadec tony 11.03v8，加载 Flash/fadec_tony_11_03v8.out，并让模型板程序运行。使用 CCS 时需处于 Run 状态。此时先不要启动 FADEC。
2. 打开上位机 FADEC_TONY_V10_启动采集.exe，点击“准备采集”。未连接串口、没有收到数据，也可以提前准备。记录文件此时已经建立。
3. 选择模型板的 SCI-A 串口并连接。也可以先连接再点击“准备采集”。
4. 必须看到“采集已就绪 · 可以启动 FADEC”，再启动 FADEC。该提示要求收到板端开启采集的确认，不能仅凭串口显示“已连接”判断。
5. FADEC 首个有效请求完成后，数据自动入队、上传并写入文件，不需要再次点击开始。启动之前写入 0 行是正常的。
6. 试验结束后点“停止采集”，再“保存 CSV…”。暂停期间不记录；不要在需要连续记录的启动阶段暂停。
7. 中途断开串口会结束本次记录并保留待保存文件。重新试验前保存本次数据并重新“准备采集”，不要把自动重连视为无缝续录。

## 为什么需要配套模型板 V8
旧 V7 每 20 ms 读取最新快照，即使 FADEC 也是 20 ms 周期，仍不能凭周期相同证明一一对应。
新 V8 在每个有效 SCI-C 请求完成模型计算及回包尝试后，把完整输入、模型输出、注入后输出放入发送队列。
定时器只负责租约与发送唤醒，不再定时重复采样或覆盖最新值。没有 FADEC 请求时不产生空采样帧，准备状态由采集 ACK 确认。

队列有 8 个槽位，可用 7 帧，生产者是主循环、消费者是 SCI-A 发送 ISR。先写完整帧，再提交队头。
满队列时不阻塞模型、不覆盖旧帧，增加丢帧计数，并在下一帧通过序号缺口体现。
这是有容量边界的连续采集，不是断线后无限缓存或补传系统。必须在启动 FADEC 前确认就绪。

## 接口与记录
- FADEC ↔ 模型板 SCI-C 不变：115200、8E1；请求 25 字节、回包 71 字节。
- 请求仍在 DiscOutByte2 后携带 StartSeqNem（整帧偏移 23，从 0 计数），LEN=00 13，SUM8 在偏移 24。
- 模型板 ↔ 上位机 SCI-A 不变：115200、8E1；遥测仍为 197 字节，数据区 191 字节。
- 内部遥测协议标识改为 4，表示每次有效交换产生一条记录；数据字段和位置沿用标识 3。
- 采集控制仍为 0x22，ACK 仍为 0x23，标称周期字段仍返回 20 ms。开启 ACK 的 enabled=1 是准备完成的必要条件。
- 周期序号 sample_sequence 每次尝试记录递增，包括队列满时；model_step 仍来自实际模型步数。
- board_sample_ms 和 model_commit_ms 取本次记录的提交时间，source_age_ms 通常为 0；该字段不代表串口传输延迟。
- CSV 保留原 113 列，追加第 114 列 model_cycle_gap_before。sample_gap_before 表示遥测序号缺口，新列表示相邻有效逐周期记录之间缺少的模型步数。第一条记录没有前项可比较，应结合 model_step 查看起始周期。
- V10 可显示并记录旧标识 1/2/3，但会标明旧板端快照模式，不显示逐周期准备完成的提示。
- V8 旧上位机不支持标识 4。新板端请搭配 V10。
- V10 使用独立配置目录；首次没有 V10 配置时读取 V8 配置作为初值，后续保存写入 V10，原 V8 配置不修改。

“每周期”指被模型板接受的有效 0x0A 请求及该次回包尝试。无效校验、错误长度或其他类型的原始握手报文，不属于当前字段采集范围。
sci_c_tx_success 表示本地发送函数结果，不能独立证明 FADEC 已收到回包。

## 验证结果和边界
通过：TI C2000 编译链接；实际 C 模型/适配/注入回归；实际 SCI-C 解析和 SCI-A 遥测；启动第 1～50 周期到 C# 和 CSV 的逐条对齐；20 种启动相位；平均 20 ms 的 18/22 ms 周期抖动；队列饱和、控制 ACK 优先、停止与租约超时；上位机准备、就绪、旧协议、暂停、断开、缺口和界面回归。
传输测试同时运行过标称 115200 和按当前 37.5 MHz LSPCLK 分频得到的约 114329 bit/s，正常负载未丢帧；故意过载时能够报告缺口。
50 Hz 的 197 字节帧占用较高，台架上仍需观察 g_telemetryDropped、g_sciaAckDropped 和周期缺口。
未执行硬件烧录、真实串口收发、FADEC 闭环或实际 MCU 时间预算验证。PC 测试不等于硬件不丢帧保证。

验证总表及原文件哈希核对见模型板 verification/v8_v10/validation.json。
离线预览图和 first50_cycles.csv 都是测试数据，不是台架记录。


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V10_启动采集_20261103\协议变更_V7_V8.md ==========
mtime=2026-11-03 15:25 size=4KB
> 历史协议基线：本文件描述原 V7 / V8。当前版本的逐周期采集与协议标识 4 见 [协议变更_V8_V10.md](协议变更_V8_V10.md)。

# V7 板端 / V8 上位机协议变更
更新：2026-11-03。按授权直接更新现有 V7/V8，不更改工程名、软件版本名或可执行文件名。
改前文件保存在板端 verification/startseq_20261103/before；此前协议说明一并保留。

## 本次新增 StartSeqNem
FADEC → SCI-C → V7 接收解析 → SCI-A 遥测 → V8 顶部对照显示与 CSV。
StartSeqNem 为无符号 8 位通信值（0～255），位于 DiscOutByte2 后面，仅用于观测，不参与模型计算。
截图中的发送结构体不在这两个工程内；FADEC 发送端必须同步增加此字节并更新 LEN/SUM8。
C28x 接收结构使用 Uint16 StartSeqNem 保存低 8 位，串口始终只发送一个 8 位字节，不能按结构体 sizeof 直接发送。

## SCI-C 接收：TYPE 0x0A
以下为整帧从 0 开始的字节偏移。多字节高字节在前，float32 为 IEEE754 原始位。

| 偏移 | 字节数 | 字段 |
|---:|---:|---|
| 0 | 2 | HEAD：EB 90 |
| 2 | 1 | TYPE：0A |
| 3 | 2 | LEN：00 13，数据区 19 字节 |
| 5 | 4 | RS422SendBuf |
| 9 | 4 | FuelCmd，mA |
| 13 | 4 | SpdReal，Hz |
| 17 | 4 | EGTReal，mV |
| 21 | 1 | DiscOutByte1 |
| 22 | 1 | DiscOutByte2 |
| 23 | 1 | StartSeqNem，0～255 |
| 24 | 1 | SUM8：整帧字节 3～23 求和取低 8 位 |

整帧 25 字节。旧 24 字节、16 字节请求均拒收，不能将缺少字段解释为 0。
离散位沿用 bit0-first，第二离散字节 bit6/7 仍须为 0。
FuelCmd 必须为有限非负数；SpdReal/EGTReal 允许负数及 NaN/Inf，仅用于诊断。
长度、类型、校验或保留位不合法时，不提交部分输入、不推进模型，保留上次完整快照。

编码示例：RS422=0x89ABCDEF，FuelCmd=11.625，SpdReal=969.280334，EGTReal=1.23225，离散 0D 24，StartSeqNem=173（AD）：
```text
EB 90 0A 00 13 89 AB CD EF 41 3A 00 00 44 72 51 F1 3F 9D BA 5E 0D 24 AD 48
```
这是合成校验示例，不是台架记录。

## SCI-C 回传：TYPE 0x0B
仍为 71 字节、数据区 65 字节。原 RS422、30 个 uint16 模拟量、离散字节及编码换算保持原状。

## SCI-A 遥测：TYPE 0x24
115200、8E1；20 ms / 50 Hz。内部协议标识为 3，与工程 V7、软件 V8 的名称无关。
数据区 191 字节（00 BF），整帧 197 字节；在原 190 字节数据区末尾追加一个字节。

| 整帧偏移 | 数据区偏移 | 字节数 | 字段 |
|---:|---:|---:|---|
| 5 | 0 | 1 | 内部协议标识 03 |
| 187 | 182 | 4 | SpdReal，Hz |
| 191 | 186 | 4 | EGTReal，mV |
| 195 | 190 | 1 | StartSeqNem |
| 196 | — | 1 | SUM8：整帧字节 3～195 |

采集 ACK 0x23 的整帧偏移 12 返回协议标识 3。其他控制、注入及 ACK 帧形不变。
更新后的 V8 同时支持 188 字节/标识1、196字节/标识2、197字节/标识3。
旧帧缺少 StartSeqNem 时显示“未提供”，CSV 留空；零值显示为 0。未更新的旧 V8 不支持标识3。

## 上位机与记录
顶部“FADEC 回传与本地模型对照”第三行显示 StartSeqNem 原始十进制值，不推定枚举含义。
CSV 保留原 112 列顺序，追加第 113 列 FADEC.StartSeqNem。
该值与模型输入、SpdReal/EGTReal 属于同一次有效请求的已提交快照；数据过期沿用“旧数据”提示。
TX 对照仍是编码前数值，不能单独证明数据已抵达 FADEC。

## 验证及使用
板端产物：Flash/fadec_tony_11_02v7.out。
上位机产物：原 V8 目录下 FADEC_TONY_V8_双端对照.exe。
验证记录：板端 verification/startseq_20261103。
通过 TI C2000 编译链接、实际 C 解析及遥测测试、0～255 全值测试、坏校验/旧长度拒收、C→C#→CSV、V8 自测和离线界面预览。
50 Hz、115200 8E1 下纯遥测约占串口发送能力 94.1%；原正常控制 ACK 负载模拟通过，实际 MCU 时序仍需台架确认。
未执行烧录、真实串口、FADEC 闭环或硬件时序验证。


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V10_启动采集_20261103\协议变更_V8_V10.md ==========
mtime=2026-11-03 15:25 size=1.7KB
# 模型板 V8 / 上位机 V10 协议增量
日期：2026-11-03。基线为已加入 StartSeqNem 的 V7 / V8。

SCI-C 的请求 25 字节、LEN=00 13、StartSeqNem 在整帧偏移 23、SUM8 在偏移 24，全部保持。
SCI-C 回包 71 字节保持，模型、注入、离散位和编码换算保持。

SCI-A 遥测仍为 TYPE 0x24、数据区 191 字节（00 BF）、整帧 197 字节：
- 整帧偏移 5：内部协议标识从 03 改为 04。
- 整帧偏移 7：记录序号，每个有效交换的记录尝试递增。
- 整帧偏移 11：该次记录提交时刻（板端毫秒）。
- 整帧偏移 15：同一次模型提交时刻（板端毫秒）。
- 整帧偏移 19：模型步数。
- 整帧偏移 187 / 191 / 195：SpdReal / EGTReal / StartSeqNem，位置不变。
- 整帧偏移 196：SUM8，仍覆盖整帧字节 3～195。

新语义：每个有效请求处理完成后入队一帧；Timer0 不再每 20 ms 生成最新快照。无请求时无遥测帧。
因此不能用“已收到遥测帧”作为启动采集的前置条件，必须用开启采集 ACK 判断就绪。
TYPE 0x22 / 0x23 的格式和标称周期 20 ms 保持；ACK 整帧偏移 9 为 enabled，偏移 12 返回协议标识 4。
V10 只在记录文件已打开、串口已连接、协议为 4、enabled=1 且确认未过期时提示“可以启动 FADEC”。

新上位机兼容旧遥测标识 1/2/3，但提示旧快照模式。旧 V8 上位机不支持标识 4。
CSV 保留原 113 列，在末尾追加 model_cycle_gap_before（第 114 列）。
准备操作前未记录的数据无法凭空补回；暂停、掉线、租约失效、队列溢出均不能视为无损记录。

完整操作步骤和验证边界见“启动采集使用说明.md”。


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V10_启动采集_20261103\启动采集使用说明.md ==========
mtime=2026-11-03 15:25 size=4.7KB
# 模型板 V8 / 上位机 V10：启动采集
日期：2026-11-03。由当前模型板 V7（已含 StartSeqNem）和上位机 V8 复制修改，原目录保留。

## 按这个顺序使用
1. 使用新模型板工程 fadec tony 11.03v8，加载 Flash/fadec_tony_11_03v8.out，并让模型板程序运行。使用 CCS 时需处于 Run 状态。此时先不要启动 FADEC。
2. 打开上位机 FADEC_TONY_V10_启动采集.exe，点击“准备采集”。未连接串口、没有收到数据，也可以提前准备。记录文件此时已经建立。
3. 选择模型板的 SCI-A 串口并连接。也可以先连接再点击“准备采集”。
4. 必须看到“采集已就绪 · 可以启动 FADEC”，再启动 FADEC。该提示要求收到板端开启采集的确认，不能仅凭串口显示“已连接”判断。
5. FADEC 首个有效请求完成后，数据自动入队、上传并写入文件，不需要再次点击开始。启动之前写入 0 行是正常的。
6. 试验结束后点“停止采集”，再“保存 CSV…”。暂停期间不记录；不要在需要连续记录的启动阶段暂停。
7. 中途断开串口会结束本次记录并保留待保存文件。重新试验前保存本次数据并重新“准备采集”，不要把自动重连视为无缝续录。

## 为什么需要配套模型板 V8
旧 V7 每 20 ms 读取最新快照，即使 FADEC 也是 20 ms 周期，仍不能凭周期相同证明一一对应。
新 V8 在每个有效 SCI-C 请求完成模型计算及回包尝试后，把完整输入、模型输出、注入后输出放入发送队列。
定时器只负责租约与发送唤醒，不再定时重复采样或覆盖最新值。没有 FADEC 请求时不产生空采样帧，准备状态由采集 ACK 确认。

队列有 8 个槽位，可用 7 帧，生产者是主循环、消费者是 SCI-A 发送 ISR。先写完整帧，再提交队头。
满队列时不阻塞模型、不覆盖旧帧，增加丢帧计数，并在下一帧通过序号缺口体现。
这是有容量边界的连续采集，不是断线后无限缓存或补传系统。必须在启动 FADEC 前确认就绪。

## 接口与记录
- FADEC ↔ 模型板 SCI-C 不变：115200、8E1；请求 25 字节、回包 71 字节。
- 请求仍在 DiscOutByte2 后携带 StartSeqNem（整帧偏移 23，从 0 计数），LEN=00 13，SUM8 在偏移 24。
- 模型板 ↔ 上位机 SCI-A 不变：115200、8E1；遥测仍为 197 字节，数据区 191 字节。
- 内部遥测协议标识改为 4，表示每次有效交换产生一条记录；数据字段和位置沿用标识 3。
- 采集控制仍为 0x22，ACK 仍为 0x23，标称周期字段仍返回 20 ms。开启 ACK 的 enabled=1 是准备完成的必要条件。
- 周期序号 sample_sequence 每次尝试记录递增，包括队列满时；model_step 仍来自实际模型步数。
- board_sample_ms 和 model_commit_ms 取本次记录的提交时间，source_age_ms 通常为 0；该字段不代表串口传输延迟。
- CSV 保留原 113 列，追加第 114 列 model_cycle_gap_before。sample_gap_before 表示遥测序号缺口，新列表示相邻有效逐周期记录之间缺少的模型步数。第一条记录没有前项可比较，应结合 model_step 查看起始周期。
- V10 可显示并记录旧标识 1/2/3，但会标明旧板端快照模式，不显示逐周期准备完成的提示。
- V8 旧上位机不支持标识 4。新板端请搭配 V10。
- V10 使用独立配置目录；首次没有 V10 配置时读取 V8 配置作为初值，后续保存写入 V10，原 V8 配置不修改。

“每周期”指被模型板接受的有效 0x0A 请求及该次回包尝试。无效校验、错误长度或其他类型的原始握手报文，不属于当前字段采集范围。
sci_c_tx_success 表示本地发送函数结果，不能独立证明 FADEC 已收到回包。

## 验证结果和边界
通过：TI C2000 编译链接；实际 C 模型/适配/注入回归；实际 SCI-C 解析和 SCI-A 遥测；启动第 1～50 周期到 C# 和 CSV 的逐条对齐；20 种启动相位；平均 20 ms 的 18/22 ms 周期抖动；队列饱和、控制 ACK 优先、停止与租约超时；上位机准备、就绪、旧协议、暂停、断开、缺口和界面回归。
传输测试同时运行过标称 115200 和按当前 37.5 MHz LSPCLK 分频得到的约 114329 bit/s，正常负载未丢帧；故意过载时能够报告缺口。
50 Hz 的 197 字节帧占用较高，台架上仍需观察 g_telemetryDropped、g_sciaAckDropped 和周期缺口。
未执行硬件烧录、真实串口收发、FADEC 闭环或实际 MCU 时间预算验证。PC 测试不等于硬件不丢帧保证。

验证总表及原文件哈希核对见模型板 verification/v8_v10/validation.json。
离线预览图和 first50_cycles.csv 都是测试数据，不是台架记录。


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V8_双端对照_20261102\使用说明.md ==========
mtime=2026-11-02 16:07 size=2.2KB
# FADEC TONY V8 — 双端对照
日期：2026-11-02。由 V7 上位机复制升版，原目录保留。

## 使用
打开 FADEC_TONY_V8_双端对照.exe，选择 SCI-A 串口连接。仍为 115200 / 8E1。
顶部新增“FADEC 回传与本地模型对照”：
- SpdReal / Hz：FADEC 回传转速，对照模型两路转速和注入后的回包值。
- EGTReal / mV：FADEC 回传温度信号，对照模型两路温度信号和注入后的回包值。

“回包值”是原编码前值；原 uint16 缩放、截断、异常归零仍由板端原逻辑执行。
显示“未提供”表示当前收到旧版遥测；不是 0。无模型结果时显示“—”；非有限数标示无效；断流后标示旧数据。

## CSV
开始 / 暂停 / 继续 / 停止 / 保存流程保持。
原 110 列不动，在末尾新增 FADEC.SpdReal [Hz]、FADEC.EGTReal [mV]，共 112 列。
两项取自同一有效 SCI-C 请求，并与随后该步模型结果一起记录；FADEC 与本地模型存在请求到计算的先后关系。
界面刷新选项不改变板端 20 ms 的采样记录周期。

## 兼容
配套板端为 fadec tony 11.02v7，请求帧需配合 FADEC 改成 24 字节。
V8 可读取 V6 旧遥测，两个新 CSV 列为空。新 V7 板端应搭配 V8 上位机。
故障注入、风门三位、数值编辑、设置保存、串口选择、刷新频率等原 V7 功能保留。
V8 设置独立存于 %LOCALAPPDATA%/FADEC_TONY/V8/settings.xml，不覆盖旧 V7 设置；首次打开检查端口和注入草稿。

## 构建与验证
本目录 Build.ps1 调用系统 .NET Framework C# 编译器。若系统禁止脚本，可直接使用 verification/v8/build_command.json 中记录的编译器与参数，不需要改变全局执行策略。
--self-test <结果JSON路径> 运行隔离测试；跨语言验证需要同目录的 telemetry_golden.bin、scic_to_scia_golden.bin、mixed_transport.bin。
--preview <PNG路径> 或末尾加 fault 可生成离线预览；--demo 为模拟数据演示，不连接硬件。
本次结果、源文件差异、哈希和预览保存在 verification/v8/，上一级旧 verification 文件为继承的历史证据。
真实串口、板端运行和 FADEC 闭环尚未验证。详细字节表见 [协议变更_V7_V8.md](协议变更_V7_V8.md)。


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V8_双端对照_20261102\协议变更_V7_V8.md ==========
mtime=2026-11-03 09:17 size=3.8KB
# V7 板端 / V8 上位机协议变更
更新：2026-11-03。按授权直接更新现有 V7/V8，不更改工程名、软件版本名或可执行文件名。
改前文件保存在板端 verification/startseq_20261103/before；此前协议说明一并保留。

## 本次新增 StartSeqNem
FADEC → SCI-C → V7 接收解析 → SCI-A 遥测 → V8 顶部对照显示与 CSV。
StartSeqNem 为无符号 8 位通信值（0～255），位于 DiscOutByte2 后面，仅用于观测，不参与模型计算。
截图中的发送结构体不在这两个工程内；FADEC 发送端必须同步增加此字节并更新 LEN/SUM8。
C28x 接收结构使用 Uint16 StartSeqNem 保存低 8 位，串口始终只发送一个 8 位字节，不能按结构体 sizeof 直接发送。

## SCI-C 接收：TYPE 0x0A
以下为整帧从 0 开始的字节偏移。多字节高字节在前，float32 为 IEEE754 原始位。

| 偏移 | 字节数 | 字段 |
|---:|---:|---|
| 0 | 2 | HEAD：EB 90 |
| 2 | 1 | TYPE：0A |
| 3 | 2 | LEN：00 13，数据区 19 字节 |
| 5 | 4 | RS422SendBuf |
| 9 | 4 | FuelCmd，mA |
| 13 | 4 | SpdReal，Hz |
| 17 | 4 | EGTReal，mV |
| 21 | 1 | DiscOutByte1 |
| 22 | 1 | DiscOutByte2 |
| 23 | 1 | StartSeqNem，0～255 |
| 24 | 1 | SUM8：整帧字节 3～23 求和取低 8 位 |

整帧 25 字节。旧 24 字节、16 字节请求均拒收，不能将缺少字段解释为 0。
离散位沿用 bit0-first，第二离散字节 bit6/7 仍须为 0。
FuelCmd 必须为有限非负数；SpdReal/EGTReal 允许负数及 NaN/Inf，仅用于诊断。
长度、类型、校验或保留位不合法时，不提交部分输入、不推进模型，保留上次完整快照。

编码示例：RS422=0x89ABCDEF，FuelCmd=11.625，SpdReal=969.280334，EGTReal=1.23225，离散 0D 24，StartSeqNem=173（AD）：
```text
EB 90 0A 00 13 89 AB CD EF 41 3A 00 00 44 72 51 F1 3F 9D BA 5E 0D 24 AD 48
```
这是合成校验示例，不是台架记录。

## SCI-C 回传：TYPE 0x0B
仍为 71 字节、数据区 65 字节。原 RS422、30 个 uint16 模拟量、离散字节及编码换算保持原状。

## SCI-A 遥测：TYPE 0x24
115200、8E1；20 ms / 50 Hz。内部协议标识为 3，与工程 V7、软件 V8 的名称无关。
数据区 191 字节（00 BF），整帧 197 字节；在原 190 字节数据区末尾追加一个字节。

| 整帧偏移 | 数据区偏移 | 字节数 | 字段 |
|---:|---:|---:|---|
| 5 | 0 | 1 | 内部协议标识 03 |
| 187 | 182 | 4 | SpdReal，Hz |
| 191 | 186 | 4 | EGTReal，mV |
| 195 | 190 | 1 | StartSeqNem |
| 196 | — | 1 | SUM8：整帧字节 3～195 |

采集 ACK 0x23 的整帧偏移 12 返回协议标识 3。其他控制、注入及 ACK 帧形不变。
更新后的 V8 同时支持 188 字节/标识1、196字节/标识2、197字节/标识3。
旧帧缺少 StartSeqNem 时显示“未提供”，CSV 留空；零值显示为 0。未更新的旧 V8 不支持标识3。

## 上位机与记录
顶部“FADEC 回传与本地模型对照”第三行显示 StartSeqNem 原始十进制值，不推定枚举含义。
CSV 保留原 112 列顺序，追加第 113 列 FADEC.StartSeqNem。
该值与模型输入、SpdReal/EGTReal 属于同一次有效请求的已提交快照；数据过期沿用“旧数据”提示。
TX 对照仍是编码前数值，不能单独证明数据已抵达 FADEC。

## 验证及使用
板端产物：Flash/fadec_tony_11_02v7.out。
上位机产物：原 V8 目录下 FADEC_TONY_V8_双端对照.exe。
验证记录：板端 verification/startseq_20261103。
通过 TI C2000 编译链接、实际 C 解析及遥测测试、0～255 全值测试、坏校验/旧长度拒收、C→C#→CSV、V8 自测和离线界面预览。
50 Hz、115200 8E1 下纯遥测约占串口发送能力 94.1%；原正常控制 ACK 负载模拟通过，实际 MCU 时序仍需台架确认。
未执行烧录、真实串口、FADEC 闭环或硬件时序验证。


========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V8_双端对照_20261102\verification\v8\source_edit_backups\使用说明.md ==========
mtime=2026-10-29 13:28 size=4.5KB
# FADEC TONY V7 上位机 · 交互优化版

版本日期：2026-10-29

双击本目录的 **FADEC_TONY_V7_交互优化.exe** 使用。本程序继续兼容 V6 板端采集协议，不需要为本次界面升级重新烧录固件。V6 原上位机保留在原目录。

## 刷新与采集

- 默认“稳定 10 Hz（推荐）”；可切换“流畅 20 Hz”或“省资源 5 Hz”。
- 这是界面的目标刷新频率，Windows 调度不保证严格等间隔；接收数据、CSV 记录与界面绘制独立运行。
- 板端采样仍为 20 ms / 50 Hz；CSV 按实际收到的样本记录，降低显示刷新率不会丢弃 CSV 样本。
- 页面只更新发生变化的值；切到故障注入页后暂停监控表格绘制，接收与记录继续。
- 右上方始终显示采集状态。切回监控页显示最新值，并保留原有选中行与滚动位置。
- “开始 → 暂停 → 继续 → 停止 → 保存 CSV”沿用原有含义。暂停只暂停记录，实时监视继续；取消保存不会清除已采数据。
- Ctrl+F 可快速进入变量筛选。“清除筛选”恢复全部变量。
- 保存 CSV 后会记住保存目录。

## 故障注入与输入

- 状态查询、刷新和后台设置保存不再读取正在编辑的数字框数值，避免输入中的小数被重新格式化、光标跳动。
- 数字框未获得焦点时，滚轮不会意外改变值。
- 保留模拟量目标值、持续时间、所选通道、发送所选、取消所选、全部恢复和板端 ACK。
- 串口未连接时发送按钮禁用。软件打开串口不等于已经收到板端确认；通信日志与板端 ACK 才能确认命令处理情况。
- 采集协议探测失败后会自动重试，减少板端启动较晚时反复重连的操作。

## 风门三灯

从左到右固定为 **A / B / C**，对应原协议的 IDA_POS_A / IDA_POS_B / IDA_POS_C（通道 6 / 7 / 8）。

1. 点击灯或用 Tab 选中后按空格，切换灰色 0 / 绿色 1。
2. 右侧实时显示草稿位串。例如 A、C 为绿色，B 为灰色时显示 ABC = 101。
3. 设置各路持续时间。
4. 点击“发送风门三位”，一次发送 A、B、C 三位，包括值为 0 的那一位。
5. “恢复风门”取消三路风门注入；也可通过各路“加入所选注入”与其他通道一起发送或取消。

**灯色只表示待发送目标值，不表示板端反馈或命令已生效。** 是否已接收看 ACK，实际输出可在模型监控页核对。不把某个位串标注为“全开/全关”，以免混淆实际接线和模型定义。

## 上次设置

V7 从首次使用开始记忆：
目标值、各路持续时间、冷端温度、通道勾选、风门三灯、串口名称、刷新选项和 CSV 保存目录。

设置保存在：
`%LOCALAPPDATA%\FADEC_TONY\V7\settings.xml`

有效输入自动在后台保存；重启后恢复草稿。**不会自动连接、启动采集或发送注入。** V6 原版没有持久化这些设置，本版本不读取其正在运行窗口中的临时输入。读取失败时显示提示并采用默认值；保存失败会写入日志。设置文件另保留上一份 .bak。

## 验证与边界

- 原协议/模型字段/CSV/采集生命周期回归：206 项通过，包括原 C 固件生成的样本帧。
- V7 输入光标、三灯编码、设置恢复、增量刷新、隐藏页接收及切页连续记录：54 项通过。
- 50 Hz 模拟输入测试记录见 verification/host_self_test.json.v7.json。该测试不连接真实串口，不能代替实板联调。
- 布局已用程序自身离线截图核查，见 verification/fault_preview.png 和 monitor_preview.png。
- 电脑操作工具对新应用的授权等待超时，未完成该工具驱动的实际窗口操作检查；程序内部的真实 WinForms 控件测试已通过。
- Windows 界面刷新不是硬实时；测试中的具体间隔与当前电脑负载有关。
- 原 V6 文件指纹在 verification/v6_source_manifest.json，最终核验见 verification/release_validation.json。

## 源码与构建

源文件在本目录。Windows 已有 .NET Framework C# 编译器时，可双击 Build.cmd；Build.ps1 提供同样的构建命令，不需要修改系统脚本执行策略。

回归入口：
`FADEC_TONY_V7_交互优化.exe --self-test verification\host_self_test.json`

隔离离线演示：
`FADEC_TONY_V7_交互优化.exe --demo`

测试与演示使用独立设置或禁用设置写入，不访问实际串口。verification 内的 CSV、二进制帧和截图均为验证材料，不是实板试验数据。



========== FILE: E:\01_FADEC\04_FADEC_Test\host\FADEC_TONY_V7_交互优化_20261029\使用说明.md ==========
mtime=2026-10-29 13:28 size=4.5KB
# FADEC TONY V7 上位机 · 交互优化版

版本日期：2026-10-29

双击本目录的 **FADEC_TONY_V7_交互优化.exe** 使用。本程序继续兼容 V6 板端采集协议，不需要为本次界面升级重新烧录固件。V6 原上位机保留在原目录。

## 刷新与采集

- 默认“稳定 10 Hz（推荐）”；可切换“流畅 20 Hz”或“省资源 5 Hz”。
- 这是界面的目标刷新频率，Windows 调度不保证严格等间隔；接收数据、CSV 记录与界面绘制独立运行。
- 板端采样仍为 20 ms / 50 Hz；CSV 按实际收到的样本记录，降低显示刷新率不会丢弃 CSV 样本。
- 页面只更新发生变化的值；切到故障注入页后暂停监控表格绘制，接收与记录继续。
- 右上方始终显示采集状态。切回监控页显示最新值，并保留原有选中行与滚动位置。
- “开始 → 暂停 → 继续 → 停止 → 保存 CSV”沿用原有含义。暂停只暂停记录，实时监视继续；取消保存不会清除已采数据。
- Ctrl+F 可快速进入变量筛选。“清除筛选”恢复全部变量。
- 保存 CSV 后会记住保存目录。

## 故障注入与输入

- 状态查询、刷新和后台设置保存不再读取正在编辑的数字框数值，避免输入中的小数被重新格式化、光标跳动。
- 数字框未获得焦点时，滚轮不会意外改变值。
- 保留模拟量目标值、持续时间、所选通道、发送所选、取消所选、全部恢复和板端 ACK。
- 串口未连接时发送按钮禁用。软件打开串口不等于已经收到板端确认；通信日志与板端 ACK 才能确认命令处理情况。
- 采集协议探测失败后会自动重试，减少板端启动较晚时反复重连的操作。

## 风门三灯

从左到右固定为 **A / B / C**，对应原协议的 IDA_POS_A / IDA_POS_B / IDA_POS_C（通道 6 / 7 / 8）。

1. 点击灯或用 Tab 选中后按空格，切换灰色 0 / 绿色 1。
2. 右侧实时显示草稿位串。例如 A、C 为绿色，B 为灰色时显示 ABC = 101。
3. 设置各路持续时间。
4. 点击“发送风门三位”，一次发送 A、B、C 三位，包括值为 0 的那一位。
5. “恢复风门”取消三路风门注入；也可通过各路“加入所选注入”与其他通道一起发送或取消。

**灯色只表示待发送目标值，不表示板端反馈或命令已生效。** 是否已接收看 ACK，实际输出可在模型监控页核对。不把某个位串标注为“全开/全关”，以免混淆实际接线和模型定义。

## 上次设置

V7 从首次使用开始记忆：
目标值、各路持续时间、冷端温度、通道勾选、风门三灯、串口名称、刷新选项和 CSV 保存目录。

设置保存在：
`%LOCALAPPDATA%\FADEC_TONY\V7\settings.xml`

有效输入自动在后台保存；重启后恢复草稿。**不会自动连接、启动采集或发送注入。** V6 原版没有持久化这些设置，本版本不读取其正在运行窗口中的临时输入。读取失败时显示提示并采用默认值；保存失败会写入日志。设置文件另保留上一份 .bak。

## 验证与边界

- 原协议/模型字段/CSV/采集生命周期回归：206 项通过，包括原 C 固件生成的样本帧。
- V7 输入光标、三灯编码、设置恢复、增量刷新、隐藏页接收及切页连续记录：54 项通过。
- 50 Hz 模拟输入测试记录见 verification/host_self_test.json.v7.json。该测试不连接真实串口，不能代替实板联调。
- 布局已用程序自身离线截图核查，见 verification/fault_preview.png 和 monitor_preview.png。
- 电脑操作工具对新应用的授权等待超时，未完成该工具驱动的实际窗口操作检查；程序内部的真实 WinForms 控件测试已通过。
- Windows 界面刷新不是硬实时；测试中的具体间隔与当前电脑负载有关。
- 原 V6 文件指纹在 verification/v6_source_manifest.json，最终核验见 verification/release_validation.json。

## 源码与构建

源文件在本目录。Windows 已有 .NET Framework C# 编译器时，可双击 Build.cmd；Build.ps1 提供同样的构建命令，不需要修改系统脚本执行策略。

回归入口：
`FADEC_TONY_V7_交互优化.exe --self-test verification\host_self_test.json`

隔离离线演示：
`FADEC_TONY_V7_交互优化.exe --demo`

测试与演示使用独立设置或禁用设置写入，不访问实际串口。verification 内的 CSV、二进制帧和截图均为验证材料，不是实板试验数据。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\README.md ==========
mtime=2026-08-25 01:00 size=1.4KB
# SCADE规则与模型辅助工具 1.0

本目录是后续开发的唯一工作根目录。原始参考资料仍位于上级目录 `..\SCADE检查软件\`，只读使用。

## 唯一源码基线

整个软件只有一套持续演进的源码，不按阶段复制工程：

```text
src/
tests/
run_dev.py
pyproject.toml
requirements.txt
```

阶段目录只保存该阶段的说明、测试报告、验收记录和必要的审计证据。阶段 2 及以后必须在上述根目录源码上增量开发，不得在阶段目录再次复制 `src`、`tests` 或启动入口。`runtime/` 仅是本机开发运行依赖，不属于源码基线。

## 阶段目录

| 阶段 | 目录 | 当前状态 |
|---|---|---|
| 0 | `阶段0_基线盘点与冻结` | 复审通过 |
| 1 | `阶段1_应用骨架_项目与本地数据` | 复审通过 |
| 2 | `阶段2_版本_外部依赖与同步状态` | 复审正式通过 |
| 3 | `阶段3_规则工程_审计与自包含构建` | 实施完成，待复审 |
| 4 | `阶段4_SCADE只读扫描_对象与引用索引` | 待执行 |
| 5 | `阶段5_ChangeSet_安全写入与文本修改` | 待执行 |
| 6 | `阶段6_旧EXE全部功能迁移` | 待执行 |
| 7 | `阶段7_UI完善_回归_打包与交付` | 待执行 |

阶段目录只新增或更新本阶段的说明、测试报告和审计记录；源码、测试代码和启动入口始终在上述唯一根目录持续演进，不按阶段复制工程。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\documentation_pre_unify_wording_20260821_054058\README.md ==========
mtime=2026-08-21 05:36 size=1.3KB
# SCADE规则与模型辅助工具 1.0

本目录是后续开发的唯一工作根目录。原始参考资料仍位于上级目录 `..\SCADE检查软件\`，只读使用。

## 唯一源码基线

整个软件只有一套持续演进的源码，不按阶段复制工程：

```text
src/
tests/
run_dev.py
pyproject.toml
requirements.txt
```

阶段目录只保存该阶段的说明、测试报告、验收记录和必要的审计证据。阶段 2 及以后必须在上述根目录源码上增量开发，不得在阶段目录再次复制 `src`、`tests` 或启动入口。`runtime/` 仅是本机开发运行依赖，不属于源码基线。

## 阶段目录

| 阶段 | 目录 | 当前状态 |
|---|---|---|
| 0 | `阶段0_基线盘点与冻结` | 已整改，待复审 |
| 1 | `阶段1_应用骨架_项目与本地数据` | 已整改，待复审 |
| 2 | `阶段2_版本_外部依赖与同步状态` | 待执行 |
| 3 | `阶段3_规则工程_审计与自包含构建` | 待执行 |
| 4 | `阶段4_SCADE只读扫描_对象与引用索引` | 待执行 |
| 5 | `阶段5_ChangeSet_安全写入与文本修改` | 待执行 |
| 6 | `阶段6_旧EXE全部功能迁移` | 待执行 |
| 7 | `阶段7_UI完善_回归_打包与交付` | 待执行 |

每个阶段只在对应目录中新增产物。上一阶段的文档、测试和审计记录保留，不覆盖、不删除。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\documentation_pre_unify_wording_20260821_054058\阶段0_基线盘点与冻结\阶段0说明.md ==========
mtime=2026-08-21 05:33 size=1.2KB
# 阶段 0：基线盘点与冻结

## 状态

静态基线、规则/依赖结构、SCADE 基准统计、旧功能迁移草案、黄金样例计划和源码目录骨架已完成。阶段 0/1 整改后，唯一可持续演进的源码位于产品根目录 `..\src`、`..\tests` 和 `..\run_dev.py`；本目录仅保留阶段记录。

阶段门禁状态已拆分记录：

- 功能范围：L-01～L-14 作为旧 EXE 高层迁移范围，依据最终实施规格及“旧 EXE 未明确改变的功能保持”原则确认。
- 详细行为证据：逐页默认值、错误提示、黄金输入输出和边界行为仍待阶段 6 前补证，当前不得猜测。
- 开发验证副本机制：已在根源码中补充可复用复制/清单哈希/复制后校验工具及自动化测试。

## 本阶段产物

- `README.md`
- `docs/legacy-feature-inventory.md`
- `docs/rule-baseline.md`
- `docs/external-dependency-schema.md`
- `docs/scade-fixture-baseline.md`
- `tests/golden/README.md`
- `src/` 分层目录骨架
- `test_runs/stage0_legacy_probe_20260821_033349/` 隔离探测副本

## 下一阶段入口

阶段 1 只能在阶段 0 的清单门禁确认后开始；阶段 6 的旧功能迁移还必须使用黄金样例逐项验证。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\documentation_pre_unify_wording_20260821_054058\阶段0_基线盘点与冻结\docs\legacy-feature-inventory.md ==========
mtime=2026-08-21 05:34 size=4.2KB
# 旧 EXE 功能盘点（阶段 0 范围基线）

## 1. 盘点范围

本清单对应实施规格第 13 章和第 18 章阶段 0。旧软件没有可维护源码，不能仅凭文件名推断完整行为；本文件区分“已确认的高层迁移范围”“静态证据”和“尚未观察到的详细行为”。

原始参考文件：

- `SCADE检查软件/DataFetchImport.exe`
- `SCADE检查软件/ECB_2026_Check_rules.htm`
- `SCADE检查软件/ConfirmedVersion/`
- `SCADE检查软件/ECB_2026_Check/`

旧 EXE 原文件 SHA-256：

```text
C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F
```

## 2. 当前已知功能基线

以下项目来自历史方案对话和实施规格，属于“迁移前待逐项验证”的已知基线，不等于已经完成 UI 盘点：

| 编号 | 功能 | 盘点状态 | 需要记录的黄金结果 |
|---|---|---|---|
| L-01 | 打开和保存 SCADE XML | 范围已确认；详细行为待补证 | 输入工程、保存路径、保存后结构和错误提示 |
| L-02 | Variable 导入 | 范围已确认；详细行为待补证 | 输入模板、字段、目标文件、有效/无效提示 |
| L-03 | Variable 导出 | 范围已确认；详细行为待补证 | 输出文件名、Sheet、列、空值和编码 |
| L-04 | Sensor 导入/导出 | 范围已确认；详细行为待补证 | 同上，并记录对象类型差异 |
| L-05 | Constant 导入/导出 | 范围已确认；详细行为待补证 | 同上，并记录初始值和数据类型 |
| L-06 | Type 导入/导出 | 范围已确认；详细行为待补证 | 枚举、结构体、数组和嵌套类型结果 |
| L-07 | Field 相关处理 | 范围已确认；详细行为待补证 | 输入、输出、字段定位和引用结果 |
| L-08 | 从 ETP 读取或导出 Operator 信息 | 范围已确认；详细行为待补证 | ETP 选择、Operator 字段和输出格式 |
| L-09 | Variable/Sensor/Constant/Type/Field 批量重命名 | 范围已确认；详细行为待补证 | 映射表、冲突处理、引用同步和文件变化 |
| L-10 | Excel 映射导入 | 范围已确认；详细行为待补证 | Sheet/列选择、重复值、缺列和错误提示 |
| L-11 | 导入导出模板生成 | 范围已确认；详细行为待补证 | 模板文件名、Sheet、列、默认值 |
| L-12 | Assignment.c 生成 | 范围已确认；详细行为待补证 | 生成路径、文本结构、编码和覆盖行为 |
| L-13 | 批注 JPG/TXT 生成 | 范围已确认；详细行为待补证 | 尺寸、格式、命名、文字和输出目录 |
| L-14 | 相关模型内容批量写入 | 范围已确认；详细行为待补证 | 写入对象、引用、备份/失败行为和结果 |

## 3. 隔离运行记录

运行时间：2026-08-21 03:33:49（本地时间）。

运行副本：

```text
test_runs/stage0_legacy_probe_20260821_033349/DataFetchImport.exe
```

结果：

- 副本启动成功，进程保持响应。
- 进程没有暴露非空主窗口标题。
- Windows UI Automation 未找到该进程的顶层窗口：`UIA_WINDOW_NOT_FOUND`。
- 探测完成后只终止了隔离副本进程，未触及原 EXE、原工程或原 Excel。
- 当前结果不能证明旧 EXE 没有界面，也不能证明任何按钮、字段或默认值；它只说明本次自动化探测没有取得 UI 控件树。

## 4. 盘点缺口与门禁

以下内容仍缺少可复核证据：

1. 每一页的页面名称、按钮名称和可用条件。
2. 每个输入框、下拉框、文件选择器的默认值和校验规则。
3. 每个功能的有效输入、无效输入、输出文件和错误提示。
4. 旧 EXE 的窗口交互与输出覆盖规则。
5. 每项功能对应的黄金输入输出样例。

因此 L-01～L-14 已作为高层迁移范围确认，但逐页默认值、错误提示、黄金输入输出和边界行为仍未形成证据。未经证据支持的详细行为不得在新软件中猜测实现；阶段 6 旧功能迁移必须在阶段 6 前补齐并逐项验收。

## 5. 隔离验证约束

- 旧 EXE 只能从 `test_runs/<测试编号>/` 的副本运行。
- `ECB_2026_Check` 作为只读基准；验证操作使用独立副本。
- 不连接外部设备，不联网，不打开用户正式工程进行试错。
- 每项黄金样例记录输入哈希、输出清单和比较标准。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_context_closeout_pre_20260821\阶段2完成说明.md ==========
mtime=2026-08-21 10:59 size=7.2KB
# 阶段 2 整改完成说明、测试结果与入口判断

## 1. 本轮结论

阶段 2“版本、外部依赖和同步状态”已按复审意见完成整改及本轮收尾，仍只在产品根唯一源码上增量开发；没有开始阶段 3。当前停止等待复审。

本轮修正了上一版测试用错误业务列、用 `__row_number__` 绕过唯一性、先保存模板后校验、UI没有真实差异/状态/导出入口等问题。

本轮收尾针对复审提交 `b96b56d`：恢复可用的快照 JSON 导入入口，阻断自定义模板覆盖内置模板，识别“表2-单词字典”并联动用途/类型/字段/版本配置，删除重复的旧 `DependencyPage` 定义，并固化真实 v3 数据库迁移到 v4 的回归测试。

## 2. 真实输入验收证据

所有原始文件只读使用，清理成功验证使用临时导出副本；原件没有被覆盖或重写。

| 输入 | 真实语义映射 | 结果 |
|---|---|---|
| `ECB项目英文单词简写表.xlsx` 的“缩略语” | 英文全称 → 缩略语；中文名称 → 含义 | 原件按真实映射阻断；检测到 `Starter Air Valve` 重复及目标唯一性问题 |
| `附件-ECB数据字典-持续更新.xlsx` 的“数据字典” | 数据名称 → 新名称（符合建模标准）；中文释义 → 含义 | 原件按真实映射阻断；报告 3 个空源名称、2 个空目标名称、`FL_IBITIGVFinished` 重复及对应目标重复 |
| 同一数据字典的故障字典 Sheet | 故障代码 → 故障名称 | 成功导入 216 条 |

为证明不是修改原件后“制造通过”，测试从原始行生成临时清理副本：缩写保留 64 条，数据字典保留 1489 条；两者均成功导入。原始文件哈希前后完全一致。

`__row_number__` 现在只能写入 `source_row` 元数据，映射模板和适配器均拒绝把它作为业务列。

## 3. 整改内容

### 3.1 Excel 映射与模板

- 首次导入流程固定为：选择 Sheet → 从实际表头下拉选择字段 → 显示前三行样例 → 后台预览和完整校验 → 成功后保存模板与草稿。
- 校验失败不会留下新映射模板或草稿。
- Excel Sheet 持久化完整表头和结构签名；映射模板保存用途分类、表头、结构签名和版本。
- 同一用途、同一 Sheet、同一结构会建议历史模板并允许加载；新增、删除、重排任一表头变化都会停止复用，要求重新确认并形成新版本。
- 外部依赖按用途区分：`professional_abbreviation`、`word_replacement`、`subscript_variable`、`data_dictionary`、`fault_code`；不会把同一工作簿不同字典混进同一快照。
- 真实“表2-单词字典”按英文全称 → 英文简写、中文含义导入；真实“表3-下标类变量字典”按中文名称 → 下标变量导入 13 条；用途和依赖类型不匹配时阻断。
- 依赖类型、用途、Sheet、字段映射或来源版本变化都会清空旧预览并刷新模板建议，必须重新预览确认；列名新增、删除或重排不会静默沿用旧模板。

### 3.2 校验、草稿、差异和快照

- 缺失值、不可见字符、非法名称字符、源名称精确重复、大小写冲突、一对多、同名不同义和目标名称唯一性均可阻断；故障码按故障代码作为唯一业务键，允许故障名称自然重复。
- 草稿支持逐条编辑；每个字段变更写入操作者、UTC 时间、原值、新值和原因审计，不覆盖源 Excel。
- 用户同步流程自动读取同用途最新已发布快照作为基线，真实计算新增、修改、删除和冲突；冲突禁止生成/发布快照。
- 快照内容规范化后确定性哈希；系统 ID、创建时间、操作者与内容哈希分离；历史快照只插入不可原地修改。
- 提供 UI 快照 JSON 导入/导出和新的 Excel 副本导出；目标存在或等于源文件时阻断。
- 快照 JSON 导入按钮在无当前预览/快照时仍可用，导入后只加载为待确认对象，不自动写入发布表；内置模板名称在内置常量或数据库历史中均受保护，不能被同名自定义模板遮蔽。

### 3.3 七状态和版本模板

- 产品流程调用 `refresh_status` 读取真实源文件存在性、当前 SHA-256、来源版本、最新快照和草稿/冲突状态，持久化并在依赖页面显示：已同步、有新版本、草稿未发布、外部修改、冲突、来源缺失、未知。
- 内置 `V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}` 保持受控字段校验；自定义模板支持配置、下一版建议和历史查看。
- 版本模板保存改为不可变历史版本；内置模板不能被普通保存覆盖。

## 4. 测试结果

```text
python -m compileall -q src tests                    PASS
python -m unittest discover -s tests -p 'test*.py'  34/34 PASS
python -m unittest discover -s tests/integration -p 'test*.py'  7/7 PASS
SCADE_TOOL_DATA_DIR=test_runs/phase2_final_smoke python run_dev.py --smoke-test  EXIT 0
```

本轮 41 项自动化测试覆盖：

- 两份旧 Excel 的真实语义映射、真实阻断原因、临时清理副本成功导入、故障码 216 条。
- 行号不可作为业务映射列；预览先于模板/草稿持久化。
- 同结构模板建议/加载；新增、删除、重排结构停止复用。
- 非法字符、同名不同义、大小写、重复名称、一对多和目标唯一性。
- 草稿逐条编辑审计、真实最新快照差异和冲突发布阻断。
- 七种状态由真实文件与 SQLite 状态驱动。
- 确定性快照、历史不可变、JSON 往返、源文件不覆盖和新的 Excel 副本。
- UI 样例预览、模板保存顺序、后台导入/差异、草稿/快照/发布入口和 UI 心跳响应。
- 版本模板建议、受控字段校验和不可变历史。
- 快照 JSON UI 入口可用且不自动发布；配置变化使旧预览失效；真实表2/表3用途联动。
- 自定义版本模板不得遮蔽内置模板；含既有版本模板和同步状态的真实 v3 数据库可迁移到 v4，重复迁移仍保持 v4。

## 5. 原始基准保护复核

复核值如下：

```text
DataFetchImport.exe                                      C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F
ECB_2026_Check_rules.htm                                 D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A
附件-ECB数据字典-持续更新.xlsx                             FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C
ECB项目英文单词简写表.xlsx                                 A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8
ConfirmedVersion/SMS_8.7_规则自动化说明.xlsx                BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532
ECB_2026_Check                                        1321 files / 44240589 bytes / 440 .xscade
```

## 6. 遗留项

1. 规则工程、规则审计、自包含构建和规则包发布属于阶段 3，未在本轮实现。
2. 旧 EXE 的逐页默认值、错误提示和黄金输出仍按阶段 0/1 结论留到阶段 6 前补证。
3. 最终产品打包与许可证清单仍属于后续交付阶段。

## 7. 阶段 3 入口判断

**暂不进入阶段 3，停止等待复审。**

本轮只提交阶段 2 整改代码、测试和本报告；不创建阶段 3 业务源码，不实现规则工程功能。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_docs_pre_update_20260821_062213\README.md ==========
mtime=2026-08-21 05:41 size=1.4KB
# SCADE规则与模型辅助工具 1.0

本目录是后续开发的唯一工作根目录。原始参考资料仍位于上级目录 `..\SCADE检查软件\`，只读使用。

## 唯一源码基线

整个软件只有一套持续演进的源码，不按阶段复制工程：

```text
src/
tests/
run_dev.py
pyproject.toml
requirements.txt
```

阶段目录只保存该阶段的说明、测试报告、验收记录和必要的审计证据。阶段 2 及以后必须在上述根目录源码上增量开发，不得在阶段目录再次复制 `src`、`tests` 或启动入口。`runtime/` 仅是本机开发运行依赖，不属于源码基线。

## 阶段目录

| 阶段 | 目录 | 当前状态 |
|---|---|---|
| 0 | `阶段0_基线盘点与冻结` | 已整改，待复审 |
| 1 | `阶段1_应用骨架_项目与本地数据` | 已整改，待复审 |
| 2 | `阶段2_版本_外部依赖与同步状态` | 待执行 |
| 3 | `阶段3_规则工程_审计与自包含构建` | 待执行 |
| 4 | `阶段4_SCADE只读扫描_对象与引用索引` | 待执行 |
| 5 | `阶段5_ChangeSet_安全写入与文本修改` | 待执行 |
| 6 | `阶段6_旧EXE全部功能迁移` | 待执行 |
| 7 | `阶段7_UI完善_回归_打包与交付` | 待执行 |

阶段目录只新增或更新本阶段的说明、测试报告和审计记录；源码、测试代码和启动入口始终在上述唯一根目录持续演进，不按阶段复制工程。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_docs_pre_update_20260821_062213\阶段2_版本_外部依赖与同步状态\README.md ==========
mtime=2026-08-21 04:15 size=0.5KB
# 阶段 2：版本、外部依赖和同步状态

## 目标

完成版本模板、Excel 字段映射、依赖草稿、差异、不可变快照和七种同步状态。

## 计划产物

- 缩写、数据字典和故障码适配器
- 可保存、可版本化的字段映射模板
- 唯一性、缺失字段和冲突校验
- 快照 JSON 导入导出
- 新 Excel 副本导出
- 阶段测试与验收报告

## 禁止

不写死 Sheet/列名，不覆盖源 Excel，不自动发布快照。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_final_closeout_pre_20260821\阶段2_版本_外部依赖与同步状态\README.md ==========
mtime=2026-08-21 10:12 size=1.2KB
# 阶段 2：版本、外部依赖和同步状态

## 目标

完成版本模板、Excel 字段映射、依赖草稿、差异、不可变快照和七种同步状态。

## 已完成产物

- 缩写、数据字典和故障码适配器
- 可保存、可版本化且带完整表头/结构签名/用途分类的字段映射模板
- 真实用户字段下拉、样例预览、先校验后持久化
- 缺失值、非法字符、唯一性、大小写、同名不同义、一对多和冲突校验
- 草稿逐条编辑审计、最新快照基线和新增/修改/删除/冲突差异
- 七状态真实文件/数据库计算与页面摘要
- 快照 JSON 导入导出、新 Excel 副本导出
- 内置/自定义版本模板配置、下一版建议与不可变历史
- 阶段测试、真实原始输入验收与整改报告

唯一源码仍位于产品根目录 `..\src`、`..\tests`、`..\run_dev.py`、`..\pyproject.toml`；本目录只保存本阶段 README、测试报告和验收记录。

本阶段未实现规则工程、规则审计、自包含构建或任何阶段 3 功能；阶段 3 入口仍停止等待复审。

## 禁止

不写死 Sheet/列名，不覆盖源 Excel，不自动发布快照。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_final_closeout_pre_20260821\阶段2_版本_外部依赖与同步状态\docs\阶段2完成说明.md ==========
mtime=2026-08-21 10:12 size=5.9KB
# 阶段 2 整改完成说明、测试结果与入口判断

## 1. 本轮结论

阶段 2“版本、外部依赖和同步状态”已按复审意见完成整改，仍只在产品根唯一源码上增量开发；没有开始阶段 3。当前停止等待复审。

本轮修正了上一版测试用错误业务列、用 `__row_number__` 绕过唯一性、先保存模板后校验、UI没有真实差异/状态/导出入口等问题。

## 2. 真实输入验收证据

所有原始文件只读使用，清理成功验证使用临时导出副本；原件没有被覆盖或重写。

| 输入 | 真实语义映射 | 结果 |
|---|---|---|
| `ECB项目英文单词简写表.xlsx` 的“缩略语” | 英文全称 → 缩略语；中文名称 → 含义 | 原件按真实映射阻断；检测到 `Starter Air Valve` 重复及目标唯一性问题 |
| `附件-ECB数据字典-持续更新.xlsx` 的“数据字典” | 数据名称 → 新名称（符合建模标准）；中文释义 → 含义 | 原件按真实映射阻断；报告 3 个空源名称、2 个空目标名称、`FL_IBITIGVFinished` 重复及对应目标重复 |
| 同一数据字典的故障字典 Sheet | 故障代码 → 故障名称 | 成功导入 216 条 |

为证明不是修改原件后“制造通过”，测试从原始行生成临时清理副本：缩写保留 64 条，数据字典保留 1489 条；两者均成功导入。原始文件哈希前后完全一致。

`__row_number__` 现在只能写入 `source_row` 元数据，映射模板和适配器均拒绝把它作为业务列。

## 3. 整改内容

### 3.1 Excel 映射与模板

- 首次导入流程固定为：选择 Sheet → 从实际表头下拉选择字段 → 显示前三行样例 → 后台预览和完整校验 → 成功后保存模板与草稿。
- 校验失败不会留下新映射模板或草稿。
- Excel Sheet 持久化完整表头和结构签名；映射模板保存用途分类、表头、结构签名和版本。
- 同一用途、同一 Sheet、同一结构会建议历史模板并允许加载；新增、删除、重排任一表头变化都会停止复用，要求重新确认并形成新版本。
- 外部依赖按用途区分：`professional_abbreviation`、`word_replacement`、`subscript_variable`、`data_dictionary`、`fault_code`；不会把同一工作簿不同字典混进同一快照。

### 3.2 校验、草稿、差异和快照

- 缺失值、不可见字符、非法名称字符、源名称精确重复、大小写冲突、一对多、同名不同义和目标名称唯一性均可阻断；故障码按故障代码作为唯一业务键，允许故障名称自然重复。
- 草稿支持逐条编辑；每个字段变更写入操作者、UTC 时间、原值、新值和原因审计，不覆盖源 Excel。
- 用户同步流程自动读取同用途最新已发布快照作为基线，真实计算新增、修改、删除和冲突；冲突禁止生成/发布快照。
- 快照内容规范化后确定性哈希；系统 ID、创建时间、操作者与内容哈希分离；历史快照只插入不可原地修改。
- 提供 UI 快照 JSON 导入/导出和新的 Excel 副本导出；目标存在或等于源文件时阻断。

### 3.3 七状态和版本模板

- 产品流程调用 `refresh_status` 读取真实源文件存在性、当前 SHA-256、来源版本、最新快照和草稿/冲突状态，持久化并在依赖页面显示：已同步、有新版本、草稿未发布、外部修改、冲突、来源缺失、未知。
- 内置 `V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}` 保持受控字段校验；自定义模板支持配置、下一版建议和历史查看。
- 版本模板保存改为不可变历史版本；内置模板不能被普通保存覆盖。

## 4. 测试结果

```text
python -m compileall -q src tests                    PASS
python -m unittest discover -s tests -p 'test*.py'  29/29 PASS
python run_dev.py --smoke-test                       EXIT 0
```

29 项测试覆盖：

- 两份旧 Excel 的真实语义映射、真实阻断原因、临时清理副本成功导入、故障码 216 条。
- 行号不可作为业务映射列；预览先于模板/草稿持久化。
- 同结构模板建议/加载；新增、删除、重排结构停止复用。
- 非法字符、同名不同义、大小写、重复名称、一对多和目标唯一性。
- 草稿逐条编辑审计、真实最新快照差异和冲突发布阻断。
- 七种状态由真实文件与 SQLite 状态驱动。
- 确定性快照、历史不可变、JSON 往返、源文件不覆盖和新的 Excel 副本。
- UI 样例预览、模板保存顺序、后台导入/差异、草稿/快照/发布入口和 UI 心跳响应。
- 版本模板建议、受控字段校验和不可变历史。

## 5. 原始基准保护复核

复核值如下：

```text
DataFetchImport.exe                                      C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F
ECB_2026_Check_rules.htm                                 D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A
附件-ECB数据字典-持续更新.xlsx                             FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C
ECB项目英文单词简写表.xlsx                                 A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8
ConfirmedVersion/SMS_8.7_规则自动化说明.xlsx                BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532
ECB_2026_Check                                        1321 files / 44240589 bytes / 440 .xscade
```

## 6. 遗留项

1. 规则工程、规则审计、自包含构建和规则包发布属于阶段 3，未在本轮实现。
2. 旧 EXE 的逐页默认值、错误提示和黄金输出仍按阶段 0/1 结论留到阶段 6 前补证。
3. 最终产品打包与许可证清单仍属于后续交付阶段。

## 7. 阶段 3 入口判断

**暂不进入阶段 3，停止等待复审。**

本轮只提交阶段 2 整改代码、测试和本报告；不创建阶段 3 业务源码，不实现规则工程功能。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_semantic_closeout_pre_20260821\README.md ==========
mtime=2026-08-21 09:19 size=1.4KB
# SCADE规则与模型辅助工具 1.0

本目录是后续开发的唯一工作根目录。原始参考资料仍位于上级目录 `..\SCADE检查软件\`，只读使用。

## 唯一源码基线

整个软件只有一套持续演进的源码，不按阶段复制工程：

```text
src/
tests/
run_dev.py
pyproject.toml
requirements.txt
```

阶段目录只保存该阶段的说明、测试报告、验收记录和必要的审计证据。阶段 2 及以后必须在上述根目录源码上增量开发，不得在阶段目录再次复制 `src`、`tests` 或启动入口。`runtime/` 仅是本机开发运行依赖，不属于源码基线。

## 阶段目录

| 阶段 | 目录 | 当前状态 |
|---|---|---|
| 0 | `阶段0_基线盘点与冻结` | 复审通过 |
| 1 | `阶段1_应用骨架_项目与本地数据` | 复审通过 |
| 2 | `阶段2_版本_外部依赖与同步状态` | 收尾完成，待复审 |
| 3 | `阶段3_规则工程_审计与自包含构建` | 待执行 |
| 4 | `阶段4_SCADE只读扫描_对象与引用索引` | 待执行 |
| 5 | `阶段5_ChangeSet_安全写入与文本修改` | 待执行 |
| 6 | `阶段6_旧EXE全部功能迁移` | 待执行 |
| 7 | `阶段7_UI完善_回归_打包与交付` | 待执行 |

阶段目录只新增或更新本阶段的说明、测试报告和审计记录；源码、测试代码和启动入口始终在上述唯一根目录持续演进，不按阶段复制工程。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_semantic_closeout_pre_20260821\阶段2_版本_外部依赖与同步状态\README.md ==========
mtime=2026-08-21 09:19 size=0.8KB
# 阶段 2：版本、外部依赖和同步状态

## 目标

完成版本模板、Excel 字段映射、依赖草稿、差异、不可变快照和七种同步状态。

## 已完成产物

- 缩写、数据字典和故障码适配器
- 可保存、可版本化的字段映射模板
- 唯一性、缺失字段和冲突校验
- 快照 JSON 导入导出
- 新 Excel 副本导出
- 可视化字段映射、草稿导入和快照发布确认
- 阶段测试与验收报告

唯一源码仍位于产品根目录 `..\src`、`..\tests`、`..\run_dev.py`、`..\pyproject.toml`；本目录只保存本阶段 README、测试报告和验收记录。

本阶段未实现规则工程、规则审计、自包含构建或任何阶段 3 功能。

## 禁止

不写死 Sheet/列名，不覆盖源 Excel，不自动发布快照。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_semantic_closeout_pre_20260821\阶段2_版本_外部依赖与同步状态\docs\阶段2完成说明.md ==========
mtime=2026-08-21 09:19 size=4.5KB
# 阶段 2 完成说明、测试结果与入口判断

## 1. 结论

阶段 2“版本、外部依赖和同步状态”及本阶段 UI 收尾已在唯一根源码上完成实现，当前停止等待复审；未开始阶段 3。

## 2. 实现范围

### 2.1 版本

- 保留阶段 1 的受控版本模板模型和 SQLite 持久化。
- 增加已有版本的下一版本建议：`V{MAJOR}.{MINOR}` 自动递增 MINOR，`{DATE}-{SEQUENCE}` 在同日递增序号。
- 模板字段仍限于 `MAJOR`、`MINOR`、`DATE`、`SEQUENCE`、`PROJECT`、`STAGE`；非法字段、格式表达式和字面量模板会阻断。

### 2.2 Excel 与依赖适配器

- `src/adapters/excel/workbook.py` 使用 XLSX OOXML 读取工作簿、工作表、表头、行和源文件 SHA-256。
- `AbbreviationAdapter`、`DataDictionaryAdapter`、`FaultCodeAdapter` 均通过统一映射流程工作。
- 不写死工作表名和业务列名；用户映射支持单列或多列组合，`__row_number__` 只能作为用户明确选择的行标识参与组合，不是静默去重。
- 自动建议只返回候选，不自动采用；列结构变化、缺列或无效映射会停止导入。
- 对必填字段、空白/不可见字符、精确重复、大小写冲突、一对多映射执行阻断校验。
- SCADE 内部多处引用不进入本适配器的外部名称重复判断。

### 2.3 草稿、差异、快照和状态

- SQLite 新增迁移版本 3：映射模板、依赖草稿、不可变快照和同步状态表。
- 映射模板按依赖类型、名称和版本递增保存。
- 草稿保存来源路径、来源版本、来源哈希、映射版本、操作者、时间和修改原因；导入不会自动发布。
- 差异结果包含新增、修改、删除和冲突。
- 快照规范内容按排序后的记录、来源版本/哈希和映射版本构建；系统 ID、创建时间、操作者与内容哈希分离。
- 同一输入和同一映射重复构建时，`canonical_content` 与 `content_hash` 一致，但快照 ID 独立；历史快照仅插入，不提供原地更新。
- 支持快照 JSON 导出/导入及校验。
- Excel 导出始终创建新的 `.xlsx` 文件，目标存在或目标等于源文件时阻断，不覆盖源 Excel。
- 七种状态严格使用：`已同步`、`有新版本`、`草稿未发布`、`外部修改`、`冲突`、`来源缺失`、`未知`；判断同时比较版本号和 SHA-256。

### 2.4 UI 与后台任务

- 外部依赖页面提供依赖类型、工作表、源名称字段、目标名称字段、含义字段、模板名和来源版本选择；不直接读取 Excel 或 SQLite。
- Excel 结构检查、按用户映射导入、差异计算和草稿保存均通过现有 `TaskRunner` 后台执行。
- 生成不可变快照前有用户确认；发布依赖快照前再次有用户确认。
- 发布确认明确不会覆盖源 Excel，也不会自动发布规则包。
- UI 集成测试验证后台任务期间心跳继续触发。

## 3. 测试结果

```text
python -m compileall -q src tests       PASS
python -m unittest discover -s tests    24/24 PASS
python run_dev.py --smoke-test          EXIT 0（最终复核）
```

覆盖内容包括：

- 两份旧版 Excel 通过显式用户映射导入；缩写、数据字典和故障码适配器。
- 列名变化、缺字段、重复名称、大小写冲突和一对多冲突阻断。
- 映射模板版本递增、版本模板建议与校验。
- 新增/修改/删除/冲突差异。
- 确定性快照、历史不可变、JSON 往返和用户确认后发布。
- 新 Excel 副本导出且源文件哈希不变。
- 七种同步状态全部分支。
- Excel 导入/差异后台执行期间 UI 心跳保持响应。
- 可视化映射保存草稿、快照确认和依赖快照发布确认。

## 4. 原始基准保护

未修改以下原始资料：旧 EXE、`ConfirmedVersion`、两份源 Excel 和 `ECB_2026_Check`。最终复核应再次确认关键哈希以及 `ECB_2026_Check` 文件数/总字节数。

## 5. 遗留问题与边界

1. 规则包使用确认界面属于阶段 3规则工程/发布边界；阶段 2只允许发布依赖快照，不会自动将其用于规则包。
2. 阶段 3的规则工程导入、规则主清单、审计、自包含构建和规则包发布未实现。
3. 最终交付仍需完成 PySide6 许可证清单和打包验证。

## 6. 阶段 3 入口判断

**暂不满足，停止等待复审。**

本阶段代码、测试和报告已提交；在复审通过并获得后续授权前，不创建阶段 3业务源码、不实现规则工程审计或自包含构建。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_ui_closeout_docs_pre_update_20260821_091909\README.md ==========
mtime=2026-08-21 06:22 size=1.4KB
# SCADE规则与模型辅助工具 1.0

本目录是后续开发的唯一工作根目录。原始参考资料仍位于上级目录 `..\SCADE检查软件\`，只读使用。

## 唯一源码基线

整个软件只有一套持续演进的源码，不按阶段复制工程：

```text
src/
tests/
run_dev.py
pyproject.toml
requirements.txt
```

阶段目录只保存该阶段的说明、测试报告、验收记录和必要的审计证据。阶段 2 及以后必须在上述根目录源码上增量开发，不得在阶段目录再次复制 `src`、`tests` 或启动入口。`runtime/` 仅是本机开发运行依赖，不属于源码基线。

## 阶段目录

| 阶段 | 目录 | 当前状态 |
|---|---|---|
| 0 | `阶段0_基线盘点与冻结` | 复审通过 |
| 1 | `阶段1_应用骨架_项目与本地数据` | 复审通过 |
| 2 | `阶段2_版本_外部依赖与同步状态` | 已实现，待复审 |
| 3 | `阶段3_规则工程_审计与自包含构建` | 待执行 |
| 4 | `阶段4_SCADE只读扫描_对象与引用索引` | 待执行 |
| 5 | `阶段5_ChangeSet_安全写入与文本修改` | 待执行 |
| 6 | `阶段6_旧EXE全部功能迁移` | 待执行 |
| 7 | `阶段7_UI完善_回归_打包与交付` | 待执行 |

阶段目录只新增或更新本阶段的说明、测试报告和审计记录；源码、测试代码和启动入口始终在上述唯一根目录持续演进，不按阶段复制工程。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_ui_closeout_docs_pre_update_20260821_091909\阶段2_版本_外部依赖与同步状态\README.md ==========
mtime=2026-08-21 06:22 size=0.7KB
# 阶段 2：版本、外部依赖和同步状态

## 目标

完成版本模板、Excel 字段映射、依赖草稿、差异、不可变快照和七种同步状态。

## 已完成产物

- 缩写、数据字典和故障码适配器
- 可保存、可版本化的字段映射模板
- 唯一性、缺失字段和冲突校验
- 快照 JSON 导入导出
- 新 Excel 副本导出
- 阶段测试与验收报告

唯一源码仍位于产品根目录 `..\src`、`..\tests`、`..\run_dev.py`、`..\pyproject.toml`；本目录只保存本阶段 README、测试报告和验收记录。

本阶段未实现规则工程、规则审计、自包含构建或任何阶段 3 功能。

## 禁止

不写死 Sheet/列名，不覆盖源 Excel，不自动发布快照。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase2_ui_closeout_docs_pre_update_20260821_091909\阶段2_版本_外部依赖与同步状态\docs\阶段2完成说明.md ==========
mtime=2026-08-21 06:23 size=4.2KB
# 阶段 2 完成说明、测试结果与入口判断

## 1. 结论

阶段 2“版本、外部依赖和同步状态”已在唯一根源码上完成实现，当前停止等待复审；未开始阶段 3。

## 2. 实现范围

### 2.1 版本

- 保留阶段 1 的受控版本模板模型和 SQLite 持久化。
- 增加已有版本的下一版本建议：`V{MAJOR}.{MINOR}` 自动递增 MINOR，`{DATE}-{SEQUENCE}` 在同日递增序号。
- 模板字段仍限于 `MAJOR`、`MINOR`、`DATE`、`SEQUENCE`、`PROJECT`、`STAGE`；非法字段、格式表达式和字面量模板会阻断。

### 2.2 Excel 与依赖适配器

- `src/adapters/excel/workbook.py` 使用 XLSX OOXML 读取工作簿、工作表、表头、行和源文件 SHA-256。
- `AbbreviationAdapter`、`DataDictionaryAdapter`、`FaultCodeAdapter` 均通过统一映射流程工作。
- 不写死工作表名和业务列名；用户映射支持单列或多列组合，`__row_number__` 只能作为用户明确选择的行标识参与组合，不是静默去重。
- 自动建议只返回候选，不自动采用；列结构变化、缺列或无效映射会停止导入。
- 对必填字段、空白/不可见字符、精确重复、大小写冲突、一对多映射执行阻断校验。
- SCADE 内部多处引用不进入本适配器的外部名称重复判断。

### 2.3 草稿、差异、快照和状态

- SQLite 新增迁移版本 3：映射模板、依赖草稿、不可变快照和同步状态表。
- 映射模板按依赖类型、名称和版本递增保存。
- 草稿保存来源路径、来源版本、来源哈希、映射版本、操作者、时间和修改原因；导入不会自动发布。
- 差异结果包含新增、修改、删除和冲突。
- 快照规范内容按排序后的记录、来源版本/哈希和映射版本构建；系统 ID、创建时间、操作者与内容哈希分离。
- 同一输入和同一映射重复构建时，`canonical_content` 与 `content_hash` 一致，但快照 ID 独立；历史快照仅插入，不提供原地更新。
- 支持快照 JSON 导出/导入及校验。
- Excel 导出始终创建新的 `.xlsx` 文件，目标存在或目标等于源文件时阻断，不覆盖源 Excel。
- 七种状态严格使用：`已同步`、`有新版本`、`草稿未发布`、`外部修改`、`冲突`、`来源缺失`、`未知`；判断同时比较版本号和 SHA-256。

### 2.4 UI 与后台任务

- 外部依赖页面只调用 `DependencyService`，不直接读取 Excel 或 SQLite。
- Excel 结构检查、按用户映射导入和差异计算均可通过现有 `TaskRunner` 后台执行。
- UI 集成测试验证后台任务期间心跳继续触发。

## 3. 测试结果

```text
python -m compileall -q src tests       PASS
python -m unittest discover -s tests    23/23 PASS
python run_dev.py --smoke-test          EXIT 0（最终复核）
```

覆盖内容包括：

- 两份旧版 Excel 通过显式用户映射导入；缩写、数据字典和故障码适配器。
- 列名变化、缺字段、重复名称、大小写冲突和一对多冲突阻断。
- 映射模板版本递增、版本模板建议与校验。
- 新增/修改/删除/冲突差异。
- 确定性快照、历史不可变、JSON 往返和用户确认后发布。
- 新 Excel 副本导出且源文件哈希不变。
- 七种同步状态全部分支。
- Excel 导入/差异后台执行期间 UI 心跳保持响应。

## 4. 原始基准保护

未修改以下原始资料：旧 EXE、`ConfirmedVersion`、两份源 Excel 和 `ECB_2026_Check`。最终复核应再次确认关键哈希以及 `ECB_2026_Check` 文件数/总字节数。

## 5. 遗留问题与边界

1. 阶段 2提供了外部依赖服务和后台 UI 入口；完整的可视化字段映射编辑器、快照发布确认对话框和规则包使用确认界面仍需后续 UI 完善，但本阶段后端已禁止自动发布。
2. 阶段 3的规则工程导入、规则主清单、审计、自包含构建和规则包发布未实现。
3. 最终交付仍需完成 PySide6 许可证清单和打包验证。

## 6. 阶段 3 入口判断

**暂不满足，停止等待复审。**

本阶段代码、测试和报告已提交；在复审通过并获得后续授权前，不创建阶段 3业务源码、不实现规则工程审计或自包含构建。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework2_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3完成说明.md ==========
mtime=2026-08-25 01:41 size=3.5KB
# 阶段3完成说明

## 结论

阶段3整改实现已完成，当前停在阶段4入口等待复审。本阶段没有扫描 `.etp`、`.xscade`、`.ann`，没有执行规则脚本，也没有修改原始规则资料。

基线：阶段2正式通过提交 `306d68428b0d50fc1075d91d8e1e7c046fa7af3a`。

## 实现内容

1. 唯一根源码新增 `domain/rules.py`、`adapters/rule_scripts/` 和 `services/rule_engine_service.py`。
2. AST 提取器静态提取规则 ID、类名、标题、分类、必要性、构造参数/字面量参数、导入依赖和脚本版本；解析/编码/换行问题形成显式问题，未执行源码。
3. 规则主清单只读导入，支持文件视图、分类视图、类名/ID/脚本一致性审计；标准 Word 只记录版本、路径、SHA-256 和由主清单提供的章节关联，不解析自然语言。
4. 工作副本、受控基线、外部 SHA-256 检测、接受为新草稿、恢复受控版本，以及普通受控区编辑全部隔离于原件。
5. 高级编辑提供只读/编辑切换、行号、Python 语法高亮、搜索替换、差异预览、完整风险警告和受控区二次确认。
6. 静态门禁覆盖 AST/compile、编码/换行、受控标记、规则元数据重复/缺失、主清单同步、禁止运行时数据依赖、生成 Python 常量、版本/manifest/hash 一致性。
7. 构建流程执行构建前检查、生成新的自包含脚本目录、构建后再次检查；发布还需要显式确认，并生成版本、唯一发布 ID、时间、操作者、每文件哈希和 manifest hash。
8. 审计报告服务支持 Markdown、JSON、XLSX 三种输出；UI 通过现有后台任务框架执行 AST 导入、审计、静态检查和构建。
9. 收尾修正了受控区域同位置内容变更的二次确认、发布清单逐项哈希与 manifest hash 校验、外部修改自动复检和规则工程双视图详情/源码联动。
10. 规则主清单补充标准版本、脚本版本、依赖类型/受控区/快照版本字段；构建按受控区 key 精确内嵌不可变依赖快照，缺失、过期或冲突时阻断。

## 真实规则包证据

以只读方式导入 `SCADE检查软件\ConfirmedVersion`：10 个 Python 脚本、77 个 `SMS_*` 规则类、AST/compile 解析错误 0 个。关联 `SMS_8.7_规则自动化说明.xlsx` 读取 107 条主清单行；关联 `SCADE Rule检查说明.docx` 只保存版本、路径、哈希和章节关联。全量 50/50、UI 12/12、Smoke 退出码 0；未宣称 SCADE 功能验证通过。

真实包静态检查结果为“静态检查失败”，这是安全门禁的预期结果，不是功能验证结论。问题为：10 个脚本缺少阶段3受控标记、28 个主清单类名错位、2 个主清单脚本/规则类不一致、2 个主清单规则未实现、2 个脚本文本包含 `.xlsx` 资料引用。原始包没有被自动加标记或自动改写；后续若要把真实包纳入发布，必须由规则开发人员在工作副本中逐项确认并重新静态检查。

## 原件保护

验证使用临时副本和新输出目录。原始 `ConfirmedVersion`、规则清单、标准 Word、关键 EXE、ECB 基准均未写入；详见测试报告和验收记录。

## 阶段4入口判断

阶段4实现代码尚未开始，入口状态为“等待复审”。即使本阶段代码测试通过，也不把真实规则包的静态失败误判为可发布；真实包仍有 44 个静态阻断问题。应由复审者确认受控标记迁移策略和真实规则主清单错位处理后，再决定是否放行阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework2_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3测试报告.md ==========
mtime=2026-08-25 01:46 size=3.3KB
# 阶段3测试报告

## 自动化结果

- 阶段3专项测试：12/12 通过；另有任务调度即时完成回归 3/3 通过。
- 全量测试：50/50 通过（`python -m unittest discover -s tests -v`，2026-08-25 01:45:15 +08:00，退出码 0）。
- UI 测试：12/12 通过（`python -m unittest discover -s tests/integration -v`，2026-08-25 01:45:03 +08:00，退出码 0）。
- Smoke：`$env:QT_QPA_PLATFORM='offscreen'; $env:SCADE_TOOL_DATA_DIR='test_runs/phase3_final_smoke'; python run_dev.py --smoke-test`，2026-08-25 01:45:28 +08:00 执行，退出码 0。
- Git：本报告随阶段3整改提交更新；交付时以 `git rev-parse HEAD` 输出作为完整提交哈希。

专项覆盖包括：

- 真实 `ConfirmedVersion` 只读 AST 导入、10 脚本/77 规则类、源文件哈希不变；
- 多种脚本结构、语法错误显式报告，证明未通过 `import`/`exec` 执行规则源码；
- 分类视图/文件视图、主清单读取和内存内编辑，原始 Excel 哈希不变；
- 受控区域单点修改、区域外字节保持一致、重复/交叉/未闭合标记阻断；
- 高级编辑完整警告、只读/编辑切换、语法检查和差异生成；
- 外部修改检测、接受为新草稿、恢复当前受控版本；
- 禁止 JSON/SQLite/Excel/辅助模块运行时依赖；
- 静态失败阻断构建，构建前/后两次静态检查，发布确认门禁；
- 同位置/同行内容变化触发受控区二次确认，并明确下一次构建可能覆盖；
- 脚本版本、逐规则主清单版本绑定、发布清单文件集合/逐文件哈希/manifest hash 一致性门禁；
- 外部修改接受/恢复统一失效旧检查和 artifact，并自动重新执行完整静态检查；
- 规则详情与源码只读浏览、规则类行号定位、主清单版本字段编辑和两个依赖受控区按不同快照精确内嵌；
- 同一源码、同一版本、同一依赖输入的 manifest hash 和每文件 hash 确定性；
- 新构建/新发布目录输出，取消或失败不污染原始规则目录；输出不依赖 Excel/JSON/SQLite 或辅助模块运行时文件。

## 真实输入静态审计

真实包 AST 导入无解析错误，但静态门禁保留真实问题，不作猜测性修复：

| 问题代码 | 数量 | 含义 |
|---|---:|---|
| `MANAGED_MARKER_MISSING` | 10 | 每个原始规则脚本都缺少阶段3受控区域 |
| `MASTER_CLASS_MISMATCH` | 28 | 当前规则清单类名与 V 版本脚本中的类名存在错位 |
| `MASTER_SCRIPT_MISMATCH` | 2 | 主清单脚本引用下未找到对应规则类 |
| `MASTER_RULE_NOT_IMPLEMENTED` | 2 | 主清单规则未被当前脚本实现 |
| `FORBIDDEN_RUNTIME_FILE_REFERENCE` | 2 | 源码文本包含 `.xlsx` 资料引用，需人工确认是否运行时依赖 |

真实静态结果：44 个问题，静态检查失败；这是“阻断发布、保留问题”的验收证据。

## 遗留问题

1. 原始规则包尚未经过受控标记迁移和类名错位人工确认，因此不能直接构建/发布；这不允许通过自动脚本猜测修复。
2. 阶段3只读取阶段2已发布的不可变依赖快照并将已确认数据内嵌到新构建；不会生成或修改阶段2快照。
3. 真实规则的功能行为、漏检/误报和 SCADE 运行结果没有在本阶段验证，属于明确禁止范围。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework2_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3验收记录.md ==========
mtime=2026-08-25 01:41 size=1.5KB
# 阶段3验收记录

## 验收边界

- 允许：只读规则包导入、AST 提取、规则主清单/标准元数据/依赖快照审计、工作副本编辑、静态检查、自包含构建、新目录发布。
- 禁止：修改原始 `ConfirmedVersion`，执行规则脚本，模拟 SCADE 检查结果，读取 `.etp`/`.xscade`/`.ann`，进入阶段4。

## 关键路径

```text
原始规则包（只读）
        ↓ AST 导入/双视图/审计
工作副本 + 受控基线
        ↓ 普通受控编辑或高级编辑确认
差异预览 → 静态检查 → 新的自包含脚本目录
        ↓ 再次静态检查 → 用户确认
新的规则发布目录
```

## 原件核验基线

| 原件 | SHA-256 / 基准 |
|---|---|
| `DataFetchImport.exe` | `C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F` |
| `ECB_2026_Check_rules.htm` | `D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A` |
| 数据字典源 Excel | `FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C` |
| 缩写源 Excel | `A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8` |
| `ConfirmedVersion` 规则清单 Excel | `BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532` |
| `ECB_2026_Check` | 1321 文件 / 44,240,589 字节 / 440 个 `.xscade` |

## 复审结论栏

- 阶段3整改实现：已完成，已执行全量 50/50、UI 12/12 和 Smoke=0；待复审。
- 阶段4入口：冻结，等待复审者确认。
- 当前提交不得自行开始阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework3_pre_20260825\阶段3_规则工程_审计与自包含构建\README.md ==========
mtime=2026-08-25 01:00 size=1.1KB
# 阶段3：规则工程、审计与自包含构建

本阶段只在产品根目录唯一源码基线上增量实现规则包的静态导入、规则清单审计、受控编辑、外部修改检测和自包含构建。阶段目录不复制 `src/`、`tests/` 或启动入口，只保存本阶段报告和验收记录。

## 范围边界

- `ConfirmedVersion` 和规则资料只读导入；工作副本、临时目录和新输出目录与原件隔离。
- AST/compile 仅解析 Python 源码，绝不 `import`、`exec` 或模拟 SCADE 规则结果。
- 普通编辑只允许完整、唯一的受控标记区域；高级编辑必须先确认完整风险警告，并在保存前做语法检查和差异确认。
- 构建目录只包含独立 Python 脚本和发布元数据；最终脚本不读取 SQLite、Excel、JSON 或辅助软件模块。
- 不实现 `.etp`、`.xscade`、`.ann` 扫描，不进入阶段4的对象/引用索引和功能验证。

## 交付物

- [阶段3完成说明](阶段3完成说明.md)
- [阶段3测试报告](阶段3测试报告.md)
- [阶段3验收记录](阶段3验收记录.md)



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework3_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3完成说明.md ==========
mtime=2026-08-25 02:20 size=3.9KB
# 阶段3完成说明

## 结论

阶段3第二轮整改实现已完成，当前停在阶段4入口等待复审。本阶段没有扫描 `.etp`、`.xscade`、`.ann`，没有执行规则脚本，也没有修改原始规则资料。

基线：阶段2正式通过提交 `306d68428b0d50fc1075d91d8e1e7c046fa7af3a`。

## 实现内容

1. 唯一根源码新增 `domain/rules.py`、`adapters/rule_scripts/` 和 `services/rule_engine_service.py`。
2. AST 提取器静态提取规则 ID、类名、标题、分类、必要性、构造参数/字面量参数、导入依赖和脚本版本；解析/编码/换行问题形成显式问题，未执行源码。
3. 规则主清单只读导入，支持文件视图、分类视图、类名/ID/脚本一致性审计；标准 Word 只记录版本、路径、SHA-256 和由主清单提供的章节关联，不解析自然语言。
4. 工作副本、受控基线、外部 SHA-256 检测、接受为新草稿、恢复受控版本，以及普通受控区编辑全部隔离于原件。
5. 高级编辑提供只读/编辑切换、行号、Python 语法高亮、搜索替换、差异预览、完整风险警告和受控区二次确认。
6. 静态门禁覆盖 AST/compile、编码/换行、受控标记、规则元数据重复/缺失、主清单同步、禁止运行时数据依赖、生成 Python 常量、版本/manifest/hash 一致性。
7. 构建流程执行构建前检查、生成新的自包含脚本目录、构建后再次检查；发布还需要显式确认，并生成版本、唯一发布 ID、时间、操作者、每文件哈希和 manifest hash。
8. 审计报告服务支持 Markdown、JSON、XLSX 三种输出；UI 通过现有后台任务框架执行 AST 导入、审计、静态检查和构建。
9. 收尾修正了受控区域同位置内容变更的二次确认、发布清单逐项哈希与 manifest hash 校验、外部修改自动复检和规则工程双视图详情/源码联动。
10. 规则主清单补充标准版本、脚本版本、依赖类型/受控区/快照版本字段；构建按受控区 key 精确内嵌不可变依赖快照，缺失、过期或冲突时阻断。
11. 审计序列化适配真实 `DependencySnapshot`；绑定进一步保存用途、版本、快照ID、内容哈希和受控区目标常量，避免同类型同版本快照误选。
12. 规则包版本不再强制等于每个脚本版本；发布清单逐脚本记录路径、独立脚本版本和 SHA-256，审计返回已验证的发布 manifest hash。

## 真实规则包证据

以只读方式导入 `SCADE检查软件\ConfirmedVersion`：10 个 Python 脚本、77 个 `SMS_*` 规则类、AST/compile 解析错误 0 个。关联 `SMS_8.7_规则自动化说明.xlsx` 读取 107 条主清单行；关联 `SCADE Rule检查说明.docx` 只保存版本、路径、哈希和章节关联。全量 53/53、UI 13/13、Smoke 退出码 0；未宣称 SCADE 功能验证通过。

真实包静态检查结果为“静态检查失败”，这是安全门禁的预期结果，不是功能验证结论。问题为：10 个脚本缺少阶段3受控标记、28 个主清单类名错位、2 个主清单脚本/规则类不一致、2 个主清单规则未实现、2 个脚本文本包含 `.xlsx` 资料引用。原始包没有被自动加标记或自动改写；后续若要把真实包纳入发布，必须由规则开发人员在工作副本中逐项确认并重新静态检查。

## 原件保护

验证使用临时副本和新输出目录。原始 `ConfirmedVersion`、规则清单、标准 Word、关键 EXE、ECB 基准均未写入；详见测试报告和验收记录。

## 阶段4入口判断

阶段4实现代码尚未开始，入口状态为“等待复审”。即使本阶段代码测试通过，也不把真实规则包的静态失败误判为可发布；真实包仍有 44 个静态阻断问题。应由复审者确认受控标记迁移策略和真实规则主清单错位处理后，再决定是否放行阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework3_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3测试报告.md ==========
mtime=2026-08-25 02:20 size=4.1KB
# 阶段3测试报告

## 自动化结果

- 阶段3专项测试：15/15 通过；另有任务调度即时完成回归 3/3 通过。
- 全量测试：53/53 通过（`python -m unittest discover -s tests -v`，2026-08-25 02:20:13 +08:00，退出码 0）。
- UI 测试：13/13 通过（`python -m unittest discover -s tests/integration -v`，2026-08-25 02:18:53 +08:00，退出码 0）。
- Smoke：`$env:QT_QPA_PLATFORM='offscreen'; $env:SCADE_TOOL_DATA_DIR='test_runs/phase3_rework2_smoke'; python run_dev.py --smoke-test`，2026-08-25 02:19:04 +08:00 执行，退出码 0。
- Git：本报告随阶段3整改提交更新；交付时以 `git rev-parse HEAD` 输出作为完整提交哈希。

专项覆盖包括：

- 真实 `ConfirmedVersion` 只读 AST 导入、10 脚本/77 规则类、源文件哈希不变；
- 多种脚本结构、语法错误显式报告，证明未通过 `import`/`exec` 执行规则源码；
- 分类视图/文件视图、主清单读取和内存内编辑，原始 Excel 哈希不变；
- 受控区域单点修改、区域外字节保持一致、重复/交叉/未闭合标记阻断；
- 高级编辑完整警告、只读/编辑切换、语法检查和差异生成；
- 外部修改检测、接受为新草稿、恢复当前受控版本；
- 禁止 JSON/SQLite/Excel/辅助模块运行时依赖；
- 静态失败阻断构建，构建前/后两次静态检查，发布确认门禁；
- 真实已发布 `DependencySnapshot` 领域对象可稳定导出审计 JSON、Markdown、XLSX；
- 规则包版本与脚本版本分离，混合 V3/V4/V5 脚本保留独立版本并写入逐脚本发布清单；包版本按受控格式校验并支持相对上一正式版本升级检查；
- 依赖内嵌保留源码受控区唯一赋值目标，两个同类型同版本但不同用途/ID/哈希的快照按完整身份精确选择；
- 发布目录静态检查返回已验证的 release manifest hash；
- 同位置/同行内容变化触发受控区二次确认，并明确下一次构建可能覆盖；
- 脚本版本、逐规则主清单版本绑定、发布清单文件集合/逐文件哈希/manifest hash 一致性门禁；
- 外部修改接受/恢复统一失效旧检查和 artifact，并自动重新执行完整静态检查；
- 规则详情与源码只读浏览、规则类行号定位、主清单版本字段编辑和两个依赖受控区按不同快照精确内嵌；
- 同一源码、同一版本、同一依赖输入的 manifest hash 和每文件 hash 确定性；
- 新构建/新发布目录输出，取消或失败不污染原始规则目录；输出不依赖 Excel/JSON/SQLite 或辅助模块运行时文件。
- 外部修改复检使用页面完成信号和事件循环等待，并连续重复验证5次。

## 真实输入静态审计

真实包 AST 导入无解析错误，但静态门禁保留真实问题，不作猜测性修复：

| 问题代码 | 数量 | 含义 |
|---|---:|---|
| `MANAGED_MARKER_MISSING` | 10 | 每个原始规则脚本都缺少阶段3受控区域 |
| `MASTER_CLASS_MISMATCH` | 28 | 当前规则清单类名与 V 版本脚本中的类名存在错位 |
| `MASTER_SCRIPT_MISMATCH` | 2 | 主清单脚本引用下未找到对应规则类 |
| `MASTER_RULE_NOT_IMPLEMENTED` | 2 | 主清单规则未被当前脚本实现 |
| `FORBIDDEN_RUNTIME_FILE_REFERENCE` | 2 | 源码文本包含 `.xlsx` 资料引用，需人工确认是否运行时依赖 |

真实静态结果：44 个问题，静态检查失败；这是“阻断发布、保留问题”的验收证据。

## 遗留问题

1. 原始规则包尚未经过受控标记迁移和类名错位人工确认，因此不能直接构建/发布；这不允许通过自动脚本猜测修复。
2. 阶段3只读取阶段2已发布的不可变依赖快照并将已确认数据内嵌到新构建；不会生成或修改阶段2快照。
3. 真实规则的功能行为、漏检/误报和 SCADE 运行结果没有在本阶段验证，属于明确禁止范围。

## 缓存说明

- `src/` 和 `tests/` 本次验证结束时没有新增 `__pycache__`；
- `runtime/site-packages` 中存在8个既有 `__pycache__` 目录，属于本机运行时，不属于源码基线，未纳入本次提交。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework4_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3完成说明.md ==========
mtime=2026-08-25 02:42 size=4.3KB
# 阶段3完成说明

## 结论

阶段3第三轮整改实现已完成，当前停在阶段4入口等待复审。本阶段没有扫描 `.etp`、`.xscade`、`.ann`，没有执行规则脚本，也没有修改原始规则资料。

基线：阶段2正式通过提交 `306d68428b0d50fc1075d91d8e1e7c046fa7af3a`。

## 实现内容

1. 唯一根源码新增 `domain/rules.py`、`adapters/rule_scripts/` 和 `services/rule_engine_service.py`。
2. AST 提取器静态提取规则 ID、类名、标题、分类、必要性、构造参数/字面量参数、导入依赖和脚本版本；解析/编码/换行问题形成显式问题，未执行源码。
3. 规则主清单只读导入，支持文件视图、分类视图、类名/ID/脚本一致性审计；标准 Word 只记录版本、路径、SHA-256 和由主清单提供的章节关联，不解析自然语言。
4. 工作副本、受控基线、外部 SHA-256 检测、接受为新草稿、恢复受控版本，以及普通受控区编辑全部隔离于原件。
5. 高级编辑提供只读/编辑切换、行号、Python 语法高亮、搜索替换、差异预览、完整风险警告和受控区二次确认。
6. 静态门禁覆盖 AST/compile、编码/换行、受控标记、规则元数据重复/缺失、主清单同步、禁止运行时数据依赖、生成 Python 常量、版本/manifest/hash 一致性。
7. 构建流程执行构建前检查、生成新的自包含脚本目录、构建后再次检查；发布还需要显式确认，并生成版本、唯一发布 ID、时间、操作者、每文件哈希和 manifest hash。
8. 审计报告服务支持 Markdown、JSON、XLSX 三种输出；UI 通过现有后台任务框架执行 AST 导入、审计、静态检查和构建。
9. 收尾修正了受控区域同位置内容变更的二次确认、发布清单逐项哈希与 manifest hash 校验、外部修改自动复检和规则工程双视图详情/源码联动。
10. 规则主清单补充标准版本、脚本版本、依赖类型/受控区/快照版本字段；构建按受控区 key 精确内嵌不可变依赖快照，缺失、过期或冲突时阻断。
11. 审计序列化适配真实 `DependencySnapshot`；绑定进一步保存用途、版本、快照ID、内容哈希和受控区目标常量，避免同类型同版本快照误选。
12. 规则包版本不再强制等于每个脚本版本；发布清单逐脚本记录路径、独立脚本版本和 SHA-256，审计返回已验证的发布 manifest hash。
13. 版本门禁区分“普通静态查看”和“构建/发布上下文”：后者强制非空规则包版本；阶段1版本方案服务统一校验主次版本、日期/日期序列和受控自定义模板，发布清单记录所选模板。
14. 脚本内容变更时按独立脚本版本方案严格递增；V5→V3、V1.2→V1.1 和跨方案不可比较均阻断，未变更内容修改脚本版本也阻断。规则工程页面提供版本模板选择、下一版建议、校验和刷新入口。

## 真实规则包证据

以只读方式导入 `SCADE检查软件\ConfirmedVersion`：10 个 Python 脚本、77 个 `SMS_*` 规则类、AST/compile 解析错误 0 个。关联 `SMS_8.7_规则自动化说明.xlsx` 读取 107 条主清单行；关联 `SCADE Rule检查说明.docx` 只保存版本、路径、哈希和章节关联。全量 57/57、UI 13/13、Smoke 退出码 0；未宣称 SCADE 功能验证通过。

真实包静态检查结果为“静态检查失败”，这是安全门禁的预期结果，不是功能验证结论。问题为：10 个脚本缺少阶段3受控标记、28 个主清单类名错位、2 个主清单脚本/规则类不一致、2 个主清单规则未实现、2 个脚本文本包含 `.xlsx` 资料引用。原始包没有被自动加标记或自动改写；后续若要把真实包纳入发布，必须由规则开发人员在工作副本中逐项确认并重新静态检查。

## 原件保护

验证使用临时副本和新输出目录。原始 `ConfirmedVersion`、规则清单、标准 Word、关键 EXE、ECB 基准均未写入；详见测试报告和验收记录。

## 阶段4入口判断

阶段4实现代码尚未开始，入口状态为“等待复审”。即使本阶段代码测试通过，也不把真实规则包的静态失败误判为可发布；真实包仍有 44 个静态阻断问题。应由复审者确认受控标记迁移策略和真实规则主清单错位处理后，再决定是否放行阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework4_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3测试报告.md ==========
mtime=2026-08-25 02:44 size=5KB
# 阶段3测试报告

## 自动化结果

- 阶段3规则工程回归：15/15 通过；版本方案回归 7/7 通过；阶段3 UI 回归 3/3 通过；另有任务调度即时完成回归 4/4 通过。
- 全量测试：57/57 通过（`python -m unittest discover -s tests -v`，2026-08-25 02:42:26～02:42:31 +08:00，退出码 0）。
- UI 测试：13/13 通过（`python -m unittest discover -s tests/integration -v`，2026-08-25 02:42:38～02:42:41 +08:00，退出码 0）。
- Smoke：`$env:PYTHONPATH='src;runtime/site-packages'; $env:QT_QPA_PLATFORM='offscreen'; $env:SCADE_TOOL_DATA_DIR='test_runs/phase3_rework3_smoke'; python run_dev.py --smoke-test`，2026-08-25 02:42:48～02:42:49 +08:00 执行，退出码 0。
- Git：本报告随阶段3整改提交更新；交付时以 `git rev-parse HEAD` 输出作为完整提交哈希。

专项覆盖包括：

- 真实 `ConfirmedVersion` 只读 AST 导入、10 脚本/77 规则类、源文件哈希不变；
- 多种脚本结构、语法错误显式报告，证明未通过 `import`/`exec` 执行规则源码；
- 分类视图/文件视图、主清单读取和内存内编辑，原始 Excel 哈希不变；
- 受控区域单点修改、区域外字节保持一致、重复/交叉/未闭合标记阻断；
- 高级编辑完整警告、只读/编辑切换、语法检查和差异生成；
- 外部修改检测、接受为新草稿、恢复当前受控版本；
- 禁止 JSON/SQLite/Excel/辅助模块运行时依赖；
- 静态失败阻断构建，构建前/后两次静态检查，发布确认门禁；
- 真实已发布 `DependencySnapshot` 领域对象可稳定导出审计 JSON、Markdown、XLSX；
- 规则包版本与脚本版本分离，混合 V3/V4/V5 脚本保留独立版本并写入逐脚本发布清单；包版本按受控格式校验并支持相对上一正式版本升级检查；
- 空规则包版本在普通静态查看中可省略，但构建/发布上下文必然阻断；V5→V3、V1.2→V1.1 降级和跨方案比较均阻断，V1.0/V1.1、2026.08.25、2026.08.25-01 及阶段1内置/自定义方案校验通过；UI 实际选择模板、建议下一版并将模板写入发布清单；
- 依赖内嵌保留源码受控区唯一赋值目标，两个同类型同版本但不同用途/ID/哈希的快照按完整身份精确选择；
- 发布目录静态检查返回已验证的 release manifest hash；
- 同位置/同行内容变化触发受控区二次确认，并明确下一次构建可能覆盖；
- 脚本版本、逐规则主清单版本绑定、发布清单文件集合/逐文件哈希/manifest hash 一致性门禁；
- 外部修改接受/恢复统一失效旧检查和 artifact，并自动重新执行完整静态检查；
- 规则详情与源码只读浏览、规则类行号定位、主清单版本字段编辑和两个依赖受控区按不同快照精确内嵌；
- 同一源码、同一版本、同一依赖输入的 manifest hash 和每文件 hash 确定性；
- 新构建/新发布目录输出，取消或失败不污染原始规则目录；输出不依赖 Excel/JSON/SQLite 或辅助模块运行时文件。
- 外部修改复检使用页面完成信号和事件循环等待，并连续重复验证5次。

## 真实输入静态审计

真实包 AST 导入无解析错误，但静态门禁保留真实问题，不作猜测性修复：

| 问题代码 | 数量 | 含义 |
|---|---:|---|
| `MANAGED_MARKER_MISSING` | 10 | 每个原始规则脚本都缺少阶段3受控区域 |
| `MASTER_CLASS_MISMATCH` | 28 | 当前规则清单类名与 V 版本脚本中的类名存在错位 |
| `MASTER_SCRIPT_MISMATCH` | 2 | 主清单脚本引用下未找到对应规则类 |
| `MASTER_RULE_NOT_IMPLEMENTED` | 2 | 主清单规则未被当前脚本实现 |
| `FORBIDDEN_RUNTIME_FILE_REFERENCE` | 2 | 源码文本包含 `.xlsx` 资料引用，需人工确认是否运行时依赖 |

真实静态结果：44 个问题，静态检查失败；这是“阻断发布、保留问题”的验收证据。

## 遗留问题

1. 原始规则包尚未经过受控标记迁移和类名错位人工确认，因此不能直接构建/发布；这不允许通过自动脚本猜测修复。
2. 阶段3只读取阶段2已发布的不可变依赖快照并将已确认数据内嵌到新构建；不会生成或修改阶段2快照。
3. 真实规则的功能行为、漏检/误报和 SCADE 运行结果没有在本阶段验证，属于明确禁止范围。

## 缓存说明

- `src/` 和 `tests/` 本次验证结束时没有新增 `__pycache__`；
- `runtime/site-packages` 中存在8个既有 `__pycache__` 目录，属于本机运行时，不属于源码基线，未纳入本次提交。

## 本轮原件与基准复核

- 五个关键原件 SHA-256 与阶段0冻结值一致：`DataFetchImport.exe`、`ECB_2026_Check_rules.htm`、数据字典源 Excel、缩写源 Excel、ConfirmedVersion 规则清单 Excel。
- `ECB_2026_Check` 仍为 1321 个文件、44,240,589 字节、440 个 `.xscade` 文件。
- 真实 `ConfirmedVersion` 仍为 10 个脚本/77 个规则类/44 个静态阻断问题；本阶段不宣称功能验证通过。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework4_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3验收记录.md ==========
mtime=2026-08-25 02:42 size=1.5KB
# 阶段3验收记录

## 验收边界

- 允许：只读规则包导入、AST 提取、规则主清单/标准元数据/依赖快照审计、工作副本编辑、静态检查、自包含构建、新目录发布。
- 禁止：修改原始 `ConfirmedVersion`，执行规则脚本，模拟 SCADE 检查结果，读取 `.etp`/`.xscade`/`.ann`，进入阶段4。

## 关键路径

```text
原始规则包（只读）
        ↓ AST 导入/双视图/审计
工作副本 + 受控基线
        ↓ 普通受控编辑或高级编辑确认
差异预览 → 静态检查 → 新的自包含脚本目录
        ↓ 再次静态检查 → 用户确认
新的规则发布目录
```

## 原件核验基线

| 原件 | SHA-256 / 基准 |
|---|---|
| `DataFetchImport.exe` | `C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F` |
| `ECB_2026_Check_rules.htm` | `D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A` |
| 数据字典源 Excel | `FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C` |
| 缩写源 Excel | `A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8` |
| `ConfirmedVersion` 规则清单 Excel | `BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532` |
| `ECB_2026_Check` | 1321 文件 / 44,240,589 字节 / 440 个 `.xscade` |

## 复审结论栏

- 阶段3第三轮整改实现：已完成，已执行全量 57/57、UI 13/13 和 Smoke=0；待复审。
- 阶段4入口：冻结，等待复审者确认。
- 当前提交不得自行开始阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3完成说明.md ==========
mtime=2026-08-25 01:00 size=3KB
# 阶段3完成说明

## 结论

阶段3实现已完成，当前停在阶段4入口等待复审。本阶段没有扫描 `.etp`、`.xscade`、`.ann`，没有执行规则脚本，也没有修改原始规则资料。

基线：阶段2正式通过提交 `306d68428b0d50fc1075d91d8e1e7c046fa7af3a`。

## 实现内容

1. 唯一根源码新增 `domain/rules.py`、`adapters/rule_scripts/` 和 `services/rule_engine_service.py`。
2. AST 提取器静态提取规则 ID、类名、标题、分类、必要性、构造参数/字面量参数、导入依赖和脚本版本；解析/编码/换行问题形成显式问题，未执行源码。
3. 规则主清单只读导入，支持文件视图、分类视图、类名/ID/脚本一致性审计；标准 Word 只记录版本、路径、SHA-256 和由主清单提供的章节关联，不解析自然语言。
4. 工作副本、受控基线、外部 SHA-256 检测、接受为新草稿、恢复受控版本，以及普通受控区编辑全部隔离于原件。
5. 高级编辑提供只读/编辑切换、行号、Python 语法高亮、搜索替换、差异预览、完整风险警告和受控区二次确认。
6. 静态门禁覆盖 AST/compile、编码/换行、受控标记、规则元数据重复/缺失、主清单同步、禁止运行时数据依赖、生成 Python 常量、版本/manifest/hash 一致性。
7. 构建流程执行构建前检查、生成新的自包含脚本目录、构建后再次检查；发布还需要显式确认，并生成版本、唯一发布 ID、时间、操作者、每文件哈希和 manifest hash。
8. 审计报告服务支持 Markdown、JSON、XLSX 三种输出；UI 通过现有后台任务框架执行 AST 导入、审计、静态检查和构建。

## 真实规则包证据

以只读方式导入 `SCADE检查软件\ConfirmedVersion`：10 个 Python 脚本、77 个 `SMS_*` 规则类、AST/compile 解析错误 0 个。关联 `SMS_8.7_规则自动化说明.xlsx` 读取 107 条主清单行；关联 `SCADE Rule检查说明.docx` 只保存版本、路径、哈希和章节关联。

真实包静态检查结果为“静态检查失败”，这是安全门禁的预期结果，不是功能验证结论。问题为：10 个脚本缺少阶段3受控标记、28 个主清单类名错位、2 个主清单脚本/规则类不一致、2 个主清单规则未实现、2 个脚本文本包含 `.xlsx` 资料引用。原始包没有被自动加标记或自动改写；后续若要把真实包纳入发布，必须由规则开发人员在工作副本中逐项确认并重新静态检查。

## 原件保护

验证使用临时副本和新输出目录。原始 `ConfirmedVersion`、规则清单、标准 Word、关键 EXE、ECB 基准均未写入；详见测试报告和验收记录。

## 阶段4入口判断

阶段4实现代码尚未开始，入口状态为“等待复审”。即使本阶段代码测试通过，也不把真实规则包的静态失败误判为可发布；应由复审者确认受控标记迁移策略和真实规则主清单错位处理后，再决定是否放行阶段4。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3测试报告.md ==========
mtime=2026-08-25 01:01 size=2.4KB
# 阶段3测试报告

## 自动化结果

- 阶段3专项测试：9/9 通过。
- 全量测试：46/46 通过。
- UI 测试：11/11 通过，包含 offscreen 规则工程页双视图和静态检查文案验证。
- Smoke：待最终提交前再次执行，要求退出码 0。

专项覆盖包括：

- 真实 `ConfirmedVersion` 只读 AST 导入、10 脚本/77 规则类、源文件哈希不变；
- 多种脚本结构、语法错误显式报告，证明未通过 `import`/`exec` 执行规则源码；
- 分类视图/文件视图、主清单读取和内存内编辑，原始 Excel 哈希不变；
- 受控区域单点修改、区域外字节保持一致、重复/交叉/未闭合标记阻断；
- 高级编辑完整警告、只读/编辑切换、语法检查和差异生成；
- 外部修改检测、接受为新草稿、恢复当前受控版本；
- 禁止 JSON/SQLite/Excel/辅助模块运行时依赖；
- 静态失败阻断构建，构建前/后两次静态检查，发布确认门禁；
- 同一源码、同一版本、同一依赖输入的 manifest hash 和每文件 hash 确定性；
- 新构建/新发布目录输出，取消或失败不污染原始规则目录。

## 真实输入静态审计

真实包 AST 导入无解析错误，但静态门禁保留真实问题，不作猜测性修复：

| 问题代码 | 数量 | 含义 |
|---|---:|---|
| `MANAGED_MARKER_MISSING` | 10 | 每个原始规则脚本都缺少阶段3受控区域 |
| `MASTER_CLASS_MISMATCH` | 28 | 当前规则清单类名与 V 版本脚本中的类名存在错位 |
| `MASTER_SCRIPT_MISMATCH` | 2 | 主清单脚本引用下未找到对应规则类 |
| `MASTER_RULE_NOT_IMPLEMENTED` | 2 | 主清单规则未被当前脚本实现 |
| `FORBIDDEN_RUNTIME_FILE_REFERENCE` | 2 | 源码文本包含 `.xlsx` 资料引用，需人工确认是否运行时依赖 |

真实静态结果：44 个问题，静态检查失败；这是“阻断发布、保留问题”的验收证据。

## 遗留问题

1. 原始规则包尚未经过受控标记迁移和类名错位人工确认，因此不能直接构建/发布；这不允许通过自动脚本猜测修复。
2. 阶段3只提供依赖快照审计数据的挂接点，不生成或修改阶段2快照；依赖使用确认应由后续规则开发人员在工作副本中完成。
3. 真实规则的功能行为、漏检/误报和 SCADE 运行结果没有在本阶段验证，属于明确禁止范围。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\phase3_rework_pre_20260825\阶段3_规则工程_审计与自包含构建\阶段3验收记录.md ==========
mtime=2026-08-25 01:00 size=1.4KB
# 阶段3验收记录

## 验收边界

- 允许：只读规则包导入、AST 提取、规则主清单/标准元数据/依赖快照审计、工作副本编辑、静态检查、自包含构建、新目录发布。
- 禁止：修改原始 `ConfirmedVersion`，执行规则脚本，模拟 SCADE 检查结果，读取 `.etp`/`.xscade`/`.ann`，进入阶段4。

## 关键路径

```text
原始规则包（只读）
        ↓ AST 导入/双视图/审计
工作副本 + 受控基线
        ↓ 普通受控编辑或高级编辑确认
差异预览 → 静态检查 → 新的自包含脚本目录
        ↓ 再次静态检查 → 用户确认
新的规则发布目录
```

## 原件核验基线

| 原件 | SHA-256 / 基准 |
|---|---|
| `DataFetchImport.exe` | `C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F` |
| `ECB_2026_Check_rules.htm` | `D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A` |
| 数据字典源 Excel | `FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C` |
| 缩写源 Excel | `A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8` |
| `ConfirmedVersion` 规则清单 Excel | `BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532` |
| `ECB_2026_Check` | 1321 文件 / 44,240,589 字节 / 440 个 `.xscade` |

## 复审结论栏

- 阶段3实现：待复审。
- 阶段4入口：冻结，等待复审者确认。
- 当前提交不得自行开始阶段4。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\second_review_pre_fix_20260821_055128\阶段0_基线盘点与冻结\README.md ==========
mtime=2026-08-21 03:38 size=0.8KB
# SCADE规则与模型辅助工具

当前工程处于实施规格定义的“阶段 0：基线盘点与冻结”。本阶段只建立目录、基线记录和黄金样例说明，不实现正式业务功能。

## 目录

- `docs/`：阶段基线、旧功能清单和外部依赖结构。
- `src/`：后续分层源码目录，目前只保留目录骨架。
- `tests/`：测试夹具、单元测试、集成测试和黄金样例目录。
- `SCADE检查软件/`：用户提供的旧 EXE、规则脚本和开发基准，保持只读。

## 阶段 0 状态

静态基线已记录；旧 EXE 已在隔离副本中启动，但当前自动化探测未获得可枚举的主窗口控件。因此，逐页功能清单仍需人工确认后，才允许进入后续迁移阶段。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\second_review_pre_fix_20260821_055128\阶段0_基线盘点与冻结\阶段0说明.md ==========
mtime=2026-08-21 05:41 size=1.3KB
# 阶段 0：基线盘点与冻结

## 状态

静态基线、规则/依赖结构、SCADE 基准统计、旧功能迁移草案和黄金样例计划已完成。阶段 0/1 整改后，唯一可持续演进的源码位于产品根目录 `..\src`、`..\tests` 和 `..\run_dev.py`；本目录仅保留阶段记录，不再保留源码骨架或运行副本。

阶段门禁状态已拆分记录：

- 功能范围：L-01～L-14 作为旧 EXE 高层迁移范围，依据最终实施规格及“旧 EXE 未明确改变的功能保持”原则确认。
- 详细行为证据：逐页默认值、错误提示、黄金输入输出和边界行为仍待阶段 6 前补证，当前不得猜测。
- 开发验证副本机制：已在根源码中补充可复用复制/清单哈希/复制后校验工具及自动化测试。

## 本阶段产物

- `README.md`
- `docs/legacy-feature-inventory.md`
- `docs/rule-baseline.md`
- `docs/external-dependency-schema.md`
- `docs/scade-fixture-baseline.md`
- 根目录 `src/`、`tests/` 中的可复用验证工具和测试（阶段 0/1 整改后统一维护，不在本目录复制）
- 历史隔离探测副本已移入根目录 `_source_backups/`，不作为阶段交付物

## 下一阶段入口

阶段 1 只能在阶段 0 的清单门禁确认后开始；阶段 6 的旧功能迁移还必须使用黄金样例逐项验证。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\second_review_pre_fix_20260821_055128\阶段1_应用骨架_项目与本地数据\docs\phase1-test-report.md ==========
mtime=2026-08-21 05:36 size=4.2KB
# 阶段 1 测试与交付报告（整改版）

源码根目录：`..\..\src`、`..\..\tests`、`..\..\run_dev.py`。

阶段目录不再保存第二套源码；本报告只记录阶段 1 的实现和验收结果。

## 1. 本阶段实际完成项

- 建立 Python 分层源码结构：`app`、`domain`、`services`、`infrastructure`。
- 使用 PySide6 建立可启动桌面窗口。
- 实现五个一级导航：项目中心、规则工程、外部依赖、SCADE工程工具、版本与备份。
- 实现项目创建、工程目录绑定、工程目录打开和项目切换。
- 实现 SQLite 数据库初始化和版本迁移表。
- 实现项目、应用设置和审计事件的基础数据表。
- 实现本地用户数据目录：默认位于 Windows `LOCALAPPDATA\\SCADE辅助工具`，测试可通过 `SCADE_TOOL_DATA_DIR` 覆盖。
- 实现后台任务、进度报告、安全取消、完成和失败信号。
- 实现蓝白航空工业风格基础主题令牌和控件样式。
- 为本地开发运行时安装 PySide6 6.11.2，位置为根目录 `runtime\\site-packages`；该目录被 `.gitignore` 排除，不属于源码基线。
- 增加内置 `V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}` 和受控自定义版本模板的领域、服务、SQLite 迁移与测试基础。
- 增加可复用开发验证夹具复制、清单哈希和复制后校验工具。
- 修复后台任务完成后句柄不释放导致无法再次运行的问题。

## 2. 新增主要文件

```text
src/app/config.py
src/app/main.py
src/app/main_window.py
src/app/theme.py
src/domain/models.py
src/domain/versioning.py
src/services/project_service.py
src/services/settings_service.py
src/services/version_scheme_service.py
src/infrastructure/database/connection.py
src/infrastructure/database/migrations.py
src/infrastructure/database/repositories.py
src/infrastructure/filesystem/fixture_copy.py
src/infrastructure/tasks/task_runner.py
tests/test_database.py
tests/test_task_runner.py
tests/test_versioning.py
tests/test_fixture_copy.py
tests/integration/test_ui_shell.py
```

## 3. 已执行验证

### 3.1 源码编译

命令：

```text
python -m compileall -q src tests
```

结果：通过。

### 3.2 自动化测试

命令：

```text
python -m unittest discover -s tests -v
```

结果：12 项通过：

- SQLite 迁移幂等。
- 项目创建、重新读取和项目名称重复阻断。
- 应用设置读写。
- 任务取消状态可观察。
- 后台任务进度和完成信号。
- 主窗口五个模块和五个页面真实创建。
- 版本模板渲染、受控字段校验和 SQLite 版本模板迁移。
- 夹具复制、清单哈希和复制后清单一致性。
- 后台任务成功完成后可再次运行，且 UI 心跳计时器持续触发。

### 3.3 无交互启动

命令：

```text
QT_QPA_PLATFORM=offscreen python run_dev.py --smoke-test
```

结果：进程正常启动、创建窗口、自动退出，退出码为 0。

## 4. 启动方式

在源码根目录执行：

```text
python run_dev.py
```

如果使用本地运行时路径，入口会自动优先加载：

```text
runtime/site-packages
```

## 5. 本阶段边界

以下内容没有提前实现：

- 规则脚本导入、规则主清单和规则发布。
- 外部依赖 Excel 解析、字段映射和快照。
- SCADE 工程扫描、对象索引和引用图。
- ChangeSet、模型写入、备份和回滚。
- 旧 EXE 功能迁移。
- 正式安装包和完整视觉回归。

## 6. 偏差与遗留问题

- 实施规格要求阶段按门禁顺序推进；本次因用户明确要求先开始阶段 1，阶段 0 仍保留原样并等待另一模型审核。
- 审核整改已统一源码基线、补充 `.gitignore`、可复用验证夹具、版本模板基础骨架，并修复后台任务重复启动问题。
- PySide6 运行时已安装在本阶段目录，正式交付前仍需完成许可证清单和最终打包验证。
- 当前版本是开发骨架，不应被视为完整业务软件。
- 阶段 0/1 整改期间已统一源码根、补充可追溯基线并清理源码缓存和测试 SQLite；阶段 0 的一次性旧 EXE 探测证据仍仅作为历史记录保留。

## 7. 下一阶段入口

阶段 2 暂不开始。阶段 0/1 整改报告、测试结果和遗留问题提交复审后，再由用户确认是否进入阶段 2。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\second_review_report_pre_count_fix_20260821_055253\phase1-test-report.md ==========
mtime=2026-08-21 05:52 size=4.2KB
# 阶段 1 测试与交付报告（整改版）

源码根目录：`..\..\src`、`..\..\tests`、`..\..\run_dev.py`。

阶段目录不再保存第二套源码；本报告只记录阶段 1 的实现和验收结果。

## 1. 本阶段实际完成项

- 建立 Python 分层源码结构：`app`、`domain`、`services`、`infrastructure`。
- 使用 PySide6 建立可启动桌面窗口。
- 实现五个一级导航：项目中心、规则工程、外部依赖、SCADE工程工具、版本与备份。
- 实现项目创建、工程目录绑定、工程目录打开和项目切换。
- 实现 SQLite 数据库初始化和版本迁移表。
- 实现项目、应用设置和审计事件的基础数据表。
- 实现本地用户数据目录：默认位于 Windows `LOCALAPPDATA\\SCADE辅助工具`，测试可通过 `SCADE_TOOL_DATA_DIR` 覆盖。
- 实现后台任务、进度报告、安全取消、完成和失败信号。
- 实现蓝白航空工业风格基础主题令牌和控件样式。
- 为本地开发运行时安装 PySide6 6.11.2，位置为根目录 `runtime\\site-packages`；该目录被 `.gitignore` 排除，不属于源码基线。
- 增加内置 `V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}` 和受控自定义版本模板的领域、服务、SQLite 迁移与测试基础。
- 增加可复用开发验证夹具复制、清单哈希和复制后校验工具。
- 修复后台任务完成后句柄不释放导致无法再次运行的问题。

## 2. 新增主要文件

```text
src/app/config.py
src/app/main.py
src/app/main_window.py
src/app/theme.py
src/domain/models.py
src/domain/versioning.py
src/services/project_service.py
src/services/settings_service.py
src/services/version_scheme_service.py
src/infrastructure/database/connection.py
src/infrastructure/database/migrations.py
src/infrastructure/database/repositories.py
src/infrastructure/filesystem/fixture_copy.py
src/infrastructure/tasks/task_runner.py
tests/test_database.py
tests/test_task_runner.py
tests/test_versioning.py
tests/test_fixture_copy.py
tests/integration/test_ui_shell.py
```

## 3. 已执行验证

### 3.1 源码编译

命令：

```text
python -m compileall -q src tests
```

结果：通过。

### 3.2 自动化测试

命令：

```text
python -m unittest discover -s tests -v
```

结果：12 项通过：

- SQLite 迁移幂等。
- 项目创建、重新读取和项目名称重复阻断。
- 应用设置读写。
- 任务取消状态可观察。
- 后台任务进度和完成信号。
- 主窗口五个模块和五个页面真实创建。
- 版本模板渲染、受控字段校验和 SQLite 版本模板迁移。
- 夹具复制、清单哈希和复制后清单一致性。
- 后台任务成功完成后可再次运行，且 UI 心跳计时器持续触发。

### 3.3 无交互启动

命令：

```text
QT_QPA_PLATFORM=offscreen python run_dev.py --smoke-test
```

结果：进程正常启动、创建窗口、自动退出，退出码为 0。

## 4. 启动方式

在源码根目录执行：

```text
python run_dev.py
```

如果使用本地运行时路径，入口会自动优先加载：

```text
runtime/site-packages
```

## 5. 本阶段边界

以下内容没有提前实现：

- 规则脚本导入、规则主清单和规则发布。
- 外部依赖 Excel 解析、字段映射和快照。
- SCADE 工程扫描、对象索引和引用图。
- ChangeSet、模型写入、备份和回滚。
- 旧 EXE 功能迁移。
- 正式安装包和完整视觉回归。

## 6. 偏差与遗留问题

- 实施规格要求阶段按门禁顺序推进；本次因用户明确要求先开始阶段 1，阶段 0 仍保留原样并等待另一模型审核。
- 审核整改已统一源码基线、补充 `.gitignore`、可复用验证夹具、版本模板基础骨架，并修复后台任务重复启动问题。
- PySide6 运行时已安装在产品根目录 `runtime`，正式交付前仍需完成许可证清单和最终打包验证。
- 当前版本是开发骨架，不应被视为完整业务软件。
- 阶段 0/1 整改期间已统一源码根、补充可追溯基线并清理源码缓存和测试 SQLite；阶段 0 的一次性旧 EXE 探测证据仍仅作为历史记录保留。

## 7. 下一阶段入口

阶段 2 暂不开始。阶段 0/1 整改报告、测试结果和遗留问题提交复审后，再由用户确认是否进入阶段 2。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\stage1_pre_review_fix_20260821_053035\README.md ==========
mtime=2026-08-21 04:24 size=0.8KB
# 阶段 1：应用骨架、项目和本地数据

## 当前状态

阶段 1 开发版已实现并通过本阶段自动化验证，详细结果见 `docs/phase1-test-report.md`。规则工程、外部依赖、SCADE 扫描和模型写入仍未实现，分别属于后续阶段。

## 目标

建立 Python 3.12、PySide6、SQLite 和后台任务基础，完成五个一级导航、项目创建/打开/切换、基础设置和迁移机制。

## 计划产物

- 可启动的 Windows 开发版
- `src/` 分层实现
- SQLite 初始化与迁移
- 项目、版本模板和基础设置服务
- 后台任务、进度显示和安全取消组件
- 蓝白航空工业主题令牌和基础控件
- 阶段测试与验收报告

## 禁止

不实现空壳业务页面，不在 UI 层直接访问数据库或文件，不提前实现后续阶段的正式业务功能。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\_source_backups\stage1_pre_review_fix_20260821_053035\docs\phase1-test-report.md ==========
mtime=2026-08-21 04:24 size=3.1KB
# 阶段 1 测试与交付报告

## 1. 本阶段实际完成项

- 建立 Python 分层源码结构：`app`、`domain`、`services`、`infrastructure`。
- 使用 PySide6 建立可启动桌面窗口。
- 实现五个一级导航：项目中心、规则工程、外部依赖、SCADE工程工具、版本与备份。
- 实现项目创建、工程目录绑定、工程目录打开和项目切换。
- 实现 SQLite 数据库初始化和版本迁移表。
- 实现项目、应用设置和审计事件的基础数据表。
- 实现本地用户数据目录：默认位于 Windows `LOCALAPPDATA\\SCADE辅助工具`，测试可通过 `SCADE_TOOL_DATA_DIR` 覆盖。
- 实现后台任务、进度报告、安全取消、完成和失败信号。
- 实现蓝白航空工业风格基础主题令牌和控件样式。
- 为本地开发运行时安装 PySide6 6.11.2，位置为本阶段 `runtime\\site-packages`。

## 2. 新增主要文件

```text
run_dev.py
pyproject.toml
requirements.txt
src/app/config.py
src/app/main.py
src/app/main_window.py
src/app/theme.py
src/domain/models.py
src/services/project_service.py
src/services/settings_service.py
src/infrastructure/database/connection.py
src/infrastructure/database/migrations.py
src/infrastructure/database/repositories.py
src/infrastructure/tasks/task_runner.py
tests/test_database.py
tests/test_task_runner.py
tests/integration/test_ui_shell.py
```

## 3. 已执行验证

### 3.1 源码编译

命令：

```text
python -m compileall -q src tests
```

结果：通过。

### 3.2 自动化测试

命令：

```text
python -m unittest discover -s tests -v
```

结果：6 项通过：

- SQLite 迁移幂等。
- 项目创建、重新读取和项目名称重复阻断。
- 应用设置读写。
- 任务取消状态可观察。
- 后台任务进度和完成信号。
- 主窗口五个模块和五个页面真实创建。

### 3.3 无交互启动

命令：

```text
QT_QPA_PLATFORM=offscreen python run_dev.py --smoke-test
```

结果：进程正常启动、创建窗口、自动退出，退出码为 0。

## 4. 启动方式

在本阶段目录执行：

```text
python run_dev.py
```

如果使用本地运行时路径，入口会自动优先加载：

```text
runtime/site-packages
```

## 5. 本阶段边界

以下内容没有提前实现：

- 规则脚本导入、规则主清单和规则发布。
- 外部依赖 Excel 解析、字段映射和快照。
- SCADE 工程扫描、对象索引和引用图。
- ChangeSet、模型写入、备份和回滚。
- 旧 EXE 功能迁移。
- 正式安装包和完整视觉回归。

## 6. 偏差与遗留问题

- 实施规格要求阶段按门禁顺序推进；本次因用户明确要求先开始阶段 1，阶段 0 仍保留原样并等待另一模型审核。
- PySide6 运行时已安装在本阶段目录，正式交付前仍需完成许可证清单和最终打包验证。
- 当前版本是开发骨架，不应被视为完整业务软件。

## 7. 下一阶段入口

阶段 2 入口需要阶段 1 验收通过，并继续使用阶段 0 的依赖结构基线；阶段 0 审核意见如发现问题，应先修正对应阶段 0 文档或基线记录，不直接覆盖历史文件。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段0_基线盘点与冻结\README.md ==========
mtime=2026-08-21 05:52 size=0.9KB
# SCADE规则与模型辅助工具

当前工程处于实施规格定义的“阶段 0：基线盘点与冻结”。本阶段只建立基线记录和黄金样例说明，不实现正式业务功能。

## 目录

- `docs/`：阶段基线、旧功能清单和外部依赖结构。
- `..\src/`：产品根目录的唯一持续演进源码。
- `..\tests/`：产品根目录的唯一自动化测试和验证夹具目录。
- `..\tests\golden\README.md`：阶段 0 黄金样例计划说明。
- `..\..\SCADE检查软件/`：产品根目录外的用户参考资料，只读使用。

## 阶段 0 状态

静态基线已记录；旧 EXE 已在隔离副本中启动，但当前自动化探测未获得可枚举的主窗口控件。L-01～L-14 的高层迁移范围已确认；逐页默认值、错误提示、黄金输入输出和边界行为仍待阶段 6 前补证，当前不得猜测实现。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段0_基线盘点与冻结\阶段0说明.md ==========
mtime=2026-08-21 05:52 size=1.4KB
# 阶段 0：基线盘点与冻结

## 状态

静态基线、规则/依赖结构、SCADE 基准统计、旧功能迁移草案和黄金样例计划已完成。阶段 0/1 整改后，唯一可持续演进的源码位于产品根目录 `..\src`、`..\tests` 和 `..\run_dev.py`；本目录仅保留阶段记录，不再保留源码骨架或运行副本。

阶段门禁状态已拆分记录：

- 功能范围：L-01～L-14 作为旧 EXE 高层迁移范围，依据最终实施规格及“旧 EXE 未明确改变的功能保持”原则确认。
- 详细行为证据：逐页默认值、错误提示、黄金输入输出和边界行为仍待阶段 6 前补证，当前不得猜测。
- 开发验证副本机制：已在根源码中补充可复用复制/清单哈希/复制后校验工具及自动化测试。

## 本阶段产物

- `README.md`
- `docs/legacy-feature-inventory.md`
- `docs/rule-baseline.md`
- `docs/external-dependency-schema.md`
- `docs/scade-fixture-baseline.md`
- 产品根目录 `tests/golden/README.md`：黄金样例计划说明
- 根目录 `src/`、`tests/` 中的可复用验证工具和测试（阶段 0/1 整改后统一维护，不在本目录复制）
- 历史隔离探测副本已移入根目录 `_source_backups/`，不作为阶段交付物

## 下一阶段入口

阶段 1 只能在阶段 0 的清单门禁确认后开始；阶段 6 的旧功能迁移还必须使用黄金样例逐项验证。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段0_基线盘点与冻结\docs\external-dependency-schema.md ==========
mtime=2026-08-21 03:38 size=3.5KB
# 外部依赖结构基线（阶段 0）

本文件记录 Excel 的可观察结构，不固化为程序中的硬编码 Sheet/列名。正式导入必须使用字段映射模板，并在结构变化时要求重新确认。

## 1. 数据字典与故障数据

文件：`附件-ECB数据字典-持续更新.xlsx`

- SHA-256：`FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C`
- Sheet `附表1-数据字典`：2,264 行、37 列；有效数据行约 1,495。
  - 主要字段：序号、数据名称、新名称（符合建模标准）、数据类型、中文释义、信号分类、初始值、单位、任务分配、备注、设备需求 C 版。
  - 当前静态检查发现“数据名称”有 1 个重复值：`FL_IBITIGVFinished`。
  - “新名称”有 1 个重复值：`FL_IBITIGVFin`。
- Sheet `附表2-故障字典`：218 行、17 列；故障代码非空 216 个且当前未发现重复。
  - 主要字段：序号、故障名称、故障代码、故障计数器、采样时间(ms)、ECB运行状态（SL等级）、备注、引气故障、任务分配、综合SL。
  - 状态字段横向展开为上电、待机、启动、稳态、冷转、停车、自检等列。
- Sheet `附表3-故障数据记录表`：38 行、9 列。
  - 主要字段：序号、符号、名称、记录时机、分辨率、单位、备注、来源章节等。

重复结论仅针对本次输入文件的当前非空字段值；正式软件仍必须在每次导入重新校验，并在名称重复时阻断导入/发布。SCADE 中一个变量被多处引用是正常引用关系，不应按 Excel 名称唯一性规则误报。

## 2. 缩略语和单词字典

文件：`ECB项目英文单词简写表.xlsx`

- SHA-256：`A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8`
- Sheet `表1-缩略语字典`：67 行、3 列；字段为缩略语、英文全称、中文名称。
- Sheet `表2-单词字典`：182 行、14 列；前 5 个有效字段为英文全称、替换词、英文简称、中文含义、疑似问题/建议。
- Sheet `表3-下标类变量字典`：15 行、2 列；字段为下标变量、中文名称。
- Sheet `填写规则`：16 行、2 列；记录命名、简称、大小写、疑似错误和连写词处理规则。

## 3. 规则自动化说明表

文件：`ConfirmedVersion/SMS_8.7_规则自动化说明.xlsx`

- SHA-256：`BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532`
- Sheet `规则自动化说明`：108 行（含表头）、12 列。
- 该表不是业务依赖数据字典，而是规则主清单的当前输入参考；其结构与 Python 脚本的实际类名存在编号差异，需独立审计。

## 4. 导入映射约束

阶段 2 实现时应至少支持以下目标字段，不把源列名写死：

| 依赖类型 | 目标字段 | 当前样例来源 |
|---|---|---|
| 数据字典 | `old_name`、`canonical_name`、`data_type`、`description`、`unit`、`task` | 附表1前 11 个字段 |
| 故障字典 | `fault_name`、`fault_code`、`counter`、`sample_time_ms`、`state_levels` | 附表2多级状态列 |
| 故障记录 | `symbol`、`name`、`record_trigger`、`resolution`、`unit`、`reference` | 附表3 |
| 缩略语 | `abbreviation`、`english_full_name`、`chinese_name` | 表1 |
| 单词规则 | `english_full_name`、`replacement`、`short_form`、`meaning`、`review_note` | 表2 |
| 下标变量 | `subscript_name`、`meaning` | 表3 |

每次导入必须记录源文件哈希、映射模板版本、样例值、重复项和缺失字段；软件内编辑形成草稿，不覆盖源 Excel。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段0_基线盘点与冻结\docs\legacy-feature-inventory.md ==========
mtime=2026-08-21 05:41 size=4.4KB
# 旧 EXE 功能盘点（阶段 0 范围基线）

## 1. 盘点范围

本清单对应实施规格第 13 章和第 18 章阶段 0。旧软件没有可维护源码，不能仅凭文件名推断完整行为；本文件区分“已确认的高层迁移范围”“静态证据”和“尚未观察到的详细行为”。

原始参考文件：

- `SCADE检查软件/DataFetchImport.exe`
- `SCADE检查软件/ECB_2026_Check_rules.htm`
- `SCADE检查软件/ConfirmedVersion/`
- `SCADE检查软件/ECB_2026_Check/`

旧 EXE 原文件 SHA-256：

```text
C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F
```

## 2. 当前已知功能基线

以下项目来自历史方案对话和实施规格，属于“迁移前待逐项验证”的已知基线，不等于已经完成 UI 盘点：

| 编号 | 功能 | 盘点状态 | 需要记录的黄金结果 |
|---|---|---|---|
| L-01 | 打开和保存 SCADE XML | 范围已确认；详细行为待补证 | 输入工程、保存路径、保存后结构和错误提示 |
| L-02 | Variable 导入 | 范围已确认；详细行为待补证 | 输入模板、字段、目标文件、有效/无效提示 |
| L-03 | Variable 导出 | 范围已确认；详细行为待补证 | 输出文件名、Sheet、列、空值和编码 |
| L-04 | Sensor 导入/导出 | 范围已确认；详细行为待补证 | 同上，并记录对象类型差异 |
| L-05 | Constant 导入/导出 | 范围已确认；详细行为待补证 | 同上，并记录初始值和数据类型 |
| L-06 | Type 导入/导出 | 范围已确认；详细行为待补证 | 枚举、结构体、数组和嵌套类型结果 |
| L-07 | Field 相关处理 | 范围已确认；详细行为待补证 | 输入、输出、字段定位和引用结果 |
| L-08 | 从 ETP 读取或导出 Operator 信息 | 范围已确认；详细行为待补证 | ETP 选择、Operator 字段和输出格式 |
| L-09 | Variable/Sensor/Constant/Type/Field 批量重命名 | 范围已确认；详细行为待补证 | 映射表、冲突处理、引用同步和文件变化 |
| L-10 | Excel 映射导入 | 范围已确认；详细行为待补证 | Sheet/列选择、重复值、缺列和错误提示 |
| L-11 | 导入导出模板生成 | 范围已确认；详细行为待补证 | 模板文件名、Sheet、列、默认值 |
| L-12 | Assignment.c 生成 | 范围已确认；详细行为待补证 | 生成路径、文本结构、编码和覆盖行为 |
| L-13 | 批注 JPG/TXT 生成 | 范围已确认；详细行为待补证 | 尺寸、格式、命名、文字和输出目录 |
| L-14 | 相关模型内容批量写入 | 范围已确认；详细行为待补证 | 写入对象、引用、备份/失败行为和结果 |

## 3. 隔离运行记录

运行时间：2026-08-21 03:33:49（本地时间）。

历史运行副本（整改前记录，现已移出阶段目录）：

```text
_source_backups/stage0_pre_review_cleanup_20260821_054015/test_runs/stage0_legacy_probe_20260821_033349/DataFetchImport.exe
```

结果：

- 副本启动成功，进程保持响应。
- 进程没有暴露非空主窗口标题。
- Windows UI Automation 未找到该进程的顶层窗口：`UIA_WINDOW_NOT_FOUND`。
- 探测完成后只终止了隔离副本进程，未触及原 EXE、原工程或原 Excel。
- 当前结果不能证明旧 EXE 没有界面，也不能证明任何按钮、字段或默认值；它只说明本次自动化探测没有取得 UI 控件树。

## 4. 盘点缺口与门禁

以下内容仍缺少可复核证据：

1. 每一页的页面名称、按钮名称和可用条件。
2. 每个输入框、下拉框、文件选择器的默认值和校验规则。
3. 每个功能的有效输入、无效输入、输出文件和错误提示。
4. 旧 EXE 的窗口交互与输出覆盖规则。
5. 每项功能对应的黄金输入输出样例。

因此 L-01～L-14 已作为高层迁移范围确认，但逐页默认值、错误提示、黄金输入输出和边界行为仍未形成证据。未经证据支持的详细行为不得在新软件中猜测实现；阶段 6 旧功能迁移必须在阶段 6 前补齐并逐项验收。

## 5. 隔离验证约束

- 旧 EXE 只能从临时 `test_runs/<测试编号>/` 的副本运行；阶段目录不保存运行副本。
- `ECB_2026_Check` 作为只读基准；验证操作使用独立副本。
- 不连接外部设备，不联网，不打开用户正式工程进行试错。
- 每项黄金样例记录输入哈希、输出清单和比较标准。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段0_基线盘点与冻结\docs\rule-baseline.md ==========
mtime=2026-08-21 03:38 size=3.6KB
# 规则包基线（阶段 0）

## 1. 输入与不可变边界

当前规则参考目录：

```text
SCADE检查软件/ConfirmedVersion/
```

本次盘点只读打开 Python、Excel 和 DOCX；未修改目录内容。

目录基线：

| 指标 | 结果 |
|---|---:|
| 文件数 | 12 |
| 总字节数 | 980,112 |
| Python 脚本 | 10 |
| 规则说明 Excel | 1 |
| 规则说明 DOCX | 1 |
| 目录清单 SHA-256 | `EB2056B226D7E14DB3A846062ED3B2B16CC8886D0210A26B20867BCEBB2D4CF6` |

## 2. Python 脚本静态盘点

使用 Python AST 解析类和导入，不导入 `scade`，避免依赖 SCADE 运行时。

| 脚本 | 字节数 | AST 规则类数 | 规则类范围/示例 |
|---|---:|---:|---|
| `5.1_Naming_Mandatory_V5.py` | 74,198 | 18 | SMS_1–5、8–12、16、23、25、27、34–37、42 |
| `5.1_Naming_Advisory_V5.py` | 97,523 | 16 | SMS_6、7、10、15、17–20、22、30、32、33、38–41 |
| `5.2_DataType_Mandatory_V3.py` | 28,463 | 11 | SMS_43–47、49、70、72–75 |
| `5.2_DataType_Advisory_V4.py` | 15,231 | 8 | SMS_48、50、51、65、66、69、71、76 |
| `5.3_Comment_Mandatory_V4.py` | 33,145 | 3 | SMS_77–79 |
| `5.4_Tracability_Mandatory_V5.py` | 13,845 | 1 | SMS_80 |
| `5.5_Others_Mandatory_V3.py` | 71,724 | 10 | SMS_81、82、84–86、89–91、95、96 |
| `5.5_Others_Advisory_V3.py` | 26,310 | 6 | SMS_83、87、88、92–94 |
| `5.7_Supplementary_Mandatory_V4.py` | 11,450 | 2 | SMS_99、102 |
| `5.7_Supplementary_Advisory_V4.py` | 10,369 | 2 | SMS_106–107 |
| **合计** | **382,258** | **77** | — |

共同依赖事实：规则脚本依赖 `scade`/SCADE Rules API；部分脚本使用 `re`，部分使用 `os`。规则发布时必须继续满足“独立、自包含 Python 脚本”边界，不能把 SQLite、Excel 或辅助模块作为运行时依赖。

## 3. 规则说明 Excel 对照

文件：`ConfirmedVersion/SMS_8.7_规则自动化说明.xlsx`

- Sheet：`规则自动化说明`
- 数据行：107；列数：12
- 文件 SHA-256：`BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532`
- 章节行数：5.1 命名 42、5.2 数据类型 34、5.3 注释 3、5.4 追溯 1、5.5 其他 16、5.7 补充 11。
- 必要/建议：必要 52、建议 55。
- 自动化方式：可完全自动检查 56、建议性预检查 17、仅人工检查 30，另有 4 行属于轻量/提示/半自动/默认符合的细分方式。

12 列依次为：

```text
SMS编号、章节、规则内容、必要/建议、自动化方式、检查对象、
对应脚本文件、规则类名、简要判断逻辑、已知例外、
无法自动检查原因、测试样本/数据来源
```

## 4. 已发现的对照风险

事实：Excel 记录 107 条，而当前 Python AST 中只有 77 个规则类；二者不是一一对应。

进一步事实：Excel 的部分规则类名仍使用旧编号/旧命名，而 Python 文件头和类名已出现 8.7 重编号后的 SMS_38–80。例如：

- Excel 中存在 `SMS_38_AvoidUppercaseI`、`SMS_38_ZeroLiterals` 等旧/并列命名；Python 当前类为 `SMS_38_ExplicitZeroType`。
- Excel 中存在 `SMS_41_NoLocalVarInIfBlock`、`SMS_42_ExplicitDataType`；Python 当前类为 `SMS_42_NoLocalVarInIfBlock`，数据类型规则从 SMS_43 开始。
- Excel 含 `SMS_100_DiagramA3Size`、`SMS_101_NoOverlapOrCrossing` 的人工规则记录；当前 Python 规则包没有对应类，这与脚本头部注明“人工-only/removed”相符。

结论：不能把 Excel 行数直接当作可执行规则数，也不能仅按 SMS 编号自动合并。阶段 3 必须通过规则主清单完成“规则 ID、标准条目、脚本、类名、人工/自动状态”的人工审计；在此之前不自动改写规则逻辑。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段0_基线盘点与冻结\docs\scade-fixture-baseline.md ==========
mtime=2026-08-21 03:38 size=1.9KB
# SCADE 开发基准工程基线（阶段 0）

## 1. 基准边界

基准工程：

```text
SCADE检查软件/ECB_2026_Check/
```

该目录是只读开发基准。本次只读扫描未修改其中任何文件；所有后续旧 EXE/新软件验证必须复制到 `test_runs/<测试编号>/`。

## 2. 文件统计

| 指标 | 结果 |
|---|---:|
| 文件数 | 1,321 |
| 总字节数 | 44,240,589 |
| `.xscade` | 440 |
| `.etp` | 1 |
| `.ann` | 21 |
| `.txt` | 29 |
| `.jpg` | 24 |
| `.c` / `.h` | 372 / 372 |
| `.o` | 26 |
| 目录清单 SHA-256 | `D21F621DC296943D35C3F70E54450A3E4F547FB5617912A21A7F482A89D3505F` |

其他可观察生成物包括 `.dll`、`.exe`、`.log`、`.htm`、`.xml`、`.cgcs`、`.ewo`、`.vsw`、`.sss`、`.scade`、`.def`、`.ini` 和 `.bat`。扫描器必须默认排除生成物、日志和临时文件，不能把它们误当作模型源文件。

## 3. 目录和样本

主要模型/资源目录：

```text
APUMODEL  ARINC  ARINCIN  COR  ECB_2026_rules_img  FM  import
ISM       KCG    NOTE     OSM  SM                  Task200ms
Task20ms  Task5ms  UTILS
```

典型模型文件包括：

- `APUMODEL.xscade`
- `ECB_2026_Check.xscade`
- `COR.xscade`
- `SM.xscade`
- `Task5ms.xscade`、`Task20ms.xscade`、`Task200ms.xscade`
- `ARINC.xscade`、`ARINCIN.xscade`、`ARINCOUT.xscade`

## 4. 阶段 4 的扫描要求输入

基于当前样本，后续只读扫描至少要记录：

1. 文件相对路径、扩展名、编码、换行和 SHA-256。
2. `.xscade`、`.etp`、`.ann` 的解析状态。
3. Operator、Variable、Sensor、Constant、Type、Field 等对象的定义位置、作用域和 OID。
4. 跨文件引用的源、目标、引用类型和位置。
5. 生成物排除原因和索引缓存失效条件。

阶段 4 验收前，必须验证扫描前后基准目录所有文件哈希一致；本文件的基准清单哈希用于发现基准被意外污染。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段1_应用骨架_项目与本地数据\README.md ==========
mtime=2026-08-21 05:33 size=1KB
# 阶段 1：应用骨架、项目和本地数据

## 当前状态

阶段 1 开发版已实现并完成整改，详细结果见 `docs/phase1-test-report.md`。唯一源码位于上级目录的 `src/`、`tests/`、`run_dev.py`、`pyproject.toml` 和 `requirements.txt`；本目录只保存阶段说明与验收报告。规则工程、外部依赖、SCADE 扫描和模型写入仍未实现，分别属于后续阶段。

## 目标

建立 Python 3.12、PySide6、SQLite 和后台任务基础，完成五个一级导航、项目创建/打开/切换、基础设置和迁移机制。

## 计划产物

- 可启动的 Windows 开发版
- `src/` 分层实现
- SQLite 初始化与迁移
- 项目、版本模板和基础设置服务
- 后台任务、进度显示和安全取消组件
- 蓝白航空工业主题令牌和基础控件
- 阶段测试与验收报告

## 禁止

不实现空壳业务页面，不在 UI 层直接访问数据库或文件，不提前实现后续阶段的正式业务功能。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段1_应用骨架_项目与本地数据\docs\phase1-test-report.md ==========
mtime=2026-08-21 05:53 size=4.3KB
# 阶段 1 测试与交付报告（整改版）

源码根目录：`..\..\src`、`..\..\tests`、`..\..\run_dev.py`。

阶段目录不再保存第二套源码；本报告只记录阶段 1 的实现和验收结果。

## 1. 本阶段实际完成项

- 建立 Python 分层源码结构：`app`、`domain`、`services`、`infrastructure`。
- 使用 PySide6 建立可启动桌面窗口。
- 实现五个一级导航：项目中心、规则工程、外部依赖、SCADE工程工具、版本与备份。
- 实现项目创建、工程目录绑定、工程目录打开和项目切换。
- 实现 SQLite 数据库初始化和版本迁移表。
- 实现项目、应用设置和审计事件的基础数据表。
- 实现本地用户数据目录：默认位于 Windows `LOCALAPPDATA\\SCADE辅助工具`，测试可通过 `SCADE_TOOL_DATA_DIR` 覆盖。
- 实现后台任务、进度报告、安全取消、完成和失败信号。
- 实现蓝白航空工业风格基础主题令牌和控件样式。
- 为本地开发运行时安装 PySide6 6.11.2，位置为根目录 `runtime\\site-packages`；该目录被 `.gitignore` 排除，不属于源码基线。
- 增加内置 `V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}` 和受控自定义版本模板的领域、服务、SQLite 迁移与测试基础。
- 增加可复用开发验证夹具复制、清单哈希和复制后校验工具。
- 修复后台任务完成后句柄不释放导致无法再次运行的问题。

## 2. 新增主要文件

```text
src/app/config.py
src/app/main.py
src/app/main_window.py
src/app/theme.py
src/domain/models.py
src/domain/versioning.py
src/services/project_service.py
src/services/settings_service.py
src/services/version_scheme_service.py
src/infrastructure/database/connection.py
src/infrastructure/database/migrations.py
src/infrastructure/database/repositories.py
src/infrastructure/filesystem/fixture_copy.py
src/infrastructure/tasks/task_runner.py
tests/test_database.py
tests/test_task_runner.py
tests/test_versioning.py
tests/test_fixture_copy.py
tests/integration/test_ui_shell.py
```

## 3. 已执行验证

### 3.1 源码编译

命令：

```text
python -m compileall -q src tests
```

结果：通过。

### 3.2 自动化测试

命令：

```text
python -m unittest discover -s tests -v
```

结果：13 项通过：

- SQLite 迁移幂等。
- 项目创建、重新读取和项目名称重复阻断。
- 应用设置读写。
- 任务取消状态可观察。
- 后台任务进度和完成信号。
- 主窗口五个模块和五个页面真实创建。
- 版本模板渲染、受控字段校验和 SQLite 版本模板迁移。
- 夹具复制、清单哈希、复制后清单一致性以及源目录/源目录子目录目标路径阻断。
- 后台任务成功完成后可再次运行，且 UI 心跳计时器持续触发。

### 3.3 无交互启动

命令：

```text
QT_QPA_PLATFORM=offscreen python run_dev.py --smoke-test
```

结果：进程正常启动、创建窗口、自动退出，退出码为 0。

## 4. 启动方式

在源码根目录执行：

```text
python run_dev.py
```

如果使用本地运行时路径，入口会自动优先加载：

```text
runtime/site-packages
```

## 5. 本阶段边界

以下内容没有提前实现：

- 规则脚本导入、规则主清单和规则发布。
- 外部依赖 Excel 解析、字段映射和快照。
- SCADE 工程扫描、对象索引和引用图。
- ChangeSet、模型写入、备份和回滚。
- 旧 EXE 功能迁移。
- 正式安装包和完整视觉回归。

## 6. 偏差与遗留问题

- 实施规格要求阶段按门禁顺序推进；阶段 0/1 已按复审意见完成整改，当前保留报告并等待复审。
- 审核整改已统一源码基线、补充 `.gitignore`、可复用验证夹具、版本模板基础骨架，并修复后台任务重复启动问题。
- PySide6 运行时已安装在产品根目录 `runtime`，正式交付前仍需完成许可证清单和最终打包验证。
- 当前版本是开发骨架，不应被视为完整业务软件。
- 阶段 0/1 整改期间已统一源码根、补充可追溯基线并清理源码缓存和测试 SQLite；阶段 0 的一次性旧 EXE 探测证据仍仅作为历史记录保留。

## 7. 下一阶段入口

阶段 2 暂不开始。阶段 0/1 整改报告、测试结果和遗留问题提交复审后，再由用户确认是否进入阶段 2。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段1_应用骨架_项目与本地数据\docs\阶段0_1整改说明.md ==========
mtime=2026-08-21 05:36 size=3.3KB
# 阶段 0/1 整改说明

## 结论

阶段 0/1 已按审核意见完成整改并通过当前自动化验证；阶段 2 不满足入口条件，当前停止等待复审。

## 整改项与结果

### 1. 唯一源码基线

已将原阶段 1 源码从阶段目录迁移到产品根目录，唯一源码入口为：

```text
F:\工作\SCADE检查软件\SCADE检查软件1.0\src
F:\工作\SCADE检查软件\SCADE检查软件1.0\tests
F:\工作\SCADE检查软件\SCADE检查软件1.0\run_dev.py
F:\工作\SCADE检查软件\SCADE检查软件1.0\pyproject.toml
F:\工作\SCADE检查软件\SCADE检查软件1.0\requirements.txt
```

阶段目录仅保存阶段说明、测试报告和验收记录，不再复制第二套源码。

### 2. 源码可追溯性

- 根目录新增 `.gitignore`。
- 已排除 `runtime`、`__pycache__`、`*.pyc`、SQLite、`test_runs` 和本地整改备份。
- 已在产品根目录初始化 Git 仓库。
- 整改前 27 个源文件已复制到 `_source_backups/stage1_pre_review_fix_20260821_053035/`，复制哈希全部一致。
- PySide6 runtime 保留为本机开发依赖，不纳入源码基线，也不复制到阶段 2 目录。

### 3. 阶段 0 副本机制门禁

新增：

```text
src/infrastructure/filesystem/fixture_copy.py
tests/test_fixture_copy.py
```

工具支持源夹具复制、逐文件 SHA-256、清单哈希和复制后校验，并可生成 `fixture-manifest.json`。自动化测试已验证复制前后清单哈希一致。

### 4. 旧 EXE 功能范围

- L-01～L-14 的高层迁移范围已确认。
- 逐页默认值、错误提示、黄金输入输出和边界行为仍待阶段 6 前补证。
- 当前没有根据缺失证据猜测旧 EXE 行为。

### 5. 后台任务

已修复成功/取消/失败后任务句柄不释放的问题，新增 `task_running` 状态；后台任务结束后可以再次启动。新增测试覆盖：

- 连续成功执行两次。
- UI 心跳计时器在后台任务运行期间持续触发。
- 任务结束后句柄为空、运行状态复位。

### 6. 阶段 1 版本模板基础

已新增：

- 领域模型：`src/domain/versioning.py`
- 服务：`src/services/version_scheme_service.py`
- SQLite 迁移版本 2：`version_templates`
- 内置模板：`V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}`
- 受控自定义字段：`MAJOR`、`MINOR`、`DATE`、`SEQUENCE`、`PROJECT`、`STAGE`
- 模板渲染、非法字段和持久化测试

完整版本管理、依赖版本、同步状态和发布联动仍属于阶段 2 及以后。

## 测试结果

```text
python -m compileall -q src tests       PASS
python -m unittest discover -s tests   12/12 PASS
python run_dev.py --smoke-test          EXIT 0
```

原始 EXE、规则脚本、Excel 和 `ECB_2026_Check` 基准未修改；整改前记录的关键哈希仍匹配。

## 遗留问题

1. PySide6 6.11.2 runtime 仍需在最终交付阶段完成许可证清单和打包验证。
2. 旧 EXE 的详细行为证据仍未完成，不能开始旧功能迁移实现。
3. 阶段 1 仅完成版本模板基础骨架，未实现完整版本发布流程。

## 阶段 2 入口结论

**不满足，停止。**

原因：阶段 0/1 整改需要先由审核模型复审；在复审通过和用户明确授权前，不创建阶段 2 的业务源码、不实现外部依赖导入和同步状态功能。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段2_版本_外部依赖与同步状态\README.md ==========
mtime=2026-08-21 10:12 size=1.2KB
# 阶段 2：版本、外部依赖和同步状态

## 目标

完成版本模板、Excel 字段映射、依赖草稿、差异、不可变快照和七种同步状态。

## 已完成产物

- 缩写、数据字典和故障码适配器
- 可保存、可版本化且带完整表头/结构签名/用途分类的字段映射模板
- 真实用户字段下拉、样例预览、先校验后持久化
- 缺失值、非法字符、唯一性、大小写、同名不同义、一对多和冲突校验
- 草稿逐条编辑审计、最新快照基线和新增/修改/删除/冲突差异
- 七状态真实文件/数据库计算与页面摘要
- 快照 JSON 导入导出、新 Excel 副本导出
- 内置/自定义版本模板配置、下一版建议与不可变历史
- 阶段测试、真实原始输入验收与整改报告

唯一源码仍位于产品根目录 `..\src`、`..\tests`、`..\run_dev.py`、`..\pyproject.toml`；本目录只保存本阶段 README、测试报告和验收记录。

本阶段未实现规则工程、规则审计、自包含构建或任何阶段 3 功能；阶段 3 入口仍停止等待复审。

## 禁止

不写死 Sheet/列名，不覆盖源 Excel，不自动发布快照。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段2_版本_外部依赖与同步状态\docs\阶段2完成说明.md ==========
mtime=2026-08-21 11:37 size=8.1KB
# 阶段 2 整改完成说明、测试结果与入口判断

## 1. 本轮结论

阶段 2“版本、外部依赖和同步状态”已按复审意见完成整改及本轮状态安全收尾，仍只在产品根唯一源码上增量开发；没有开始阶段 3。当前停止等待复审。

本轮修正了上一版测试用错误业务列、用 `__row_number__` 绕过唯一性、先保存模板后校验、UI没有真实差异/状态/导出入口等问题。

本轮收尾针对复审提交 `b96b56d`：恢复可用的快照 JSON 导入入口，阻断自定义模板覆盖内置模板，识别“表2-单词字典”并联动用途/类型/字段/版本配置，删除重复的旧 `DependencyPage` 定义，并固化真实 v3 数据库迁移到 v4 的回归测试。

本轮针对 `4cf4f83` 补齐跨操作上下文隔离：配置变化、新 Excel 检查和 JSON 导入不再让旧草稿、快照或冲突状态残留到新操作；JSON 导入后的导出和发布只绑定新快照。

## 2. 真实输入验收证据

所有原始文件只读使用，清理成功验证使用临时导出副本；原件没有被覆盖或重写。

| 输入 | 真实语义映射 | 结果 |
|---|---|---|
| `ECB项目英文单词简写表.xlsx` 的“缩略语” | 英文全称 → 缩略语；中文名称 → 含义 | 原件按真实映射阻断；检测到 `Starter Air Valve` 重复及目标唯一性问题 |
| `附件-ECB数据字典-持续更新.xlsx` 的“数据字典” | 数据名称 → 新名称（符合建模标准）；中文释义 → 含义 | 原件按真实映射阻断；报告 3 个空源名称、2 个空目标名称、`FL_IBITIGVFinished` 重复及对应目标重复 |
| 同一数据字典的故障字典 Sheet | 故障代码 → 故障名称 | 成功导入 216 条 |

为证明不是修改原件后“制造通过”，测试从原始行生成临时清理副本：缩写保留 64 条，数据字典保留 1489 条；两者均成功导入。原始文件哈希前后完全一致。

`__row_number__` 现在只能写入 `source_row` 元数据，映射模板和适配器均拒绝把它作为业务列。

## 3. 整改内容

### 3.1 Excel 映射与模板

- 首次导入流程固定为：选择 Sheet → 从实际表头下拉选择字段 → 显示前三行样例 → 后台预览和完整校验 → 成功后保存模板与草稿。
- 校验失败不会留下新映射模板或草稿。
- Excel Sheet 持久化完整表头和结构签名；映射模板保存用途分类、表头、结构签名和版本。
- 同一用途、同一 Sheet、同一结构会建议历史模板并允许加载；新增、删除、重排任一表头变化都会停止复用，要求重新确认并形成新版本。
- 外部依赖按用途区分：`professional_abbreviation`、`word_replacement`、`subscript_variable`、`data_dictionary`、`fault_code`；不会把同一工作簿不同字典混进同一快照。
- 真实“表2-单词字典”按英文全称 → 英文简写、中文含义导入；真实“表3-下标类变量字典”按中文名称 → 下标变量导入 13 条；用途和依赖类型不匹配时阻断。
- 依赖类型、用途、Sheet、字段映射或来源版本变化都会清空旧预览并刷新模板建议，必须重新预览确认；列名新增、删除或重排不会静默沿用旧模板。

### 3.2 校验、草稿、差异和快照

- 缺失值、不可见字符、非法名称字符、源名称精确重复、大小写冲突、一对多、同名不同义和目标名称唯一性均可阻断；故障码按故障代码作为唯一业务键，允许故障名称自然重复。
- 草稿支持逐条编辑；每个字段变更写入操作者、UTC 时间、原值、新值和原因审计，不覆盖源 Excel。
- 用户同步流程自动读取同用途最新已发布快照作为基线，真实计算新增、修改、删除和冲突；冲突禁止生成/发布快照。
- 快照内容规范化后确定性哈希；系统 ID、创建时间、操作者与内容哈希分离；历史快照只插入不可原地修改。
- 提供 UI 快照 JSON 导入/导出和新的 Excel 副本导出；目标存在或等于源文件时阻断。
- 快照 JSON 导入按钮在无当前预览/快照时仍可用，导入后只加载为待确认对象，不自动写入发布表；内置模板名称在内置常量或数据库历史中均受保护，不能被同名自定义模板遮蔽。
- 建立统一当前工作上下文重置：类型、用途、Sheet、字段映射、模板名、来源版本变化，以及选择新 Excel 时，清除旧导入/草稿/快照/差异并禁用旧操作按钮；JSON 导入前也清除旧上下文，导入后仅启用针对新快照的发布与导出。

### 3.3 七状态和版本模板

- 产品流程调用 `refresh_status` 读取真实源文件存在性、当前 SHA-256、来源版本、最新快照和草稿/冲突状态，持久化并在依赖页面显示：已同步、有新版本、草稿未发布、外部修改、冲突、来源缺失、未知。
- 内置 `V{MAJOR}.{MINOR}`、`{DATE}-{SEQUENCE}` 保持受控字段校验；自定义模板支持配置、下一版建议和历史查看。
- 版本模板保存改为不可变历史版本；内置模板不能被普通保存覆盖。

## 4. 测试结果

```text
python -m compileall -q src tests                    PASS
python -m unittest discover -s tests -p 'test*.py'  37/37 PASS（包含 integration 子包）
python -m unittest discover -s tests/integration -p 'test*.py'  10/10 PASS
SCADE_TOOL_DATA_DIR=test_runs/phase2_final_smoke python run_dev.py --smoke-test  EXIT 0
```

根目录发现的 37 项自动化测试覆盖（其中显式 UI 子套件为 10 项；两条 discovery 命令存在 UI 子套件重复计数）：

- 两份旧 Excel 的真实语义映射、真实阻断原因、临时清理副本成功导入、故障码 216 条。
- 行号不可作为业务映射列；预览先于模板/草稿持久化。
- 同结构模板建议/加载；新增、删除、重排结构停止复用。
- 非法字符、同名不同义、大小写、重复名称、一对多和目标唯一性。
- 草稿逐条编辑审计、真实最新快照差异和冲突发布阻断。
- 七种状态由真实文件与 SQLite 状态驱动。
- 确定性快照、历史不可变、JSON 往返、源文件不覆盖和新的 Excel 副本。
- UI 样例预览、模板保存顺序、后台导入/差异、草稿/快照/发布入口和 UI 心跳响应。
- 版本模板建议、受控字段校验和不可变历史。
- 快照 JSON UI 入口可用且不自动发布；配置变化使旧预览失效；真实表2/表3用途联动。
- 自定义版本模板不得遮蔽内置模板；含既有版本模板和同步状态的真实 v3 数据库可迁移到 v4，重复迁移仍保持 v4。
- 跨操作上下文安全：来源版本/类型/用途/Sheet/映射/模板名变化禁用旧动作；新 Excel 隔离旧快照；旧草稿/冲突存在时导入 JSON 后只使用新快照进行发布和 Excel 导出。

## 5. 原始基准保护复核

复核值如下：

```text
DataFetchImport.exe                                      C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F
ECB_2026_Check_rules.htm                                 D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A
附件-ECB数据字典-持续更新.xlsx                             FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C
ECB项目英文单词简写表.xlsx                                 A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8
ConfirmedVersion/SMS_8.7_规则自动化说明.xlsx                BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532
ECB_2026_Check                                        1321 files / 44240589 bytes / 440 .xscade
```

## 6. 遗留项

1. 规则工程、规则审计、自包含构建和规则包发布属于阶段 3，未在本轮实现。
2. 旧 EXE 的逐页默认值、错误提示和黄金输出仍按阶段 0/1 结论留到阶段 6 前补证。
3. 最终产品打包与许可证清单仍属于后续交付阶段。

## 7. 阶段 3 入口判断

**暂不进入阶段 3，停止等待复审。**

本轮只提交阶段 2 整改代码、测试和本报告；不创建阶段 3 业务源码，不实现规则工程功能。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段3_规则工程_审计与自包含构建\README.md ==========
mtime=2026-08-25 01:00 size=1.1KB
# 阶段3：规则工程、审计与自包含构建

本阶段只在产品根目录唯一源码基线上增量实现规则包的静态导入、规则清单审计、受控编辑、外部修改检测和自包含构建。阶段目录不复制 `src/`、`tests/` 或启动入口，只保存本阶段报告和验收记录。

## 范围边界

- `ConfirmedVersion` 和规则资料只读导入；工作副本、临时目录和新输出目录与原件隔离。
- AST/compile 仅解析 Python 源码，绝不 `import`、`exec` 或模拟 SCADE 规则结果。
- 普通编辑只允许完整、唯一的受控标记区域；高级编辑必须先确认完整风险警告，并在保存前做语法检查和差异确认。
- 构建目录只包含独立 Python 脚本和发布元数据；最终脚本不读取 SQLite、Excel、JSON 或辅助软件模块。
- 不实现 `.etp`、`.xscade`、`.ann` 扫描，不进入阶段4的对象/引用索引和功能验证。

## 交付物

- [阶段3完成说明](阶段3完成说明.md)
- [阶段3测试报告](阶段3测试报告.md)
- [阶段3验收记录](阶段3验收记录.md)



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段3_规则工程_审计与自包含构建\阶段3完成说明.md ==========
mtime=2026-08-25 22:51 size=5.2KB
# 阶段3完成说明

## 结论

阶段3第四轮整改实现已完成，当前停在阶段4入口等待复审。本阶段没有扫描 `.etp`、`.xscade`、`.ann`，没有执行规则脚本，也没有修改原始规则资料。

基线：阶段2正式通过提交 `306d68428b0d50fc1075d91d8e1e7c046fa7af3a`。

## 实现内容

1. 唯一根源码新增 `domain/rules.py`、`adapters/rule_scripts/` 和 `services/rule_engine_service.py`。
2. AST 提取器静态提取规则 ID、类名、标题、分类、必要性、构造参数/字面量参数、导入依赖和脚本版本；解析/编码/换行问题形成显式问题，未执行源码。
3. 规则主清单只读导入，支持文件视图、分类视图、类名/ID/脚本一致性审计；标准 Word 只记录版本、路径、SHA-256 和由主清单提供的章节关联，不解析自然语言。
4. 工作副本、受控基线、外部 SHA-256 检测、接受为新草稿、恢复受控版本，以及普通受控区编辑全部隔离于原件。
5. 高级编辑提供只读/编辑切换、行号、Python 语法高亮、搜索替换、差异预览、完整风险警告和受控区二次确认。
6. 静态门禁覆盖 AST/compile、编码/换行、受控标记、规则元数据重复/缺失、主清单同步、禁止运行时数据依赖、生成 Python 常量、版本/manifest/hash 一致性。
7. 构建流程执行构建前检查、生成新的自包含脚本目录、构建后再次检查；发布还需要显式确认，并生成版本、唯一发布 ID、时间、操作者、每文件哈希和 manifest hash。
8. 审计报告服务支持 Markdown、JSON、XLSX 三种输出；UI 通过现有后台任务框架执行 AST 导入、审计、静态检查和构建。
9. 收尾修正了受控区域同位置内容变更的二次确认、发布清单逐项哈希与 manifest hash 校验、外部修改自动复检和规则工程双视图详情/源码联动。
10. 规则主清单补充标准版本、脚本版本、依赖类型/受控区/快照版本字段；构建按受控区 key 精确内嵌不可变依赖快照，缺失、过期或冲突时阻断。
11. 审计序列化适配真实 `DependencySnapshot`；绑定进一步保存用途、版本、快照ID、内容哈希和受控区目标常量，避免同类型同版本快照误选。
12. 规则包版本不再强制等于每个脚本版本；发布清单逐脚本记录路径、独立脚本版本和 SHA-256，审计返回已验证的发布 manifest hash。
13. 版本门禁区分“普通静态查看”和“构建/发布上下文”：后者强制非空规则包版本；阶段1版本方案服务统一校验主次版本、日期/日期序列和受控自定义模板，发布清单记录所选模板。
14. 脚本内容变更时按独立脚本版本方案严格递增；V5→V3、V1.2→V1.1 和跨方案不可比较均阻断，未变更内容修改脚本版本也阻断。规则工程页面提供版本模板选择、下一版建议、校验和刷新入口。
15. 新增规则包正式生命周期：SQLite 第5版持久化 `release_id`、规则包版本/模板、manifest hash、逐脚本版本与哈希、输出路径、状态、操作者、发布时间，并用不可变历史和每个规则源上下文的当前指针登记正式包。
16. 规则工程页面显示并刷新“上一正式规则包”，构建实际传入已核验的上一版本与脚本清单；无历史明确显示“首次发布”，下一版建议基于正式基线。发布前重新读取并校验最新基线，登记时再做原子比较，基线变化会阻断旧 artifact 发布。
17. 既有发布目录中的 `release_manifest.json` 只作为该目录上下文的上一正式基线进行校验，不作为当前草稿清单参与构建；规则包版本模板与项目模板分离，页面只显示 `rule_package` 类型模板。

## 真实规则包证据

以只读方式导入 `SCADE检查软件\ConfirmedVersion`：10 个 Python 脚本、77 个 `SMS_*` 规则类、AST/compile 解析错误 0 个。关联 `SMS_8.7_规则自动化说明.xlsx` 读取 107 条主清单行；关联 `SCADE Rule检查说明.docx` 只保存版本、路径、哈希和章节关联。全量 60/60、集成/UI 15/15、Smoke 退出码 0；未宣称 SCADE 功能验证通过。

真实包静态检查结果为“静态检查失败”，这是安全门禁的预期结果，不是功能验证结论。问题为：10 个脚本缺少阶段3受控标记、28 个主清单类名错位、2 个主清单脚本/规则类不一致、2 个主清单规则未实现、2 个脚本文本包含 `.xlsx` 资料引用。原始包没有被自动加标记或自动改写；后续若要把真实包纳入发布，必须由规则开发人员在工作副本中逐项确认并重新静态检查。

## 原件保护

验证使用临时副本和新输出目录。原始 `ConfirmedVersion`、规则清单、标准 Word、关键 EXE、ECB 基准均未写入；详见测试报告和验收记录。

## 阶段4入口判断

阶段4实现代码尚未开始，入口状态为“等待复审”。即使本阶段代码测试通过，也不把真实规则包的静态失败误判为可发布；真实包仍有 44 个静态阻断问题。应由复审者确认受控标记迁移策略、真实规则主清单错位处理和规则包正式生命周期证据后，再决定是否放行阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段3_规则工程_审计与自包含构建\阶段3测试报告.md ==========
mtime=2026-08-25 22:52 size=6KB
# 阶段3测试报告

## 自动化结果

- 阶段3规则工程回归：16/16 通过；版本方案回归 7/7 通过；阶段3 UI 回归 5/5 通过；UI Shell 2/2、任务调度 3/3 通过。
- 全量测试：60/60 通过（设置 `PYTHONPATH=runtime/site-packages;src`、`QT_QPA_PLATFORM=offscreen` 后，以本机捆绑解释器 `C:\Users\teni8\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m unittest discover -s tests -p 'test*.py' -q` 执行，2026-08-25 22:47:32～22:47:53 +08:00，退出码 0）。
- UI 测试：15/15 通过（同一运行时执行 `-m unittest discover -s tests\integration -p 'test*.py' -q`，2026-08-25 22:48:02～22:48:26 +08:00，退出码 0）。
- Smoke：设置 `PYTHONPATH=runtime/site-packages;src`、`QT_QPA_PLATFORM=offscreen`、`SCADE_TOOL_DATA_DIR=test_runs/phase3_rework4_smoke` 后，以同一捆绑解释器执行 `run_dev.py --smoke-test`，2026-08-25 22:48:34～22:48:35 +08:00，退出码 0。
- Git：本报告随阶段3整改提交更新；交付时以 `git rev-parse HEAD` 输出作为完整提交哈希。

专项覆盖包括：

- 真实 `ConfirmedVersion` 只读 AST 导入、10 脚本/77 规则类、源文件哈希不变；
- 多种脚本结构、语法错误显式报告，证明未通过 `import`/`exec` 执行规则源码；
- 分类视图/文件视图、主清单读取和内存内编辑，原始 Excel 哈希不变；
- 受控区域单点修改、区域外字节保持一致、重复/交叉/未闭合标记阻断；
- 高级编辑完整警告、只读/编辑切换、语法检查和差异生成；
- 外部修改检测、接受为新草稿、恢复当前受控版本；
- 禁止 JSON/SQLite/Excel/辅助模块运行时依赖；
- 静态失败阻断构建，构建前/后两次静态检查，发布确认门禁；
- 真实已发布 `DependencySnapshot` 领域对象可稳定导出审计 JSON、Markdown、XLSX；
- 规则包版本与脚本版本分离，混合 V3/V4/V5 脚本保留独立版本并写入逐脚本发布清单；包版本按受控格式校验并支持相对上一正式版本升级检查；
- 空规则包版本在普通静态查看中可省略，但构建/发布上下文必然阻断；V5→V3、V1.2→V1.1 降级和跨方案比较均阻断，V1.0/V1.1、2026.08.25、2026.08.25-01 及阶段1内置/自定义方案校验通过；UI 实际选择模板、建议下一版并将模板写入发布清单；
- 依赖内嵌保留源码受控区唯一赋值目标，两个同类型同版本但不同用途/ID/哈希的快照按完整身份精确选择；
- 发布目录静态检查返回已验证的 release manifest hash；
- 同位置/同行内容变化触发受控区二次确认，并明确下一次构建可能覆盖；
- 脚本版本、逐规则主清单版本绑定、发布清单文件集合/逐文件哈希/manifest hash 一致性门禁；
- 外部修改接受/恢复统一失效旧检查和 artifact，并自动重新执行完整静态检查；
- 规则详情与源码只读浏览、规则类行号定位、主清单版本字段编辑和两个依赖受控区按不同快照精确内嵌；
- 同一源码、同一版本、同一依赖输入的 manifest hash 和每文件 hash 确定性；
- 新构建/新发布目录输出，取消或失败不污染原始规则目录；输出不依赖 Excel/JSON/SQLite 或辅助模块运行时文件。
- 外部修改复检使用页面完成信号和事件循环等待，并连续重复验证5次。
- 正式规则包生命周期：服务/UI实际发布 V2.0 后重启读取当前基线，V1.0/V2.0 阻断、V2.1允许；V5→V3、V1.2→V1.1 通过实际页面构建入口阻断；从已发布 V2.0目录构建 V2.1不受旧清单误阻断；同一正式基线的两个 artifact 仅一个可登记，基线变化阻断另一个发布。
- 正式规则包历史使用真实 SQLite 第5版迁移；`rule_package` 自定义模板可在规则工程页面使用，`project` 专用模板不串入；历史发布记录不可原地覆盖，当前指针与历史记录分离保存。

## 真实输入静态审计

真实包 AST 导入无解析错误，但静态门禁保留真实问题，不作猜测性修复：

| 问题代码 | 数量 | 含义 |
|---|---:|---|
| `MANAGED_MARKER_MISSING` | 10 | 每个原始规则脚本都缺少阶段3受控区域 |
| `MASTER_CLASS_MISMATCH` | 28 | 当前规则清单类名与 V 版本脚本中的类名存在错位 |
| `MASTER_SCRIPT_MISMATCH` | 2 | 主清单脚本引用下未找到对应规则类 |
| `MASTER_RULE_NOT_IMPLEMENTED` | 2 | 主清单规则未被当前脚本实现 |
| `FORBIDDEN_RUNTIME_FILE_REFERENCE` | 2 | 源码文本包含 `.xlsx` 资料引用，需人工确认是否运行时依赖 |

真实静态结果：44 个问题，静态检查失败；这是“阻断发布、保留问题”的验收证据。

## 遗留问题

1. 原始规则包尚未经过受控标记迁移和类名错位人工确认，因此不能直接构建/发布；这不允许通过自动脚本猜测修复。
2. 阶段3只读取阶段2已发布的不可变依赖快照并将已确认数据内嵌到新构建；不会生成或修改阶段2快照。
3. 真实规则的功能行为、漏检/误报和 SCADE 运行结果没有在本阶段验证，属于明确禁止范围。

## 缓存说明

- `src/` 和 `tests/` 本次验证结束时没有新增 `__pycache__`；
- `runtime/site-packages` 中存在8个既有 `__pycache__` 目录，属于本机运行时，不属于源码基线，未纳入本次提交。

## 本轮原件与基准复核

- 五个关键原件 SHA-256 与阶段0冻结值一致：`DataFetchImport.exe`、`ECB_2026_Check_rules.htm`、数据字典源 Excel、缩写源 Excel、ConfirmedVersion 规则清单 Excel。
- `ECB_2026_Check` 仍为 1321 个文件、44,240,589 字节、440 个 `.xscade` 文件。
- 真实 `ConfirmedVersion` 仍为 10 个脚本/77 个规则类/44 个静态阻断问题；本阶段不宣称功能验证通过。
- 本轮执行命令使用产品根目录 `runtime/site-packages` 与捆绑解释器；`src/`、`tests/` 源码缓存清理后不纳入提交。阶段3本轮安全副本位于 `_source_backups/phase3_rework4_pre_20260825`。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段3_规则工程_审计与自包含构建\阶段3验收记录.md ==========
mtime=2026-08-25 22:52 size=1.6KB
# 阶段3验收记录

## 验收边界

- 允许：只读规则包导入、AST 提取、规则主清单/标准元数据/依赖快照审计、工作副本编辑、静态检查、自包含构建、新目录发布。
- 禁止：修改原始 `ConfirmedVersion`，执行规则脚本，模拟 SCADE 检查结果，读取 `.etp`/`.xscade`/`.ann`，进入阶段4。

## 关键路径

```text
原始规则包（只读）
        ↓ AST 导入/双视图/审计
工作副本 + 受控基线
        ↓ 普通受控编辑或高级编辑确认
差异预览 → 静态检查 → 新的自包含脚本目录
        ↓ 再次静态检查 → 用户确认
新的规则发布目录
```

## 原件核验基线

| 原件 | SHA-256 / 基准 |
|---|---|
| `DataFetchImport.exe` | `C446BA1DE3CDF2B44112DC20932E26AC70D0FD6A7E565EEDC3567C47545E0E2F` |
| `ECB_2026_Check_rules.htm` | `D8527DBE37B49B0E43AB463242848FFF65692C33B7BC886F4E5BF9A9DAB91B3A` |
| 数据字典源 Excel | `FB451BE6E625927C7249C3F915C6C1E74A163A64D95B72E21D51A6904D28DE4C` |
| 缩写源 Excel | `A17D38B575BAC0983C42EA67B0F58659DB3D0E200534CB60A5E8AA593C20ACB8` |
| `ConfirmedVersion` 规则清单 Excel | `BF4ECB1EE004BA7AA610D969D27850A50F9C82E6C28AAA8A2E34A710B438E532` |
| `ECB_2026_Check` | 1321 文件 / 44,240,589 字节 / 440 个 `.xscade` |

## 复审结论栏

- 阶段3第四轮整改实现：已完成，已执行全量 60/60、集成/UI 15/15 和 Smoke=0；真实规则包版本生命周期、正式历史/当前指针、发布竞态和 `rule_package` 模板隔离已接入；待复审。
- 阶段4入口：冻结，等待复审者确认。
- 当前提交不得自行开始阶段4。


========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段4_SCADE只读扫描_对象与引用索引\README.md ==========
mtime=2026-08-21 04:15 size=0.5KB
# 阶段 4：SCADE 只读扫描、对象和引用索引

## 目标

完成 `.etp`、`.xscade`、`.ann` 的只读适配器、对象索引、引用图和用户可见浏览器。

## 计划产物

- 生成物排除规则
- 文件编码、换行和 SHA-256 记录
- Variable、Sensor、Constant、Type、Field、Operator 等对象索引
- 定义、引用和影响范围查看
- 索引缓存与失效机制
- 基准工程只读扫描报告

## 禁止

不写模型，不修改算法，不提供控制逻辑编辑。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段5_ChangeSet_安全写入与文本修改\README.md ==========
mtime=2026-08-21 04:15 size=0.6KB
# 阶段 5：ChangeSet、安全写入和文本修改

## 目标

建立统一的预览、备份、暂存、校验、提交、事务日志和整批回滚流程，先支持名称、注释、文件名和引用同步。

## 计划产物

- FixProposal 和 ChangeSet
- 界面录入与 Excel 重命名导入
- 差异预览
- 备份目录和清理提示
- 暂存、验证、提交日志和补偿回滚
- 写入前并发哈希复核
- 整批回滚和操作报告

## 禁止

不移动文件或目录，不自动生成新名称，不修改控制逻辑/算法，不承诺多文件绝对原子提交。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段6_旧EXE全部功能迁移\README.md ==========
mtime=2026-08-21 04:15 size=0.5KB
# 阶段 6：旧 EXE 全部功能迁移

## 目标

按阶段 0 确认的旧功能清单和黄金样例，逐项迁移并验证旧 EXE 的有效行为和格式兼容性。

## 计划产物

- Variable、Sensor、Constant、Type、Field 导入导出
- Operator/ETP 相关功能
- 模板生成
- Assignment.c 生成
- 批注 JPG/TXT 生成
- 其他已确认旧功能
- 新旧软件黄金样例比较报告

所有模型写入必须复用阶段 5 的 ChangeSet 流程。



========== FILE: E:\02_ECB\05_SCADE辅助软件\03_开发仓库\SCADE检查软件1.0\阶段7_UI完善_回归_打包与交付\README.md ==========
mtime=2026-08-21 04:15 size=0.5KB
# 阶段 7：UI 完善、回归、打包和交付

## 目标

完成正式视觉、高 DPI 适配、全阶段回归、许可证清单、Windows 安装包/单目录交付和用户说明。

## 计划产物

- 正式 Windows 应用
- 安装包或单目录交付包
- 第三方许可证清单
- 用户操作说明
- 版本说明、已知限制和备份恢复说明
- 全阶段回归结果

## 禁止

不增加未经确认的新模块，不以视觉完成替代功能验收。



========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\API_CONTRACT.md ==========
mtime=2026-10-22 15:07 size=8.9KB
# NormCheck 1.2 接口约定

适用源码：`04_源码/NormCheck_V1.2.0_20261022`。V1.0、V0.5 和原工程保持不变。修改已有文件前，先在 `05_测试/V1.2.0_20261022/backups/<owner>/<timestamp>` 保存副本。

## 桌面与数据

默认启动拥有自己窗口的 Windows WebView2 桌面程序。HTTP 服务只监听 127.0.0.1，归窗口生命周期管理；关闭窗口先保存并中止活动任务，再关闭服务。重复启动同一数据目录会唤回已有窗口。无外部浏览器回退。

默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.2`，也可用启动参数指定。软件目录和原工程不存放运行数据。运行库部署见 [packaging.md](packaging.md)。

## 配置解析与执行

`resolve(snapshot, overrides, work_root, run_preprocessor=False)` 返回 JSON 对象：
`{configuration, options, options_hash, fields, warnings, errors, suggestions}`。

- configuration 保留构建声明、文件参与关系、目标探针和 CCS 继承默认选项。
- fields 逐项给出 name、value、source、state 和 details；details 可包含原声明、目录存在状态、实际编译器版本和文件指纹。
- options 是服务端有效值；options_hash 不包含外部人工证据正文。
- suggestions 是尚未采用的路径迁移建议；没有用户采用就不写入有效包含路径。
- 错误阻止配置确认；条件不足保留警告与受阻边界。工程没有配置时可执行原文检查。
- 工具链当前适配 TI C2000 cl2000.exe 的 C89/C99 模式。使用实际程序读取版本，核验工程声明，读取对应 CCS 工具默认值，执行目标整数模型探针。
- 不执行工程里的任意命令、响应文件、链接、下载或固件；受控预处理只作用于冻结副本。
- target_profile、preprocessed_units 与 _validated_configuration 由后端建立，不允许 JSON 请求声明已验证。
- 固定标准阈值不可由通用 thresholds 参数覆盖；人工证据通过规则表单单独提交。

`prepare_analysis(snapshot, options, work_root, cancel=None, progress=None, selected_ids=None, cache_dir=None)` 返回 `(runtime_options, analysis_record)`。分析副本、目标探针、依赖清单和逐单元命令结果保存在每次 attempt 独立目录。实际包含路径、宏、语言模式和编译器参数参与预处理。运行时验证对象绑定 source_hash/config_hash；外部依赖或目标模型变化时禁止混合续跑。

## 引擎

`analyze(snapshot, selected_ids, options=None, progress=None, cancel=None, stage_progress=None) -> list[rule_result]`。

snapshot 包含 id、root、source_hash、config_hash、files、vcs、created_at。files 保存相对路径、原路径、SHA-256、编码、显示文本、原字节、checked/context 角色和语言；KCG 等生成目录作为上下文。

每条结果包括 rule_id、status、execution、reason、coverage_scope、missing_prerequisites、subchecks 和 findings。status 为 VIOLATION/PASS_IN_SCOPE/NEEDS_REVIEW/BLOCKED/NOT_APPLICABLE；execution 区分 completed/partial/blocked。问题位置必须关联当次被检查文件和原始行号。没有诊断不直接等于通过。388 条登记及路由不等于 388 条均能完全自动证明。

progress 在每条规则完成后持久化；cancel 支持取消，暂停由服务的取消回调协调。软件不改写源快照。实际引擎版本为 1.2.0；规则能力和历史合同来源仍须各自保留。

## HTTP

同源本机访问；页面注入会话令牌，API 请求用 X-ECB-Token。下载链接可用 token 查询参数。禁止跨站访问和 CORS。

| 接口 | 请求与返回 |
| --- | --- |
| GET /api/state | 当前版本、目录、能力、工程、方案、任务、设置 |
| GET /api/catalog | 当前条文、来源、执行能力与目录指纹 |
| POST /api/browse | kind 为 folder/files/standards；返回 paths 与 selected/cancelled，系统错误不当作取消 |
| POST /api/projects/import | path 或 paths，name/version/options 可选；返回 project、snapshot、configuration |
| GET /api/projects/:id | 返回工程、快照摘要、配置 |
| POST /api/projects/configuration | project_id，configuration 可选，overrides 可选；解析保存有效值，指纹变化撤销确认 |
| POST /api/projects/confirm | project_id、code、standard、configuration、configuration_hash；version 仅在人工编辑时提交 |
| POST /api/projects/evidence | project_id、configuration_hash、rule_id、reviewer、reason、conclusion、documents、checks；返回证据核验结果 |
| POST /api/plans | 保存名称、规则范围、配置及工程信息；旧版方案历史保留 |
| POST /api/preflight | project_id、selected_ids、configuration_hash；返回 ready/errors/warnings/summary |
| POST /api/runs | project_id、selected_ids、configuration_hash、plan_id 可选；复核源码及配置变化后建立任务 |
| GET /api/runs 或 /api/runs/:id | 任务摘要列表或当次完整记录 |
| POST /api/runs/:id/control | action 为 pause/resume/cancel |
| GET /api/runs/:id/file?path=... | 冻结文本与指纹，以及原文件是否变化 |
| POST /api/reviews 或 /api/reviews/batch | 单项或批量复核；审核人、理由必填，偏离附外部批准证据 |
| POST /api/open-code 或 /api/open-folder | 仅打开当次快照允许的原文件或所在目录 |
| POST /api/fixes/preview | 返回固定修改预览或明确不支持原因 |
| POST /api/fixes/apply 或 /api/fixes/revert | 建立新副本，不覆盖原工程；保留修改与撤销追溯 |
| POST /api/compare | run_ids；仅同一有效配置、规则与引擎依据支持可比结论；未执行不当作已消失 |
| POST /api/export | run_id、format(html/pdf/xlsx)、output_dir 可选；返回已保存报告路径与下载入口 |
| POST /api/open-report | download_path；只允许已登记且位于本机导出目录的报告 |
| POST /api/settings | 主题和编辑器设置 |
| POST /api/activate | 唤回此桌面窗口 |
| POST /api/shutdown | 保存任务并退出 |
| GET /api/health | 只返回健康状态、版本、PID 和桌面/无窗口模式，不返回工程数据 |

运行请求不接收未确认的前端临时配置。保留 options 的兼容检查，但其内容必须和已保存配置及证据完全一致。

证据按源、配置、规则内容指纹绑定，保存证据不会改写历史任务。记录不完整、过期或未决时不得升级为通过。

## 任务与报告

任务保留配置识别结果、人工确认时间、源码/规则/引擎/证据指纹、analysis_configuration、analysis_environment_hash、规则结果和复核事件。中断任务使用冻结源码继续，实际依赖发生变化须新建任务。

HTML/PDF 使用同一个黑白报告模型；报告显示当次引擎版本、配置及来源、目标探针、预处理统计和分析限制。报告是固定记录，不随原工程之后修改而改变。原始来源、历史判断、失败探针和验证日志保留。

## 界面

默认顺序：导入工程 → 核对自动配置及识别依据 → 显式确认工程/标准/配置 → 选规则 → 开始检查。编辑后立即撤销对应有效状态；规则证据按条填写。保留七个导航页、主题、来源追踪、复核、比较、副本修复和报告流程。VS Code 位于代码工具栏首位，按钮尺寸统一。

## V1.2 任务与进度增量接口

- POST /api/runs 可传 request_id（8–100位字母、数字、下划线或连字符）。同标识同请求返回原任务，即使原任务已经结束；同标识不同请求拒绝。新标识但相同输入路径、源版本、规则、配置和证据的活动任务复用，不建立重复并发检查。返回 reused 布尔值。
- GET /api/runs/:id/progress 返回 {run: 摘要}。摘要不含 rules、results、issues、snapshot、options、provenance 或完整预处理证据。完成或打开复核时通过原完整接口取记录。
- GET /api/runs 和 state.runs 使用同一轻量摘要。包含 name/project_name/scope_label/object_label/selection_scope/configuration_name/input_paths/tags 及原状态、时间、指纹、progress、summary。
- stage_progress 使用 stage/label/done/total/current/updated_at/stage_started_at/elapsed_seconds。未知总数使用 null，不虚构综合百分比。原 progress 仍表示已完成规则数。
- 阶段事件以小记录持久化，可在中断后恢复；大诊断不随每次阶段更新复制或传输。
- 名称来源于任务创建时冻结的规则范围与输入对象；旧任务只用自己的规则和快照派生摘要，不用当前标准重新解释历史。
- 新用户数据目录与 V1.1 隔离。state.legacy_data 提示旧目录仍保留，不自动迁移或改写旧版记录，不把旧任务混入本版续跑。
- 预处理缓存为可重建性能缓存；实际采用的证据仍保存到任务目录。缓存必须重新核对源码、配置、工具链和外部依赖，不能凭缓存命中宣称目标代码通过。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\packaging.md ==========
mtime=2026-11-20 11:56 size=5.9KB
# NormCheck V1.7.0 独立桌面版启动说明

## 🚀 启动

解压并保留完整发布目录，双击 `NormCheck.exe`。打包版已完成依赖自检（`--self-test-json`）、WebView2/.NET 运行库探测（`--desktop-probe-json`）、无界面全链路冒烟（`smoke_check.py`）与 `ECB_MIRROR` 端到端冒烟及三格式导出验证；详见《交付说明_V1.7.0.md》。最终生产使用与目标工程验收仍由用户在本机完成。

标准工作流程为五步：**① 选择工程 → ② 确认配置 → ③ 选择代码 → ④ 选择规则 → ⑤ 检查与复核**，顶部五步流程条在各工作区页面常驻可点跳转，完成后在“结果总览”导出报告。

本程序为独立桌面应用（基于 WebView2），不依赖 Python 或 Node.js，也不会自动改用外部浏览器运行主界面。若命令行参数有误，窗口模式下同样会弹出错误提示并写入日志。

## 📂 数据目录与旧版隔离

新版默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.7`，用于存放工程记录、代码快照、检查任务、正式复核意见、本地草稿、导出报告、日志及窗口缓存。

- **旧版只读保护**：V1.6 及更早版本（`NormCheck/v1.2`、`v1.3`、`v1.4`、`v1.5`、`v1.6` 及 `ECBChecker`）的数据目录均受只读保护。不会自动迁移或改写旧版数据；用 `--data-dir` 指向旧版目录会被直接拒绝。
- **跨版本只读对比**：如需将 V1.7 任务与旧版历史任务对比，可在“检查任务”页点击“加载外部历史任务文件（只读）”选择旧版 `run_*.json`，程序仅在内存只读比对，不会把旧文件写入 `v1.7/runs/`。
- **路径长度建议**：用 `--data-dir` 指定自定义目录时，建议路径长度控制在 **125 个字符以内**（超过 125 字符时启动日志会给出中文告警），以免在未开启 Windows 长路径策略的电脑上触发 `MAX_PATH` 限制。使用默认位置 `%LOCALAPPDATA%/NormCheck/v1.7` 无需担心此问题。

## 🚪 退出、草稿与整改边界

- 在已有源工程上绝不直接修改源码；修复预览与撤销均生成独立副本，复查可使用“一键复查”进行差异核验，配置/规则/孤立头变化时仍按红线交由人工核对。
- **简洁退出流程**：无未提交编辑且无运行中任务时，点击“退出程序”或窗口 `×` 直接干净退出；有未提交编辑时弹出简洁双按钮对话（“不保存并退出”或“保存草稿并退出”）；有运行中任务时单独提示选择“继续运行”或“停止任务并退出”。若前端未响应或异常，桌面宿主会在短超时后安全兜底退出，避免窗口卡死。
- **本地草稿入口**：草稿与正式意见分开，只有正式提交的意见才进入报告与证据包；可通过左侧“软件概览”页的“查看本地草稿”查看或恢复未提交草稿。
- **单键快捷与右侧内联复核**：复核工作台支持单行顶栏记住默认复核人、右侧内联处置（不遮挡源码区）、键盘快捷键（`J/K/C/F/U/D/V`）、`Shift+Click` 区间批选及关联宏/头文件根因聚合。

## 📄 报告与证据包

- 支持导出 **HTML、PDF、Excel（XLSX）** 三种格式，并同步生成配套证据包 `NormCheck_Evidence_<export_id>.zip`。
- V1.6 起不再在导出目录额外落盘冗余的 `report-data.json`；同一份完整冻结任务记录保存在同目录证据包 ZIP 内的 `records/run.json`。
- 第八节“逐项建议与当前正式意见”（及 Excel `当前意见` 页签）仅渲染已提交的正式复核意见；未复核发现保留在第五节明细台账与证据包中。
- 导出历史记录意见版本；后续复核不改写已导出的旧报告。

## 🖥️ 运行条件

面向 Windows 10/11 x64，使用独立 WebView2 窗口。运行电脑不需要 Python、Node.js 或开发环境，仅需：
- **Microsoft Edge WebView2 Runtime x64**
- **Microsoft .NET Framework 4.6.2 或更高版本**

发布目录 `prerequisites/` 提供经 SHA-256 与 Microsoft Authenticode 签名核对的官方离线安装包及 `运行库安装说明.md`。本机已有运行库时无需重复安装；本程序不会静默安装组件。

本机服务仅监听 `127.0.0.1`，所有检查、复核与报告均在本地完成。PDF 输出使用目标电脑已安装的 Windows 中文字体；首次启动会解压内嵌文件到临时目录，耗时略长。本发布包未作代码签名（`code_signed: false`）。

## 📦 发布目录文件

- `NormCheck.exe`：NormCheck V1.7.0 独立桌面版主程序。
- `启动说明.md`：本说明（来源于源码 `docs/packaging.md`）。
- `使用说明_V1.7.0.md`：完整操作说明、交互减负引导、产品定位与已知限制。
- `交付说明_V1.7.0.md`：V1.7.0 变更汇总、实测减负数据、冻结基线说明、已知限制与回退方案。
- `用户验收清单_V1.7.0.md`：人工操作验收核对表。
- `接口与数据变更_V1.7.0.md`：API、数据结构与存储契约变更追溯。
- `BUILD_INFO.json`、`build_manifest.json`、`SHA256SUMS.txt`：构建元信息、引擎指纹与全文件 SHA-256 校验清单。
- `licenses/`、`THIRD_PARTY_NOTICES.txt`：完整第三方许可证文本（含 `JetBrainsMono-OFL.txt`、`Inter-LICENSE.txt`、`SourceHanSans-LICENSE.txt` 等）与依赖清单 `DEPENDENCIES.json`。
- `prerequisites/`：WebView2 与 .NET 4.8 官方离线安装包、签名核验记录及 `运行库安装说明.md`。

构建工具与离线运行库从已校验的 `06_构建/V1.6.0_20261118` 只读复制到独立的 `06_构建/V1.7.0_20261120` 并逐文件校验，全程无网络下载与全局安装。

## ↩️ 回退方案

如验收不通过，请保留新版日志、任务与草稿，关闭 V1.7.0，直接使用保留的 V1.6.0 发布包（`07_发布/V1.6.0_20261118/NormCheck.exe`）。V1.6.0 数据目录（`%LOCALAPPDATA%/NormCheck/v1.6`）未被 V1.7.0 触碰，可直接继续使用；切勿将 V1.7.0 数据复制到旧版目录。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\requirements_traceability.md ==========
mtime=2026-10-21 14:13 size=62.9KB
# ECB 编码标准检查器 V1.0.0 需求与验收追踪

文档版本：V1.0.0-r6 / 2026-10-21（最终源码、工程、服务、界面及报告证据汇总）  
本次范围：逐条对应 SRS 的 **62 项 FR、11 项 NFR，共 73 项需求，以及 26 项 AT 验收场景**。本表是实施现状与证据索引，不替代原 SRS，也不表示软件已经通过全部验收。

**当前交付结论：最终源码、真实工程、服务规模、界面和报告均已有对应验证证据；最终便携 EXE 结果见E18。** 最终引擎指纹为 `607f8b3092625b7f8ced2603a8356fdb3a661173e4ad8630850ec2eec4e357d3`，141项整体回归全部通过。真实工程388条规则全部返回记录，仍含受阻和人工待核实项；完整Excel因超长证据单元格明确拒绝。**本表不宣称全部73项需求通过，也不宣称388条规则全部自动完成或目标软件整体合规。**

## 1. 基线、状态口径与证据边界

- 原需求文件保持不变：`03_编码标准检查器/02_需求/ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md`，文档编号 ECB-CHK-SRS，版本 V1.0，日期 2026-09-22。
- 当前新增源码副本：`03_编码标准检查器/04_源码/ECB_Checker_V1.0.0_20261021/`。本文中的 `app/`、`tests/`、`docs/` 路径均相对此目录。V0.5 原演示保留，未用新实现覆盖。
- 当前内置标准为 388 条编号细则：C 313 条、汇编 75 条。总体要求另作为前提，不加入编号细则分母。原设计分类为 A 181、B 158、M 49；当前实现登记为 native 118、partial 221、evidence 49。这是能力登记，不能解释为 388 条全部自动判定。
- 引擎专项回归为81个方法（原71项加CRLF/性能10项），整体回归为141个方法（含引擎、服务与版本管理），0失败、0错误、0跳过。方法数不等于独立规则数，受控样例通过不推及全部工程输入。旧51/55/126/140方法及失败记录保留，按各自时间和指纹引用。
- 真实工程与万条服务基准直接运行于 `b916791e42e9acec52732e7b5a137104c1f58e9aeaec297dad689b690171a44d`；后续报告修改的等价范围见E19。采集、分析、持久化等指纹输入的保全支持限定范围的对照，**历史运行仍保留b916，不改写成后续指纹的直接实跑**。更早598c/c123记录仅作历史，不再充当最终性能。
- 已补齐二进制库快照、构建声明读取、三栏/父节点半选、来源检索、能力筛选、结果筛选排序、冻结小标题累计、报告目录及独立统计。E15真实工程142.433秒，E16万条任务运行与落盘11.4135秒，E17为最终界面记录；纯引擎、服务、浏览器、导出与EXE启动分别记录，不能混成一个计时口径。
- 后续候选引擎指纹为 `016eb5d7bb35cfe4e4028d83da1757bfa94730b88d21fab440116f3302d8a3e6`，已有整体 126 方法回归及 EXE 基础流程证据，但 CRLF 真实结构/类型验收失败。此候选不继承 598c 版本的全量工程验收结论。
- 纯引擎万条基准E13前后指纹为 `2ffb974b6b38abda5f30c590e9d23362fc8f02e0787fdea166597390f0e269c9`，耗时1.8916秒，是特定样本的引擎层证据。E16在后续b916版本重验完整服务及落盘；两种耗时不可直接与旧UI全流程计算加速比。

| 状态 | 本表含义 |
| --- | --- |
| 已实现并有证据 | 已找到对应实现和已完成的针对性证据；仅在该行写明的范围内成立，不代表目标软件合规。 |
| 条件受限 | 已有实现或部分证据，但需求还有未覆盖行为、前提、接口或实际环境限制；保留具体缺口。 |
| 待最终验收 | 当前主要缺少最终产物或端到端验收记录，不能据实现存在判为验收通过。 |

### 1.1 证据索引

下列相对 `03_编码标准检查器/` 的路径保留为可追溯位置；源码内路径按上文约定。

| 代号 | 证据 | 已核实范围 |
| --- | --- | --- |
| E01 | `02_需求/ECB编码标准检查器_软件需求规格说明书_V1.0_20260922.md` | 73 项需求及 AT-01～AT-26 的原始定义；属于验收要求，不是已通过的证明。 |
| E02 | `app/data/rules.json`、`excel-baseline.json`、`provenance.json`、`execution_contracts.json` | 388 条目录、Excel 内容快照、来源关系、逐规则执行契约。目录旧元数据含历史演示字段；运行时由 `Service.get_catalog()` 返回当前标准及引擎状态，不以旧演示字段断定当前能力。 |
| E03 | `06_构建/V1.0.0_20261021/engine-validation.json`；`tests/test_engine*.py`、`tests/run_engine_validation.py` | 2026-10-21 13:37:48 更新，`successful=true`；81 方法、0 failure、0 error；388 条执行路由；118 个 native 规则无缺失的正反样例登记；49 条人工证据路线；207 条 B/M 规则逐项缺资料门禁。新增 CRLF 原字节采集、LF 对照、位置和宏保护、单次扫描测试。报告 SHA-256：`069cff2e870b104cedb981b7e33e8514f319aa603c22e9b2e45ae64d437bb104`；原 71 方法报告已先保存副本。 |
| E04 | `05_测试/V1.0.0_20261021/service-release-validation.json`；`tests/test_service.py`、`tests/test_versions.py` | 2026-10-21 12:07:05 记录：55 方法通过，44.668 秒；在原功能上新增二进制库原字节冻结、构建元数据 CONTEXT 分类、CCS 配置声明与排除项、编译数据库只按数据读取。报告 SHA-256：`16565be8e95ff3a5103157ce54e1f1865472697bb6dca700596f8f27759b3233`。旧 `service-final-validation.json` 的 51 方法/36.478 秒是修补前记录。耗时均为测试套件耗时，不是工程性能。 |
| E05 | `tests/ui_acceptance.md`、`tests/ui_final_checks.json`；`05_测试/V1.0.0_20261021/ui-runtime/` | 保留12:08/12:20历史界面记录：标准导入/恢复、批量复核、范围、来源、树/三栏、能力筛选、构建声明与万条分页。旧万条任务 `run_20261021_121156_7fe20628ae` 为598c，115.369424秒只作旧版记录。13:57最终增补见E17；后续服务性能见E16，不混用旧耗时。 |
| E06 | `app/storage.py`、`build_config.py`、`service.py`、`standards.py`、`fingerprint.py`、`server.py`、`reports.py`、`web/app.js` | 本次逐条核对的实际实现；构建配置仅解析冻结元数据，`verified=false`，不会执行工程命令。静态阅读用于确定能力和限制，不能替代未执行的测试。 |
| E07 | `docs/packaging.md`、`build.py`、启动器与构建信息 | 打包/部署设计、依赖和验收方式。本文首次编写时，最终 EXE 产物与干净电脑验收尚未登记为通过。 |
| E08 | `05_测试/V1.0.0_20261021/real-project-release/acceptance.json` | 598c 版本任务 `run_20261021_120726_9a0aee0a96` 已完成，664.252 秒，**646 个输入＝108 检查＋538 上下文**。388 条记录：BLOCKED 242、NEEDS_REVIEW 107、PASS_IN_SCOPE 7、VIOLATION 32；7,162 诊断位置＝5,385 明确＋1,777 候选。执行子状态 completed 12、partial 267、blocked 109。646 原工程文件和 112 个 V0.5 文件指纹均未变；VCS 为 unknown，3 个非严格 UTF-8 文件保留原字节。报告 SHA-256：`f72d1289e47d887cbd2fc64b83dadd0fa43c96ce0c0303d6a46e1c24b99e49c2`。这是性能修补前完整证据；旧 `real-project-final/` 的 643 文件记录更早，二者都不能冒充后续新指纹结果。 |
| E09 | `06_构建/V1.0.0_20261021/backups/`、`docs/v05_original_hashes.json` | 对已有新版本文件修改前的副本，以及 V0.5 原文件指纹清单。是否保持不变应以最终复核结果为准，不能仅凭有清单断言。 |
| E10 | `05_测试/V1.0.0_20261021/candidate-full-regression-016eb5d7.json` | 2026-10-21 12:22:43 记录，候选 016eb5d7 前后指纹一致；126 方法、0 失败、0 错误、0 跳过，进程计时 60.028 秒（测试器内部 59.641 秒）。这套既有测试未覆盖实际 CRLF 采集场景，不能据此关闭 E12 缺陷。 |
| E11 | `06_构建/V1.0.0_20261021/smoke/candidate_20261021_1220/smoke-results.json` | 候选 EXE 的 13 项基础检查 `ok=true`：依赖自检、构建指纹、中文路径/自动端口、令牌、388 目录、导入/任务/输入保全、HTML/PDF/Excel、拒绝无令牌、实例锁、占用端口、退出。报告 SHA-256：`86a2f2e8c03d42d8e961bbb2b6f9eee2cd6551d0d8d9be9f39a20603e541f32d`。其中“任务完成”只核对流程完成，未要求代表性结构/类型规则实际完成，因此漏过 E12。 |
| E12 | `06_构建/V1.0.0_20261021/smoke/candidate_20261021_1220/中文路径 带空格/runs/run_20261021_122401_9753ee41b0.json` 及关联快照 | 实际 CRLF 文件 `sample.c`，选 001/128/134/149/197/255/262/279 共 8 条：仅词法 SQS_001 为 PASS_IN_SCOPE；其余 7 条均 BLOCKED，包含 `sample.c:1:24: Illegal character '\r'`，未产生应有的结构/类型诊断。原字节 SHA-256 为 `9203c29c486eb19e1cabc4f92d68e2ccbb0f0419d1287c3273710d8400f39cc3`。输入保全成立，分析功能验收失败。 |
| E13 | `05_测试/V1.0.0_20261021/engine-scale-after-fix.json`；`tests/run_engine_scale.py`、`tests/ui_scale_fixture.c` | 2026-10-21 13:38:45，SQS_148 产生 10,000 条明确诊断；每条原文 span、行列、snippet、修复后缀及 source hash 均核对正确，输入原字节未变。采集 0.2455 秒，纯引擎分析 1.8916 秒；不包含服务落盘、浏览器渲染及报告导出。报告 SHA-256：`fb8952357a27f846dd48f3aa141f388815aaa4b3679afd3c2e92fdb6daa848cc`。不能把纯引擎计时直接与旧 UI 全流程 115.369424 秒计算加速比。 |
| E14 | `05_测试/V1.0.0_20261021/release-regression-b916791e42e9-corrected-test.json` | b916版140方法全部通过，0失败/错误/跳过，88.557秒，前后指纹一致；包含增量追加隔离、状态摘要、报告目录/执行表、冻结目录累计测试。SHA-256：`7a7ee026d58b5b0ae890d9e7446165aef481e3c7031fce57ed237c5257b8b2cf`。 |
| E15 | `05_测试/V1.0.0_20261021/real-project-fixed-release/acceptance.json` | b916任务 `run_20261021_134039_1d787727da`：142.433秒，646输入＝108检查＋538上下文；388规则为BLOCKED 236、NEEDS_REVIEW 105、PASS_IN_SCOPE 7、VIOLATION 40。9,875诊断＝7,010明确＋2,865候选；执行completed 12、partial 359、blocked 17。646输入与112个V0.5文件均未改变；VCS unknown及3个非严格UTF-8文件保留原字节。SHA-256：`ed860d6cb40a21a3143ad43c3df85a83974a4582dcaaa4e8bd57619ba5ea5b7b`。 |
| E16 | `05_测试/V1.0.0_20261021/service-scale-final/acceptance.json` | b916任务 `run_20261021_134345_ad258349bb`：10,000诊断，原输入未变；导入确认0.5862秒，运行与落盘11.4135秒，总计11.9996秒，状态摘要读取0.1057秒。不含浏览器与导出。SHA-256：`294e56f41e3638311d061b297960930cfbbe121119ee3a6ad37f46bbceecdae7`。 |
| E17 | `tests/ui_acceptance.md`（13:55增补）、`tests/ui_final_checks.json`（13:57:25）、`tests/ui_logic.test.js` | JS指纹 `e4d0270bb6951e074af794c9fc34dfb4268b8d0db40e504d9c74ff487dad3aa1`，15项逻辑测试通过；b916真实筛选/排序、148×40按钮、小标题累计/partial、跨行关联、报告历史3→4份及PDF下载哈希一致。原生选择、编辑器窗口、浏览器运行中控制与主动退出未算通过。JSON SHA-256：`a4ecb6b159297395d5c992c03913f822936255eaa379aa3e254723ef3dbf09f9`。 |
| E18 | `06_构建/V1.0.0_20261021/smoke/final_607f8b309262/smoke-results.json`；`07_发布/V1.0.0_20261021/ECB_Checker.exe` | 最终607f实际EXE的18项全部通过：内置依赖/指纹、388目录、中文路径、CRLF真实解析、代表子项与行号诊断、目标缺证据门禁、三格式导出、鉴权/锁/端口、退出码0。归档内部去除5个旧contexts，388来源/2来源文件及其余字段完全保全。EXE 34,621,320字节，SHA-256：`3c03a5b107bfd051f8b90dbea3875299b4e9f7adbb645e29a9436a2ed93abe7b`；18项报告SHA-256：`c9c51b9c9ea2519ad82da8f3ace21e3cb31a6ff1fb7444ae374fbb1b33ecfe9d`。 |
| E19 | `05_测试/V1.0.0_20261021/final-report-change-equivalence.json`；保留前版`report-only-change-equivalence.json` | 重建b916和0ca971指纹均成功；最终607f的指纹输入仅`app/reports.py`不同，采集/分析/持久化输入不变；相对0ca971仅`render_pdf`的AST变化，HTML/Excel/模型不变。9页PDF全页核验，2～7页像素相同，1/8/9页重新逐页核看，空白续表消除。只支持限定等价关系，不改写历史运行指纹。最终JSON SHA-256：`f7df5d9eec66a94988a07e7511ac9d7ae67da526707c734461743ea21118d0d8`。 |
| E20 | `05_测试/V1.0.0_20261021/release-regression-607f8b309262-final.json`；保留0ca971及先前记录 | 最终607f版141方法全部通过，0失败/错误/跳过，67.52秒，前后指纹一致；覆盖偏离摘要/撤回、Excel独立统计及长PDF证据。前版0ca971的141项也已通过；首次旧“6张表”断言失败保留，增加第7张“独立统计”表后仅修正测试预期，公式安全断言保留。最终报告SHA-256：`6eb809e0199420907ca542f35c82c0f63531a63160eda8182fa29a303e9b1739`。 |
| E21 | `05_测试/V1.0.0_20261021/report-final-layout-r2/acceptance.json`、三格式样本及5页PNG | 0ca971报告器使用旧冻结任务生成三格式样本，6章节/新增统计标签存在；5页PDF由主验收逐页核看，无裁切、乱码或异常颜色。历史run未保存engine_hash，仍保留缺失，没有回填。JSON SHA-256：`d4e7b6983719477d2ad119408f373f4e0458b7648cb626a3f54947ebf26ee4d0`；后续9页EXE样本的视觉修补另见E18。 |
| E22 | `05_测试/V1.0.0_20261021/real-project-final-reports/acceptance.json`、`ECB_MIRROR_完整检查报告.html` | b916冻结结果由0ca971报告器导出：HTML 32,448,896字节、9,875详情块、6目录链接，条数与诊断一致。完整Excel因证据单元格超过32,767字符拒绝，无截断；全量PDF未渲染。JSON SHA-256：`3c918a918fddf159db5dc624bd392c584ab24e409a0b60bf9233a443c87ccba9`；HTML SHA-256：`079970b1927a152b4852b70bd1070221604046fb953838c24ad76a17a3bae7d0`。 |
| E23 | `05_测试/V1.0.0_20261021/final-source-preservation.json` | 2026-10-21 14:00:39复核，646原工程输入没有更改/缺失，112个V0.5文件没有更改/新增/删除，`all_preserved=true`。SHA-256：`423bd0e82e4b37cd050a1e1d0f13f393ca233ee5230b354ed336d0461bf2a1a5`。 |
| E24 | `05_测试/V1.0.0_20261021/final-exe-pdf-visual/acceptance.json`及9页图像 | 最终607f EXE实际生成的9页PDF已逐页核看，短表空白续页消除，文本及表格可读。PDF SHA-256：`973b58147740b2737c76eef2d6833aed3876529825bcf89a4ee7eff390fa7e92`；视觉验收JSON SHA-256：`c54f2dcc2381ef76d64f4279cfbfdb6a74a626361f36c57149348fd8df3f42da`。与E21的旧5页样本分开保存，不代表全量9,875诊断工程PDF已渲染。 |

### 1.2 旧需求中的规则编号与当前标准的迁移

需求文件第 3 章写明其中数字来自 2026-09-22 快照，并禁止把数量硬编码为产品约束。本次采用下表处理旧验收样例，**保留原需求文件和旧报告原貌**。

| 旧 SRS / 旧计划内容 | 当前核对结果 | 本次验收处理 |
| --- | --- | --- |
| 323 条规则、必须 277 / 建议 46 | 当前内置标准是 C 313＋汇编 75＝388 条；旧 323 的级别统计属于旧快照 | AT-06 验当前目录实际计数、唯一性和可变规则数。导入其他标准时不得限定为 388；`test_imported_rule_count_survives_restart` 已验证非 388 活动标准重启保持。 |
| 79 号＝分号空格，来源 FADEC / SCS_01_026 | 当前同义条款为 **SQS_069**。当前 SQS_079 是注释内部避免出现 `/*`，含义不同 | AT-07、AT-17 改用 SQS_069 和其已保存来源 `FADEC / SCS_01_026`；当前来源快照为 `编码标准_C语言10.19.xlsx`、Sheet1、第 77 行。不能因旧序号相同就映射到 SQS_079。 |
| 文件命名 33～38，共 6 条 | 当前 C“文件命名”小标题为 **SQS_025～SQS_029，共 5 条**；SQS_030 已属于类型/宏/常量命名 | AT-09 按当前小标题选择 5 条；不硬凑 6 条，也不把当前 33～38 当成旧文件命名集合。 |
| 312 号 / SCS_01_122 缺模块函数数量阈值 | 当前来源快照未找到 SCS_01_122 的同义编号；**当前 SQS_312 是多重循环顺序优化建议** | AT-21 保留“缺阈值不得自行判合规”的原则，但旧具体样例需要单独的历史标准夹具或经批准的新样例；不把旧阈值移植给 SQS_312，不自行补数值。 |
| “第一版不接真实引擎”的早期研究安排、旧演示结果 | SRS 已将真实任务、历史和报告列入产品范围；当前新副本已经接入本地引擎 | 旧计划保留为研究历史，旧演示运行不能作为 V1.0.0 真实检查证据；V1.0.0 使用新的快照、任务、规则与引擎指纹。 |

旧方案的规则集合、规则正文或工程快照变化时，必须重新核对身份与范围。新版标准的语义改变不继承旧检查器；已有历史报告仍显示当时规则、片段和时间，不能以当前条文重写旧结论。

## 2. 功能需求逐条追踪

表中测试名均指相应 `tests/test_*.py` 中实际存在的测试方法。E03/E04 是已执行结果；仅引用源代码的部分属于实现核对。

### 2.1 项目与版本

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-PRJ-01 项目选择 | 已实现并有证据 | `Service.import_project/get_project`、浏览器工程入口；E04 `test_input_scope_and_immutable_bytes`、`test_invalid_selection_rejected`；E05 路径导入及刷新 | 已验证目录/文件路径、项目保存与错误提示；原生选择对话框的实际操作仍单列补验，不把直接路径输入当作对话框验收。 |
| FR-PRJ-02 版本识别 | 条件受限 | `storage.vcs_state` 向上查找标记，分别记录所选根与 VCS 根；E04 `test_svn_parent_identity_keeps_selected_scope` | SVN XML 与上级根测试使用受控返回数据；本机真实 SVN 客户端不可用时为 unknown，不宣称实际修订已核实。真实 Git / SVN 全流程仍需目标环境验收。 |
| FR-PRJ-03 版本信息展示 | 条件受限 | Git 提交/分支/状态；SVN 仓库 UUID、相对 URL、最后变更、`svnversion` 范围；项目 `version` 独立保存；E04 上级 SVN 测试 | SVN 实际客户端结果未验证；Git 标签和独立用户备注尚无完整专用字段/流程证据。手填产品版本不覆盖工具记录。 |
| FR-PRJ-04 本地变更识别 | 条件受限 | `vcs_state` 读取 Git porcelain / SVN XML；工具失败保留 `dirty=None`；文件枚举不以已提交为条件 | 已核对失败不写“干净”；对修改/新增/删除/冲突及未受控文件的真实 VCS 组合验收尚未完成。 |
| FR-PRJ-05 版本确认 | 已实现并有证据 | `confirm_project/preflight/start_run`；E04 `test_invalid_selection_rejected`、标准激活失效测试；E05 工程及规则确认 | 启动前重采集并核对内容指纹；确认针对冻结快照，不表示仓库远端最新，也不表示目标构建通过。 |
| FR-PRJ-06 固定输入快照 | 条件受限 | `capture` 原字节、逐文件 SHA-256、二次散列/清单比对，`.lib/.a` 按 binary/CONTEXT 保存；E04 `test_input_scope_and_immutable_bytes`、`test_snapshot_cannot_be_overwritten`、`test_hidden_project_metadata_is_captured`、`test_binary_library_is_frozen_without_text_decoding` | 所选目录内二进制库已纳入指纹，变化会使输入指纹改变；剩余产品边界是未自动补齐范围外依赖闭包。全部真实构建依赖完整性和多文件采集竞态仍需专项验证。 |
| FR-PRJ-07 保持源工程完整 | 已实现并有证据 | 只读采集、独立 Store、修复/撤销新副本；E04 副本测试；E05 样例/C10.19 工作簿指纹；E08 646 个真实工程输入和 112 个 V0.5 文件前后指纹未变 | 已验证 598c 运行的输入保全；后续修改版重验需保留自己的输入保护记录，不用旧记录替代。 |

### 2.2 规则导入与版本

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-RUL-01 工作簿导入 | 条件受限 | `standards.read_workbook/preview` 按表头定位或显式表名、重复与缺项拒绝；E04 `test_duplicate_ids_and_wrong_sheet_rejected`、`test_formula_rule_and_missing_header_rejected`、`test_imported_rule_count_survives_restart` | 当前接收 `.xlsx` 和 SQS 编号，按唯一匹配表头/指定表名定位，未专门实现“优化后规则”默认优先；旧 323 格式不可未经转换就假定兼容。 |
| FR-RUL-02 原文与执行依据 | 已实现并有证据 | `SEMANTIC` 区分条文/级别与来源字段；`excel.values` 保留原始列；E04 `test_semantic_change_never_inherits_old_checker`、`test_note_change_preserves_mapping_and_records_difference` | 语义变化使检查器映射待核对；保留字段不等于系统可自动裁决所有自然语言冲突。 |
| FR-RUL-03 分类与顺序 | 条件受限 | 导入保存工作簿 ordinal、章节/小标题；`validate_ids`、执行及 HTML/PDF/Excel 规则表沿冻结顺序，累计也改为冻结 ordinal；E04 `test_import_preserves_workbook_rule_order`，E14 `test_aggregate_keeps_frozen_catalog_and_unexecuted_rule_order` | 已消除累计按活动目录/编号顺序的偏差；隐藏、筛选、格式空白行与不连续补充小标题组合仍缺专用端到端用例，不能宣称任意工作簿组织都已验过。 |
| FR-RUL-04 稳定标识 | 条件受限 | SQS ID、语义指纹、物理行号及来源编号分别保存；E04 `test_activation_preserves_history_and_requires_review`、`test_import_preserves_workbook_rule_order` | 行号不作唯一身份；对规则更名/拆分/合并的人工稳定身份关联尚无完整工作流，陌生或变更语义保持未映射。 |
| FR-RUL-05 规则版本与差异 | 已实现并有证据 | 原始工作簿副本、文件 SHA-256、catalog 快照、增加/删除/正文/说明差异、激活记录；E04 新增/删除、总体要求/备注变化测试；E05 12:08 实际导入、显式激活和恢复内置版本 | 仅说明变化可保留检查映射；执行含义或总体要求变化不沿用旧判断。浏览器本次同源文件无差异，字段变化显示仍主要由后端测试/静态核对支撑。 |
| FR-RUL-06 检查能力登记 | 已实现并有证据 | `engine.capabilities`、逐规则契约、UI 实际能力与设计分类分开；E03 `test_all_388_contracts_preserve_original_modes_and_unique_subchecks`；E04 语义变更不继承检查器 | partial / evidence / unmapped 均保持可见；不能用“已登记”“已返回记录”替代全规则自动完成。 |

### 2.3 规则浏览与来源

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-VIEW-01 三栏浏览 | 已实现并有证据 | `renderRules/showRule`；E05 12:08 实测宽窗同时展示章节树、规则列表、完整条文详情；900×800 转为树/列表＋详情弹窗，650×800 无横向溢出 | 浏览条文与勾选分别操作，窄窗保留完整详情。此状态基于新增真实交互记录，不再沿用先前“只有弹窗”的限制。 |
| FR-VIEW-02 搜索与筛选 | 已实现并有证据 | 编号/正文/来源名称及原编号检索，章节/级别/设计分类与实际能力分别过滤；E05 `R-1-8-5` 唯一命中 SQS_148 并核对 GJB/Sheet1 第 156 行，实际能力 native 118、partial 221、evidence 49 实测 | 来源同号不合并为同一规则；数值关键词允许同时命中正文，用户仍可按完整 SQS 编号及来源确认身份。 |
| FR-VIEW-03 规则详情 | 已实现并有证据 | `showRule/sourceHtml`；E05 SQS_148 来源弹窗、正文、Excel 行号；E02 当前条文与来源快照 | 条文、正反例、来源原文分开；导入版本的可显示字段取决于原工作簿实际提供内容，缺失不补造。 |
| FR-VIEW-04 追溯完整性 | 条件受限 | `current_provenance/sourceFor/sourceHtml` 保留来源及历史快照；E05 来源弹窗；E04 标准激活保留历史 | 原编号、文件、表和行可展示；直接打开参考 Excel/PDF 并定位的完整入口尚未验收，多来源层次也需按实际数据核对。 |
| FR-VIEW-05 示例与依据质量 | 条件受限 | 规则示例与执行前提分离；E03 空证据、缺阈值/类型模型不通过门禁；E06 详情渲染 | 缺少示例时，导入器仍可能形成空的“正例/反例”标签，尚未逐项证明统一显示“原表未提供”；补充示例的独立版本标识流程未完全实现。 |
| FR-VIEW-06 结果联动 | 已实现并有证据 | `ruleFor/sourceFor` 优先采用运行保存的 rules/provenance；E05 问题→规则、历史片段、刷新；E04 `test_activation_preserves_history_and_requires_review` | 旧任务不会自动替换为当前来源；历史/当前差异的独立高级视图仍可扩展，但不能混淆两者版本。 |

### 2.4 选择范围与检查方案

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-SEL-01 选择粒度 | 已实现并有证据 | 章节/小标题树整组选取、单条、多组组合、清空及父节点 `indeterminate`；E05 12:08 选“目录与模块组织”2 条，根/C/本章为 2/388、2/313、2/6，父节点半选；点击小标题仅显示 001/002 | 全选/半选/未选状态基于实际选择集合；浏览与选择不会自动执行检查。原文件命名例按现行五条集合另见 AT-09。 |
| FR-SEL-02 范围预览 | 条件受限 | `preflight` 与任务页显示规则数量、文件及警告；执行保留 blocked/review；E03 388 路由和缺前提测试；E05 前提门禁 | 启动前按实际 native/partial/evidence/unmapped 分类汇总及每类全部前提尚非完整预览；执行后逐规则可查。 |
| FR-SEL-03 代码范围独立选择 | 已实现并有证据 | `enumerate_sources/capture`、`projectScope`；E04 `test_input_scope_and_immutable_bytes`、`test_generated_directory_cannot_be_imported_as_handwritten`；E05 单文件/目录 | 规则集合独立于代码导入范围，KCG 等生成目录为 context；工具目录排除清单留理由。未把厂商来源自动豁免。 |
| FR-SEL-04 分析上下文 | 条件受限 | snapshot 的 checked/context 和 `coverage_scope` 分开；E03 `test_missing_include_blocks_ast_but_keeps_lexical_check`；E04 输入范围测试 | 全目录采集可保留生成代码等上下文；单文件/局部目录导入不自动构建范围外依赖闭包，跨文件关系不完整时保持受阻/待核实。 |
| FR-SEL-05 KCG 边界 | 条件受限 | `capture` 标记生成目录为 context，`Service._worker` 限定问题在 checked 文件；E04 生成目录不当手写导入；E03 宏不确定诊断测试 | 已实现不对 KCG 本体发手写规范单；完整预处理的宏定义/展开对应及手写接口行为仍依赖有效上下文和证据，未覆盖目标生成代码行为验证。 |
| FR-SEL-06 检查方案保存 | 已实现并有证据 | `save_plan/loadPlanChoice/restorePlanProject` 保存项目路径、规则、配置、输出偏好和版本；E04 `test_plan_preserves_project_scope_and_output_preferences`；E05 保存/刷新加载 | 标准变化提示重核，启动再次采集核对；不能复用旧确认掩盖输入改变。 |
| FR-SEL-07 结论范围 | 已实现并有证据 | `summary.scope_note`、规则选择快照、报告逐规则未执行状态；E03 缺前提/局部规则测试；E04 未执行规则不关闭旧问题 | 当前文件命名例按 SQS_025～029 共 5 条，限定所选代码与配置；不会因此产生全标准符合结论。 |

### 2.5 运行、前提与异常

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-RUN-01 环境预检 | 条件受限 | `preflight` 检查确认、引擎和配置结构；逐规则契约记录缺头文件、映射、目标模型；E03 实际 CRLF 原字节采集及缺 include 回归；E14 全量复验 | 目标构建环境预检仍有限；E12 的有效 CRLF 解析缺陷已由源码修复，旧简单 LF 自检不足的历史证据保留。缺依赖不会阻止独立文本检查，但未知目标语义不能计为满足。 |
| FR-RUN-02 目标与语言配置 | 条件受限 | `checks_types.py` 受控 target_profile、整数/布局/转换门禁；E03 目标模型测试；`build_config.py` 登记语言声明；E12 实际 CRLF 暴露解析失败 | 存在两个独立限制：当前 CRLF 解析缺陷需修复；实际 TI 18.1.4.LTS/C28x 探针、ABI 与目标构建证据仍缺。修复换行只恢复解析能力，不能替代目标校准。 |
| FR-RUN-03 配置管理 | 条件受限 | 冻结 `.cproject` 的 Debug/Release、语言、宏、包含路径、库、sourceEntries 和每文件参与声明，或保留 `compile_commands`；E04 构建声明/命令只读测试；E05 实际工程 Debug/Release 下拉、18.1.4.LTS 声明和未声明 C99/C11 提示 | 登记与查看已完成，`verified=false`。选中配置会冻结其声明并参与配置指纹，但尚未把该声明的宏/路径自动转换为完整分析上下文或按参与集控制分析；这属于产品能力边界，另有实际目标构建、路径变量和活动分支的外部校准需求。 |
| FR-RUN-04 执行进度 | 已实现并有证据 | 后台线程、规则批次 progress、结果增量保存与 UI 轮询；E03 `test_progress_exception_is_not_swallowed`；E05 真实任务状态 | 进度表示已返回规则记录，包含受阻/人工项；不是规则满足率。没有可靠数据时不显示精确剩余时间。 |
| FR-RUN-05 停止与继续 | 条件受限 | `control`、批次检查点、未完成批次重跑；E03 `test_cancel_stops_between_results`；E04 `test_pause_before_worker_start_can_resume`、`test_restart_marks_interrupted_run_recoverable` | 软件级行为有回归；真实浏览器处理中暂停/取消/继续与最终 EXE 退出恢复尚需补验。停止粒度在检查边界，不能即时打断任意内部计算。 |
| FR-RUN-06 异常处理 | 已实现并有证据 | 解析异常不等于零问题，run 标记 failed/partial，日志和部分结果保留；E03 `test_invalid_syntax_is_not_zero_diagnostics_pass`；E04 `test_corrupt_record_is_reported_without_overwrite`、`test_incomplete_journal_tail_never_becomes_pass` | 已覆盖解析、损坏/中断持久化等指定用例；所有外部进程崩溃/权限/磁盘故障组合不据此视为穷尽。 |
| FR-RUN-07 缓存有效性 | 已实现并有证据 | source/catalog/config/evidence/engine 哈希参与恢复与比较，运行结果不靠时间戳或 SVN 号复用；E04 `test_same_version_changed_engine_blocks_resume_and_compare`、`test_evidence_hash_does_not_create_config_binding_cycle` | 当前以保守重跑和拒绝不兼容合并为主，不宣称已有经验证的细粒度增量计算缓存。 |
| FR-RUN-08 能力边界 | 已实现并有证据 | 引擎区分 PASS_IN_SCOPE/VIOLATION/NEEDS_REVIEW/BLOCKED/NOT_APPLICABLE，partial 不因无报警全通过；E03 `test_empty_snapshot_never_becomes_pass_or_not_applicable`、`test_missing_language_is_traceable_not_applicable`、`test_unknowns_never_complete` | 旧 312 阈值样例须按 1.2 处理；当前 SQS_312 是另一条建议。没有应用实例、没有执行和执行失败均不冒充符合。 |

### 2.6 问题与代码定位

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-ISS-01 问题列表 | 条件受限 | `_worker` 校验真实文件/行，记录 id、规则、摘要、certainty、状态；`renderReview` 分页；E03 `test_all_rules_execute_and_report_real_locations`；E05 明确/候选队列 | 不是所有判据都有函数/符号字段；文件级问题显示形式及所有列的完整呈现仍需逐类核对，不以行 1 替代已证明的代码位置。 |
| FR-ISS-02 三方证据联动 | 条件受限 | 问题详情、冻结全文/片段、规则弹窗、关联位置；E04 `test_fulltext_uses_snapshot_and_detects_disk_change`；E05 展开全文和规则 | 行号/高亮已接入；完整语法着色、列范围及宏展开/定义链路尚未全覆盖。不存在真实位置时不伪造。 |
| FR-ISS-03 判定解释 | 已实现并有证据 | findings 区分 definite/candidate，规则理由、前提和子项证据保留；E03 `test_unvalidated_preprocessing_fragment_is_not_definite_semantics`；E05 SQS_085 候选提示 | 未验证预处理片段的语义发现降低确定性；文本直接判据只在其明确适用范围给确定结论。 |
| FR-ISS-04 查找与汇总 | 条件受限 | E17 实测模块/等级/小标题筛选、规则及文件/行/列排序；类型、复核状态及交集由15项前端回归覆盖；E05 万条分页400页，E16 同源万条服务重验 | 模块按相对目录分组，配置按当前任务固定显示，不等同跨任务/跨配置筛选排序。最终增补未重新完成650/900窄窗验证，旧宽度证据仅对应其记录版本；工具计时不冒充纯渲染基准。 |
| FR-ISS-05 定位和历史片段 | 条件受限 | `snapshot_file/open_folder/open_code`、文件指纹与变化提示；E04 `test_fulltext_uses_snapshot_and_detects_disk_change`、`test_open_folder_only_uses_snapshot_path`、`test_vscode_command_shim_resolves_real_executable` | VS Code 最终实际打开状态待补验；跳转当前按行及第 1 列，复杂中文/Tab/多编码列定位尚未完整验证。冻结片段仍可阅读。 |
| FR-ISS-06 去重与追溯 | 条件受限 | 单文件快照唯一化、规则关联和 related 位置保存；E03 重复文件与实际位置测试；E04 稳定关联测试 | 当前不是完整编译配置/翻译单元诊断合并器；跨配置去重、一个物理位置的多规则命中双口径统计尚未全实现。 |

### 2.7 修改建议

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-ADV-01 固定修改建议 | 已实现并有证据 | 规则 `repairConditions` 与安全 fix；E03 `test_repeated_literal_fixes_use_exact_distinct_spans`；E05 SQS_148 中文建议与精确替换预览 | 仅已确认的安全文本位置提供具体候选；接口/作用域等复杂要求仍给人工方向，不能自动保证依赖同步。 |
| FR-ADV-02 建议预览 | 已实现并有证据 | `preview_fix/apply_fix/revert_fix` 保存前后片段、diff 和新副本；E04 精确重复字面量、副本/撤销测试；E05 单点修复与副本复查 | 生成建议不会改变机器结论；应用也只写新副本，“已修改待复查”不等于已修复。 |
| FR-ADV-03 不确定修改约束 | 已实现并有证据 | 固定候选限定匹配范围，宏参数/定义不提供自动修复；E03 `test_possible_macro_arguments_and_definitions_have_no_fix`；E06 修复前提核对 | 不自动补浮点容差、协议含义、硬件值或批准业务变更；重命名建议需考虑 include/构建契约。 |
| FR-ADV-04 模型辅助扩展 | 已实现并有证据 | 核心分析、固定建议、浏览和报告均为本地流程；E05 真实本地操作，E06 无模型调用依赖 | 第一版仅保留扩展边界，未把未来模型服务显示为现成功能；以后接入需另行验证触发、数据范围和建议标识。 |

### 2.8 复核、整改与偏离

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-REV-01 状态分离 | 已实现并有证据 | 原机器 findings/result 与 `review_events` 分开；E04 `test_review_persists_without_changing_diagnosis`；E05 复核追加 | 复核状态不会覆盖机器原结论；确认、误报、待判断、整改待复查和偏离状态可区分。 |
| FR-REV-02 复核记录 | 已实现并有证据 | 复核人/时间/理由/证据/指纹，批量先整体验证再写；E04 `test_batch_review_is_atomic_and_records_each_object`；E05 空复核人阻止保存 | 姓名是本地填写标识，不是认证身份；批量操作保留每条对象事件，不能批量抹掉原诊断。 |
| FR-REV-03 整改复查 | 已实现并有证据 | `compare` 要求相关规则实际完成、文件仍在 checked 和 coverage_scope；E04 `test_unexecuted_rule_does_not_close_old_issue`、`test_issue_outside_new_scope_never_counts_resolved`、`test_saved_repair_copy_allows_scoped_comparison` | “未再发现”限定于新任务有效范围，不能替代编译/测试/硬件确认；规则撤选、失败和代码退出范围保留未检查。 |
| FR-REV-04 偏离管理 | 条件受限 | 有效偏离需批准编号、证据、范围、影响、补偿；绑定运行/源码/规则/配置；E04 `test_deviation_cannot_be_approved_without_evidence`、`test_approved_deviation_requires_impact_and_compensation` | 系统只存外部批准声明，不能认证批准真实性；有效期/适用性自动复核及整份报告醒目的“含批准偏离”总体表达仍需补验。不得把严格禁止偏离的标准条款因软件填表而放行。 |
| FR-REV-05 人工检查任务 | 已实现并有证据 | 每条 M/B 契约给资料与子项；绑定 source/config/rule 指纹；E03 49 人工路线、207 条逐资料缺失矩阵、否定子项传播及不适用一致性 | 记录存在、TRACE 或 volatile 不能单独完成审核；资料有效性和工程内容仍由有依据的人工审核完成，缺项保持未决。 |

### 2.9 历史与累计

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-HIS-01 历史记录 | 已实现并有证据 | Store 原子 JSON/冻结快照/批次 journal、重启恢复；E04 `test_journal_replays_completed_result_after_restart`、`test_restart_marks_interrupted_run_recoverable`；E05 刷新读取 | 原工具进程结束后仍可读持久记录；损坏或不完整尾部不会冒充完整任务。 |
| FR-HIS-02 历史对比 | 已实现并有证据 | `compare` 先核对目录/配置/引擎/证据及工程关系，输出新增/仍在/未再发现/未检查/待关联；E04 同名异工程、退出范围、相同时间、修复副本关联测试；E05 修复前后比较 | 不兼容时拒绝作实质修复判断；只有已保存修复副本关系才能建立跨根工程身份。 |
| FR-HIS-03 分批进度 | 条件受限 | 后端按兼容输入/规则/配置/引擎/证据累计，重复规则用最近返回记录；E14 冻结 ordinal、目录总数和无返回规则测试；E17 两批真实累计4条、4诊断、3小标题，017/076各显示部分执行1，15项前端测试覆盖无返回分组 | 当前累计按所选规则的冻结分类展示，未返回项和 partial 已单列，不能继续标作缺功能；完整目录里从未选择的规则尚不逐章补成未检查矩阵，累计数量不等于整章或整库满足。 |
| FR-HIS-04 失效管理 | 已实现并有证据 | 多重指纹及标准重新确认，代码变化不累计，旧报告冻结；E04 引擎改变、规则语义改变、配置不兼容测试 | 当前保守拒绝复用；没有把不同版本拼成整体合规结论。细粒度依赖不变缓存不在已验证范围。 |
| FR-HIS-05 稳定定位 | 已实现并有证据 | 唯一内容匹配允许跨行；重复/不唯一情况 `needs_association`；E04 `test_line_shift_keeps_unique_issue_identity`、`test_ambiguous_duplicates_require_association` | 不保证任意代码重构仍可自动识别；模糊对应留人工关联，不能强行归为修复。 |

### 2.10 报告

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| FR-REP-01 导出入口 | 已实现并有证据 | `Service.export/reports.export_report` 从已保存任务生成独立导出目录；E05 三格式真实生成；E04 报告及异常持久化测试 | 可从部分任务导出并标记未完成；输出目录和命名的全部冲突/权限分支仍应在 EXE 中验收。 |
| FR-REP-02 HTML 阅读报告 | 已实现并有证据 | 自包含离线概览、列表、源码、规则、未完成原因及六段目录；E20目录锚点/转义回归；E22真实工程HTML含9,875个详情块且与诊断数相同，32,448,896字节 | SRS要求“筛选或目录导航”，目录方式已实现。全量HTML的结构/条数验证不等于所有浏览器的大文档交互性能保证；无截断和源码保存边界继续有效。 |
| FR-REP-03 Excel 问题台账 | 条件受限 | Excel摘要、执行统计、规则/问题台账、复核和来源；E20公式安全、独立统计、超限拒绝；E21样本XLSX生成；E22实际全量导出记录 | 真实9,875诊断工程的某证据单元格超过32,767字符，完整XLSX明确拒绝，没有截断；尚未提供附件/分卷方案，不能把小样本成功当成该工程Excel已导出。完整证据目前可由HTML保留。 |
| FR-REP-04 报告身份与证据 | 已实现并有证据 | 报告固定输入、标准、配置、引擎、时间、执行、复核与数据 hash；E04 `test_frozen_report_html_escapes_source`；E05 对应同一运行的三格式产物 | 保留历史规则和片段；目标字段来自配置/证据，不能把手填编译器名称解释为实际校准。 |
| FR-REP-05 结论表达 | 已实现并有证据 | 规则结论与执行状态分开；必须/建议分别统计；三格式首部增加偏离摘要，按每个复核对象最新状态统计，含rule对象且撤回不累计；E20 `test_report_deviations_and_excel_independent_counts`，E21样本 | 有未知、受阻、人工待核实等仍不输出整体符合；软件只标记已有外部批准证据，不代替批准真实性/有效范围审核。原逐项偏离字段与历史事件继续保留。 |
| FR-REP-06 完整性与统计 | 已实现并有证据 | 三格式分别统计规则结论、completed/partial/blocked/状态缺失/未执行及未映射能力；Excel“独立统计”复用HTML/PDF规范化表格，规则执行表另列execution/implementation；E20报告回归、E21样本 | 能力未映射与执行状态可能重叠，明确不可相加；规则数、诊断位置数、返回记录数分开，不输出无可靠分母的总体合规率。 |
| FR-REP-07 保存与再次查看 | 已实现并有证据 | 从Store旧run导出而不重扫源码，保留原运行时间另记导出时间；E17历史HTML/PDF/XLSX三份可查看，新导出立即变四份，下载PDF哈希与原报告相同；E20冻结报告回归 | 历史核心依据不依赖原路径继续存在；旧run缺失的engine_hash仍写“未提供”，不以当前指纹回填历史。下载完整性不替代每份历史报告的版式验收。 |
| FR-REP-08 后续格式 | 条件受限 | PDF与HTML共享规范化block模型；E20长证据跨页回归；E21三格式5页样本；E19布局对照、E24最终EXE的9页PDF逐页核验，空白续表已消除、完整行保留 | Word未作为可用按钮发布；PDF中文依赖系统字体。真实9,875诊断工程未渲染全量PDF，不能用5页或9页样本宣称任意大报告分页已验证。 |

## 3. 非功能需求逐条追踪

| 需求 | 状态 | 实现及证据 | 限制与验收边界 |
| --- | --- | --- | --- |
| NFR-01 中文桌面操作 | 条件受限 | 中文 GUI 覆盖常规导入、选规则、运行、复核、报告；E05 真实浏览器流程 | 是本地服务＋默认浏览器的桌面交付方式；部分高级证据/模型配置仍使用结构化输入，最终 EXE 日常操作可用性待验收。 |
| NFR-02 界面结构 | 已实现并有证据 | 工程、规则、任务、复核、结果/历史、设置/说明入口；只读快照片段，颜色配文字；E05 主题、窄窗口、详情与运行及 12:08 树式三栏 | 基本入口与三栏/窄窗分别有实测记录；高级配置的目标有效性不由界面呈现证明。 |
| NFR-03 响应与大结果集 | 条件受限 | E05万条分页；E13纯引擎1.8916秒、10,000位置/修复范围核对；E16服务运行与落盘11.4135秒；E15真实646输入/388规则142.433秒；E17最终筛选及详情联动 | 测试夹具与真实工程分开计数；E16不含浏览器和导出，不能与纯引擎耗时混算。冷启动以最终EXE记录为准；完整依赖增量分析尚未实现，不能给其虚构耗时或任意项目性能上限。 |
| NFR-04 可复现与可审计 | 条件受限 | 原字节、规则契约、引擎指纹、子项/复核事件及 journal；E14 固定样例复验，E15 冻结 b916 真实工程与 646 文件保全记录 | E15 是新版固定指纹的一次完整运行；旧版本因 CRLF/算法改动结果不同，不能充当同版本重复运行一致性证明。唯一 ID/时间戳不同不等于实质变化；不承诺已验证的全依赖增量缓存。 |
| NFR-05 本地运行与数据处理 | 已实现并有证据 | 仅 127.0.0.1 服务、分析/导入/报告本地；E05 真实流程；E06 无远端更新/代码上传步骤 | 工具依赖的首次构建安装可联网，属于构建而非产品静默传码；本地元数据不足显示未知。未来模型扩展需另验。 |
| NFR-06 数据安全与完整性 | 已实现并有证据 | HTML/PDF 转义、Excel 文本单元格与公式拒绝、路径核对、原子保存、HTTP token/origin；E04 HTML 注入/Excel 公式、跨域保护、损坏记录和 journal 尾部测试 | 覆盖已列攻击与故障样例，不表示已完成全面安全认证；导入只读数据，不执行其中宏/命令。 |
| NFR-07 EXE 交付 | 已实现并有证据 | E18最终便携EXE内置Python及所需依赖；实际CRLF解析、代表子项、真实行号诊断、三格式导出、资源与来源保全、实例锁/端口/鉴权/退出均经实际程序验证；E20整体141回归 | 本机便携交付成立，不等于另一台干净Windows验证。118/221/49路线及缺目标资料门禁继续保留；不把EXE启动成功解释为全部检查能力完成。 |
| NFR-08 部署验证 | 待最终验收 | E07 列明目标系统、架构、字体、默认浏览器及验收流程 | 尚未在未安装开发环境的另一台 Windows 或干净虚拟机上完成全流程；本机 EXE 自检即使通过也不能替代该项。最低版本与兼容矩阵仍需实测。 |
| NFR-09 目录与版本管理 | 已实现并有证据 | 源码、测试、构建、发布、运行结果按既有编号目录分别保存；E09 修改前副本、V0.5 指纹 | 新文档新增于 V1.0.0 副本，原 SRS/标准/旧演示不覆盖；最终产物目录以发布清单再核对。 |
| NFR-10 清理与保留 | 条件受限 | 原子写入清理本次临时文件，构建脚本仅清自身暂存副本；历史结果/快照/复核保留 | 最终收尾清理尚待整项任务完成后核对；不把报告、运行证据或有效修复副本归为缓存。只删除已确认无用的本次产物。 |
| NFR-11 检查器可扩展 | 已实现并有证据 | 检测器分模块、388 契约、能力登记、语义绑定、引擎内容指纹；E03 逐规则测试；E04 新标准映射/引擎变化失效 | 新规则不会因同编号自动继承旧检查器；新增实现仍需正反/边界样例和实际工程证据，旧报告不改写。 |

## 4. AT 验收场景追踪

本表保留原 AT 编号，不因当前样例换号而重编号。这里的状态针对完整验收场景，允许比某个相关单项功能更保守。

| 场景 | 当前验收口径及对应需求 | 状态 | 已有证据与未完成部分 |
| --- | --- | --- | --- |
| AT-01 上级 SVN 识别 | FR-PRJ-01～03；选子项目，VCS 根可在上级但检查范围不扩大 | 条件受限 | E04 `test_svn_parent_identity_keeps_selected_scope` 已覆盖受控 XML/混合修订返回；真实 SVN CLI 不可用，不能宣称真实工作副本修订验证通过。 |
| AT-02 本地变化确认 | FR-PRJ-04～05；修改、新增、删除、冲突及工具不可用 | 条件受限 | 启动重采集和未知状态逻辑已实现；真实 VCS 各状态组合与确认对象逐项端到端尚需补验。 |
| AT-03 普通目录与 Git | FR-PRJ-02～06 | 条件受限 | E05 普通目录实际导入并运行；Git 逻辑已核对，真实 Git 提交/工作区/标签组合仍需补验。 |
| AT-04 采集时修改文件 | FR-PRJ-06；不能混合前后内容 | 条件受限 | 二次散列、文件清单与读取前后元数据检查已实现；冻结快照回归通过，尚缺覆盖新增/删除/多文件时序的专门竞态实测记录。 |
| AT-05 输入保护 | FR-PRJ-07；源工程/Excel 指纹与输出边界 | 已实现并有证据 | E04 副本/撤销/原字节测试，E05 原样例/C10.19 工作簿未变，E08 646 个真实输入与 112 个 V0.5 文件均无变化；此完整工程证明绑定 598c 版本。 |
| AT-06 规则导入 | FR-RUL-01～04；当前目录 388，另验非固定总数、缺表头和重复 | 已实现并有证据 | E03 388 唯一目录；E04 错表、重复、公式/缺表头、原顺序、非 388 重启保持。旧 323 格式兼容性不在本通过范围。 |
| AT-07 旧 79 号浏览 | FR-VIEW-01～03；按内容迁移为 SQS_069 / FADEC / SCS_01_026 | 条件受限 | E02 已核对当前来源第 77 行；E05 已实测来源原编号搜索和三栏详情。SQS_069 的专项“条文＋SCS_01_026”浏览尚未单列实测，不能用当前 SQS_079 代替。 |
| AT-08 来源与示例 | FR-VIEW-04～06 | 条件受限 | 历史来源快照和缺来源提示已实现；参考文档实际打开/定位、空示例统一提示与多来源展示尚未完整验收。 |
| AT-09 文件命名选择 | FR-SEL-01～02、07；当前 SQS_025～029 五条 | 条件受限 | E05 已实测树整组选择、父节点半选及小标题联动；逐规则样例在 E03。原六条范围已过期，当前文件命名五条的专项预览/导出范围仍待单列验收。 |
| AT-10 上下文与 KCG | FR-SEL-03～05 | 条件受限 | E04 context/checked 隔离及生成目录保护；E03 缺 include 不误通过。外部上下文闭包、完整宏展开/手写接口仍需有效构建证据。 |
| AT-11 检查方案复用 | FR-SEL-06 | 已实现并有证据 | E04 方案/输出偏好及标准变化失效；E05 三规则方案刷新恢复，12:08 分别实测“保持当前工程”与明确“切换到方案工程”。 |
| AT-12 工具或头文件缺失 | FR-RUN-01～03、06 | 已实现并有证据 | E03 缺 include/解析错误不零诊断通过、文本规则独立执行，真实 CRLF 文件修复后正常解析；E14 无效配置与全部回归通过。E12 保留为软件故障历史，不能把其 BLOCKED 混为正常依赖缺失。 |
| AT-13 目标校准 | FR-RUN-02、08；C28x 数据模型及目标构建 | 待最终验收 | E03 类型模型边界及缺/错模型不通过；尚无实际 TI 编译器、ABI/布局探针或目标执行结果，不能签目标校准通过。 |
| AT-14 停止和继续 | FR-RUN-04～06 | 条件受限 | E03 取消边界，E04 预启动暂停/恢复、重启 journal；真实浏览器处理中控制、EXE 退出/恢复端到端待验。 |
| AT-15 缓存失效 | FR-RUL-05、FR-RUN-07 | 已实现并有证据 | E04 语义变更不继承、备注变化保留映射、引擎变化拒绝继续/比较、配置不兼容。当前采用保守不复用，不宣称细粒度缓存命中。 |
| AT-16 问题浏览 | FR-ISS-01～06 | 条件受限 | E05 真实位置/冻结全文/候选筛选/规则联动及万条分页 51:31 位置；E03 实际位置校验；函数字段、复杂编码列定位、跨配置去重和全部筛选维度尚未齐备。 |
| AT-17 固定建议 | FR-ADV-01～03；原分号例换为 SQS_069 | 条件受限 | E05 SQS_148 精确预览、修复/撤销副本和再检查已证明机制；SQS_069 专项中文建议/预览验收尚未落盘，不能用通用机制替代原场景全部内容。 |
| AT-18 复核和复查 | FR-REV-01～03 | 已实现并有证据 | E04 机器诊断不变、批量原子、未执行/退出范围不关闭旧问题；E05 实际复核与副本重查。 |
| AT-19 偏离与人工项 | FR-REV-04～05 | 条件受限 | E03 49 人工路线/207 规则缺证据矩阵；E04 偏离批准资料门禁。外部审批真实性、有效期管理及所有 UI 字段实测尚未完成。 |
| AT-20 分批累计 | FR-HIS-01～05 | 条件受限 | E04 不同配置/引擎/证据/工程不合并，唯一内容跨行关联；E05 基线不同不累计。已新增冻结规则分类和小标题状态表；最终后端真实累计/稳定关联 UI 验收待补。 |
| AT-21 旧 312 阈值缺失 | FR-RUN-08；保留缺阈值不可自行判定的原则 | 待最终验收 | 当前 SQS_312 与旧条款无同义关系，未找到 SCS_01_122 当前映射。应提供旧标准专用夹具或经确认替代条款再执行；禁止填写假定阈值凑通过。 |
| AT-22 双格式导出 | FR-REP-01～07 | 条件受限 | E20三格式统计、偏离摘要、HTML目录/转义、Excel文本/超限保护；E17导出历史/下载；E21三格式样本及5页PDF；E22全量HTML9,875详情 | 真实工程完整XLSX因证据单元格超过32,767字符而被拒绝；没有截断，但尚无分卷/附件方案。全量PDF未渲染，不以小样本代替大工程双格式验收。 |
| AT-23 历史冻结 | FR-VIEW-06、FR-HIS-01、FR-REP-04、07 | 已实现并有证据 | E04 标准激活保存历史、冻结报告、旧快照不覆盖；E05 刷新后读取原任务/片段，重新导出保留原运行时间。 |
| AT-24 部署和万条列表 | NFR-01～03、07～08 | 条件受限 | E05万条分页，E16万条完整服务11.4135秒，E17最终界面，E18最终实际EXE及CRLF/三格式/退出验证；原E12故障已经修复并有回归 | 原生选择、编辑器最终窗口、浏览器运行中控制/主动退出、独立干净Windows仍未全部验收；本机API退出及规模验证不替代这些场景。 |
| AT-25 目录与清理 | NFR-09～10 | 条件受限 | 新副本、编号目录和修改前备份已建立；最终任务结束后只清本次无用临时项，发布/报告/快照/复核证据保留。 |
| AT-26 异常与数据处理 | FR-RUN-06、NFR-05～06 | 已实现并有证据 | E04 HTML/Excel 数据不执行、HTTP token/origin、损坏记录不覆盖、journal 截断不完整通过；E03 解析/缺资料门禁。仍不等同全面安全认证。 |

## 5. 当前尚不能关闭的验收项

CRLF、重复扫描热点、HTML目录、必须/建议独立统计、三格式偏离摘要、Excel独立统计、筛选排序、小标题未返回/partial显示均已有修复及对应证据，不再列作未实现。旧E12失败记录保留，最终EXE实际复验见E18。

1. **真实目标证据**：TI C28x编译器/ABI/C99模式、实际生效Debug/Release、接口与硬件行为。主机分析只验证已实现判据与证据门禁。
2. **输入与配置范围**：范围外依赖没有自动补齐；构建配置选择保存声明及指纹，不等于已自动应用所有宏、include、参与文件及编译命令。
3. **实际导出边界**：真实工程完整HTML已生成；完整Excel遇超长证据单元格会拒绝，尚无分卷/附件方案。全量PDF未渲染，有限页数样本不替代大工程验收。
4. **界面和定位专项**：原生选择、VS Code最终窗口、浏览器运行中暂停/继续/取消和主动退出没有完整界面验收记录；配置是任务固定标签，不是跨配置筛选。最终新增界面未重验全部窄窗组合。
5. **部署与性能外推**：最终EXE本机结果见E18；另一台没有开发环境的Windows或干净虚拟机尚未验收。已记录时间不证明任意项目性能上限，完整依赖增量分析未实现。
6. **历史样例和专项覆盖**：旧AT-21不可直接换用当前SQS_312；隐藏/筛选/格式空白行与不连续小标题组合、任意重排标准完整导出链仍缺专门用例。

这些分别是具体产品差距、外部前提或尚未执行的专项验收，不能统称“仅缺外部材料”；第8节按性质说明。规则已登记、全部记录已返回、EXE启动和零确定违规均不替代需求验收或目标符合性。

## 6. 更新与复核约定

- 更新本表前创建当前文件副本。每次改状态须补充实际产物、运行标识、版本/指纹和验证边界；未执行的步骤继续写待验收。
- E08是旧598c记录，E15/E16分别是b916真实工程和服务规模的直接证据；后续仅报告器变化的限定等价关系见E19。不得混用运行指纹、伪造再次执行或把UI测试数量写成生产工程数量。
- 最终 EXE 的验收引用其构建 manifest 与文件 SHA-256。源码服务验收、打包自检、本机 EXE 流程、干净电脑部署是不同层次，分别记录。
- 原 SRS、旧标准、旧计划与历史报告保持原貌；本表描述差异，不以改旧文件消除尚未满足的要求。

## 7. 候选 EXE 的 CRLF 阻断与必要补测

### 7.1 已确认的失败及不能混用的证据

候选 016eb5d7 的 126 方法回归通过，13 项 EXE 基础流程检查也通过，但真实采集的 `sample.c` 使用 CRLF，`CFile.parse()` 将解析副本中的回车字符交给 pycparser，导致 `Illegal character '\r'`。8 条测试规则中 7 条 AST/类型规则受阻，只有 UTF-8 词法规则通过。任务状态 `completed` 只表示所选规则都返回了记录，**不表示这些检查实际完成了分析**。

该样例是工具验收专用代码，不是用户生产代码。原文件和冻结快照字节保持不变；问题位于工具的解析输入适配，而不是用户代码语法或目标工具链证据。

### 7.2 已实施的修复边界

取得继续修复授权后，先保存 `cmodel.py`、`fixes.py`、`checks_c.py` 副本，再修改新增 V1.0.0 源码。`CFile.parse()` 只在最终送入解析器的副本中，将成对 `CRLF` 改成“一个空格＋LF”。替换前后字符数相同，原文本、tokens、行列、片段、字节指纹与修复定位仍基于冻结原输入。修改前副本位于 `06_构建/V1.0.0_20261021/backups/engine/20261021_133416_782/`。

- 声明、结构、类型各一组合法/违规样例，共 6 组；处理后的 CRLF 与 LF 在 `ast_complete`、检测器 `complete`、诊断消息、行列、片段和限制上相同。
- 行注释、跨行块注释、字符串中的转义 `\\r\\n`、混合 LF/CRLF 可保持原本行为。
- 宏定义、注释、字符串中的反斜杠续行仍触发原 `phase_errors`，不得因这次适配绕过预处理/源码映射门禁。
- 字符串中的实际未转义换行仍解析失败。单独裸 CR 保持失败，不能用无差别换行替换或 `splitlines()` 后重新拼行的方式静默改变其语义。

上述边界已纳入 `tests/test_engine_newlines_performance.py` 的正式回归，随 E03 的 81 方法全部通过。适配只消除 CRLF 导致的无效阻断；未知目标类型、缺资料、partial 规则等原有门禁保持。直接检测器能根据 C 类型关系确定的结论，不应仅因未提供目标 ABI 而人为改成未知；依赖具体位宽的无符号回绕仍须目标证据。

### 7.3 回归证据与集成结果

| 层次 | 必须验证的内容 | 不可替代的边界 |
| --- | --- | --- |
| 原字节与实际快照 | 用受控临时文件的真实 `write_bytes` CRLF 输入走 `capture()`；前后原文件 SHA-256、`raw_base64`、冻结 `text` 都不改变；不得先用文本默认换行转换制造假 LF 样例 | 单独向解析器传手写 LF 字符串不覆盖此故障。 |
| 声明/结构 | SQS_009、SQS_207 或等价代表规则的合法/违规样例，CRLF 解析完整，诊断行列和片段与 LF 对照一致 | “返回 BLOCKED 记录”不能算此回归通过。 |
| 类型 | 在明确标记为测试夹具的有效类型模型下，SQS_128 等直接检测器自动子项实际完成，正反结果与 LF 相同；缺真实目标证据的父规则仍按原边界处理 | 当前类型父规则设计为 partial，不能为了测试通过强行要求整条 PASS_IN_SCOPE。 |
| 精确位置 | LF 与 CRLF 比较时允许 source_hash、原始绝对字符偏移等随输入不同；行号/列号、规则、诊断性质、消息保持一致；每个修复 span 必须准确切出各自原文本 | 不得删除所有定位字段后宣称等价。 |
| 交互与负例 | 普通注释、转义字符串、混合换行、无末尾换行；反斜杠续行与实际字符串换行继续受阻；裸 CR 不被静默改行 | 不扩大本次解析适配为未验证的完整预处理器。 |
| 集成与 EXE | 跑既有完整套件及新增 CRLF/性能测试，重新冻结指纹并构建 EXE；用 CRLF 真实文件再次验证代表规则和预期诊断，再验报告/历史/源保护 | 更新后的 smoke 必须断言实际检查子项及预期诊断，不能仅断言 HTTP 成功、任务 completed 或报告文件存在。 |

以上前五项已有E03源码回归证据，E20整体141项再次通过；E15/E16已完成真实工程和服务规模，E19说明后续报告器变化的等价范围。旧E10/E11/E12保持原状；最终EXE实际CRLF检查及报告视觉结果见E18。NFR-07与AT-24分别按本机便携交付和独立部署/规模范围判定，不因单元测试数量自动关闭。

### 7.4 性能修复与证据范围

`literal_spelling_fix()` 原来为每个数值重新扫描前缀 token。现将相同宏安全判据按文件惰性构建一次，以 token 的原始字符起点索引；嵌套调用、间接调用、指令行、异常多余右括号继续禁止不安全自动修复。测试通过实际迭代计数核实 1,000 次诊断只遍历一遍 token，并分别核对宏与普通括号的正反场景。`Outcome.add()` 对 C 源文件复用已建立的行列表，避免每条诊断重新拆分全部源码。

E13 使用原有 350,081 字节、10,001 物理行的万条样本；原字节前后相同。计时是当前主机、当前样本的一次纯引擎基准，不证明任意项目线性复杂度，也不证明界面、存储、导出或目标硬件满足实时要求。

## 8. 交付范围与剩余事项分类

### 8.1 仍有实际产品差距的范围

- **全规则自动判定**：118条native、221条partial、49条evidence是当前执行路线。partial仍含未实现或无法独立完成的判据；人工证据路线不能被“自动返回记录”替代。
- **完整工程语义与增量**：未自动追齐选择范围外依赖；构建声明选择不等于编译器预处理流/目标ABI已生效；尚未建立完整依赖增量分析。这些是能力范围，不能全部归咎于用户未提供材料。
- **大证据Excel输出**：实际全量工程触发32,767字符单元格上限而拒绝导出，尚无分卷/外部附件机制；完整HTML保留证据。此项不能写“所有格式全量导出已通过”。
- **进阶展示和定位**：任务配置标签不是跨配置过滤；函数/符号字段、完整宏定义/展开关联、复杂编码列定位并非所有规则都具备。累计展示已选范围，不能推导整库未选条款的逐章矩阵。
- **标准身份和补充内容**：陌生规则/语义变化保守保持未映射；更名/拆分/合并的完整人工身份关联、缺示例统一提示、补充示例版本流程仍按对应需求行保留限制。

### 8.2 需要外部材料或独立环境验证的范围

- TI目标编译器、ABI、实际构建宏/include/文件选择、目标下载与硬件/实时行为，不能由PC主机样例替代。
- 真实Git/SVN工作副本全状态组合、组织目录/接口/安全分析等受控材料及偏离批准真实性与适用范围；当前未知仍保持未知。
- 另一台未安装Python/开发环境的Windows或干净虚拟机、最低系统版本、字体及多电脑兼容矩阵仍需独立部署记录。本机收紧PATH的EXE检查不等同干净系统验证。

### 8.3 尚未执行的专项验收，不等同已知软件错误

原生选择对话框、VS Code最终窗口、浏览器运行中暂停/继续/停止与主动退出、最终界面全部窄窗组合、重排/隐藏/筛选工作簿复杂组合、全量PDF分页及同分析版本的再次完整工程重复运行，仍按各行边界保留。没有执行记录就不写通过，也不把缺测试本身断言为存在软件故障。EXE的鉴权退出API已实测退出码0，不与浏览器点击退出按钮混用。

本表结论按每项需求及其已验证范围成立。交付产物可供试用与审查，但不能据此将73项需求、388条规则或目标工程整体一并宣布符合。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\交付与验收说明_V1.0.0.md ==========
mtime=2026-10-21 14:11 size=7.6KB
# ECB 编码标准检查器 V1.0.0 交付与验收说明

日期：2026-10-21  
交付形式：Windows x64 单文件程序，双击后在默认浏览器打开本机界面。

本次完成可运行软件、全部现行规则的执行或审核入口、报告与本机验收。下面列出的实际产品边界和未验证环境仍然保留；本文件不声称原 SRS 的 73 项需求全部关闭，也不证明被检查工程整体合规。

## 1. 启动与交付文件

双击同目录的 **ECB_Checker.exe**。无需另装 Python、Node.js 或 WebView2；程序内置应用运行组件，日常检查在本机完成。默认数据目录是 **%LOCALAPPDATA%\ECBChecker**。退出使用界面中的“退出程序”，仅关闭网页不会结束后台服务。

- 程序：ECB_Checker.exe，**34,621,320 字节**（约 34.6 MB）。
- SHA-256：`3c03a5b107bfd051f8b90dbea3875299b4e9f7adbb645e29a9436a2ed93abe7b`。
- 最终引擎内容指纹：`607f8b3092625b7f8ced2603a8356fdb3a661173e4ad8630850ec2eec4e357d3`。
- 使用方法见《使用说明_V1.0.0.md》；逐项需求现状见《requirements_traceability.md》。
- 构建清单、依赖版本和第三方许可证随包保存。SHA256SUMS.txt 覆盖最终发布文件；清单自身不参与自身哈希。

发布目录：`E:/02_ECB/04_编码标准/03_编码标准检查器/07_发布/V1.0.0_20261021`。

## 2. 规则与已实现流程

现行标准 **388 条编号细则＝313 条 C＋75 条汇编**；329 条必须、59 条建议。全部规则保留编号、条文及来源，并有执行或证据审核路径。

| 当前实现路径 | 条数 | 能力含义 |
| --- | ---: | --- |
| 限定范围自动检查 | 118 | 条款前提满足后，可完成已声明的自动判据 |
| 部分自动检查 | 221 | 保留发现、候选、缺少条件与未完成子项 |
| 证据审核 | 49 | 需要条款对应材料和人工审查，不能自动当作通过 |

原设计 A181/B158/M49 分类另行保留，不能与当前实现能力混用。任务完成表示全部所选规则已返回记录，不等于所有子检查完成。

已实现目录/文件导入、冻结快照、规则树和组合方案、标准工作簿版本管理、真实任务执行、代码全文和定位、复核及偏离登记、完整工程修复/撤销副本、历史比较、分批累计、HTML/PDF/Excel 导出。VS Code 强调按钮位于代码区顶部，与全文、定位及处理按钮统一尺寸；首页重复导入入口已移除。

报告独立列出规则结论、执行状态、必须/建议统计和偏离摘要。人工状态不会覆盖原始机器诊断。旧任务、报告及版本保留。

## 3. 最终验证证据

下列路径均相对项目根目录 `03_编码标准检查器`。

| 层次 | 实际结果 | 证据 |
| --- | --- | --- |
| 最终源码回归 | **141/141 通过**，0 失败、0 错误、0 跳过；67.520 秒，前后均为最终 607f 指纹 | 05_测试/V1.0.0_20261021/release-regression-607f8b309262-final.json |
| 前端逻辑与浏览器 | **15/15 逻辑检查通过**；真实浏览器验证筛选、排序、累计、跨行关联、历史报告下载、来源及构建声明 | 04_源码/ECB_Checker_V1.0.0_20261021/tests/ui_final_checks.json、ui_acceptance.md |
| 最终 EXE | **18/18 通过**；中文/空格路径、隔离运行依赖、真实 CRLF 语义诊断、来源资源、锁/端口失败、三格式导出、正常退出 | 06_构建/V1.0.0_20261021/smoke/final_607f8b309262/smoke-results.json |
| PDF 视觉 | 最终 EXE 实际生成的 **9 页 PDF 全部逐页查看**；黑白、中文和表格可读；空白续表已修正 | 05_测试/V1.0.0_20261021/final-exe-pdf-visual/acceptance.json |
| 原件保全 | 真实工程 **646** 个输入、V0.5 **112** 个文件哈希均未变，V0.5 无增删 | 05_测试/V1.0.0_20261021/final-source-preservation.json |

EXE 语义验收要求代表自动子项实际完成，并在受控源码的真实行列产生预期诊断；不能仅靠“任务完成”或“报告文件存在”判通过。缺少目标模型时的部分完成状态仍保留。

## 4. 真实工程与性能

对 ECB_MIRROR 采集 **646 个输入＝108 个检查文件＋538 个上下文文件**。完整选择 388 条规则，142.433 秒返回全部记录：

- 规则结论：40 条发现确定违规、7 条限定范围满足、105 条待核实、236 条受阻。
- 执行状态：12 条完成必需子检查、359 条部分完成、17 条执行受阻。
- 诊断位置：**9,875** 个，其中 7,010 个确定诊断、2,865 个待核实候选。它们是工具输出，尚未逐项人工确认。
- 3 个非严格 UTF-8 文件保留原字节；版本工具未能确认工作副本状态，未标记为干净版本。

真实工程任务为 `run_20261021_134039_1d787727da`，证据位于 `05_测试/V1.0.0_20261021/real-project-fixed-release/acceptance.json`。其直接运行指纹为 b916；后续仅报告代码变化。最终等价对照确认采集、分析、规则和持久化输入均未改变，原证据没有改写为最终指纹实跑。

同一万条诊断样本的完整服务执行及保存为 **11.413 秒**，加导入确认为 **12.000 秒**。这是本机该样本一次实测，不包含浏览器绘制和报告导出，也不保证任意工程耗时。证据为 `service-scale-final/acceptance.json`；版本对照为 `final-report-change-equivalence.json`。

完整真实工程 HTML 为 **32,448,896 字节**，核对了 9,875 个详情和六段导航，保存于 `05_测试/V1.0.0_20261021/real-project-final-reports`。

## 5. 保留边界与后续验收

### 实际产品边界

- 388 条有入口，不等于 388 条全部自动可判定。外部证据、真实预处理上下文或目标模型缺失时，相关结论保持受限。
- 范围外依赖不会自动补齐；CCS Debug/Release 配置目前读取并冻结声明，不替代实际目标构建的宏、文件参与关系和 ABI 校准。
- 全量真实工程 Excel 因证据单元格超过 **32,767 字符**而被明确拒绝；软件没有截断内容，也尚无分卷或附件导出。完整证据可读上述 HTML。小型报告的 Excel 七张工作表已实际通过。
- 未生成并逐页查看包含全部 9,875 个诊断的巨大 PDF；PDF 的实际 EXE 验证范围是上述九页样例。
- 随原资料保留的 C10.19 工作簿中 SQS_192 等级为空，再导入时明确显示未映射，不自动修改原表。

### 尚未完成的环境与操作验证

- 独立、未安装开发环境的 Windows 电脑完整流程尚未执行；本机 EXE 已在清除 Python 环境变量、限制 PATH 的条件下验收。
- 原生目录/文件选择对话框、VS Code 最终窗口和浏览器运行中暂停/继续/停止尚未完成可视化端到端验收。直接路径导入、对应服务逻辑和正常退出已有各自测试记录。
- 本版 EXE 未签名。中文 PDF 使用目标 Windows 已安装字体，VS Code 定位需要本机安装 VS Code。
- TI C28x 实际编译、目标类型与配置校准、板上运行、时序和硬件验证未执行。

这些边界不应被解释为检查通过。旧失败候选及其证据保存在构建目录，不能替代本次最终发布文件。

## 6. 文件保全与维护

所有已有源码修改均先保存副本，原 V0.5、标准和生产工程未直接改写。修复与撤销均创建新工程副本。测试历史、快照、报告和备份属于证据，予以保留；临时空目录、字节码和可重建打包缓存已在收尾清理。

源码、测试、构建与发布分别位于 04、05、06、07 编号目录。软件升级前应先退出并备份用户数据目录。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\交付说明_V1.4.0.md ==========
mtime=2026-10-26 14:29 size=7.9KB
# NormCheck V1.4.0 交付说明

实施日期：2026-10-26。依据已确认的 R01–R08、F01–F13 实施方案与 R2 首页 / 复核设计。

## 📌 交付与验证边界

本次 21 项需求均已落实到独立 V1.4.0 源码；逐项位置如下。状态“已实现”表示代码与交付项已完成，不表示实际功能已经通过。

本轮仅进行源文件哈希、语法解析、静态接口 / 按钮 / 标识核对、逐次备份核对和独立打包。不运行 GUI、computer use、单元测试、真实工程检查或报告渲染。所有 A01–A35 功能与界面场景都标为“未执行，待用户验收”。

源码：`04_源码/NormCheck_V1.4.0_20261026`。发布：`07_发布/V1.4.0_20261026`。入口：发布目录内 `NormCheck.exe`。

证据：`05_测试/V1.4.0_20261026`（相对于检查器项目根目录）。其中包含基线记录、逐次修改前备份、修改日志、静态核对结果及失败修正记录。构建日志和依赖来源在 `06_构建/V1.4.0_20261026`。

## 🧩 逐项完成情况

| 编号 | 实施内容 | 主要源码位置 | 人工验收 |
|---|---|---|---|
| R01 | **已实现，待验收**：元数据受控发现；多工程身份 / 配置先选，范围随后单独确认；未选文件保留上下文。 | `app/storage.py:176` | A02–A07 |
| R02 | **已实现，待验收**：左侧工程与范围、右侧六行配置摘要；异常显式显示；配置修改进入草稿后保存核验。 | `app/web/app.js:71` | A01/A06/A34 |
| R03 | **已实现，待验收**：首页仅下一步；规则页核对实际所选编号；后端确认令牌绑定工程、快照、范围、配置、标准、材料及选择。 | `app/preparation.py:24` | A08/A09/A13 |
| R04 | **已实现，待验收**：树文本使用主题正文色，选中 / 悬停 / 焦点保留反馈。 | `app/web/workflow-v14.css:4` | A17/A34 |
| R05 | **已实现，待验收**：说明与操作区分行；输入和按钮同高，窄窗换行。 | `app/web/workflow-v14.css:5` | A17/A34 |
| R06 | **已实现，待验收**：帮助靠下；本地状态、版本、草稿入口与主题同处底部；中部独立滚动。 | `app/web/index.html:16` | A18/A34 |
| R07 | **已实现，待验收**：六按钮直接展示；确认问题仅在新草稿初始化默认句；其他动作必填；偏离字段与批量范围独立保留。 | `app/web/app.js:386` | A19–A23 |
| R08 | **已实现，待验收**：HTML / PDF 逐项正文与 Excel 当前意见页保留全部正式意见；长文续排；ZIP 保留事件历史。 | `app/reports.py:75` | A30/A31 |
| F01 | **已实现，待验收**：工程请求序号、快照 / 配置上下文、页面 / 弹窗序号与复核对象保护；延时搜索离页失效。 | `app/web/app.js:345` | A11/A12/A21 |
| F02 | **已实现，待验收**：版本化草稿原子保存；原复核版本与重试请求保留；草稿中心恢复；原生 X 与菜单同一保存策略，未知请求先核对。 | `app/drafts.py:16` | A06/A19/A21/A22/A31 |
| F03 | **已实现，待验收**：缺失、变化、无法核实编号分别列出；取消不应用；确认后保留当前路径配置或恢复方案，生成待确认记录。 | `app/preparation.py:180` | A10 |
| F04 | **已实现，待验收**：历史规则、能力、配置与材料只读；缺字段不取当前值；明确以原任务准备新检查。 | `app/web/app.js:400` | A24/A35 |
| F05 | **已实现，待验收**：承接原规则 / 文件范围及配置意图；重新采集核验、映射副本内路径；保留清单关联、原问题返回与比较入口。 | `app/preparation.py:118` | A25/A26 |
| F06 | **已实现，待验收**：轮询只更新任务摘要和新增提示；主动加载完整记录，保留队列筛选、批选、草稿、条目与滚动。 | `app/web/app.js:538` | A15/A16 |
| F07 | **已实现，待验收**：执行结束使用中性文案；执行状态中文化；规则级材料审核提示不替代证据、机器结论或整改验证。 | `app/web/app.js:196` | A20/A27/A28 |
| F08 | **已实现，待验收**：编号 / 标题 / 状态 / 章节筛选；合成未返回清单；统计直达对应列表，区分代码诊断与规则审核。 | `app/web/app.js:407` | A28/A29 |
| F09 | **已实现，待验收**：失败留在对应区域；提供重新采集、配置核对、复核刷新和原请求重试；保存期间新输入保留草稿。 | `app/web/app.js:394` | A06/A13/A21/A32 |
| F10 | **已实现，待验收**：暂停请求与工作线程确认分开；进度更新时间、已用时可见；无活动任务时低频健康检查；退出失败恢复窗口。 | `app/service.py:765` | A14 |
| F11 | **已实现，待验收**：中文配置摘要、逐项建议和当前意见；意见版本时点；主报告 / ZIP 同一冻结数据；目标目录失败仍登记内部文件。 | `app/service.py:998` | A30–A32 |
| F12 | **已实现，待验收**：名称 / 配置 / 版本 / 时间 / 标识；路径展开复制；工程、状态、时间、关键词筛选及清除；重采集保留父子关系。 | `app/web/app.js:406` | A33/A35 |
| F13 | **已实现，待验收**：代码异步只更新代码卡；复核焦点 / 滚动恢复；模态框单一主滚动；六动作和操作行响应式换行。 | `app/web/workflow-v14.css:10` | A12/A16/A34 |

## 🔒 保留与独立性

先将 V1.3 源码与 `04_核对记录.json` 中 123 个文件逐项核对，再完整复制为 V1.4。每次修改已有源码前都保存旧内容，并登记前后 SHA-256。V1.3 源码、发布包、运行记录保持原目录；交付时再核对受保护文件。

新版默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.4`。不自动迁移旧任务、草稿或确认状态。旧任务仍用保留的 V1.3 查看。规则编号、正文、来源、规则执行合同和检测算法保留；引擎文件只更新版本元数据，范围 / 配置 / 交互及报告改动在映射中列出。比较条件保持原严格判定，不把未检查或范围外问题算作消失。

## 🧭 操作顺序

1. 选择实际工程根目录，先核对工程身份和构建配置；独立文件使用专门入口。
2. 在“完整配置”中保存核验并确认，再选择代码诊断范围。未选源码、头文件和必要元数据仍作为上下文保存。
3. 首页只进入“选择规则”。规则页确认实际所选编号、限制和材料后启动任务。
4. 在复核页填写人员，使用六个动作填写并正式保存意见。关闭弹窗保留草稿；侧栏“本地草稿”可恢复。导出仅包含正式意见。
5. 历史配置与材料只读。准备新检查或副本复查时承接意图，重新确认配置、范围与规则并补充本次证据。
6. 结果页可按状态、章节和关键词筛选，导出 HTML / PDF / Excel 主报告与同次 ZIP。旧报告不会随新意见自动更新。

## 🧪 待您实际验收

无已知主动省略的 R/F 实施项。实际窗口交互、请求时序、原生 X 与断连恢复、真实工程工具链、修复副本复查、报告中文字体 / 跨页 / 长意见以及 800×560 与缩放组合，均未实际执行。请使用同目录《用户验收清单_V1.4.0.md》逐项记录，不以打包成功替代这些结果。

完整意见会使 PDF 页数、Excel 大文本续页和 ZIP 体积增加。UI 草稿为本机副本，不自动纳入正式意见，也不自动归档意见中引用的外部附件。链接资源与外部依赖存在不能自动解析的情况时会记录原因，不能据此宣布目标配置或软件整体符合。

## ↩️ 回退与问题记录

如新版验收出现问题，关闭 V1.4 后直接运行保留的 V1.3 发布包。不要把新版目录覆盖到旧版，也不要把新版数据复制到旧数据目录。保留新版任务、草稿、日志和导出记录用于定位。

反馈时记录任务 ID、工程 / 快照、操作步骤、预期与实际、错误文字、版本及证据路径。静态检查与打包校验结果见发布目录的 `静态核对摘要.json` 和 `BUILD_INFO.json`。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\交付说明_V1.5.0.md ==========
mtime=2026-11-12 13:56 size=8.1KB
# NormCheck V1.5.0 交付说明

实施期间 2026-11-06 至 2026-11-12。基线 V1.4.0，在 V1.4 源码的完整副本上实施；V1.4 的源码、构建、发布和测试目录一个字节都没有改动。

## 📌 产品定位与结论边界

**本工具用于辅助人工审查，不作为审定证据；结论由人工复核签字。**

工具给出的每个状态只对“本次范围、本次配置、本次规则”有效：
- “发现问题”需要人工复核确认；“待人工核实”不是违规结论；
- “限定范围满足”只表示在报告写明的范围内没有发现问题，不是“合格”；
- “受阻”表示缺少前提，不能把没有发现当成满足；
- 工具不能替代目标硬件验证、目标编译链接或组织规定的审批。

## 🧩 V1.5 做了什么（逐项）

“验证”列只写实际做过的：**自动测试** = 有单元/逻辑测试且本轮运行通过；**普查** = 在 ECB 工程（Debug）上跑 388 条规则对比；**浏览器** = 真实浏览器端到端走查；**待人工验收** = 需要用户操作。

| 系列 | 内容（通俗说明） | 位置 | 验证 |
|---|---|---|---|
| T1 | 修复 V1.4 遗留的测试（在新环境里 226 项中有 92 项出错），建立可信测试基线 | `tests/` | 自动测试 |
| R1 | 后端精简重构，行为不变（与 V1.4 普查逐条对比零差异） | `app/*.py` | 自动测试 + 普查零差异 |
| E4 | 识别 TI 编译器专用写法（`__attribute__`、`va_arg` 等），不再因此整文件语法失败 | `app/detectors/cmodel.py` | 自动测试 + 普查 |
| E2 | 注释里无害的三字符序列、预处理行的续行符不再导致受阻；真正有风险的仍受阻 | `app/detectors/cmodel.py` | 自动测试 |
| E1 | 宏展开：只把“受影响的那一行”降为待人工核实，其余位置照常判定；语句形状类规则对宏体新增结构的行降为候选 | `app/engine.py`、`app/detectors/layout_macro.py` | 自动测试 + 普查 + 抽样 |
| E3 | 受阻原因分类与排行，报告增加“受阻原因排行”；头文件无翻译单元时给出看得懂的原因 | `app/workflow.py`、`app/reports.py` | 自动测试 |
| W1 | 前端脚本整理排版，不改行为（语法树等价校验） | `app/web/app.js` | AST 等价 |
| F1 | 修正 SQS_165 误报（484 条，根因修复）、SQS_068/069 把注释当空格的误报、注释行被当成宏展开行；审计 1763 处“候选升确定” | `checks_advanced.py`、`checks_structure.py`、`cmodel.py` | 自动测试 + 抽样审计 |
| F2 | 报告下载越出受控目录返回 403（原为 400） | `app/repairs.py` | 自动测试 |
| F3 | SQS_162 位域：判据不变，统计分布（577 条全在 DSP2833x 头文件） | 记录文档 | 普查 |
| F4 | 列出没有被任何源文件包含的头文件，由用户在范围确认里决定（后升级为三选一，见 G2） | `app/orphans.py`、`app/preparation.py` | 自动测试 + 浏览器 |
| C1 | 旧路径“按根路径整体迁移”（含预览）；缺头文件的报错改为中文；开始前缺目录提醒并可“仍然开始”（写入任务记录） | `app/configuration.py`、`app/service.py`、`app/web/app.js` | 自动测试 + 浏览器 |
| C2 | 首次导入未选配置时显示“工程声明的平台”，不称“独立源码”，不自动选 Debug/Release | 同上 | 自动测试 + 浏览器 |
| G1 | 修复“跨翻译单元展开不一致”误阻断：编译器在嵌套带保护头文件里输出的空行数不同，被误当成代码不同；改为比较（原行号，非空行文本），真实差异仍阻断 | `app/detectors/cmodel.py` | 自动测试（含真实编译器）+ 普查 |
| G2 | 未参与构建的头文件新增“仅文本检查”：文本类规则照常检查，语法类规则记“未检查”（不算通过也不阻断）；报告和规则说明写明；SQS_162 对别名位域加说明句 | `engine.py`、`preparation.py`、`reports.py`、`checks_structure.py` | 自动测试 + 普查 + 浏览器 |
| G3 | 真实浏览器走查缺陷：孤立头文件行样式、迁移按钮核验后永远禁用、路径修复入口、数据目录过长时报真实原因、无效路径 400、声明平台文字重复 | `app/web/`、`app/service.py`、`app/configuration.py` | 自动测试 + 浏览器 |
| P5 | 版本号 1.5.0、默认数据目录 v1.5、V1.4 数据目录只读保护、打包 | `launcher.py`、`build.py`、`app/legacy_data.py` 等 | 自动测试 + 打包版冒烟 |

未做（留给后续版本）：审查页“不确定位置”面板、结果页宏展开卡片、Excel 子表（E1/E3 的前端部分）；首页对“仅文本检查头文件”的提示；SQS_059/060 仍受阻；未参与构建头文件的语法类检查（待将来需要时再升版，做编译类检查）。

## 📊 ECB 工程普查结果（Debug，388 条规则）

| 阶段 | 发现问题 | 待人工核实 | 受阻 | 限定范围满足 |
|---|---:|---:|---:|---:|
| V1.4（基线） | 100 | 105 | 176 | 7 |
| V1.5 完整检查（孤立头文件不处理） | 104 | 105 | 160 | 19 |
| **V1.5 默认（14 个孤立头文件仅文本检查）** | **104** | **177** | **50** | **57** |

“限定范围满足”57 条中有 38 条是新增，它们的范围是 89 个已做语法检查的文件，不含 14 个仅文本检查的头文件。新增判定没有产生新的“发现问题”；这 14 个文件里文本类规则的 4466 条发现全部保留。打包版冒烟验证的实际数字见测试记录 `05_测试/V1.5.0_20261106/P5_打包与冒烟记录.md`。

## ⚠️ 已知限制

1. **14 个未参与构建的头文件只做文本类检查**（语法类规则未检查）；这些头文件一旦被构建包含，下次检查自动按完整检查处理。
2. **SQS_162 严格读法**：`Uint16` 等别名不算显式 `unsigned int`；发现信息带固定说明；是否豁免由人工判断。
3. **“空成立”的“限定范围满足”**只表示范围内没有这类构造，不表示做过相应验证。
4. **数据目录路径长度**：目标数据模型探测和草稿文件在数据目录下建立较长的路径，用 `--data-dir` 指定时请选短路径（约 140 字符以内）；默认位置 `%LOCALAPPDATA%/NormCheck/v1.5` 没有问题。
5. **报告体积与耗时**：ECB 规模约 HTML 50 MB + `report-data.json` 440 MB，导出约 2 分钟。
6. SQS_272 只看声明里的 void 指针，不看 `(void *)` 强制转换；SQS_248 只报旧式标识符表定义，空括号定义归 SQS_252；SQS_193 的宏体重复发现尚未按宏合并展示；只含 `#define` 的头文件有可能被误报为“未被任何 .c 包含”。这些都是规则判据或工具边缘问题，没有在本版改变。
7. V1.4 的两个遗留前端测试（`ui_v11_logic`、`ui_v12_logic`）仍在原断言处失败，是 V1.4 就存在的过期用例，不影响程序运行。

## 🔒 保留与独立性

- 规则编号、条文、等级、来源、`rule_hash` 以及 `app/data/` 冻结文件（`rules.json`、`standard.json`、`execution_contracts.json`、`provenance.json`、`excel-baseline.json`）与 V1.4 逐字节相同。
- 默认数据目录 `%LOCALAPPDATA%/NormCheck/v1.5`。V1.2、V1.3、V1.4 的数据目录只读保护：指向它们会被拒绝，不会写入、迁移或改写。
- `engine_version` 为 1.5.0：比较 V1.4 与 V1.5 的任务时会提示引擎版本不同；V1.4 保存的任务不能在 V1.5 里续跑。
- 修改前备份与逐文件 SHA-256 日志在 `05_测试/V1.5.0_20261106/source_edit_journal.jsonl` 和 `source_edit_backups/`。

## ↩️ 回退

V1.5 验收不通过时，关闭 V1.5，直接使用保留的 `07_发布/V1.4.0_20261026/NormCheck.exe`；V1.4 数据目录从未被 V1.5 触碰，可继续使用。不要把 V1.5 的数据复制到 V1.4 目录。

## 🧭 操作顺序

1. 选择工程根目录；2. 在“完整配置”选择构建配置，必要时迁移旧路径，确认配置；3. 选择代码范围（含未参与构建头文件的处理）；4. 选择并确认规则；5. 开始检查（缺包含目录会提醒）；6. 复核；7. 导出报告。详见《使用说明_V1.5.0.md》。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\交付说明_V1.6.0.md ==========
mtime=2026-11-19 14:35 size=11.2KB
# NormCheck V1.6.0 交付说明

实施日期：2026-11-18 至 2026-11-19。基线为 V1.5.0（`NormCheck_V1.5.0_20261106`），在独立源码副本 `04_源码/NormCheck_V1.6.0_20261118` 上分 P0、P1a、P1b、P2、P3 五阶段完成实施与独立核验；V1.4.0、V1.5.0 全目录（源码、测试、构建、发布）与用户既有数据目录零改动。

## 📌 产品定位与结论边界

**本工具用于辅助人工审查，不作为审定证据；结论由人工复核签字。**

- “发现问题”需人工复核确认；“待人工核实”不是违规结论；
- “限定范围满足”只表示在报告写明的范围、配置和前提下未发现问题，不是“合格”；
- “受阻”表示缺少前提或外部证据，没有发现不代表满足；
- 工具不能替代目标硬件验证、目标编译链接或组织规定的审批流程。

## 🧩 V1.6.0 全部变更总览（P0 – P3）

| 阶段 | 核心变更内容 | 涉及模块 | 验证方式 |
|---|---|---|---|
| **P0：底座加固、报告瘦身与安全边界** | ① 修复 `SQS_378` 单选/仅汇编崩溃；② 修复 `legacy_data.py` 当当前版目录 `runs/` 放入旧任务文件时被误锁死，并新增 `Service.compare(external_run_paths=...)` 只读外部对比（U15）；③ `ti_hardware_extensions` 按 `(file, line, spelling)` 去重并移至任务级 `analysis_configuration`（各规则仅留轻量摘要），`blocker.scope` 轻量摘要；④ 消除重复 `deepcopy`/`build_model` 与冗余 440 MB `report-data.json` 落盘，第八节仅渲染已提交正式复核意见，第二节补入缺失包含目录确认与告警；⑤ `Store._run_cache` 改为上限 3 的 LRU、启动轻扫 `peek_run_status`、`control` 增量日志写入、缩短草稿/临时/探测路径并对齐余量、桌面关闭超时/异常兜底、CLI 错误弹窗；⑥ `GET` query token 仅限 `/api/download`，校验 `editor_path` 为本机已存在 `.exe` 并拒 UNC 与系统命令宿主，`_contained` 规范化并拒绝通配符（403） | `engine.py`、`legacy_data.py`、`service.py`、`workflow.py`、`reports.py`、`storage.py`、`drafts.py`、`configuration.py`、`desktop.py`、`server.py`、`repairs.py`、`launcher.py` | 自动测试（390/390）+ ECB Debug 普查与 G2 基线 388/388 规则 0 差异 + 三格式导出实测 |
| **P1a：G2/E1/E2/E4/F1/F4/G1 边界修复** | ① G2 补齐 `STRUCTURAL_TEXT_B` 14 条、`SQS_378`、`SQS_108` 的 `unchecked_files`，解除 `SQS_067–069` 误降级，清除旧 `scope_mode="text_only"` 并纳入 `source_hash`/`scope_hash`；② F4 剥离块注释、仅以 `.c` 作包含根、补入 `.inc`；③ E2 修复配置模式 `phase_errors`/`lex_errors` 拦截、阻断 `#define ... // note \`、落盘 `phase_notes`；④ E4 修复 `__va_argref` 跳过括号内 token 并将受桩化影响的 `SEMANTIC_AST_RULES` 保守发射 `uncertain_locations`（消除 10 条虚假 `PASS_IN_SCOPE`）；⑤ G1 空展开头文件跨单元签名比对；⑥ E1/F1 区分 `#if 0` 分支、限制 `SQS_059/060/062/064/066` 行界、解除 `SQS_063–066` 宏展开误阻断、修复 `SQS_165` `bool`/K&R 边界及 `SQS_068/069` 行内注释与 `for (;;)` 死结 | `engine.py`、`orphans.py`、`preparation.py`、`storage.py`、`cmodel.py`、`layout_macro.py`、`checks_structure.py`、`checks_partial.py`、`checks_advanced.py` | 自动测试（412/412）+ ECB Debug 普查逐条源码抽查 + 47 条 `PASS_IN_SCOPE` 零虚假通过核查 |
| **P1b：核心检测器根因修复** | ① `resolve_decl` 改用翻译单元序 `f.node_order` 替代行号比较（消除跨头文件原型/全局变量误受阻与漏检，波及 `SQS_181/189/245/256/265/269` 等）；② `checks_types.py` `enum_source_type` 消除 `SQS_187/255/262` 对自身枚举常量误报且无回归；③ TI 汇编第 1 列 `*` 注释识别（消除 `SQS_349/361/321` 等误报与误受阻）；④ `SQS_182` 排除 `sizeof`/取地址/数组退化传参误报并补齐初始化读漏检；⑤ `SQS_090/092` 改为紧邻前置注释判定（排除多行 `typedef struct` 误报，检出真实缺注释定义）；⑥ `f.directives` 剥离注释（消解 `SQS_106/197` 250+ 处误阻）、`SQS_234` 支持 `case: { ... break; }`、`preprocess_cache` 避免字符串/注释误触发失效、`rename.py` 编码容错与作用域冲突修正 | `checks_structure.py`、`checks_c.py`、`checks_types.py`、`checks_asm.py`、`checks_partial.py`、`cmodel.py`、`preprocess_cache.py`、`rename.py` | 自动测试 + ECB Debug & Release 双配置全量普查逐条核对 + 47 条 `PASS_IN_SCOPE` 零虚假通过核查 |
| **P2：首页与退出改版 + 前端闭环 + 技术债清理** | ① 合并 `app.js` 重复全局 `change`/`input` 监听器、清除 `ACTIONS` 5 个重复死键、修复 `readConfigurationOverrides()` 回改即清脏；② 落地 10-29 首页简化（`H01–H11` 五步流程条、单一选择工程入口、紧凑配置卡、原生 `选择代码 ▾`、只读修订展示、已保存工程移至任务页、底部单一主按钮）与简洁退出（`E01–E06`/`U11` 无编辑静默退出、双按钮保存/不保存回滚、运行中任务独立提示、`/api/close-cancelled` 复位）；③ 补齐 E1 复核页“不确定位置列表”与行号定位高亮、E3 结果页“受阻原因排行”与一键筛选、G2 首页/范围列提示、U15 任务页外部历史任务只读对比；④ 迁移并全部修复 7 套 Node 前端单测（135/135 零失败） | `native_dialogs.py`、`desktop.py`、`server.py`、`preparation.py`、`app.js`、`workflow-v14.css`、`tests/ui*.test.js` | Node 前端单测（135/135）+ Python 单测 + 无头 Edge `1440×900` & `800×560` 日夜双主题 15 组视口走查 |
| **P3：全树升版 V1.6.0 + 合规/文档修复 + 独立构建与真包验收** | ① 全树版本常量、HTTP 头、窗口标题、AppUserModelID、数据目录 `v1.6`、`v1.5` 纳入只读保护、`version_info.txt`、`windows.manifest`（`1.3.0.0` → `1.6.0.0`）升级；② 修复 `build.py` 漏收 `JetBrainsMono-OFL.txt` 字体许可证、修复发布包 `prerequisites/运行库安装说明.md` 陈旧 `ECB Checker 1.1`/`ECB_Checker.exe` 文案、更新 `BUILD_INFO.json` `validation_status` 与全套 V1.6.0 交付文档（修复《使用说明》Debug 矛盾与 `docs/packaging.md` 断链）；③ 独立构建 `07_发布/V1.6.0_20261118` 并执行打包版全项自检、冒烟与 `ECB_MIRROR` 三格式端到端导出验证 | 全树版本点、`build.py`、`packaging/*`、`docs/*`、`使用说明_V1.6.0.md`、`tests/test_release_v16.py` | 全量 Python + Node 单测 100% 通过 + `SHA256SUMS.txt` 全校验 + 打包 EXE 自检/探针/19 项冒烟 + ECB 三格式实测 |

## 📊 ECB_MIRROR 工程普查结果演进（388 条规则）

基准工程：`E:\02_ECB\00-ECB\01-软件代码\ECB_MIRROR`（TI C2000 `TMS320F28335`，14 个未参与构建头文件采用默认 `text_only`）。

| 版本 / 阶段 | 配置 | 发现问题 (`VIOLATION`) | 待人工核实 (`NEEDS_REVIEW`) | 限定范围满足 (`PASS_IN_SCOPE`) | 受阻 (`BLOCKED`) | 发现总数 (`issues`) |
|---|---|---:|---:|---:|---:|---:|
| V1.4.0 基线 | Debug | 100 | 105 | 7 | 176 | — |
| V1.5.0 G2 默认 | Debug | 104 | 177 | 57 | 50 | 26,915 |
| V1.6.0 P0（瘦身等价基线） | Debug | 104 | 177 | 57 | 50 | 26,915 |
| V1.6.0 P1a（边界与 E4 桩化） | Debug | 104 | 187 | 47 | 50 | 26,281 |
| **V1.6.0 最终（P1b 审定引擎）** | **Debug & Release** | **104** | **186** | **47** | **51** | **26,143** |

关键变化说明：
- `PASS_IN_SCOPE` 由 57 变为 **47**：P1a 消除了 10 条因 `va_arg`/`__va_argref` 桩化引起的虚假通过；全部 47 条经程序化核验 `missing_prerequisites == []` 且 `uncertain_locations == []`，零虚假通过。
- 发现总数由 26,915 净降至 **26,143**（`-772`）：其中 P1a 去噪 `-634`（`SQS_059/062/064/069`），P1b 净降 `-138`（`-260` 误报消噪含 `SQS_181/182/234/245/349/361/321`，同时补齐 `+122` 原漏检真实违规含 `SQS_090/092/265/269`）。
- `BLOCKED` 由 50 变为 **51**（`+1`）：`SQS_349` 消除 5 条第 1 列 `*` 分隔线误报后，因存在未入通用助记符的 `MOVZ` 与缺 `asm_profile` 保守转为 `BLOCKED`；同时 `SQS_063/064/065/108` 误阻归零，`SQS_197` 误阻下降 250 处，`SQS_256` 误阻下降 34 处。

## 🚀 存储瘦身与三格式导出实测对比（ECB_MIRROR 全量任务）

| 产物 / 指标 | V1.5.0 审核基线 | V1.6.0 实测（P0 基线） | 变化说明 |
|---|---:|---:|---|
| `run_*.json` | 263.09 MiB (`275,873,552` B) | **80.01 MiB** (`83,896,677` B) | **-69.59%**（`ti_hardware_extensions` 去重至 171 项存 1 份于任务级） |
| `exports/<id>/report-data.json` | 416.50 MiB (`436,730,486` B) | **已取消（0 B）** | 同份冻结原始记录存于同目录 `NormCheck_Evidence_<export_id>.zip` 的 `records/run.json` |
| 证据包 `NormCheck_Evidence_*.zip` | ~21.5 MiB | **12.76 MiB** (`13,374,749` B) | 1,255 个条目（含 `records/run.json`、`records/report-model.json`、`ledgers/*.tsv`） |
| **HTML 主报告** | ~50 MiB（约 120s） | **16.38 MiB**（**16.4s**） | 保留 11 个目录锚点与折叠台账；第八节仅渲染已提交正式复核意见 |
| **PDF 主报告** | 潜在 ~40.7 万段落卡死隐患 | **379.20 KiB**（49 页，**18.8s**） | `pypdf` 实测可读，彻底消除卡死/OOM 隐患 |
| **XLSX 主报告** | 11 页签（含超大 `当前意见`） | **2.25 MiB**（12 页签，**32.9s**） | 11 张基础页签 + `长文续页` |

打包版 `NormCheck.exe` 的最终构建哈希、自检/冒烟与端到端实测记录见 `05_测试/V1.6.0_20261118/P3_打包与交付验收记录.md`。

## ⚠️ 已知限制

1. **未参与构建的头文件（ECB 共 14 个）默认仅做文本类检查**：需要语法树的规则记为“未检查（不是通过）”；一旦这些头文件被构建包含，下次检查自动按完整检查处理。
2. **SQS_162 位域类型保持严格读法**：`Uint16` 等 typedef 别名不算显式 `unsigned int`，发现信息附固定说明，是否豁免由人工判断。
3. **自定义 `--data-dir` 长度建议**：建议控制在 **125 字符以内**（超出时启动日志给出告警）；默认目录 `%LOCALAPPDATA%/NormCheck/v1.6` 不受影响。
4. **未作代码签名**：发布包 `NormCheck.exe` 为 `code_signed: false`，离线依赖包（WebView2/.NET 4.8）保留 Microsoft 官方有效签名与校验记录。
5. **待用户本机验收项**：实际业务工程桌面窗口交互、本地打印/查看器下的 PDF/Excel 版式与最终人工签字审批流程需由用户在目标办公机完成。

## 🔒 冻结与独立性保证

- `app/data/` 5 个冻结规则库 JSON（`rules.json`、`standard.json`、`execution_contracts.json`、`provenance.json`、`excel-baseline.json`）与 V1.4.0 / V1.5.0 逐字节一致。
- 默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.6`；`v1.2`、`v1.3`、`v1.4`、`v1.5` 及 `ECBChecker` 目录均受只读保护。
- 全量改前备份与逐次 SHA-256 修改日志保存在 `05_测试/V1.6.0_20261118/source_edit_backups/` 与 `source_edit_journal.jsonl`。

## ↩️ 回退方案

若 V1.6.0 验收不通过，关闭 V1.6.0 后直接使用保留的 `07_发布/V1.5.0_20261106/NormCheck.exe`；V1.5.0 源码、发布包与数据目录从未被触碰，可立即无缝继续使用。切勿将 V1.6.0 数据复制到旧版目录。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\交付说明_V1.7.0.md ==========
mtime=2026-11-20 11:56 size=8.1KB
# NormCheck V1.7.0 交付说明

实施日期：2026-11-20。基线为 V1.6.0（`NormCheck_V1.6.0_20261118`），在独立源码副本 `04_源码/NormCheck_V1.7.0_20261120` 上分 Wave 1（交互减负架构与后端/前端实施）、Wave 2（无头 Edge CDP 全链路实机走查与边界修复）、Wave 3（全树升版 V1.7.0、文档更新、独立构建打包与真包验收）三阶段完成实施与独立核验；V1.4.0、V1.5.0、V1.6.0 全目录（源码、测试、构建、发布）与用户既有数据目录零改动。

## 📌 产品定位与结论边界

**本工具用于辅助人工审查，不作为审定证据；结论由人工复核签字。**

- “发现问题”需人工复核确认；“待人工核实”不是违规结论；
- “限定范围满足”只表示在报告写明的范围、配置和前提下未发现问题，不是“合格”；
- “受阻”表示缺少前提或外部证据，没有发现不代表满足；
- 工具不能替代目标硬件验证、目标编译链接或组织规定的审批流程。

## 🧩 V1.7.0 全部变更总览（Wave 1 – Wave 3）

| 阶段 | 核心变更内容 | 涉及模块 | 验证方式 |
|---|---|---|---|
| **Wave 1：全流程交互减负架构与实现** | ① **后端减负能力**：`storage.py` 新增持久化 `default_reviewer`；`preparation.py` + `service.py` + `server.py` 新增 `confirm_project(auto_default_scope=True)` 自动全工程默认范围与孤立头保守预绑 `text_only`、`start_run(auto_confirm_selection=True)` 同构生成 `selection_confirmation` 令牌实现 0 弹窗直启、差异感知一键复查 `POST /api/rechecks/quick`、以及 `POST /api/review-session` 会话与默认复核人记忆；② **前端减负工作台**：移除左下角冗余状态盒与草稿按钮（移至页脚与“软件概览”）、全站工作区顶部常驻可点五步条（`.nc-flow`）、首页配置卡就地“确认此配置”与“一键迁移 N 项路径并确认”、孤立头批量策略弹窗（全部仅文本 / 排除 / 完整）、规则页默认全选 388 + 5 预设胶囊 + 视图筛选与勾选解耦 + 左树多章累加 + 0 弹窗直启、结果总览 0 门卫窗 + 页顶琥珀审计横幅、复核页三栏同框 + 单行顶栏记忆复核人 + 右侧内联处置 + `J/K/C/F/U/D/V` 快捷键 + `Shift+Click` 连选 + 关联宏/头文件根因聚合 + 通俗工程文案 | `storage.py`、`preparation.py`、`service.py`、`server.py`、`app/web/index.html`、`app/web/workflow-v14.css`、`app/web/app.js`、`tests/test_v17_workflow.py`、`tests/ui_v17_ux.test.js` | Python + Node 自动化回归 + Wave 1 独立核验 |
| **Wave 2：无头 Edge CDP 全链路实机走查与边界修复** | ① 完成 `ECB_MIRROR` 全链路 15 组视口走查（`1440×900` 日间/黑夜、`800×560` 小窗，0 console error、0 page exception、全视口无横向溢出）；② CSS 修复：加宽 `.review-topbar-reviewer input`（`170px → 204px`）消除复核人占位符截断；③ 边界逻辑修复：`quick_recheck` 在同一工程切换构建配置后回头复查旧任务时，比对 `old_project["configuration_hash"] == old_config_hash`，不一致时回退读取历史任务冻结 `run["options"]`（防止误报 `config_changed = True`），新增对应单测覆盖 | `app/web/workflow-v14.css`、`app/preparation.py`、`tests/test_v17_workflow.py` | 15 张实机截图逐张目视审查 + 全量自动化测试 |
| **Wave 3：全树升版 V1.7.0、文档更新与独立打包真包验收** | ① 全树升级版本号 `1.7.0` / `v1.7`、HTTP `Server: NormCheck/1.7`、窗口标题 `NormCheck 编码标准检查器 1.7`、AppUserModelID `NormCheck.Desktop.V1.7`、`version_info.txt`（`1,7,0,0`）、`windows.manifest`（`1.7.0.0`）、`build.py`（`LOCAL_DEPENDENCY_SOURCE` 指向 `06_构建/V1.6.0_20261118`）；② `app/legacy_data.py` 将 `"1.6.0"` 与 `NormCheck/v1.6`（`normcheck-v1.6`）纳入旧版只读保护，同时确保 `1.7.0` 目录含旧 `run_*.json` 正常共存；③ 更新全套 V1.7.0 文档、迁移 `test_release_v17.py` 与 `packaging` 单测，独立构建 `07_发布/V1.7.0_20261120/NormCheck.exe` 并完成全项自检、桌面探针、19 项冒烟与 `ECB_MIRROR` 端到端实测 | 全树版本点、`legacy_data.py`、`build.py`、`packaging/*`、`docs/*`、`使用说明_V1.7.0.md`、`tests/test_release_v17.py` | 全量 Python + Node 单测 + `SHA256SUMS.txt` 全校验 + 打包 EXE 自检/探针/冒烟 + ECB 端到端实测 |

## 📉 V1.6.0 vs V1.7.0 实测交互减负定量对比（`ECB_MIRROR`）

依据 Wave 2 无头 Edge CDP 实机走查实测记录（见 `05_测试/V1.7.0_20261120/Wave2_实机走查与减负验证报告.md`）：

| 高频用户路径 | V1.6.0 基线（点击 / 网页弹窗 / 必打对勾） | V1.7.0 实测（点击 / 网页弹窗 / 必打对勾） | 减负幅度 |
|---|---|---|---|
| **首次导入 `ECB_MIRROR` → Debug 全工程 → 跑起检查** | 14 次（典型 18 次）/ 3 个弹窗 / 2 个对勾 | **5 次** / **0 个**弹窗 / **0 个**对勾 | 点击减少 **64.3%–72.2%** |
| **首页 Release 一键迁移路径并确认** | 10 次（典型 12 次）/ 2 个弹窗 / 2 个对勾 | **2 次** / **0 个**弹窗 / **0 个**对勾 | 点击减少 **80.0%–83.3%** |
| **日常迭代一键复查（`🔄 重新采集并一键复查`）** | 14 次（典型 16+ 次）/ 5 个弹窗 / 2 个对勾 | **1 次** / **0 个**弹窗 / **0 个**对勾 | 点击减少 **92.9%+** |
| **进入结果总览** | 1 个门卫拦截弹窗 | **0 弹窗**直进（页顶琥珀审计横幅） | 门卫弹窗 **-100%** |
| **问题复核单条确认与误报（以 100 条计）** | 200+ 次操作 / 101 个弹窗（遮挡源码） | **~100 次**操作 / **0 个**弹窗（`C`/`F` 右侧内联处置 + `Shift+Click` + 根因聚合） | 弹窗 **-100%**，首屏三栏同框 |

## 🔒 冻结规则库与 ECB_MIRROR 388 规则基线不变

- `app/data/*.json`（5 个规则库与契约 JSON）与 `app/detectors/*`（15 个检测器模块）与 **V1.6.0 逐字节一致（SHA-256 0 差异）**。
- `app/engine.py` 仅将 `engine_version` 由 `"1.6.0"` 升至 `"1.7.0"`，未改动任何检测规则、阈值或判定逻辑。
- `ECB_MIRROR`（TI C2000 `TMS320F28335`，108 个受检源码 + 538 个工程上下文，14 个未参与构建头文件采用默认 `text_only`）全量 388 规则普查结论保持 V1.6.0 审定基线：**104 发现问题（`VIOLATION`）/ 186 待人工核实（`NEEDS_REVIEW`）/ 47 限定范围满足（`PASS_IN_SCOPE`）/ 51 受阻（`BLOCKED`），发现总数 26,143**。

打包版 `NormCheck.exe` 的最终构建哈希、自检/探针/冒烟与端到端实测记录见 `05_测试/V1.7.0_20261120/Wave3_打包与交付验收记录.md`。

## ⚠️ 已知限制

1. **未参与构建的头文件（ECB 共 14 个）默认仅做文本类检查**：需要语法树的规则记为“未检查（不是通过）”；一旦这些头文件被构建包含，下次检查自动按完整检查处理。
2. **SQS_162 位域类型保持严格读法**：`Uint16` 等 typedef 别名不算显式 `unsigned int`，发现信息附固定说明，是否豁免由人工判断。
3. **自定义 `--data-dir` 长度建议**：建议控制在 **125 字符以内**（超出时启动日志给出告警）；默认目录 `%LOCALAPPDATA%/NormCheck/v1.7` 不受影响。
4. **未作代码签名**：发布包 `NormCheck.exe` 为 `code_signed: false`，离线依赖包（WebView2/.NET 4.8）保留 Microsoft 官方有效签名与校验记录。
5. **待用户本机验收项**：实际业务工程桌面窗口交互、本地打印/查看器下的 PDF/Excel 版式与最终人工签字审批流程需由用户在目标办公机完成。

## 🔒 冻结与独立性保证

- 默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.7`；`v1.2`、`v1.3`、`v1.4`、`v1.5`、`v1.6` 及 `ECBChecker` 目录均受只读保护。
- 全量改前备份与逐次 SHA-256 修改日志保存在 `05_测试/V1.7.0_20261120/source_edit_backups/` 与 `source_edit_journal.jsonl`。

## ↩️ 回退方案

若 V1.7.0 验收不通过，关闭 V1.7.0 后直接使用保留的 `07_发布/V1.6.0_20261118/NormCheck.exe`；V1.6.0 源码、发布包与数据目录从未被触碰，可立即无缝继续使用。切勿将 V1.7.0 数据复制到旧版目录。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\使用说明_V1.0.0.md ==========
mtime=2026-10-21 12:10 size=9.1KB
# ECB 编码标准检查器 V1.0.0 使用说明

## 启动与数据位置

双击发布目录中的 **ECB_Checker.exe**。程序会启动本机服务并在默认浏览器打开中文界面，正常使用无需安装 Python、Node.js 或开发环境。软件使用本机回环地址，界面、规则、引擎和报告生成在本机运行。

重复双击会重新打开已运行的实例。退出时使用界面中的“退出程序”；关闭浏览器标签页只关闭界面。首次启动单文件程序需要展开内置组件，启动时间以发布验收记录为准。

默认工作数据保存在 **%LOCALAPPDATA%\ECBChecker**，包括工程快照、任务、方案、复核、修复副本、导出报告和日志。移动 EXE 不会移动这些历史数据。迁移历史时，先退出程序，再复制整个数据目录；不能只复制 EXE 后认为旧任务也已迁移。

本版为 Windows x64 程序。PDF 使用 Windows 已安装的中文字体；缺少可用中文字体时给出明确错误。VS Code 定位功能需要本机已安装 VS Code，可在设置中指定 Code.exe。目标编译器、SVN/Git 和工程外部工具按项目已有环境使用。

## 一次检查的顺序

1. 在工程区选择一个目录或多个源文件，点击“读取路径”，等待读取完成。
2. 核对工程名、检查范围、上下文文件、版本信息、文件指纹及编码提示。手工填写的版本名称和自动读取的版本信息分别保存。
3. 如工程具有 CCS 或 compile_commands 配置，选择本次配置并查看声明。Debug/Release 的登记结果是冻结项目文件中的声明；真实活动分支、工具链默认语言和目标数据模型仍需目标构建证据。
4. 在规则区按章节、小标题或单条选择。父节点显示全选、半选或未选；浏览规则不会启动检查。可以按 SQS 编号、正文、来源规范和来源原编号搜索。
5. 确认代码范围与当前标准后预检，查看缺少前提，再启动检查。
6. 在任务和结果页查看进度。暂停、停止和继续以可保存的规则批次为边界；中断后保留已完成结果。
7. 复核问题、生成修复副本，并对副本重新导入检查。
8. 在历史与报告页导出 HTML、PDF 或 Excel。

检查过程中读取的是固定快照。原文件之后发生变化时，历史片段仍保留；打开当前磁盘文件时会显示指纹差异。

## 规则能力与结论

内置标准包含 **388 条编号细则：313 条 C 规则、75 条汇编规则**。原设计分类 A181/B158/M49 保留。当前运行实现分为：

| 实现路径 | 条数 | 阅读方式 |
| --- | ---: | --- |
| 可执行的限定范围自动检查 | 118 | 仍需满足条款前提；通过只对报告列出的范围有效 |
| 部分自动检查 | 221 | 保留已发现事实、候选位置、缺少前提与未完成子项 |
| 证据审核 | 49 | 按条款要求登记材料及审核结果，与输入、配置、规则版本绑定 |

“已接入”表示规则具有执行或审核路径。只有全部适用子项完成且必要前提满足，才允许产生限定范围通过。未执行、受阻、待复核、不适用、确定违规、待核实候选分别显示。

缺少活动预处理分支、头文件上下文、真实目标模型或项目证据时，相关语义结论保持不完整。对结构片段的候选不会直接作为已确认违规。需求正确性、接口含义、并发/时序和硬件行为仍需项目资料、目标工具和试验支持。

本软件不把本机分析结论转换成目标编译、可烧录或硬件合规结论。

## 代码范围、上下文与输入指纹

目录模式采集 C/H/CPP/HPP/ASM/S/INC、工程配置和本地 LIB/A 运行库。生成代码目录作为上下文保存，自身不进入手写代码违规列表。Debug、Release、版本管理缓存和工具缓存目录按已登记规则排除。

运行库按二进制保存和计算指纹，不按源码文本解码。非 UTF-8 源文件保留原始字节；候选编码仅用于显示，软件不会自动转换原文件。

单文件或模块范围不等于整个工程。范围外依赖不足时，相关检查保留缺失条件；不会假定所有头文件、宏和活动配置已经完整。

Git/SVN 的读取失败会显示版本状态未确认，不会显示为干净工作区。当前工作区可检查，但不能把它标成纯提交版本。软件不自动更新、回退或提交版本库。

## 规则浏览与 Excel 标准版本

标准版本管理支持一份 C 标准和/或一份汇编标准。可指定工作表；未指定时要求唯一匹配规定表头。规则编号、来源原编号和 Excel 物理行号分别保存。原文件、工作表、原始行和文件指纹保留在导入快照。

导入先预览新增、删除、执行内容变化、备注变化和未变化，并展示变化前后内容。激活须填写核对人和原因。切换标准后，项目的标准确认失效，旧方案需要重新核对；历史任务继续使用当次规则与来源快照。

新增规则、语义改变、总体要求改变或关键字段缺失时，软件不会仅按同名编号调用旧检查器。未建立并验证新版本映射的规则明确标为受阻。可以恢复内置标准。

随原资料保存的《编码标准_C语言10.19.xlsx》中，SQS_192 的“规范级别”单元格为空；再次导入这份工作簿时该条会显示未映射。软件保留这一源表状态，不自动补写原 Excel，也不把导入成功等同于内容无缺陷。

旧需求文档的 323 条以及 79、312 等旧编号不能直接套用当前 SQS 编号，应按条文与来源映射查看。

## 问题复核与修改副本

问题详情同时显示冻结代码、行列位置、规则正文、判据和缺失条件。“在 VS Code 中打开”位于代码区顶部，和全文、定位按钮使用统一尺寸。

人工处理状态与机器结论分开。单条或批量复核均要求复核人和理由，并逐项记录事件。人工姓名为本地填写，不代表系统已验证身份。

有效偏离必须记录外部批准编号、证据、有效范围、影响与补偿措施。已批准偏离保留原诊断；软件仅登记外部批准结果。

只有确定模板且前提满足的具体位置提供可执行修复。操作顺序为预览差异、确认保存新副本、再检查。修复副本保留工程支撑文件，写入修复清单；原工程和既有副本均保留。撤销也会生成新的回退副本。当前原文件与检查快照不一致、候选存在歧义或副本被手工改动时，相关自动操作会阻止并说明原因。

## 历史、分批汇总与方案

历史记录保存输入、标准、配置、证据和引擎内容指纹。相同版本号但算法内容改变，也会阻止继续旧批次或无条件汇总。分批累计只合并相同输入和兼容配置，按规则最近实际结果汇总，并可按章节/小标题查看。

插入无关代码导致行号移动时，唯一匹配的相同问题可继续关联；无法唯一匹配时显示“待关联”。旧问题所在文件退出新检查范围、对应规则未执行或检查失败，均不会算作已修复。

不同工程根目录默认不直接比较；软件有保存的修复副本关联时，可按该关联核对。人工复核记录不自动转移为新输入的批准记录。

命名方案保留项目、原输入范围、规则组合、配置与输出偏好。加载时可以保持当前工程或明确切换到方案工程；重新核对输入后执行。

## 报告与验收边界

HTML、PDF、Excel 使用冻结任务数据。报告区分任务是否完成、规则是否完成、问题性质、人工状态、选定范围和未完成原因。导出另存，不覆盖已导出报告；再导出保留原检查时间并记录新的导出时间。

HTML 可离线阅读；PDF 为黑白文档；Excel 便于筛选，源码和用户文本按文本写入。超过 Excel 单元格 32767 字符限制的证据会阻止该格式导出，提示使用 HTML/PDF 保留完整内容。

全部规则与大量问题的报告可能较大，导出耗时取决于诊断数量。需要重点报告时，可选定相应规则单独执行；报告会明确标示这个范围，不能将其当作全量检查结果。

最终交付附功能回归、规则回归、真实工程只读验收、界面和 EXE 验收记录。运行库、配置或缺失工程材料导致的受阻，不代表软件把工程判为合格。当前主机验收与独立干净电脑、目标工具链和硬件验证分别记录。

## 许可、升级与清理

发布包保留第三方许可和构建指纹。单 EXE 已内置运行所需应用组件；许可证信息可随软件资料归档。当前构建未做代码签名，软件准入按所在单位流程执行。

升级前退出旧程序并备份工作数据。旧快照、报告、复核和修复副本属于工作证据，不应作为普通缓存删除。构建临时目录与应用的历史数据分开管理。

开发源码、测试、构建和发布分别位于项目的 04、05、06、07 编号目录。旧 V0.5 界面与原标准文件保留。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\使用说明_V1.3.0.md ==========
mtime=2026-10-23 15:04 size=4.2KB
# NormCheck V1.3.0 使用说明
日期：2026-10-23

## 版本与启动
从 V1.3 发布目录运行 NormCheck.exe。V1.2 原程序、源码与历史数据保留；V1.3 默认使用 %LOCALAPPDATA%/NormCheck/v1.3，不自动迁移旧任务。本轮由用户进行界面和功能测试，以下预期行为尚未验收。

## 检查与复核
1. 导入工程，在工作首页核对代码、标准、构建配置，选择规则并开始检查。
2. 检查完成后，在检查任务页进入问题复核。完成任务的复核按钮突出显示，任务页不再提供直达结果按钮。
3. 先填写实际复核人；左侧按规则选择记录，优先查看问题代码，再选择处理状态与所需依据。
4. “保存并下一项”或 Ctrl + Enter 保存后继续；“仅保存本项”保留当前位置。批量复核按全部所选记录校验。
5. 在复核页查看结果。存在待复核记录时，提示继续复核或先看结果；先看后仍可返回。侧栏和直接结果入口采用相同提醒。
6. 未复核、待确认、偏离待批准仍计待复核。确认问题和修改待复查仍不代表整改关闭。检查、复核、整改与规则结论分别展示。

普通问题确认可不填理由；规则级确认需要理由。误报、修改待复查及偏离需要理由；有效偏离还需外部批准编号、关联证据、范围、影响和补偿措施。软件记录外部批准，不代替批准。
保存失败保留草稿；版本冲突时先刷新复核记录，再核对提交。页面保留草稿不代表已保存。

## 命名约定
在首页配置区或 SQS_038 / SQS_041 详情打开“填写命名约定”。
- 填写约定来源或受控文档编号。
- 每行填写“受检 C 文件相对路径=模块名”，可从文件清单加入路径。模块名示例 EngineControl，模块归属由项目明确指定。
- 扩展判定词填小写英文，以逗号或换行分隔；is、has、can 已内置，其他词须有依据。
- 固定接口条目只读保留。三个可编辑字段全空保存会清除模块与扩展词；存在固定接口时保留它的原来源。
- 保存后重新核对、确认配置。新约定用于新检查，不改变已有任务。

038 核对全局变量模块与形式；039 覆盖局部变量、形参及自定义成员等角色；041 根据实际布尔类型核对判定词。词义、缩写、用途、单位和真值含义仍需专属证据审核，形式满足不能代替整条判断。

## 处理建议与修复副本
全部问题和规则审核项均可查看建议，有可验证计划时才可创建修复副本。
命名问题先填写新名称，重新预览声明和引用差异，再确认创建副本。当前可自动处理满足全部条件的 C 实现文件内局部变量、局部静态变量、定义形参和文件静态变量；编码须为已确认 UTF-8/UTF-8-BOM。
跨文件或外部链接变量、成员、头文件、原型形参、生成代码、宏相关和无法准确绑定的引用不开放自动改名，显示具体原因和人工步骤。不会自动猜造语义名称。
应用前重新核对源文件、配置与预览版本；变化时拒绝应用。目录导入复制整个工程（排除 .git/.svn），多文件导入复制所选范围，修改只发生在新副本。
修复后导入副本重查，并按项目流程完成目标编译和验证。撤销生成另一份副本，保留原工程和此前修复副本。

## 报告
支持 HTML、PDF、Excel 主报告和同次 ZIP 证据包。正文分开显示范围、结果、复核、整改与受阻说明；长配置和原始证据通过附件索引查看。
主报告和同次 ZIP 应一起保存，导出编号与摘要用于核对对应关系。缺失冻结证据会列出，不读取当前工程冒充旧证据。未完成复核时可以导出，报告保留未完成状态。

## 外观
透明图标用于侧栏、窗口和 EXE；侧栏分为品牌、功能、帮助/状态、主题四区。
顶部保留 Windows 原生操作。受支持系统随日夜主题调整配色，高对比度或不支持的系统回退原生表现。实际窗口和排版效果请按测试清单验收。

## 当前未建设
Word 标准导入与自动升版搁置，后续标准变更在代码层维护。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\图标来源说明_V1.3.0.md ==========
mtime=2026-10-23 15:05 size=1.5KB
# V1.3 图标来源与处理
使用内置 image_gen 图像编辑工具，未使用 CLI/API 回退。
用户原图：C:/Users/teni8/Downloads/8adb51f4-4c9e-45fa-bd71-b2c2976f131d.png
最终工具输出：C:/Users/teni8/.codex/generated_images/01a14368-43dc-7f83-b873-2f2e2b40521e/exec-602622d0-f5db-4ce3-9b28-cd557bfd17dc.png
项目 PNG：app/web/assets/branding/normcheck.png
项目 ICO：packaging/normcheck.ico
PNG SHA-256：d7bc89a4185a02101e62b8ae06a5e2adfca0570cc7dbf70c83fb48d5f0ce98d7
ICO SHA-256：5e894357b3b51cc8720aaa59996ea2fb3287d66933ff68c481f0498265919a3b
PNG 按工具结果原样复制，保留透明通道；ICO 仅由该 PNG 缩放与编码为 Windows 图标尺寸（16/24/32/48/64/128/256）。最终效果为图像编辑输出，不宣称与原图逐像素一致。实际窗口和小尺寸效果由用户验收。

最终提示词：
Use case: background-extraction. Edit only the outer alpha boundary of this existing app icon. Keep all internal artwork, colors, proportions, shield, code symbols and check badge unchanged. Remove every stray blue/cyan speck and fringe outside the rounded-square silhouette. Produce a perfectly smooth, clean antialiased rounded-square outer contour, with fully transparent pixels everywhere outside it. No exterior shadow, halo, white matte, colored speckles or rough jagged edge. Center the original icon on transparent square canvas with consistent small 3 percent clear padding. Actual alpha transparency, no checkerboard baked into image.


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\接口与数据变更_V1.4.0.md ==========
mtime=2026-10-26 14:29 size=2.2KB
# V1.4.0 接口与数据变更

本文件用于实施追溯；不是实际功能测试记录。

- `POST /api/projects/scope`：要求工程 ID、当前快照 / 配置摘要、明确确认与相对文件路径。独立建立范围快照，保留工程上下文和配置；规则确认失效。
- `POST /api/projects/recollect`：新采集记录保留 lineage / parent 关系及原选择意图，列出缺失文件；全部确认重新核对。
- `POST /api/selections/confirm`：将工程、快照、范围、配置、证据、标准、版本、规则内容与实际编号绑定为确认令牌。启动接口重新核对，不能只凭前端确认布尔值启动。
- `POST /api/plans/preview`、`/api/plans/apply`：预览不变更工作选择；应用要求同一预览摘要和明确模式，按保留当前路径配置或恢复方案生成待确认记录。
- `POST /api/rechecks/prepare`：以冻结原任务为来源；修复副本必须匹配已登记清单和摘要；内部包含路径映射到副本，承接意图但不承接旧确认。
- `GET /api/drafts`、`POST /api/drafts`：新版数据目录的独立草稿；复合身份、修订号、原请求标识与原子落盘。草稿不会自动转为 review_events。
- 单项 / 批量复核：请求标识重试去重，保留原复核修订号。六动作均要求理由；有效偏离保留人员、证据、批准、范围、影响和补偿措施要求。
- 报告导出：要求导出请求标识及正式意见版本；原请求重试返回已登记文件。内部生成成功、目标目录复制失败分开记录。报告 / ZIP 来自同一冻结对象，未提交草稿内容不进入导出。
- 控制状态增加 `pause_requested`，只有工作线程到达可停止点后写入 `paused`。空闲健康检查仅更新连接证据。
- 原生窗口 X 调用与菜单相同的退出入口，未落盘草稿及结果未知请求先处理；退出失败恢复页面并保留服务。

历史任务未记录能力、来源或配置时显示缺失，不使用当前工程替代。默认新数据目录：`%LOCALAPPDATA%/NormCheck/v1.4`。

版本1.3的算法正文、标准数据及比较函数保持，`engine_version` 仅更新至1.4.0。静态等价性与哈希核对见测试证据目录。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\接口与数据变更_V1.5.0.md ==========
mtime=2026-11-12 13:57 size=4.6KB
# V1.5.0 接口与数据变更

用于实施追溯；不是功能测试记录。规则编号、条文、等级、来源、`rule_hash` 与 `app/data/` 冻结文件相对 V1.4 不变。

## 新增或变化的请求

- `POST /api/projects/scope-candidates`（新）：返回没有被任何启用源文件包含的头文件清单（`orphan_headers`）。
- `POST /api/projects/scope`：新增可选 `orphan_headers = {excluded, included, text_only}`。三个列表必须恰好分割全部候选；`text_only` 与 `included` 的文件必须在 `selected_paths` 内，`excluded` 的文件不得在内。旧的两列表（不含 `text_only`）仍可提交，`text_only` 记为空。没有该字段时不做任何排除。
- `POST /api/runs`：新增可选 `acknowledge_missing_includes: true`（用户在“N 个包含目录不存在”提醒里选择“仍然开始”）。仅当确有不存在的包含目录时才记录。
- `POST /api/projects/import`：路径含 NUL 或 Windows 不允许的字符返回 400 与中文说明（原为 500）；不存在的目录仍为 404。
- 报告下载路径越出受控目录返回 403（`ControlledPathError`，同时是 `PermissionError` 和 `ValueError`）。

## 配置解析结果（`/api/projects/configuration` 等）新增字段

- `suggestion_groups`：按旧根路径分组的路径迁移建议，每组 `old_root`、`new_root`、`count`、`adoptable`、`missing`、`items[{original, suggested, exists}]`。
- `declared_platform`：尚未选择构建配置时，工程文件声明的平台（`consistent`、`target`、`display`、`targets`、`sources`、`configurations`、`conflicts`、`message`、`configuration_pending`、`verified: false`）。未选择配置时配置记录名为“构建配置待选择”。
- 预处理单元：`error` 为中文化的缺头文件信息，`error_original` 保存编译器原文。
- 目标数据模型探测失败的警告以“目标数据模型校验未完成：”开头，路径过长时附带原因与处理建议；运行时若因此无法核验，报“目标数据模型探测失败（不是工具链或头文件发生了变化）…”，而不是“发生变化”。

## 任务记录与规则结果新增字段

- 任务：`scope_exclusions = {candidates, excluded, included, text_only, confirmed, confirmed_at}`；`selection_confirmation.missing_include_acknowledged = {count, paths, at}`；快照文件项 `scope_mode = "text_only"`、`scope_reason`。
- 规则结果：`unchecked_files = [{file, status:"未检查", reason}]`、`coverage_scope.syntax_not_checked = {count, files, reason}`（仅文本检查头文件被语法类规则跳过时出现；规则 `reason` 末尾追加说明句）。
- 规则结果：`uncertain_locations`（受宏展开影响须人工核对的位置）、`coverage_scope` 中的宏展开计数、`block_reasons`（任务级受阻原因汇总，报告“受阻原因排行”使用）；解析阶段的无害提示 `phase_notes` 与阻断的 `phase_errors` 分开记录。
- SQS_162 发现：位域类型是 int 类 typedef 别名时，消息追加“位域类型为 typedef 别名(如 Uint16)，本条要求显式写出 unsigned int 或 signed int。”（判据不变）。

## 规则状态判定变化

- 宏展开：原先“任一宏展开即整文件受阻”改为按规则、按行判定（版式类规则、语法树类规则分别处理）；语句形状类规则（210/211/212/213/215/224/225）在宏体新增运算符、关键字或大括号的行上，发现降为候选；规则 95 和 189 保持整文件受阻。
- 头文件“跨翻译单元展开一致”的比较由“含空行的原始文本”改为“（原行号，非空行文本）序列”；任何真实的记号或行号差异仍使该头文件的语法树判定为不完整（受阻）。
- 仅文本检查的头文件：只把“头文件未被当前构建包含，无法建立语法上下文”这一条原因从阻断改为“未检查”记录；同一文件的其他阻断原因保持阻断；若规则没有任何实际参与检查的文件，规则受阻，不得通过。
- 检查任务不再允许在 V1.5 引擎下续跑 V1.4 保存的任务（`engine_version` 不同）；比较页提示引擎版本不同。

## 版本与数据目录

- 产品版本和 `engine_version` 为 1.5.0（`storage.VERSION`、`launcher.VERSION`、`engine.engine_version`、Windows 文件版本资源、页面徽标、窗口标题）。
- 默认数据目录 `%LOCALAPPDATA%/NormCheck/v1.5`；`v1.2`、`v1.3`、`v1.4` 与 ECBChecker 旧目录只读保护（`legacy_data.guard_data_directory` 拒绝，`legacy_data_summary` 仅探测不导入）。
- 窗口应用标识 `NormCheck.Desktop.V1.5`（与 V1.4 的任务栏标识分开）。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\接口与数据变更_V1.6.0.md ==========
mtime=2026-11-19 14:35 size=6.8KB
# V1.6.0 接口与数据变更

用于工程实施与验收追溯；规则编号、条文、等级、来源、`rule_hash` 与 `app/data/` 5 个冻结文件相对 V1.4.0 / V1.5.0 逐字节保持不变。

## 1. HTTP 接口新增与行为变更

- **`POST /api/compare`（扩展）**：新增可选请求字段 `external_run_paths: string[]`。允许以严格只读方式加载位于外部目录的合法 `run_*.json`（校验文件名格式、非符号链接、基本 schema 及文件体积上限）与本地任务对比，不写入当前数据目录 `runs/`。返回任务项带 `external_readonly: true`，引擎版本或 `engine_hash` 不一致时返回明确差异提示。
- **`POST /api/close-cancelled`（新增）**：前端退出确认弹窗被用户取消（`×` / `Esc` / “继续运行”）时调用，通知桌面宿主 `DesktopHost.cancel_ui_close()` 复位 `_ui_close_pending`，避免后续点击窗口 `×` 误触发强退兜底。
- **`POST /api/browse`（扩展）**：新增可选参数 `initial_dir` 透传至 `DesktopHost.browse(kind, initial_dir)`；`kind="files"` 默认首项过滤器为 `C/H 源码 (*.c;*.h)`（次项保留全部支持源码）；新增 `kind="runs"`（`.json` 过滤器）支撑 U15 外部历史任务文件选择。
- **`POST /api/projects/scope`（扩展）**：支持持久化可选 `scope_selection` 元数据（记录首页通过文件夹或多文件选择的范围摘要）；当用户将孤立头文件从 `text_only` 改回完整检查时，清除文件项上残留的 `scope_mode` 与 `scope_reason`。
- **`GET` 鉴权收紧**：URL query 参数 `?token=...` 仅允许用于 `/api/download`；其余所有 `/api/*` 请求必须通过 `X-ECB-Token` 请求头鉴权，否则返回 `403`。
- **`POST /api/settings` 与 `POST /api/open-code`（安全校验）**：新增 `storage.validate_editor_path()`，要求非空 `editor_path` 必须是本机已存在的绝对 `.exe` 文件路径，拒绝 UNC 路径及 `cmd.exe`、`powershell.exe`、`pwsh.exe`、`wscript.exe`、`cscript.exe`、`mshta.exe`、`rundll32.exe` 等系统命令宿主。
- **受控路径校验（`app/repairs.py::_contained`）**：先做词法路径规范化再检查祖先重解析点/链接；下载参数含 `?`、`*`、`\x00` 等非法字符统一抛出 `ControlledPathError` 返回 `403`。

## 2. 任务记录、规则结果与哈希字段变更

- **`analysis_configuration.ti_hardware_extensions`（结构瘦身）**：
  - 任务级 `analysis_configuration["ti_hardware_extensions"]` 唯一保存按 `(file, line, spelling)` 去重后的完整硬件扩展列表（ECB 工程去重后为 171 项，原为每条规则重复保存 3,574 项）；
  - 各规则 `coverage_scope["ti_hardware_extensions"]` 瘦身为轻量摘要 `{"count": int, "file_count": int, "spellings": list[str]}`。
- **`analysis_configuration.phase_notes` 与 `coverage_scope.phase_notes`（接通落盘）**：
  - 将 `CFile.phase_notes`（如预处理指令行续行符、注释内无害三字符序列）汇总落盘至任务级 `analysis_configuration["phase_notes"]` 与规则 `coverage_scope["phase_notes"]` 摘要，消除 V1.5 文档与实现脱节。
- **`blocker.scope`（结构瘦身）**：`workflow.blocker_details()` 仅保留紧凑统计字段（如 `file_count`、`language`、`complete_c_translation_units` 等），不再深拷贝大数组 `files`/`ti_hardware_extensions`。
- **`source_hash` 与 `scope_hash`（纳入 `scope_mode`）**：文件范围哈希与源码快照哈希显式纳入每个文件的 `scope_mode`（区分 `text_only` 与完整检查），避免切换孤立头文件模式后复用过期确认或缓存。
- **规则 `unchecked_files` 补齐**：`STRUCTURAL_TEXT_B` 14 条（`SQS_086/087/090/092/094/297–302/304–306`）、`SQS_108`、`SQS_378` 对 `text_only` 孤立头文件准确记录 `unchecked_files` 与 `coverage_scope.syntax_not_checked`；词法规则 `SQS_067–069` 直接走词法原生检查，不再误挂 `syntax_not_checked` 或将确定违规降为候选。
- **E4 `uncertain_locations`**：TI 内建 `__va_argref(...)` 桩化行对 `SEMANTIC_AST_RULES` 发射精确的 `uncertain_locations`，避免无发现时给出虚假 `PASS_IN_SCOPE`。

## 3. 报告产物、渲染与存储机制变更

- **取消冗余 `report-data.json` 落盘**：`/api/export` 不再在 `exports/<export_id>/` 单独写入未压缩的 `report-data.json`。同一份完整冻结任务记录保留在同目录 `NormCheck_Evidence_<export_id>.zip` 的 `records/run.json`（连同 `records/report-model.json` 与 `ledgers/*.tsv`）。
- **第八节与 `当前意见` 页签瘦身**：`reports.build_model()` 第八节（`review_cards`）及 Excel `当前意见` 工作表仅渲染已提交正式复核意见（`ident in latest`）的条目；尚无正式复核意见时保留一级标题 `八、逐项建议与当前正式意见`、11 个目录锚点及空表头 `当前意见` 页签，并给出清晰说明。
- **第二节补齐缺失包含目录追溯**：报告第二节新增展示 `selection_confirmation.missing_include_acknowledged` 与 `run.warnings`。
- **运行缓存与写入路径优化**：
  - `Store._run_cache` 改为容量上限 `3` 的 `OrderedDict` LRU；`Service.__init__` 改用轻量 `peek_run_status` 仅加载未完成任务；
  - `Service.control(pause/cancel/resume)` 使用增量状态日志 `*.journal.jsonl`（`update_run_state`），不再重写整份 `run_*.json`；
  - 缩短原子写入临时后缀至 8 hex、草稿文件 ID 至 24 hex、分析尝试子目录至 8 字符；对齐配置探测与运行期路径长度余量，启动时若 `len(data_dir) > 125` 写入告警日志。

## 4. 版本号、旧版保护与打包清单变更

- **全树升级至 `1.6.0`**：`app.__version__`、`storage.VERSION`、`launcher.VERSION`、`engine.engine_version`、`build.VERSION`、HTTP `Server: NormCheck/1.6`、窗口标题 `NormCheck 编码标准检查器 1.6`、任务栏标识 `NormCheck.Desktop.V1.6`、页面徽标 `V1.6.0`、`packaging/version_info.txt`（`1,6,0,0` / `1.6.0`）及 `packaging/windows.manifest`（`1.6.0.0`）。
- **默认数据目录与旧版守卫**：默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.6`；`app/legacy_data.py` 将 `"1.5.0"` 加入 `LEGACY_VERSIONS`、`NormCheck/v1.5` 纳入只读保护、`normcheck-v1.5` 加入只读探测。同时保留 P0 优先放行逻辑：当目录具备当前版本（`1.6.0`）身份文件（`.instance.lock` / `active-instance.json` / `licenses/1.6.0/THIRD_PARTY_NOTICES.txt`）时，不会因 `runs/` 中放入历史 `run_*.json` 而被误锁死。
- **许可与离线说明修复**：`build.py` 字体许可收集支持 `endswith("ofl.txt")`，确保 `JetBrainsMono-OFL.txt` 完整收录进 `licenses/web-assets/` 与 `DEPENDENCIES.json`；发布包 `prerequisites/运行库安装说明.md` 由源码 `packaging/运行库安装说明.md` 受控生成并纳入 `BUILD_INFO.json` 与 `SHA256SUMS.txt` 校验。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\接口与数据变更_V1.7.0.md ==========
mtime=2026-11-20 11:56 size=7.3KB
# V1.7.0 接口与数据变更

用于工程实施与验收追溯；规则编号、条文、等级、来源、`rule_hash`、`app/data/*.json`（5 个冻结文件）及 `app/detectors/*`（15 个检测器模块）相对 V1.6.0 逐字节保持不变。所有 V1.6.0 既有 HTTP 接口保持向后兼容，审计与路径安全红线不变。

## 1. HTTP 接口新增与行为扩展

- **`POST /api/rechecks/quick`（新增，差异感知一键复查）**：
  - 接收 `{"run_id": str, "copy_path"?: str, "acknowledge_missing_includes"?: bool, "request_id"?: str}`。
  - 重新采集目标工程（或已登记修复副本）当前快照并比对原任务基线：若当前工程配置哈希与原任务一致（`old_project["configuration_hash"] == old_config_hash`），沿用原工程 `configuration_overrides`；若工程已切换配置，自动回退读取原历史任务冻结的 `run["options"]`（按 `SAFE_CONFIG` 过滤），避免误报 `config_changed = True`。
  - 当且仅当无配置错误、无配置哈希变化、无规则目录/条文变更、无新增/减少孤立头文件、无过期外部人工证据或命名约定、无未确认缺失包含目录且范围/规则非空时，自动原子确认配置与默认/原范围并调用 `start_run(..., auto_confirm_selection=True)` 直接启动新任务，返回 `{"started": true, "origin_run_id", "run", "reused", "project", "recheck_diff", "reasons": []}`。
  - 若存在上述任一关键差异，**绝不跳过确认**，返回 `{"started": false, "origin_run_id", "project", "snapshot", "configuration", "preparation", "selected_ids", "recheck_diff", "reasons": [...]}` 供前端引导人工核对。
- **`POST /api/projects/confirm`（向后兼容扩展）**：
  - 新增可选字段 `auto_default_scope?: bool`（默认 `false`）。当 `configuration=true` 且 `auto_default_scope=true`，同时工程尚未手动确认自定义范围（或此前仅为自动默认范围）时，自动调用 `preparation.apply_default_full_scope()` 将全工程非生成/非元数据源码纳入 `diagnostic_scope`，并将全部 `orphan_headers` 保守预绑为 `text_only`，设置 `scope_auto_defaulted: true` 与 `scope_selection.kind = "project"`。不传 `auto_default_scope` 时行为与 V1.6.0 完全一致。
- **`POST /api/runs`（向后兼容扩展）**：
  - 新增可选字段 `auto_confirm_selection?: bool`、`snapshot_id?: str`、`scope_hash?: str`、`auto_default_scope?: bool`、`acknowledge_missing_includes?: bool`。
  - 当 `auto_confirm_selection=true` 时，后端在锁内执行 `preparation.auto_confirm_selection_for_run()`：严格校验 `snapshot_id`、`configuration_hash`、`catalog_hash`、`scope_hash`（若未确认代码范围且 `auto_default_scope=true` 则先应用全工程默认范围），若存在缺失包含目录且未传 `acknowledge_missing_includes=true` 则直接拒绝并要求确认；全部校验通过后生成与 `/api/selections/confirm` 完全同构的 `selection_confirmation`（含 `auto_confirmed: true` 与 `token`），随后仍走完整 `preflight()` 与 `require_selection()`。旧客户端先调 `/api/selections/confirm` 再传 `selection_token` 的流程 100% 保留。
- **`POST /api/review-session`（新增，记住当前任务与全局默认复核人）**：
  - 接收 `{"run_id": str, "reviewer": str}`，校验 `reviewer` 为 1 至 200 个非空字符，写入 `run["review_session"] = {"reviewer": reviewer, "updated_at": ...}` 并同步持久化至 `settings.json` 的 `default_reviewer` 字段；返回 `{"run", "settings"}`。
  - `POST /api/reviews` 与 `POST /api/reviews/batch` 仍保持原有请求与修订锁校验，提交成功后同样自动更新 `settings.default_reviewer` 并在响应中带回 `settings`。
- **`POST /api/settings`（向后兼容扩展）**：
  - `Store.settings()` 支持校验与持久化 `default_reviewer`（字符串，去除首尾空白后长度不超过 200 字符；`None` 置空；非字符串或超长报错）。

## 2. 项目/任务/设置数据结构扩展

- **`settings.json`**：新增 `default_reviewer: str`（默认 `""`），用于在问题复核工作台跨任务与重启后记住默认复核人。
- **`projects/*.json`**：
  - 新增可选布尔字段 `scope_auto_defaulted: bool`，标识当前诊断范围是否为自动全工程默认生成；
  - 一键复查未直启时写入 `recheck_diff` 与 `recheck_reasons` 供前端展示具体差异；
  - `selection_confirmation` 在直启路径下额外带 `"auto_confirmed": true`（与原有 `binding`、`token`、`confirmed_at` 结构兼容）。
- **`runs/*.json`**：新增可选字段 `review_session: {"reviewer": str, "updated_at": str}` 记录当前复核会话人。

## 3. 前端交互与页面契约变更

- **侧栏与版本展示**：移除左下角 `.sidebar-status`（含 `#version`）与 `#draft-center-button`；版本号统一由页脚 `#footer-version`（`V1.7.0`）及“软件概览”页展示；“查看本地草稿”保留在“软件概览”页内。
- **常驻可点五步条（`.nc-flow`）**：在 `home` / `rules` / `tasks` / `review` / `results` 五个工作区页面顶部常驻渲染并支持点击跳转。
- **规则选择解耦与多章累加**：`S.selected` 独立维护已选规则集合；语言/章节/小标题/等级/分类/能力/关键词筛选仅更新展示列表，不改写 `S.selected`；左侧标准树复选框支持多章累加增删；顶部新增 5 枚预设胶囊（`全部 388 条`、`仅必须项（329）`、`仅 C 规则（313）`、`仅汇编规则（75）`、`清空`）。
- **结果总览去门卫弹窗**：移除进入结果总览前的阻塞门卫弹窗，改为页顶渲染 `.results-audit-banner` 琥珀色横幅提示待复核进度。
- **复核工作台键盘流与根因聚合**：新增 `#review-session-reviewer` 顶栏输入框（宽 `204px`）、右侧内联处置表单 `#inline-review-form`、`J/K/C/F/U/D/V` 快捷键（输入控件聚焦时自动屏蔽避免误触）、`Shift+Click` 连选区间及按关联宏/头文件根因聚合队列视图。

## 4. 版本号、旧版保护与打包清单变更

- **全树升级至 `1.7.0`**：`app.__version__`、`storage.VERSION`、`launcher.VERSION`、`engine.engine_version`、`build.VERSION`、HTTP `Server: NormCheck/1.7`、窗口标题 `NormCheck 编码标准检查器 1.7`、任务栏标识 `NormCheck.Desktop.V1.7`、页面标题与页脚 `#footer-version`（`V1.7.0`）、`packaging/version_info.txt`（`1,7,0,0` / `1.7.0`）及 `packaging/windows.manifest`（`1.7.0.0`）。
- **默认数据目录与 V1.6 只读守卫**：默认数据目录为 `%LOCALAPPDATA%/NormCheck/v1.7`；`app/legacy_data.py` 将 `"1.6.0"` 加入 `LEGACY_VERSIONS`、`NormCheck/v1.6` 纳入只读保护、`normcheck-v1.6` 加入只读探测。同时保留当前版本（`1.7.0`）身份文件（`.instance.lock` / `active-instance.json` / `licenses/1.7.0/THIRD_PARTY_NOTICES.txt`）优先放行逻辑，确保 `v1.7/runs/` 放入历史 `run_*.json` 时不被误锁死。
- **构建与发布目录**：构建目录为 `06_构建/V1.7.0_20261120`（`LOCAL_DEPENDENCY_SOURCE` 指向只读的 `06_构建/V1.6.0_20261118`），发布目录为 `07_发布/V1.7.0_20261120`，随包交付 `启动说明.md`、`使用说明_V1.7.0.md`、`交付说明_V1.7.0.md`、`用户验收清单_V1.7.0.md`、`接口与数据变更_V1.7.0.md` 及 `prerequisites/运行库安装说明.md`（并保留 `JetBrainsMono-OFL.txt` 收集与全文件 `SHA256SUMS.txt` 校验）。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\接口补充_V1.3.0.md ==========
mtime=2026-10-23 15:05 size=2.3KB
# V1.3 接口补充与兼容边界
以 app/server.py、service.py、workflow.py、repairs.py 为实现；本说明未替代功能验收。

- GET /api/runs/<id> 返回 workflow_summary、review_revision、review_policy、review_session，结果附 blocker={why,scope,next_actions,details,boundary}；原始机器状态不改写。
- POST /api/review-session：run_id、reviewer；保存实际复核人。
- POST /api/reviews 及 /api/reviews/batch：支持 expected_review_revision。前端必须携带；不一致拒绝。条件理由与偏离材料由服务端校验。队列只含问题和 BLOCKED/NEEDS_REVIEW 规则级记录。
- POST /api/projects/naming-contract：project_id、source_hash、configuration_hash、reference、modules=[{file,module}]、predicate_words。服务端验证当前快照和配置，填入文件摘要并保留已有 fixed_interfaces。保存后重新确认配置。
- POST /api/fixes/preview：run_id、issue_id、可选 target_name。服务端生成冻结计划，返回 available/reason/manual_steps/blockers/files、plan_id、plan_hash、review_revision、binding。不能由前端提交任意源码补丁。
- POST /api/fixes/apply：run_id、issue_id、plan_id、plan_hash、reviewer、expected_review_revision；重新生成并验证计划，只在工程副本写入，返回 copy_path、manifest、run。
- POST /api/fixes/revert：run_id、issue_id、copy_path、reviewer、expected_review_revision；核对原已登记副本及全部改动，创建新的撤销副本。
- POST /api/window-theme：theme=light|dark，只作用于本应用窗口；无桌面宿主时兼容返回未应用。
- 导出登记增加 export_id、evidence_path、evidence_download_path、evidence_sha256、workflow_summary。主文件和 ZIP 同次冻结；download 仅返回已登记且摘要匹配的文件。

数据指纹绑定源码、配置、规则、引擎与分析环境。复核版本以事件长度记录。预览绑定复核版本，应用期间变化应拒绝；保存登记出现异常时保留副本与注册异常记录，供人工核对。
跨文件改名尚未开放。多文件编辑/撤销的服务结构已支持，当前命名计划只在证明完整的单个 C 实现文件范围内产生编辑。正式扩展跨文件能力仍需明确链接、构建参与关系、外部/生成接口及对应验证。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\用户测试清单_V1.3.0.md ==========
mtime=2026-10-23 15:04 size=2.9KB
# NormCheck V1.3.0 用户测试清单
日期：2026-10-23
状态：以下项目均未由代理执行。本轮仅检查语法、静态接口与构建包内容，不预填通过。

## 第一轮：优先操作
- [ ] 启动 V1.3，确认版本和新图标；旧版数据仍可在旧版查看。
- [ ] 导入熟悉工程并完成检查，任务页无直接结果按钮，复核按钮突出。
- [ ] 未复核时从复核页、侧栏进入结果均提醒；先看结果后可返回原任务复核。
- [ ] 填复核人，普通问题确认可不填理由；误报不填理由不能保存。
- [ ] 保存并下一项顺序正确；筛选末项不跳回开头；失败输入仍在。
- [ ] 批量选中数与保存数一致；普通问题和规则审核项混合时材料要求正确。
- [ ] 待确认、偏离待批准仍计待复核；确认问题和修改待复查仍计待整改，结果和报告一致。
- [ ] 所有建议按钮可查看；无自动能力的项明确解释并给人工步骤。
- [ ] 可支持命名问题输入新名称后检查声明与引用差异，创建副本后原工程未改。
- [ ] 导入修复副本重查；撤销生成另一副本，不覆盖前两份。
- [ ] HTML/PDF/Excel 实际打开，中文、分页、表格、折叠与附件链接可用，主报告及 ZIP 编号一致。
- [ ] 日夜主题、顶部标题栏、透明图标、侧栏分区和小窗口显示符合预期。

## 第二轮：边界与回归
- [ ] 保存中切换任务/记录，旧响应不覆盖新任务；刷新后已保存事件仍在。
- [ ] 两个页面同时提交，旧复核版本应被拒绝；预览后源码或复核变化应拒绝旧修改计划。
- [ ] 无复核对象显示“无待复核记录”；部分/取消/失败任务不会显示检查完成。
- [ ] 命名表单保存后重新确认配置；不存在文件、重复文件和无来源映射被拒绝。
- [ ] 配置已变化时旧命名表单不能保存；全空清除映射后固定接口仍保留。
- [ ] 命名正反例、const/typedef/布尔别名/参数/成员/遮蔽/宏，逐项执行同目录“命名与变量改名_待用户验证清单.md”。
- [ ] 跨文件、外部接口、生成代码、宏、头文件等不满足条件时明确拒绝，不全局替换字符串。
- [ ] 副本未改文件与原工程摘要相同；手改副本后撤销保护正确。
- [ ] 大量问题、长文本和缺失证据的报告可打开，ZIP 保留完整台账和长文本，不静默漏项。
- [ ] 暂停、继续、取消、关闭后恢复、多次启动、中文路径、目录选择和真实工程功能无回归。
- [ ] 拟交付电脑运行环境和字体适配；标题栏回退时仍可拖动、缩放、最大化及关闭。

## 反馈记录
记录版本、任务编号、工程和所选规则、操作步骤、期望/实际结果、截图或报告位置。保留日志、任务数据和修复清单。
整改完成仍需重查、目标编译和项目规定验证。静态检查与打包成功不替代这些结论。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\用户验收清单_V1.4.0.md ==========
mtime=2026-10-26 14:36 size=7.9KB
# NormCheck V1.4.0 用户验收清单

日期：2026-10-26。执行人：________。电脑 / 系统：________。显示分辨率 / 缩放：________。

本清单的功能测试由用户执行。代理本轮没有运行这些场景；初始状态全部为“未执行”。

建议先在用户准备的试验工程副本上走 A01→A09→A13→A19→A22→A30，再覆盖并发、失联、多工程、复查与窄窗场景。不要将“本次执行已结束”当作全部规则通过。

每项填写实际结果、是否通过和证据路径。运行入口为同目录 `NormCheck.exe`；使用新的 `%LOCALAPPDATA%/NormCheck/v1.4` 数据目录。V1.3 数据无需搬入。

| ID | 操作场景 | 预期行为 | 关联要求 | 状态 | 实际结果 / 证据 |
|---|---|---|---|---|---|
| A01 | 第一次打开，没有工程 | 引导选择工程；不铺空配置/零统计；历史与帮助仍可进入 | R01/R02 | 未执行 | 待填写 |
| A02 | 工程根含 SRC、头文件、工程配置 | 读根目录后只选 SRC；必要配置/依赖仍保留，主诊断仅来自所选范围 | R01 | 未执行 | 待填写 |
| A03 | 仅有独立源码/多文件 | 入口明确；显示缺失工程信息及受限规则，不伪造已核验配置 | R01/F09 | 未执行 | 待填写 |
| A04 | 多工程、多 Debug/Release | 先选工程身份和配置；不自动拿首个同名 Debug | R01 | 未执行 | 待填写 |
| A05 | Debug/Release 内有必要编译数据库，或有外部包含/链接 | 元数据受控发现；解析来源、排除原因和无法处理项可查 | R01 | 未执行 | 待填写 |
| A06 | 配置字段修改后取消/保存/失败 | 取消不变更保存值；保存后重新核验；失败留草稿与错误入口 | R02/F02/F09 | 未执行 | 待填写 |
| A07 | 改代码范围但不改配置 | 不重新普通导入而清空配置；范围/规则确认失效关系正确；历史结果不被重算覆盖 | R01/R03 | 未执行 | 待填写 |
| A08 | 首页进入下一步，尚未选有效规则 | 首页无直接启动按钮；规则页可核对；未选规则不能启动，旧入口不能绕过确认 | R03 | 未执行 | 待填写 |
| A09 | 规则筛选、关键词、全选、单条勾选 | 保留筛选替换范围、关键词只定位的已确认语义；显示当前列表/已选范围 | R03 | 未执行 | 待填写 |
| A10 | 加载方案后取消，或方案含失效规则 | 取消不改变工程/规则/输出目录；确认前列出变化与失效编号 | F03 | 未执行 | 待填写 |
| A11 | 快速切工程 A→B；确认中切工程；保存材料后离页 | 旧响应不覆盖新上下文；工程与快照不混用 | F01 | 未执行 | 待填写 |
| A12 | 输入搜索后立即换页，或代码异步返回 | 旧回调不重画错误页面；焦点、位置和条目保持 | F01/F13 | 未执行 | 待填写 |
| A13 | 规则页开始检查，重复点击或响应丢失 | 明确启动反馈；一个已知启动意图复用原请求；不重复建同范围活动任务 | R03/F09 | 未执行 | 待填写 |
| A14 | 长预处理、暂停/继续/取消、服务失联 | 请求中与真正停止分清；不伪造百分比或 ETA；断连/重试可理解 | F10 | 未执行 | 待填写 |
| A15 | 运行中打开历史任务/复核页 | 当前执行任务与查看对象分开；新增记录有提示，统计与队列时点明确 | F06 | 未执行 | 待填写 |
| A16 | 运行中输入意见时有新结果 | 不抢输入焦点；不重置批选/筛选/草稿；主动刷新能合并新增项 | F06/F13 | 未执行 | 待填写 |
| A17 | 日间/夜间规则树与复核人操作行 | 树文字可读、交互状态可辨；输入与按钮对齐，窄窗合理换行 | R04/R05 | 未执行 | 待填写 |
| A18 | 侧栏小高度或缩放 | 帮助靠下，状态/版本/主题合一；中部滚动不遮挡底部 | R06 | 未执行 | 待填写 |
| A19 | 六种单项动作 | 六按钮直接可见；确认默认句只初始化新草稿；其他动作手填；取消不追加事件 | R07 | 未执行 | 待填写 |
| A20 | 有效偏离、规则级材料审核 | 必需批准/依据字段保留；默认句不替代证据、不改变机器结论 | R07/F07 | 未执行 | 待填写 |
| A21 | 保存失败、并发版本冲突、保存并下一项 | 原草稿保留；成功后才跳；冲突有刷新/核对入口；不提交到别的任务 | F01/F02/F09 | 未执行 | 待填写 |
| A22 | 切项/切动作/切页、关闭弹窗、菜单退出与原生 X | 草稿可恢复且明确未提交；正式事件不自动增加；退出路径一致 | F02 | 未执行 | 待填写 |
| A23 | 跨页和筛选外批选 | 总批选数量、筛选内外数量和作用范围清楚；单项六按钮不会作用于全部批选 | R07 | 未执行 | 待填写 |
| A24 | 当前工程 B，查看历史任务 A 的规则/材料 | 历史冻结内容只读；准备新检查的入口明确对应 A；不误写 B | F04 | 未执行 | 待填写 |
| A25 | 修复副本、撤销副本、准备复查 | 原工程保留；承接原任务检查意图但重新核验；来源链及返回原问题入口清楚 | F05 | 未执行 | 待填写 |
| A26 | 复查缩小范围，或配置/引擎/依赖不同 | 未检查不能算消失；不满足比较条件时明确原因，不为凑闭环放宽判定 | F05 | 未执行 | 待填写 |
| A27 | 任务 completed，但规则全部 partial/blocked | 页面/报告表达执行结束和仍需处理；不出现总体通过或整改完成 | F07 | 未执行 | 待填写 |
| A28 | 零代码诊断，但仍有规则级审核/未返回结果 | 不显示“全部符合”；能从摘要进入对应列表和下一步 | F07/F08 | 未执行 | 待填写 |
| A29 | 结果搜索、统计点击、分页、返回复核 | 范围与分母明确；按对象类型显示正确动作；返回保留位置 | F08 | 未执行 | 待填写 |
| A30 | 六类意见导出 HTML/PDF/Excel | 当前意见含对象/人员/时间/决定/完整意见；长文本不静默截断；ZIP保留历史 | R08/F11 | 未执行 | 待填写 |
| A31 | 修改意见后重开旧报告、重新导出 | 旧报告保持冻结；页面提示它对应旧意见时点；新报告包含新正式意见 | F02/F11 | 未执行 | 待填写 |
| A32 | 导出目录不可写、导出中失联、报告附件缺失 | 正确区分内部生成与目标目录保存；不冒报成功；可查失败原因及保留文件 | F09/F11 | 未执行 | 待填写 |
| A33 | 同名工程、多次采集、多个修复副本、大量历史任务 | 标识/时间/版本可区分；筛选查找可用；不合并或删除历史 | F12 | 未执行 | 待填写 |
| A34 | 800×560、1280×720、1366×768及常用高分辨率；100%/125%/150% | 主动作可达、正文可读；长路径/长意见不撑坏布局；队列和弹窗焦点正确 | F13 | 未执行 | 待填写 |
| A35 | 软件升级后的旧版及旧记录 | 旧源码/发布/数据不变，新目录独立；历史缺字段显示未记录，不填当前值 | 全局约束 | 未执行 | 待填写 |

## 建议重点组合

- 工程 A / B 快速切换、请求过程中关闭备注弹窗，再查看原任务的正式记录。
- 六动作各准备一份长中文意见；断开服务后保存，重连后复用原请求核对，检查是否只追加一次。
- 点击窗口 X 与菜单退出，分别覆盖草稿已落盘、尚未落盘、提交结果未知三种状态。
- 导出含代码问题和规则审核的任务；检查 PDF 长文跨页、Excel 超长文本续页、HTML 当前意见和 ZIP 事件历史一致。
- 1280×720、1366×768，以及 800×560 最低窗口；按实际电脑补充 100% / 125% / 150% 缩放与日夜主题。
- 当前准备工程 B，打开历史 A；从 A 生成修复 / 撤销副本并准备复查；核对旧材料未误写 B、未检查项未算消失。

## 结果记录

发现的问题：________。影响的 A/R/F 编号：________。
预期：________。实际：________。可重复步骤：________。
任务 ID / 导出 ID / 工程快照：________。
日志、截图或导出证据位置：________。
结论：通过 / 未通过 / 未执行。遗留事项与下一步：________。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\用户验收清单_V1.5.0.md ==========
mtime=2026-11-12 13:57 size=3KB
# NormCheck V1.5.0 用户验收清单

产品定位：**辅助人工审查，不作为审定证据；结论由人工复核签字。** 本清单列出需要人工操作确认的项目；“冒烟”列为打包版已由执行方做过的验证（见测试记录 `05_测试/V1.5.0_20261106/P5_打包与冒烟记录.md`），仍建议用户用自己的工程复验。

| 编号 | 项目 | 操作 | 预期 | 冒烟 |
|---|---|---|---|---|
| U01 | 启动与数据目录 | 双击 `NormCheck.exe` | 窗口打开；数据在 `%LOCALAPPDATA%/NormCheck/v1.5`；V1.4 目录未被写入 | 窗口已用测试目录验证 |
| U02 | 旧数据保护 | 用 `--data-dir` 指向 `...\NormCheck\v1.4` | 被拒绝并提示旧版目录 | 自动测试 |
| U03 | 首次导入未选配置 | 导入 ECB 工程 | 显示“工程声明的平台：TMS320F28335”、“构建配置待选择”，不称“独立源码”，各说明只出现一次 | 浏览器 |
| U04 | 旧路径迁移 | 选 Release → “重新读取所选配置” → 配置窗口顶部提示 → “按根路径整体迁移” | 无需关窗口即可点击；迁移后“包含目录 12 个，其中 12 个存在” | 浏览器 |
| U05 | 缺目录提醒 | 不迁移直接开始检查 | 弹窗“10 个包含目录不存在…”，“先修复路径”默认；“仍然开始”会记入任务 | 浏览器 |
| U06 | 范围与孤立头文件 | “选择代码范围” | 14 个头文件每行一行、三选一，默认“仅文本检查”；800×560 窗口下不换成一字一行 | 浏览器 |
| U07 | 全部规则检查 | 全选规则并开始 | 388 条规则全部返回；ECB（Debug 或迁移后的 Release）约 104 发现问题 / 177 待人工核实 / 57 限定范围满足 / 50 受阻（以你的配置为准） | 浏览器 |
| U08 | 仅文本检查记录 | 打开任一语法类规则（如 SQS_165）的结果 | 规则说明写明“仅做文本类检查，本条语法类判定未覆盖这些文件（未检查，不是通过）” | 浏览器 |
| U09 | SQS_015 | 查看 SQS_015 | 仍报 `SRC/APU_IO_DD.h:475` 超长标识符 | 浏览器/普查 |
| U10 | SQS_162 说明 | 查看 SQS_162 发现 | 每条带“位域类型为 typedef 别名(如 Uint16)…” | 普查 |
| U11 | 报告导出 | 导出 HTML/PDF/Excel | 范围一节列出 14 个仅文本检查头文件；规则表范围列写明未做语法检查的头文件数；ECB 规模约 HTML 50 MB | HTML 已验证 |
| U12 | 长数据目录提示 | 用很长的 `--data-dir` 启动并开始检查 | 页面提示“路径过长”，而不是“工具链发生了变化” | 浏览器 |
| U13 | 无效路径 | 导入路径含 `?` 或 `<` | 提示“路径无效”，不是 500 | 自动测试 |
| U14 | 桌面窗口 | 窗口 X / 菜单退出 | 正常关闭，草稿与任务保存 | 桌面窗口已验证打开和关闭 |
| U15 | 引擎版本提示 | 比较 V1.5 任务与导入的旧引擎任务 | 提示引擎版本不同 | 未做 |

不在本清单内（留到后续版本）：审查页“不确定位置”面板、结果页宏展开卡片、Excel 子表、首页对仅文本检查头文件的提示。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\用户验收清单_V1.6.0.md ==========
mtime=2026-11-19 14:35 size=5.8KB
# NormCheck V1.6.0 用户验收清单

产品定位：**辅助人工审查，不作为审定证据；结论由人工复核签字。** 本清单列出建议由用户在本机确认的验收项；“内部验证”列记录交付前已完成并留存证据的验证结果（详见 `05_测试/V1.6.0_20261118/P2_前端改版与走查记录.md` 与 `P3_打包与交付验收记录.md`）。

| 编号 | 项目 | 操作 | 预期结果 | 内部验证 |
|---|---|---|---|---|
| U01 | 启动、窗口与数据目录 | 双击发布包 `NormCheck.exe` | 独立桌面窗口打开，标题“NormCheck 编码标准检查器 1.6”，侧栏徽标 `V1.6.0`；默认数据写入 `%LOCALAPPDATA%/NormCheck/v1.6`，V1.5 及更早目录未被写入 | 打包版自检、桌面探针与隔离测试目录已验证 |
| U02 | 旧版数据只读保护 | 用 `--data-dir` 指向 `...\NormCheck\v1.5` 或 `v1.4` | 拒绝启动并给出中文提示，不创建或修改旧目录 | 自动测试（`test_release_v16.py`） |
| U03 | 10-29 五步首页与首次导入 | 打开首页 → 点“选择工程目录”导入 ECB 工程 | 首页显示五步流程条；导入后原位变为“更换工程”，只读显示代码修订（如 `SVN r336`）；右侧配置卡显示“工程声明：TMS320F28335（构建配置待选择，未核验）”，**不自动选 Debug/Release**；无产品版本输入框与首页已保存工程下拉；“下一步：选择规则 →”保持禁用 | 无头 Edge `1440×900` / `800×560` 日夜双主题已验证 |
| U04 | 构建配置与旧路径迁移 | 选 `Release` → “重新读取所选配置” → “查看路径修复” → “按根路径整体迁移” | 无需关窗即可迁移，包含目录由失效变为全部存在；若将已改配置改回原值，脏状态自动清除 | Node 单测 + 无头 Edge 已验证 |
| U05 | 缺失包含目录提醒 | 保留失效包含目录直接点“开始检查” | 弹窗提示缺失数量，默认“先修复路径”；选“仍然开始”会记录在任务与主报告第二节中 | 自动测试 + 报告核验 |
| U06 | 原生代码选择与 G2 孤立头文件 | 确认配置 → 点“选择代码 ▾”选目录或 C 文件 | 取消系统窗保留原范围；选整个 ECB 目录时弹出 14 个未参与构建头文件三选一（默认“仅文本检查”）；确认后首页范围卡与底部摘要清晰标注 `14 个未参与当前构建的头文件仅做文本检查`，“下一步：选择规则 →”启用 | 无头 Edge + 自动测试 |
| U07 | 全量 388 规则普查结论 | 全选 388 条规则并完成检查（ECB Debug 或迁移后 Release） | 388 条全部返回：约 **104 发现问题 / 186 待人工核实 / 47 限定范围满足 / 51 受阻**，发现总数约 **26,143**；47 条限定范围满足均无缺前提/不确定位置漏报 | Debug & Release 双配置全量普查已验证 |
| U08 | G2 语法规则与 `SQS_378` | 单独运行 `SQS_378`；查看任一语法类规则（如 `SQS_165`/`SQS_090`/`SQS_108`）结果 | `SQS_378` 单独运行不崩溃；语法规则均明示 14 个仅文本检查头文件“未检查（不是通过）”；`SQS_067–069` 对仅文本头文件保留确定诊断 | 自动测试 + 普查已验证 |
| U09 | E3 结果页受阻原因排行 | 进入“结果总览”查看顶部“受阻原因排行”并点“筛选受阻规则” | 展示前 10 项受阻原因、影响规则数、文件数与建议；点击按钮一键筛选出对应受阻规则；规则范围列标注仅文本检查头文件数 | 无头 Edge 双视口已验证 |
| U10 | E1 复核页不确定位置定位 | 在“问题复核”打开带不确定位置的规则（如 `SQS_054` 或含 `va_arg` 的规则）并点行号按钮 | 展示“不确定位置列表”（文件、行号按钮、关联宏、原因）；点击行号直接打开源码并高亮对应行，点“回到原记录”返回 | 无头 Edge 已验证 |
| U11 | 简洁退出与草稿回滚（E01–E06） | ① 无编辑无任务点“退出程序”；② 填未提交复核备注后点退出→分别测 `Esc` 取消、“不保存并退出”、“保存草稿并退出”；③ 任务运行中点退出 | ① 直接干净退出；② 弹出简洁双按钮对话，选“不保存并退出”重启后草稿为 0，选“保存草稿并退出”可恢复；③ 运行中单独提示“继续运行 / 停止任务并退出” | Node 单测 + 无头 Edge 已验证 |
| U12 | 三格式报告导出与瘦身 | 依次导出 **HTML、PDF、Excel** 并打开查看 | 导出目录**无**冗余 `report-data.json`，同目录存在证据包 ZIP（含 `records/run.json`）；第八节与 `当前意见` 页签仅显示已提交正式复核意见；HTML ~16.4 MB、PDF ~379 KB（49 页可读）、XLSX ~2.25 MB（12 页签） | 打包版 EXE 端到端实测通过 |
| U13 | 外部历史任务只读对比（U15） | 在“检查任务”页点“加载外部历史任务文件（只读）”，选取 V1.4/V1.5 的 `run_*.json` 与当前任务对比 | 展示“外部任务只读对比（未写入本地任务库）”与引擎版本/指纹差异提示；本地 `runs/` 文件数不增加，重启不触发旧目录锁死 | 自动测试 + 无头 Edge 已验证 |
| U14 | 长数据目录与安全边界 | ① 用超长 `--data-dir`（>125 字符）启动；② 在设置中填入非法 `editor_path`（如 UNC 路径或 `cmd.exe`） | ① 日志给出 125 字符中文告警，不出现退出死锁；② 非法编辑器路径被拒绝并给出中文说明 | 自动测试（`test_p0_v16.py`） |
| U15 | 发布包完整性与合规核验 | 校验发布目录 `SHA256SUMS.txt`、检查 `licenses/web-assets/` 与 `prerequisites/运行库安装说明.md` | 全部发布文件哈希 100% 匹配；`JetBrainsMono-OFL.txt` 已收录于 `licenses/` 与 `DEPENDENCIES.json`；`运行库安装说明.md` 指向 `NormCheck.exe` | 打包后程序化全检通过 |


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\04_源码\NormCheck_V1.7.0_20261120\docs\用户验收清单_V1.7.0.md ==========
mtime=2026-11-20 11:56 size=6.5KB
# NormCheck V1.7.0 用户验收清单

产品定位：**辅助人工审查，不作为审定证据；结论由人工复核签字。** 本清单列出建议由用户在本机确认的验收项；“内部验证”列记录交付前已完成并留存证据的验证结果（详见 `05_测试/V1.7.0_20261120/Wave2_实机走查与减负验证报告.md` 与 `Wave3_打包与交付验收记录.md`）。

| 编号 | 项目 | 操作 | 预期结果 | 内部验证 |
|---|---|---|---|---|
| U01 | 启动、窗口、侧栏精简与数据目录 | 双击发布包 `NormCheck.exe` | 独立桌面窗口打开，标题“NormCheck 编码标准检查器 1.7”；左下角无“本地检查/本地草稿”红框，“软件概览”“使用说明”紧邻“界面主题”无截断；页脚 `#footer-version` 与“软件概览”显示 `V1.7.0`；默认数据写入 `%LOCALAPPDATA%/NormCheck/v1.7`，V1.6 及更早目录未被写入 | 打包版自检、桌面探针与无头 Edge 双视口已验证 |
| U02 | 旧版数据只读保护 | 用 `--data-dir` 指向 `...\NormCheck\v1.6`、`v1.5` 或 `v1.4` | 拒绝启动并给出中文提示，不创建或修改旧目录；`v1.7` 当前目录含旧 `run_*.json` 不被误锁死 | 自动测试（`test_release_v17.py`） |
| U03 | 常驻五步条与首页就地确认 | 打开首页 → 点“选择工程目录”导入 ECB 工程 → 下拉选 `Debug` → 点“确认此配置” | 五步流程条在各工作区页面常驻可点；不自动替用户选 Debug/Release；选 `Debug` 后右侧卡片就地显示“确认此配置”（0 弹窗 0 对勾），点击直接完成配置确认并自动纳入全工程默认范围与 14 个 `text_only` 孤立头（共约 5 次点击直达运行） | 无头 Edge 实机走查 + 打包版端到端冒烟已验证 |
| U04 | 首页 Release 一键迁移路径 | 在首页构建配置下拉选 `Release` → 点“一键迁移 10 项路径并确认” | 右侧卡片就地出现迁移提示与主按钮，点击后 0 弹窗、0 对勾直接按新根路径替换已存在目录并生效为 `已确认`（仅 2 次点击）；若需逐项微调可打开“完整配置” | 无头 Edge 实机走查 + Node 单测已验证 |
| U05 | 孤立头文件批处理与手动代码选择 | 点首页“[调整孤立头策略]”批量切换，或点“选择代码 ▾”选指定目录/C 文件 | 支持“全部设为仅文本检查 / 全部排除 / 全部尝试完整检查”批处理；取消原生选择窗保留原范围；首页清晰标注当前范围与孤立头策略 | Node 单测 + 无头 Edge + 自动测试已验证 |
| U06 | 规则页默认全选、预设胶囊与多章累加 | 进入“规则选择”页，先后测试预设胶囊、切换语言筛选、左树多章复选框及“开始检查” | 初始默认全选 `388/388`；5 枚预设胶囊可一键切换；切换语言/章节/关键词筛选**不清空**已选规则；左树勾选不同章可累加（如 `6+23=29`）；正常路径点击“开始检查”0 弹窗 0 对勾直启 | 无头 Edge 实机走查 + Node 单测 + 打包版端到端冒烟已验证 |
| U07 | 差异感知一键复查（`POST /api/rechecks/quick`） | 对已完成任务点“🔄 重新采集并一键复查”（分别测仅改源码与变更配置/规则） | 仅源码变化时 **1 次点击、0 弹窗、0 对勾**直接启动复查任务；配置/规则/孤立头/证据变化或工程切换配置后，返回清晰中文差异清单交由人工核对，且历史任务切配置不误报 `config_changed` | 无头 Edge 实机走查 + `test_v17_workflow.py` + 打包版端到端冒烟已验证 |
| U08 | 缺失包含目录安全红线拦截 | 保留失效包含目录直接点“开始检查” | 仍弹出缺失包含目录提醒，默认“先修复路径”；选“仍然开始”会记录在任务与主报告第二节中 | 自动测试 + 报告核验 |
| U09 | 结果总览零门卫弹窗与受阻排行 | 切至“结果总览”查看页顶横幅与“受阻原因排行” | **0 门卫拦截弹窗**直接进入；页顶展示琥珀色审计提醒横幅与“立即前往问题复核”按钮；展示受阻原因排行与仅文本检查头文件数 | 无头 Edge 实机走查 + Node 单测已验证 |
| U10 | 复核工作台三栏同框与单键内联处置 | 进入“问题复核”，填写复核人后试用 `J/K/C/F/U/D/V`、`Shift+Click` 与“按关联宏/头文件根因聚合” | `1440×900` 首屏（`scrollY=0`）左队列+中源码+右内联处置三栏同框；复核人输入框无截断且跨页面/重启自动记住；`C` 键 0 弹窗确认并跳下一条；`F` 键右侧内联展开不遮挡源码；`Shift+Click` 连选与“一键勾整组”正常 | 无头 Edge 双主题走查 + `test_v17_workflow.py` + Node 单测已验证 |
| U11 | 简洁退出与“软件概览”草稿恢复 | ① 无编辑无任务点“退出程序”；② 填未提交复核备注后点退出测保存/不保存/取消；③ 重启后进“软件概览 → 查看本地草稿” | ① 直接干净退出；② 弹出简洁双按钮对话；③ 左下角无独立草稿按钮，“软件概览”完整保留“查看本地草稿”入口 | Node 单测 + 无头 Edge 已验证 |
| U12 | 三格式报告导出与瘦身 | 依次导出 **HTML、PDF、Excel** 并打开查看 | 导出目录**无**冗余 `report-data.json`，同目录存在证据包 ZIP（含 `records/run.json`）；第八节与 `当前意见` 页签仅显示已提交正式复核意见；HTML/PDF/XLSX 均非空可读 | 打包版 EXE 端到端实测通过 |
| U13 | 外部历史任务只读对比（U15） | 在“检查任务”页点“加载外部历史任务文件（只读）”，选取 V1.4/V1.5/V1.6 的 `run_*.json` 与当前任务对比 | 展示“外部任务只读对比（未写入本地任务库）”与引擎版本/指纹差异提示；本地 `runs/` 文件数不增加，重启不触发旧目录锁死 | 自动测试 + Node 单测已验证 |
| U14 | 长数据目录与安全边界 | ① 用超长 `--data-dir`（>125 字符）启动；② 在设置中填入非法 `editor_path`（如 UNC 路径或 `cmd.exe`） | ① 日志给出 125 字符中文告警；② 非法编辑器路径被拒绝并给出中文说明 | 自动测试（`test_p0_v16.py`） |
| U15 | 发布包完整性与合规核验 | 校验发布目录 `SHA256SUMS.txt`、检查 `licenses/web-assets/` 与 `prerequisites/运行库安装说明.md` | 全部发布文件哈希 100% 匹配；`JetBrainsMono-OFL.txt` 已收录于 `licenses/` 与 `DEPENDENCIES.json`；`运行库安装说明.md` 指向 `NormCheck.exe` 与 V1.7.0 | 打包后程序化全检通过 |


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\03_设计\工作流与页面可读性审查_20261026\01_实施方案.md ==========
mtime=2026-10-26 11:39 size=17.7KB
# NormCheck 工作流与页面可读性：下一版实施方案

日期：2026-10-26  
状态：只读审查及交接已形成；本轮未实施程序修改。  
适用基线：NormCheck V1.3.0 源码；下一版建议 V1.4.0，复制日期使用实际实施日期。

## 1. 📌 给接手对话的入口

用户本次要求：在此前首页、复核和报告方案上，继续认真检查其他问题，形成完整方案和交接文档，由另一个新对话实施。核心是“工作流顺畅，页面信息给人看”。

按顺序阅读：
1. 本文件：目标、已确认范围、页面职责、数据约束和实施顺序。
2. [只读检查问题清单](./02_只读检查问题清单.md)：F01–F13 的代码依据、触发条件与处理要求。
3. [验收与交付清单](./03_验收与交付清单.md)：用户待验收场景，以及接手代理允许做的静态核对。
4. [2026-10-24 R2 既有整体方案](<E:/02_ECB/04_编码标准/03_编码标准检查器/03_设计/首页与复核改版方案_20261024_R2/整体方案.md>)及[首页效果图](<E:/02_ECB/04_编码标准/03_编码标准检查器/03_设计/首页与复核改版方案_20261024_R2/首页效果图.png>)：保留此前已确认设计，图中数据均为示例。
5. [本轮核对记录](./04_核对记录.json)：源码哈希、检查范围、匿名已有记录摘要和文档完整性。

如本方案与首版 10 月 24 日图不一致，以 R2 和本方案为准。图是布局参考，不是已运行实现，也不是实测尺寸。

## 2. 🔒 必须遵守的边界

- 当前只授权审查、设计与文档；没有在本轮复制或修改程序。下一对话收到用户实施指令后，再建立新版副本。
- 源目录：`E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023`。只读保留，不覆盖。
- 修改前完整复制并核对哈希；之后每次修改既有源文件前，保存该次旧内容到新版的 source_edit_backups。不要只把“第一次复制过整个项目”当作后续无需备份。
- 原发布包：`E:/02_ECB/04_编码标准/03_编码标准检查器/07_发布/V1.3.0_20261023`；原用户运行数据：`%LOCALAPPDATA%/NormCheck/v1.3`。均保留，不自动迁移、回写或清理。
- 新版源码、测试记录、构建和发布仍分别放 04_源码、05_测试、06_构建、07_发布；运行数据使用独立版本目录。
- 用户此前要求自行做功能验收：代理不操作桌面、不使用 computer use、不打开测试窗口，不运行真实工程检查、GUI 或单元测试。本轮也没有执行这些测试。后续若用户改变限制，以新的明确指令为准。
- 当前标准以受控 Excel/现有冻结规则为依据，保留编号、原文、来源、历史和机器结果。Word 导入及自动升版不在本轮；现有 Excel 版本管理能力可保留，但从日常主路径中收起。
- 不扩展跨文件自动改名、不重新定义规则阈值、不推翻判定算法、不替代目标编译/硬件验证、不自动认定偏离批准。
- 用户沟通以“tony老师”开头，适当用彩色标记区分重点；先核实前提、数字和来源，遇到不同意见给出理由与替代方案。
- 完成后只清理本次产生的非必要空目录/缓存。保留源码副本、原始截图、必要日志、失败记录和验证证据；不能把用户历史数据当垃圾删除。

## 3. 🧭 总体设计原则

每一屏优先回答三个问题：**我现在在处理什么？目前是什么状态？下一步能做什么？**

信息分三层：
| 层次 | 默认呈现 | 示例 |
|---|---|---|
| 操作层 | 首屏直接看到 | 工程/任务、检查范围、未完成项、主操作、保存状态 |
| 判断层 | 就近展开或弹窗 | 完整配置、规则依据、复核历史、作用范围、来源 |
| 追溯层 | 明细与证据入口 | 长路径、完整指纹、命令、原始 JSON、日志和文件清单 |

不能只把长页面内容搬到一个巨大弹窗。完整配置按“基本配置、路径与宏、识别来源、异常”组织；摘要附近保留需处理异常。

常用页面保留一个明确主动作。六个复核动作需要直接可见，但采用统一普通按钮样式和清楚文字，不做六个同样抢眼的大主按钮。成功、待处理、错误使用文字与颜色共同表达。

“一屏”是减少无效占用的目标，不能通过挤小中文字号或隐藏关键信息实现。复杂代码清单、长意见和详细证据允许合理滚动。

## 4. ✅ 已确认改动清单（不能遗漏）

| 编号 | 用户要求 | 实施决定 |
|---|---|---|
| R01 | 先读完整工程配置，再选代码范围 | 先选择实际工程根与工程身份，读取必要元数据和文件索引；再选择本次诊断范围。必要依赖保留为上下文。 |
| R02 | 首页更紧凑，配置信息放右侧 | 左侧工程/代码范围，右侧约4–7行摘要；“查看完整配置”弹窗；大统计卡合并到对应信息中，最近任务少量展示。 |
| R03 | 首页不能跳过选规则直接检查 | 首页仅“下一步：选择规则”。规则页展示本次实际选择并确认；准备好后在规则页开始检查，自动进入任务页。任务页主要负责进度与恢复，不再放整套重复的待启动配置表。 |
| R04 | 规则树文字日间黑色、夜间白色 | 跟随主题正文色；紫色保留给选中/焦点等交互状态，保留可点击反馈。 |
| R05 | 复核人输入框对齐 | 标题说明与操作行分开，输入与按钮同高对齐，窄窗口自然换行。 |
| R06 | 帮助下移、状态与底部合并 | 帮助靠侧栏底部；本地状态、版本、主题合成一块，中部可滚动，不遮挡底部。 |
| R07 | 六个复核按钮及备注弹窗 | 确认问题、误报、待判断、已修改待复查、待偏离批准、已有有效偏离直接展示；确认问题默认“问题确认待修改”，其他动作手填。 |
| R08 | 意见能进入报告 | HTML、PDF、Excel展示当前意见，ZIP保留完整历史；修复PDF缺少逐条意见的问题。 |

R03 对现状的说明：旧程序首页已有“选择检查规则”；原设计图曾错误加入“开始检查”，已在 R2 修正。此项是新版流程要求，不是本轮已改程序的声明。

## 5. 🧩 完整工作流和页面职责

正常流程：
**选择工程 → 识别/确认配置 → 选择代码范围 → 选择并确认规则 → 执行检查 → 问题复核 → 结果与报告。**

流程条可将相邻步骤合并显示，但不能跳过必要前提。侧栏仍可查看历史和帮助，不做只能往前走的封闭向导。

### 5.1 工作首页：准备本次检查

- 没有工程时只展示选择工程入口、简短引导与最近任务；不铺开全部空表单或显示误导性的0统计。
- 默认先选工程目录；“独立源码/多文件检查”作为清楚的辅助入口，并说明缺失工程配置可能影响哪些检查。
- 先识别工程身份，再选 Debug/Release。多个工程或多个同名配置必须让用户选择，不能拿找到的第一个 Debug 当作正确工程。
- 配置摘要建议：目标平台、实际编译器版本、构建配置、语言模式、包含路径数量、宏数量。未识别/仅声明/已核验分开显示。
- “查看完整配置”弹窗可核对和编辑草稿；保存并核验才更新，取消不覆盖已保存值。命名约定与规则专属证据按需进入，不在首页默认展开。
- 代码清单显示三种信息：本次是否检查、文件来源/性质、是否参与实际构建。不要把“未勾选”一律写成生成代码。
- 清单提供搜索、目录选择、选中数量和排除原因；生成代码、不可处理链接、不可读文件与排除目录有明确说明。
- 主按钮“下一步：选择规则”。前提未齐时旁边显示原因与处理入口。

### 5.2 规则选择：选择范围并准备启动

保留此前明确的交互：
- 语言/章节/小标题/等级/判据分类/能力筛选替换已选范围。
- 全选清除筛选并选全部；单条勾选微调。
- 关键词仅定位，不改变已选规则。
- 显示“列表显示多少 / 本次已选多少”，有条件隐藏的已选项仍可核对。

规则页放紧凑的工程、代码范围、标准与已选规则摘要，主操作“确认规则并开始检查”或等价的明确两阶段操作。确认要绑定当前工程、代码范围、配置、标准和实际选中规则；前后端共同验证，不只依赖一个页面布尔值。

启动前按所选规则显示：
1. 必须先修正、否则不能启动的错误；
2. 可以执行部分检查、但哪些规则将受限的情况；
3. 需要人工材料的规则和补材料入口。

不要为了减少点击而静默默认全选、沿用旧确认，或把缺材料等同于软件报错。标准版本管理、保存/加载检查方案作为次要操作；加载方案先预览变化，再提交（F03）。

### 5.3 检查任务：等待、控制、恢复

上方是正在执行的任务及真实阶段，下方是历史任务。打开历史任务时明确“正在查看历史”，不把它误当作当前运行项。

显示工程/范围简名、开始时间、阶段、已返回规则数和未完成原因；完整 ID、指纹、阶段日志折叠。暂停/取消使用真实请求与确认状态，失败保留有用恢复入口。保留活动任务去重与启动结果未知时的请求复用。

结束后主动作“进入问题复核”；结果仍可按现有提醒先看，不强迫用户完成全部人工判断才能了解结果。

### 5.4 问题复核：代码、判断、下一项

- 顶部显示当前任务与复核人，人员保存状态清楚。
- 左侧按规则组织队列，搜索和筛选可折叠，批选总数及其中筛选外数量明确。默认排序习惯不随意改变。
- 中间优先显示问题说明与检查时的代码；磁盘当前文件与检查快照不同就近提示。无代码位置的规则审核不虚构行号。
- 右侧六个动作直接可见，窄栏两列三行，空间足够三列两行。点击只打开备注弹窗。
- 弹窗包含条目、规则、位置、复核人、目标动作与备注。“确认问题”只初始化新草稿的默认句；其他五项手填，必填校验前后端一致。
- 已有有效偏离保留批准编号、证据、范围、影响、补偿措施；不能缩减成一个备注框。
- “保存并下一项”必须先提交成功再移动；仅保存留在当前项；取消不追加事件。回车快捷键、冲突、失败、切任务不串条目。
- 普通代码问题与规则级材料/受阻项显示各自目的；默认备注不代替专属审核证据。
- 运行中允许查看已有结果，但标明队列更新时点，有新项时提示刷新，不抢走正在输入的焦点（F06）。
- 草稿按任务/条目/动作保存，和正式事件分开（F02）。不把批选范围隐式应用到单项六按钮。

### 5.5 结果总览：告诉用户下一步

先显示执行状态、发现的问题、待复核、受阻和待整改，数字可进入对应列表。不要堆叠无操作意义的统计或总体合规率。

规则结果支持编号/标题/状态筛选；明确未返回规则范围。机器结论、执行完整度、人工意见、整改状态分别呈现。

导出区显示当前任务、意见更新时间、报告目录和三种格式入口。已导出记录默认显示格式、时间、当时意见状态、主报告和证据包入口；长指纹收进详情。历史导出保持冻结，意见改变后提示需要重新导出。

### 5.6 修复与复查：有始有终

建议 → 核对预览 → 生成新副本 → 准备副本复查 → 重新确认必要配置/范围 → 再检查 → 查看与原任务的关系。

复查草稿承接原任务的检查意图，并重新核验所有会变化的输入。页面明确“原任务/修复副本/复查任务”，复查完成后能回到原问题。既有比较条件保持严格，无法关联时显示原因，不能自动把未检查当作已解决（F05）。

### 5.7 软件概览和使用说明：辅助而不挤占主路径

概览保留版本、数据位置、能力边界、编辑器设置及来源入口。常见错误说明直接链接到对应配置/重采集/刷新操作。完整技术记录留在帮助或追溯层；日常操作不要求读懂 JSON、摘要指纹或内部状态码。

## 6. 📄 报告结构

主报告按以下顺序组织：
1. 工程/版本、检查范围、运行状态和待处理摘要。
2. 关键配置与影响结论的异常；详细来源可追溯。
3. 问题与建议，位置和规则对应清楚。
4. 当前复核意见：对象、决定、人员、时间、完整意见。
5. 仍受阻/待人工/待复查事项及下一步。
6. 证据和完整性索引。

HTML可展开完整明细；PDF使用可读条目和跨页布局；Excel适合筛选台账。详细历史、原始结构化数据和分析产物留在同次ZIP。长意见须完整呈现或放明确编号附录，不只保留数量、不静默截断。某些格子或页面容量不足时明确完整内容所在位置。

保留主报告与ZIP共用 export_id、冻结数据和哈希的现有机制。用户只填证据路径不能被显示为“附件已归档”。不将格式改版扩展为 Word 标准自动升版项目。

## 7. 数据与状态约束

这是实施基础，不能先改页面后再补：
| 对象 | 必须绑定或区分的内容 |
|---|---|
| 工程 | 实际工程根、工程身份、输入方式、采集版本；外部依赖的来源和授权范围 |
| 检查范围 | 相对工程根的文件选择及 scope_hash；与完整分析上下文分开 |
| 配置 | 声明值、实际使用值、识别来源、核验状态；配置变化使对应确认失效 |
| 检查意图 | 工程/快照/配置/标准/规则选择的确认组合；保存方案仅保存意图，不能保存永远有效的确认 |
| 任务 | 冻结的代码、配置、规则、来源、必要上下文和实际分析环境 |
| 复核 | 当前决定与不可覆写历史事件；草稿、提交中、已保存分别表示 |
| 修复/复查 | 原任务、修复清单、派生任务关系；新代码与范围重新核验 |
| 导出 | 同次冻结数据、意见版本/时间、主报告及证据包对应关系 |

工程根不等于递归读取所有编译产物。当前 Debug/Release 整目录排除会漏其中必要的编译数据库，应以受控元数据发现补齐；链接资源、未知路径变量、多工程配置不得静默丢弃或任意扩范围。

只改变诊断范围时，不应调用会重置工程配置的普通 importProject。配置未变可复用仍有效的核验；上下文/依赖、工具链或相关输入变化时使结果、缓存、证据与修复预览相应失效。只缩小范围不能把旧问题算已解决，也不保证分析耗时同比下降。

旧版记录不回写。新增 schema 和关联字段要有缺省显示策略；没有证据的旧字段显示“未记录”，不能拿当前值补成历史事实。

## 8. 🛠 实施优先级与顺序

新增发现中 F01–F06、F09 为 P1；F07、F08、F10–F13 为 P2。原用户 R01–R08 均是明确交付范围，不因排在 P2 附近而省略。

| 阶段 | 主要工作 | 依赖/完成条件 |
|---|---|---|
| A | 完整复制、基线核对、确定接口与新数据目录 | 旧源码和数据保持只读，备份路径明确 |
| B | 工程根/范围分离、确认失效规则、操作上下文 | R01；F01/F03/F04/F05 的对象关系先明确 |
| C | 紧凑首页、规则启动、任务与错误恢复 | R02/R03；F09/F10/F12；主路径可描述且无空转 |
| D | 复核布局、六动作、草稿、运行中队列 | R04–R07；F02/F06/F13；保存与并发约束完整 |
| E | 结果入口、意见报告、导出可读性、复查返回 | R08；F05/F07/F08/F11；页面与报告口径相同 |
| F | 静态核对、打包、交付用户验收 | 所有待实测项列出，不宣称运行通过 |

建议文件责任划分（不要求另开代理）：
- app/storage.py、build_config.py、configuration.py：工程/范围/元数据与核验。
- app/service.py、server.py、workflow.py、run_metadata.py：接口、确认、状态、草稿/关系与冻结数据。
- app/web/app.js、app.css、index.html：页面、交互、状态与文案；旧 v05 资产保留。
- app/repairs.py：复查关系承接，不放宽原修复可用条件。
- app/reports.py：当前意见和可读报告，保留同次冻结/完整证据。
- app/desktop.py、版本资源和打包脚本：原生退出/草稿协调、独立版本与交付。

## 9. ⚠️ 容易忽略的成本与取舍

- 扩大上下文会增加索引、哈希和依赖处理时间；先显示真实阶段，不能承诺选少量文件必然同比提速。
- 新快照与草稿关系涉及前后端接口，不能当作纯 CSS 改版。
- 原生关闭与页面保存是两条路径，必须一起考虑；否则菜单退出正确而点 X 仍丢输入。
- PDF展示完整意见会增加页数，这是保留可读内容的合理成本；不要重新压成十几列小字表。
- 首屏简化应减少重复信息，不能隐藏异常、删除来源或缩小字体。
- 更新工具依赖、标准导入、跨文件自动修复和整体算法扩展会扩大回归范围，本轮不顺带进行。

## 10. 下一对话的起步动作

先核对文件仍存在、V1.3 源码与核对记录是否一致，再按本方案建立新版副本。发现新的代码变化时先说明差异，不套用旧行号或旧验证结论。遇到实施细节可在已确定范围内自主处理；只有影响用户已确认行为的实质取舍才提出选择。

交付时同时给出新版目录/启动入口、完成项映射、未完成或待验收项、静态核对记录、用户测试清单和保留原版本的证明。不能只交一张页面截图或声称“全部修复”。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\03_设计\工作流与页面可读性审查_20261026\02_只读检查问题清单.md ==========
mtime=2026-10-26 11:39 size=25.7KB
# NormCheck V1.3.0 工作流与页面可读性：只读检查问题清单

日期：2026-10-26  
检查对象：`E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023`  
范围：工作首页、规则选择、检查任务、问题复核、结果总览、软件概览、使用说明，以及相关导入、保存、复查和导出接口。

## 1. 📌 结论与验证边界

本次新增整理 13 项问题或改进项，编号 F01–F13。P1 为新版交付前应处理的流程或数据状态问题，P2 为同时纳入的可读性与操作效率改进。优先级不等于已经在运行窗口复现。

- “代码确认”：从现有调用、条件分支、模板和样式可确认的现状。涉及异步先后顺序的触发路径经过静态分析，未通过运行复现。
- “已有记录确认”：只读提取现有任务 JSON 的匿名统计，没有启动检查任务，也没有修改这些记录。
- “待实测”：实际像素、滚动、键盘、缩放和操作时序效果，留给用户验收。
- 本次未运行程序、GUI、浏览器自动化、单元测试或真实工程检查；未核验 EXE 与源码的逐文件对应关系，也没有重新审计所有规则算法。
- 文件哈希核对证明源文件在本次工作前后未变化，不证明功能正确。
- 原 2026-10-24 R2 方案中用户已提出的事项仍全部保留；本文件重点记录追加检查结果。

## 2. 🔎 已有记录给出的直接提醒

在 V1.3 数据目录中只读查看了两条已保存任务的主记录：
| 匿名样本 | 任务状态 | 已选 / 返回规则 | 规则机器状态 | 子检查执行状态 |
|---|---|---|---|---|
| A | completed | 9 / 9 | 8 受阻、1 待人工 | 9 部分执行 |
| B | completed | 9 / 9 | 6 受阻、3 待人工 | 8 部分执行、1 执行受阻 |

这不说明状态算法错误：`completed` 表示任务已返回记录，和条文完成范围是不同层次。它说明日常页面必须同时呈现“执行结束”和“仍需处理的事项”，不能依靠用户自己解读绿色“已完成”。完整匿名计数保存在本目录核对记录 JSON；没有复制人员姓名、意见正文或工程源码。

## 3. 🧩 新增问题清单

### F01 · P1 · 异步返回可能覆盖已经切换的工程或页面
**依据**：[app/web/app.js:244](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:244>)、[app/web/app.js:337](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:337>)、[app/web/app.js:111](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:111>)、[app/web/app.js:397](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:397>)。对照已有保护：[app/web/app.js:61](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:61>)、[app/web/app.js:102](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:102>)、[app/web/app.js:270](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:270>)。

**现状与触发**：
- `loadProject` 没有在发起读取前冻结请求序号并在返回时判断是否仍是用户最后一次选择；快速选 A、再选 B，较晚返回的 A 可能恢复到页面。
- 确认工程返回后使用当时的 `S.snapshot` 组装响应。如果等待期间切换工程，有把旧工程响应与新快照显示混合的路径。
- 保存规则材料只在请求前检查工程，响应后直接写回全局状态；保护弱于命名约定和修改预览。
- 搜索的 220 ms 延时回调不检查当前页面；输入后立即导航，旧回调仍会调用原页面渲染。

**处理**：把工程 ID、快照 ID、配置摘要、页面/弹窗实例及请求序号作为操作上下文。旧响应可以登记在它所属的对象上，但不能覆盖新页面或混接快照；导航时取消或失效搜索回调。复用已有命名约定/修改预览的保护方式。

**验收**：A→B 快速切换、确认中切工程、保存材料后立即关闭弹窗、输入搜索后立刻离页，最后显示与用户最后动作一致。此组需要时序验收，不能宣称本轮已复现。

### F02 · P1 · 未保存输入缺少完整的草稿与退出保护
**依据**：[app/web/app.js:11](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:11>)、[app/web/app.js:81](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:81>)、[app/web/app.js:219](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:219>)、[app/web/app.js:290](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:290>)、[app/web/app.js:396](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:396>)；[app/desktop.py:291](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/desktop.py:291>)。

**现状**：单项复核草稿放在页面内存；命名、材料、批量弹窗等输入主要在 DOM 中。关闭/替换弹窗或退出窗口没有统一的未保存内容处理。原生窗口关闭直接走服务停止与窗口销毁，不会保存前端尚未提交的输入。退出文案只承诺“已保存记录”保留，不能把它理解为草稿也会保留。

**处理**：
1. 明确区分“本地草稿”“正在提交”“已保存记录”，仅正式保存追加复核事件。
2. 草稿按工程/任务/条目/目标动作隔离，记录原复核版本。采用独立新版数据目录保存可恢复草稿，不能自动恢复后提交。
3. 切项、切页保留草稿；关闭含修改的弹窗允许保留草稿或明确放弃。不要每次普通导航都弹确认框。
4. 菜单退出和原生关闭使用一致策略。已写入本地草稿可直接退出；草稿未落盘、提交结果未知时说明并提供继续等待或返回处理。
5. 导出只读取已正式保存的意见；检测到相关未提交草稿时显著说明，不能把“导出成功”当作草稿已入报告。

**验收**：长备注、六种动作切换、批量意见、弹窗取消、断开服务、正常重启恢复和原生 X 关闭均不串内容；恢复草稿不改变正式复核状态。

### F03 · P1 · 加载方案在确认前就改变选择，关闭弹窗不等于取消
**依据**：[app/web/app.js:308](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:308>)、[app/web/app.js:310](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:310>)、[app/web/app.js:311](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:311>)、[app/web/app.js:83](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:83>)。

**现状**：打开“检查方案已加载”弹窗前，规则、输出偏好、方案 ID 与确认标记已被改动；X/Esc 只关弹窗。旧方案中当前标准找不到的规则通过 `filter` 直接去掉，只有总量与标准变化提醒，没有逐条失效清单。

**处理**：先在独立草稿中预览“保留当前工程 / 恢复方案工程”及将改变的规则、配置、输出目录。用户选择后一次提交；取消保持原工作状态。失效、缺失、内容变化的规则分开列出，不能静默缩小范围。仍保留此前约定的两种方案加载方式。

**验收**：打开后取消与打开前完全一致；跨工程、旧标准、路径不存在等场景，用户能看到变化及保留/失效项。返回配置确认后能继续到原规则选择，不从头找入口。

### F04 · P1 · 历史任务与“当前工程下一次检查”的材料入口容易混淆
**依据**：[app/web/app.js:25](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:25>)、[app/web/app.js:95](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:95>)、[app/web/app.js:107](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:107>)、[app/web/app.js:109](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:109>)、[app/web/app.js:144](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:144>)。

**现状**：历史复核中的规则文本使用任务冻结版本，但规则详情中的命名约定、证据入口读取全局当前工程 `S.project/S.options/S.capabilities`。界面已有“下一次检查”和当前工程提示，但任务 A 的详情可以打开给当前工程 B 的输入，用户仍需自行辨认对象。

**处理**：历史任务页默认只读显示该任务冻结的配置与材料。另设明确动作“为此任务对应工程准备重新检查”，先核对工程/副本与当前工作草稿的区别，再进入新检查准备；不能把历史页的“补充材料”静默作用于无关工程。即使规则编号相同，也不能混用不同标准版本的证据合同。

**验收**：当前工程为 B、查看历史 A 时，所有可编辑入口明确对象；保存不会写到 B，也不会回写 A 的机器记录。新检查输入与历史意见分别保存。

### F05 · P1 · 修复副本到复查缺少专门的承接流程
**依据**：[app/web/app.js:273](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:273>)、[app/web/app.js:288](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:288>)、[app/web/app.js:361](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:361>)、[app/web/app.js:245](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:245>)；[app/service.py:160](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:160>)、[app/service.py:842](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:842>)；[app/repairs.py:242](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/repairs.py:242>)。

**现状**：“导入副本复查”调用普通工程导入，提交空配置覆盖项。规则仍取全局当前选择，而不是明确从修复来源任务承接。若用户已切换其他工程/规则，复查可能需要重新寻找原范围和手工配置。现有比较接口已经承认登记过的修复副本关系，不能误写为“完全没有副本关联”。

**处理**：建立“准备副本复查”草稿，显示原任务、修改副本、将复查的规则与文件范围、需重新识别的配置和过期证据。可以预填原任务意图，但必须重新采集、解析路径并核验；不能复制旧确认标记。记录来源任务与修复清单关联，完成后提供回到原问题及前后比较入口。缩小范围或未再执行的规则不能算问题已消失。

**验收**：从历史 A 生成副本，即使当前草稿是 B，复查仍以用户确认的 A 范围为起点。配置不可恢复时解释差异并引导补齐，不能为顺畅而跳过核验或放宽比较条件。

### F06 · P1 · 运行中复核的统计与队列刷新时点不一致
**依据**：[app/web/app.js:191](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:191>)、[app/web/app.js:247](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:247>)、[app/web/app.js:249](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:249>)、[app/web/app.js:403](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:403>)。

**现状**：运行时允许进入复核；轮询合并轻量摘要，但完整问题与规则结果通常在进入页面或任务结束时读取。统计可以更新，队列仍是较早读取的完整数据。手工刷新存在，但没有清楚显示队列时点和新增记录。

**处理**：保留运行中查看能力，显示“任务仍在执行，队列更新于……”和新增记录提示。用户点击“加载新增记录”后合并；不在输入备注、查看代码或批选时强制全页刷新。任务结束后提供稳定的完整队列，同一组统计标明对应范围/版本。

**验收**：运行中有新记录时，数字、列表和提示不互相矛盾；刷新保持当前条目、过滤条件、批选、草稿及滚动位置。

### F07 · P2 · “执行结束、已有判断、整改完成”还需要更直观的区分
**依据**：[app/web/app.js:9](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:9>)、[app/web/app.js:180](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:180>)、[app/web/app.js:229](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:229>)；[app/workflow.py:37](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/workflow.py:37>)；本文件匿名样本。

**现状**：底层和说明已区分这些概念，但绿色任务“已完成”仍是强视觉信号。记录中确有任务结束而全部规则部分执行/受阻的情况。`execution='blocked'` 在前端通用标签表没有对应中文，会回退原字符串。规则级受阻项与代码诊断同在复核队列，默认确认语可能被理解成已证明代码违规。

**处理**：任务卡主文案采用“本次执行已结束”，紧邻“仍有受阻/待人工/待整改”；规则结论、执行完整度、人工决定、整改阶段分栏。所有执行状态使用清楚中文，未知状态显示“未识别状态，查看详情”。规则级记录标明“需补材料/判断”，默认备注只表达待处理，不补足证据或改写机器结论。

**验收**：用上述匿名状态组合核对页面和报告，不能出现总体合规率、自动全部通过或“无诊断=符合”。不把后端未接受的 NOT_RUN/UNSUPPORTED 假想结果当作本次已经存在的统计错误。

### F08 · P2 · 结果列表缺少从“数字”到“下一步”的直接路径
**依据**：[app/web/app.js:227](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:227>)、[app/web/app.js:234](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:234>)、[app/web/app.js:363](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:363>)、[app/web/app.js:364](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:364>)。

**现状**：结果页按全部返回记录分页，缺少专用关键词/状态/章节筛选；统计卡不能直接筛出对应记录。“查看诊断位置”对没有代码位置的规则审核也使用相同文案。

**处理**：统计项链接到相应队列，补充规则编号/标题/状态筛选，默认突出待处理但允许查看全部。按记录类型提供“查看代码诊断”“补充审核依据”或“查看执行详情”。未返回结果的已选规则也有明确清单。带着筛选返回时保留当前位置。

**验收**：从受阻数字两步内到具体原因与下一步；零代码诊断但有规则审核时入口正确；翻页不丢筛选，筛选数与总数标明分母。

### F09 · P1 · 错误多停留在短暂提示，恢复动作不够明确
**依据**：[app/web/app.js:80](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:80>)、[app/web/app.js:84](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:84>)、[app/web/app.js:86](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:86>)、[app/web/app.js:172](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:172>)、[app/web/app.js:252](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:252>)；[app/service.py:472](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:472>)、[app/service.py:478](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:478>)、[app/service.py:709](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:709>)。

**现状**：通用异常主要弹出 6.5 秒提示；不能启动时按钮通常只有 disabled。源文件变化、配置失效、复核冲突、不可续跑等有后端文字保护，但用户要自己判断去哪个页面处理。失败后盲目重试可能重复遇到同一前提。

**处理**：阻止当前操作的问题保留在相关区域，按“发生了什么—影响什么—下一步”表达，并提供“重新采集”“去确认配置”“刷新复核记录”“新建检查”等准确入口。字段错误放在字段旁；轻量成功信息才用短暂提示。请求结果未知时先核对已有记录，复用现有启动幂等保护，不重复提交。可运行的原文检查与缺少工具链的受限语义检查要分开说明，不能一律禁止或一律写成正常。

**验收**：每个禁用主按钮都有可见原因与解决入口；错误文字保留到解决或主动关闭；重新采集后保留可核对的用户意图，旧确认和结果不冒充有效。

### F10 · P2 · 暂停与连接状态的显示需要对应真实阶段
**依据**：[app/service.py:566](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:566>)、[app/service.py:698](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:698>)；[app/web/app.js:191](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:191>)、[app/web/app.js:403](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:403>)。

**现状**：暂停请求马上写为 paused，实际工作在下次停止检查点才等待；阶段仍可能显示分析中。没有活动任务时轮询直接返回，顶栏“本地服务已连接”并非持续探测结果。这里只确认代码时序，未测量暂停延迟。

**处理**：区分“暂停请求中/已暂停”“取消请求中/已停止”，使用工作线程确认状态或明确“等待当前步骤结束”；显示最近进度时间和真实阶段，不编造剩余时间。连接状态按最近成功响应与断连结果展示，闲置时用低频轻量健康检查或“上次连接正常”，不要永久显示未经更新的在线状态。

**验收**：长预处理、暂停、继续、取消与服务停止时按钮/状态一致；没有活跃任务也能合理反映连接。恢复任务继续冻结输入，不偷偷改为当前磁盘代码。

### F11 · P2 · 报告正文和导出入口仍有面向开发数据的组织方式
**依据**：[app/reports.py:120](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/reports.py:120>)、[app/reports.py:131](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/reports.py:131>)、[app/reports.py:188](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/reports.py:188>)、[app/reports.py:396](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/reports.py:396>)；[app/web/app.js:225](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:225>)、[app/web/app.js:286](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:286>)；[app/service.py:911](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:911>)、[app/service.py:945](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:945>)。

**现状**：报告配置部分包含原始构建对象与英文字段/状态；“问题及处理建议”正文实际上主要是分组数量，逐条建议与复核理由在 detail 明细，PDF 又跳过这类表。导出历史默认显示完整路径和长指纹；选择目录后的公开保存路径与软件内部打开路径分别存在。没有实际导出样本用于本轮视觉核验。

**处理**：主报告先回答检查对象、发现什么、哪些尚未完成、谁判断了什么及下一步。配置摘要只列关键使用值与异常，原始 JSON、命令、指纹转入可追溯明细。落实用户要求的逐条当前意见，PDF 跨页/附录完整显示；保留事件历史。导出显示工程/任务、意见版本/时间、主报告+ZIP的保存位置；重新复核后提示旧报告是历史快照，不宣称自动更新。对目录复制失败区分“内部生成完成”和“目标目录未保存”，保留可核对记录。

**验收**：中文字段、长路径、长意见、零问题但有受阻、未完成任务、导出失败、连续导出与旧报告重开均可理解。主报告/ZIP必须仍来自同一冻结快照，不能为了格式简化丢失原始证据。

### F12 · P2 · 工程和任务积累后不易辨认
**依据**：[app/service.py:167](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/service.py:167>)；[app/web/app.js:122](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:122>)、[app/web/app.js:193](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:193>)、[app/web/app.js:245](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:245>)、[app/web/app.js:335](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:335>)。

**现状**：每次“重新采集工程”调用普通导入，新建 project ID；已保存工程下拉主要显示名称。历史任务有分页和元信息，但无关键词/工程/时间筛选。同名或多次采集时需逐个打开判断。

**处理**：保留历史记录，列表显示“工程名＋版本/配置＋采集时间”，提供路径展开或复制。重采集明确为同工程新快照关系，优先在新版新增关联字段而非自动合并旧记录。历史任务按工程、状态、关键词筛选，最近任务与当前查看对象分清；清除筛选与返回上次记录位置都可见。

**验收**：同名不同路径、同工程多快照、修复副本和旧版本数据可以区分；没有为整洁删除或强行合并原记录。

### F13 · P2 · 多次整页重绘与小窗口布局仍需专门验收
**依据**：[app/web/app.js:135](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:135>)、[app/web/app.js:210](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:210>)、[app/web/app.js:222](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.js:222>)；[app/web/app.css:124](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.css:124>)、[app/web/app.css:128](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/web/app.css:128>)；[app/desktop.py:152](<E:/02_ECB/04_编码标准/03_编码标准检查器/04_源码/NormCheck_V1.3.0_20261023/app/desktop.py:152>)。

**现状**：规则页已有滚动/焦点恢复，复核页多处仍用 innerHTML 重建；代码文件异步返回也可能触发全页渲染。主内容、队列、代码、处理区与弹窗均存在滚动层；窄窗口是否实际跳动或遮挡，本轮未实测。

**处理**：复核更新尽量局部渲染，记录条目、列表页、滚动与焦点；弹窗关闭返回触发按钮。六动作重排时保留清晰键盘顺序，Ctrl+Enter只作用于当前有效弹窗/条目。减少同区嵌套滚动；以可读字号和明确主操作为先，不以缩小文字强求全页一屏。

**验收**：普通窗口、800×560最低窗口、1280×720、1366×768、常用高分辨率与100%/125%/150%缩放，日/夜主题，长文件名、长中文意见、空队列等。尺寸是待验收组合，不是已通过结果。

## 4. ✅ 已核实应保留的能力，避免接手时误改

1. 旧 V1.3 首页本来是“选择检查规则”；“首页直接开始检查”出现在首版设计图，R2设计已修正，不能声称已经修改过程序。
2. 规则筛选替换已选范围、全选清除筛选、关键词仅定位，是此前用户明确确定的习惯，不改回纯筛选。
3. 当前已有启动请求幂等、活动任务去重、轻量进度轮询、复核版本检查与保存后再下一项。
4. 历史任务已有规则与来源快照；修复和撤销都创建新副本；比较接口承认已登记修复副本。
5. 窄规则页已通过弹窗提供详情，不能仅凭侧栏隐藏就判为“规则详情丢失”。
6. 报告与证据包已冻结同一份数据，原始诊断、意见历史和机器结论分开保留。这些是改版约束，不能因简化界面而删除。


========== FILE: E:\02_ECB\04_编码标准\03_编码标准检查器\03_设计\工作流与页面可读性审查_20261026\03_验收与交付清单.md ==========
mtime=2026-10-26 11:39 size=7.9KB
# NormCheck 下一版验收与交付清单

日期：2026-10-26  
对应：[实施方案](./01_实施方案.md)、[F01–F13 问题清单](./02_只读检查问题清单.md)。

## 1. 📌 谁来验证，验证到哪一层

本轮完成的是只读代码审阅、既有记录匿名计数与文件完整性核对。以下场景是下一版的待验收要求，**均不能在未执行时标为通过**。

用户此前要求自行测试。接手代理默认只做不占桌面的静态核对、依赖/版本/打包内容核对；GUI、单元测试、实际功能、真实工程、报告渲染和目标运行验收留用户执行，除非后续明确调整授权。不能把语法通过、源码哈希一致、成功打包写成“全部功能通过”。

建议每项记录：版本、操作日期、输入组合、预期、实际结果、证据位置、通过/未通过/未执行、遗留项。失败证据保留。

## 2. 🧪 工作流验收场景

| ID | 场景 | 应看到的行为 | 关联要求 |
|---|---|---|---|
| A01 | 第一次打开，没有工程 | 引导选择工程；不铺空配置/零统计；历史与帮助仍可进入 | R01/R02 |
| A02 | 工程根含 SRC、头文件、工程配置 | 读根目录后只选 SRC；必要配置/依赖仍保留，主诊断仅来自所选范围 | R01 |
| A03 | 仅有独立源码/多文件 | 入口明确；显示缺失工程信息及受限规则，不伪造已核验配置 | R01/F09 |
| A04 | 多工程、多 Debug/Release | 先选工程身份和配置；不自动拿首个同名 Debug | R01 |
| A05 | Debug/Release 内有必要编译数据库，或有外部包含/链接 | 元数据受控发现；解析来源、排除原因和无法处理项可查 | R01 |
| A06 | 配置字段修改后取消/保存/失败 | 取消不变更保存值；保存后重新核验；失败留草稿与错误入口 | R02/F02/F09 |
| A07 | 改代码范围但不改配置 | 不重新普通导入而清空配置；范围/规则确认失效关系正确；历史结果不被重算覆盖 | R01/R03 |
| A08 | 首页进入下一步，尚未选有效规则 | 首页无直接启动按钮；规则页可核对；未选规则不能启动，旧入口不能绕过确认 | R03 |
| A09 | 规则筛选、关键词、全选、单条勾选 | 保留筛选替换范围、关键词只定位的已确认语义；显示当前列表/已选范围 | R03 |
| A10 | 加载方案后取消，或方案含失效规则 | 取消不改变工程/规则/输出目录；确认前列出变化与失效编号 | F03 |
| A11 | 快速切工程 A→B；确认中切工程；保存材料后离页 | 旧响应不覆盖新上下文；工程与快照不混用 | F01 |
| A12 | 输入搜索后立即换页，或代码异步返回 | 旧回调不重画错误页面；焦点、位置和条目保持 | F01/F13 |
| A13 | 规则页开始检查，重复点击或响应丢失 | 明确启动反馈；一个已知启动意图复用原请求；不重复建同范围活动任务 | R03/F09 |
| A14 | 长预处理、暂停/继续/取消、服务失联 | 请求中与真正停止分清；不伪造百分比或 ETA；断连/重试可理解 | F10 |
| A15 | 运行中打开历史任务/复核页 | 当前执行任务与查看对象分开；新增记录有提示，统计与队列时点明确 | F06 |
| A16 | 运行中输入意见时有新结果 | 不抢输入焦点；不重置批选/筛选/草稿；主动刷新能合并新增项 | F06/F13 |
| A17 | 日间/夜间规则树与复核人操作行 | 树文字可读、交互状态可辨；输入与按钮对齐，窄窗合理换行 | R04/R05 |
| A18 | 侧栏小高度或缩放 | 帮助靠下，状态/版本/主题合一；中部滚动不遮挡底部 | R06 |
| A19 | 六种单项动作 | 六按钮直接可见；确认默认句只初始化新草稿；其他动作手填；取消不追加事件 | R07 |
| A20 | 有效偏离、规则级材料审核 | 必需批准/依据字段保留；默认句不替代证据、不改变机器结论 | R07/F07 |
| A21 | 保存失败、并发版本冲突、保存并下一项 | 原草稿保留；成功后才跳；冲突有刷新/核对入口；不提交到别的任务 | F01/F02/F09 |
| A22 | 切项/切动作/切页、关闭弹窗、菜单退出与原生 X | 草稿可恢复且明确未提交；正式事件不自动增加；退出路径一致 | F02 |
| A23 | 跨页和筛选外批选 | 总批选数量、筛选内外数量和作用范围清楚；单项六按钮不会作用于全部批选 | R07 |
| A24 | 当前工程 B，查看历史任务 A 的规则/材料 | 历史冻结内容只读；准备新检查的入口明确对应 A；不误写 B | F04 |
| A25 | 修复副本、撤销副本、准备复查 | 原工程保留；承接原任务检查意图但重新核验；来源链及返回原问题入口清楚 | F05 |
| A26 | 复查缩小范围，或配置/引擎/依赖不同 | 未检查不能算消失；不满足比较条件时明确原因，不为凑闭环放宽判定 | F05 |
| A27 | 任务 completed，但规则全部 partial/blocked | 页面/报告表达执行结束和仍需处理；不出现总体通过或整改完成 | F07 |
| A28 | 零代码诊断，但仍有规则级审核/未返回结果 | 不显示“全部符合”；能从摘要进入对应列表和下一步 | F07/F08 |
| A29 | 结果搜索、统计点击、分页、返回复核 | 范围与分母明确；按对象类型显示正确动作；返回保留位置 | F08 |
| A30 | 六类意见导出 HTML/PDF/Excel | 当前意见含对象/人员/时间/决定/完整意见；长文本不静默截断；ZIP保留历史 | R08/F11 |
| A31 | 修改意见后重开旧报告、重新导出 | 旧报告保持冻结；页面提示它对应旧意见时点；新报告包含新正式意见 | F02/F11 |
| A32 | 导出目录不可写、导出中失联、报告附件缺失 | 正确区分内部生成与目标目录保存；不冒报成功；可查失败原因及保留文件 | F09/F11 |
| A33 | 同名工程、多次采集、多个修复副本、大量历史任务 | 标识/时间/版本可区分；筛选查找可用；不合并或删除历史 | F12 |
| A34 | 800×560、1280×720、1366×768及常用高分辨率；100%/125%/150% | 主动作可达、正文可读；长路径/长意见不撑坏布局；队列和弹窗焦点正确 | F13 |
| A35 | 软件升级后的旧版及旧记录 | 旧源码/发布/数据不变，新目录独立；历史缺字段显示未记录，不填当前值 | 全局约束 |

A34 是建议覆盖组合，不要求机械穷举所有排列。优先覆盖用户实际分辨率/缩放，以及最窄和最低窗口的边界。

## 3. 接手代理可先做的静态核对

- 把 R01–R08 和 F01–F13 映射到具体变更文件，未处理项明确保留。
- 检查新旧源码副本、逐次修改前备份、版本资源、运行目录和发布目录隔离。
- 核对前后端字段、规则确认组合、状态中文映射和异常码；不能前端必填后端仍允许空值。
- 核对所有保存、导出、复制、复查和异步返回的对象身份、版本、错误处理。
- 核对旧任务读取的缺省策略，不把当前工程值补到历史对象。
- 核对导出模板使用同一份冻结对象，当前意见与历史事件分开，不遗漏规则级意见。
- 如进行纯语法解析或打包完整性检查，单独写明检查对象和结果；不要启动应用模块产生运行数据。
- 本轮未执行 GUI/功能/单元测试的限制应在发布说明中如实保留。

## 4. 📦 推荐交付结构

保留现有项目分区，并新增对应实际实施版本：
- 04_源码：新版完整源码副本。
- 05_测试：基线清单、修改前备份、静态核对记录、用户验收表及必要失败日志。
- 06_构建：可追溯构建配置和必要构建产物。
- 07_发布：新版独立包、启动说明、变更清单、用户测试清单。
- 新运行数据目录：独立于 v1.3；未经用户明确要求不迁移历史。

交付报告必须回答：改了哪些事项、旧版是否保留、验证到哪一层、还有哪些必须由用户实测、失败后如何回退。回退指重新使用保留旧版，不覆盖新版或旧数据。

