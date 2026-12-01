
========== XLSX: E:\01_FADEC\03_航电联调\01_接口文档\FADEC外部控制接口-20260205(3).xlsx ==========
mtime=2026-09-16 15:05 size=23.3KB
SHEETS: FADEC_Input | FADEC_Output | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] FADEC_Input  rows_xml=58 ----
R1: 离散输入 | 变量名 | 信号范围 | 变量定义 | 枚举值 | 备注 | 针脚 | 备注
R2: Starter BITE 1 | Ground=True；Open=False； | 起动机自检信号1 | 0000 正常
0100 ESC Heatsink Hot
1010 Starter Phase Short Circuit
0110 Starter Motor Low Voltage
0001 正常
0101 fan does not work
1101 Fuel Fileter Impending Blockage
0011 Fuel Filter Press Open Circuit
1011 Fuel Phase Short Circuit
0111 Starter Motor Overtemp
1111 正常 | 起动机BITE1~4 | 改为RS422
R3: Starter BITE 2 | Ground=True；Open=False； | 起动机自检信号2 | 起动机BITE1~4 | 改为RS422
R4: Starter BITE 3 | Ground=True；Open=False； | 起动机自检信号3 | 起动机BITE1~4 | 改为RS422
R5: Starter BITE 4 | Ground=True；Open=False； | 起动机自检信号4 | 起动机BITE1~4 | 改为RS422
R6: START Command | +28V=True；Open=False； | 起动指令 | 1 START指令打开
0 START指令关闭 | APU启动 | J2-X
R7: Master Switch OFF (Stop) | +28V=True；Open=False； | 停车指令 | 1 STOP指令打开
0 STOP指令关闭 | APU主开关OFF | J2-E
R8: Emergency Stop | Ground=True；Open=False； | 紧急停车指令 | 1 紧急停车指令打开
0 紧急停车指令关闭 | 应急停止开关 | J2-G

---- SHEET[1] FADEC_Output  rows_xml=50 ----
R1: 离散输出 | 变量名 | 配置 | 标准/标称额定值@28VDC/25℃ | 最大电流 | 变量定义 | 枚举值 | 备注 | 针脚 | 备注
R2: Starter Enable | +28V=True；Open=False； | 0.2A | 2.0A | 起动器使能 | 1 起动器使能
0 起动器未使能 | 起动机使能 | J1-L/J1-A
R3: Exciter | +28V=True；Open=False； | 3.0A | 5.0A | 点火激励器 | 1 点火激励器点火
0 点火激励器未点火 | 点火系统 | J1-M/J1-N | 界面显示模拟量转化为TRUE/FALSE
R4: Start Output | +28V=True；Open=False； | 0.2A | 2.0A | 起动状态输出信号 | 1 起动器上电
0 起动器未上电 | 信号电气接口 | J2-N
R5: Fuel Valve 1 | +28V=True；Open=False； | 1.0A | 2.0A | 主燃油电磁阀 | 1 阀门打开
0 阀门关闭 | 主燃油截止阀 | J1-n/J1-g | 界面显示模拟量转化为TRUE/FALSE
R6: Fuel Valve 2 | +28V=True；Open=False； | 1.0A | 2.0A | 预燃油电磁阀 | 1 阀门打开
0 阀门关闭 | 预燃油截止阀 | J1-R/J1-S | 界面显示模拟量转化为TRUE/FALSE
R7: Anti-Surge Valve | +28V=True；Open=False； | 1.0A | 2.0A | 防喘阀 | 1 阀门关闭
0 阀门打开 | 防喘阀 | J1-P/J1-x | 界面显示模拟量转化为TRUE/FALSE
R8: +28V FUEL SENSOR EXCITE | +28V=True；Open=False； | 1.0A | 2.0A | +28V传感器激励 | 1 输出激励信号
0 无激励信号 | 燃油/滑油滤堵塞信号器激励 | J1-m/J1-g | 界面显示1/0改为TREU/FALSE


