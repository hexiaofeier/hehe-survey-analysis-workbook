# 盒盒用户定量研究Skill

> 从一份回收问卷，到看得懂的人群差异、可编辑的图表和完整研究报告。

[![License: MIT](https://img.shields.io/badge/License-MIT-244C66.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8FA27E.svg)](https://agentskills.io/)
[![Release](https://img.shields.io/badge/release-2026.12.07--v1-B73F42.svg)](release-manifest.json)
[![Standalone](https://img.shields.io/badge/install-standalone-244C66.svg)](#quick-start)
[![Inputs](https://img.shields.io/badge/输入-Excel%20%7C%20CSV%20%7C%20SAV-244C66.svg)](#inputs)
[![Outputs](https://img.shields.io/badge/交付-综合Excel%20%2B%20MD%20%2B%20HTML-8FA27E.svg)](#delivery)

**`hehe-user-quantitative-research` 是盒子原创的独立用户研究Skill。** 它检查问卷样本，确定值得比较的人群维度，计算总体与交叉结果，再把统计表、可编辑图表和研究解读组织成可以继续使用的成果。

适合需求调查、产品体验、满意度、品牌选择、服务改进与购买研究。可以从Excel、CSV或SAV开始，也可以接着已有统计结果制作图表，或根据已确认的数据撰写分析报告。

![盒盒用户定量研究：样本检查、统计分析、可编辑图表与研究报告](docs/images/survey-analysis-cover.svg)

<p align="center">
  <a href="https://github.com/hexiaofeier/hehe-survey-analysis-workbook/releases/download/v2026.12.07-v1/hehe-user-quantitative-research-v2026.12.07-v1.zip"><strong>📦 下载新版Skill</strong></a>
  &nbsp; · &nbsp;
  <a href="#what-is-new"><strong>✨ 本次大更新</strong></a>
  &nbsp; · &nbsp;
  <a href="#examples"><strong>📊 打开公开示例</strong></a>
  &nbsp; · &nbsp;
  <a href="#quick-start"><strong>🚀 安装与使用</strong></a>
</p>

<a id="what-is-new"></a>

## ✨ 2026.12.07｜从统计分析，升级为完整的用户定量研究

**这次将样本检查、统计分析、图表库和研究文本串在一起；统计明细与图表默认合成一份综合Excel。**

此前分开的统计与图表制作，沿用同一份样本范围、分组定义和计算结果。研究中发现值得追查的问题，先补算，再同步图表和报告。

| 这次更新 | 打开成果后可以看到什么 |
|---|---|
| **四个环节连贯完成** | 全量质量标记 → 总体与重要人群分析 → 可编辑图表 → 完整研究解读；已有成果可以直接接续 |
| **统计与图表放进同一Excel** | 前面读方案、结论与总数据表，后面看总体和各维度图表；导航直接跳到实际位置 |
| **先判断表达任务，再选图** | 高低比较、构成、等级评价、时间变化、二维关系分别选图；已有专题按对应方法呈现 |
| **分维比较有明确规则** | 普通单选把同一维度各组放在一张图里；多选每组一张完整图，保持共同刻度与固定组色 |
| **表格更紧凑、图表更清楚** | 常规选项每项一行占比，题底保留样本量；数据表集中排列，图表按维度独立成页签 |
| **报告能追溯到数据与图表** | Markdown和侧栏HTML展开主要发现、差异、解释与建议，并提供Excel与具体位置 |
| **交付后仍可检查和修改** | 原生Excel图表、数据引用、改值与改标签联动，配套刷新与核对工具 |

### 一个综合Excel，先看结论，再查数据和图

| 总表与导航 | 原生可编辑图表 |
|---|---|
| ![新版综合Excel：导航、分析方案、研究结论与总数据表](docs/images/integrated-workbook.png) | ![新版图表：按重要维度比较，并保持清楚的分组与口径](docs/images/integrated-chart.png) |

![与综合Excel配套的侧栏HTML研究报告](docs/images/integrated-html.png)

以上均来自随仓库提供的**合成扫地机器人示例**，用于展示交付结构。可直接下载[综合Excel](examples/integrated-workbook/integrated-analysis.xlsx)，或查看[示例说明](examples/integrated-workbook/README.md)。

## 不止看整体，还要看不同人群的行为和需求

以扫地机器人调查为例，整体满意度之外，养宠与无宠家庭、不同使用频率的人，可能遇到不同问题。Skill会先结合研究目标和题意确定分组，再把这些维度贯穿可以比较的画像、行为、需求与评价题。

| 分析动作 | 要解决的实际问题 |
|---|---|
| **确定重要维度** | 哪些使用条件、行为阶段或购买条件，值得作为人群差异的解释线索 |
| **计算总体与分组结果** | 每道题的整体情况，以及不同人群在各自有效回答中的选择比例 |
| **继续追查重要差异** | 差异集中在哪类经历、具体项目或共同条件中，现有字段还能回答什么 |
| **形成研究判断** | 说明差多少、可能与什么有关，以及对产品、服务或后续研究有什么用 |

主要维度贯穿适用题目；专题维度用于局部问题。相近变量会先辨清题意，例如“当前学习阶段”与“入门技能基础”、“目前使用”与“未来偏好”，再决定怎样比较。

## 四个环节，可连起来做，也可单独使用

### 01 · 样本检查：记录保留，依据写清，纳入由用户决定

保留全部原始记录和字段值，追加“明确无效／证据不足／合格”判断、正常或异常标记、依据、Agent建议和独立的用户纳入决定。质量标签用于审阅，实际统计沿用用户确认的范围。

如果此前已经确定全量纳入或其他处理方案，直接承接。需要比较异常记录的影响时，可以对关键指标做不同纳入选择的对照。

### 02 · 统计分析：一张总数据表，保留完整总体与分维结果

按原问卷模块和题号排列，明确每题的有效回答人数、分组和百分比方向。常规选项每项一行占比，题底保留样本量；均值、TOP2、权重及已确认专题指标按题目需要保留。

总表采用**深蓝模块标题、砖红题表头、白色正文、浅灰汇总行**。计算用人数与图表辅助引用放在普通隐藏区域，结果索引另存过程文件。

### 03 · 图表库：按重要维度分sheet，图型与比较任务对应

制作前先记录选图理由、数据条件、颜色含义和排序方式，检查代表图后再展开。图表引用同一份确认结果，可在Excel中编辑，也可复制到PPT中继续使用。

| 结果与比较任务 | 图表组织方式 |
|---|---|
| **总体单系列高低比较** | 条形或柱形图统一使用深蓝，颜色不逐选项变化 |
| **普通单选的人群比较** | 同一维度各组放在一张分组柱／条图里，颜色区分人群 |
| **多选的人群比较** | 每组一张完整图，图内统一使用该组颜色；无序多选分别按本组结果降序 |
| **时间、金额、年龄、等级与评分** | 保留原有逻辑顺序；量表可用结构图，或比较确认的均值、TOP2 |
| **构成、趋势、关系与专题** | 按数据选择环形、堆积、折线、散点、热力表等；Kano、NPS等沿用对应方法 |

同一维度跨题沿用固定组色。各人群保留完整分布与共同刻度；没有时间或连续数据时，不为增加样式而制作趋势图或散点图。

### 04 · 研究文本：把数字展开成有逻辑的发现与建议

按研究问题组织总体发现、重要人群差异、进一步追查、解释和建议。核心判断对应统计表与图表位置，保留必要对象、条件和因果说明。

完整分析默认交付内容一致的Markdown与**带左侧目录的下拉式HTML**。已有写作或呈现Skill时，可以继续润色或制作其他阅读形式；独立安装也能完成基础HTML报告。

<a id="delivery"></a>

## 📚 默认交付：一份综合Excel，加上可追溯的研究报告

| 交付物 | 形式 | 用途 |
|---|---|---|
| **全量标记样本表** | 可编辑`.xlsx` | 查看全部记录、质量判断、异常依据、纳入建议及用户决定；保留输入字典与标签 |
| **综合分析与图表** | 一份`.xlsx` | 阅读方案和结论，查完整总表，再按总体和重要维度浏览原生图表 |
| **研究分析文本** | 同内容`.md`＋`.html` | 连贯阅读发现、差异、解释与建议，通过链接查统计与图表 |
| **实际使用脚本与运行说明** | `.py`或实际使用的`.R`，另附`.md` | 记录输入、口径、依赖、运行方法，以及更新数据后如何重算和同步成果 |

完整综合Excel的默认阅读顺序：

```text
阅读与导航       ← 打开工作簿后的第一张表
分析方案         ← 第2张：研究问题、重要维度与计算口径
数据分析结论     ← 总体发现、人群差异与明细链接
总数据表         ← 红色页签：按原模块集中保留完整统计
总体图表         ← 总体结果的图表
按〈维度甲〉比较  ← 一个重要维度一张图表sheet
按〈维度乙〉比较
专题、字典等     ← 按实际研究需要保留
```

只检查、只统计、只制图或局部查题，按本次任务交付；用户明确要求时，也可将统计与图表分成两个文件。

<a id="inputs"></a>

## 准备材料，也可以从现有成果接着做

| 材料 | 用途 |
|---|---|
| **Excel、CSV或SAV回收文件** | 读取原始答案；说明一行代表一名受访者、一份答卷或一次任务 |
| **最终问卷、字段字典或平台元数据** | 确认题型、编码、选项顺序、显示逻辑与变量含义 |
| **研究目的及已有要求** | 确定要支持的判断、重要比较与重点模块 |
| **质量记录与纳入决定（如有）** | 承接已经确认的样本范围 |
| **权重、配额及抽样说明（如有）** | 确定加权方法、样本结构与结果解释范围 |

SAV读取时保留变量标签和值标签。只做图表可以直接接收已确认统计结果，无需重新提供原始样本；只写研究文本时，也不以制图为前置。

### 与问卷设计、专业写作和报告呈现配合

| 可选配合 | 如何接续 |
|---|---|
| [盒盒问卷设计Skill](https://github.com/hexiaofeier/hehe-survey-question-design) | 设计阶段提前关联研究问题、变量、题目与交叉分析用途；回收后按最终问卷与实际字段分析 |
| [hehe-report-writing](https://github.com/hexiaofeier/hehe-report-writing) | 已安装时默认对完整文本做专业编辑，保留分析内容、条件与附件位置 |
| [hehe-report-presentation](https://github.com/hexiaofeier/hehe-report-presentation) | 已安装时主动提供下拉HTML、16:9、9:16、A4翻页HTML及相应PDF、可编辑PPT等选择；默认仍为下拉HTML |

这些Skill均为可选。没有安装时，本Skill自行核对文字，并使用随包模板制作基础下拉HTML；研究分析可以独立完成。

## 分析方法：从基础结果出发，按问题深入

| 分析类型 | 常见内容 |
|---|---|
| **逐题基础统计** | 单选、多选、矩阵、量表分布、TOP2、均值、排序、已编码开放题频次 |
| **重要人群比较** | 组内百分比、共同条件下比较、独立或配对分析、适用的差值与检验 |
| **样本与权重** | 逐题有效人数、质量影响对照、加权比例与均值、实际人数和权重和 |
| **状态与选择专题** | 同人分类对照、NPS、漏斗、品牌与留存、合并题目及纵向比较 |
| **进一步研究** | 根据设计与数据条件选择量表合成、驱动因素、人群细分、价格与取舍等方法 |

随包基础脚本处理单选、多选、量表及指定交叉组；其他题型与专题按照方法参考编写项目脚本。方法说明见[统计口径与方法选择](skills/hehe-user-quantitative-research/references/statistical-methods.md)及[专项分析计算参考](skills/hehe-user-quantitative-research/references/special-analysis-methods.md)。

<a id="quick-start"></a>

## 🚀 安装与开始使用

**安装名称已更新为`hehe-user-quantitative-research`，GitHub仓库地址保持不变。** 仓库只安装这一个独立Skill。

1. 下载[新版独立安装包](https://github.com/hexiaofeier/hehe-survey-analysis-workbook/releases/download/v2026.12.07-v1/hehe-user-quantitative-research-v2026.12.07-v1.zip)。
2. 解压，将其中`hehe-user-quantitative-research/`整个目录放入客户端配置的Skills目录。
3. 保留子目录，新开会话后调用。

也可以克隆仓库，复制其中`skills/hehe-user-quantitative-research/`目录：

```bash
git clone https://github.com/hexiaofeier/hehe-survey-analysis-workbook.git
```

```text
你的Skills目录/
└── hehe-user-quantitative-research/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/       # 样本检查、统计、图表与报告方法
    ├── scripts/          # 基础计算、图表布局、刷新与交付核对
    └── assets/brief.html
```

Codex常用`~/.codex/skills/`，Claude Code常用`~/.claude/skills/`，以客户端实际配置为准。

**从旧版升级：** 已安装`hehe-survey-analysis-workbook`的用户，先备份其中的个人修改，再用新目录`hehe-user-quantitative-research`替换旧入口；只保留一份活动版本，新开会话并改用新名称调用。再次更新新版时，替换完整同名目录即可。

### 从回收数据做完整研究

```text
使用 $hehe-user-quantitative-research 分析这份SAV与最终问卷。
先检查样本，保留全部记录并标明异常依据，让我确定纳入范围。
随后分析整体情况，并根据研究目的确定重要人群维度，
贯穿适用的画像、行为、需求与评价题，继续追查重要差异。
交付全量标记表、综合分析与可编辑图表Excel、MD与侧栏HTML报告，
以及实际使用的脚本和运行说明。
```

### 样本已经确认，直接分析

```text
使用 $hehe-user-quantitative-research 分析这份问卷。
沿用附件中全部纳入、不加权的决定。
重点比较养宠条件和使用频率对应的行为、问题与满意度差异。
统计与原生可编辑图表合成一份Excel，另交完整研究报告与下拉HTML。
```

### 已有统计结果，只制作图表库

```text
使用 $hehe-user-quantitative-research，根据这份已确认的统计表制作图表库。
沿用现有分组、逐题分母和结果，不重新清洗或计算。
先检查代表图，再完成总体和重要维度的图表；保留库内统一数据源，
交付可独立浏览、可编辑并能复制到PPT的Excel。
```

### 只核对局部结果

```text
使用 $hehe-user-quantitative-research 核对Q12与Q18。
比较同一人体验前后的选择，保留有效配对人数、变化和差值。
这次只交这两个题的结果与口径说明。
```

### 制作端依赖，按要执行的环节准备

| 任务 | 所需能力或依赖 |
|---|---|
| 随包基础统计脚本 | Python 3.10+；CSV使用标准库，SAV另需`pyreadstat`和`pandas` |
| Excel与原生图表制作 | Agent可用的电子表格制作工具；实际工具与版本写入项目运行说明 |
| 随包基础HTML | Python 3.10+、`markdown`、`beautifulsoup4` |
| 图表引用刷新 | Python 3.10+、`lxml`；按随附说明先完成需要的重算，再刷新图表引用与缓存 |
| 检验或其他模型 | 按选用方法准备`scipy`、`statsmodels`或相应R环境等 |

收到成果的人可用Excel等兼容软件、浏览器直接阅读。PPT复制及改值后的图表表现，应在实际使用的软件中检查；制作端环境及验证范围随成果说明。无需为使用本Skill安装全部统计库、其他Skill或付费API。复建仓库示例的具体依赖见示例说明，与读取Skill方法或使用其他电子表格工具分开准备。

<a id="examples"></a>

## 📊 公开示例：下载后直接看交付效果

新版示例使用仓库中已有的**120条合成扫地机器人答卷**，展示总体、养宠条件、使用频率及相应图表。全部为教学模拟数据。

| 文件 | 查看内容 |
|---|---|
| [新版示例说明](examples/integrated-workbook/README.md) | 研究题目、字段、分组、统计口径及核对方式 |
| [综合分析与可编辑图表Excel](examples/integrated-workbook/integrated-analysis.xlsx) | 新版导航、总数据表、总体与分维图表 |
| [Markdown研究报告](examples/integrated-workbook/analysis-report.md) | 从总体发现到人群差异的分析解读 |
| [侧栏HTML研究报告](examples/integrated-workbook/analysis-report.html) | 下载后用浏览器打开；与Markdown内容一致 |
| [图表制作清单](examples/integrated-workbook/chart-manifest.json) | 图型、数据引用及刷新核对信息 |
| [合成答卷CSV](examples/robot-vacuum/responses.csv) | 公开、可复算的模拟输入 |
| [历史示例](examples/robot-vacuum/README.md) | 2026.11.10版的分模块统计与质量标记，保留供对照；不代表新版综合Excel结构 |

发布检查：

```bash
python scripts/validate_release.py
```

示例的实际运行与复算方式见[新版示例说明](examples/integrated-workbook/README.md)。真实项目使用自己的问卷和已确认样本口径，保存本次计算与制作脚本。

## 更新记录

### 2026.12.07 · v2026.12.07-v1

- 更名为`hehe-user-quantitative-research`，仓库地址保留；形成可独立使用的样本检查、统计、图表、研究文本四环节。
- 默认一份综合Excel，统计与图表引用同一份确认结果；总数据表紧接结论，按原问卷模块集中呈现。
- 完善选图、单选合图、多选分组独立图、逻辑排序、固定组色及专项图表规则。
- 常规选项每项一行占比，保留题底样本量；统一蓝色模块、红色题头和浅灰汇总，后台计数与辅助引用普通隐藏。
- 加入图表布局、引用刷新、原生图表及交付链接核对工具，并更新合成公开示例。
- 完整文本默认Markdown与侧栏HTML；写作、呈现Skill均为可选配合，保持独立交付能力。

### 2026.11.10 · v2026.11.10-v1

补齐样本质量标记、用户决定纳入、主要维度贯穿分析、差异追查，以及Markdown与侧栏HTML交付。

### 2026.10.05 · 首版

以`hehe-survey-analysis-workbook`独立发布，提供问卷统计方法、合成示例与复算工具。

完整记录见[CHANGELOG](CHANGELOG.md)。

## 盒盒研究工具

[盒盒问卷设计Skill](https://github.com/hexiaofeier/hehe-survey-question-design) · [盒盒行业研究技能包](https://github.com/hexiaofeier/hehe-industry-research-skill-pack) · [专业报告写作](https://github.com/hexiaofeier/hehe-report-writing) · [商业报告呈现](https://github.com/hexiaofeier/hehe-report-presentation)

**作者：盒子 · hehe** ｜ [GitHub](https://github.com/hexiaofeier) ｜ [反馈问题](https://github.com/hexiaofeier/hehe-survey-analysis-workbook/issues)

欢迎带着研究目的、匿名化字段与最小复现例反馈问题。项目采用[MIT License](LICENSE)。
