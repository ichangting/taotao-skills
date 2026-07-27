# Skill 写作审查报告（基于 writing-great-skills 框架）

> 审查日期：2026-07-26 ｜ 审查范围：17 个技能的 SKILL.md ｜ 审查框架：writing-great-skills
> 本文档是后续技能改动的**规范依据**，所有改动须对照本文档的判定与行动项执行。

---

## 一、审查框架（6 个维度）

依据 writing-great-skills 技能定义的 6 个 failure mode 与核心概念审查：

| 维度 | 核心问题 | 判定标准 |
|------|----------|----------|
| **Description 失职** | 触发不可靠 | model-invoked 的 description 必须前置 leading word + 每个 branch 一个触发器 |
| **Sprawl（臃肿）** | SKILL.md 过长 | reference 被错放在 step 层，应通过 context pointer 推到 `references/` |
| **Completion Criterion 缺失** | premature completion 无人防守 | 每个步骤必须有可检查、可判定的完成标准 |
| **Duplication（重复）** | 违反 single source of truth | 同一含义只能存一处，改一处即生效 |
| **No-op（无效指令）** | 付 context load 说废话 | 改 vs 不改行为：不改变模型默认行为的指令即 no-op |
| **Negation（否定式）** | 越禁越错 | 应陈述目标行为，让被禁行为永不出现 |

---

## 二、逐技能诊断

### A. 备课设计域

#### 1. k12-lesson-planning-zh（备课助手）— 362 行
- **Description**：✅ 合格。含正向触发 + 反向排除。
- **Sprawl**：⚠️ 中度。JSON Schema、块类型表（26 行）、密度规则内联，可部分外推。
- **Completion Criterion**：⚠️ 隐含存在（"各环节分钟之和恰好等于课时"）但分散，未集中表述。
- **Negation**：❌ 严重。"绝不要写排版代码""绝不要把手写内容另存""不要打开、cat、head、grep 渲染脚本"——应改正面表述。
- **行动**：negation 改正面；块类型表外推到 references/。

#### 2. whole-book-reading（整本书阅读）
- **Description**：待复核。
- **行动**：抽查后补录。

#### 3. interdisciplinary-learning（跨学科设计）
- **Description**：待复核。
- **行动**：抽查后补录。

#### 4. article-illustration（配图规划）
- **Description**：待复核。
- **行动**：抽查后补录。

#### 5. kejian-generator（课件生成）
- **Description**：待复核。
- **行动**：抽查后补录。

#### 6. knowledge-card（知识卡片）
- **Description**：✅ 合格。含触发词与"不适用"边界。
- **Completion Criterion**：⚠️ 五步流程有隐含标准，未显式表述。
- **行动**：补显式完成标准。

### B. 文言古汉语域

#### 7. guwen-cidian（文言词典）— 数据中枢
- **Description**：✅ 优秀。触发词密集，中英双语。
- **Completion Criterion**：✅ 优秀。每个模式都有明确标准（"义项列表非空且按中考频度排序""本句语境判定栏"）。
- **整体**：标杆技能，作为其他技能的对标参照。

#### 8. gushi-appreciation（古诗文鉴赏）
- **命名**：❌ 严重。目录内文件为小写 `skill.md`，其余 16 个技能均为大写 `SKILL.md`，可能导致部分客户端扫描遗漏。
- **Description**：✅ 合格。
- **行动**：重命名为 `SKILL.md`。

#### 9. wangli-perspective（王力视角）
- **Description**：待复核（user-invoked，description 为人类面向）。
- **行动**：抽查后补录。

#### 10. lvshuxiang-perspective（吕叔湘视角）
- **Description**：待复核（user-invoked，description 为人类面向）。
- **行动**：抽查后补录。

### C. 评价考情域

#### 11. jiangxi-zhongkao-beikao（江西中考备考）
- **Description**：待复核。
- **行动**：抽查后补录。

#### 12. zhongkao-analysis（中考分析）
- **Description**：待复核。
- **行动**：抽查后补录。

#### 13. wordfreq（文本词频）— 490 行
- **Description**：❌ 严重。仅"文档词频分析统计技能"一句，零触发词，agent 无法据此触发。
- **Sprawl**：❌ 严重。8 个 Step 全是 Python 代码教学（jieba、wordcloud、matplotlib），无 scripts/ 目录，代码全内联。
- **Completion Criterion**：❌ 严重。Step 1-8 全无完成标准。
- **Duplication**：⚠️ 停用词表、依赖说明在正文与注意事项重复。
- **No-op**：⚠️ Step 3"去除特殊字符"、Step 4 基础分词代码，模型默认就会做。
- **行动**：重写 description；代码外推到 scripts/ 或 references/；补完成标准；删 no-op。

#### 14. zuowen-grading（作文批改）
- **Description**：✅ 优秀。中英双语、触发词丰富。
- **Completion Criterion**：⚠️ 五种用法有隐含标准，未显式表述。
- **行动**：补显式完成标准。

#### 15. mingti-zujuan（命题组卷）
- **Description**：待复核。
- **行动**：抽查后补录。

### D. 教研写作域