========== XLSX: E:\01_FADEC\03_航电联调\01_接口文档\FADEC模型总输入输出接口 9.23.xlsx ==========
mtime=2026-09-23 17:55 size=16.1KB
SHEETS: Sheet1 | Sheet2 | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] Sheet1  rows_xml=17 ----
R1: 端口号 | 端口名称 | Simulink 类型 | 生成 C 类型 | 采样周期 s | 初始值 | 所属模块 | 含义 | C 接口字段 | Simulink模块接口映射
R2: 1 | StartOutput | boolean | boolean_T | 0.005 | 共用 | 共用起动输出指令，送至 ESC 与回采模块 | FADECSystem_U.StartOutput | io.StartOutput; esc.Start_Output
R3: 2 | StarterEnable | boolean | boolean_T | 0.005 | 共用 | 共用起动使能，同时送至 APU、ESC 的两路使能和回采模块 | FADECSystem_U.StarterEnable | apu.startEnable1; io.StarterEnable; esc.STR_ENA; esc.Starter_Enable
R4: 3 | TappedCmd | boolean | boolean_T | 0.005 | 共用 | 共用引气指令，送至 ESC 和回采模块整数指令编码需按测试台协议约定 | FADECSystem_U.TappedCmd | io.TappedCmd; esc.Tapped_CMD
R5: 4 | FuelCmd | single | real32_T | 0.005 | 共用 | 共用燃油执行器指令，送至 ESC 和回采 wfma与 APU_WF 燃油流量分开 | FADECSystem_U.FuelCmd | io.wfma; esc.Fuel_CMD
R6: 5 | IDA_CMD_A | boolean | boolean_T | 0.02 | door | 风门命令编码高位 A，与 B、C 组成三位命令 | FADECSystem_U.IDA_CMD_A | door.DOOR_CMD_A
R7: 6 | IDA_CMD_B | boolean | boolean_T | 0.02 | door | 风门命令编码中位 B | FADECSystem_U.IDA_CMD_B | door.DOOR_CMD_B
R8: 7 | IDA_CMD_C | boolean | boolean_T | 0.02 | door | 风门命令编码低位 C | FADECSystem_U.IDA_CMD_C | door.DOOR_CMD_C

---- SHEET[1] Sheet2  rows_xml=38 ----
R1: 端口号 | 端口名称 | Simulink 类型 | 生成 C 类型 | 采样周期 s | 所属模块 | 含义 | C 接口字段 | 模块接口映射
R2: 1 | IDA_POS_A | boolean | boolean_T | 0.02 | door | 风门位置编码 A | FADECSystem_Y.IDA_POS_A | door.IDA_POS_A
R3: 2 | IDA_POS_B | boolean | boolean_T | 0.02 | door | 风门位置编码 B | FADECSystem_Y.IDA_POS_B | door.IDA_POS_B
R4: 3 | IDA_POS_C | boolean | boolean_T | 0.02 | door | 风门位置编码 C | FADECSystem_Y.IDA_POS_C | door.IDA_POS_C
R5: 4 | APU_NG_pct（转成Hz） | single | real32_T | 0.005 | apu | APU 转速百分比输出 | FADECSystem_Y.APU_NG_pct | apu.APU_NG_pct
R6: 5 | APU_NG2_Hz | single | real32_T | 0.005 | apu | 第二路转速频率输出，Hz；与 rpm 的换算按模型传感器系数 | FADECSystem_Y.APU_NG2_Hz | apu.APU_NG2_Hz
R7: 6 | APU_EGT1mv | single | real32_T | 0.005 | apu | 第一路 EGT 热电偶毫伏模拟值 | FADECSystem_Y.APU_EGT1mv | apu.APU_EGT1mv
R8: 7 | APU_EGT2mv | single | real32_T | 0.005 | apu | 第二路 EGT 热电偶毫伏模拟值 | FADECSystem_Y.APU_EGT2mv | apu.APU_EGT2mv


========== XLSX: E:\01_FADEC\03_航电联调\04_数据组包\RS485收发帧定义_v0.3.1_20261019.xlsx ==========
mtime=2026-10-19 11:52 size=27.4KB
SHEETS: 开发板接收帧 | 开发板发送帧 | 协议与标定 | SCI-A故障注入

---- SHEET[0] 开发板接收帧  rows_xml=0 ----

---- SHEET[1] 开发板发送帧  rows_xml=0 ----

---- SHEET[2] 协议与标定  rows_xml=0 ----

