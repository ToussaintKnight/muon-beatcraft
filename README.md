<div align="center">
  <h1>🎵 Muon Beatcraft</h1>
  <p><strong>桌面音乐可视化 + 鼠标即乐器 + AI 共创</strong></p>
  <p>把工作变成游戏 — 随时随地在桌面上开玩</p>
  <p>
    <a href="https://github.com/ToussaintKnight/muon-beatcraft"><strong>探索文档 »</strong></a>
    <br /><br />
    <a href="#项目概述">项目概述</a> ·
    <a href="#核心功能">核心功能</a> ·
    <a href="#技术架构">技术架构</a> ·
    <a href="#对标研究">对标研究</a> ·
    <a href="#路线图">路线图</a>
  </p>
</div>

---

## 项目概述

一个在电脑上工作时运行的 **桌面透明叠加层应用**，将工作时的背景音乐变成可交互、可创作的"音乐画布"。

### 核心理念

> 工作 + 听歌 5 年+ 的生活方式 → 让听歌本身成为创作

| 维度 | 描述 |
|------|------|
| 🎨 **可视化** | 超低延迟音频频谱、韵律、频率的透明桌面 Overlay，与播放器无关 |
| 🎮 **创作** | 鼠标右键 = 音乐棒，滑动控制 EQ/效果器/Remix |
| 🤖 **AI 共创** | 人机双向学习 — AI 适应你的品味，你学习音乐表达 |
| 🚀 **发布** | Steam 平台，工作即游戏 |

## 核心功能

### V1（MVP）

- [x] 桌面透明 Overlay 可视化（系统音频捕获 → FFT → 实时频谱/韵律显示）
- [x] 鼠标右键 → 音乐棒：滑动控制 EQ（X=频率选择，Y=增益/衰减）
- [x] 节拍同步的视觉反馈

### V2

- [ ] 实时效果器（混响、延迟、滤波器）
- [ ] AI 音轨分离（Stem Separation）→ 实时 Remix
- [ ] 用户操作模式学习 → 智能预设推荐

### V3+

- [ ] 键盘创作模式
- [ ] 双向学习循环
- [ ] Steam 创意工坊社区预设分享

## 技术架构

```
┌─────────────────────────────────────────────────────┐
│                    用户桌面（工作窗口）                 │
│  ┌───────────────────────────────────────────────┐  │
│  │       透明 Overlay 窗口 (Godot 4 / Unity)      │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  可视化层 (libprojectM / 自研 FFT Shader) │  │  │
│  │  │          ↓ 音频特征数据                   │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  │  ┌─────────────────────────────────────────┐  │  │
│  │  │  交互层：鼠标右键 = 音乐棒                │  │  │
│  │  │  • 垂直滑动 → 滤波器截止频率               │  │  │
│  │  │  • 水平滑动 → 效果器强度 / 音量            │  │  │
│  │  │  • 画圈/抖动 → 触发采样 / 打击垫           │  │  │
│  │  └─────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────┘  │
│                          │                          │
│                          ▼                          │
│  ┌───────────────────────────────────────────────┐  │
│  │  音频引擎 (miniaudio + 自定义 DSP)              │  │
│  │  • 系统音频捕获 (WASAPI/CoreAudio/PulseAudio)   │  │
│  │  • FFT 分析 → 特征提取                          │  │
│  │  • 实时效果处理 (EQ/滤波器/延迟/混响)             │  │
│  │  • 音频回注系统                                 │  │
│  └───────────────────────────────────────────────┘  │
│                          │                          │
│                          ▼                          │
│  ┌───────────────────────────────────────────────┐  │
│  │  学习引擎                                       │  │
│  │  • 记录用户操作模式                              │  │
│  │  • 根据音乐流派自动推荐可视化/效果预设              │  │
│  │  • 渐进式教学：悬停提示                           │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### 推荐技术栈

| 层 | 方案 | 理由 |
|----|------|------|
| **游戏/渲染引擎** | Godot 4 | 原生支持透明窗口 + 点击穿透 + 跨平台，开源轻量 |
| **音频捕获** | miniaudio / WASAPI | 跨平台音频捕获库，单文件 C，零依赖 |
| **可视化核心** | libprojectM (LGPL) / 自研 FFT Shader | MilkDrop 兼容，4200+ 预设，OpenGL 60FPS |
| **DSP 处理** | miniaudio 节点图 / JUCE | 实时 EQ/滤波器/效果器 |
| **AI 共创** | Google Magenta / Meta AudioCraft | 开源 AI 音乐模型，可本地推理 |
| **鼠标交互** | Raw Input API | 绕过 OS 光标，实现超低延迟 |
| **发布平台** | Steam + Steamworks SDK | 创意工坊、成就系统 |

## 对标研究

详见 [`docs/research-report.md`](docs/research-report.md)

### 四大核心对标项目

| 项目 | 评分 | 可借鉴核心 |
|------|------|-----------|
| **Korg Kaoss Pad** ⭐ | ★★★★★ | XY 触摸→音乐参数 3 层映射管线、逐采样参数插值 |
| **Endlesss** | ★★★★★ | 手势→参数映射矩阵、Muse AI 双层推理架构、事件增量同步 |
| **Fuser (Harmonix)** | ★★★★★ | 16 轨播放头 + 主时钟架构、Phase Vocoder、Sample-Accurate 节拍锁定 |
| **Spin Rhythm XD** | ★★★★ | Raw Input 绕过 OS 光标、Spectral Flux 起始检测、AudioSettings.dspTime 时钟驱动 |

### 开源基础库推荐

| 库 | 用途 | 许可证 |
|----|------|--------|
| [miniaudio](https://github.com/mackron/miniaudio) | 跨平台音频捕获/播放 | Public Domain / MIT |
| [libprojectM](https://github.com/projectM-visualizer/projectm) | MilkDrop 可视化引擎 | LGPL 2.1 |
| [Godot 4](https://godotengine.org/) | 游戏/渲染引擎 | MIT |
| [Google Magenta](https://magenta.tensorflow.org/) | AI 音乐生成 | Apache 2.0 |
| [Meta AudioCraft](https://github.com/facebookresearch/audiocraft) | 文本→音乐生成 | MIT |
| [FFTW](https://www.fftw.org/) | 实时 FFT 分析 | GPL / 商业授权 |

## 路线图

- [ ] **Phase 0: 原型验证** — Godot 4 + miniaudio 搭建透明 Overlay 原型
- [ ] **Phase 1: 可视化层** — 系统音频捕获 → FFT → 实时频谱 Overlay
- [ ] **Phase 2: 交互层** — 鼠标右键音乐棒，X/Y 控制 EQ
- [ ] **Phase 3: 效果层** — 实时效果器链（混响、延迟、滤波器）
- [ ] **Phase 4: AI 共创** — 操作模式学习 → 智能推荐
- [ ] **Phase 5: Steam 发布** — 商店页、创意工坊、成就系统
- [ ] **Phase 6: 双向学习** — AI 适应你，你学习音乐表达

## 许可证

MIT License — 详见 [LICENSE.txt](LICENSE.txt)

## 项目链接

[https://github.com/ToussaintKnight/muon-beatcraft](https://github.com/ToussaintKnight/muon-beatcraft)