#### 16. jiaoyan-writing（教研写作）— 904 行 ❌ 最严重
- **Description**：❌ 严重。仅"教研课题/论文/教学案例辅助撰写技能，内置 PDF 解析和 Word 排版能力"——零触发词。
- **Sprawl**：❌ 极严重。Python 代码块（pdfplumber、python-docx 各 60+ 行）、Word 排版规范表、课题申报书框架、教研论文框架、教学案例框架、研究报告框架——全是 reference 错放在 step 层。
- **Completion Criterion**：❌ 严重。Step 1-6 无完成标准。
- **Duplication**：❌ 严重。"教研前沿方向"表格出现 2 次；"格式规范"出现 3 次；"注意事项"7 条里 4 条同义重复。
- **No-op**：⚠️ "本技能提供框架和初稿，需结合个人实践修改完善"重复多次。
- **行动**：全面重构——重写 description；代码/模板/框架全推到 references/；补完成标准；删重复。

#### 17. doc-review（文稿审核）
- **Description**：✅ 优秀。中英双语、触发词密集、含模式分支。
- **Completion Criterion**：✅ 优秀。每步有明确完成标准（"未读检查清单就出报告属于严重失误"）。
- **整体**：标杆技能。

---

## 三、优先级排序（三档）

### 止血档（P0，立即执行）
解决"agent 触发不了"与"客户端扫不到"的断裂：

| # | 行动 | 技能 | 原因 |
|---|------|------|------|
| 1 | 重写 description（补 leading word + 触发词） | jiaoyan-writing | 零触发词，agent 无法触发 |
| 2 | 重写 description（补 leading word + 触发词） | wordfreq | 零触发词，agent 无法触发 |
| 3 | 重命名 skill.md → SKILL.md | gushi-appreciation | 命名不一致，客户端可能扫不到 |

### 瘦身档（P1，紧接执行）
解决 reference 错放在 step 层导致的 sprawl：

| # | 行动 | 技能 | 预估外推内容 |
|---|------|------|-------------|
| 4 | 拆分：代码/模板/框架推到 references/ | jiaoyan-writing | Python 代码、Word 排版规范、3 类框架模板、研究报告模板 |
| 5 | 拆分：Python 代码推到 references/ 或 scripts/ | wordfreq | jieba/wordcloud/matplotlib 代码、停用词表、输出模板 |

### 升级档（P2，收尾执行）
补全完成标准、消除 no-op 与 negation：

| # | 行动 | 技能 |
|---|------|------|
| 6 | 补显式 completion criterion | wordfreq、jiaoyan-writing、knowledge-card、zuowen-grading |
| 7 | negation 改正面表述 | k12-lesson-planning-zh |
| 8 | 删 no-op 与重复 | jiaoyan-writing、wordfreq |

---

## 四、改动原则（贯穿三档）

1. **单次改动只动一个技能**，改完即验，避免交叉污染。
2. **外推到 references/ 的文件须命名清晰**（如 `references/word排版规范.md`、`references/报告框架模板.md`），SKILL.md 用 context pointer 引用。
3. **改 description 时保留 license/author/version 等已有字段**，只动 description 内容。
4. **删重复时保留最权威的那份**，其余删整句而非修剪。
5. **negation 改正面时**，先写"做什么"，再保留极少数硬性 guardrail。

---

## 五、执行记录（2026-07-26 完成）

### 止血档 ✅

| 行动 | 技能 | 结果 |
|------|------|------|
| 重写 description | jiaoyan-writing | 补全 leading word + 13 个触发词 |
| 重写 description | wordfreq | 补全 leading word + 10 个触发词 |
| 重命名 skill.md → SKILL.md | gushi-appreciation | 文件名统一为 SKILL.md |

### 瘦身档 ✅

| 行动 | 技能 | 结果 |
|------|------|------|
| 代码/模板/框架外推 | jiaoyan-writing | 904 行 → 138 行（缩减 85%），创建 6 个 references 文件 |
| Python 代码外推 | wordfreq | 490 行 → 143 行（缩减 71%），创建 3 个 references 文件 |

**jiaoyan-writing 外推文件**：`references/pdf解析与word排版.md`、`references/课题申报书框架.md`、`references/教研论文框架.md`、`references/教学案例框架.md`、`references/研究报告框架.md`、`references/教研选题方向.md`

**wordfreq 外推文件**：`references/词频分析脚本参考.md`、`references/停用词表.md`、`references/输出报告模板.md`

**删除的重复**：jiaoyan-writing 的"教研前沿方向"表格（原 2 份→1 份）、"格式规范"（原 3 份→1 份）、"本技能提供框架和初稿"（原多次→1 次）；wordfreq 的停用词表（原 2 处→1 处）、中文字体说明（原 2 处→1 处）

### 升级档 ✅

| 行动 | 技能 | 结果 |
|------|------|------|
| negation 改正面表述 | k12-lesson-planning-zh | 31 处否定式改为正面表述，保留 1 项专有名词标签 |
| 补 completion criterion | knowledge-card | 5 步全补，清单式可检查 |
| 补 completion criterion | zuowen-grading | 5 种用法全补，清单式可检查 |
| 补 completion criterion | jiaoyan-writing | 瘦身档已补（6 步） |
| 补 completion criterion | wordfreq | 瘦身档已补（7 步） |
| 删 no-op | wordfreq | 删除 Step 3"文本预处理"等模型默认行为 |

---

*本文档基于 2026-07-26 仓库快照，改动已于同日完成。*