---- SHEET[3] SCI-A故障注入  rows_xml=0 ----


========== XLSX: E:\01_FADEC\03_航电联调\04_数据组包\信号定义_定稿.xlsx ==========
mtime=2026-09-24 09:22 size=13KB
SHEETS: 输出 | 输入 | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] 输出  rows_xml=38 ----
R1: 信号名称 | 类型 | 单位 | 放大倍数 | 底软通道号
R2: RS422RevBuf | uint32 | 不适用
R3: APU_NG1_Hz | uint16 | Hz | 1
R4: APU_NG2_Hz | uint16 | Hz | 1
R5: APU_EGT1mv | uint16 | mV | 1000
R6: APU_EGT2mv | uint16 | mV | 1000
R7: FuelValue1Voltage | uint16 | V | 1000
R8: FuelValue1Current | uint16 | mA | 10

---- SHEET[1] 输入  rows_xml=17 ----
R1: 11 | 底软通道号
R2: RS422SendBuf | uint32
R3: FuelCmd | float32
R4: DiscOutByte1 | uint8 | FuelValue1 | boolean | 1
R5: FuelValue2 | boolean | 2
R6: StartOutput | boolean | 3
R7: Exciter | boolean | 4
R8: AntiSurgeValue | boolean | 5


========== XLSX: E:\01_FADEC\05_FADEC补充覆盖率\新的\需求清单.xlsx ==========
mtime=2026-11-16 16:53 size=11.4KB
SHEETS: Sheet1 | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] Sheet1  rows_xml=17 ----
R1: 名称 | 3s文件 | 责任人 | 完成仿真时间 | HLR | 3s文件
R2: FlightNumberProcessed | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3662
C4961002-GF-HLR-01-3663
C4961002-GF-HLR-01-3664
C4961002-GF-HLR-01-3666
C4961002-GF-HLR-01-3667
C4961002-GF-HLR-01-3668
C4961002-GF-HLR-01-3670
C4961002-GF-HLR-01-3671
C4961002-GF-HLR-01-3672
C4961002-GF-HLR-01-4963
C4961002-GF-HLR-01-4970
C4961002-GF-HLR-01-4969
C4961002-GF-HLR-01-4968
C4961002-GF-HLR-01-4967
C4961002-GF-HLR-01-4966
C4961002-GF-HLR-01-4965
C4961002-GF-HLR-01-4964 | FlightNumberProcessed.sss
R3: MachNumberValueProcessed | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3646
C4961002-GF-HLR-01-3647
C4961002-GF-HLR-01-3648
C4961002-GF-HLR-01-1517
C4961002-GF-HLR-01-1537
C4961002-GF-HLR-01-1540
C4961002-GF-HLR-01-1544
C4961002-GF-HLR-01-1398
C4961002-GF-HLR-01-5074 | MachNumberValueProcessed.sss
R4: FuelCommand | 特尼格尔 | 46331 | C4961002-GF-HLR-01-2023
C4961002-GF-HLR-01-2026
C4961002-GF-HLR-01-2027
C4961002-GF-HLR-01-4366
C4961002-GF-HLR-01-2411
C4961002-GF-HLR-01-2429
C4961002-GF-HLR-01-2469
C4961002-GF-HLR-01-2481
C4961002-GF-HLR-01-2523
C4961002-GF-HLR-01-2441
C4961002-GF-HLR-01-2316
C4961002-GF-HLR-01-4846 | FuelCommand.SSS
R5: FuelCtrLoopSelServoCmd | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3138
C4961002-GF-HLR-01-3140
C4961002-GF-HLR-01-3141
C4961002-GF-HLR-01-3142
C4961002-GF-HLR-01-3631
C4961002-GF-HLR-01-3143
C4961002-GF-HLR-01-3145
C4961002-GF-HLR-01-3146
C4961002-GF-HLR-01-3147
C4961002-GF-HLR-01-4580 | FuelCommand.SSS
R6: IgnitionCommand | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3057
C4961002-GF-HLR-01-3058
C4961002-GF-HLR-01-3059
C4961002-GF-HLR-01-3060
C4961002-GF-HLR-01-3061 | FuelCommand.SSS
R7: LightOffCheck | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3049 | FuelCommand.SSS
R8: ManifoldFillCommand | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3035
C4961002-GF-HLR-01-4650
C4961002-GF-HLR-01-4652
C4961002-GF-HLR-01-4651
C4961002-GF-HLR-01-4649
C4961002-GF-HLR-01-3034
C4961002-GF-HLR-01-3033 | FuelCommand.SSS


