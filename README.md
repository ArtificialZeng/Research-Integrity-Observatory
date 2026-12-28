# Research integrity

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

## Public data notes

**2 studies · 6 records** · [Research index](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.md#field-research-integrity-observatory)

| Study | One reported finding | Records |
|---|---|---|
| [Questionable references in conference papers](studies/ReferenceAudits/README.md) | An audit of published main-track papers at three natural language processing conferences flagged 7 papers in 2024 and 81 in 2025. Of the 74 additional papers, 59 were at EMNLP. The rate also rose at NAACL and ACL combined, from 0.27% to 0.79%. | [179](studies/ReferenceAudits/README.md#r179) · [203](studies/ReferenceAudits/README.md#r203) |
| [Geography and subject mix in scientific publishing](studies/PublicationShares/README.md) | From 2011 through 2023, China recorded more semiconductor papers than the United States every year in the U.S. National Science Board’s Scopus data. Across all science and engineering fields, the corresponding run began in 2017 or 2018, depending on how international collaborations were counted. | [224](studies/PublicationShares/README.md#r224) · [225](studies/PublicationShares/README.md#r225) · [226](studies/PublicationShares/README.md#r226) · [232](studies/PublicationShares/README.md#r232) |

Gemini (Carbon, High) analysed public sources for these notes. The figures have not been independently recalculated for publication. Some records revisit the same data or report results from the cited authors.

## How late can a public retraction record arrive?

Trace a notice from indexing to a public export and inspect the citation timeline. A second comparison shows how a database revision can change the sign of an annual trend.

![Research integrity](overview.svg)

## Explore the results

| Study | Finding | Evidence |
| --- | --- | --- |
| [When does a retraction reach a public file?](studies/RetractionGap/README.md) | Of 1,485 selected paper and notice pairs from the first half of 2025, 327 first appeared in the tracked export in 2026. Europe PMC had indexed 321 of those notices by year-end 2025. | [Data](studies/RetractionGap/story_cases.csv) · [Offline report](https://github.com/ArtificialZeng/Research-Integrity-Observatory/raw/refs/heads/main/studies/RetractionGap/RetractionGap.html) |

**Explore the timeline**　[327 delayed records](studies/RetractionGap/checked327.csv) · [25 citation links](studies/RetractionGap/story_cases.csv) · [When an annual trend reverses](studies/RetractionGap/REVISIONS.md)

## What to keep in mind

* **RetractionGap**　The stricter chronology retained 25 citations across 24 citing papers and 23 retracted works. Dates do not reveal author awareness, intent or other warning channels.

## Additional checks

* [How many were still missing a year later?](studies/RetractionGap/README.md)　**122 of 1,477** selected pairs were absent from the tracked export one year after Europe PMC indexed the notice.

## Reproduce offline

Download the [complete repository](https://github.com/ArtificialZeng/Research-Integrity-Observatory/archive/refs/heads/main.zip) and open the HTML files locally. The following commands run from the repository root with Python 3.10 or later. Each study lists its source versions, optional retrieval steps and checksums.

~~~sh
(cd studies/RetractionGap && python3 verify.py && python3 case_test.py && python3 compare.py && python3 refresh.py && python3 year_check.py)
~~~

Independent analysis of public data, collected by 21 December 2026 UTC. Source credits and data terms appear in the individual studies. The original providers have not endorsed these interpretations.
