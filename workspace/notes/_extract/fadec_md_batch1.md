
========== FILE: E:\01_FADEC\00_FADEC\fadec-yh9.23\app_for_avionics_integration\README.md ==========
# Fadec App

这是 FADEC（APU）嵌入式应用代码仓库，包含控制算法、底层 MCU 启动代码与硬件绑定逻辑。

主要目录概览：

- `KCG/`：由 SCADE 生成的控制算法代码（自动生成，勿手动编辑）。
- `firmware/`：DSP2833x 底层引导与外设寄存器封装。
- `user/`：系统初始化、ISR、ARINC-429 解析、NVM、BIT 测试与应用逻辑。

快速构建（Windows）示例：

- 构建：`cd Debug && make`（生成 `FadecApp.out` 和 `FadecApp.hex`）。
- 烧录：使用生成的 `FadecApp.hex` 与 `cmd/F28335_APP_FLASH.cmd`（或 `_FILL` 变体）。
- 调试：使用 CCS + JTAG，调试入口 `main` 和 20 ms 定时中断 `TimerISR`。


========== FILE: E:\01_FADEC\00_FADEC\fadec-yh9.23\app_for_avionics_integration\docs\RS422组包设计.md ==========
# RS422 组包设计

> 本文描述 FADEC 与 ESC 之间 RS-422 总线 32 位数据帧的组包 / 解包设计。
> 帧布局依据《FADEC与ESC交互协议_更新版.docx》第 7.2 节（表 1 / 表 2）；
> 回绕测试流程依据最新低级需求（简化两步流程），并以 `RS422Protocol.c` 当前实现为准。

## 需求输入

**表 RS-422 总线接口**

| 信号名 | 详细说明                 |
| :----- | :----------------------- |
| RX+    | RS-422 通信 FADEC 接收正 |
| RX-    | RS-422 通信 FADEC 接收负 |
| TX+    | RS-422 通信 FADEC 发送正 |
| TX-    | RS-422 通信 FADEC 发送负 |

FADEC 应该发送的 RS-422 总线数据帧应包含下列信号：
1）起动机使能（STARTER ENABLE）：Boolean 类型
2）TAP 指令（STARTER TAPPED CMD）：Boolean 类型
3）燃油泵控制信号（FUEL CMD）：7 位无符号整数，单位 mA
4）起动机转速控制（STARTER SPEED CTRL）：7 位无符号整数，单位 %
5）回绕测试指令：8 位
6）设备状态：2 位

FADEC 应接收的 RS-422 总线数据帧应包含下列信号：
1）ESC 初始化状态：Boolean 类型
2）ESC 超温告警指示信号：Boolean 类型
3）BSG 相间短路指示信号：Boolean 类型
4）BSG 发电电压过低指示信号：Boolean 类型
5）燃油滤堵塞指示信号：Boolean 类型
6）燃油滤堵塞信号器故障指示信号：Boolean 类型
7）燃油泵电机相间短路指示信号：Boolean 类型
8）BSG 超温指示信号：Boolean 类型
9）TAP 请求（TAPPED REQUEST）：Boolean 类型
10）回绕测试指令：8 位
11）设备状态：2 位

RS-422 总线通信速率应满足：波特率为 115200 bps。
RS-422 总线数据传输周期应满足：500 ms ± 50 ms。

## 组包设计

### 通用参数

- 数据帧位数：32 位固定帧
- 帧头：5 位
- 帧校验：奇校验（bit32），覆盖 bit1~bit31
- 帧传输顺序：先传低位，后传高位（bit1 最先，bit32 最后）
- 总线数据传输周期：500 ms ± 50 ms（20 ms 中断计数 25 拍）
- UART 字节顺序：低字节先发，高字节后发，每字节内部 UART 自带 LSB-first

> 帧头取值约定：协议按 bit1→bit5 的高低位顺序描述，代码以 bit1 为 LSB 直接比较。
> FADEC→ESC 帧头 (1 1 1 0 1) ⇒ 代码常量 `RS422_HEADER_FADEC_TO_ESC = 0x17`；
> ESC→FADEC 帧头 (1 1 1 1 0) ⇒ 代码常量 `RS422_HEADER_ESC_TO_FADEC = 0x0F`。
> 位序号在代码中统一按 0 基址存储（bit1 ⇒ shift 0），宏定义见 `RS422Protocol.h`。

### FADEC → ESC 帧

| 位序号   | 信号名            | 说明                                           |
| -------- | ----------------- | ---------------------------------------------- |
| bit1~5   | 报文头            | (1 1 1 0 1)，代码值 0x17                        |
| bit6     | Starter Enable    | 0=False, 1=True                                |
| bit7     | Tapped CMD        | 0=False, 1=True                                |
| bit8~14  | Fuel CMD          | 7 位无符号整数，单位 mA，权重 1/2/4/8/16/32/64 |
| bit15~21 | Starter Speed CMD | 7 位无符号整数，单位 %，权重 1/2/4/8/16/32/64  |
| bit22~29 | 回绕测试指令      | 8 位（正常通信填 0，回绕测试填 0xFF/0x00）      |
| bit30~31 | 设备状态          | 00 正常 / 01 自检中 / 10 故障 / 11 回绕测试中  |
| bit32    | 校验帧            | 奇校验，覆盖 bit1~bit31                        |

### ESC → FADEC 帧

| 位序号   | 信号名               | 说明                                            |
| -------- | -------------------- | ----------------------------------------------- |
| bit1~5   | 报文头               | (1 1 1 1 0)，代码值 0x0F                        |
| bit6     | ESC 初始化状态       | 0=未完成初始化, 1=已完成初始化                  |
| bit7     | ESC 超温告警         | 0=正常, 1=超温                                  |
| bit8     | BSG 相间短路         | 0=正常, 1=短路                                  |
| bit9     | BSG 发电电压过低     | 0=正常, 1=过低                                  |
| bit10    | 燃油滤堵塞           | 0=正常, 1=堵塞                                  |
| bit11    | 燃油滤堵塞信号器故障 | 0=正常, 1=故障                                  |
| bit12    | 燃油泵电机故障       | 0=正常, 1=故障                                  |
| bit13    | BSG 超温             | 0=正常, 1=超温                                  |
| bit14    | Tapped REQ           | 0=False, 1=True                                 |
| bit15~21 | 保留                 | 填 0                                            |
| bit22~29 | 回绕测试指令         | 8 位（ESC 回绕时回传与 FADEC 相同的数据）        |
| bit30~31 | 设备状态             | 00 正常 / 01 上电自检中 / 10 故障 / 11 回绕测试中 |
| bit32    | 校验帧               | 奇校验，覆盖 bit1~bit31                         |

### 设备状态编码（FADEC 侧，bit30~31）

`RS422DataSet()` 按以下优先级组包设备状态字段：

| 条件（自上而下判断）                     | (bit30,bit31) | 含义       |
| ---------------------------------------- | ------------- | ---------- |
| 回绕测试未完成                            | (1,1)         | 回绕测试中 |
| 回绕测试完成 且 存在 FADEC 故障           | (1,0)         | 故障       |
| 回绕测试完成 且 处于 IBIT 状态            | (0,1)         | 自检中     |
| 回绕测试完成 且 非上电状态（正常运行）     | (0,0)         | 正常       |
| 回绕测试完成 且 处于上电状态              | (1,1)         | 回绕测试中 |

- “存在 FADEC 故障” = FC256 / FC257 / FC258 / FC273 / FC274 任一为 TRUE。
- 正常通信时回绕测试指令字段（bit22~29）恒为 0。

## 回绕测试流程（最新低级需求，代码实现为准）

回绕测试在 FADEC 进入运行类状态（IBIT / Start / Run / Cooldown / Shutdown）且收到
ESC 初始化完成（bit6，`I_ESCInitStatus == TRUE`）后启动，采用**两步流程**：

1. **发送回绕测试开始指令**（`I_RS422WrapTestWait == FALSE` 时）：
   - 组包：帧头 (1 1 1 0 1)，bit6~21 = 0，**bit22~29 = 0xFF**，(bit30,bit31) = (1,1)，bit32 = 奇校验；
   - 发送后设置 `I_RS422WrapTestStart = TRUE`、`I_RS422WrapTestWait = TRUE`。
2. **等待 ESC 回波并判定完成**（`I_RS422WrapTestWait == TRUE` 且 `I_RS422WrapTestComplete == FALSE` 时）：
   - 每个周期检查接收帧 bit22~29；
   - 当接收到 **bit22~29 == 0xFF** 的回波，判定回绕测试完成，设置 `I_RS422WrapTestComplete = TRUE`；
   - 发送**回绕测试完成指令**：帧头 (1 1 1 0 1)，bit6~31 = 0（bit22~29 = 0x00，(bit30,bit31) = (0,0)），bit32 = 奇校验；
   - 若尚未收到回波，则本周期不做处理，等待下一周期。

### 状态复位（WatchState）

当 `FADECState == C_WatchState` 时，`RS422Deal()` 复位回绕测试相关状态，保证下次进入
运行状态时从头开始：

- `I_RS422WrapTestWait = FALSE`、`I_RS422WrapTestComplete = FALSE`、`I_RS422WrapTestStart = FALSE`；
- 清零 ESC 初始化超时计数、回绕测试超时计数；
- `I_RS422ESCInitFault = FALSE`、`I_RS422LoopbackFault = FALSE`。

### 超时与故障

| 故障                       | 触发条件（持续 5 s = 250 × 20 ms）                              | 输出                     |
| -------------------------- | ---------------------------------------------------------------- | ------------------------ |
| ESC 初始化超时             | Start 状态下 `I_ESCInitStatus` 一直为 FALSE                      | `I_RS422ESCInitFault`（用户层）/ FC506（KCG） |
| 回绕测试超时               | `I_RS422WrapTestWait == TRUE` 且 `I_RS422WrapTestComplete == FALSE` | `I_RS422LoopbackFault`（用户层）/ FC505（KCG） |

KCG 侧故障锁存逻辑（`RS422Logic_RS422.c`）：

- **FC505（RS-422 串口通信故障）**：`(I_RS422WrapTestStart && !I_RS422WrapTestComplete)` 持续
  5 s 且超时时刻处于 Start 状态，**或** `I_422InvalidData5Times == TRUE`。
- **FC506（ESC 设备故障）**：Start 状态下 Start Output 已置 True 并持续 5 s，但
  `I_RS422WrapTestStart == FALSE`（即一直未收到 ESC 初始化完成、未发起回绕测试）。

> 说明：`I_RS422ESCInitFault` / `I_RS422LoopbackFault` 为用户层诊断标志，当前仅在本文件内
> 置位/复位，未送入 KCG 模型；对外故障上报以 KCG 的 FC505 / FC506 为准。


## 传输故障处理

- 当接收到的 RS-422 总线数据帧出现奇偶校验失败 **或** (Bit30 XOR Bit31)==1 时，应丢弃该数据帧。
- `RS422DataCheck()` 实现：
  - 帧头不为 0x0F（ESC→FADEC）的帧直接丢弃，不参与后续统计；
  - 统计 32 位中 1 的个数置 `I_422Parity`（奇数个 1 为 TRUE）；
  - `RS422NormalData = I_422Parity && (bit30==0) && (bit31==0)`，仅当 `RS422NormalData == TRUE`
    时调用 `RS422Parse()` 解包；
  - 当（校验失败 或 bit30≠bit31）**且** 回绕测试已完成时递增丢弃计数，连续 5 次后
    置 `I_422InvalidData5Times = TRUE`（触发 FC505）。
- 回绕测试进行中的回波帧由 `RS422WrapTest()` 直接读取原始 32 位数据判定，不经过
  `RS422Parse()`（此时 ESC 设备状态为 (1,1)，`RS422NormalData` 为 FALSE）。

## 关键变量（监控 / 调试）

| 变量                       | 类型   | 作用                                   | 置位 / 复位时机                          |
| -------------------------- | ------ | -------------------------------------- | ---------------------------------------- |
| `I_ESCInitStatus`          | bool   | ESC 初始化状态（RX bit6）              | `RS422Parse()` 解析                      |
| `I_RS422WrapTestStart`     | bool   | 已发出回绕开始指令                     | Step1 置 TRUE；WatchState 复位           |
| `I_RS422WrapTestWait`      | bool   | 正在等待 ESC 回波                      | Step1 置 TRUE；WatchState 复位           |
| `I_RS422WrapTestComplete`  | bool   | 回绕测试完成                           | 收到 0xFF 回波置 TRUE；WatchState 复位   |
| `I_RS422LoopbackRx`        | Uint8  | 解析到的回绕字段（RX bit22~29）        | `RS422Parse()` 写入（回绕中不更新）      |
| `I_RS422LoopbackTx`        | Uint8  | **当前未使用**（预留，可用于记录发送值） | 无                                       |
| `I_RS422ESCInitFault`      | bool   | ESC 初始化超时（用户层诊断）           | 5 s 超时置 TRUE；WatchState 复位         |
| `I_RS422LoopbackFault`     | bool   | 回绕测试超时（用户层诊断）             | 5 s 超时置 TRUE；WatchState 复位         |
| `I_422InvalidData5Times`   | bool   | 连续 5 次无效数据                      | `RS422DataCheck()` 置位                  |

> 调试建议：要在线验证“发 0xFF → 收 0xFF → 回 0x00”的完整过程，可观察
> `I_RS422WrapTestStart / Wait / Complete` 三个标志的翻转顺序；如需直接抓取发送/接收的回绕
> 字节值，可启用预留变量 `I_RS422LoopbackTx`（在 Step1 写 0xFF、Step2 完成时写 0x00）配合
> `I_RS422LoopbackRx` 观察。

## 实现文件

- `FadecApp/app/user/RS422Protocol.c`：组包（`RS422DataSet`）、解包（`RS422Parse`）、
  数据校验（`RS422DataCheck`）、回绕测试（`RS422WrapTest`）、周期调度（`RS422Deal`）。
- `FadecApp/app/user/RS422Protocol.h`：帧头 / 位段宏定义与接口声明。
- `FadecApp/app/user/interface/TestUartInterface.c`：`RS422SendData` / `RS422ReadData`
  字节级收发（SCI-C，115200，8N1）。
- `FadecApp/app/user/AppGlobals.h` / `main.c`：全局变量声明与初始化。
- `FadecApp/app/user/isr.c`：20 ms 定时中断 `TimerISR` 调用 `RS422Deal`。
- `FadecApp/app/KCG/RS422Logic_RS422.c`：FC505 / FC506 及 ESC 故障锁存、TappedReqValid 仲裁。


========== FILE: E:\01_FADEC\00_FADEC\fadec-yh9.23\app_for_avionics_integration\testcase\FADEC测试构型与Excel工作表映射关系.md ==========
# FADEC 测试构型与 Excel 工作表映射关系

[`FADEC测试构型规划.xlsx`](./FADEC测试构型规划.xlsx) 是测试构型发送字段的数据源。每个构型的 `sendUartAllPacket.c` 应按对应工作表中的行顺序发送字段，并按 `BOOL` 、`INT` 和 `DOUBLE` 分组。

| Excel 工作表 | 测试构型代码目录 | CCS 构建构型 |
| --- | --- | --- |
| `离散输入&故障管理` | `testcase/DiscreteInput` | `DiscreteInput_Test_REAL` / `DiscreteInput_Test_DEVBOARD` |
| `模拟输入-转速+EGT` | `testcase/AnalogInput1` | `AnalogInput1_Test_REAL` / `AnalogInput1_Test_DEVBOARD` |
| `模拟输入-其他` | `testcase/AnalogInput2` | `AnalogInput2_Test_REAL` / `AnalogInput2_Test_DEVBOARD` |
| `A429输入` | `testcase/A429Input` | `A429Input_Test_REAL` / `A429Input_Test_DEVBOARD` |
| `状态管理` | `testcase/StateManage` | `StateManage_Test_REAL` / `StateManage_Test_DEVBOARD` |
| `离散输出-1` | `testcase/DiscreteOutput1` | `DiscreteOutput1_Test_REAL` / `DiscreteOutput1_Test_DEVBOARD` |
| `离散输出-2` | `testcase/DicreteOutput2` | `DiscreteOutput2_Test_REAL` / `DiscreteOutput2_Test_DEVBOARD` |
| `模拟输出-其他供油` | `testcase/AnalogOutput` | `AnalogOutput_Test_REAL` / `AnalogOutput_Test_DEVBOARD` |
| `模拟输出-起动供油` | `testcase/AnalogOutputStartFuelSupply` | `AnalogOutputStartFuelSupply_Test_REAL` / `AnalogOutputStartFuelSupply_Test_DEVBOARD` |
| `模拟输出-起动机转速+故障` | `testcase/AnalogOutputAndFault` | `AnalogOutputAndFault_Test_REAL` / `AnalogOutputAndFault_Test_DEVBOARD` |
| `A429输出-1` | `testcase/A429Output1` | `A429Output1_Test_REAL` / `A429Output1_Test_DEVBOARD` |
| `A429输出-2` | `testcase/A429Output2` | `A429Output2_Test_REAL` / `A429Output2_Test_DEVBOARD` |


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\README.md ==========
# Fadec App

这是 FADEC（APU）嵌入式应用代码仓库，包含控制算法、底层 MCU 启动代码与硬件绑定逻辑。

主要目录概览：

- `KCG/`：由 SCADE 生成的控制算法代码（自动生成，勿手动编辑）。
- `firmware/`：DSP2833x 底层引导与外设寄存器封装。
- `user/`：系统初始化、ISR、ARINC-429 解析、NVM、BIT 测试与应用逻辑。

快速构建（Windows）示例：

- 构建：`cd Debug && make`（生成 `FadecApp.out` 和 `FadecApp.hex`）。
- 烧录：使用生成的 `FadecApp.hex` 与 `cmd/F28335_APP_FLASH.cmd`（或 `_FILL` 变体）。
- 调试：使用 CCS + JTAG，调试入口 `main` 和 20 ms 定时中断 `TimerISR`。


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\architecture\software_architecture.md ==========
# 软件架构图说明

本目录给出 FADEC App 的软件架构图。调用树关注“函数调用顺序”，架构图关注“模块分层、外部边界、接口关系和运行数据流”。

参考软硬件接口框图后，当前版本把外部硬件边界细化为：PCB采集/存储/通信、看门狗FPGA、独立超转FPGA、执行机构输出、输出回采。

## 图文件

- `hardware_interface_context.svg`：软硬件接口上下文图，适合作为架构文档首页。它回答“软件和哪些外部硬件交互、交互什么信号”。
- `software_architecture.svg`：软件组件视图，展示外部硬件、DSP底层固件、`user/`平台软件、`KCG/`控制算法、诊断日志调试之间的关系。
- `software_architecture_presentation.svg`：汇报版彩色分层图，适合放入 Word/PPT 或评审材料；它弱化函数级箭头，突出层次、模块和主数据流。
- `runtime_data_flow.svg`：20ms周期运行数据流，展示 `TimerISR` 中输入采集、KCG控制、输出发送、日志/NVM/看门狗之间的数据流。
- `development_view.svg`：开发视图，展示源码目录、生成代码、DSP底层支持、链接命令文件、目标配置、测试资料和输出制品之间的关系。
- `.dot` 文件是源文件，可用 Graphviz 重新生成 SVG。

## 当前分层

- 外部硬件 / PCB接口边界：PCB采集与存储、看门狗FPGA、独立超转FPGA、执行机构输出、输出回采。
- `firmware/`：DSP2833x 寄存器定义和底层外设支持，包括 SysCtrl、GPIO、PIE、Timer、SPI、SCI、XINTF、EPWM。
- `user/` 调度入口：`main.c`、`isr.c`、`InitInterface.c`，负责上电初始化、20ms周期调度和外部中断注册。
- `user/` 硬件接口与数据适配：A429、Analog、Discrete、RS422/RS485、DMM、NVM、Dog 等模块，负责把硬件数据转换为全局输入变量或输出驱动。
- `KCG/`：SCADE生成控制算法边界，顶层为 `FADECController`，内部只展示关键一层。
- `user/` 诊断日志调试：`BITTest`、`Log`、`DebugCmdHandle`、`DebugInject`、`sendUartAllPacket`。

## 建议读图顺序