========== XLSX: E:\01_FADEC\05_FADEC补充覆盖率\新的\高级需求.xlsx ==========
mtime=2026-11-16 16:59 size=474.6KB
SHEETS: TempDeriveExcel

---- SHEET[0] T  rows_xml=0 ----

---- SHEET[1] sheet2.xml  rows_xml=0 ----


========== XLSX: E:\01_FADEC\05_FADEC补充覆盖率\HLR-TC-TEST.xlsx ==========
mtime=2026-11-02 10:17 size=76.5KB
SHEETS: Sheet1 | Sheet2 | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] Sheet1  rows_xml=21 ----
R1: 213 | 123
R2: FuelCommand | 特尼格尔 | 46331 | C4961002-GF-HLR-01-2023
C4961002-GF-HLR-01-2026
C4961002-GF-HLR-01-2027
C4961002-GF-HLR-01-4366
C4961002-GF-HLR-01-2411
C4961002-GF-HLR-01-2429
C4961002-GF-HLR-01-2469
C4961002-GF-HLR-01-2481
C4961002-GF-HLR-01-2523
C4961002-GF-HLR-01-2441
C4961002-GF-HLR-01-2316
C4961002-GF-HLR-01-4846
R3: FuelCommandControl | 特尼格尔 | 46331 | Derived model.
Rationale:System architecture design needs.
R4: FuelCtrLoopSelServoCmd | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3138
C4961002-GF-HLR-01-3140
C4961002-GF-HLR-01-3141
C4961002-GF-HLR-01-3142
C4961002-GF-HLR-01-3631
C4961002-GF-HLR-01-3143
C4961002-GF-HLR-01-3145
C4961002-GF-HLR-01-3146
C4961002-GF-HLR-01-3147
C4961002-GF-HLR-01-4580
R5: IgnitionCommand | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3057
C4961002-GF-HLR-01-3058
C4961002-GF-HLR-01-3059
C4961002-GF-HLR-01-3060
C4961002-GF-HLR-01-3061
R6: LightOffCheck | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3049
R7: ManifoldFillCommand | 特尼格尔 | 46331 | C4961002-GF-HLR-01-3035
C4961002-GF-HLR-01-4650
C4961002-GF-HLR-01-4652
C4961002-GF-HLR-01-4651
C4961002-GF-HLR-01-4649
C4961002-GF-HLR-01-3034
C4961002-GF-HLR-01-3033
R8: StarterSpeedCommandControl | 特尼格尔 | 46331 | C4961002-GF-HLR-01-2046
C4961002-GF-HLR-01-4705
C4961002-GF-HLR-01-4702
C4961002-GF-HLR-01-4384
C4961002-GF-HLR-01-5081

---- SHEET[1] Sheet2  rows_xml=3712 ----
R1: 需求号 | 验证位置
R2: C4961002-GF-HLR-01-4799 | C909_APU_FADEC_APP_HLR_TC_401.xlsx:case001
R3: C4961002-GF-HLR-01-2826 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case001
R4: C4961002-GF-HLR-01-2858 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case002
R5: C4961002-GF-HLR-01-2859 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case003
R6: C4961002-GF-HLR-01-2860 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case004
R7: C4961002-GF-HLR-01-2862 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case005
R8: C4961002-GF-HLR-01-2863 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case006


========== XLSX: E:\02_ECB\03_建模标准\03_标准与配套文档\ECB项目英文单词简写表.xlsx ==========
mtime=2026-08-05 14:51 size=30.4KB
SHEETS: 表1-缩略语字典 | 表2-单词字典 | 表3-下标类变量字典 | 填写规则 | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] 表1-缩略语字典  rows_xml=67 ----
R1: 缩略语 | 英文全称 | 中文名称
R2: AFSV | Airplane Fuel Solenoid Valve | 飞机供油阀继电器
R3: APU | Auxiliary Power Unit | 辅助动力装置
R4: ARI | Aeronautical Radio Incorporated | 航空无线电公司
R5: ASG | Auxiliary Starter/Generator | 辅助起动机/发电机
R6: BAV | Bleed Air Valve | 引气阀
R7: BCV | Bleed Control Valve | 引气控制阀
R8: BIT | Built-In Test | 机内自检测

