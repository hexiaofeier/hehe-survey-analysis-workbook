# 当前综合Excel示例

输入为仓库原有的120条扫地机器人教学合成记录，ID为SIM001—SIM120。没有使用真实受访者或客户项目材料。

## 打开文件

- [综合Excel](integrated-analysis.xlsx)：阅读与导航默认打开，分析方案与结论在前，总数据表和图表在后。
- [研究分析文本](analysis-report.md)及[带左侧目录的HTML](analysis-report.html)。
- [全量样本标记](../robot-vacuum/sample-review.xlsx)沿用同一合成样本的检查结果。
- [原始CSV](../robot-vacuum/responses.csv)。

9道题均保留总体及养宠、使用频率两套维度。选项结果一行一个比例，样本量及评分指标保留在题底。后台计数和图表引用数据普通隐藏，可在Excel中取消隐藏检查。

## 更新图表

编辑总数据表的比例、评分或类别后，先用Excel重算并保存。按照实际安装位置运行：

```bash
python skills/hehe-user-quantitative-research/scripts/refresh_chart_library.py --input examples/integrated-workbook/integrated-analysis.xlsx --manifest examples/integrated-workbook/chart-manifest.json --output refreshed.xlsx --output-manifest refreshed-manifest.json
```

该刷新脚本需要`lxml`，更新当前总表所引用的类别、数值、同组刻度及单系列多选降序。更改人数、样本或分母时，先重新统计；刷新不替代统计计算。

## 复算与重建

```bash
python scripts/analyze_example.py --output recomputed
python scripts/validate_release.py
```

这两个命令只需Python标准库。`result-map.json`将306项逐题统计定位到当前总数据表，`chart-manifest.json`登记每张图的实际引用。

`scripts/build_integrated_example.py`是示例开发用重建器，需要Python的`lxml`、Node.js与`@oai/artifact-tool`，通过`ARTIFACT_TOOL_NODE_MODULES`指定所在node_modules目录。它仅读取公开合成CSV，不是处理任意问卷的通用一键程序。普通用户阅读、编辑这份Excel不需要安装上述开发依赖。
