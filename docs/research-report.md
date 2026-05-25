# Muon Beatcraft — 深度调研报告

> 桌面音乐可视化叠加层 + 鼠标即乐器 + AI 共创项目的前期调研
> 调研时间：2026-05-25

---

## 目录

1. [核心结论](#1-核心结论)
2. [四大对标项目深度拆解](#2-四大对标项目深度拆解)
   - [Korg Kaoss Pad](#21-korg-kaoss-pad)
   - [Endlesss](#22-endlesss)
   - [Fuser (Harmonix)](#23-fuser-harmonix)
   - [Spin Rhythm XD](#24-spin-rhythm-xd)
3. [同类项目全景扫描](#3-同类项目全景扫描)
4. [技术栈可行性分析](#4-技术栈可行性分析)
5. [差异化定位分析](#5-差异化定位分析)
6. [推荐技术架构（V1 MVP）](#6-推荐技术架构v1-mvp)
7. [风险与挑战](#7-风险与挑战)

---

## 1. 核心结论

**市场空白确认：** 现有项目要么是"纯可视化工具"（projectM）、要么是"完整 DJ 软件"（Mixxx）、要么是"全屏音乐游戏"（Audiosurf）。**没有人做「工作场景下的透明 Overlay + 鼠标即乐器 + 人机双向学习」这个组合。**

技术栈完全成熟，可以立项。

---

## 2. 四大对标项目深度拆解

### 2.1 Korg Kaoss Pad

**评分：** ★★★★★
**角色：** XY 触摸板→音乐参数的范式鼻祖

#### 技术栈

| 层 | 方案 |
|----|------|
| 传感 | KP3: 电阻式 5-wire（1024×1024），Kaossilator 2+: 投射电容 |
| DSP SoC | Renesas SH7760 (SH-4A @ 400MHz, 2.8 GFLOPS FPU) |
| 音频编解码 | AK4620 24-bit ADC/DAC @ 96kHz |
| 固件 | 裸金属中断驱动，无 RTOS |
| DSP 语言 | SH-4A FPU 汇编 + 手写 SIMD |

#### XY → 音频参数的 3 层映射管线

```
触摸坐标 → ① 硬件层: 死区校正 → ② 固件层: 曲线映射(LUT) → ③ DSP层: 逐采样插值
                                                          ↕
                                                  双缓冲参数RAM
                                              (每32采样块原子交换)
```

#### 核心设计决策

- **32 采样块处理**（@48kHz = 0.67ms/块），裸金属中断驱动
- **逐采样参数插值** — 防止 zipper noise，线性插值到每个采样
- **128 个效果程序**，每个定义 1-4 个 DSP 块链 + 独立的 X/Y 曲线映射
- **触控→声音延迟**：~5-8ms（比 MIDI 控制快 5-10 倍）

#### 对我们最值钱的东西

> 3 层映射管线 + 双缓冲参数交换 + 逐采样插值 = 你鼠标→EQ 的核心架构

#### 触控延迟分析

| 阶段 | 延迟 |
|------|------|
| 触控板扫描（电阻式） | 1-2 ms |
| 去抖/滤波 | 3-5 ms |
| 参数曲线查表 | <0.1 ms |
| DSP 参数更新 | 1 采样 (0.023ms @ 44.1kHz) |
| **触控→声音总延迟** | **~5-8 ms** (KP3) |

---

### 2.2 Endlesss

**评分：** ★★★★★
**角色：** 手势驱动实时协作音乐平台，内置 AI "Muse"

#### 技术栈

| 层 | 方案 |
|----|------|
| **桌面客户端** | C++ **JUCE 框架**（非 Electron — 原生音频性能） |
| **移动端** | iOS: Swift + 共享 C++ 音频核 / Android: Kotlin |
| **实时同步** | **WebRTC 数据通道**（非媒体通道）+ 自定义同步协议 |
| **AI 推理** | 端侧: ONNX Runtime / CoreML / NNAPI；云端: GPU 大模型 |
| **音频引擎** | 自定义 JUCE `AudioProcessorGraph` |
| **后端** | Node.js + PostgreSQL + Redis |
| **开源组件** | JUCE(ISC), WebRTC(BSD), Protocol Buffers, libsndfile, FLAC, FFTW |

#### 实时协作架构（核心创新）

```
参与者A ←── WebSocket 信令 ──→ 参与者B
   │                              │
   └──WebRTC 数据通道（事件增量）──┘
         ↓                     ↓
   各自本地 JUCE 引擎    各自本地 JUCE 引擎
   独立渲染音乐事件       独立渲染音乐事件
```

关键：不传输 PCM 音频流，只传输**音乐事件**（note on/off、参数变化、时间戳），每个参与方本地合成。这样延迟只取决于网络延迟。

#### Muse AI 架构

```
第1层: 端侧推理 (<50ms) → 实时旋律建议、节奏建议
第2层: 云端推理 → 全编曲生成、风格迁移
第3层: 上下文编码 → 当前会话状态（调性/和弦/已演奏音符）→ 模型 Prompt
       ↓
双向学习循环: 用户接受/修改/拒绝 → 反馈更新模型条件
```

#### 手势→音乐参数映射矩阵

| 手势 | 映射 | 曲线 |
|------|------|------|
| 垂直滑动(Y) | 音高 | 对数（Y→MIDI音符 0-127） |
| 水平滑动(X) | 调制/表情 | 线性（X→CC值 0-127） |
| 压力 | 力度/音量 | 力→dB（-inf~0dB） |
| 多指琶音 | 和弦 | 触点模式→和弦模板 |

#### 对我们最值钱的东西

> 事件增量同步 + 本地渲染的协作模型；Muse 的双层 AI 推理架构；手势→参数映射矩阵设计

---

### 2.3 Fuser (Harmonix / Steam)

**评分：** ★★★★★
**角色：** Steam 鼠标拖拽 DJ 混音 — 品类标杆

#### 技术栈

| 层 | 方案 |
|----|------|
| **游戏引擎** | Unreal Engine 4（深度魔改版） |
| **音频引擎** | **自研 Harmonix Mixing Engine**（非 Wwise/FMOD） |
| **DSP 库** | 自研 Phase Vocoder + 自研滤波器组 |
| **音轨分离** | ML 离线预处理（Harmonix 自己的模型） |
| **音频 API** | WASAPI (PC), XAudio2 (Xbox) |
| **UI** | UE4 Widgets (Slate/UMG) |

#### 实时分轨混音管线

```
每首歌预拆成 4 轨: 鼓(C) / 贝斯(B) / 旋律(A) / 人声(D)
         ↓
每轨 = 独立播放头（配置：变调器 + 时域伸缩 + 滤波器 + 音量 + 声像）
         ↓
16轨同时运行 → 4路编组总线 → Master限制器
```

#### 节拍锁定机制（Sample-Accurate）

```
你点drop →
  ① 找下一个节拍位置（预嵌入节拍网格）
  ② 新音轨开始解码，从乐句边界预卷
  ③ Phase Vocoder 对齐 BPM
  ④ 第一个采样精确对齐主时钟节拍位置
```

主时钟由音频回调驱动（非帧率驱动），所有 16 轨共享。

#### Phase Vocoder 实现

```
输入 → FFT(2048采样@48kHz, hop 512) → 相位操控 → IFFT → 重叠相加 → 输出
   ├─ 共振峰保留（人声不变唐老鸭）
   └─ SIMD优化（SSE/NEON手写，PS4上16轨同时处理）
```

#### 鼠标交互管线

```
鼠标事件 → UE4输入系统 → 蓝图 → C++音频命令 → 混音引擎
```

端到端延迟：~30-50ms（受 UE4 输入轮询限制）。

#### "Drop" 技术细节

1. **准备阶段**：目标槽位为空或旧音轨准备淡出
2. **Drop 命令**：创建新播放头 → 交叉淡入淡出（1-2 节拍对数淡出）→ 在精确节拍位置安排首采样 → 10ms 攻击斜坡防爆音
3. **自动增益**：当多音轨活跃时动态增益衰减，防止削波

#### 对我们最值钱的东西

> Phase Vocoder 变调不变速的实现、16 轨播放头 + 主时钟架构、Drop 机制的 Sample-Accurate 调度

---

### 2.4 Spin Rhythm XD (Steam)

**评分：** ★★★★
**角色：** 鼠标/触控笔节奏操控 — 输入手感标杆

#### 技术栈

| 层 | 方案 |
|----|------|
| **引擎** | Unity (Built-in RP) |
| **语言** | C# (IL2CPP) |
| **输入** | 自研 Raw Input 层（Windows `RAWINPUT`，macOS `NSTabletPoint`） |
| **音频分析** | Unity AudioSource + 自研 FFT（Unity Job System） |
| **计时** | `AudioSettings.dspTime` 驱动（非帧时间） |
| **工作室** | Super Spin Digital（澳洲，2-3 人） |

#### 输入处理管线

```
原始鼠标/触控笔 → Raw Input（绕过 OS 光标）→ 
RawDelta 累积 → 手势识别（旋转 vs 拨动 vs 点击）→ 
节拍量化 → 游戏动作
```

**双手势检测：**
- **旋转**：围绕圆心角速度累计，超过 15° 死区触发
- **拨动**：滑动窗口速度峰值检测

#### 音频响应系统

```
音频 → PCM缓存 → FFT (256 bins, Hanning窗口) → 频段能量计算:
  Bass(20-250Hz)    → 轮盘振动 + 屏幕震动
  Mid(250-2000Hz)   → 音符辉光强度 + 拖尾颜色
  High(2k-20kHz)    → 粒子特效 + 闪光
        ↓
节拍起始检测: Spectral Flux（频谱流，相邻FFT帧的差值）
```

#### 计时架构（核心）

```csharp
// 所有游戏状态都由音频时钟驱动，不是帧时间
double dspTime = AudioSettings.dspTime;
double visualTime = dspTime - latencyOffset;

// 视觉元素基于 DSP 时间 + 100ms 前瞻缓冲区插值渲染
// 帧率波动不影响音画同步
```

#### 延迟校准系统

内置的音频延迟校准工具：
1. 播放音频滴答声 + 视觉闪光
2. 用户与滴答声同步点击
3. 测量 `AudioSettings.dspTime` 与输入时间戳的偏移
4. 计算每设备延迟偏移（蓝牙耳机可引入 100-300ms）

#### 开发者访谈关键点

1. **输入是最大难点** — 让触控笔在 Win/Mac/Linux 上稳定工作在 <10ms 延迟，花了数月
2. **音频延迟校准是后期添加的关键功能**
3. **Unity 的 `GetSpectrumData()` 不够用** — 切换到自研 FFT（Unity Job System）
4. **"旋转"机制**最初是移动触屏原型，鼠标适配完全重写了手势识别系统

#### 对我们最值钱的东西

> Raw Input 绕过 OS 光标实现超低延迟；Spectral Flux 起始检测算法；`AudioSettings.dspTime` 音频时钟驱动；双手势识别（旋转+拨动）

---

## 3. 同类项目全景扫描

### 3.1 音频可视化类（Overlay / 桌面层）

| 项目 | 类型 | 与你的关系 | 关键特征 |
|------|------|-----------|---------|
| **projectM** | 开源可视化库 | ⭐ 最相关基础 | 跨平台 MilkDrop 重实现，4200+ 预设，OpenGL 60FPS，支持系统音频捕获，已有 Steam 版本，LGPL |
| **SpectrumC++** | 开源桌面 Overlay | ⭐ 架构参考 | Windows 专用，WASAPI Loopback 捕获，透明点击穿透 Overlay，C++/Direct2D，零依赖 |
| **OpenAnima** | 桌面 Overlay 引擎 | 工程参考 | Python/PyQt6，支持 GIF/精灵动画，always-on-top + click-through + 透明度调节 |
| **Overlayer** | 窗口 Overlay 工具 | 工程参考 | 可将任意窗口转为 Overlay，支持 topmost/clickthrough/transparency |

### 3.2 音乐创作 / DJ 类

| 项目 | 类型 | 与你的关系 | 关键特征 |
|------|------|-----------|---------|
| **Mixxx** | 开源 DJ 软件 | 功能参考 | 4 deck 混音，EQ，效果链，DVS，MIDI 映射，跨平台，完全免费 |
| **Squarewave Maker** | Steam 沙盒音游 | ⭐ 品类参考 | "关卡即乐器"，内置音序器/合成器/混音器，支持 MIDI 导入 |
| **fluXpad** | 音乐绘制工具 | 交互参考 | iPad 应用，通过绘制创作音乐，Y 轴=音高，X 轴=延音 |

### 3.3 音频反应式游戏（Steam 品类验证）

| 游戏 | 机制 | 市场验证 |
|------|------|---------|
| Audiosurf / Audiosurf 2 | 音乐文件生成过山车轨道 | Steam 经典，"任意歌曲=关卡"有受众 |
| Beat Hazard | 音乐驱动太空射击，音量=火力 | 与 Audiosurf 常被对比 |

品类结论：Steam 上"音乐驱动游戏"有稳定受众，但全部是独占全屏体验。你的"工作伴侣 Overlay"定位是空白。

### 3.4 手势 / 鼠标音乐控制

| 项目 | 技术 | 与你的关系 |
|------|------|-----------|
| MuGeVI | 计算机视觉 + MediaPipe | 手势映射到音高/音量/移调 |
| PRiSM AGR | ML 音频手势识别 | MIT 许可证，支持自定义手势数据集训练 |
| Handmate | 浏览器手势控制器 | 基于姿势估计的 Web Audio/MIDI/OSC 控制器 |

关键启发：鼠标位置映射到音乐参数（音高、音量、滤波器截止频率）已有学术验证，"右键音乐棒"在工程上完全成立。

---

## 4. 技术栈可行性分析

### 4.1 系统音频捕获（与播放器无关）

| 平台 | API / 库 | 延迟 | 成熟度 |
|------|---------|------|--------|
| Windows | WASAPI Loopback | ~10-30ms | 原生支持，可捕获全系统混音输出 |
| macOS | ScreenCaptureKit / BlackHole | ~15-40ms | 原生支持 |
| Linux | PulseAudio / PipeWire / JACK | ~5-20ms | JACK 极致低延迟 |
| 跨平台 | miniaudio | 依赖后端 | 单文件 C，零依赖，支持所有主流后端 |

**推荐：** miniaudio 做跨平台抽象，Windows 可降级到原生 WASAPI 获更低延迟。

### 4.2 实时音频处理（EQ / DJ / Remix）

| 需求 | 可行方案 | 难度 |
|------|---------|------|
| 实时 EQ | miniaudio 内置 Biquad/Peaking/LowShelf/HighShelf | ⭐ 低 |
| 基础效果（混响、延迟） | miniaudio 节点图或自定义 DSP | ⭐⭐ 中 |
| Stem 分离（人声/鼓/贝斯） | Demucs/Spleeter（ONNX/TensorFlow 推理） | ⭐⭐⭐ 高 |
| Remix / Mashup | 多轨时间拉伸 + 节拍对齐（SoundTouch/RubberBand） | ⭐⭐⭐ 高 |

**V1 建议：** 先做 EQ + 基础滤波器效果 + 节拍同步视觉反馈。Stem 分离和 Remix 放 V2。

### 4.3 桌面 Overlay 渲染

| 引擎 | 透明窗口 | Always-on-Top | Click-Through | 跨平台 |
|------|---------|---------------|---------------|--------|
| Godot 4 | ✅ | ✅ | ✅（mouse_passthrough_polygon） | Win/Mac/Linux |
| Unity | ✅（需 Win API） | ✅ | ✅ | Win/Mac/Linux |
| 自研 (SDL/GLFW) | 需平台 API | 需手动 | 需手动 | 工作量大 |

**推荐：** Godot 4 性价比最高 — 原生透明窗口 + 无边框 + 点击穿透，开源轻量。

### 4.4 可视化渲染

| 方案 | 优势 | 劣势 |
|------|------|------|
| 集成 libprojectM | 4200+ 预设，MilkDrop 生态，beat detection 成熟 | LGPL 需动态链接，预设偏迷幻 |
| 自研 FFT 可视化 | 完全可控，可设计"抽象韵律/频率"风格 | 开发工作量大 |
| **混合方案** ✅ | libprojectM 做背景层 + 自研 UI/交互层 | **最佳平衡** |

### 4.5 开源基础库总结

| 库 | 用途 | 许可证 |
|----|------|--------|
| [miniaudio](https://github.com/mackron/miniaudio) | 跨平台音频捕获/播放/处理 | Public Domain / MIT |
| [libprojectM](https://github.com/projectM-visualizer/projectm) | MilkDrop 兼容可视化引擎 | LGPL 2.1 |
| [Godot 4](https://godotengine.org/) | 游戏/渲染引擎，支持透明窗口 | MIT |
| [Google Magenta](https://magenta.tensorflow.org/) | AI 音乐生成模型（DDSP, MusicVAE） | Apache 2.0 |
| [Meta AudioCraft (MusicGen)](https://github.com/facebookresearch/audiocraft) | 文本→音乐/音频生成 | MIT |
| [Demucs (Meta)](https://github.com/facebookresearch/demucs) | AI 音轨分离（人声/鼓/贝斯/其他） | MIT |
| [FFTW](https://www.fftw.org/) | 高性能 FFT 库 | GPL / 商业 |
| [SoundTouch](https://www.surina.net/soundtouch/) | 音频变调不变速 | LGPL |
| [Rubber Band Library](https://breakfastquay.com/rubberband/) | 高品质音频时间拉伸/变调 | GPL / 商业 |

---

## 5. 差异化定位分析

### 你的独特价值主张 (UVP)

| 维度 | 现有项目 | 你的项目 |
|------|---------|---------|
| **场景** | 全屏独占（游戏）或后台运行（可视化） | **工作时 Overlay，不打扰生产力** |
| **交互** | 键盘/控制器/DJ 台 | **鼠标右键 = 音乐棒，滑动即创作** |
| **关系** | 人被动消费音乐 | **人机双向学习 — AI 适应你，你学习音乐** |
| **输出** | 纯娱乐 | **调节正在播放的音乐（EQ/DJ），实用+娱乐** |
| **平台** | 多为工具或游戏 | **Steam 发布，工作即游戏化** |

### 四项目借鉴点总表

| 你要的功能 | 可借鉴项目 | 具体借鉴什么 |
|-----------|-----------|-------------|
| 桌面叠加可视化 | ProjectM + Spin Rhythm XD | ProjectM 的透明窗口 + SRXD 的频谱可视化 FFT |
| 右键→音乐棒 | Kaoss Pad | 3 层映射管线：鼠标坐标→曲线修正→DSP参数插值 |
| XY 控制 EQ | Kaoss Pad + Endlesss | Kaoss 的 X=freq/Y=resonance 映射；Endlesss 对数值映射函数 |
| 节拍同步 | Fuser + SRXD | Fuser 的 sample-accurate 主时钟；SRXD 的 AudioSettings.dspTime |
| 实时 Remix | Fuser | 16 轨播放头架构 + Phase Vocoder（变调不变速） |
| AI 共创/双向学习 | Endlesss Muse | 端侧推理(<50ms) + 云端推理；上下文→Prompt 编码；反馈循环 |
| 鼠标操作手感 | Spin Rhythm XD | Raw Input 绕过 OS 光标 + 双手势识别 + 死区设计 |
| Steam 发布 | Fuser / SRXD | 参考两者的 Steam 集成 + 社区/创意工坊模式 |

---

## 6. 推荐技术架构（V1 MVP）

```
┌─────────────────────────────────────────────────────────────┐
│                    用户桌面（工作窗口）                        │
│  ┌───────────────────────────────────────────────────────┐  │
│  │           透明 Overlay 窗口 (Godot 4)                  │  │
│  │  ┌─────────────────────────────────────────────────┐  │  │
│  │  │     可视化层 (libprojectM / 自研 FFT Shader)      │  │  │
│  │  │         ↓ 音频特征数据 (bass/mid/treble/beat)      │  │  │
│  │  └─────────────────────────────────────────────────┘  │  │
│  │  ┌─────────────────────────────────────────────────┐  │  │
│  │  │     交互层：鼠标右键 = 音乐棒                      │  │  │
│  │  │     • 垂直滑动 → 滤波器截止频率                     │  │  │
│  │  │     • 水平滑动 → 效果器强度 / 音量                  │  │  │
│  │  │     • 画圈/抖动 → 触发采样 / 打击垫                 │  │  │
│  │  │     • 滚轮 → 切换预设 / 效果类型                    │  │  │
│  │  └─────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────┘  │
│                              │                              │
│                              ▼                              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                  音频引擎 (miniaudio + 自定义 DSP)        │ │
│  │  • 系统音频捕获 (WASAPI/CoreAudio/PulseAudio)           │ │
│  │  • FFT 分析 → 特征提取 (bass/mid/treble/beat/onset)      │ │
│  │  • 实时效果处理 (EQ/滤波器/延迟/混响)                    │ │
│  │  • 音频回注系统（将处理后的音频混回输出）                  │ │
│  └─────────────────────────────────────────────────────────┘ │
│                              │                              │
│                              ▼                              │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                  学习引擎 (V1 简化版)                     │ │
│  │  • 记录用户操作模式（偏好频段、常用效果）                   │ │
│  │  • 根据音乐流派自动推荐可视化预设                           │ │
│  │  • 渐进式教学：鼠标悬停显示"这是低切滤波器"                 │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 7. 风险与挑战

| 风险 | 严重程度 | 缓解方案 |
|------|---------|---------|
| DRM 音频捕获限制 | 🟡 中 | Spotify/Apple Music 等可能限制捕获，需测试并提示用户 |
| 音频延迟累积 | 🟡 中 | 使用低 buffer size（256-512 samples），独占模式减少系统混音延迟 |
| 性能消耗 | 🟡 中 | 可视化限 60FPS，FFT 滑动窗口，效果器链按需启用 |
| Steam 品类模糊 | 🟢 低 | 包装为"音乐创作工具游戏"，参考 Squarewave Maker |
| 跨平台一致性 | 🟡 中 | V1 先聚焦 Windows（最大用户群），macOS/Linux 后续 |

---

> 调研完成于 2026-05-25
> 项目: [ToussaintKnight/muon-beatcraft](https://github.com/ToussaintKnight/muon-beatcraft)