---- SHEET[1] 表2-单词字典  rows_xml=182 ----
R1: 英文全称 | 替换词 | 英文简称 | 中文含义 | 疑似问题/建议
R2: Accel | Accl | 加速度/加速 | 不同颜色色块含义
R3: Accuracy | Accu | 精度 | 原变量中疑似拼写错误的单词
R4: Accure | Accu | 准确/精确 | 疑似拼写错误，应为 Accurate 或 Accuracy。若表示精度，推荐用Accu。 | 针对大写I或大写O开头的单词，修改了英文简称
R5: Adjust | Adj | 调整/校准 | 大写I或大写O开头的单词保留首字母的特例
R6: After | Aft | 之后/以后
R7: AirCraft | Acft | 飞行器/机体
R8: Altitude | Alt | 高度/海拔

---- SHEET[2] 表3-下标类变量字典  rows_xml=15 ----
R1: 下标变量 | 中文名称
R2: Qin | 进气流量
R3: Qc | 修正进气流量
R4: Kp | 比例系数
R5: Ki | 积分系数
R6: Kd | 微分系数
R7: Toil | 滑油温度
R8: Toilsg | 起动机滑油温度

---- SHEET[3] 填写规则  rows_xml=11 ----
R1: 项目 | 说明
R2: 命名规则 | 模型变量名中出现的表1范围内的缩略语必须全大写，其他单词按照表2写简写并首字母大写
R3: 简称规则 | 优先采用工程/控制软件中常见缩写，如 Cmd、Ctrl、Lim、Lwr、Upr、Fdbk、Freq、Temp、Prs、Curr、Volt、Pos、Sts、Err、Flt。
R4: 大小写规则 | 英文简称采用首字母大写的驼峰风格；常见缩写保留工程习惯，例如 Enable -> En，Command -> Cmd。
R5: 疑似错误 | 黄色行为原表已标色；浅橙行为额外发现的拼写、连写或语义需确认项。
R6: 连写词处理 | ReadytoStart 建议拆为 Ready / To / Start，或统一写作 ReadyToStart；若保留短语，简称可用 RdyToStrt。
R7: 拼写建议 | Accure -> Accurate/Accuracy；Filte -> Filter；Seiral -> Serial；Essentail -> Essential；Iginition -> Ignition；Valide -> Valid；Reducting -> Reducing/Reduction。
R8: 注意 | 中文含义按控制、航空/动力系统、工程变量命名语境填写；若项目内已有标准缩写表，应以项目标准为准。


========== XLSX: E:\02_ECB\03_建模标准\03_标准与配套文档\附件-ECB数据字典-持续更新.xlsx ==========
mtime=2026-07-30 10:59 size=204.2KB
SHEETS: 附表1-数据字典 | 附表2-故障字典 | 附表3-故障数据记录表 | _xlnm._FilterDatabase | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] 附表1-数据字典  rows_xml=2019 ----
R1: 序号 | 数据名称 | 新名称（符合建模标准） | 数据类型 | 中文释义 | 信号分类 | 初始值 | 单位 | 任务分配 | 备注 | 设备需求C版
R2: 1 | P_20msFilterA | P_FiltA20 | float32 | 20ms滤波系数A | 可调参数 | 0.4208 | N/A | 20ms
R3: 2 | P_20msFilterB | P_FiltB20 | float32 | 20ms滤波系数B | 可调参数 | -0.1584 | N/A | 20ms
R4: 3 | P_5msDPMax | P_DPUp | float32 | DP极值故障上限 | 可调参数 | 180 | kPa | 5ms
R5: 4 | P_5msDPMin | P_DPLow | float32 | DP极值故障下限 | 可调参数 | -10 | kPa | 5ms
R6: 5 | P_5msFilterA | P_FiltA5 | float32 | 5ms滤波系数A | 可调参数 | 0.6625 | N/A | 5ms
R7: 6 | P_5msFilterB | P_FiltB5 | float32 | 5ms滤波系数B | 可调参数 | 0.3249 | N/A | 5ms
R8: 7 | P_5msPTMax | P_PTUp | float32 | PT极值故障上限 | 可调参数 | 700 | kPa | 5ms

