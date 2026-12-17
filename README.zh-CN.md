<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/dark_logo@2x.png">
    <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/custom_components/hikvision_virtual_indoor_station/brand/icon@2x.png" alt="" width="256">
  </picture>
</p>

<h1 align="center">Hikvision Virtual Indoor Station</h1>

<p align="center">让 Home Assistant 成为你的 Hikvision 可视门口机的室内机：在仪表盘和手机上接听、通话和开门</p>

<p align="center">
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/webysther/ha-hikvision-virtual-indoor-station?include_prereleases&label=release&color=41BDF5"></a>
  <a href="https://www.home-assistant.io/integrations/marketplace/"><img alt="Marketplace custom repository" src="https://img.shields.io/badge/Marketplace-custom-41BDF5?logo=homeassistant&logoColor=white"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml"><img alt="Tests" src="https://github.com/webysther/ha-hikvision-virtual-indoor-station/actions/workflows/tests.yaml/badge.svg"></a>
  <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/github/license/webysther/ha-hikvision-virtual-indoor-station?color=41BDF5"></a>
</p>

<p align="center"><a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.md">English</a> · <b>中文</b> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.es.md">Español</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.pt-BR.md">Português (Brasil)</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.fr.md">Français</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ar.md">العربية</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.ru.md">Русский</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.de.md">Deutsch</a> · <a href="https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/README.it.md">Italiano</a></p>

让 Home Assistant 成为你的 Hikvision 可视门口机的室内机。按下门口机的按键，Home
Assistant、你的仪表盘和手机都会响铃：你可以接听、通话、挂断或拒接，还可以开门。

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card.png" alt="一台门口机的卡片，处于空闲状态：它的摄像机画面，下方是它的按键" width="600">
</p>

已映射 90 多个实体。
它在 Home Assistant 中的设备页面：门口机的控件、传感器和事件，
以及它的设置和诊断信息。

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-sensors.png" alt="一台门口机的控件、传感器和事件：接听、挂断、开门 1 和拒接；通话、它的码流、来访和移动，以及它们的图表；门禁和门铃" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-1.png" alt="一台门口机的设置，第一部分：图像、按键、音量、门和主码流" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-configuration-2.png" alt="一台门口机的设置，第二部分：通话、留言和振铃时长，麦克风，移动侦测，扬声器，子码流，语音提示和 WDR" width="200" align="top">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/device-diagnostic.png" alt="一台门口机的诊断信息：门禁记录、卡片、时钟偏差、指纹、固件、Hik-Connect、输入、关联的门口机和室内机、型号、输出、人员、序列号、视频会话、VoIP 和有线网络，以及与它连接的设备" width="200" align="top">
</p>

## 为什么选择这个集成

- **一体化。** 门口机呼叫的 SIP 服务器、卡片，以及布局如同室内机屏幕的仪表盘，
  都随集成一起提供：无需在旁边另外设置加载项、SIP 服务器、MQTT 代理或云账户。
- **混合架构，各取协议所长。** SIP 承载通话，正如门口机对室内机的期望；RTP
  把你的声音送到门口，使用它播放效果最好的数据包，并在接听后带回访客的声音；RTSP
  带来它的画面，以及你监视时的声音；ISAPI 负责开门，
  并在通话之外通过它的扬声器对讲。
