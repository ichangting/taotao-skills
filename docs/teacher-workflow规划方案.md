# teacher-workflow 元技能规划方案

> **状态**：规划中（待确认后进入实现）
> **对齐**：`ARCHITECTURE.md` §2 L0 编排层 / §6 用户分层入口 / §8 演进方向
> **第一性原理**：21 个 L1 技能已覆盖"备→教→练/批→评→研→输出"全环节，但教师面对 21 个扁平技能名不知该选哪个。teacher-workflow 不是新能力，而是**导航层**——识别教师意图，路由到正确的技能链，串联数据流，末步默认过 doc-review 收口。

---

## 0. 问题定义

| 现状痛点 | 证据 |
|---|---|
| 教师面对 21 个技能名无法选择 | README 已做"按身份选"入口，但仍是手动挑技能 |
| 技能串联规则只在 README 文本与 prompt 里，无机器可读契约 | 蓝图问题 1"只有工具箱没有操作系统"，12 技能时尚可，21 技能时认知负担显著 |
| 改名即破链 | 本轮 guwen-cidian→gushiwen 改名需手动改 38+22 个文件 |
| 护栏靠自觉 | 生产类技能默认不串 doc-review，质量无保障 |

**teacher-workflow 解决的核心问题**：让教师说"我要备一节课"，而不是"我要调用 k12-lesson-planning-zh 然后 gushiwen 然后 doc-review"。

---

## 1. 定位与边界

### 是什么

teacher-workflow 是 **L0 编排层元技能**——一个意图路由器 + 技能链编排器 + 数据流串联器。它本身不生产内容，只做三件事：

1. **意图识别**：把教师的自然语言需求映射到工作流场景
2. **技能链路由**：按场景自动编排所需的 L1 技能序列
3. **数据流串联 + 末步收口**：上游产出自动喂给下游，关键产出默认过 doc-review

### 不做什么（边界）

- **不替代任何 L1 技能的判断**：只编排，不生产。教案质量由 k12 负责，字词准确性由 gushiwen 负责
- **不新增数据源**：所有数据仍走 L2 单一数据源（curriculum-standard / gushiwen / 品牌规范）
- **不锁定技能调用顺序**：教师可随时打断、跳过、插入任意技能
- **不做学生端**：仅教师端，合规红线不变

---

## 2. 核心设计

### 2.1 意图识别 → 场景路由

教师不关心技能名，只关心"我要做什么"。teacher-workflow 识别 6 类核心意图，每类对应一条预设技能链：

| 意图信号（教师会说的话） | 场景 | 预设技能链 |
|---|---|---|
| "备一节课""我要讲《XX》""备七年级上册第X单元" | **新课备课** | k12-lesson-planning-zh →〔文言/古诗词时〕gushiwen + gushi-appreciation → anticipated-misconceptions → doc-review |
| "出一张卷""期中卷""中考模拟" | **命题组卷** | jiangxi-zhongkao-beikao（卷面结构+考情）→ mingti-zujuan → doc-review |
| "批作文""这篇作文怎么评" | **作文批改** | zuowen-grading →〔含古诗文引用时〕gushiwen 核对 → doc-review（语言关） |
| "中考复习""三年考情""备考方案" | **中考备考** | jiangxi-zhongkao-beikao（数据）→ zhongkao-analysis（如非江西）→ whole-book-reading（名著板块）→ formative-assessment（检查点） |
| "写论文""课题申报""教学案例" | **教研写作** | jiaoyan-writing → doc-review（四关收口）→〔引古文处〕gushiwen + 王力视角 |
| "整本书阅读""名著导读" | **整本书阅读** | whole-book-reading →〔跨学科延伸时〕interdisciplinary-learning → knowledge-card（学生卡片） |

### 2.2 场景包（组合预设）

对齐 ARCHITECTURE.md §6 用户分层入口矩阵，将技能链固化为 5 个场景包，降低新手门槛：