1. 先看 `hardware_interface_context.svg`，确认软硬件接口范围是否和接口框图一致。
2. 如果是评审/汇报，优先看 `software_architecture_presentation.svg`。
3. 如果是工程追踪，再看 `software_architecture.svg`，确认这些接口在代码里分别落到哪些模块。
4. 最后看 `runtime_data_flow.svg`，确认20ms周期里输入、控制、输出、日志、NVM、看门狗的时序关系。
5. 如果要交付给开发/测试人员，再看 `development_view.svg`，确认源码目录和构建输入输出关系。

## 4+1视图映射

参考资料提到的 4+1 视图可以映射到本项目当前产物：

- 场景视图：`runtime_data_flow.svg` 和 `docs/calltree/` 下的关键调用树。
- 逻辑视图：`software_architecture.svg`。
- 物理视图：`hardware_interface_context.svg`，并结合原始软硬件接口框图。
- 处理视图：`runtime_data_flow.svg`，重点描述 20ms 周期任务和中断驱动流程。
- 开发视图：`development_view.svg`。

## 画法取舍

软件架构图不要试图把所有函数都塞进一张图。函数级关系已经由 `docs/calltree/` 下的调用树承担；架构图应回答更高层的问题：

- 系统边界是什么：本项目的软件边界是 FADEC App，外部边界是 PCB接口、看门狗FPGA、独立超转FPGA、执行机构和输出回采。
- 模块职责是什么：`firmware/` 负责DSP底层寄存器和外设，`user/` 负责调度、硬件适配、诊断日志调试，`KCG/` 负责控制算法。
- 数据如何流动：外部输入经硬件适配层进入全局输入和 `FADECControlOut` 上下文，KCG周期算法生成输出结构，再由 user 层驱动硬件输出。
- 图的粒度是否一致：同一张图中尽量保持“模块/组件”粒度，不混入过多具体函数；关键函数只作为模块说明出现。

因此当前采用四类图而不是一张大图：

- 上下文图：回答“软件和谁交互”。
- 组件图：回答“软件内部如何分层、外部接口落在哪些模块”。
- 汇报版分层图：回答“评审时如何快速看懂系统层次和主数据流”。
- 运行数据流图：回答“20ms周期里数据和控制如何流动”。
- 开发视图：回答“源码目录、构建输入和输出制品如何组织”。

## 重新生成

```powershell
& "C:\Program Files\Graphviz\bin\dot.exe" -Tsvg .\docs\architecture\hardware_interface_context.dot -o .\docs\architecture\hardware_interface_context.svg
& "C:\Program Files\Graphviz\bin\dot.exe" -Tsvg .\docs\architecture\software_architecture.dot -o .\docs\architecture\software_architecture.svg
& "C:\Program Files\Graphviz\bin\dot.exe" -Tsvg .\docs\architecture\runtime_data_flow.dot -o .\docs\architecture\runtime_data_flow.svg
& "C:\Program Files\Graphviz\bin\dot.exe" -Tsvg .\docs\architecture\development_view.dot -o .\docs\architecture\development_view.svg
```

`software_architecture_presentation.svg` 是手工排版的静态 SVG，不需要 Graphviz 渲染。


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\calltree\README.md ==========
# Call Tree Outputs

Generated call trees use project-defined C functions from `user/`, `firmware/`, and `KCG/`.
KCG expansion is intentionally depth-limited so generated SCADE code stays readable.

## Files

- `main.md` / `main.dot`: roots `main`
- `timer_isr.md` / `timer_isr.dot`: roots `TimerISR`
- `interrupts.md` / `interrupts.dot`: roots `OpenInterrupt, OverSpeedISR, InputVoltageLow11_5V, InputVoltageLow18V, RunTimeError20ms`
- `kcg_boundary.md` / `kcg_boundary.dot`: roots `FADECController`
- `runtime_overview.md` / `runtime_overview.dot`: roots `main, TimerISR, OpenInterrupt, Log`

## Module Counts

- `user`: 209 functions
- `firmware`: 18 functions
- `KCG`: 360 functions


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\calltree\runtime_overview.md ==========
# runtime_overview

Legend: `[KCG]` marks SCADE-generated code; `[truncated]` marks the configured depth boundary.

- main
  - InitSysCtrl
    - InitPll
    - InitPeripheralClocks
  - InitPieInterrupt
    - InitPieCtrl
    - InitPieVectTable
  - RamFunLoad
    - MemCopy
  - InitFlash
  - InitGpio
  - InitXintf
    - InitXintf16Gpio
  - Init20msDetection
  - InitWatchDog
  - FeedDog
  - InitSpiA
    - InitSpiAGpio
  - DRV_InitUartB
    - DRV_InitUartBGpio
  - InitRS485
    - InitTestUart
    - InitDMMUart
      - InitUartBGpio
  - RS422_Init
    - InitUartCGpio
  - InitDiscreteInput
    - Feed_Dog
  - InitA429
    - Feed_Dog
  - A429LabelFilterSet
    - A429LabelFilterClear
    - A429LabelFilterSetTable
    - A429LabelFilterUpdate
      - Feed_Dog
  - InitADChip
    - ADChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - InitSpeedInjectionGpio
  - InitDDS
    - DDSChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - InitAnalogOutput
  - InitFlashChip
  - InitEPWM
    - EPWMChannelSet
  - FADECController_init [KCG]
    - StartSequence_init_StateManage [KCG / truncated]
    - NVM_init_FaultManage [KCG / truncated]
    - NonSpecificChannelBITLogic_init_NonSpecificChannelBIT [KCG / truncated]
    - RS422Logic_init_RS422 [KCG / truncated]
    - StateTransition_init_StateManage [KCG / truncated]
    - BITFinish_init_FaultManage [KCG / truncated]
    - OutSigCtrl_init [KCG / truncated]
    - InputSigProc_init [KCG / truncated]
  - InitSoftwareVariable
  - A429LabelStatusInit
  - A429LabelRecvFlagInit
  - A429LabelParityFlagInit
  - DiscreteInputSTIMTestCapture
    - DiscreteInputSTIMTest
      - Feed_Dog
  - NVMBITTest
    - NVMWrite
    - NVMRead
  - LogInforRead
    - SoftwareVersion
  - NVMAPUCycleRead
  - NVMAPUHourRead
  - StackOverFlowBITTest
  - ADConvertBITTest
    - ADChipRead
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - ADChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - OSFaultBITTest
  - CycleInform_Start
  - InitTimer
    - ConfigCpuTimer
  - OpenInterrupt
  - FindEarliestNode
  - InitFCFlag
  - Log
    - NewFaultOperator
      - CreateNode
      - LogWarningFault
        - NVMWrite
      - LogStopFault
        - NVMWrite

- TimerISR
  - Detection20msToggel
  - sendUartAllPacket
    - UARTTest_SendPacket
      - UARTTest_ComputeChecksum
      - DRV_SendUartData
        - TerminalRS485Send
        - DRV_SetUartBTxEnable
    - Feed_Dog
  - A429LabelRecvFlagInit
  - TerminalRS485Read
  - A429LoopBackTest
    - FeedDog
  - DiscreteInputSTIMTestCapture
    - DiscreteInputSTIMTest
      - Feed_Dog
  - NVMBITTest
    - NVMWrite
    - NVMRead
  - ADConvertBITTest
    - ADChipRead
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - ADChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - OSFaultBITTest
  - IBITFinishSend
    - TerminalRS485Send
  - DiscreteInputCapture
    - DiscreteInputValueGet
  - DiscreteOutputCapture
    - ADC2ChanSwitch
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - Feed_Dog
    - DebugInject_IsInjected
  - AnalogInputCapture
    - GetOverSpeedMode
    - AnalogInputGetSpd1
    - AnalogInputGetSpd2
    - AnalogInputSpeedStatus1
    - AnalogInputSpeedStatus2
    - AnalogInputGetEGT
      - ADSTempChipWrite
        - EnableSpiACS
        - SPIATransmitData
        - DisableSpiACS
    - AnalogInputReadColdTemp
      - ADSTempChipWrite
        - EnableSpiACS
        - SPIATransmitData
        - DisableSpiACS
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - ADC2ChanSwitch
  - AnalogOutputCapture
  - RefVoltageCapture
  - A429Read
  - A429Parse
    - A429CheckParity
      - A429GetBits
      - A429LabelDecide
    - A429LabelDecide
    - A429Label150Parse
      - A429GetBits
    - A429Label203Parse
      - A429ParseFloat
        - A429GetBits
      - A429GetBits
    - A429Label206Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label300Parse
      - A429GetBits
    - A429Label205Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label213Parse
      - A429GetBits
      - A429ParseSignedOffset
        - A429GetBits
    - A429Label260Parse
      - A429GetBits
    - A429Label220Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label002Parse
      - A429GetBits
    - A429Label003Parse
      - A429GetBits
    - A429Label004Parse
      - A429GetBits
    - A429Label151Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label053Parse
      - A429GetBits
    - A429Label306Parse
      - A429GetBits
    - A429Label305Parse
      - A429GetBits
    - A429Label267Parse
      - A429GetBits
    - A429Label261Parse
      - A429GetBits
    - A429Label304Parse
      - A429GetBits
    - A429Label373Parse
      - A429GetBits
    - A429Label374Parse
      - A429GetBits
    - A429Label375Parse
      - A429GetBits
    - A429Label251Parse
      - A429GetBits
  - SpeedInjectionBITTest
    - GetOverSpeedMode
    - DDSWaveSet
      - DDSChipWrite
        - EnableSpiACS
        - SPIATransmitData
        - DisableSpiACS
    - SpeedInjectionOpen
    - OverSpeedBITFreqSet
    - OverSpeedBITResultGet
    - StopSpeedInjectionTest
    - SpeedInjectionClose
  - FADECController [KCG]
    - InputSigProc [KCG / truncated]
    - OutSigCtrl [KCG / truncated]
    - ResetLatchLogic_FaultManage [KCG / truncated]
    - SL_FaultManage [KCG / truncated]
    - BITFinish_FaultManage [KCG / truncated]
    - StateTransition_StateManage [KCG / truncated]
    - RS422Logic_RS422 [KCG / truncated]
    - NonSpecificChannelBITLogic_NonSpecificChannelBIT [KCG / truncated]
    - NVM_FaultManage [KCG / truncated]
    - StartSequence_StateManage [KCG / truncated]
  - ShutDownBIT
  - A429OutSend
    - Label174DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label175DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label176DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label177DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label274DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label275DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label172DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label173DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label347DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label350DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label351DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label352DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label353DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label354DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label371DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label372DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label373DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label374DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label375DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label376DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - A429Send
  - DiscreteOutSend
    - DisOutput
  - AnalogOutSend
    - DACOutputSet
    - EPWMOutputEnable
    - EPWMSetCompare
  - ReNewAPUHour
  - ReNewAPUCycle
  - ReNewRTLHours
  - ReNewStartPound
  - FeedDog

- OpenInterrupt

- Log
  - NewFaultOperator
    - CreateNode
    - LogWarningFault
      - NVMWrite
    - LogStopFault
      - NVMWrite


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\calltree\main.md ==========
# main

Legend: `[KCG]` marks SCADE-generated code; `[truncated]` marks the configured depth boundary.

- main
  - InitSysCtrl
    - InitPll
    - InitPeripheralClocks
  - InitPieInterrupt
    - InitPieCtrl
    - InitPieVectTable
  - RamFunLoad
    - MemCopy
  - InitFlash
  - InitGpio
  - InitXintf
    - InitXintf16Gpio
  - Init20msDetection
  - InitWatchDog
  - FeedDog
  - InitSpiA
    - InitSpiAGpio
  - DRV_InitUartB
    - DRV_InitUartBGpio
  - InitRS485
    - InitTestUart
    - InitDMMUart
      - InitUartBGpio
  - RS422_Init
    - InitUartCGpio
  - InitDiscreteInput
    - Feed_Dog
  - InitA429
    - Feed_Dog
  - A429LabelFilterSet
    - A429LabelFilterClear
    - A429LabelFilterSetTable
    - A429LabelFilterUpdate
      - Feed_Dog
  - InitADChip
    - ADChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - InitSpeedInjectionGpio
  - InitDDS
    - DDSChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - InitAnalogOutput
  - InitFlashChip
  - InitEPWM
    - EPWMChannelSet
  - FADECController_init [KCG]
    - StartSequence_init_StateManage [KCG / truncated]
    - NVM_init_FaultManage [KCG / truncated]
    - NonSpecificChannelBITLogic_init_NonSpecificChannelBIT [KCG / truncated]
    - RS422Logic_init_RS422 [KCG / truncated]
    - StateTransition_init_StateManage [KCG / truncated]
    - BITFinish_init_FaultManage [KCG / truncated]
    - OutSigCtrl_init [KCG / truncated]
    - InputSigProc_init [KCG / truncated]
  - InitSoftwareVariable
  - A429LabelStatusInit
  - A429LabelRecvFlagInit
  - A429LabelParityFlagInit
  - DiscreteInputSTIMTestCapture
    - DiscreteInputSTIMTest
      - Feed_Dog
  - NVMBITTest
    - NVMWrite
    - NVMRead
  - LogInforRead
    - SoftwareVersion
  - NVMAPUCycleRead
  - NVMAPUHourRead
  - StackOverFlowBITTest
  - ADConvertBITTest
    - ADChipRead
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - ADChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - OSFaultBITTest
  - CycleInform_Start
  - InitTimer
    - ConfigCpuTimer
  - OpenInterrupt
  - FindEarliestNode
  - InitFCFlag
  - Log
    - NewFaultOperator
      - CreateNode
      - LogWarningFault
        - NVMWrite
      - LogStopFault
        - NVMWrite


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\calltree\timer_isr.md ==========
# timer_isr

Legend: `[KCG]` marks SCADE-generated code; `[truncated]` marks the configured depth boundary.

- TimerISR
  - Detection20msToggel
  - sendUartAllPacket
    - UARTTest_SendPacket
      - UARTTest_ComputeChecksum
      - DRV_SendUartData
        - TerminalRS485Send
        - DRV_SetUartBTxEnable
    - Feed_Dog
  - A429LabelRecvFlagInit
  - TerminalRS485Read
  - A429LoopBackTest
    - FeedDog
  - DiscreteInputSTIMTestCapture
    - DiscreteInputSTIMTest
      - Feed_Dog
  - NVMBITTest
    - NVMWrite
    - NVMRead
  - ADConvertBITTest
    - ADChipRead
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - ADChipWrite
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
  - OSFaultBITTest
  - IBITFinishSend
    - TerminalRS485Send
  - DiscreteInputCapture
    - DiscreteInputValueGet
  - DiscreteOutputCapture
    - ADC2ChanSwitch
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - Feed_Dog
    - DebugInject_IsInjected
  - AnalogInputCapture
    - GetOverSpeedMode
    - AnalogInputGetSpd1
    - AnalogInputGetSpd2
    - AnalogInputSpeedStatus1
    - AnalogInputSpeedStatus2
    - AnalogInputGetEGT
      - ADSTempChipWrite
        - EnableSpiACS
        - SPIATransmitData
        - DisableSpiACS
    - AnalogInputReadColdTemp
      - ADSTempChipWrite
        - EnableSpiACS
        - SPIATransmitData
        - DisableSpiACS
    - CollectADC7606
      - EnableSpiACS
      - SPIATransmitData
      - DisableSpiACS
    - ADC2ChanSwitch
  - AnalogOutputCapture
  - RefVoltageCapture
  - A429Read
  - A429Parse
    - A429CheckParity
      - A429GetBits
      - A429LabelDecide
    - A429LabelDecide
    - A429Label150Parse
      - A429GetBits
    - A429Label203Parse
      - A429ParseFloat
        - A429GetBits
      - A429GetBits
    - A429Label206Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label300Parse
      - A429GetBits
    - A429Label205Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label213Parse
      - A429GetBits
      - A429ParseSignedOffset
        - A429GetBits
    - A429Label260Parse
      - A429GetBits
    - A429Label220Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label002Parse
      - A429GetBits
    - A429Label003Parse
      - A429GetBits
    - A429Label004Parse
      - A429GetBits
    - A429Label151Parse
      - A429GetBits
      - A429ParseFloat
        - A429GetBits
    - A429Label053Parse
      - A429GetBits
    - A429Label306Parse
      - A429GetBits
    - A429Label305Parse
      - A429GetBits
    - A429Label267Parse
      - A429GetBits
    - A429Label261Parse
      - A429GetBits
    - A429Label304Parse
      - A429GetBits
    - A429Label373Parse
      - A429GetBits
    - A429Label374Parse
      - A429GetBits
    - A429Label375Parse
      - A429GetBits
    - A429Label251Parse
      - A429GetBits
  - SpeedInjectionBITTest
    - GetOverSpeedMode
    - DDSWaveSet
      - DDSChipWrite
        - EnableSpiACS
        - SPIATransmitData
        - DisableSpiACS
    - SpeedInjectionOpen
    - OverSpeedBITFreqSet
    - OverSpeedBITResultGet
    - StopSpeedInjectionTest
    - SpeedInjectionClose
  - FADECController [KCG]
    - InputSigProc [KCG / truncated]
    - OutSigCtrl [KCG / truncated]
    - ResetLatchLogic_FaultManage [KCG / truncated]
    - SL_FaultManage [KCG / truncated]
    - BITFinish_FaultManage [KCG / truncated]
    - StateTransition_StateManage [KCG / truncated]
    - RS422Logic_RS422 [KCG / truncated]
    - NonSpecificChannelBITLogic_NonSpecificChannelBIT [KCG / truncated]
    - NVM_FaultManage [KCG / truncated]
    - StartSequence_StateManage [KCG / truncated]
  - ShutDownBIT
  - A429OutSend
    - Label174DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label175DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label176DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label177DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label274DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label275DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label172DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label173DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label347DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - Label350DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label351DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label352DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label353DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label354DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label371DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label372DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label373DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label374DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label375DataCombination
      - A429LabelSet
      - CalcA429Parity
    - Label376DataCombination
      - A429LabelSet
      - A429FloatSet
      - CalcA429Parity
    - A429Send
  - DiscreteOutSend
    - DisOutput
  - AnalogOutSend
    - DACOutputSet
    - EPWMOutputEnable
    - EPWMSetCompare
  - ReNewAPUHour
  - ReNewAPUCycle
  - ReNewRTLHours
  - ReNewStartPound
  - FeedDog


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\calltree\kcg_boundary.md ==========
# kcg_boundary

Legend: `[KCG]` marks SCADE-generated code; `[truncated]` marks the configured depth boundary.

- FADECController [KCG]
  - InputSigProc [KCG / truncated]
  - OutSigCtrl [KCG / truncated]
  - ResetLatchLogic_FaultManage [KCG / truncated]
  - SL_FaultManage [KCG / truncated]
  - BITFinish_FaultManage [KCG / truncated]
  - StateTransition_StateManage [KCG / truncated]
  - RS422Logic_RS422 [KCG / truncated]
  - NonSpecificChannelBITLogic_NonSpecificChannelBIT [KCG / truncated]
  - NVM_FaultManage [KCG / truncated]
  - StartSequence_StateManage [KCG / truncated]


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\calltree\interrupts.md ==========
# interrupts

Legend: `[KCG]` marks SCADE-generated code; `[truncated]` marks the configured depth boundary.

- OpenInterrupt

- OverSpeedISR

- InputVoltageLow11_5V

- InputVoltageLow18V

- RunTimeError20ms


========== FILE: E:\01_FADEC\01_软件描述文档\00_软件调用树与架构\app-test_v03.02\app-test_v03.02\docs\sysml\README.md ==========
# SysML风格软件架构图说明

本目录存放 FADEC 软件的 SysML 风格架构图。当前图件用 Graphviz 渲染为 `SVG` 和 `PNG`，可以直接打开查看；`.dot` 是可维护源文件。

另外提供 `fadec_sysml_professional.drawio`。这是面向 draw.io / diagrams.net 插件的专业排版版本，包含 BDD、IBD、Allocation 三个页面，适合在 VS Code 中继续手工调整并导出报告用图片。

另有 `fadec_sysml_detailed.drawio`。这是 draw.io 详细素材版，包含 BDD、IBD、Package、Sequence、Activity、Allocation 六个页面，颗粒度接近当前详细 SysML DOT 图，适合先保留大量节点，再按报告需要删减。

## 图件清单

