# 撤稿何时出现在公开数据里

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [科研诚信](../../README.zh-CN.md)

**2025 年上半年筛出的 1,485 对原文与撤稿通知里，327 对在跟踪文件中到 2026 年才出现。其中 321 份通知在 2025 年底前已被 Europe PMC 收录。**

严格时序检验留下 25 条引用，来自 24 篇论文，涉及 23 篇已撤稿原文。时间差不能证明作者是否知情、其他渠道是否提示，也不能据此作不端归因。

[数据](story_cases.csv) · [离线报告](https://github.com/ArtificialZeng/Research-Integrity-Observatory/raw/refs/heads/main/studies/RetractionGap/RetractionGap.html) · [SHA256SUMS](SHA256SUMS)

**补录会改变趋势方向。** 相同统计期，计算机辅助或生成内容标签的占比在旧版从 24.52% 升至 28.50%，在新版从 22.66% 降至 21.81%。两版数量均下降。该标签不能识别生成式 AI 使用。[分母和排除单一出版社的检验](REVISIONS.md)。

## 复算

在本目录使用 Python 3.10 或以上版本运行，保留断言。英文页提供方法和来源。

~~~sh
python3 verify.py
python3 case_test.py
python3 compare.py
python3 refresh.py
~~~

保存 HTML 文件后用浏览器打开，在页首切换到中文。

## 一年后还有多少条未见于公开文件？

从 Europe PMC 收录通知算起，满一年时，所选 **1,477 对中仍有 122 对**未见于追踪的公开文件。

原有 1,485 对中，1,484 对匹配到索引日，1,477 对可跟踪满一年。按宽口径标识符匹配，取第 30、60、90、180、365 个自然日 UTC 日末可得的最新版本，分别有 551、766、956、1,118、1,355 对在表中。结果只涉及这一队列与这份文件，无法推断其他提醒渠道何时可用。

在本目录运行 [`python3 year_check.py`](year_check.py)。