| 场景包 | 面向 | 包含技能链 | 触发词 |
|---|---|---|---|
| **备课包** | 新手教师 / 日常备课 | k12 + gushiwen + gushi-appreciation + anticipated-misconceptions + kejian-generator + doc-review | "备课""我要讲""备一节" |
| **中考包** | 中考毕业班 | jiangxi-zhongkao-beikao + zhongkao-analysis + whole-book-reading + formative-assessment + mingti-zujuan | "中考""复习""备考""模拟卷" |
| **整本书包** | 名著教学 | whole-book-reading + knowledge-card + wordfreq（文本分析） | "名著""整本书""导读" |
| **论文包** | 教研命题 | jiaoyan-writing + doc-review + gushiwen（古文引用）+ 王力/吕叔湘视角 | "论文""课题""案例""教研" |
| **批改包** | 日常批改 | zuowen-grading + gushiwen（引用核对）+ doc-review（语言关） | "批作文""批改""评语" |

### 2.3 条件分支规则

技能链不是线性流水线，而是带条件分支的决策树。关键分支规则：

```
新课备课链
├─ 文体 = 文言文/古诗词？
│   ├─ 是 → 插入 gushiwen（字词串讲）+ gushi-appreciation（鉴赏素材）
│   └─ 否 → 跳过，k12 内置 yuwen.md 足够
├─ 需要分层？
│   ├─ 是 → lesson-differentiation（已有教案改分层）
│   └─ 否 → k12 分层页一次性产出
├─ 需要课件？
│   ├─ 是 → kejian-generator（教案→课件大纲）
│   └─ 否 → 跳过
├─ 需要知识卡片？
│   ├─ 是 → knowledge-card
│   └─ 否 → 跳过
└─ 末步 → doc-review 收口

命题组卷链
├─ 地区 = 江西？
│   ├─ 是 → jiangxi-zhongkao-beikao（卷面结构+考情）
│   └─ 否 → zhongkao-analysis（通用框架，教师填数据）
├─ 含文言文？
│   ├─ 是 → gushiwen（字词准确）
│   └─ 否 → 跳过
└─ 末步 → doc-review（题干/选项/答案文本四关）
```

### 2.4 数据流串联

上游技能的产出自动作为下游技能的输入，教师无需手动复制粘贴：

| 上游产出 | 格式 | 下游消费 |
|---|---|---|
| k12 的 `lesson.json` | JSON | lesson-differentiation 渲染、kejian-generator 转译 |
| gushiwen 的字词卡片 | Markdown | k12 教案引用、anticipated-misconceptions 迷思数据 |
| gushi-appreciation 的鉴赏卡 | Markdown | k12 教案引用、knowledge-card 默写卡 |
| jiangxi-zhongkao-beikao 的考情数据 | Markdown | mingti-zujuan 双向细目表、formative-assessment 考点 |
| zuowen-grading 的批改报告 | Markdown | doc-review 语言关复用 |

### 2.5 护栏内建

关键产出默认在链末调用 doc-review 收口，对齐 ARCHITECTURE.md §1 设计原则 5：

| 产出类型 | 收口方式 |
|---|---|
| 教案 / 学生材料 | doc-review 四关（文字/语法/用词/文风） |
| 试卷题干 / 选项 / 答案 | doc-review 四关 |
| 鉴赏文字 / 古文引用 | doc-review 古文引用专项（作者/篇目/原文核对） |
| 教研论文 / 课题 | doc-review 四关 + 古文引用专项 |
| 公众号文章 / 配图文案 | doc-review 四关 + 品牌声音核对 |

教师可显式说"不用审核"跳过收口，但默认行为是收口。

---

## 3. 技术实现方案

### 3.1 SKILL.md 结构

```yaml
---
name: teacher-workflow
display-name: 教学工作流
description: |
  教学意图路由器与技能链编排器。识别教师的自然语言需求，
  自动路由到正确的技能组合，串联数据流，末步默认过 doc-review 收口。
  当教师说"备一节课""出张卷""批作文""写论文""名著导读"等场景级需求时触发，
  而非单独调用某个具体技能时。
version: 1.0.0
author: 涛涛
license: MIT
category: 编排层
depends-on: [curriculum-standard]
disable-model-invocation: false
homepage: https://github.com/ichangting/taotao-skills/tree/main/skills/teacher-workflow
---
```

### 3.2 references/ 目录结构

```
teacher-workflow/
├── SKILL.md                          # 主文件：意图识别规则 + 路由表 + 分支规则
└── references/
    ├── 场景路由表.md                  # 6 类意图 → 技能链的完整映射表
    ├── 分支规则.md                    # 条件分支决策树（文体/地区/分层/课件等）
    ├── 场景包预设.md                  # 5 个场景包的技能组合与触发词
    └── 技能依赖图.md                  # 21 个技能的 depends-on 关系图（机器可读）
```