- `fadec_bdd_sysml.svg/png`：BDD风格软件架构总览图。回答“系统有哪些软件块、固件块、硬件块，以及它们之间的依赖/调用关系”。
- `fadec_ibd_sysml.svg/png`：IBD风格内部结构图。回答“FADEC App 内部 part 怎么连接，输入数据、KCG、FADECControlOut、输出和日志之间怎么流动”。
- `fadec_package_sysml.svg/png`：Package Diagram风格包结构图。回答“代码目录/包如何组织，user、KCG、firmware、cmd、targetConfigs、docs、testcase 之间是什么关系”。
- `timer_isr_sequence_sysml.svg/png`：Sequence Diagram风格时序图。回答“20ms TimerISR 一次运行时，主要调用顺序是什么”。
- `timer_isr_activity_sysml.svg/png`：Activity Diagram风格活动图。回答“20ms 周期流程有哪些步骤、判断和分支”。
- `fadec_allocation_sysml.svg/png`：Allocation风格软硬件分配图。回答“软件功能分配/依赖到哪些硬件资源、总线、接口芯片、FPGA 和执行机构”。
- `fadec_sysml_professional.drawio`：draw.io 多页图。当前包含 BDD、IBD、Allocation 三页，外观更接近 Visual Paradigm / Cameo 这类工具生成的块图。
- `fadec_sysml_detailed.drawio`：draw.io 多页详细素材图。当前包含 BDD、IBD、Package、Sequence、Activity、Allocation 六页。

## 颗粒度规则

- `user/` 和 `firmware/`：按职责模块与关键接口函数展开，例如 `TimerISR`、`A429Read/A429Parse`、`AnalogInputCapture`、`DiscreteOutSend`、`FeedDog`、`DSP2833x_Gpio`、`DSP2833x_Spi`。
- `KCG/`：只展开到第二层。
  - 第一层：`FADECController` 直接调用的模块，例如 `InputSigProc`、`OutSigCtrl`、`FaultManage`、`StateManage`、`RS422Logic`、`NonSpecificChannelBIT`。
  - 第二层：这些模块直接调用的下级，例如 `A429InSignalProcessed`、`AnalogInSignalProcessed`、`DiscreteInSignalProcessed`、`A429OutSignalControl`、`AnalogOutSignalControl`、`DiscreteOutSignalControl`、`StartSequenceControl`、`CommonUtils`、`FC157/251/...`。
  - 不继续展开 KCG 自动生成代码内部更深的叶子函数，避免图变成不可读的函数网。

## 推荐阅读顺序

1. 先看 `fadec_bdd_sysml`，建立软件/固件/硬件总体结构。
2. 再看 `fadec_ibd_sysml`，理解 FADEC App 内部数据如何从输入流到 KCG，再流到输出。
3. 看 `timer_isr_sequence_sysml`，理解一次 20ms 中断周期的主要调用顺序。
4. 看 `timer_isr_activity_sysml`，理解流程中的条件分支。
5. 看 `fadec_allocation_sysml`，理解软件功能与硬件资源之间的分配关系。
6. 最后看 `fadec_package_sysml`，理解代码目录和开发视图。

## 说明

- SysML 本身没有标准的“软件调用树图”。这里采用 BDD、IBD、Package、Sequence、Activity、Allocation 等 SysML 视图来表达软件架构、运行流程与软硬件关系。
- `<<call>>`、`<<use>>`、`<<allocate>>`、`<<provide input>>` 等标注用于表达本项目中的调用、依赖、分配和数据方向。
- 更细的函数级调用关系见 `docs/calltree/`。


========== FILE: E:\01_FADEC\03_航电联调\02_示例工程\changeRS485_工程阅读备查.md ==========
# changeRS485 工程阅读备查

整理日期：2026-09-21

## 1. 学习目标与当前掌握程度

本阶段目标是理解模型两侧的数据采集、处理、通信和输出，以及程序如何调度这些工作。APU 模型与 FADEC 控制算法内部公式暂不展开，可另结合 MATLAB/Simulink 查看。

目前已经建立工程的基本运行框架，能够在引导下理解相关代码，但尚未完成全部接口映射、输出路径、429 通信和异常时序的核对。不能据此认定已经掌握整套系统，或确认所有硬件功能正常。

## 2. 工程位置与阅读入口

项目根目录：`changeRS485/changeRS485/`，以下路径均相对此根目录。

| 文件 | 主要作用 |
|---|---|
| `SRC/main.c` | 当前主程序、模型激励生成、UARTC 初始化与结果发送 |
| `SRC/Common_Code/include.c` | `SYS_INIT()` 初始化总入口 |
| `SRC/Driver_Code/src/SysTime.c` | 系统时钟、外设时钟和基础 GPIO 配置 |
| `SRC/Driver_Code/src/timer.c` | Timer0 初始化、中断和计时读取 |
| `SRC/Driver_Code/src/TLV2548.c` | 模拟量采集芯片初始化、采样读取及电压换算 |
| `SRC/IO_Code/APU_IO_DataParse.c` | 模拟量、离散量与 429 输入处理，也包含部分输出处理 |
| `SRC/Driver_Code/src/RS485.c` | 原有 SCI-B／RS485 驱动路径 |
| `SRC/APU_Model_Src/APU_NG_closed_loop_2023b_code.c` | 当前调用的 APU 模型计算实现，本阶段作为黑盒 |
| `SRC/KCG_Code/APUFADEC.c` | FADEC 控制逻辑入口，与上述 APU 模型入口不同 |

## 3. 当前程序实际运行路径

```text
main()
  → SYS_INIT()：准备硬件，并在末尾启动 Timer0
  → APU 模型 initialize()：准备模型状态
  → 设置模型初始输入
  → 初始化 UARTC，发送 CSV 表头
  → while(1)
       → Feed_Dog()
       → 检查 Timer0_10ms
            → 标志为 1 时清零
            → 根据步数计算 input_time
            → 根据 input_time 设置 WF
            → 调用模型 step()
            → 步数加一，记录耗时
            → UARTC 发送模型结果
```

关键区别：

- 当前 `main()` 调用 APU 模型 `step()`，没有调用完整 FADEC 控制入口 `APUFADEC()`。
- 当前 `WF` 来自程序中的时间公式，不是外部传感器采集。
- 当前主程序没有通过 `AnalogInput()`、`Bool_Input()` 接通完整的外部采集输入链。
- 文件存在、参与编译、运行时被调用，是不同的事情。

## 4. 初始化：准备了什么

`SYS_INIT()` 是总入口；其中的 `System_INIT()` 是一个子函数，两者不是同一个函数。

总入口涉及系统时钟、中断控制器、条件性的 RAM 代码复制、XINTF、GPIO、SPI、McBSP、429、Timer0、SCI-B、离散输入、模拟量采集、油温采集、电流输出、PWM 和捕获模块。

初始化主要通过设置硬件寄存器，准备引脚功能、通信格式、时钟和中断等工作条件。配置完成不等于已验证硬件正常，也不等于对应业务已持续运行。

末尾几个操作：

- `Feed_Dog()`：看门狗服务；具体复位行为取决于实际看门狗配置。
- `EINT`：开放 CPU 全局可屏蔽中断，具体中断还需其他使能配置配合。
- `ERTM`：实时调试相关配置，本阶段不深入。
- `Start_Timer0()`：启动已经配置好的定时器。

## 5. 定时器、标志与模型任务

硬件 Timer0 和变量 `Timer0_10ms` 是两回事。变量不会因为名字中有 Timer 就自动变化。

```text
硬件定时器到期 → CPU 响应中断 → Timer_isr()
                                     → Timer0_10ms = 1
主循环检查到 1 → 清成 0 → 执行一轮任务
```

- 当前代码配置 `TIMER0_PERIOD_US = 5000U`，设计节拍约为 5 ms，不能按变量名认定为 10 ms。
- `if` 判断通过后进入大括号，里面把标志清零不会立刻退出该分支。
- 主循环转一轮，不代表模型必定计算一轮。
- 标志只有 0/1，不是任务计数队列；处理不及时可能合并多次通知。
- `input_time = step_index × 0.005` 是步数时间，不一定与真实经过时间始终一致。
- `Get_Clock()` 当前实现以 10 μs 为计数单位；乘以 0.01 换成毫秒。
- `deltaTime_mainlogic` 的测量范围包括输入准备等语句，并非只测 `step()`。

当前 WF 激励：

| input_time | WF |
|---|---|
| 小于 35 s | `0.03 × input_time / 35` |
| 35～50 s，包含两端 | `0.03` |
| 大于 50 s | `0` |

WF 的物理单位需查模型接口资料，不能仅凭名称推断。

## 6. 串口：配置、发送与时间影响

### 6.1 两条串口路径

- `SYS_INIT() → UART_INIT()`：SCI-B／原有 RS485 驱动路径。
- `main() → DRV_InitUartC()`：SCI-C，当前用于模型结果输出。
- SCI-B、SCI-C 是芯片串口外设；RS485 涉及外部电气接口。具体板外连接需要原理图确认。

### 6.2 当前 UARTC 格式

默认选择 115200、8 位数据、无校验、1 个停止位，即 115200、8N1。接收端需使用匹配设置。

`ccrValue` 是普通变量，用来组合通信格式；`SCIC_SCICCR` 是硬件寄存器。

```text
准备 ccrValue → 设置数据位、校验、停止位 → SCIC_SCICCR = ccrValue
```

| 位 | 功能 |
|---|---|
| 0～2 | 数据长度；111 对应 8 位 |
| 5 | 校验使能；0 为禁用 |
| 6 | 启用校验后，0 选择奇校验，1 选择偶校验 |
| 7 | 0 为 1 个停止位，1 为 2 个停止位 |

当前正常参数路径下 `ccrValue` 为 `0x0007`。波特率由另外的寄存器配置，不由 `ccrValue` 决定。

寄存器编码依据：[TI F2833x 技术参考手册](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/171/TMS320F28335-technical-reference-manual.pdf)。

### 6.3 发送内容与等待

输出表头：`time_ms,NG_pct,T5`。数据按三位小数格式化，用逗号分列、回车换行结束一行。

```c
while (SCIC_TXFFST >= 16)
{
}
SCIC_SCITXBUF = data & 0x00FF;
```

缓冲区满时，CPU 等待硬件腾出位置。这会占用主循环时间。

发送函数返回表示所有字符已交给串口硬件，不保证最后一个字符已经在线路上发完。`deltaTime_uartsend` 记录转换、交入及等待缓冲空间等软件耗时，不保证包含线路发送完毕的时间。

## 7. 模拟量输入路径

```text
外部电压 → ADC 芯片转换 → 驱动读取数字
        → Read_AD() 整理并换算电压
        → AnalogInput() 缩放、修正
        → 保存业务字段
```

### 7.1 Read_AD() 给出两类结果

教学调用示例，并非当前调用处的原样代码：

```c
status = Read_AD(7, &measuredVoltage);
```

- `7`：通道编号。
- `&measuredVoltage`：告知函数电压结果的存放地址。
- `status`：保存函数返回的状态码。
- 函数内部 `*voltage = ...` 会写入调用者提供的位置。

若在写电压前提前 `return STATUS_ERROR;`，电压变量不会得到本次更新；它可能保留旧值，若原先未初始化则不能当作有效数值。

### 7.2 采样处理

实现中收集 6 个采样值，去掉一个最大值、一个最小值，再求其余 4 个的平均：

```c
extValue = (extValue - dataMax - dataMin) / 4;
extValue = extValue >> 4;
*voltage = (1.0 * extValue) * AD_REF / 4096;
```

求平均时仍是数字采样值；最后才换算成电压。`extValue` 为整数，整数除法会舍去余数。教学中的 2 V 只是示例，工程采用 `AD_REF` 的实际定义。

### 7.3 IO 层继续换算

`AnalogInput()` 中可见：

```c
Read_AD(7, &P2);
P2 = P2 * 4 - 2.5;
P2 = (P2 + 0.0674) / 0.974;
D->ipP2 = P2 * 200 / 5.0;
```

`P2` 在不同阶段含义不同，不能从首次读入开始就把它当作最终压力。系数、量程、最终单位需与接口和标定资料核对。

已识别的限制：

- 这处调用没有使用 `Read_AD()` 返回的状态，不能误认为已经检查读取成功。
- 局部 `P2` 未赋初值，若读取提前失败而未写入它，继续计算存在无效数据风险。
- 同函数存在 `oilTData = 120;` 的调试覆盖，不能把所有字段都认定为真实采样。

### 7.4 MATLAB 是否重复转换

若 C 代码已完成所需换算，且交给模型的数据单位、范围与模型输入一致，就不应在模型里重复换算。若交入的还是原始码或电压，而模型要求其他物理量，则仍需完成相应转换。

当前主程序尚未接通上述采集链；不能因为转换函数存在，就认定传感器已经连接到模型。

## 8. 离散量输入路径

`Bool_Input()` 通过传入的读取函数取得一组原始状态，再拆位形成业务字段：

```c
Callback(&uValue);
D->ipStarterBITE1 = (uValue >> 4) & 0x01;
D->ipStart = ((~uValue) >> 18) & 0x01;
```

- `Callback`：调用者传入的读取函数；仅看这个名字不能确定具体硬件读取实现。
- `(uValue >> 4) & 0x01`：取原来的第 4 位。
- `((~uValue) >> 18) & 0x01`：把原第 18 位取反后作为结果。
- 读取函数负责取回原始数据；`Bool_Input()` 负责拆位、反向映射和字段赋值。
- 原始 0/1 对应什么物理电平及开关状态，要结合底层实现和接口定义。
- `ipStart = 1` 不等于启动指令已经输出，后面还需控制判断及驱动动作。

## 9. 输出侧：已建立的框架与未完成部分

```text
模型输出 → 换算、限幅或使能处理 → 打包 → 输出驱动 → 外部硬件
```

这只是分析输出时的通用检查框架，不表示工程已经实现了其中所有保护。

输出与输入流向相反，但不一定是同一公式的逆运算。例如输入测压力，输出控制电流，二者是不同信号。

已具体阅读 UARTC 模型结果发送；离散输出、模拟电流/PWM 输出的实际调用及保护，以及 429 输入输出路径，尚待继续核对。模型内部运算不在本阶段学习范围。

## 10. 已学语法速查

| 写法 | 含义 |
|---|---|
| `a = b;` | 把右侧值写入左侧变量 |
| `a == b` / `a != b` | 判断相等／不等，不是赋值 |
| `>=` | 大于或等于 |
| `if ... else ...` | 条件成立执行前一分支，否则执行后一分支 |
| `while(1)` | 持续循环执行大括号内代码 |
| `#if ... #endif` | 编译前决定代码是否参与编译，不是运行时判断 |
| `条件 ? 值1 : 值2` | 条件成立取值1，否则取值2 |
| `step_index++` | 计数加一 |
| `return 状态;` | 返回结果，并结束本次函数调用 |
| `&变量` | 取得地址；不同于两个操作数之间的按位与 |
| `*指针` | 访问指针指向的位置；不同于乘法 |
| `对象.字段` / `指针->字段` | 访问数据结构成员 |
| `!条件` | 逻辑取反：成立与不成立互换 |
| `~数值` | 每一个二进制位取反 |
| `a |= BIT7` | 第7位置1，其他位保留 |
| `a &= ~BIT7` | 第7位清0，其他位保留 |
| `(a >> n) & 1` | 取出第n位 |

位编号从右往左、从 0 开始。`BIT7` 在本工程定义为 `0x0080`，低8位为 `1000 0000`，不是数字7。

普通赋值复制数值，之后变量不会自动联动；通过指针写入则可改变调用者指定的变量。函数返回了结果，不代表调用者一定接收或检查了它。

## 11. 后续学习顺序与完成标准

1. 实际接口映射：通道、引脚、信号名称、单位、量程、有效电平。
2. 离散量输出：业务字段怎样组合，谁负责使能，最终调用哪个驱动。
3. 模拟电流/PWM 输出：指令怎样换算成硬件设置值，有哪些限制条件。
4. 429 输入输出：数据识别、校验、解析、有效性和打包发送。
5. 异常及时序：输入失效如何处理、输出是否受保护、任务超时会怎样。
6. 汇总当前实际调用链，区分已接入与仅存在于工程中的功能。

完成标准：面对一个输入或输出信号，能够说清它从哪里来、经过哪些转换、什么时候更新、最终到哪里，以及出错时如何处理。无需为此逐行掌握模型内部数学公式。

## 12. 证据范围与注意事项

本文依据本次对话中的源码阅读整理，不是编译、上板或系统验证报告。系数物理含义、接线、量程及信号极性应对照接口文档和原理图确认。

项目的 `rtwtypes.h` 按 C2000 描述了 char/short/int 为16位、long为32位等类型特性，不应直接套用 PC 的类型宽度经验。构建配置与已有生成文件也存在工具链版本差异，后续实际编译需核对有效配置与日志。

源码未作修改。后续若需修改，遵守先创建副本再修改的约定。


========== FILE: E:\01_FADEC\03_航电联调\03-集成工程\FADEC两板RS485联调_工作方案与进度_20260923.md ==========
# FADEC 两板 RS485 联调：工作方案与进度

更新日期：2026-09-24  
当前状态：按用户要求，已将开发板副本改为精简原文件、复用原函数；新增Board框架已移走。最终源码通过真实CCS Flash全量构建，0错误、1条入口警告。原工程未修改；尚未烧录或验证两板收发与10 ms。

## 1. 当前依据与边界

- 当前信号依据：[信号定义_定稿.xlsx](../04_数据组包/信号定义_定稿.xlsx)，工作表“输入”“输出”均以开发板为参照。原 9.23 信号表和第一阶段 v0.1 编码表保留作历史参考，冲突以本次定稿及用户补充确认为准。
- 开发板输入：14 个 boolean、1 个 uint32（RS422SendBuf）、1 个 float32（FuelCmd），共 16 项。
- 开发板输出：28 个 uint16、8 个 boolean、1 个 uint32（RS422RevBuf），共 37 项。不能再沿用“33 个 uint16、4 个 boolean”的旧分类。
- 链路为开发板与 FADEC 间一路 RS485，交替收发；PC 不参与每轮实时通信。目标是约定的一整轮收发及相关运算在 10 ms 内完成。
- 目标 TMS320F28335 开发板的示例工程已经用 CCS 成功运行，RS485 收发均已验证；不重复询问基础链路。
- 模型同事负责修正并验证模型；FADEC 同事负责对端收发和信号接入。用户侧负责开发板通信模块和接口适配。模型内部旧错误不作为信号表设计依据。
- 用户最新指定：以 00_FADEC/fadec-yh9.23 为唯一底座，不再使用示例工程。已完整复制后在 05_开发版工程/fadec-yh9.23 精简；沿用原函数并使用 SCI-C，原 XINTF 通信不参与运行。生成模型来自 03-集成工程/FADEC_C2000_32bit/generated。
- 用户已明确授权在完整工程副本中实施，现已实施；原工程不改。任何后续源码修改仍先备份。Excel 清爽无装饰格式，回复以“tony老师”开头。

## 2. 用户已确认的编码规则

| 字段类别 | 单位 | 线路类型 | 发送 | 接收 |
|---|---|---|---|---|
| 一般电压 | V | uint16 | 乘 1000 后截掉小数 | 除以 1000，保留小数 |
| 电流输出 | mA | uint16 | 乘 10 后截掉小数 | 除以 10，保留小数 |
| 频率 | Hz | uint16 | 不放大，有小数则截掉 | 直接得到整数 Hz |
| APU_EGT1mv / APU_EGT2mv | mV | uint16 | 乘 1000 后截掉小数 | 除以 1000，恢复 mV |
| FuelCmd | mA | float32 | 原始 IEEE754 单精度 32 位，不缩放 | 恢复 float32 |
| RS422SendBuf / RS422RevBuf | 已组好的信号字 | uint32 | 完整保留 32 位，不缩放 | 恢复完整数据字，不拆内部信号 |
| 离散量 | 逻辑值 | 每项 1 bit | 1 表示触发，0 表示未触发 | 还原逻辑真假 |

