# Questionable references in conference papers

[English](README.md) · [简体中文](README.zh-CN.md) · [Research integrity](../../README.md) · [Bilingual CSV](records.csv)

> Gemini (Carbon, High) analysed public sources for these notes. The figures have not been independently recalculated for publication. Some records revisit the same data or report results from the cited authors.

- [179 · One conference accounted for nearly four-fifths of the increase in papers flagged for citation problems](#r179)
- [203 · Which conference had the most reference metadata errors?](#r203)

<a id="r179"></a>

## 179 · One conference accounted for nearly four-fifths of the increase in papers flagged for citation problems

An audit of published main-track papers at three natural language processing conferences flagged 7 papers in 2024 and 81 in 2025. Of the 74 additional papers, **59 were at EMNLP**. The rate also rose at NAACL and ACL combined, from 0.27% to 0.79%.

| Main track | 2024 papers flagged / published | 2025 papers flagged / published |
|---|---:|---:|
| EMNLP | 3 / 1,268 (0.24%) | 62 / 1,809 (3.43%) |
| NAACL and ACL | 4 / 1,503 (0.27%) | 19 / 2,417 (0.79%) |
| All three | 7 / 2,771 (0.25%) | 81 / 4,226 (1.92%) |

Each paper counts once if reviewers identified at least one problematic reference. The definition covers references to works the reviewers could not locate and serious mismatches in bibliographic details. The table excludes workshops and other publication tracks.

Timing complicates comparisons. Reviewers checked references in December 2025, soon after EMNLP. Some recent works may have had less time to appear in search indexes. These figures describe what the audit detected. They cannot establish why a reference was wrong, whether an author used AI or whether misconduct occurred.

### Source · 数据定位

[ACL 2026 citation audit, version 2](https://aclanthology.org/2026.acl-long.2189v2.pdf), Tables 1 and 4, Main columns, PDF pp. 2 and 4. See the limitations on p. 10.

---

<a id="r203"></a>

## 203 · Which conference had the most reference metadata errors?

Among eight computer science conferences in the *GhostCite* study, **NeurIPS had the highest count of incorrect reference metadata entries**. It also had the most papers. Measured per 1,000 papers, the highest count was at CCS. NeurIPS ranked fourth.

The four highest counts per 1,000 papers in the 2020–2025 sample were as follows.

| Conference · 会议 | Papers · 论文篇数 | Metadata errors · 元数据错误条数 | Errors per 1,000 papers · 每千篇错误条数 |
|---|---:|---:|---:|
| CCS | 1,756 | 11 | 6.26 |
| NDSS | 702 | 4 | 5.70 |
| USENIX Security | 1,915 | 6 | 3.13 |
| NeurIPS | 20,387 | 59 | 2.89 |

The authors distinguish incorrect bibliographic details from references they could not trace. Combining both categories puts NDSS at 32.76 entries per 1,000 papers and NeurIPS at 19.18. The authors’ Table V and prose differ by one metadata error. This comparison uses the conference counts in Table V.

A paper can have several incorrect entries. The study tables also lack each conference’s total reference count. These figures cannot tell us what fraction of references contained errors, why they occurred or whether an author used AI.

### Sources · 来源

[*GhostCite: A Large-Scale Analysis of Citation Validity in the Age of Large Language Models*](https://arxiv.org/pdf/2602.06718#page=9), Tables IV and V, PDF pp. 9–10.