---- SHEET[1] 附表2-故障字典  rows_xml=218 ----
R1: 序号 | 故障名称 | 故障代码 | 故障计数器 | 采样时间(ms) | ECB运行状态（SL等级） | 备注 | 引气故障 | 任务分配
R2: 上电 | 待机 | 起动 | 稳态 | 冷转 | 停车 | 自检 | 综合SL
R3: 1 | ECU内部故障 | FC001 | 1 | 20 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 20ms | 4
R4: 2 | 转速1开路 | FC002 | 3 | 20 | 5 | - | - | - | - | - | 5 | 20ms | 5
R5: 3 | 转速1注入测试失败 | FC003 | 5 | 20 | - | - | 5 | 5 | 5 | 5 | - | 20ms | 5
R6: 4 | 转速1表决故障 | FC004* | 5 | 20 | - | - | - | 5 | 5 | - | - | 20ms | 5
R7: 5 | 转速1极值故障 | FC005 | 5 | 20 | - | 5 | 5 | 5 | 5 | 5 | - | 20ms | 5
R8: 6 | 转速2开路/短路 | FC006 | 3 | 20 | 5 | - | - | - | - | - | 5 | 20ms | 5

---- SHEET[2] 附表3-故障数据记录表  rows_xml=38 ----
R1: 序号 | 符号 | 名称 | 记录时机 | 分辨率 | 单位 | 备注
R2: 1 | N | APU转速 | 加电BIT | 1 | % | 见9.1.1.1.2节
R3: 2 | EGT | 排气温度 | 加电BIT | 3 | ℃ | 见9.1.1.2.2节
R4: 3 | P2 | 进口空气压力 | 加电BIT | 3 | kPa | 见9.1.1.8.2节
R5: 4 | T2 | 进口空气温度 | 加电BIT | 3 | kPa | 见9.1.1.6.2节
R6: 5 | - | 格林尼治时间 | 加电BIT | 10 | s | 见9.2.1.4.2.1节
R7: 6 | N | APU转速 | 故障确认后 | 1 | % | 见9.1.1.1.2节
R8: 7 | N1_Z-1注 | 前序周期转速1 | 故障确认后 | 1 | % | 见9.1.1.1.2节


========== XLSX: E:\02_ECB\02_PDI输入\03_文档与数据\附件-ECB数据字典-评审后修改.xlsx ==========
mtime=2026-07-21 09:41 size=111.7KB
SHEETS: 数据字典 | 故障总表 | 可调参数赋值20ms | 可调参数赋值5ms | _xlnm._FilterDatabase | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] 数据字典  rows_xml=865 ----
R1: 序号 | 数据名称 | 数据类型 | 中文释义 | 信号分类 | 初始值 | 单位 | 任务分配 | 备注
R2: P_20msFilterA | float32 | 20ms滤波系数A | 可调参数 | 0.4208 | N/A | 20ms
R3: P_20msFilterB | float32 | 20ms滤波系数B | 可调参数 | -0.1584 | N/A | 20ms
R4: P_AfaIdaDemArm | float32 | 风门空中开启指令角度 | 可调参数 | 100 | % | 20ms
R5: P_AfaIdaDemGrm | float32 | 风门地面开启指令角度 | 可调参数 | 66.7 | % | 20ms
R6: P_AfaIDAEFBLimit | float32 | IDA RVDT激励回采电压阈值 | 可调参数 | 0 | V | 20ms
R7: P_AfaIDALimitLower | float32 | IDA角度下限 | 可调参数 | -5 | ° | 20ms
R8: P_AfaIDALimitUpper | float32 | IDA角度上限 | 可调参数 | 50 | ° | 20ms

---- SHEET[1] 故障总表  rows_xml=159 ----
R1: 故障代码       | 含义 | SL等级 | 任务分配 | 引气失效故障
R2: FC001_1 | A/D数据转换故障 | 5 | 20ms
R3: FC001_2 | A/D数据转换精度错误 | 5 | 20ms
R4: FC001_3 | NVM读写错误 | 5 | 20ms
R5: FC001_4 | 中断处理 | 5 | 20ms
R6: FC002 | 转速1开路/短路 | 5 | 20ms
R7: FC003 | 转速1幅值低 | 5 | 20ms
R8: FC004 | 转速1表决故障 | 5 | 20ms