- 用户说明全部相关数值非负；一般电压 0～28 V，电流约几 mA～2000 mA，频率最大 22000 Hz。
- EGT 单位已经明确为 mV，最大不超过 20 mV，编码不超过 20000；旧文档中按 V 处理 EGT 的说法已被替代。
- 两个 RS422 字段是一种包含多种信号的完整 32 位打包字；名称不表示两板物理链路改用 RS422。
- 离散量按定稿表顺序排列。“2 表示未触发”已由用户明确纠正为笔误，应为 0。
- 用户将物理值合理性和模型纠错交由模型及 FADEC 同事负责。本版不添加未经确认的逐信号物理限值或保留故障码。

## 3. 已产出的帧定义

[RS485收发帧定义_v0.1_20260924.xlsx](../04_数据组包/RS485收发帧定义_v0.1_20260924.xlsx)

仅三张工作表：开发板接收帧、开发板发送帧、规则与耗时。包含整帧字节偏移、位映射、单位倍率、两方向完整示例报文以及可计算的耗时公式。无颜色、加粗或自定义边框，仅调整列宽。

本版依据原 FADEC 代码定义：

- 外层：EB 90 + TYPE（1 字节）+ LEN（2 字节）+ DATA（N 字节）+ SUM8（1 字节）；总长 N+6。
- 保留 DATA 开头的固定 00；其后按离散量、整数、float32 分组，各组按定稿表顺序。
- 每个离散字节按 bit7→bit0 排列。输入 14 项紧凑占 2 字节，第二字节 bit1、bit0 发 0；底软通道 11 的空缺不额外占用报文位。
- 报文传逻辑真假，FADEC 接口适配处理原始电平极性。已有 DiscreteInput.c 对部分硬件输入取反，不能直接将报文位当原始电平位。
- LEN、uint16、uint32、float32 统一高字节先发。uint32 的内部 32 位内容不变；float32 按原始位表示发送，不先转整数。
- FADEC→开发板 TYPE=0x0A，沿用旧类型但重新定义数据区；开发板→FADEC TYPE=0x0B，本次新增类型。两边需同步使用本版映射，旧 0x0A 数据区不能直接解析本版。
- SUM8 为两个长度字节及全部 DATA 相加后取低 8 位，不含类型和帧头，不是 CRC。原发送函数相关注释与实际实现不一致，按实际实现沿用。
- 新接收帧须核对头、方向 TYPE、固定 LEN、固定 00 和校验；整帧通过后整批交付信号。原始 DebugCmdHandle.c 校验检查在 #if 0 内；当前开发板副本已启用校验并接入主循环。
- 旧整数辅助函数每项只发 1 个线路字节；uint16/uint32 需新增显式 2/4 字节编码。
- 本文所有字节均是 8 位线路字节。C28x 的 char/sizeof 不能直接作为线路字节布局依据。

| 方向 | 数据区长度 | 整帧长度 | TYPE | 关键位置（整帧从 0 计数） |
|---|---:|---:|---|---|
| FADEC→开发板 | 11 | 17 | 0x0A | 固定00在5；离散6～7；RS422字8～11；FuelCmd12～15；校验16 |
| 开发板→FADEC | 62 | 68 | 0x0B | 固定00在5；离散6；RS422字7～10；28个uint16在11～66；校验67 |

类型分配、新整数编码及本次字段映射为本版设计，不冒称原代码已经实现。

## 4. 当前时间预算与验证

在 115200 bit/s、8N1、每轮每方向一帧、连续发送、无重发条件下：

- 接收帧：17×10/115200×1000 = 1.475694 ms。
- 发送帧：68×10/115200×1000 = 5.902778 ms。
- 双向合计：85 个线路字节，纯线路时间 7.378472 ms。
- 距 10 ms 目标剩 2.621528 ms，供模型运算、解析组包、换向及等待共享。
- 8N1 是本次预算条件，需在实际板上核对。没有宣称整轮已经达到 10 ms。
- 旧 91 字节/7.899306 ms 预算不再适用。

本次已完成：
- 定稿表 16 入、37 出逐项核对；字节偏移连续，无漏项、重叠或空洞。
- 两个示例分别为 17/68 字节，独立重算校验和为 6D/BC。
- float32 示例 12.5 mA 的线路字节为 41 48 00 00；32 位测试字高低位均保留。
- Excel 公式及保存后重读结果一致，无公式错误；全部工作表及示例已预览。
- 定稿信号源文件只读；上述条目为帧定义阶段结果。随后授权的工程实施见下节。

## 5. 2026-09-24 工程实施结果（按原函数重新精简）

交付入口：[05_开发版工程/开始使用.md](../05_开发版工程/开始使用.md)。完整说明：[开发板工程交接说明](../05_开发版工程/fadec-yh9.23/app_for_avionics_integration/开发板工程交接说明.md)。

用户明确要求：删除冗余代码，继续使用熟悉的原文件、原函数，在函数内部调整必要语句；不能只沿用协议而重建一套Board框架。本节取代上一版重构方式。

- 原工程400文件对复制基准核对未改。最初全量复制的工程已在副本精简；当前不再声称保留全部400文件。上一版完整备份位于05_开发版工程/.history/重构版本备份_20260924_1790222021874/。
- 原函数路径：main初始化 → ParseDebugCmd → RecvDataFromUart/DRV_ReceUartDataByPolling → 原FIFO/GetFrame → 模型计算 → TestcaseSendUartAllPacket → UARTTest_SendPacket → DRV_SendUartData。
- 保留原InitTimer，增加自由计数用途；保留原SCI-C初始化配置和轮询收发函数。仅编译需要的29个C/汇编单元，user目录为5个C及对应头文件。Fifo.c/.h及8个实际编译firmware单元与原件一致。
- 移除新增Board驱动、独立协议/调度框架和新链接文件；改用原cmd/F28335_APP_FLASH.cmd，将codestart指向已有BEGINB。移除副本旧KCG、控制任务、XINTF等不参与开发板功能的应用代码。
- 接收仍使用原100元素FIFO和GetFrame四阶段switch；启用TYPE/长度/固定字节/保留位/校验检查。整数按新帧改为2/4字节高位先发，原Bool打包函数未改逻辑。
- SCI-C轮询接收、阻塞发送；补充错误恢复、3ms半帧间隔超时、发送完成检查和方向释放保护。Timer1统计耗时，不用Timer2/新增中断环形缓冲。
- main直接展示收→模型→发。每个有效请求推进两次5ms模型step后回复；缺帧暂停模型数值时间。一次只处理一轮，对端等回复后发下一轮。
- 保留必要的model_adapter及39个未改算法的生成模型文件。当前NG1 Hz和完整RS422回复暂0，FuelCmd/APU_WF等差异见MODEL_MAPPING.md；不能据此判断最终物理闭环。
- 原120MHz/24MHz晶振假设待核对。SCI-C GPIO62/63，GPIO61高电平方向沿用原代码假设，开发板外部收发器尚待确认；配置位于SC513_debugPrint.h。
- 120MHz、LSPCLK30MHz、BRR32时实际波特率约113636.36；两端均此速率时85字节约7.48ms，余约2.52ms。10ms需包含实际计算、解析组包、换向和等待，不能只看名义线路时间。
- 当前最终源码已通过真实CCS导入、Flash全量构建，0错误、1条code_start入口警告。入口0x33FFF6；栈0x8000～0x8FFF，ramfuncs从0x9000起，全局数据从0xC000起。
- 尚未烧录、运行协议断言或两板测试。旧框架测试已随旧版本归档，不能作为当前原函数版本的运行测试结论。

## 6. 依次完成的 7 步

| 步骤 | 工作 | 当前状态 |
|---|---|---|
| 1 | 确认信号、单位、编码类型和倍率 | 已确认，以定稿Excel及用户补充为准 |
| 2 | 完整帧、位序、类型、校验、调度及10ms预算 | 定义及收→两步模型→发实现完成；10ms待实测 |
| 3 | 原FADEC工程副本实现协议与SCI-C接口 | 已按原函数方式精简并通过实际CCS构建 |
| 4 | 编解码、两板固定值对测、异常帧及初步耗时 | 待执行；当前只有构建及静态核对结果 |
| 5 | 接入修正模型并统一调度 | 当前模型已接入并标明缺项；新模型待交付 |
| 6 | 实测真实负载下完整周期及最大耗时 | 未开始 |
| 7 | 可编译、烧录、复现的交付包 | 软件说明及.out已形成；后续补硬件记录 |

下一步：集成同事核对晶振与SCI-C收发器，按交接说明先做一收一发、异常帧恢复，再测10ms。新模型交付后更换生成目录并调整适配；信号未变时保留既有组包解析。

## 7. 续接提示词

请先读本文件、05_开发版工程/开始使用.md、工程内开发板工程交接说明.md和model_board/MODEL_MAPPING.md。以00_FADEC为唯一底座，开发板副本位于05_开发版工程/fadec-yh9.23/app_for_avionics_integration，原工程不动。用户已否定Board_Init/独立通信调度框架，要求精简后继续用原函数和文件。现已按此实现：main里原初始化→ParseDebugCmd/原FIFO/GetFrame→模型→TestcaseSendUartAllPacket/UARTTest_SendPacket/DRV_SendUartData，SCI-C轮询收发，Timer1计时。不要重新引入Board框架或示例工程。当前真实CCS Flash构建通过，尚未上板；协议是17/68字节、0A/0B、EB90、长度+DATA累加校验。每个有效请求连续推进两次5ms模型step，缺帧暂停模型数值时间。模型当前缺项已记录，不能称闭环验证通过。后续重点为板卡时钟/收发器、两板通信、10ms实测和新模型替换。后续只改副本且先备份；信号表不擅改。回复以tony老师开头，解释简洁，沿用熟悉代码结构；子agent遵循用户指定的gpt-6-sol/medium，若不可用再用gpt-6-astra/low。


========== FILE: E:\01_FADEC\03_航电联调\03-集成工程\FADEC两板RS485联调_下午讨论建议稿_20260923.md ==========
# FADEC两板RS485联调：下午讨论建议稿

版本：2026-09-23 / 讨论草案。依据当前集成工程、旧示例工程、用户确认的实板经验及参考接口文件。以下归属、帧格式和调度是建议，尚未经FADEC方确认，不是已经实现或验证的协议。

**本次目标与已知条件**

- 用户已确认开发板芯片为TMS320F28335；旧示例与该开发板已经通过CCS运行，RS485双向收发跑通。接受这一现场结论，不重复要求证明。
- 本次核心运行链路为模型开发板 ↔ FADEC板，一路RS485，双方轮流收发。电脑用于配置、调试或监控，不作为每轮实时运行的必要参与者。
- 目标是10ms完整工作周期，包含相关收发、模型计算、等待和换向。用于该项独立验证时，不安排电脑相关报文占用这条总线。
- 集成模型基础步长为5ms，IDA/ESC子模块为20ms。10ms通信不能通过直接把模型step改成10ms来实现。
- 本次只分析并新增本讨论文档；未修改源码，未编译、下载或做新的实板测时。

**1. 建议下午先达成的三个结论**

1. FADEC提供本次RS485仿真数据接入方式：明确接收的数据在其软件中替代哪一层输入，以及控制指令怎样输出到这个接口。
2. 确定燃油控制链路：FADEC提供已确认单位的流量，或由模型侧把执行器命令通过已确认的映射/执行机构模型转换成APU_WF。
3. 列出FADEC“最小可运行反馈集”：除了转速和温度，还可能需要油压、门位置、启动回采等状态，防止通信成功但状态机无法继续。