### 3.3 意图识别规则

采用"关键词匹配 + 上下文推断"双层识别：

**第一层：关键词匹配**（快速路由）

| 关键词 | 路由到 |
|---|---|
| 备课/教案/我要讲/备一节 | 备课包 |
| 出卷/试卷/期中/期末/模拟卷/组卷 | 命题组卷链 |
| 批作文/批改/评语/作文升格 | 批改包 |
| 中考/复习/备考/考情/三年真题 | 中考包 |
| 论文/课题/案例/教研/职称 | 论文包 |
| 名著/整本书/导读/昆虫记/朝花夕拾 | 整本书包 |

**第二层：上下文推断**（消歧义）

当关键词命中多个场景时，按上下文消歧：

| 歧义场景 | 消歧规则 |
|---|---|
| "讲《岳阳楼记》"命中备课 + 文言 | 优先备课包，链内自动插入 gushiwen + gushi-appreciation |
| "中考名著"命中中考 + 整本书 | 优先中考包，链内插入 whole-book-reading |
| "写教学案例"命中论文 + 备课 | 优先论文包（教学案例属教研写作） |
| "分层备《春》"命中分层 + 备课 | 判断是否已有教案：有→lesson-differentiation；无→k12 一次性产出分层 |

### 3.4 与 L1 技能的契约

teacher-workflow 不直接调用 L1 技能的内部逻辑，而是通过两种方式编排：

1. **声明式推荐**：识别意图后，向教师推荐技能链顺序，教师确认后逐个激活
2. **数据流传递**：上游产出以 Markdown/JSON 格式暂存，下游技能激活时自动注入上下文

这种设计保证了：
- L1 技能仍可独立使用（不依赖 teacher-workflow）
- teacher-workflow 失效时，教师仍可手动调用各技能（降级不中断）
- 新增 L1 技能时，只需在路由表加一行，不影响现有链路

---

## 4. 用户故事

### 故事 1：新手教师备课

> 教师说："帮我备七年级上册《次北固山下》"
>
> teacher-workflow 识别：备课包 + 文言古诗词分支
> → 激活 k12-lesson-planning-zh（生成教案骨架）
> → 自动插入 gushiwen（查"客路""归雁"等字词）
> → 自动插入 gushi-appreciation（出鉴赏卡：意象/手法/名句）
> → 自动插入 anticipated-misconceptions（预判"生≠升""雁≠燕"等迷思）
> → 末步 doc-review 收口
>
> 教师全程只说了一句话，拿到：教案 + 字词卡 + 鉴赏卡 + 迷思预判 + 审核报告

### 故事 2：中考毕业班复习

> 教师说："江西中考语文三年命题趋势，出一张模拟卷"
>
> teacher-workflow 识别：中考包 + 命题组卷链
> → 激活 jiangxi-zhongkao-beikao（三年考情数据）
> → 激活 mingti-zujuan（按考情出双向细目表 + 试卷）
> → 链内 gushiwen（文言文字词准确）
> → 末步 doc-review（题干/选项/答案四关）
>
> 教师拿到：考情报告 + 模拟卷 + 答案 + 审核报告

### 故事 3：教研论文

> 教师说："写一篇《整本书阅读教学策略》的教学论文"
>
> teacher-workflow 识别：论文包
> → 激活 jiaoyan-writing（出框架 + Word 排版）
> → 链内 whole-book-reading（名著教学数据支撑）
> → 链内 gushiwen（古文引用核对）
> → 末步 doc-review（四关 + 古文引用专项 + 品牌声音）
>
> 教师拿到：论文初稿 + 审核报告 + 修改建议

---

## 5. 与现有架构的对接

### 5.1 补入 ARCHITECTURE.md L0 层

```
L0 编排层
├── teacher-workflow（本技能）
└── 场景包预设（备课包/中考包/整本书包/论文包/批改包）
```

### 5.2 依赖 frontmatter 的 depends-on 字段

teacher-workflow 的路由表基于各技能 frontmatter 的 `depends-on` 字段自动组链。本次优化已为 8 个技能补全了 depends-on，剩余技能需逐步补全：