---- SHEET[2] 可调参数赋值20ms  rows_xml=118 ----
R1: G_In.P_AdjPara20ms. | = | ;
R2: G_In.P_AdjPara20ms. | = | ;
R3: G_In.P_AdjPara20ms. | = | ;
R4: G_In.P_AdjPara20ms. | = | ;
R5: G_In.P_AdjPara20ms. | = | ;
R6: G_In.P_AdjPara20ms. | = | ;
R7: G_In.P_AdjPara20ms. | = | ;
R8: G_In.P_AdjPara20ms. | = | ;

---- SHEET[3] 可调参数赋值5ms  rows_xml=95 ----
R1: G_In.P_AdjPara5ms. | = | ;
R2: G_In.P_AdjPara5ms. | = | ;
R3: G_In.P_AdjPara5ms. | = | ;
R4: G_In.P_AdjPara5ms. | = | ;
R5: G_In.P_AdjPara5ms. | = | ;
R6: G_In.P_AdjPara5ms. | = | ;
R7: G_In.P_AdjPara5ms. | = | ;
R8: G_In.P_AdjPara5ms. | = | ;


========== XLSX: E:\01_FADEC\05_FADEC补充覆盖率\新的\APU FADEC软件追溯数据(应用软件 HLR-TC-TP-TR).xlsx ==========
mtime=2026-11-16 10:31 size=211.7KB
SHEETS: HLR_TC_Matrix | TC_HLR_Matrix | 未追溯需求原因 | TC_TP_Matrix | TP_TC_Matrix | TP_TR_Matrix | TR_TP_Matrix | 追溯分析 | _xlnm._FilterDatabase | _xlnm._FilterDatabase | _xlnm._FilterDatabase | _xlnm._FilterDatabase | _xlnm._FilterDatabase | microsoft.com:RD | microsoft.com:Single | microsoft.com:FV | microsoft.com:CNMTM | microsoft.com:LET_WF | microsoft.com:LAMBDA_WF | microsoft.com:ARRAYTEXT_WF

---- SHEET[0] HLR_TC_Matrix  rows_xml=3779 ----
R1: 需求号 | 验证位置
R2: C4961002-GF-HLR-01-4799 | C909_APU_FADEC_APP_HLR_TC_401.xlsx:case001
R3: C4961002-GF-HLR-01-2826 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case001
R4: C4961002-GF-HLR-01-2858 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case002
R5: C4961002-GF-HLR-01-2859 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case003
R6: C4961002-GF-HLR-01-2860 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case004
R7: C4961002-GF-HLR-01-2862 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case005
R8: C4961002-GF-HLR-01-2863 | C909_APU_FADEC_APP_HLR_TC_402.xlsx:case006

---- SHEET[1] TC_HLR_Matrix  rows_xml=4671 ----
R1: TC文件 | Case编号 | 需求号
R2: C909_APU_FADEC_APP_HLR_TC_001.xlsx | 001
R3: C4961002-GF-HLR-01-397
R4: C4961002-GF-HLR-01-2904
R5: C4961002-GF-HLR-01-3799
R6: C4961002-GF-HLR-01-2640
R7: C4961002-GF-HLR-01-3309
R8: C4961002-GF-HLR-01-4360

---- SHEET[2] 未追溯需求原因  rows_xml=75 ----
R1: 需求号 | 需求描述 | 未追溯原因
R2: C4961002-GF-HLR-01-4541 | FADEC软件应设置RS-485对应GPIO引脚复用为RS-485引脚功能。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展
R3: C4961002-GF-HLR-01-4543 | FADEC软件应设置RS-485波特率为9600。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展
R4: C4961002-GF-HLR-01-4544 | FADEC软件应设置RS-485为偶校验。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展
R5: C4961002-GF-HLR-01-4545 | FADEC软件应设置RS-485奇偶校验位为1位。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展
R6: C4961002-GF-HLR-01-4546 | FADEC软件应设置RS-485停止位为1位。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展
R7: C4961002-GF-HLR-01-4547 | FADEC软件应设置RS-485数据位为8位。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展
R8: C4961002-GF-HLR-01-4548 | FADEC软件应初始化RS-485控制器的发送、接收数据功能。 | DMM模块相关的需求由于设备侧暂未明确需求细节，无法基于当前需求开展测试用例设计，当前阶段暂未开展