公开资料支持把燃油、转速、温度和约束反馈作为燃气涡轮控制接口的重点；它们不能替本项目决定单位、阈值、物理接口和帧格式。NASA对发动机控制的介绍以供油和转速等反馈为核心；MathWorks的APU示例涉及转速、温度与喘振裕度控制。这是选择讨论重点的通用依据，并非本APU模型已完整实现这些控制环节的证明。[NASA资料](https://nescacademy.nasa.gov/video/135553bc3b7b4171b7c54ee0578489211d)；[MathWorks APU示例](https://www.mathworks.com/help/hydro/ug/sscfluids_brayton_cycle.html)。

**2. 现有接口文件揭示的前提差异**

| 参考资料中的内容 | 定位 | 对本次方案的含义 |
|---|---|---|
| FADEC与ESC采用硬线＋RS-422，115200bps | ICD §4.11，表29；115200段落paraId=01A1E75E | 这是参考版本的ESC链路，不能直接当成已存在的全模型RS485联调接口 |
| RS485 Test Terminal为9600bps、ASCII、8E1；另有DMM接口 | 外部接口表 FADEC_Output 第23–25行 | 若本次要复用这个端口，需要明确FADEC固件能否改变速率和报文并支持仿真注入 |
| “响应时间不大于10ms” | ICD预燃油截止阀段落paraId=2088D5BE | 指阀的电气响应，不是本次收、算、发10ms合同 |
| DMM温度更新100±20ms | ICD §4.12.1 | 不作为本次模型通信周期依据 |

以上资料只是参考版本，用户要求的RS485新方案可以继续制定。需要FADEC方确认“使用哪个接口、运行哪份支持该接口的软件”。如果硬件和固件仍只能用9600bps、8E1，则10ms纯线路容量约为8.73个数据字节，两方向共享，尚未扣除任何等待；不适合下面的多字段周期报文。

通过RS485发送“电阻、频率、电压”的数值，接收端仍需把数值接到相应软件输入。当前模型板代码没有把这些输出变成真实电阻、电压或脉冲的硬件实现。本次若走数字注入，应把FADEC注入点写进双方接口表。

参考文件：
- [FADEC-ICD-20250821(1).docx](<../01_接口文档/FADEC-ICD-20250821(1).docx>)
- [FADEC外部控制接口-20260205(3).xlsx](<../01_接口文档/FADEC外部控制接口-20260205(3).xlsx>)
- [FADEC模型总输入输出接口.xlsx](../01_接口文档/FADEC模型总输入输出接口.xlsx)

**3. 建议的信号归属**

集成模型有55个输入、78个输出。变量是模型输入，不代表一定由FADEC发送；变量是模型输出，也不代表必须每10ms发给FADEC。

输入的初步分类如下。数量用于审查覆盖完整性，不是最终通信数量。

| 分类 | 数量 | 建议 |
|---|---:|---|
| FADEC控制输入候选 | 17 | 从对方实际控制输出中选取，作为周期命令帧的主体 |
| 来源或用途需讨论 | 5 | 根据实际设备边界确定来源和更新方式 |
| 本地工况、故障注入、配置候选 | 31 | 由板内参数、电脑配置或试验脚本持有；运行中仍可按试验要求更新，不默认每10ms传一次 |
| 燃油闭环专门确认 | 1 | APU_WF，独立于FuelCmd |
| 当前未进入计算 | 1 | IO_DmmPwrCmd，先列接口缺口，不默认放进周期帧 |

17个FADEC控制输入候选：

| 类别 | 对应集成模型字段 | 讨论要点 |
|---|---|---|
| 启动、引气、燃油命令 | StartOutput、StarterEnable、TappedCmd、FuelCmd | 当前分别进入IO/ESC/APU的不同路径；编码和单位需确认 |
| 风门命令 | IDA_CMD_A、IDA_CMD_B、IDA_CMD_C | 三位编码需共同定义；模型20ms更新 |
| IGV、SCV执行器指令 | APU_IGVcurrentmA、APU_SCVcurrentmA | 命名是电流，不能当百分比或角度直接使用 |
| 开关与伺服命令 | IO_Exciter、IO_FuelValue1、IO_FuelValue2、IO_28VExcite、IO_AntiSurgeValue、IO_OilPumpVlv、IO_RTL、IO_BldSrvCmd | 当前主要形成电气回采模拟；是否还应影响APU本体需单独确认 |

5个来源待确认的输入：IDA_Power_Off、ESC_Emergency_Stop、ESC_TappedReqSwitch、ESC_Starter_Speed_CMD、ESC_Wrap_Around_Test。其中起动机转速命令有FADEC输出的参考依据，可优先讨论纳入命令帧；紧急停机、引气请求也可能来自试验条件或其他系统，不能仅看名称定来源。

31个本地配置候选包括：APU_H/APU_Ma；APU的12个偏移、锁定或故障输入；IDA的4个故障/固定/卡滞输入；ESC其余故障开关及4个FC531阈值。每个信号应有唯一有效来源，正常控制与故障注入的覆盖优先级也需约定。

17个控制候选若按bool=1、float32=4、uint32=4个线路字节编码，合计53字节；这不含帧开销、序号/状态等附加数据，也不含APU_WF和那5个待定输入。

模型板→FADEC建议按下列优先级选取：

| 优先级 | 候选反馈 | 处理建议 |
|---|---|---|
| P0：控制和启动状态推进所必需 | 转速、EGT相关值、必要压力/油压、IDA位置ABC、必要ESC状态以及启动/阀/点火回采 | 请FADEC方逐项指出：缺少哪个会阻止启动、触发故障或改变控制 |
| P1：本次联调覆盖的其他反馈 | IGV/SCV位移或角度、电源、其他IO电压/电流回采 | 明确是否需要每10ms发送；对方控制/诊断依赖时升为P0 |
| P2：监控和诊断 | 重复表示的物理量、内部状态、命令回显、ESC打包辅助输出 | 不默认放进核心周期帧，可按需读取 |
| 固定值或未完成项 | APU_OLSOhm、APU_P2mV/P2m、7个IO占位输出等 | 对方需要时明确标注“固定模拟值”或“未实现”；不能伪装成真实动态反馈 |

具体反馈候选：
- 转速：APU_NG_pct、APU_NG2_pct、APU_NG2_RPM、APU_NG2_Hz，按FADEC需要选择表示和通道，避免重复。
- EGT：APU_EGT1mv、APU_EGT2mv；APU_T5的语义需先确认。
- 压力/温度/油压：APU_PTmV、APU_DPmV、APU_P2mV、APU_T2Ohm、APU_ToilOhm、APU_LOP等，选物理量或传感器等效值的注入层。
- 位置：IDA_POS_A/B/C、APU_IGVdisp_mm或APU_IGVAng、APU_SCVdisp_mm或APU_SCVdispAng。
- ESC状态：ESC_ESCState、ESC_No、ESC_INIT_Complete、ESC_TAP_REQ等，按FADEC真正需要选择。
- IO回采：只选本次FADEC诊断实际使用的电压、电流和状态反馈，单位需逐项确认。

不能只凭“转速＋温度”宣称可以完成整机启动联调，最小反馈集必须包含对方程序实际依赖的联锁条件。

**4. 需要优先解决的模型与接口对应问题**

**4.1 燃油命令尚未自动驱动APU燃油流量**

当前源代码连接是：

```text
FuelCmd → IO回采模拟（电流原样传递、电压乘106）
        → ESC命令转发

APU_WF  → APU本体能量、转速和温度相关计算
```

FADECSystem.c第151行把APU_WF送入APU；第228行附近把FuelCmd送IO，第286/326行附近送ESC。两者没有自动转换。新demo_inputs.c第8行仍本地产生APU_WF曲线，旧示例main.c第405行也是本地生成WF测试曲线。

参考外部接口表 FADEC_Output 第22行将Fuel Servo Command标为0–99.6mA（备注0–110mA）；第38行ARINC429标签347另列APU燃油流量指令，单位pph。总接口表“总输入接口”第10/21行也区分FuelCmd与APU_WF；后者kg/s仍是由能量方程推断、待确认的单位。

建议二选一形成明确合同：
- FADEC提供已定义且与模型一致的燃油流量，由适配层转换单位后给APU_WF；
- FADEC提供电流/阀位命令，模型方提供命令→流量的标定、动态、限幅与断油逻辑。

不要把FuelCmd直接赋给APU_WF。若pph最终确认为lb/h，还需明确单位换算；文档缩写本身不代替双方确认。确定来源后，关闭该输入的demo自动覆盖。

**4.2 点火/燃油阀命令当前主要作用于回采模拟**

IO_Exciter、IO_FuelValue1/2等进入IOFeedbackIntegrated；当前APUPlant调用没有这些输入。IO内部可见“命令大于0→28V，否则0V，再按固定电阻算电流”的简化计算。

若本轮只验证报文和回采响应，可以明确这一模型边界；若还要验证“未点火、未开阀时启动行为”，应由模型方明确这些状态如何影响本体计算，不能仅靠增加通信字段完成。

**4.3 转速传感器换算存在参考版本差异**

外部接口表 FADEC_Input 第29–30行写“转速=2.5×频率”，即Hz=rpm/2.5。APUPlant.c第384行却是NG2_Hz=0.431818×NG2_RPM。

例如20000rpm：
- 参考接口对应8000Hz；
- 当前模型对应8636.36Hz，相差约7.95%。

暂不判定哪一版本正确；双方需冻结实际传感器系数。顶层没有第一路原始RPM/Hz输出，第一路只有转速百分比等；滤波后的百分比不能未经说明就当作原始频率的等价来源。

**4.4 温度和模拟电量的名称不足以确定单位**

- APU_T5由温差计算、滤波和下限裁剪形成，不能直接把它标为“绝对摄氏温度”。证据：APUPlant.c第267–322行；apu_ports.json中也注明温差语义。
- APU_T2Ohm/APU_ToilOhm是电阻数值，分别由1200＋T2Delta、120＋ToilDelta形成；Delta在此是电阻偏移。外部接口表滑油温度使用Pt1000描述，需要核对是否为不同模型/传感器版本及是否存在缩放。
- EGT1/2的毫伏换算、IO电流单位、IGV/SCV的电流/位移/角度比例，都需要以模型计算与对端解码共同确认。
- TappedCmd在模型中为uint32，而参考ICD列Tapped Cmd为bool；需要明确是开关值还是枚举编码。
- ESC_INIT_Complete目前由State==1产生，状态码1是INIT；不能仅按名称推断为“初始化已结束”。

**5. 周期与顺序的候选方案**

建议优先与FADEC方讨论：FADEC按其控制周期每10ms发送命令，模型板校验、暂存，在下一5ms模型边界提交完整输入，计算后发送反馈。FADEC可以用上一轮反馈形成当前控制命令。这只是推荐方案，若对端已有明确发起顺序，则适配其要求。

```text
FADEC：根据已有反馈形成本轮命令C[n]
  ↓ 命令帧
模型板：完整接收、校验、暂存
  ↓ 下一5ms任务边界
模型板：提交输入 → 模型step → 输出快照
  ↓ 反馈帧：输出 + 实际提交命令序号 + 模型步号/更新状态
FADEC：接收反馈，供后续控制使用
```

模型5ms任务持续运行，通信10ms独立安排。输入未更新时的使用规则必须双方约定，不能让模型无限等待串口，也不能补跑两个5ms步冒充真实时间上的均匀调度。

如按“命令在前5ms到齐、5ms边界计算并在后半轮回复”分配窗口，还需要启动相位与长期时钟漂移处理。总线路时间小于10ms，并不保证前后两个窗口分别装得下。若不协调相位，应把等待下一个5ms模型边界的最坏时间（可接近5ms）加入预算。

IDA和ESC仅每20ms计算。10ms报文可能连续两轮报告同一份子模块输出，应附更新标志或采样步号。输入已提交到顶层，不代表每个20ms子模块都已使用该输入，不能把“收到序号”直接当成“所有输出已响应序号”。

启动阶段单独定义初始化/就绪交换，双方认可初值后进入循环，避免双方都等对方第一帧。若FADEC需要先看到传感器反馈才能生成首条命令，就由模型板提供一份标明有效性的初始状态。

**6. 可用于讨论的帧框架**

建议先用二进制、固定版本下固定字段表，至少区分命令帧与反馈帧；配置、握手、诊断另定义消息类型。下表只是一种12字节固定开销的候选框架，不是正式协议。

| 字段 | 线路字节数 | 说明 |
|---|---:|---|
| 帧头 | 2 | 取值待定；解析不能只靠帧头，还需长度和CRC |
| 版本 | 1 | 与字段表对应 |
| 消息类型 | 1 | 命令/反馈/配置/状态等 |
| 源地址 | 1 | 为两端标识来源 |
| 目的地址 | 1 | 指定接收方 |
| 帧序号 | 2 | 识别丢帧、重复和顺序 |
| 数据区长度 | 2 | 明确按8位线路字节计数；可容纳超过255字节的数据区 |
| 数据区 | N | 按方向、类型和协议版本固定定义 |
| CRC | 2 | 型号、参数、覆盖范围和字节顺序待双方冻结 |
| 固定开销合计 | 12 | 不含数据区 |

初稿可优先保留float32，布尔量暂用0/1单字节，16/32位整数明确宽度；每个多字节字段统一约定字节序。只有对精度、范围和异常编码达成一致后，再采用定点缩放或布尔位打包节省带宽。

反馈数据区应预留“实际提交命令序号、模型步号、有效/更新状态”等元数据，计入实际帧长。缺帧、校验错、迟到不应更新模型；重发是否占用本轮以及旧指令最多保持多久，需要共同规定，不能临时无限重发或无限保持。

C28x的CHAR_BIT为16，线路字节仍按8位定义。应逐字段序列化，不直接把FADECSystem_U/Y结构体内存作为报文发送，也不直接把sizeof结构体当作线路字节数。

**7. 10ms容量估算与验收**

以下按一帧命令＋一帧反馈、8N1、两帧固定开销合计24字节估算。载荷合计包含最终选择的控制、反馈及元数据。100/150/200是预算场景，不是已经确定的字段表。

| 两方向载荷合计 | 全部线路字节 | 115200 | 230400 | 460800 |
|---:|---:|---:|---:|---:|
| 100 | 124 | 10.764ms | 5.382ms | 2.691ms |
| 150 | 174 | 15.104ms | 7.552ms | 3.776ms |
| 200 | 224 | 19.444ms | 9.722ms | 4.861ms |

公式：线路时间=字节数×每字节线路位数÷波特率。8N1为10位，8E1为11位。这些值仅为连续传输时间，没有包含任何模型计算、对端处理、边界等待、校验或换向。

建议把460800作为缩减周期信号后的优先评估候选，由双方确认收发器、线缆、UART分频和误差是否允许；如果不支持，应重新缩减数据、调整表示或协商接口能力。不能依据表格就承诺达标。新BSP配置在150MHz假设下LSPCLK为37.5MHz，名义460800常用近似分频实际约468750，误差约+1.73%，需核对双方时钟/分频。

若按当前55输入、78输出全部发送，简单逐字段编码的数据区分别为128、260字节；加两帧12字节开销，共412字节，115200下约35.764ms。这只用于说明不能默认全量周期传输。

验收应同时检查：
- 稳态每10ms一轮是否按时完成；按双方约定的周期起点和终点测量，包含属于本轮关键路径的FADEC计算、模型等待/运行与通信开销。
- 模型每5ms任务是否超期；现有fadec_overruns/fadec_stopped应保持正常，记录fadec_max_step_cycles。
- 输入序号、实际提交序号与输出采样时刻是否对应，20ms子模块数据是否正确标注新鲜度。
- 最大帧长、连续运行、错帧/漏帧/迟到时，是否无队列溢出、无总线长期占用，恢复行为是否符合约定。
- 板内定时器/GPIO测处理时刻，逻辑分析仪或示波器测线路和方向切换；记录最大值与超时次数，而不只看平均值。

可先做保守串行预算，再根据实测时间线辨认CPU与线路发送的重叠；不要把并行部分重复加算，也不要漏掉对齐下一模型步的等待。

**8. 实施顺序建议**

1. 下午共同确认接口入口、燃油映射、最低启动反馈集、每个字段的单位/表示、更新率和发送顺序。
2. 冻结第一版信号表和几组标准十六进制报文；将未实现、常量、待确认语义明确列出。
3. 在新工程副本中复现CCS上板运行并测5ms模型耗时。当前根app和ccs子工程app是副本关系，要固定“根版本→同步→构建”的流程。
4. 从已验证旧例提取实际接线和SCI基础实现，修正已知发送完成判断、异常退出释放方向、接收队列溢出和阻塞等待问题，再接入新工程。避免把旧SCI-B与SCI-C路径混用。
5. 先做两板固定报文收发，再接模型输入输出，最后验证控制命令变化能实际驱动模型并满足时限。
6. 保存协议版本、固件版本、连接参数、原始报文和测时记录，作为本轮联调结果。

代码组织可分为SCI/方向驱动、帧解析与打包、模型输入输出适配三部分。完整有效帧先暂存，模型步边界统一提交；输出先复制快照再发送；串口ISR不做长等待。新增源码需要同步加入现有构建/CCS清单。

**9. 下午可直接逐项填写的讨论表**

| 需要定的事项 | 我方建议/问题 | 双方结论 |
|---|---|---|
| FADEC接入点 | RS485数字注入；确认端口、固件及软件输入层 | 待填写 |
| 燃油命令 | 给流量还是给电流？谁负责转换，单位是什么？ | 待填写 |
| 最小反馈集 | 哪些反馈缺失会阻止启动或触发故障？ | 待填写 |
| 数值表示 | rpm/%/Hz，温度/mV，电阻/工程温度分别选哪一层？ | 待填写 |
| 版本差异 | 转速系数、T5含义、Pt1000/电阻基值、TappedCmd编码 | 待填写 |
| 顺序与周期 | 10ms交换，5ms模型，20ms子模块；优先FADEC发起 | 待填写 |
| 时限边界 | 从哪个时刻开始算10ms，到哪个时刻算完成？ | 待填写 |
| 启动与异常 | 初值、首帧、就绪、漏帧保持上限、恢复/停机规则 | 待填写 |
| 物理层 | 波特率、8N1/8E1、实际分频、换向条件、终端接线 | 待填写 |
| 报文和联测 | 字段表、帧样例、CRC、序号、双方负责人和版本 | 待填写 |

**代码与资料定位**

- [主程序](FADEC_C2000_32bit/app/f28335_main.c)：第17、51、71–76行，demo开关、5ms调度、模型调用与输出快照。
- [演示输入](FADEC_C2000_32bit/app/demo_inputs.c)：第5–15行，清空并自动填入输入。
- [顶层模型连线](FADEC_C2000_32bit/generated/FADECSystem.c)：第45–53行多速率；第151、222、307行模块调用；第427–495行常量/占位输出。
- [APU计算](FADEC_C2000_32bit/generated/APUPlant.c)：第229–249行燃油计算；第267–322行T5与NG2；第384行频率换算；第953、963行电阻值。
- [IO反馈计算](FADEC_C2000_32bit/generated/IOFeedbackIntegrated.c)：第44–72行开关回采；第159–165行FuelCmd对应的wfma回采。
- [模型输入输出类型](FADEC_C2000_32bit/generated/FADECSystem.h)：第95–247行。
- [APU接口语义](FADEC_C2000_32bit/interfaces/apu_ports.json)：WF单位仍待确认，T5/Delta应按这里和计算代码共同核对。
- [旧示例主程序](../02_示例工程/changeRS485/changeRS485/SRC/main.c)：第405行自产燃油曲线，第415行附近输出通道。
- [TI RS485设计指南](https://www.ti.com/lit/pdf/slla272)：共享半双工总线的发送互斥与电气条件；不规定本项目应用帧或先后顺序。


========== FILE: E:\01_FADEC\03_航电联调\03-集成工程\FADEC新模型_接口与通信初查_20260923.md ==========
# FADEC新模型：接口与通信只读初查

tony老师，本记录回答“当前交付代码做了什么、还缺什么，以及今后应怎样确定发什么/收什么”。

- 核对日期：2026-09-23。
- 工程：E:\01_FADEC\03_航电联调\03-集成工程\FADEC_C2000_32bit。
- 本次仅静态阅读代码、接口JSON、构建配置和既有报告；未改源文件、未编译运行、未烧录、未进行实机通信测量。
- 续学入口：[RS485_学习归档与续学提示词_20260923.md](RS485_学习归档与续学提示词_20260923.md)。
- 本文中的来源/目的地分组是候选方案，不是对端已经认可的通信合同。

## 🔎 1. 核心结论

1. 顶层模型有 **55个输入、78个输出，全部标量**。不是旧demo的20输入/24输出。
2. 顶层FADECSystem集成APUPlant、IDAController、ESCController、IOFeedbackIntegrated。代码包含APU动态计算、舱门/ESC状态逻辑和电气反馈仿真，不能仅凭“FADECSystem”这个名称把它认成真实FADEC板的完整主控制律。
3. 基础调用周期 **5ms**；IDA、ESC内部每4步即 **20ms** 执行。APU与IO每个基础步执行。用户的10ms通信要求需与这组节拍分别处理。
4. 默认输入来自板上自动演示：fadec_demo_enabled=1，每次demo_inputs先清空整个输入结构，再填写演示工况。
5. 输出目前只保存在FADECSystem_Y及fadec_outputs内存变量中。没有因为字段叫Voltage、mV、Ohm或Tx就自动产生真实电信号或串口报文。
6. 应用层尚无RS485/SCI收发、DE/RE方向控制、帧编解码、CRC或通信超时实现；BSP中的寄存器定义和默认中断不是可用的通信协议栈。
7. PC的host_main.c读取CSV做算法回归，不是与开发板通信的上位机。
8. 已有构建产物、编译日志和PC回归通过记录；交付声明hardware_run_performed=false。本次没有重新构建或复现测试，不能认定已烧录、已联调或满足5ms/10ms实时要求。

## 🧭 2. 实际调用路径与代码入口

板端当前执行路径：

初始化系统/Flash/中断/定时器
→ FADECSystem_initialize()（一次）
→ Timer0按5ms设置pending
→ 主循环领取任务、标记busy
→ fadec_demo_inputs()（默认启用）
→ FADECSystem_step()
→ fadec_outputs = FADECSystem_Y
→ 更新执行计数/最大观测周期数
→ 清除busy

| 核对点 | 位置 | 已看到的行为 |
|---|---|---|
| 演示模式默认开启 | [app/f28335_main.c](FADEC_C2000_32bit/app/f28335_main.c)，17行 | fadec_demo_enabled=1 |
| 基础周期 | 同文件51行 | ConfigCpuTimer(...,150.0F,5000.0F)，单位微秒 |
| 调度超限 | 同文件22–31行 | 新节拍来时pending/busy未清，计数并停止Timer0 |
| 模型调用与输出快照 | 同文件70–81行 | demo_inputs→step→复制输出；不是串口发送 |
| 演示输入覆盖 | [app/demo_inputs.c](FADEC_C2000_32bit/app/demo_inputs.c)，5–15行 | 每次memset整个U，再设部分字段 |
| 内部20ms子任务 | [generated/FADECSystem.c](FADEC_C2000_32bit/generated/FADECSystem.c)，45–53行起 | 每4个基础步调度 |
| C结构体声明 | [generated/FADECSystem.h](FADEC_C2000_32bit/generated/FADECSystem.h)，95行起输入、160行起输出 | 顶层字段类型与名称 |
| PC离线程序 | [app/host_main.c](FADEC_C2000_32bit/app/host_main.c)，7–15行 | CSV输入、0.005s序列检查、CSV输出 |
| 通信尚未实现的交付说明 | [scripts/create_communication_handover.py](FADEC_C2000_32bit/scripts/create_communication_handover.py)，54行 | 明确列出未实现内容 |

fadec_max_step_cycles测量当前输入生成、模型计算、输出复制等局部代码段，不是电脑↔开发板或开发板↔FADEC的通信往返时间。
fadec_overruns检测的是周期任务来不及处理，不是“输入通信超时”；两种超时不能混为一谈。

关闭演示模式也不会自动生成正确输入：仍需为所有被使用的输入定义初始化、来源、有效性与更新规则。

## ↔️ 3. “我发什么、收什么”的候选分配

首先分清两个问题：

- C接口：模型U有哪些字段，Y有哪些字段？当前源码能回答。
- 设备通信合同：字段由谁产生、发给谁、何时发、怎样编码？当前源码不能单独全部回答。

| 候选方向 | 字段/类别示例 | 确定程度 |
|---|---|---|
| 电脑→模型板 | APU_H、APU_Ma等环境条件 | 合理候选，需试验方案确认 |
| 电脑→模型板 | APU偏移/锁定/归零、IDA故障与卡滞、ESC故障注入等 | 合理候选；布尔输入不能当连续偏差任意赋值 |
| 电脑→模型板 | ESC限值等参数 | 是否每帧更新或低频配置待定 |
| 真实FADEC→模型板 | StartOutput、StarterEnable、TappedCmd、FuelCmd、IDA_CMD_A/B/C | 控制命令候选，需真实FADEC接口确认 |
| 真实FADEC→模型板 | IGV/SCV电流指令、多路IO命令、ESC起动转速等 | 来源、单位、编码仍需逐项确认 |
| 来源待定→模型板 | APU_WF | 电脑直接给定，还是FADEC命令经独立换算产生，当前未接通 |
| 模型板→真实FADEC | 转速/频率、传感器数值、风门位置、IO反馈等 | 反馈候选；对端究竟需要工程量还是传感器等效量须确认 |
| 模型板→电脑 | 模型输出、内部状态、诊断与运行统计 | 监视候选，不必全部每周期发送 |
| 模型内部 | APU_NG2_RPM→ESC速度输入 | 已内部连通，无需电脑重复回传以维持这条连接 |

最新用户明确的是“电脑发送输入、模型板向FADEC输出、通信RS485”。FADEC返回控制量是实现闭环的合理预期，但尚没有读取真实FADEC板的协议。不能把表中的候选标为已完成对接。

同一个输入若既允许PC写、又允许FADEC写，需要模式或所有权规则，避免互相覆盖。若三方共享总线，还需地址与发送时机安排；若是两条独立链路，则需确认各自SCI端口和收发器。这里不擅自确定拓扑。

## ⚠️ 4. 影响字段解释的实质问题

### 4.1 FuelCmd与APU_WF不能直接合并

- FADECSystem.c约151行将APU_WF交给APUPlant。
- 约228行将FuelCmd交给IO反馈模型，约286/326行送ESC。
- IOFeedbackIntegrated.c约159–165行：I_FSVFdbkI=wfma，I_FSVFdbkV=I_FSVFdbkI*106。
- 这没有实现“真实FADEC燃油指令→APU燃油流量”的完整执行机构换算。
- APU_WF的kg/s在接口说明中仍是基于能量方程的推断，标定单位需要确认。

### 4.2 实际APU_T5与教学绝对温度例子不同

[interfaces/apu_ports.json](FADEC_C2000_32bit/interfaces/apu_ports.json)约209行将T5解释为相对进气总温的温差量。
APUPlant.c约267行计算Product5-Product3，随后滤波、下限处理得到输出；Product3来自进气温度相关计算。
因此不能直接把APU_T5标签写成“绝对℃”，也不能把之前教学的150.3℃缩放规则直接用于它。
reports/interface_report.json只泛称排气温度，不能覆盖更具体的代码与接口说明。

### 4.3 名字像物理量，不代表已产生物理输出

- APU_T2Delta与APU_ToilDelta影响电阻输出：T2Ohm=T2Delta+1200，ToilOhm=ToilDelta+120（APUPlant.c约953/963行）。
- Vpower=VpowerDelta+28（约958行）。
- EGT1mvDelta、EGT2mvDelta在C接口中是boolean_T，不是任意小数的偏移量。
- IO的电流、电压反馈是模型计算值；interfaces/io_ports.json说明其为electrical_feedback_emulator，units_confirmed=false。
- FADEC端若需要原模拟量/频率含义，必须共同约定RS485收到数值后如何接入其软件；模型板上变量赋值不等于引脚上真的产生电压、电阻或频率。

### 4.4 不是全部端口都已实现动态功能

- IO_DmmPwrCmd列为输入，但当前FADECSystem.c未引用该U字段。
- APU_OLSOhm=120、APU_P2mV=56.5384636、APU_P2m=98在顶层初始化为常量。
- IO_BldAirReq、IO_BldVlvClsd、IO_ExciterDiag1/2、IO_OilFiltImpendBypass、IO_DownLoadEnable1/2当前由顶层初始化为零，未见对应动态更新。
- ESC_INIT_Complete按State==1产生；不能只凭“Complete”名称解释完成时机。
- ESC状态按生成代码为0=POWER_OFF、1=INIT、2=Wrap_Test、3=NORMAL。
- IDA掉电时内部状态与外部状态码是否同步复位，需模型方进一步确认；本次不修改算法。

这些项目应进入模型接口确认清单，不能用“55输入78输出”推导出所有功能完整。

## ⏱️ 5. 通信容量初算与类型边界

输入类型统计：30个boolean_T、23个real32_T、1个uint32_T、1个uint16_T。
输出类型统计：14个boolean_T、57个real32_T、2个uint32_T、5个uint16_T。
输入分组：共用4、IDA8、APU17、IO9、ESC17。
输出分组：IDA6、APU23、IO31、ESC18。

仅作可行性示例，假设布尔每项1个8位线路字节、float32每项4字节、uint16为2字节、uint32为4字节：

| 方向 | 载荷计算 | 载荷字节数 |
|---|---|---:|
| 全量输入 | 30×1 + 23×4 + 1×4 + 1×2 | 128 |
| 全量输出 | 14×1 + 57×4 + 2×4 + 5×2 | 260 |
| 合计 | 不含任何协议头或校验 | 388 |

若全量输入输出在同一115200/8N1链路顺序传送，纯线路时间为：
388×10÷115200×1000≈33.681ms。
该条件下连纯传输都超过10ms；不能照搬旧教学21字节、1.823ms的结论。

这不代表最终方案不可行。实际需要先选字段、区分PC与FADEC链路、区分5/20ms动态量与低频参数、确认表示精度及可用波特率，再设计协议和调度。没有在本轮批准任何压缩、分帧或提速方案。
同时，全量输出260字节超过教学帧单字节长度字段的255上限，正式协议必须重新评估长度字段、分帧或数据集划分。

[rtwtypes.h](FADEC_C2000_32bit/generated/rtwtypes.h)说明char/int为16位，uint8_T和boolean_T基于unsigned int。
[f28335_main.c](FADEC_C2000_32bit/app/f28335_main.c)第10行检查CHAR_BIT==16，第11行检查当前COFF下real_T为32位。
协议必须显式定义8位线路数据单元、整数/浮点表示、字节序、布尔/枚举编码；不得直接把FADECSystem_U/Y的结构体内存连同sizeof发出去。内存布局与协议载荷布局不是一回事。

## 🗂️ 6. 工程副本、构建与验证证据

- 根app与ccs/FADECSystem_CCS/app中的f28335_main.c、demo_inputs.c、demo_inputs.h在本次检查时内容一致。
- CCS工程使用复制源码的方式；根目录源码、CCS导入副本不是自动实时同步的同一个文件。
- FADECSystem.projectspec及scripts/build_ccs.py涉及复制；scripts/build.py显式列出app源文件。未来新增通信文件需同步维护构建输入清单，不能认为放入目录就一定参与编译。
- README与reports/validation.json记录60s、12001点、78输出的PC单精度算法回归通过，范围明示不是C28x/PIL验证。
- delivery_manifest.json记录历史TI/CCS构建通过及hardware_run_performed=false。
- 本次核对build/c2000/FADECSystem.out和ccs/FADECSystem_CCS/Debug/FADECSystem_CCS.out存在，哈希与交付清单对应；只证明对应交付快照的产物存在，不证明实际开发板已运行。
- 30MHz晶振/150MHz CPU为框架假设，板子实际配置需核对。
- SCI默认中断中存在ESTOP0/无限循环占位，不能把它们当作已工作的收包中断。

可用资料：
[README](FADEC_C2000_32bit/README.md)、
[validation.json](FADEC_C2000_32bit/reports/validation.json)、
[system_ports.json](FADEC_C2000_32bit/interfaces/system_ports.json)、
[c_interface.json](FADEC_C2000_32bit/reports/c_interface.json)、
[交接PDF](FADEC_C2000_32bit/reports/handover_render/handover.pdf)、
[手册PDF](FADEC_C2000_32bit/reports/manual_render/manual.pdf)。

部分生成脚本提到outputs/FADEC_32bit内的docx/xlsx，但当前目录未找到这些文件，不把它们当作现成可用资料。PDF本次只确认文件存在，没有完成逐页视觉审阅。

## ❓ 7. 后续实施前最少需要补齐的信息

1. 实际开发板型号、RS485口数、SCI引脚、收发器与方向控制；PC和FADEC各接哪里，是否共用总线。
2. 真实FADEC板的RS485协议/字段表：它发送什么，期望收到什么，支持何种波特率与角色。
3. 每个输入由PC、FADEC还是本地参数提供；每个输出送FADEC、送PC或只作内部诊断。
4. FuelCmd与APU_WF的实际关系，T5温差量与对端温度需求的转换，IO电流等标定单位。
5. 通信10ms的具体指标和范围；保持模型5ms/内部20ms，还是由模型方提供经验证的其他版本。
6. 开机无数据、短时无新帧、输入过期、断线恢复的动作，分别按来源和信号确定。
7. 实机耗时、缓存容量、溢出计数、CRC错误/丢帧统计与一致性保护的验收方法。

以上问题记录待后续确认，不要求用户现在回答，也不阻塞本次学习归档。

## 📋 8. 完整顶层端口清单（自动核对）

下面清单从当前C结构体、system_ports.json、c_interface.json及interface_report.json交叉核对生成。
“交付说明”列保留报告描述，属于交付资料中的解释；存在推断、待确认或与更细代码不一致时，以第4节警示和进一步核对为准。
模型端口编号不是RS485地址，也不是帧内字节偏移。完整名称和实际C字段可能因代码生成截断而不同。
表中的周期为交付报告的模型信号更新周期，不代表已经确定的RS485发送周期。


### 8.1 模型输入（55项，FADECSystem_U）

| 端口 | 完整接口名 | C字段（省略结构体前缀） | C类型 | 模型周期ms | 内部映射 | 交付说明及单位线索 |
|---:|---|---|---|---:|---|---|
| 1 | `StartOutput` | `StartOutput` | `boolean_T` | 5 | io.StartOutput; esc.Start_Output | 共用起动输出指令，送至 ESC 与回采模块。 |
| 2 | `StarterEnable` | `StarterEnable` | `boolean_T` | 5 | apu.startEnable1; io.StarterEnable; esc.STR_ENA; esc.Starter_Enable | 共用起动使能，同时送至 APU、ESC 的两路使能和回采模块。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 3 | `TappedCmd` | `TappedCmd` | `uint32_T` | 5 | io.TappedCmd; esc.Tapped_CMD | 共用引气指令，送至 ESC 和回采模块。整数指令编码需按测试台协议约定。 |
| 4 | `FuelCmd` | `FuelCmd` | `real32_T` | 5 | io.wfma; esc.Fuel_CMD | 共用燃油执行器指令，送至 ESC 和回采 wfma。与 APU_WF 燃油流量分开。 |
| 5 | `IDA_CMD_A` | `IDA_CMD_A` | `boolean_T` | 20 | door.DOOR_CMD_A | 风门命令编码高位 A，与 B、C 组成三位命令。 |
| 6 | `IDA_CMD_B` | `IDA_CMD_B` | `boolean_T` | 20 | door.DOOR_CMD_B | 风门命令编码中位 B。 |
| 7 | `IDA_CMD_C` | `IDA_CMD_C` | `boolean_T` | 20 | door.DOOR_CMD_C | 风门命令编码低位 C。 |
| 8 | `IDA_Power_Off` | `IDA_Power_Off` | `boolean_T` | 20 | door.Power_Off | 风门断电控制。 |
| 9 | `IDA_Actuator_Fault_Handle` | `IDA_Actuator_Fault_Handle` | `boolean_T` | 20 | door.Actuator_Fault_Handle | 风门执行机构故障注入/处理输入。 |
| 10 | `IDA_Controller_Fault_Handle` | `IDA_Controller_Fault_Handle` | `boolean_T` | 20 | door.Controller_Fault_Handle | 风门控制器故障注入/处理输入。 |
| 11 | `IDA_Pinned` | `IDA_Pinned` | `boolean_T` | 20 | door.DOOR_Pinned | 风门固定开启/卡钉条件。 |
| 12 | `IDA_STUCK_Handle` | `IDA_STUCK_Handle` | `boolean_T` | 20 | door.STUCK_Handle | 风门卡滞故障处理输入。 |
| 13 | `APU_H` | `APU_H` | `real32_T` | 5 | apu.H | 飞行高度，进入环境大气计算，单位 m。；APU接口补充：m (from atmosphere schedule) |
| 14 | `APU_Ma` | `APU_Ma` | `real32_T` | 5 | apu.Ma | 飞行马赫数，无量纲。；APU接口补充：1 |
| 15 | `APU_WF` | `APU_WF` | `real32_T` | 5 | apu.WF | APU 本体燃油流量输入。按能量方程推断单位 kg/s，须确认标定。示例 t>50 s 为零。；APU接口补充：kg/s (inferred from energy equation; confirm contract) |
| 16 | `APU_IGVcurrentmA` | `APU_IGVcurrentmA` | `real32_T` | 5 | apu.IGVcurrentmA | 进口导叶执行器电流指令，按名称为 mA。；APU接口补充：mA (port naming) |
| 17 | `APU_T2Delta` | `APU_T2Delta` | `real32_T` | 5 | apu.T2Delta | 进气温度模拟偏差输入。；APU接口补充：ohm offset, NOT temperature offset |
| 18 | `APU_ToilDelta` | `APU_ToilDelta` | `real32_T` | 5 | apu.ToilDelta | 滑油温度模拟偏差输入。；APU接口补充：ohm offset, NOT temperature offset |
| 19 | `APU_SCVcurrentmA` | `APU_SCVcurrentmA` | `real32_T` | 5 | apu.SCVcurrentmA | SCV 执行器电流指令，按名称为 mA。；APU接口补充：mA (port naming) |
| 20 | `APU_LOPadj` | `APU_LOPadj` | `boolean_T` | 5 | apu.LOPadj | 滑油压力调整/故障逻辑，原模型为 boolean，仅能表示 0/1。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 21 | `APU_NGDelata1` | `APU_NGDelata1` | `boolean_T` | 5 | apu.NGDelata1 | 第一路转速偏差逻辑，保留原名称 Delata；原模型为 boolean。；APU接口补充：boolean added as 0/1 to internal angular speed before RPM conversion |
| 22 | `APU_NGDelata2` | `APU_NGDelata2` | `boolean_T` | 5 | apu.NGDelata2 | 第二路转速偏差逻辑，原模型为 boolean。；APU接口补充：boolean added as 0/1 to internal angular speed before RPM conversion |
| 23 | `APU_NGLockFlag1` | `APU_NGLockFlag1` | `boolean_T` | 5 | apu.NGLockFlag1 | 第一路转速锁定标志。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 24 | `APU_NGLockFlag2` | `APU_NGLockFlag2` | `boolean_T` | 5 | apu.NGLockFlag2 | 第二路转速锁定标志。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 25 | `APU_EGT1mvDelta` | `APU_EGT1mvDelta` | `boolean_T` | 5 | apu.EGT1mvDelta | 第一路排气温度毫伏偏差逻辑；原模型为 boolean。；APU接口补充：boolean added as 0/1 before division by 25; true gives 0.04 output increment |
| 26 | `APU_EGT2mvDelta` | `APU_EGT2mvDelta` | `boolean_T` | 5 | apu.EGT2mvDelta | 第二路排气温度毫伏偏差逻辑；原模型为 boolean。；APU接口补充：boolean added as 0/1 before division by 25; true gives 0.04 output increment |
| 27 | `APU_EGT1ToZeroFlag` | `APU_EGT1ToZeroFlag` | `boolean_T` | 5 | apu.EGT1ToZeroFlag | 第一路 EGT 信号归零故障标志。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 28 | `APU_EGT2ToZeroFlag` | `APU_EGT2ToZeroFlag` | `boolean_T` | 5 | apu.EGT2ToZeroFlag | 第二路 EGT 信号归零故障标志。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 29 | `APU_VpowerDelta` | `APU_VpowerDelta` | `real32_T` | 5 | apu.VpowerDelta | 电源电压模拟偏差输入。；APU接口补充：V offset |
| 30 | `IO_DmmPwrCmd` | `IO_DmmPwrCmd` | `real32_T` | 5 | io.DmmPwrCmd | DMM 电源命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 31 | `IO_Exciter` | `IO_Exciter` | `real32_T` | 5 | io.Exciter | 点火器命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 32 | `IO_FuelValue1` | `IO_FuelValue1` | `real32_T` | 5 | io.FuelValue1 | 燃油阀 1命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 33 | `IO_FuelValue2` | `IO_FuelValue2` | `real32_T` | 5 | io.FuelValue2 | 燃油阀 2命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 34 | `IO_28VExcite` | `IO_28VExcite` | `real32_T` | 5 | io.28VExcite | 28 V 励磁命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 35 | `IO_AntiSurgeValue` | `IO_AntiSurgeValue` | `real32_T` | 5 | io.AntiSurgeValue | 防喘阀命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 36 | `IO_OilPumpVlv` | `IO_OilPumpVlv` | `real32_T` | 5 | io.OilPumpVlv | 滑油泵阀命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 37 | `IO_RTL` | `IO_RTL` | `real32_T` | 5 | io.RTL | RTL 通道命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 38 | `IO_BldSrvCmd` | `IO_BldSrvCmd` | `real32_T` | 5 | io.BldSrvCmd | 引气伺服命令输入；回采模块按原模型开关阈值/比例关系生成反馈。 |
| 39 | `ESC_BSG_Short_Fault_Insert` | `ESC_BSG_Short_Fault_Insert` | `boolean_T` | 20 | esc.BSG_Short_Fault_Insert | BSG 短路故障注入输入。 |
| 40 | `ESC_BSG_Gen_VLo_Fault_Insert` | `ESC_BSG_Gen_VLo_Fault_Insert` | `boolean_T` | 20 | esc.BSG_Gen_VLo_Fault_Insert | BSG 发电低压故障注入输入。 |
| 41 | `ESC_Fuel_Filter_Block_Fault_Insert` | `ESC_Fuel_Filter_Block_Fault_Ins` | `boolean_T` | 20 | esc.Fuel_Filter_Block_Fault_Insert | 燃油滤堵塞故障注入输入。 |
| 42 | `ESC_Fuel_Filter_Sensor_Fault_Insert` | `ESC_Fuel_Filter_Sensor_Fault_In` | `boolean_T` | 20 | esc.Fuel_Filter_Sensor_Fault_Insert | 燃油滤传感器故障注入输入。 |
| 43 | `ESC_Fuel_Pump_Fault_Insert` | `ESC_Fuel_Pump_Fault_Insert` | `boolean_T` | 20 | esc.Fuel_Pump_Fault_Insert | 燃油泵故障注入输入。 |
| 44 | `ESC_BSG_Overheat_Fault_Insert` | `ESC_BSG_Overheat_Fault_Insert` | `boolean_T` | 20 | esc.BSG_Overheat_Fault_Insert | BSG 过热故障注入输入。 |
| 45 | `ESC_Software_Hardware_Failure_Insert` | `ESC_Software_Hardware_Failure_I` | `boolean_T` | 20 | esc.ESC_Software_Hardware_Failure_Insert | 软硬件失效故障注入输入。 |
| 46 | `ESC_Emergency_Stop` | `ESC_Emergency_Stop` | `boolean_T` | 20 | esc.Emergency_Stop | 紧急停机条件。 |
| 47 | `ESC_Wrap_Fault_Switch` | `ESC_Wrap_Fault_Switch` | `boolean_T` | 20 | esc.Wrap_Fault_Switch | 环回测试故障开关。 |
| 48 | `ESC_TappedReqSwitch` | `ESC_TappedReqSwitch` | `boolean_T` | 20 | esc.TappedReqSwitch | 引气请求开关。 |
| 49 | `ESC_FC531LowLimit` | `ESC_FC531LowLimit` | `real32_T` | 20 | esc.FC531LowLimit | FC531 转速下限阈值，rpm。 |
| 50 | `ESC_FC531UpLimit1` | `ESC_FC531UpLimit1` | `real32_T` | 20 | esc.FC531UpLimit1 | FC531 转速上限阈值，rpm。 |
| 51 | `ESC_FC531LowLimitStart` | `ESC_FC531LowLimitStart` | `real32_T` | 20 | esc.FC531LowLimitStart | 起动阶段 FC531 转速下限，rpm。 |
| 52 | `ESC_FC531UpLimitStart` | `ESC_FC531UpLimitStart` | `real32_T` | 20 | esc.FC531UpLimitStart | 起动阶段 FC531 转速上限，rpm。 |
| 53 | `ESC_Overheat_Fault_Insert` | `ESC_Overheat_Fault_Insert` | `boolean_T` | 20 | esc.ESC_Overheat_Fault_Insert | 过热故障注入输入。 |
| 54 | `ESC_Starter_Speed_CMD` | `ESC_Starter_Speed_CMD` | `real32_T` | 20 | esc.Starter_Speed_CMD | 起动机转速指令，送至 ESC 转发路径；不等于 APU 实际转速反馈。 |
| 55 | `ESC_Wrap_Around_Test` | `ESC_Wrap_Around_Test` | `uint16_T` | 20 | esc.Wrap_Around_Test | 环回测试指令/测试字，uint16；示例测试值 255。 |

### 8.2 模型输出（78项，FADECSystem_Y）

| 端口 | 完整接口名 | C字段（省略结构体前缀） | C类型 | 模型周期ms | 内部映射 | 交付说明及单位线索 |
|---:|---|---|---|---:|---|---|
| 1 | `IDA_POS_A` | `IDA_POS_A` | `boolean_T` | 20 | door.IDA_POS_A | 风门位置编码 A。 |
| 2 | `IDA_POS_B` | `IDA_POS_B` | `boolean_T` | 20 | door.IDA_POS_B | 风门位置编码 B。 |
| 3 | `IDA_POS_C` | `IDA_POS_C` | `boolean_T` | 20 | door.IDA_POS_C | 风门位置编码 C。 |
| 4 | `IDA_Actual_DOOR_Angle` | `IDA_Actual_DOOR_Angle` | `real32_T` | 20 | door.IDA_Actual_DOOR_Angle | 风门实际角度模型输出。 |
| 5 | `IDA_OPSTATE` | `IDA_OPSTATE` | `uint16_T` | 20 | door.IDA_OPSTATE | 风门运行状态码。 |
| 6 | `IDA_CMD_OUT` | `IDA_CMD_OUT` | `uint16_T` | 20 | door.IDA_CMD_OUT | 风门控制命令输出编码。 |
| 7 | `APU_T5` | `APU_T5` | `real32_T` | 5 | apu.APU_T5 | APU 排气温度计算输出。；APU接口补充：temperature difference relative to inlet total temperature, filtered and clamped; not absolute K/C |
| 8 | `APU_NG_pct` | `APU_NG_pct` | `real32_T` | 5 | apu.APU_NG_pct | APU 转速百分比输出。；APU接口补充：percent (RPM/44000*100, filtered) |
| 9 | `APU_p_t0` | `APU_p_t0` | `real32_T` | 5 | apu.APU_p_t0 | 环境总压计算输出。；APU接口补充：Pa (inlet total pressure) |
| 10 | `APU_IGVdisp_mm` | `APU_IGVdisp_mm` | `real32_T` | 5 | apu.APU_IGVdisp_mm | 进口导叶执行器位移，mm。；APU接口补充：mm (port naming) |
| 11 | `APU_IGVAng` | `APU_IGVAng` | `real32_T` | 5 | apu.APU_IGVAng | 进口导叶角度输出。；APU接口补充：deg (lookup convention) |
| 12 | `APU_T2Ohm` | `APU_T2Ohm` | `real32_T` | 5 | apu.APU_T2Ohm | 进气温度电阻模拟值，Ohm。；APU接口补充：ohm |
| 13 | `APU_ToilOhm` | `APU_ToilOhm` | `real32_T` | 5 | apu.APU_ToilOhm | 滑油温度电阻模拟值，Ohm。；APU接口补充：ohm |
| 14 | `APU_OLSOhm` | `APU_OLSOhm` | `real32_T` | 0 | apu.APU_OLSOhm | 滑油液位电阻模拟值，Ohm。；APU接口补充：ohm (port naming; internal name OLSV conflicts) |
| 15 | `APU_SCVdisp_mm` | `APU_SCVdisp_mm` | `real32_T` | 5 | apu.APU_SCVdisp_mm | SCV 执行器位移，mm。；APU接口补充：mm (port naming) |
| 16 | `APU_SCVdispAng` | `APU_SCVdispAng` | `real32_T` | 5 | apu.APU_SCVdispAng | SCV 执行器角度输出。；APU接口补充：deg (lookup convention) |
| 17 | `APU_PTmV` | `APU_PTmV` | `real32_T` | 5 | apu.APU_PTmV | PT 压力传感器毫伏模拟值。；APU接口补充：mV (lookup convention) |
| 18 | `APU_P2mV` | `APU_P2mV` | `real32_T` | 0 | apu.APU_P2mV | P2 压力传感器毫伏模拟值。；APU接口补充：mV (lookup convention) |
| 19 | `APU_DPmV` | `APU_DPmV` | `real32_T` | 5 | apu.APU_DPmV | 压差传感器毫伏模拟值。；APU接口补充：mV (lookup convention) |
| 20 | `APU_LOP` | `APU_LOP` | `boolean_T` | 5 | apu.APU_LOP | 滑油压力模拟输出。；APU接口补充：boolean control/fault flag; not an analog magnitude |
| 21 | `APU_NG2_pct` | `APU_NG2_pct` | `real32_T` | 5 | apu.APU_NG2_pct | 第二路转速百分比。；APU接口补充：percent (RPM/44000*100, filtered) |
| 22 | `APU_NG2_RPM` | `APU_NG2_RPM` | `real32_T` | 5 | apu.APU_NG2_RPM | 第二路转速，rpm；同时在模型内部反馈至 ESC。；APU接口补充：rpm |
| 23 | `APU_NG2_Hz` | `APU_NG2_Hz` | `real32_T` | 5 | apu.APU_NG2_Hz | 第二路转速频率输出，Hz；与 rpm 的换算按模型传感器系数。；APU接口补充：Hz, gain 0.431818 from RPM |
| 24 | `APU_EGT1mv` | `APU_EGT1mv` | `real32_T` | 5 | apu.APU_EGT1mv | 第一路 EGT 热电偶毫伏模拟值。；APU接口补充：model temperature-difference channel /25; thermocouple calibration not verified |
| 25 | `APU_EGT2mv` | `APU_EGT2mv` | `real32_T` | 5 | apu.APU_EGT2mv | 第二路 EGT 热电偶毫伏模拟值。；APU接口补充：model temperature-difference channel /25; thermocouple calibration not verified |
| 26 | `APU_Vpower` | `APU_Vpower` | `real32_T` | 5 | apu.APU_Vpower | 电源电压模拟输出。；APU接口补充：V |
| 27 | `APU_DP` | `APU_DP` | `real32_T` | 5 | apu.APU_DP | 压差物理量输出。；APU接口补充：pressure model value; unit pending |
| 28 | `APU_PT` | `APU_PT` | `real32_T` | 5 | apu.APU_PT | PT 压力物理量输出。；APU接口补充：pressure model value; unit pending |
| 29 | `APU_P2m` | `APU_P2m` | `real32_T` | 0 | apu.APU_P2m | P2 压力物理量输出。；APU接口补充：pressure model constant 98; unit pending |
| 30 | `IO_ExciterVoltage` | `IO_ExciterVoltage` | `real32_T` | 5 | io.IO_ExciterVoltage | 点火器电压反馈模拟输出，V。 |
| 31 | `IO_ExciterCurrent` | `IO_ExciterCurrent` | `real32_T` | 5 | io.IO_ExciterCurrent | 点火器电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 32 | `IO_FuelValue1Voltage` | `IO_FuelValue1Voltage` | `real32_T` | 5 | io.IO_FuelValue1Voltage | 燃油阀 1电压反馈模拟输出，V。 |
| 33 | `IO_FuelValue1Current` | `IO_FuelValue1Current` | `real32_T` | 5 | io.IO_FuelValue1Current | 燃油阀 1电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 34 | `IO_StarterEnablerCurrent` | `IO_StarterEnablerCurrent` | `real32_T` | 5 | io.IO_StarterEnablerCurrent | 起动使能电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 35 | `IO_FuelValue2Voltage` | `IO_FuelValue2Voltage` | `real32_T` | 5 | io.IO_FuelValue2Voltage | 燃油阀 2电压反馈模拟输出，V。 |
| 36 | `IO_FuelValue2Current` | `IO_FuelValue2Current` | `real32_T` | 5 | io.IO_FuelValue2Current | 燃油阀 2电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 37 | `IO_StarterEnableVoltage` | `IO_StarterEnableVoltage` | `real32_T` | 5 | io.IO_StarterEnableVoltage | 起动使能电压反馈模拟输出，V。 |
| 38 | `IO_28VExciteVoltage` | `IO_28VExciteVoltage` | `real32_T` | 5 | io.IO_28VExciteVoltage | 28 V 励磁电压反馈模拟输出，V。 |
| 39 | `IO_28VExciteCurrent` | `IO_28VExciteCurrent` | `real32_T` | 5 | io.IO_28VExciteCurrent | 28 V 励磁电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 40 | `IO_StartOutputVoltage` | `IO_StartOutputVoltage` | `real32_T` | 5 | io.IO_StartOutputVoltage | 起动输出电压反馈模拟输出，V。 |
| 41 | `IO_StartOutputCurrent` | `IO_StartOutputCurrent` | `real32_T` | 5 | io.IO_StartOutputCurrent | 起动输出电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 42 | `IO_AntiSurgeValueVoltage` | `IO_AntiSurgeValueVoltage` | `real32_T` | 5 | io.IO_AntiSurgeValueVoltage | 防喘阀电压反馈模拟输出，V。 |
| 43 | `IO_I_FSVFdbkI` | `IO_I_FSVFdbkI` | `real32_T` | 5 | io.IO_I_FSVFdbkI | 燃油执行器反馈电流模型输出，由 FuelCmd/wfma 通道计算；标定单位需确认。 |
| 44 | `IO_AntiSurgeValueCurrent` | `IO_AntiSurgeValueCurrent` | `real32_T` | 5 | io.IO_AntiSurgeValueCurrent | 防喘阀电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 45 | `IO_OilPumpVlvVoltage` | `IO_OilPumpVlvVoltage` | `real32_T` | 5 | io.IO_OilPumpVlvVoltage | 滑油泵阀电压反馈模拟输出，V。 |
| 46 | `IO_OilPumpVlvCurrent` | `IO_OilPumpVlvCurrent` | `real32_T` | 5 | io.IO_OilPumpVlvCurrent | 滑油泵阀电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 47 | `IO_TappedCmdVoltage` | `IO_TappedCmdVoltage` | `real32_T` | 5 | io.IO_TappedCmdVoltage | 引气命令电压反馈模拟输出，V。 |
| 48 | `IO_TappedCmdCurrent` | `IO_TappedCmdCurrent` | `real32_T` | 5 | io.IO_TappedCmdCurrent | 引气命令电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 49 | `IO_RTLVoltage` | `IO_RTLVoltage` | `real32_T` | 5 | io.IO_RTLVoltage | RTL 通道电压反馈模拟输出，V。 |
| 50 | `IO_RTLCurrent` | `IO_RTLCurrent` | `real32_T` | 5 | io.IO_RTLCurrent | RTL 通道电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 51 | `IO_BldSrvCmdVoltage` | `IO_BldSrvCmdVoltage` | `real32_T` | 5 | io.IO_BldSrvCmdVoltage | 引气伺服电压反馈模拟输出，V。 |
| 52 | `IO_BldSrvCmdCurrent` | `IO_BldSrvCmdCurrent` | `real32_T` | 5 | io.IO_BldSrvCmdCurrent | 引气伺服电流反馈模拟输出，数值单位须与测试台标定确认。 |
| 53 | `IO_I_FSVFdbkV` | `IO_I_FSVFdbkV` | `real32_T` | 5 | io.IO_I_FSVFdbkV | 燃油执行器反馈电压模型输出。 |
| 54 | `IO_BldAirReq` | `IO_BldAirReq` | `real32_T` | 0 | io.IO_BldAirReq | 引气请求反馈逻辑模拟量。 |
| 55 | `IO_BldVlvClsd` | `IO_BldVlvClsd` | `real32_T` | 0 | io.IO_BldVlvClsd | 引气阀关闭反馈逻辑模拟量。 |
| 56 | `IO_ExciterDiag1` | `IO_ExciterDiag1` | `real32_T` | 0 | io.IO_ExciterDiag1 | 点火器诊断反馈第一路。 |
| 57 | `IO_ExciterDiag2` | `IO_ExciterDiag2` | `real32_T` | 0 | io.IO_ExciterDiag2 | 点火器诊断反馈第二路。 |
| 58 | `IO_OilFiltImpendBypass` | `IO_OilFiltImpendBypass` | `real32_T` | 0 | io.IO_OilFiltImpendBypass | 滑油滤器旁通预警反馈。 |
| 59 | `IO_DownLoadEnable1` | `IO_DownLoadEnable1` | `real32_T` | 0 | io.IO_DownLoadEnable1 | 下载使能反馈第一路。 |
| 60 | `IO_DownLoadEnable2` | `IO_DownLoadEnable2` | `real32_T` | 0 | io.IO_DownLoadEnable2 | 下载使能反馈第二路。 |
| 61 | `ESC_TAP_REQ` | `ESC_TAP_REQ` | `boolean_T` | 20 | esc.ESC_TAP_REQ | ESC 引气请求输出。 |
| 62 | `ESC_INIT_Complete` | `ESC_INIT_Complete` | `boolean_T` | 20 | esc.ESC_INIT_Complete | 原模型 State==1 时为真；名称为初始化完成，实际判断须以模型逻辑为准。 |
| 63 | `ESC_Starter_Enable_Tx` | `ESC_Starter_Enable_Tx` | `uint32_T` | 20 | esc.ESC_Starter_Enable_Tx | Starter_Enable 指令转发输出，供上层通信读取。 |
| 64 | `ESC_Tapped_CMD_Tx` | `ESC_Tapped_CMD_Tx` | `uint32_T` | 20 | esc.ESC_Tapped_CMD_Tx | Tapped_CMD 指令转发输出，供上层通信读取。 |
| 65 | `ESC_Fuel_CMD_Tx` | `ESC_Fuel_CMD_Tx` | `real32_T` | 20 | esc.ESC_Fuel_CMD_Tx | Fuel_CMD 指令转发输出，供上层通信读取。 |
| 66 | `ESC_Starter_Speed_CMD_Tx` | `ESC_Starter_Speed_CMD_Tx` | `real32_T` | 20 | esc.ESC_Starter_Speed_CMD_Tx | Starter_Speed_CMD 指令转发输出，供上层通信读取。 |
| 67 | `ESC_Wrap_Around_Test_Tx` | `ESC_Wrap_Around_Test_Tx` | `uint16_T` | 20 | esc.ESC_Wrap_Around_Test_Tx | Wrap_Around_Test 指令转发输出，供上层通信读取。 |
| 68 | `ESC_ESCState` | `ESC_ESCState` | `uint16_T` | 20 | esc.ESC_ESCState | ESC 状态码：0 断电，1 初始化，2 环回测试，3 正常。 |
| 69 | `ESC_shift22_29` | `ESC_shift22_29` | `real32_T` | 20 | esc.ESC_shift22_29 | ESC 位段/通信辅助输出，位段语义须与通信协议确认。 |
| 70 | `ESC_shift30_31` | `ESC_shift30_31` | `uint16_T` | 20 | esc.ESC_shift30_31 | ESC 位段/通信辅助输出，位段语义须与通信协议确认。 |
| 71 | `ESC_No` | `ESC_No` | `boolean_T` | 20 | esc.ESC_No | ESC 正常状态指示，State==3。 |
| 72 | `ESC_Overheat_Fault_Insert_Tx` | `ESC_Overheat_Fault_Insert_Tx` | `boolean_T` | 20 | esc.ESC_Overheat_Fault_Insert_Tx | 过热故障标志转发输出。 |
| 73 | `ESC_BSG_Short_Fault_Insert_Tx` | `ESC_BSG_Short_Fault_Insert_Tx` | `boolean_T` | 20 | esc.ESC_BSG_Short_Fault_Insert_Tx | BSG 短路故障标志转发输出。 |
| 74 | `ESC_BSG_Gen_VLo_Fault_Insert_Tx` | `ESC_BSG_Gen_VLo_Fault_Insert_Tx` | `boolean_T` | 20 | esc.ESC_BSG_Gen_VLo_Fault_Insert_Tx | BSG 发电低压故障标志转发输出。 |
| 75 | `ESC_Fuel_Filter_Block_Fault_Insert_Tx` | `ESC_Fuel_Filter_Block_Fault_Ins` | `boolean_T` | 20 | esc.ESC_Fuel_Filter_Block_Fault_Insert_Tx | 燃油滤堵塞故障标志转发输出。 |
| 76 | `ESC_Fuel_Filter_Sensor_Fault_Insert_Tx` | `ESC_Fuel_Filter_Sensor_Fault_In` | `boolean_T` | 20 | esc.ESC_Fuel_Filter_Sensor_Fault_Insert_Tx | 燃油滤传感器故障标志转发输出。 |
| 77 | `ESC_Fuel_Pump_Fault_Insert_Tx` | `ESC_Fuel_Pump_Fault_Insert_Tx` | `boolean_T` | 20 | esc.ESC_Fuel_Pump_Fault_Insert_Tx | 燃油泵故障标志转发输出。 |
| 78 | `ESC_BSG_Overheat_Fault_Insert_Tx` | `ESC_BSG_Overheat_Fault_Insert_T` | `boolean_T` | 20 | esc.ESC_BSG_Overheat_Fault_Insert_Tx | BSG 过热故障标志转发输出。 |

## 🔐 9. 本次关键资料指纹

用于日后判断文件是否已变化；仅覆盖下面这些关键文件，不代表整个目录已全面审计。

| 工程内路径 | SHA256 |
|---|---|
| `README.md` | `7b8e910f347ff817aea316f3c9aad1cbd7f1e16e2621d757f35a7338f6855fc9` |
| `app/f28335_main.c` | `0aafb5b47bc5dd24bc80cf6593ef389beef236aedf4ce530d32684d375feda3e` |
| `app/demo_inputs.c` | `eabeac7c420722d273592b0a2aee3bb0ef905d74a13b6ad5734e1484ea2e7d81` |
| `app/host_main.c` | `6e6ce32648026f852f0dc6a551bec0f9848d90c0f63813114c0e89faeaf565dd` |
| `generated/FADECSystem.h` | `352578e29ad621e905b4cf50eb71291a051c8fb306138a50278b044cbd85bd37` |
| `generated/FADECSystem.c` | `e002fd5cb5f68e56b36dbfbe16aeae5c6d29f22f805c69b529ad4de4fb104c2f` |
| `generated/APUPlant.c` | `a63c3ac75a407a518f14cf99ad3c3d1e5746739b416b83589c9d6f0d4462d783` |
| `generated/rtwtypes.h` | `626b9706dd77fa444b5d6b18b1afa56d74c36998fef97d7285cee8d817e697e9` |
| `interfaces/system_ports.json` | `2248941590438e32fbe615ee7b9dea5ef2d4a22d23ed889b47d6dd3a80f85b28` |
| `interfaces/apu_ports.json` | `8a3f7589e58a3e396bc0dfcc7b603c57506110c26038e79e6488d4dc9737f0c5` |
| `reports/c_interface.json` | `481ff26fda2d33bfd042d763b25a8ed493474441ad9b38b6d7436c3dde33a29a` |
| `reports/interface_report.json` | `4c7f6a54da4f57598dfc71aa5fc743ed4e1b6c70df03b13409809feea5ba4aca` |
| `reports/validation.json` | `5880ebc23709d392e25bcd70faea2aec3d36568d4431f36533b9a521c9eddce1` |
| `delivery_manifest.json` | `8706b3663ba89449ca173639c2c8ff473d36b67bce70f6f1cfb455c62315ebcd` |
| `FADECSystem.projectspec` | `5431069094eea214b10d523dce9de64e39704b1e1a361a0983f2bbb84f712718` |

## ▶️ 10. 从此继续的入口

学习续接请先读[学习归档与续学提示词](RS485_学习归档与续学提示词_20260923.md)的第4节和第7节。若进入工程实施，应先确认第7节待定信息，再在工程副本中设计与修改；不得把本次初查误认为已批准协议或已完成硬件验证。


========== FILE: E:\01_FADEC\03_航电联调\03-集成工程\RS485_学习归档与续学提示词_20260923.md ==========
# RS485 航电联调学习归档与续学提示词

tony老师，本档案用于保存已讲内容与暂停位置，供未来的新会话直接续学。

- 归档日期：2026-09-23。
- 学习状态：**按用户要求暂停教学。最后讲到“收到有效输入就计算”与“固定周期计算”的区别；下一课是“模型到运行时刻，新输入没到，怎么办”。**
- 重要变化：新模型已交付，场景已从“电脑与模型板练习通信”扩展为“电脑、模型开发板、真实 FADEC 板之间的 RS485 联调”。实际字段来源、目的地和总线拓扑尚未确定。
- 新工程只读初查与完整端口清单：[FADEC新模型_接口与通信初查_20260923.md](FADEC新模型_接口与通信初查_20260923.md)。
- 本档案中的教学帧、115200/8N1、缩放与字节序，**均不是已经确认的真实工程协议**。

## 🧭 1. 用户目标与当前工作边界

用户要将交付模型集成到开发板程序中、编译并烧录，向开发板发送输入，由开发板向真实 FADEC 板输出信号。用户明确通信采用 RS485，但还不知道应发、应收哪些字段。

最新应保留的关系：

- 电脑 → 模型板：需要注入输入；具体字段待分配。
- 模型板 → 真实 FADEC 板：用户明确需要输出信号。
- 若要形成 FADEC 闭环，真实 FADEC 板 → 模型板预计需要提供控制量；这是待核对的工程推断，不是已经从对端协议确认的事实。
- 模型板 → 电脑：监控、记录、诊断回传是候选需求，具体范围待确认。
- 不能把全部模型输入都默认为由电脑发送；不能把全部模型输出都默认为必须发送到真实 FADEC。
- 两条独立 RS485 链路，还是三方共用一条总线，尚未确定。不要自行假定布线、主从关系或半双工发送权。

原始目标包含 10ms 周期。10ms 究竟指通信发送节奏、数据更新周期、一次往返上限还是整个控制闭环时限，仍需明确。新代码的模型基础步长已核对为 **5ms**，内部 IDA/ESC 为 **20ms**，不能因通信要求是10ms就直接修改模型定时器。

本次只读检查并新增归档，没有改源代码，没有构建、运行交付程序、烧录或连接硬件。

## 📚 2. 学习进度与讲解方式

### 已讲且用户表示理解

1. 模型接口、数据帧、打包、发送、接收、解析、校验的基本含义。
2. 方向应标明参照对象，例如“电脑→模型板”，避免只写含糊的TX/RX或输入/输出。
3. 通信信号表应包括含义、单位、范围、分辨率要求、更新周期、初始值和失效处理。
4. 通信里的一个8位数据字节可用两个十六进制数字表示；表示非负整数时范围0～255。
5. 二进制、十进制、十六进制是同一个数的不同写法；C里的0x是十六进制前缀。
6. 正数缩放编码、高低字节拆分、字节序及反向还原。
7. 帧头、类型、数据长度、序号、载荷、CRC的用途。
8. 串口一次读取可能只包含半帧，也可能包含多帧；读取串口与解析一帧是不同动作。
9. 硬件FIFO、驱动软件缓存、协议解析各有职责；无需默认全部从零编写。
10. 多个信号可按约定的固定顺序放在一个载荷中，共用帧头等开销。
11. 帧长度、波特率、8N1字符开销与纯线路时间的计算。

### 最后已讲到、尚需简短衔接的内容

- 收到完整有效输入帧就计算：模型节拍随输入到达时间变化。
- 固定周期计算：接收程序准备输入，模型到运行时刻取一整组输入。
- 固定步长模型的逻辑时间与现实调用周期需要匹配；通信周期不自动等于模型基本步长。
- “一轮计算使用一致的一组输入”已介绍，但实现机制尚未教学。
- 最后一课后用户要求归档暂停，不宜把“听过”记成“已经能独立实施”。

掌握程度主要来自用户的自述确认及对字节/进制的复述，尚未进行完整独立练习、编码或上板验收。不要声称用户已能独立编写收发驱动。

### 适合的教学方式

- 全程中文，每次回复以“tony老师”开头。
- 用户基础较弱，一次只讲一个小主题；先具体例子，再解释术语。
- 用户确认理解后再继续，不一口气讲完完整系统。
- 合理使用emoji和表格，避免只列术语。
- 用户曾追问“缓冲是否硬件自带”，需持续区分硬件、驱动、协议及模型层。
- 把设计阶段与实现阶段分开。当前不要求用户立即掌握中断、环形缓冲、DMA等全部细节。
- 有不同意见直接说明依据，明确已核对信息、推断和待确认项，不为迎合而下结论。
- 源文件修改必须先创建副本，讨论阶段不得修改源文件；除非用户明确允许直接修改。
- 只清理本次产生的非必要临时文件，不清理用户原有build、node_modules、报告或历史资料。

## 🧩 3. 已学知识备查

### 3.1 信号与数值含义

“温度”这个名称还不够。收到1503时，双方必须知道它代表温度、单位是什么、是否要除以10、合法范围是什么。

分辨率不等于准确度：传到小数点后两位，不代表测量或模型准确到小数点后两位。

物理接口文档中的电压、电流、频率、ARINC429标签等，与新RS485协议的字段不是自动一一相同；需要选取信号的适当层次并确定转换关系。

### 3.2 位、字节、进制

- 位（bit）取0或1。
- 8位共有2^8=256种排列；按无符号整数解释，表示0～255。
- 00000101（二进制）=5（十进制）=0x05（十六进制）。
- 11011111（二进制）=223（十进制）=0xDF（十六进制）。
- 写法改变不改变数值，也不决定变量实际存储宽度。
- HEX模式发送05 DF表示两个数据字节；文本模式发送这些字符是另一组内容。

**C2000的特殊点：**以上“一个字节8位”是通信协议的8位数据单元（octet）。新工程C28x目标的char/int为16位，uint8_T和boolean_T也可能占16位容器；不能把C的sizeof结果当作线路8位字节数，不能直接发送结构体内存。详见新工程初查。

### 3.3 正温度编码例子

纯教学约定：温度单位℃，0.1℃分辨率，16位有符号整数，两个线路字节、高字节先发。假设范围−50～1000℃；并非实际APU_T5定义。

正数示例：

150.3℃ × 10 = 1503
1503 = 5 × 256 + 223
高字节=05，低字节=DF
发送05 DF → 接收端还原1503 → 除以10.0得到150.3℃。

对非负整数，可以用整数除法和求余：
high = encoded / 256;
low = encoded % 256;
decoded = high * 256 + low;

负数的补码、带符号还原、舍入、越界处理尚未详细学习。不能把上述正数公式不加处理地用于所有负数。

### 3.4 教学帧结构与数值

结构：

[帧头2][类型1][载荷长度1][序号1][载荷N][CRC2]

固定开销=7个线路字节；整帧长度=7+N。长度字段只表示载荷长度。

教学CRC规则（为确保不同会话能复算）：

- 采用CRC-16/MODBUS的计算算法：初值0xFFFF，逐字节异或，右移，反向多项式0xA001，最终异或0。
- 覆盖范围：类型、长度、序号、载荷。不含帧头、不含CRC本身。
- **本自定义教学帧人为规定CRC高字节先发。标准Modbus RTU的CRC通常低字节先发，不可混淆。本帧不是Modbus RTU协议。**
- 教学用温度和转速字段也规定高字节先发。
- CRC通过不能证明所有内容必然正确，仍需做类型、长度、数值范围等检查；CRC不提供发送方身份验证。

单温度消息：
类型02，载荷长度02，序号01，温度150.3℃→05 DF。
CRC输入：02 02 01 05 DF；计算值0x704F。
完整9字节：A5 5A 02 02 01 05 DF 70 4F。

温度+转速消息：
另定义类型03，不悄悄改变02的含义。
温度150.3℃→05 DF；转速85.0%×10=850→03 52。
CRC输入：03 04 01 05 DF 03 52；计算值0x7FA4。
完整11字节：A5 5A 03 04 01 05 DF 03 52 7F A4。

输入帧长度练习：
暂假设启动使能1字节、燃油输入2字节，载荷3字节，整帧10字节。燃油编码宽度仅为教学假设，尚未形成完整正式输入协议。

序号初值、回绕、应答对应关系、超时、版本兼容等尚未定稿。1字节长度最多表达255个载荷字节，不能直接套到任意大小的新模型全量输出。

### 3.5 接收与缓冲

接收流程：

保存收到的字节 → 找候选帧头 → 检查类型/长度 → 等待收齐 → CRC检查 → 解码与范围检查 → 提交有效数据。

- “A5 5A”只是候选起点，不能单靠帧头判断整帧有效。
- 半帧保留；完整帧处理后保留后续残余数据；多帧逐帧处理。
- 已进入长度合法的候选帧时，载荷中出现A5 5A不应立即重开帧。
- CRC错误、非法长度、接收超时、缓存满时的具体恢复算法尚未教学/实现。
- “等待收齐”不等于在主程序里无限阻塞。
- 具体接收方案可以使用已有驱动队列或逐字节状态机，不必机械复制“每次移动数组”的教学示意。
- RS485电气收发器、UART/SCI硬件和应用协议是不同层次；普通RS485接口不会自动知道温度字段含义。

旧demo中原SCI-B路径已有uartBuf[200]及Rng_*软件队列，UART_RX负责取数据；当前旧main模型输出走SCI-C。文件存在不等于已接到当前使用的串口。
F28335 SCI有16级FIFO，它的容量不限制整帧必须少于16字符，只要及时读取以避免溢出。

### 3.6 时间预算

教学假设：115200波特率，8N1，字符连续发送，输入10字节、输出11字节依次传输。

8N1字符占用：
起始位1 + 数据位8 + 无奇偶校验位 + 停止位1 = 10个线路位。
起始/停止位由硬件处理，不手工放进协议载荷；它们与A5 5A帧头不同。
UART奇偶校验与整帧CRC也不是同一个层次。

T_ms = 总字节数 × 每字符线路位数 ÷ 波特率 × 1000

- 10字节：0.8680556ms。
- 11字节：0.9548611ms。
- 合计21字节：1.8229167ms。
- 10ms减去纯传输：8.1770833ms，仍需容纳其他处理、等待和余量。
- 若9600、8N1：21.875ms，仅线路传输已超过10ms。
- 若9600、8E1（含1个偶校验位）：21字节需24.0625ms；不要把8N1结果套到旧参考表的8E1配置。

纯线路时间没有覆盖：主机调度/USB等待、解析、等待模型运行、模型计算、打包、半双工换向、帧间间隔、对端处理、可能的重试。
模型周期、通信更新周期、输入到对应输出的延迟是不同指标，验收必须写明计时起点/终点。
发送函数返回或FIFO已空，不自动等于最后停止位已经离开线路；需按实际硬件发送完成条件核对。
平均耗时不足以证明周期达标，后续需要记录最大观测值、抖动、超时和丢帧等。

**新模型不再是21字节教学规模。**若55输入/78输出全部按布尔1字节、float32四字节及整数规定宽度逐周期发送，载荷合计388字节；115200/8N1在同一链路顺序发送，仅载荷就约33.681ms。此为条件估算，不是正式通信需求，参见新工程初查。

### 3.7 模型运行安排（最后一课）

方式A：收到完整有效输入 → 更新输入 → 运行一次模型 → 返回结果。
如果到达时刻不均匀，计算调用间隔随之改变；电脑停发可能导致不再执行。
适用于何种模型/离线步进需确认，不能无条件用于固定步长实时模型。

方式B：通信负责准备数据；模型按照定时节拍取完整一致的一组输入并计算。
周期性状态输入可讨论使用最新完整输入；离散动作命令不能默认被后续帧覆盖。
模型固定周期不等于每个输入都能在一个周期内获得输出，输入可能错过采样边界。
一轮计算不应混合不同帧、不同来源未协调的数据。

**现在的新工程事实：基础5ms，IDA/ESC内部20ms。未来讲例子应优先使用这个实际节拍，把10ms通信更新单独标出。**

## ⏸️ 4. 暂停位置与下一课

下一课题目：
**“模型到运行时刻，新输入却没到：新、旧、有效、过期数据怎样区分？”**

建议新教师只完成一个小目标：
让用户分清“这个5ms计算时刻没有新帧”与“通信已超时失效”。

建议讲解顺序（只是续学提纲，用户尚未学完）：

1. 用5ms模型周期、10ms输入更新的明确教学时间线说明：并非每一步没有新帧都异常。
2. 区分已通过校验的一组输入、最后更新时间、这份数据的年龄、超时门限。
3. 解释短期保持上一份有效值与超时后的处理是两个阶段。
4. 开机从未收到有效输入，与运行中暂时没有新输入，分别讨论。
5. 旧值、默认值、冻结/停止、告警等动作需按字段和试验用途决定，不擅自把所有输入清零。
6. 新场景有PC和FADEC两个候选来源，后面需要各自的数据时效与字段所有权；本课不一次展开全部实现。

不得在续学开始时：
- 从位/字节重讲完整课程。
- 直接编写驱动、改变5ms定时器或修改任何源文件。
- 擅自决定超时门限或安全默认值。
- 把教学帧当已签定协议。
- 声称已运行硬件、已满足10ms或新模型所有单位都确认。
- 把模型的APU_T5温差性质忽略，照搬教学的绝对150.3℃。

## 🛠️ 5. 后续完整路线（仅供定位）

1. 输入交给模型的节奏、一致性。
2. 半帧、CRC错误、非法长度、越界值、重复和乱序。
3. 开机无数据、短时保持、超时与断线恢复。
4. 字段方向、单位、量程、缩放、浮点/整数表示、版本、序号和地址。
5. 电脑测试工具与脚本；仅显示HEX的串口软件不能自动完成所有协议功能。
6. 在工程副本上接入SCI/RS485收发、方向控制、缓存与模型U/Y。
7. 分层验证：编解码固定向量 → 固定结果收发 → 模型输入输出回放 → 异常与长期运行 → 时序评估。
8. 为实际电脑/模型板/FADEC三方分配信号来源和目的地，核对共用总线或独立端口。协议定稿前需要对端资料。

已有驱动是否可用、缓存容量、中断安排主要在实施阶段核对；影响可行性的模型节拍、通信数据量、波特率/拓扑应在设计阶段先确认。

## 🔗 6. 可追溯资料

### 本地资料

- 新代码：[FADEC_C2000_32bit](FADEC_C2000_32bit)。
- 新工程README：[README.md](FADEC_C2000_32bit/README.md)。
- 顶层C接口：[FADECSystem.h](FADEC_C2000_32bit/generated/FADECSystem.h)。
- 输入输出报告：[interface_report.json](FADEC_C2000_32bit/reports/interface_report.json)。报告中文语义有脚本生成内容，不能替代模型负责人确认。
- 旧工程阅读备查：[changeRS485_工程阅读备查.md](../02_示例工程/changeRS485_工程阅读备查.md)。
- 历史接口目录：[01_接口文档](../01_接口文档)。其中Word与Excel是参考物理接口，不是本次新RS485协议。

### 官方参考

- [TI：RS485只规定电气特性，不规定应用协议](https://www.ti.com/document-viewer/lit/html/SSZTCS4)。
- [TI：F2833x技术参考手册，含SCI/FIFO说明](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/171/TMS320F28335-technical-reference-manual.pdf)。
- [MODBUS官方串行规范，CRC计算说明](https://modbus.org/docs/Modbus_over_serial_line_V1.pdf)。
- [MathWorks：生成模型代码的执行](https://www.mathworks.com/help/rtw/ug/about-model-execution.html)。
- [MathWorks：固定步长与代码生成配置](https://www.mathworks.com/help/rtw/ug/configure-solver-for-code-generation.html)。
- [TI：C28x数据类型](https://downloads.ti.com/docs/esd/SPRU514/data-types-stdz0555922.html)。

## ▶️ 7. 直接复制使用的续学提示词

```text
请先阅读以下文档，再继续教我：

E:\01_FADEC\03_航电联调\03-集成工程\RS485_学习归档与续学提示词_20260923.md
E:\01_FADEC\03_航电联调\03-集成工程\FADEC新模型_接口与通信初查_20260923.md

我在学习如何为航电联调设计RS485数据帧、打包解析收发，并验证时序。新工程在：
E:\01_FADEC\03_航电联调\03-集成工程\FADEC_C2000_32bit

学习进度暂停在“收到有效输入就计算”与“模型固定周期计算”的区别。请从下一课“模型到了运行时刻，新输入却没有到，应该怎样处理”继续，不要从二进制和字节开始重讲。

请先用一两句话复述暂停位置，然后只讲一个小主题：区分“本轮没有新帧”和“输入数据已经超时失效”。优先使用新工程实际5ms模型周期、假设10ms通信更新的简单时间线；内部IDA/ESC是20ms。让我确认理解后再下一步，不要一次讲完整系统。

最新场景包含电脑、运行模型的开发板、真实FADEC板，通信为RS485。电脑与FADEC各自提供哪些输入、哪些输出发给谁、是一条总线还是两条链路仍待确认。不要假定电脑拥有全部输入，也不要把模型所有输出都当成必须发到FADEC的字段。

每次回复以“tony老师”开头，中文、零基础、小步骤，适量使用emoji、表格和例子。区分源码核对结果、教学假设和工程建议。初查记录是2026-09-23快照，如需要引用当前实现，请先只读核对相关源码。

现在是教学讨论，不要修改源码、构建、烧录或写入硬件。以后实施需先确定方案，再创建副本修改。此前的A5 5A教学帧、115200/8N1、温度缩放和字节序都不是正式协议；不要直接照搬为项目定稿。不要擅自决定断线清零、超时门限或模型停止策略。

```


========== FILE: E:\01_FADEC\03_航电联调\03-集成工程\FADEC_C2000_32bit\README.md ==========
# FADEC 四模块 32 位数值版本

本版从 FADEC_C2000_Release 独立建立，旧工程未修改。保留8/16/32位整数和boolean，仅将double改为single；int64/uint64若存在则转为int32/uint32。编译模型信号无64位类型。目标F28335，ERT C2000配置。

55输入、78输出，基础周期5 ms，IDA/ESC周期20 ms。APU_NG2_RPM内部连接ESC。燃油条件保持t>50 s归零，50.000 s有油、50.005 s首次为零。

## 运行

MATLAB：打开 FADEC_C2000_32bit.prj，执行 `init_release_demo; open_system('FADECSystem');` 后点击运行。

VS Code：打开 FADEC_C2000.code-workspace，按Ctrl+Shift+B。终端等效命令：

```powershell
.\build.ps1 -Target host -Verify
.\build.ps1 -Target c2000
```

GCC/TI路径在toolchains.json。Python默认D:/anaconda3/python.exe，可通过FADEC_PYTHON覆盖，需numpy、matplotlib。曲线在reports/system_curves.png，包含转速、误差、燃油、ESC状态、Starter电流和电压。

## 接口

- generated/FADECSystem.h：ExtU_FADECSystem_T输入结构、ExtY_FADECSystem_T输出结构，extern变量FADECSystem_U/Y。
- generated/FADECSystem.c：变量实体与initialize/step/terminate函数。

## 验证结果

60秒12001点78输出，PC C与本版Simulink在单精度容差下通过。整数和布尔完全一致；转速最大差0.015625 rpm。浮点判据为32 ULP + 1e-7，不是逐位相同，也不是系统验收阈值。

single模型与旧double模型最大转速差0.358206461 rpm。TI编译链接、CCS构建和头文件检查通过。尚未烧录、PIL/HIL、板端时序或RS485验证。

算法信号为real32_T/float；PC CSV、离线统计和通用NaN/Inf支持文件仍可能出现double/real_T。C2000 COFF double为32位，PC double为64位。不能声称整个源码没有double关键字；切换EABI需重审支持文件。

## 修改后重新导出

MATLAB执行 `export_release_reference; audit_compiled_types; generate_code;`，然后PowerShell执行：

```powershell
python scripts/prepare_c_project.py
.\build.ps1 -Target host -Verify
.\build.ps1 -Target c2000
python scripts/audit_headers.py
python scripts/make_ccs_project.py
```

必须收集本次生成源文件，不能只跑slbuild后继续构建旧generated。变更端口后需刷新接口合同、prepare_interface_report.py与Excel。

build_connected_system.m、prepare_release_models.m、tidy_system_layout.m、probe_coff_precision.py为前版留档，不是本版日常操作入口，请勿用其重建本版。


## VS Code 中构建运行和绘图

用 VS Code 的“文件 → 从文件打开工作区”打开 FADEC_C2000.code-workspace。首次使用检查 toolchains.json 中 GCC 和 TI 编译器路径。Python 默认 D:/anaconda3/python.exe，可通过 FADEC_PYTHON 环境变量覆盖；若默认路径不存在则查找 PATH。本机工具路径不保证在其它电脑相同。


按 Ctrl+Shift+B，选择默认构建任务。任务编译 PC 程序、读取 reports/stimulus.csv、运行 60 s 模型算法、比较 Simulink 基准并生成曲线。也可在工程根目录的 PowerShell 终端执行：
.\build.ps1 -Target host -Verify

成功后打开 reports/system_curves.png。上方为 APU 转速叠加和误差，下方为燃油输入、ESC 状态码、起动使能电流与电压。ESC 状态使用阶梯线，不应当成连续物理量。state=0、1、2、3 分别对应断电、初始化、环回测试、正常。




========== FILE: E:\01_FADEC\03_航电联调\03-集成工程\FADEC_C2000_32bit\docs\C2000移植与头文件检查.md ==========
# 本版 C2000 类型与头文件检查

本版编译模型信号无double/int64/uint64。uint8等原整数逻辑类型保留，浮点算法为single/real32_T/float。证据：reports/compiled_type_violations.json为空，compiled_interfaces.json列出实际端口类型。

生成39个C/H文件，include均可在generated或TI标准库中解析，TI编译链接与CCS构建通过。无运行必须依赖的mex.h、matrix.h、simstruc.h、rt_logging.h、windows.h。math.h、string.h、stddef.h应使用TI版本。

rt_powf_snf、look1_iflf_*为单精度运算辅助函数。rt_nonfinite、rtGetInf、rtGetNaN包含通用real_T分支，为维持NaN/Inf防护保留。PC辅助代码可含64位double，当前TI COFF double为32位。模型单精度化不等于源码无double关键字。

C28x char/int为16位，long为32位。uint8模型逻辑类型保留，实际可能用16位容器；RS485必须显式打包字段，不能直接发送结构体内存。

参考：[TI数据类型](https://downloads.ti.com/docs/esd/SPRU514/data-types-stdz0555922.html)、[TI COFF与EABI](https://software-dl.ti.com/ccs/esd/documents/C2000_c28x_migration_from_coff_to_eabi.html)、[MathWorks单精度](https://www.mathworks.com/help/rtw/ug/specify-single-precision.html)。

PC对新模型转速最大差0.015625 rpm；single对旧模型转速最大差0.358206461 rpm。板端数学库、时序与外设需PIL/HIL确认。尚无RS485协议和ADC/PWM映射。时钟假设30 MHz晶振/150 MHz CPU，基础任务5 ms。


========== FILE: E:\01_FADEC\03_航电联调\05_开发版工程\开始使用.md ==========
# 开发板工程：从这里开始

当前版本按原工程的函数和文件结构精简，主流程是：**原接收解析 → 模型计算 → 原组包发送**。

1. 先看 [user/main.c](fadec-yh9.23/app_for_avionics_integration/user/main.c)，初始化及主循环直接写在这里。
2. 对照 [交接说明](fadec-yh9.23/app_for_avionics_integration/开发板工程交接说明.md)，查看保留的原函数、改动及上板步骤。
3. CCS导入 `fadec-yh9.23/app_for_avionics_integration`，选择 `FADEC_ModelBoard_SCIC / Flash`。
4. 当前产物：[Flash/FADEC_ModelBoard_SCIC.out](fadec-yh9.23/app_for_avionics_integration/Flash/FADEC_ModelBoard_SCIC.out)。

已通过真实CCS全量编译、链接；**尚未上板验证收发和10 ms**。板卡时钟、SCI-C外部收发器及方向引脚仍需核对。当前模型缺项见工程内 `model_board/MODEL_MAPPING.md`。

原 `00_FADEC` 未修改。上一版新增Board框架已从当前工程移走，完整备份在外层 `.history/重构版本备份_20260924_1790222021874/`。