| 已有 depends-on | 待补 depends-on |
|---|---|
| gushi-appreciation, anticipated-misconceptions, formative-assessment, lesson-differentiation, mingti-zujuan, knowledge-card, kejian-generator, zhongkao-analysis, jiangxi-zhongkao-beikao, interdisciplinary-learning | k12-lesson-planning-zh, whole-book-reading, zuowen-grading, jiaoyan-writing, doc-review, gushiwen, wordfreq, article-illustration, wangli-perspective, lvshuxiang-perspective |

### 5.3 改名不破链

depends-on 声明的是技能 ID 而非路径。当技能改名时（如 guwen-cidian→gushiwen），只需：
1. 改技能目录名 + SKILL.md 的 name 字段
2. 全局替换引用（已用脚本自动化）
3. teacher-workflow 路由表自动生效（因为它引用的是 name 而非路径）

---

## 6. 实现路线图

### Phase 1：MVP（2 人周）

**目标**：实现意图识别 + 场景路由 + 声明式推荐

- [ ] SKILL.md：意图识别规则 + 6 类场景路由表
- [ ] references/场景路由表.md：完整映射表
- [ ] references/场景包预设.md：5 个场景包
- [ ] 声明式推荐：识别后推荐技能链顺序，教师确认后逐个激活
- [ ] 不含自动数据流传递（Phase 2 做）

### Phase 2：数据流串联（2 人周）

**目标**：上游产出自动注入下游上下文

- [ ] references/分支规则.md：条件分支决策树
- [ ] references/技能依赖图.md：21 技能 depends-on 关系图
- [ ] 数据流传递：上游产出暂存为 Markdown/JSON，下游激活时自动注入
- [ ] 护栏内建：末步默认调用 doc-review

### Phase 3：补全 depends-on + 评测（1 人周）

**目标**：全仓库 frontmatter 规范化 + 质量评测

- [ ] 为剩余 10 个技能补全 depends-on 字段
- [ ] evals/ 新增 teacher-workflow 的 P/R/O/M rubric
- [ ] 回归测试：6 类场景的端到端链路验证

### Phase 4：场景包细化与文档（1 人周）

**目标**：README 重构 + 场景包文档

- [ ] README 按"场景包"重构（从"按身份选"升级为"按场景选"）
- [ ] 每个场景包写一段 5 分钟体验路径
- [ ] ARCHITECTURE.md L0 层补入 teacher-workflow

---

## 7. 风险与护栏

| 风险 | 护栏 |
|---|---|
| 路由误判（意图识别不准） | 声明式推荐先展示技能链让教师确认，不自动执行；教师可随时打断 |
| 技能链过长导致响应慢 | 每链最多 5 步；超长链拆分为子链，教师按需激活 |
| 依赖技能未安装 | 降级提示"建议安装 XX 技能以获得完整体验"，不中断当前链 |
| 数据流传递失败 | 上游产出以 Markdown 暂存，教师可手动复制给下游 |
| 新增技能未纳入路由表 | 路由表为 Markdown 文件，新增技能时加一行即可 |
| 替代教师判断 | teacher-workflow 只编排不生产；每步产出教师可修改 |

---

## 8. 待确认项

1. **实现优先级**：Phase 1 MVP 是否先做？还是等 depends-on 全部补全后再做？
2. **场景包数量**：5 个场景包是否足够？是否需要新增"分层教学包""跨学科包"？
3. **数据流传递方式**：用 Markdown 暂存 + 上下文注入，还是用 JSON 结构化传递？
4. **与 README 的关系**：teacher-workflow 的场景包是否替代 README 的"按身份选"入口，还是两者并存？
5. **disable-model-invocation**：teacher-workflow 设为 false（模型可自动触发）还是 true（仅用户显式触发）？

---

## 9. 成功指标

| 指标 | 目标 | 衡量方式 |
|---|---|---|
| 教师找技能耗时 | 从"翻 21 个技能名"降至"说一句话" | 用户测试：任务完成时间 |
| 技能链准确率 | 意图识别命中率 ≥90% | evals/ 回归测试 |
| 护栏覆盖率 | 关键产出 doc-review 收口率 100%（默认） | 产出末步是否含审核报告 |
| 改名破链修复成本 | 从"手动改 60 个文件"降至"改 1 个 name + 跑脚本" | 改名后回归测试通过率 |
| 新手上手门槛 | 新手教师 5 分钟内完成第一次备课 | 用户测试：首次成功体验时间 |