- **从第一天起就是 Platinum。**
  它遵循[集成质量等级](https://www.home-assistant.io/docs/quality_scale/)最高一级的每一条规则：
  异步、带类型标注、全面测试、已翻译，提供修复、重新认证和诊断。协议位于 PyPI
  上独立的库 [aiohikvision](https://pypi.org/project/aiohikvision/) 中。
- **在真实硬件上测试。**
  它依赖的每一项行为都在一台真实的门口机（DS-KD8003-IME1(B)）上实测过，
  通话也在这台设备上完成接听、拒接和挂断。

## 功能

- **门铃在 Home Assistant 中响起。** 门口机的 VoIP 线路注册到 Home Assistant
  并呼叫它：访客听到回铃，门铃事件随即触发。
- **接听、挂断或拒接**：通过按钮、自动化或卡片；每条命令都指明它所针对的通话，
  因此迟到的点击绝不会影响下一位访客。
- **与访客通话。** 通话期间，你的麦克风声音随通话传到门口；通话之外，
  则通过门口机的扬声器播放。
- **看见并听见访客**：门口机的摄像机画面通过 WebRTC 播放，
  接听后访客的声音直接来自通话本身，适用于所有浏览器（包括 iPad）。
- **开门**：接在门口机上的每扇门各有一个按钮。
- **在 Home Assistant 中调校门口机**：它的摄像机图像、音量、每扇门的开门时长、
  通话的最长时长和语音提示、叠加在视频上的日期和名称，
  以及码流发送完整画面的频率，均在它报告的范围之内。
- **查看门前的移动**：一个移动传感器，由门口机在移动发生时即时推送；
  它的移动侦测也可以在 Home Assistant 中开关和调校；移动出现的次数会被统计，
  并像来访一样按小时绘制成图表、按天绘制成统计图。
- **管理它的触摸屏**（DS-KD-TDM 模块）：亮度、主题、主页和按键音；
  无人使用时显示的图片（从文件添加、选择当前显示的图片并在 Home Assistant
  中查看）；以及图片上方的文字。
- **留言**，如果你需要（默认关闭）：无人接听的呼叫会在延迟后被接听，由 TTS
  实体播放问候语，访客的留言会录制到 Home Assistant 的媒体中。
- **手机随门铃一起响**：一条带门口画面的通知，可穿透专注模式，上面有 **接听**、
  **开门** 和 **拒接**。
- **知道门口机何时无法呼叫**：一个 VoIP 传感器（它的 SIP 注册），
  以及一个修复问题，其修复会将门口机的 VoIP 线路指向 Home Assistant。
- **告诉你门是怎样打开的**：刷卡、密码、出门按钮或远程开门，
  以及它的报警（强行开门、门未关、防拆），以事件形式呈现；门还可以保持常开。
- **显示它的负载**：它的 CPU，有多少客户端在拉取它的视频流，
  以及每个输入和输出接的是什么；还有它的时钟与 Home Assistant 相差多少，
  相差数分钟时会产生修复问题。
- **显示它主页上的内容**：它已存储和最多能存储多少人员、卡片、指纹和门禁记录，
  它的有线网络和 Hik-Connect，与它关联的设备；以及它的型号、序列号和固件，
  均以实体形式呈现。
- **查看访客何时来访**：每次来访都会被统计（已接听、已留言、未接、已拒接）；
  24 小时钟面图显示门铃响起的时段，范围为过去 4 周（选项中可选 1 周到 1 个季度），
  Home Assistant 的统计图则显示每天的来访，按结束方式堆叠。

## 使用场景

- 用墙上的平板或家人的手机作为室内机，无需 Hikvision 室内机，也无需云账户。
- 有人按门铃时收到一条带访客画面的通知，并直接从通知开门。
- 自动化：夜间门铃响起时打开门口的灯，家中无人时拒接呼叫，为熟悉的访客打开大门。

## 安装

从 Home Assistant 的
[Marketplace](https://www.home-assistant.io/integrations/marketplace/) 安装：

[![打开你的 Home Assistant 实例，并在 Marketplace 中打开 Hikvision Virtual Indoor Station。](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=webysther&repository=ha-hikvision-virtual-indoor-station&category=integration)

1. 打开上面的链接，或在 **设置 → Marketplace → 从链接添加** 中，
   添加 `https://github.com/webysther/ha-hikvision-virtual-indoor-station`。
2. 打开 **Hikvision Virtual Indoor Station** 并安装。

需要 Home Assistant 2026.10 或更新版本。

## 配置

**设置 → 设备与服务 → 添加集成 → Hikvision Virtual Indoor Station**，然后：

| 字段 | 填写内容 |
| --- | --- |
| 主机 | 门口机在你网络中的 IP 地址或名称 |
| 用户名 | 它网页的一个账户（它的管理员账户即可） |
| 密码 | 该账户的密码 |
| 在 Home Assistant 中响铃 | 不勾选则关闭：按下它的按键时 Home Assistant 会响铃，并可接听和通话。关闭时，它的门、摄像头、移动和门禁仍可使用，且不需要本节的其余部分 |

要接收它的呼叫，请在门口机的网页中，将它指向 Home Assistant：

1. **System and Maintenance → System Configuration → Network → Device Access →
   VoIP**，线路 **VoIP1**：
   - 打开 **Enable VoIP Gateway**；
   - **Server IP Address**：Home Assistant 的地址；**Server Port**：5060；
   - **Register User Name** 和 **Number**：给门口机一个号码，例如 `100`（Home
     Assistant 不检查 **Registration Password**）；
   - **Display User Name**：给门口机起一个名称；
   - **Expiry Time** 可以保持 60 分钟：Home Assistant 会将其缩短为 10 分钟；
   - 保持 **Enable P2P** 关闭。

   保存后，**Registration Status** 显示 **Registered**。

   ![门口机的 VoIP 线路，已注册到 Home Assistant](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/voip.png)

2. **Video Intercom → Call Parameters → Number Settings**：
   将呼叫按键的房间（房间 1）对应到 SIP 线路。通话时，
   门口机的屏幕会显示它的名称。

   ![房间 1 对应到 SIP 线路](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/number-settings.png)

3. **Video Intercom → Call Parameters → Call Priority**：将 **Telephone
   Gateway** 设为 **Priority1**，这样按键就会呼叫 Home Assistant。它的 **Ring
   Duration** 是呼叫变为未接之前的响铃时长（之后可用 **SIP 振铃时长**
   实体更改）。

   ![Telephone Gateway 作为第一呼叫优先级](https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/call-priority.png)

4. 将 SIP 音频设为仅 G.711。

门口机注册后，**VoIP** 传感器会变为开启。如果它一直处于关闭状态，
十分钟后会出现一个修复问题：它的修复会显示 VoIP 线路目前注册到哪里，点击
**提交** 后将其指向 Home Assistant（即第 1 步，但号码、名称和密码保持不变；
之后会回读确认）。第 2 到第 4 步仍需你自己完成。地址、账户和密码之后可以通过
**重新配置** 更改。

### 选项

门口机条目上的 **配置** 会打开它的选项菜单，每一项单独保存：
**通话**（按下它的按键时 Home Assistant 是否响铃，以及如何处理它的通话）、它的[**留言**](#留言)（默认关闭）、
它的 **图表**、它的 **卡片** 的默认值，以及它显示的[**实体**](#实体分组)。默认选项使用 Home Assistant 自带的组件；
更改从下一次通话起生效，进行中的通话不受影响。

| 选项 | 可选项 |
| --- | --- |
| 在 Home Assistant 中响铃 | 按下它的按键时 Home Assistant 是否响铃（默认关闭；在此选项出现之前添加的门口机为开启）。关闭时，仅由呼叫带来的内容会从 Home Assistant 中移除：通话、门铃、来访、留言、VoIP 传感器以及通话的按钮；手机不会响铃，并且除非有其他门口机呼叫，否则不会打开 5060 端口。门口机会重新加载以应用更改，进行中的通话将结束 |
| 通话声音 | 通话期间由什么读取门口的声音：Python 标准库（默认）或 aiortc |
| 通话视频 | 当卡片在接听时请求通话视频（`video: sip`）时，由什么接收门口的视频：PyAV（默认）或 aiortc |
| 时间范围 | 访客和移动图表覆盖的天数（它们的钟面图，以及仪表盘中的每天），今天在最后：1 周、2 周、1 个月（4 周，默认）、2 个月或 1 个季度（12 周） |
| 移动时段 | 移动图表把一天分成的每个时段的长度，从午夜起算：4、6（默认）、8 或 12 小时 |
| 卡片 | 门口机所有卡片的默认值，立即生效：每张卡片在自身配置未设置的项上遵循它们 |

aiortc 不随 Home Assistant 安装：选择它就会安装它，方式与 Home Assistant
安装集成的依赖相同；无法安装时，选项会拒绝它（日志会说明原因）。
它不是本集成的依赖，因为它会把 PyAV 限制在旧版本：较新的 Home Assistant
将无法安装它，进而根本无法加载本集成。如果它之后不见了（例如 Home Assistant
更新后），门口机加载时会重新安装它，无法安装时会有修复问题提示；在此期间，
通话以默认方式处理。

### 实体分组

**配置 → 实体** 选择门口机显示的实体分组：在选择之前，显示设备状态、系统、来访和移动历史，即仪表盘显示的内容（2026.12.8 之前配置的门口机保留全部分组）。
每个分组对应门口机网页中的一个部分，或 Home Assistant 保存的一段历史。
取消勾选一个分组会将其实体从 Home Assistant 中移除，再次勾选则会恢复；
门口机会重新加载以应用更改，进行中的通话将结束。
门口机的基本功能不属于任何分组，始终显示：通话、门铃、门禁、移动、摄像头、VoIP，以及门和通话的按钮。呼叫关闭时，由呼叫带来的内容（包括来访）不会显示。

| 分组 | 实体 | 图片 |
| --- | --- | --- |
| 图像 | 日夜模式、日夜转换灵敏度、亮度、对比度、饱和度、锐度、WDR、WDR 等级、背光补偿、背光补偿区域、电源频率、视频显示日期、视频显示名称 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/image.png" alt="图像分组的实体" width="240"> |
| 视频 | 主码流视频编码、主码流分辨率、主码流帧率、主码流码率类型、主码流图像质量、主码流码率上限、主码流 I-frame 间隔 (其他每路码流同样如此) | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/video.png" alt="视频分组的实体" width="240"> |
| 音频 | 主码流音频编码 (其他每路码流同样如此)；麦克风音量、扬声器音量、通话音量 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/audio.png" alt="音频分组的实体" width="240"> |
| 通话设置 | 最长通话时长、最长留言时长、最长振铃时长 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_settings.png" alt="通话设置分组的实体" width="240"> |
| 通话优先级 | SIP 振铃时长 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_priority.png" alt="通话优先级分组的实体" width="240"> |
| 按键呼叫 | 呼叫按键号码、按键背光 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/call_buttons.png" alt="按键呼叫分组的实体" width="240"> |
| 门 | 开门时长、门名称、门常开 (每扇门一个)；开门时语音提示、开门语音提示 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/doors.png" alt="门分组的实体" width="240"> |
| 移动侦测 | 移动侦测、移动侦测灵敏度 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_detection.png" alt="移动侦测分组的实体" width="240"> |
| 设备状态 | 人员、人员容量、卡片、卡片容量、指纹、指纹容量、门禁记录、门禁记录容量、在线的关联门口机、离线的关联门口机、在线的关联室内机、离线的关联室内机、有线网络、Hik-Connect | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/status.png" alt="设备状态分组的实体" width="240"> |
| 系统 | 型号、序列号、固件、时钟偏差、CPU 使用率、视频会话、输入 N、输出 N、事件连接、重启 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/system.png" alt="系统分组的实体" width="240"> |
| 来访 | 来访、已接听来访、留言来访、未接来访、已拒接来访、本小时来访、今日来访、按小时来访 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/visits.png" alt="来访分组的实体" width="240"> |
| 移动历史 | 移动事件、本小时移动、今日移动、按小时移动 | <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/groups/motion_history.png" alt="移动历史分组的实体" width="240"> |

从门口机到仪表盘和手机的分步说明：
[教程](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/docs/tutorial.md)（英文）。

## 仪表盘和卡片

本集成自带卡片和仪表盘：无需再安装其他东西。

- **仪表盘**：**设置 → 仪表盘 → 添加仪表盘 → Hikvision Virtual Indoor
  Station**。每台门口机有一个视图：它的卡片，旁边是门口机此刻看到的情况（本小时和今天的来访与移动）
  以及它是否可达（VoIP、事件连接、有线网络、Hik-Connect）；然后是它的移动和来访，
  宽屏上并排，手机上上下排列。
  蓝色的移动适用于会推送移动的门口机：它的摄像机何时看到移动、一天中每个时段的移动（默认每段 6 小时），
  以及每天的次数。来访：门铃何时响起（24 小时钟面图），
  以及每天的来访，按结束方式堆叠，两者都覆盖选项中的时间范围（默认 4 周）。绿色为已接听，蓝色为已留言，
  琥珀色为未接，红色为已拒接，与卡片按键的颜色一致。每天的来访是 Home Assistant
  的统计图，取自计数器的长期统计数据。Home Assistant
  从计数器出现的那天开始统计；其日志已保存的日子（最多 12 周）会在一小时后补上。
- **卡片**：在任意仪表盘的卡片选择器中选择 **Hikvision Virtual Indoor
  Station**，带可视化编辑器。它的布局如同室内机的屏幕：
  - 门口的摄像机画面：门铃响起时、通话期间或你监视时为实时画面，其他时候为抓图；
    画面上方显示门口机的名称，有通话时还显示通话状态；
  - 门铃响起时显示 **接听** 和 **拒接**，接听后显示 **挂断**，空闲时显示
    **监视**，还有针对当前浏览器的 **铃声静音**；
  - **通话**：按住它（或在它上面按住空格键）。你的声音随通话传出，
    空闲时则通过门口的扬声器播放；你说话时，门口的声音会被静音，
    除非卡片设置为可以同时说话；
  - 同一行的右侧，每扇可以打开的门各有一个按键，以门的名称命名（门口机为它取的名称，
    或为其按钮设置的名称），还有你的快捷方式；
  - 门铃响起时、通话期间和你监视时，屏幕保持常亮（通过 HTTPS 访问，
    且浏览器允许时）。

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/visits.png" alt="一台门口机的来访：门铃何时响起，以及按结束方式划分的每天来访" width="360">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/motion.png" alt="一台门口机的移动：何时看到移动，以及每天的移动" width="360">
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/card-editor.png" alt="卡片的可视化编辑器" width="440">
</p>

```yaml
type: custom:hikvision-indoor-station-card
# 门口机（它的设备）；省略时为第一台
device_id: 0123456789abcdef0123456789abcdef
# hold（默认）或 toggle：按一下开始说话，再按一下停止
talk_mode: hold
# false：你说话时仍能听到门口（双向同时）。最好配合耳机使用，
# 或使用能自行消除回声的设备（手机、iPad）
mute_while_talking: true
# 门铃响起时和通话期间的视频：webcodecs（默认，由浏览器解码，启动最快）、
# player（摄像机播放器，WebRTC 或 HLS）或 sip（接听后通话自带的视频）。
# 每种方式失败时回退到下一种。监视时总是解码带声音的码流
video: webcodecs
# true：线路空闲时摄像头保持实时（墙上的屏幕），无声，“监视”键亮起；
# 点按“监视”将其关闭，直到下一次通话
always_live: false
# 其他实体：按钮会被按下，场景和脚本会被启用，自动化会被触发，
# 其余的会被切换
shortcuts:
  - light.porch
  - entity: scene.welcome
    name: 欢迎
    icon: mdi:hand-wave
# false：按键只显示图标
show_name: true
# false：摄像机画面上方不显示名称和通话状态
show_state: true
# false：隐藏该按键
show_answer: true
show_hang_up: true
show_monitor: true
show_talk: true
show_ringer: true
# 每行按键数（1 到 12），或按键行数（1 到 4）；不设置时，
# 能放下就排成一行。按键较少的最后一行居中
# columns: 3
# rows: 2
```

门口机的选项（**配置 → 卡片**）设定其所有卡片的默认值：上面除 `device_id` 之外的全部。
卡片在自身配置未设置的项上遵循它们，因此多张卡片可以共用一套设置，在仪表板上更换的卡片
也会保留它。可视化编辑器会显示这些默认值，并且只写入不同的部分。`columns` 和 `rows`
是一起的：设置了其中之一的卡片不会从默认值中取任何一个（`columns: auto` 保持自动布局）。

浏览器在页面被点击之前会拦截它的声音：如果门铃在此之前响起，卡片会请你点击一下。
手机也只在点击之后才播放门口的声音：**接听** 和 **监视** 会打开声音；
从通知接听通话时，卡片会请你点击一下以收听门口。卡片自己播放门口的声音，
而不是由摄像机播放器播放：通话期间声音来自通话，监视时来自门口的码流。因此，
即使浏览器的摄像机播放器没有 G.711 声音（例如用 HLS 播放摄像机的 iPad），
也能听到门口。无论 `video` 设置为何，监视都是如此，因为摄像机播放器用 HLS
播放时是静音的（Home Assistant 应用经常如此）。通话只在接听它的设备上有声音：
在同一台门口机上打开的其他屏幕会显示通话但没有声音，在那里点击它们的 **接听**
也会加入通话。对讲需要通过 HTTPS 打开 Home Assistant。

<p align="center">
  <img src="https://raw.githubusercontent.com/webysther/ha-hikvision-virtual-indoor-station/main/docs/images/media-flow.zh-CN.svg" alt="门口的视频和声音如何到达你：门口机的摄像机画面和声音发送到 Home Assistant，再由它转发到卡片；浏览器解码视频，卡片播放声音">
</p>

## 移动应用

每台装有 Home Assistant 应用（Home Assistant 称之为 **Mobile App**）
的手机或平板都可以随门口机一起响铃：**设置 → 设备与服务 → Hikvision Virtual
Indoor Station**，然后在门口机上点击 **添加移动应用**。

| 字段 | 作用 |
| --- | --- |
| 移动应用 | 装有 Home Assistant 应用（Mobile App）的设备 |
| 免打扰 | 此门口机响铃时，不通知该移动应用 |
| 允许开门 | 通知中带有开门按钮 |

后两项之后可以更改（移动应用上的 **重新配置**）；
添加或更改移动应用不会中断通话。每个移动应用也是一个独立的设备，名为 **<门口机>
的 <移动应用>**，带有一个 **免打扰** 开关，
可用于仪表盘或自动化（例如夜间静音）。门铃响起时，
每个移动应用都会立即收到一条带门口画面的通知（iOS 上为时效性通知，Android
上为高优先级），其中包含：

- **接听**：打开室内机面板，即一个显示门口机卡片的页面，并接听该通话；
- **开门**：在后台打开第一扇带锁的门（iPhone 会先要求解锁）；
- **拒接**：门口机显示忙线。

按钮只在其通话持续期间有效；通话在别处被接听、未接或结束后，通知会消失。
点击通知本身会打开面板但不接听。离开 Home Assistant
的移动应用会产生一个修复问题，其修复会将它从门口机中移除。

## 触摸屏

带触摸屏模块（DS-KD-TDM）的门口机有第二个设备，即它的 **触摸屏**，
关联在门口机的设备下。它的设置都是实体：**亮度**、**主题**（`dark`、`light`）、
**主页**（`dial`、`contacts`、`callbutton`、`card`）和 **按键音**。

**配置 → 子模块** 按门口机网页的列表（型号和 ID）列出接在门口机上的模块，并读取勾选的模块：默认不读取任何模块（2026.12.8 之前配置的门口机继续读取其触摸屏）。
勾选触摸屏所在的模块，会将它连同实体加入 Home Assistant；取消勾选后，门口机不再读取它。

无人使用时，屏幕会显示门口机保存的某张 JPG 图片（DS-KD8003 上最多 5 张）。
**当前图片**（选择实体）用于从中选择；**当前图片**（图像实体）在 Home Assistant
中显示它，前提是该图片由 Home Assistant 添加：门口机从不返回它的图片。
当屏幕显示的是在门口机网页上添加的图片时，该图像实体不可用：通过 Home
Assistant（`add_screen_picture`）添加那张图片即可看到它。**文字** 和
**显示文字** 是图片上方的文字（最多 64 个字符）。

两个动作用于添加和删除图片：

| 动作 | 字段 | 作用 |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.add_screen_picture` | `config_entry_id` | 门口机 |
| | `file` | 图片：位于 Home Assistant 可读取的文件夹中的文件（`allowlist_external_dirs`，其中包括 `/config/www`） |
| | `name`（可选） | 它的名称，由字母和数字组成；默认使用文件名 |
| | `show`（可选） | 立即显示（默认为 `true`） |
| `hikvision_virtual_indoor_station.remove_screen_picture` | `config_entry_id` | 门口机 |
| | `picture` | 它的名称，与 **当前图片** 中列出的一致（`welcome.jpg`） |

图片会先调整以适合屏幕：按拍摄时的方向旋转，缩小到适合它的窗口（DS-KD8003 上为
600 × 1024），并保存为门口机可接受的足够小的 JPG（1 MB）。例如，
十二月显示一张圣诞图片：

```yaml
triggers:
  - trigger: template
    value_template: "{{ now().month == 12 and now().day == 1 }}"
actions:
  - action: hikvision_virtual_indoor_station.add_screen_picture
    data:
      config_entry_id: YOUR_ENTRY_ID
      file: /config/www/christmas.jpg
```

## 留言

无人接听时，Home Assistant 可以代劳：延迟一段时间后，它会接听呼叫，
通过文字转语音（TTS）实体播放问候语，播放提示音并录下访客说的话，然后挂断。
此功能默认关闭；可在门口机的选项（**配置 → 留言**）中开启：

| 选项 | 作用 |
| --- | --- |
| 留言 | 开或关（默认关闭） |
| 多久后接听 | Home Assistant 接听之前门口机响铃的秒数，5 到 118（默认 30）。它必须小于门口机的 **SIP 振铃时长**（DS-KD8003 上为 30 到 120 秒），超过该时长门口机就会放弃呼叫：选项会拒绝更长的延迟；如果之后缩短了振铃时长，留言会在振铃结束前 2 秒接听（日志会说明） |
| 问候语音 | 朗读问候语的 TTS 实体（Home Assistant Cloud、Piper、Google Translate...） |
| 问候语 | 访客在提示音之前听到的内容。留空：只播放提示音 |

留言最长 30 秒，以 WAV 格式保存在 Home Assistant 的媒体中（**媒体** > **My
media** > `hikvision_virtual_indoor_station` > `voicemail`，以录制时间命名），
保留 8 周后删除。门铃通过 `voicemail` 事件告知，其中的 `recording`
是留言的媒体源 id（`media-source://media_source/local/...`，
可在媒体播放器上播放）；手机会收到一条可打开该媒体的通知。留言接管通话期间，
通话传感器为 `voicemail`，该次来访计为已留言（在提示音之前离开的访客计为未接）。

Home Assistant 必须能够写入它的媒体文件夹。在容器（Docker）中，
该文件夹默认为 `/media`：请在此挂载一个主机文件夹，并确保运行 Home Assistant
的用户（LinuxServer 镜像中的 `PUID`）可以写入；否则留言会被拒绝写入，
或随容器一起丢失：

```yaml
services:
  homeassistant:
    volumes:
      - ./media:/media
```

如果不挂载，也可以改用 `configuration.yaml` 中的 `media_dirs` 指向配置文件夹中的
一个文件夹（`local: /config/media`）。

无法写入留言时，日志会说明原因，该留言会丢失。

在此期间从卡片接听（接听，或加入通话后通话）会接管通话：问候语或录音会停止，
且不保留任何内容。在延迟到达之前已被接听、拒接或结束的通话不受影响。

> [!IMPORTANT]
> 在你所在的地区，录制访客可能需要征得他们的同意，
> 或至少在门口设置告示（隐私和数据保护法律，例如中国的《个人信息保护法》或欧盟的
> GDPR）。你有责任合法使用此功能：在问候语中说明留言会被录音，
> 并在开启前查阅当地的规定。这正是它默认关闭的原因。

## 回铃音

门口机响铃时，访客会听到它的回铃音。两个动作用于更改它：

| 动作 | 字段 | 作用 |
| --- | --- | --- |
| `hikvision_virtual_indoor_station.set_ringback_tone` | `config_entry_id` | 门口机 |
| | `file` | 声音（MP3、WAV、OGG...）：位于 Home Assistant 可读取的文件夹中的文件（`allowlist_external_dirs`，其中包括 `/config/www`） |
| | `name`（可选） | 它的名称，由字母、数字、`-` 和 `_` 组成；默认使用文件名 |
| `hikvision_virtual_indoor_station.remove_ringback_tone` | `config_entry_id` | 门口机，之后它会重新使用自带的提示音响铃 |

声音会先转换为门口机可接受的 WAV：单声道、8 kHz，并截短到它的大小限制（DS-KD8003
上为 800 KiB，约 50 秒）。不支持回铃音的门口机会拒绝该动作。

## 移除

**设置 → 设备与服务 → Hikvision Virtual Indoor Station**：门口机三个点菜单中的
**删除** 会将它连同其设备和实体一起移除。然后将门口机的 VoIP
线路指向别处（或将其禁用），并从 Marketplace 卸载本集成。若只移除一个移动应用，
在其门口机下方该移动应用那一行的三个点菜单中选择 **删除**。
门口机的来访和移动记录会随它一起被清除，添加到它触摸屏上的图片副本也是如此。

## 数据如何更新

门口机的每个部分如何到达 Home Assistant：

```text
                              门口机
   ┌───────────────────────┬──────────────┬────────────────────────┐
   │ SIP  UDP 5060         │ RTSP 554     │ ISAPI HTTP 80          │
   │ (门口机呼叫 HA)       │ (HA 请求)    │ (HA 请求)              │
   ▼                       ▼              ▼                        │
┌─────────────── Home Assistant (集成) ─────────────────────────┐  │
│ sip.py CallServer       live.py (LiveHub)                     │  │
│  ├ 振铃/接听/BYE         └ H.264 + G.711 ─► 卡片 (WebCodecs)  │  │
│  ├ 通话音频 (RTP) ─► 卡片 (door-sound.js)                     │  │
│  └ station.py ─► 通话传感器、门铃事件、手机、                 │  │
│                  留言、来访 (VisitLog)                        │  │
│                                                               │  │
│ GET /ISAPI/Event/notification/alertStream ◄───────────────────┼──┤
│  (一个保持打开的连接；看到移动时，门口机每隔几秒              │  │
│   写入一个 VMD "active" 帧)                                   │  │
│   └ EventMonitor ─► 移动 (on；帧停止后 off)                   │  │
│                       └ MotionLog：每 15 分钟统计每次 "on"    │  │
│                         ─► 移动事件 / 按小时                  │  │
│                                                               │  │
│ 轮询 (ISAPI GET)：                                            │  │
│   HealthCoordinator    1 min  输出、CPU、会话 ◄───────────────┼──┤
│   SettingsCoordinator  5 min  设置、输入、门、◄───────────────┼──┤
│                               时钟、主页                      │  │
│   AccessCoordinator   10 s    门禁记录 ─► 门禁事件 ◄──────────┼──┘
└───────────────────────────────────────────────────────────────┘
```

- **通话是推送的**，在发生时即时到达：门口机通过 SIP 呼叫 Home Assistant，
  通话传感器、门铃事件和卡片会立即变化。
- **移动也是推送的**：Home Assistant 保持门口机的报警流处于打开状态，
  报警流关闭期间，移动传感器不可用。
- **每分钟一次**，询问门口机的输出控制着什么以及它的负载（三个小请求）：
  它不响应期间，它的实体不可用。输出不再控制门锁的门会失去它的按钮，
  门锁恢复后按钮也会回来（条目会重新加载）。
- **每 10 秒**读取一次它的门禁记录，了解门口发生了什么（一次搜索）：
  门口机不会推送这些信息，门禁事件会在这个延迟内显示它们。
- **每 5 分钟**读取它的设置和输入、每扇门是否保持常开、它的时钟、
  它主页显示的内容，以及它触摸屏上的图片和文字：门口机推流时 CPU 占用很高，
  因此很少变化的内容读取得不那么频繁。从 Home Assistant 更改的设置会立即回读。
- **注册**：门口机最多每 10 分钟注册一次，注册期间每 20 秒发送一次保活消息。
- **摄像机**按需推流；仪表盘请求时才抓取它的画面。
- **手机**在门铃响起时收到通知；通话在别处被接听、未接或结束时，通知会被收回。
- **来访**在每次通话结束时统计，过去 12 周的来访保存在 Home Assistant
  中（门铃何时响起、通话如何结束，不含任何关于来访者的信息）。
  图表在仪表盘显示它们时绘制。
- **移动**在移动传感器每次变为开启时按每刻钟统计，过去 12 周的记录保存在 Home
  Assistant 中（次数，从不保存画面）。

## 已知限制

- **一个 SIP 服务器，端口 5060。** 它不能与同一端口上的另一个 SIP 服务器（例如
  Voice over IP 集成）同时运行。所有门口机的呼叫都关闭时，该端口保持空闲。
- **仅 G.711。** 门口机的 Opus 和 G.722.1 不符合标准。
- **门口机的通话时长** 会结束通话（默认 90 秒）：用它的 **最长通话时长**
  实体调高。
- **半双工。** 你说话时，门口机的回声消除会压低访客的声音：请轮流说话。
  你说话时，卡片会将门口静音；`mute_while_talking: false` 让你仍能听到门口，
  但麦克风附近的扬声器可能产生回声。
- **对讲需要 HTTPS**（浏览器使用麦克风的要求）。
- **Android 上最多三个按钮**：通知只能打开第一扇带锁的门。
- **通知需要手机在线**：通知经由 Home Assistant 应用的推送服务发送，
  该服务限制每台手机每天接收的数量。
- **触摸屏的图片**：门口机从不返回它们，因此只能看到从 Home Assistant
  添加的图片。屏幕一次只显示一张。

## 故障排除

- **添加时提示 "Config flow could not be loaded: Invalid handler specified"。**
  Home Assistant 还没有加载本集成：从 Marketplace 下载集成后（以及每次更新后）
  重启 Home Assistant，再添加集成。如果仍然这样提示，说明 Home Assistant
  无法安装它的库或无法加载它：在 **设置 → 系统 → 日志**
  中搜索 `hikvision_virtual_indoor_station` 和 `aiohikvision`，
  将这些日志行连同你的 Home Assistant 版本和安装类型附到 issue 中。
  [诊断信息](#诊断)需要门口机已设置完成，因此此时还不存在。
- **日志提示 "aiohikvision 0.2.11 is loaded, and this integration needs …"。**
  另一个集成安装了它自己的 aiohikvision 版本（本集成所基于的库），而 Home Assistant
  在同一个 Python 进程中运行所有集成，每个库只有一个版本：最先加载的版本会一直保留到
  重启。Hikvision Bridge 0.9.26 及更早版本要求 aiohikvision 0.1.6，0.9.27b1 至 0.9.29
  要求 0.2.11 或更早版本：它们与本集成 2026.12.15b1 及更早版本使用同一版本，但与之后要求
  aiohikvision 0.3 的版本不同。请将那个集成更新到接受本集成所用版本的版本，或禁用它的条目，
  然后重启 Home Assistant。目前还没有接受 aiohikvision 0.3 的 Hikvision Bridge 版本：在此之前，
  请让本集成保持在 2026.12.15b1 或更早版本与它并用（在 Marketplace 中以 Redownload
  重新下载该版本），或禁用两者之一。
- **更新或重启后，卡片显示配置错误。**
  页面在 Home Assistant 启动期间、集成提供卡片之前就已打开，而页面只在打开时加载
  各集成的卡片：请重新加载页面（在 Home Assistant 应用中，下拉仪表板）。
- **按键不响铃。** 必须先在它的选项中开启呼叫（**配置 → 通话**）。然后检查 **VoIP** 传感器。关闭：VoIP 线路没有指向 Home
  Assistant（见“配置”），或两者之间的 5060 端口被阻断。修复问题会将线路指向 Home
  Assistant，或者告诉你线路已经指向它了。
- **修复问题提示门口机似乎从另一个地址访问 Home Assistant。** Home Assistant
  只接收来自门口机自身地址（设置时填写的地址）的 SIP，忽略来自其他任何地址的
  SIP。当两者位于不同网络（子网、VLAN）时，它们之间的路由器可能会改变门口机的
  地址（NAT、地址伪装）：门口机的 SIP 就会从路由器的地址到达并被忽略，而
  Home Assistant 主动请求的视频和设置仍然正常。让路由器在两个网络之间转发流量
  而不改变门口机的地址，并放行从门口机到 Home Assistant 的 UDP：5060 端口以及
  每次通话选择的端口。开启调试日志后，每个被忽略的数据报都会连同其地址记录下来
  （`Dropped … not a door station`）。在运行 Home Assistant 的主机上（例如
  Proxmox 主机），`tcpdump -ni <它的网络接口> udp port 5060` 可以显示门口机的
  SIP 是否到达，以及来自哪个地址。
- **设置不断重试，提示 5060 端口已被占用。** 另一个 SIP 服务器正在监听该端口：
  停止它，或停止 Voice over IP 集成。
- **门口机响三声，什么也不显示。** 没有 SIP 服务器应答：Home Assistant
  处于关闭状态或无法访问。
- **门口听不到声音，或声音断断续续。** 将门口机的 SIP 音频设为仅 G.711。
- **通话 90 秒后自动结束。** 这是门口机的通话时长：用它的 **最长通话时长**
  实体调高。
- **门 2 没有开门按钮。** 它的输出接的是门铃或什么都没接（见它的 **输出**
  传感器）：在门口机的网页（Access Control → I/O Settings）中将其设为 Electric
  Lock，按钮就会回来。
- **每次开门后门禁都显示“门未关”。** 门磁输入（输入 1）已开启但没有接传感器，
  因此门口机永远看不到门关上：接一个门磁，或在它的网页中关闭该输入。
- **手机不响铃。** 在手机上允许 Home Assistant 应用的通知，
  并检查它没有对这台门口机开启 **免打扰**。手机上的应用必须已登录：这样 Home
  Assistant 才会有它的通知动作（`notify.mobile_app_<its name>`）。
- **视频启动很慢。** 在门口机摄像机的设置中打开 **预加载视频流**：
  这样它的码流始终就绪（会让门口机的一个码流保持打开）。或者调低它码流的
  **I-frame 间隔**（先启用该实体；DS-KD8003 上为 60 帧，即 2 秒）：
  观看者需要等待下一个完整画面，而更短的间隔会占用更多带宽。
- **手机上的抓图显示门口机的名称。** 它的摄像机把名称写在画面上：关闭
  **视频显示名称**（先启用该实体）。
- **修复问题提示门口机的时钟不准。** 门口机用它为门禁记录、
  抓图和视频上叠加的日期打时间戳：在它的网页中，让它通过 NTP
  从可访问的时间服务器校时，并选择你所在的时区。**时钟偏差** 传感器（先启用它）
  会跟踪它。
- **修复问题提示门口机呼叫 Home Assistant 太晚。** 它的按键按优先级（它的 **Call
  Priority**）呼叫各个目标，而它的 VoIP 线路不在第一优先级中：
  只有排在前面的目标无人接听后（默认 60 秒），Home Assistant 才会响铃。
  该问题的修复会把 VoIP 线路放入第一优先级；已在其中的目标会与它一起响铃。
- **视频卡顿或冻结。** 查看 **视频会话** 和 **CPU 使用率**：
  每个拉取门口机视频流的客户端（Home Assistant、录像机、Hik-Connect 应用）
  都会增加它的负载，CPU 接近 90% 时视频会变慢（**CPU 使用率** 默认禁用：
  启用它才能查看，见下方表格）。减少拉流的地方，或播放它的 **子码流**
  摄像机（先启用它）：画面更小，对门口机和手机都更轻松。
- **查看卡片在做什么。** 打开浏览器的控制台（电脑上按 F12；
  手机上通过远程调试），并按 `hikvision-indoor-station` 过滤。
  卡片会在那里为每次变化记录一行：它如何播放视频以及原因（WebCodecs 还是 Home
  Assistant 的播放器，以及是哪种播放器：WebRTC、HLS）、第一帧画面用了多长时间、
  它的编码和尺寸、WebCodecs 失败的原因、浏览器何时在点击之前拦截声音或铃声、
  通话的状态以及对讲。其中不含任何地址：可以直接粘贴到 issue 中。
  在无法打开控制台的 Home Assistant 应用中，只要开启了调试日志，同样的内容会写入
  Home Assistant 的日志（见下文）。

提交 issue 之前，先开启调试日志（**设置 → 设备与服务 → Hikvision Virtual Indoor
Station → 启用调试日志**），重新启动集成，重现问题，然后关闭调试日志：Home
Assistant 会下载日志。日志很短，修复所需的信息只出现一次：
门口机是如何被识别的（型号、固件、它能做什么、为它的型号设定的行为），
设置了什么（门、输入、输出、扬声器、摄像机、SIP），它的码流，
以及每个失败的请求。将它和[诊断信息](#诊断)一起附上：其中包含门口机的报告，
读取时不做任何更改，也不含地址、名称或账户。

## 诊断

诊断信息是一个文件，说明一台门口机是什么、如何设置以及它如何响应：这是关于它的
issue 首先需要的。下载方法：

1. **设置 → 设备与服务 → Hikvision Virtual Indoor Station**。
2. 在门口机那一行的三个点（⋮）菜单中，选择 **下载诊断信息**。
   它的设备页面在设备信息的三个点菜单中也有同样的选项。

Home Assistant 会保存一个 JSON 文件。出现问题时，先开启调试日志：
在同一菜单中选择 **启用调试日志**，重新加载集成，重现问题，下载诊断信息，
然后选择 **禁用调试日志**：Home Assistant 会下载日志。两者都要附上。

其中包含：

- 集成的版本，以及条目：它的端口，但不含地址、账户和密码，这些都已被遮盖。
  它的选项，但不含留言的问候语（其中可能提到家人）。
- 门口机：型号、固件、硬件和设备类型；它的门、扬声器、RTSP 端口和码流（编码、
  尺寸、帧率、码率、声音）；它的 SIP 注册（是否已注册、它的 user agent、
  何时过期）；有多少来自其他地址的 SIP 数据报被忽略，以及收到多少次保活
  （只有数量，从不记录来源）；它最近一次通话（状态、如何结束、时间和令牌，不含 SIP Call-ID、
  主叫和被叫）及其声音的数据包；它的负载（CPU、视频会话）、
  输入以及各项设置的值（不含门的名称）。
- 手机：每台是否处于免打扰、是否允许开门、是否有通知动作；不包含它们是谁。
- 保存了多少次来访和移动侦测，从不包含时间。
- 由 aiohikvision 生成的门口机报告：它通过 ISAPI 返回的文档，仅用 GET
  读取（它是什么、它的能力、码流、输入和输出、事件、对讲和门禁），完整保留，
  并附上库对它们的解读（为它的型号和固件设定的行为、它未能识别的内容、
  失败的请求）。这些内容都经过匿名化：它的 IPv4
  地址被替换为文档专用地址段中的地址（192.0.2.x，
  同一个地址无论出现在哪里都替换为同一个）；账户、序列号、MAC 地址、设备 ID、
  UUID、IPv6 地址、令牌、密钥和密码都被遮盖，人们起的名称也一样（设备、
  它的通道、门和端口、它的主机名、Wi-Fi 网络、位置和联系人）。
  报告从不读取它的用户、卡片、人脸、图片、门禁记录、证书、Wi-Fi、
  网络接口和通知主机。

被遮盖的值显示为 `**REDACTED**`。该文件可以原样附到 issue 中，但请先看一遍：
你不想公开的值仍可能出现在其中某处。
将它附到[问题跟踪器](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)中的
issue 里，并说明你做了什么、期望发生什么以及实际发生了什么。

## 支持的设备

固件中带有标准 SIP（VoIP 线路）的 Hikvision 可视门口机。

| 型号 | 固件 | 状态 |
| --- | --- | --- |
| DS-KD8003-IME1(B) | V3.7.3 | 已测试：通话、对讲、开门、视频、设置 |
| DS-KV6113-WPE1(C) | V2.2.65 | 用户反馈：通话、留言、视频、设置 |
| DS-KD8003 系列的其他型号 | V3.7.1 build250709 或更新 | 支持，尚未测试 |
| 带 VoIP 线路的其他 DS-KD 和 DS-KV 门口机 | 带标准 SIP | 预计可用，尚未测试 |
| DS-KD-TDM 触摸屏模块（装在 DS-KD8003 上） | V1.0.3 | 已测试：设置、图片、文字 |

DS-KD8003 系列较旧的固件只支持 Hikvision 自有的呼叫方式（P2P），
本集成不支持这种方式。
在其他型号上试过？请[提交 issue](https://github.com/webysther/ha-hikvision-virtual-indoor-station/issues)，
附上它的型号和固件，无论是否可用，它都会被加入表格。

## 实体

| 实体 | 作用 |
| --- | --- |
| 主码流（摄像机） | 门口的画面和声音（RTSP），以及抓图 |
| 子码流（摄像机，默认禁用） | 同上，但播放起来更轻量（DS-KD8003 上为 720p）；门口机的其他每个码流各对应一个摄像机 |
| 门铃（事件） | `ring`、`answered`、`rejected`、`missed`、`ended`，带通话的 id；`voicemail`，带留言（`recording`） |
| 通话（传感器） | `idle`、`ringing`、`answered`、`voicemail` |
| VoIP（诊断） | 门口机可以呼叫 Home Assistant 时为开启 |
| 移动（二元传感器） | 门口机的摄像机看到移动时为开启；仅当门口机推送移动时提供 |
| 开门（按钮） | 每扇输出控制门锁的门各一个，门口机的网页为门命名时使用该名称（**打开Gate**），否则在门口机有多扇门时带编号；输出接门铃或未接任何设备的门没有此按钮 |
| 门常开（开关，默认禁用；每扇带锁的门各一个，有多扇时带编号） | 使门保持常开：门锁一直打开，直到关闭该开关；仅当门口机的远程控制支持时提供 |
| 门禁（事件） | 门口机门禁记录中的内容，带门：`card`、`password`、`exit_button`、`remote`、`indoor_station`（门是如何打开的），`held_open`、`forced_open`、`not_closed`、`open_too_long`、`tamper`；不包含持卡人 |
| 输出（诊断） | 可更改的输出控制什么：`electric_lock`、`doorbell`、`disabled` |
| 输入（诊断） | 可更改的输入接的是什么：`door_contact`、`exit_button`、`disabled` |
| CPU 使用率、视频会话（诊断） | 门口机的负载：它的 CPU，以及有多少客户端在拉取它的视频流。CPU 使用率默认禁用：每次读取 CPU（启用时每分钟一次）都会在门口机的门禁记录中写入一条记录，而门禁记录只保留最新的记录，真正的记录会因此丢失 |
| 来访、已接听来访、留言来访、未接来访、已拒接来访（传感器） | 来了多少次访客，以及其中各有多少次以哪种方式结束（已接听、已留言、未接、已拒接）：计数器，其统计数据给出每天、每周或每月的来访；四种方式相加即为全部来访 |
| 本小时来访、今日来访（传感器） | 自本小时、本日开始以来响铃的来访次数（按 Home Assistant 的时区）；来访在通话结束后计入其响铃的那个小时 |
| 按小时来访（图像） | 图表：门铃何时响起（24 小时），范围为选项中的时间范围（默认过去 4 周）；绿色为已接听，蓝色为已留言，琥珀色为未接，红色为已拒接 |
| 移动事件（传感器） | 摄像机看到移动开始的次数：计数器，其统计数据给出每天、每周或每月的移动；仅当门口机推送移动时提供 |
| 本小时移动、今日移动（传感器） | 自本小时、本日开始以来摄像机看到移动开始的次数（按 Home Assistant 的时区）；仅当门口机推送移动时提供 |
| 按小时移动（图像） | 图表：摄像机何时看到移动（24 小时，并标出一天中每个时段的移动），范围为选项中的时间范围（默认过去 4 周）；仅当门口机推送移动时提供 |
| 接听、挂断、拒接（按钮） | 作用于当前通话 |
| 重启（按钮，配置，默认禁用） | 重启门口机：它会有一两分钟无法访问，进行中的通话会结束。名称由 Home Assistant 以其语言给出 |
| 麦克风音量、扬声器音量、通话音量（配置） | 门口机的音量 |
| 开门时长（配置） | 门保持打开的时长，单位为秒；每扇门一个 |
| 门名称（配置） | 门的名称，即门口机网页设置的名称（DS-KD8003 上为 1 到 32 个字符）；每扇门一个。无论在这里还是在网页上改了名称，门的 **开门** 按钮、卡片上的按键和手机通知都会使用它：集成会重新加载以采用新名称 |
| 最长通话时长（配置） | 已接听的通话在门口机挂断之前可持续的时长，单位为秒（DS-KD8003 上为 90 到 1800） |
| 移动侦测、移动侦测灵敏度（配置） | 门口机的摄像机是否侦测移动，以及灵敏度（DS-KD8003 上为 1 到 6） |
| 按键背光（配置） | 呼叫按键何时亮起：`on`、`off`、`auto` 或 `custom`（在门口机网页上设置的时段） |
| 呼叫按键号码（配置，默认禁用；每个按键一个，有多个时带编号） | 呼叫按键呼叫的房间（DS-KD8003 上为 1 到 9999），它对应一台室内机，或对应呼叫 Home Assistant 的 SIP 号码：只能与 Number Settings 一起更改 |
| SIP 振铃时长（配置） | 呼叫 Home Assistant 时响铃多久才算未接：即其 SIP 线路所在呼叫优先级的 Ring Duration，单位为秒（DS-KD8003 上为 30 到 120） |
| 最长振铃时长、最长留言时长（配置，默认禁用） | 门口机呼叫室内机时的响铃时长，以及访客可留下的最长留言；呼叫 Home Assistant 时则按 SIP 振铃时长响铃 |
| 开门时语音提示、开门语音提示（配置） | 门打开时门口机是否播报，以及播报什么：`long`、`short`、`doorisopen` |
| 日夜模式、亮度、对比度、饱和度、锐度、WDR（配置） | 摄像机的图像 |
| 亮度、主题、主页、按键音（触摸屏，配置） | 触摸屏的设置 |
| 当前图片（触摸屏，选择实体和图像） | 屏幕空闲时显示的图片：选择它，若由 Home Assistant 添加还可以查看它 |
| 文字、显示文字（触摸屏，配置） | 图片上方的文字，以及是否显示 |
| 视频显示日期、视频显示名称（配置，默认禁用） | 门口机的摄像机是否在视频和抓图上叠加日期和它的名称 |
| 主码流视频编码、分辨率、帧率、码率类型、图像质量、码率上限、音频编码；子码流的同类设置（配置） | 每个码流的视频和声音，在门口机为它提供的选项中选择：H.264、MJPEG 或 H.265；画面尺寸；每秒帧数；变码率（按某个质量，最高到上限）或定码率；单位为 kbit/s；G.711 µ-law 或 A-law。卡片可解码 H.264（浏览器支持时也可解码 H.265） |
| 主码流 I-frame 间隔、子码流 I-frame 间隔（配置，默认禁用） | 码流发送完整画面的频率，单位为帧（DS-KD8003 上为 1 到 400）：观看者需要等待下一个完整画面 |
| 时钟偏差（诊断，默认禁用） | 门口机的时钟比 Home Assistant 的快多少秒（负数：慢） |
| 人员、卡片、指纹、门禁记录（诊断） | 门口机存储的内容，与它网页的主页显示的一致（Device Capacity）：计数器，其统计数据给出历史 |
| 人员容量、卡片容量、指纹容量、门禁记录容量（诊断） | 它最多能存储多少（DS-KD8003 上为 2000 名人员、6000 张卡片、1000 个指纹和 1000 条记录）：门禁记录存满后会覆盖最旧的记录 |
| 有线网络、Hik-Connect（诊断） | 它的 Network Status：有线网络是否已连接，以及它在 Hik-Connect 上是否在线（未启用时为关闭） |
| 事件连接（诊断） | 门口机的报警流打开时为开启，移动侦测来自该流：关闭时移动状态未知，直到报警流自行重新打开。仅在有移动传感器时提供 |
| 在线的关联门口机、离线的关联门口机、在线的关联室内机、离线的关联室内机（诊断） | 有多少设备与它关联，与它网页的 Device list 显示的一致 |
| 型号、序列号、固件（诊断） | 门口机是什么，以实体形式供卡片显示；在设置时读取 |

门口机提供这些设置时它们才会出现，并带有它的范围和选项。日夜转换灵敏度、WDR
等级、背光补偿、背光补偿区域和电源频率也在其中，默认禁用。

实体名称跟随 Home Assistant 的语言。

## 自动化示例

有人按门铃时发送通知（每个事件都会改变门铃的状态，即使连续按两次）：

```yaml
triggers:
  - trigger: state
    entity_id: event.door_station_doorbell
    not_from: [unavailable, unknown]
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type == 'ring' }}"
actions:
  - action: notify.notify
    data:
      title: 有人在门口
      message: "{{ now().strftime('%H:%M') }}"
```

家中无人时拒接呼叫：

```yaml
triggers:
  - trigger: state
    entity_id: sensor.door_station_call
    to: ringing
conditions:
  - condition: state
    entity_id: zone.home
    state: "0"
actions:
  - action: button.press
    target:
      entity_id: button.door_station_reject
```

## 参与贡献

参见
[AGENTS.md](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/AGENTS.md)（英文）：
集成的结构、检查和约定。协议位于
[aiohikvision](https://github.com/webysther/aio-hikvision) 中。

## 相关项目

把 Hikvision 设备接入 Home Assistant 的项目有很多，本集成只是其中之一，
它们都来自乐于分享的开发者。有些与本集成很搭：Hikvision Bridge
负责你的摄像机和录像机，可与本集成同时安装；MD Home 则用于墙上的 Hikvision
室内机。另一些走的是不同的路线，也许其中某个更适合你的家。欢迎去看看！

- [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge)：通过本地
  ISAPI 接入摄像机、录像机和门口机（事件、实时流、录像、门）。
  [aiohikvision](https://github.com/webysther/aio-hikvision) 的 ISAPI
  代码来自它。
- [MD Home](https://github.com/kolczan07/MD-HomeAssistant)：一款 Android 应用，
  把 Hikvision 的 DS-KH9510-WTE1(B) 室内机变成 Home Assistant 面板。
  它通过本集成响铃、显示门口画面、通话和开门，还能控制灯光、供暖和音乐。
- [Hikvision-Addons](https://github.com/pergolafabio/Hikvision-Addons)：一个基于
  Hikvision SDK 构建的加载项，通过 MQTT 暴露门铃，可接听、
  拒接和挂断通话以及开门。
- [SIP Indoor Station](https://github.com/arturzx/sip-indoor-station)：一个面向
  SIP 门口机的 SIP 服务器和 WebRTC 音频桥，
  它的[集成](https://github.com/arturzx/sip-indoor-station-integration)、
  [卡片](https://github.com/arturzx/sip-indoor-station-card)和[加载项](https://github.com/arturzx/hass-addons)位于各自的仓库中。
- [Hikvision Doorbell Integration](https://github.com/acardace/hikvision-doorbell-integration)：
  通过 ISAPI 实现 WebRTC 双向音频，
  配有它的[服务器](https://github.com/acardace/hikvision-doorbell-server)。
- [Hikvision Intercom](https://github.com/schmidt-gabriel/hikvision-intercom-hass-integration)：
  通过 ISAPI 实现门铃检测和开门。
- [Hikvision Intercom (2-wire)](https://github.com/TimLuist1/hikvision-intercom)：
  通过 Hikvision SDK 接入二线制对讲。
- [Hik-Connect](https://github.com/tomasbedrich/home-assistant-hikconnect)：通过 Hik-Connect 云接入智能门铃，基于 [hikconnect](https://github.com/tomasbedrich/hikconnect)。
- [Intercom HomeKit](https://github.com/DmytryS/intercom-homekit)：
  一个把门口机变成 Apple HomeKit 可视门铃的加载项。

摄像机和录像机：

- [Hikvision](https://www.home-assistant.io/integrations/hikvision/)，Home
  Assistant 自带的集成，基于 [pyHik](https://github.com/mezz64/pyHik)。
- [Hikvision NVR / IP cameras](https://github.com/maciej-or/hikvision_next)（`hikvision_next`）：已不再维护，请迁移到 [Hikvision Bridge](https://github.com/yannik2480/hikvision_bridge)。
- [homeassistant_hikvision](https://github.com/corvis/homeassistant_hikvision)：把报警事件流变成二元传感器。
- [`hikvisioncam`](https://www.home-assistant.io/integrations/hikvisioncam/)，Home Assistant 中旧的摄像机集成，基于 [hikvision](https://github.com/fbradyirl/hikvision)。

报警主机：

- [hikaxpro](https://github.com/petrleocompel/hikaxpro)：用于 AX PRO 报警主机的库。

## 许可证

代码采用
[MIT 许可证](https://github.com/webysther/ha-hikvision-virtual-indoor-station/blob/main/LICENSE)。

Hikvision 和 Home Assistant 是其各自所有者的商标，此处提及仅为识别之用，
并不意味着获得其认可；本项目与 Hikvision 无关联。本集成的图标为原创作品。
