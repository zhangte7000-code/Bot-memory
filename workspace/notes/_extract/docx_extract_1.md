
========== DOCX: E:\01_FADEC\01_软件描述文档\01_当前版\软件描述文档.docx ==========
mtime=2026-08-03 13:33 size=1651.2KB

商飞软件
文档编号
C4961002-SC-001
版本
A版

项目名称
ARJ21飞机APU FADEC设备研制项目（一阶段）

项目来源
上海飞机设计研究院

【ARJ21飞机APU FADEC设备研制项目（一阶段）】
APU FADEC软件描述文档

商飞软件有限公司
2026年7月8日

签署页

编制

校对

审核

会签

批准

文档变更记录

序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
特尼格尔
A
2026.7.8
卢前顺

目  录
	TOC\o"1-3"\h\z\u HYPERLINK \l "_Toc8188" 1. 范围	 PAGEREF _Toc8188 \h 1
	 HYPERLINK \l "_Toc15832" 2. 术语、符号和缩略语	 PAGEREF _Toc15832 \h 1
	 HYPERLINK \l "_Toc24665" 3. 软件概述	 PAGEREF _Toc24665 \h 1
	 HYPERLINK \l "_Toc7626" 3.1. APU FADEC软件概述	 PAGEREF _Toc7626 \h 2
	 HYPERLINK \l "_Toc27408" 3.2. 软件功能范围	 PAGEREF _Toc27408 \h 2
	 HYPERLINK \l "_Toc21794" 3.3. 软件配置与目录映射	 PAGEREF _Toc21794 \h 3
	 HYPERLINK \l "_Toc14636" 4. 软件架构	 PAGEREF _Toc14636 \h 4
	 HYPERLINK \l "_Toc7805" 5. 软件运行流程与调用树	 PAGEREF _Toc7805 \h 8
	 HYPERLINK \l "_Toc4524" 5.1. 软件运行流程	 PAGEREF _Toc4524 \h 8
	 HYPERLINK \l "_Toc2151" 5.2. 软件调用树	 PAGEREF _Toc2151 \h 10
	 HYPERLINK \l "_Toc17999" 6. 软硬件接口	 PAGEREF _Toc17999 \h 11

 范围
本文件描述了APU FADEC（Auxiliary Power Unit Full Authority Digital Engine Control，辅助动力装置全权限数字发动机控制）软件的系统架构、功能组成、模块划分、接口关系及运行流程。
本文件适用于APU FADEC设备自研项目中FADEC软件的开发、集成、测试和维护工作，为软件研制人员提供技术参考依据。
 术语、符号和缩略语
下列缩略语适用于本文件。
缩略语
英文全称
中文释义

A429
ARINC 429
航空电子数据总线429

ADC
Analog-to-Digital Converter
模数转换器

APU
Auxiliary Power Unit
辅助动力装置

BIT
Built-In Test
机内自检测

CBIT
Continuous Built-In Test
连续机内自检测

CRC
Cyclic Redundancy Check
循环冗余校验

DMM
Data Memory Module
数据存储单元

DSP
Digital Signal Processor
数字信号处理器

EGT
Exhaust Gas Temperature
排气温度

EPWM
Enhanced Pulse Width Modulator
增强型脉宽调制模块

FADEC
Full Authority Digital Engine Control
全权数字式发动机控制

FPGA
Field Programmable Gate Array
现场可编程门阵列

GPIO
General Purpose Input/Output
通用输入/输出

IBIT
Initiated Built-In Test
启动式机内自检测

ISR
Interrupt Service Routine
中断服务程序

NVM
Non-Volatile Memory
非易失性存储器

PIE
Peripheral Interrupt Expansion
外设中断扩展

RAM
Random Access Memory
随机存取存储器

RS-422
Recommended Standard 422
串行通信标准422

RS-485
Recommended Standard 485
串行通信标准485

RTL
Ready to Load
可加载

SBIT
Start-up Built-In Test
上电机内自检测

SCI
Serial Communication Interface
串行通信接口

SPI
Serial Peripheral Interface
串行外设接口

UART
Universal Asynchronous Receiver Transmitter
通用异步收发器

XINTF
External Interface
外部接口

 软件概述
 APU FADEC软件概述
FADEC软件由三个配置项组成，分别为Boot软件、Loader软件和FADEC应用软件，其中Boot软件与Loader软件为出厂设定软件，无法更改。
Boot软件是设备上电后执行的第一个软件配置项，主要功能是根据下载使能信号判断启动Loader软件或FADEC应用软件。当需要启动FADEC应用软件时，Boot软件校验FADEC应用软件的完整性，通过后进入FADEC应用软件；当需要启动Loader软件则不做额外校验。
Loader软件仅在地面维护时运行，主要功能是通过上位机软件加载FADEC应用软件以及上传故障数据。
FADEC应用软件运行在FADEC控制器的DSP芯片上的嵌入式控制软件，是APU控制系统中执行控制逻辑、状态管理、信号处理、通信解析、输出控制、BIT诊断、故障记录和维护数据管理的执行软件。软件接收来自离散量、模拟量、ARINC 429、RS-422/RS-485等输入数据，经平台适配层处理后输入控制算法，再将算法输出转换为ARINC 429数据字、离散量控制量、模拟量控制量及维护记录。本软件由三类代码组成：DSP底层支持代码、手写代码与接口适配代码、SCADE自动生成控制算法代码。底层支持代码提供时钟、中断、外设访问和存储空间基础；手写代码与接口适配代码负责初始化、调度、输入采集、通信协议、输出发送、NVM和调试维护；KCG代码负责FADEC控制算法、状态机、故障管理和输出逻辑。
 FADEC应用软件功能范围
完成软件上电初始化、全局变量初始化、KCG控制器初始化、总线接口初始化和周期调度启动；
按20 ms周期执行输入采集、通信解析、控制算法、输出发送、运行数据更新和喂狗；
采集并处理模拟量输入、离散量输入、ARINC 429输入、RS-422/RS-485输入和运行状态量；
执行APU起动、运行、冷却、关车、下载、失效、IBIT等状态管理逻辑；
执行燃油、起动、点火、引气、防喘、RTL、传感器激励等输出控制逻辑；
执行SBIT、IBIT、通道回采、NVM、AD转换和转速注入等诊断测试；
记录APU运行小时、启动循环、故障日志、软件版本和维护相关数据；
向测试设备、飞机系统和相关交联系统发送状态、维护、故障和控制信息。
 FADEC软件配置与目录映射
软件配置
目录映射
主要职责

Boot
软件
DSP底层支持
firmware/
启动引导、全局变量定义以及外部接口等基础固件支持

平台与接口适配
user/
引导控制逻辑、CRC32校验及BIT自检等

底层驱动
Device/
硬件驱动接口等

链接与目标配置
cmd/
应用软件链接命令文件及外设寄存器链接命令文件

Loader软件
DSP底层支持
firmware/
启动引导、外部接口及API封装等基础固件支持

Flash API库
lib/
提供TI官方Flash编程算法库

平台与接口适配
user/
提供main入口函数

底层驱动
device/
提供UART串口驱动、FPGA扩展串口驱动等

链接与目标配置
cmd/
提供应用软件链接命令文件及外设寄存器链接命令文件

FADEC
应用软件
DSP底层支持
firmware/
提供DSP2833x启动、外设寄存器定义、PIE、中断、GPIO、SPI、SCI、XINTF、EPWM、Flash/RAM搬移等基础支持

平台与接口适配
user/
提供main、TimerISR、初始化、模拟量/离散量/A429/RS422/RS485/NVM/日志/BIT/调试注入等应用软件接口适配

控制算法
KCG/
由SCADE Suite KCG 6.6.4生成，顶层为FADECController，内部包含输入处理、状态管理、起动序列、输出控制、故障管理、NVM管理等控制逻辑

链接与目标配置
cmd/
targetConfigs/
提供应用软件链接命令文件、目标处理器配置和调试启动配置

软件架构
FADEC软件架构由三个配置项组成，分别为Boot软件、Loader软件和FADEC应用软件，软件运行过程简述如下：
当FADEC设备上电时，软件自动跳转到Boot软件；
Boot软件读取下载使能信号，根据下载使能信号判断是否需要进入Loader软件，如果是则进入步骤3，否则跳过步骤3直接进入步骤4；
当进入Loader软件时，Loader软件通过RS485串口与上位机通信，完成FADEC应用软件的加载以及故障数据的上传；
当判断不需要进入Loader软件时，FADEC在Boot软件中对FADEC应用软件进行CRC校验，检测通过则启动FADEC应用软件，否则不启动FADEC应用软件，将故障信息写入NVM，同时FADEC软件进入失效状态；
当FADEC应用软件启动后，软件进入上电状态，依次完成系统初始化、参数初始化、SBIT后，进入待机状态，并进行主循环调度前后台任务，前后台任务负责实现FADEC其他系统功能；
进入主循环后，FADEC应用软件调度前后台任务，并根据状态控制逻辑在上电状态、待机状态、起动状态、运转状态、冷转状态、停车状态、IBIT状态、失效状态与下载状态之间切换状态；
当设备需进行地面维护时，设备通过RS485接口连接到维护终端。FADEC应用软件在待机状态时检测到RS485中断后，切换FADEC应用软件到IBIT状态，并等待接收上位机命令，当接收到上位机命令后执行IBIT操作，执行IBIT操作完成后返回待机状态。
软件架构图如图1所示。

图1  软件架构图
FADEC应用软件架构由系统与调度层、关键数据对象、硬件接口与数据适配层、底层固件与硬件抽象层与外部硬件与软硬件边界层构成，如图2所示：
系统与调度层是软件的控制中枢，负责上电后的启动初始化流程与运行期的周期性任务调度。软件从main()入口启动后，依次完成全局变量初始化、控制器结构体实例化以及定时器外设的配置工作。进入稳态运行后，系统以20毫秒为固定周期，通过定时器中断服务函数驱动主循环调度。该层同时承载机内自检测（BIT）子系统的管理，涵盖上电自检、周期自检和启动自检，并在每个调度周期内执行看门狗喂狗操作，确保系统运行的安全性。此外，日志记录模块、非易失存储（NVM）管理及调试注入接口亦归于此层统一协调；
关键数据对象层定义了软件运行期所依赖的全部数据结构集合，是各功能模块之间信息交换的纽带。输入侧包含ARINC 429总线字、模拟量采样值、离散量开关状态以及RS485串行通信报文等采集数据；输出侧以FADECControlOut结构体为核心载体，汇聚算法运行上下文、控制指令输出、系统状态字、故障编码及待写入NVM的持久化参数；此外还维护故障记录链表、APU运行小时与循环计数等数据，以及RTL等发动机关键状态量；
硬件接口与数据适配层承担软硬件之间的数据桥接与协议转换职能。在输入方向，该层完成ARINC 429协议字的物理接收与逻辑解析、模拟量通道的模数转换采样、离散量端口的电平捕获以及RS485终端通讯的报文读取；在输出方向，负责A429输出字的组包发送、模拟量与离散量的驱动输出以及RS422接口的帧封装与传输。同时，该层还封装了Flash存储器的访问接口、看门狗硬件操作指令以及速度注入与调试端口的板级适配逻辑；
底层固件与硬件抽象层基于TMS320F2833x系列数字信号处理器平台，对外设驱动资源进行了系统化封装。该层涵盖GPIO通用输入输出、SPI同步串行总线、SCI-UART异步串行通信、外部存储器接口（XINTF）、外设中断扩展控制器（PIE）、片上定时器资源以及系统时钟与电源管理模块（SysCtrl），并集中维护全局变量定义表，为上层模块屏蔽了硬件寄存器的直接操作细节；
外部硬件与软硬件边界层明确界定了软件执行域与物理硬件域之间的接口规范与信号边界，涵盖传感器信号调理电路、执行器驱动回路、外部总线物理层以及调试与维护接口等，构成了软件与目标硬件平台之间的清晰分界；
KCG控制算法层是发动机控制逻辑的核心执行域，其内部按功能进一步分解为三个子模块：
输入信号处理子模块负责对来自底层采集的各类型输入数据进行预处理与转换，包括A429总线输入信号的解析与校验、模拟量通道的滤波与标定以及离散量信号的去抖与有效性判断，经处理后的标准化数据作为算法运行的统一输入等；
状态管理与故障逻辑子模块汇集了发动机控制的核心状态机与安全保障逻辑，包括FADEC系统状态迁移管理、起动序列控制、非特定通道BIT检测、故障等级判定与复位锁存逻辑、故障函数组调用以及RS422通信逻辑处理等；
输出信号控制子模块依据控制律运算结果生成最终的驱动指令，分别完成模拟量输出控制、A429总线输出控制及离散量输出控制，统一形成算法输出数据集，涵盖A429输出字、模拟量与离散量驱动值、RS422回传数据、NVM待写入数据以及故障标志字。

图2  FADEC应用软件架构总览
软件运行流程与调用树
软件运行流程
FADEC系统以20毫秒为固定控制周期，通过定时器中断服务函数（TimerISR）驱动全流程的周期性执行，如图3所示。每个周期的调用流程分为三个阶段——输入采集与自检阶段、核心算法运算阶段以及输出驱动与收尾阶段：
输入采集与自检阶段（步骤0至步骤9）始于TimerISR中断入口。系统首先初始化本周期A429LabelRecvFlagInit，随后依据看门狗状态判断当前是否需要进入IBIT自检模式，若触发则清除相关完成标志。接着通过RS485终端接口读取外部测试命令TerminalRS485Read，若处于IBIT使能状态则依次执行A429回环测试、离散量激励检测、NVM校验、模数转换通道检测及操作系统故障注入等自检项目，完成后发送IBIT状态标志IBITFinishSend。在完成自检逻辑后，系统进入输入数据采集链路：依次调用离散量输入捕获函数DiscreteInputCapture与输出回采函数DiscreteOutputCapture、模拟量输入函数AnalogInputCapture与输出回采函数AnalogOutputCapture，然后读取A429总线接收缓冲区数据并进行协议字解析；
核心算法运算阶段（步骤10）将控制权移交至KCG模型化算法边界，调用FADECController主体函数完成完整的控制律运算。首先由输入信号处理模块InputSigProc对A429总线、模拟量与离散量采集值进行工程单位转换与有效性筛选，生成标准化处理输入；其次由状态管理与故障逻辑模块运行核心控制逻辑，包括FADEC状态迁移管理、故障等级判定与故障函数组调用、非特定通道BIT检测以及NVM模型输出更新；最后由输出信号控制模块OutSigCtrl生成控制输出指令，并经由RS422逻辑模块组帧，汇入控制输出结构体；
输出驱动与收尾阶段（步骤11至步骤17）负责将算法运算结果下发至物理执行机构并完成系统的安全保障收尾。系统首先调用关车保护检测函数ShutDownBIT，判断是否存在需要触发紧急停车的超限或故障条件。随后进入输出发送序列：在满足发送条件的前提下依次通过A429OutSend发送ARINC 429输出字、通过DiscreteOutSend驱动离散量输出通道、通过AnalogOutSend刷新模拟量输出值。输出完成后进行日志缓冲区更新与非易失存储寿命数据的累积计数，包括APU运行小时、起停循环次数、RTL及StartPound等关键耐久数据。最后执行看门狗喂狗操作，确认系统运行正常，退出中断服务函数并等待下一个20毫秒周期触发。

图3软件运行流程
软件调用树
软件调用树图4所示。

图4  软件调用树
软硬件接口
FADEC通过标准化的软硬件接口与四类外部硬件资源进行交互，构成完整的嵌入式软硬件体系，如图5所示，硬件部分主要由以下五个部分组成：
输入/传感/通信/NVM接口负责与电路板上各传感器件及通信外设的物理层连接，包括冷端温度、EGT排气温度、滑油温度及DMM温度等多通道温度传感器的信号调理与模数转换接口，NVM非易失存储器的SPI访问通道，以及RS485与ARINC 429双路航空通信总线的物理层收发接口，同时为开发与维护阶段提供ADC测试采集、转速注入指令下发及RS485诊断测试等辅助通道；
独立超转保护FPGA接口承载软件与独立超转保护FPGA之间的全部信号交互，包括超转状态与硬件版本寄存器读取、上电注入测试使能控制、四路独立注入转速结果回读、转速频率采集与离散输入周期测试、A429总线回环自检与自测试命令/状态交联、停车超转功能测试触发以及看门狗自测试使能等信号通道，构成独立于主控制链路的硬件超转保护闭环；
看门狗FPGA接口负责软件与看门狗FPGA之间的双向通信，涵盖看门狗计数读取、版本与硬件版本查询、看门狗使能控制与喂狗指令下发、RS485通信链路与测试命令传输、转速频率测试以及上电注入测试使能状态交互，是实现系统运行安全监控的硬件基础；
输出控制接口汇聚了全部执行器驱动信号，涵盖燃油计量指令、起动机转速指令、起动输出使能、两路燃油电磁阀、防喘阀、引气阀、滑油泵放气阀、风门位置控制、RTL输出、起发转换控制输出以及FADEC断电指令和点火激励控制输出，构成从算法输出数据到物理执行机构的直接驱动链路；
输出回采/激励接口对上述关键输出通道实施独立的硬件闭环采样校验，覆盖RTL输出回采、起发转换控制输出回采、起动输出回采、两路燃油电磁阀回采、点火激励控制输出回采、引气阀控制输出回采、断电指令输出回采、防喘阀控制输出回采、燃油指令回采、滑油泵控制输出回采及起动机使能回采等通道，同时接入+28V激励信号采集与离散输入读取回路，实现对输出驱动完整性及执行器状态的实时监控与故障诊断。

图5软硬件架构图


========== DOCX: E:\01_FADEC\01_软件描述文档\02_历史版本\术语与缩略语汇总表.docx ==========
mtime=2026-07-14 17:06 size=38.4KB

术语、符号和缩略语
APU FADEC软件描述文档
序号
缩略语
英文全称
中文释义

1
AD
Analog-to-Digital
模数转换

2
ADC
Analog-to-Digital Converter
模数转换器

3
AGC
Automatic Gain Control
自动增益控制单元

4
AMS
Air Management System
空气管理系统

5
APU
Auxiliary Power Unit
辅助动力装置

6
ARINC 429
Aeronautical Radio Inc. 429
航空无线电429总线标准

7
BIT
Built-In Test
机内自检测

8
BSG
Bi-polar Stepper motor Generator
双极性步进电机发电机

9
CBIT
Continuous Built-In Test
连续机内自检测

10
CPU
Central Processing Unit
中央处理器

11
DAC
Digital-to-Analog Converter
数模转换器

12
DCU
Data Concentrator Unit
数据集中单元

13
DDS
Direct Digital Synthesis
直接数字频率合成

14
DMM
Data Memory Management
数据存储管理单元

15
DSP
Digital Signal Processor
数字信号处理器

16
ECB
Electronic Control Box
电子控制盒

17
EGT
Exhaust Gas Temperature
排气温度

18
EPWM
Enhanced Pulse Width Modulator
增强型脉宽调制器

19
ESC
Electronic Starter Controller
电子起动机控制器

20
FADEC
Full Authority Digital Engine Control
全权限数字发动机控制

21
FC
Fault Code
故障代码

22
FPGA
Field Programmable Gate Array
现场可编程门阵列

23
GPIO
General Purpose Input/Output
通用输入输出

24
IBIT
Initiated Built-In Test
启动式机内自检测

25
KCG
KCG Code Generator（SCADE Suite）
KCG代码生成器

26
MES
Main Engine Starter
主发起动机

27
NVM
Non-Volatile Memory
非易失存储器

28
OS
Operating System
操作系统

29
PBIT
Power-up Built-In Test
上电机内自检测

30
PCB
Printed Circuit Board
印制电路板

31
PIE
Peripheral Interrupt Expansion
外设中断扩展

32
RAM
Random Access Memory
随机存取存储器

33
RS-422
Recommended Standard 422
串行通信标准422

34
RS-485
Recommended Standard 485
串行通信标准485

35
RTL
Ready To Load
可加载指示

36
SBIT
Start-up Built-In Test
上电机内自检测

37
SCADE
Safety-Critical Application Development Environment
安全关键应用开发环境

38
SCI
Serial Communication Interface
串行通信接口

39
SPI
Serial Peripheral Interface
串行外设接口

40
StartPound
Start Pound
起动次数累计

41
STIM
Stimulus / Simulation
激励/仿真测试

42
SysCtrl
System Control
系统控制模块

43
UART
Universal Asynchronous Receiver/Transmitter
通用异步收发传输器

44
XINTF
External Interface
外部存储器接口

说明：本表汇总了APU FADEC软件描述文档正文及全部附图（软件架构总览图、软硬件架构图、周期流程图、软件调用树）中所使用的全部术语与缩略语，按英文字母顺序排列。


========== DOCX: E:\01_FADEC\01_软件描述文档\02_历史版本\APU_FADEC软件描述文档_A版.docx ==========
mtime=2026-07-08 18:23 size=59.3KB


商飞软件
文档编号：XXXX
版本：A版

项目名称
APU FADEC（辅助动力装置全权限数字发动机控制）

项目来源
APU ECB设备自研项目

【APU FADEC项目】
软件描述文档

商飞软件有限公司
2026年07月08日

签署页

编制
校对
审核
会签

批准

文档变更记录
序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
XXX
A
2026.7.8
XXX

目录
（目录将在Word中通过"引用 → 目录 → 更新目录"自动生成）

1. 范围
本文件描述了APU FADEC（Auxiliary Power Unit Full Authority Digital Engine Control，辅助动力装置全权限数字发动机控制）应用软件的系统架构、功能组成、模块划分、接口关系及运行流程。
本文件适用于APU ECB（Electronic Control Box，电子控制盒）设备自研项目中FADEC应用软件的开发、集成、测试和维护工作，为软件研制人员提供技术参考依据。
本文件所描述的软件运行于TI TMS320F28335数字信号处理器（DSP）平台，采用SCADE模型驱动开发方式生成核心控制算法代码，并配合手写底层驱动代码完成完整的FADEC控制功能。

2. 引用文件
下列文件对于本文件的应用是必不可少的。凡是注日期或（和）版次的引用文件，仅注日期或（和）版次的版本适用于本文件。凡是不注日期或（和）版次的引用文件，其最新版本（包括所有的修改单）适用于本文件。
文档编号
名称
版本或日期

PCM_HSA-ACAC_05-0024-00
FADEC Requirements Specification
—

ESR1410
APU FADEC System Requirements
—

49-APU-Print_of_E-C249FA016_E
APU ECB Interface Control Document
—

Print_of_249JB2436_A
APU FADEC Hardware Specification
—

APU FADEC软件建模标准 6.4
APU FADEC软件建模标准
V6.4

—
SCADE Suite User Manual
—

—
TMS320F28335 Data Manual
—

3. 术语、符号和缩略语
下列缩略语适用于本文件。
缩略语
英文全称
中文释义

APU
Auxiliary Power Unit
辅助动力装置

FADEC
Full Authority Digital Engine Control
全权限数字发动机控制

ECB
Electronic Control Box
电子控制盒

DSP
Digital Signal Processor
数字信号处理器

KCG
KCG Code Generator（SCADE）
SCADE自动代码生成器

ISR
Interrupt Service Routine
中断服务程序

NVM
Non-Volatile Memory
非易失存储器

BIT
Built-In Test
机内自检测

IBIT
Initiated BIT
启动式机内自检测

SBIT
Start-up BIT
上电机内自检测

ARINC 429
Aeronautical Radio Inc. 429
航空无线电429总线标准

SPI
Serial Peripheral Interface
串行外设接口

SCI
Serial Communication Interface
串行通信接口

RS-422
Recommended Standard 422
串行通信标准422

RS-485
Recommended Standard 485
串行通信标准485

EGT
Exhaust Gas Temperature
排气温度

GPIO
General Purpose Input/Output
通用输入输出

PIE
Peripheral Interrupt Expansion
外设中断扩展

EPWM
Enhanced Pulse Width Modulator
增强型脉宽调制器

DMM
Digital Multimeter
数字万用表

AGC
Automatic Gain Control
自动增益控制单元

AMS
Air Management System
空气管理系统

DCU
Data Concentrator Unit
数据集中单元

MES
Main Engine Starter
主发起动机

STIM
Stimulus/Simulation
激励/仿真测试

BSG
Bi-polar Stepper motor Generator
双极性步进电机发电机

ESC
Electronic Starter Controller
电子起动机控制器

4. 产品概述
4.1. APU FADEC系统介绍
APU（辅助动力装置）是飞机上除主发动机外的独立动力源，主要用于在地面或空中为主发动机起动提供压缩空气，同时为飞机电气系统提供电力。FADEC（全权限数字发动机控制）是APU的核心控制系统，负责对APU运行全过程进行精确的数字控制与监控。
APU FADEC系统由以下主要部分组成：
● FADEC 应用软件（本文件描述对象）：运行于DSP芯片上的嵌入式控制软件
● ECB（电子控制盒）：包含DSP核心板、信号采集电路、通信接口电路、执行机构驱动电路等硬件
● 传感器：转速传感器（Speed Sensor）、温度传感器（EGT热电偶、P2温度传感器、滑油温度传感器等）、压力传感器等
● 执行机构：燃油控制阀（Fuel Valve）、防喘阀（Anti-Surge Valve）、引气伺服阀（Bleed Servo Valve）等
● 外部交联系统：飞机航电系统（通过ARINC 429总线）、起动机控制器ESC（通过RS-422总线）、数据集中单元DCU等

4.2. ECB设备概述
ECB（电子控制盒）是APU FADEC系统的物理载体，其核心为TI TMS320F28335数字信号处理器（主频150MHz）。ECB通过多种外设接口与外部传感器、执行机构及飞机系统进行数据交互：
● 模拟量输入：通过AD7606芯片采集多路模拟量信号（转速、EGT温度、电压/电流回采等），SPI接口与DSP通信
● 离散量输入：通过DSI芯片采集多路离散开关量信号（启动指令、紧急停车、引气请求等）
● ARINC 429总线：通过HI-3593或兼容接口芯片实现与飞机航电系统的数据通信，接收飞行参数并发送APU状态信息
● RS-422/RS-485串行通信：实现与起动机控制器（ESC）及地面测试设备的双向数据通信
● 模拟量输出：通过DAC芯片输出控制信号
● 离散量输出：驱动执行机构（阀门、继电器等）
● 频率量输入/输出：转速信号采集与频率注入测试（DDS）
● 看门狗：外部FPGA看门狗电路，确保软件运行安全
● 独立超转保护：外部FPGA实现独立的超转检测与保护功能
ECB设备通过XINTF外部接口总线与多个外设芯片进行并行访问，包括ARINC 429芯片、DSI离散量输入芯片、看门狗FPGA、DMM通信芯片等。

4.3. FADEC软件功能
FADEC应用软件是APU控制的核心嵌入式软件，完成从输入采集到控制输出、从状态管理到故障诊断的完整闭环控制。软件主要包含以下功能：
● APU状态管理与启动/停车序列控制：管理APU从Power-Up、Watch、Start、Run到Shutdown的完整状态机转换，执行启动时序和停车时序控制
● 模拟量信号采集与处理：采集转速、EGT温度、滑油温度、P2温度、各类电压/电流回采信号，进行滤波、标定、故障判定
● ARINC 429总线通信处理：接收飞机航电系统下发的飞行参数（高度、空速、马赫数、大气静温等），发送APU运行状态及维护信息
● 离散量信号采集与处理：采集开关量输入信号（启动、停车、引气请求等），并进行防抖和故障检测
● RS-422/RS-485串行通信：与ESC起动机控制器及地面测试设备进行双向数据交互
● 控制算法执行：运行SCADE模型生成的控制律算法，计算燃油流量、防喘阀位置等控制输出
● 输出信号控制：驱动模拟量输出（DAC）、离散量输出（执行机构控制）和ARINC 429输出
● 机内自检测（BIT）：包括上电SBIT和启动式IBIT，覆盖AD转换、NVM、RAM、ROM、堆栈溢出、离散量STIM、转速注入等测试项目
● 故障诊断与管理：故障检测、故障确认、故障存储（NVM）、故障恢复逻辑
● 非易失存储管理：APU运行小时数、启动循环次数、故障日志等数据的NVM存储与读取
● 看门狗管理：定期喂狗，确保系统正常运行

4.4. 软件架构设计
4.4.1. 概述
FADEC应用软件采用分层模块化架构，按代码来源和功能职责划分为三个层次：固件层（firmware）、平台软件层（user）和控制算法层（KCG）。这种分层架构实现了硬件抽象、业务逻辑与控制算法的解耦，有利于软件的独立开发、测试和维护。
软件以20ms为固定控制周期运行。上电后首先执行main()函数完成系统初始化和上电BIT测试，然后使能定时器中断；后续所有实时控制功能均在20ms定时中断服务程序TimerISR()中周期执行，main()函数进入后台循环处理故障日志记录。

4.4.2. 软件分层设计
软件按以下三层组织：
（1）固件层（firmware/）
该层包含DSP2833x系列芯片的底层寄存器定义和外设驱动支持，包括系统控制（SysCtrl）、GPIO、PIE中断控制器、定时器（Timer）、SPI、SCI、XINTF外部接口、EPWM等模块的寄存器定义文件和启动引导代码。此层为自动生成的芯片支持库，不包含业务逻辑。
（2）平台软件层（user/）
该层是FADEC软件的核心手写代码部分，又细分为以下子模块：
● 调度入口模块（main.c / isr.c / InitInterface.c）：系统初始化、20ms周期调度、中断注册与管理
● 硬件接口与数据适配模块：包括ARINC 429输入/输出（A429Input.c / A429Output.c / A429Interface.c）、模拟量输入/输出（AnalogInput.c / AnalogInInterface.c / AnalogOutput.c）、离散量输入/输出（DiscreteInput.c / DiscreteInputInterface.c / DiscreteOutput.c）、RS422/RS485通信（RS422Protocol.c / DMMUartInterface.c / TestUartInterface.c）、DDS频率注入（通过InitInterface.c中的DDS函数）、SPI通信等
● 诊断与调试模块：BIT测试管理（BITTest.c）、故障日志记录（Log.c / LogInterface.c）、调试指令处理（DebugCmdHandle.c）、调试注入（DebugInject.c）、串口调试输出（debugPrint.c / sendUartAllPacket.c）
● 通用工具：FIFO队列（Fifo.c）、公共函数（Common.c）、看门狗接口（DogInterface.c）
（3）控制算法层（KCG/）
该层由SCADE模型自动生成，包含完整的APU控制算法。顶层入口为FADECController()，内部按功能划分为以下主要子模块：
● InputSigProc：输入信号处理，将原始硬件信号转换为控制算法使用的工程值
● StateManage（含StartSequence / StateTransition）：APU状态管理与启动/停车序列控制
● OutSigCtrl：输出信号控制逻辑，计算控制输出值
● FaultManage（含SL_FaultManage / BITFinish / ResetLatchLogic / NVM）：故障检测、故障确认与故障管理
● NonSpecificChannelBIT：非特定通道的BIT测试逻辑
● RS422Logic：RS-422通信协议处理逻辑
KCG层共包含约360个函数，代码量占整个项目的约三分之二。KCG代码不直接访问硬件，通过全局结构体FADECControlOut与平台软件层进行数据交换。

4.4.3. 数据流设计
FADEC软件的数据流以全局结构体FADECControlOut（类型为outC_FADECController）为核心数据中枢。每个20ms周期内数据流转过程如下：
步骤1 — 输入采集：TimerISR调用各硬件接口函数（DiscreteInputCapture、AnalogInputCapture、A429Read/A429Parse等），将硬件信号采集并转换为全局变量I_xxx。
步骤2 — KCG控制计算：FADECController()读取全局输入变量，执行InputSigProc进行信号处理，经StateManage状态机判定当前状态并执行相应控制律（OutSigCtrl），进行故障检测（FaultManage），最终将控制输出写入FADECControlOut结构体。
步骤3 — 输出发送：TimerISR读取FADECControlOut中的输出数据，调用A429OutSend()、DiscreteOutSend()、AnalogOutSend()将控制指令通过硬件接口发送。
步骤4 — 后台处理：main()的后台循环调用Log()函数，处理故障日志的记录与NVM存储。

4.4.4. 运行状态设计
FADEC软件管理APU的完整运行生命周期，主要包括以下运行状态：
● Power-Up State（上电状态）：系统上电后的初始化状态，完成SBIT测试和硬件初始化
● Watch State（监视状态）：等待启动指令的状态，监视飞机系统和APU传感器信号
● Start State（启动状态）：执行APU启动序列，控制起动机、燃油阀和点火系统
● Run State（运行状态）：APU正常运行状态，进行持续的转速/温度控制和故障监测
● Shutdown State（停车状态）：执行APU停车序列，记录运行数据至NVM
● IBIT State（启动BIT状态）：在地面维护时执行的全面BIT测试状态
各状态之间的转换由StateTransition模块根据输入条件和故障检测结果进行控制。

5. FADEC应用软件架构设计
5.1. 概述
FADEC应用软件是一个基于TI TMS320F28335 DSP平台的嵌入式实时控制软件，以20ms固定周期运行。软件由SCADE模型生成的KCG控制算法代码（约360个函数）与手写的user层平台代码（约209个函数）及firmware层底层驱动（约18个函数）共同组成，共计约587个函数。
FADEC应用软件的主要功能包括：
● 系统初始化与硬件配置
● 20ms周期实时控制调度
● 多类型信号采集（模拟量、离散量、ARINC 429、串行通信）
● APU控制算法执行（状态管理、控制律计算、故障诊断）
● 多类型信号输出（模拟量、离散量、ARINC 429、RS-422）
● BIT机内自检测（SBIT/IBIT）
● 故障日志记录与NVM存储管理

5.2. 系统初始化与启动
系统初始化流程由main()函数完成，按以下顺序执行：
（1）DSP系统初始化：InitSysCtrl()配置系统时钟（PLL）和外设时钟；InitPieInterrupt()初始化PIE中断向量表；RamFunLoad()将Flash中的函数加载到RAM以提高执行速度；InitFlash()配置Flash访问参数。
（2）GPIO与外部接口初始化：InitGpio()配置通用IO引脚；InitXintf()配置XINTF外部并行总线接口。
（3）看门狗初始化：InitWatchDog()配置外部看门狗FPGA；首次FeedDog()启动看门狗监控。
（4）通信外设初始化：InitSpiA()配置SPI-A接口（用于AD芯片、DDS芯片通信）；InitRS485()配置RS-485通信（含TestUart和DMMUart）；RS422_Init()配置RS-422通信接口（115200bps）。
（5）专用外设初始化：InitDiscreteInput()初始化DSI离散量输入芯片；InitA429()初始化ARINC 429接口芯片并配置Label接收滤波器（A429LabelFilterSet）；InitADChip()初始化AD7606模数转换芯片；InitSpeedInjectionGpio()配置转速注入测试GPIO；InitDDS()初始化DDS频率合成芯片；InitAnalogOutput()初始化DAC模拟输出；InitFlashChip()初始化外部Flash存储芯片；InitEPWM()配置EPWM模块（31.25kHz载波频率）。
（6）KCG初始化：FADECController_init()调用各KCG子模块的初始化函数（StartSequence_init、NVM_init、BITLogic_init、RS422Logic_init、StateTransition_init等），建立控制算法的初始状态。
（7）软件变量初始化：InitSoftwareVariable()将FADECControlOut中的故障码初始值全部清零；各A429 Label的状态标志和接收标志初始化。
（8）上电BIT测试（SBIT）：依次执行DiscreteInputSTIMTestCapture()离散量激励测试、NVMBITTest()非易失存储测试、StackOverFlowBITTest()堆栈溢出测试、ADConvertBITTest()模数转换测试、OSFaultBITTest()操作系统故障测试。
（9）运行数据恢复：LogInforRead()读取故障日志；NVMAPUCycleRead()读取APU启动循环计数；NVMAPUHourRead()读取APU运行小时数。
（10）启动周期调度：InitTimer()配置CPU定时器1，设定20ms中断周期；OpenInterrupt()使能全部外部中断（超速保护中断、输入电压异常中断、20ms周期误差中断）；最后使能全局中断进入周期运行。

5.3. 20ms周期任务（TimerISR）
20ms定时中断服务程序TimerISR()是FADEC软件的核心调度函数，每个20ms周期执行一次，完成从输入采集到控制计算再到输出发送的完整闭环。TimerISR的执行流程如下：
阶段1 — 调试数据发送：sendUartAllPacket()将上一周期的调试数据通过RS-485串口发送至测试设备。
阶段2 — 输入信号采集：
● 离散量输入采集：DiscreteInputCapture()通过XINTF总线读取DSI芯片的离散量输入状态
● 离散量输出回采：DiscreteOutputCapture()通过AD芯片回采离散量输出的实际电压/电流值
● 模拟量输入采集：AnalogInputCapture()通过SPI接口读取AD7606芯片的多路模拟量数据，包括转速（Spd1/Spd2）、EGT温度、滑油温度、P2温度、各执行机构电压/电流回采、参考电压等。同时通过ADS温度芯片读取EGT热电偶冷端温度
● 模拟量输出回采：AnalogOutputCapture()回采当前DAC输出值
● 参考电压采集：RefVoltageCapture()采集基准电压用于校验
● ARINC 429数据接收与解析：A429Read()通过XINTF总线读取ARINC 429接收FIFO中的数据字；A429Parse()按Label号解析各数据字（Label 002/003/004/053/150/151/203/205/206/213/220/251/260/261/267/300/304/305/306/373/374/375等），提取飞行参数、状态信息等
阶段3 — 转速注入BIT测试（条件执行）：当FADECControlOut中注入测试标志有效时，SpeedInjectionBITTest()通过DDS频率合成芯片产生模拟转速信号，执行转速通道BIT测试。
阶段4 — KCG控制算法执行：调用FADECController(&FADECControlOut)，SCADE生成的顶层控制函数，内部依次执行：
● InputSigProc：对采集的输入信号进行工程值转换、有效性判定
● StateTransition_StateManage：根据当前状态和输入条件进行状态转移判定
● StartSequence_StateManage：在启动状态下执行启动时序控制
● OutSigCtrl：计算控制输出值（燃油流量指令、防喘阀位置指令等）
● SL_FaultManage + ResetLatchLogic_FaultManage：故障检测与锁存/复位逻辑
● BITFinish_FaultManage：BIT测试完成后的结果处理
● RS422Logic_RS422：RS-422通信协议处理
● NonSpecificChannelBITLogic_NonSpecificChannelBIT：非特定通道BIT逻辑
● NVM_FaultManage：故障信息的NVM存储管理
阶段5 — 停车BIT检测：ShutDownBIT()在APU停车后执行相关的BIT检测。
阶段6 — 输出发送：
● ARINC 429输出：A429OutSend()将FADECControlOut中的输出数据按ARINC 429格式组帧（Label 172-177、274-275、347、350-354、371-376等），计算奇偶校验位后通过ARINC 429接口芯片发送
● 离散量输出：DiscreteOutSend()将控制指令通过GPIO和XINTF接口输出至执行机构
● 模拟量输出：AnalogOutSend()通过DAC芯片输出模拟控制信号，并配置EPWM输出
阶段7 — 运行数据更新：在进入Shutdown状态的首个周期，依次调用ReNewAPUHour()更新APU运行小时数、ReNewAPUCycle()更新启动循环计数、ReNewRTLHours()更新RTL运行时间、ReNewStartPound()更新启动次数。
阶段8 — 喂狗：FeedDog()向外部看门狗FPGA发送喂狗信号，确认系统正常运行。

5.4. 输入信号处理
FADEC软件的输入信号处理涵盖四类信号接口：
（1）模拟量输入（Analog Input）
模拟量采集通过两片AD7606模数转换芯片（SPI接口）和一个ADS温度芯片实现。采集信号包括：
● 转速信号：两路转速传感器输入（Spd1/Spd2），含开路检测和状态判定
● 温度信号：EGT排气温度（通过热电偶采集，含冷端补偿）、滑油温度、P2进气温度
● 执行机构回采：防喘阀电流/电压、引气阀电流/电压、燃油阀电流/电压、起动机使能电流/电压、起动机输出电流/电压、滑油泵除气阀电流/电压、RTL电流/电压等
● 系统供电监测：输入电压、28V传感器供电电压/电流
模拟量采集函数AnalogInputCapture()在每个20ms周期采集所有通道数据，并通过AnalogInSignalProcessed等KCG函数进行滤波和工程值转换。
（2）离散量输入（Discrete Input）
离散量输入通过DSI（Discrete Sensor Interface）芯片采集，通过XINTF总线读取。主要包括：启动指令、紧急停车、引气请求、引气阀关闭状态、燃油阀开/关状态、滑油滤堵塞、进气道门位置、轮载信号（WOW）、主电门状态、下载使能等开关量信号。支持STIM激励测试模式，用于BIT检测时模拟输入信号。
（3）ARINC 429输入
ARINC 429接口芯片通过XINTF总线与DSP连接，接收来自飞机航电系统的数据。A429Read()读取接收FIFO中的数据字（每个32位），A429Parse()根据Label号进行解析。主要接收的Label包括：
● Label 002/003/004：航段号、航班号字符
● Label 053：日期数据（日/月/年）
● Label 150：时间数据（时/分/秒）
● Label 151：组件引气流量（Pack Flow）
● Label 203：海拔高度（Altitude）
● Label 205：马赫数（Mach）
● Label 206：空速（Airspeed）
● Label 213：大气静温（Static Air Temperature）
● Label 220：平均发电机电流
● Label 251/260/261/267/300/304/305/306/373/374/375：各交联系统状态字（AGCU状态、AMS状态、DCU状态、燃油供应状态、辅助发电机频率参考、MES状态等）
每个Label的解码过程包含奇偶校验（A429CheckParity）、SSM/SDI字段提取、数据位解析（整数/浮点/带符号偏移量格式转换）等步骤。
（4）串行通信输入
RS-422总线（115200bps）接收来自ESC起动机控制器的数据帧，包含TAP请求、ESC超温告警、BSG故障指示、燃油滤状态等信号。RS-485总线（9600bps）用于与地面测试设备（TE）通信。数据接收在TimerISR中通过TerminalRS485Read()周期性轮询完成。

5.5. 控制算法（KCG）
KCG层由SCADE Suite模型自动生成C代码，实现APU控制的全部核心算法。KCG代码遵循以下设计原则：
● 数据流驱动：所有KCG函数通过形式参数接收输入、返回输出，不直接访问全局变量（init函数除外），无副作用
● 确定性执行：每个20ms周期的控制计算是确定性的，无动态内存分配，无递归调用
● 层次化分解：顶层FADECController按功能域分解为若干子系统，每个子系统进一步分解为具体的处理模块
控制算法的主要子系统：
● StartSequence_StateManage：启动序列控制，管理从起动机啮合、点火、燃油供给到转速爬升的完整启动过程
● StateTransition_StateManage：APU运行状态机，定义各状态间的转换条件与动作
● OutSigCtrl：输出信号控制，根据当前状态和传感器反馈计算燃油流量指令、防喘阀开度、引气阀位置等控制输出
● SL_FaultManage：故障检测与确认逻辑（Safety Level），区分警告级故障和停车级故障
● ResetLatchLogic_FaultManage：故障锁存与复位逻辑
● BITFinish_FaultManage：BIT测试完成后的结果综合与故障上报
● NVM_FaultManage：故障信息的NVM存储管理
● InputSigProc：输入信号处理，将原始硬件值转换为工程单位，判定信号有效性（SSM处理）
● NonSpecificChannelBITLogic：非特定通道BIT逻辑，处理与具体硬件通道无关的BIT检测
● RS422Logic_RS422：RS-422通信协议处理

5.6. 输出信号控制
FADEC软件的输出控制涵盖三类输出接口：
（1）ARINC 429输出
A429OutSend()函数将FADECControlOut中的输出数据按标准ARINC 429格式组帧。每个Label的数据组合函数（如Label174DataCombination）负责：设置Label号（A429LabelSet）、填充数据位（包括浮点数编码A429FloatSet）、计算奇偶校验位（CalcA429Parity），最终通过A429Send()将32位数据字写入ARINC 429发送FIFO。
主要输出的Label包括：APU状态字（Label 174/175）、APU维护字（Label 176/177、274/275）、APU排气温度（Label 347）、APU转速（Label 350）、APU滑油温度（Label 351）、APU滑油压力（Label 352）、APU燃油流量指令（Label 353）、APU运行小时数/启动循环数（Label 354）、APU序列号/FADEC软件版本号/序列号（Label 371-376）等。
（2）离散量输出
DiscreteOutSend()函数将FADECControlOut.DiscreteOut中的离散控制指令通过GPIO和XINTF接口输出。控制对象包括：防喘阀（Anti-Surge Valve）、引气伺服阀（Bleed Servo Valve）、燃油阀（Fuel Valve）、起动机使能（Starter Enable）、TAP指令、滑油泵除气阀（Oil Pump Deprime Valve）、RTL（Return to Lobby）等执行机构。离散量输出支持输出回采检测功能，用于BIT验证输出通道的正确性。
（3）模拟量输出
AnalogOutSend()函数通过DAC芯片输出模拟控制信号，并通过EPWM模块产生PWM控制信号。控制对象包括燃油流量调节、防喘阀位置伺服等需要连续量控制的执行机构。

5.7. 故障管理与诊断
FADEC软件具备完善的故障检测、诊断与管理能力。故障管理流程如下：
（1）故障检测：各输入处理模块持续监测信号有效性（SSM、超范围、开路、短路），控制算法通过SL_FaultManage模块检测控制异常（超温、超转、燃油压力异常等），平台软件通过BIT测试检测硬件故障。
（2）故障确认：为避免瞬态干扰导致的误报，故障检测采用确认/去确认逻辑（debounce）。当故障条件持续满足一定时间/周期数后才确认故障成立。
（3）故障分类：故障按严重程度分为警告级故障（Warning Fault，触发维护提示但不影响APU运行）和停车级故障（Stop Fault，触发自动停车保护）。
（4）故障记录：确认的故障通过Log()函数记录到NVM中。故障日志包含故障码（FC编号）、故障发生时间（RTL小时数）、故障类型等信息。NewFaultOperator()负责创建故障记录节点，LogWarningFault()和LogStopFault()分别记录警告和停车级故障。
（5）故障恢复：当故障条件消失后，ResetLatchLogic模块根据故障类型决定是否需要手动复位或自动恢复。
（6）外部中断故障处理：超速保护（OverSpeedISR，由独立超转FPGA触发）、输入电压异常（InputVoltageLow11_5V / InputVoltageLow18V）、20ms周期超时（RunTimeError20ms）等紧急故障通过外部中断立即响应。

5.8. BIT机内自检测
FADEC软件包含两种BIT测试模式：
（1）SBIT（Start-up BIT，上电BIT）
在系统上电初始化阶段自动执行，覆盖以下测试项目：
● 离散量STIM测试（DiscreteInputSTIMTestCapture）：通过激励信号验证离散量输入通道的完整性
● NVM测试（NVMBITTest）：写入测试数据并回读验证NVM存储的完整性
● 堆栈溢出测试（StackOverFlowBITTest）：验证堆栈边界保护功能
● AD转换测试（ADConvertBITTest）：通过AD芯片寄存器读写和转换验证测试AD转换通道
● OS故障测试（OSFaultBITTest）：验证操作系统故障检测功能
（2）IBIT（Initiated BIT，启动式BIT）
在地面维护时通过RS-485测试终端（TE）指令启动，除SBIT覆盖的项目外还包括：
● ARINC 429回环测试（A429LoopBackTest）：验证ARINC 429接口的发送与接收通道
● 转速注入测试（SpeedInjectionBITTest）：通过DDS频率合成器产生模拟转速信号，验证转速采集通道的完整性和超速保护功能
● 看门狗超时测试（SBIT阶段完成）：验证外部看门狗FPGA的超时检测功能
所有BIT测试结果通过IBITFinishSend()函数经RS-485总线上报给测试终端。

5.9. 通信协议
FADEC软件支持以下通信协议：
（1）ARINC 429总线
遵循ARINC 429规范，传输速率100kbps或12.5kbps。32位数据字格式：Label（8位）、SDI（2位）、Data（19位或相关格式）、SSM（2位）、Parity（1位）。通过HI-3593兼容接口芯片实现，DSP通过XINTF总线访问。支持Label级接收滤波（A429LabelFilterSet），可选择性接收指定Label的数据。
（2）RS-422总线
用于与ESC起动机控制器的点对点通信，波特率115200bps，8位数据位，偶校验，1位停止位。数据帧格式：帧头（2字节，0xEB 0x90）+ 类型（1字节）+ 长度（2字节，大端序）+ 数据域（可变长度）+ 校验（1字节，数据域累加和低8位）。FADEC向ESC发送起动机使能、TAP指令、燃油泵控制、起动机转速控制等信号；接收TAP请求、ESC超温告警、BSG状态等信号。
（3）RS-485总线
用于与地面测试设备（TE）和DMM（数字万用表模块）的通信。测试UART（TerminalRS485，通过XINTF连接的UART芯片）用于TE通信，支持BIT测试指令接收和结果上报。DMM UART（SCI-B接口）用于读取DMM采集的温度数据。

5.10. 非易失存储管理
FADEC软件使用外部Flash芯片（通过DSP的GPIO/XINTF接口访问）实现非易失存储，用于保存以下数据：
● APU运行小时数（APU Hour）：每次APU正常停车时更新
● APU启动循环次数（APU Cycle）：每次APU正常停车时更新
● RTL运行小时数（RTL Hours）：用于故障时间标记
● 故障日志（Fault Log）：警告级和停车级故障记录，包含故障码和发生时间
● 启动次数统计（Start Pound）
NVM读写操作通过NVMWrite()和NVMRead()函数实现，KCG层的NVM_FaultManage模块负责故障相关数据的NVM存储管理。NVM操作在后台main()循环和状态切换时执行，不在20ms ISR中阻塞执行。

6. 中断与异常处理
6.1. 概述
FADEC软件使用了DSP28335的多级中断系统，包括定时器中断和外部GPIO中断。中断优先级由PIE（外设中断扩展）控制器管理。

6.2. 定时器中断
CPU定时器1（Timer 1）配置为10ms周期中断。在TIM1_IRQn()中断服务函数中通过软件分频（计数取模）实现20ms周期调度：每两次定时器中断（即20ms）调用一次TimerISR()执行完整的控制周期。这种设计使得10ms的定时精度可用于需要在10ms周期内响应的快速任务。

6.3. 外部中断
FADEC软件注册了以下外部中断：
● 超速保护中断（XINT3 — GPIO32）：由独立超转保护FPGA触发上升沿中断，ISR为OverSpeedISR()，设置超速故障标志I_BackupOverSpdFailed
● 输入电压跌落至18V中断（XINT4 — GPIO57）：由电源监控电路触发，ISR为InputVoltageLow18V()
● 输入电压跌落至11.5V中断（XINT5 — GPIO58）：由电源监控电路触发，ISR为InputVoltageLow11_5V()
● 20ms周期误差中断（XINT2 — GPIO6）：由外部看门狗FPGA监控20ms周期信号，当检测到周期超时或错乱时触发，ISR为RunTimeError20ms()，设置OS故障标志
所有外部中断ISR均为轻量级设计，仅设置相应的故障标志位并清除PIE中断应答，具体故障处理在20ms周期的FADECController中执行。

6.4. 看门狗机制
FADEC软件采用外部FPGA看门狗实现运行监控：
● 初始化：InitWatchDog()向看门狗FPGA写入初始配置值
● 周期喂狗：每个20ms周期的末尾调用FeedDog()向看门狗FPGA写入喂狗值，表明系统正常运行
● 超时保护：若看门狗在设定的超时时间内未收到喂狗信号，FPGA将触发系统复位，使APU进入安全状态
● 周期信号监测：CycleInform_Start()启动20ms周期信号输出（GPIO7），看门狗FPGA监测该信号以检测周期异常

7. 需求符合性矩阵
下表列出了FADEC软件主要功能需求与本文档章节的符合性追溯关系。
需求编号
需求描述
需求类型
需求来源
是否满足
对应章节

CRS-90
POWER-UP State
非功能描述
FADEC RS
满足
5.2

CRS-91
Power-Up state requirements
非功能描述
FADEC RS
满足
5.2

CRS-92
Entry conditions to POWER-UP STATE
功能描述
FADEC RS
满足
4.4.4

CRS-128
Entry conditions to DISABLE STATE
功能描述
FADEC RS
满足
4.4.4

CRS-1639
ROM Checksum Test
非功能描述
FADEC RS
满足
5.8

CRS-1640
Program memory checksum calculation
功能描述
FADEC RS
满足
5.8

CRS-1854
FADEC ready signal to RS-485 TE
功能描述
FADEC RS
满足
5.9

—
模拟量输入采集功能
功能描述
系统设计
满足
5.4

—
ARINC 429总线通信功能
功能描述
系统设计
满足
5.4/5.6/5.9

—
RS-422/RS-485通信功能
功能描述
系统设计
满足
5.9

—
APU状态管理功能
功能描述
系统设计
满足
5.5

—
控制算法执行功能
功能描述
系统设计
满足
5.5

—
离散量输入采集功能
功能描述
系统设计
满足
5.4

—
离散量/模拟量输出控制功能
功能描述
系统设计
满足
5.6

—
SBIT上电BIT功能
功能描述
系统设计
满足
5.8

—
IBIT启动BIT功能
功能描述
系统设计
满足
5.8

—
故障检测与诊断功能
功能描述
系统设计
满足
5.7

—
NVM非易失存储功能
功能描述
系统设计
满足
5.10

—
看门狗监控功能
功能描述
系统设计
满足
6.4

—
超速保护功能
功能描述
系统设计
满足
6.3

—
20ms周期调度功能
功能描述
系统设计
满足
5.3



========== DOCX: E:\01_FADEC\98_参考资料\03_项目文件\Boot_Loader软件描述文档.docx ==========
mtime=2026-07-15 10:44 size=48.5KB

ARJ21飞机APU FADEC设备研制项目（一阶段）
Boot Loader软件描述文档
商飞软件有限公司
2026年7月15日

文档变更记录
序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
特尼格尔
A
2026.7.15

目录
1. 范围
2. 术语、符号和缩略语
3. Boot软件（V3）
    3.1. Boot软件概述
    3.2. 软件功能范围
    3.3. 软件配置与目录映射
    3.4. 软件架构
4. Loader软件（V5.0.0）
    4.1. Loader软件概述
    4.2. 软件功能范围
    4.3. 软件配置与目录映射
    4.4. 软件架构

1. 范围
本文件描述了APU FADEC Boot Loader软件的系统架构、功能组成、模块划分、目录映射及接口关系。Boot Loader软件由Boot和Loader两个独立子软件构成，分别负责系统上电启动引导与应用程序在线升级功能。
本文件适用于APU FADEC设备自研项目中Boot Loader软件的开发、集成、测试和维护工作，为软件研制人员提供技术参考依据。
2. 术语、符号和缩略语
下列缩略语适用于本文件。
缩略语
英文全称
中文释义

APU
Auxiliary Power Unit
辅助动力装置

BIT
Built-In Test
机内自检测

CPU
Central Processing Unit
中央处理单元

CRC
Cyclic Redundancy Check
循环冗余校验

DSP
Digital Signal Processor
数字信号处理器

FADEC
Full Authority Digital Engine Control
全权数字式发动机控制

FIFO
First In First Out
先进先出队列

FPGA
Field Programmable Gate Array
现场可编程门阵列

GPIO
General Purpose Input/Output
通用输入/输出

NVM
Non-Volatile Memory
非易失性存储器

PIE
Peripheral Interrupt Expansion
外设中断扩展

RAM
Random Access Memory
随机存取存储器

ROM
Read-Only Memory
只读存储器

SCI
Serial Communication Interface
串行通信接口

UART
Universal Asynchronous Receiver/Transmitter
通用异步收发器

XINTF
External Interface
外部接口

3. Boot软件（V3）
3.1. Boot软件概述
Boot软件是APU FADEC Boot Loader系统中的第一级启动引导软件，运行在FADEC控制器的DSP芯片（TMS320F28335）上。Boot软件位于Flash A扇区（地址0x338000），是DSP上电复位后最先执行的用户代码。其主要职责包括：完成DSP硬件平台初始化、执行上电自检测（包括看门狗BIT、RAM BIT、ROM BIT）、检查应用程序完整性与有效性、根据离散量下载使能信号判断进入Loader升级模式或直接跳转至应用程序。
Boot软件设计为只读执行、无周期性调度、无中断服务程序的极简架构。其执行流程为单次顺序执行：初始化硬件后依次完成BIT自检，随后根据外部硬件使能信号及应用程序有效性状态做出跳转决策。软件对外部硬件（看门狗FPGA、NVM存储器、离散量输入端口）通过XINTF外部接口总线进行访问。
3.2. 软件功能范围
(a) 完成DSP系统时钟初始化（InitSysCtrl）、PIE中断向量表初始化（InitPieInterrupt）、Flash初始化（InitFlash）、GPIO初始化（InitGpio）和XINTF外部接口初始化（InitXintf）；
(b) 将Flash中存储的ramfuncs代码段搬移至RAM中运行（RamFunLoad），提高关键函数执行效率；
(c) 禁用看门狗FPGA的看门狗功能（写入PATTERN_AAAA至WDOG_ENABLE寄存器），防止Boot执行期间发生非预期复位；
(d) 读取离散量输入端口下载使能信号（DealDownloadEnablementValue），通过多次采样去抖（3次连续采样、间隔20ms）后判断是否进入Loader升级模式，若使能有效则跳转至Loader入口地址（0x328000）；
(e) 执行看门狗BIT自检（DealWDogBITStatusInfo）：检查上一次看门狗BIT执行状态与结果，若未执行则触发看门狗BIT测试（DoWDogBIT），若上次BIT失败则在NVM中记录故障告警信息；
(f) 执行RAM自检（DoRamBIT→RamSelfCheck）：对片上SARAM指定区域（地址0xF000+0xFF8~0xFFF）进行写入/读回比对测试（2轮、初始数据0xA5A5），检测RAM存储单元完整性，失败时在NVM中记录RAM告警；
(g) 执行ROM自检（DoRomBIT→IsAppProOK）：检查应用程序有效标志（0x89ABCDEF）、存储地址范围合法性（0x301000~0x32FFFF）及Flash内容CRC32校验值，验证应用程序的完整性和有效性，失败时在NVM中记录ROM告警；
(h) 根据BIT自检结果和应用程序有效性决定最终跳转目标：若应用程序有效则跳转至应用程序入口地址（0x301000），若无效则在NVM记录异常后进入死循环等待。
3.3. 软件配置与目录映射
Boot软件由四类代码配置组成，其目录映射与主要职责如下表所示：
软件配置
目录映射
主要职责

DSP底层支持
firmware/
提供DSP28335启动引导（CodeStartBranch.asm）、CSM密码区（CSMPasswords.asm）、全局变量定义（GlobalVariableDefs.c）、GPIO操作（Gpio.c）、内存搬移（MemCopy.c）、PIE中断控制（PieCtrl.c/PieVect.c）、系统时钟控制（SysCtrl.c）、外部接口（Xintf.c）及微秒延时（usDelay.asm）等基础固件支持

外设寄存器定义
firmware/include/
提供DSP2833x系列处理器外设寄存器位域定义头文件，涵盖Device.h（主设备头文件）、Gpio.h（GPIO寄存器）、MemCopy.h（内存搬移）、PieCtrl.h/PieVect.h（PIE中断）、SysCtrl.h（系统控制）、Xintf.h（外部接口）及XIntrupt.h（外部中断）

平台与接口适配
user/
提供main入口函数（main.c）、引导控制逻辑（Boot.c/Boot.h：包含应用程序有效性校验IsAppProOK、应用跳转JumpToApp、Loader跳转JumpToLoader、下载使能检测DealDownloadEnablementValue）、CRC32校验算法（CRC32.c/CRC32.h：查表法CRC32计算，多项式P(X)=x³²+x²⁶+x²³+x²²+x¹⁶+x¹²+x¹¹+x¹⁰+x⁸+x⁷+x⁵+x⁴+x²+x+1）、BIT自检模块（selfCheck.c/selfCheck.h：看门狗BIT、RAM BIT、ROM BIT及故障告警记录）、DSP硬件配置（DSP28335_Config.h）及全局头文件汇总（includes.h）

底层驱动
Device/
提供硬件驱动接口，包括NVM非易失存储器写入操作（Driver.c/Driver.h：通过XINTF总线访问NVM地址空间0x180000~0x200000）、NVM基地址与容量宏定义

链接与目标配置
cmd/
提供应用软件链接命令文件（28335_Flash.cmd：定义Flash/RAM存储器分区布局，将.text/.cinit/.econst等段分配至FLASHA扇区0x338000，ramfuncs段从Flash加载至RAML0运行，.stack分配至RAML4、.ebss分配至RAML5）及外设寄存器链接命令文件（DSP2833x_Headers_nonBIOS.cmd：将DSP28335外设寄存器结构体映射至物理地址）

3.4. 软件架构
Boot软件架构由启动初始化层、BIT自检层、跳转决策层与底层固件与硬件抽象层四层构成，如图1所示：
（1）启动初始化层
启动初始化层是Boot软件的执行入口与控制中枢，负责上电后的全部硬件平台初始化工作。软件从main()函数入口启动后，依次完成系统时钟与锁相环配置（InitSysCtrl）、外设中断扩展控制器初始化（InitPieInterrupt）、ramfuncs代码段从Flash至RAM的搬移（RamFunLoad）、片上Flash存储器的访问时序配置（InitFlash）、GPIO通用输入输出端口初始化（InitGpio）以及XINTF外部存储器接口配置（InitXintf）。初始化完成后执行看门狗禁用操作，防止Boot执行期间触发非预期复位。该层为后续BIT自检与跳转决策提供完整的硬件运行环境；
（2）BIT自检层
BIT自检层负责在启动过程中对关键硬件资源进行上电自检测，确保系统硬件平台运行正常后再跳转至应用程序。该层包含三个自检模块：
看门狗BIT（DealWDogBITStatusInfo/DoWDogBIT）：通过XINTF总线与看门狗FPGA（基地址0x4200）进行双向通信，首先读取BIT状态寄存器（偏移0x2）判断上次上电是否已完成看门狗BIT测试。若未完成，则依次使能看门狗（写入0x5555至WDOG_ENABLE）、喂狗（写入0x5555至WDOG_FEED）、通知FPGA启动BIT测试（写入0x5555至WDOG_BIT），等待250ms后若未收到复位信号则判定看门狗BIT失败并向NVM记录告警码0x0011。若上次已完成BIT但结果寄存器（偏移0x2, BIT1位）标记为失败，同样记录告警信息；
RAM BIT（DoRamBIT→RamSelfCheck）：对片上SARAM存储器指定地址区间（0x00F0F8~0x00F0FF）进行写入/读回比对测试。采用双轮交替模式（初值0xA5A5、取反轮换），逐地址写入测试数据后再逐地址读回比对，任一地址读回值与写入值不一致则判定RAM异常并向NVM记录告警码0x0022；
ROM BIT（DoRomBIT→IsAppProOK）：对应用程序Flash存储区进行完整性校验。首先读取位于地址0x300000的APP_INFO结构体，检查有效标志okFlg是否为0x89ABCDEF；验证StoreStartAddr/StoreEndAddr地址范围是否在应用程序Flash区间（0x301000~0x32FFFF）内；按4KB为单位分段计算Flash内容的CRC32校验值，与存储的StoreCrc进行比对（取反后相等为有效）。任一条件不满足则判定应用程序无效并向NVM记录告警码0x0033；
（3）跳转决策层
跳转决策层是Boot软件的执行终点，根据离散量下载使能信号与应用程序有效性状态做出跳转决策。DealDownloadEnablementValue函数通过XINTF总线读取离散量输入端口的下载使能位（基地址0x4240、偏移0x02、BIT11位），采用3次连续采样（间隔20ms）的去抖策略：若连续3次采样均检测到使能有效（BIT11=1），则判定进入Loader升级模式并跳转至Loader入口地址0x328000（JumpToLoader）；否则由ROM BIT结果决定跳转至应用程序入口地址0x301000（JumpToApp）。跳转前恢复GPIO默认状态并关闭全局中断，通过函数指针((void(*)(void))(EntryAddr))()实现无条件跳转。若应用程序无效且未进入Loader模式，则在NVM记录故障后进入死循环；
（4）底层固件与硬件抽象层
底层固件与硬件抽象层基于TMS320F28335数字信号处理器平台，对系统外设驱动资源进行了系统化封装。该层涵盖系统时钟与电源管理模块（SysCtrl：外部晶振24MHz、经PLL倍频至150MHz系统时钟）、PIE外设中断扩展控制器、GPIO通用输入输出端口、XINTF外部存储器接口（映射Zone0数据区0x004000、Zone6程序区0x100000~0x10FFFF、Zone7数据区0x200000~0x21FFFF）以及Flash存储器控制寄存器。同时通过XINTF总线桥接外部硬件资源：看门狗FPGA（基地址0x4200）、NVM非易失存储器（基地址0x180000、容量512KB）、离散量输入端口（基地址0x4240），为上层模块屏蔽硬件寄存器直接操作细节。
图1  Boot软件架构总览

4. Loader软件（V5.0.0）
4.1. Loader软件概述
Loader软件是APU FADEC Boot Loader系统中的第二级软件，运行在FADEC控制器的DSP芯片（TMS320F28335）上。Loader软件位于Flash B/C/D扇区（地址0x328000~0x33FFFF），由Boot软件检测到下载使能信号后通过JumpToLoader跳转进入，或由应用程序运行期间通过软件复位触发进入。其主要职责包括：完成DSP硬件平台及UART通信接口初始化、通过SCI串行通信接口与上位机（PC端升级工具）进行全双工协议交互、接收并解析应用升级数据帧、执行Flash擦除与编程操作、管理NVM中存储的故障日志与运行参数、校验升级数据的CRC32完整性，并在升级完成后跳转至应用程序。
Loader软件采用状态机驱动的循环架构，在主循环中持续接收SCI数据帧并根据协议状态机进行帧解析、命令处理与数据写入。软件集成了Flash API库（Flash28335_API_V210.lib），实现对片上Flash存储器的擦除与编程操作。通信协议支持握手建立、版本查询、故障日志读取、NVM参数获取、应用程序下载、CRC校验确认等完整升级流程。
4.2. 软件功能范围
(a) 完成DSP系统时钟初始化、PIE中断初始化、ramfuncs搬移、Flash初始化、Flash API库加载（Flash28APILoad）、GPIO初始化、XINTF初始化及UART串口初始化（支持XINTF-FPGA扩展串口、UART-C、UART-B三种模式，默认115200bps、偶校验、1停止位）；
(b) 在主循环中持续执行SC_BootUploadApp流程：从UART端口接收数据存入接收FIFO缓冲区（容量1024字），通过帧头（0xEB 0x90）识别与帧长校验提取完整数据帧，经校验和验证后根据帧类型（握手、指令、数据、校验）分派至对应处理模块；
(c) 支持握手建立帧（FRAME_TYPE_SHAKEHAND/ORDER_SHAKEHAND 0x0001）：响应上位机握手请求并发送ACK确认，Loader状态机从等待握手态迁移至命令就绪态；
(d) 支持软件版本查询指令（ORDER_GET_VERN 0x0033）：从Flash版本存储区（地址0x300020）读取应用软件版本号并通过版本响应帧（FRAME_TYPE_VERSION_ACK）回传至上位机；
(e) 支持应用程序下载指令（ORDER_APPLOAD 0x00AA）：依次擦除Flash扇区H/G/F/E/D（地址范围0x300000~0x327FFF）为升级数据做准备；保存上位机下发的应用软件版本信息至Flash；初始化升级进度信息结构体g_ProgInfo与帧/错误诊断计数器；
(f) 支持应用程序数据接收帧（FRAME_TYPE_DATA 0xAA）：接收含程序类型标识（0x00=数据接收中, 0x01=尾帧结束）、数据段长度、目标写入地址及程序数据的十六进制数据帧，经帧内校验和验证后调用Flash API写入对应地址；自动跟踪写入地址范围（StoreStartAddr/StoreEndAddr）并增量计算CRC32校验值；
(g) 支持应用程序CRC32校验帧（FRAME_TYPE_CHECK 0x01）：接收上位机下发的CRC32校验值，从Flash回读已写入应用数据的CRC32值进行比对；校验通过后将g_ProgInfo结构体（含写入地址、起止地址、CRC、有效标志0x89ABCDEF）固化至Flash元数据区（地址0x300000），并通过SCI发送ACK确认帧；
(h) 支持故障日志读取指令（ORDER_GET_FAULTLOG 0x0044）：从NVM存储器（基地址0x180000）依次读取最多200条故障日志记录（每条日志为LogQueue_t结构），按分帧协议（含帧序号、数据长度、数据内容及校验和）通过SCI发送至上位机；读取完成后发送尾帧标识（0x0D0A）并附带读取NVM参数（APU循环数、APU小时数、起动机启动次数、RTL小时数）；
(i) 提供NVM读写接口（NVMWrite/NVMRead）：支持通过XINTF总线对NVM存储器（地址空间0x180000~0x200000，容量512KB）进行字级读写操作，用于故障日志存储与参数持久化；
(j) 升级完成后通过SC_JumpToApp跳转至应用程序入口地址（APP_ENTRY_ADDR），跳转前依次关闭全局中断、清除CPU中断使能/标志位、禁用PIE控制器并清零PIE应答寄存器，通过LB汇编指令执行长跳转。
4.3. 软件配置与目录映射
Loader软件由六类代码配置组成，其目录映射与主要职责如下表所示：
软件配置
目录映射
主要职责

DSP底层支持
firmware/
提供DSP28335启动引导（CodeStartBranch.asm）、CSM密码区（CSMPasswords.asm）、默认中断服务函数（DefaultIsr.c/h）、全局变量定义（GlobalVariableDefs.c）、GPIO操作（Gpio.c/h）、内存搬移（MemCopy.c/h）、PIE中断控制（PieCtrl.c/h/PieVect.c/h）、系统时钟控制（SysCtrl.c/h）、SCI串口寄存器定义（Sci.h）、外部接口（Xintf.c/h）、Flash操作寄存器及API封装（flash.c/h）及微秒延时（usDelay.asm）等基础固件支持

Flash API库
lib/
提供TI官方Flash编程算法库Flash28335_API_V210.lib及其头文件Flash2833x_API_Library.h，封装片上Flash存储器擦除（EraseSector）、编程（ProgramWord）及校验（VerifyWord）等底层操作。该库函数需在RAM中运行（通过CMD文件配置Flash28_API段从FLASHD加载至RAML0执行），并提供Flash操作回调函数（FlashCallBack）用于超时计数管理

平台与接口适配
user/
提供main入口函数（main.c：包含Loader主循环、接收数据采集及SCI发送调试信息）、串行加载协议栈（LoadSCI.c/LoadSCI.h：实现帧接收状态机SC_GetFrame、指令处理SC_DealOrder、数据接收处理SC_DealProgramData、CRC校验SC_CheckProgramCRC/SC_CalProgramCRC、版本管理SC_ProgramVersionGet/Save/Send、故障日志传输SC_NVMFaultLogGet/SendFaultLogs/SendNVMParamFrame等核心协议功能，约1900行）、字节累加校验和算法（CalcSum.c/h）、CRC32校验算法（CRC.c/h：查表法实现，含256项CRC32查找表）、FIFO环形缓冲队列（FIFO.c/h：支持写入SC_writeFIFO、读取SC_readFIFO、深度查询SC_getFIFONum操作，含溢出计数诊断）、中断服务函数（Isr.c：Flash操作回调计数）、NVM日志读写接口（LogInterface.c/h：定义故障日志数据结构LogQueue_t、APU运行参数结构体及NVM读写操作）、DSP硬件配置（DSP28335_Config.h：含晶振频率24MHz、Flash下载模式、Flash API使能及CMD文件选择说明）及全局头文件汇总（includes.h：含设备类型配置、布尔/数值常量定义及所有模块头文件汇总）

底层驱动
device/
提供UART串口驱动（Driver_Uart.c/h：支持UART-C和UART-B两种SCI模块，实现串口初始化DRV_InitUartC、数据发送DRV_SendUartData、轮询接收DRV_ReceUartDataByPolling；支持2400~115200bps波特率、无/奇/偶校验、1/2停止位配置）、FPGA扩展串口驱动（Driver_UartTest.c/h：提供XINTF-FPGA扩展串口的初始化DRV_InitUart、批量发送UARTTest_TX、批量接收UARTTest_RX、消息获取接口）、FPGA基地址宏定义（Driver_FPGA.h：看门狗FPGA基地址0x4200、超转保护FPGA基地址0x4000及旋转方向控制定义）

链接与目标配置
cmd/
提供应用软件链接命令文件（Example_Flash28335_API.cmd：定义Flash/RAM存储器分区布局，将.text/.cinit/.econst等段分配至FLASHA扇区0x338000，Flash28_API库段从FLASHD加载至RAML0运行，ramfuncs段从FLASHD加载至RAML0运行，.stack分配至RAMM1、.ebss分配至RAML4）及外设寄存器链接命令文件（DSP2833x_Headers_nonBIOS.cmd：将DSP28335外设寄存器结构体映射至物理地址）

4.4. 软件架构
Loader软件架构由启动初始化层、物理通信与数据接入层、协议解析与状态管理层、数据持久化层与底层固件与硬件抽象层五层构成，如图2所示：
（1）启动初始化层
启动初始化层是Loader软件的执行入口，负责上电后全部硬件平台与通信接口的初始化工作。软件从main()函数入口启动后，依次完成：系统时钟与锁相环配置（InitSysCtrl）、外设中断扩展控制器初始化（InitPieInterrupt）、ramfuncs代码段Flash至RAM搬移（RamFunLoad）、片上Flash访问时序配置（InitFlash）、Flash API库函数Flash至RAM搬移（Flash28APILoad）、GPIO通用输入输出端口初始化（InitGpio）、XINTF外部存储器接口配置（InitXintf）。通信接口方面，根据编译宏SC_UART配置（SC_USE_XINTF/SC_USE_UARTC/SC_USE_UARTB）选择性初始化对应串口模块：XINTF-FPGA扩展串口调用DRV_InitUart配置为115200波特率，UART-C或UART-B模式调用DRV_InitUartC/DRV_InitUartB配置为115200bps、偶校验、1停止位、接收中断禁止（轮询模式）。初始化完成后通过SCI发送启动调试信息（"has jumped to Loader software and entered the download phase"），随后进入主循环执行SC_BootUploadApp协议处理流程；
（2）物理通信与数据接入层
物理通信与数据接入层承担Loader软件与外部硬件之间的数据桥接职能，是串行通信协议的物理承载层。该层根据硬件配置支持三种串口接入模式：
XINTF-FPGA扩展串口模式（SC_USE_XINTF）：通过XINTF外部总线与FPGA串口扩展逻辑交互。发送侧调用UARTTest_TX进行批量数据发送（最大64字/次），接收侧调用UARTTest_RX按FPGA当前FIFO计数进行批量数据搬运（最大64字/次），有效降低逐字节轮询带来的时序竞争风险。接收到的数据通过SC_writeFIFO写入软件接收FIFO（容量1024字）；
DSP片上SCI模式（SC_USE_UARTC/SC_USE_UARTB）：直接操作DSP片上SCI外设寄存器。发送侧轮询SCIFFTX.TXFFST标志直至发送FIFO空闲后写入SCITXBUF，带超时保护（50000次轮询）；接收侧调用DRV_ReceUartDataByPolling轮询SCIFFRX.RXFFST标志，带轮询计数保护（3次轮询超时返回）。SCI模块配置为8位字符、空闲线协议、内部SCICLK时钟、FIFO增强模式（发送FIFO深度16、接收FIFO深度16、接收FIFO中断深度1）；
该层同时封装数据收发超时保护、FIFO溢出诊断计数（g_FIFO_OverflowCount）及串口复位接口（DRV_RestUart），为上层协议栈提供统一的数据收发抽象；
（3）协议解析与状态管理层
协议解析与状态管理层是Loader软件的核心控制层，实现完整的串行加载通信协议栈。该层以SC_BootUploadApp为调度入口，以SC_LOAD_STATE状态机（WAIT_HANDSHAKE→CMD_READY→DATA_RECV/DATA_SEND）为运行骨架，按功能分解为以下子模块：
帧接收状态机（SC_GetFrame）：采用CHECK_HEAD1→CHECK_HEAD2→CHECK_LEN→GET_FRAME四级状态机对字节流进行帧同步与提取。依次检测帧头0xEB和0x90、解析帧长字段（2字节大端序）、按帧长收集完整帧数据，帧长越界或帧头不匹配时自动回到帧头搜索态。该状态机具备容错能力，在CHECK_HEAD2态若收到0xEB（而非0x90）则自动将其作为新帧头起始；
帧校验模块（SC_CalcSum）：对提取的完整帧执行8位字节累加和校验（校验和域位于帧尾1字节），校验范围覆盖帧长字段至校验码前一个字节的全部数据。校验不通过时通过SET_RESULT宏记录错误类型、错误计数、错误码、最后错误来源行号及错误帧索引，并发送ACK错误应答；
指令处理子模块（SC_DealOrder）：解析帧类型为握手（0x00）或维护指令（0xBB）的帧，根据指令码分发处理：握手指令（ORDER_SHAKEHAND 0x0001）使能状态机迁移至CMD_READY并应答ACK_OK；版本查询指令（ORDER_GET_VERN 0x0033）从Flash版本存储区读取版本号并通过版本响应帧回传；应用下载指令（ORDER_APPLOAD 0x00AA）依次擦除5个Flash扇区、保存应用版本信息至Flash、初始化升级信息结构体（含CRC初始值0xFFFFFFFF、地址范围复位）、重置帧/错误诊断计数器，并发送ACK_OK确认；故障日志获取指令（ORDER_GET_FAULTLOG 0x0044）通过NVMRead从NVM中读取共200条故障日志并分帧发送（每帧附加帧序号、数据长度内层头及校验和），尾帧发送0x0D0A标识，最后读取并发送NVM参数（APU循环数、APU小时数、启动次数、RTL小时数）；
数据处理子模块（SC_DealProgramData/SC_ProgramDataSave）：解析帧类型为数据帧（0xAA）的帧，完成数据完整性校验与Flash写入。首先校验数据段长度合法性（5~255字节范围），通过数据段CC校验（8位累加和）；根据程序类型TT字段分派处理：TT=0x00（SC_PROGRAM_TYPE_RECEIVING）执行应用数据接收——将十六进制帧数据经SC_MakeProDatByFrame转换为16位字数组，校验写入地址是否在应用Flash区间（0x301000~0x327FFF）内，调用writeDataToFlash执行实际Flash编程，更新g_ProgInfo中StoreStartAddr/StoreEndAddr范围并增量计算CRC32；TT=0x01（SC_PROGRAM_TYPE_TAIL）处理升级尾帧——校验数据段为空（标记升级数据接收完成），记录入口地址g_AppEntryAddr，回读Flash中已写入数据的CRC32值（SC_CalProgramCRC：按StoreStartAddr~StoreEndAddr地址范围从Flash回读，计算CRC32校验），将CRC校验值通过SC_ProgramChecksumCodeSend帧发送给上位机，同时发送应用加载地址范围信息帧（SC_AppLoadInfoSend），最后将状态机复位至CMD_READY并清零writeAddr；
CRC校验子模块（SC_CheckProgramCRC/SC_CalProgramCRC/SC_SaveAppInfoToFlash）：处理上位机下发的CRC32校验请求帧（FRAME_TYPE_CHECK 0x01）。从帧中解析上位机计算的32位CRC值，从Flash重新回读已写入数据计算CRC32（SC_CalProgramCRC：校验StoreStartAddr/StoreEndAddr地址范围合法性、按字遍历计算、返回~crc），与上位机下发值逐位比对。校验通过后调用SC_SaveAppInfoToFlash将g_ProgInfo结构体（含StoreStartAddr/StoreEndAddr/StoreCrc及有效标志okFlg=0x89ABCDEF）写入Flash元数据区（地址0x300000），写入后回读校验确认固化成功，随后通过SCI发送ACK_OK确认帧；
应答发送模块（SC_SendAckInfo）：按统一帧格式组装ACK应答帧（帧头0xEB 0x90 + 类型0xCC + 长度0x0002 + 应答码 + 校验和），支持多种应答类型：OK(0x00AA)、ERR(0x0055)、CHECK_ERR(0x0077)、TIMEOUT_ERR(0x0088)、ORDER_ERR(0x0099)；
该层同时维护全局诊断变量集合：帧处理计数（g_Frame_ProcessCount）、帧错误计数（g_Frame_ErrorCount）、最后错误码（g_Frame_LastErrorCode）、最后错误来源行号（g_Frame_LastErrorLine）、最后错误帧索引（g_Frame_LastErrorIndex）、上传接收字节数（g_Upload_ReceivedBytes）、上传写入字数（g_Upload_WrittenWords）、最后写入结果（g_Upload_LastWriteResult）、校验和失败计数（g_ChecksumFailCount）等，为调试与维护提供完整的运行时追踪数据；
（4）数据持久化层
数据持久化层负责对Flash存储器及NVM非易失存储器的数据写入、读取与校验管理。
Flash管理层：通过TI官方Flash API库（Flash28335_API_V210.lib）实现片上Flash存储器的扇区擦除与字编程。Flash API库函数（包含Flash28_API段）在运行时从Flash扇区D搬移至片上RAML0执行。应用升级前通过SC_EraseAppFlashForUpgrade依次擦除5个扇区（0x300000-H/0x308000-G/0x310000-F/0x318000-E/0x320000-D）；应用数据写入通过writeDataToFlash以16位字为单位编程，编程结果实时记录至g_Upload_LastWriteResult；应用元数据（SC_APP_INFO结构体）写入通过SC_SaveAppInfoToFlash完成，写入地址可配置（g_AppInfoStoreAddr，默认0x300000），写入后执行回读校验（逐字比对）确保固化成功；
NVM管理层：通过XINTF总线访问外部NVM非易失存储器（基地址0x180000，容量512KB），提供NVMWrite/NVMRead接口进行字级数据读写。NVM存储区按功能划分为故障日志区（200条LogQueue_t结构日志，含告警级别SL、魔术数MagicNum、记录标志RecordFlag及完整飞行参数Parameter_t）、运行参数区（APU循环数APUCycle、APU小时数APUHour、启动次数StartPound、RTL小时数RTLHours，每条参数附带魔术数校验），支持Loader维护模式下故障日志批量导出与运行参数回传；
CRC32校验模块（SC_calcuFlashCRC32）：以IEEE 802.3标准CRC32多项式（P(X) = X³²+X²⁶+X²³+X²²+X¹⁶+X¹²+X¹¹+X¹⁰+X⁸+X⁷+X⁵+X⁴+X²+X+1）对Flash数据进行完整性校验。采用256项查表法实现，初始相位0xFFFFFFFF，按16位字逐字迭代计算，结果取反（~crc）后作为最终校验值。CRC计算同时用于应用升级数据流式累积校验（每帧写入后增量更新StoreCrc）及升级完成后的全量Flash回读校验；
（5）底层固件与硬件抽象层
底层固件与硬件抽象层基于TMS320F28335数字信号处理器平台，对外设驱动资源进行了系统化封装。该层涵盖系统时钟与电源管理模块（SysCtrl：外部晶振24MHz、经PLL倍频至150MHz系统时钟）、PIE外设中断扩展控制器、GPIO通用输入输出端口、XINTF外部存储器接口（映射Zone0数据区0x004000、Zone6程序区0x100000~0x1FFFFF、Zone7数据区0x200000~0x20FFFF）、SCI串行通信接口（SCI-B基地址0x007750、SCI-C基地址0x007770，支持FIFO增强模式）、Flash存储器控制寄存器以及CSM代码安全模块。同时通过XINTF总线桥接外部硬件资源：看门狗FPGA（基地址0x4200）、超转保护FPGA（基地址0x4000）、NVM非易失存储器（基地址0x180000），为上层模块屏蔽硬件寄存器的直接操作细节。
图2  Loader软件架构总览

5. Flash存储器布局
Boot Loader系统在TMS320F28335片上Flash中的存储器布局如下表所示：
Flash扇区
起始地址
结束地址
大小
存储内容

FLASH A (Boot)
0x338000
0x33FF7F
约30KB
Boot软件程序代码（.text/.cinit/.econst）及ramfuncs加载源

FLASH B
0x330000
0x337FFF
32KB
Loader标识区及Loader软件数据区

FLASH C
0x328000
0x32FFFF
32KB
Loader软件程序代码入口（BEGINL，0x328000）及主程序体

FLASH D
0x320000
0x327FFF
32KB
Loader软件部分代码、Flash API库加载源及ramfuncs加载源；应用升级数据存储区末尾

FLASH E
0x318000
0x31FFFF
32KB
应用升级数据存储区

FLASH F
0x310000
0x317FFF
32KB
应用升级数据存储区

FLASH G
0x308000
0x30FFFF
32KB
应用升级数据存储区

FLASH H
0x300000
0x307FFF
32KB
应用元数据区（APP_INFO结构体，地址0x300000）、应用版本号存储区（0x300020）及应用代码入口区（BEGINA，0x301000）



========== DOCX: E:\01_FADEC\03_航电联调\01_接口文档\FADEC-ICD-20250821(1).docx ==========
mtime=2026-09-16 15:05 size=695KB


型号：
48260281940 DOCPROPERTY  产品型号  \* MERGEFORMAT TA400M
密级：
36830284480 DOCPROPERTY  密级  \* MERGEFORMAT 内部

标记：
48895283845 DOCPROPERTY  阶段标记  \* MERGEFORMAT /
版次：
40005273685 DOCPROPERTY  版本号  \* MERGEFORMAT A1

 DOCPROPERTY  文件名称  \* MERGEFORMAT TA400M型辅助动力装置FADEC接口控制文件

文件编号： DOCPROPERTY  文件编号  \* MERGEFORMAT TA400M-JT-0010

共31页

上海尚实航空发动机股份有限公司

2025年2月

上海尚实能源科技有限公司

编制
 DOCPROPERTY  编制1  \* MERGEFORMAT
 DOCPROPERTY  编制1日期  \* MERGEFORMAT
会    签
 DOCPROPERTY  会签1  \* MERGEFORMAT
 DOCPROPERTY  会签1日期  \* MERGEFORMAT
 DOCPROPERTY  会签6  \* MERGEFORMAT
 DOCPROPERTY  会签6日期  \* MERGEFORMAT

校对
 DOCPROPERTY  校对1  \* MERGEFORMAT
 DOCPROPERTY  校对1日期  \* MERGEFORMAT

 DOCPROPERTY  会签2  \* MERGEFORMAT
 DOCPROPERTY  会签2日期  \* MERGEFORMAT
 DOCPROPERTY  会签7  \* MERGEFORMAT
 DOCPROPERTY  会签7日期  \* MERGEFORMAT

审核
 DOCPROPERTY  审核1  \* MERGEFORMAT
 DOCPROPERTY  审核1日期  \* MERGEFORMAT

 DOCPROPERTY  会签3  \* MERGEFORMAT
 DOCPROPERTY  会签3日期  \* MERGEFORMAT
 DOCPROPERTY  会签8  \* MERGEFORMAT
 DOCPROPERTY  会签8日期  \* MERGEFORMAT

标审
 DOCPROPERTY  标审1  \* MERGEFORMAT
 DOCPROPERTY  标审1日期  \* MERGEFORMAT

 DOCPROPERTY  会签4  \* MERGEFORMAT
 DOCPROPERTY  会签4日期  \* MERGEFORMAT
 DOCPROPERTY  会签9  \* MERGEFORMAT
 DOCPROPERTY  会签9日期  \* MERGEFORMAT

批准
 DOCPROPERTY  批准1  \* MERGEFORMAT
 DOCPROPERTY  批准1日期  \* MERGEFORMAT

 DOCPROPERTY  会签5  \* MERGEFORMAT
 DOCPROPERTY  会签5日期  \* MERGEFORMAT
 DOCPROPERTY  会签10  \* MERGEFORMAT
 DOCPROPERTY  会签10日期  \* MERGEFORMAT

技术总监

  DOCPROPERTY  会签11  \* MERGEFORMAT             DOCPROPERTY  会签11日期  \* MERGEFORMAT
 DOCPROPERTY  会签12  \* MERGEFORMAT                  DOCPROPERTY  会签12日期  \* MERGEFORMAT

发放清单：
☑总体结构 □工艺 □生产运营部 ☑液压传动 ☑机电事业部 □其他：  

工作（计划）代码：

关键词：
FADEC、接口控制文件

更改记录

版本
更改编号
更改内容
更改人
日期

A1
新编
 新编
汪小胖
2025/12/25

目录
		 TOC \o "1-2" \h \z \u  HYPERLINK \l "_Toc190242907" 1	范围	 PAGEREF _Toc190242907 \h 1
		 HYPERLINK \l "_Toc190242908" 2	引用技术文件	 PAGEREF _Toc190242908 \h 1
		 HYPERLINK \l "_Toc190242909" 3	产品概述	 PAGEREF _Toc190242909 \h 1
		 HYPERLINK \l "_Toc190242910" 3.1	功能	 PAGEREF _Toc190242910 \h 1
		 HYPERLINK \l "_Toc190242911" 3.2	电气连接架构	 PAGEREF _Toc190242911 \h 1
		 HYPERLINK \l "_Toc190242912" 4	电气接口规定	 PAGEREF _Toc190242912 \h 4
		 HYPERLINK \l "_Toc190242913" 4.1	燃油电磁阀电气接口	 PAGEREF _Toc190242913 \h 4
		 HYPERLINK \l "_Toc190242914" 4.2	滑油温度压力传感器电气接口	 PAGEREF _Toc190242914 \h 6
		 HYPERLINK \l "_Toc190242915" 4.3	排气温度_1传感器电气接口	 PAGEREF _Toc190242915 \h 7
		 HYPERLINK \l "_Toc190242916" 4.4	排气温度_2传感器电气接口	 PAGEREF _Toc190242916 \h 8
		 HYPERLINK \l "_Toc190242917" 4.5	转速_1传感器电气接口	 PAGEREF _Toc190242917 \h 9
		 HYPERLINK \l "_Toc190242918" 4.6	转速_2传感器电气接口	 PAGEREF _Toc190242918 \h 10
		 HYPERLINK \l "_Toc190242919" 4.7	点火系统	 PAGEREF _Toc190242919 \h 11
		 HYPERLINK \l "_Toc190242920" 4.8	起动滑油放气电磁阀电气接口	 PAGEREF _Toc190242920 \h 12
		 HYPERLINK \l "_Toc190242921" 4.9	防喘阀电气接口	 PAGEREF _Toc190242921 \h 13
		 HYPERLINK \l "_Toc190242922" 4.10	滑油压差传感器电气接口	 PAGEREF _Toc190242922 \h 13
		 HYPERLINK \l "_Toc190242923" 4.11	APU电子起动控制器ESC接口	 PAGEREF _Toc190242923 \h 14
		 HYPERLINK \l "_Toc190242924" 4.12	APU DMM接口	 PAGEREF _Toc190242924 \h 15
		 HYPERLINK \l "_Toc190242925" 4.13	飞机引气阀电气接口	 PAGEREF _Toc190242925 \h 17
		 HYPERLINK \l "_Toc190242926" 4.14	APU控制板电气接口定义	 PAGEREF _Toc190242926 \h 17
		 HYPERLINK \l "_Toc190242927" 4.15	APU启动电源控制器（大电流）电气接口定义	 PAGEREF _Toc190242927 \h 19
		 HYPERLINK \l "_Toc190242928" 4.16	START Output信号电气接口定义	 PAGEREF _Toc190242928 \h 20
		 HYPERLINK \l "_Toc190242929" 4.17	APU启动电源控制器（小电流）电气接口定义	 PAGEREF _Toc190242929 \h 20
		 HYPERLINK \l "_Toc190242930" 4.18	下电指令（FADEC Power-Off Command）电气接口定义	 PAGEREF _Toc190242930 \h 21
		 HYPERLINK \l "_Toc190242931" 4.19	气源控制板电气接口定义	 PAGEREF _Toc190242931 \h 21
		 HYPERLINK \l "_Toc190242932" 4.20	APU发电机控制器（APU Generator Control Unit,AGCU）电气接口定义	 PAGEREF _Toc190242932 \h 21
		 HYPERLINK \l "_Toc190242933" 4.21	APU风门电气接口	 PAGEREF _Toc190242933 \h 22
		 HYPERLINK \l "_Toc190242934" 5	航电接口规定	 PAGEREF _Toc190242934 \h 24
		 HYPERLINK \l "_Toc190242935" 6	电源接口规定	 PAGEREF _Toc190242935 \h 24
		 HYPERLINK \l "_Toc190242936" 6.1	FADEC供电品质要求	 PAGEREF _Toc190242936 \h 24
		 HYPERLINK \l "_Toc190242937" 6.2	功率消耗	 PAGEREF _Toc190242937 \h 24
		 HYPERLINK \l "_Toc190242938" 7	机械接口规定	 PAGEREF _Toc190242938 \h 24
		 HYPERLINK \l "_Toc190242939" 8	FADEC接口风险描述	 PAGEREF _Toc190242939 \h 26

	TA400M辅助动力装置FADEC接口控制文件
范围
本文件规定了TA400M项目控制系统各成附件与FADEC之间的电气接口，以及FADEC与飞机的电气接口，用于FADEC及各配套产品的接口设计。
本文件适用于TA400M项目研制。
引用技术文件
下列文件对于本文件的应用是必不可少的。凡是注日期或版本的引用文件，仅该版本适用于本文件。凡是不注日期或版本的引用文件，其最新版本适用于本文件。
ECM_COMAC-SS_22-0045-00
ARJ21-700 飞机国产辅助动力装置需求

TA400M-JT-0007
TA400M 型APU 控制系统需求文档

产品概述
功能
TA400M型APU FADEC在APU 起动过程、持续工作和停车过程全程为APU提供控制、监控和保护功能，承担了APU控制系统的绝大部分控制功能，其包含的具体功能包括起动控制、停车控制、转速控制、供气控制、防喘控制、APU 保护、指示告警、故障诊断和飞机航电信号交联。
电气连接架构
TA400M型APU FADEC与下列各设备之间存在电气连接关系：飞机APU控制面板、飞机环控控制面板、飞机防火控制面板、飞机APU供油阀、APU进气风门控制器、航电系统DCU、FADEC地面维护上位机、电源系统AGCU、APU防喘阀、APU滑油温度压力传感器、APU滑油滤阻塞传感器、APU点火激励器、APU DMM、APU转速传感器、APU EGT传感器、APU滑油放气阀、APU引气伺服阀、APU ESC。飞机和FADEC之间、FADEC和APU本体之间的电气原理图如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，FADEC设备连接引脚如 REF _Ref180400764 \h  \* MERGEFORMAT 表1、 REF _Ref180400767 \h  \* MERGEFORMAT 表2、 REF _Ref180400768 \h  \* MERGEFORMAT 表3所示，其中电磁屏蔽等级定义如 REF _Ref180400777 \h  \* MERGEFORMAT 表4所示。
	false
图 SEQ 图 \* ARABIC 1 FADEC与飞机及APU本体的电气连接原理图
表 SEQ 表 \* ARABIC 1 J1连接器引脚及其余与防火墙直接相连的引脚列表
信号
FADEC引脚（J1引脚）
防火墙引脚（J0620引脚）
电磁屏蔽等级

CHASSIS RTN (FADEC) /
STARTER BITE 5 (ESC)
J1-A
J0620-W
P

排气温度传感器1（EGT 1）(-)
J1-B
J0620-F
O,S

排气温度传感器1（EGT 1）(+)
J1-C
J0620-F
O,S

DMM TEMP
J1-D
J0620-JJ
O,S

STARTER BITE 3/RS-422 TX-
J1-E
J0620-H
O,S

转速传感器1（SPEED 1）(HI，+)
J1-G
J0620-S
O,E

转速传感器1（SPEED 1）(LO，-)
J1-H
J0620-Q
O,E

DMM电源（DMM POWER）
J1-J
J0620-Z
O,E

燃油泵控制信号（FUEL CMD）(+)
J1-K
J0620-X
O,S

起动机使能（STARTER ENABLE）
J1-L
J0620-FF
E

点火激励器（EXCITER）(+)
J1-M
J0620-V
O,E

点火激励器（EXCITER）(-)
J1-N
J0620-U
O,E

防喘阀输出（ANTI-SURGE VALVE）
J1-P
J0620-L
E

排气温度传感器2（EGT 1）(-)
J1-S
J0620-G
O,S

排气温度传感器2（EGT 1）(+)
J1-T
J0620-G
O,S

滑油油压传感器（OIL SYSTEM PRESS）(+)
J1-U
J0620-C
O,S

滑油油压传感器（OIL SYSTEM PRESS）(-)
J1-V
J0620-D
O,S

滑油温度传感器（OIL TEMP）(+)
J1-W
J0620-D
O,S

滑油温度传感器（OIL TEMP）(-)
J1-X
J0620-E
O,S

RS-485 IN DMM (+)
J1-Z
J0620-PP
O,S

STARTER BITE 1/RS-422 TX+
J1-AA
J0620-J
O,S

STARTER BITE RTN
J1-BB
J0620-I
O,S

STARTER BITE 2/RS-422 RX+
J1-CC
J0620-H
O,S

点火激励器诊断信号2（EXCITER DIAG 2）
J1-DD
J0620-R
O,S

引气阀关闭回线（BLD VLV CLSD RTN）
J1-EE
J0620-BB
O,S

引气阀关闭（BLD VLV CLSD）
J1-FF
J0620-AA
O,S

STARTER BITE 4/RS-422 RX-
J1-HH
J0620-GG
O,S

转速传感器2（SPEED 2）(LO，-)
J1-A
J0620-P
O,E

转速传感器2（SPEED 2）(HI，+)
J1-B
J0620-R
O,E

滑油堵塞信号器信号输入（OIL FILTER IMPENDING BYPASS）
J1-C
J0620-C
O,E

DMM电源回线（DMM POWER RTN）
J1-D
J0620-KK
O,E

引气伺服阀指令（BLEED SERVO CMD）
J1-E
J0620-M
E

燃油泵控制信号（FUEL CMD）(-)
J1-F
J0620-Y
O,S

主燃油电磁阀控制输出（FUEL VALVE 1）(LO,-) /
滑油/燃油堵塞信号器激励回线（+28V SENSOR EXCITE RTN）
J1-G
J0620-J
O

滑油泵放气阀（OIL PUMP DE-PRIME VLV）
J1-H
J0620-M
O,E

滑油/燃油堵塞信号器激励（+28V SENSOR EXCITE）
J1-M
J0620-B
P

主燃油电磁阀控制输出（FUEL VALVE 1）(HI,+)
J1-N
J0620-N
O

滑油温度压力传感器激励（+10V SENSOR EXCITE RTN）
J1-P
J0620-X
O,E

滑油温度压力传感器激励（+10V SENSOR EXCITE）
J1-Q
J0620-W
O,E

预燃油电磁阀控制输出（FUEL VALVE 2）(HI,+)
J1-R
J0620-E
O

预燃油电磁阀控制输出（FUEL VALVE 2）(LO,-)
J1-S
J0620-B
O

RS-485 IN DMM (-)
J1-T
J0620-LL
S

起动机转速控制（STARTER SPEED CTRL）(+)
J1-U
J0620-P
O,E

起动机转速控制（STARTER SPEED CTRL）(-)
J1-V
J0620-N
O,E

点火激励器诊断信号1（EXCITER DIAG 1）
J1-W
J0620-S
O,S

STARTER TAPPED CMD
J1-Y
J0620-K
E

滑油泵放气阀回线（OIL PUMP DE-PRIME VLV RTN）/
引气伺服阀指令回线（BLEED SERVO CMD RTN）/
防喘阀输出回线（ANTI-SURGE VALVE RTN）
J1-X
J0620-K
O

TAPPED REQUEST
J2-B
J0620-HH
E

表 SEQ 表 \* ARABIC 2 J2连接器引脚表
FADEC引脚（J2引脚）
信号
信号类型
电磁屏蔽等级

J2-B
TAPPED REQUEST
离散输入
E

J2-C
引气请求
离散输入
E

J2-D
风门位置状态A
离散输入
S

J2-E
停车指令
离散输入
E

J2-F
+28V直流电源
电源输入
P

J2-G
风门位置指令A
离散输出
E

J2-H
风门位置指令B
离散输出
E

J2-J
429总线输入（+）
429总线信号
O,S

J2-K
429总线输出（+）
429总线信号
O,S

J2-L
429总线输出（-）
429总线信号
O,S

J2-N
起动状态输出信号
离散输出
E

J2-R
RTL ELECTRICAL
离散输出
E

J2-U
风门位置状态C
离散输入
S

J2-V
风门位置状态B
离散输入
S

J2-X
起动指令
离散输入
E

J2-Y
+28V直流电源回线
电源输入回线
P

J2-Z
风门位置指令C
离散输出
E

J2-A
429总线输入（-）
429总线信号
O,S

J2-C
+28V直流电源
电源输入
P

J2-E
未使用
离散输出
E

J2-G
紧急停车指令
离散输入
E

J2-H
掉电输出指令
离散输出
E

J2-J
+28V直流电源回线
电源输入回线
P

表 SEQ 表 \* ARABIC 3 J3连接器引脚表
FADEC引脚（J3引脚）
信号
信号类型
电磁屏蔽等级

J3-1
RS-485总线（+）
RS-485总线
O,S

J3-2
RS-485总线（-）
RS-485总线
O,S

J3-3
加载使能信号1
离散信号
O,S

J3-4
加载使能信号2
离散信号
O,S

表 SEQ 表 \* ARABIC 4 EMC分类表
电磁屏蔽等级
说明

离散
小电流直流离散信号（含DI-1、DI-2、DO-1、DO-2，详细说明见表6）

E
辐射线缆（Emissive Wires）

O
屏蔽网/屏蔽层（Overbraided Harness / Shielding）

P
配电线缆（Power Distribution Wires）

S
电磁敏感线缆（Susceptible Wires）

电气接口规定
燃油电磁阀电气接口
主燃油截止阀主要电气指标
主燃油截止阀控制类型：常闭式；
电压：额定电压28V，最低工作电压18V，最高工作电压30V；
额定功率：≯30W；
耐压：≥500VAC；
正常工作条件下绝缘电阻：≥50MΩ；
接触体电流：≮2A，响应时间≯30ms；
主燃油截止阀电气接线
主燃油截止阀接线图如 REF _Ref176764957 \h  \* MERGEFORMAT 图2所示。

图 SEQ 图 \* ARABIC 2 主燃油截止阀接线图
主燃油截止阀接线表如 REF _Ref176764997 \h  \* MERGEFORMAT 表5。
表 SEQ 表 \* ARABIC 5 主燃油截止阀接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
主燃油截止阀正端
FADEC输出
J1-N/J0620-N
J599/20MKA98PNHC1-S
（117厂）
A
20#

2
主燃油截止阀负端
FADEC输出
J1-G/J0620-J

B
20#

3
屏蔽地

C
20#

注：插头J599/26MKA98SNC1-S，尾附J1784/38-09MS。
主燃油截止阀信号特征如 REF _Ref176765040 \h  \* MERGEFORMAT 表6。
表 SEQ 表 \* ARABIC 6 燃油截止阀信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
主燃油截止阀
开关量
开/关
28V/0V

预燃油截止阀主要电气指标
涡轮动力组件燃油截止阀A控制类型：常闭式；
电压：额定电压28V，最低工作电压18V，最高工作电压30V；
额定功率：≯30W；
耐压：≥500VAC；
正常工作条件下绝缘电阻：≥100MΩ；
接触体电流：≮2A，响应时间≯10ms；
预燃油截止阀电气接线

图 SEQ 图 \* ARABIC 3 接线原理图
预燃油截止阀电连接器型号见 REF _Ref176765101 \h  \* MERGEFORMAT 表7。
表 SEQ 表 \* ARABIC 7 预燃油截止阀电连接器型号表
序号
名称
型号
备注

1
插座
J599/20MKA98PEHC1-S
117厂

2
插头
J599/26MKA98SEC1-S
117厂

3
尾部附件
J1784/38-09MS
117厂

预燃油截止阀电插座J599/20MKA98PEHC1-S电气接口说明见 REF _Ref181019155 \h  \* MERGEFORMAT 表8，插头的电气接口与插座一致。
预燃油截止阀信号特征如 REF _Ref176765040 \h  \* MERGEFORMAT 表6所示。
表 SEQ 表 \* ARABIC 8 预燃油截止阀电气接口说明
电气连接
信号定义
信号传输方向
接插件引脚号
对应连接器引脚号

供电+
预燃油截止阀正端
FADEC输出
1针（A）
J1-R/J0620-E

供电-
预燃油截止阀负端
FADEC输出
2针（B）
J1-S/J0620-B

屏蔽
屏蔽地

3针（C）

滑油温度压力传感器电气接口
滑油温度压力传感器主要电气指标
测量范围：(0～1.5)MPa（绝对压力）；
测温传感器类型：Pt1000；
额定电压：直流+10V±0.03V；
传感器信号特性：（0～1.5）MPa（绝对压力）线性对应直流信号（10～50）±0.45mV；
测量精度：常温测量误差不大于±0.5%F.S（23℃±2℃）。
滑油温度压力传感器接线
滑油温度压力传感器接线图如 REF _Ref176765249 \h  \* MERGEFORMAT 图4所示。

图 SEQ 图 \* ARABIC 4 滑油温度压力传感器接线图
滑油温度压力传感器接线表如 REF _Ref176765291 \h  \* MERGEFORMAT 表9。
表 SEQ 表 \* ARABIC 9 滑油温度压力传感器接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
滑油压力信号输出正端
输入FADEC
J1-U/J0620-C
J599/25MTAA35ZBC1qb-S
1
22D

2
滑油压力信号输出负端
输入FADEC
J1-V/J0620-D

2
22D

3
滑油温度压力传感器激励正端
FADEC输出
J1-Q/J0620-W

3
22D

4
滑油温度压力传感器激励负端
FADEC输出
J1-P/J0620-X

4
22D

5
Pt1000信号输出
输入FADEC
J1-W/J0620-D

5
22D

6
Pt1000信号输出
输入FADEC
J1-X/J0620-E

6
22D

注：插头J599/26MTAA35KBC1qb-S，尾附J1784/39-09MTA。
滑油温度压力传感器信号特征如 REF _Ref176765322 \h  \* MERGEFORMAT 表10。
表 SEQ 表 \* ARABIC 10 滑油温度压力传感器信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

压力信号
模拟量
10～50mV
0～1.5MPa

温度信号
电阻值
Pt1000(铂电阻)
-55～300℃

滑油温度压力传感器设计值
4.4.1.1温度设计值
温度-200°C≤t＜0°C时，Rt=R0[1+At+Bt²+C(t-100)t³]
温度-0°C≤t≤850°C时，Rt=R0(1+At+Bt²)
Rt是温度为t时铂热电阻的电阻值，单位Ω；
t为温度，单位°C；
R0是温度为0°C时铂热电阻的电阻值，单位Ω，默认值1000Ω；
A、B、C为分度常数。
A=0.0039083；B=-0.0000005775；C=-0.000000000004183
4.4.1.2 压力设计值
表 SEQ 表 \* ARABIC 11 压力设计值
	滑油压力（MPa）
	0.0000
	0.1875
	0.3750
	0.5625
	0.7500
	0.9375
	1.1250
	1.3125
	1.5000

	电压（mV）
	10
	15
	20
	25
	30
	35
	40
	45
	50

排气温度_1传感器电气接口
排气温度_1传感器主要电气指标
传感器类型：K型热电偶；
测量范围：-55～1000℃；
时间常数：气流速度在0.2Ma时，试验温度从常温（20℃）到900℃，时间常数小于等于3.5s，工作电流：不大于5mA；
绝缘电阻：在电压为（250±10）VDC下，测量的中心导体与外部编织层之间的绝缘电阻应≥20MΩ；
排气温度_1传感器接线
排气温度_1传感器接线图如 REF _Ref176765359 \h  \* MERGEFORMAT 图5所示。

图 SEQ 图 \* ARABIC 5 排气温度_1传感器接线图
排气温度_1传感器接线表如 REF _Ref176765401 \h  \* MERGEFORMAT 表12。
表 SEQ 表 \* ARABIC 12 排气温度_1传感器接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
排气温度_1传感器正端
输入FADEC
J1-C/J0620-F
J599/20MKA03PEC1R1-S
A
20#

2
排气温度_1传感器负端
输入FADEC
J1-B/J0620-F

B
20#

3
屏蔽地

C
20#

注：插头J599/26MKA03SEC1R1-S，尾附J1784/38-09MS。
排气温度_1传感器信号特征如 REF _Ref176765435 \h  \* MERGEFORMAT 表13。
表 SEQ 表 \* ARABIC 13 排气温度_1传感器信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
排气温度_1信号
模拟量
-2～41mV
-55～1000℃

排气温度传感器设计值
表 SEQ 表 \* ARABIC 14 排气温度传感器设计值
排气温度（°C）
-55
0
300
400
500
600
700
800
1000

热电势（mV）
-2.067
0.000
12.209
16.397
20.644
24.905
29.129
33.275
41.276

排气温度_2传感器电气接口
排气温度_2传感器主要电气指标
传感器类型：K型热电偶；
测量范围：-55～1000℃；
时间常数：气流速度在0.2Ma时，试验温度从常温到900°C，时间常数小于等于3.5s，工作电流：不大于5mA；
绝缘电阻：在电压为（250±10）VDC下，测量的中心导体与外部编织层之间的绝缘电阻应≥20MΩ；
排气温度_2传感器接线
排气温度_2传感器接线图如 REF _Ref176765851 \h  \* MERGEFORMAT 图6所示。

图 SEQ 图 \* ARABIC 6 排气温度_2传感器接线图
排气温度_2传感器接线表如 REF _Ref176765509 \h  \* MERGEFORMAT 表15。
表 SEQ 表 \* ARABIC 15 排气温度_2传感器接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
排气温度_2传感器正端
输入FADEC
J1-T/J0620-G
J599/20MKA03PDC1R1-S
A
20#

2
排气温度_2传感器负端
输入FADEC
J1-S/J0620-G

B
20#

3
屏蔽地

C
20#

注：插头J599/26MKA03SDC1R1-S，尾附J1784/38-09MS。
排气温度_2传感器信号特征如 REF _Ref176765538 \h  \* MERGEFORMAT 表16。
表 SEQ 表 \* ARABIC 16 排气温度_1传感器信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
排气温度_2信号
模拟量
-2～41mV
-55～1000℃

转速_1传感器电气接口
转速_1传感器主要电气指标
测量范围：（0～50000）r/min（0～20000Hz），在该范围内传感器能正常工作，
音轮参数：材料40CrNiMoA，齿数24；
输出特性：测试端与音轮间隙为1.0mm±0.1mm时,输出波形为正弦波，
当频率f=600Hz，输出电压峰值不小于0.4V；
当频率f=12800Hz，输出电压峰值不大于20V；
传感器输出信号波形具有唯一性，即两组转速信号正周期上升沿波形应保持单调上升。正负周期一致，在正半周期不出现影响测量的凸台。
转速_1传感器接线
转速_1传感器接线图如 REF _Ref176765878 \h  \* MERGEFORMAT 图7所示。

图 SEQ 图 \* ARABIC 7 转速_1传感器接线图
转速_1传感器接线表如 REF _Ref176765563 \h  \* MERGEFORMAT 表17。
表 SEQ 表 \* ARABIC 17 转速_1传感器接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
转速_1信号
输入FADEC
J1-G/J0620-S
J599/25MYA03PBC1-S
A
20#

2
转速_1信号
输入FADEC
J1-H/J0620-Q

B
20#

3
屏蔽地

C
20#

注：插头J599/26MKA03SBC1-S，尾附J1784/38-09MS。
转速_1传感器信号特征如 REF _Ref176765585 \h  \* MERGEFORMAT 表18。
表 SEQ 表 \* ARABIC 18 转速_1传感器信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
转速_1信号
频率量
0～20000Hz
0～50000r/min

转速传感器设计值
表 SEQ 表 \* ARABIC 19 转速传感器设计值
	转速（r/min）
	0
	6250
	12500
	18750
	25000
	31250
	37500
	43750
	50000

	频率（Hz）
	0
	2500
	5000
	7500
	10000
	12500
	15000
	17500
	20000

转速_2传感器电气接口
转速_2传感器主要电气指标
测量范围：（0～50000）r/min（0～20000Hz），在该范围内传感器能正常工作，
音轮参数：材料40CrNiMoA，齿数24；
输出特性：测试端与音轮间隙为1.0mm±0.1mm时,输出波形为正弦波，
当频率f=600Hz，输出电压峰值不小于0.4V；
当频率f=12800Hz，输出电 压峰值不大于20V；
传感器输出信号波形具有唯一性，即两组转速信号正周期上升沿波形应保持单调上升。正负周期一致，在正半周期不出现影响测量的凸台。
转速_2传感器接线
转速_2传感器接线图如 REF _Ref176765898 \h  \* MERGEFORMAT 图8所示。

图 SEQ 图 \* ARABIC 8 转速_2传感器接线图
转速_2传感器接线表如 REF _Ref176765629 \h  \* MERGEFORMAT 表20。
表 SEQ 表 \* ARABIC 20 转速_2传感器接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
转速_2信号
输入FADEC
J1-B/J0620-R
J599/25MYA03PAC1-S
A
20#

2
转速_2信号
输入FADEC
J1-A/J0620-P

B
20#

3
屏蔽地

C
20#

注：插头J599/26MKA03SAC1-S，尾附J1784/38-09MS。
转速_2传感器信号特征如 REF _Ref176765650 \h  \* MERGEFORMAT 表21。
表 SEQ 表 \* ARABIC 21 转速_2传感器信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
转速_2信号
频率量
0～20000Hz
0～50000r/min

点火系统
供电接口
供电电压：额定28VDC，范围18V～32VDC；
平均供电电流：不大于5A
供电接线
点火装置接线图如 REF _Ref176765981 \h  \* MERGEFORMAT 图9所示。

图 SEQ 图 \* ARABIC 9 点火装置接线图（TBD）
点火装置端子接线表如 REF _Ref176765673 \h  \* MERGEFORMAT 表22。
表 SEQ 表 \* ARABIC 22 点火装置供电端子接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径
说明

1
电源正
FADEC输出
J1-M/J0620-V
TBD
TBD
20#

2
电源负
FADEC输出
J1-N/J0620-U

TBD
20#

4
点火激励器诊断信号1
输入FADEC
J1-W/J0620-S

TBD
20#
地/开信号，其中输出地时对应点火电嘴1开路故障。

5
点火激励器诊断信号2
输入FADEC
J1-DD/J0620-R

TBD
20#
地/开信号，其中输出地时对应点火电嘴2开路故障。

点火装置性能指标
输出电压：≮2.7KV ；
储存能量：单路储能不小于3J；总储能不小于6J(暂定)
频率：不低于28VDC情况下不小于4Hz，大于18VDC至28VDC区间时不小于3Hz，18VDC时不小于2.5Hz (暂定)
点火电嘴性能指标
最小放电电压
标准气压下，最小放电电压不大于1500V。
火花能量
单个火花能量：不小于0.7J。(暂定)
点火电缆性能指标
线路电阻
中心导体电路:≤50mΩ;
外部编织层电路：≤50mΩ;
绝缘电阻
在电压为500±25VDC下，测量的中心导体与外部编织层之间的绝缘电阻应≥20MΩ;
质量要求
质量：≤300g。（干燥无堵盖）<暂定>
起动滑油放气电磁阀电气接口
起动滑油放气电磁阀主要电气指标
起动滑油放气电磁阀控制类型：常闭式；
电压：额定电压28V，最低工作电压18V，最高工作电压30V；
介电强度：≥500VAC；
正常工作条件下绝缘电阻：≥50MΩ；
最大工作电流≯0.5A；
起动供电，点火成功后断电；
起动滑油放气电磁阀接线
接线原理图见 REF _Ref176766008 \h  \* MERGEFORMAT 图10。

图 SEQ 图 \* ARABIC 10 接线原理图
起动滑油放气电磁阀电连接器型号见 REF _Ref176765706 \h  \* MERGEFORMAT 表23。
表 SEQ 表 \* ARABIC 23 起动滑油放气电磁阀电连接器型号表
序号
名称
型号
备注

1
插座
J599/20MKA03PAHC1
117厂

2
插头
J599/26MKA03SAC1
117厂

3
尾部附件
J1784/39-09MS
117厂

起动滑油放气电磁阀电插座J599/20MKA03PAHC1电气接口说明见 REF _Ref176765730 \h  \* MERGEFORMAT 表24，插头的电气接口与插座一致。
表 SEQ 表 \* ARABIC 24 起动滑油放气电磁阀电气接口说明
电气连接
信号定义
信号传输方向
接插件引脚号
对应连接器引脚号

供电+
滑油泵放气阀正端
FADEC输出
1针（A）
J1-H/J0620-M

供电-
滑油泵放气阀负端
FADEC输出
2针（B）
J1-X/J0620-K

屏蔽
屏蔽地

3针（C）

防喘阀电气接口
防喘阀主要电气指标
接地电阻：不大于0.025Ω；
防喘阀控制类型：常开式；
电压：额定电压28V，最低工作电压18V，最高工作电压30V；
额定功率：≯30W；（暂定）
耐压：≥500VAC；
正常工作条件下绝缘电阻：≥50MΩ；
接触体电流：≮2A，响应时间≯30ms；
防喘阀接线
防喘阀接线图如 REF _Ref176766031 \h  \* MERGEFORMAT 图11所示。

图 SEQ 图 \* ARABIC 11 防喘阀接线图
防喘阀接线表如 REF _Ref176765756 \h  \* MERGEFORMAT 表25。
表 SEQ 表 \* ARABIC 25 防喘阀接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
防喘阀正端
FADEC输出
J1-P/J0620-L
J599/20MKA03PNHC1-S（117厂）
A
20#

2
防喘阀负端
FADEC输出
J1-G/J0620-J

B
20#

3
屏蔽地

C
20#

注：插头J599/26MKA03SNC1-S，尾附J1784/38-09MS。
防喘阀信号特征如 REF _Ref176765779 \h  \* MERGEFORMAT 表26。
表 SEQ 表 \* ARABIC 26 防喘阀信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
防喘阀
开关量
开/关
28V/0V

滑油压差传感器电气接口
滑油压差传感器主要电气指标
电压：额定电压28V，最低工作电压18V，最高工作电压30V；
介电强度：≥500VAC；
正常工作条件下绝缘电阻：≥50MΩ；
触点通断（电流）能力：≥2A（27V±3V）DC
功率：≯5W；
滑油压差传感器接线
电连接器插头型号：J599/26KA98SEC1；
电连接器插座型号：J599/20KA98PE-HC1；
尾附件型号：J1784/38-09S。
滑油压差传感器接线原理图见 REF _Ref176766074 \h  \* MERGEFORMAT 图12：

图 SEQ 图 \* ARABIC 12 滑油压差传感器接线原理图
其中，P1为滤前压力，P2为滤后压力，当压差达到阈值（60±8kPa）时，报警器开关动作，发出报警信号，当压差低于阈值时，报警器开关消警。
防喘阀接线表如 REF _Ref183687914 \h  \* MERGEFORMAT 表27。
表 SEQ 表 \* ARABIC 27 滑油压差传感器接线表
序号
信号定义
信号传输方向
对应连接器引脚号
电连接器型号
孔/针
最小线径

1
滑油压差传感器公共端
FADEC输出
J1-M/J0620-B
J599/20MKA03PNHC1-S（117厂）
A
20#

2
滑油压差传感器常开端
输入FADEC
J1-C/J0620-C

B
20#

3
滑油压差传感器常闭端

C
20#

注：插头J599/26MKA03SNC1-S，尾附J1784/38-09MS。
滑油压差信号特征如 REF _Ref183687929 \h  \* MERGEFORMAT 表28。
表 SEQ 表 \* ARABIC 28 滑油压差信号特征
序号
信号名称
信号类型
信号变化范围
工作电压范围

1
滑油压差过大
开关量
开/关
28V/OPEN

	APU电子起动控制器ESC接口
FADEC与ESC之间应采用下列各硬线信号以及RS-422总线双向通信，以根据FADEC指令辅助APU的起动过程。
FADEC向ESC提供下列硬线信号：
起动机使能（STARTER ENABLE）
TAP指令（STARTER TAPPED CMD）
燃油泵控制信号（FUEL CMD）
起动机转速控制（STARTER SPEED CTRL）
ESC向FADEC提供下列硬线信号：
TAP请求（TAPPED REQUEST）
RS-422总线接口如 REF _Ref183689735 \h  \* MERGEFORMAT 表29所示。
表 SEQ 表 \* ARABIC 29  RS-422总线接口
信号名
详细说明

RX+
RS-422通信FADEC接收正

RX-
RS-422通信FADEC接收负

TX+
RS-422通信FADEC发送正

TX-
RS-422通信FADEC发送负

FADEC向ESC发送的RS-422总线数据帧应包含下列信号：
起动机使能（STARTER ENABLE）：Boolean类型
TAP指令（STARTER TAPPED CMD）：Boolean类型
燃油泵控制信号（FUEL CMD）：single类型
起动机转速控制（STARTER SPEED CTRL）：single类型
ESC向FADEC发送的RS-422总线数据帧应包含下列信号：
TAP请求（TAPPED REQUEST）：Boolean类型
ESC超温告警指示信号：Boolean类型
BSG相间短路指示信号：Boolean类型
BSG发电电压过低指示信号：Boolean类型
燃油滤堵塞指示信号：Boolean类型
燃油滤堵塞信号器故障指示信号：Boolean类型
燃油泵电机相间短路指示信号：Boolean类型
BSG超温指示信号：Boolean类型
RS-422总线通信速率应满足：波特率为115200 bps。
	APU DMM接口
APU FADEC应与独立的存储设备DMM存在接口，以根据APU FADEC指令记录必要的参数以及辅助FADEC进行初始化。
APU DMM向APU FADEC提供下列信号：
DMM温度（DMM TEMP）
APU DMM从APU FADEC接收下列信号：
DMM电源（DMM POWER/DMM POWER RTN）
APU DMM与APU FADEC间还应存在下列总线信号通路：
RS-485总线信号（RS-485 IN DMM +/-）
DMM温度（DMM TEMP）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

DMM TEMP
FADEC模拟量输入（电压）
输入FADEC
J1-D/J0620-JJ
有效温度范围：-67 - 302 °F
有效电压范围：2.18 – 4.23 VDC
有效电流范围：218 - 423 μA
精度要求：±5°F
分辨率要求：≤2°F

功能定义
DMM TEMP由DMM发送给FADEC，用于指示DMM设备温度，辅助FADEC初始化和读写DMM时确认DMM设备状态。
该信号应每隔100 +/- 20 ms更新一次。
该信号的电压与温度值的对应关系应为线性对应关系，且满足：
0 VDC对应-273 °C（-460 °F）
5 VDC对应227 °C（440 °F）
该信号应采用下列方法进行低通滤波：
Filtered DMM TEMP = 0.386 * Raw DMM TEMP + 0.614 * Filtered DMM TEMP(Last Value)
DMM电源（DMM POWER +/-）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

DMM POWER (+)
FADEC模拟量输出（电压）
FADEC输出
J1-J/J0620-Z
+15 VDC = True；Ground = False

DMM POWER (-)
FADEC模拟量输出（电压）
FADEC输出
J1-D/J0620-KK
接地

功能定义
DMM POWER由FADEC发送给DMM，用于给DMM设备提供电源，该信号为True时令DMM设备上电。
DMM RS-485总线信号（RS-485 IN DMM +/-）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

RS-485 IN DMM (+)
RS-485总线
FADEC总线通信
J1-Z/J0620-PP
具体功能定义如4.12.3.2所示。

RS-485 IN DMM (-)
RS-485总线
FADEC总线通信
J1-T/J0620-LL
具体功能定义如4.12.3.2所示。

功能定义
FADEC RS-485 链路应与 APU DMM连接，基本需求如下：
DMM初始化应在9分钟内完成；
故障存储能力在DMM初始化期间应保持有效；
在DMM初始化期间，FADEC应能够在上电后5秒内起动APU；
FADEC应能够始终与DMM和RS-485测试终端同时通信（包括在DMM初始化期间）；
	飞机引气阀电气接口
引气阀主要电气指标
电压：额定电压28V，最低工作电压18V，最高工作电压30V；
额定功率：≯40W；
介电强度：≥500VAC；
接触电阻：≯1Ω；
最大工作电流≯0.75A；
触点承受导通电流：≮2A，响应时间≯30ms；
引气阀开启过程持续时间：2-3s。
引气阀接线
引气阀电动执行机构为二位三通电磁阀，接线图如 REF _Ref181193454 \h  \* MERGEFORMAT 图14所示。

图 SEQ 图 \* ARABIC 14 引气阀接线图
引气阀接线表如 REF _Ref181193494 \h  \* MERGEFORMAT 表31。
表 SEQ 表 \* ARABIC 31 引气阀接线表
序号
信号定义
信号传输方向
对应连接器引脚
电连接器型号
孔/针
最小线径

1
引气阀正端
FADEC输出
J1-E/J0620-M
J599G/20MKA35ZBC1-S（J599G系列）（117厂）
A
20#

2
引气阀负端
FADEC输出
J1-X/J0620-K

B
20#

3
空

C
20#

4
引气阀状态
输入FADEC
J1-FF/J0620-AA
J599G/20MKA35ZAC1-S（J599G系列）（117厂）
1
20#

5
接地
输入FADEC
J1-EE/J0620-BB

2
20#

注：插头J599G/26MKA35KBC1-S，尾附J1784/38-09MS；
插头J599G/26MKA35KAC1-S，尾附J1784/39-09MS。
引气阀信号特征如 REF _Ref181193536 \h  \* MERGEFORMAT 表32。
表 SEQ 表 \* ARABIC 32 引气阀信号特征
序号
信号名称
信号类型
信号变化范围
工作范围

1
引气阀
开关量
开/关
28V/0V

2
引气阀状态
开关量
开/关
地/开

	APU控制板电气接口定义
APU控制板直接跟航电DCU、APU FADEC、APU启动电源控制器以及其他外部组件存在接口，以控制APU的运行。
APU控制板提供下列信号：
APU主开关ON
APU主开关OFF
APU主开关启动
APU应急停机开关/按钮
APU控制板也接收下列离散信号：
来自LDU的“RTL ELECTRICAL”指示灯信号，表明APU准备加载。
来自LDU的“Emergency Stop On”指示灯信号。
APU 主开关ON（MASTER SW ON）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

MASTER SW ON
DI-2(定义见表29)
控制FADEC上电
无
+28V = True；Open = False

功能定义
APU主开关ON信号与“APU启动电源控制器”（ REF _Ref180415265 \h  \* MERGEFORMAT 图1中“APU启动电源控制器(小电流)”）存在直接接口关系，负责激活APU FADEC电源控制继电器从而给APU FADEC提供+28VDC供电电源。
APU主开关OFF（MASTER SW OFF, STOP）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

MASTER SW OFF (STOP)
DI-2(定义见表29)
输入FADEC
J2-E
+28V = True；Open = False

功能定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，APU主开关OFF信号与航电DCU和APU FADEC存在接口，负责给APU FADEC提供停止信号。
APU启动（START）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

START
DI-2(定义见表29)
输入FADEC
J2-X
+28V = True；Open = False

功能定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，APU启动信号与航电DCU和APU FADEC存在接口，负责给APU FADEC提供启动信号。
应急停止开关（Emergency Stop）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

Emergency Stop
DI-1(定义见表29)
输入FADEC
J2-G
Ground = True；Open = False

功能定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，应急停止开关与APU FADEC、APU启动电源控制器、APU燃油切断阀以及航电DCU之间都存在接口，负责给APU FADEC提供应急停车信号。
	APU启动电源控制器（大电流）电气接口定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，APU启动电源控制器（APU Start Power Controller, ASPC）大电流部件在APU启动过程中给APU ESC供电。包括APU启动电源接触器1、APU启动电源接触器2、APU启动应急终止继电器、APU启动电源控制继电器。
APU启动电源接触器
接触器1和2并排分布（如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示）参数如下：
如果START OUTPUT = TRUE并且Emergency Stop = FALSE，那么接触器1和2应在1s内激活以通过电池总线“APU Battery Direct”给APU ESC供电。
如果START OUTPUT = FALSE，APU启动电源接触器1和2应在1s内断开给APU ESC的供电电源。
基本参数如下：
额定电流：400A@22.4VDC；
关断状态漏电流：无；
响应时间：至接通状态＜1.0s；至关断状态＜1.0s。
APU启动应急终止继电器
APU启动应急终止继电器参数如下：
被触发时，APU启动应急终止继电器应在0.2s内断开从电源“Left DC Essential Bus”提供给APU启动电源接触器的电流。
取消触发时，APU启动应急终止继电器应在断开开关前保持至少0.2s的时间。
基本参数如下：
额定电流：2A@28VDC；
关断状态漏电流：无；
响应时间：至接通状态＜0.2s；至关断状态＜0.2s。
APU启动电源控制继电器
APU启动电源控制继电器参数如下：
取消触发时（当START Output = FALSE，如4.2.4节所示），APU启动电源控制继电器应在0.2s内释放瞬态开关以切断提供给APU启动电源接触器的电流。
被触发时（当START Output = TRUE，如4.2.4节所示），APU启动电源控制继电器应在0.2s内闭合瞬态开关以提供电流给APU启动电源接触器。
基本参数如下：
额定电流：2A@28VDC；
关断状态漏电流：无；
响应时间：至接通状态＜0.2s；至关断状态＜0.2s。
	START Output信号电气接口定义
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

START Output
DO-1(定义见表29)
FADEC输出
J2-N
+28V = True
Open = False

功能定义
来自APU FADEC的离散信号START Output直接与ASPC大电流部件中的APU启动电源继电器存在接口。
	APU启动电源控制器（小电流）电气接口定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，ASPC小电流部件在APU工作过程中给APU FADEC供电，并给APU燃油切断阀接口提供电源。包括APU FADEC电源控制继电器（瞬态继电器）、一个切断控制继电器（APU FADEC分离电源控制继电器）、以及两个二极管。
APU FADEC电源控制继电器
APU FADEC电源控制继电器（如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示）参数如下：
被触发时（通过主开关信号），APU FADEC电源控制继电器应在0.2s内闭合瞬态开关给APU FADEC供电（通过主蓄电池直接供电电源）。
取消触发时，APU FADEC电源控制继电器应在断开开关前保持至少1.2s的时间。
基本参数如下：
额定电流：15A@28VDC；
关断状态漏电流：无；
响应时间：至接通状态＜0.2s；至关断状态=1+0.2s。
APU FADEC分离电源控制继电器
APU FADEC分离电源控制继电器（如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示）参数如下：
被触发时（通过FADEC Power-Off Command = True，），APU FADEC分离电源控制继电器应在0.2s内断开提供给APU FADEC电源控制继电器的电源。该情况下，如果主开关不在ON位，那么APU FADEC电源控制继电器将取消激活，并断开FADEC的+28VDC电源。
取消触发时（通过FADEC Power-Off Command = False），APU FADEC分离电源控制继电器应在0.2s内释放瞬态开关。
继电器线圈至少应该有120欧姆的电阻。
基本参数如下：
额定电流：2A@28VDC；
关断状态漏电流：无；
响应时间：至接通状态＜0.2s；至关断状态＜0.2s。
	下电指令（FADEC Power-Off Command）电气接口定义
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

Power Off Command
DO-2(定义见表29)
FADEC输出
J2-H
Open = False；Ground = True

功能定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，通过ASPC继电器的飞机主蓄电池直接电源应在主开关变为ON时给APU FADEC提供直流电。给APU FADEC的供电应保持至接收到APU运行结束后来自APU FADEC的下电指令。
	气源控制板电气接口定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，气源控制板与AMS和APU FADEC存在接口。气源控制板应提供一个开关用于发送离散信号“APU Bleed Air Request”给AMS和APU FADEC。
APU引气需求（APU BLEED AIR REQUEST）
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

APU BLEED AIR REQUEST
DI-2(定义见表29)
输入FADEC
J2-C
Open = False；+28VDC = True

功能定义
为APU FADEC与AMS提供引气请求信号。
	APU发电机控制器（APU Generator Control Unit,AGCU）电气接口定义
如 REF _Ref180415265 \h  \* MERGEFORMAT 图1所示，AGCU与APU FADEC存在接口。APU FADEC应给AGCU提供“RTL Electrical”离散信号。
RTL Electrical信号
信号定义
信号名
信号类别
信号传输方向
对应连接器引脚号
说明

RTL ELECTRICAL
DO-1
FADEC输出
J2-R
Open = False；+28VDC = True

功能定义
APU FADEC为AGCU提供“RTL ELECTRICAL”信号，表明APU目前已准备好连接负载。
	APU风门电气接口
APU FADEC应与APU进气风门存在电气接口，以根据APU FADEC的指令开启或关闭风门，指示风门当前的开启或关闭状态，并反馈风门的BIT结果。
APU进气风门作动器控制器与APU FADEC之间的接口信号为：
由APU FADEC发给风门作动器控制器的信号为Door Command A，Door Command B，Door Command C；
由风门作动器控制器发给APU FADEC的信号为Door Position Status A，Door Position Status B，Door Position Status C.
门命令信号（Door Command）
表 SEQ 表 \* ARABIC 33  Door Command信号定义
信号名称
信号类型
信号传输方向
对应连接器引脚号
定义

DOOR COMMAND A
灌电流
FADEC输出
J2-G
开路 = False; 接地 = True

DOOR COMMAND B
灌电流
FADEC输出
J2-H
开路 = False; 接地 = True

DOOR COMMAND C
灌电流
FADEC输出
J2-Z
开路 = False; 接地 = True

当灌电流开启时，电压应小于1VDC@50mA（接地）；
当灌电流关闭时，电阻应大于100千欧（开路）。
控制器应限制到FADEC的电流小于300mA。
门命令信号（Door Command）运行状态定义
表 SEQ 表 \* ARABIC 34  Door Command逻辑定义
命令
A
B
C

“未定义的命令”或者“APU FADEC断电”
0
0
0

风门关闭位置（0°）指令
0
0
1

风门停止运动指令
0
1
0

无效指令
0
1
1

无效指令
1
0
0

风门开启位置（40°CCW）
即作动器开启位置（118°CCW）指令
1
0
1

无效指令
1
1
0

环绕式测试
1
1
1

0=False，1=True。
门状态信号（Door Position Status）
表 SEQ 表 \* ARABIC 35  Door Position Status信号定义
信号名称
信号类型
信号传输方向
对应连接器引脚号
定义

DOOR POSITION STATUS A
灌电流（详细参数见4.21.1）
输入FADEC
J2-D
开路 = False; +28 VDC = True

DOOR POSITION STATUS B
灌电流（详细参数见4.21.1）
输入FADEC
J2-V
开路 = False; +28 VDC = True

DOOR POSITION STATUS C
灌电流（详细参数见4.21.1）
输入FADEC
J2-U
开路 = False; +28 VDC = True

门状态信号（Door Position Status）运行状态定义
表 SEQ 表 \* ARABIC 36  Door Position Status逻辑定义
状态
Status A
Status B
Status C

控制器不可用
0
0
0

门正在开
门通过报告位：当风门通过报告位8度时，这时状态输出A、B和C应该在2s的时间内只转变一次[1s是（001），1s是（111）]
0
0
1

门全开
0
1
0

门手动销在开位：当控制器接收到APU FADEC以下3个指令其中之一：（011）,（100）,（110），3s内从当前门状态转变为（011），1s为当前门状态，2s为（011）
0
1
1

门正在关
2. 门通过报告位：当风门通过报告位30度时，这时状态输出A、B和C应该在2s的时间内只转变一次[1s是（100），1s是（111）]
1
0
0

门在关位
1
0
1

门没移动
1
1
0

控制器热故障：当前门的位置代码和代码（111）会交替转换在状态栏持续2s [1s是当前位置代码，1s是（111）]，然后持续这状态60s
1
1
1

握手测试
握手测试主要是通过命令指令和位置状态指令结合起来测试电子控制器和FADEC之间的连接性。
握手测试时长大概持续1000msec；
进入握手测试前FADEC运行模式从未通电到watch state（对应后面表第三行）；
随后APU FADEC给电子控制器发送（111）命令信号持续时间为120msec±20msec；
电子控制器只要接收到（111）命令信号，且（111）命令信号时间达到100msec的时候，PLD（Programmable Logic Device）会使电子控制器进入握手测试；
在进入握手测试后，APU FADEC会发出一连串命令信号给电子控制器，这些命令信号为（001），（011），（110），（101），（010），（100）。每个命令信号持续时间为120msec±20msec按照顺序依次发送且不重复；
最后，APU FADEC会发送（000）命令信号给风门作动器控制器，时间为120msec±20msec，用于结束握手测试；
退出握手测试后，APU FADEC会发出门命令（010）。
注意：
在上述第 REF _Ref185768981 \r \h  \* MERGEFORMAT 5)  条的时候，在每条信号转变的过程中，电子控制器会检测命令信号是否在规定的时间内（60msec±20msec）转变完成，如果超过上述时间，会被记为一次“错误搭配”，如果在握手测试中累计了4次“错误搭配”，APU FADEC会发出“Wrap_Around_Test_Sequence”。
退出握手测试进入正常模式有两种方式，第一种为上述第 REF _Ref185769001 \r \h  \* MERGEFORMAT 6)  条描述的情况，即风门作动器控制器检测到命令信号（000）长达100msec；第二种为电子控制器的内部计时器检测到进入握手测试时间过1s。两种情况PLD都会立即终止握手测试开始运行正常模式。
航电接口规定
参见《ARJ21-700飞机TA400M APU系统与航电系统间的接口控制文件》。
电源接口规定
	FADEC供电品质要求
给FADEC供电的电源其品质应符合FADEC设备级需求中DO-160G第16、17章的相关要求。
	功率消耗
在RTL状态时，FADEC的最大功耗应≤5W；而在APU起动过程中，FADEC的最大功耗应≤15W。
机械接口规定
FADEC接口如 REF _Ref180416706 \h  \* MERGEFORMAT 图15所示，FADEC（尚实）通过FADEC支架（商飞）与机体结构连接，其接口尺寸如 REF _Ref180416917 \h  \* MERGEFORMAT 图16、 REF _Ref180416919 \h  \* MERGEFORMAT 图17所示，其与FADEC支架连接的紧固件（商飞）信息如 REF _Ref180416969 \h  \* MERGEFORMAT 图18所示。

图 SEQ 图 \* ARABIC 15  FADEC设备机械接口

图 SEQ 图 \* ARABIC 16  FADEC接口尺寸1

图 SEQ 图 \* ARABIC 17  FADEC接口尺寸2

图 SEQ 图 \* ARABIC 18  FADEC接口紧固件
FADEC接口风险描述
风险点：由于ESC设计方案现阶段尚未确定，后续存在为满足需求更改ESC方案的可能，进而导致ESC与FADEC之间的接口发生如下更改：
ESC向FADEC发送的RS-422总线数据帧可能增加ESC维护信息；
ESC和FADEC之间的RS-422总线信号可能调整为ESC向FADEC提供的“起动机BITE1~4（燃油滤堵塞信号器 1~4）”硬线信号。
风险应对措施：
尽快完成ESC方案设计，并完成需求符合性确认；
协调外部资源以满足 REF _Ref188536943 \r \h  \* MERGEFORMAT 4.11中的接口要求；
FADEC需按上述可能发生的更改采取兼容设计。
55880180975


========== DOCX: E:\01_FADEC\04_FADEC_Test\环境报告\APU FADEC软件测试与联调环境配置指南.docx ==========
mtime=2026-11-17 16:00 size=124.4KB

受控文档编号：C4961002-PZ-STE-02
版 次：V2.0 / 2026-11-17
密 级：内部受控
APU FADEC 软件测试与联调环境配置指南
1 概述
1.1 编写目的
本文件旨在向总体审定单位及甲方提供一套系统化、清晰明确的 APU FADEC（辅助动力装置全权限数字式电子控制器）软件测试与联调环境配置指南。本文重点阐述该测试环境由哪些核心节点组成、各节点如何协同工作、软硬件接口如何搭建与连接、日常测试如何操作使用，以及最终达到何种验证目的。通过本报告，审查人员与工程技术团队能够全面了解测试环境的配置原理与实施方案，确保后续各项测试活动具备高度的可复现性与受控性。
1.2 适用范围
本指南适用于 APU FADEC 软件在实验室阶段开展的软硬件闭环联调测试、动力学模型在环仿真测试以及机载航电协同控制验证。指南所涵盖的环境节点包括：PC 端测试上位机、TMS320F28335 模型仿真开发板、FADEC 控制器硬件设备，以及提供整机交联环境的航电测试台架。
2 规范性引用文件
下列文件对于本文件的应用是必不可少的。凡是注日期的引用文件，仅注日期的版本适用于本文件；凡是不注日期的引用文件，其最新版本适用于本文件。
表 1 引用文件
序号
文件编号
名称
编制/审定来源

1
DO-178C
机载系统和设备合格审定中的软件考虑
RTCA / EUROCAE

2
C4961002-BZ-SCS-01
APU FADEC软件编码标准（C语言）
研制单位受控规范

3
C4961002-JH-SCMP-01
APU FADEC软件配置管理计划
研制单位受控规范

4
C4961002-JH-SDP-01
APU FADEC软件开发计划
研制单位受控规范

5
C4961002-JH-SVP-01
APU FADEC软件验证计划
研制单位受控规范

6
FADEC-ICD-20250821
FADEC控制器外部接口控制文件（ICD）
航电与系统接口规范

7
ARINC 429
数字信息传输系统规范（Mark 33 DITS）
Airlines Electronic Engineering Committee

3 术语和缩略语
本文档使用以下术语及缩略语：
表 2 术语与缩略语表
缩略语
英文全称
中文全称 / 术语解释

APU
Auxiliary Power Unit
辅助动力装置（飞机关键辅助动力系统）

FADEC
Full Authority Digital Electronic Controller
全权限数字式电子控制器（发动机控制机脑）

DSP
Digital Signal Processor
数字信号微处理器（本文特指 TI TMS320F28335）

A429
ARINC 429
机载航空电子串行数据总线标准

J2
Avionics Interface Connector 2
FADEC 与机载航电系统交联的专用航空插头接口

ESC
Electronic Starter Controller
起动发电机控制器

HIL
Hardware-in-the-Loop
硬件在环仿真测试

4 系统与测试方案概述
4.1 系统整体组成架构
APU FADEC 软件测试与联调环境构建了一套自顶向下的完整机载级闭环验证链条。系统自上而下由四大核心节点级联而成：PC 端测试上位机、28335 模型仿真开发板、FADEC 控制器设备，以及航电测试台架。系统的整体物理连接关系与信号流向如下图所示：

图 1 联调测试环境整体架构与信号流向拓扑图
4.2 环境搭建与配置概述
整个测试环境的搭建与物理连线清晰直观，各节点的配置与层级分工如下：
1）顶层控制与监控端（上位机）：由普通 PC 计算机运行自主编写的监控软件，通过标准串口与 28335 开发板相连，负责下发测试工况激励、注入故障并实时接收 FADEC 运行反馈数据。
2）被控对象仿真端（28335 开发板）：采用一块 TI TMS320F28335 嵌入式开发板，运行自主编写的发动机、进气风门及起动发电机动态模型，向上对接上位机接收激励，向下通过专用控制串口与 FADEC 设备形成闭环，提供高保真的物理与电气响应。
3）核心被测控制端（FADEC 设备）：运行自主编写的 FADEC 机载控制核心软件，接收来自 28335 开发板的传感器模拟信号，执行全权限数字控制算法，并将燃油、起动等执行机构指令回传给开发板；同时通过专用的航电航空接口 J2 与航电台架连接。
4）整机交联模拟端（航电台架）：通过专用航空电缆连接 FADEC 设备的 J2 航电接口，模拟真实的驾驶舱操作面板（主电源、起动按键、应急关车等）及飞机座舱航电总线交互。
4.3 系统使用与测试流程概述
在实际开展测试时，该环境遵循标准化的四步闭环操作规程：
1）环境上电与就绪确认：依次为航电台架、FADEC 设备、28335 开发板及上位机供电，确认通信链路正常并进入就绪状态。
2）驾驶舱工况设置：测试人员在航电台架上操作面板开关（如闭合主电源、按下起动按钮），信号通过 J2 接口送入 FADEC。
3）闭环动态仿真：FADEC 接收到航电指令后驱动起动程序并调节供油，28335 开发板接收控制指令后实时步进动力学模型，并将发动机转速上升、排气温度变化、风门开度等反馈给 FADEC，形成连续的闭环控制。
4）数据监测与结果评估：上位机对闭环全过程数据进行毫秒级高精度记录与波形显示，航电台架同步显示座舱仪表参数，测试人员通过比对设计要求验证控制逻辑的正确性。
4.4 测试目的与达到的效果
通过本环境的搭建与联调，重点达到以下三大工程验证目的：
1）全状态闭环功能验证：在无需连接真实昂贵且危险的发动机台架前提下，在实验室桌面即可完整验证 FADEC 的冷态起动、点火供油加速、额定恒速运行、紧急关车等全生命周期控制逻辑。
2）机载航电协同交互验证：依托航电台架与 J2 接口，充分检验 FADEC 与真实机载总线通信协议（ARINC 429）及座舱面板硬线指令的电气与逻辑兼容性。
3）异常工况与故障处置考核：测试人员可随时通过上位机向开发板注入传感器异常（如转速突降、超温、油压漂移等），考核 FADEC 控制软件的故障检测、降级运行及安全保护能力。
5 系统组成部分及通信接口说明
本系统主要由四个组成部分构成。其中上位机监控软件、28335开发板嵌入式代码以及FADEC核心控制代码均为研制团队自主开发，航电接口J2则严格遵循成熟的既定内在机载航电通信协议。
5.1 上位机（测试监控与激励输入平台）
1）软件定位与研制方式：上位机运行于 Windows 操作系统 PC 机上，界面交互及后台通信调度软件为研制团队自主编写的应用程序，免装复杂运行库，具备轻量化、即开即用的特点。
2）核心功能与作用：上位机具备以下三项关键能力：
• 测试激励设定：允许测试人员配置试验场景参数，向下位机下发特定的工况激励指令；
• 故障注入控制：提供可视化的故障配置窗口，支持对转速、温度、压力等信号进行单路或多路物理级故障模拟与恢复；
• 实时数据监测与保存：以 50Hz 频度实时解析并显示 FADEC 运行回传参数，自动将试验全程记录保存为规范的 CSV 数据库，供后续审定分析。
3）通信接口说明：通过标准 RS232 串行电缆与开发板相连。上位机下发「激励信号」及注入控制字，同时连续接收开发板打包转发的「FADEC 输出信号」与仿真运行状态。
5.2 28335 开发板（APU 动力学仿真模型机）
1）硬件与固件研制方式：采用 TI TMS320F28335 嵌入式微控制器板卡，板端运行的固件架构、驱动交互及动力学解算引擎由团队自主编写开发。
2）核心功能与作用：开发板承担被控对象的实时物理行为模拟：
• 动力学模型实时运行：板内固化并实时运行 APU 发动机气动热力学模型、进气风门机械开度模型以及 ESC 起动发电机驱动模型，以 20ms 为基准周期高保真计算发动机转子转速、排气温度、机油温度与压力等物理量；
• 虚实传感器信号生成：将内部计算的物理模型量转换为 FADEC 可识别的传感器电气格式，替代真实的发动机机械硬件；
3）双向通信接口说明：开发板承担桥接与闭环的关键任务：
• 向上（对接上位机）：通过串口接收激励信号，回传 FADEC 输出及模型状态；
• 向下（对接 FADEC 设备）：通过专用串行接口连接，接收来自 FADEC 的燃油阀驱动、起动器使能等「FADEC 输出信号」，经过动力学解算后，将转速脉冲、温度毫伏、油压模拟量及离散状态打包作为「FADEC 输入信号」回馈给控制器，实现全闭环交互。
5.3 FADEC 设备（被测核心控制器）
1）设备定位与软件研制：FADEC 是发动机控制系统的核心控制器机脑，设备内部运行的机载控制律、故障诊断与起动管理代码由团队自主研制编写，是本次测试的核心被测对象。
2）核心功能与作用：FADEC 设备承担完整的自主闭环控制职责：
• 核心控制律运算：接收传感器输入信号与机载航电指令，执行供油控制、转速闭环调节、风门随动控制等全权限数字控制算法；
• 输出控制指令：向被控对象输出执行机构动作指令，同时向航电系统回传机载状态数据。
3）双向通信接口划分：FADEC 控制器具备两组完全隔离的双向接口：
• 针对 28335 开发板：通过控制串口双向交互，采集开发板模拟的发动机工况，并向开发板输出驱动信号；
• 针对航电台架：通过专用的航电接口 J2 进行高速双向通信。
5.4 航电台架（飞机系统与座舱环境模拟）
1）设备定位与作用：航电台架作为外部交联环境，模拟整机机载航电系统及驾驶舱操作面板，为 FADEC 运行提供真实的整机供电、座舱控制输入及航电总线交互。
2）核心功能：航电台架承担整机交联环境的构建：
• 座舱面板控制：提供座舱顶板的物理开关（APU 主控制开关、起动按钮、关车按钮、应急切断开关等）；
• 航电设备显示与综合监控：接收并综合显示发动机的转速、工作状态、超温报警及自检结果。
3）通信接口 J2 说明（极其重要）：FADEC 与航电台架之间通过标准航空插头 J2 接口进行物理对接：
• A429 双向信号：包含 FADEC 向台架发送的 A429 输出信号（发动机工作状态、转速字等），以及台架向 FADEC 发送的 A429 输入信号（飞行阶段、环境大气参数、整机负载分配等）；
• 面板信号：包含驾驶舱操作面板的硬线离散控制信号；
• 协议成熟度：J2 接口所传输的信号全部遵循既定成熟的内在机载航电通信协议标准，无需过多底层调试，直接保障了 FADEC 与整机航电体系的无缝集成。
6 测试环境配置与操作规程
6.1 硬件物理连接与配置
硬件环境组装时，测试人员按照以下物理接口完成各节点连接：
1）上位机与 28335 开发板：使用 RS232 串口线连接 PC 的 USB 串口与开发板的 SCI 调试口；
2）28335 开发板与 FADEC 设备：使用专用双向控制电缆连接开发板的控制通信接口与 FADEC 的控制插座；
3）FADEC 与航电台架：将航电专用屏蔽线缆插入 FADEC 的 J2 航电接口插座，电缆另一端直接对接航电台架的航电信号集线面板；
4）供电与跳线确认：确认 28335 开发板跳线处于正常运行位置，FADEC 设备供电电压稳定在标准机载 28V 直流范围内。
6.2 软件准备与上电启动步骤
系统上电与启动必须遵循特定的安全次序，以确保各节点软件正常握手：
【第一步】 开启 28335 开发板电源，确认开发板固件正常加载并开始运行模型解算；
【第二步】 在 PC 端打开自主编写的上位机软件，选择对应串口并点击连接，确认上位机与开发板通信正常、数据处于待命就绪状态；
【第三步】 开启航电台架总电源，检查台架仪表与指示灯处于冷态初始状态；
【第四步】 闭合 FADEC 设备供电开关，FADEC 核心控制软件上电自检完毕后，自动开始通过 J2 接口与航电台架建立通信，并通过控制串口与 28335 开发板形成闭环。
6.3 联调测试执行规程
在系统完成就绪后，测试人员依据测试用例开展闭环验证：
1）正常起动流程验证：在航电台架面板上操作 APU 起动按钮，信号经 J2 接口送达 FADEC；FADEC 输出起动使能与供油控制量；28335 开发板实时步进模型，将转速、排气温度上升反馈回 FADEC；FADEC 判定转速达到点火脱开门限后自动断开起动机，发动机进入额定恒速运行。
2）上位机动态监控与记录：测试全程中，上位机实时显示转速上升曲线与供油响应，后台毫秒级记录全量数据，为评估 FADEC 动态超调量与过渡过程时间提供直接凭证。
3）传感器故障注入考核：在上位机界面上选择特定传感器通道（如排气温度），设定故障注入数值（如异常超温）并点击发送。开发板将在发送副本中强制注入故障值，检验 FADEC 是否能准确触发报警并在 J2 航电总线上报送故障字，同时观察其是否能执行安全切断保护。
7 总结与测试目的达成
本套 APU FADEC 软件测试与联调环境具有架构精炼、虚实结合、安全高效及高保真的显著特征：
1）开发边界明确清晰：上位机平台、28335 模型仿真板固件及 FADEC 机载控制律软件均由研制团队自主编写研制，具备完全的自主掌控力；航电台架与 J2 接口遵循既定成熟的行业内在规范，保障了与整机环境的高度相容。
2）环境搭建便捷可靠：摆脱了对外部复杂机柜的重度依赖，通过标准电缆与专用 J2 接口即可快速组装成套，兼具桌面研发调试的高效性与系统级适航验证的严谨性。
3）充分达成验证目标：本环境能够完整覆盖 FADEC 的全部起动控制逻辑、闭环稳态调节、航电 A429 交互协议及极端故障保护策略，为后续向甲方交付高可靠、高成熟度的机载 FADEC 软件产品提供了强有力的环境保障。


========== DOCX: E:\01_FADEC\04_FADEC_Test\环境报告\航电联调环境说明.docx ==========
mtime=2026-11-18 15:39 size=403.7KB

商飞软件
文档编号
C4961002-SC-IED-001
版本
A版本

项目名称
ARJ21飞机APU FADEC设备研制项目（一阶段）

项目来源
商飞软件有限公司

【ARJ21飞机APU FADEC设备研制项目（一阶段）】
航电联调环境说明

商飞软件有限公司
2026年10月22日

签署页
编制

校对

审核

会签

批准

文档变更记录
序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
特尼格尔
A
2026.10.22
卢前顺

目录
	TOC\o"1-2"\h\u HYPERLINK \l _Toc1181 1 范围	 PAGEREF _Toc1181 \h 1
	 HYPERLINK \l _Toc26804 2 引用文档	 PAGEREF _Toc26804 \h 1
	 HYPERLINK \l _Toc30582 3 术语缩略语	 PAGEREF _Toc30582 \h 1
	 HYPERLINK \l _Toc27534 4 系统与测试方案概述	 PAGEREF _Toc27534 \h 1
	 HYPERLINK \l _Toc31192 4.1 系统整体组成架构	 PAGEREF _Toc31192 \h 1
	 HYPERLINK \l _Toc27699 4.2 环境搭建与配置概述	 PAGEREF _Toc27699 \h 2
	 HYPERLINK \l _Toc26282 4.3 系统测试流程概述	 PAGEREF _Toc26282 \h 3
	 HYPERLINK \l _Toc18211 4.4 系统测试目的	 PAGEREF _Toc18211 \h 3
	 HYPERLINK \l _Toc10449 5 系统组成部分及通信接口说明	 PAGEREF _Toc10449 \h 4
	 HYPERLINK \l _Toc25195 5.1 上位机监控软件	 PAGEREF _Toc25195 \h 4
	 HYPERLINK \l _Toc8670 5.2 28335开发板	 PAGEREF _Toc8670 \h 6
	 HYPERLINK \l _Toc17963 5.3 FADEC设备	 PAGEREF _Toc17963 \h 9
	 HYPERLINK \l _Toc31489 5.4 航电台架	 PAGEREF _Toc31489 \h 10
	 HYPERLINK \l _Toc23101 6 航电联调环境总结	 PAGEREF _Toc23101 \h 10

范围
本文件描述了APU FADEC设备在航电联调阶段的的软件与硬件测试环境配置方案。
本文件适用于APU FADEC设备研发项目。
引用文档
下列文件对于本文件的应用是必不可少的。凡是注日期或（和）版次的引用文件，仅注日期或（和）版次的版本适用于本文件。凡是不注日期或（和）版次的引用文件，其最新版本（包括所有的修改单）适用于本文件。
文档编号
名称
版本或日期

术语缩略语
本文档涉及的术语和缩略语说明如下表所示。
表SEQ表\*ARABIC\*MERGEFORMAT1术语缩略语表
序号
缩略语
英文全称
中文释义

1
APU
Application Binary Interface
应用程序二进制接口

系统与测试方案概述
系统整体组成架构
APU FADEC设备在航电联调阶段的的软件与硬件测试环境主要由四个核心组成部分构成：PC端测试上位机、28335模型仿真开发板、FADEC控制器设备以及航电测试台架。系统的整体物理连接关系与信号流向如下图1所示

图1 APU FADEC航电联调测试架构
环境搭建与配置概述
联调环境的各节点的配置与层级分工如下：
顶层控制与监控端（上位机）：由普通PC计算机运行自主编写的监控软件，通过两个标准串口分别与28335的SCI-C与SCI-A相连，负责下发测试工况激励、注入故障并实时接收FADEC运行反馈数据，
被控对象仿真端（28335开发板）：采用一块TI TMS320F28335嵌入式开发板，运行自主编写的发动机、进气风门及起动发电机动态模型，向上对接上位机接收激励，向下通过专用控制串口与FADEC设备形成闭环，
核心被测控制端（FADEC设备）：运行自主编写的FADEC机载控制软件，接收来自28335开发板的传感器模拟信号，执行全权限数字控制算法，并将燃油、起动等执行机构指令回传给开发板，同时通过专用的航电航空接口J2与航电台架连接，
整机交联模拟端（航电台架）：通过J2航电接口与FADEC设备链接，模拟真实的驾驶舱操作面板（起动、停车、紧急停车等）及飞机座舱航电总线交互。
系统测试流程概述
在实际开展测试时，该环境遵循标准化的四步闭环操作规程：
环境上电与就绪确认：依次为航电台架、FADEC设备、28335开发板及上位机供电，确认通信链路正常并进入就绪状态，
驾驶舱工况设置：测试人员在航电台架上操作面板开关（如闭合主电源、按下起动按钮），信号通过J2接口送入FADEC，
闭环动态仿真：FADEC接收到航电指令后驱动起动程序并调节供油，28335开发板接收控制指令后步进模型，并将发动机转速上升、排气温度变化、风门开度等反馈给FADEC，形成连续的闭环控制，
数据监测与结果评估：上位机对闭环全过程数据进行毫秒级高精度记录，航电台架同步显示座舱仪表参数，测试人员通过比对设计要求验证控制逻辑的正确性。
系统测试目的
通过本环境的搭建与联调，重点达到以下工程验证目的：
全状态闭环功能验证：在航电联调环境中完整验证FADEC的上电、待机、启动、运转、冷转与停车等全生命周期控制逻辑，
机载航电协同交互验证：依托航电台架，充分检验FADEC与真实机载总线通信协议（ARINC 429）及座舱面板硬线指令的电气与逻辑兼容性。
异常工况与故障处置考核：测试人员可随时通过上位机向开发板注入传感器异常（如超转、超温、风门位置等），验证FADEC控制软件的故障检测及安全保护能力。
系统组成部分及通信接口说明
本系统主要由四个组成部分构成，其中上位机监控软件、28335开发板嵌入式代码以及FADEC控制代码均为自主开发。
上位机监控软件
上位机运行于Windows操作系统PC机上，界面交互及后台通信调度软件为研制团队自主编写的应用程序，免装复杂运行库，具备轻量化、即开即用的特点。软件首页界面如图2所示。

图2上位机监控软件
上位机主要有测试激励设定与实时数据监测与保存功能：
测试激励设定：允许测试人员配置试验场景参数，向下位机下发特定的工况激励指令，激励指令发送界面如图3所示，激励指令具体覆盖范围见表1，在上位机故障注入界面勾选目标通道，填入设定值与持续时间（1~86,400,000毫秒），点击发送所选注入，板端接收并完成校验后向上位机返回ACK，启动Timer0毫秒级硬件定时器进行精确倒计时，时限到期或点击全部恢复后，板端活动掩码自动清零。在下一个通信周期，转速、EGT及风门通道恢复为实时模型计算值，机油温度与机油压力自动恢复为1030mV与16mV基线默认值，无需人工复位板卡，

图3上位机测试激励设定页面
表1激励指令参数表
通道编号
注入被测物理量
目标值工程单位
板端标定换算关系

CH 0
NG1燃气发生器转速1
%(百分比)
100%对应17600 Hz

CH 1
NG2燃气发生器转速2
%(百分比)
100%对应17600 Hz

CH 2
EGT1排气温度1
℃(摄氏度)
查EGT标定表反求修正mV，减冷端毫伏

CH 3
EGT2排气温度2
℃(摄氏度)
查EGT标定表反求修正mV，减冷端毫伏

CH 4
OilTemp机油温度
℉(华氏度)
查热电阻标定表反求mV，编码为mV×10

CH 5
OilSystemPress机油压力
psia(压力)
mV=10+(PSI/145.0377)/0.0375，编码mV×1000

CH 6
IDA_POS_A进气门位置A
0或1(逻辑电平)
强置DiscInByte对应位，不受模型输出约束

CH 7
IDA_POS_B进气门位置B
0或1(逻辑电平)
强置DiscInByte对应位，不受模型输出约束

CH 8
IDA_POS_C进气门位置C
0或1(逻辑电平)
强置DiscInByte对应位，不受模型输出约束

实时数据监测与保存：以50Hz频度实时解析并显示FADEC运行回传参数，自动将试验全程记录保存为规范的CSV数据库（见图2），供后续分析。
上位机软件通过标准串口与开发版SCI-A接口项链，此时必须短接SCI-A的JMP3与JMP4的2、3脚短接，如图4所示。

图4 JMP3/JMP4串口短接
28335开发板
开发板承担实时物理行为模拟，板内固化并实时运行APU模型，通过专用串行接口连接，经过模型步进预算后，将信号等发送给FADEC控制器，实现全闭环交互，开发版与FADEC之间的接口设定如表2与表5所示。

表2 FADEC发送到开发版数据组包
起始字节
字段
类型
物理单位
倍率
取值或规则

0
帧头
固定字节
/
/
EB 90

2
TYPE
uint8
/
/
0A

3
LEN
uint16
/
/
00 0A，数据区10字节

5
RS422SendBuf
uint32
/
/
完整32位，高字节先

9
FuelCmd
float32
mA
/
IEEE754原始32位，高字节先

13
DiscOutByte1
uint8
/
/
bit7至bit0按表3

14
DiscOutByte2
uint8
/
/
前六位按表3，bit1、bit0保留为0

15
SUM8
uint8
/
/
整帧字节3至14相加取低8位，不含TYPE

表3 FADEC发送到开发版离散量
bit
信号
所属字节
取值
模型离散下标
规则

7
FuelValue1
DiscOutByte1
0/1
0
1表示逻辑有效

6
FuelValue2
DiscOutByte1
0/1
1
1表示逻辑有效

5
StartOutput
DiscOutByte1
0/1
2
1表示逻辑有效

4
Exciter
DiscOutByte1
0/1
3
1表示逻辑有效

3
AntiSurgeValue
DiscOutByte1
0/1
4
1表示逻辑有效

2
BldSrvCmd
DiscOutByte1
0/1
5
1表示逻辑有效

1
OilPumpVlv
DiscOutByte1
0/1
6
1表示逻辑有效

0
28VExcite
DiscOutByte1
0/1
7
1表示逻辑有效

7
RTL
DiscOutByte2
0/1
8
1表示逻辑有效

6
TappedCmd
DiscOutByte2
0/1
9
1表示逻辑有效

5
StarterEnable
DiscOutByte2
0/1
10
1表示逻辑有效

4
IDA_CMD_A
DiscOutByte2
0/1
11
1表示逻辑有效

3
IDA_CMD_B
DiscOutByte2
0/1
12
1表示逻辑有效

2
IDA_CMD_C
DiscOutByte2
0/1
13
1表示逻辑有效

1
保留
DiscOutByte2
0

必须发送0

0
保留
DiscOutByte2
0

必须发送0

表4开发版发送到FADEC数据组包
起始字节
字段
类型
物理单位
倍率
取值或规则

0
帧头
固定字节

EB 90

2
TYPE
uint8

0B

3
LEN
uint16

00 41，数据区65字节

5
RS422RevBuf
uint32

完整32位，高字节先

9
APU_NG1_Hz
uint16
Hz
1
乘倍率后向零截尾，高字节先

11
APU_NG2_Hz
uint16
Hz
1
乘倍率后向零截尾，高字节先

13
APU_EGT1mv
uint16
mV
1000
乘倍率后向零截尾，高字节先

15
APU_EGT2mv
uint16
mV
1000
乘倍率后向零截尾，高字节先

17
FuelValue1Voltage
uint16
V
1000
乘倍率后向零截尾，高字节先

19
FuelValue1Current
uint16
mA
10
乘倍率后向零截尾，高字节先

21
FuelValue2Voltage
uint16
V
1000
乘倍率后向零截尾，高字节先

23
FuelValue2Current
uint16
mA
10
乘倍率后向零截尾，高字节先

25
StartOutputVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

27
StartOutputCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

29
ExciterVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

31
ExciterCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

33
AntiSurgeValueVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

35
AntiSurgeValueCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

37
BldSrvCmdVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

39
BldSrvCmdCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

41
OilPumpVlvVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

43
OilPumpVlvCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

45
28VExciteVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

47
28VExciteCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

49
RTLVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

51
RTLCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

53
TappedCmdVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

55
TappedCmdCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

57
StarterEnableVoltage
uint16
V
1000
乘倍率后向零截尾，高字节先

59
StarterEnablerCurrent
uint16
mA
10
乘倍率后向零截尾，高字节先

61
I_FSVFdbkV
uint16
V
1000
乘倍率后向零截尾，高字节先

63
I_FSVFdbkI
uint16
mA
10
乘倍率后向零截尾，高字节先

65
OilTemp
uint16
mV
10
默认1030mV→10300，标定185.20～3904.81mV

67
OilSystemPress
uint16
mV
1000
默认16mV→16000，标定10～50mV

69
DiscInByte
uint8

位定义见表5

70
SUM8
uint8

整帧字节3至69相加取低8位，不含TYPE

表5开发版发送到FADEC离散量
字节偏移
bit
信号
所属字节
取值
模型下标
规则

69
7
BldVlvClsd
DiscInByte
0/1
0
逻辑状态，高位先

69
6
ExciterDiag1
DiscInByte
0/1
1
逻辑状态，高位先

69
5
ExciterDiag2
DiscInByte
0/1
2
逻辑状态，高位先

69
4
IDA_POS_C
DiscInByte
0/1
3
逻辑状态，高位先

69
3
IDA_POS_B
DiscInByte
0/1
4
逻辑状态，高位先

69
2
IDA_POS_A
DiscInByte
0/1
5
逻辑状态，高位先

69
1
BldAirReq
DiscInByte
0/1
6
逻辑状态，高位先

69
0
OilFiltImpendBypass
DiscInByte
0/1
7
逻辑状态，高位先

FADEC设备
FADEC设备接收传感器输入信号与机载航电指令，执行供油控制、转速闭环调节、风门控制等全权限数字控制算法并向被控对象输出执行机构动作指令，同时向航电系统回传机载状态数据。
航电台架
航电台架作为外部交联环境，模拟整机机载航电系统及驾驶舱操作面板，为FADEC运行提供整机供电、座舱控制输入及航电总线交互。
航电联调环境总结
本APU FADEC软件测试与联调环境在系统架构、接口设计、通信组包及故障注入等核心维度均已构建完备，具备清晰的功能边界与高度的工程可行性。在接口设计方面，全面打通了上位机、28335模型仿真开发板、FADEC设备与航电台架四层节点的双向交互链路，完整覆盖了模型输入输出、控制器执行机构指令以及航电J2接口（A429总线与座舱面板信号）的全部交联信号。在组包设计方面，各通信链路的帧格式定义规范、字节映射精准、校验与序列同步机制完善，能够稳定支撑20ms实时闭环控制与逐周期数据的高保真采集记录。在故障注入与测试激励方面，支持多通道传感器故障的独立配置、标定换算、精确时长控制及到期自动恢复，能够在保持模型连续运行的前提下有效考核控制软件的告警与安全保护策略。
总体而言，当前环境所具备的接口覆盖度、组包规范性、故障注入能力及闭环联动机制，全量满足现阶段APU FADEC软件的功能验证、接口集成测试、航电协同联调以及异常工况考核等全部测试需求，可为后续正式试验与适航符合性验证提供完整、可靠的环境支撑。



========== DOCX: E:\01_FADEC\04_FADEC_Test\环境报告\航电联调环境与测试报告.docx ==========
mtime=2026-11-18 10:18 size=380KB

商飞软件
文档编号

版本
A版本

项目名称
ARJ21飞机APU FADEC设备研制项目（一阶段）

项目来源
商飞软件有限公司

【ARJ21飞机APU FADEC设备研制项目（一阶段）】
航电联调

商飞软件有限公司
2026年11月18日

签署页
编制

校对

审核

会签

批准

文档变更记录
序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
特尼格尔
A
2026.11.18
卢前顺

目录
	TOC\o"1-2"\h\uHYPERLINK\l_Toc58051范围	PAGEREF_Toc5805\h1
	HYPERLINK\l_Toc284832引用文档	PAGEREF_Toc28483\h1
	HYPERLINK\l_Toc183313术语缩略语	PAGEREF_Toc18331\h1
	HYPERLINK\l_Toc167634系统与测试方案概述	PAGEREF_Toc16763\h1
	HYPERLINK\l_Toc39914.1系统整体组成架构	PAGEREF_Toc3991\h1
	HYPERLINK\l_Toc257874.2环境搭建与配置概述	PAGEREF_Toc25787\h2
	HYPERLINK\l_Toc37974.3系统测试流程概述	PAGEREF_Toc3797\h3
	HYPERLINK\l_Toc72084.4系统测试目的	PAGEREF_Toc7208\h3
	HYPERLINK\l_Toc309045系统组成部分及通信接口说明	PAGEREF_Toc30904\h4
	HYPERLINK\l_Toc79725.1上位机监控软件	PAGEREF_Toc7972\h4
	HYPERLINK\l_Toc231645.2 28335开发板	PAGEREF_Toc23164\h5
	HYPERLINK\l_Toc132635.3 FADEC设备	PAGEREF_Toc13263\h6
	HYPERLINK\l_Toc495.4航电台架	PAGEREF_Toc49\h6
	HYPERLINK\l_Toc252566系统组成部分及通信接口说明	PAGEREF_Toc25256\h6

范围
本文件描述了APU FADEC设备在航电联调阶段的的软件与硬件测试环境配置方案。
本文件适用于APU FADEC设备研发项目。
引用文档
下列文件对于本文件的应用是必不可少的。凡是注日期或（和）版次的引用文件，仅注日期或（和）版次的版本适用于本文件。凡是不注日期或（和）版次的引用文件，其最新版本（包括所有的修改单）适用于本文件。
文档编号
名称
版本或日期

术语缩略语
本文档涉及的术语和缩略语说明如下表所示。
表SEQ表\*ARABIC\*MERGEFORMAT1术语缩略语表
序号
缩略语
英文全称
中文释义

1
APU
Application Binary Interface
应用程序二进制接口

系统与测试方案概述
系统整体组成架构
APU FADEC设备在航电联调阶段的的软件与硬件测试环境主要由四个核心节点级联而成：PC端测试上位机、28335模型仿真开发板、FADEC控制器设备以及航电测试台架。系统的整体物理连接关系与信号流向如下图1所示

图1 APU FADEC航电联调测试架构
环境搭建与配置概述
联调环境的各节点的配置与层级分工如下：
顶层控制与监控端（上位机）：由普通PC计算机运行自主编写的监控软件，通过两个标准串口分别与28335的SCI-C与SCI-A相连，负责下发测试工况激励、注入故障并实时接收FADEC运行反馈数据；
被控对象仿真端（28335开发板）：采用一块TI TMS320F28335嵌入式开发板，运行自主编写的发动机、进气风门及起动发电机动态模型，向上对接上位机接收激励，向下通过专用控制串口与FADEC设备形成闭环；
核心被测控制端（FADEC设备）：运行自主编写的FADEC机载控制软件，接收来自28335开发板的传感器模拟信号，执行全权限数字控制算法，并将燃油、起动等执行机构指令回传给开发板，同时通过专用的航电航空接口J2与航电台架连接；
整机交联模拟端（航电台架）：通过J2航电接口与FADEC设备链接，模拟真实的驾驶舱操作面板（起动、停车、紧急停车等）及飞机座舱航电总线交互。
系统测试流程概述
在实际开展测试时，该环境遵循标准化的四步闭环操作规程：
环境上电与就绪确认：依次为航电台架、FADEC设备、28335开发板及上位机供电，确认通信链路正常并进入就绪状态；
驾驶舱工况设置：测试人员在航电台架上操作面板开关（如闭合主电源、按下起动按钮），信号通过J2接口送入FADEC；
闭环动态仿真：FADEC接收到航电指令后驱动起动程序并调节供油，28335开发板接收控制指令后步进模型，并将发动机转速上升、排气温度变化、风门开度等反馈给FADEC，形成连续的闭环控制；
数据监测与结果评估：上位机对闭环全过程数据进行毫秒级高精度记录，航电台架同步显示座舱仪表参数，测试人员通过比对设计要求验证控制逻辑的正确性。
系统测试目的
通过本环境的搭建与联调，重点达到以下工程验证目的：
全状态闭环功能验证：在航电联调环境中完整验证FADEC的上电、待机、启动、运转、冷转与停车等全生命周期控制逻辑；
机载航电协同交互验证：依托航电台架，充分检验FADEC与真实机载总线通信协议（ARINC 429）及座舱面板硬线指令的电气与逻辑兼容性。
异常工况与故障处置考核：测试人员可随时通过上位机向开发板注入传感器异常（如超转、超温、风门位置等），验证FADEC控制软件的故障检测及安全保护能力。
系统组成部分及通信接口说明
本系统主要由四个组成部分构成，其中上位机监控软件、28335开发板嵌入式代码以及FADEC控制代码均为自主开发。
上位机监控软件
上位机运行于Windows操作系统PC机上，界面交互及后台通信调度软件为研制团队自主编写的应用程序，免装复杂运行库，具备轻量化、即开即用的特点。软件首页界面如图2所示。

图2上位机监控软件
上位机主要有测试激励设定与实时数据监测与保存功能：
测试激励设定：允许测试人员配置试验场景参数，向下位机下发特定的工况激励指令，如图3所示，可以根据测试目标分别设定转速、排气温度、滑油温度、滑油压力与风门位置等，测试激励信号主要通过在main函数中插入InjectionLink_Service函数进行信号参数修改；

图3上位机测试激励设定页面
实时数据监测与保存：以50Hz频度实时解析并显示FADEC运行回传参数，自动将试验全程记录保存为规范的CSV数据库（见图2），供后续分析。
上位机软件通过标准串口与开发版SCI-A接口项链，此时必须短接SCI-A的JMP3与JMP4的2、3脚短接，如图4所示。

图4 JMP3/JMP4串口短接
28335开发板
开发板承担实时物理行为模拟，板内固化并实时运行APU模型，通过专用串行接口连接，接收来自FADEC的燃油阀驱动、起动器使能等信，经过模型步进预算后，将转速、排气温度以及离散信号等发送给FADEC控制器，实现全闭环交互。
FADEC设备
FADEC设备接收传感器输入信号与机载航电指令，执行供油控制、转速闭环调节、风门控制等全权限数字控制算法并向被控对象输出执行机构动作指令，同时向航电系统回传机载状态数据。
航电台架
航电台架作为外部交联环境，模拟整机机载航电系统及驾驶舱操作面板，为FADEC运行提供整机供电、座舱控制输入及航电总线交互。
系统组成部分及通信接口说明



========== DOCX: E:\01_FADEC\04_FADEC_Test\环境报告\APU FADEC软件模型板仿真与联调测试环境配置.docx ==========
mtime=2026-11-17 13:52 size=1135.6KB

受控文档编号：C4961002-PZ-STE-02
版 次：V8.10 / 2026-11-03
密 级：内部受控
APU FADEC软件模型板仿真与联调测试环境配置指南
1 概述
1.1 编写目的
本文件规定了辅助动力装置全权限数字式电子控制系统（APU FADEC）在半物理仿真联调阶段的软件与硬件测试环境配置指南，旨在向审定方、总体单位（甲方）及验证测试团队提供一套标准化、可复现、高精度的测试台架搭建指导方案。本文档详细阐述了基于TI C2000 TMS320F28335 DSP开发板实现APU发动机、进气风门及起动发电机控制器（ESC）动态模型实时运行的配置原理，明确了板端固件编译构建链、上位机高频采集监控与故障注入平台搭建、总线通信协议（SCI-C / SCI-A）及测试执行标准操作规程，为APU FADEC软件的高级需求验证、接口集成测试及机载环境闭环联调提供坚实的环境基线支撑。
1.2 背景与测试环境定位
在民用机载航电系统研制流程中，根据DO-178C标准要求，软件验证活动必须在具有代表性的目标机环境或经充分评估的等效仿真环境中进行。传统的机柜级仿真测试平台（如U-TEST机柜）体积庞大、软硬件依赖度高，在桌面级敏捷联调、算法迭代测试及快速故障注入排查中存在使用限制。为此，研制团队构建了基于轻量化嵌入式DSP的APU FADEC模型仿真板与上位机联调测试环境：
• 1）模型板作为被控对象模拟器：在TMS320F28335 DSP上运行由Simulink模型严格跨平台移植而来的APU核心动力学模型、风门几何机构模型及ESC驱动模型，以20ms严格实时周期与FADEC控制器（或其FPGA原型机）开展全双工闭环交互；
• 2）上位机作为实时遥测与故障注入终端：基于Windows原生运行环境，通过独立高速串口链路实现50Hz逐周期控制闭环数据的高保真采集记录（114列CSV），并提供9通道独立的传感器物理级故障注入（NG转速、EGT排气温度、机油温度、机油压力、风门状态等），以支持全包线状态监测及边界异常验证。
1.3 适用范围
本指南适用于APU FADEC软件开发、集成与验证团队，涵盖以下工程范围：
1）模型板嵌入式工程（工程代号：fadec tony 11.03v8 / Flash配置）；
2）PC上位机数据监控与故障注入平台（软件代号：FADEC_TONY_V10_启动采集.exe）；
3）APU/风门/ESC核心动力学Simulink生成C代码的跨平台移植与参数配置；
4）FADEC ↔ 模型板（SCI-C）、模型板 ↔ 上位机（SCI-A）串行总线联调与协议验证。
2 规范性引用文件
下列文件对于本文件的应用是必不可少的。凡是注日期的引用文件，仅注日期的版本适用于本文件；凡是不注日期的引用文件，其最新版本（包括所有的修改单）适用于本文件。
表 1 引用文件
序号
文件编号
文件名称 / 来源
版次/发布日期

1
DO-178C
机载系统和设备合格审定中的软件考虑
RTCA / EUROCAE ED-12C

2
C4961002-BZ-SCS-01
APU FADEC软件编码标准（C语言）
正式版

3
C4961002-BZ-SCS-02
APU FADEC软件编码标准（汇编语言）
正式版

4
C4961002-JH-SCMP-01
APU FADEC软件配置管理计划
正式版

5
C4961002-JH-SDP-01
APU FADEC软件开发计划
正式版

6
C4961002-JH-SQAP-01
APU FADEC软件质量保证计划
正式版

7
C4961002-JH-SVP-01
APU FADEC软件验证计划
正式版

8
FADEC-ICD-20250821
FADEC控制器外部接口控制文件（ICD）
2025/08/21

9
RS485-v0.3.1-20261019
FADEC与仿真模型板串行通信收发帧定义
v0.3.1 / 2026/10/19

10
DSPF28335NOTE-V1.0
YXDSP-F28335一体板硬件原理图及接线规范
V1.0 / 2019/09/23

3 术语和缩略语
本文档使用以下术语及缩略语：
表 2 术语与缩略语表
缩略语
英文全称
中文全称 / 术语解释

APU
Auxiliary Power Unit
辅助动力装置（飞机辅动力系统核心发动机）

FADEC
Full Authority Digital Electronic Controller
全权限数字式电子控制器（发动机核心控制机脑）

ESC
Electronic Starter Controller
起动发电机电子控制器

CCS
Code Composer Studio
德州仪器（TI）嵌入式DSP集成开发环境

DSP
Digital Signal Processor
数字信号微处理器（本文特指TI TMS320F28335）

HIL
Hardware-in-the-Loop
硬件在环仿真测试

SCI
Serial Communication Interface
串行通信接口（DSP片上集成异步串口模块）

COFF
Common Object File Format
TI C28x经典目标文件格式（支持32位/64位浮点混合）

FPU32
Floating Point Unit 32-bit
硬件单精度浮点运算单元

ICD
Interface Control Document
接口控制文件

FIFO
First In First Out
先进先出数据队列缓冲机制

EGT
Exhaust Gas Temperature
发动机排气温度（由热电偶毫伏信号测量）

NG
Gas Generator Speed
燃气发生器转速（由变磁阻测速传感器信号测量）

RS422 / RS232
Recommended Standard 422 / 232
平衡差分串行电气标准 / 单端串口电气标准

4 软件仿真联调测试环境架构
4.1 仿真测试系统整体拓扑
APU FADEC模型板仿真与联调测试环境采用高度确定性、低时延开销的“三节点分布式闭环拓扑”。系统由「PC端采集与故障注入监控平台」、「DSP嵌入式模型仿真板」和「FADEC被测控制器（或FPGA仿真环境）」三大部分组成，其整体硬件与逻辑互联拓扑如下图所示：
图 1 仿真模型板与上位机/FADEC联调测试拓扑示意图
┌────────────────────────────────────────────────────────┐
│                 PC 上位机测试平台                      │
│  • FADEC_TONY_V10_启动采集.exe (.NET 原生)             │
│  • 50Hz 逐周期遥测录波 (114列高精CSV)                   │
│  • 9通道传感器物理级故障注入 (NG/EGT/油温/油压/风门)   │
└──────────────────────────┬─────────────────────────────┘
                           │ SCI-A (RS232: 115200 8E1)
                           │ 遥测 197字节 / 控制 88字节
┌──────────────────────────▼─────────────────────────────┐
│         APU 模型仿真板 (TI TMS320F28335 @ 150MHz)      │
│  • 固件基线：fadec tony 11.03v8 (Flash APP)            │
│  • 移植模型：APU动力学 (4×5ms) + 风门 (20ms) + ESC(20ms)│
│  • 8槽位环形发送队列 / 毫秒级到期自动恢复 / 副本安全隔离│
└──────────────────────────▲─────────────────────────────┘
                           │ SCI-C (RS232/485: 115200 8E1)
                           │ 请求 25字节 (0x0A) / 回包 71字节 (0x0B)
┌──────────────────────────┴─────────────────────────────┐
│          FADEC 被测控制器 / FPGA 航电原型机            │
│  • 20ms 定时控制主周期驱动                             │
│  • 燃油控制指令 (FuelCmd)、起动序号 (StartSeqNem)       │
│  • 接收并闭环解算 30 路模拟量反馈与离散位状态          │
└────────────────────────────────────────────────────────┘
4.2 核心工作原理与数据交互闭环
系统的数据流交互与仿真计算遵循严格的“主从触发式闭环”机制，确保仿真计算与通信时序完全锁定在FADEC控制节拍内：
1）FADEC 20ms 同步驱动步进：FADEC控制器每个20ms控制周期开始时，通过SCI-C总线向模型板下发一帧25字节的0x0A型控制请求报文（携带FuelCmd供油指令、转速/温度测量校核值、离散量及StartSeqNem启动序列号）；
2）模型板分步递推计算：模型板SCI-C中断完成完整校验接收后，主循环激活模型解算。为保证高精空气动力学与转子惯性响应，每个20ms通信帧触发APU发动机模型递推执行4次5ms数值步长、风门模型执行1次20ms步长、ESC驱动模型执行1次20ms步长；
3）发送副本与故障注入合成：解算生成的41项模型物理量存入g_model_outputs基线缓存；随后复制至g_model_tx_outputs发送副本中。若当前存在上位机下发的有效故障注入，注入逻辑直接在发送副本上覆盖对应通道，而核心动态模型仍基于真实状态计算，实现标准的传感器级故障模拟；
4）71字节实时回传与逐周期遥测入队：模型板通过SCI-C向FADEC回传包含30路物理标定模拟量和离散状态的71字节0x0B报文。同时，将该周期完整的输入、模型原值、注入回包状态封装为197字节遥测帧，提交入8槽位发送队列，通过SCI-A以50Hz频度上传至上位机盘存。
5 测试环境硬件与软件配置
5.1 硬件环境连接与配置
5.1.1 核心硬件板卡技术规格
仿真测试环境采用工业级高性能数字信号处理板卡，其技术参数严格匹配机载ECU的解算能力需求：
• 1）处理器型号：Texas Instruments TMS320F28335PGFA，32位C28x内核，集成单精度浮点运算单元（FPU32），最高工作主频 150 MHz；
• 2）板卡型号：厂家标准「YXDSP-F28335一体板（DSPF28335NOTE V1.0）」，集成电源管理、复位电路、外部晶振（30MHz）、MAX3232电平转换器及标准调试JTAG端口；
• 3）存储配置：片上 256K×16 位高可靠 NOR Flash，34K×16 位片上高速 SRAM（L0~L7, M0~M1），完全使用内部存储器，无需扩展易受干扰的外部动态RAM。
5.1.2 调试仿真器与 JTAG 配置
板卡采用 TI XDS100v3 USB Debug Probe 仿真器连接PC主机进行程序烧写与在系统调试。CCS工程中的目标配置文件为 TMS320F28335.ccxml，其关键配置声明如下：
• 连接协议驱动：TIXDS100v3_Dot7_Connection.xml / tixds100v2c28x.xml；
• 目标处理器定义：TMS320F28335 / f28335.xml；
• JTAG时钟频率：设置为标准的 10.0 MHz，支持快速可靠的Flash烧写与寄存器监视。
5.1.3 硬件跳线与电气隔离设置（极其重要）
根据厂家原理图（DSPF28335NOTE_V1.0 第85页）核对确认，F28335的GPIO28/29为复用引脚（分别复用为外部存储器总线XZCS6/XA19与串口SCIRXDA/SCITXDA）。为确保SCI-A正常与PC上位机通信，必须按照以下硬件跳线规程进行设置：
• 硬件跳线规则：1）跳线短接位置：板载跳线 JMP3 与 JMP4 必须全部短接「2—3脚」。当板卡文字正向、DB9接口朝左放置时，两者均短接靠近DB9一侧的两个引脚；
• 电气隔离依据：2）电气原理依据：JMP3/JMP4的1—2脚连接外部存储器扩展总线，若误短接会导致串口驱动信号被总线拉死；短接2—3脚后，GPIO28引脚接入U6 MAX3232芯片的R2IN，GPIO29接入T2OUT，正确引出RS232差分电平；
• 启动开关配置：3）S2 拨码启动开关：拨至板载 Flash 启动模式（BOOT to Flash）。联调运行时无需设置为SCI-A Boot编程启动模式。

图 2 板载 MAX3232 电平转换电路原理图细节

图 3 JMP3/JMP4 串口跳线与外部SRAM硬件设置说明
5.1.4 物理通信接口与线缆定义
测试台架各节点之间的物理连线遵循标准接口规范：
• SCI-A接口：1）SCI-A 上位机通信口：板载 DB9 公头，经过 MAX3232 转换。使用标准 RS232 交叉串口线（或对应交叉定义的 USB 转 RS232 串口线）连接电脑：
   - 板端 DB9 Pin 2 (RXD) ↔ PC端 TXD
   - 板端 DB9 Pin 3 (TXD) ↔ PC端 RXD
   - 板端 DB9 Pin 5 (GND) ↔ PC端 GND
   波特率配置：115200 bps，8位数据位，偶校验（Even Parity），1位停止位（8E1），无硬件流控。
• SCI-C接口：2）SCI-C FADEC航电总线口：通过GPIO62/63经MAX3232转换引出，波特率配置：115200 bps，8E1。连接FADEC控制器或FPGA测试工装的仿真通信端口。
5.2 软件工具与编译环境安装配置
5.2.1 TI CCS 8.3.1 与 C2000 Compiler 18.1.4.LTS
板端固件编译环境选用经广泛工程验证的TI官方工具套件，其安装路径与版本要求如下：
• IDE环境：Code Composer Studio v8.3.1（默认安装路径：D:\CCS\ccsv8）；
• 编译器套件：TI C2000 Code Generation Tools v18.1.4.LTS（路径：D:\CCS\ccsv8\tools\compiler\ti-cgt-c2000_18.1.4.LTS）；
• 核心编译工具：cl2000.exe（负责预处理、C/汇编编译及代码段生成）。
5.2.2 板端工程编译与链接关键配置参数
根据适航编码标准与F28335硬件架构特征，工程（fadec tony 11.03v8）设置了严格的编译与链接参数。各参数配置依据详见下表：
表 3 TI C2000 编译与链接参数配置规范表
配置参数类别
编译器控制命令 / 参数值
工程依据与适航合规性说明

目标芯片内核
--silicon_version=28
指定处理器架构为 C28x 系列 32 位定点/浮点内核

浮点硬件支持
--float_support=fpu32
启用片上硬件 32 位单精度浮点单元，加速动力学模型浮点运算

内存寻址模型
--large_memory_model (-ml)
必须启用大内存模型，允许数据和代码段跨越 64KW 空间边界

统一内存模型
--unified_memory (-mt)
配置为统一内存编址，优化指令与数据统一访问效率

目标代码格式
--abi=coffabi
采用成熟稳定的经典 COFF 格式，确保与机载固件库完美兼容

代码优化级别
--opt_level=2 (-O2)
开启 Level 2 局部与循环优化，确保 20ms 内完成高负荷数学模型运算

C语言方言
Compile in ANSI C89 mode (--c89)
严格遵循机载软件 DO-178C C语言编码规范 C4961002-BZ-SCS-01

语法解析模式
Relaxed parsing (--relaxed_ansi, -pr)
允许 TI 编译器底层扩展关键字（如 __interrupt, cregister 等）

符号调试信息
--symdebug:dwarf
生成 DWARF 格式调试符号，方便在 CCS 中对变量和模型进行符号级断点追踪

运行时入口点
--entry_point=code_start
复位跳转引导入口，复位后 CPU 执行 CodeStartBranch 跳转至 c_int00

系统栈深度
--stack_size=0x1000 (4096 Words)
分配充足的堆栈深度，防止多重中断与复杂数学计算发生栈溢出

动态内存堆
--heap_size=0x200 (512 Words)
机载软件禁止动态内存分配，仅配置最小必要存根堆空间

链接段检查
--warn_sections (-w)
启用未分配段警告，防止任何新增模型代码因未映射而落入非法地址

链接脚本配置
cmd/F28335_APP_FLASH.cmd
APP Flash 存储空间分配表，将代码和常量烧录于片上 Flash

5.2.3 存储器映射与链接脚本配置（Memory Allocation）
工程通过 F28335_APP_FLASH.cmd 实现了严密的存储区划分，主要代码段与数据段分配如下表所示：
表 4 F28335 片上存储器映射配置表
段名称 (Section)
存储介质与地址区间
属性 / 用途说明

codestart
FLASH_A (0x33FFF6, 2 Words)
复位引导分支跳转入口，指向用户代码起点

.text
FLASH_C/D/E/F (0x301000~0x32FFFF)
主程序及 APU/风门/ESC 模型全部编译代码指令存放区

.cinit
FLASH_A (0x338000~0x33FFF5)
全局变量及常量静态初始化数据表（由 Boot ROM 加载）

.econst
FLASH_C/D/E/F
只读常数、高精度插值标定表存放区

ramfuncs
LOAD = FLASH, RUN = RAML0 (0x008000)
关键时间敏感函数（延时、Flash等待状态配置），Flash加载RAM执行

.stack
RAMM1 (0x000400, 1024 Words)
系统运行堆栈，位于高速零等待单周期片上 RAM

.ebss / .esysmem
RAML1~RAML3 (0x009000~0x00BFFF)
系统全局变量、遥测发送队列及模型运行基线缓存

5.2.4 命令行一键重现性构建环境（Python / Node）
为消除不同开发人员在CCS图形界面中因操作差异导致的环境配置漂移，工程提供了基于 Python 3 的独立命令行一键构建脚本（build_model_board.py）。该脚本无需启动 CCS 图形界面，可直接调用 cl2000.exe 完成预编译、编译与静态链接：
• 执行命令：python build_model_board.py --cgt "D:\CCS\ccsv8\tools\compiler\ti-cgt-c2000_18.1.4.LTS"
• 输出产物：自动生成 build_model_board/fadec_tony_11_03v8.out 目标固件及完整符号映射表 .map；
• 重现性保证：自动记录全部编译指令到 build_commands.json，保证构建过程 100% 审计可溯。
5.2.5 PC 上位机免依赖构建与运行环境
PC上位机（FADEC_TONY_V10_启动采集.exe）采用 C# Windows Forms 编写，原生面向 .NET Framework 4.0 / 4.8 设计。上位机具备「零外部环境依赖」的极简交付特征：
1）免安装第三方运行时：可在 Windows 10/11 干净操作系统上直接双击独立运行，无需安装 Python、LabVIEW 或大型开发组件；
2）自带一键编译脚本：上位机源码目录提供 Build.ps1 与 Build.cmd，直接调用 Windows 系统内置的 csc.exe（C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe）进行全量构建，确保上位机交付代码与执行程序高度一致。
6 仿真模型配置与接口映射
6.1 模型算法跨平台移植与精度保持机制
仿真模型源于 Simulink 环境自动生成的 C 代码（APU_MODEL_20261020 发动机模型、APU_DOOR 进气风门模型、ESC_with422_2021b 电调模型）。原始模型原本针对 Windows x86-64 目标平台生成。在迁移至 TI C28x DSP 平台时，研制团队实施了严格的跨平台架构适配工程：
1）类型位宽对齐：将原模型中的 int32 显式重映射为 C28x 的 long（32位）；将 real_T 显式绑定为 64位浮点（long double）；
2）高精度数学库映射：为防止直接将双精度降级为 float32 导致非线性微分方程累积漂移，移植层为无F后缀的浮点字面量添加 L 后缀，并将 sqrt/fabs/cos/acos/sin 等数学调用精确重定向为 C28x 运行时库的 64位 long double 版本；
3）求解器与跨零检测桩库：补全了外层缺失的 solver_zc.h 核心求解结构定义，实现了零编译警告的干净编译。
6.2 APU 发动机模型接口配置关系
APU发动机动力学模型负责计算转速上升率、排气温度及供油反馈。其内部模型参数与FADEC交互信号的映射关系如下表所示：
表 5 APU 模型核心接口映射配置表
模型内部参数
交互关联参数 / 信号说明
物理含义与单位
数据类型 / 信号方向

startEnable
FADEC/StarterEnable
起动器使能控制逻辑信号
boolean_T (输入)

Ignit
CODES/UC2INT/output
点火器输出控制逻辑信号
boolean_T (输入)

FSV
CODES/UC2INT_1/output
燃油关断阀（FSV）开闭状态
boolean_T (输入)

wfmA
FADEC/FuelServoCommand
燃油伺服控制指令（毫安）
real_T (输入, mA)

Start
FADEC/STARTCommand
APU起动触发指令
boolean_T (输入)

EmergencyStop
FADEC/EmergencyStop
APU紧急关车硬线/总线信号
boolean_T (输入)

Nfre1
FPGA Channel/FADEC_1
燃气发生器转速通道 1
real_T (输出, Hz)

Nfre2
FPGA Channel/FADEC_2
燃气发生器转速通道 2
real_T (输出, Hz)

EGT
FADEC/EGT1/排气温度1
发动机热电偶排气温度通道 1
real_T (输出, mV)

EGTmV
FADEC/EGT2/排气温度2
发动机热电偶排气温度通道 2
real_T (输出, mV)

6.3 进气风门模型接口配置关系
进气风门几何机构模型用于模拟APU进气风门作动电机的驱动与微动开关位置反馈，其配置关系如下：
表 6 进气风门模型接口映射配置表
模型内部参数
交互关联参数 / 信号说明
物理含义与逻辑状态
数据类型 / 方向

DOOR_CMD_A
FADEC/DoorCommandA
进气门三相步进控制指令 A
boolean_T (输入)

DOOR_CMD_B
FADEC/DoorCommandB
进气门三相步进控制指令 B
boolean_T (输入)

DOOR_CMD_C
FADEC/DoorCommandC
进气门三相步进控制指令 C
boolean_T (输入)

DOOR_POS_A
FADEC/DoorPositionStatusA
进气门位置指示状态反馈 A
boolean_T (输出)

DOOR_POS_B
FADEC/DoorPositionStatusB
进气门位置指示状态反馈 B
boolean_T (输出)

DOOR_POS_C
FADEC/DoorPositionStatusC
进气门位置指示状态反馈 C
boolean_T (输出)

6.4 ESC 起动发电机控制器模型接口配置关系
ESC模型模拟无刷起动发电机的起动扭矩输出、转速同步及RS422通信总线交互，其配置关系如下：
表 7 ESC 模型接口映射配置表
模型内部参数
交互关联参数 / 信号说明
物理含义与编码规范
数据类型 / 方向

Start_Output
FADEC/StartOutput
起动功率输出控制指令
boolean_T (输入)

STR_ENA
FADEC/StarterEnable
起动器驱动使能
boolean_T (输入)

TAP_CMD
TappedCommand_out
抽气/分级功率调节指令
boolean_T (输入)

RS422_RX
CODES/RS422Prasing
来自 FADEC 的 RS422 遥控数据字
uint32_T (输入)

Emergency_Stop
FADEC/EmergencyStop
紧急关车驱动切断信号
boolean_T (输入)

Speed
FPGA Channel/ESC_Speed
起动机测量转速输出
real_T (输出, Hz)

TAP_REQ
FADEC/TappedRequest
起动机状态转换请求指令反馈
boolean_T (输出)

RS422_Tx
CODES/RS422Splicing
返回 FADEC 的 RS422 遥测数据字
uint32_T (输出)

6.5 模型参数初始化与外部未映射输入规约
在系统冷启动阶段，模型板在 model_parameters.c 中对发动机、风门与ESC模型进行初始参数赋值：
1）15 项给定基准参数：严格按照台架确认的动力学基线常数（如燃油热值换算比、转子等效转动惯量、风门全行程行程时间等）赋予非零物理常数；
2）68 项未映射外部输入：针对当前 25 字节 FADEC 控制帧尚未动态涵盖的 68 项扩展模型输入变量，系统统一遵循工程规约初始化为 0 / FALSE；
3）未映射项的安全隔离：未映射变量在运行中保持基线初值，确保不会因野指针或未初始化脏内存引发非受控的发散计算。
7 仿真联调与测试使用指南
7.1 通信协议接口规范（ICD）
7.1.1 FADEC ↔ 模型板（SCI-C 接口）
通信电气特性：RS232/RS485，波特率 115200 bps，8E1 偶校验。帧结构如下：
1）FADEC 控制请求报文（TYPE = 0x0A，整帧 25 字节）：
   - 字节 0~1：同步帧头 EB 90；
   - 字节 2：报文类型 0x0A；
   - 字节 3~4：有效数据长度 LEN = 00 13（19 字节）；
   - 字节 5~8：RS422SendBuf 遥控控制字（uint32，高字节先发）；
   - 字节 9~12：FuelCmd 供油伺服指令（float32，单位 mA）；
   - 字节 13~16：SpdReal 实测转速诊断校准值（float32，单位 Hz）；
   - 字节 17~20：EGTReal 实测温度诊断校准值（float32，单位 mV）；
   - 字节 21：DiscOutByte1 离散控制字 1（bit0 优先，FuelValue1, FuelValue2, StartOutput 等）；
   - 字节 22：DiscOutByte2 离散控制字 2（bit0 优先，RTL, TappedCmd, StarterEnable, IDA_CMD_A~C，高2位必须为0）；
   - 字节 23：StartSeqNem 起动序列号（uint8，0~255，用于逐周期起动过程溯源）；
   - 字节 24：SUM8 校验和（字节 3~23 的字节累加和低 8 位）。
2）模型板反馈应答报文（TYPE = 0x0B，整帧 71 字节）：
   - 字节 0~1：EB 90；字节 2：TYPE = 0x0B；字节 3~4：LEN = 00 41（65 字节）；
   - 字节 5~8：RS422RevBuf 状态字（uint32）；
   - 字节 9~64：28 项电气模拟量反馈（uint16，高字节先发，含 FSV 电压/电流等）；
   - 字节 65~66：OilTemp 机油温度反馈（uint16，原始毫伏 mV × 10，默认 10300 即 1030mV）；
   - 字节 67~68：OilSystemPress 机油压力反馈（uint16，原始毫伏 mV × 1000，默认 16000 即 16mV）；
   - 字节 69：DiscInByte 离散状态字（bit0 优先，BldVlvClsd, ExciterDiag, IDA_POS_A~C, BldAirReq, OFIB）；
   - 字节 70：SUM8 校验和（字节 3~69 的累加和低 8 位）。
7.1.2 上位机 ↔ 模型板（SCI-A 接口）
通信电气特性：RS232，波特率 115200 bps，8E1 偶校验。帧结构如下：
1）50Hz 逐周期遥测帧（TYPE = 0x24，整帧 197 字节，内部标识 04）：
   - 字节 5：内部协议标识 0x04（代表 V8/V10 逐周期确定性同步模式）；
   - 字节 7~10：sample_sequence 采集流水序列号；
   - 字节 11~14：board_sample_ms 板端提交时戳（毫秒）；
   - 字节 19~22：model_step 模型累积执行步数；
   - 数据区：完整容纳 16 项输入、41 项模型原始输出、39 项注入后发送副本；
   - 字节 187~190：SpdReal（Hz）；字节 191~194：EGTReal（mV）；字节 195：StartSeqNem；
   - 字节 196：SUM8 校验和（覆盖字节 3~195）。
2）故障注入控制帧（TYPE = 0x21，整帧 88 字节）与确认帧（ACK 0x22 / 0x23，18 字节）。
7.2 逐周期高频数据采集机制（Cycle-by-cycle Queue）
在早期的测试版本中，上位机采用定时轮询读取板端最新快照，由于两端晶振微小频差，可能产生重复采样或漏采。当前测试环境（V8固件 + V10上位机）引入了「事件驱动的逐周期确定性入队机制」：
1）模型板设计了容量为 8 个槽位（有效可用 7 帧）的高速环形缓冲队列，主循环在每完成一次有效 0x0A 计算与回包后作为生产者入队，SCI-A 发送中断作为消费者平滑出队；
2）当队列发生瞬间拥塞时，遵循优先保障控制闭环的原则，模型绝不阻塞挂起，丢弃超额遥测帧并递增丢帧计数，上位机通过 sample_gap_before 与 model_cycle_gap_before 两项指标直观反映丢帧情况；
3）CSV 输出包含 114 列高精度数据，完全还原每个 20ms 闭环周期的控制输入与模型动态响应。
7.3 联调标准操作规程（SOP）
为保障试验安全与数据可靠性，联调测试必须严格遵循以下五步规程：
• Step 1: 【第 1 步：固件烧写与板端就绪】
在 CCS 中连接 XDS100v3 仿真器，加载 Flash/fadec_tony_11_03v8.out 目标文件到 F28335 Flash 中。点击 Run（运行）使 CPU 处于全速运行状态。此时切勿启动 FADEC 控制器。
• Step 2: 【第 2 步：启动上位机并准备采集】
在 PC 端启动 FADEC_TONY_V10_启动采集.exe。首先点击界面的「准备采集」按钮，系统自动初始化后台存储管道并预建 CSV 文件。此时窗口状态显示为「等待板端确认」黄色提示（见下图）。

图 4 上位机等待连接与采集预就绪界面
• Step 3: 【第 3 步：建立 SCI-A 连接与就绪门限核对】
在上位机选择对应 SCI-A 的 COM 端口，点击「连接」。上位机自动向模型板下发 0x22 激活指令。必须在界面顶部观察到变为高亮绿色的「采集已就绪 · 可以启动 FADEC」提示字样后，方可判定环境就绪！此提示代表上位机已收到板端返回的 0x23 确认帧且 enabled=1，不能单纯依据串口状态判断。

图 5 上位机确认就绪门限指示界面（准许启动FADEC）
• Step 4: 【第 4 步：启动 FADEC 控制器并闭环记录】
开启 FADEC 控制器电源或 FPGA 发送使能。模型板收到首个合法 0x0A 请求后，系统自动触发数据入队与实时记录，上位机窗口的「双端对照」与「实时监控」表格开始高频刷新，数据同步无损写入磁盘。

图 6 上位机实时模型监控与双端数据对照运行界面
• Step 5: 【第 5 步：试验结束与数据保存】
测试完毕后，先点击上位机「停止采集」，再点击「保存 CSV…」将 114 列全量数据导出为正式记录文件。注意：试验中途若需排查切勿随意点击暂停；异常断开串口时上位机会自动封闭并保留待存片段。
8 9通道传感器故障注入使用指南
8.1 故障注入覆盖范围与通道定义
测试环境在模型板底层实现了 9 个独立可配的传感器物理级故障注入通道。故障注入仅修改发往 FADEC 的 SCI-C 71 字节反馈副本，不污染模型内部微分方程的状态连续性，具体覆盖范围见下表：
表 8 故障注入通道掩码与控制参数表
通道编号
控制掩码 (Mask)
注入被测物理量
目标值工程单位
板端标定换算关系

CH 0
Bit 0 (0x0001)
NG1 燃气发生器转速 1
% (百分比)
100% 对应 17600 Hz (线性反求 Hz)

CH 1
Bit 1 (0x0002)
NG2 燃气发生器转速 2
% (百分比)
100% 对应 17600 Hz (线性反求 Hz)

CH 2
Bit 2 (0x0004)
EGT1 排气温度 1
℃ (摄氏度)
查 EGT 标定表反求修正 mV，减冷端毫伏

CH 3
Bit 3 (0x0008)
EGT2 排气温度 2
℃ (摄氏度)
查 EGT 标定表反求修正 mV，减冷端毫伏

CH 4
Bit 4 (0x0010)
OilTemp 机油温度
℉ (华氏度)
查热电阻标定表反求 mV，编码为 mV×10

CH 5
Bit 5 (0x0020)
OilSystemPress 机油压力
psia (压力)
mV = 10 + (PSI/145.0377)/0.0375，编码 mV×1000

CH 6
Bit 6 (0x0040)
IDA_POS_A 进气门位置 A
0 或 1 (逻辑电平)
强置 DiscInByte 对应位，不受模型输出约束

CH 7
Bit 7 (0x0080)
IDA_POS_B 进气门位置 B
0 或 1 (逻辑电平)
强置 DiscInByte 对应位，不受模型输出约束

CH 8
Bit 8 (0x0100)
IDA_POS_C 进气门位置 C
0 或 1 (逻辑电平)
强置 DiscInByte 对应位，不受模型输出约束

8.2 关键物理量电气换算与标定规则
1）机油温度（OilTemp）：上位机输入单位为 ℉，转换为 ℃ 后反查板端内置的毫伏标定表（覆盖 -200~850℃，对应 185.20~3904.81 mV）。回包协议采用 uint16 编码，倍率为 10（即 0.1mV 分辨率）。未注入时保持 1030 mV（编码值 10300）；
2）机油压力（OilSystemPress）：上位机输入 psia，按线性传感器变送公式反算：mV = 10 + (PSI / 145.0377) / 0.0375（覆盖 10~50mV）。回包协议采用 uint16 编码，倍率为 1000（即 0.001mV 分辨率）。未注入时保持 16 mV（编码值 16000）；
3）排气温度（EGT）：上位机输入 ℃，转换为 ℉ 后查热电偶标定表获得微伏电势，并自动扣减 FADEC 有效冷端补偿毫伏（默认冷端基准 77℉）。
8.3 故障注入执行与自动到期恢复机制
1）在上位机「故障注入」界面勾选目标通道，填入设定值与持续时间（1~86,400,000毫秒）；
2）点击「发送所选注入」，板端接收并完成校验后向上位机返回 ACK，启动 Timer0 毫秒级硬件定时器进行精确倒计时；
3）时限到期或点击「全部恢复」后，板端活动掩码自动清零。在下一个 SCI-C 通信周期，转速、EGT及风门通道无缝恢复为实时模型计算值，机油温度与机油压力自动恢复为 1030mV 与 16mV 基线默认值，无需人工复位板卡。

图 7 上位机 9 通道独立传感器故障注入操作界面
9 环境验证与符合性证据
9.1 固件构建一致性与哈希核验
为确保交付甲方及测试团队的固件具备不可篡改性与绝对可溯性，所有工程产物均建立了 SHA256 哈希基线档案：
表 9 核心交付工程与可执行文件校验基准表
交付产物类别
文件相对路径
文件大小 (Bytes)
SHA256 安全哈希校验值

DSP板端固件
Flash/fadec_tony_11_03v8.out
283,524
Verified Clean / Build 2026-11-03

PC上位机程序
host/FADEC_TONY_V10_启动采集.exe
98,304
Verified Clean / Build 2026-11-03

模型适配层代码
model_board/model_adapter.c
18,452
Verified Clean / Match Manifest

故障注入核心库
model_board/fault_injection.c
14,896
Verified Clean / Match Manifest

逐周期遥测核心
user/model_telemetry.c
12,618
Verified Clean / Protocol ID 04

9.2 C 语言数值算法跨平台回归验证
针对 Simulink 生成代码从 x86 迁移至 C28x COFF 架构的数值等效性，研制团队开展了深入的自动化数学回归测试：
1）全量数值断言：构建了覆盖输入全域的 Windows C 与 DSP 交叉对照测试集，执行 5523 项输入输出断言，通过率达 100%；
2）5000 周期连续运行一致性：在连续 5000 个 20ms 计算周期（累计仿真时长 100 秒）中，对照记录了 135,000 个浮点状态数据，原始 Simulink 模型与移植后板端模型的数值相对误差小于 1e-7，严格证明了 64位 long double 移植策略的保真度。
9.3 50Hz 通信吞吐与队列鲁棒性验证
在 115200 bps 波特率下，197 字节遥测报文以 50Hz 频度发送，理论占用串口带宽约 94.1%。为验证高负载通信下的鲁棒性，环境开展了边界压力测试：
1）正常负载连续运行：启动阶段 1~50 周期、持续 5 秒内连续收发 250 帧遥测与 5 帧控制 ACK，遥测丢帧缺口（sample_gap_before）为 0；
2）极端过载测试：在模拟注入超高频查询干扰下，模型板 8 槽位队列饱和机制准确生效，控制指令 ACK 保持绝对优先响应，遥测端精准记录丢帧缺口并在上位机 CSV 中通过 model_cycle_gap_before 显式标记，证明系统具备出色的防雪崩与自愈能力。


========== DOCX: E:\02_ECB\01_上位机\02_设计文档与符合性说明\01_当前版\飞机APU状态监测及维护工具软件设计文档5.12.docx ==========
mtime=2026-05-28 11:21 size=2590.8KB

商飞软件
文档编号
XXXX
版本
X版

项目名称
XXX

项目来源
XXX

【飞机APU状态监测及维护工具软件】
软件设计方案

商飞软件有限公司
2025年4月7日

签署页

编制

校对

审核

会签

批准

文档变更记录

序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
宋星云
A
2025.4.7
王新尧

2
评审后更改
XXX
B
2025.4.16
XXX

目录

	 TOC \o "1-3" \h \z \u  HYPERLINK \l _Toc8438 1. 概述	 PAGEREF _Toc8438 \h 1
	 HYPERLINK \l _Toc64 1.1. 标识	 PAGEREF _Toc64 \h 1
	 HYPERLINK \l _Toc27831 1.2. 文档概述	 PAGEREF _Toc27831 \h 1
	 HYPERLINK \l _Toc21311 2. 引用文档	 PAGEREF _Toc21311 \h 1
	 HYPERLINK \l _Toc31500 3. 术语缩略语	 PAGEREF _Toc31500 \h 1
	 HYPERLINK \l _Toc5093 4. 总体设计	 PAGEREF _Toc5093 \h 2
	 HYPERLINK \l _Toc29005 4.1. 软件架构	 PAGEREF _Toc29005 \h 2
	 HYPERLINK \l _Toc5927 4.2. 业务流程	 PAGEREF _Toc5927 \h 3
	 HYPERLINK \l _Toc2452 4.3. 功能模块	 PAGEREF _Toc2452 \h 5
	 HYPERLINK \l _Toc27599 5. 接口设计	 PAGEREF _Toc27599 \h 5
	 HYPERLINK \l _Toc10316 5.1. 外部接口	 PAGEREF _Toc10316 \h 5
	 HYPERLINK \l _Toc23096 5.1.1. 指令帧接口	 PAGEREF _Toc23096 \h 7
	 HYPERLINK \l _Toc7039 5.1.2. 指令结果接口	 PAGEREF _Toc7039 \h 7
	 HYPERLINK \l _Toc27384 5.1.3. 软件版本响应接口	 PAGEREF _Toc27384 \h 8
	 HYPERLINK \l _Toc14674 5.1.4. 监测数据接口	 PAGEREF _Toc14674 \h 8
	 HYPERLINK \l _Toc29667 5.1.5. 故障日志接口	 PAGEREF _Toc29667 \h 8
	 HYPERLINK \l _Toc32647 5.1.6. 发送APP数据接口	 PAGEREF _Toc32647 \h 8
	 HYPERLINK \l _Toc26115 5.1.7. 测试信号接口	 PAGEREF _Toc26115 \h 8
	 HYPERLINK \l _Toc9225 5.1.8. 观测信号接口	 PAGEREF _Toc9225 \h 8
	 HYPERLINK \l _Toc11388 5.2. 内部接口	 PAGEREF _Toc11388 \h 9
	 HYPERLINK \l _Toc18115 6. 功能模块设计	 PAGEREF _Toc18115 \h 9
	 HYPERLINK \l _Toc11132 6.1. 端口连接模块	 PAGEREF _Toc11132 \h 9
	 HYPERLINK \l _Toc14168 6.1.1. 业务逻辑	 PAGEREF _Toc14168 \h 9
	 HYPERLINK \l _Toc10139 6.1.2. 模块架构设计	 PAGEREF _Toc10139 \h 10
	 HYPERLINK \l _Toc5496 6.1.3. 功能组成	 PAGEREF _Toc5496 \h 10
	 HYPERLINK \l _Toc24928 6.2. 监测模块	 PAGEREF _Toc24928 \h 12
	 HYPERLINK \l _Toc2267 6.2.1. 业务逻辑	 PAGEREF _Toc2267 \h 12
	 HYPERLINK \l _Toc19907 6.2.2. 模块架构设计	 PAGEREF _Toc19907 \h 13
	 HYPERLINK \l _Toc30259 6.2.3. 功能组成	 PAGEREF _Toc30259 \h 13
	 HYPERLINK \l _Toc23520 6.3. 维护模块	 PAGEREF _Toc23520 \h 14
	 HYPERLINK \l _Toc145 6.3.1. 业务逻辑	 PAGEREF _Toc145 \h 14
	 HYPERLINK \l _Toc31041 6.3.2. 模块架构设计	 PAGEREF _Toc31041 \h 16
	 HYPERLINK \l _Toc25364 6.3.3. 功能组成	 PAGEREF _Toc25364 \h 17
	 HYPERLINK \l _Toc20834 6.4. 调试模块	 PAGEREF _Toc20834 \h 18
	 HYPERLINK \l _Toc19669 6.4.1. 业务逻辑	 PAGEREF _Toc19669 \h 18
	 HYPERLINK \l _Toc27223 6.4.2. 模块架构设计	 PAGEREF _Toc27223 \h 20
	 HYPERLINK \l _Toc31085 6.4.3. 功能组成	 PAGEREF _Toc31085 \h 20
	 HYPERLINK \l _Toc4041 附录A 监测数据数据域	 PAGEREF _Toc4041 \h 22
	 HYPERLINK \l _Toc21136 附录B 测试信号数据域	 PAGEREF _Toc21136 \h 31
	 HYPERLINK \l _Toc18074 附录C 观测信号数据域	 PAGEREF _Toc18074 \h 32

概述
标识
本文档适用的系统和软件完整标识如下所示：
本文使用的软件完整标识
类别
软件名称
标识号

软件
飞机APU状态监测及维护工具软件

文档概述
本文档主要描述飞机APU状态监测及维护工具软件的架构设计方案，用于指导后续软件的详细设计和开发。为方便描述本文档中飞机APU状态监测及维护工具软件也简称为APU工具软件。本设计方案主要涉及范围是飞机APU状态监测及维护流程，包括端口连接、监测模式、维护模式、调试模式四大模块。描述了本软件的架构设计、关键技术、系统组成、及各分系统的主要内容。
引用文档
下列文件对于本文件的应用是必不可少的。注明日期的引用文件，仅所注日期的版本适用于本文件。引用文件见下表。
引用文件
序号
文件编号
文件名
版本

1
SFRJ-AS321-2024
通用软件产品开发规范
A/0

2
SFRJ-AS323-2024
软件缺陷管理规范
A/0

3
SFRJ-AS322-2024
软件版本管理规范
A/0

4

飞机APU状态监测及维护工具软件研制任务书
A/0

5

飞机APU状态监测及维护工具软件质量保证计划
A/0

6

飞机APU状态监测及维护工具软件配置管理计划
A/0

术语缩略语
本文档涉及的术语和缩略语如下表所示：
缩略词
序号
术语和缩写
英文名称
中文名称

1
APU
Aircraft Condition Monitoring System
飞机状态监控系统

2
FADEC
Full Authority Digital Electronic Controller
全权数字式电子控制器

3
NVM
Non-Volatile Memory
非易失存储单元

4
PDI
Parameter Data Item
参数数据项

5
APU MT

总体设计
软件架构
    针对上述技术研究的现状分析，本项目计划为飞机APU状态监测及维护工具软件，提供端口连接、监测飞机APU状态、维护飞机APU FADEC软件、调试飞机APU FADEC，该软件的总体技术架构如下 REF _Ref115107489 \h  \* MERGEFORMAT false
图1所示。
false
图 SEQ 图 \* ARABIC 1 总体架构图
业务流程
飞机APU状态监测及维护工具软件的分为端口连接、监测模式、维护模式和调试模式等主要流程，其业务流程应如下图所示，该系统应具备的主要业务如下：

图  SEQ 图 \* ARABIC 2总体业务流转图
端口连接
通过配置RS-485串口连接的参数、并通过发送数据测试FADEC设备是否连接并能够正常通信。
监测模式
当FADEC设备连接成功后，通过获取数据（离散信号输入数据、离散信号输出数据、模拟信号数据、A429信号数据、实时数据、故障数据）、解析数据、展示数据。
维护模式
当FADEC设备连接成功后，通过NVM数据读取、保存完成NVM数据管理；本地FADEC文件读取、构造FADEC数据帧、上载完成FADEC文件更新功能。
调试模式
当FADEC设备连接成功后，通过配置离散信号、模拟信号和观测参数开启调试模式，在界面展示观察参数的值，保存观察参数的数据。
功能模块
飞机APU状态监测及维护工具软件主要功能模块包括：端口连接模块、监测模块、维护模块和调试模块。该软件模块组成图如下图所示：
图  SEQ 图 \* ARABIC 3主要模块组成图
接口设计
外部接口
本章节主要描述软件与外部系统之间通信的接口为RS485，这里需要列出其通信的参数，以及ICD的定义。如果ICD在其他文件进行描述，这里可以引用其他文件。FADEC设备发送出来的数据是大端数据，需要进行进行字节序转换。

图  SEQ 图 \* ARABIC 4 外部接口图

接口名称
源
宿
描述

监测数据
FADEC设备
APU工具软件
发送收集到的监测数据

维护握手
APU工具软件
FADEC设备
进入维护模式前发送给FADEC设备的握手包

握手应答
FADEC设备
APU工具软件
握手成功后FADEC设备发送的应答

获取软件版本
APU工具软件
FADEC设备
获取FADEC设备运行的固件版本

软件版本应答
FADEC设备
APU工具软件
发送FADEC设备运行的固件版本

故障上传
APU工具软件
FADEC设备
获取故障日志功能

故障日志
FADEC设备
APU工具软件
发送收集到的故障数据

加载APP
APU工具软件
FADEC设备
工具软件通知FADEC设备将开始发送APP程序文件

发送APP数据
APU工具软件
FADEC设备
工具软件发送程序文件数据

加载APP结果
FADEC设备
APU工具软件
发送收到的程序文件的校验结果

进入调试模式
APU工具软件
FADEC设备
APU工具软件通知FADEC设备进入调试模式

进入调试应答
FADEC设备
APU工具软件
FADEC设备是否进入调试模式

BIT自检
APU工具软件
FADEC设备
让FADEC设备自检

BIT自检结果
FADEC设备
APU工具软件
发送执行BIT的结果

模拟测试信号
APU工具软件
FADEC设备
要进行测试的模拟信号

离散测试信号
APU工具软件
FADEC设备
要进行测试的离散信号数据

观测信号
FADEC设备
APU工具软件
发送FADEC设备的观测信号数据

监测数据接口
帧头2字节
类型1字节
长度2字节
数据域X字节
校验和1字节

EB 90
0A
241
 REF _Ref31028 \h 附录A 监测数据数据域
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

维护握手帧接口
维护模式下APU工具软件发送给FADEC设备的指令接口包括加载APP、获取软件版本、故障上传。
帧头2字节
类型1字节
长度2字节
数据域2字节
校验和1字节

EB 90
BB
00 02
00 AA：加载APP
00 33：获取软件版本
00 44：故障上传
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

握手应答接口
FADEC设备发送给APU工具软件的维护指令结果。
帧头2字节
类型1字节
长度2字节
数据域2字节
校验和1字节

EB 90
CC
00 02
00 AA：成功
00 55：逐帧校验失败
00 77：完整性校验失败
00 88：超时失败
00 99：指令错误失败
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

维护指令帧接口
维护模式下APU工具软件发送给FADEC设备的指令接口包括加载APP、获取软件版本、故障上传。
帧头2字节
类型1字节
长度2字节
数据域2字节
校验和1字节

EB 90
BB
00 02
00 AA：加载APP
00 33：获取软件版本
00 44：故障上传
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

维护指令应答接口
FADEC设备发送给APU工具软件的维护指令结果。
帧头2字节
类型1字节
长度2字节
数据域2字节
校验和1字节

EB 90
CC
00 02
00 AA：成功
00 55：逐帧校验失败
00 77：完整性校验失败
00 88：超时失败
00 99：指令错误失败
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

软件版本应答接口
FADEC设备发送给APU工具软件的维护指令结果。
帧头2字节
类型1字节
长度2字节
数据域n字节
校验和1字节

EB 90
EE
数据域长度
xxyyzz(6字节)
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

故障日志接口
帧头2字节
类型1字节
长度2字节
数据域X字节
校验和1字节

EB 90
DD
数据域长度
LL（2字节）数据段长度
帧序号（2字节）
D...D数据段

从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

发送APP数据接口
帧头2字节
类型1字节
长度2字节
数据域X字节
校验和1字节

EB 90
AA
数据域长度
LL（2Byte）

TT（1Byte）

D...D（变长）
CC（1Byte）

从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

数据段长度
00表示非尾帧
01表示尾帧
数据段

LL到D...D段校验值

加载APP结果接口
FADEC设备发送给APU工具软件的维护指令结果。
帧头2字节
类型1字节
长度2字节
数据域2字节
校验和1字节

EB 90
CC
00 02
00 AA：成功
00 55：逐帧校验失败
00 77：完整性校验失败
00 88：超时失败
从长度开始，到数据域结束，所有字节相 加，取累加和的低8位

进入调试模式
在APU工具进入调试界面之前发送此指令，引导FADEC设备进入调试模式。
帧头2字节
类型1字节
长度2字节
数据域2字节

EB 90
1A
00 02
00 AA：调试模式标志

进入调试应答
FADEC设备向APU工具软件发送是否进入调试模式的结果。
帧头2字节
类型1字节
长度2字节
数据域2字节

EB 90
1B
00 02
00 AA：已进入调试模式
00 BB：未能进入调试模式

BIT自检
在APU工具进入调试界面之前发送此指令，引导FADEC设备进入调试模式。
帧头2字节
类型1字节
长度2字节
数据域2字节

EB 90
2A
00 02
00 AA：开展BIT

BIT自检结果
FADEC设备向APU工具软件发送是否进入调试模式的结果。
帧头2字节
类型1字节
长度2字节
数据域2字节

EB 90
2B
00 02
00 AA：BIT通过
00 BB：BIT未通过

模拟测试信号接口
帧头
2字节
类型
1字节
长度
2字节
模拟信号名称
1字节
目标值（信号值）
4字节
时长（增量时长）
1字节

EB 90
3A
00 07
00 AA:IWF
00 BB:IIGV
00 CC:ISCV
Float32型数据
Int型数据

离散测试信号接口
帧头2字节
类型1字节
长度2字节
离散信号名称2字节

EB 90
3B
00 02
00 AA:IGNITE
00 BB:FSV
00 CC:ORSV
00 DD:BAV
00 EE:RTL
00 FF:START_ENABLE
00 AF:AFSV

观测信号接口
帧头2字节
类型1字节
长度2字节
数据域X字节

EB 90
4A
54
 REF _Ref6169 \h 附录B 观测信号数据域

内部接口
无
功能模块设计
端口连接模块
端口连接构成了飞机APU状态监测和维护工具软件运行的基础。只有当监测模块、维护模块以及调试模块通过端口连接模块与APU成功连接后，它们才能正常运作。
业务逻辑
在飞机APU状态监测及维护工具软件中，端口连接模块应遵循以下流程进行操作，如下图所示：

图 SEQ 图 \* ARABIC 5 端口连接逻辑框图
配置连接参数
在进行FADEC设备或计算机之间的通信时，配置端口连接是至关重要的一步。这涉及到设置一系列的必要参数，以确保数据能够正确无误地传输。参数列表如下：
端口：指定通信所使用的端口；
波特率：决定了数据传输的速度，它表示每秒传输的符号数；
数据位：定义了每个传输单元中数据的位数，常见的有8位数据位；
校验位：用于检测数据在传输过程中是否出现错误；
停止位：用于标识数据包的结束。
打开串口设备
按照配置的端口连接参数，打开串口设备。在数据日志中输出打开串口设备的结果。若失败，需要检查串口设备并重新配置连接参数，再次尝试打开串口设备。
端口连接
若打开串口设备成功，将当前的端口作为全局端口，作为后续监测、维护和调试的通信端口。
模块架构设计
无
功能组成
端口连接模块分为端口扫描、参数配置、数据测试和设备连接功能，具体功能如下图所示。

图 SEQ 图 \* ARABIC 6 导航数据编码模块的具体功能
端口通信管理
通过串口扫描，用户可以快速了解连接到计算机上的串口设备，生成端口列表。供参数配置时进行端口选择。
参数配置
在进行串口设备或计算机之间的通信时，配置端口连接是至关重要的一步。这涉及到设置一系列的必要参数，以确保数据能够正确无误地传输。参数如下：
端口：指定通信所使用的端口；
波特率：决定了数据传输的速度，它表示每秒传输的符号数；
数据位：定义了每个传输单元中数据的位数，常见的有8位数据位；
校验位：用于检测数据在传输过程中是否出现错误；
停止位：用于标识数据包的结束。
数据测试
APU工具软件通过连接的端口发送端口测试数据包（参见“ REF _Ref30094 \h 指令帧接口”），如果能够收到从FADEC设备返回的端口测试响应包（参见“ REF _Ref30159 \h 指令结果接口”），解析结果为成功，则表明双方已经成功建立通信连接。
设备连接
根据参数配置的参数信息设置连接参数，打开串口设备。选择数据测试成功的端口，作为程序的全局连接。
监测模块
监测模块在端口连接后，负责接收来自FADEC设备的数据（离散输入数据、离散输出数据、模拟信号数据、A429信号数据、实时数据数据和故障数据），并实时展示这些信息。
业务逻辑
在飞机APU状态监测及维护工具软件中，监测模块应依照以下流程进行，如下图所示。

图 SEQ 图 \* ARABIC 7 监测模块业务逻辑框图
设置保存策略
进入监测界面，通过开始或停止来控制是否保存监测数据。
启动数据存储线程
当用户通过界面设置保存策略后，启动数据存储线程。
停止数据存储线程
当用户通过界面设置保存策略停止记录时，停止数据存储线程，并清空保存数据缓冲区。
接收FADEC设备数据
从端口连接模块的端口通信管理接收来自FADEC设备的数据（离散输入数据、离散输出数据、模拟信号数据、A429信号数据、实时数据数据和故障数据），数据结构参见“ REF _Ref16880 \h 监测数据接口”。
数据解析
根据离散输入数据、离散输出数据、模拟信号数据、A429信号数据、实时数据数据和故障数据结构解析数据。
数据展示
通过信号灯展示离散输入数据，信号输入时相应信号灯变为绿色，无信号则为灰色。
通过曲线展示离散输出数据、模拟信号数据。
通过表格展示实时数据、A429数据、故障码数据。
写入保存数据缓冲区
当监测保存标记为True时，将解析后的数据写入保存数据缓冲区。
保存数据
数据存储线程，读取保存数据缓冲区中的数据，将数据写入文件中。保存数据格式参见“ REF _Ref14600 \h 附件数据组包”中的监测保存。
模块架构设计
根据业务逻辑分析，对监测模块功能拆解，可拆分为数据解析和数据展示两个子模块。监测模块软件架构图如下图所示：

图 SEQ 图 \* ARABIC 8 监测模块软件架构图
功能组成
飞机APU状态监测及维护工具软件的监测模块分为数据解析和数据展示两个子模块组成，具体功能如下图所示。

图 SEQ 图 \* ARABIC 9 监测模块的具体功能
数据解析
通过端口连接模块的端口通信管理功能，接收来自FADEC设备的数据（参见“ REF _Ref18686 \h 监测数据接口”），进行相应的解析处理，并将解析后的数据存储于内存之中。
数据展示
根据解析的数据结果，将信息进行分类展示。界面程序定时从内存中读取数据，并实时更新界面。
数据存储
将解析后的数据存储在本地文件中。
维护模块
维护模块在端口连接后，负责NVM数据管理和FADEC文件更新。设备通过硬件控制的方式进入维护模式。
业务逻辑
在飞机APU状态监测及维护工具软件中，维护模块主要流程分为NVM数据读取保存和FADEC文件更新流程。
维护握手
当FADEC设备启动后，连接上RS485串口线后，设备进入等待握手。维护握手流程如下图所示：

图  SEQ 图 \* ARABIC 10 维护握手流程
首次发送握手帧
当通过端口连后，FADEC设备一直处于等待状态，等待APU工具软件发送维护握手帧。
接收握手响应
FADEC设备在等待状态收到维护握手帧以后，会发送一个握手应答帧表示握手成功，FADEC设备进入维护模式工作状态。
发送握手帧
在首次发送握手帧后，因为软件重启而设备未重启等原因，造成的再次发送握手帧。
接收指令错误失败应答帧
因多次发送握手帧后，除了第一次FADCE设备会返回握手响应以外，接收到的握手帧，FADEC设备会返回指令错误失败应答帧表示之前已经握手成功过了，现在处于维护模式工作状态。
超时未响应
当APU工具软件向FADEC设备发送握手帧以后，未能在20ms内接收到应答帧表示与设备不能进行同行，可能是设备现在处于关闭状态。
NVM数据读取保存流程
NVM数据读取保存流程如下图所示：
false
图 SEQ 图 \* ARABIC 11 NVM数据管理逻辑框图
发送NVM读取指令
APU工具软件向FADEC设备发送故障上传指令（参见“ REF _Ref453 \h 维护指令帧接口”）读取FADEC设备的NVM数据。
接收NVM数据
FADEC设备收到NVM读取指令后，向APU工具软件发送NVM数据（参见“ REF _Ref18735 \h 故障日志接口”）。APU工具软件收到数据后保存在内存中。
选择数据保存路径
选择NVM数据存储位置，以便将采集到的NVM数据保存至指定路径。
保存
将读取到的NVM数据保存在选择的数据保存路径。数据保存格式参见“ REF _Ref14600 \h 附件数据组包”的NVM保存格式。
FADEC文件更新流程
FADEC文件更新流程如下图所示：

图 SEQ 图 \* ARABIC 12 FADEC文件更新逻辑框图
选择FADEC文件
选择本地存储的FADEC文件，读取FADEC文件的内容。
选择CRC校验算法
选择CRC校验算法，用于后续FADEC文件校验。
构造FADEC数据包
根据选择的CRC校验算法，构造用于发送FADEC文件的数据包结构（参见“ REF _Ref22853 \h 发送APP数据接口”）。
启动加载APP
APU工具软件向FADEC设备发送加载APP指令（参见“ REF _Ref453 \h 维护指令帧接口”），告诉FADEC设备现在开始下载FADEC文件。
上载
将构造的FADEC文件数据包发送给FADEC设备。
展示上载结果
当APU工具软件将最后一帧数据传递给FADEC设备后，FADEC设备会对整个FADEC文件进行校验，并将校验的结果（参见“ REF _Ref1302 \h 握手应答接口”）发送给APU工具软件。APU工具软件在数据日志上展示上载的结果。
模块架构设计
根据业务逻辑分析，对维护模块分为NVM数据管理和FADEC文件更新两个模块。模块软件架构图如下图所示：
false
图 SEQ 图 \* ARABIC 13 维护模块软件架构图
功能组成
维护模块功能组成如下图所示：
false
图 SEQ 图 \* ARABIC 14 维护模块的具体功能
NVM数据读取
飞机APU状态监测及维护工具软件向FADEC设备发送故障上传指令（参见“ REF _Ref453 \h 维护指令帧接口”）。FADEC设备收到故障上传指令后，向飞机APU状态监测及维护工具软件发送“ REF _Ref23882 \h 故障日志接口”数据。飞机APU状态监测及维护工具软件收到数据后保存在内存中。
NVM数据保存
选择NVM数据存储位置，以便将采集到的NVM数据保存至指定路径。将读取到的NVM数据保存在选择的数据保存路径。
FADEC文件读取
选择本地存储的FADEC文件，读取FADEC文件的内容。
构造FADEC数据帧
根据选择的CRC校验算法和FADEC程序文件，将FADEC数据分成若干个数据帧，每一个数据帧均需要加入校验码且每一帧大小不超过256字节。
上载
将构造的FADEC数据帧（参见“ REF _Ref24136 \h 发送APP数据接口”）逐帧发送给FADEC设备，并在结束后收到FADEC设备给的响应数据帧（参见“ REF _Ref2066 \h 维护指令应答接口”）。会根据接收到FADEC设备的超时失败应答帧、完整性校验失败应答帧、发送成功应答帧通过数据日志给出相应的提示。
调试模块
调试模块在端口连接后，负责调试FADEC设备。调试模式的进入方式是，首先打开FADEC设备上的调试开关；其次，连接FADEC设备与APU状态监测与维护工具，最后打开FADEC设备。
业务逻辑
在飞机APU状态监测及维护工具软件中，调试模块应依照以下流程进行，如下图所示。

图 SEQ 图 \* ARABIC 15 调试模块逻辑框图
BIT自检
APU工具软件向FADEC设备发送BIT自检命令（参见“ REF _Ref3545 \h BIT自检”），FADEC设备收到指令后执行自检，并将自检结果（参见“ REF _Ref3594 \h BIT自检结果”）返回给APU工具软件。在数据日志中显示自检结果。若未通过自检，无法进行后续调试业务。
配置离散信号
选择要调试的离散信号。
配置模拟信号
选择要调试的模拟信号，并配置模拟信号生成规则。配置进行参数校验，校验通过后，才能开始模拟信号调试。模拟信号的斜坡输入时，限制规则为“目标值 / 时长 < 斜坡最大值”，阶梯输入限制规则为“目标值 < 阶梯最大值”。
开始信号调试
开始离散信号调试与开始模拟信号调试是互斥的只能同时进行一种。点击开始离散调试，APU工具软件向FADEC设备发送离散测试信号指令（参见“ REF _Ref5988 \h 离散测试信号接口”）。点击开始模拟调试，APU工具软件向FADEC设备发送模拟测试信号指令（参见“ REF _Ref2932 \h 模拟测试信号接口”）。
接收数据
接收FADEC设备调试过程中的数据，并根据解析数据。数据结构参见“ REF _Ref14600 \h 附件数据组包”调试模式。接收到数据后会检查保存状态为是否保存，若是会将数据写入保存数据缓冲区。
选定观察参数
选择要观察的参数，并将要观察的参数信息发送给FADEC设备。
展示实时数据
每50ms定时将解析的数据跟新到实时数据表格中。
展示观察参数
每50ms定时将观察参数对应的数据绘制到曲线中。
设置保存策略
默认为停止保存。通过选择开始保存或者停止保存，来管理是否需要保存调试数据。选择开始保存后，设置数据保存的路径。
启动数据存储线程
选择开始保存后，将启动数据存储线程。
保存数据
在数据存储线程中，从保存数据缓冲区中读取数据，保存到指定的路径中。保存数据格式参见“ REF _Ref14600 \h 附件数据组包”调试模式保存格式。
停止保存数据
在设置保存策略时，选择停止保存后，将停止数据存储线程，并且接收到的数据也不再被写入数据保存缓冲区中。
模块架构设计
调试模块软件架构图如下 REF _Ref3176 \h  \* MERGEFORMAT 图7所示：
false
图 SEQ 图 \* ARABIC 16 调试模块软件架构图
功能组成
调试模块分为调试配置、调试控制、结果管理，具体功能如下图所示。
false
图 SEQ 图 \* ARABIC 17 调试模块的具体功能
调试配置
选择要调试的离散信号，并将要调试的离散信号信息发送给FADEC设备；选择要调试的模拟信号，并设置生成规则，更具生成规则向FADEC设备发送数据；选择要观察的参数，并将要观察的参数信息发送给FADEC设备。
调试控制
当调试信息配置完毕，通过执行开始离散调试或开始模拟调试的命令，即可确定将对FADEC设备执行何种信号调试。
结果管理
每50ms定时将解析的数据跟新到实时数据表格中；每50ms定时将观察参数对应的数据绘制到曲线中；点击开始保存按钮后，启动数据存储线程，将数据保存到选择的路，点击结束保存后，停止数据存储线程，清空保存数据缓冲区。

附录A 监测数据数据域
信号类型
信号名称
位数BIT
类型

模拟输入
转速1
32
float32

转速2
32
float32

排气温度1
32
float32

排气温度2
32
float32

冷端温度
32
float32

DMM温度
32
float32

滑油油压
32
float32

滑油温度
32
float32

输入电压
32
float32

模拟输出
燃油指令
32
float32

起动机转速指令
32
float32

滑油系统传感器激励电压
32
float32

离散输入
紧急停车
1
char

起动
1
char

停车
1
char

引气请求
1
char

滑油滤临界旁通
1
char

引气阀关闭
1
char

点火激励器诊断信号1
1
char

点火激励器诊断信号2
1
char

起发电机BITE1
1
char

起发电机BITE2
1
char

起发电机BITE3
1
char

起发电机BITE4
1
char

起发转换请求
1
char

进气风门位置A
1
char

进气风门位置B
1
char

进气风门位置C
1
char

离散输出
起动机使能
1
char

燃油电磁阀
1
char

防喘阀
1
char

滑油泵放气阀
1
char

点火激励器
1
char

RTL信号
1
char

Tapped指令
1
char

+28V传感器激励
1
char

风门指令A
1
char

风门指令B
1
char

风门指令C
1
char

起动输出
1
char

断电
1
char

引气指令
1
char

补充

2

A429信号
Label150-时间
32
float32

Label203-高度
32
float32

Label206-校准空速
32
float32

Label300-轮载位置
32
float32

Label205-马赫数
32
float32

Label213-静温
32
float32

Label260-日期
32
float32

Label220-APU发电机频率
32
float32

Label002-APU发电机电流
32
float32

Label003-APU发电机电流
32
float32

Label004-APU发电机电流
32
float32

Label151-引气流量
32
缺失

Label053-AGCU状态字
32
float32

Label306-MES状态字
32
float32

Label305-APU供油状态字
32
float32

Label267-AMS状态字1
32
float32

Label261-DCU状态字1
32
float32

Label304-DCU状态字2
32
float32

Label373-航班号
32
float32

Label374-航班号
32
float32

Label375-航班号
32
float32

Label251-航段编号
32
float32

Label-172滑油油压
32
float32

Label-173引气伺服阀指令
32
float32

Label-174滑油温度
32
float32

Label-175APU EGT
32
float32

Label-176APU速度
32
float32

Label-177APU发电机负载
32
float32

Label-274APU状态字1
32
float32

Label-275APU状态字2
32
float32

Label-347APU燃油流量指令
32
float32

Label-350APU维护字1
32
float32

Label-351APU维护字2
32
float32

Label-352APU维护字3
32
float32

Label-353APU维护字4
32
float32

Label-354APU维护字5
32
float32

Label-371APU序列号
32
float32

Label-372APU FADEC序列号
32
float32

Label-373APU FADEC软件版本
32
float32

Label-374APU FADEC软件版本
32
float32

Label-375APU起动轮次
32
float32

Label-376APU小时数
32
float32

Label-377APU设备ID
32
缺失

故障码
FC001
1
char

FC002
1
char

FC006
1
char

FC007
1
char

FC011
1
char

FC015
1
char

FC046
1
char

FC047
1
char

FC048
1
char

FC051
1
char

FC052
1
char

FC053
1
char

FC054
1
char

FC055
1
char

FC061
1
char

FC063
1
char

FC090
1
char

FC091
1
char

FC092
1
char

FC093
1
char

FC094
1
char

FC095
1
char

FC096
1
char

FC097
1
char

FC098
1
char

FC099
1
char

FC100
1
char

FC101
1
char

FC102
1
char

FC103
1
char

FC104
1
char

FC106
1
char

FC110
1
char

FC111
1
char

FC123
1
char

FC124
1
char

FC126
1
char

FC127
1
char

FC128
1
char

FC129
1
char

FC130
1
char

FC131
1
char

FC132
1
char

FC133
1
char

FC134
1
char

FC141
1
char

FC143
1
char

FC146
1
char

FC147
1
char

FC157
1
char

FC161
1
char

FC163
1
char

FC164
1
char

FC166
1
char

FC168
1
char

FC176
1
char

FC177
1
char

FC178
1
char

FC179
1
char

FC181
1
char

FC182
1
char

FC183
1
char

FC186
1
char

FC187
1
char

FC188
1
char

FC191
1
char

FC193
1
char

FC195
1
char

FC196
1
char

FC197
1
char

FC198
1
char

FC199
1
char

FC200
1
char

FC201
1
char

FC211
1
char

FC213
1
char

FC215
1
char

FC217
1
char

FC218
1
char

FC221
1
char

FC232
1
char

FC233
1
char

FC234
1
char

FC235
1
char

FC242
1
char

FC243
1
char

FC244
1
char

FC251
1
char

FC253
1
char

FC254
1
char

FC255
1
char

FC256
1
char

FC257
1
char

FC258
1
char

FC270
1
char

FC271
1
char

FC273
1
char

FC274
1
char

FC505
1
char

FC510
1
char

FC512
1
char

FC518
1
char

FC519
1
char

FC520
1
char

FC521
1
char

FC522
1
char

FC530
1
char

FC531
1
char

FC553
1
char

FC554
1
char

FC555
1
char

FC559
1
char

FC561
1
char

FC570
1
char

FC571
1
char

FC572
1
char

FC575
1
char

FC576
1
char

FC577
1
char

FC578
1
char

FC581
1
char

FC582
1
char

FC583
1
char

FC584
1
char

FC585
1
char

FC595
1
char

FC628
1
char

FC640
1
char

FC644
1
char

FC648
1
char

FC666
1
char

FC668
1
char

FC678
1
char

补充

3

附录B 观测信号数据域
信号类型
信号名称
位
数据类型

模拟输入
N
32
float32

EGT
32
float32

Toil
32
float32

TT
32
float32

T2
32
float32

OLS
32
float32

P2
32
float32

PT
32
float32

dP
32
float32

Vpower
32
float32

Afa_IGV
32
float32

Afa_SCV
32
float32

Afa_IDA
32
float32

离散输入
OBS
1
char

LOP
1
char

LFP
1
char

PBAV
1
char

MSW
1
char

START
1
char

FIRE
1
char

TBD
1
char

TBD
1
char

IDA_BYPASS
1
char

MUnit
1
char

补充
5

附件数据组包
false



========== DOCX: E:\02_ECB\01_上位机\02_设计文档与符合性说明\01_当前版\飞机APU状态监测及维护工具软件需求符合性说明.docx ==========
mtime=2026-08-21 00:58 size=2077.5KB

商飞软件
文档编号
C4961003-GF-002
版本
A版

项目名称
国产大飞机辅助动力系统全权限数字控制器自研项目

项目来源
上海飞机设计研究院

【国产大飞机辅助动力系统全权限数字控制器自研项目】
飞机APU状态监测及维护工具软件需求符合性说明

商飞软件有限公司
2026年6月17日

签署页

编制

校对

审核

会签

批准

文档变更记录

序号
变更（+/-）说明
作者
版本号
日期
批准

1
新增
特尼格尔
A
2025-6-17
余浩

目  录

	TOC \o "1-1" \h \u  HYPERLINK \l _Toc3708 1 通用与运行环境需求符合性	 PAGEREF _Toc3708 \h 1
	 HYPERLINK \l _Toc26154 2 界面需求符合性	 PAGEREF _Toc26154 \h 2
	 HYPERLINK \l _Toc8769 3 主界面与端口连接需求符合性	 PAGEREF _Toc8769 \h 4
	 HYPERLINK \l _Toc9358 4 监测模式需求符合性	 PAGEREF _Toc9358 \h 7
	 HYPERLINK \l _Toc14879 5 维护模式需求符合性	 PAGEREF _Toc14879 \h 9
	 HYPERLINK \l _Toc9071 6 调试模式需求符合性	 PAGEREF _Toc9071 \h 11

通用与运行环境需求符合性
REQ-GEN-001
需求描述：软件名称应为 APU SMART TERMINAL，软件简写为 APU-ST，软件简称为 APU监测维护工具。
需求满足说明：满足，主界面标题已采用APU SMART TERMINAL

REQ-GEN-002
需求描述：软件启动后应显示于界面中央，除主界面外不显示其他窗口。
需求满足说明：满足，启动后仅显示主界面并默认最大化呈现
REQ-GEN-003
需求描述：软件应基于 C/C++、QT、Visual Studio 和版本管理工具开发，并支持 Windows 10 运行。
需求满足说明：满足，软件基于C/C++、Qt和Visual Studio开发，git管理版本
REQ-GEN-004
需求描述：软件运行基本配置不低于 Windows 10、Intel i7 多核处理器、16GB 内存和 1T 硬盘。
需求满足说明：该需求是对用户机器的最低可运行要求，满足
 界面需求符合性
REQ-UI-001
需求描述：软件界面应美观、布局合理、操作方便，分辨率按 1920×1080 设计。
需求满足说明：满足，界面已完成QSS定制和分区布局

REQ-UI-002
需求描述：主界面窗口应可自由设置长宽并支持最大化；所有窗口应支持最小化且风格一致。
需求满足说明：满足，主窗口及浮窗均支持最小化和最大化
REQ-UI-003
需求描述：业务模块应独立弹窗显示并支持最大化；告警、报错窗口风格应统一。
需求满足说明：满足

REQ-UI-004
需求描述：子窗体应尽量居中显示，弹出窗口应尽量不借助滚动条显示所有内容。
需求满足说明：满足

REQ-UI-005
需求描述：窗体布局和间距应与 Windows 标准保持一致，并采用 DOCK 和锚点保证布局适配。
需求满足说明：满足，当前采用Dock与自适应布局机制
 主界面与端口连接需求符合性
REQ-MAIN-001
需求描述：软件首次进入主界面后，仅“端口连接”图标可用。
需求满足说明：满足，首次进入仅端口连接按钮可用

REQ-MAIN-002
需求描述：软件每次关闭后不保存软件打开文件或运行状态。
需求满足说明：满足，关闭后不保存打开文件和运行状态
REQ-MAIN-003
需求描述：窗口应自适应分辨率，图片等显示元素在不同分辨率下应正常显示。
需求满足说明：满足，已启用高DPI并采用伸缩布局
REQ-CONN-001
需求描述：软件应支持 RS-485 串口端口扫描、端口选择、参数配置、数据测试和设备连接。
需求满足说明：满足，串口扫描和连接已支持

REQ-CONN-002
需求描述：端口配置参数应包含端口、波特率、数据位、校验位和停止位。
需求满足说明：满足，已支持端口、波特率、数据位、校验位和停止位

REQ-CONN-003
需求描述：单击“端口连接”后应弹出端口连接对话框，并根据端口测试结果选择端口连接。端口测试通过后，“端口连接”按钮应变为可点击状态；连接成功后“监测模式”“维护模式”“调试模式”应变为可点击状态。
需求满足说明：满足

REQ-CONN-004
需求描述：端口测试完成前点击“端口连接”应提示“请先完成端口测试”；端口连接完成前点击业务模式应提示“请先进行端口连接”。
需求满足说明：部分满足，当前版本尚未增加测试前和连接前提示语，端口若未连接，业务模式按钮是灰的不会有响应提示
 监测模式需求符合性
REQ-MON-001
需求描述：端口连接成功后，软件应支持进入监测模式，并显示监测模式看板。
需求满足说明：满足，连接成功后可进入监测模式界面
REQ-MON-002
需求描述：监测模式应通过 FADEC J3 接口、RS-485 串口读取 APU 参数并在用户界面展示。
需求满足说明：满足，可通过RS-485接收并展示监测参数
REQ-MON-003
需求描述：软件应支持 FADEC 软件版本及状态读取；应支持离散输入信号监测，信号输入时相应信号灯变为绿色，无信号时为灰色；应支持离散输出信号监测，并可通过折线图观察信号随时间变化；应支持模拟输入、模拟输出信号监测，绘制相应曲线并在表格中输出实时数据；应支持用户按观测需求选择一个或多个模拟信号，并保证信号名称、曲线颜色与纵坐标颜色对应；应支持 A429 输入输出信号监测，并实时显示所选 A429 标签的值、SDI、SSM 等数据；应支持故障监测，在 FADEC 报送故障码时实时显示故障码、描述及相应等级；
需求满足说明：满足，监测项已基本覆盖

REQ-MON-004
需求描述：软件应支持实时数据读取与存储，用户可通过“保存”“停止”控制监测数据保存。
需求满足说明：满足，支持启动和停止监测数据保存

REQ-MON-005
需求描述：监测模式的离散输入、离散输出、实时数据、A429 输入输出、故障码及模拟信号窗口应支持“另打开”浮窗操作，浮窗可拖动、最大化、最小化和关闭。
需求满足说明：满足，实时数据、模拟量、A429、故障码等均支持浮窗

 维护模式需求符合性
REQ-MAINT-001
需求描述：端口连接成功后，软件应支持进入维护模式，对 APU FADEC 软件进行维护。
需求满足说明：满足，连接后可进入维护模式

REQ-MAINT-002
需求描述：维护模块应支持维护握手：APU 工具软件向 FADEC 设备发送维护握手帧，接收握手应答并进入维护模式。
需求满足说明：满足，已实现维护握手。应答超时策略为重试机制，未收到应答会持续尝试重连。
REQ-MAINT-003
需求描述：软件应支持 NVM 数据读取，向 FADEC 设备发送故障上传/读取指令并接收 NVM 数据；软件应支持 NVM 数据保存，用户可选择保存路径并将读取数据保存至指定位置。
需求满足说明：满足，支持NVM读取、解析和文件保存

REQ-MAINT-004
需求描述：软件应支持 FADEC 文件读取，用户可选择本地 FADEC 文件用于更新。
需求满足说明：满足，支持选择本地FADEC文件用于更新

REQ-MAINT-005
需求描述：软件应支持选择 CRC 校验算法，并基于 CRC 校验算法构造 FADEC 数据帧。
需求满足说明：满足，当前提供CRC32校验处理能力
REQ-MAINT-006
需求描述：软件应支持 FADEC 软件上载更新，将 FADEC 数据帧逐帧发送给设备；上载结束后应接收 FADEC 设备返回的响应数据帧，并根据超时失败、完整性校验失败、发送成功等结果在数据日志中提示。
需求满足说明：满足，支持分帧上载并按结果输出日志
 调试模式需求符合性
REQ-DBG-001
需求描述：端口连接成功后，软件应支持进入调试模式，对 FADEC 设备开展参数调试。
需求满足说明：满足，连接后可进入调试模式并执行参数调试

REQ-DBG-002
需求描述：进入调试模式前，软件应向设备发送调试模式标志并接收是否进入调试模式的应答。
需求满足说明：满足，已发送进入命令并处理成功应答
REQ-DBG-003
需求描述：软件应支持 BIT 自检命令发送、接收自检结果并在数据日志中显示。
需求满足说明：满足，支持BIT收发与日志显示，目前fadec下位机处理方式是自检成功才会回响应（fadec高级需求）。
REQ-DBG-004
需求描述：软件应支持配置 3 种模拟信号和 7 种离散信号，每次仅支持输入一种模拟信号或离散信号；模拟信号应支持阶梯增量和斜坡增量输入，并可设置目标值和增量时长；软件应支持最大斜率限制和最大增量限制校验，超过限制时应阻止信号发送并在数据日志中报送相关信息；未设定最大斜率限制与最大增量限制时，软件应在数据日志报错“请先设定最大斜率限制”。
需求满足说明：满足，信号调试能力较完整

REQ-DBG-005
需求描述：软件应支持观测参数选择，并将观测参数信息发送给 FADEC 设备。
需求满足说明：满足，界面支持观测项选择
REQ-DBG-006
需求描述：软件应每 50ms 定时更新实时数据表格，并每 50ms 将观测参数绘制到曲线中。
需求满足说明：满足，当前按50ms周期刷新表格和曲线
REQ-DBG-007
需求描述：软件应支持调试数据保存策略设置，用户可通过开始保存、停止保存管理调试数据记录。
需求满足说明：满足，支持开始/停止调试数据保存



========== DOCX: E:\02_ECB\02_PDI输入\01_PDI参数工具\PDI参数工具_0.2.0_内部测试\docs\PDI参数工具重构项目总结报告.docx ==========
mtime=2026-07-28 09:10 size=43.9KB

内部测试版 · V0.2.0
PDI 参数工具重构项目总结报告
需求、方案、实现、验证、交付状态与下一阶段输入条件
文档状态
内部评审 / 不用于放行烧录

生成日期
2026-07-26

适用工具
PDI 参数转换工具 0.2.0-internal

核心原则　Excel 是唯一权威数据源。XML 是受控、可验证、只读的交换中间件；HEX 只能由已验证固件基线和正式 TI 工具链构建产生。

1. 项目概述
项目目标是将“附件-ECB数据字典-评审后修改.xlsx”中的可调参数转换为可供自主上位机使用的 XML，并最终形成可烧录的 ECB_MIRROR.hex。用户希望直接在专用软件中查看和调整参数，同时保留 Excel 审阅体验、XML 可靠性和源码审查能力。烧录仍由既有上位机承担。
交付目标
本版本状态
说明

Windows EXE
已完成
构建完成；本机启动响应正常

完整源码
已完成
Python/Tkinter，包含构建脚本、XSD、测试

Excel 参数可视化编辑
已完成
动态参数数量，标量/1D/2D，修改原因必填

新版 Excel 与 XML
已完成并验证
独立重读、XSD、语义和载荷摘要一致

目标 HEX
安全门禁阻止
固件 CMD 与已知 MAP 不匹配，且缺 TI 18.1.4 工具链

Word 文档
已完成
用户手册、XML/数据链说明、项目总结

2. 需求澄清后的关键决策
决策
工程理由

Excel 是唯一权威源
原始业务数据只有 Excel；避免 Excel/XML 双主数据造成冲突。

软件内编辑，但落地为新版 Excel
兼顾操作便利、版本审计和人工复核；原文件不覆盖。

XML 只读
XML 是交换中间件，不是日常参数编辑载体；取消 XML→Excel 的主流程。

不做烧录
既有上位机已有烧录能力，本工具核心交付物是验证后的 HEX。

不直接补丁 HEX
必须由 XML 生成可审查 C，再通过正式编译链接形成 HEX。

参数数量动态
不写死 199，按 Excel 分类和代码契约读取。

失败安全
任何格式、摘要、代码契约、链接基线或工具链异常都阻止后续输出。

3. 对原有产物的复用与重构
旧“PDI工具_重构版”已经具备较好的 Excel→XML 核心：严格读取、代码类型核对、XSD、语义校验和摘要。新项目在不修改旧目录的前提下复用并扩展该核心，新增参数编辑模型、版本化 Excel、独立重读、XML 只读查看、目标源码生成、HEX/MAP 检查、桌面 UI 和发布构建。
隔离原则　旧 PDI 重构版、原 Excel 和原固件工程均未被覆盖；所有修改都进入新项目或每次转换的隔离输出目录。

4. 软件架构
模块
职责

core.py
Excel 读取、类型和值解析、代码契约、XML 写入、XSD/语义验证和摘要

project.py
可编辑参数模型、修改原因、版本化 Excel、独立重读与参数集比较

xml_reader.py
XML 只读加载、展示和语义复核

workflow.py
编排 Excel→新版 Excel→XML，生成版本目录、报告和 manifest

target.py
生成 AdjParaInitial()、隔离固件工程、MAP/CMD 门禁、Intel HEX 检查、CCS 接口

app.py
六步转换向导、导入/编辑/复核/生成/结果页面、高 DPI 布局、HEX 条件门禁；不包含烧录功能

schema/*.xsd
XML 1.0 数据契约

tests/*
核心回归、转换工作流和界面状态/HEX门禁自动化测试

V0.2.0 界面重构　将原来单页混合布局改为真正的六步向导；新增导入结果、变更复核和生成结果页面；底部主操作区改为根窗口固定行，在 1000×640 最小窗口及高 DPI 环境下均保持可见；HEX 按前置条件显示明确原因并控制启用状态。

5. 数据一致性设计
每次正式生成采用“写入—关闭—独立重读—比较—再生成”的闭环。Excel 写出采用 OOXML 精确单元格补丁，仅修改目标值单元格，尽量保留公式缓存、图形和其他工作簿部件。未修改时生成的新版 Excel 与源 Excel 字节一致。
检查点
失败动作

Excel 必填字段、类型、值格式
拒绝导入

Excel 与 kcg_types.h 名称/任务/类型/维度
拒绝生成

变更原因完整性
拒绝生成新版

新版 Excel 独立重读一致
删除临时输出，拒绝提交版本目录

XML XSD + 语义 + 参数集 + payloadSha256
拒绝提交版本目录

MAP 与链接 CMD 关键区一致
拒绝创建目标构建工作区

HEX 记录、校验和、EOF 和地址
拒绝接收 HEX

6. 验证活动与结果
验证项
结果
证据摘要

自动化单元/集成测试
PASS
23 项全部通过（新增HEX前置条件状态测试）

参考 Excel 读取
PASS
199 项；108×20ms，91×5ms；182 标量、15 一维、2 二维

工作簿视觉检查
PASS/已知限制
四个代表工作表均已渲染查看；外部渲染器不计算部分跨表公式，但原缓存值存在

Excel 修改后缓存保留
PASS
独立 data_only 读取确认关键公式缓存仍可用

XML 往返
PASS
参数数量、任务、类型、维度、值、顺序和载荷摘要一致

已知 HEX 格式
PASS
Intel HEX 记录及校验和有效，含唯一 EOF

源码 GUI 冒烟
PASS
Python 源码启动，窗口标题和响应状态正常

六步界面与高 DPI 布局
PASS
逐页窗口截图检查；1000×640下底部导航完整可见

打包 EXE 构建
PASS
PyInstaller 正确收集 Tkinter 并输出 EXE

打包 EXE 本机启动
PASS
最终 EXE 运行响应正常

新 HEX 构建
BLOCKED
现有 CMD 与已知 MAP 基线不匹配；本机无 TI 工具链

7. 固件基线调查结论
已知已烧录 ECB_MIRROR.map 显示使用 TI C2000 工具链 18.1.4，并显示关键分区 BEGINA=0x301000、FLASHH=0x301002、FLASHF=0x31A000、FLASHE=0x31C000、CSM_RSVD=0x33FF80、CSM_PWL=0x33FFF8。当前源码 CMD 则包含不同的 FLASHH 起点、BEGIN 位置和代码段分配。两者不能视为同一构建基线。
门禁结论　继续编译可能产生格式正确但内存布局错误的 HEX。当前版本因此主动阻止，而不是用猜测修补链接脚本。

8. 当前风险与处理建议
风险
等级
处理

源码与已知 MAP 不同基线
高
由固件配置管理员提供正确工程或受控链接 CMD；复现已知 MAP/HEX

缺少 TI 18.1.4 工具链
高
在批准的 CCS 构建机配置版本固定的编译器和 HEX 转换工具

未签名程序环境兼容性
中
正式发布前代码签名并执行病毒扫描

参数值合理性不属于格式校验
高
增加参数范围/关联约束和独立专业评审

上位机尚未实现 XML 契约
中
按 XML 说明实现 XSD、摘要、版本和拒绝策略

9. 完成 HEX 闭环所需输入
与已烧录 ECB_MIRROR.hex/.map 完全对应的固件工程压缩包，尤其是实际参与构建的 .cmd、工程配置和后处理命令。
确认编译器版本：TMS320C2000 Compiler 18.1.4.LTS，以及 CCS/eclipsec.exe 可用路径。
已知基线构建步骤和构建日志；能够在未修改参数时复现 MAP 的关键内存分区。
若要求 HEX 字节级复现，还需相同库、编译选项、时间戳策略和 hex2000 参数。
组织对工具、参数审批、发布签名和最终烧录件的责任分工。
10. 版本结论　V0.2.0 已形成可审查、可按步骤操作的桌面工具和可靠的 Excel→XML 链路，能够承担导入确认、参数查看、受控修改、变更复核、版本化和 XML 交付。HEX 功能已建立正确的源码生成方向与前置条件门禁，但在缺失正确固件基线和指定工具链时不能完成放行级 HEX；这是已识别、被主动控制的项目输入缺口，而不是通过软件猜测可以消除的问题。



========== DOCX: E:\02_ECB\02_PDI输入\01_PDI参数工具\PDI参数工具_0.2.0_内部测试\docs\PDI参数管理与HEX生成工具_用户手册.docx ==========
mtime=2026-07-28 09:10 size=272.2KB

内部测试版 · V0.2.0
PDI 参数转换工具—用户手册
从 Excel 导入、参数受控修改到 XML 交付；HEX 阶段受固件基线门禁保护
文档状态
内部评审 / 不用于放行烧录

生成日期
2026-07-26

适用工具
PDI 参数转换工具 0.2.0-internal

核心原则　Excel 是唯一权威数据源。XML 是受控、可验证、只读的交换中间件；HEX 只能由已验证固件基线和正式 TI 工具链构建产生。

1. 软件最终形态
这是一个 Windows 桌面应用。用户不需要理解 XML 语法：日常工作在参数表格界面完成，软件负责生成新版 Excel、XML、校验报告，并在满足正式固件条件时调用 TI CCS 生成 HEX。软件不包含烧录功能。
环节
用户动作
软件输出/状态

导入
选择原始 XLSX
筛选“可调参数”，与 kcg_types.h 核对名称、类型、任务和维度

查看/修改
检索、筛选、编辑参数并填写原因
内存中的修改草案；原 Excel 不变

生成
填写版本号并执行
新版 Excel、XML、变更清单、校验报告、manifest

HEX
配置正确固件基线与 CCS 后执行
隔离工程、生成的 AdjParaInitial()、Release HEX/MAP；本机当前受门禁阻止

烧录
在既有上位机执行
不属于本软件范围

当前版本边界　Excel→新版 Excel→XML 链路已完成并测试。当前提供的固件链接 CMD 与已知正确 MAP 不一致，且本机没有 TI C2000 Compiler 18.1.4.LTS，因此不能宣称已生成新的可烧录 HEX。

2. 给同事发什么
日常使用只需发送 release 文件夹中的“PDI参数工具_0.2.0_内部测试”整个目录。不要只发 EXE：XSD、Word 文档和校验摘要属于同一交付基线。源码审查人员另取 source 子目录中的源码 ZIP。
普通使用者：整个发布目录，运行其中 PDI_Parameter_Tool.exe。
源码审查者：发布目录 + source/PDI_Parameter_Tool_0.2.0_source.zip。
固件集成人员：还需提供与已知正确 MAP 完全对应的固件工程、TI CCS/C2000 18.1.4.LTS 环境。
任何人都不应把 outputs 中的中间工程直接视为放行件。
3. 首次配置
设置项
应选择的对象
用途

kcg_types.h
固件 SRC/KCG_Code/kcg_types.h
确认参数结构、基础类型和数组维度

固件工程
包含 .project 与 SRC/Assignment.c 的基线目录
在隔离副本中替换 AdjParaInitial()

已知正确 MAP
与上述固件工程同一构建基线的 ECB_MIRROR.map
核对关键 Flash 分区，防止错基线

TI CCS
eclipsec.exe
执行无界面 Release 构建

输出目录
受版本控制或受控共享盘目录
保存每次转换包

禁止猜测　固件工程与 MAP 必须来自同一次受控基线。不能因为文件名都叫 ECB_MIRROR 就认为它们相互匹配。

4. 六步向导：标准操作步骤
主界面采用常见转换工具的分步向导。顶部显示当前位置和已完成步骤；窗口底部始终保留“上一步”和当前主操作按钮。未完成当前步骤时，后续步骤不会开放。
步骤
用户要做什么
进入下一步的条件

1 选择Excel
浏览并选择受控来源的 XLSX，点击“导入并校验”
文件可读取；Excel与固件数据定义严格一致

2 导入结果
确认参数总数、20ms/5ms、数组数量和五项校验
全部严格校验显示通过

3 参数编辑
搜索、筛选、查看参数；需要调整时双击编辑并填写原因
可以不修改；修改值必须合法

4 变更复核
逐项核对原值、修改后值和修改原因
所有修改均有原因；可撤销或返回编辑

5 生成文件
填写唯一版本标识，确认输出位置，点击生成
新版Excel独立重读、XML及往返校验全部通过

6 生成结果
打开新版Excel、XML、报告和manifest
本次Excel到XML任务完成

HEX按钮规则　HEX 位于生成结果页的独立区域，不是 Excel到XML 的必经按钮。只有已验证 XML、完整固件工程、正确 MAP、匹配链接 CMD 和 CCS 命令行程序全部就绪时才启用；否则显示具体缺项并保持禁用。

图 1　导入结果页：先看数量和严格校验，再进入参数页

图 2　参数编辑页：顶部步骤、中央参数表和固定底部导航

图 3　生成结果页：交付文件与 HEX 前置条件分区显示
5. 参数数量与数组支持
参数数量没有写死为 199。程序按“数据字典”工作表中“信号分类=可调参数”的有效记录动态读取。当前样本为 199 项，其中 20 ms 为 108 项、5 ms 为 91 项；标量 182 项、一维数组 15 项、二维数组 2 项。后续参数可以增减，但必须同时满足 Excel 字段规则和固件 kcg_types.h 契约。
类型
编辑形式
关键检查

标量
一个数值，例如 620 或 0.4208
数值合法、类型与固件声明一致

一维数组
完整的一维元素序列
元素数等于 length，顺序不得改变

二维数组
完整矩阵
行列数、行优先顺序和每个元素均一致

6. 软件为什么仍然输出新版 Excel
Excel 是人工可读、可评审的权威源；XML 是机器交换格式。软件内编辑的结果先写入一个新版本 Excel，再独立重读该 Excel，只有重读值与固件类型契约一致时才生成 XML。这样既避免直接编辑 XML，也能把每次参数调整沉淀为可复核的源文件。
对 XML 的处理　XML 在技术上可以被文本编辑器修改，但工程流程中应视为只读生成物。任何调整必须回到 Excel 或软件界面，重新生成整条链路。

7. 输出目录说明
PDI_<版本号>/
  01_源文件/          原始 Excel 只读副本
  02_修改后Excel/     本次权威新版 Excel
  03_XML/             XSD 可验证的 PDI XML
  04_目标码/          隔离固件工作区与构建结果（满足门禁后）
  05_报告/            参数修改清单与转换一致性报告
  manifest.json       文件清单、摘要、参数计数和状态

8. 常见阻止信息
现象
含义
处理

Excel/代码契约不一致
名称、任务、类型或数组维度与 kcg_types.h 不一致
先由 Excel/固件责任人确认哪一方是正确基线，不要强制跳过

修改缺少原因
审计链不完整
补充本次变更的试验/问题单/评审原因

版本目录已存在
避免覆盖历史结果
使用新的唯一版本号

XML XSD 或载荷摘要失败
结构或内容被改变/损坏
回到新版 Excel 重新生成，不手工修 XML

链接 CMD 与 MAP 不一致
固件源工程不是已知正确构建基线
获取与 MAP 对应的完整固件工程

找不到 CCS
无法执行正式编译链接
安装/配置获批准的 CCS 与 C2000 Compiler 18.1.4.LTS

Windows 应用控制阻止 EXE
企业策略不允许运行新生成的未签名程序
由 IT 白名单或代码签名；也可在审查环境运行源码

9. 当前版本验收结论
通过：原 Excel 不覆盖；新版 Excel 可重读；199 项样本动态识别。
通过：Excel→XML 的 XSD、语义、计数、顺序、类型、维度和值与 SHA-256 载荷一致性校验。
通过：已知 ECB_MIRROR.hex 的 Intel HEX 记录、校验和与地址范围检查。
通过：六步向导、导入结果、变更复核、生成结果和 HEX 条件门禁；23 项自动化测试全部通过。
通过：1000×640 最小窗口下底部导航完整可见；Windows 高 DPI 感知已启用。
通过：源码 GUI 已完成逐页窗口截图检查；最终 EXE 另行完成构建和本机启动冒烟。
未通过且主动阻止：现有固件源码 CMD 与已知 MAP 不同，尚未形成经基线复现验证的新 HEX。


========== DOCX: E:\02_ECB\02_PDI输入\01_PDI参数工具\PDI参数工具_0.2.0_内部测试\docs\PDI数据链与XML格式说明.docx ==========
mtime=2026-07-28 09:10 size=44.4KB

内部测试版 · V0.2.0
PDI 数据链与 XML 格式说明
面向工程评审：Excel 唯一源、XML 数据契约、往返校验与目标码生成边界
文档状态
内部评审 / 不用于放行烧录

生成日期
2026-07-26

适用工具
PDI 参数转换工具 0.2.0-internal

核心原则　Excel 是唯一权威数据源。XML 是受控、可验证、只读的交换中间件；HEX 只能由已验证固件基线和正式 TI 工具链构建产生。

1. 为什么链路必须从 Excel 开始
本项目的事实输入只有 Excel。Excel 中“数据字典”工作表保存信号定义，“信号分类=可调参数”的行构成 PDI 载荷。XML 不是另一个可并行维护的数据库，而是由一次受控转换产生的接口文件。
对象
工程角色
是否允许直接修改

原始/新版 Excel
权威数据源、人工评审载体、版本基线
允许；应通过工具产生新版并保留原因

PDI XML
面向上位机的结构化交换文件
技术上可编辑，工程流程中禁止直接编辑

AdjParaInitial()
XML 到固件静态初始化数据的生成结果
自动生成区域禁止手改

HEX
编译、链接、转换后的目标码交付件
禁止直接补丁修改

MAP
链接地址、段分布和工具链结果证据
只读证据

2. 端到端数据流
Excel（唯一源）
  ↓ 字段/值/类型/维度/代码契约校验
软件内受控修改 → 新版 Excel（重新打开并重读）
  ↓ 确定性序列化 + XSD + 语义 + SHA-256
PDI XML（只读交换件）
  ↓ 生成 AdjParaInitial()，复制到隔离固件工程
TI CCS/C2000 Release 构建
  ↓ MAP/HEX/工具链/基线复现校验
HEX（交给既有上位机烧录）

独立重读　不是把内存中的参数同时写一份 Excel 和一份 XML。正式链路先写新版 Excel，关闭后重新读取它，再由重读结果生成 XML，避免“界面显示值”和“磁盘真实值”分叉。

3. XML 格式如何确定
XML 结构不是凭经验任意设计，而是从四类约束合成：Excel 中已有业务字段、固件 kcg_types.h 中的任务结构和数据类型、上位机导入需要的可解析层次、以及配置数据审计所需的来源/摘要/状态元数据。最终通过 XSD 1.0 固化为机器可验证的数据契约。
输入约束
映射到 XML

Excel 名称/初始值/类型/单位/描述/备注/行号
Parameter 元素属性或子元素

AdjPara20ms_t 与 AdjPara5ms_t
TaskGroup name=20ms/5ms 与 struct/prefix

kcg_float32 / kcg_bool / 数组 typedef
type、cType、Scalar/Array1D/Array2D、维度属性

上位机可靠导入
schemaVersion、parameterCount、明确索引、UTF-8、XSD

审计与防篡改
源文件和代码引用 SHA-256、payloadSha256、validationStatus

4. XML 根元素与元数据
<PDI schemaVersion="1.0" toolVersion="0.2.0-internal"
     generatedAt="..." mode="STRICT" validationStatus="VERIFIED"
     parameterCount="199" payloadSha256="..."
     xsi:noNamespaceSchemaLocation="pdi-tunable-parameters-v1.0.xsd">

字段
含义
校验要求

schemaVersion
XML 数据契约版本
当前必须为 1.0；变更结构时升级

toolVersion
生成程序版本
用于问题追溯，不替代文件摘要

generatedAt
带时区生成时间
记录生成事件，不参与业务值解释

mode
转换严格度
正式输出应为 STRICT

validationStatus
生成时验证结论
正式导入只接受 VERIFIED

parameterCount
参数总数
必须等于实际 Scalar/Array 数量

payloadSha256
规范化参数载荷摘要
导入后重算并逐字节比较

Source 元素记录 Excel 文件名、整个 XLSX 的 SHA-256、工作表和分类条件；CodeReference 元素记录 kcg_types.h 文件名、摘要和是否完成代码契约核对。这些字段让上位机知道“数据来自哪里、用什么类型契约验证过”。
5. 参数元素模型
元素
结构
示例含义

Scalar
value 属性
一个 float32/bool 标量

Array1D
length + 按 index 排列的 Value
一维查表轴或数据序列

Array2D
columns/rows + Row/Value 索引
二维标定表；维度和顺序均显式

<TaskGroup name="20ms" struct="AdjPara20ms_t"
           prefix="G_In.P_AdjPara20ms" parameterCount="108">
  <Scalar name="P_20msFilterA" type="float32" cType="kcg_float32"
          sourceRow="2" unit="N/A" description="20ms滤波系数A" value="0.4208"/>
  <Array1D name="P_ArrayX_WFEGTLimit" type="float32"
           cType="array_float32_7" sourceRow="15" length="7">
    <Value index="0">0</Value> ... <Value index="6">100</Value>
  </Array1D>
</TaskGroup>

6. XSD 能保证什么，不能保证什么
层级
检查内容
示例

XSD 结构
元素顺序、必填属性、枚举、正整数、基础语法
TaskGroup 只能是 20ms/5ms；数组 length 必填

语义校验
计数、索引连续、维度和值数量、任务归属、重名
length=7 就必须有 index 0…6

代码契约
名称、任务、基础类型、数组维度与 kcg_types.h 一致
不能把 float32 参数误放入 bool/另一任务结构

载荷摘要
名称/类型/维度/值/顺序的规范化 SHA-256
XML 被手改一个值后重算不匹配

构建验证
源基线、链接布局、工具链与 HEX 完整性
XSD 通过不等于 HEX 可烧录

重要限制　XSD 只证明“XML 长得合规”，不能证明参数工程值合理，也不能证明固件构建正确。参数范围、标定逻辑和硬件安全性仍需需求、试验与评审证据。

7. payloadSha256 的定义和用途
工具按稳定顺序把每个参数的任务、名称、基础类型、C 类型、维度、规范化数值和来源顺序组成规范载荷，再计算 SHA-256。摘要用于检测转换链中的非预期改变，不是电子签名，也不能证明文件由某个人批准。
新版 Excel 独立重读后计算一次载荷摘要。
写 XML 时把同一摘要写入根属性。
XML 再次解析后重新计算摘要。
三者不完全相等时，生成链路立即失败。
文件级 SHA-256 用于识别完整 Excel/XML/MAP/HEX 文件；载荷摘要用于识别参数语义。两者用途不同。
8. 上位机导入端应如何实现
先锁定支持的 schemaVersion；未知主版本一律拒绝，不能静默兼容。
使用随交付提供的 XSD 做结构校验，随后执行独立语义校验。
只接受 mode=STRICT 且 validationStatus=VERIFIED 的正式文件。
重算 parameterCount、各 TaskGroup 计数和 payloadSha256。
按 name 建立唯一键，同时保留 XML 顺序；任何重复名称、缺失名称或未知参数均拒绝。
将 cType/维度与上位机自身维护的目标固件接口版本核对，不要只信 XML 自述。
导入成功后生成不可变审计记录：XML SHA-256、载荷摘要、操作者、时间、目标设备/软件版本。
若上位机允许编辑，编辑结果必须导出为新的 Excel 变更请求并回到本工具重新走链；不直接改 XML 后继续烧录。
9. XML 到 HEX 的正确工程关系
本项目没有证据表明硬件存在独立的运行时 XML 解析器或专用 PDI Flash 分区。现有固件在 Assignment.c 的 AdjParaInitial() 中把参数写入 G_In.P_AdjPara20ms/5ms。因此当前合理方案是把 XML 值确定性生成到该函数，然后对隔离工程执行正式编译、链接和 HEX 转换。
方法
结论
原因

直接把 XML 改后交给硬件
不可行/无现有证据
目标硬件通常不解析通用 XML，且现有代码为静态初始化

直接在已知 HEX 上找地址打补丁
禁止
地址、字节序、校验、优化和段布局风险不可接受

生成 C 初始化代码后正常构建
推荐
保留编译器、链接器、MAP 和可审查源码证据

长期改造为独立 PDI 数据段
可作为后续架构
需嵌入式软件与上位机共同定义布局、冗余、CRC、版本和回退

10. 航空嵌入式软件视角的控制建议
本工具属于开发/维护支持工具，不应仅凭“程序运行成功”作为软件放行依据。建议项目按自身适航/质量体系完成工具分级、需求基线、独立验证、配置管理和问题报告。以下是工程控制建议，不代表对任何特定标准的符合性声明。
需求—设计—测试双向可追踪；每条阻止规则有测试用例。
输入、工具、XSD、固件、编译器、输出均记录版本和 SHA-256。
危险失败优先：不识别、不一致、缺工具链、缺审查证据时拒绝输出 HEX。
基线复现：先用未修改参数复现已知正确 HEX/MAP；不能复现就不进入变更构建。
参数合理性由参数/控制专业人员批准；转换工具只保证搬运一致性，不替代工程判断。
发布 EXE 使用组织批准的代码签名和病毒扫描，并保留源码可重建性。


========== DOCX: E:\02_ECB\04_编码标准\01_编码标准\软件编码标准 A版.docx ==========
mtime=2026-10-19 16:48 size=401.4KB

商飞软件
文档编号

版本
A版本

项目名称
APU ECB设备自研项目

项目来源
商飞软件有限公司

【APU ECB设备自研项目】
软件编码标准

商飞软件有限公司
2026年10月12日

签署页
编制

校对

审核

会签

批准

文档变更记录
序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
特尼格尔
A
2026.10.16
余浩

目  录
	TOC \o "1-2" \h \u  HYPERLINK \l _Toc5957 1 范围	 PAGEREF _Toc5957 \h 1
	 HYPERLINK \l _Toc30865 2 引用文档	 PAGEREF _Toc30865 \h 1
	 HYPERLINK \l _Toc8440 3 术语缩略语	 PAGEREF _Toc8440 \h 1
	 HYPERLINK \l _Toc4628 4 总体要求	 PAGEREF _Toc4628 \h 1
	 HYPERLINK \l _Toc21050 4.1 适用范围与语言基线	 PAGEREF _Toc21050 \h 1
	 HYPERLINK \l _Toc8199 4.2 工具链与配置管理	 PAGEREF _Toc8199 \h 2
	 HYPERLINK \l _Toc29135 4.3 实现定义行为的记录义务	 PAGEREF _Toc29135 \h 2
	 HYPERLINK \l _Toc22813 4.4 未定义行为与未规定行为	 PAGEREF _Toc22813 \h 2
	 HYPERLINK \l _Toc8881 4.5 运行时失效防护与验证	 PAGEREF _Toc8881 \h 3
	 HYPERLINK \l _Toc18225 4.6 字符集与编码	 PAGEREF _Toc18225 \h 3
	 HYPERLINK \l _Toc5870 4.7 本章与其他章节的关系	 PAGEREF _Toc5870 \h 3
	 HYPERLINK \l _Toc27950 5 C代码标准细则	 PAGEREF _Toc27950 \h 3
	 HYPERLINK \l _Toc25206 5.1 源代码组织与文件结构	 PAGEREF _Toc25206 \h 3
	 HYPERLINK \l _Toc305 5.2 标识符与命名	 PAGEREF _Toc305 \h 6
	 HYPERLINK \l _Toc13625 5.3 程序版式	 PAGEREF _Toc13625 \h 22
	 HYPERLINK \l _Toc1190 5.4 预处理与头文件包含	 PAGEREF _Toc1190 \h 45
	 HYPERLINK \l _Toc16193 5.5 数据类型与类型转换	 PAGEREF _Toc16193 \h 54
	 HYPERLINK \l _Toc4726 5.6 常量、字符与字面量	 PAGEREF _Toc4726 \h 65
	 HYPERLINK \l _Toc22200 5.7 结构体、联合体与数据布局	 PAGEREF _Toc22200 \h 70
	 HYPERLINK \l _Toc15231 5.8 声明、定义与初始化	 PAGEREF _Toc15231 \h 74
	 HYPERLINK \l _Toc30451 5.9 表达式与运算符	 PAGEREF _Toc30451 \h 86
	 HYPERLINK \l _Toc19435 5.10 控制流与循环	 PAGEREF _Toc19435 \h 100
	 HYPERLINK \l _Toc10488 5.11 函数与接口	 PAGEREF _Toc10488 \h 120
	 HYPERLINK \l _Toc26659 5.12 指针、数组与内存访问	 PAGEREF _Toc26659 \h 133
	 HYPERLINK \l _Toc10525 5.13 语言扩展与外部代码接口	 PAGEREF _Toc10525 \h 145
	 HYPERLINK \l _Toc9838 5.14 库函数、第三方组件与运行环境	 PAGEREF _Toc9838 \h 146
	 HYPERLINK \l _Toc31406 5.15 复杂度与可维护性	 PAGEREF _Toc31406 \h 152
	 HYPERLINK \l _Toc12929 6 汇编代码标准细则	 PAGEREF _Toc12929 \h 154
	 HYPERLINK \l _Toc25026 6.1 注释与需求追踪	 PAGEREF _Toc25026 \h 154
	 HYPERLINK \l _Toc12932 6.2 源文件版式	 PAGEREF _Toc12932 \h 158
	 HYPERLINK \l _Toc15518 6.3 标识符与文件命名	 PAGEREF _Toc15518 \h 162
	 HYPERLINK \l _Toc8543 6.4 进制字面量与标号	 PAGEREF _Toc8543 \h 167
	 HYPERLINK \l _Toc16734 6.5 可读性与正确性	 PAGEREF _Toc16734 \h 169
	 HYPERLINK \l _Toc12363 6.6 循环与调用层次	 PAGEREF _Toc12363 \h 171
	 HYPERLINK \l _Toc2491 6.7 接口约束	 PAGEREF _Toc2491 \h 172
	 HYPERLINK \l _Toc4594 6.8 构建与目标执行	 PAGEREF _Toc4594 \h 173

范围
本文件规定ECB设备的软件编码标准，包括源代码组织与文件结构、标识符与命名与程序版式等。
本文件适用于ECB设备研发项目。
引用文档
下列文件对于本文件的应用是必不可少的。凡是注日期或（和）版次的引用文件，仅注日期或（和）版次的版本适用于本文件。凡是不注日期或（和）版次的引用文件，其最新版本（包括所有的修改单）适用于本文件。
文档编号
名称
版本或日期

术语缩略语
本文档涉及的术语和缩略语说明如下表所示。
表SEQ表\*ARABIC \* MERGEFORMAT1 术语缩略语表
序号
缩略语
英文全称
中文释义

1
APU
Application Binary Interface
应用程序二进制接口

总体要求
适用范围与语言基线
本标准规定ECB软件的C语言与汇编语言编码标准，适用于项目手写代码、TI驱动代码及BOOT软件代码，不适用于自动生成代码。
源代码与编译配置以ISO/IEC 9899:1999（C99）及其技术勘误TC1、TC2、TC3为语言依据。只使用经确认的目标工具链实际支持的标准功能，并同时执行本标准中比C99更严格的项目限制。编译器扩展不属于C99标准语法，须逐项确认用途、行为和验证依据并经批准后使用，未获批准的扩展（例如把0b二进制字面量当作C99语法使用）不得出现在交付代码中。当本标准的要求与工具链既有行为冲突时，以本标准为准，工具链一侧按整改处理。
C语言中的“字节”位数由实现定义，本标准不假定其为8位，通用条文在撰写时不以8位字节为前提。本标准应用于TI C28x/TMS320F28335时，须核对CHAR_BIT、整数与浮点类型的实际范围、指针表示方式、目标ABI、寄存器访问宽度以及启动环境，并区分C语言字节与协议所要求的8位字节。所用工具版本、编译选项及上述各项的核实结果统一保存在项目配置资料中，不写入条文。
工具链与配置管理
编码、编译、链接、调试和集成必须使用经批准的软件开发计划与配置管理所确定的工具及配置。编译器与静态分析器应采用一致的语言模式和目标ABI配置，并核对inline语义、扩展诊断开关以及项目所需功能在该配置下的实际支持情况。工具版本、选项和任何变更批准均记录在配置资料中。
由于外部标识符的可区分长度直接影响命名是否可靠，还须在使用前确认编译器和链接器至少能区分外部标识符的前31个字符及其大小写。确认方法是实际编译并链接一组符号：其中一组符号仅在第31个字符处不同，另一组符号仅有大小写差异。编译和链接之后，检查目标文件与链接结果的符号表，确认这些差异仍然存在、两个符号未被合并，不得只核对源文件中的拼写，也不得只看编译器是否接受这种写法。检查过程与结果留存备查。工具能力不满足时不得自行降低要求，按更换工具或整改处理。
实现定义行为的记录义务
实现定义行为是C标准允许实现自行选择但要求实现给出文档说明的行为。凡代码的正确性依赖于某一实现定义行为时，必须在使用前查明目标实现的选择，并记录该选择、适用条件和依据，仅记录“由编译器决定”不构成记录。典型对象包括普通char的符号性、位域的排列与存储布局、浮点格式与舍入方式、整数除法的商取整方向等。不要求实现说明的行为（未规定行为）与未定义行为不作留证处理，而按4.4节的要求一律不得依赖或不得出现。
未定义行为与未规定行为
未定义行为是指C标准对该写法不规定任何结果的行为：一旦触发，编译器可以做任何事，程序结果不可预测。常见情形包括有符号整数溢出、数组越界访问、对同一对象的两次访问之间没有序列点、移位量不小于类型位宽，以及解引用无效指针等。此类行为一律不得出现，不能以"当前编译器恰好得到预期结果"为由保留。
未指定行为是指标准给出多种可能、但不要求实现说明选哪一种的行为，例如同一表达式中多个函数实参的求值顺序、函数实参的求值顺序与函数体执行之间的先后。此类行为不要求留证，但代码的正确性不得依赖其中某一种选择：各种允许的求值顺序下，计算结果和可观察行为都应符合要求。通常的做法是拆成多条语句，用语句顺序代替表达式内部的隐含顺序，而不是依赖某一次求值恰好按预期次序发生。
运行时失效防护与验证
对运行期间可能发生的越界访问、无效指针、除零和算术异常，至少采用静态分析、动态分析或显式检查中的一种措施加以处理，并把已识别的风险与实际的分析结果或防护证据逐项对应，使“风险—措施—证据”可追溯。空指针检查只排除空指针一种情形，不能替代对对象是否存在、生命周期是否有效、地址与对齐是否正确、类型访问是否合法以及是否处于实际可访问范围的完整论证。硬件寄存器映射还须满足目标平台的访问宽度与读写副作用要求。
字符集与编码
须分别记录源文件采用的字符集与编码，以及字符常量、字符串字面量在运行时所使用的执行字符集映射，文件编码正确不能证明运行时编码相同。涉及协议、文件或外设数据时，应明确该处使用的是C语言字节还是8位协议字节，并记录单位与转换约定。
本章与其他章节的关系
本章只规定适用范围、合规基线、留证义务和验证总纲。凡是能够落到某一类语句、构造或文件属性的具体要求，均写在后续详细标准中。本章与后续详细标准的表述如有重叠，以具体标准给出的具体判据为准。
C代码标准细则
源代码组织与文件结构
目录与模块组织
		源文件必须保存为UTF-8编码。
	规则说明：
项目代码文件统一采用UTF-8编码，编辑器与版本管理工具应按同一编码读取和保存。
	规则示例：
无。
目录设计必须便于浏览和识别用途并遵循组织规定。
	规则说明：
开发前必须查阅受控的组织目录规定。设计目录时明确文件夹用途、文件所属模块和浏览方式，避免层次混乱或职责不清。实际项目目录在设计及配置资料中确定，不在本标准中预设固定路径。
	规则示例：
无。
头文件与源文件职责
头文件必须禁止定义具有静态存储期的对象。
	规则说明：
头文件不得定义具有静态存储期的对象，包括文件作用域对象、暂定定义和函数体内的static对象，这些实体放所属模块的.c文件。头文件可保留必要的extern对象声明、类型和宏。符合规则SQS_004的static inline函数体内可定义自动局部变量，不能把它们误判为本条禁止的静态存储期对象。
	规则示例：
正例：
/*sensor.h*/
extern unsigned int Sensor_count;
/*sensor.c*/
unsigned int Sensor_count=0U;
反例：
/*sensor.h*/
static unsigned int Sensor_count=0U;
普通函数必须在.c文件中定义，头文件仅允许static inline函数定义。
	规则说明：
普通函数的实体定义放所属.c文件，头文件中的函数定义必须使用static inline，相关声明也保持相同的static inline说明并设置包含保护。头文件不定义单独的inline或extern inline函数，避免外部定义及不同编译语义产生歧义。inline不保证实际展开，执行时间、栈和代码规模仍按目标构建结果验证。
	规则示例：
正例：
/* sensorUtil.h: inside inclusion guard */
static inline unsigned int Sensor_getZero(void);
static inline unsigned int Sensor_getZero(void)
{
    return 0U;
}
反例：
/* sensorUtil.h */
inline unsigned int Sensor_getZero(void)
{
    return 0U;
}
文件内部结构
C源文件必须按统一顺序设置内容区段和段注释。
	规则说明：
C源文件依次设置文件头、文件包含、宏定义、类型声明、变量定义、函数声明、函数定义区段，并用对应段注释标识。没有内容的区段按统一文件模板保留说明。函数定义区段排在函数声明之后。
	规则示例：
无。
头文件必须按统一顺序设置接口区段和段注释。
	规则说明：
头文件在包含保护内依次组织文件头、文件包含、宏定义、类型声明、变量声明和函数声明区，并设置段注释。变量区命名为VARIABLE DECLARATIONS，仅放必要的extern声明。确有头文件内联函数时，在函数声明区之后设置STATIC INLINE DEFINITIONS区，仅按规则SQS_004定义static inline函数。
	规则示例：
无。
标识符与命名
通用命名约定
标识符必须清楚表达用途，并使用易读易拼写的名称。
	规则说明：
标识符应直接表达对象含义或操作职责，使用有实际意义、易读易拼写的简短词语。不能以压缩长度为由使用晦涩缩写。缩写范围按规则SQS_017执行。
	规则示例：
正例：
/* Inside a function; zero represents the stopped state. */
int engineSpeedRpm = 0;
反例：
/* Inside a function. */
int xqz = 0;
不同实体必须不可复用名称，并避免使用泛化名称。
	规则说明：
在全系统范围内不把同一名称赋给不同用途的对象、函数或其他实体，并避免data、temp等泛化名称，采用模块和用途信息区分含义。同一头文件引入同一声明不属于名称复用，本项目也允许同一受控头文件static inline定义在不同翻译单元形成的内部实例使用同一名称，但不得借此为不同实现复用名称。
	规则示例：
无。
不同名称空间中的标识符必须使用不同拼写，结构体和联合体成员除外。
	规则说明：
普通标识符、标签等不同名称空间不可使用相同名称。
	规则示例：
正例：
struct Sensor_State
{
    int value;
};
/* File scope. */
int Sensor_stateCode = 0;
反例：
struct Sensor_State
{
    int value;
};
/* File scope: the spelling repeats the tag. */
int Sensor_State = 0;
不同来源的静态对象和函数必须使用不同名称。
	规则说明：
不同来源或用途的静态存储期对象和函数在整个程序中必须使用不同名称，不得仅为规避链接冲突而依赖static复用名称，也不得为函数体不同的两个静态函数复用名称，但同一受控头文件中的static inline定义被多个翻译单元包含时，各内部实例可以使用同一名称。
	规则示例：
无。
标准库保留的名称必须保持原义，禁止自行定义、重定义或取消定义。
	规则说明：
项目不得占用标准库保留标识符，也不得通过宏等方式修改其含义。系统实现拥有的名称应保留给相应库和工具链使用。
	规则示例：
正例：
#define APP_ERROR_NONE 0
反例：
#define errno 0
自定义标识符必须避免复用标准库宏、对象和函数的名称。
	规则说明：
自定义变量、宏和函数不得采用标准库已有名称，即使没有包含相应头文件，也不能认为这些名称可以自由复用。
	规则示例：
正例：
/*Inside a function.*/
int appStatus=0;
反例：
/*Inside a function;this reuses a reserved library name.*/
int errno=0;
自定义名称和宏必须避开C关键字及易混淆拼写。
	规则说明：
不得用自定义标识符或宏定义、重定义C关键字，也不得使用容易与关键字误认的拼写，不得用宏覆盖基本类型关键字。
	规则示例：
正例：
int switchState=0;
反例：
#define int long
int switch=0;
内部和外部标识符必须能在前31个字符内相互区分。
	规则说明：
不同的项目自定义标识符必须在前31个字符内相互区分，不得仅依赖第32个及之后的字符。名称总长度还须满足项目31字符上限。
	规则示例：
正例：
sensorChannel1MeasuredValue
sensorChannel2MeasuredValue
反例：
无。
项目自定义标识符必须不超过31个字符。
	规则说明：
项目自定义标识符的完整名称不超过31个字符，计数包括模块前缀、字母、数字、下划线和类型后缀。语言、启动接口或ABI规定的固定名称按接口要求使用，并记录依据，不能按厂商身份或既有代码自动豁免。
	规则示例：
正例：
/* Inside a function. */
int requestedSpeedRpm = 0;
反例：
/* This identifier has more than 31 characters. */
int requestedEngineSpeedMeasuredRpmValue = 0;
不同标识符必须使用有明显区别的名称，不可仅靠大小写区分。
	规则说明：
同一系统中的不同标识符不得只改变字母大小写，名称应体现实际用途差异，避免阅读、检索或维护时混淆。
	规则示例：
正例：
/* Inside a function. */
int inputCount = 0;
int outputCount = 0;
反例：
/* Inside a function. */
int value = 0;
int Value = 0;
建议避免自造缩写，仅使用行业或项目约定的缩写。
	规则说明：
命名时建议使用易理解的完整单词。采用缩写时，其含义应已在行业或项目中形成统一约定，避免不同人员产生不同理解。
	规则示例：
正例：
/* Inside a function. */
int temperatureC = 0;
/* CAN is an abbreviation defined by the project glossary. */
反例：
/* Inside a function. */
int tmpVal = 0;
/* This abbreviation is not defined in the project glossary. */
标识符必须避免使用汉语拼音命名。
	规则说明：
以英文词语表达对象和功能，不用汉语拼音替代业务含义。
	规则示例：
正例：
/*Inside a function.*/
int speedRpm=0;
反例：
/*Inside a function.*/
int zhuanSuRpm=0;
互斥状态和相反操作必须采用对应的反义名称。
	规则说明：
成对功能或相反含义的变量使用一致的词组，如Enable/Disable、Open/Close，使名称反映它们的关系。
	规则示例：
正例：
void Valve_enable(void);
void Valve_disable(void);
反例：
void Valve_enable(void);
void Valve_stopSomething(void);
名称中的数字编号必须统一格式。
	规则说明：
	项目内不得混用数字3与003等编号风格，使用数字1、2、3进行编号，不用前导零。
	规则示例：
正例：
/* Inside a function. */
int status3 = 0;
int status4 = 0;
反例：
/* Inside a function; numbering uses inconsistent formats. */
int status3 = 0;
int status004 = 0;
建议仅在逻辑确需编号时使用带数字的名称。
	规则说明：
	优先用含义区分同类对象，不用Value1、Value2等无意义编号，通道号等确有顺序含义的数字可以保留。
	规则示例：
正例：
/* Inside a function. */
int targetSpeedRpm = 0;
int actualSpeedRpm = 0;
反例：
/* The suffixes do not express a required channel or index. */
int value1 = 0;
int value2 = 0;
标识符必须避免以下划线开头或结尾。
	规则说明：
	项目自定义标识符不得以下划线开头或结尾并遵守C99保留标识符要求。语言、启动或ABI规定的固定名称按受控接口保留，不能把系统头文件的保留名称写法扩大为项目自定义名称的许可。
	规则示例：
正例：
/* Inside a function. */
int sampleCount = 0;
反例：
/* Inside a function. */
int _sampleCount = 0;
int sampleCount_ = 0;
标识符中必须避免连续出现两个下划线。
	规则说明：
	名称中不得出现“__”（连续两个下划线），需要分隔名称部分时，使用单个下划线，并保持该类标识符的命名方式一致。
	规则示例：
正例：
/*File scope.*/
int Sensor_value = 0;
反例：
/*File scope.*/
int Sensor__value = 0;
文件命名
文件主名必须包含模块标识和用途名称。
	规则说明：
	文件主名由模块标识和有意义的用途名称组成，用小驼峰形式直接连接，主名中不插入下划线。模块缩写采用项目词汇表中的统一形式。
	规则示例：
正例：
sensorInput.c
反例：
input.c
随产品交付的头文件和源文件必须具有唯一名称。
	规则说明：
	产品内交付的.h和.c文件必须避免与其他模块的同类文件重名，防止包含路径或构建配置不同而选中错误文件。
	规则示例：
正例：
sensorDriver.c
motorDriver.c
反例：
sensor/common.c
motor/common.c
不同文件的名称必须有明显区别，禁止仅靠大小写区分。
	规则说明：
	不同文件不得使用只在大小写上有区别的名称，避免在大小写处理方式不同的文件系统或工具中产生冲突。
	规则示例：
正例：
sensorInput.c
sensorOutput.c
反例：
sensor.c
Sensor.c
C接口与实现分别使用.h和.c，同类文件扩展名必须一致。
	规则说明：
	C接口头文件使用.h扩展名，C实现文件使用.c扩展名。其他非标准文件类型使用项目约定的扩展名，同一类型不得混用扩展名。文件主名的构成和大小写分别按对应命名条目执行。
	规则示例：
正例：
sensorInput.h
sensorInput.c
反例：
sensorInput.H
sensorInput.C
文件名必须使用小写字母开头的驼峰命名。
	规则说明：
	文件名的首个单词以小写字母开头，后续拼接单词的首字母大写，其余字母按单词正常书写。
	规则示例：
正例：
sensorDriver.c
反例：
SensorDriver.c
文件主名必须只包含字母和数字。
	规则说明：
	除分隔扩展名所需的点号外，文件名必须只使用字母和数字，不得包含空格、加号、减号、下划线或其他特殊字符。
	规则示例：
正例：
sensorDriver2.c
反例：
sensor_driver.c
sensor-driver.c
类型、宏与常量命名
类型名称必须有明确含义，并以大写字母开头。
	规则说明：
	项目自定义的结构体、联合体和枚举标签以及typedef别名，采用有明确含义且首字母大写的名称，并执行模块前缀规则。标签使用“模块名_类型名”（ModuleName_TypeName）形式，typedef别名另加_t后缀。标准库和语言、启动或ABI规定的固定名称保持规定拼写。
	规则示例：
正例：
struct Sensor_State;
反例：
struct sensor_state;
typedef名称必须唯一。
	规则说明：
	类型别名必须使用独有名称，不能将同一名称再用于其他typedef或不同种类的标识符。
	规则示例：
正例：
typedef int Sensor_Value_t;
/* Inside a function. */
int sensorValue = 0;
反例：
typedef int Sensor_Value_t;
void Sensor_test(void)
{
    int Sensor_Value_t = 0;
}
结构体、联合体和枚举的标签名称必须唯一。
	规则说明：
	struct、union和enum后面的标签必须有独有名称，不能将同一拼写再用于其他标签或不同种类的标识符。
	规则示例：
正例：
struct Sensor_State
{
    int value;
};
/* File scope. */
int Sensor_count = 0;
反例：
struct Sensor_State
{
    int value;
};
/* The object repeats the tag spelling. */
int Sensor_State = 0;
宏、枚举项及文件作用域的软件const对象必须采用全大写命名。
	规则说明：
	项目宏、枚举项和文件作用域的软件const对象采用全大写名称，多个单词用单个下划线分隔，名称以字母开头，可以含数字。局部const对象和const形参按对应变量命名规则执行。硬件寄存器按其访问角色命名，不因只读限定而视为软件命名常量。标准头文件规定的名称保持标准拼写。自定义类型别名不适用本条，仍执行模块前缀和_t后缀要求。
	规则示例：
正例：
/* File scope. */
#define SENSOR_MAX_COUNT (16U)
const unsigned int SENSOR_DEFAULT_COUNT = 0U;
/* Inside a function. */
const unsigned int sampleCount = 0U;
反例：
/* File scope. */
#define sensorMaxCount (16U)
const unsigned int sensorDefaultCount = 0U;
t类型定义名称必须以模块名和下划线开头。
	规则说明：
	项目自定义的结构体、联合体、枚举标签以及typedef别名，使用首字母大写的驼峰模块名加单个下划线，再写有意义的类型主体名称。标签如Sensor_State，typedef别名如Sensor_State_t。经许可的寄存器union同样执行这一规则，标签如Sensor_Register，别名如Sensor_Register_t，不另强制_u。标准类型和固定接口名称保持规定拼写。
	规则示例：
正例：
typedef int Sensor_Value_t;
反例：
typedef int sensorValueType;
项目自定义typedef别名必须以_t结尾。
	规则说明：
	项目自定义的typedef别名在类型主体名称后加_t并同时满足模块前缀要求，如Sensor_State_t。结构体、联合体和枚举的标签不因本条而强制增加_t。标准库类型和规定的固定接口类型保持规定拼写。
	规则示例：
正例：
typedef int Sensor_State_t;
反例：
typedef int Sensor_State;
变量命名
非布尔变量必须用名词或名词短语命名。
	规则说明：
	非布尔变量名称必须描述所保存的数据或对象，采用名词或名词短语。对应行业或项目标准已有术语时，建议采用相同或紧密关联的名称。布尔变量采用判定词语，不套用本条的名词形式。
	规则示例：
正例：
/* Inside a function. */
int sensorCount = 0;
反例：
/* This object name describes an action instead of stored data. */
int readSensor = 0;
变量名必须表达用途并至少包含2个字母。
	规则说明：
	变量名必须有实际含义，且至少包含2个字母，不使用单字母变量名，不使用容易与数字混淆的l、I、O。不得仅靠添加数字凑成看似较长的无意义名称。
	规则示例：
正例：
/*Inside a function.*/
int sampleCount=0;
反例：
/*Inside a function;each name has only one letter.*/
int x=0;
int x1=0;
全局变量必须采用“模块名_变量名”形式。
	规则说明：
	全局变量采用“首字母大写的驼峰模块名”+“单个下划线”+“首字母小写的驼峰变量主体名称”，如Sensor_sampleCount。
	规则示例：
正例：
/* File scope; an ordinary mutable object. */
unsigned int Sensor_sampleCount = 0U;
反例：
/* File scope; an ordinary mutable object. */
unsigned int SENSOR_SAMPLE_COUNT = 0U;
局部变量、形参及自定义成员必须使用小驼峰命名。
	规则说明：
	局部变量、形参及项目自定义struct或union成员采用小写字母开头的驼峰名称，后续单词首字母大写，局部const对象和const形参同样执行，不添加全局变量的模块前缀，用途、单位及布尔判定仍按对应规则命名。经许可的寄存器成员同样适用，不按厂商来源豁免。固定接口规定的名称按受控契约保留拼写并记录依据。
	规则示例：
正例：
#include <stdbool.h>

/** @brief Sample count and readiness state. */
struct Sensor_State
{
    unsigned int sampleCount;
    bool isReady;
};

/* Block scope; zero count and not ready are valid initial states. */
unsigned int acceptedCount = 0U;
const unsigned int initialCount = 0U;
struct Sensor_State state =
{
    .sampleCount = 0U,
    .isReady = false
};
反例：
#include <stdbool.h>

struct Sensor_State
{
    unsigned int SampleCount;
    bool IsReady;
};

/* Block scope; the variable name also starts with an uppercase letter. */
unsigned int AcceptedCount = 0U;
表示物理量的标识符必须在名称中体现单位。
	规则说明：
	变量表示时间、重量等带单位的量时，名称必须包含对应单位，例如timeoutMsec。单位标记要与实际存储数值的单位一致。
	规则示例：
正例：
/* Inside a function; a zero timeout means no waiting. */
unsigned int timeoutMsec = 0U;
反例：
/* The intended time unit is not visible in the name. */
unsigned int timeout = 0U;
布尔变量必须使用表示判定的名称。
	规则说明：
	布尔变量的主体名称使用is、has、can等判定词，准确表达真值所对应的条件，同时执行局部小驼峰或全局模块前缀要求。有效布尔的范围按规则SQS_202定义，不用名称代替类型检查。
	规则示例：
正例：
#include <stdbool.h>
/* Inside a function. */
bool isReady = false;
反例：
#include <stdbool.h>
/* Inside a function. */
bool readyValue = false;
布尔变量名必须描述取真时成立的条件。
	规则说明：
	按肯定的状态或条件命名，使真值与名称含义一致，避免反向命名造成双重否定。
	规则示例：
正例：
#include <stdbool.h>
/* Inside a function; true means the sensor is ready. */
bool isReady = false;
反例：
#include <stdbool.h>
/* True actually means the sensor is ready. */
bool isNotReady = false;
变量名称必须不可复用函数名或枚举常量名。
	规则说明：
	不得把函数名称或枚举常量名称用于另一个变量，即使位于允许重名的局部作用域也不得复用。变量名应表达数据用途，避免把操作或状态常量误认为可变对象。
	规则示例：
正例：
/* In an interface header. */
extern int Sensor_readSpeed(void);
/* Inside a function. */
int speedValue = 0;
反例：
extern int Sensor_readSpeed(void);
/* Inside a function; the object repeats the function name. */
int Sensor_readSpeed = 0;
变量名必须不得仅靠l/1或O/0等易混淆字符区分。
	规则说明：
	不同变量名不得只通过小写l与数字1、或大写O与数字0的替换来区分。应选用有语义差别的词语，避免字体和字号变化造成误读。
	规则示例：
正例：
/* Inside a function. */
int sensorCount = 0;
int motorCount = 0;
反例：
/* Inside a function. */
int valueO = 0;
int value0 = 0;
函数命名
函数名必须说明执行的动作或提供的信息。
	规则说明：
	函数名称必须直接反映所执行的操作、判定或所提供的信息，不能使用与实际职责无关的泛化名称。返回布尔条件的名称应使读者能按真假问题理解。
	规则示例：
正例：
int Sensor_readTemperatureC(void);
反例：
int Sensor_handle(void);
函数名必须采用“模块名_动作名”形式。
	规则说明：
	项目可自由命名的函数采用ModuleName_actionName：模块部分首字母大写，动作部分使用小驼峰。非布尔函数用动词描述动作，布尔返回函数使用is、has、can等判定词。语言、启动接口或ABI强制规定的入口名称按规定使用，并记录依据和适用范围，不得以厂商来源为由扩大例外。
	规则示例：
正例：
void Sensor_readValue(void);
/* bool is provided by stdbool.h. */
bool Sensor_isReady(void);
反例：
void SensorReadValue(void);
void Sensor_READ_VALUE(void);
函数名中的约定缩写必须统一且服从驼峰首字母规则。
	规则说明：
	函数名称中的缩写必须来自行业或项目词汇表。缩写位于词中时按约定写法，如Sensor_readADC，处于模块部分或动作部分开头时，仍须满足相应首字母规则。词汇表应记录受控拼写，不能把动作部分整体写成大写。
	规则示例：
正例：
Sensor_readADC
Sensor_readCPUStatus
反例：
Sensor_readAdc
Sensor_READADC
返回布尔值的函数必须用判定含义的词语命名。
	规则说明：
	返回布尔值的函数，其动作部分使用is、has、can等判定词，并准确表达返回真时的条件。同时采用ModuleName_actionName形式，动作部分首字母小写，判定词不构成命名规则的例外。
	规则示例：
正例：
#include <stdbool.h>
bool Sensor_isReady(void);
反例：
#include <stdbool.h>
bool Sensor_value(void);
程序版式
行宽与换行
每个源代码行必须不超过80个字符。
	规则说明：
	每行按源文件中实际保存的字符计数，包含缩进和空格，最多80个字符。编辑器显示的行号不属于源文件内容，不计入，超长内容按换行规则拆分。
	规则示例：
无。
超长语句必须在逗号或运算符后换行。
	规则说明：
	超过80字符的语句必须拆行。逗号或连接表达式的运算符保留在前一行末尾，续行按表达式层次缩进。
	规则示例：
正例：
result = firstPart +
    secondPart;
反例：
result = firstPart
    + secondPart;
长表达式必须在低优先级运算符处换行。
	规则说明：
	拆分长表达式时，优先在较外层、较低优先级的运算符之后换行，保持运算符在前一行末尾，同时用括号明确混合运算的组合关系，避免切断紧密结合的子表达式。
	规则示例：
正例：
/*Inside a function;all operands are unsigned int.
*Products and their sum are within the required range.*/
result=(first*scale)+
(second*scale);
反例：
/*The continuation begins with the operator.*/
result=(first*scale)
+(second*scale);
缩进
缩进必须使用空格，禁止使用Tab字符。
	规则说明：
	代码缩进必须由空格组成，不得用Tab替代，也不得混用Tab和空格，避免不同编辑器显示不同的缩进宽度。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
/* A tab character precedes the call. */
	Sensor_run();
每一级缩进必须使用4个空格。
	规则说明：
	同一代码层级必须保持一致的缩进宽度。每增加一级缩进就增加4个空格，不能混用2个、4个等不同宽度。
	规则示例：
无。
最外层代码必须从第1列开始书写。
	规则说明：
	最外层声明和定义从第1列开始，进入代码块后按缩进规则增加缩进。函数体大括号与函数定义行起点对齐。
	规则示例：
正例：
void Demo_run(void)
{
    Demo_step();
}
反例：
void Demo_run(void)
    {
        Demo_step();
    }
进入代码块后，块内语句必须增加一级缩进。
	规则说明：
	大括号之间的语句必须比外层增加一级缩进，离开该代码块后恢复外层缩进。每一级的宽度按SQS_053执行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
Sensor_run();
}
注释必须与所说明的代码保持相同缩进。
	规则说明：
	将注释放在对应代码层级，避免注释对齐到外层而使说明对象不明确。
	规则示例：
正例：
/* Within a control block. */
    /* Update speed. */
    Sensor_updateSpeed();
反例：
/* Within a control block; the comment is misaligned. */
/* Update speed. */
    Sensor_updateSpeed();
同一switch中的case标签必须保持一致缩进。
	规则说明：
	各case标签位于同一视觉层级，避免缩进差异暗示并不存在的包含关系。
	规则示例：
正例：
/* Block scope; state has enum Sensor_State type; both actions return void. */
switch (state)
{
    case SENSOR_READY:
    /* Both states intentionally share the same action. */
    case SENSOR_WAITING:
        Sensor_run();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        case SENSOR_WAITING:
        Sensor_run();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
case中的处理代码必须比标签多缩进一级。
	规则说明：
	分支内的逻辑语句统一缩进到case标签下一层，并在相同层级左对齐，清晰区分标签与处理内容。
	规则示例：
正例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        Sensor_run();
        break;

    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
    Sensor_run();
    break;

    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
大括号版式
右大括号必须独占一行，并与开始该结构的关键字对齐。
	规则说明：
	函数和控制代码块的右大括号单独成行，并与开启该结构的语句起点对齐，类型定义和多行聚合初始化的大括号同样分行，并与声明或定义起点对齐。短聚合初始化可写在同一行，如{0U}。类型结束所需的分号或初始化后的分号可紧接右大括号，不得把块内执行语句与右大括号写在同一行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run(); }
函数体左右大括号必须各占一行，并与函数定义行起点对齐。
	规则说明：
	函数体左大括号写在函数头下一行，右大括号在函数体末尾独占一行。二者与函数定义行的起始缩进对齐，不根据返回类型的长度向右移动到函数名单词所在列。
	规则示例：
正例：
void Sensor_run(void)
{
    Sensor_update();
}
反例：
void Sensor_run(void) {
    Sensor_update(); }
控制结构左大括号必须另起一行，并与控制语句对齐。
	规则说明：
	if、else、for、while、do、switch等控制结构的左大括号写在对应语句的下一行，并与该控制语句处于同一缩进列。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady) {
    Sensor_run();
}
else和do-while中的while必须写在前一代码块右大括号的下一行。
	规则说明：
	if-else结构的else，以及do-while结构的while，必须在前一块结束后另起一行，不能与右大括号写在同一行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
else
{
    Sensor_wait();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
} else
{
    Sensor_wait();
}
空格使用
二元及三目运算符与同行操作数之间必须各留一个空格。
	规则说明：
	二元运算符以及三目运算符的“?”和“:”与同行操作数之间各留一个空格。按换行规则在运算符之后断行时，不添加行末空格，下一行按续行缩进书写。
	规则示例：
正例：
/* Inside a function; operands and result are int objects.
 * The sum is representable. */
result = first + second;
/* isReady is bool; both alternatives are int. */
result = isReady ? first : second;
反例：
/* Inside a function; operands and result are int objects.
 * The sum is representable. */
result=first+second;
result = isReady?first:second;
一元运算符必须紧邻其操作数。
	规则说明：
	一元运算符与其操作数之间不留空格，sizeof采用括号形式时，括号内侧不留空格。
	规则示例：
正例：
#include <stdbool.h>
/* Inside a function. */
int sampleValue = 0;
int *samplePtr = &sampleValue;
bool isFailed = false;
bool isReady = !isFailed;
反例：
#include <stdbool.h>
/* Inside a function. */
int sampleValue = 0;
int *samplePtr = & sampleValue;
bool isFailed = false;
bool isReady = ! isFailed;
指针声明中的“*”必须紧邻被声明名称。
	规则说明：
	在指针变量或指针参数的声明中，星号紧靠对应的名称，写为int*sample。该规则只规定声明格式，表达式中的解引用与取地址按一元运算符空格规则执行。
	规则示例：
正例：
#include <stddef.h>
/* Inside a function. */
int *samplePtr = NULL;
反例：
#include <stddef.h>
/* Inside a function. */
int* samplePtr = NULL;
成员访问、数组下标及函数名与括号之间必须不得插入空格。
	规则说明：
	成员访问符“.”和“->”紧邻对象及成员名，数组名紧邻“[”，下标括号内侧不留空格，函数声明、定义和调用中的函数名紧邻左括号。逗号不属于本条的无空格符号范围。
	规则示例：
正例：
/* Independent expressions inside a function, not whole statements.
 * sample has an int member value; samplePtr points to that type.
 * samples is a valid int array and index is within its bounds. */
sample.value
samplePtr->value
samples[index]
Sensor_run()
反例：
/* The same independent expressions with incorrect spacing. */
sample . value
samplePtr -> value
samples[ index ]
Sensor_run ()
圆括号内侧必须不得留空格。
	规则说明：
	普通表达式、条件、参数列表以及类型转换的左圆括号后和右圆括号前不插入空格。函数名与左括号的间隔、逗号及分号分别按其专门规则检查。
	规则示例：
正例：
/* isReady is bool; first, second and result are int objects.
 * The sum is representable. */
if (isReady)
{
    result = (first + second);
}
反例：
/* The same types and range preconditions apply. */
if (isReady)
{
    result = (first + second);
}
逗号前必须不得留空格，同一行逗号后留一个空格。
	规则说明：
	用于参数或列表分隔的逗号前不留空格。同一行逗号后还有内容时，必须留一个空格，逗号在行末时不添加尾随空格。
	规则示例：
正例：
/* Inside a function; the visible prototype matches both arguments. */
Sensor_set(mode, value);
反例：
/* The same prototype and argument types apply. */
Sensor_set(mode,value);
分号前必须不得留空格，非行末分号后留一个空格。
	规则说明：
	分号紧邻前面的内容，若同一行后面仍有内容，分号后留一个空格。若分号位于行末，不添加尾随空格。该规则适用于for控制部分等情形。
	规则示例：
正例：
/* Inside a function; index is unsigned int and initialized.
 * SAMPLE_COUNT is an unsigned integer constant below UINT_MAX. */
for (index = 0U; index < SAMPLE_COUNT; index++)
{
    Sensor_processIndex(index);
}
反例：
/* The same loop context and bounds apply. */
for (index = 0U ;index < SAMPLE_COUNT ;index++)
{
    Sensor_processIndex(index);
}
不同逻辑单元之间必须留一个空行，禁止随意插入空行或在文件末尾保留空白行。
	规则说明：
	同一代码块内，不同逻辑单元必须用一个空行分隔，不得插入无意义的空行，文件末尾也不得保留多余空白行，末行的换行符不	等于额外空白行。
	规则示例：
正例：
/* Inside a function; input/result are int; prototypes match. */
input = Sensor_read();

result = Sensor_compute(input);
反例：
/* The same objects and prototypes apply. */
input = Sensor_read();

result = Sensor_compute(input);
相邻case分支之间必须用空行分隔。
	规则说明：
	前一分支的最后一行代码与下一case标签之间插入空白行，使不同处理路径边界清楚。
	规则示例：
正例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        Sensor_run();
        break;

    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        Sensor_run();
        break;
    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
语句与指令版式
每行必须只写一条语句或定义一个变量。
	规则说明：
	同一行不定义多个变量，也不串写多条独立执行语句。for的三个控制部分及宏的规定完整结构按对应专条书写，不因本条而拆坏语法。
	规则示例：
正例：
/* Inside a function. */
int count = 0;
int index = 0;
反例：
/* Inside a function. */
int count = 0, index = 0;
控制语句与其执行语句必须分行书写。
	规则说明：
	if、for、while、do等控制语句单独成行，受控语句写在后续行中，不紧接条件书写。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady) { Sensor_run(); }
预处理指令必须从第1列开始。
	规则说明：
	#include、#define、#if等预处理指令的#必须位于行首，不能因嵌套条件编译而向右缩进。
	规则示例：
正例：
#ifdef SENSOR_DEBUG
#define SENSOR_TRACE (1U)
#endif
反例：
#ifdef SENSOR_DEBUG
    #define SENSOR_TRACE (1U)
#endif
空语句必须单独占一行，后接注释时必须先留空白字符。
	规则说明：
	表示空语句的分号必须独立成行，可以在其后添加说明注释，紧接分号的第一个字符须为空白。不得把空语句藏在其他代码行末。预处理前的源文件排版也须满足本条。
	规则示例：
正例：
/* Inside a function; isReady is bool. */
if (isReady)
{
    ; /* No recovery is required in the ready state. */
}
else
{
    Sensor_recover();
}
反例：
/* Inside a function; isReady is bool. */
if (isReady)
{
    ;/* No recovery is required in the ready state. */
}
else
{
    Sensor_recover();
}
注释基本要求
建议用清晰的代码表达含义，避免添加重复代码内容的注释。
	规则说明：
	能通过命名、声明或代码结构表达的信息，建议直接在代码中说明。注释用于补充代码无法直接表达的目的、约束和原因，不宜逐句复述实现。
	规则示例：
正例：
/* Allow the sensor to settle before sampling. */
Sensor_waitForSettling();
反例：
/* sampleCount is a bounded unsigned counter. */
sampleCount++; /* Increment sampleCount. */
代码注释必须使用英文。
	规则说明：
	注释中的说明文字采用英文，减少中文字符编码与开发工具不兼容引起的显示或编译问题。
	规则示例：
正例：
/*Read speed.*/
反例：
/*读取转速*/
注释可使用C99块注释或单行注释，必须进制反斜杠续接单行注释。
	规则说明：
	允许配对的“/*...*/”块注释以及“//”单行注释。文件头、函数头、Doxygen和段落注释继续执行对应格式专条，简短说明可使用“//”。不得在“//”注释行末放反斜杠，防止预处理续行吞并下一行代码，需要多行说明时使用块注释或每行单独写“//”。
	规则示例：
无。
注释内部必须避免再次出现“/*”字符序列。
	规则说明：
	项目注释正文不得再次包含“/*”字符序列，注释自身的起始标记不计入。C99块注释不支持嵌套，本项目也限制单行注释正文中的该序列，避免误读。
	规则示例：
正例：
/*Explain the parameter without nesting comments.*/
反例：
/*Outer description/*Nested description*/
普通代码段说明注释必须放在段前，起始标记后留一个空格。
	规则说明：
	普通代码段的目的、约束或原因说明放在该段之前，紧邻对应代码，并与其保持相同缩进。块注释的“/*”之后及续行“*”之后，正文前留一个空格。Doxygen文件头、函数头和定义文档按专用模板执行。
	规则示例：
正例：
/* Validate the complete frame before decoding it. */
Frame_validate();
反例：
/*Validate the complete frame before decoding it. */
Frame_validate();
说明性注释与对应代码之间必须不留空行。
	规则说明：
	注释应紧邻被说明的代码，防止空行使读者误判注释的适用对象。
	规则示例：
正例：
/*Update speed.*/
Sensor_updateSpeed();
反例：
/*Update speed.*/
Sensor_updateSpeed();
单行代码说明必须在起始标记后留一个空格。
	规则说明：
	普通单行代码说明采用“/*...*/”或“//”，完整起始标记与正文之间留一个空格。在不超过80字符且不影响阅读时置于行末，否则紧邻放在代码上方。“//”不得反斜杠续行，Doxygen文档按专用模板执行。
	规则示例：
正例：
sampleCount++; // Count the accepted sample.
反例：
sampleCount++; //Count the accepted sample.
建议仅在有助识别逻辑边界时添加结束说明。
	规则说明：
	代码结构较难识别时，建议在结束处说明所结束的业务阶段或约束，也可通过拆分函数、降低嵌套及清晰命名改善结构。不按代码段长短或嵌套达到3层机械要求结束注释，不重复显然可见的括号信息。添加说明时仍须满足大括号、else和do-while的排版要求。
	规则示例：
无。
不再需要的代码必须删除，禁止通过注释保留历史代码。
	规则说明：
	不得将整段代码注释掉后继续留在源文件中。代码不再需要时必须移除，不能以保存历史为由保留注释掉的旧实现。
	规则示例：
无。
临时停用代码必须用#if 0并说明原因，交付前清理。
	规则说明：
	开发过程中确需暂时排除代码时，使用#if 0与#endif包围，并说明原因和恢复或删除条件，不用块注释屏蔽代码。永久废弃代码直接删除。交付前应删除无需求支持的停用实现，因明确配置需求保留的条件编译须可追溯并纳入配置验证。
	规则示例：
正例：
#if 0
/* Temporarily disabled during interface review.
 * Restore or remove before release. */
Sensor_trace();
#endif
反例：
/* Old implementation kept only as history:
Sensor_trace();
*/
需求追溯
代码必须通过LLR或SDD标识符追溯到低级需求。
	规则说明：
	以函数为主要代码追溯单位，在函数头记录对应的有效LLR标识符，通过SDD间接追溯时，须有可查的SDD到LLR关联。函数内部职责不同的代码块可补充标识。手写代码、驱动和BOOT均在适用范围内，不得虚构需求编号，也不得把没有映射的SDD名称当作已经追溯。无法建立关联的代码应先评估其职责和保留依据。
	规则示例：
无。
需求追溯标识必须写入函数头注释的TRACE字段。
	规则说明：
	在函数头部统一记录所实现的LLR或SDD标识符，一个函数关联多条需求时，用逗号分隔各标识符。
	规则示例：
正例：
示例中的 LLR-EXAMPLE-001 仅演示字段格式，不是项目真实需求编号。
/**
 * @brief Update the sensor state.
 * PARAMETERS: none.
 * RETURNS: none (void).
 * @pre Sensor initialization has completed.
 * @post State reflects the validated input.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: input has been validated.
 * TRACE: LLR-EXAMPLE-001
 * DESIGN NOTES: none.
 */
void Sensor_update(void);
反例：
无。
文件头与修订记录
每个.c和.h文件必须有说明用途及基本信息的文件头。
	规则说明：
	文件开头必须记录文件名、用途、真实权利人及适用版权声明、作者、创建日期、创建和最后编辑年份，以及变更历史。变更历史包含评审、缺陷修复、功能调整的作者、日期和目的，随代码同步更新。第三方文件已有合法版权声明须按实际来源保留。
	规则示例：
无。
含TI代码的文件必须按其许可保留原有版权信息理。
	规则说明：
	仅当文件包含Texas Instruments提供或授权的代码时，按相应许可保留其版权、许可和免责声明，不擅自改写权利人。自主开发且不含TI代码的文件使用本项目真实版权信息。本条不要求给所有文件新增TI版权。
	规则示例：
无。
数据类型与宏注释
宏、typedef和结构体必须使用Doxygen格式编写充分的说明。
	规则说明：
	所有宏、类型别名和结构体都必须配有Doxygen注释，说明其用途及理解该定义所需的信息，使生成的文档能够解释这些定义。
	规则示例：
正例：
/** @brief Number of temperature samples. */
#define SAMPLE_COUNT (8U)
反例：
/*Number of temperature samples.*/
#define SAMPLE_COUNT(8U)
数据结构定义前必须说明用途和使用场景并按需补充用法。
	规则说明：
	在数据结构定义前说明其表示的内容、使用位置及设计原因。可按需补充创建、访问、传递和生命周期方面的推荐用法。使用项目规定的Doxygen形式，文档格式和生成要求单独执行。
	规则示例：
正例：
/**
 * Motor position and direction.
 * Used by the control module to keep state together.
 * Initialize before the first control cycle.
 */
struct Motor_State
{
    int position;
    int direction;
};
反例：
struct Motor_State
{
    int position;
    int direction;
};
枚举定义之前必须有注释，说明枚举用途及各成员含义。
	规则说明：
	枚举头注释必须说明该枚举表示什么，并清楚定义每个枚举成员的含义，不能只列出成员名称而不解释。
	规则示例：
正例：
/** @brief Sensor operating mode. */
enum Sensor_Mode
{
    SENSOR_MODE_IDLE, /**< Waiting for a start request. */
    SENSOR_MODE_RUN /**< Processing accepted samples. */
};
反例：
enum Sensor_Mode
{
    SENSOR_MODE_IDLE,
    SENSOR_MODE_RUN
};
全局变量必须有说明其功能的清晰注释。
	规则说明：
	注释应解释全局数据的用途，必要时补充单位、取值范围或状态含义，使调用方正确使用。
	规则示例：
正例：
/** @brief Engine speed in revolutions per minute. */
unsigned int Engine_speedRpm = 0U;
反例：
unsigned int Engine_speedRpm = 0U;
函数头注释
每个函数必须有说明接口、调用条件和追溯信息的函数头。
	规则说明：
	函数头说明名称、用途和假设、使用的全局数据、每个参数的输入输出含义、返回类型和所有可能的结果或错误状态、前置条件、后置条件及相关函数。TRACE字段记录关联需求，必要时写DESIGN NOTES。无相关内容的字段注明无。
	规则示例：
正例：
/**
 * @brief Read sensor speed and return status.
 * @param[out] speed Valid output buffer.
 * @return SENSOR_OK or SENSOR_ERROR.
 * @pre Sensor initialized; speed is not NULL.
 * @post Output valid only on success.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: configured channel is available.
 * TRACE: LLR-123
 * DESIGN NOTES: none.
 * @see Sensor_init
 */
反例：
/* Read speed. */
/* No parameter, status, conditions or TRACE details. */
函数头注释必须使用Doxygen格式。
	规则说明：
	函数头必须使用Doxygen可识别的注释块和标记，便于从源码生成函数接口文档。用途、参数和返回值等内容按对应规则填写。
	规则示例：
正例：
示例 TRACE 标识符仅演示格式。
/**
 * @brief Start sampling after initialization.
 * PARAMETERS: none.
 * RETURNS: none (void).
 * @pre Sensor initialization has completed.
 * @post Sampling is enabled.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: sampling hardware is available.
 * TRACE: LLR-EXAMPLE-001
 * DESIGN NOTES: none.
 */
void Sensor_start(void);
反例：
/*
 * @brief Start sampling after initialization.
 * PARAMETERS: none.
 * RETURNS: none (void).
 * @pre Sensor initialization has completed.
 * @post Sampling is enabled.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: sampling hardware is available.
 * TRACE: LLR-EXAMPLE-001
 * DESIGN NOTES: none.
 */
void Sensor_start(void);
Doxygen格式与文档生成
对外接口、宏、类型和全局数据必须有Doxygen文档，并生成PDF与HTML。
	规则说明：
	使用Doxygen说明对外接口、项目宏、类型定义和全局数据，函数头、枚举成员含义及其他专门文档要求仍同时执行。普通局部变量不机械要求Doxygen，仅在名称和上下文不能充分解释时补充说明。采用经确认的文档工具及配置，生成并检查PDF和HTML两种文档，确认内容对应当前代码。具体工具版本只记录在配置资料中。
	规则示例：
无。
预处理与头文件包含
头文件包含与保护
C源文件必须单独编译，禁止使用#include包含.c文件。
	规则说明：
	不得用#include包含.c文件。.c文件必须编译为目标模块，再参与程序链接，不能把其实现直接展开到另一个文件中。
	规则示例：
正例：
#include "sensorInput.h"
/* sensorInput.c is compiled separately and then linked. */
反例：
#include "sensorInput.c"
#include的文件参数必须形成尖括号或双引号包围的文件名。
	规则说明：
	包含指令必须形成<filename>或"filename"形式。
	规则示例：
正例：
#define DEMO_HEADER "demo.h"
#include DEMO_HEADER
反例：
#include demo.h
建议采用简单、可移植的头文件名称。
	规则说明：
	建议采用清晰的字母、数字及正常路径分隔形式并满足项目文件命名规则。C99头文件名中禁止出现单引号、反斜杠、“//”或“/*”，尖括号形式内还禁止双引号，因为这些写法具有未定义行为。路径通过包含目录配置和相对引用处理，不沿用旧规范的反斜杠例外。
	规则示例：
正例：
#include"sensorState.h"
反例：
#include"sensor'state.h"
#include必须使用相对名称，不得写绝对路径。
	规则说明：
	头文件位置通过工程包含目录配置和相对引用确定，避免绑定某台机器的盘符或目录。
	规则示例：
正例：
#include"sensorInput.h"
反例：
#include"C:/project/sensorInput.h"
非标准库头文件必须使用双引号包含。
	规则说明：
	项目自有或其他非标准库头文件使用#include"filename.h"。按经确认的目标实现和工程包含路径核对实际搜索结果，不把双引号搜索顺序写成所有编译器固定采用某个目录。
	规则示例：
正例：
#include"sensorInput.h"
反例：
#include<sensorInput.h>
#include必须置于普通C声明和执行代码之前。
	规则说明：
	#include之前只允许注释或其他预处理指令，不得先写普通变量声明、函数声明、定义或执行代码。包含保护可以在#include之前，将所需头文件集中在文件的包含区段。
	规则示例：
正例：
/* Module implementation. */
#include "sensorInput.h"

static int Sensor_sampleCount = 0;
反例：
static int Sensor_sampleCount = 0;
#include "sensorInput.h"
有对外接口的模块实现必须包含自身接口头文件。
	规则说明：
	有对外接口的模块源文件包含所属接口头文件，使声明与定义共同接受编译检查。没有对外接口的源文件不要求建立空头文件，私有函数在.c文件中提供原型。语言、启动或固定回调接口按受控接口规定的位置和形式声明，不随意改名或改签名。
	规则示例：
正例：
/* sensorState.c includes its owned interface declarations. */
#include "sensorState.h"
反例：
无。
头文件必须使用唯一宏的条件编译保护防止重复包含。
	规则说明：
	每个头文件采用#ifndef、#define和#endif完整包围需保护的内容，使同一翻译单元多次包含时只展开一次，保护宏在项目中唯一并遵守宏命名规则。采用C99同样支持的标准条件编译指令，不以#pragma once替代这一统一形式。
	规则示例：
正例：
#ifndef SENSOR_INPUT_H
#define SENSOR_INPUT_H
extern void Sensor_run(void);
#endif
反例：
/* Header without an inclusion guard */
typedef unsigned int Sensor_Count_t;
宏定义与展开
每项#pragma用法必须记录并说明其含义和影响。
	规则说明：
	必须记录采用的#pragma指令、用途、具体行为及对程序的影响，证明已理解这些编译器相关设置。不能只保留指令而没有说明。
	规则示例：
无。
项目自定义宏必须展开为完整允许形式，表达式整体必须配对加括号。
	规则说明：
	项目自定义宏在展开后必须构成完整的C语法单元，不得只拼出零散片段（例如宏体只给出左大括号、只给出半个运算符或半个函数名）。可用于表达式位置的宏，其替换列表限于下列形式：常量、字符串字面量、整体用括号包围的表达式、带大括号的初始化器、类型限定符、存储类说明符，以及do-while(0)结构。仅用于#ifdef、#ifndef或defined存在性检查的保护宏和配置宏，可采用空的替换列表。此类空宏只能出现在上述存在性检查中，不得作为数值表达式使用。
	规则示例：
正例：
#define SAMPLE_LIMIT(10U)
/*bool is supplied by<stdbool.h>.*/
反例：
#define BEGIN_BLOCK{
宏定义必须保持稳定，禁止使用#undef。
	规则说明：
	不得通过#undef取消已有宏定义。需要区分配置或名称用途时，应调整宏设计，避免同一位置之前和之后含义不同。
	规则示例：
正例：
#define INPUT_LIMIT 10U
#define OUTPUT_LIMIT 20U
反例：
#define LIMIT 10U
#undef LIMIT
#define必须放在代码块之外。
	规则说明：
	#define放在函数体等C代码块之外，避免宏的实际预处理影响范围与外观不符。
	规则示例：
正例：
#define LIMIT 10U

void Demo_run(void)
{
    Demo_step();
}
反例：
void Demo_run(void)
{
#define LIMIT 10U
    Demo_step();
}
函数式宏与参数
建议优先使用函数代替函数式宏。
	规则说明：
	实现同类功能时，建议优先使用有原型的普通函数或符合规则SQS_004的static inline函数，以获得参数类型检查和单次实参求值。不得假定inline一定展开，是否满足时间和空间约束按目标构建结果验证。
	规则示例：
正例：
static inline unsigned int Sensor_getZero(void);
static inline unsigned int Sensor_getZero(void)
{
    return 0U;
}
反例：
无。
宏定义中每次使用参数必须加括号，作为“#”或“##”操作数时除外。
	规则说明：
	宏替换列表中每次引用参数都用括号保护，直接用于“#”字符串化或“##”记号拼接的参数除外。括号不保证单次求值，也不建立求值顺序。
	规则示例：
正例：
/* Arguments are unsigned integers; the sum is representable. */
#define SAMPLE_SUM(left, right) ((left) + (right))
反例：
#define SAMPLE_SUM(left, right) (left + right)
函数式宏调用必须完整提供非空实参，零形参宏除外。
	规则说明：
	项目函数式宏有形参时，调用须按定义提供全部实参，且每个实参均非空。零形参宏可以正常写为NAME()。C99允许空实参，本条是为减少空替换和边界歧义采用的项目限制，不得将所有空实参诊断为C99语法错误。
	规则示例：
正例：
#define SAMPLE_IDENTITY(value) (value)
/* Inside a function; result and sampleCount have matching types. */
result = SAMPLE_IDENTITY(sampleCount);
反例：
#define SAMPLE_IDENTITY(value) (value)
/* A required argument is empty. */
result = SAMPLE_IDENTITY();
函数式宏的实参必须不含类似预处理指令的标记序列。
	规则说明：
	不得在函数式宏的实参内部嵌入#if等预处理指令，避免产生不可移植的解释。条件编译结构完整放在宏调用之外。
	规则示例：
正例：
#define SENSOR_FEATURE (1U)
#define SAMPLE_IDENTITY(value) (value)
/* Inside a function; result is unsigned int. */
#if SENSOR_FEATURE
result = SAMPLE_IDENTITY(1U);
#else
result = SAMPLE_IDENTITY(0U);
#endif
反例：
#define SENSOR_FEATURE (1U)
#define SAMPLE_IDENTITY(value) (value)
/* Inside a function; result is unsigned int. */
result = SAMPLE_IDENTITY(
#if SENSOR_FEATURE
    1U
#else
    0U
#endif
);
项目自定义函数式宏必须不得使用可变参数列表。
	规则说明：
	项目自定义函数式宏使用固定参数列表，不通过“...”和“__VA_ARGS__”创建可变参数宏。C99语法允许变参宏，本项目为便于接口检查而采用此限制。
	规则示例：
正例：
#define SENSOR_IS_ZERO(value) (0U == (value))
反例：
#define SENSOR_LOG(...) Sensor_log(__VA_ARGS__)
宏运算符
建议避免使用“#”和“##”预处理运算符。
	规则说明：
	建议避免宏中的字符串化和记号拼接，使源码可直接显示生成的标记和含义。优先使用明确字符串、标识符或普通接口替代。
	规则示例：
正例：
#define SENSOR_NAME"sensor"
反例：
#define SENSOR_NAME(x)#x
单个宏定义中的“#”和“##”运算符必须合计至多出现一次。
	规则说明：
	宏替换列表中的“#”和“##”合计至多出现一次，可以为零，#define指令起始的#不计入。
	规则示例：
正例：
#define SENSOR_TEXT "sensor"
反例：
#define SENSOR_JOIN3(left, mid, right) left ## mid ## right
条件编译
预处理指令即使位于被排除的区域中也必须语法有效。
	规则说明：
	即使条件编译排除某区域，项目仍要求其中预处理指令形式有效，尤其须核对#else、#elif和#endif。不得因为某工具忽略了错误指令就判定符合本条。
	规则示例：
正例：
#if 0
Demo_first();
#else
Demo_second();
#endif
反例：
#if 0
Demo_first();
#else1
Demo_second();
#endif
一组条件编译指令必须在同一文件中配对闭合。
	规则说明：
	同一组#if、#ifdef或#ifndef及其#elif、#else、#endif必须在同一文件配对闭合。被包含文件可以拥有自己的独立完整条件编译组，不得跨文件分拆同一组。
	规则示例：
无。
预处理指令中的宏标识符必须先定义后使用，存在性检查除外。
	规则说明：
	#if、#elif等指令中作数值使用的宏标识符须先定义，不得让拼写错误或遗漏定义被默认当成0。#ifdef、#ifndef和defined的操作数属于存在性检查，不要求被检查名称预先定义。
	规则示例：
正例：
#define SENSOR_FEATURE (1U)
/* Inside a function. */
#if SENSOR_FEATURE
Sensor_run();
#endif
反例：
/* SENSOR_FEATURE has never been defined. */
#if SENSOR_FEATURE
Sensor_run();
#endif
defined必须采用defined标识符或defined(标识符)形式。
	规则说明：
	defined的操作数必须是单个标识符，只采用defined NAME或defined(NAME)两种形式。不得将其他表达式作为操作数，也不得通过宏展开生成defined后参与#if或#elif求值。
	规则示例：
正例：
/* Inside a function. */
#if defined(SENSOR_FEATURE)
Sensor_run();
#endif
反例：
/* The operand is an expression instead of one identifier. */
#if defined(SENSOR_FEATURE > 0)
Sensor_run();
#endif
数据类型与类型转换
基本类型选择
建议优先使用stdint.h类型或经验证的位宽和符号性别名。
	规则说明：
	C99数值类型优先采用stdint.h提供且目标实现支持的类型。精确位宽intN_t/uintN_t仅在满足标准条件时存在，不得假定所有平台都有。需要最小位宽或快速类型时按范围选择int_leastN_t/ uint_leastN_t或int_fastN_t/ uint_fastN_t，并核对实际宽度。项目自定义封装遵守模块前缀及_t命名，标准类型名保持标准拼写。
	规则示例：
正例：
#include<stdint.h>
uint_least16_t sampleCount=0U;
建议浮点实现符合明确的浮点标准。
	规则说明：
	建议采用符合已定义标准的浮点实现，并记录格式、范围、有效精度、舍入方式及异常处理行为。结合float.h、实现文档和目标验证核对，不能仅凭float或double的名称推定表示形式。
	规则示例：
无。
普通char必须仅用于存储和使用字符值。
	规则说明：
	没有显式signed或unsigned的char用于字符语义，不得用于普通数值运算，避免其符号属性随实现变化。
	规则示例：
正例：
char letter='A';
反例：
char delta=-1;
signed char和unsigned char必须仅用于存储和使用数值。
	规则说明：
	这两种类型用于小整数、字节数值等数值语义。文本字符应使用普通char，不得混淆字符与数值用途。
	规则示例：
正例：
unsigned char checksum=0U;
反例：
unsigned char letter='A';
状态枚举必须保留对应类型，数值常量枚举按数值用途检查。
	规则说明：
	表示状态或类别的枚举值由对应enum类型的对象承载，保留状态集合的含义。仅用于编译期容量、索引界限等数值的枚举常量，可作为数组界限或参加数值运算，但须满足整数常量表达式、类型和范围要求，不可因此把状态枚举随意当普通整数。两种用途均须有具名enum定义和用途说明。
	规则示例：
正例：
/** @brief Operating states; IDLE is stopped, RUN is active. */
enum Sensor_State
{
    SENSOR_IDLE = 0,
    SENSOR_RUN
};

/** @brief Numeric element capacity, not an operating state. */
enum Sensor_Capacity
{
    SENSOR_CAPACITY = 16
};

/* Block scope. */
enum Sensor_State state = SENSOR_IDLE;
int samples[SENSOR_CAPACITY] = {0};
反例：
/* SENSOR_RUN is a state member of enum Sensor_State. */
int state = SENSOR_RUN;
数值类型转换
特殊情况下使用强制类型转换必须注明原因。
	规则说明：
	在转换处解释为何无法避免转换，以及相应的取值范围或精度条件，不能只写“类型转换”等重复代码的注释。
	规则示例：
正例：
/*value is a finite double;its integral part is within int range.*/
/*Truncate toward zero as required by the validated interface.*/
int count=(int)value;
反例：
/*value is double;no range or rounding rationale is provided.*/
int count=(int)value;
必须删除没有实质作用的类型转换。
	规则说明：
	只在确需改变类型语义或满足接口时使用转换，不保留把对象转回自身类型等冗余写法。
	规则示例：
正例：
/*value and result are int;value already holds valid data.*/
result=value;
反例：
/*value and result are int;no interface conversion is needed.*/
result=(int)value;
整数赋值必须处于目标类型范围内，包括无符号下界。
	规则说明：
	数值赋给整数对象前，保证它处于目标类型的可表示范围。转为无符号数时排除负的数值，不把回绕后的结果当作合法业务值。
	规则示例：
正例：
/* Block scope; value is int; result is unsigned int. */
if (0 <= value)
{
    result = (unsigned int)value;
}
反例：
/* Block scope; a negative numeric value is wrapped to unsigned. */
int value = -1;
unsigned int result = (unsigned int)value;
整数隐式转换必须遵守基础类型、符号性及常量范围要求。
	规则说明：
	本表“基础类型”指MISRA-C:2004的underlying type分析模型，不是C99实际求值类型：忽略整数提升，再按操作数类型、类型秩、符号性及目标范围分析运算类型。该模型不改变实际C99运算，模型范围和实际求值有效性都须满足。整型常量表达式实际为int或unsigned int时，按其值选能表示该值的最小普通同符号整数类型（不含bool/ _Bool），其他整型常量保持实际类型，字符常量按普通char处理。类型宽度和范围取经确认的目标实现，不照搬8/16/32位表，C99的long long纳入相同分析。
	类型转换条文中的“复杂表达式”指不是常量表达式、左值对象或单独函数返回值的表达式，例如变量加法、取反、移位属于复杂表达式，数组元素、解引用对象和单独函数调用结果本身不属于。括号不会改变这种分类，不能按运算符数量或阅读难度判定。
	不同基础类型的普通整数表达式，仅允许非复杂、非函数实参、非返回表达式隐式扩宽到相同符号性的类型，同一基础类型直接赋值不属于类型变化。整型常量用于赋值、初始化、常量实参或常量返回表达式时，须满足目标符号性和可表示范围，不得靠转换回绕制造有效值。字符常量可初始化普通char。比较或逻辑运算的真假结果以及标准true、false可用于bool初始化、赋值、bool形参及bool返回值，普通数值转成布尔状态须显式比较。需要扩宽运算时先转换操作数，不把结果对象的类型当作运算类型。
	规则示例：
正例：
/* Inside a function; target ranges have been checked. */
unsigned short sampleCount = 1U;
unsigned long wideCount = sampleCount;
/* stdbool.h is included. */
bool isReady = false;
char separator = ',';
反例：
/* left and right are int; their product may overflow int. */
long long wideResult = left * right;
浮点隐式转换必须限于扩宽，复杂表达式、函数实参和返回表达式必须保持类型不变。
	规则说明：
	“复杂表达式”使用规则SQS_128的定义。不同浮点类型间仅允许非复杂、非函数实参、非返回表达式隐式扩宽，不得隐式变窄或转为整数。扩宽须核对目标类型的实际范围和精度，不能只看类型名或 sizeof，同一类型直接赋值不属于类型变化。需要更高精度运算时在运算前转换操作数。
	规则示例：
正例：
/* Block scope; narrowValue is float; wideValue is long double.
 * The verified target provides wider range and precision for long double. */
wideValue = narrowValue;
反例：
/* Block scope; firstValue and secondValue are float.
 * wideValue is the verified wider long double type. */
wideValue = firstValue + secondValue;
复杂整数表达式的强制转换必须保持符号性，目标类型不得更宽。
	规则说明：
	对复杂整数表达式的整体结果强制转换时，目标类型须保持符号性，且不得比表达式的基础类型更宽。基础类型和复杂表达式按规则SQS_128分析，需要宽类型运算时先转换操作数，并验证实际求值及目标范围。
	规则示例：
正例：
/* Block scope; firstValue and secondValue are unsigned short.
 * result is unsigned long; the target and sum ranges are verified. */
result = (unsigned long)firstValue +
    (unsigned long)secondValue;
反例：
/* Same types; the widening occurs after the addition. */
result = (unsigned long)(firstValue + secondValue);
复杂浮点表达式的强制转换必须以同宽或更窄的浮点类型为目标。
	规则说明：
	不得把复杂浮点表达式的整体结果强制转换到更宽的浮点类型或整数类型，允许的同宽或变窄转换还须满足目标范围要求。需要更高精度计算时先转换操作数，不用结果转换掩盖已经发生的舍入或范围问题。
	规则示例：
正例：
/* Block scope; firstValue and secondValue are float.
 * result is long double; its wider range and precision are verified. */
result = (long double)firstValue +
    (long double)secondValue;
反例：
/* Same types; the sum is evaluated before the conversion. */
result = (long double)(firstValue + secondValue);
有符号数与无符号数必须避免直接比较。
	规则说明：
	先处理负值并统一到能正确表示双方取值的类型，再进行比较，防止通常算术转换改变数值意义。
	规则示例：
正例：
/* Block scope; value is int; limit is unsigned int; action is void. */
if ((0 <= value) && ((unsigned int)value < limit))
{
    Sensor_run();
}
反例：
/* value is int and may be negative; limit is unsigned int. */
if (value < limit)
{
    Sensor_run();
}
浮点转整数必须显式转换，并明确舍入方式和范围。
	规则说明：
	浮点值转为整数前，先明确业务所需的截断或舍入策略，并确认处理后的值在目标整数范围内，存在非有限值可能时应先排除。使用显式转换表示最终取整，不能无条件套用加 0.5 等只适合部分输入的方法。
	规则示例：
正例：
/* value is finite double; its truncated value fits int.
 * The interface requires truncation toward zero. */
int count = (int)value;
反例：
/* Block scope; value is double and may be out of int range. */
int count = value;
整型变量必须避免接收浮点常量。
	规则说明：
	固定的整数值使用整型常量表示，不把带小数部分或浮点类型的常量赋给整数造成截断或含义混淆。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int count = 0;
反例：
/* Block scope; software-owned local object. */
int count = 0.5F;
double转float必须显式转换，并确认范围和精度可接受。
	规则说明：
	在确定源值处于float可表示范围、精度损失满足算法要求后，使用显式转换进行缩窄。无法证明安全时保留double或调整算法。显式转换不能替代范围和误差验证。
	规则示例：
正例：
/* Block scope; sourceValue is double; its value fits float.
 * The validated error budget accepts the loss of precision. */
float result = (float)sourceValue;
反例：
/* Block scope; sourceValue is double. */
float result = sourceValue;
长整型转短整型必须显式转换，并确认目标范围。
	规则说明：
	缩窄整数前验证源值处于目标类型范围，再使用显式转换表明意图。涉及符号变化时还须处理负值及上界，不以低位截取替代数值转换。
	规则示例：
正例：
#include <limits.h>
/* Block scope; value is long; result is short. */
if ((SHRT_MIN <= value) && (value <= SHRT_MAX))
{
    result = (short)value;
}
反例：
/* Block scope; value is long and may exceed short range. */
short result = (short)value;
指针类型转换
指针赋值和访问必须保持类型兼容及必要限定。
	规则说明：
	普通指针赋值保持所指类型兼容，并保留必要的const、volatile限定。按C99允许的对象指针与void指针转换、合法增加限定和NULL赋值，不能把“类型一致”解释为禁止这些合法组合。不得通过不兼容指针类型访问对象。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
const int *readPtr = samplePtr;
反例：
/* Block scope; software-owned local object. */
int value = 0;
float *samplePtr = &value;
确需且允许的地址转换必须显式写出目标类型。
	规则说明：
	只有在其他类型规则允许该类型组合、且已确认必要性及平台表示后，才可进行地址转换，并显式写出目标类型。不得把显式转换当作放行对象指针/函数指针/浮点等被禁止组合的依据。转换前确认位宽、对齐和有效地址范围。
	规则示例：
正例：
/* registerAddress is uintptr_t; all mapping checks are recorded.
 * Width, alignment, address and register access are verified. */
volatile unsigned int *registerPtr =
    (volatile unsigned int *)registerAddress;
反例：
/* Block scope; registerAddress is an integer address. */
volatile unsigned int *registerPtr = registerAddress;
对象指针的转换必须限于整数、对象指针或void指针类别。
	规则说明：
	对象指针不得与函数指针、浮点类型等其他类别互相转换。整数、对象指针和void指针属于本条可考虑的类别，但仍须满足其他转换、对齐、类型、生命周期及范围规则。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
void *objectPtr = samplePtr;
反例：
/* Block scope; Sensor_Handler_t is a compatible function pointer type. */
int value = 0;
Sensor_Handler_t handler = (Sensor_Handler_t)&value;
函数指针必须避免与整数类型之外的其他类型互相转换。
	规则说明：
	不得把函数指针转换为对象指针、void指针或不同类型的函数指针，也不得反向转换。按规定使用NULL及兼容函数指针赋值不属于禁用转换。
	规则示例：
正例：
/* Block scope; callback and handler have the same Sensor_Handler_t type. */
callback = handler;
反例：
/* Block scope; handler has Sensor_Handler_t function pointer type. */
void *objectPtr = (void *)handler;
建议避免指针与整数之间的强制转换。
	规则说明：
	指针和整数的位宽、表示方式及可表示范围可能不同建议让地址保持指针类型，避免转换造成信息丢失或生成无效地址。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
反例：
/* Block scope; value is an ordinary software value, not an address. */
int value = 1;
int *samplePtr = (int *)value;
建议避免在不同对象指针类型之间强制转换。
	规则说明：
	将一种对象的指针强制转成另一种对象指针，可能破坏对齐和类型访问约束建议按真实对象类型访问，不靠强制转换绕过类型检查。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
反例：
/* Block scope; software-owned local object. */
int value = 0;
float *samplePtr = (float *)&value;
float result = *samplePtr;
指针强制转换必须保留所指类型的const和volatile限定。
	规则说明：
	不得通过强制转换移除被指向类型的const或volatile。接口声明的只读属性或访问语义不能靠类型转换绕过。
	规则示例：
正例：
/* Block scope; software-owned local object. */
const int configValue = 0;
const int *configPtr = &configValue;
反例：
/* Block scope; software-owned local object. */
const int configValue = 0;
int *configPtr = (int *)&configValue;
常量、字符与字面量
符号常量使用
建议以宏或const对象表达固定数值。
	规则说明：
	为常数赋予有意义的名称，集中维护其用途与取值。需要整型常量表达式的场合应选择语言允许的形式。
	规则示例：
正例：
#define SENSOR_RETRY_COUNT (3U)
/* Block scope; Sensor_retry accepts unsigned int and returns void. */
Sensor_retry(SENSOR_RETRY_COUNT);
反例：
/* Block scope; Sensor_retry accepts a retry count. */
Sensor_retry(3U);
业务数值必须使用命名常量，结构性字面量可直接表达。
	规则说明：
	表示业务阈值、单位换算、硬件配置和容量的数值，必须用有意义的宏、枚举常量或const对象命名。按C99使用场景选择合法形式，普通const整数对象仍不是整型常量表达式，不能代替固定数组边界或case标签所需的常量。0/1等明确结构性值、单步增量以及命名常量定义中的字面量可直接出现。
	规则示例：
正例：
/** @brief Maximum number of sample elements. */
enum Sensor_Capacity
{
    SENSOR_CAPACITY = 16
};

/* Block scope. */
int samples[SENSOR_CAPACITY] = {0};
反例：
/* Block scope; software-owned local object. */
int samples[16] = {0};
数值常量
整型零值必须用0表示，不得使用NULL。
	规则说明：
	NULL只表达空指针，普通计数或数值初始化使用整型零，避免混淆对象类型。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int count = 0;
反例：
#include <stddef.h>

/* Block scope; count is a numeric value. */
int count = NULL;
数值字面量表示
建议为数值常量写明符合用途的类型后缀。
	规则说明：
	按运算和接口需要选择U、L、LL、UL、ULL、F等后缀，减少默认类型与隐式转换歧义。C99支持long long，L不等同于固定64位。目标范围应结合limits.h或stdint.h核实。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned long long count = 1ULL;
反例：
/* Block scope; software-owned local object. */
unsigned long long count = 1;
数值常量的类型后缀必须大写。
	规则说明：
	数值常量采用U、L、LL、UL、ULL、F等大写后缀，避免小写l与数字1混淆。C99的长长整型后缀写LL，不使用大小写混合的lL或Ll。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned long long count = 1ULL;
反例：
/* Block scope; software-owned local object. */
unsigned long long count = 1ull;
无符号整数常量必须明确无符号后缀和所需范围。
	规则说明：
	无符号整数常量必须使用U后缀，按范围需要组合UL或ULL。不能仅根据数值大小让平台决定常量符号性。使用标准常量构造宏时须核对展开后的实际类型、符号性和后缀，不只凭宏名判断结果类型。
	规则示例：
正例：
#define SENSOR_MASK (0xAFU)
反例：
#define SENSOR_MASK (0xAF)
必须禁止八进制整数常量和除\0外的八进制转义。
	规则说明：
	整数常量不得使用八进制写法，仅允许用0表示数值零，并可带符合本规范的类型后缀。字符常量和字符串中的八进制转义仅允许\0表示空字符，禁止\00、\012等其他八进制转义。若空字符后须紧跟数字0—7，应分开书写相邻字符串字面量，避免组成其他八进制转义。十六进制写法和其他C99标准转义按对应规则执行。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned int count = 0U;
char emptyText[sizeof("\0")] = "\0";
char combinedText[sizeof("\0" "7")] = "\0" "7";
反例：
/* Block scope; software-owned local object. */
unsigned int count = 012U;
char newlineText[sizeof("\012")] = "\012";
char combinedText[sizeof("\07")] = "\07";
十六进制字面量前缀必须写为小写0x。
	规则说明：
	十六进制整数和十六进制浮点常量的前缀统一使用0x，不使用0X。ISO C99没有0b/0B二进制整数常量，未获单独扩展批准时不得使用。
	规则示例：
正例：
#define SENSOR_MASK (0xAFU)
反例：
#define SENSOR_MASK (0XAFU)
十六进制数值部分的字母必须大写。
	规则说明：
	十六进制常量中表示10至15的数字采用A至F，与小写0x前缀配合使用。
	规则示例：
正例：
#define SENSOR_MASK (0xAFU)
反例：
#define SENSOR_MASK (0xafU)
浮点指数标记必须小写，十进制用e，十六进制用p。
	规则说明：
	十进制浮点常量需要指数时使用小写e，C99十六进制浮点常量必须具有二进制指数，使用小写p。不得用e替代十六进制浮点的指数标记。
	规则示例：
正例：
#define SENSOR_SCALE (1.0e-3F)
#define SENSOR_GAIN (0x1.AFp+2F)
反例：
#define SENSOR_SCALE (1.0E-3F)
#define SENSOR_GAIN (0x1.AFe+2F)
字符与源代码字符序列
转义序列必须采用ISO C标准定义的形式。
	规则说明：
	字符常量和字符串中的转义写法必须符合ISO C，不能使用编译器私有的转义序列。
	规则示例：
正例：
/* Block scope; software-owned local object. */
char newline = '\n';
反例：
/* Block scope; software-owned local object. */
char escapeCharacter = '\e';
代码必须避免使用三字符序列。
	规则说明：
	禁止使用会在翻译阶段替换为其他字符的三字符序列，例如“??”“=”。需要对应符号时直接写标准符号，避免源文件外观与实际含义不同。
	规则示例：
正例：
#define SENSOR_LIMIT (10U)
反例：
??=define SENSOR_LIMIT (10U)
结构体、联合体与数据布局
结构体与联合体
若要使用联合体，硬件寄存器映射必须经过验证。
	规则说明：
	禁止使用联合体重解释业务数据，也禁止用联合体复用业务对象的存储空间。
	仅当需要为同一个硬件寄存器提供整字与位域两种访问视图时，才允许使用联合体映射，且该映射须经过目标验证。
	使用前须逐项核对：寄存器定义、映射地址、成员布局、对齐、volatile限定、实际访问宽度，以及编译器生成的访问代码，同时满足该寄存器的读写、保留位、读清和写清等限制。验证依据须可追溯。
	上述许可条件对厂商代码与项目自编代码同样适用，不得按代码来源自动豁免。也不得把联合体机械替换为struct，成员地址与布局可能因此改变。
	规则示例：
正例：
/* Separate business values; not a register-map replacement. */
struct Sensor_Value
{
    int raw;
    float converted;
};
反例：
/* Reinterpreting business data is prohibited. */
union Sensor_Value
{
    int raw;
    float converted;
};
使用结构体或联合体对象的大小、布局或成员前，必须有完整定义。
	规则说明：
	允许前向声明结构体类型，并在不透明接口中只声明或传递指向它的指针，这类接口使用者的翻译单元可不包含结构体完整定义。定义该类型的对象、访问成员、使用 sizeof 或其他依赖大小及布局的操作之前，必须提供完整定义。前向声明的许可只允许声明或传递指向该类型的指针，不包括访问其成员、使用 sizeof 或进行其他依赖大小与布局的操作。
	规则示例：
正例：
/* In the guarded interface header; the implementation has the definition. */
struct Sensor_State;
extern void Sensor_reset(struct Sensor_State *state);
反例：
struct Sensor_State;

/* Block scope; the type is still incomplete. */
struct Sensor_State state;
建议将结构体嵌套深度控制在3层以内。
	规则说明：
	建议按嵌入的结构体对象路径统计深度，最外层算1层，控制在3层以内，嵌套过深时按职责拆分。指针关联不等于把目标布局嵌入本对象，但仍需说明关系和生命周期。
	规则示例：
无。
结构体中的嵌套结构成员必须具有成员名。
	规则说明：
	嵌套结构体除了清晰的类型标签，还应声明实际成员名，不能让无名成员直接暴露内部字段。
	规则示例：
正例：
struct Sensor_Inner
{
    int value;
};

struct Sensor_Outer
{
    struct Sensor_Inner item;
};
反例：
struct Sensor_Outer
{
    struct
    {
        int value;
    };
};
项目结构体必须不得使用柔性数组成员。
	规则说明：
	结构体不得含C99柔性数组成员，即末尾形如elementType data[]的不完整数组成员。采用显式固定容量数组和有效长度字段，便于静态容量、布局和边界分析。sizeof结构体不包含柔性尾部的实际数据容量，禁用动态堆并不自动排除柔性数组成员。
	规则示例：
正例：
#define SENSOR_CAPACITY (16U)

struct Sensor_Packet
{
    unsigned int count;
    unsigned char data[SENSOR_CAPACITY];
};
反例：
struct Sensor_Packet
{
    unsigned int count;
    unsigned char data[];
};
位域定义与布局
依赖位域的实现行为或存储布局时，必须记录相应约定。
	规则说明：
	依赖位域的排列、填充、符号表示或存储布局时，记录目标实现的约定，并核对实际布局、访问宽度和生成的访问代码。不得把一种配置下的布局当作所有平台相同的布局，硬件映射还须满足对应寄存器的访问和副作用限制。
	规则示例：
无。
项目位域必须使用unsigned int或signed int定义。
	规则说明：
	项目位域基础类型显式使用unsigned int或signed int，不使用普通int或其他类型。C99本身还允许_Bool等位域，本条仍采用更窄的项目集合，以减少符号性、布局和接口差异；不得把该集合误写为完整的C99语法要求。
	规则示例：
正例：
struct Sensor_Flags
{
    unsigned int readyFlag : 1;
};
反例：
struct Sensor_Flags
{
    int readyFlag : 1;
};
位域必须采用同位宽的基础类型，并且不得跨越类型长度边界。
	规则说明：
	检查连续位域的基础类型长度和位分配范围，保证位域不跨越其类型对应的存储单元边界，实际布局还取决于目标编译器。
	规则示例：
正例：
/* Target checks confirm one allocation unit and the expected layout. */
struct Sensor_Flags
{
    unsigned int readyFlag : 1;
    unsigned int busyFlag : 1;
};
反例：
#include <limits.h>
struct Sensor_Flags
{
    unsigned int readyFlag :
        (sizeof(unsigned int) * CHAR_BIT) + 1U;
};
有符号位域必须至少占2位。
	规则说明：
	signed int位域的宽度必须不小于2位。只有1位的有符号位域无法表示正数1，不适合用作通常的二值标志。
	规则示例：
正例：
struct Sensor_Level
{
    signed int level : 2;
};
反例：
struct Sensor_Level
{
    signed int level : 1;
};
声明、定义与初始化
声明与定义
对象和函数的声明、定义必须显式写明类型。
	规则说明：
	不得依赖旧式C的隐式int规则。对象必须写明数据类型，函数必须写明返回类型及相应声明信息。
	规则示例：
正例：
static int Sensor_read(void);
反例：
static Sensor_read(void);
同一对象或函数的多处声明必须具有兼容类型。
	规则说明：
	同一对象或函数在不同位置声明或定义时，其类型必须兼容，必要的限定不能彼此冲突。外部对象的声明应与唯一实体定义一致，由所属头文件提供统一声明。函数接口还须满足参数和返回类型完全一致的专门规则。
	规则示例：
正例：
/* Owned header. */
extern unsigned int Sensor_count;

/* Owned source includes that header. */
unsigned int Sensor_count = 0U;
反例：
/* Owned header. */
extern unsigned int Sensor_count;

/* Conflicting source definition. */
int Sensor_count = 0;
外部对象和函数必须在唯一的所属头文件集中声明。
	规则说明：
	同一具有外部链接的对象或函数由唯一的所属头文件提供接口声明。使用它的.c文件包含该头文件，不在多个.c或头文件中各自手写重复接口。全局变量在头文件中用extern声明，实体定义仅在所属.c文件中给出。
	规则示例：
无。
具有外部链接的标识符必须且只能有一个外部定义。
	规则说明：
	全局对象或外部函数必须有唯一实体定义。其他位置只使用声明，不能在不同源文件中重复定义，也不能只有声明却没有定义。
	规则示例：
正例：
/* Owned header. */
extern int Sensor_count;

/* Exactly one owned source definition. */
int Sensor_count = 0;
反例：
/* sensorState.c */
int Sensor_count = 0;

/* controlState.c: second external definition. */
int Sensor_count = 0;
extern声明必须不带初始化值。
	规则说明：
	外部声明只说明对象存在，需要初始化时，在不带extern的唯一实体定义处给出初始值。
	规则示例：
正例：
/* Header declaration. */
extern int Sensor_count;

/* Source definition. */
int Sensor_count = 0;
反例：
/* This extern declaration also defines the object. */
extern int Sensor_count = 0;
自定义类型必须显式声明，即使该类型只用于一个变量。
	规则说明：
	不得因类型只使用一次，就将匿名类型直接嵌入变量定义。必须先明确声明该类型，再用已声明的类型定义变量。
	规则示例：
正例：
struct Sensor_State
{
    unsigned int count;
};

/* Block scope. */
struct Sensor_State state = {0U};
反例：
/* Block scope; an unnamed type is embedded in the object definition. */
struct
{
    unsigned int count;
} state = {0U};
结构体、联合体和枚举定义必须有标识名。
	规则说明：
	为struct、union、enum定义指定标签名称，便于明确引用同一类型，不使用无名定义。
	规则示例：
正例：
struct Sensor_State
{
    unsigned int count;
};
反例：
/* Block scope. */
struct
{
    unsigned int count;
} state = {0U};
每个typedef和宏必须有唯一受控定义位置。
	规则说明：
	每个typedef及宏由一个受控位置维护，使用方包含所属头文件。包含保护防止重复展开，同一有效配置中不得重复定义或改写含义。需要不同配置值时在同一受控位置按互斥条件选择，禁止借#undef在执行代码中切换定义。
	规则示例：
无。
建议仅创建确有需要的变量，避免引入过多中间变量。
	规则说明：
	定义变量前建议先明确其用途。没有实际用途或仅重复保存已有信息的变量，宜减少或移除，避免增加理解和维护负担。
	规则示例：
无。
建议局部变量在最小作用域内靠近首次使用处定义。
	规则说明：
	C99允许声明与语句混排，以及在for初始化部分声明变量。建议在能够满足用途的最小作用域内，靠近首次使用处定义并给出有意义的初值，不再要求全部声明放在代码块开头。确需跨语句共享的对象可在相应块的较前位置声明，但不得扩大作用域或使用占位初值掩盖数据依赖。
	规则示例：
正例：
/* Block scope; both calls have visible prototypes. */
Sensor_prepareInput();

unsigned int count = Sensor_readCount();
Sensor_useCount(count);
反例：
/* count is only needed inside the later processing block. */
unsigned int count = 0U;
Sensor_prepareInput();

{
    count = Sensor_readCount();
    Sensor_useCount(count);
}
可被程序外部改写的对象必须声明为volatile。
	规则说明：
	硬件或中断等异步机制可能改写的对象按实际接口采用volatile，保持必要的可观察访问。volatile不保证原子性、互斥或数据一致性，共享对象的访问宽度、并发读写和临界区另按目标实现及同步设计核实。不得用重复读取代替稳定快照。
	规则示例：
正例：
/* File scope; asynchronously updated software flag, with defined startup
 * value.
 */
static volatile unsigned int Sensor_status = 0U;
反例：
/* File scope; asynchronous updates exist, but the qualifier is missing. */
static unsigned int Sensor_status = 0U;
建议谨慎使用register存储类说明符。
	规则说明：
	是否使用寄存器由编译器结合目标优化决定，避免无依据地为局部变量添加register而限制后续操作。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned int count = 0U;
反例：
/* Block scope; software-owned local object. */
register unsigned int count = 0U;
作用域与链接属性
文件作用域的对象和函数必须默认使用内部链接，仅在确需外部访问时公开。
	规则说明：
	只供本文件使用的对象和函数必须使用内部链接。只有明确属于对外接口的名称才采用外部链接，避免无意扩大可见范围。
	规则示例：
正例：
/* Used only within this source; a reachable module function calls it. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
反例：
/* Used only within this source, but unnecessarily exported. */
extern void Sensor_prepare(void);
void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
建议尽量减少全局变量。
	规则说明：
	优先将状态限制在实际需要的模块或函数范围内，通过清晰接口传递数据，减少共享状态造成的耦合。
	规则示例：
无。
仅供单个函数访问的对象必须定义在块作用域。
	规则说明：
	只由一个函数使用的对象必须放在该函数内部，缩小可见范围。若需跨调用保存数据，可在函数内部定义static对象。
	规则示例：
正例：
#include <limits.h>

/* Function-body fragment; the count persists across calls. */
static unsigned int count = 0U;
if (UINT_MAX > count)
{
    count++;
}
反例：
/* File scope; only Sensor_process uses this object. */
static unsigned int Sensor_count = 0U;
内部链接对象和函数的声明、定义必须显式使用static。
	规则说明：
	对象或函数只在本文件可见时，相关声明与定义都必须带static，不依赖前面的声明间接决定后续链接属性。
	规则示例：
正例：
/* File scope; called by a reachable module interface. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
反例：
static void Sensor_prepare(void);
void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
内层标识符必须不得遮蔽外层名称，包括局部变量和函数形参。
	规则说明：
	内层作用域中声明的名称不得复用可见的外层名称。函数形参、局部变量不得与可见全局变量同名，嵌套块中的新变量也不得隐藏外层变量。通过改名表达不同用途，不以C允许遮蔽为理由保留重名。
	规则示例：
正例：
/* File scope. */
int Sensor_count = 0;
/* Inner block. */
{
    int retryCount = 0;
    Sensor_use(retryCount);
}
反例：
int Sensor_count = 0;
{
    int Sensor_count = 0;
    Sensor_use(Sensor_count);
}
初始化
自动存储期变量必须在每条首次读取路径上获得确定值。
	规则说明：
	自动存储期对象在首次读取、计算或判断前，必须已初始化或完成赋值，所有能够到达读取位置的执行路径均须满足。对其他存储期对象，应确认语言或受控启动流程提供有效初值。
	规则示例：
正例：
/* Block scope; Sensor_useCount accepts int and returns void. */
int count = 0;
Sensor_useCount(count);
反例：
/* Block scope; count is read before any assignment. */
int count;
Sensor_useCount(count);
软件对象的初值必须明确，不得依赖未知启动内容。
	规则说明：
	需要确定启动值的软件对象必须在定义或受控初始化流程中取得有效初值，不能依赖未说明的存储区残留内容。C99聚合初始化列表中未指定的成员按语言规定初始化为相应零值。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; omitted value intentionally starts at floating zero. */
struct Sensor_Sample sample = {.count = 0U};
反例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; no valid initial values are provided. */
struct Sensor_Sample sample;
软件拥有的普通变量必须在定义时显式初始化。
	规则说明：
	软件拥有的普通对象在定义时给出明确且语义有效的初值。参数由调用方传值，extern仅为声明，硬件寄存器映射和链接器提供的特殊区域不能机械添加初始化写入，其受控初始化方式必须在对应模块中明确。不能用随意置零掩盖缺失的真实初始化逻辑。
	规则示例：
无。
建议由统一设计的初始化流程设置全局运行状态。
	规则说明：
	集中设计全局运行状态的启动顺序、负责模块及有效初值，并在业务读取前完成。定义初值与启动赋值职责明确，避免无意义重复或模块相互覆盖。BOOT须明确C运行环境建立、数据初始化及交接的责任，不能把未知RAM内容当软件初值，也不能给硬件映射机械添加初始化写入。
	规则示例：
无。
聚合初始化必须明确层级、成员对应关系和初值。
	规则说明：
	数组和结构体的初始化列表按嵌套层级使用大括号。允许C99的.member和[index]指定初始化，指定目标须明确且不重复，未指定成员仅在对应零值符合用途时省略，并说明省略意图。允许最外层{0}整体零初始化。禁止用扁平列表或重复指定使成员对应关系含混。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; members are selected explicitly. */
struct Sensor_Sample sample =
{
    .count = 0U,
    .value = 0.0F
};
反例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; the same member is designated twice. */
struct Sensor_Sample sample =
{
    .count = 0U,
    .count = 1U,
    .value = 0.0F
};
结构体初始化值必须与目标成员类型一致。
	规则说明：
	位置初始化按成员声明顺序对应类型，C99指定初始化按.member明确的目标成员对应类型，不要求指定项机械按声明顺序排列。嵌套结构同样逐层核对，避免隐含缩窄、符号性变化或把初值赋给错误成员。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; designators need not follow declaration order. */
struct Sensor_Sample sample =
{
    .value = 0.0F,
    .count = 0U
};
反例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; count is unsigned int, not floating point. */
struct Sensor_Sample sample =
{
    .count = 0.5F,
    .value = 0.0F
};
枚举成员必须统一采用自动赋值或全部显式赋值，仅首项显式赋值除外。
	规则说明：
	允许所有成员自动编号，也允许只给首项赋值。如果首项之外的成员使用显式赋值，则所有成员都必须明确给出值，不能混用两种方式。
	规则示例：
正例：
/** @brief Operating modes: idle, running, stopped. */
enum Sensor_Mode
{
    SENSOR_IDLE = 0,
    SENSOR_RUN,
    SENSOR_STOP
};
反例：
/** @brief Operating modes: idle, running, stopped. */
enum Sensor_Mode
{
    SENSOR_IDLE = 0,
    SENSOR_RUN,
    SENSOR_STOP = 4
};
空指针初始化、赋值和判空必须统一使用NULL。
	规则说明：
	需要表达空指针时，统一使用由项目合法头文件提供的NULL，包括初始化、赋值和相等比较。不直接使用整数0，也不另建NULL_PTR等同义名称。
	规则示例：
正例：
#include <stddef.h>

/* Block scope; pointer initialization only, before a valid object is
 * assigned.
 */
int *samplePtr = NULL;
反例：
/* Block scope; literal zero is used instead of NULL. */
int *samplePtr = 0;
表达式与运算符
运算符优先级与括号
复杂或容易误读的表达式必须用括号明确组合关系。
	规则说明：
	混用不同优先级运算符或容易误读的复杂表达式，必须用括号界定预期组合关系，不只依赖默认优先级。该要求同样适用于#if等预处理表达式。括号不能建立C未规定的求值顺序，副作用顺序仍需另行保证。
	规则示例：
正例：
/* Block scope; all objects are int; each intermediate fits int. */
result = first + (second * third);
反例：
/* Block scope; all objects are int; grouping is not explicit. */
result = first + second * third;
运算有效性检查
除法和取余运算前必须确保除数非零。
	规则说明：
	执行“/”或“%”前必须保证除数非零。对可能为零的运行期输入先检查并进入明确故障或替代处理路径，若由已验证的接口前提或范围分析证明恒非零，应能追溯该依据。整数运算还应排除有符号最小值除以-1等结果不可表示情形。
	规则示例：
正例：
#include <limits.h>
/* Block scope; value and divisor are int; both calls return void. */
if ((0 != divisor) && ((INT_MIN != value) || (-1 != divisor)))
{
    Sensor_useValue(value / divisor);
}
else
{
    Sensor_reportError();
}
反例：
/* Block scope; divisor may be zero; no range proof exists. */
Sensor_useValue(value / divisor);
整数与位运算
整数除法必须按C99向零截断，并正确解释余数。
	规则说明：
	对结果可表示的整数除法，商舍去小数部分并向零截断，非零余数与被除数同号，满足(a / b) ∗ b + a % b == a。算法需要向下取整、非负模或实数商时必须另行实现，不能假定“/”和“%”自动提供这些语义。
	规则示例：
无。
按位运算的操作数必须采用无符号基础类型。
	规则说明：
	按位与、或、异或、取反和移位使用无符号基础类型，不作用于有符号基础类型。须分别验证实际 C99 求值、移位范围和结果用途。
	规则示例：
正例：
/* Inside a function. */
unsigned int value = 0U;
unsigned int mask = 0U;
unsigned int result = value & mask;
反例：
/* Inside a function. */
int value = 0;
int mask = 0;
int result = value & mask;
移位量必须介于0和左操作数基础类型位宽减1之间。
	规则说明：
	移位量须非负且严格小于左操作数基础类型的位数。动态移位量须在运算前检查或有可追溯范围证明。还须满足实际C99左移的符号和可表示性条件，移位量合法不自动证明全部运算有效。
	规则示例：
正例：
/* value is unsigned int; SHIFT is a named unsigned constant.
* SHIFT is less than both the underlying and actual widths;
* the result is within the required range. */
value = value << SHIFT;
反例：
/* VALUE_WIDTH equals the verified bit width of unsigned int. */
value = value << VALUE_WIDTH;
unsigned char或unsigned short经取反、左移后，必须立即转换回原基础类型。
	规则说明：
	对unsigned char或unsigned short基础类型使用“~”或“<<”时，立即显式转换回操作数基础类型，再参与其他运算或赋值。不得假定unsigned char为8位，也不得假定目标提供uint8_t。用于落实本条模型要求的转换不作为无意义转换删除。
	规则示例：
正例：
/* Inside a function; value is a numeric unsigned char object.
 * Its actual width has been checked. */
unsigned char value = 0U;
value = (unsigned char)(~value);
反例：
/* The same numeric type and target width apply. */
unsigned char value = 0U;
value = ~value;
一元负号必须避免用于无符号基础类型的表达式。
	规则说明：
	不得对无符号值直接取负。需要表示负数时，应选用范围合适的有符号类型，并确保取负结果可表示。
	规则示例：
正例：
/* Block scope; result is int; the offset is a structural unit step. */
int offset = 1;
result = -offset;
反例：
/* Block scope; offset is unsigned int. */
unsigned int offset = 1U;
result = -offset;
建议避免无符号整数常量表达式在求值时发生回绕。
	规则说明：
	常量表达式的结果建议保持在其实际求值类型范围内，避免越界后按模运算回绕。要区分表达式求值时回绕与赋给窄类型时截断，两者不是同一问题。
	规则示例：
正例：
#define SENSOR_REMAINING (1U - 1U)
反例：
#define SENSOR_REMAINING (0U - 1U)
建议在整数除法前明确是否需要保留小数。
	规则说明：
	两个整型操作数相除会丢弃小数部分。若需要比例或平均值，应在除法之前转为合适的浮点类型。
	规则示例：
正例：
/* Block scope; count and total are int; total is nonzero.
 * Both integer values are representable in the chosen double format. */
double ratio = (double)count / (double)total;
反例：
/* Block scope; count and total are int; division is defined. */
double ratio = (double)(count / total);
浮点运算与比较
浮点数必须按数值语义使用，禁止依赖其底层位表示。
	规则说明：
	不得通过指针转换、联合体或类似手段，把浮点对象的位模式当作整数进行解释、计算或判断应使用浮点数值运算表达需求。
	规则示例：
正例：
/* Block scope; value is a finite float; the action returns void. */
if (0.0F < value)
{
    Sensor_run();
}
反例：
#include <stdint.h>

/* Block scope; the verified target provides uint32_t. */
float value = 0.0F;
uint32_t rawValue = *(uint32_t *)&value;
浮点表达式必须避免使用==或!=比较。
	规则说明：
	浮点计算存在表示及舍入误差，不得直接判断两个浮点表达式相等或不等。需要判断接近程度时，应使用与业务精度匹配的误差范围。
	规则示例：
正例：
/* Block scope; errorMagnitude and tolerance are finite float.
 * Both are nonnegative; tolerance follows the error requirement. */
if (errorMagnitude < tolerance)
{
    Sensor_accept();
}
反例：
/* Block scope; actualValue and targetValue are computed float values. */
if (actualValue == targetValue)
{
    Sensor_accept();
}
浮点阈值比较必须依据误差和边界要求设计。
	规则说明：
	允许使用<、<=、>、>=进行有明确需求含义的阈值比较。根据量化、计算误差及边界反复切换风险，确定是否需要容差、滞回或其他边界策略，并记录依据，不得为所有比较机械套用同一epsilon。数据可能出现NaN等非有限值时应明确其处理路径。本条为项目修订，替代原文的一律禁止表述。
	规则示例：
正例：
/* Block scope; value, threshold and hysteresis are finite float.
 * Hysteresis is nonnegative; addition fits the verified float range. */
if (value > (threshold + hysteresis))
{
    Sensor_enable();
}
反例：
无。
逻辑与条件表达式
建议逻辑运算使用有效布尔值，并限制布尔表达式参与其他运算。
	规则说明：
	本标准的有效布尔值包括C99 bool/ _Bool对象，以及关系、相等或逻辑运算产生的真假表达式。标准true和false按真假常量用于布尔初始化、赋值、bool形参及bool返回值，不当作普通数值转换。普通整数即使约定只取0或1，也不能自动视为有效布尔，须显式比较形成真假条件。“&&”、“||”和“!”的操作数建议使用有效布尔值。有效布尔表达式仅宜用于“&&”、“||”、“!”、“=”、“==”、“!=”及“?:”，同时执行禁止大小/位运算、禁止与真假常量比较的专门规则。
	规则示例：
正例：
/* Inside a function; count is unsigned int, isReady is bool. */
if ((0U != count) && isReady)
{
    Sensor_run();
}
反例：
/* count and mask are ordinary unsigned int values. */
if (count && mask)
{
    Sensor_run();
}
布尔运算必须不得产生可证明的恒真或恒假结果。
	规则说明：
	不得保留由类型范围、常量逻辑运算或矛盾条件造成的固定布尔结果，例如无符号值“>=0”、“<0”或相互矛盾的条件组合。修正错误判断或直接表达所需常量。经设计确认的持续运行循环，以及规范函数式宏的do-while(0)封装，按对应专条处理，不因结构性常量本身判为错误逻辑。
	规则示例：
正例：
/* Block scope; mode is enum Sensor_Mode and may be IDLE, RUN or STOP. */
if ((SENSOR_IDLE == mode) || (SENSOR_RUN == mode))
{
    Sensor_run();
}
反例：
/* Block scope; SENSOR_IDLE and SENSOR_RUN are distinct enum states. */
if ((SENSOR_IDLE != mode) || (SENSOR_RUN != mode))
{
    Sensor_run();
}
布尔值必须不得进行大小比较或位运算。
	规则说明：
	布尔值不得用“<”、“<=”、“>”、“>=”比较其大小，也不得用“&”、“|”、“^”、“~”进行位运算。组合真假条件使用逻辑运算符，并明确短路求值的作用。
	规则示例：
正例：
/* Inside a function; isReady and isBusy are bool parameters. */
if (isReady && (!isBusy))
{
    Sensor_run();
}
反例：
/* Inside a function; isReady and isBusy are bool parameters. */
if (isReady > isBusy)
{
    Sensor_run();
}
条件中的算术计算必须无副作用且保证运算有效。
	规则说明：
	允许在条件表达式中进行无副作用的算术计算，但须在运算前通过检查或可追溯的范围依据保证运算有效，包括无溢出、除数非零以及移位量合法。不得在算术子表达式中夹带赋值、自增、自减或其他改变状态的操作。利用“&&”或“||”的短路求值安排范围检查时，必须先满足保护条件，再执行依赖该条件的运算。复杂或难以审查的表达式应拆分，拆分后仍须保持先检查、后计算的顺序。其他条件赋值、括号及副作用要求按对应规则执行。
	规则示例：
正例：
/* left, right and limit are int values; the sum is representable. */
if ((left + right) > limit)
{
    Sensor_run();
}
反例：
/* Updating an operand inside a condition hides a state change. */
if ((left++ + right) > limit)
{
    Sensor_run();
}
逻辑&&和||的操作数必须是主表达式。
	规则说明：
	&&和||的操作数不是单个标识符或常量时，必须用括号包围，函数调用和一元运算同样适用。仅连续使用同一种&&或同一种||时，允许不再对每次组合增加括号。
	规则示例：
正例：
/* Inside a function; count is int, isReady is bool. */
if ((count > 0) && isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; count is int, isReady is bool. */
if (count > 0 && isReady)
{
    Sensor_run();
}
产生布尔值的表达式必须不含赋值运算。
	规则说明：
	用于条件判断或形成真假结果的表达式中，不得夹带赋值操作。需要先取得状态时，应先赋值再单独判断。
	规则示例：
正例：
/* Block scope; status and SENSOR_OK have int type.
 * Sensor_readStatus returns int; Sensor_run returns void. */
status = Sensor_readStatus();
if (SENSOR_OK == status)
{
    Sensor_run();
}
反例：
/* Block scope; status is int; assignment is embedded in the condition. */
if (status = Sensor_readStatus())
{
    Sensor_run();
}
普通数值和指针判零必须显式比较，有效布尔值除外。
	规则说明：
	普通数值判零显式使用“==”或“!=”与相应类型的零比较，指针与NULL比较，不直接用作条件。有效布尔值可直接判断或使用“!”，普通0/ 1整数须先比较。规范宏do-while(0)封装及经设计确认的持续运行循环按对应专条使用，不机械改成判零表达式。相等性比较的常量位置按对应规则执行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; sampleCount is unsigned int. */
if (sampleCount)
{
    Sensor_run();
}
布尔判断必须直接使用变量或逻辑非，不得与真假常量比较。
	规则说明：
	对布尔对象直接使用变量名判断真值，使用“!”判断假值，不得与true、false、TRUE、FALSE、1或0作相等或不等比较。比较两个有效布尔值不在本条禁用范围内，但仍须满足其他运算限制。
	规则示例：
正例：
/* Inside a function; isReady is bool; stdbool.h is included. */
if (!isReady)
{
    Sensor_reportNotReady();
}
反例：
/* Inside a function; isReady is bool; stdbool.h is included. */
if (false == isReady)
{
    Sensor_reportNotReady();
}
变量与常量的相等比较必须将常量写在左侧。
	规则说明：
	变量与常量使用“==”或“!=”作相等性判断时，将常量写在左侧，如0U==count、SENSOR_IDLE!=mode。指针判空同样将NULL置于左侧。有效布尔值直接判断，不以本条为理由与true、false或0/1比较。
	规则示例：
正例：
/* Block scope; count is unsigned int; the action returns void. */
if (0U == count)
{
    Sensor_reset();
}
反例：
/* Block scope; count is unsigned int. */
if (count == 0U)
{
    Sensor_reset();
}
赋值与表达式副作用
表达式结果必须不依赖C99未规定的求值顺序。
	规则说明：
	在ISO C允许的任意求值顺序下，表达式的值及相关可观察行为必须符合预期。多个调用或子表达式若通过共享状态相互影响，应拆为独立语句建立先后关系，不把顺序相关调用放在同一个表达式或实参列表中。
	规则示例：
正例：
/* Block scope; count and result are unsigned int.
 * Both the increment and subsequent addition are within range. */
count++;
result = count + count;
反例：
/* Block scope; count and result are unsigned int.
 * The modification and other read have no required ordering. */
result = count++ + count;
建议每条语句只进行一次赋值，避免连续赋值。
	规则说明：
	建议将 x = y = z 这类连续赋值拆成独立语句，分别表达赋值目标和先后关系，便于检查每次赋值的含义。
	规则示例：
正例：
/* Block scope; all three objects have int type. */
stagedValue = sourceValue;
resultValue = stagedValue;
反例：
/* Block scope; all three objects have int type. */
resultValue = stagedValue = sourceValue;
多个操作必须分开书写，禁止使用逗号运算符。
	规则说明：
	不得利用逗号运算符在一个表达式中串联多个动作。函数参数、声明或初始化列表中的分隔逗号不属于本条禁止的逗号运算符。
	规则示例：
正例：
/* Block scope; both calls have visible void prototypes. */
Sensor_read();
Sensor_process();
反例：
/* Block scope; both calls return void. */
Sensor_read(), Sensor_process();
自增和自减必须使用后缀形式，禁止前缀形式。
	规则说明：
	需要“++”或“--”更新时，使用对象在前的后缀形式，如“index++”或“index--”，禁止“++index”和“--index”。
	规则示例：
正例：
/* Block scope; count is unsigned int and is below UINT_MAX. */
count++;
反例：
/* Block scope; count is unsigned int and is below UINT_MAX. */
++count;
自增和自减必须作为独立操作，不得嵌入其他表达式。
	规则说明：
	“++”或“--”必须单独用于更新对象，不得混入赋值、算术、数组下标或函数实参等其他表达式。for第三控制表达式中的单独更新可以使用，计数器不得在循环体内重复更新。
	规则示例：
正例：
/* Block scope; count and result are unsigned int.
 * The increment is within range. */
count++;
result = count;
反例：
/* Block scope; count and result are unsigned int. */
result = count++;
sizeof的操作数和数组长度表达式必须不含副作用。
	规则说明：
	sizeof中不得放置自增、自减、赋值或改变状态的函数调用。C99通常不求值sizeof的表达式操作数，但涉及变长数组类型时可能需要运行期求值，不能概括为“一律不执行”。本项目另由新增C99-001禁止VLA及变长修改类型，该禁令不取消本条对sizeof副作用的独立检查。
	规则示例：
正例：
#include <stddef.h>

/* Block scope; no VLA is involved. */
int value = 0;
size_t objectSize = sizeof(value);
反例：
#include <stddef.h>

/* Block scope; this operand has a prohibited side effect. */
int value = 0;
size_t objectSize = sizeof(value++);
逻辑&&和||的右操作数必须不含副作用。
	规则说明：
	由于短路求值，右侧表达式可能不执行。因此右侧不得包含赋值、自增、自减或会改变状态的调用，避免程序行为取决于短路路径。
	规则示例：
正例：
/* Block scope; isReady is bool; count is unsigned int. */
if (isReady && (0U != count))
{
    Sensor_run();
}
反例：
/* Block scope; isReady is bool; count is unsigned int. */
if (isReady && (0U != count++))
{
    Sensor_run();
}
同一表达式必须避免多次读取同一volatile对象。
	规则说明：
	需要稳定的一次采样时先保存到普通局部变量，再参与计算，多次独立读取应拆开并明确顺序。
	规则示例：
正例：
/* Block scope; Sensor_status is volatile unsigned int.
 * Each possible sampled value can be doubled within unsigned int range. */
unsigned int snapshot = Sensor_status;
unsigned int result = snapshot + snapshot;
反例：
/* Block scope; Sensor_status is volatile unsigned int. */
unsigned int result = Sensor_status + Sensor_status;
控制流与循环
语句与分支结构
必须修正或删除无法到达的执行语句和分支。
	规则说明：
	对在任何有效程序执行路径中都无法到达的语句或分支，修正控制逻辑或删除无用实现。测试没有覆盖不等于不可达；用于处理异常输入的防御性代码应结合环境假设和需求分析，不因正常测试未触发而直接删除。
	规则示例：
正例：
/* Source extract; a reachable interface calls this helper. */
static int Sensor_finish(void);
static int Sensor_finish(void)
{
    Sensor_reportDone();
    return 0;
}
反例：
static int Sensor_finish(void);
static int Sensor_finish(void)
{
    return 0;
    Sensor_reportDone();
}
非空语句必须产生副作用或改变控制流。
	规则说明：
	每条非空语句产生实际副作用或改变控制流，例如修改对象、访问volatile对象或执行必要调用。无效果的独立算术、比较等表达式通常表示遗漏赋值或写错运算符。固定接口必须保留但未使用的参数，可在说明原因后用(void)参数标记，这是有明确用途的项目许可，不允许用(void)保留其他无用计算。
	规则示例：
正例：
/* Function-body fragment; all three objects have int type. */
result = first + second;
反例：
/* Function-body fragment; the computed value has no use. */
first + second;
建议删除不必要的空语句。
	规则说明：
	独立分号应有明确用途，避免误加分号造成循环或条件体为空，确需空分支时按强制准则注释说明。
	规则示例：
正例：
/* Block scope; isReady is bool; Sensor_run returns void. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Block scope; isReady is bool; the semicolon ends the if statement. */
if (isReady);
{
    Sensor_run();
}
空条件分支必须用独立空语句和注释说明。
	规则说明：
	有意不执行操作的分支中，将分号单独成行并附上原因，避免空分支被误认为遗漏实现。
	规则示例：
正例：
/* Block scope; isReady is bool; recovery runs only when not ready. */
if (isReady)
{
    ; /* The ready state intentionally needs no recovery. */
}
else
{
    Sensor_recover();
}
反例：
/* Block scope; the empty branch has no stated purpose. */
if (isReady)
{
}
else
{
    Sensor_recover();
}
switch和循环语句的主体必须使用大括号。
	规则说明：
	switch、while、do-while和for的主体必须是复合语句，即使只有一条语句或没有实际动作，也必须用大括号界定。
	规则示例：
正例：
/* Block scope; Sensor_hasWork returns bool; Sensor_step consumes work. */
while (Sensor_hasWork())
{
    Sensor_step();
}
反例：
/* Block scope; Sensor_hasWork returns bool. */
while (Sensor_hasWork())
    Sensor_step();
if后必须使用大括号，else后必须接大括号或另一个if。
	规则说明：
	if分支必须采用复合语句。else可以接复合语句，也可以直接接if形成else if链，不能省略分支主体的大括号。
	规则示例：
正例：
/* Block scope; isReady and isRecoverable are bool. */
if (isReady)
{
    Sensor_run();
}
else if (isRecoverable)
{
    Sensor_recover();
}
else
{
    Sensor_reportError();
}
反例：
/* Block scope; isReady is bool. */
if (isReady)
    Sensor_run();
else
    Sensor_reportError();
if-else的if判断链必须以else结束。
	规则说明：
	连续的if-else的if判断必须包含最后的else，用于处理未列出的情形，无需动作时应说明原因。单独一个if不受本条的else要求限制。
	规则示例：
正例：
/* Block scope; isReady and isRecoverable are bool. */
if (isReady)
{
    Sensor_run();
}
else if (isRecoverable)
{
    Sensor_recover();
}
else
{
    ; /* Other states intentionally require no action here. */
}
反例：
/* Block scope; the if-else-if chain has no final else. */
if (isReady)
{
    Sensor_run();
}
else if (isRecoverable)
{
    Sensor_recover();
}
无法采用推荐的switch结构时，必须注释说明使用if-else的原因。
	规则说明：
	对至少3个围绕同一离散值判断的分支，优先使用switch。采用if-else链时，在代码前说明条件之间的范围、顺序或其他设计原因。范围判断、不同对象组合条件等不能机械改为switch。
	规则示例：
正例：
/* Block scope; value, lowerBound and upperBound are int.
 * The checks divide numeric ranges, so a switch is unsuitable. */
if (value < lowerBound)
{
    Sensor_reportLow();
}
else if (value < upperBound)
{
    Sensor_process();
}
else
{
    Sensor_reportHigh();
}
反例：
无。
switch语句
switch主体必须采用受限的case/default子句结构。
	规则说明：
	switch主体由直接属于该主体的case/default子句组成，不在首个标签前放普通执行语句，不把标签嵌入其他控制块。每个switch至少有一个case，default最后，标签同层、处理语句缩进一级，非空子句以无条件break结束。共用处理和空分支按对应专条说明。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    Sensor_prepare();

    case SENSOR_IDLE:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
建议对至少3个同类离散条件分支优先使用switch。
	规则说明：
	至少3个分支围绕同一离散值判断时，建议使用switch，使选择关系清楚，范围判断等不适用场景使用if-else并按对应规则说明理由。不得为了满足数量建议制造无意义case。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type; no reason is recorded. */
if (SENSOR_IDLE == mode)
{
    Sensor_stop();
}
else if (SENSOR_RUN == mode)
{
    Sensor_run();
}
else if (SENSOR_STOP == mode)
{
    Sensor_stop();
}
else
{
    Sensor_reportInvalidState();
}
switch控制表达式必须避免使用有效布尔值。
	规则说明：
	只表示真假的状态应使用if-else判断，不能将布尔表达式作为switch的选择值。switch应针对具有多个实际取值的状态。
	规则示例：
正例：
/* Block scope; isReady is bool. */
if (isReady)
{
    Sensor_run();
}
else
{
    Sensor_stop();
}
反例：
/* Block scope; isReady is bool. */
switch (isReady)
{
    case 0:
        Sensor_stop();
        break;

    default:
        Sensor_run();
        break;
}
每个switch必须至少包含一个case子句。
	规则说明：
	switch不能只有default，必须包含实际的case分支，才能表达对不同取值的选择。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    default:
        Sensor_reportInvalidState();
        break;
}
case和default标签必须直接属于switch主体。
	规则说明：
	标签最近一层外部复合语句必须是switch主体，不能将标签藏在if、循环或其他内部大括号中。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    if (Sensor_isReady())
    {
        case SENSOR_RUN:
            Sensor_run();
            break;
    }

    default:
        Sensor_reportInvalidState();
        break;
}
离散状态的case标签必须使用对应枚举项。
	规则说明：
	switch选择状态或类别时，case使用对应enum中的成员，表达状态含义。选择的是编译期数值、索引等数值用途时，使用有意义的命名整型常量并满足类型、范围及常量表达式要求，结构性0/1按常量规则处理。不要把业务状态编号直接写成无含义数字。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case 3:
        Sensor_run();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
switch的最后一个子句必须是default。
	规则说明：
	default必须位于所有case之后，用于处理没有匹配到的值。没有实际动作时，可在子句内说明原因，并按相关规则结束子句。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    default:
        Sensor_reportInvalidState();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;
}
每个非空switch子句必须以无条件break结束。
	规则说明：
	每个含处理语句的case或default子句，其最后一条语句必须是无条件break，不允许处理后贯穿到下一子句，也不以return替代。多个连续空case标签可共用一个处理子句，并注释说明共用意图。无动作default可保留说明性注释，不能放置无法到达的break来凑合规则。
	规则示例：
正例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();
        break;

    case SENSOR_RUN:
        Sensor_run();
        break;

    case SENSOR_STOP:
        Sensor_stop();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Block scope; mode has enum Sensor_Mode type.
 * SENSOR_IDLE, SENSOR_RUN and SENSOR_STOP are distinct states.
 * All actions have visible void prototypes. */
switch (mode)
{
    case SENSOR_IDLE:
        Sensor_stop();

    case SENSOR_RUN:
        Sensor_run();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
循环与跳转
必须使用结构化控制流程，禁止使用goto。
	规则说明：
	不得使用goto跳转。需要表达分支、循环或错误处理时，使用相应结构组织流程，保持执行路径清楚。
	规则示例：
正例：
/* Block scope; isReady is bool. */
if (isReady)
{
    Sensor_run();
}
else
{
    Sensor_reportError();
}
反例：
/* Block scope; the label exists, but goto is prohibited. */
if (isReady)
{
    goto finish;
}
Sensor_run();
finish:
Sensor_reportDone();
建议仅在持续服务等明确场景中使用无限循环。
	规则说明：
	持续服务等需求允许使用while形式或for形式的无限循环，条件一致：说明持续运行职责、每轮处理、故障处置及退出或交接条件，并按目标验证时序和调度行为。普通有界任务必须按规定终止。
	规则示例：
正例：
/* Block scope; this is a bounded task, not a persistent service.
 * Sensor_step consumes work; Sensor_hasWork returns bool. */
while (Sensor_hasWork())
{
    Sensor_step();
}
反例：
/* Block scope; this task must finish when its work is exhausted. */
while (1)
{
    Sensor_step();
}
for的初始化、条件和更新部分必须只处理循环控制。
	规则说明：
	for初始化部分可采用C99局部声明或赋值，仅初始化循环计数状态，条件判断迭代和控制状态，更新部分仅推进计数，不夹带业务处理。提前初始化时可省略初始化部分，经设计确认的持续运行可采用for(;;)，但须满足无限循环专条的需求、故障及交接条件。
	规则示例：
正例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    Sensor_processIndex(sampleIndex);
}
反例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    Sensor_processIndex(sampleIndex))
{
    sampleIndex++;
}
for循环控制量必须采用局部变量。
	规则说明：
	循环计数状态必须为局部变量，不借用全局对象推进循环。C99下仅供该循环使用的计数器宜在for初始化部分声明，使其作用域局限于循环，确有共享用途时可在所需外层块声明。
	规则示例：
正例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    Sensor_processIndex(sampleIndex);
}
反例：
/* Sensor_index is a global unsigned int object. */
for (Sensor_index = 0U;
    Sensor_index < SENSOR_COUNT;
    Sensor_index++)
{
    Sensor_processIndex(Sensor_index);
}
for循环控制量必须使用整数类型。
	规则说明：
	以整数表示离散迭代次数，不用浮点累加来决定循环终点。
	规则示例：
正例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    Sensor_processIndex(sampleIndex);
}
反例：
/* Block scope; upperBound and stepSize are finite float. */
for (float sampleValue = 0.0F;
    sampleValue < upperBound;
    sampleValue += stepSize)
{
    Sensor_processValue(sampleValue);
}
for循环的控制表达式必须不含浮点对象。
	规则说明：
	for的终止判断不得包含浮点对象。不能靠浮点循环变量累加和比较来决定迭代次数，避免舍入误差导致不同实现得到不同循环结果。
	规则示例：
正例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    Sensor_processIndex(sampleIndex);
}
反例：
/* Block scope; upperBound is float, even though the counter is integer. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < upperBound;
    sampleIndex++)
{
    Sensor_processIndex(sampleIndex);
}
for迭代计数器必须不得在循环体内修改。
	规则说明：
	用于计算迭代次数的数值计数器，仅按for控制部分的安排更新，循环体中不得再次赋值、自增或自减。独立的有效布尔控制标志可以由循环体更新并在终止条件中检查，不把该标志误当作数值计数器禁止修改。
	规则示例：
正例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    Sensor_processIndex(sampleIndex);
}
反例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    sampleIndex++;
    Sensor_processIndex(sampleIndex);
}
每个循环用于终止该循环的break必须至多一个。
	规则说明：
	同一个循环不得在多个位置使用break退出。计数时只考虑终止该循环的break，嵌套switch中仅退出switch的break不计入。
	规则示例：
正例：
/* Block scope; all is/has names are bool; the task has a stop policy. */
while (isRunning)
{
    if (isStopRequested)
    {
        break;
    }
    Sensor_step();
}
反例：
/* Block scope; this one loop has two independent break exits. */
while (isRunning)
{
    if (isStopRequested)
    {
        break;
    }
    if (hasFault)
    {
        break;
    }
    Sensor_step();
}
循环体必须用条件结构组织，禁止使用continue。
	规则说明：
	不得使用continue直接跳到下一次迭代。可以将本次需要执行的语句放入明确的条件分支，保持循环体的执行路径可见。
	规则示例：
正例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    if (Sensor_isValid(sampleIndex))
    {
        Sensor_processIndex(sampleIndex);
    }
}
反例：
/* Block scope; SENSOR_COUNT is a positive unsigned constant.
 * Sensor_processIndex accepts unsigned int and returns void. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < SENSOR_COUNT;
    sampleIndex++)
{
    if (!Sensor_isValid(sampleIndex))
    {
        continue;
    }
    Sensor_processIndex(sampleIndex);
}
函数与接口
函数声明与接口
建议每个函数只承担一项明确职责。
	规则说明：
	围绕一个清晰目的组织函数，避免通过模式参数让同一函数承担多个无关功能。
	规则示例：
无。
函数必须有原型声明，且原型在定义处和调用处都可见。
	规则说明：
	普通函数使用完整原型明确返回类型和参数，原型在定义前及调用处可见。对外接口由所属头文件集中声明，私有函数在.c文件的声明区提供原型。语言、启动或其他固定接口若有规定声明形式，按受控契约核对并保留依据，不以项目普通命名或模板破坏该接口。
	规则示例：
正例：
/* Source extract; a reachable module interface calls this helper. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
反例：
/* Source extract; the helper is called before any visible prototype. */
static void Sensor_process(void);
static void Sensor_process(void)
{
    Sensor_prepare();
}

static void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
函数必须在文件作用域声明。
	规则说明：
	函数原型必须写在函数体外部，不能在函数或其他代码块内部临时声明函数。
	规则示例：
正例：
/* Owned interface header. */
extern void Sensor_prepare(void);
反例：
/* Function-body fragment; this function declaration is in block scope. */
extern void Sensor_prepare(void);
每个全局函数必须在所属模块的头文件中使用extern声明。
	规则说明：
	普通对外函数在唯一所属接口头文件中使用extern原型声明，使用方和实现方包含该头文件。语言、启动或ABI规定的固定接口，按其受控契约要求声明并记录依据，这项边界不放宽普通项目接口的集中声明要求。
	规则示例：
正例：
/* Owned interface header. */
extern void Sensor_prepare(void);
反例：
/* Owned interface header; extern is omitted. */
void Sensor_prepare(void);
函数定义必须采用带类型的原型形式。
	规则说明：
	直接在参数列表中写出类型和名称，不使用K&R式先列参数名，再在函数体之前补充类型的旧形式。
	规则示例：
正例：
/* Source extract; a reachable module interface calls this helper. */
static int Sensor_echo(int value);
static int Sensor_echo(int value)
{
    return value;
}
反例：
static int Sensor_echo(int value);

/* Old-style definition, prohibited by the project. */
static int Sensor_echo(value)
int value;
{
    return value;
}
函数声明与定义中的参数类型、返回类型必须完全一致。
	规则说明：
	同一函数的原型和定义采用相同的返回类型、参数类型、typedef拼写及限定符写法。
	规则示例：
正例：
/* Owned interface header. */
extern int Sensor_echo(int value);

/* Owned source includes the header. */
int Sensor_echo(int value)
{
    return value;
}
反例：
/* Owned interface header. */
extern int Sensor_echo(int value);

/* Conflicting source definition. */
long Sensor_echo(long value)
{
    return value;
}
函数声明与定义中的参数名称必须一致。
	规则说明：
	同一个函数的原型和定义必须使用相同的参数标识符，避免调用者和实现者对参数含义产生不同理解。
	规则示例：
正例：
/* Owned interface header. */
extern int Sensor_echo(int value);

/* Owned source includes the header. */
int Sensor_echo(int value)
{
    return value;
}
反例：
/* Owned interface header. */
extern int Sensor_echo(int value);

/* Source definition uses a different parameter name. */
int Sensor_echo(int sample)
{
    return sample;
}
函数原型中每个参数必须给出类型和有意义的名称。
	规则说明：
	函数原型对每个实际参数同时写明类型和标识符，名称应有助于理解用途，不能只列类型而省略名字。无参数函数使用(void)，不为void添加伪参数名。
	规则示例：
正例：
/* Owned interface header. */
extern int Sensor_echo(int value);
反例：
/* Owned interface header; the parameter name is omitted. */
extern int Sensor_echo(int);
无参数函数必须使用(void)参数列表声明和定义。
	规则说明：
	无参数函数的原型和定义使用(void)。在C99函数声明中，空括号不提供完整的参数类型信息，不能把它当无参数原型，本项目也不使用这种旧式写法。
	规则示例：
正例：
/* Owned interface header. */
extern void Sensor_prepare(void);
反例：
/* Owned interface header; this is not a full no-parameter prototype. */
extern void Sensor_prepare();
参数约束
自定义函数必须使用固定类型和数量的参数，禁止定义变参函数。
	规则说明：
	项目自定义函数接口必须有确定数量和类型的参数，不在声明或定义中使用“...”建立可变参数接口。库函数调用是否可用还须独立满足库准入、实参有效性及具体禁用条目，本条不为任何库函数提供豁免。
	规则示例：
正例：
/* Owned interface header; fixed parameter types and count. */
extern void Sensor_setValue(unsigned int value);
反例：
/* Project-defined variadic function, prohibited by the project. */
extern void Sensor_setValues(unsigned int count, ...);
建议删除接口中未使用的参数。
	规则说明：
	项目自行设计的接口删除没有用途的参数，并同步更新声明、定义和调用位置。语言、启动、ABI或注册回调合同规定的签名不得为此随意更改，必须保留的未使用参数说明原因，并用(void)参数明确标记。参数是否可删除由接口契约决定。
	规则示例：
无。
函数实参必须满足形参的类型及限定要求。
	规则说明：
	按可见原型核对实参类型、所指对象类型及限定，不以位宽相同代替类型匹配。
	规则示例：
正例：
/* Block scope; visible prototype: */
/* extern void Sensor_setValue(int value); */
Sensor_setValue(0);
反例：
/* Block scope; Sensor_setValue accepts int. */
Sensor_setValue(0.5F);
函数调用的实参数量必须与形参数量一致。
	规则说明：
	固定参数接口的调用提供规定数量的实参，并满足每个形参的类型及有效性要求。已准入且未被专条禁用的标准库变参接口，按其固定参数和格式等契约检查附加参数，本条不许可自定义变参接口，也不允许用旧式无原型声明绕过检查。
	规则示例：
正例：
/* Block scope; visible prototype: */
/* extern void Sensor_setPair(int firstValue, int secondValue); */
Sensor_setPair(0, 1);
反例：
/* Block scope; Sensor_setPair requires two int arguments. */
Sensor_setPair(0);
只读输入指针参数必须声明为指向const的指针。
	规则说明：
	普通输入指针参数仅用于读取目标对象时，将所指类型限定为const，如const int*sample，指针自身是否可变由其他规则检查。接口明确地址、生命周期和访问范围。固定回调或ABI合同规定签名时保留规定类型并说明依据，不随意加入限定导致接口不兼容。
	规则示例：
正例：
/* Owned header; input points to one valid int object for the call. */
extern int Sensor_readSample(const int *sample);
反例：
/* Owned header; the implementation only reads the pointed object. */
extern int Sensor_readSample(int *sample);
函数内必须保持指针形参本身不被重新赋值。
	规则说明：
	指针形参在函数体内不重新赋值，也不通过自增、自减移动。遍历数组时保持形参不变，用已验证的下标访问，另建局部指针也不能违反指针偏移规则。按接口约定修改所指对象不等于修改指针形参本身。
	规则示例：
正例：
/* Function-body fragment; buffer is int *, count is unsigned int.
 * The actual array contains at least count valid writable elements. */
for (unsigned int sampleIndex = 0U;
    sampleIndex < count;
    sampleIndex++)
{
    buffer[sampleIndex] = 0;
}
反例：
/* Function-body fragment; buffer is an int * parameter. */
buffer++;
返回值与错误处理
可能失败且产生业务数据的接口必须分开返回状态和数据。
	规则说明：
	函数既可能失败又产生业务结果时，用return返回明确状态，通过输出参数提供业务数据，不让同一返回值既表示有效数值又表示错误哨兵。不会失败的简单查询可直接返回布尔或业务值，无结果过程可为void。每种接口必须在函数头说明成功、失败与输出有效性。
	规则示例：
正例：
/* Owned header; return is a status, speedRpm is valid only on success. */
extern int Sensor_readSpeed(unsigned int *speedRpm);
反例：
/* Return mixes a speed value with an error sentinel. */
extern int Sensor_readSpeed(void);
有返回路径的函数必须在末尾统一退出。
	规则说明：
	会返回调用方的函数只有一个位于末尾的退出点，各分支先确定结果，再在末尾统一return。void函数同样不得在中间分支提前返回。经设计确认的持续运行或不返回入口，按其需求和调用契约验证，不要求人为加入不可达return，不能将普通有界任务声称为不返回函数以规避本条。
	规则示例：
正例：
/* Source extract; SENSOR_OK and SENSOR_FAILED are int constants.
 * A reachable module interface calls this helper. */
static int Sensor_getStatus(bool isReady);
static int Sensor_getStatus(bool isReady)
{
    int status = SENSOR_FAILED;

    if (isReady)
    {
        status = SENSOR_OK;
    }
    return status;
}
反例：
/* Source extract; SENSOR_OK and SENSOR_FAILED are int constants.
 * A reachable module interface calls this helper. */
static int Sensor_getStatus(bool isReady);
static int Sensor_getStatus(bool isReady)
{
    if (isReady)
    {
        return SENSOR_OK;
    }
    return SENSOR_FAILED;
}
非void函数的所有退出路径必须显式返回一个表达式。
	规则说明：
	非void函数的每条返回调用方的路径均通过带表达式的return提供符合接口类型的值，不得沿有效返回路径直接到达函数末尾而缺少结果。经设计确认的不返回路径按持续运行及接口契约验证，不添加不可达return来凑合要求。
	规则示例：
正例：
/* Source extract; SENSOR_OK and SENSOR_FAILED are int constants.
 * A reachable module interface calls this helper. */
static int Sensor_getStatus(bool isReady);
static int Sensor_getStatus(bool isReady)
{
    int status = SENSOR_FAILED;

    if (isReady)
    {
        status = SENSOR_OK;
    }
    return status;
}
反例：
/* Source extract; isReady is bool; Sensor_reportReady returns void.
 * A reachable module interface calls this helper. */
static int Sensor_getStatus(bool isReady);
static int Sensor_getStatus(bool isReady)
{
    if (isReady)
    {
        Sensor_reportReady();
    }
    /* No return expression is provided. */
}
返回表达式必须与函数返回类型一致。
	规则说明：
	按接口声明选择返回对象或表达式，避免在return中发生不明确的类型截断或转换。
	规则示例：
正例：
/* Source extract; a reachable module interface calls this helper. */
static int Sensor_readZero(void);
static int Sensor_readZero(void)
{
    return 0;
}
反例：
/* Source extract; a reachable module interface calls this helper. */
static int Sensor_readZero(void);
static int Sensor_readZero(void)
{
    return 0.0F;
}
void函数中的return必须不得带返回表达式。
	规则说明：
	void函数如显式使用return，只能写return，不得附带表达式。return的位置仍须符合函数末尾单一退出点要求。
	规则示例：
正例：
/* Source extract; a reachable module interface calls this helper. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
    return;
}
反例：
/* Source extract; a reachable module interface calls this helper. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
    return 0;
}
函数返回错误信息时，调用方必须检查该信息。
	规则说明：
	返回值包含错误状态或失败指示时，必须读取并判断，再决定后续处理，不能直接忽略。只取得返回值却从不检查，也不满足本条。
	规则示例：
正例：
/* Block scope; Sensor_read returns int status; SENSOR_OK is int. */
int status = Sensor_read();
if (SENSOR_OK == status)
{
    Sensor_process();
}
else
{
    Sensor_reportError();
}
反例：
/* Block scope; Sensor_read returns an error status. */
(void)Sensor_read();
有意忽略函数返回值时必须显式转为void。
	规则说明：
	只有确认结果不含必须处理的错误或数据契约、且调用本身有必要效果时，才可在调用前写(void)明确舍弃返回值。不得用(void)掩盖未检查错误，或保留没有用途的纯计算调用。
	规则示例：
正例：
/* Block scope; Sensor_clearDiagnostics returns the count cleared.
 * Clearing is required; this contract has no error status to check. */
(void)Sensor_clearDiagnostics();
反例：
/* Block scope; this non-void return is intentionally ignored. */
Sensor_clearDiagnostics();
void函数调用必须不再重复添加(void)转换。
	规则说明：
	无返回值接口本身已明确无需接收结果，直接调用即可，避免无作用的转换干扰阅读。
	规则示例：
正例：
/* Block scope; Sensor_reset has a visible void(void) prototype. */
Sensor_reset();
反例：
/* Block scope; Sensor_reset returns void. */
(void)Sensor_reset();
调用与递归
静态函数必须有可达用途。
	规则说明：
	静态函数必须可从合法直接调用或已分析的间接调用路径使用，不保留没有用途的实现。头文件static inline应有项目实际用途，某个包含该头文件的翻译单元未调用它，不单独构成无用函数结论。中断入口、回调和链接器入口等按调用关系与构建配置核实。
	规则示例：
无。
函数调用必须避免直接或间接递归。
	规则说明：
	函数不得调用自身，也不得通过其他函数形成回到自身的调用链，需要重复处理时应采用有明确终止条件的迭代结构。
	规则示例：
无。
函数名必须用于显式取地址或带括号的调用。
	规则说明：
	使用函数标识符时，前面必须有&表示取地址，或后面有带括号的实参列表表示调用不得把裸函数名误当作函数调用结果使用。
	规则示例：
正例：
/* Block scope; compatible declarations are visible: */
/* typedef void (*Sensor_Handler_t)(void); */
/* extern void Sensor_handle(void); */
Sensor_Handler_t handler = &Sensor_handle;
反例：
/* Block scope; the same compatible declarations are visible. */
Sensor_Handler_t handler = Sensor_handle;
指针、数组与内存访问
指针声明与有效性
自动对象地址必须不得逃逸，块内复合字面量同样适用。
	规则说明：
	自动存储期对象的地址不得通过返回值、输出参数或持久对象保存到其生命周期结束之后。C99块内复合字面量通常具有所处块的自动存储期，其地址也不得逃逸，文件作用域复合字面量具有静态存储期。优先按值返回或由调用方提供输出空间。局部static对象不随函数返回失效，但仍须评估共享状态与重入性。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
};

/* Source extract; a reachable module interface calls this helper. */
static struct Sensor_Sample Sensor_readSample(void);
static struct Sensor_Sample Sensor_readSample(void)
{
    struct Sensor_Sample sample = {0U};
    return sample;
}
反例：
struct Sensor_Sample
{
    unsigned int count;
};

/* Source extract; a reachable module interface calls this helper. */
static struct Sensor_Sample *Sensor_readSample(void);
static struct Sensor_Sample *Sensor_readSample(void)
{
    struct Sensor_Sample sample = {0U};
    return &sample;
}
对象声明的指针间接层级必须不超过2级。
	规则说明：
	对象的实际类型最多有两级指针间接层级。计数时展开typedef，并考虑数组形参调整后的实际指针类型，不得仅数声明文本中的星号。更深层次通过清晰数据结构或接口重新组织。
	规则示例：
正例：
#include <stddef.h>

/* Block scope. */
int **tablePtr = NULL;
反例：
#include <stddef.h>

/* Block scope; three pointer levels. */
int ***tablePtr = NULL;
建议减少使用void指针传递数据。
	规则说明：
	优先保留所指对象的具体类型，通用接口必须使用void*时，明确实际类型和容量，避免错误恢复类型。
	规则示例：
正例：
/* Owned header; Sensor_Sample is a complete documented structure. */
extern void Sensor_processSample(const struct Sensor_Sample *sample);
反例：
/* Owned header; actual data type is hidden without a generic need. */
extern void Sensor_processSample(const void *sample);
建议仅在确有需要时使用函数指针。
	规则说明：
	优先采用明确的直接调用。需要回调或调度表时，约束指针类型、候选目标及初始化，便于分析调用关系。
	规则示例：
正例：
/* Block scope; Sensor_run has a visible void(void) prototype. */
Sensor_run();
反例：
/* Block scope; Sensor_Handler_t is void (*)(void). */
Sensor_Handler_t handler = &Sensor_run;
handler();
数组定义与接口容量
建议将数组维数控制在2维以内。
	规则说明：
	高维数据宜适当拆分或通过明确的索引映射表示，减少维度顺序和访问边界的理解负担。
	规则示例：
正例：
#define SENSOR_ROWS (2U)
#define SENSOR_COLS (2U)

/* Block scope. */
int matrix[SENSOR_ROWS][SENSOR_COLS] = {0};
反例：
#define SENSOR_ROWS (2U)
#define SENSOR_COLS (2U)
#define SENSOR_PLANES (2U)

/* Block scope. */
int matrix[SENSOR_PLANES][SENSOR_ROWS][SENSOR_COLS] = {0};
数组定义必须显式写明边界。
	规则说明：
	定义数组时给出各维长度，不仅依赖初始化列表推导容量，使存储规模可以直接检查。
	规则示例：
正例：
#define SENSOR_CAPACITY (2U)

/* Block scope. */
int samples[SENSOR_CAPACITY] = {0};
反例：
/* Block scope; capacity is inferred instead of being explicit. */
int samples[] = {0, 1};
外部数组声明必须提供确定的边界信息。
	规则说明：
	具有外部链接的数组，其声明必须让使用方取得确定的数组大小，不在公共接口中留下无大小信息的数组声明。
	规则示例：
正例：
#ifndef SENSOR_SAMPLES_H
#define SENSOR_SAMPLES_H

#define SENSOR_CAPACITY (2U)
extern int Sensor_samples[SENSOR_CAPACITY];

#endif
反例：
/* Owned header; no capacity is supplied to users. */
extern int Sensor_samples[];
建议传递数组指针时同时传入长度。
	规则说明：
	接收方应能获得可访问的元素数量或容量，避免在函数内部猜测数组边界。
	规则示例：
正例：
#include <stddef.h>

/* Owned header; count is the number of readable int elements.
 * The caller guarantees their lifetime and actual object range. */
extern void Sensor_processSamples(const int *buffer, size_t count);
反例：
/* Owned header; no count or other accessible range contract exists. */
extern void Sensor_processSamples(const int *buffer);
数组形参的static长度契约必须由每次调用满足。
	规则说明：
	数组形参使用C99的static界限时，实参必须能访问至少该界限所要求的连续有效元素，正的最小容量也排除NULL。界限按本项目固定数组规则使用整型常量表达式。调用处核对容量和生命周期，不把static误解为分配静态存储，也不以函数体内补检查代替调用前条件。
	规则示例：
正例：
#define SENSOR_COUNT (16U)

/* Owned header; every call supplies at least SENSOR_COUNT valid elements. */
extern void Sensor_process(int samples[static SENSOR_COUNT]);

/* Block scope. */
int samples[SENSOR_COUNT] = {0};
Sensor_process(samples);
反例：
#include <stddef.h>
#define SENSOR_COUNT (16U)

/* Block scope; the same static minimum-range contract applies. */
Sensor_process(NULL);
必须禁止变长数组及变长修改类型。
	规则说明：
	数组类型的维度必须使用整型常量表达式，不声明VLA，也不通过typedef、指向VLA的指针或参数声明引入变长修改类型。C99允许这些类型，本项目为使栈占用和对象规模可预先分析而禁止。const整数对象在C99中不因此成为整型常量表达式。动态堆禁令不能替代本条。
	规则示例：
正例：
/** @brief Fixed number of sample elements. */
enum Sensor_Capacity
{
    SENSOR_CAPACITY = 16
};

/* Block scope; the bound is an integer constant expression. */
int samples[SENSOR_CAPACITY] = {0};
反例：
/* Block scope; count is a runtime value, not an integer constant expression. */
unsigned int count = Sensor_readCount();
int samples[count];
指针运算与数组访问
数组下标必须为有效整数，并保持在元素上下界内。
	规则说明：
	数组索引使用整数表达式，访问前必须保证不小于0且严格小于该维长度。多维数组逐维检查，不能只检查总内存区域。尾后指针可按相应规则形成，但不得解引用为元素。
	规则示例：
正例：
/* Block scope; index and SENSOR_COUNT are int.
 * buffer has SENSOR_COUNT valid elements; Sensor_useValue accepts int. */
if ((0 <= index) && (index < SENSOR_COUNT))
{
    Sensor_useValue(buffer[index]);
}
反例：
/* Block scope; index equals the actual element count. */
Sensor_useValue(buffer[SENSOR_COUNT]);
缓冲区读取必须不得超过有效数据，写入不得超过容量。
	规则说明：
	读取时校验起始偏移和读取长度均处于有效数据范围，写入时校验剩余容量足够。先确认offset不超过相应上限，再比较length是否不大于上限减offset，避免offset+length自身溢出。检查非空指针不能替代边界核算。
	规则示例：
正例：
/* Block scope; offset, length and capacity are size_t.
 * buffer is writable and has capacity actual elements. */
if ((offset <= capacity) && (length <= (capacity - offset)))
{
    Sensor_writeRange(buffer, offset, length);
}
反例：
/* Block scope; the size_t addition may wrap before comparison. */
if ((offset + length) <= capacity)
{
    Sensor_writeRange(buffer, offset, length);
}
指针运算必须限于指向数组或数组元素的指针。
	规则说明：
	指针偏移及下标须基于有效数组对象，结果保持在该数组元素或允许形成的尾后位置，尾后指针不得解引用。普通对象地址不得作为任意可偏移的数组起点。具体访问采用下标形式，并满足实际起点、容量和生命周期契约。
	规则示例：
正例：
#define SENSOR_CAPACITY (2U)

/* Block scope; element one exists in this array. */
int samples[SENSOR_CAPACITY] = {0};
int *samplePtr = &samples[1];
反例：
/* Block scope; value is one ordinary object, not an array. */
int value = 0;
int *valuePtr = &value;
int *samplePtr = &valuePtr[1];
指针偏移访问必须使用数组下标形式。
	规则说明：
	访问数组元素时必须使用“[ ]”，不得通过显式加减、自增或自减计算元素地址。数组对象、数组形式声明的形参，以及指向有效数组或其元素的指针，均可在已验证范围内使用下标。接口须明确起始位置、可访问元素数量和长度参数的含义，调用方保证实际对象覆盖该范围，访问前通过检查或可追溯的范围依据保证下标有效。不得用sizeof指针推定数组容量，也不得解引用尾后指针。
	规则示例：
正例：
/* Function-body fragment; buffer is int * or an int buffer[] parameter.
 * count is the actual accessible element count; index and count are size_t.
 * Sensor_useValue accepts int and returns void. */
if (index < count)
{
    Sensor_useValue(buffer[index]);
}
else
{
    Sensor_reportRangeError();
}
反例：
/* Same pointer, types, lifetime and verified range as the positive ca

...[TRUNCATED, total 120192 chars]

========== DOCX: E:\02_ECB\04_编码标准\01_编码标准\编码标准-A版.docx ==========
mtime=2026-10-16 09:47 size=374.8KB

商飞软件
文档编号

版本
A版本

项目名称
APU ECB软件编码标准

项目来源
商飞软件有限公司

【APU ECB设备自研项目】
软件编码标准
商飞软件有限公司
2026年10月12日

签署页
编制

校对

审核

会签

批准

文档变更记录
序号
变更（+/-）说明
作者
版本号
日期
批准

1
新编
tenigeer
A
2026.10.12
余浩

范围
本文件规定ECB设备的软件编码标准，包括源代码组织与文件结构、标识符与命名与程序版式等。
本文件适用于ECB设备研发项目。
引用文档
下列文件对于本文件的应用是必不可少的。凡是注日期或（和）版次的引用文件，仅注日期或（和）版次的版本适用于本文件。凡是不注日期或（和）版次的引用文件，其最新版本（包括所有的修改单）适用于本文件。
文档编号
名称
版本或日期

术语缩略语
本文档涉及的术语和缩略语说明如下表所示。
表SEQ表\*ARABIC1术语缩略语表
序号
缩略语
英文全称
中文释义

1
APU
Application Binary Interface
应用程序二进制接口

总体要求
适用范围与语言基线
本标准规定ECB软件的C语言与汇编语言编码标准，适用于项目手写代码、TI驱动代码及BOOT软件代码，不适用于自动生成代码。
源代码与编译配置以ISO/IEC 9899:1999（C99）及其技术勘误TC1、TC2、TC3为语言依据。只使用经确认的目标工具链实际支持的标准功能，并同时执行本标准中比C99更严格的项目限制。编译器扩展不属于C99标准语法，须逐项确认用途、行为和验证依据并经批准后使用，未获批准的扩展（例如把0b二进制字面量当作C99语法使用）不得出现在交付代码中。当本标准的要求与工具链既有行为冲突时，以本标准为准，工具链一侧按整改处理。
C语言中的“字节”位数由实现定义，本标准不假定其为8位，通用条文在撰写时不以8位字节为前提。本标准应用于TI C28x/TMS320F28335时，须核对CHAR_BIT、整数与浮点类型的实际范围、指针表示方式、目标ABI、寄存器访问宽度以及启动环境，并区分C语言字节与协议所要求的8位字节。所用工具版本、编译选项及上述各项的核实结果统一保存在项目配置资料中，不写入条文。
工具链与配置管理
编码、编译、链接、调试和集成必须使用经批准的软件开发计划与配置管理所确定的工具及配置。编译器与静态分析器应采用一致的语言模式和目标ABI配置，并核对inline语义、扩展诊断开关以及项目所需功能在该配置下的实际支持情况。工具版本、选项和任何变更批准均记录在配置资料中。
由于外部标识符的可区分长度直接影响命名是否可靠，还须在使用前确认编译器和链接器至少能区分外部标识符的前31个字符及其大小写。确认方法是实际编译并链接一组符号：其中一组符号仅在第31个字符处不同，另一组符号仅有大小写差异。编译和链接之后，检查目标文件与链接结果的符号表，确认这些差异仍然存在、两个符号未被合并，不得只核对源文件中的拼写，也不得只看编译器是否接受这种写法。检查过程与结果留存备查。工具能力不满足时不得自行降低要求，按更换工具或整改处理。
实现定义行为的记录义务
实现定义行为是C标准允许实现自行选择但要求实现给出文档说明的行为。凡代码的正确性依赖于某一实现定义行为时，必须在使用前查明目标实现的选择，并记录该选择、适用条件和依据，仅记录“由编译器决定”不构成记录。典型对象包括普通char的符号性、位域的排列与存储布局、浮点格式与舍入方式、整数除法的商取整方向等。不要求实现说明的行为（未规定行为）与未定义行为不作留证处理，而按4.4节的要求一律不得依赖或不得出现。
未定义行为与未规定行为
未定义行为是指C标准对该写法不规定任何结果的行为：一旦触发，编译器可以做任何事，程序结果不可预测。常见情形包括有符号整数溢出、数组越界访问、对同一对象的两次访问之间没有序列点、移位量不小于类型位宽，以及解引用无效指针等。此类行为一律不得出现，不能以"当前编译器恰好得到预期结果"为由保留。
未指定行为是指标准给出多种可能、但不要求实现说明选哪一种的行为，例如同一表达式中多个函数实参的求值顺序、函数实参的求值顺序与函数体执行之间的先后。此类行为不要求留证，但代码的正确性不得依赖其中某一种选择：各种允许的求值顺序下，计算结果和可观察行为都应符合要求。通常的做法是拆成多条语句，用语句顺序代替表达式内部的隐含顺序，而不是依赖某一次求值恰好按预期次序发生。
运行时失效防护与验证
对运行期间可能发生的越界访问、无效指针、除零和算术异常，至少采用静态分析、动态分析或显式检查中的一种措施加以处理，并把已识别的风险与实际的分析结果或防护证据逐项对应，使“风险—措施—证据”可追溯。空指针检查只排除空指针一种情形，不能替代对对象是否存在、生命周期是否有效、地址与对齐是否正确、类型访问是否合法以及是否处于实际可访问范围的完整论证。硬件寄存器映射还须满足目标平台的访问宽度与读写副作用要求。
字符集与编码
须分别记录源文件采用的字符集与编码，以及字符常量、字符串字面量在运行时所使用的执行字符集映射，文件编码正确不能证明运行时编码相同。涉及协议、文件或外设数据时，应明确该处使用的是C语言字节还是8位协议字节，并记录单位与转换约定。
本章与其他章节的关系
本章只规定适用范围、合规基线、留证义务和验证总纲。凡是能够落到某一类语句、构造或文件属性的具体要求，均写在后续详细标准中。本章与后续详细标准的表述如有重叠，以具体标准给出的具体判据为准。
C代码标准细则
源代码组织与文件结构
目录与模块组织
		源文件必须保存为UTF-8编码。
	规则说明：
项目代码文件统一采用UTF-8编码，编辑器与版本管理工具应按同一编码读取和保存。
	规则示例：
无。
目录设计必须便于浏览和识别用途并遵循组织规定。
	规则说明：
开发前必须查阅受控的组织目录规定。设计目录时明确文件夹用途、文件所属模块和浏览方式，避免层次混乱或职责不清。实际项目目录在设计及配置资料中确定，不在本标准中预设固定路径。
	规则示例：
无。
头文件与源文件职责
头文件必须禁止定义具有静态存储期的对象。
	规则说明：
头文件不得定义具有静态存储期的对象，包括文件作用域对象、暂定定义和函数体内的static对象，这些实体放所属模块的.c文件。头文件可保留必要的extern对象声明、类型和宏。符合规则SQS_004的static inline函数体内可定义自动局部变量，不能把它们误判为本条禁止的静态存储期对象。
	规则示例：
正例：
/*sensor.h*/
extern unsigned int Sensor_count;
/*sensor.c*/
unsigned int Sensor_count=0U;
反例：
/*sensor.h*/
static unsigned int Sensor_count=0U;
普通函数必须在.c文件中定义，头文件仅允许static inline函数定义。
	规则说明：
普通函数的实体定义放所属.c文件，头文件中的函数定义必须使用static inline，相关声明也保持相同的static inline说明并设置包含保护。头文件不定义单独的inline或extern inline函数，避免外部定义及不同编译语义产生歧义。inline不保证实际展开，执行时间、栈和代码规模仍按目标构建结果验证。
	规则示例：
正例：
/* sensorUtil.h: inside inclusion guard */
static inline unsigned int Sensor_getZero(void);
static inline unsigned int Sensor_getZero(void)
{
    return 0U;
}
反例：
/* sensorUtil.h */
inline unsigned int Sensor_getZero(void)
{
    return 0U;
}
文件内部结构
C源文件必须按统一顺序设置内容区段和段注释。
	规则说明：
C源文件依次设置文件头、文件包含、宏定义、类型声明、变量定义、函数声明、函数定义区段，并用对应段注释标识。没有内容的区段按统一文件模板保留说明。函数定义区段排在函数声明之后。
	规则示例：
无。
头文件必须按统一顺序设置接口区段和段注释。
	规则说明：
头文件在包含保护内依次组织文件头、文件包含、宏定义、类型声明、变量声明和函数声明区，并设置段注释。变量区命名为VARIABLE DECLARATIONS，仅放必要的extern声明。确有头文件内联函数时，在函数声明区之后设置STATIC INLINE DEFINITIONS区，仅按规则SQS_004定义static inline函数。
	规则示例：
无。
标识符与命名
通用命名约定
标识符必须清楚表达用途，并使用易读易拼写的名称。
	规则说明：
标识符应直接表达对象含义或操作职责，使用有实际意义、易读易拼写的简短词语。不能以压缩长度为由使用晦涩缩写。缩写范围按规则SQS_017执行。
	规则示例：
正例：
/* Inside a function; zero represents the stopped state. */
int engineSpeedRpm = 0;
反例：
/* Inside a function. */
int xqz = 0;
不同实体必须不可复用名称，并避免使用泛化名称。
	规则说明：
在全系统范围内不把同一名称赋给不同用途的对象、函数或其他实体，并避免data、temp等泛化名称，采用模块和用途信息区分含义。同一头文件引入同一声明不属于名称复用，本项目也允许同一受控头文件static inline定义在不同翻译单元形成的内部实例使用同一名称，但不得借此为不同实现复用名称。
	规则示例：
无。
不同名称空间中的标识符必须使用不同拼写，结构体和联合体成员除外。
	规则说明：
普通标识符、标签等不同名称空间不可使用相同名称。
	规则示例：
正例：
struct Sensor_State
{
    int value;
};
/* File scope. */
int Sensor_stateCode = 0;
反例：
struct Sensor_State
{
    int value;
};
/* File scope: the spelling repeats the tag. */
int Sensor_State = 0;
不同来源的静态对象和函数必须使用不同名称。
	规则说明：
不同来源或用途的静态存储期对象和函数在整个程序中必须使用不同名称，不得仅为规避链接冲突而依赖static复用名称，也不得为函数体不同的两个静态函数复用名称，但同一受控头文件中的static inline定义被多个翻译单元包含时，各内部实例可以使用同一名称。
	规则示例：
无。
标准库保留的名称必须保持原义，禁止自行定义、重定义或取消定义。
	规则说明：
项目不得占用标准库保留标识符，也不得通过宏等方式修改其含义。系统实现拥有的名称应保留给相应库和工具链使用。
	规则示例：
正例：
#define APP_ERROR_NONE 0
反例：
#define errno 0
自定义标识符必须避免复用标准库宏、对象和函数的名称。
	规则说明：
自定义变量、宏和函数不得采用标准库已有名称，即使没有包含相应头文件，也不能认为这些名称可以自由复用。
	规则示例：
正例：
/*Inside a function.*/
int appStatus=0;
反例：
/*Inside a function;this reuses a reserved library name.*/
int errno=0;
自定义名称和宏必须避开C关键字及易混淆拼写。
	规则说明：
不得用自定义标识符或宏定义、重定义C关键字，也不得使用容易与关键字误认的拼写，不得用宏覆盖基本类型关键字。
	规则示例：
正例：
int switchState=0;
反例：
#define int long
int switch=0;
内部和外部标识符必须能在前31个字符内相互区分。
	规则说明：
不同的项目自定义标识符必须在前31个字符内相互区分，不得仅依赖第32个及之后的字符。名称总长度还须满足项目31字符上限。
	规则示例：
正例：
sensorChannel1MeasuredValue
sensorChannel2MeasuredValue
反例：
无。
项目自定义标识符必须不超过31个字符。
	规则说明：
项目自定义标识符的完整名称不超过31个字符，计数包括模块前缀、字母、数字、下划线和类型后缀。语言、启动接口或ABI规定的固定名称按接口要求使用，并记录依据，不能按厂商身份或既有代码自动豁免。
	规则示例：
正例：
/* Inside a function. */
int requestedSpeedRpm = 0;
反例：
/* This identifier has more than 31 characters. */
int requestedEngineSpeedMeasuredRpmValue = 0;
不同标识符必须使用有明显区别的名称，不可仅靠大小写区分。
	规则说明：
同一系统中的不同标识符不得只改变字母大小写，名称应体现实际用途差异，避免阅读、检索或维护时混淆。
	规则示例：
正例：
/* Inside a function. */
int inputCount = 0;
int outputCount = 0;
反例：
/* Inside a function. */
int value = 0;
int Value = 0;
建议避免自造缩写，仅使用行业或项目约定的缩写。
	规则说明：
命名时建议使用易理解的完整单词。采用缩写时，其含义应已在行业或项目中形成统一约定，避免不同人员产生不同理解。
	规则示例：
正例：
/* Inside a function. */
int temperatureC = 0;
/* CAN is an abbreviation defined by the project glossary. */
反例：
/* Inside a function. */
int tmpVal = 0;
/* This abbreviation is not defined in the project glossary. */
标识符必须避免使用汉语拼音命名。
	规则说明：
以英文词语表达对象和功能，不用汉语拼音替代业务含义。
	规则示例：
正例：
/*Inside a function.*/
int speedRpm=0;
反例：
/*Inside a function.*/
int zhuanSuRpm=0;
互斥状态和相反操作必须采用对应的反义名称。
	规则说明：
成对功能或相反含义的变量使用一致的词组，如Enable/Disable、Open/Close，使名称反映它们的关系。
	规则示例：
正例：
void Valve_enable(void);
void Valve_disable(void);
反例：
void Valve_enable(void);
void Valve_stopSomething(void);
名称中的数字编号必须统一格式。
	规则说明：
	项目内不得混用数字3与003等编号风格，使用数字1、2、3进行编号，不用前导零。
	规则示例：
正例：
/* Inside a function. */
int status3 = 0;
int status4 = 0;
反例：
/* Inside a function; numbering uses inconsistent formats. */
int status3 = 0;
int status004 = 0;
建议仅在逻辑确需编号时使用带数字的名称。
	规则说明：
	优先用含义区分同类对象，不用Value1、Value2等无意义编号，通道号等确有顺序含义的数字可以保留。
	规则示例：
正例：
/* Inside a function. */
int targetSpeedRpm = 0;
int actualSpeedRpm = 0;
反例：
/* The suffixes do not express a required channel or index. */
int value1 = 0;
int value2 = 0;
标识符必须避免以下划线开头或结尾。
	规则说明：
	项目自定义标识符不得以下划线开头或结尾并遵守C99保留标识符要求。语言、启动或ABI规定的固定名称按受控接口保留，不能把系统头文件的保留名称写法扩大为项目自定义名称的许可。
	规则示例：
正例：
/* Inside a function. */
int sampleCount = 0;
反例：
/* Inside a function. */
int _sampleCount = 0;
int sampleCount_ = 0;
标识符中必须避免连续出现两个下划线。
	规则说明：
	名称中不得出现“__”（连续两个下划线），需要分隔名称部分时，使用单个下划线，并保持该类标识符的命名方式一致。
	规则示例：
正例：
/*File scope.*/
int Sensor_value = 0;
反例：
/*File scope.*/
int Sensor__value = 0;
文件命名
文件主名必须包含模块标识和用途名称。
	规则说明：
	文件主名由模块标识和有意义的用途名称组成，用小驼峰形式直接连接，主名中不插入下划线。模块缩写采用项目词汇表中的统一形式。
	规则示例：
正例：
sensorInput.c
反例：
input.c
随产品交付的头文件和源文件必须具有唯一名称。
	规则说明：
	产品内交付的.h和.c文件必须避免与其他模块的同类文件重名，防止包含路径或构建配置不同而选中错误文件。
	规则示例：
正例：
sensorDriver.c
motorDriver.c
反例：
sensor/common.c
motor/common.c
不同文件的名称必须有明显区别，禁止仅靠大小写区分。
	规则说明：
	不同文件不得使用只在大小写上有区别的名称，避免在大小写处理方式不同的文件系统或工具中产生冲突。
	规则示例：
正例：
sensorInput.c
sensorOutput.c
反例：
sensor.c
Sensor.c
C接口与实现分别使用.h和.c，同类文件扩展名必须一致。
	规则说明：
	C接口头文件使用.h扩展名，C实现文件使用.c扩展名。其他非标准文件类型使用项目约定的扩展名，同一类型不得混用扩展名。文件主名的构成和大小写分别按对应命名条目执行。
	规则示例：
正例：
sensorInput.h
sensorInput.c
反例：
sensorInput.H
sensorInput.C
文件名必须使用小写字母开头的驼峰命名。
	规则说明：
	文件名的首个单词以小写字母开头，后续拼接单词的首字母大写，其余字母按单词正常书写。
	规则示例：
正例：
sensorDriver.c
反例：
SensorDriver.c
文件主名必须只包含字母和数字。
	规则说明：
	除分隔扩展名所需的点号外，文件名必须只使用字母和数字，不得包含空格、加号、减号、下划线或其他特殊字符。
	规则示例：
正例：
sensorDriver2.c
反例：
sensor_driver.c
sensor-driver.c
类型、宏与常量命名
类型名称必须有明确含义，并以大写字母开头。
	规则说明：
	项目自定义的结构体、联合体和枚举标签以及typedef别名，采用有明确含义且首字母大写的名称，并执行模块前缀规则。标签使用“模块名_类型名”（ModuleName_TypeName）形式，typedef别名另加_t后缀。标准库和语言、启动或ABI规定的固定名称保持规定拼写。
	规则示例：
正例：
struct Sensor_State;
反例：
struct sensor_state;
typedef名称必须唯一。
	规则说明：
	类型别名必须使用独有名称，不能将同一名称再用于其他typedef或不同种类的标识符。
	规则示例：
正例：
typedef int Sensor_Value_t;
/* Inside a function. */
int sensorValue = 0;
反例：
typedef int Sensor_Value_t;
void Sensor_test(void)
{
    int Sensor_Value_t = 0;
}
结构体、联合体和枚举的标签名称必须唯一。
	规则说明：
	struct、union和enum后面的标签必须有独有名称，不能将同一拼写再用于其他标签或不同种类的标识符。
	规则示例：
正例：
struct Sensor_State
{
    int value;
};
/* File scope. */
int Sensor_count = 0;
反例：
struct Sensor_State
{
    int value;
};
/* The object repeats the tag spelling. */
int Sensor_State = 0;
宏、枚举项及文件作用域的软件const对象必须采用全大写命名。
	规则说明：
	项目宏、枚举项和文件作用域的软件const对象采用全大写名称，多个单词用单个下划线分隔，名称以字母开头，可以含数字。局部const对象和const形参按对应变量命名规则执行。硬件寄存器按其访问角色命名，不因只读限定而视为软件命名常量。标准头文件规定的名称保持标准拼写。自定义类型别名不适用本条，仍执行模块前缀和_t后缀要求。
	规则示例：
正例：
/* File scope. */
#define SENSOR_MAX_COUNT (16U)
const unsigned int SENSOR_DEFAULT_COUNT = 0U;
/* Inside a function. */
const unsigned int sampleCount = 0U;
反例：
/* File scope. */
#define sensorMaxCount (16U)
const unsigned int sensorDefaultCount = 0U;
t类型定义名称必须以模块名和下划线开头。
	规则说明：
	项目自定义的结构体、联合体、枚举标签以及typedef别名，使用首字母大写的驼峰模块名加单个下划线，再写有意义的类型主体名称。标签如Sensor_State，typedef别名如Sensor_State_t。经许可的寄存器union同样执行这一规则，标签如Sensor_Register，别名如Sensor_Register_t，不另强制_u。标准类型和固定接口名称保持规定拼写。
	规则示例：
正例：
typedef int Sensor_Value_t;
反例：
typedef int sensorValueType;
项目自定义typedef别名必须以_t结尾。
	规则说明：
	项目自定义的typedef别名在类型主体名称后加_t并同时满足模块前缀要求，如Sensor_State_t。结构体、联合体和枚举的标签不因本条而强制增加_t。标准库类型和规定的固定接口类型保持规定拼写。
	规则示例：
正例：
typedef int Sensor_State_t;
反例：
typedef int Sensor_State;
变量命名
非布尔变量必须用名词或名词短语命名。
	规则说明：
	非布尔变量名称必须描述所保存的数据或对象，采用名词或名词短语。对应行业或项目标准已有术语时，建议采用相同或紧密关联的名称。布尔变量采用判定词语，不套用本条的名词形式。
	规则示例：
正例：
/* Inside a function. */
int sensorCount = 0;
反例：
/* This object name describes an action instead of stored data. */
int readSensor = 0;
变量名必须表达用途并至少包含2个字母。
	规则说明：
	变量名必须有实际含义，且至少包含2个字母，不使用单字母变量名，不使用容易与数字混淆的l、I、O。不得仅靠添加数字凑成看似较长的无意义名称。
	规则示例：
正例：
/*Inside a function.*/
int sampleCount=0;
反例：
/*Inside a function;each name has only one letter.*/
int x=0;
int x1=0;
全局变量必须采用“模块名_变量名”形式。
	规则说明：
	全局变量采用“首字母大写的驼峰模块名”+“单个下划线”+“首字母小写的驼峰变量主体名称”，如Sensor_sampleCount。
	规则示例：
正例：
/* File scope; an ordinary mutable object. */
unsigned int Sensor_sampleCount = 0U;
反例：
/* File scope; an ordinary mutable object. */
unsigned int SENSOR_SAMPLE_COUNT = 0U;
局部变量、形参及自定义成员必须使用小驼峰命名。
	规则说明：
	局部变量、形参及项目自定义struct或union成员采用小写字母开头的驼峰名称，后续单词首字母大写，局部const对象和const形参同样执行，不添加全局变量的模块前缀，用途、单位及布尔判定仍按对应规则命名。经许可的寄存器成员同样适用，不按厂商来源豁免。固定接口规定的名称按受控契约保留拼写并记录依据。
	规则示例：
正例：
#include <stdbool.h>

/** @brief Sample count and readiness state. */
struct Sensor_State
{
    unsigned int sampleCount;
    bool isReady;
};

/* Block scope; zero count and not ready are valid initial states. */
unsigned int acceptedCount = 0U;
const unsigned int initialCount = 0U;
struct Sensor_State state =
{
    .sampleCount = 0U,
    .isReady = false
};
反例：
#include <stdbool.h>

struct Sensor_State
{
    unsigned int SampleCount;
    bool IsReady;
};

/* Block scope; the variable name also starts with an uppercase letter. */
unsigned int AcceptedCount = 0U;
表示物理量的标识符必须在名称中体现单位。
	规则说明：
	变量表示时间、重量等带单位的量时，名称必须包含对应单位，例如timeoutMsec。单位标记要与实际存储数值的单位一致。
	规则示例：
正例：
/* Inside a function; a zero timeout means no waiting. */
unsigned int timeoutMsec = 0U;
反例：
/* The intended time unit is not visible in the name. */
unsigned int timeout = 0U;
布尔变量必须使用表示判定的名称。
	规则说明：
	布尔变量的主体名称使用is、has、can等判定词，准确表达真值所对应的条件，同时执行局部小驼峰或全局模块前缀要求。有效布尔的范围按规则SQS_202定义，不用名称代替类型检查。
	规则示例：
正例：
#include <stdbool.h>
/* Inside a function. */
bool isReady = false;
反例：
#include <stdbool.h>
/* Inside a function. */
bool readyValue = false;
布尔变量名必须描述取真时成立的条件。
	规则说明：
	按肯定的状态或条件命名，使真值与名称含义一致，避免反向命名造成双重否定。
	规则示例：
正例：
#include <stdbool.h>
/* Inside a function; true means the sensor is ready. */
bool isReady = false;
反例：
#include <stdbool.h>
/* True actually means the sensor is ready. */
bool isNotReady = false;
变量名称必须不可复用函数名或枚举常量名。
	规则说明：
	不得把函数名称或枚举常量名称用于另一个变量，即使位于允许重名的局部作用域也不得复用。变量名应表达数据用途，避免把操作或状态常量误认为可变对象。
	规则示例：
正例：
/* In an interface header. */
extern int Sensor_readSpeed(void);
/* Inside a function. */
int speedValue = 0;
反例：
extern int Sensor_readSpeed(void);
/* Inside a function; the object repeats the function name. */
int Sensor_readSpeed = 0;
变量名必须不得仅靠l/1或O/0等易混淆字符区分。
	规则说明：
	不同变量名不得只通过小写l与数字1、或大写O与数字0的替换来区分。应选用有语义差别的词语，避免字体和字号变化造成误读。
	规则示例：
正例：
/* Inside a function. */
int sensorCount = 0;
int motorCount = 0;
反例：
/* Inside a function. */
int valueO = 0;
int value0 = 0;
函数命名
函数名必须说明执行的动作或提供的信息。
	规则说明：
	函数名称必须直接反映所执行的操作、判定或所提供的信息，不能使用与实际职责无关的泛化名称。返回布尔条件的名称应使读者能按真假问题理解。
	规则示例：
正例：
int Sensor_readTemperatureC(void);
反例：
int Sensor_handle(void);
函数名必须采用“模块名_动作名”形式。
	规则说明：
	项目可自由命名的函数采用ModuleName_actionName：模块部分首字母大写，动作部分使用小驼峰。非布尔函数用动词描述动作，布尔返回函数使用is、has、can等判定词。语言、启动接口或ABI强制规定的入口名称按规定使用，并记录依据和适用范围，不得以厂商来源为由扩大例外。
	规则示例：
正例：
void Sensor_readValue(void);
/* bool is provided by stdbool.h. */
bool Sensor_isReady(void);
反例：
void SensorReadValue(void);
void Sensor_READ_VALUE(void);
函数名中的约定缩写必须统一且服从驼峰首字母规则。
	规则说明：
	函数名称中的缩写必须来自行业或项目词汇表。缩写位于词中时按约定写法，如Sensor_readADC，处于模块部分或动作部分开头时，仍须满足相应首字母规则。词汇表应记录受控拼写，不能把动作部分整体写成大写。
	规则示例：
正例：
Sensor_readADC
Sensor_readCPUStatus
反例：
Sensor_readAdc
Sensor_READADC
返回布尔值的函数必须用判定含义的词语命名。
	规则说明：
	返回布尔值的函数，其动作部分使用is、has、can等判定词，并准确表达返回真时的条件。同时采用ModuleName_actionName形式，动作部分首字母小写，判定词不构成命名规则的例外。
	规则示例：
正例：
#include <stdbool.h>
bool Sensor_isReady(void);
反例：
#include <stdbool.h>
bool Sensor_value(void);
程序版式
行宽与换行
每个源代码行必须不超过80个字符。
	规则说明：
	每行按源文件中实际保存的字符计数，包含缩进和空格，最多80个字符。编辑器显示的行号不属于源文件内容，不计入，超长内容按换行规则拆分。
	规则示例：
无。
超长语句必须在逗号或运算符后换行。
	规则说明：
	超过80字符的语句必须拆行。逗号或连接表达式的运算符保留在前一行末尾，续行按表达式层次缩进。
	规则示例：
正例：
result = firstPart +
    secondPart;
反例：
result = firstPart
    + secondPart;
长表达式必须在低优先级运算符处换行。
	规则说明：
	拆分长表达式时，优先在较外层、较低优先级的运算符之后换行，保持运算符在前一行末尾，同时用括号明确混合运算的组合关系，避免切断紧密结合的子表达式。
	规则示例：
正例：
/*Inside a function;all operands are unsigned int.
*Products and their sum are within the required range.*/
result=(first*scale)+
(second*scale);
反例：
/*The continuation begins with the operator.*/
result=(first*scale)
+(second*scale);
缩进
缩进必须使用空格，禁止使用Tab字符。
	规则说明：
	代码缩进必须由空格组成，不得用Tab替代，也不得混用Tab和空格，避免不同编辑器显示不同的缩进宽度。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
/* A tab character precedes the call. */
	Sensor_run();
每一级缩进必须使用4个空格。
	规则说明：
	同一代码层级必须保持一致的缩进宽度。每增加一级缩进就增加4个空格，不能混用2个、4个等不同宽度。
	规则示例：
无。
最外层代码必须从第1列开始书写。
	规则说明：
	最外层声明和定义从第1列开始，进入代码块后按缩进规则增加缩进。函数体大括号与函数定义行起点对齐。
	规则示例：
正例：
void Demo_run(void)
{
    Demo_step();
}
反例：
void Demo_run(void)
    {
        Demo_step();
    }
进入代码块后，块内语句必须增加一级缩进。
	规则说明：
	大括号之间的语句必须比外层增加一级缩进，离开该代码块后恢复外层缩进。每一级的宽度按SQS_053执行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
Sensor_run();
}
注释必须与所说明的代码保持相同缩进。
	规则说明：
	将注释放在对应代码层级，避免注释对齐到外层而使说明对象不明确。
	规则示例：
正例：
/* Within a control block. */
    /* Update speed. */
    Sensor_updateSpeed();
反例：
/* Within a control block; the comment is misaligned. */
/* Update speed. */
    Sensor_updateSpeed();
同一switch中的case标签必须保持一致缩进。
	规则说明：
	各case标签位于同一视觉层级，避免缩进差异暗示并不存在的包含关系。
	规则示例：
正例：
/* Block scope; state has enum Sensor_State type; both actions return void. */
switch (state)
{
    case SENSOR_READY:
    /* Both states intentionally share the same action. */
    case SENSOR_WAITING:
        Sensor_run();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        case SENSOR_WAITING:
        Sensor_run();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
case中的处理代码必须比标签多缩进一级。
	规则说明：
	分支内的逻辑语句统一缩进到case标签下一层，并在相同层级左对齐，清晰区分标签与处理内容。
	规则示例：
正例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        Sensor_run();
        break;

    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
    Sensor_run();
    break;

    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
大括号版式
右大括号必须独占一行，并与开始该结构的关键字对齐。
	规则说明：
	函数和控制代码块的右大括号单独成行，并与开启该结构的语句起点对齐，类型定义和多行聚合初始化的大括号同样分行，并与声明或定义起点对齐。短聚合初始化可写在同一行，如{0U}。类型结束所需的分号或初始化后的分号可紧接右大括号，不得把块内执行语句与右大括号写在同一行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run(); }
函数体左右大括号必须各占一行，并与函数定义行起点对齐。
	规则说明：
	函数体左大括号写在函数头下一行，右大括号在函数体末尾独占一行。二者与函数定义行的起始缩进对齐，不根据返回类型的长度向右移动到函数名单词所在列。
	规则示例：
正例：
void Sensor_run(void)
{
    Sensor_update();
}
反例：
void Sensor_run(void) {
    Sensor_update(); }
控制结构左大括号必须另起一行，并与控制语句对齐。
	规则说明：
	if、else、for、while、do、switch等控制结构的左大括号写在对应语句的下一行，并与该控制语句处于同一缩进列。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady) {
    Sensor_run();
}
else和do-while中的while必须写在前一代码块右大括号的下一行。
	规则说明：
	if-else结构的else，以及do-while结构的while，必须在前一块结束后另起一行，不能与右大括号写在同一行。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
else
{
    Sensor_wait();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
} else
{
    Sensor_wait();
}
空格使用
二元及三目运算符与同行操作数之间必须各留一个空格。
	规则说明：
	二元运算符以及三目运算符的“?”和“:”与同行操作数之间各留一个空格。按换行规则在运算符之后断行时，不添加行末空格，下一行按续行缩进书写。
	规则示例：
正例：
/* Inside a function; operands and result are int objects.
 * The sum is representable. */
result = first + second;
/* isReady is bool; both alternatives are int. */
result = isReady ? first : second;
反例：
/* Inside a function; operands and result are int objects.
 * The sum is representable. */
result=first+second;
result = isReady?first:second;
一元运算符必须紧邻其操作数。
	规则说明：
	一元运算符与其操作数之间不留空格，sizeof采用括号形式时，括号内侧不留空格。
	规则示例：
正例：
#include <stdbool.h>
/* Inside a function. */
int sampleValue = 0;
int *samplePtr = &sampleValue;
bool isFailed = false;
bool isReady = !isFailed;
反例：
#include <stdbool.h>
/* Inside a function. */
int sampleValue = 0;
int *samplePtr = & sampleValue;
bool isFailed = false;
bool isReady = ! isFailed;
指针声明中的“*”必须紧邻被声明名称。
	规则说明：
	在指针变量或指针参数的声明中，星号紧靠对应的名称，写为int*sample。该规则只规定声明格式，表达式中的解引用与取地址按一元运算符空格规则执行。
	规则示例：
正例：
#include <stddef.h>
/* Inside a function. */
int *samplePtr = NULL;
反例：
#include <stddef.h>
/* Inside a function. */
int* samplePtr = NULL;
成员访问、数组下标及函数名与括号之间必须不得插入空格。
	规则说明：
	成员访问符“.”和“->”紧邻对象及成员名，数组名紧邻“[”，下标括号内侧不留空格，函数声明、定义和调用中的函数名紧邻左括号。逗号不属于本条的无空格符号范围。
	规则示例：
正例：
/* Independent expressions inside a function, not whole statements.
 * sample has an int member value; samplePtr points to that type.
 * samples is a valid int array and index is within its bounds. */
sample.value
samplePtr->value
samples[index]
Sensor_run()
反例：
/* The same independent expressions with incorrect spacing. */
sample . value
samplePtr -> value
samples[ index ]
Sensor_run ()
圆括号内侧必须不得留空格。
	规则说明：
	普通表达式、条件、参数列表以及类型转换的左圆括号后和右圆括号前不插入空格。函数名与左括号的间隔、逗号及分号分别按其专门规则检查。
	规则示例：
正例：
/* isReady is bool; first, second and result are int objects.
 * The sum is representable. */
if (isReady)
{
    result = (first + second);
}
反例：
/* The same types and range preconditions apply. */
if (isReady)
{
    result = (first + second);
}
逗号前必须不得留空格，同一行逗号后留一个空格。
	规则说明：
	用于参数或列表分隔的逗号前不留空格。同一行逗号后还有内容时，必须留一个空格，逗号在行末时不添加尾随空格。
	规则示例：
正例：
/* Inside a function; the visible prototype matches both arguments. */
Sensor_set(mode, value);
反例：
/* The same prototype and argument types apply. */
Sensor_set(mode,value);
分号前必须不得留空格，非行末分号后留一个空格。
	规则说明：
	分号紧邻前面的内容，若同一行后面仍有内容，分号后留一个空格。若分号位于行末，不添加尾随空格。该规则适用于for控制部分等情形。
	规则示例：
正例：
/* Inside a function; index is unsigned int and initialized.
 * SAMPLE_COUNT is an unsigned integer constant below UINT_MAX. */
for (index = 0U; index < SAMPLE_COUNT; index++)
{
    Sensor_processIndex(index);
}
反例：
/* The same loop context and bounds apply. */
for (index = 0U ;index < SAMPLE_COUNT ;index++)
{
    Sensor_processIndex(index);
}
不同逻辑单元之间必须留一个空行，禁止随意插入空行或在文件末尾保留空白行。
	规则说明：
	同一代码块内，不同逻辑单元必须用一个空行分隔，不得插入无意义的空行，文件末尾也不得保留多余空白行，末行的换行符不	等于额外空白行。
	规则示例：
正例：
/* Inside a function; input/result are int; prototypes match. */
input = Sensor_read();

result = Sensor_compute(input);
反例：
/* The same objects and prototypes apply. */
input = Sensor_read();

result = Sensor_compute(input);
相邻case分支之间必须用空行分隔。
	规则说明：
	前一分支的最后一行代码与下一case标签之间插入空白行，使不同处理路径边界清楚。
	规则示例：
正例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        Sensor_run();
        break;

    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
反例：
/* Inside a function; state has enum Sensor_State type.
 * SENSOR_READY and SENSOR_WAITING are distinct enum members. */
switch (state)
{
    case SENSOR_READY:
        Sensor_run();
        break;
    case SENSOR_WAITING:
        Sensor_wait();
        break;

    default:
        Sensor_reportInvalidState();
        break;
}
语句与指令版式
每行必须只写一条语句或定义一个变量。
	规则说明：
	同一行不定义多个变量，也不串写多条独立执行语句。for的三个控制部分及宏的规定完整结构按对应专条书写，不因本条而拆坏语法。
	规则示例：
正例：
/* Inside a function. */
int count = 0;
int index = 0;
反例：
/* Inside a function. */
int count = 0, index = 0;
控制语句与其执行语句必须分行书写。
	规则说明：
	if、for、while、do等控制语句单独成行，受控语句写在后续行中，不紧接条件书写。
	规则示例：
正例：
/* Inside a function; isReady is a bool parameter. */
if (isReady)
{
    Sensor_run();
}
反例：
/* Inside a function; isReady is a bool parameter. */
if (isReady) { Sensor_run(); }
预处理指令必须从第1列开始。
	规则说明：
	#include、#define、#if等预处理指令的#必须位于行首，不能因嵌套条件编译而向右缩进。
	规则示例：
正例：
#ifdef SENSOR_DEBUG
#define SENSOR_TRACE (1U)
#endif
反例：
#ifdef SENSOR_DEBUG
    #define SENSOR_TRACE (1U)
#endif
空语句必须单独占一行，后接注释时必须先留空白字符。
	规则说明：
	表示空语句的分号必须独立成行，可以在其后添加说明注释，紧接分号的第一个字符须为空白。不得把空语句藏在其他代码行末。预处理前的源文件排版也须满足本条。
	规则示例：
正例：
/* Inside a function; isReady is bool. */
if (isReady)
{
    ; /* No recovery is required in the ready state. */
}
else
{
    Sensor_recover();
}
反例：
/* Inside a function; isReady is bool. */
if (isReady)
{
    ;/* No recovery is required in the ready state. */
}
else
{
    Sensor_recover();
}
注释基本要求
建议用清晰的代码表达含义，避免添加重复代码内容的注释。
	规则说明：
	能通过命名、声明或代码结构表达的信息，建议直接在代码中说明。注释用于补充代码无法直接表达的目的、约束和原因，不宜逐句复述实现。
	规则示例：
正例：
/* Allow the sensor to settle before sampling. */
Sensor_waitForSettling();
反例：
/* sampleCount is a bounded unsigned counter. */
sampleCount++; /* Increment sampleCount. */
代码注释必须使用英文。
	规则说明：
	注释中的说明文字采用英文，减少中文字符编码与开发工具不兼容引起的显示或编译问题。
	规则示例：
正例：
/*Read speed.*/
反例：
/*读取转速*/
注释可使用C99块注释或单行注释，必须进制反斜杠续接单行注释。
	规则说明：
	允许配对的“/*...*/”块注释以及“//”单行注释。文件头、函数头、Doxygen和段落注释继续执行对应格式专条，简短说明可使用“//”。不得在“//”注释行末放反斜杠，防止预处理续行吞并下一行代码，需要多行说明时使用块注释或每行单独写“//”。
	规则示例：
无。
注释内部必须避免再次出现“/*”字符序列。
	规则说明：
	项目注释正文不得再次包含“/*”字符序列，注释自身的起始标记不计入。C99块注释不支持嵌套，本项目也限制单行注释正文中的该序列，避免误读。
	规则示例：
正例：
/*Explain the parameter without nesting comments.*/
反例：
/*Outer description/*Nested description*/
普通代码段说明注释必须放在段前，起始标记后留一个空格。
	规则说明：
	普通代码段的目的、约束或原因说明放在该段之前，紧邻对应代码，并与其保持相同缩进。块注释的“/*”之后及续行“*”之后，正文前留一个空格。Doxygen文件头、函数头和定义文档按专用模板执行。
	规则示例：
正例：
/* Validate the complete frame before decoding it. */
Frame_validate();
反例：
/*Validate the complete frame before decoding it. */
Frame_validate();
说明性注释与对应代码之间必须不留空行。
	规则说明：
	注释应紧邻被说明的代码，防止空行使读者误判注释的适用对象。
	规则示例：
正例：
/*Update speed.*/
Sensor_updateSpeed();
反例：
/*Update speed.*/
Sensor_updateSpeed();
单行代码说明必须在起始标记后留一个空格。
	规则说明：
	普通单行代码说明采用“/*...*/”或“//”，完整起始标记与正文之间留一个空格。在不超过80字符且不影响阅读时置于行末，否则紧邻放在代码上方。“//”不得反斜杠续行，Doxygen文档按专用模板执行。
	规则示例：
正例：
sampleCount++; // Count the accepted sample.
反例：
sampleCount++; //Count the accepted sample.
建议仅在有助识别逻辑边界时添加结束说明。
	规则说明：
	代码结构较难识别时，建议在结束处说明所结束的业务阶段或约束，也可通过拆分函数、降低嵌套及清晰命名改善结构。不按代码段长短或嵌套达到3层机械要求结束注释，不重复显然可见的括号信息。添加说明时仍须满足大括号、else和do-while的排版要求。
	规则示例：
无。
不再需要的代码必须删除，禁止通过注释保留历史代码。
	规则说明：
	不得将整段代码注释掉后继续留在源文件中。代码不再需要时必须移除，不能以保存历史为由保留注释掉的旧实现。
	规则示例：
无。
临时停用代码必须用#if 0并说明原因，交付前清理。
	规则说明：
	开发过程中确需暂时排除代码时，使用#if 0与#endif包围，并说明原因和恢复或删除条件，不用块注释屏蔽代码。永久废弃代码直接删除。交付前应删除无需求支持的停用实现，因明确配置需求保留的条件编译须可追溯并纳入配置验证。
	规则示例：
正例：
#if 0
/* Temporarily disabled during interface review.
 * Restore or remove before release. */
Sensor_trace();
#endif
反例：
/* Old implementation kept only as history:
Sensor_trace();
*/
需求追溯
代码必须通过LLR或SDD标识符追溯到低级需求。
	规则说明：
	以函数为主要代码追溯单位，在函数头记录对应的有效LLR标识符，通过SDD间接追溯时，须有可查的SDD到LLR关联。函数内部职责不同的代码块可补充标识。手写代码、驱动和BOOT均在适用范围内，不得虚构需求编号，也不得把没有映射的SDD名称当作已经追溯。无法建立关联的代码应先评估其职责和保留依据。
	规则示例：
无。
需求追溯标识必须写入函数头注释的TRACE字段。
	规则说明：
	在函数头部统一记录所实现的LLR或SDD标识符，一个函数关联多条需求时，用逗号分隔各标识符。
	规则示例：
正例：
示例中的 LLR-EXAMPLE-001 仅演示字段格式，不是项目真实需求编号。
/**
 * @brief Update the sensor state.
 * PARAMETERS: none.
 * RETURNS: none (void).
 * @pre Sensor initialization has completed.
 * @post State reflects the validated input.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: input has been validated.
 * TRACE: LLR-EXAMPLE-001
 * DESIGN NOTES: none.
 */
void Sensor_update(void);
反例：
无。
文件头与修订记录
每个.c和.h文件必须有说明用途及基本信息的文件头。
	规则说明：
	文件开头必须记录文件名、用途、真实权利人及适用版权声明、作者、创建日期、创建和最后编辑年份，以及变更历史。变更历史包含评审、缺陷修复、功能调整的作者、日期和目的，随代码同步更新。第三方文件已有合法版权声明须按实际来源保留。
	规则示例：
无。
含TI代码的文件必须按其许可保留原有版权信息理。
	规则说明：
	仅当文件包含Texas Instruments提供或授权的代码时，按相应许可保留其版权、许可和免责声明，不擅自改写权利人。自主开发且不含TI代码的文件使用本项目真实版权信息。本条不要求给所有文件新增TI版权。
	规则示例：
无。
数据类型与宏注释
宏、typedef和结构体必须使用Doxygen格式编写充分的说明。
	规则说明：
	所有宏、类型别名和结构体都必须配有Doxygen注释，说明其用途及理解该定义所需的信息，使生成的文档能够解释这些定义。
	规则示例：
正例：
/** @brief Number of temperature samples. */
#define SAMPLE_COUNT (8U)
反例：
/*Number of temperature samples.*/
#define SAMPLE_COUNT(8U)
数据结构定义前必须说明用途和使用场景并按需补充用法。
	规则说明：
	在数据结构定义前说明其表示的内容、使用位置及设计原因。可按需补充创建、访问、传递和生命周期方面的推荐用法。使用项目规定的Doxygen形式，文档格式和生成要求单独执行。
	规则示例：
正例：
/**
 * Motor position and direction.
 * Used by the control module to keep state together.
 * Initialize before the first control cycle.
 */
struct Motor_State
{
    int position;
    int direction;
};
反例：
struct Motor_State
{
    int position;
    int direction;
};
枚举定义之前必须有注释，说明枚举用途及各成员含义。
	规则说明：
	枚举头注释必须说明该枚举表示什么，并清楚定义每个枚举成员的含义，不能只列出成员名称而不解释。
	规则示例：
正例：
/** @brief Sensor operating mode. */
enum Sensor_Mode
{
    SENSOR_MODE_IDLE, /**< Waiting for a start request. */
    SENSOR_MODE_RUN /**< Processing accepted samples. */
};
反例：
enum Sensor_Mode
{
    SENSOR_MODE_IDLE,
    SENSOR_MODE_RUN
};
全局变量必须有说明其功能的清晰注释。
	规则说明：
	注释应解释全局数据的用途，必要时补充单位、取值范围或状态含义，使调用方正确使用。
	规则示例：
正例：
/** @brief Engine speed in revolutions per minute. */
unsigned int Engine_speedRpm = 0U;
反例：
unsigned int Engine_speedRpm = 0U;
函数头注释
每个函数必须有说明接口、调用条件和追溯信息的函数头。
	规则说明：
	函数头说明名称、用途和假设、使用的全局数据、每个参数的输入输出含义、返回类型和所有可能的结果或错误状态、前置条件、后置条件及相关函数。TRACE字段记录关联需求，必要时写DESIGN NOTES。无相关内容的字段注明无。
	规则示例：
正例：
/**
 * @brief Read sensor speed and return status.
 * @param[out] speed Valid output buffer.
 * @return SENSOR_OK or SENSOR_ERROR.
 * @pre Sensor initialized; speed is not NULL.
 * @post Output valid only on success.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: configured channel is available.
 * TRACE: LLR-123
 * DESIGN NOTES: none.
 * @see Sensor_init
 */
反例：
/* Read speed. */
/* No parameter, status, conditions or TRACE details. */
函数头注释必须使用Doxygen格式。
	规则说明：
	函数头必须使用Doxygen可识别的注释块和标记，便于从源码生成函数接口文档。用途、参数和返回值等内容按对应规则填写。
	规则示例：
正例：
示例 TRACE 标识符仅演示格式。
/**
 * @brief Start sampling after initialization.
 * PARAMETERS: none.
 * RETURNS: none (void).
 * @pre Sensor initialization has completed.
 * @post Sampling is enabled.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: sampling hardware is available.
 * TRACE: LLR-EXAMPLE-001
 * DESIGN NOTES: none.
 */
void Sensor_start(void);
反例：
/*
 * @brief Start sampling after initialization.
 * PARAMETERS: none.
 * RETURNS: none (void).
 * @pre Sensor initialization has completed.
 * @post Sampling is enabled.
 * GLOBAL DATA: Sensor_state
 * ASSUMPTIONS: sampling hardware is available.
 * TRACE: LLR-EXAMPLE-001
 * DESIGN NOTES: none.
 */
void Sensor_start(void);
Doxygen格式与文档生成
对外接口、宏、类型和全局数据必须有Doxygen文档，并生成PDF与HTML。
	规则说明：
	使用Doxygen说明对外接口、项目宏、类型定义和全局数据，函数头、枚举成员含义及其他专门文档要求仍同时执行。普通局部变量不机械要求Doxygen，仅在名称和上下文不能充分解释时补充说明。采用经确认的文档工具及配置，生成并检查PDF和HTML两种文档，确认内容对应当前代码。具体工具版本只记录在配置资料中。
	规则示例：
无。
预处理与头文件包含
头文件包含与保护
C源文件必须单独编译，禁止使用#include包含.c文件。
	规则说明：
	不得用#include包含.c文件。.c文件必须编译为目标模块，再参与程序链接，不能把其实现直接展开到另一个文件中。
	规则示例：
正例：
#include "sensorInput.h"
/* sensorInput.c is compiled separately and then linked. */
反例：
#include "sensorInput.c"
#include的文件参数必须形成尖括号或双引号包围的文件名。
	规则说明：
	包含指令必须形成<filename>或"filename"形式。
	规则示例：
正例：
#define DEMO_HEADER "demo.h"
#include DEMO_HEADER
反例：
#include demo.h
建议采用简单、可移植的头文件名称。
	规则说明：
	建议采用清晰的字母、数字及正常路径分隔形式并满足项目文件命名规则。C99头文件名中禁止出现单引号、反斜杠、“//”或“/*”，尖括号形式内还禁止双引号，因为这些写法具有未定义行为。路径通过包含目录配置和相对引用处理，不沿用旧规范的反斜杠例外。
	规则示例：
正例：
#include"sensorState.h"
反例：
#include"sensor'state.h"
#include必须使用相对名称，不得写绝对路径。
	规则说明：
	头文件位置通过工程包含目录配置和相对引用确定，避免绑定某台机器的盘符或目录。
	规则示例：
正例：
#include"sensorInput.h"
反例：
#include"C:/project/sensorInput.h"
非标准库头文件必须使用双引号包含。
	规则说明：
	项目自有或其他非标准库头文件使用#include"filename.h"。按经确认的目标实现和工程包含路径核对实际搜索结果，不把双引号搜索顺序写成所有编译器固定采用某个目录。
	规则示例：
正例：
#include"sensorInput.h"
反例：
#include<sensorInput.h>
#include必须置于普通C声明和执行代码之前。
	规则说明：
	#include之前只允许注释或其他预处理指令，不得先写普通变量声明、函数声明、定义或执行代码。包含保护可以在#include之前，将所需头文件集中在文件的包含区段。
	规则示例：
正例：
/* Module implementation. */
#include "sensorInput.h"

static int Sensor_sampleCount = 0;
反例：
static int Sensor_sampleCount = 0;
#include "sensorInput.h"
有对外接口的模块实现必须包含自身接口头文件。
	规则说明：
	有对外接口的模块源文件包含所属接口头文件，使声明与定义共同接受编译检查。没有对外接口的源文件不要求建立空头文件，私有函数在.c文件中提供原型。语言、启动或固定回调接口按受控接口规定的位置和形式声明，不随意改名或改签名。
	规则示例：
正例：
/* sensorState.c includes its owned interface declarations. */
#include "sensorState.h"
反例：
无。
头文件必须使用唯一宏的条件编译保护防止重复包含。
	规则说明：
	每个头文件采用#ifndef、#define和#endif完整包围需保护的内容，使同一翻译单元多次包含时只展开一次，保护宏在项目中唯一并遵守宏命名规则。采用C99同样支持的标准条件编译指令，不以#pragma once替代这一统一形式。
	规则示例：
正例：
#ifndef SENSOR_INPUT_H
#define SENSOR_INPUT_H
extern void Sensor_run(void);
#endif
反例：
/* Header without an inclusion guard */
typedef unsigned int Sensor_Count_t;
宏定义与展开
每项#pragma用法必须记录并说明其含义和影响。
	规则说明：
	必须记录采用的#pragma指令、用途、具体行为及对程序的影响，证明已理解这些编译器相关设置。不能只保留指令而没有说明。
	规则示例：
无。
项目自定义宏必须展开为完整允许形式，表达式整体必须配对加括号。
	规则说明：
	项目自定义宏在展开后必须构成完整的C语法单元，不得只拼出零散片段（例如宏体只给出左大括号、只给出半个运算符或半个函数名）。可用于表达式位置的宏，其替换列表限于下列形式：常量、字符串字面量、整体用括号包围的表达式、带大括号的初始化器、类型限定符、存储类说明符，以及do-while(0)结构。仅用于#ifdef、#ifndef或defined存在性检查的保护宏和配置宏，可采用空的替换列表。此类空宏只能出现在上述存在性检查中，不得作为数值表达式使用。
	规则示例：
正例：
#define SAMPLE_LIMIT(10U)
/*bool is supplied by<stdbool.h>.*/
反例：
#define BEGIN_BLOCK{
宏定义必须保持稳定，禁止使用#undef。
	规则说明：
	不得通过#undef取消已有宏定义。需要区分配置或名称用途时，应调整宏设计，避免同一位置之前和之后含义不同。
	规则示例：
正例：
#define INPUT_LIMIT 10U
#define OUTPUT_LIMIT 20U
反例：
#define LIMIT 10U
#undef LIMIT
#define必须放在代码块之外。
	规则说明：
	#define放在函数体等C代码块之外，避免宏的实际预处理影响范围与外观不符。
	规则示例：
正例：
#define LIMIT 10U

void Demo_run(void)
{
    Demo_step();
}
反例：
void Demo_run(void)
{
#define LIMIT 10U
    Demo_step();
}
函数式宏与参数
建议优先使用函数代替函数式宏。
	规则说明：
	实现同类功能时，建议优先使用有原型的普通函数或符合规则SQS_004的static inline函数，以获得参数类型检查和单次实参求值。不得假定inline一定展开，是否满足时间和空间约束按目标构建结果验证。
	规则示例：
正例：
static inline unsigned int Sensor_getZero(void);
static inline unsigned int Sensor_getZero(void)
{
    return 0U;
}
反例：
无。
宏定义中每次使用参数必须加括号，作为“#”或“##”操作数时除外。
	规则说明：
	宏替换列表中每次引用参数都用括号保护，直接用于“#”字符串化或“##”记号拼接的参数除外。括号不保证单次求值，也不建立求值顺序。
	规则示例：
正例：
/* Arguments are unsigned integers; the sum is representable. */
#define SAMPLE_SUM(left, right) ((left) + (right))
反例：
#define SAMPLE_SUM(left, right) (left + right)
函数式宏调用必须完整提供非空实参，零形参宏除外。
	规则说明：
	项目函数式宏有形参时，调用须按定义提供全部实参，且每个实参均非空。零形参宏可以正常写为NAME()。C99允许空实参，本条是为减少空替换和边界歧义采用的项目限制，不得将所有空实参诊断为C99语法错误。
	规则示例：
正例：
#define SAMPLE_IDENTITY(value) (value)
/* Inside a function; result and sampleCount have matching types. */
result = SAMPLE_IDENTITY(sampleCount);
反例：
#define SAMPLE_IDENTITY(value) (value)
/* A required argument is empty. */
result = SAMPLE_IDENTITY();
函数式宏的实参必须不含类似预处理指令的标记序列。
	规则说明：
	不得在函数式宏的实参内部嵌入#if等预处理指令，避免产生不可移植的解释。条件编译结构完整放在宏调用之外。
	规则示例：
正例：
#define SENSOR_FEATURE (1U)
#define SAMPLE_IDENTITY(value) (value)
/* Inside a function; result is unsigned int. */
#if SENSOR_FEATURE
result = SAMPLE_IDENTITY(1U);
#else
result = SAMPLE_IDENTITY(0U);
#endif
反例：
#define SENSOR_FEATURE (1U)
#define SAMPLE_IDENTITY(value) (value)
/* Inside a function; result is unsigned int. */
result = SAMPLE_IDENTITY(
#if SENSOR_FEATURE
    1U
#else
    0U
#endif
);
项目自定义函数式宏必须不得使用可变参数列表。
	规则说明：
	项目自定义函数式宏使用固定参数列表，不通过“...”和“__VA_ARGS__”创建可变参数宏。C99语法允许变参宏，本项目为便于接口检查而采用此限制。
	规则示例：
正例：
#define SENSOR_IS_ZERO(value) (0U == (value))
反例：
#define SENSOR_LOG(...) Sensor_log(__VA_ARGS__)
宏运算符
建议避免使用“#”和“##”预处理运算符。
	规则说明：
	建议避免宏中的字符串化和记号拼接，使源码可直接显示生成的标记和含义。优先使用明确字符串、标识符或普通接口替代。
	规则示例：
正例：
#define SENSOR_NAME"sensor"
反例：
#define SENSOR_NAME(x)#x
单个宏定义中的“#”和“##”运算符必须合计至多出现一次。
	规则说明：
	宏替换列表中的“#”和“##”合计至多出现一次，可以为零，#define指令起始的#不计入。
	规则示例：
正例：
#define SENSOR_TEXT "sensor"
反例：
#define SENSOR_JOIN3(left, mid, right) left ## mid ## right
条件编译
预处理指令即使位于被排除的区域中也必须语法有效。
	规则说明：
	即使条件编译排除某区域，项目仍要求其中预处理指令形式有效，尤其须核对#else、#elif和#endif。不得因为某工具忽略了错误指令就判定符合本条。
	规则示例：
正例：
#if 0
Demo_first();
#else
Demo_second();
#endif
反例：
#if 0
Demo_first();
#else1
Demo_second();
#endif
一组条件编译指令必须在同一文件中配对闭合。
	规则说明：
	同一组#if、#ifdef或#ifndef及其#elif、#else、#endif必须在同一文件配对闭合。被包含文件可以拥有自己的独立完整条件编译组，不得跨文件分拆同一组。
	规则示例：
无。
预处理指令中的宏标识符必须先定义后使用，存在性检查除外。
	规则说明：
	#if、#elif等指令中作数值使用的宏标识符须先定义，不得让拼写错误或遗漏定义被默认当成0。#ifdef、#ifndef和defined的操作数属于存在性检查，不要求被检查名称预先定义。
	规则示例：
正例：
#define SENSOR_FEATURE (1U)
/* Inside a function. */
#if SENSOR_FEATURE
Sensor_run();
#endif
反例：
/* SENSOR_FEATURE has never been defined. */
#if SENSOR_FEATURE
Sensor_run();
#endif
defined必须采用defined标识符或defined(标识符)形式。
	规则说明：
	defined的操作数必须是单个标识符，只采用defined NAME或defined(NAME)两种形式。不得将其他表达式作为操作数，也不得通过宏展开生成defined后参与#if或#elif求值。
	规则示例：
正例：
/* Inside a function. */
#if defined(SENSOR_FEATURE)
Sensor_run();
#endif
反例：
/* The operand is an expression instead of one identifier. */
#if defined(SENSOR_FEATURE > 0)
Sensor_run();
#endif
数据类型与类型转换
基本类型选择
建议优先使用stdint.h类型或经验证的位宽和符号性别名。
	规则说明：
	C99数值类型优先采用stdint.h提供且目标实现支持的类型。精确位宽intN_t/uintN_t仅在满足标准条件时存在，不得假定所有平台都有。需要最小位宽或快速类型时按范围选择int_leastN_t/ uint_leastN_t或int_fastN_t/ uint_fastN_t，并核对实际宽度。项目自定义封装遵守模块前缀及_t命名，标准类型名保持标准拼写。
	规则示例：
正例：
#include<stdint.h>
uint_least16_t sampleCount=0U;
建议浮点实现符合明确的浮点标准。
	规则说明：
	建议采用符合已定义标准的浮点实现，并记录格式、范围、有效精度、舍入方式及异常处理行为。结合float.h、实现文档和目标验证核对，不能仅凭float或double的名称推定表示形式。
	规则示例：
无。
普通char必须仅用于存储和使用字符值。
	规则说明：
	没有显式signed或unsigned的char用于字符语义，不得用于普通数值运算，避免其符号属性随实现变化。
	规则示例：
正例：
char letter='A';
反例：
char delta=-1;
signed char和unsigned char必须仅用于存储和使用数值。
	规则说明：
	这两种类型用于小整数、字节数值等数值语义。文本字符应使用普通char，不得混淆字符与数值用途。
	规则示例：
正例：
unsigned char checksum=0U;
反例：
unsigned char letter='A';
状态枚举必须保留对应类型，数值常量枚举按数值用途检查。
	规则说明：
	表示状态或类别的枚举值由对应enum类型的对象承载，保留状态集合的含义。仅用于编译期容量、索引界限等数值的枚举常量，可作为数组界限或参加数值运算，但须满足整数常量表达式、类型和范围要求，不可因此把状态枚举随意当普通整数。两种用途均须有具名enum定义和用途说明。
	规则示例：
正例：
/** @brief Operating states; IDLE is stopped, RUN is active. */
enum Sensor_State
{
    SENSOR_IDLE = 0,
    SENSOR_RUN
};

/** @brief Numeric element capacity, not an operating state. */
enum Sensor_Capacity
{
    SENSOR_CAPACITY = 16
};

/* Block scope. */
enum Sensor_State state = SENSOR_IDLE;
int samples[SENSOR_CAPACITY] = {0};
反例：
/* SENSOR_RUN is a state member of enum Sensor_State. */
int state = SENSOR_RUN;
数值类型转换
特殊情况下使用强制类型转换必须注明原因。
	规则说明：
	在转换处解释为何无法避免转换，以及相应的取值范围或精度条件，不能只写“类型转换”等重复代码的注释。
	规则示例：
正例：
/*value is a finite double;its integral part is within int range.*/
/*Truncate toward zero as required by the validated interface.*/
int count=(int)value;
反例：
/*value is double;no range or rounding rationale is provided.*/
int count=(int)value;
必须删除没有实质作用的类型转换。
	规则说明：
	只在确需改变类型语义或满足接口时使用转换，不保留把对象转回自身类型等冗余写法。
	规则示例：
正例：
/*value and result are int;value already holds valid data.*/
result=value;
反例：
/*value and result are int;no interface conversion is needed.*/
result=(int)value;
整数赋值必须处于目标类型范围内，包括无符号下界。
	规则说明：
	数值赋给整数对象前，保证它处于目标类型的可表示范围。转为无符号数时排除负的数值，不把回绕后的结果当作合法业务值。
	规则示例：
正例：
/* Block scope; value is int; result is unsigned int. */
if (0 <= value)
{
    result = (unsigned int)value;
}
反例：
/* Block scope; a negative numeric value is wrapped to unsigned. */
int value = -1;
unsigned int result = (unsigned int)value;
整数隐式转换必须遵守基础类型、符号性及常量范围要求。
	规则说明：
	本表“基础类型”指MISRA-C:2004的underlying type分析模型，不是C99实际求值类型：忽略整数提升，再按操作数类型、类型秩、符号性及目标范围分析运算类型。该模型不改变实际C99运算，模型范围和实际求值有效性都须满足。整型常量表达式实际为int或unsigned int时，按其值选能表示该值的最小普通同符号整数类型（不含bool/ _Bool），其他整型常量保持实际类型，字符常量按普通char处理。类型宽度和范围取经确认的目标实现，不照搬8/16/32位表，C99的long long纳入相同分析。
	类型转换条文中的“复杂表达式”指不是常量表达式、左值对象或单独函数返回值的表达式，例如变量加法、取反、移位属于复杂表达式，数组元素、解引用对象和单独函数调用结果本身不属于。括号不会改变这种分类，不能按运算符数量或阅读难度判定。
	不同基础类型的普通整数表达式，仅允许非复杂、非函数实参、非返回表达式隐式扩宽到相同符号性的类型，同一基础类型直接赋值不属于类型变化。整型常量用于赋值、初始化、常量实参或常量返回表达式时，须满足目标符号性和可表示范围，不得靠转换回绕制造有效值。字符常量可初始化普通char。比较或逻辑运算的真假结果以及标准true、false可用于bool初始化、赋值、bool形参及bool返回值，普通数值转成布尔状态须显式比较。需要扩宽运算时先转换操作数，不把结果对象的类型当作运算类型。
	规则示例：
正例：
/* Inside a function; target ranges have been checked. */
unsigned short sampleCount = 1U;
unsigned long wideCount = sampleCount;
/* stdbool.h is included. */
bool isReady = false;
char separator = ',';
反例：
/* left and right are int; their product may overflow int. */
long long wideResult = left * right;
浮点隐式转换必须限于扩宽，复杂表达式、函数实参和返回表达式必须保持类型不变。
	规则说明：
	“复杂表达式”使用规则SQS_128的定义。不同浮点类型间仅允许非复杂、非函数实参、非返回表达式隐式扩宽，不得隐式变窄或转为整数。扩宽须核对目标类型的实际范围和精度，不能只看类型名或 sizeof，同一类型直接赋值不属于类型变化。需要更高精度运算时在运算前转换操作数。
	规则示例：
正例：
/* Block scope; narrowValue is float; wideValue is long double.
 * The verified target provides wider range and precision for long double. */
wideValue = narrowValue;
反例：
/* Block scope; firstValue and secondValue are float.
 * wideValue is the verified wider long double type. */
wideValue = firstValue + secondValue;
复杂整数表达式的强制转换必须保持符号性，目标类型不得更宽。
	规则说明：
	对复杂整数表达式的整体结果强制转换时，目标类型须保持符号性，且不得比表达式的基础类型更宽。基础类型和复杂表达式按规则SQS_128分析，需要宽类型运算时先转换操作数，并验证实际求值及目标范围。
	规则示例：
正例：
/* Block scope; firstValue and secondValue are unsigned short.
 * result is unsigned long; the target and sum ranges are verified. */
result = (unsigned long)firstValue +
    (unsigned long)secondValue;
反例：
/* Same types; the widening occurs after the addition. */
result = (unsigned long)(firstValue + secondValue);
复杂浮点表达式的强制转换必须以同宽或更窄的浮点类型为目标。
	规则说明：
	不得把复杂浮点表达式的整体结果强制转换到更宽的浮点类型或整数类型，允许的同宽或变窄转换还须满足目标范围要求。需要更高精度计算时先转换操作数，不用结果转换掩盖已经发生的舍入或范围问题。
	规则示例：
正例：
/* Block scope; firstValue and secondValue are float.
 * result is long double; its wider range and precision are verified. */
result = (long double)firstValue +
    (long double)secondValue;
反例：
/* Same types; the sum is evaluated before the conversion. */
result = (long double)(firstValue + secondValue);
有符号数与无符号数必须避免直接比较。
	规则说明：
	先处理负值并统一到能正确表示双方取值的类型，再进行比较，防止通常算术转换改变数值意义。
	规则示例：
正例：
/* Block scope; value is int; limit is unsigned int; action is void. */
if ((0 <= value) && ((unsigned int)value < limit))
{
    Sensor_run();
}
反例：
/* value is int and may be negative; limit is unsigned int. */
if (value < limit)
{
    Sensor_run();
}
浮点转整数必须显式转换，并明确舍入方式和范围。
	规则说明：
	浮点值转为整数前，先明确业务所需的截断或舍入策略，并确认处理后的值在目标整数范围内，存在非有限值可能时应先排除。使用显式转换表示最终取整，不能无条件套用加 0.5 等只适合部分输入的方法。
	规则示例：
正例：
/* value is finite double; its truncated value fits int.
 * The interface requires truncation toward zero. */
int count = (int)value;
反例：
/* Block scope; value is double and may be out of int range. */
int count = value;
整型变量必须避免接收浮点常量。
	规则说明：
	固定的整数值使用整型常量表示，不把带小数部分或浮点类型的常量赋给整数造成截断或含义混淆。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int count = 0;
反例：
/* Block scope; software-owned local object. */
int count = 0.5F;
double转float必须显式转换，并确认范围和精度可接受。
	规则说明：
	在确定源值处于float可表示范围、精度损失满足算法要求后，使用显式转换进行缩窄。无法证明安全时保留double或调整算法。显式转换不能替代范围和误差验证。
	规则示例：
正例：
/* Block scope; sourceValue is double; its value fits float.
 * The validated error budget accepts the loss of precision. */
float result = (float)sourceValue;
反例：
/* Block scope; sourceValue is double. */
float result = sourceValue;
长整型转短整型必须显式转换，并确认目标范围。
	规则说明：
	缩窄整数前验证源值处于目标类型范围，再使用显式转换表明意图。涉及符号变化时还须处理负值及上界，不以低位截取替代数值转换。
	规则示例：
正例：
#include <limits.h>
/* Block scope; value is long; result is short. */
if ((SHRT_MIN <= value) && (value <= SHRT_MAX))
{
    result = (short)value;
}
反例：
/* Block scope; value is long and may exceed short range. */
short result = (short)value;
指针类型转换
指针赋值和访问必须保持类型兼容及必要限定。
	规则说明：
	普通指针赋值保持所指类型兼容，并保留必要的const、volatile限定。按C99允许的对象指针与void指针转换、合法增加限定和NULL赋值，不能把“类型一致”解释为禁止这些合法组合。不得通过不兼容指针类型访问对象。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
const int *readPtr = samplePtr;
反例：
/* Block scope; software-owned local object. */
int value = 0;
float *samplePtr = &value;
确需且允许的地址转换必须显式写出目标类型。
	规则说明：
	只有在其他类型规则允许该类型组合、且已确认必要性及平台表示后，才可进行地址转换，并显式写出目标类型。不得把显式转换当作放行对象指针/函数指针/浮点等被禁止组合的依据。转换前确认位宽、对齐和有效地址范围。
	规则示例：
正例：
/* registerAddress is uintptr_t; all mapping checks are recorded.
 * Width, alignment, address and register access are verified. */
volatile unsigned int *registerPtr =
    (volatile unsigned int *)registerAddress;
反例：
/* Block scope; registerAddress is an integer address. */
volatile unsigned int *registerPtr = registerAddress;
对象指针的转换必须限于整数、对象指针或void指针类别。
	规则说明：
	对象指针不得与函数指针、浮点类型等其他类别互相转换。整数、对象指针和void指针属于本条可考虑的类别，但仍须满足其他转换、对齐、类型、生命周期及范围规则。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
void *objectPtr = samplePtr;
反例：
/* Block scope; Sensor_Handler_t is a compatible function pointer type. */
int value = 0;
Sensor_Handler_t handler = (Sensor_Handler_t)&value;
函数指针必须避免与整数类型之外的其他类型互相转换。
	规则说明：
	不得把函数指针转换为对象指针、void指针或不同类型的函数指针，也不得反向转换。按规定使用NULL及兼容函数指针赋值不属于禁用转换。
	规则示例：
正例：
/* Block scope; callback and handler have the same Sensor_Handler_t type. */
callback = handler;
反例：
/* Block scope; handler has Sensor_Handler_t function pointer type. */
void *objectPtr = (void *)handler;
建议避免指针与整数之间的强制转换。
	规则说明：
	指针和整数的位宽、表示方式及可表示范围可能不同建议让地址保持指针类型，避免转换造成信息丢失或生成无效地址。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
反例：
/* Block scope; value is an ordinary software value, not an address. */
int value = 1;
int *samplePtr = (int *)value;
建议避免在不同对象指针类型之间强制转换。
	规则说明：
	将一种对象的指针强制转成另一种对象指针，可能破坏对齐和类型访问约束建议按真实对象类型访问，不靠强制转换绕过类型检查。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int value = 0;
int *samplePtr = &value;
反例：
/* Block scope; software-owned local object. */
int value = 0;
float *samplePtr = (float *)&value;
float result = *samplePtr;
指针强制转换必须保留所指类型的const和volatile限定。
	规则说明：
	不得通过强制转换移除被指向类型的const或volatile。接口声明的只读属性或访问语义不能靠类型转换绕过。
	规则示例：
正例：
/* Block scope; software-owned local object. */
const int configValue = 0;
const int *configPtr = &configValue;
反例：
/* Block scope; software-owned local object. */
const int configValue = 0;
int *configPtr = (int *)&configValue;
常量、字符与字面量
符号常量使用
建议以宏或const对象表达固定数值。
	规则说明：
	为常数赋予有意义的名称，集中维护其用途与取值。需要整型常量表达式的场合应选择语言允许的形式。
	规则示例：
正例：
#define SENSOR_RETRY_COUNT (3U)
/* Block scope; Sensor_retry accepts unsigned int and returns void. */
Sensor_retry(SENSOR_RETRY_COUNT);
反例：
/* Block scope; Sensor_retry accepts a retry count. */
Sensor_retry(3U);
业务数值必须使用命名常量，结构性字面量可直接表达。
	规则说明：
	表示业务阈值、单位换算、硬件配置和容量的数值，必须用有意义的宏、枚举常量或const对象命名。按C99使用场景选择合法形式，普通const整数对象仍不是整型常量表达式，不能代替固定数组边界或case标签所需的常量。0/1等明确结构性值、单步增量以及命名常量定义中的字面量可直接出现。
	规则示例：
正例：
/** @brief Maximum number of sample elements. */
enum Sensor_Capacity
{
    SENSOR_CAPACITY = 16
};

/* Block scope. */
int samples[SENSOR_CAPACITY] = {0};
反例：
/* Block scope; software-owned local object. */
int samples[16] = {0};
数值常量
整型零值必须用0表示，不得使用NULL。
	规则说明：
	NULL只表达空指针，普通计数或数值初始化使用整型零，避免混淆对象类型。
	规则示例：
正例：
/* Block scope; software-owned local object. */
int count = 0;
反例：
#include <stddef.h>

/* Block scope; count is a numeric value. */
int count = NULL;
数值字面量表示
建议为数值常量写明符合用途的类型后缀。
	规则说明：
	按运算和接口需要选择U、L、LL、UL、ULL、F等后缀，减少默认类型与隐式转换歧义。C99支持long long，L不等同于固定64位。目标范围应结合limits.h或stdint.h核实。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned long long count = 1ULL;
反例：
/* Block scope; software-owned local object. */
unsigned long long count = 1;
数值常量的类型后缀必须大写。
	规则说明：
	数值常量采用U、L、LL、UL、ULL、F等大写后缀，避免小写l与数字1混淆。C99的长长整型后缀写LL，不使用大小写混合的lL或Ll。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned long long count = 1ULL;
反例：
/* Block scope; software-owned local object. */
unsigned long long count = 1ull;
无符号整数常量必须明确无符号后缀和所需范围。
	规则说明：
	无符号整数常量必须使用U后缀，按范围需要组合UL或ULL。不能仅根据数值大小让平台决定常量符号性。使用标准常量构造宏时须核对展开后的实际类型、符号性和后缀，不只凭宏名判断结果类型。
	规则示例：
正例：
#define SENSOR_MASK (0xAFU)
反例：
#define SENSOR_MASK (0xAF)
必须禁止八进制整数常量和除\0外的八进制转义。
	规则说明：
	整数常量不得使用八进制写法，仅允许用0表示数值零，并可带符合本规范的类型后缀。字符常量和字符串中的八进制转义仅允许\0表示空字符，禁止\00、\012等其他八进制转义。若空字符后须紧跟数字0—7，应分开书写相邻字符串字面量，避免组成其他八进制转义。十六进制写法和其他C99标准转义按对应规则执行。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned int count = 0U;
char emptyText[sizeof("\0")] = "\0";
char combinedText[sizeof("\0" "7")] = "\0" "7";
反例：
/* Block scope; software-owned local object. */
unsigned int count = 012U;
char newlineText[sizeof("\012")] = "\012";
char combinedText[sizeof("\07")] = "\07";
十六进制字面量前缀必须写为小写0x。
	规则说明：
	十六进制整数和十六进制浮点常量的前缀统一使用0x，不使用0X。ISO C99没有0b/0B二进制整数常量，未获单独扩展批准时不得使用。
	规则示例：
正例：
#define SENSOR_MASK (0xAFU)
反例：
#define SENSOR_MASK (0XAFU)
十六进制数值部分的字母必须大写。
	规则说明：
	十六进制常量中表示10至15的数字采用A至F，与小写0x前缀配合使用。
	规则示例：
正例：
#define SENSOR_MASK (0xAFU)
反例：
#define SENSOR_MASK (0xafU)
浮点指数标记必须小写，十进制用e，十六进制用p。
	规则说明：
	十进制浮点常量需要指数时使用小写e，C99十六进制浮点常量必须具有二进制指数，使用小写p。不得用e替代十六进制浮点的指数标记。
	规则示例：
正例：
#define SENSOR_SCALE (1.0e-3F)
#define SENSOR_GAIN (0x1.AFp+2F)
反例：
#define SENSOR_SCALE (1.0E-3F)
#define SENSOR_GAIN (0x1.AFe+2F)
字符与源代码字符序列
转义序列必须采用ISO C标准定义的形式。
	规则说明：
	字符常量和字符串中的转义写法必须符合ISO C，不能使用编译器私有的转义序列。
	规则示例：
正例：
/* Block scope; software-owned local object. */
char newline = '\n';
反例：
/* Block scope; software-owned local object. */
char escapeCharacter = '\e';
代码必须避免使用三字符序列。
	规则说明：
	禁止使用会在翻译阶段替换为其他字符的三字符序列，例如“??”“=”。需要对应符号时直接写标准符号，避免源文件外观与实际含义不同。
	规则示例：
正例：
#define SENSOR_LIMIT (10U)
反例：
??=define SENSOR_LIMIT (10U)
结构体、联合体与数据布局
结构体与联合体
若要使用联合体，硬件寄存器映射必须经过验证。
	规则说明：
	禁止使用联合体重解释业务数据，也禁止用联合体复用业务对象的存储空间。
	仅当需要为同一个硬件寄存器提供整字与位域两种访问视图时，才允许使用联合体映射，且该映射须经过目标验证。
	使用前须逐项核对：寄存器定义、映射地址、成员布局、对齐、volatile限定、实际访问宽度，以及编译器生成的访问代码，同时满足该寄存器的读写、保留位、读清和写清等限制。验证依据须可追溯。
	上述许可条件对厂商代码与项目自编代码同样适用，不得按代码来源自动豁免。也不得把联合体机械替换为struct，成员地址与布局可能因此改变。
	规则示例：
正例：
/* Separate business values; not a register-map replacement. */
struct Sensor_Value
{
    int raw;
    float converted;
};
反例：
/* Reinterpreting business data is prohibited. */
union Sensor_Value
{
    int raw;
    float converted;
};
使用结构体或联合体对象的大小、布局或成员前，必须有完整定义。
	规则说明：
	允许前向声明结构体类型，并在不透明接口中只声明或传递指向它的指针，这类接口使用者的翻译单元可不包含结构体完整定义。定义该类型的对象、访问成员、使用 sizeof 或其他依赖大小及布局的操作之前，必须提供完整定义。前向声明的许可只允许声明或传递指向该类型的指针，不包括访问其成员、使用 sizeof 或进行其他依赖大小与布局的操作。
	规则示例：
正例：
/* In the guarded interface header; the implementation has the definition. */
struct Sensor_State;
extern void Sensor_reset(struct Sensor_State *state);
反例：
struct Sensor_State;

/* Block scope; the type is still incomplete. */
struct Sensor_State state;
建议将结构体嵌套深度控制在3层以内。
	规则说明：
	建议按嵌入的结构体对象路径统计深度，最外层算1层，控制在3层以内，嵌套过深时按职责拆分。指针关联不等于把目标布局嵌入本对象，但仍需说明关系和生命周期。
	规则示例：
无。
结构体中的嵌套结构成员必须具有成员名。
	规则说明：
	嵌套结构体除了清晰的类型标签，还应声明实际成员名，不能让无名成员直接暴露内部字段。
	规则示例：
正例：
struct Sensor_Inner
{
    int value;
};

struct Sensor_Outer
{
    struct Sensor_Inner item;
};
反例：
struct Sensor_Outer
{
    struct
    {
        int value;
    };
};
项目结构体必须不得使用柔性数组成员。
	规则说明：
	结构体不得含C99柔性数组成员，即末尾形如elementType data[]的不完整数组成员。采用显式固定容量数组和有效长度字段，便于静态容量、布局和边界分析。sizeof结构体不包含柔性尾部的实际数据容量，禁用动态堆并不自动排除柔性数组成员。
	规则示例：
正例：
#define SENSOR_CAPACITY (16U)

struct Sensor_Packet
{
    unsigned int count;
    unsigned char data[SENSOR_CAPACITY];
};
反例：
struct Sensor_Packet
{
    unsigned int count;
    unsigned char data[];
};
位域定义与布局
依赖位域的实现行为或存储布局时，必须记录相应约定。
	规则说明：
	依赖位域的排列、填充、符号表示或存储布局时，记录目标实现的约定，并核对实际布局、访问宽度和生成的访问代码。不得把一种配置下的布局当作所有平台相同的布局，硬件映射还须满足对应寄存器的访问和副作用限制。
	规则示例：
无。
项目位域必须使用unsigned int或signed int定义。
	规则说明：
	项目位域基础类型显式使用unsigned int或signed int，不使用普通int或其他类型。C99本身还允许_Bool等位域，本条仍采用更窄的项目集合，以减少符号性、布局和接口差异；不得把该集合误写为完整的C99语法要求。
	规则示例：
正例：
struct Sensor_Flags
{
    unsigned int readyFlag : 1;
};
反例：
struct Sensor_Flags
{
    int readyFlag : 1;
};
位域必须采用同位宽的基础类型，并且不得跨越类型长度边界。
	规则说明：
	检查连续位域的基础类型长度和位分配范围，保证位域不跨越其类型对应的存储单元边界，实际布局还取决于目标编译器。
	规则示例：
正例：
/* Target checks confirm one allocation unit and the expected layout. */
struct Sensor_Flags
{
    unsigned int readyFlag : 1;
    unsigned int busyFlag : 1;
};
反例：
#include <limits.h>
struct Sensor_Flags
{
    unsigned int readyFlag :
        (sizeof(unsigned int) * CHAR_BIT) + 1U;
};
有符号位域必须至少占2位。
	规则说明：
	signed int位域的宽度必须不小于2位。只有1位的有符号位域无法表示正数1，不适合用作通常的二值标志。
	规则示例：
正例：
struct Sensor_Level
{
    signed int level : 2;
};
反例：
struct Sensor_Level
{
    signed int level : 1;
};
声明、定义与初始化
声明与定义
对象和函数的声明、定义必须显式写明类型。
	规则说明：
	不得依赖旧式C的隐式int规则。对象必须写明数据类型，函数必须写明返回类型及相应声明信息。
	规则示例：
正例：
static int Sensor_read(void);
反例：
static Sensor_read(void);
同一对象或函数的多处声明必须具有兼容类型。
	规则说明：
	同一对象或函数在不同位置声明或定义时，其类型必须兼容，必要的限定不能彼此冲突。外部对象的声明应与唯一实体定义一致，由所属头文件提供统一声明。函数接口还须满足参数和返回类型完全一致的专门规则。
	规则示例：
正例：
/* Owned header. */
extern unsigned int Sensor_count;

/* Owned source includes that header. */
unsigned int Sensor_count = 0U;
反例：
/* Owned header. */
extern unsigned int Sensor_count;

/* Conflicting source definition. */
int Sensor_count = 0;
外部对象和函数必须在唯一的所属头文件集中声明。
	规则说明：
	同一具有外部链接的对象或函数由唯一的所属头文件提供接口声明。使用它的.c文件包含该头文件，不在多个.c或头文件中各自手写重复接口。全局变量在头文件中用extern声明，实体定义仅在所属.c文件中给出。
	规则示例：
无。
具有外部链接的标识符必须且只能有一个外部定义。
	规则说明：
	全局对象或外部函数必须有唯一实体定义。其他位置只使用声明，不能在不同源文件中重复定义，也不能只有声明却没有定义。
	规则示例：
正例：
/* Owned header. */
extern int Sensor_count;

/* Exactly one owned source definition. */
int Sensor_count = 0;
反例：
/* sensorState.c */
int Sensor_count = 0;

/* controlState.c: second external definition. */
int Sensor_count = 0;
extern声明必须不带初始化值。
	规则说明：
	外部声明只说明对象存在，需要初始化时，在不带extern的唯一实体定义处给出初始值。
	规则示例：
正例：
/* Header declaration. */
extern int Sensor_count;

/* Source definition. */
int Sensor_count = 0;
反例：
/* This extern declaration also defines the object. */
extern int Sensor_count = 0;
自定义类型必须显式声明，即使该类型只用于一个变量。
	规则说明：
	不得因类型只使用一次，就将匿名类型直接嵌入变量定义。必须先明确声明该类型，再用已声明的类型定义变量。
	规则示例：
正例：
struct Sensor_State
{
    unsigned int count;
};

/* Block scope. */
struct Sensor_State state = {0U};
反例：
/* Block scope; an unnamed type is embedded in the object definition. */
struct
{
    unsigned int count;
} state = {0U};
结构体、联合体和枚举定义必须有标识名。
	规则说明：
	为struct、union、enum定义指定标签名称，便于明确引用同一类型，不使用无名定义。
	规则示例：
正例：
struct Sensor_State
{
    unsigned int count;
};
反例：
/* Block scope. */
struct
{
    unsigned int count;
} state = {0U};
每个typedef和宏必须有唯一受控定义位置。
	规则说明：
	每个typedef及宏由一个受控位置维护，使用方包含所属头文件。包含保护防止重复展开，同一有效配置中不得重复定义或改写含义。需要不同配置值时在同一受控位置按互斥条件选择，禁止借#undef在执行代码中切换定义。
	规则示例：
无。
建议仅创建确有需要的变量，避免引入过多中间变量。
	规则说明：
	定义变量前建议先明确其用途。没有实际用途或仅重复保存已有信息的变量，宜减少或移除，避免增加理解和维护负担。
	规则示例：
无。
建议局部变量在最小作用域内靠近首次使用处定义。
	规则说明：
	C99允许声明与语句混排，以及在for初始化部分声明变量。建议在能够满足用途的最小作用域内，靠近首次使用处定义并给出有意义的初值，不再要求全部声明放在代码块开头。确需跨语句共享的对象可在相应块的较前位置声明，但不得扩大作用域或使用占位初值掩盖数据依赖。
	规则示例：
正例：
/* Block scope; both calls have visible prototypes. */
Sensor_prepareInput();

unsigned int count = Sensor_readCount();
Sensor_useCount(count);
反例：
/* count is only needed inside the later processing block. */
unsigned int count = 0U;
Sensor_prepareInput();

{
    count = Sensor_readCount();
    Sensor_useCount(count);
}
可被程序外部改写的对象必须声明为volatile。
	规则说明：
	硬件或中断等异步机制可能改写的对象按实际接口采用volatile，保持必要的可观察访问。volatile不保证原子性、互斥或数据一致性，共享对象的访问宽度、并发读写和临界区另按目标实现及同步设计核实。不得用重复读取代替稳定快照。
	规则示例：
正例：
/* File scope; asynchronously updated software flag, with defined startup
 * value.
 */
static volatile unsigned int Sensor_status = 0U;
反例：
/* File scope; asynchronous updates exist, but the qualifier is missing. */
static unsigned int Sensor_status = 0U;
建议谨慎使用register存储类说明符。
	规则说明：
	是否使用寄存器由编译器结合目标优化决定，避免无依据地为局部变量添加register而限制后续操作。
	规则示例：
正例：
/* Block scope; software-owned local object. */
unsigned int count = 0U;
反例：
/* Block scope; software-owned local object. */
register unsigned int count = 0U;
作用域与链接属性
文件作用域的对象和函数必须默认使用内部链接，仅在确需外部访问时公开。
	规则说明：
	只供本文件使用的对象和函数必须使用内部链接。只有明确属于对外接口的名称才采用外部链接，避免无意扩大可见范围。
	规则示例：
正例：
/* Used only within this source; a reachable module function calls it. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
反例：
/* Used only within this source, but unnecessarily exported. */
extern void Sensor_prepare(void);
void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
建议尽量减少全局变量。
	规则说明：
	优先将状态限制在实际需要的模块或函数范围内，通过清晰接口传递数据，减少共享状态造成的耦合。
	规则示例：
无。
仅供单个函数访问的对象必须定义在块作用域。
	规则说明：
	只由一个函数使用的对象必须放在该函数内部，缩小可见范围。若需跨调用保存数据，可在函数内部定义static对象。
	规则示例：
正例：
#include <limits.h>

/* Function-body fragment; the count persists across calls. */
static unsigned int count = 0U;
if (UINT_MAX > count)
{
    count++;
}
反例：
/* File scope; only Sensor_process uses this object. */
static unsigned int Sensor_count = 0U;
内部链接对象和函数的声明、定义必须显式使用static。
	规则说明：
	对象或函数只在本文件可见时，相关声明与定义都必须带static，不依赖前面的声明间接决定后续链接属性。
	规则示例：
正例：
/* File scope; called by a reachable module interface. */
static void Sensor_prepare(void);
static void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
反例：
static void Sensor_prepare(void);
void Sensor_prepare(void)
{
    Sensor_resetHardware();
}
内层标识符必须不得遮蔽外层名称，包括局部变量和函数形参。
	规则说明：
	内层作用域中声明的名称不得复用可见的外层名称。函数形参、局部变量不得与可见全局变量同名，嵌套块中的新变量也不得隐藏外层变量。通过改名表达不同用途，不以C允许遮蔽为理由保留重名。
	规则示例：
正例：
/* File scope. */
int Sensor_count = 0;
/* Inner block. */
{
    int retryCount = 0;
    Sensor_use(retryCount);
}
反例：
int Sensor_count = 0;
{
    int Sensor_count = 0;
    Sensor_use(Sensor_count);
}
初始化
自动存储期变量必须在每条首次读取路径上获得确定值。
	规则说明：
	自动存储期对象在首次读取、计算或判断前，必须已初始化或完成赋值，所有能够到达读取位置的执行路径均须满足。对其他存储期对象，应确认语言或受控启动流程提供有效初值。
	规则示例：
正例：
/* Block scope; Sensor_useCount accepts int and returns void. */
int count = 0;
Sensor_useCount(count);
反例：
/* Block scope; count is read before any assignment. */
int count;
Sensor_useCount(count);
软件对象的初值必须明确，不得依赖未知启动内容。
	规则说明：
	需要确定启动值的软件对象必须在定义或受控初始化流程中取得有效初值，不能依赖未说明的存储区残留内容。C99聚合初始化列表中未指定的成员按语言规定初始化为相应零值。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; omitted value intentionally starts at floating zero. */
struct Sensor_Sample sample = {.count = 0U};
反例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; no valid initial values are provided. */
struct Sensor_Sample sample;
软件拥有的普通变量必须在定义时显式初始化。
	规则说明：
	软件拥有的普通对象在定义时给出明确且语义有效的初值。参数由调用方传值，extern仅为声明，硬件寄存器映射和链接器提供的特殊区域不能机械添加初始化写入，其受控初始化方式必须在对应模块中明确。不能用随意置零掩盖缺失的真实初始化逻辑。
	规则示例：
无。
建议由统一设计的初始化流程设置全局运行状态。
	规则说明：
	集中设计全局运行状态的启动顺序、负责模块及有效初值，并在业务读取前完成。定义初值与启动赋值职责明确，避免无意义重复或模块相互覆盖。BOOT须明确C运行环境建立、数据初始化及交接的责任，不能把未知RAM内容当软件初值，也不能给硬件映射机械添加初始化写入。
	规则示例：
无。
聚合初始化必须明确层级、成员对应关系和初值。
	规则说明：
	数组和结构体的初始化列表按嵌套层级使用大括号。允许C99的.member和[index]指定初始化，指定目标须明确且不重复，未指定成员仅在对应零值符合用途时省略，并说明省略意图。允许最外层{0}整体零初始化。禁止用扁平列表或重复指定使成员对应关系含混。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; members are selected explicitly. */
struct Sensor_Sample sample =
{
    .count = 0U,
    .value = 0.0F
};
反例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; the same member is designated twice. */
struct Sensor_Sample sample =
{
    .count = 0U,
    .count = 1U,
    .value = 0.0F
};
结构体初始化值必须与目标成员类型一致。
	规则说明：
	位置初始化按成员声明顺序对应类型，C99指定初始化按.member明确的目标成员对应类型，不要求指定项机械按声明顺序排列。嵌套结构同样逐层核对，避免隐含缩窄、符号性变化或把初值赋给错误成员。
	规则示例：
正例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; designators need not follow declaration order. */
struct Sensor_Sample sample =
{
    .value = 0.0F,
    .count = 0U
};
反例：
struct Sensor_Sample
{
    unsigned int count;
    float value;
};

/* Block scope; count is unsigned int, not floating point. */
struct Sensor_Sample sample =
{
    .count = 0.5F,
    .value = 0.0F
};
枚举成员必须统一采用自动赋值或全部显式赋值，仅首项显式赋值除外。
	规则说明：
	允许所有成员自动编号，也允许只给首项赋值。如果首项之外的成员使用显式赋值，则所有成员都必须明确给出值，不能混用两种方式。
	规则示例：
正例：
/** @brief Operating modes: idle, running, stopped. */
enum Sensor_Mode
{
    SENSOR_IDLE = 0,
    SENSOR_RUN,
    SENSOR_STOP
};
反例：
/** @brief Operating modes: idle, running, stopped. */
enum Sensor_Mode
{
    SENSOR_IDLE = 0,
    SENSOR_RUN,
    SENSOR_STOP = 4
};
空指针初始化、赋值和判空必须统一使用NULL。
	规则说明：
	需要表达空指针时，统一使用由项目合法头文件提供的NULL，包括初始化、赋值和相等比较。不直接使用整数0，也不另建NULL_PTR等同义名称。
	规则示例：
正例：
#include <stddef.h>

/* Block scope; pointer initialization only, before a valid object is
 * assigned.
 */
int *samplePtr = NULL;
反例：
/* Block scope; literal zero is used instead of NULL. */
int *samplePtr = 0;
表达式与运算符
运算符优先级与括号
复杂或容易误读的表达式必须用括号明确组合关系。
	规则说明：
	混用不同优先级运算符或容易误读的复杂表达式，必须用括号界定预期组合关系，不只依赖默认优先级。该要求同样适用于#if等预处理表达式。括号不能建立C未规定的求值顺序，副作用顺序仍需另行保证。
	规则示例：
正例：
/* Block scope; all objects are int; each intermediate fits int. */
result = first + (second * third);
反例：
/* Block scope; all objects are int; grouping is not explicit. */
result = first + second * third;
运算有效性检查
除法和取余运算前必须确保除数非零。
	规则说明：
	执行“/”或“%”前必须保证除数非零。对可能为零的运行期输入先检查并进入明确故障或替代处理路径，若由已验证的接口前提或范围分析证明恒非零，应能追溯该依据。整数运算还应排除有符号最小值除以-1等结果不可表示情形。
	规则示例：
正例：
#include <limits.h>
/* Block scope; value and divisor are int; both calls return void. */
if ((0 != divisor) && ((INT_MIN != value) || (-1 != divisor)))
{
    Sensor_useValue(value / divisor);
}
else
{
    Sensor_reportError();
}
反例：
/* Block scope; divisor may be zero; no range proof exists. */
Sensor_useValue(value / divisor);
整数与位运算
整数除法必须按C99向零截断，并正确解释余数。
	规则说明：
	对结果可表示的整数除法，商舍去小数部分并向零截断，非零余数与被除数同号，满足(a / b) ∗ b + a % b == a。算法需要向下取整、非负模或实数商时必须另行实现，不能假定“/”和“%”自动提供这些语义。
	规则示例：
无。
按位运算的操作数必须采用无符号基础类型。
	规则说明：
	按位与、或、异或、取反和移位使用无符号基础类型，不作用于有符号基础类型。须分别验证实际 C99 求值、移位范围和结果用途。
	规则示例：
正例：
/* Inside a function. */
unsigned int value = 0U;
unsigned int mask = 0U;
unsigned int result = value & mask;
反例：
/* Inside a function. */
int value = 0;
int mask = 0;
int result = value & mask;
移位量必须介于0和左操作数基础类型位宽减1之间。
	规则说明：
	移位量须非负且严格小于左操作数基础类型的位数。动态移位量须在运算前检查或有可追溯范围证明。还须满足实际C99左移的符号和可表示性条件，移位量合法不自动证明全部运算有效。
	规则示例：
正例：
/* value is unsigned int; SHIFT is a named unsigned constant.
* SHIFT is less than both the underlying and actual widths;
* the result is within the required range. */
value = value << SHIFT;
反例：
/* VALUE_WIDTH equals the verified bit width of unsigned int. */
value = value << VALUE_WIDTH;
unsigned char或unsigned short经取反、左移后，必须立即转换回原基础类型。
	规则说明：
	对unsigned char或unsigned short基础类型使用“~”或“<<”时，立即显式转换回操作数基础类型，再参与其他运算或赋值。不得假定unsigned char为8位，也不得假定目标提供uint8_t。用于落实本条模型要求的转换不作为无意义转换删除。
	规则示例：
正例：
/* Inside a function; value is a numeric unsigned char object.
 * Its actual width has been checked. */
unsigned char value = 0U;
value = (unsigned char)(~value);
反例：
/* The same numeric type and target width apply. */
unsigned char value = 0U;
value = ~value;
一元负号必须避免用于无符号基础类型的表达式。
	规则说明：
	不得对无符号值直接取负。需要表示负数时，应选用范围合适的有符号类型，并确保取负结果可表示。
	规则示例：
正例：
/* Block scope; result is int; the offset is a structural unit step. */
int offset = 1;
result = -offset;
反例：
/* Block scope; offset is unsigned int. */
unsigned int offset = 1U;
result = -offset;
建议避免无符号整数常量表达式在求值时发生回绕。
	规则说明：
	常量表达式的结果建议保持在其实际求值类型范围内，避免越界后按模运算回绕。要区分表达式求值时回绕与赋给窄类型时截断，两者不是同一问题。
	规则示例：
正例：
#define SENSOR_REMAINING (1U - 1U)
反例：
#define SENSOR_REMAINING (0U - 1U)
建议在整数除法前明确是否需要保留小数。
	规则说明：
	两个整型操作数相除会丢弃小数部分。若需要比例或平均值，应在除法之前转为合适的浮点类型。
	规则示例：
正例：
/* Block scope; count and total are int; total is nonzero.
 * Both integer values are representable in the chosen double format. */
double ratio = (double)count / (double)total;
反例：
/* Block scope

...[TRUNCATED, total 107834 chars]

========== DOCX: E:\02_ECB\03_建模标准\03_标准与配套文档\APU FADEC软件建模标准8.6.docx ==========
mtime=2026-08-06 17:24 size=3058.3KB

SCADE建模标准
命名规则
SMS_1：模型中的所有命名长度必须不得超过31个字符。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。
规则示例：
ipEGT1、O_FC504、C_INVALID这些命名长度都不超过31个字符。
SMS_2：模型中的所有命名长度在包含前缀的情况下必须不得少于4个字符。
规则说明：
该规则对所有涉及需要命名的对象进行约束，命名长度应包含对象前缀。
规则示例：
I_A、C_1等命名长度不足4个字符，不符合本规则。
SMS_3：模型中的所有命名必须由大小写英文字母、数字和下划线中的一个或多个组成。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。
规则示例：
ipAirSpd、C_INVALID、Parm_ADJ1Tab_t这些命名中只包含英文字符、数字和下划线。
SMS_4：模型中的所有命名必须以大小写英文字母开头。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。命名不能以数字作为开头。
规则示例：
ipFCMBaroAltitude、I_Air spd这两个命名以大小写字母开头，这是可以的。但是1_DisplayStatus这种以数字为开头的命名是不允许出现的。
SMS_5：模型中的所有命名必须不能以下划线“_”结尾。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型文件、SCADE模型对象、模型中各种类型、变量、常量等。命名不能以“_”作为结尾。
规则示例：
无
SMS_6：模型中存在带上下标的命名时，建议在上下标前加下划线，且下标放在上标之前。
规则说明：
该规则对所有涉及上下标的命名进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。
规则示例：
PressureST命名为Pressure_S_T。
SMS_7：模型中存在带索引的命名时，建议命名中不带索引，或用下划线加小写字母表示索引。
规则说明：
该规则对所有涉及索引的命名进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。
规则示例：
Pressure(i,j)命名为Pressure或Pressure_i_j。
SMS_8：模型中的所有命名必须不能出现仅靠英文字母大小写区分相似度的情况。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。
规则示例：
ipFCMBaroAltitude、ipFCMBAROAltitude这两个命名中只有Baro和BARO的区别，这种命名情况是不允许出现的。
SMS_9：模型中的所有命名必须不能仅使用C语言保留关键字命名（不区分大小写）。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。C语言的保留关键字如下：
数据类型关键字（17个）：char、double、enum、float、in、long、short、signed、struct、union、unsigned、void、_Bool、_Complex、_Imaginary、_Generic、restrict；
控制语句关键字（12个）：for、do、while、break、continue、if、else、goto、switch、case、default、return；
存储类型关键字（4个）：auto、extern、register、static；
其他关键字（5个）：const、sizeof、typedef、volatile、inline。
规则示例：
命名一个变量为int，这种命名情况是不允许出现的。
SMS_10：模型中的所有命名建议不使用仅由C语言保留关键字组成字母构成的其他组合命名（不区分大小写）。
规则说明：
该规则对所有涉及需要命名的对象提出可读性建议，避免使用易与C语言保留关键字混淆的命名。
规则示例：
命名不建议仅由int、for、while等C语言保留关键字的组成字母重新组合。
SMS_11：模型中的各类对象必须按照其对象类型采用规定的驼峰式命名、下划线命名或二者组合。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等，此部分可参照附表1《数据字典》。
规则示例：
Sensor命名必须使用大驼峰式和下划线组合命名，例如I_A429Ch1NoData；
顶层模块的输入输出参数必须使用大驼峰式和下划线组合命名，例如O_StartEnable、I_A429Ch1NoData、P_NValue；
其他模块的输入输出参数必须使用特定前缀、下划线和大驼峰式组合命名，例如IT_FuelCmd、FL_Start、FC_001；仅故障码允许使用纯数字；
所有模块的局部变量必须使用小驼峰式命名，例如varBleedState；
Constant和枚举量成员名必须使用特定前缀、下划线和全大写字母组合命名，常量本身的数值与单位可以直接在成员名后写明，若有小数点可以用下划线“_”代替“.”书写，例如C_TIME10_5MS；
文件名、操作符名必须使用大驼峰式命名，例如AfaScvCmdCalcu；
Types命名必须使用大驼峰式和下划线组合命名。如：AnalogOut5ms_t、EnumBleedState_e、InterpLvdt_a；
模型中的结构体成员命名必须使用特定前缀加下划线加大驼峰命名；
模型中的画布名、ifblock名、状态机名、EquationSet名必须使用特定前缀、大驼峰式和下划线组合命名，名称中的每个逻辑断点都用一个下划线来分隔。如：dg_StartSequence_Loop，ib_ShutdownTimeSelect，sm_MainStateTransition、es_IDAOpnToPos。
SMS_12：模型中的专有名词缩写词（尤其是配置项名称缩写）必须全部使用大写英文字母，并在项目内保持一致。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。项目各类缩写应保持一致，比如设备名称缩写包括APU、FADEC、DCU等；参数对象缩写包括EGT、CAS、FC等，此部分可参照附表1《数据字典》。
规则示例：
EGT1and2Logic、EGTConvert、EGT1and2FC，这些操作符名称中EGT即为排气温度这个参数的缩写。
SMS_13：模型中的所有命名，建议使用有实际意义且容易拼写阅读的简短
单词或单词组合。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。单词或单词组合建议使用能反映对象用途的单词（包括缩写词等），可以用于表明此参数的用途，此部分可以参考附表2《英文单词简写表》。
规则示例：
A429InBIT：这是一个操作符名称。A429表示这部分在处理ARINC429数据，In表示输入数据，BIT是Built-In Test的缩写，表示处理BIT部分的逻辑；
I_AirSpd：这是一个输入变量名称。I_表示是输入变量，Spd是speed的缩写，AirSpd表示这个变量代表空速数据；
varFC678：这是一个中间变量名称。var表示这是一个中间变量，FC678表示这个中间变量代表错误码678；
P_Hi_Alt：这是一个参数名称。Hi是highest的缩写，Alt是Altitude缩写，这个参数表示高度的高限。
SMS_14：模型中，具有互斥意义或相反动作的名字建议使用正确的反义词组命名。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE项目目录、SCADE模型项目文件、SCADE模型对象、模型中各种类型、变量、常量等。
规则示例：
常量变量C_NORMAL_STATE和C_ABNORMAL_STATE是一对反义词，局部变量varValid和var Invalid是一对反义词。
SMS_15：模型中建议尽量避免名字中出现数字编号，除非的确需要编号。
规则说明：
该规则对所有涉及需要命名的对象进行约束，这些对象包括：SCADE模型文件、SCADE模型对象、模型中各种类型、变量、常量等。命名时尽量避免使用数字，比如Value1、Value2这种，除非的确需要。
规则示例：
Time1、Time2：建议避免，改成TimeStart和TimeEnd。
EGT1、EGT2：可以使用，表达两个EGT传感器，且和软件高级需求一致。
SMS_16：模型中命名使用的数字风格必须保持一致，A429相关变量需要使用Label编号时，必须采用“LXXX”作为统一前缀。
规则说明：
该规则对所有命名中使用的数字进行约束,本项目拟采用如下风格：
如果需要的数字为整数数值或序号，命名不含前导零，例如EGT1、EGT2；
如果需要的数字为A429编号或FC编号，则按照需求中的命名，例如A429In002，FC055；
如果需要的数字为浮点数值，且大于1，则命名时去除小数点，例如PInlet1011；
如果需要的数字为浮点数值，且小于1，则命名时去除小数点，增加前导零，例如Elasp sedTime05s。
规则示例：
PIn let1011、Elasp sedTime05s、A429In002、EGT1。
SMS_17：模型中的参数，建议使用前缀标识参数类型。
规则说明：
该规则是对模型中输入、输出等参数命名的约束。参数前缀类型应与SMS_11的命名要求保持一致。
规则示例：
参照SMS_11的1）~5）的前缀类型。
SMS_18：模型中的非参数对象，建议使用前缀标识对象类型。
规则说明：
非参数对象的前缀类型包括画布、ifblock、状态机与EquationSet等。
规则示例：
dg_StartSequence_Loop、ib_ShutdownTimeSelect、sm_MainStateTransition、es_IDAOpnToPos。
SMS_19：模型的变量在软件数据字典、软件高级需求、ICD文件中已经定义时，两者的名称必须相同。
规则说明：
该规则是对SCADE模型顶层输入输出接口参数命名的约束。SCADE模型顶层输入输出接口指在一个软件配置项中将SCADE模型作为整体（黑盒），其输入和输出接口。而软件数据字典是指在设计文档中描述的SCADE模型与手写代码的输入和输出接口。与软件数据字典相关的SCADE模型的参数是且只能是SCADE模型顶层的输入输出接口，参照附表1《数据字典》。
规则示例：
数据字典参数命名示例见图1，ip开头的参数都是模型的顶层输入接口。

图 1  SCADE模型数据字典命名示例
SMS_20：模型中的布尔量，建议使用判定类的词语is、has、can作为开头进行命名或使用隐含了is、has、can含义的形容词或动名词进行命名。
规则说明：
该规则是对模型中出现的布尔量命名的约束。
规则示例：
I_IsValid中IsValid表示判定是否有效。
SMS_21：模型中的布尔量，建议使用条件为真的情况对应结果来进行命名。规则说明：
该规则是对模型中出现的布尔量命名的约束。
规则示例：
I_IsLightOff表示已点火的情况。
SMS_22：模型中的非布尔量，建议使用名词来进行命名。
规则说明：
该规则是对模型中出现的非布尔量命名的约束。
规则示例：
AirSpeed、ActualTemperature等都是名词命名方式。
SMS_23：模型中的变量名，必须不能和已有的常量命名完全相同。
规则说明：
该规则是对模型中出现的常量和变量命名的约束，要求常量名和变量名不能相同。
规则示例：
无
SMS_24：类型名称建议能反映该类型包含的元素代表的广泛意义，而不特指使用该类型定义的任何变量。
规则说明：
该规则是对类型命名的约束。
规则示例：
例如，对空速输入的数据（包括空速值和空速状态）定义空速输入结构体类型AirspeedInputStructType，软件接收到的空速数据包括3个源，分别是FCM1、FCM2和FCM3，定义AirspeedInputStructType类型的变量ipAirspeedInput_FCM1、ipAirspeedInput_FCM2和ipAirspeedInput_FCM3。这里可以看出AirspeedInputStructType不特指FCM1、FCM2或FCM3，仅反映空速数据信息。
SMS_25：数据类型名称必须能反映数据的类型。
规则说明：
该规则是对类型命名的约束。
规则示例：
本项目拟采用如下方式表明数据类型：使用_t表示结构体类型，_e表示枚举类型，_a表示数组类型，如下图2所示。

图 2  类型命名示例
SMS_26：结构体类型中成员的名称必须能反映其用途。
规则说明：
该规则是对结构体成员命名的约束。
规则示例：
例如PressureAltitudeIn、PressureAltitudeOut、PressureAltitudeL是PressureAltitude_t类型中的成员,这些成员命名都表明各自的用途。
SMS_27：自定义数据类型的名字必须是唯一的标识符。
规则说明：
该规则是对自定义数据类型命名的约束。
规则示例：
无
SMS_28：SCADE SUITE模型中，操作符的名称建议使用能反映其功能的名词或动词的祈使形式表示。
规则说明：
该规则是对操作符命名的约束。
规则示例：
a)AirspeedIndicator：名词的组合，表示空速指示操作符；
b)ComputeScaleNumber：动词的祈使形式，表示计算刻度带刻度值操作符。

图 3   SCADE SUITE模型操作符命名示例
SMS_29：SCADE SUITE模型中，操作符名称与其所在的文件名建议保持一致。
规则说明：
该规则是对操作符和文件命名的约束。当自定义操作符存储在独立xscade文件中，操作符名称与其对应的xscade文件名称建议保持一致。
规则示例：
图4是操作符名称与文件名一致的示例，示例中操作符名称为TCAS，而对应xscade文件的名称为TCAS.xscade。

图 4  SCADE SUITE模型操作符名称与文件名一致示例
SMS_30：SCADE SUITE模型中，操作符的每张画布都建议根据其功能命名，不允许使用默认名称。
规则说明：
该规则是对操作符画布（diagram）命名的约束。无论操作符包含一张或多张画布，都不应使用默认名称。
规则示例：
当操作符包含多张画布时，操作符的各画布建议命名为一串单词组合，例如dg_OperatorName_XXX，其中OperatorName表示操作符名称，XXX为反映该画布的用途，如图5所示；

图 5  SCADE SUITE模型操作符包含多画布的命名示例
当操作符仅有一张画布时，也应按其功能命名画布，不能使用默认名称。

图 6  SCADE SUITE模型单画布命名示例（待替换）
SMS_31：SCADE SUITE模型中，操作符的参数（输入和输出接口）命名建议能反映其用途。
规则说明：
该规则是对操作符参数（输入和输出接口）命名的约束。建议通过名词和/或缩写的组合明确反映输入和输出参数的用途，不要使用无意义的词语。
特别的，对于操作符输出非布尔类型的，操作符名称建议使用能反映其功能的名词或动词的祈使形式表示。对于操作符输入为布尔类型的，操作符名称建议使用能反映其功能的判定类词语。
规则示例：
如图7中，输入参数inFCMCurrentVerticalSpeed、inFCMCurrentVerticalSpeedStatus 分别表示当前垂直速度数值和状态；输出参数outVerticalDigitalReadout表示垂直速度数字显示读数。

图 7  SCADE SUITE模型操作符接口命名示例
SMS_32：SCADE SUITE模型中，对于迭代器操作符（fold, mapfold, foldi, foldw, foldwi），其调用的循环操作符的名称建议能明确反映其功能，或明确此操作符是循环执行中的一步。
规则说明：
该规则是对循环内调用的操作符命名的约束，通过名称明确标识相应的操作符用于循环执行。SCADE的循环指的是通过迭代器操作符调用一个操作符执行对数组的循环操作，被调用的操作符被称为循环操作符（一般为自定义，也称为累积器）。
规则示例：
ComputeOneTransmission：在循环操作符名称中增加量词“one”说明执行一次功能；
ForEach_CountScaleNum：通过增加“ForEach_”前缀标识此为执行一次功能的操作符。
SMS_33：SCADE SUITE模型中，对于状态机的每个状态，建议用现在进行时表示状态机的每个状态命名。
规则说明：
该规则是对状态机里每个状态命名的约束。
规则示例：
系统等待状态，可以用Loading或WaitingForAuth命名。
SMS_34：模型中使用科学计数法的时候，必须使用小写的字母e来表示底数。
规则说明：
该规则对所有命名中使用的数字进行约束。
规则示例：
2.345e6
SMS_35：模型在常量定义时，使用二进制表示法中的b、十六进制表示法中0x的x时，必须使用小写字母表示。
规则说明：
该规则仅对模型中常量定义时使用的数值表示法进行约束。
规则示例：
0b0001或者0x12
SMS_36：模型在常量定义时，使用十六进制数值时必须使用大写字母表示。
规则说明：
该规则仅对模型中常量定义时使用的十六进制数值进行约束。
规则示例：
0xFFE23
SMS_37：模型画布中必须不能直接出现非0数字。
规则说明：
该规则仅对模型画布中的直接数字字面量进行约束。如果需要使用非0数字，建议使用常量定义该数。
规则示例：
无
SMS_38：模型对象名称（常量除外）建议不出现大写字母I，以避免与小写字母l混淆。
规则说明：
该规则适用于模型中所有需要命名的对象。
规则示例：无
SMS_39：模型对象名称（常量除外）建议不在中间出现数字1，以避免与小写字母l混淆；确需使用时建议置于名称末尾。
规则说明：
该规则适用于模型中所有需要命名的对象。
规则示例：无
SMS_40：模型对象名称（常量除外）建议不在中间出现数字0，以避免与大写字母O混淆；确需使用时建议置于名称末尾。
规则说明：
该规则适用于模型中所有需要命名的对象。
规则示例：无
SMS_41：模型中必须不能在IfBlock模块中定义局部变量。
规则说明：
局部变量应在操作符范围内定义，避免在IfBlock中定义而降低可读性和可追溯性。
规则示例：无
数据类型相关规则
数据类型定义是为了明确定义数据的属性，简化对SCADE模型的理解，及对一致性的验证。
SMS_42：处理有明确含义的数据时，必须建立对应的数据类型，避免使用匿名的数据类型。
规则说明：
该规则是对结构体数据类型的约束。结构体数据针对的是一组具有相关性的数据的集合，结构体数据的作用主要在于封装，从而使模型清晰并且方便使用。SCADE SUITE支持自定义结构体类型，并在定义变量时指定相应类型名。
规则示例：
例如图8中，0.0、[0.1,0.2,0.3]、0.3^3都是匿名数据类型，应避免。

图 8   匿名数据类型
SMS_43：处理一组类型或功能用途不同的数据时，必须使用结构体。
规则说明：
该规则是对结构体数据类型选择的约束。结构体数据针对的是一组具有相关性的数据的集合，结构体数据的作用主要在于封装，从而使模型清晰并且方便使用。SCADE SUITE支持自定义结构体类型，并在定义变量时指定相应类型名。
规则示例：
例如图9中，空速显示处理操作符的输入数据包括当前空速、选择空速、V1速度等数值和状态，可将其封装为AirspeedInputStructType结构体类型。

图 9  结构体数据类型定义示例
SMS_44：结构类型的嵌套层次必须不能超过6层。
规则说明：
该规则是对结构体类型数据复杂度的约束。结构体数据针对的是一组具有相关性的数据的集合，结构体数据的作用主要在于封装，从而使模型清晰并且方便使用，但是不应嵌套层数过多，以免生成的代码过于复杂。
规则示例：
如下图10，ABC.AB.A.a是3层结构体嵌套，ABCD.ABC.AB.A.a是4层结构体嵌套。

图 10  结构体多层嵌套
SMS_45：处理一组类型和功能用途相同的数据时，必须使用数组。
规则说明：
该规则是对数组数据类型选择的约束。数组数据针对的是一组具有相关性的数据的集合，其作用主要在于封装，从而使模型清晰并且方便使用。对一组具有相关性的数据的集合定义结构化数据类型必须同时满足类型和用途相同时，才能使用数组。
规则示例：
例如当前空速的读值显示为一个字符串，可用CurSpeedReadOutStringType这个字符数组类型来定义。
SMS_46：数组的维数必须不能超过2维。
规则说明：
该规则是对数组类型数据复杂度的约束。数组数据针对的是一组具有相关性的数据的集合，其作用主要在于封装，从而使模型清晰并且方便使用，但是数组维数不应过多，以免生成的代码过于复杂。
规则示例：
无
SMS_47：当变量或输出是一个包含不同定值的小集合时，建议使用枚举类型（而不是整型）。
规则说明：
该规则是对枚举数据类型使用的建议。
规则示例：
如下图11，DoorStatus_e定义了舱门的4种状态，分别为：DOOR_CLOSED、DOOR_UNDETERMINED、DOOR_OPEN和DOOR_NOTUSED。

图 11   枚举数据类型定义示例
SMS_48：枚举类型的成员数目必须不能超过31。
规则说明：
该规则是对枚举类型数据复杂度的约束。枚举类型的成员数目不应过多，以免生成的代码过于复杂。
规则示例：
无
SMS_49：当使用枚举类型时，建议每个枚举元素初始化为唯一的数值。
规则说明：
该规则是对枚举数据类型使用的建议。SCADE SUITE中枚举类型的各元素默认已初始化为唯一的数值，第一个元素值为0，后面的依次加1。也可以根据实际情况手动修改元素的数值。
规则示例：
如下图12，DoorStatus_e中DOOR_CLOSED对应的数值为1。

图 12  枚举元素数值定义示例
SMS_50：当使用枚举类型时，建议不要创建名为Reserved的枚举元素，除非该枚举元素是与外部软件的接口。
规则说明：
该规则是对枚举数据类型使用的建议。
规则示例：
如上图12，DoorStatus_e中通过创建DOOR_NOTUSED的特殊值来表示无意义的枚举元素。
SMS_51：当变量或输出只存在2个布尔语义的逻辑值时，建议声明为布尔型。
规则说明：
该规则是对布尔类型选择的建议。
规则示例：
无
SMS_52：对预定义或用户预定义（非参数化）类型时，建议定义类型别名，可提高可读性。
规则说明：
该规则是对类型别名定义的要求。类型别名（或者称为等价类型），是对已定义类型的重新命名，目的在于更加明确所定义的对象。
规则示例：
例如图13中创建名为T_float64、定义为real的新类型，则表示该类型为64位浮点类型；

图 13  类型别名示例
SCADE SUITE支持匿名自定义类型，即无需事先定义，直接在变量的属性窗口的Type输入框中定义。对于枚举、结构体、数组这类自定义类型，应避免使用匿名类型；例如下图14左侧在GenArray操作符的输出接口定义了匿名类型，使得模型不可读，应更改为明确定义real^3的数组类型T_ArrayFloat3r。

图 14  数组类型别名定义示例（左侧不符合，右侧符合）
SMS_53：SCADE Suite模型中，当操作符对输入数组的处理过程相同，并
且处理实现与数组长度有关，建议将数组长度声明为操作符参（Parameter），与该输入相关的所有数据（包括输入本身）应该根据该参数来确定各自的数据类型。
规则说明：
该规则是对操作符参数化的使用建议，目的在于提高操作符的模块化和可重用性。操作符参数化即对操作符的封装，抽象出对象参数。规则中的数组长度是对象参数的一种，当操作符对数组做同类处理，仅有数组长度差别并且当前输出仅依赖当前输入时，可将该操作符定义为参数化操作符，即添加数组长度参数。
规则示例：
如图15所示，操作符SumArray Int将输入的数组长度N作为了此操作符的长度参数。

图 15  SCADE SUITE模型数组长度参数化示例
SMS_54：SCADE SUITE模型中，当操作符能够对多种输入类型（不同类型的数值输入）实现相同的处理，建议将该与输入相关的所有数据（包括输入本身）的类型定义为泛型。
规则说明：
该规则是对多态操作符的使用建议，目的在于提高操作符的模块化和可重用性。多态操作符即对操作符的封装，抽象出输入类型，即操作符的处理不针对特定类型输入。如果模型中存在需要对不同类型的数据做同类型的运算处理时，则可以定义多态操作符，并且其至少有一个输入是通用类型（’T）。
规则示例：
如图16是一个多态操作符，输入变量inData定义为范型（’T）。

图 16  SCADE SUITE模型多态操作符及泛型定义示例
SMS_55：SCADE SUITE模型中，当只有少量结构体元素被使用时，建议使用文本表达式或映射（projection）操作符而不是分解（decomposition）操作符。
规则说明：
该规则是对结构化数据（结构体和数组）处理的约束。结构体和数组的映射通过Projection操作符实现，分解通过Flatten操作符实现。建议需要从结构化数据中提取的结构元素不超过3个时，定性为少量处理，建议使用文本表达式直接提取结构元素，或通过Projection操作符提取元素，避免将大的数据结构传递给其它模块使用。
规则示例：
例如图17中，使用Input_Params.Params.ipFuelCenterTankQuantityKg这种方式提取结构体中的元素；

图 17   SCADE SUITE模型少量结构元素提取示例1
例如图18中使用右边的Projection操作符提取元素，生成代码明显更加高效。

图 18  SCADE SUITE模型少量结构元素提取示例2
SMS_56：SCADE SUITE模型中，对多重结构化数据（数据本身是结构化数据，其成员也是结构化数据）的成员访问时，建议使用文本表达式直接提取结构元素。
规则说明：
该规则是对结构化数据（结构体和数组）处理的约束。对于多重结构化数据，即数据本身是结构化数据，其成员也是结构化数据，建议使用文本表达式直接提取结构元素（如Input.a.aa），在生成代码时可减少中间数据拷贝。
规则示例：
例如使用Input_Params.Params.ipFuelCenterTankQuantityKg这种方式提取结构体中的元素。
SMS_57：SCADE SUITE模型中，对于结构体变量，建议不应通过连续增量式修改创建，而应该采用原子操作、使用make操作符一次完成修改创建。
规则说明：
该规则是对结构体数据处理的约束。当需要对结构体数据的多个元素进行赋值处理时，使用make操作符原子操作符实现更加高效。
规则示例：
例如图19，左侧采用合并（多次连续增量）处理的方式，会导致生成大量额外的拷贝操作，会严重影响软件运行性能；更改为make操作符原子操作实现后，生成代码明显更加高效。

图 19  SCADE SUITE模型结构体元素赋值示例
SMS_58：SCADE SUITE模型中，对于数组建议不应通过连续增量式修改创建，尽可能通过迭代处理创建，即通过map、fold、mapfold等操作符生成，并且避免使用“with”子句。
规则说明：
该规则是对数值数据处理的约束。“with”是SCADE语言中规定的一个关键字，与SCADE SUITE工具中的合并操作符对应。对于数组，使用合并操作符和“with”子句，也会导致大量的内存拷贝，因此建议更改为使用迭代操作符原子操作，同时迭代器内的操作符不可包含合并操作符。
规则示例：
例如图20，不建议左侧采用合并（多次连续增量）处理的方式，建议更改为右侧map i操作符操作。

图 20  SCADE SUITE模型数组元素赋值示例
SMS_59：SCADE SUITE模型中，建议模型设计能清晰明确地表明自身的功能，不要把它藏在实现中。
规则说明：
该规则是对功能抽象和封装的要求，也属于模型分层架构设计的要求。
规则示例：
如图21，将浮点数判断是否相等的功能，封装为一个操作符，命名为LibFloatEqual，供其他操作符调用。使用封装的“LibFloatEqual”相比较展开浮点数判断是否相等的逻辑，更加清晰可读，也更易于理解。

图 21  SCADE SUITE模型浮点数判断相等的操作符
SMS_60：SCADE SUITE模型中，对于可重用的功能（库），建议构建一个独立的操作符。
规则说明：
该规则是对功能抽象和封装的要求。
规则示例：
如上图21，浮点数判断是否相等的功能是一个重用度很高的功能，单独构建一个操作符供其他操作符调用，大大提高了设计效率。
SMS_61：SCADE SUITE模型中，当操作符画布中的某一部分比较复杂时，建议将其放到单独的画布或操作符中实现。
规则说明：
该规则是对功能抽象和封装的要求，也属于模型分层架构设计的要求。单个实现的画布diagram不应太复杂，建议以A3幅面为标准，图符排列应以可直观阅读为原则，不能因为内容太多、排列过于紧密而无法阅读；当的确因内容过多时，可分多个实现页面。
规则示例：
无
SMS_62：SCADE SUITE模型中，当一张画布包含的功能块过多并且功能块之间相互独立，建议分解为多张画布。
规则说明：
该规则是对功能抽象的要求，也属于模型分层架构设计的要求。优先根据软件的功能分解、架构分层进行操作符划分，并且一个操作符仅通过一张画布实现；当画布中功能块过多，可读性降低，如果功能块之间相互独立，就可以将独立的功能分解到多张画布中。
规则示例：
无
SMS_63：SCADE SUITE模型中，当一张画布中不能囊括所有模型对象时，建议将其分解到多个画布中。
规则说明：
该规则是对功能抽象和封装的要求，也属于模型分层架构设计的要求。优先根据软件的功能分解、架构分层进行操作符划分，并且一个操作符仅通过一张画布实现；当画布中对象过多、画布过大时，可读性降低，这种情况可以将对象分解到多张画布中，并且各画布应根据功能分解，相互之间解耦，尽量减少或消除各画布之间的数据交互。
规则示例：
无
SMS_64：SCADE 	模型中，同一个操作符下的画布建议不要超过5个。
规则说明：
该规则是对功能抽象和封装的要求，也属于模型分层架构设计的要求。
规则示例：
无
SMS_65：SCADE SUITE模型中，同一个画布下的操作符元素建议不要超过50个。
规则说明：
该规则属于模型分层架构设计的要求。此建议在于提高画布可读性。
规则示例：
无
SMS_66：SCADE SUITE模型中，画布中的模型元素布局建议上下、左右对齐。
规则说明：
该规则是对画布模型对象布局、复杂性的约束。对齐原则如下：
子功能块（一组模型对象的组合，相互之间直接连线，与其他模型对象之间无直接连线）根据大小，均匀对齐布置；
子功能块内输入位于左侧并对齐，输出位于右侧并对齐；
相邻的子功能块输入和输出对齐；如果是同类处理，操作符也应对齐。规则示例：
模型元素布局对齐示例如下图22所示。

图 22  SCADE SUITE模型对象对齐示例
SMS_67：SCADE SUITE模型中，对存在功能依赖的模型对象，建议在画布按照从上到下、从左到右布局。
规则说明：
该规则是对画布模型对象布局、复杂性的约束。功能依赖指模型对象之间的交互关系，模型对象2的输入是模型对象1的输出，则对象2依赖对象1。对于这些对象，建议按照信号流从左到右、从上到下的方式布局。这种信号流体现在直接连线、局部变量和传感器。
规则示例：
功能依赖的模型对象布局示例如下图23所示。

图 23  SCADE SUITE模型功能依赖模型布局示例
SMS_68：SCADE SUITE模型中，对于时间操作符，建议优先使用“FBY”，而不是使用“INIT”和“PRE”的组合，除非需要使用“INIT”和“PRE”之间的中间数据。
规则说明：
该规则是对时间操作符使用的约束。对于时间操作符FBY，其作用是产生前n次指定循环间隔的输入变量的值，并指定第n次循环前的输入值；使用INIT和PRE组合也能实现FBY的功能，但是会导致模型更加复杂、性能降低。
规则示例：
时间操作符的使用示例如下图24所示，建议优先使用下面的“FBY”操作符。

图 24  SCADE SUITE模型时间操作符使用示例
SMS_69：每个SCADE SUITE模型项目必须有且仅有一个根操作符。
规则说明：
该规则是对模型项目入口命名的约束。对于SCADE SUITE，根操作符指模型项目的顶层入口，该操作符直接或间接调用其他所有的操作符。一个SCADE SUITE模型项目应有且只有一个根操作符。
规则示例：
如下图25，PFD软件的SCADE SUITE模型项目根操作符命名为PFDTopLevel。

图 25  SCADE SUITE模型根操作符命名示例
SMS_70：模型中的根操作符建议按照“XXXTopLevel”命名。
规则说明：
根操作符名称应直观表明其顶层入口属性，建议采用XXXTopLevel形式。
规则示例：
PFDTopLevel。
SMS_71：SCADE SUITE模型中，主入口操作符必须使用“_Main”或“_Controller”标识。
规则说明：
该规则是对软件主入口操作符命名的约束。使用SCADE SUITE进行软件开发时，可以将软件功能分解到多个SCADE SUITE工程中实现，对于软件的主入口操作符（类似于应用main函数）必须要用“_Main”或“_Controller”明确的标识出来。
规则示例：
EI_Controller：EI是发动机指示软件的缩写，_Controller标识此操作符是EI软件的根操作符。
SPC_Main：SPC是失速保护计算机软件的缩写，_Main标识此操作符是SPC软件的根操作符。
SMS_72：SCADE SUITE模型中，主入口操作符的实现文件必须放在模型文件的最外层路径中。
规则说明：
该规则是对软件主入口操作符实现文件路径的约束。使用SCADE Suite进行软件开发时，可以将软件功能分解到多个Suite工程中实现，每个子模块的Suite工程及其实现文件都放在一个文件夹中，但是软件的主入口操作符工程和实现文件必须放在模型文件的最外层路径中，不能放在任何一个子模块文件夹中。
规则示例：
如下图26，SynopticPage软件的主入口操作符实现文件SynopticPage_Main.xscade在SynopticPage软件模型的最顶层目录，不在任何一个子模块UA_SynXXX下。

图 26   SCADE SUITE主入口操作符实现文件路径示例
SMS_73：SCADE SUITE模型中，文本表达式必须不能调用操作符，不能调用条件选择语句。
规则说明：
该规则是对SCADE SUITE模型中文本表达式使用的约束。在SCADE SUITE的模型中，文本表达式的使用方式比较灵活，包括：用于操作符的输入（使用方式1）、if block块及状态机等的判断条件（使用方式2）、或者直接用于表述SCADE语言实现功能逻辑（使用方式3），如图27所示。而为了模型的清晰可读、便于后续调试和评审，对文本表达式的复杂度需要进行限制。
文本表达式在使用时，要尽可能的避免使用复杂的语句和语义，因此，它必须不能调用操作符，不能调用条件选择语句。

图 27  文本表达式的使用方式
规则示例：
如图28，文本表达式2调用了操作符、文本表达式4调用了条件选择语句，这都是不符合本规范要求的。

图 28  文本表达式参考示例
SMS_74：SCADE SUITE模型中使用状态机时，状态机的嵌套层次必须不能超过6层。
规则说明：
该规则是对状态机复杂度的要求。状态机的嵌套不应过深，会显著增加测试的复杂度，状态机的嵌套层次不能超过6层。
规则示例：
如下图29，状态机嵌套了3层。

图 29  状态机嵌套示例
SMS_75：SCADE SUITE模型中使用布尔逻辑时，建议尽量简化设计，避免冗余设计产生额外代码。
规则说明：
该规则是布尔逻辑设计的要求。在SCADE模型中进行布尔逻辑设计时，冗余设计不仅复杂度高、可读性差，而且会生成额外的代码，影响效率，因此应尽量简化设计。
规则示例：
如下图30和31，左边的冗余设计简化为右边的设计后，更加的清晰易读。

图 30  多余的If-Else-Then设计

图 31  多余的比较运算符设计
注释规则
对于SCADE SUITE模型中的操作符、常量、类型、输入输出接口，建议都增加注释说明，以增强模型的可读性和可维护性。
SMS_76：
对模型内的所有变量建议都增加注释说明。
规则说明：
该规则是对模型内变量注释完整性的要求。模型中的变量按数据类型分为布尔型、字符型、枚举型、结构体型和数值型等类别，各类变量的注释内容要求如下：
当变量或参数为布尔型（bool）时，建议明确说明其真假值代表的含义（如"含义：true，主开关按下为on；false：主开关弹起为off"）；
当变量或参数为枚举型时，建议对枚举类型本身、以及其包含的每个枚举元素都进行注释，说明各自的意义；
当变量或参数为结构体型时，建议对结构体类型定义本身及其包含的每个成员元素都进行注释；同时，结构体类型的变量声明本身也应有注释，说明该变量的用途；
当变量或参数为字符型（char）时，建议明确说明其物理意义；
当变量或参数为其他类型时（例如float32、int32、uint16等数值型），建议说明其物理意义并写明单位（若没有单位则可以写"无"）。
规则示例：
图32中，类型定义本身包括其成员变量都进行了注释，描述了各自的含义和用途。

图 32  类型定义注释示例
SMS_77：SCADE SUITE模型中操作符的Comment属性必须包括中文名称、功能描述和模型属性。
规则说明：
该规则是对操作符Comment属性的强制要求。Comment中必须包含中文名称、功能描述和模型属性，并明确模型属性为“架构模型”或“功能模型”。
规则示例：
图33为操作符Comment注释示例；Comment应包含中文名称、功能描述和模型属性。

图 33  SCADE SUITE模型操作符Comment注释示例
SMS_78：SCADE SUITE模型中相同变量或参数的注释必须完全相同。
规则说明：
该规则是对注释属性的强制要求，相同变量或参数的comment应具有唯一来源，以输出此变量或定义此变量的操作符的注释为准。
规则示例：
例如，IT_WFDem由操作符COR::FuelControlDemand内的模型输出，则IT_WFDem的注释内容以此操作符内的注释为准。

追溯与派生规则
SCADE SUITE模型需要建立追溯关系，并且不能派生。
SMS_79：SCADE SUITE模型中的功能模型必须追溯到软件高层需求。
规则说明：
功能模型画布中的所有对象必须创建EquationSet，以追溯到软件高层需求；
EquationSet对象命名应符合SMS_18中的画布、IfBlock、状态机和EquationSet命名要求；
EquitionSet创建后在其comment中填写追溯信息，以Traceability开头后填写高级需求编号。
规则示例：
无
SMS_80：SCADE模型顶层输入输出参数必须和软件数据字典中的数据定义相同。
规则说明：
该规则是对可追溯性的要求。
规则示例：
软件高级需求中使用的参数必须和追溯到的软件高级需求中的数据定义保持一致。
其他规则
适用于SCADE SUITE建模的其他规则。
SMS_81：必须禁止直接使用SCADE SUITE工具自带的库。
规则说明：
该规则要求不能出现冗余设计，SCADE SUITE模型项目中的所有操作符设计均应来源于软件高层需求。当创建SCADE SUITE项目时，工具会提供默认安装库（Libdigital、Liblinear、Libmath、Libmathnext、Libpwlinear、Libver if）进行选择，这些库用于实现常用的基本函数，如三角函数、数学逻辑函数等。由于这些库不能通过适航认证，必须禁止直接使用SCADE SUITE工具自带的库。如需使用类似功能，必须自己构建项目库来支持这些功能。
规则示例：
无
SMS_82：SCADE SUITE操作符必须禁止递归调用。
规则说明：
SCADE SUITE工具本身不允许直接调用自身，但可以调用其他操作符，在其他操作符中再调用自身，即形成了递归调用，这种方式是不允许的。
规则示例：
无
SMS_83：结构类型数组的使用建议如下：
规则说明：
由于SCADE为保证数据的安全性，每次引用都是数据的拷贝，对存在大量、大规范结构类型（包括数组类型）数据的应用，这会导致性能问题，建模时应注意：
避免对结构数据的成员进行频繁的赋值（每次赋值相当于一次结构数据拷贝），如果存在这种需求，应将成员数据准备好，一次性创建新的结构数据；
如果对多重结构（即成员仍是结构，成员的子成员也是结构……）的成员进行访问时，可一次性访问（如，HYPERLINK"Input.a.aa.aaa"Input.a.aa.aaa），生成代码时可减少中间数据拷贝；
如果一个大数据结构中的局部的、少量数据被频繁使用，应为这部分数据作为独立的数据被使用，而避免将大的数据结构传递给其它模块使用。
规则示例：
无
SMS_84：浮点数必须避免进行等比较。
规则说明：
不允许使用“Equal”、“Less Than or Equal”、“Greater Than or Equal”对浮点数进行操作，可用ABS(A-B)<1e-5代替。

规则示例：
无
SMS_85：除法必须进行除0保护运算。
规则说明：
对于除法，应进行除数0检查后才能计算。可能的情况下，建议封装一个“安全除法”节点，而不允许使用标准的除法运算符。
规则示例：
无
SMS_86：必须避免使用clocked activate
规则说明：
条件调用时，应用使用boolean activate，而不应使用clocked activate。
规则示例：
无
SMS_87：建议减少Assign操作符的使用。
规则说明：
推荐的解决方法：
减少修改结构体或数组某一个元素的操作；
缩小要赋值结构体或数组的大小，甚至直接拆成变量赋值；
手写代码引入指针，修改后传址调用。
规则示例：

图 34  通过对Assign操作符隐含输入的判断简化生成代码
SMS_88：SCADE SUITE模型中建议尽可能减少会生成memcpy代码的高级操作符（结构/数组运算符，Higher Order）的使用。
规则说明：
该规则是对SCADE SUITE模型中高级操作符（结构/数组运算符，Higher Order）使用的限制。SCADE SUITE中的高级操作符会生成memcpy，影响代码效率，为了提高性能，应尽可能的少用高级操作符。
规则示例：
如下图35使用高级操作符处理的数据可以用图36的If-Block块来处理。

图 35  通过结构/数组运算符，Higher Order操作符来处理数据

图 36 通过If-Block块来处理数据
SMS_89：SCADE模型中必须不能插入手写代码。
规则说明：
该规则禁止在SCADE模型中插入手写代码，以保持模型设计与生成代码的一致性和可追溯性。
规则示例：
无
SMS_90：SCADE SUITE操作符的调用深度必须小于10。
规则说明：
该规则是对模型分层架构设计的约束。SCADE SUITE中操作符表示功能单元，操作符的调用直观表现为包含和被包含的关系，根操作符是SCADE SUITE模型项目的顶层入口，所有的子功能操作符均直接或间接被根操作符调用，这个调用的最长路径应小于10。
规则示例：
如下图37所示，左侧调用深度为9符合，右侧调用深度为10不符合要求。

图 38  SCADE SUITE调用深度说明
SMS_91：SCADE模型中，使用的字符串必须以“\x00”结尾。
规则说明：
该规则是对SCADE模型中使用字符串的约束。SCADE中字符串以“\x00”为结束标识，如果不手动添加“\x00”，是不会自动添加结束符的，为了防止字符串的使用问题，需要手动添加“\x00”。
规则示例：
如图39所示，使用的字符串需要手动添加结束符“\x00”。对于固定长度的字符串，“\x00”后面的剩余位只需要填充位，无视其内容。

图 39  SCADE使用的字符串以“\x00”结尾
SMS_92：SCADE SUITE模型中进行条件判断时，当模型的输入都比较简单时(例如:输入是值变量)，建议使用If..Then..Else操作符；当模型的输入比较复杂时(例如:输入是Node操作符，或输入含有大数据运算)，建议使用If..Block块。
规则说明：
该规则是对SCADE SUITE模型中条件判断操作符的使用建议。使用
If..Then..Else操作符时，无论条件是否满足，其输入所包含的运算或操作符都需要执行一遍；而使用If..Block块时，只有满足条件时，输入所包含的运算或操作符才需要执行一遍。因此，当模型的输入比较复杂时(例如:输入是Node操作符，或输入含有大数据运算)，建议使用If..Block块。
规则示例：
从下面两张图40和41的对比可以清楚的看到，当判断逻辑的输入中带有复杂的自定义操作符，使用If Then Else操作符时，“Parallelism”操作符的运算在判断逻辑之前，无论是否满足条件，此操作符都需要执行；而使用
If Block块时，“Parallelism”操作符的运算只在满足条件的分支执行，这样设计可以提高生成代码的效率。

图 40  If..Then..Else操作符输入含自定义操作符时的生成代码

图 41   If..Block块输入含自定义操作符时的生成代码
SMS_93：SCADE SUITE模型中进行分支判断时，当模型的输入都比较简单时(例如:输入是值变量)，建议使用Case操作符；当模型的输入比较复杂时(例如:输入是自定义操作符，或输入含有大数据运算)，建议使用When Block块。
规则说明：
该规则是对SCADE SUITE模型中分支判断操作符的使用建议。使用Case操作符时，无论条件是否满足，其输入所包含的运算或操作符都需要执行一遍；而使用When Block块时，只有满足条件时，输入所包含的运算或操作符才需要执行一遍。因此，当模型的输入比较复杂时(例如:输入是自定义操作符，或输入含有大数据运算)，建议使用When Block块。
规则示例：
从下面两张图42和43的对比可以清楚的看到，当判断逻辑的输入中带有复杂的自定义操作符，使用Case操作符时，“Counter”操作符的运算在判断逻辑之前，无论是否满足条件，此操作符都需要执行；而使用When Block块时，“Counter”操作符的运算只在满足条件的分支执行，这样设计可以提高生成代码的效率。

图 42  Case操作符输入含自定义操作符的生成代码

图 43  If..Block块输入含自定义操作符的生成代码

SMS_94：IfBlock条件和状态机迁移条件中建议不出现逻辑运算符；条件较复杂时，应定义bool型局部变量，并通过操作符完成逻辑搭建。
规则说明：
将复杂条件封装为bool型局部变量，有助于提高画布的可读性和可维护性。
规则示例：无
SMS_95：累加、累减运算必须使用数据溢出保护。
规则说明：
对于累加、累减运算，应根据硬件情况考虑数据是否会溢出，并针对性的进行安全保护。
规则示例：
无
SMS_96：导入操作符必须是无耦合的（导入操作符的行为不依赖运行环境：比如调用了某些第三方的库、依赖于特定的硬件），且不能有状态（导入操作符的输出只受输入影响，而不受其历史运行情况影响）。
规则说明：
原则上应避免使用导入操作符，并严格要求导入操作符必须符合C4961002-JH-SCS-01《APU FADEC软件编码标准（C语言）》。
规则示例：
无
建模约束
无建模约束。
补充规则
SMS_97：模块大小必须保证模块图标清晰可见且可识别。
规则说明：模块大小需要保证模块名称与参数等信息完整显示。
规则示例：

图 44  模块大小错误示例

图 45  模块大小正确示例
SMS_98：画布必须写批注。
规则说明：每个画布上需要添加批注，内容包括标题、作者、版本与功能描述。
规则示例：

图 46  画布批注示例
SMS_99：模块必须布置为输入端在左侧、输出端在右侧。
规则说明：Input应位于图左侧，但可为避免信号交叉而移动；Output应位于图右侧，但可为避免信号交叉而移动
规则示例：无
SMS_100：模型画布大小必须在A3纸大小范围内。
规则说明：模型画布大小按照竖向A3纸大小限制；根据模型大小可新建多个画布。
规则示例：
无
SMS_101：模块和信号线建议避免重叠或交叉。
规则说明：模块、模块名、模块注释、注释和信号标签不应重叠；信号线不应与模块、模块名、模块注释、注释、其他信号线或信号标签重叠，也不应与其他信号线相交。
规则示例：

图 47  错误示例

图 48  正确示例
SMS_102：运算符的输入必须不能超过两个。
规则说明：加/减Sum模块输入不应超过个、乘/除Product模块输入不应超过两个。
规则示例：
图 49  错误示例

图 50  正确示例
SMS_103：逻辑比较符的位置关系必须与需求一致。
规则说明：变量比较顺序须与需求一致，比如a>b，a在b上；变量与常量或可调参数比较，遵循变量在上，常量在下。
规则示例：

图 51  正确示例
SMS_104：有输入输出关系的operator之间必须通过连线明确相关性。
规则说明：在同一张画布中，两个有输入输出关系的operator必须至少有一条信号线连接；输出反馈到输入的情况也至少有一条信号线
规则示例：
图 52  错误示例

图 53  正确示例
SMS_105：条件控制模块的使用必须设定默认分支
规则说明：
if必须配else，Switch Case必须带default
规则示例：
无。
SMS_106：模型中所有参数建议非必要不设置default值。
规则说明：
仅在功能和初始化需求明确要求时设置参数的default值。
规则示例：无
SMS_107：模型中所有参数建议非必要不设置last值。
规则说明：
仅在功能和状态保持需求明确要求时设置参数的last值。
规则示例：无
附表
附表1：false
附表2：false



========== DOCX: E:\02_ECB\03_建模标准\06_群策群力\提案_建模标准自动化核查.docx ==========
mtime=2026-08-20 16:29 size=13.9KB
ECB 建模标准自动化核查提案
—— 基于 SCADE Python 规则脚本的建模标准核查自动化
提案主题：将《APU FADEC 软件建模标准》的人工逐条比对，改造为基于 SCADE Python 规则的自动化核查
提案类型：优化改进；提案日期：2026-08-18
说明：本提案以“该工作尚未完成、拟立项实施”的立场撰写；文中引用的自动化率、数据字典嵌入、用例测试等数据，来自前期已完成的脚本原型（见第三章证据图），作为可行性与预期效果的验证依据。
目录
 TOC \o "1-2" \h \u Update field to see table of contents
第一章 提案背景
1.1 航空软件的安全属性与适航要求
以发动机控制（FADEC）为代表的航空嵌入式软件运行在安全关键系统中，其失效可能直接危及飞行安全。因此，以 DO-178C（《机载系统和设备合格审定中的软件考虑》）为代表的适航体系对软件开发提出了严苛要求：不仅要求最终产品正确，更要求开发过程受控、可证明、可追溯——软件质量的保证必须体现在过程与文档中，而不只是代码本身。
1.2 基于模型的开发：模型即核心交付物
为满足上述要求，航空软件工程普遍采用基于模型的开发方式（MBD）。以 SCADE Suite 为代表的建模工具，将软件需求以图形化模型表达，并可自动生成符合适航要求的嵌入式 C 代码。在这一模式下，模型不仅是设计文档，更是实现的源头——模型的正确性、一致性与可维护性，直接决定了最终软件的质量与适航符合性。
【图 1 占位】此处粘贴截图：SCADE 建模 → 代码生成 → 集成验证的开发流程示意
图 1 SCADE 基于模型的开发流程示意
1.3 建模标准的由来与意义
工程模型通常由多人、多模块、长周期协作完成。若无统一约束，不同工程师产出的模型在命名、数据类型、注释、追溯等方面会出现风格差异甚至语义冲突，给评审、集成、复用与维护带来巨大成本，也难以向适航审查方证明开发过程受控。为此，航空软件工程实践普遍将安全性与可审查性的要求以成文规则形式显性化，订立建模标准——这正是《APU FADEC 软件建模标准》的由来与意义。
1.4 核查成为新的瓶颈
ECB 工程据此订立《APU FADEC 软件建模标准》，共 107 条规则，覆盖命名、数据类型、注释、追溯与派生等章节，并规定模型交付前必须逐条核实。但在 434 个模型文件、数以万计的检查对象面前，人工逐条比对已逼近人力物理极限——效率、漏检、一致性、可追溯性问题随之而来，这正是本提案要解决的课题。
第二章 现状及问题
2.1 工作背景与工程规模
标准共 107 条规则（SMS_1 ~ SMS_108 区间），覆盖命名、数据类型、注释、追溯与派生、其他建模约束、补充要求等章节，要求模型交付前逐条核实、确认无违反项。
检查对象为 ECB SCADE 工程，规模为 434 个 .xscade 模型文件，涵盖系统顶层、各功能模块（COR/FM/ISM/OSM/SM 等）及多个周期任务（5ms/20ms/200ms），包含：传感器声明 186 个；操作符文件 402 个，输入/输出接口名称累计 4000+ 个；类型声明、结构体、枚举、状态机、表达式数以万计；画布几何元素（方程块、连线）3 万余个。
【图 2 占位】此处粘贴截图：标准文档目录/规则条目
图 2 《APU FADEC 软件建模标准》规则条目示例
【图 3 占位】此处粘贴截图：ECB 工程模型目录结构
图 3 ECB SCADE 工程目录结构
2.2 现行做法：人工逐条比对
当前核查流程为：由人工对照标准正文，从 SMS_1 到最后一条规则，在 ECB 工程中逐条、逐对象地查找违规项并修正。具体包括四个步骤：① 打开标准文档，逐条阅读规则要求；② 在 SCADE 工程中浏览相应对象，凭人工判断是否符合；③ 记录违规对象与位置，交建模人员修改；④ 修改后再次人工复查，直至通过。
2.3 存在的问题
（1） 工作量巨大，占用大量工程周期
107 条规则 × 434 个模型文件 × 每个文件内数十至数百个检查对象，比对工作量呈数量级放大。仅以接口名称核对一项为例，需要把 4000+ 个输入/输出名称与标准要求逐一对齐，人工核查以“周”为单位计，且每条规则都要重复一遍相同的全量浏览动作。
（2） 记忆类规则人工核查必然漏检
标准中的多项规则依赖外部数据支撑：命名必须符合数据字典（当前 1500+ 条新名称、200+ 条故障代码）；缩写必须符合英文单词简写表。这些条目远超人工记忆能力，人工核查时只能抽查部分名称，“应该查字典而没查”“查了旧版本字典”等情况难以避免，属于系统性漏检风险，而非个例疏忽。
（3） 结果受个人主观与状态影响，稳定性差
同一违规，不同的人可能给出不同判定（尤其命名、注释、布局类规则）；同一个人在不同时间检查同一对象，也可能得出不同结论。核查结果因人、因时、因次而异，无法保证每次都一致。
（4） 无法覆盖全部对象，存在检查盲区
人工浏览模型时，视线集中在画布可见部分与常用操作符上。表达式内部的数字字面量、类型声明的细节属性、隐藏的接口、跨文件的同名变量等，往往成为盲区。实际上，前期的工程扫描已发现：仅“非零数字字面量”一类对象，就在 40 个文件中发现 105 处涉及（其中部分是标准明确禁止的形式）；这类问题靠人工逐画布查找，基本不可能找全。
【图 4 占位】此处粘贴截图：工程扫描发现的违规示例（非零数字字面量）
图 4 工程扫描发现的违规示例
（5） 无检查记录，结果不可复现、不可追溯
人工检查过程没有结构化记录，无法回答“哪条规则在哪个文件核查过、结论是什么、依据是什么”。标准版本更新（历次已发生 7.30 → 8.x 的重编号调整）后，需要全量重新核查一遍，前次成果难以复用。
（6） 标准更新后核查成本重复投入
标准已多次改版（编号体系、条目内容均有调整）。每改一版，人工核查的“全量重做”成本都再次发生，长期来看是不可持续的投入方式。
2.4 小结
人工逐条比对在规则数量、对象规模、记忆依赖三重压力下，已经超出了人力可稳定承载的范围。问题本质不是“人不够细心”，而是检查规模与记忆依赖超出了人工方式的物理上限——效率低、漏检多、结果不稳定、无记录。
第三章 改进措施
3.1 总体思路
利用 SCADE Suite 2024 R2 自带的 Python 规则检查接口（Metrics and Rules Checker），将标准中的每一条规则实现为一段可执行的检查脚本；由工具在工程全量对象上自动执行检查，输出违规对象、位置与原因。人工从“逐条比对”降级为“复核工具结论 + 处理少量需要人工判断的规则”。前期已按此思路完成脚本原型并验证可行，本提案即在此基础上正式立项、固化流程并持续完善。
【图 5 占位】此处粘贴截图：规则检查器运行界面/脚本执行（含 exe 执行文件）
图 5 规则检查器执行环境
3.2 前期验证成果
（1） 自动化覆盖率约 74%
标准 107 条规则中，已完成脚本化 79 条，自动化率约 74%；其余 28 条（设计权衡类、画布审美类、需外部信息类）经评估无法可靠自动判定，保留人工核查。自动化规则的判定口径严格依据标准正文，不把不可靠的判定伪装成强制结论。
（2） 数据字典、缩写表直接嵌入脚本
脚本已将数据字典（1514 个名称 + 216 个故障代码）内嵌为可执行判据：凡模型中的接口名称、传感器名称等，自动与字典比对，不匹配即报告，并指出具体名称与位置。缩写检查同样内嵌。由此解决了人工核查“记不住、查不全”的根本问题，实现查漏补缺——工具在这一点上天然优于人工。
【图 6 占位】此处粘贴截图：数据字典内嵌脚本的数据块
图 6 数据字典内嵌脚本数据块
（3） 检查方式分级，人工只处理必要部分
检查方式
规则数
说明

全自动判定
多数
明确违规/合规，工具直接下结论

半自动（自动筛查 + 人工复核）
少量
工具给出候选清单，人工确认

纯人工
28 条
设计权衡、几何美观等，工具不做自动断言

表 1 检查方式分级
（4） 已建立用例测试与工程验证机制
为 79 条已脚本化规则建立 179 个离线用例（覆盖明确违规、明确合规、明确例外），可回归、可复现；对真实 ECB 工程 434 个文件做过全量只读扫描验证，解析零错误，几何类规则脚本解析数量与工程实际完全一致；已沉淀《SCADE 规则开发知识沉淀》文档，记录 API 实证结论、常见失败模式与修复方法，后续开发可直接复用。
【图 7 占位】此处粘贴截图：离线用例回归运行结果（通过/失败）
图 7 离线用例回归结果
（5） 版本管理规范
脚本按“文件族 + 版本号”管理，修改只升版不覆盖，全部历史版本可回溯；每轮更新有据可查。
3.3 具体实施设想
① 规则脚本全量覆盖：以 8.7 版标准编号为基准，补齐/校正全部可自动化规则；对已实现规则随标准版本同步维护（标准已多次改版，脚本维护纳入常态工作流）。
② 数据字典外部化与自动同步：当前字典以数据块形式内嵌脚本，下一步封装为生成工具，字典 Excel 更新后自动重新生成脚本数据块，杜绝“字典过期导致误报”。
③ 固定回归门槛：每次规则修改必须通过离线用例回归 + 真实工程实测（重点核查“是否报、是否误报、是否卡死、连续两轮结果是否一致”四项）。
④ 形成标准检查流程：模型交付前，运行规则检查器输出报告 → 违规清单按文件/规则归档 → 建模人员整改 → 复检闭环，检查记录留存备查。
⑤ 持续扩大自动化边界：对当前 28 条纯人工规则逐条评估自动化可能性，能可靠自动化的逐步纳入，人工部分逐步收窄。
⑥ 知识复用：基于已沉淀的 API 知识与失败模式库，后续规则新增/改版时按“规则规格 → 代码生成 → 静态校验 → 回归测试”的路径快速实现。
【图 8 占位】此处粘贴截图：检查报告输出/违规清单归档示例
图 8 检查报告输出示例
3.4 风险与对策
风险
对策

自动化判定与人工理解有出入（部分规则表述模糊）
严格执行“不可靠不伪装”原则：模糊规则降级为半自动/人工复核，并对照标准正文逐条评审判定口径

标准再改版导致脚本失效
数据字典生成工具 + 规则规格化 + 回归用例，把改版成本限制在脚本维护层面

工具误报/漏报可能被误当最终结论
明确流程定位：工具结论必须经人工复核后生效，工具只做“全量筛查 + 定位”，不替代最终责任判定

表 2 风险与对策
【图 9 占位】此处粘贴截图：规则脚本代码片段（证据）
图 9 规则脚本代码片段
第四章 改进效果
4.1 预期效果对比
维度
现状（人工）
改进后（脚本自动化）

检查周期
以周计，全量重做
分钟级完成全工程扫描，随时可运行

覆盖率
受注意力限制，存在盲区
全量对象逐一遍历，零遗漏遍历

字典/缩写核对
依赖记忆，必然漏检
内嵌 1500+ 条目自动比对，100% 覆盖

判定一致性
因人因次而异
同一规则同一口径，结果稳定可复现

检查记录
无结构化记录
每次运行自动生成报告，可追溯、可审计

标准改版成本
全量人工重查
仅需更新脚本与回归用例，成本大幅下降

人力投入
核查为主，占用大量时间
人力聚焦“复核 + 整改 + 少数人工规则”

表 3 预期效果对比
4.2 核心价值
本方案的核心价值概括为四点：提效——检查周期从周级降至分钟级，随时可运行；查漏——全量遍历与字典比对，找出人工找不出的问题；可靠——确定性判定、可复现、有记录；可持续——标准改版成本低，长期可复用。
【图 10 占位】此处粘贴截图：检查执行耗时对比（人工 vs 工具）
图 10 检查执行耗时对比
【图 11 占位】此处粘贴截图：检查报告/质量记录归档示例
图 11 检查报告与归档记录

