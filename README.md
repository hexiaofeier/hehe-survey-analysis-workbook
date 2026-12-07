<div align="center">

# 盒盒用户定量研究Skill

### 从一份回收问卷，到人群差异、可编辑图表和完整研究报告

**样本检查 → 统计分析 → 图表库 → 研究报告**

[![Release](https://img.shields.io/badge/新版-2026.12.07--v1-B73F42?style=for-the-badge)](https://github.com/hexiaofeier/hehe-survey-analysis-workbook/releases/tag/v2026.12.07-v1)
[![License: MIT](https://img.shields.io/badge/License-MIT-244C66?style=for-the-badge)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-8FA27E?style=for-the-badge)](https://agentskills.io/)

**[📦 下载新版](https://github.com/hexiaofeier/hehe-survey-analysis-workbook/releases/download/v2026.12.07-v1/hehe-user-quantitative-research-v2026.12.07-v1.zip) · [✨ 查看本次更新](#what-is-new) · [📊 看实际交付](#showcase) · [🚀 安装与使用](#quick-start)**

</div>

![盒盒用户定量研究：样本检查、统计分析、原生可编辑图表与研究报告](docs/images/survey-analysis-cover.svg)

**`hehe-user-quantitative-research` 是盒子原创的独立用户研究Skill。** 它把问卷分析的方法、计算口径、制图规则和交付要求交给Agent，帮助研究人员从Excel、CSV或SAV中整理样本质量、分析整体情况、比较重要人群，再形成可以查数据、改图表、继续研究的成果。

适用于需求调查、产品体验、满意度、品牌选择、服务改进与购买研究。已有统计结果可以直接接着制图；已有确认数据，也可以只撰写研究报告。

> **本次安装名称：`hehe-user-quantitative-research`**<br>
> 原仓库地址保持不变。旧版用户的迁移方式见[安装说明](#quick-start)。

---

<a id="what-is-new"></a>

## ✨ 2026.12.07大更新｜让样本、统计、图表和报告接得上

这次将原来的统计分析与图表制作整合为四个连续环节。统计明细和原生图表默认放进**同一份综合Excel**，研究报告引用其中的具体题目与图表位置；各环节仍可单独使用。

| 主要升级 | 对研究工作有什么帮助 |
|---|---|
| **🧭 先确定值得比较的人群** | 结合研究目的选择重要维度，贯穿适用的画像、行为、需求和评价题，比较差异并继续追查相关经历 |
| **📚 一份Excel贯通结论、数据与图表** | 打开先看导航、分析方案和研究结论，再查总数据表；总体和各维度图表分sheet浏览，引用同一份统计结果 |
| **🎨 根据问题选图，保留原生编辑能力** | 单选各组同图、多选各组独立降序、有序题保序；构成、评分、趋势和专项结果采用相应图式，保持分组颜色与刻度清楚 |
| **📝 把统计结果写成研究解读** | 从总体发现、人群差异和进一步追查，展开解释与建议；交付Markdown及带侧栏目录的HTML，判断能定位到数据依据 |

样本检查、原有统计方法、各环节独立运行，以及可选写作和呈现能力，一并保留。

<a id="showcase"></a>

## 🖼️ 交付效果，直接看实物

以下展示来自仓库随附的**扫地机器人教学合成示例**。输入、综合Excel和报告均可下载，方便对照阅读与复算。

| 合成答卷 | 研究题目 | 人群比较维度 | 原生可编辑图表 |
|:---:|:---:|:---:|:---:|
| **120条** | **9题** | **养宠情况、使用频率** | **30张** |

### ① 总数据表：总体与各组结果放在一起查

按问卷模块和原题序集中排列。蓝色大标题划分模块，砖红表头标识题目，浅灰行标出总计和样本量；常规选项每项一行占比，保留适用的评分指标。

![综合Excel总数据表：蓝色模块、砖红题头、浅灰汇总，以及总体和人群结果](docs/images/integrated-workbook.png)

**[下载这份综合Excel](examples/integrated-workbook/integrated-analysis.xlsx)** · [查看分组和统计口径](examples/integrated-workbook/README.md)

### ② 普通单选图表：不同人群的完整分布同图比较

下面这道普通单选题，把养宠家庭与无宠家庭放进一张图，用蓝、红两色区分。两组保留相同的选项顺序和刻度，可以直接比较各自的使用频率。

![普通单选的人群比较：养宠家庭与无宠家庭在同一张原生图中展示](docs/images/integrated-chart.png)

多选题则为每组分别制作完整图，按本组选择比例降序，沿用固定组色和共同刻度。图表中的分类、数值及相应数据引用都保留在工作簿内。

### ③ HTML研究报告：带着问题读发现，再回表查依据

报告按研究问题组织发现、比较、解释与建议，左侧目录用于章节跳转，正文提供Excel和图表位置。例如，本模拟样本中，养宠家庭与无宠家庭报告毛发缠绕的比例分别为71.9%和24.6%，两组本题有效人数均为57人；报告据此展开产品清洁与维护需求的讨论。

![带侧栏目录的HTML研究报告：主要发现、人群差异、解释与附件](docs/images/integrated-html.png)

**[下载HTML阅读版](examples/integrated-workbook/analysis-report.html)** · [查看Markdown正文](examples/integrated-workbook/analysis-report.md)<br>
HTML下载后用浏览器打开；Excel与报告保留原目录关系，即可继续查阅相对链接。

---

## 🧠 四个环节，各自完成明确的研究工作

### 01 · 样本检查，由用户决定哪些记录纳入分析

保留全部原记录和字段值，追加“明确无效／证据不足／合格”判断、异常说明、证据、Agent建议和独立的用户纳入决定。已确认的处理方案直接沿用；需要评估疑点记录的影响时，可以对关键指标做不同纳入范围的对照。

### 02 · 统计分析，先看整体，再沿重要维度研究差异

先根据研究目的、题意与实际字段确定主要维度，再计算逐题总体和组内结果。比如宠物用品研究比较猫狗主人，充电体验研究比较住宅补电条件，学习体验研究比较学习阶段和技能基础。

主要维度贯穿可以比较的画像、行为、需求和评价题，专题维度用于具体问题。遇到值得解释的差异，可以利用已有字段继续分层、比较多项行为组合，或核对同一人前后的变化。相近变量先辨清含义，再选择分析方法。

### 03 · 图表库，根据比较任务决定图型与组织方式

批量制作前先确定选图理由、数据条件、颜色含义和排序方式，检查代表图后再展开。常用规则包括：

| 比较任务 | 图表规则 |
|---|---|
| **总体高低比较** | 单系列柱图或条图统一使用深蓝 |
| **普通单选的人群比较** | 同一维度各组放在一张分组柱／条图中，颜色区分人群 |
| **无序多选的人群比较** | 每组一张完整图，图内统一组色，各组分别降序，保持共同刻度 |
| **时间、金额、年龄、年级及评分** | 保留原问卷的逻辑顺序；评分按分布、均值或已确认指标选图 |
| **构成、趋势与关系** | 根据数据选择环形、堆积、折线、散点、热力表等表达 |
| **Kano、NPS等专题** | 按研究方法识别结果，采用相应的系数、结构或其他专题图 |

图表直接或经辅助公式引用同一份确认结果，使用者可以在Excel中继续编辑，也可将原生图表复制到PPT。更改数据后的重算与图表刷新方式随交付说明提供。

### 04 · 研究报告，解释差异及其业务含义

按研究问题组织总体发现、重要人群差异、进一步追查和建议，写清数字说明了什么、解释依据在哪里，以及对产品、服务或后续研究有什么用。完整分析默认交付同内容的**Markdown与带左侧目录的下拉式HTML**。

<details>
<summary><strong>展开查看：统计方法与进一步分析范围</strong></summary>

| 分析类型 | 常见内容 |
|---|---|
| 逐题基础统计 | 单选、多选、矩阵、量表分布、TOP2、均值、排序、已编码开放题频次 |
| 重要人群比较 | 组内百分比、共同条件下比较、独立或配对分析、适用的差值与检验 |
| 样本与权重 | 逐题有效人数、质量影响对照、加权比例与均值、实际人数和权重和 |
| 状态与选择专题 | 同人分类对照、NPS、漏斗、品牌与留存、合并题目及纵向比较 |
| 进一步研究 | 根据设计与数据条件选择量表合成、驱动因素、人群细分、价格与取舍等方法 |

随包基础脚本处理单选、多选、量表及指定交叉组；其他题型和专题按方法参考编写项目脚本。详见[统计口径与方法选择](skills/hehe-user-quantitative-research/references/statistical-methods.md)、[专项分析计算参考](skills/hehe-user-quantitative-research/references/special-analysis-methods.md)。

</details>

<a id="delivery"></a>

## 📦 默认交付，一份综合Excel和配套研究报告

| 交付物 | 文件形式 | 打开后能做什么 |
|---|---|---|
| **全量标记样本表与异常说明** | 可编辑`.xlsx`及相应说明 | 审阅全部记录、质量判断与异常依据，确认纳入范围；保留输入字典和标签 |
| **综合分析与图表工作簿** | 一份`.xlsx` | 看方案和结论，查完整统计，按总体和重要维度浏览、修改原生图表 |
| **研究分析报告** | 同内容`.md`＋`.html` | 连贯阅读发现、解释和建议，并定位到统计表与图表 |
| **实际使用脚本与运行说明** | `.py`或实际使用的`.R`，另附`.md` | 查看输入、计算口径、依赖与运行方法，更新数据后重算相关成果 |

综合Excel的默认阅读顺序：

```text
阅读与导航        打开后的首页，按入口跳转
  ↓
分析方案          研究问题、重要维度和计算口径
  ↓
数据分析结论      总体发现、人群差异及明细位置
  ↓
总数据表          红色页签，完整保留总体与分维统计
  ↓
总体图表          总体结果的原生图表
按〈维度甲〉比较  每个重要维度一张图表sheet
按〈维度乙〉比较
专题、字典等      根据实际研究需要保留
```

计算用人数和图表辅助数据普通隐藏，可取消隐藏查看；结果索引保留在过程文件。只统计、只制图或局部查题时按本次范围交付；用户明确要求时，可以将统计与图表分成两个文件。

<a id="inputs"></a>

## 🧩 从现有材料开始，也能接着已有成果做

| 手头的材料 | 可以从哪里开始 |
|---|---|
| **Excel、CSV或SAV样本＋最终问卷** | 检查样本，再做统计、图表和研究报告 |
| **已确认样本范围与分析方案** | 沿用决定，直接进入统计分析 |
| **已确认的统计表** | 读取分组和逐题口径，直接制作图表库 |
| **已有统计、图表或研究结论** | 根据已确认结果独立撰写研究报告 |

同时提供研究目的、字段字典及已有要求，便于确定分析重点。SAV读取时保留变量标签和值标签；权重、配额和抽样信息按项目实际提供。

### 与其他盒盒Skill配合，按安装情况接续

| 可选Skill | 配合方式 |
|---|---|
| [盒盒问卷设计](https://github.com/hexiaofeier/hehe-survey-question-design) | 设计阶段关联研究问题、变量、题目与交叉分析用途；回收后按最终问卷与实际字段分析 |
| [hehe-report-writing](https://github.com/hexiaofeier/hehe-report-writing) | 已安装时默认润色完整研究文本，保留分析内容、条件和附件位置 |
| [hehe-report-presentation](https://github.com/hexiaofeier/hehe-report-presentation) | 已安装时主动介绍下拉HTML、16:9、9:16、A4翻页HTML、相应PDF及可编辑PPT，按用户选择制作；默认下拉HTML |

**独立安装即可开展研究。** 未安装上述写作或呈现Skill时，使用本Skill的文字检查、模板和脚本完成基础HTML报告。

<a id="quick-start"></a>

## 🚀 安装后，把研究需求交给Agent

1. 下载[独立安装包](https://github.com/hexiaofeier/hehe-survey-analysis-workbook/releases/download/v2026.12.07-v1/hehe-user-quantitative-research-v2026.12.07-v1.zip)。
2. 解压，将`hehe-user-quantitative-research/`整个文件夹放入客户端的Skills目录。
3. 保留子目录，新开会话，使用新名称调用。

Codex常用`~/.codex/skills/`，Claude Code常用`~/.claude/skills/`，以客户端实际配置为准。也可以克隆本仓库，复制其中的`skills/hehe-user-quantitative-research/`目录。

**旧版迁移：** 已安装`hehe-survey-analysis-workbook`的用户，先备份个人修改，再用新目录替换旧入口，只保留一份活动版本。GitHub仓库地址及历史记录保留，安装与调用改用新名称。

### 一次完整研究

```text
使用 $hehe-user-quantitative-research 分析这份SAV与最终问卷。
先检查样本，保留全部记录，标明异常依据，让我确认纳入范围。
随后分析整体情况，根据研究目的确定重要人群维度，
贯穿适用的画像、行为、需求与评价题，并继续追查重要差异。
交付全量标记表、综合Excel与原生图表、MD和侧栏HTML报告，
以及实际使用的脚本和运行说明。
```

### 已有成果，直接接续

```text
使用 $hehe-user-quantitative-research 分析这份问卷。
沿用已经确认的全部纳入、不加权口径。
重点比较养宠条件和使用频率对应的行为、问题与满意度差异。
统计与可编辑图表合成一份Excel，另交完整研究报告与下拉HTML。
```

```text
使用 $hehe-user-quantitative-research，根据这份确认统计表制作图表库。
沿用现有分组、逐题分母和结果，先检查代表图，再完成本次制图范围。
```

```text
使用 $hehe-user-quantitative-research，根据这些确认结果撰写研究报告。
说明总体发现、重要人群差异、解释与建议，附统计和图表位置。
```

只检查样本、只跑统计或只核对几道题，也可直接说明范围。

<details>
<summary><strong>展开查看：制作环境与依赖</strong></summary>

| 任务 | 所需能力或依赖 |
|---|---|
| 随包基础统计脚本 | Python 3.10+；CSV使用标准库，SAV另需`pyreadstat`、`pandas` |
| Excel与原生图表制作 | Agent可用的电子表格制作工具，具体工具和版本随项目记录 |
| 随包基础HTML | Python 3.10+、`markdown`、`beautifulsoup4` |
| 图表引用刷新 | Python 3.10+、`lxml`；先完成需要的重算，再刷新图表引用和缓存 |
| 检验或其他模型 | 按实际方法准备`scipy`、`statsmodels`或相应R环境等 |

依赖按本次环节准备。收到成果的人可用Excel等兼容软件、浏览器阅读；PPT复制和编辑后的图表显示，需在实际软件中检查。复建公开示例所用的开发工具另列于[示例说明](examples/integrated-workbook/README.md)，与日常阅读、编辑成果分开。

</details>

<a id="examples"></a>

## 📂 公开示例，输入和成果一起下载

| 文件 | 内容 |
|---|---|
| [综合Excel与30张原生图表](examples/integrated-workbook/integrated-analysis.xlsx) | 9张工作表，7张可见；导航、方案、结论、总表、总体及分维图表 |
| [HTML研究报告](examples/integrated-workbook/analysis-report.html) · [Markdown正文](examples/integrated-workbook/analysis-report.md) | 同内容的研究发现、人群差异、分析与建议 |
| [全量标记样本表](examples/robot-vacuum/sample-review.xlsx) | 同一合成样本的质量检查与纳入记录 |
| [原始合成CSV](examples/robot-vacuum/responses.csv) | 120条教学记录，可独立复算 |
| [图表制作清单](examples/integrated-workbook/chart-manifest.json) | 图型、数据引用与刷新信息 |
| [示例说明](examples/integrated-workbook/README.md) | 字段、分组、统计口径、依赖及复算方法 |
| [历史示例](examples/robot-vacuum/README.md) | 保留2026.11.10版供对照 |

公开示例完成**306项当前结果核对、306项历史独立复算、30张原生图检查及Excel实开验证**。在仓库根目录运行以下命令，可核对发布文件、模拟结果、图表和本地链接：

```bash
python scripts/validate_release.py
```

## 🗓️ 更新记录

| 版本 | 主要更新 |
|---|---|
| **2026.12.07 · v2026.12.07-v1** | 更名为用户定量研究，贯通四环节；综合Excel、独立选图与分维规则、原生图表工具、完整研究报告和新版模拟示例公开 |
| **2026.11.10 · v2026.11.10-v1** | 样本全量标记与用户纳入决定、主要维度贯穿分析、差异追查、Markdown与侧栏HTML |
| **2026.10.05 · 首版** | 以`hehe-survey-analysis-workbook`独立发布，提供问卷统计方法、合成示例及复算工具 |

完整记录见[CHANGELOG](CHANGELOG.md)。

---

<div align="center">

### 盒盒研究工具

[问卷设计](https://github.com/hexiaofeier/hehe-survey-question-design) · [行业研究技能包](https://github.com/hexiaofeier/hehe-industry-research-skill-pack) · [专业报告写作](https://github.com/hexiaofeier/hehe-report-writing) · [商业报告呈现](https://github.com/hexiaofeier/hehe-report-presentation)

**作者：盒子 · hehe**<br>
[GitHub](https://github.com/hexiaofeier) · [反馈问题](https://github.com/hexiaofeier/hehe-survey-analysis-workbook/issues) · [MIT License](LICENSE)

欢迎分享使用反馈、提出改进建议，也欢迎为项目点一颗⭐。

</div>