---- SHEET[3] TC_TP_Matrix  rows_xml=174 ----
R1: TC NAME | TEST CASE NUMBER | TP NAME
R2: C909_APU_FADEC_APP_HLR_TC_001 | 004 | HLR-TP-001
R3: C909_APU_FADEC_APP_HLR_TC_001 | 001、002 | HLR-TP-013
R4: C909_APU_FADEC_APP_HLR_TC_002 | 004 | HLR-TP-001
R5: C909_APU_FADEC_APP_HLR_TC_002 | 001、002 | HLR-TP-013
R6: C909_APU_FADEC_APP_HLR_TC_003 | 001、002、003、006、009 | HLR-TP-001
R7: C909_APU_FADEC_APP_HLR_TC_003 | 007、010、011 | HLR-TP-013
R8: C909_APU_FADEC_APP_HLR_TC_004 | 002 | HLR-TP-001

---- SHEET[4] TP_TC_Matrix  rows_xml=174 ----
R1: TP NAME | TC NAME | TEST CASE NUMBER
R2: HLR-TP-001 | C909_APU_FADEC_APP_HLR_TC_001 | 004
R3: C909_APU_FADEC_APP_HLR_TC_002 | 004
R4: C909_APU_FADEC_APP_HLR_TC_003 | 001、002、003、006、009
R5: C909_APU_FADEC_APP_HLR_TC_004 | 002
R6: C909_APU_FADEC_APP_HLR_TC_005 | 002、011
R7: C909_APU_FADEC_APP_HLR_TC_006 | 002、010、017、020
R8: C909_APU_FADEC_APP_HLR_TC_007 | 002、006、014、020、026

---- SHEET[5] TP_TR_Matrix  rows_xml=967 ----
R1: TP NAME | TC NAME | TEST CASE NUMBER | RESULT
R2: HLR-TP-001 | C909_APU_FADEC_APP_HLR_TC_001 | CASE004 | PASS
R3: C909_APU_FADEC_APP_HLR_TC_002 | CASE004 | PASS
R4: C909_APU_FADEC_APP_HLR_TC_003 | CASE001 | PASS
R5: C909_APU_FADEC_APP_HLR_TC_003 | CASE002 | PASS
R6: C909_APU_FADEC_APP_HLR_TC_003 | CASE003 | PASS
R7: C909_APU_FADEC_APP_HLR_TC_003 | CASE006 | PASS
R8: C909_APU_FADEC_APP_HLR_TC_003 | CASE009 | PASS

---- SHEET[6] TR_TP_Matrix  rows_xml=967 ----
R1: TC NAME | TEST CASE NUMBER | RESULT | TP NAME
R2: C909_APU_FADEC_APP_HLR_TC_001 | CASE001 | PASS | HLR-TP-013
R3: CASE002 | PASS | HLR-TP-013
R4: CASE004 | PASS | HLR-TP-001
R5: C909_APU_FADEC_APP_HLR_TC_002 | CASE001 | PASS | HLR-TP-013
R6: CASE002 | PASS | HLR-TP-013
R7: CASE004 | PASS | HLR-TP-001
R8: C909_APU_FADEC_APP_HLR_TC_003 | CASE001 | PASS | HLR-TP-001

---- SHEET[7] 追溯分析  rows_xml=16 ----
R1: 应用软件高级需求-应用软件高级需求测试用例 | 数量 | 占比
R2: 高级需求数量 | 1416 | NA
R3: 已覆盖的需求数量 | 1342/1416 | 0.9476
R4: 未覆盖的需求数量 | 74/1413 | 5.24%%
R5: 测试需求数量 | 1169/1342 | 0.8711
R6: 分析需求数量 | 149/1342 | 0.111
R7: 测试&分析需求数量 | 24/1342 | 0.0179
R8: TC数量 | 140

