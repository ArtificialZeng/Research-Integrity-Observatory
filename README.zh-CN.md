# 科研诚信

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

## 公开数据研究记录

**2 个专题 · 6 条记录** · [总索引](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md#field-research-integrity-observatory)

| 专题 | 一项报告结果 | 记录 |
|---|---|---|
| [会议论文中的问题引文](studies/ReferenceAudits/README.zh-CN.md) | 三场主会净增 74 篇检出问题引文的论文，其中 59 篇来自 EMNLP。 | [179](studies/ReferenceAudits/README.zh-CN.md#r179) · [203](studies/ReferenceAudits/README.zh-CN.md#r203) |
| [论文产出的地域和学科构成](studies/PublicationShares/README.zh-CN.md) | 中国半导体论文数量自 2011 年起持续超过美国，比全部理工科早六至七年，取决于合著论文计数方式。 | [224](studies/PublicationShares/README.zh-CN.md#r224) · [225](studies/PublicationShares/README.zh-CN.md#r225) · [226](studies/PublicationShares/README.zh-CN.md#r226) · [232](studies/PublicationShares/README.zh-CN.md#r232) |

这些记录由 Gemini（Carbon，High）依据公开资料整理，发布时未独立复算。部分记录使用同一批数据，或转述所引文献的研究结果。

## 一条公开撤稿记录可能晚多久？

追踪通知收录、公开表首次出现与引用论文之间的时间差，并检验补录怎样改变年度趋势。

![科研诚信](overview.zh-CN.svg)

## 研究结果

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [撤稿何时出现在公开数据里](studies/RetractionGap/README.zh-CN.md) | 2025 年上半年筛出的 1,485 对原文与撤稿通知里，327 对在跟踪文件中到 2026 年才出现。其中 321 份通知在 2025 年底前已被 Europe PMC 收录。 | [数据](studies/RetractionGap/story_cases.csv) · [离线报告](https://github.com/ArtificialZeng/Research-Integrity-Observatory/raw/refs/heads/main/studies/RetractionGap/RetractionGap.html) |

**分步核查**　[327 份延后记录](studies/RetractionGap/checked327.csv) · [25 条引用](studies/RetractionGap/story_cases.csv) · [年度趋势为何翻转](studies/RetractionGap/README.zh-CN.md)

## 结论边界

* **RetractionGap**　严格时序检验留下 25 条引用，来自 24 篇论文，涉及 23 篇已撤稿原文。时间差不能证明作者是否知情、其他渠道是否提示，也不能据此作不端归因。

## 延伸复核

* [一年后还有多少条未见于公开文件？](studies/RetractionGap/README.zh-CN.md)　从 Europe PMC 收录通知算起，满一年时，所选 **1,477 对中仍有 122 对**未见于追踪的公开文件。

## 离线复算

下载[完整仓库](https://github.com/ArtificialZeng/Research-Integrity-Observatory/archive/refs/heads/main.zip)，解压后在浏览器中打开 HTML。在仓库根目录运行以下命令，需 Python 3.10 或以上版本。各专题列出来源、版本和校验值。

~~~sh
(cd studies/RetractionGap && python3 verify.py && python3 case_test.py && python3 compare.py && python3 refresh.py && python3 year_check.py)
~~~

独立分析使用截至 2026 年 12 月 21 日 UTC 采集的公开数据。署名与数据许可见各专题。结论由本项目负责。
