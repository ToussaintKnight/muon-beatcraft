# Muon Beatcraft × Zep — 融合分析报告

> 将 Zep (getzep.com) 的 Context Engineering 能力注入 muon-beatcraft，
> 构建真正的「人机双向学习」音乐共创系统

---

## 目录

1. [Zep 是什么](#1-zep-是什么)
2. [Graphiti 是什么](#2-graphiti-是什么)
3. [为什么 Zep 是 muon-beatcraft 的完美拼图](#3-为什么-zep-是-muon-beatcraft-的完美拼图)
4. [融合架构](#4-融合架构)
5. [具体应用场景](#5-具体应用场景)
6. [技术集成方案](#6-技术集成方案)
7. [Steam 生态中的差异化价值](#7-steam-生态中的差异化价值)

---

## 1. Zep 是什么

**Zep** 是一个 **Context Engineering（上下文工程）平台**，专门为 AI Agent 提供持久化、结构化、时间感知的上下文记忆。

### 核心能力

| 能力 | 说明 |
|------|------|
| **知识图谱 (Knowledge Graph)** | 统一的知识存储。节点=实体，边=事实/关系。动态更新 |
| **Graph RAG** | 基于图检索的增强生成，比传统 RAG 更精准 |
| **上下文组装 (Context Block)** | 自动组装当前线程最相关的用户摘要 + 事实 |
| **事实失效 (Fact Invalidation)** | 当新数据使旧事实无效时，在边上标记失效时间 |
| **上下文类型** | facts, entities, episodes, thread summaries, observations, user summary |
| **自定义实体/边类型** | 灵活的模式定义，适应任何领域 |

### 数据流

```
原始数据（JSON/文本/消息）→ 知识图谱（节点+边+时间戳）→
Context Block（最相关上下文组装）→ LLM / Agent 消费
```

---

## 2. Graphiti 是什么

**Graphiti**（26.5k ⭐ GitHub）是 Zep 开源的 **时序知识图谱引擎**，专门为 AI Agent 构建实时记忆。

| 维度 | 细节 |
|------|------|
| 仓库 | [github.com/getzep/graphiti](https://github.com/getzep/graphiti) |
| ⭐ Stars | 26,500+ |
| 开发活跃度 | 831 commits，最新 commit 4 天前 |
| SDK | Python / TypeScript / Go |
| 外部集成 | MCP Server（可通过 MCP 接入任何 Agent） |
| 核心特性 | 时序图、实时更新、反幻觉守卫、自定义实体类型 |

### Graphiti 的核心创新

```
传统 RAG：       文档 → 向量嵌入 → 相似度检索
                    ↓ 丢失关系和时序

Graph RAG (Zep)： 数据 → 知识图谱（实体+关系+时间戳）→
                  图遍历检索 → 精准上下文
                    ↓ 保留多跳关系和时序信息
```

---

## 3. 为什么 Zep 是 muon-beatcraft 的完美拼图

### 问题：muon-beatcraft 的「双向学习」引擎需要什么？

在项目的 `docs/research-report.md` 中，我们定义了"学习引擎"：

> **学习引擎 (V1 简化版)**
> - 记录用户操作模式（偏好频段、常用效果）
> - 根据音乐流派自动推荐可视化预设
> - 渐进式教学

但真正的"双向学习"远比这复杂：

| 需求 | 传统方案 | Zep 方案 |
|------|---------|---------|
| 记住用户偏好 | 本地 SQLite / JSON | **知识图谱** — 实体关系天然表达"用户→喜好→流派→时间" |
| 时序感知（品味随时间变化） | 时间戳字段 + 手动维护 | **时序图原生支持** — 事实有效期、失效时间自动管理 |
| 跨会话上下文 | 每次重新加载历史 | **Context Block** — 自动组装最相关的用户上下文 |
| 从行为推断意图 | 硬编码规则 | **Graph RAG** — 图遍历发现隐藏关系（"低代码日→喜欢重低音"） |
| 反幻觉 | — | **内置反幻觉守卫** — 确保图谱中的事实可靠 |

### 本质

> **muon-beatcraft 的"学习引擎"本质上就是一个时序知识图谱问题。**
>
> 用户 → 操作 → 音乐参数的映射，天然是"实体-关系-时间"的三元组。
> 与其从头造轮子，不如用 Zep/Graphiti 作为记忆骨架。

---

## 4. 融合架构

```
┌─────────────────────────────────────────────────────────────┐
│                   muon-beatcraft 应用层                       │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │        透明 Overlay + 可视化 + 鼠标交互                │    │
│  │   (Godot 4 / libprojectM / Raw Input)                │    │
│  └──────────────────────┬──────────────────────────────┘    │
│                         ↓                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │         事件记录层 (Event Recorder)                    │    │
│  │  捕获: {time, mouseX, mouseY, effect_type, param,    │    │
│  │          current_track_genre, bpm, day_of_week, ...} │    │
│  └──────────────────────┬──────────────────────────────┘    │
│                         ↓                                   │
├─────────────────────────┼───────────────────────────────────┤
│                         │                                    │
│  ┌──────────────────────▼──────────────────────────────┐    │
│  │        Zep / Graphiti — 时序知识图谱层                │    │
│  │                                                      │    │
│  │  实体 (Nodes):        关系 (Edges):                   │    │
│  │  • User                • PREFERS_GENRE (with time)    │    │
│  • Genre (Lo-fi/D&B/etc) • USES_EFFECT (with count)     │    │
│  •  Effect (EQ/Filter)   • PEAK_HOUR (when productive)  │    │
│  •  TimeSlot (AM/PM/...) • CREATED_PRESET (with freq)   │    │
│  •  Mood (codding/design)• LIKES_BPM_RANGE              │    │
│  •  Preset               • EVOLVED_FROM (taste drift)   │    │
│  •  Track/Genre           • ...                         │    │
│  │                                                      │    │
│  │  特性: 时序·反幻觉·自动失效·Context Block                     │    │
│  └──────────────────────┬──────────────────────────────┘    │
│                         ↓                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │         推理引擎 (Context → Action)                   │    │
│  │                                                      │    │
│  │  从 Zep 获取 Context Block →                         │    │
│  │  "现在是周二下午3点，用户正在写代码，                   │    │
│  │   上周同期偏好：低频增强 + 环境混响                      │    │
│  │   当前播放音乐类型：Lo-fi BPM 85"                       │    │
│  │  ↓                                                    │    │
│  │  自动推荐: EQ 预设 + 可视化风格                          │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. 具体应用场景

### 场景 1：自动品味道踪（"AI 越来越懂你"）

**问题：** 用户周二下午写代码喜欢重低音，但周五晚上做设计喜欢更干净的声音。传统系统记不住这种时序模式。

**Zep 方案：**
```
实体 [User: Sir] 
  └─→ PREFERS_GENRE [Genre: Lo-fi] 
        ├─ valid_from: Mon 14:00
        └─ valid_to: Mon 18:00 (coding hours)
  └─→ PREFERS_EFFECT [Effect: Bass Boost +3dB] 
        ├─ valid_from: Mon 14:00
        └─ context: "coding with DnB"
  └─→ PREFERS_EFFECT [Effect: Clean Flat] 
        ├─ valid_from: Fri 20:00
        └─ context: "designing"
```

→ Zep 的 Context Block 自动根据**当前时间+活动**返回最相关的偏好。

### 场景 2：创作模式学习（"你教的它都记得"）

用户画了一个 EQ 曲线（鼠标画圈 = 低切 + 高频增强）。

```
Event: {time, mouse_trajectory: "circle", 
        effect: "high_shelf", value: +4dB, 
        genre: "Synthwave", bpm: 128}

→ Graphiti 创建:
  [User] ──CREATED_PRESET── [Preset: "Synthwave Bright"]
  [Preset] ──USES_EFFECT── [EQ: HighShelf +4dB]
  [Genre: Synthwave] ──PAIRS_WITH── [EQ: HighShelf +4dB]
```

下次听到 Synthwave 时，系统自动推荐这个预设。

### 场景 3：品味漂移检测（"你真的变了"）

```
第1个月: [User] ──PREFERS── [BPM: 140-160] (Hardcore)
第3个月: [User] ──PREFERS── [BPM: 85-100] (Lo-fi)
```

Zep 的 **Fact Invalidation** 自动标记旧偏好已失效，新偏好生效。
→ 系统不会推荐 3 个月前你喜欢的重低音 Hardcore 预设。

### 场景 4：协作音乐共创（未来 Steam 创意工坊）

```
[User A] ──SHARED── [Preset: "Midnight Drive"]
[User B] ──FORKED── [Preset: "Midnight Drive (Remix)"]
    └─→ ADDED [Effect: Tape Delay]
```

Zep 的图可以建模整个社区的音乐共创图谱。

### 场景 5：反幻觉（AI 不会胡说）

Graphiti 内置反幻觉守卫。当系统需要推荐一个 EQ 预设时：

1. 从 Zep 获取 **已确认事实**（用户明确创建/点赞过的）
2. 不捏造用户行为
3. Context Block 中的所有事实都带时间戳，可追溯

---

## 6. 技术集成方案

### 集成方式

| 方式 | 说明 | 适用阶段 |
|------|------|---------|
| **Zep Cloud API** | 直接调用 Zep 云服务（最快） | V1 MVP 快速验证 |
| **Graphiti 自托管** | 本地部署开源 Graphiti | V2 生产环境 |
| **Graphiti MCP Server** | 通过 MCP 协议集成到 Godot 应用 | 任何阶段 |

### 数据模型设计

```python
# muon-beatcraft 的 Zep 实体类型
entities = {
    "user": {"description": "用户"},
    "genre": {"description": "音乐流派"},
    "effect": {"description": "效果器类型"},
    "preset": {"description": "用户自定义预设"},
    "track_mood": {"description": "音乐情绪/氛围"},
    "time_slot": {"description": "时间段（morning/afternoon/night）"},
    "activity": {"description": "当前活动（coding/design/browsing）"},
}

# 关系类型
edges = {
    "purchased": {"description": "用户购买了预设"},
    "prefers_genre": {"description": "偏好某流派"},
    "prefers_effect": {"description": "偏好某效果器"},
    "created_preset": {"description": "创建了预设"},
    "used_effect": {"description": "使用过效果器"},
    "pairs_with": {"description": "流派与效果器的自然搭配"},
    "evolved_from": {"description": "品味漂移的继承关系"},
    "forked": {"description": "预设的衍生（创意工坊）"},
}
```

### 事件→图谱的管道伪代码

```python
# 用户操作事件 → Graphiti 图谱写入
def on_user_action(event: UserActionEvent):
    graphiti.add_entity("user", event.user_id)
    graphiti.add_entity("genre", event.detected_genre)
    graphiti.add_entity("effect", event.effect_type)
    
    graphiti.add_edge(
        "user", event.user_id,
        "genre", event.detected_genre,
        "prefers_genre",
        properties={"confidence": event.repetition_count / 10}
    )
    
    graphiti.add_edge(
        "user", event.user_id,
        "effect", event.effect_type,
        "prefers_effect",
        properties={
            "value": event.parameter_value,
            "context": event.activity_type,
            "count": event.repetition_count
        }
    )

# 推荐时：从 Zep 获取上下文
def get_personalized_context(user_id: str, current_context: dict) -> str:
    return zep.get_context_block(
        user_id=user_id,
        context_filters={
            "time_of_day": current_context["hour"],
            "activity": current_context["activity"],
            "detected_genre": current_context["genre"],
        }
    )
```

---

## 7. Steam 生态中的差异化价值

### 竞品做不到的事

| 能力 | 传统音游 | muon-beatcraft + Zep |
|------|---------|---------------------|
| 记住你的品味 | ❌ 每次重置 | ✅ 时序图谱，"你变了它也知道" |
| 跨会话学习 | ❌ | ✅ Graph RAG 跨会话推理 |
| 个人化推荐 | ❌ 硬编码 | ✅ Context Block 动态组装 |
| 反幻觉 | ❌ | ✅ 内置守卫 |
| 社区图谱 | ❌ | ✅ 共创预设的"进化树" |
| 品味漂移检测 | ❌ | ✅ Fact Invalidation |

### Steam 创意工坊 × 图谱

```
创意工坊中的每个预设都是一个图节点。
用户 Fork → 修改 → 分享，形成"预设进化树"
[Original] → [Style A] → [Style A Remix v2]
          → [Style B] → [Style B + Ambient]

Zep 图谱可以:
• 推荐基于你历史偏好的预设
• 发现"和你品味相似的人还喜欢..."
• 展示预设的"基因谱系"
```

---

## 总结

| 维度 | 结论 |
|------|------|
| **Zep 角色** | muon-beatcraft 的**记忆骨架**和**个性化引擎** |
| **替代什么** | 替代自建用户偏好数据库 + 推荐系统 + 时序逻辑 |
| **差异化** | Steam 上唯一具备"机器学习你的音乐品味"能力的桌面音乐工具 |
| **集成难度** | 低 — Graphiti 有 MCP Server，可嵌入 Godot |
| **开源风险** | 无 — Graphiti MIT 协议 |
| **推荐行动** | V1 原型用 Zep Cloud API（免费层），V2 迁移到 Graphiti 自托管 |

---

> 分析完成于 2026-05-25
> 项目: [ToussaintKnight/muon-beatcraft](https://github.com/ToussaintKnight/muon-beatcraft)
> Zep: [getzep.com](https://app.getzep.com/) | [Graphiti GitHub](https://github.com/getzep/graphiti)
