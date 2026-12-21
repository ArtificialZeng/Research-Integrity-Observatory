# When does a retraction reach a public file?

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [Research integrity](../../README.md)

**Of 1,485 selected paper and notice pairs from the first half of 2025, 327 first appeared in the tracked export in 2026. Europe PMC had indexed 321 of those notices by year-end 2025.**

The stricter chronology retained 25 citations across 24 citing papers and 23 retracted works. Dates do not reveal author awareness, intent or other warning channels.

[Data](story_cases.csv) · [Offline report](https://github.com/ArtificialZeng/Research-Integrity-Observatory/raw/refs/heads/main/studies/RetractionGap/RetractionGap.html) · [SHA256SUMS](SHA256SUMS)

[File history](feed.csv) · [Full-text checks](xml_check.csv) · [Data revisions](REVISIONS.md)

**Further result.** The broad computer-generated content tag rose from 24.52% to 28.50% in one export. In a later snapshot it fell from 22.66% to 21.81% over the same periods. Counts fell in both. [See both denominators and the publisher check](REVISIONS.md).

## Check the result

Run from this folder with Python 3.10 or later and assertions enabled.

~~~sh
python3 verify.py
python3 case_test.py
python3 compare.py
python3 refresh.py
~~~

Save the HTML file and open it in a browser. Use the language control to switch to Chinese.


---

# When a retraction reaches a public file

Open RetractionGap.html in a browser. It runs offline and switches between English and Chinese. External links lead to public evidence. This project tracks a single Crossref export of Retraction Watch and compares it with Europe PMC records. It does not measure awareness, publisher performance, misconduct, the contents of reference managers, the date a paper was first flagged anywhere, or risk to patients.

## Verify the frozen calculations

Unpack the ZIP. From this directory, run Python 3.10 or later without optimization. No dependencies or network are required for the first three commands.

```sh
shasum -a 256 -c SHA256SUMS
python3 verify.py
python3 case_test.py
```

The first script tests pair identifiers, coverage intervals, withdrawal and return to the file, calendar counts, gap measures and the two year-end comparisons. The second reconstructs the citation funnel and prints qualifying case identifiers. These checks verify consistency of the included extracts. Independently retrieving upstream data is a separate test described below.

## Follow the file through Git

The source is the [Crossref Retraction Watch export](https://gitlab.com/crossref/retraction-watch-data/-/tree/1dbe1d041cfe4962a22b2e1a0c3bb8188bd40107). See [Crossref documentation and credit requirements](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/). Credit to Retraction Watch and Crossref. We selected and transformed public bibliographic records. The Git timestamps describe commits. Public views, API distribution, an internal database and web pages can differ. Use a fresh working directory for the following optional steps, which need Git and several gigabytes.

```sh
git clone --bare https://gitlab.com/crossref/retraction-watch-data.git source.git
git --git-dir=source.git show 1dbe1d041cfe4962a22b2e1a0c3bb8188bd40107:retraction_watch.csv >frozen.csv
git --git-dir=source.git show 9058a15df2f349de16f19663c1eaeaf52365a311:retraction_watch.csv >2025-12-31.csv
python3 -c "from sample import *;assert cohort([],read('frozen.csv'))==read('pool.csv');assert cohort(read('2025-12-31.csv'),read('frozen.csv'))==read('candidates.csv')"
python3 replica.py source.git
python3 interval_check.py
```

The December 18, 2026 file defines the cohort retrospectively. Keep rows marked Retraction with dates from January 1 through June 30, 2025. Omit Reason strings containing Unknown or Update. Require different article and notice identifiers, a DOI of the form used in sample.py and a positive seven- or eight-digit PMID for each. Each identifier must be unique in its respective field in the final file. This tends to omit bulk notices. It favors well-indexed biomedical literature and cannot represent all retractions. The 1,485 eligible rows are in pool.csv. Entries not yet in the final export cannot be studied.

feed.csv contains 563 first-parent changes to the CSV across 556 UTC dates, including commit IDs and SHA-256 digests of the full files. Multiple changes in one day remain distinct. Every row in spans.csv gives an inclusive, zero-based range of feed.csv data rows. The broad test accepts the record ID or either DOI or PMID on either side of any row, including other publication statuses. DOI comparisons trim spaces and ignore case. The strict test requires one row with the original DOI, original PMID and Retraction status. pool_dates.csv includes first matches, the previous commit date and numbers of exports absent after first appearance. Six pairs disappear temporarily under the broad test. The 327 pairs in candidates.csv all lack a match throughout 2025. For them, the first matches under all five tests occur on the same date. Use verify.py for the exact membership tests.

The Python CSV scanner replica.py checks file changes, annual counts and strict dates. interval_check.py checks all broad matches using the CSV module. The original calculation uses PyArrow. To regenerate in a disposable copy with that package installed, run python3 feed.py, then python3 ranges.py and python3 verify.py. Do not use a shallow clone. Recreate caches in a clean directory to test the original sources.

The endpoint is the first matching Git change. A recording date may be revised, and observations between changes are unavailable. Annual totals count all Retraction rows by the year of RetractionDate, including records outside our matched cohort. The two year-end dates are December 31, 2024 and December 31, 2025. The later comparison counts both years in the December 18, 2026 file. Follow-up differs. These counts have no denominator of published articles. [Prior research](https://github.com/TanayPratapSingh/afterlife) has compared historical snapshots. We make no priority claim.

## Check the bibliographic records

[Europe PMC REST](https://europepmc.org/RestfulWebService) supplies indexed dates and links. Use [the field reference](https://europepmc.org/doc/EBI_Europe_PMC_Web_Service_Reference.pdf) to distinguish firstIndexDate, firstPublicationDate and electronicPublicationDate. Present metadata can change. The recorded index date cannot establish that a particular tag, reference or correction link was visible then.

With requests and defusedxml installed, run python3 source_check.py for the first example. Add --all for 1,485 notice records, 327 paired original records, 327 queries and 194 reference checks in 193 open articles. Run in a fresh copy to avoid cached search responses. Service errors or a mismatch require inspection. An incomplete query is never counted as zero. A fresh response can have different bytes even when selected fields match. Raw full texts and abstracts are excluded.

* notices.csv records all 1,485 results queried by notice PMID with the forward Retraction of link checked against the article PMID. In the expanded time comparison one notice (PMID 39823415) is excluded because its DOI differs by a dot across sources. The other 1,484 yield 365 gaps of at least 180 days after first indexing and 31 where the export arrived earlier. The tag column checks the publication type Retraction of Publication, a separate field from the link. The 896 exact-date pairs in verify.py require the notice publication dates to agree. Numeric IDs refer to public records.
* checked327.csv records the late subset. Check both MED identifiers with resultType=core against each DOI and the links Retraction of and Retraction in. The 325 gaps of at least 180 days from indexing are conditional on year-end absence.
* all_queries.csv covers every pair missing at year-end. For each original, query CITES:22134754_MED AND FIRST_PDATE:[2025-01-03 TO 2025-12-31] AND SRC:MED, substituting the article PMID and notice date. All 327 searches were complete for the frozen extract. all_edges.csv holds 463 links to 460 distinct citing records. The earlier January and February pilot remains in case_queries.csv and case_edges.csv. Its nine examples among 112 links are included once in the expanded group. A zero in ref_hits without an XML digest means the link was not inspected in full text.
* Require open access, a PMC identifier and DOI, publication after the latest notice milestone, indexing by year-end, a distinct PMID and no matching editorial or correction signal in the publication type or first 40 title characters. See source_check.py for the exact terms. For the remaining 194 links, use open JATS XML. Match the citing PMID and DOI in the header, match both original identifiers in one unique reference, require a research article or review, and check that publication dates agree. XML dates must satisfy receipt ≤ acceptance ≤ electronic publication < first feed match. The notice's recorded, electronic and first publication dates must agree. Of the otherwise eligible links, 28 were received on or before the later of publication and first indexing. Another 25 were received afterwards, citing 23 original articles across 24 citing papers.
* Among qualifying references, 2 currently include a retraction-related string. The term search in open_dates.py is deliberately limited. Context, endorsement, access at submission and reasons for citation were not tested. Online records and bibliographies can change after publication. These examples cannot estimate a population rate or establish that earlier inclusion would have prevented any citation.

## Additional checks

One citing paper, PMID 41278109, has two qualifying references. There are 25 distinct pairs of article and bibliography ID but 24 distinct citing DOIs. Receipt comes at least 30 days after the later of notice publication and indexing in 17 links. Fifteen citing publication dates precede the corresponding first feed match by at least 180 days. In a separate review of the pilot one additional case (PMID 40584756) passed a relaxed screen. JATS dates its online publication to June 23 while the index gives June 27, so it stays excluded here.

The second filter in verify.py --expanded uses core metadata for all 463 links, including matching the electronic and first publication dates, excluding correction-related titles and publication types and requiring a distinct citing DOI. The resulting 315 bibliographic links reach 165 originals from 314 citing papers. They have not all passed the full-text test. Applying the receipt and identifier tests to the inspected documents yields the same 25 links as case_test.py. The two calculations share upstream sources. The label firstIndexDate describes the article record and cannot date the reference link. Inspect queries.csv, citations.csv, xml_check.csv and assemble.py for these additional filters. Raw answers can change. The optional board_data.py comparison uses the two full Git exports after extraction. It compares current Retraction rows dated January 1, 2023 through December 16, 2025 against the set of Retraction record IDs in the earlier file, dropping missing or reversed dates.

Run python3 publish.py in the extracted folder to rebuild the page and archive under rebuilt/. The case study uses public bibliographic metadata and identifiers only. No authors or institutions were ranked.

## Independent time and source checks

Run python3 compare.py for frozen field comparisons. Run python3 archive_check.py --download with requests to repeat the byte-range extraction. The [April 1, 2025 Git commit](https://huggingface.co/datasets/jackkuo/pubmed_metadata/tree/3e44c70b498e776ebccb455da5a6e6e5c24e6924/2025) is an independent, third-party derivative. Its Git date does not authenticate a first public appearance. No public-site display history is implied. The project code reads the PublicationType elements from the original XML. See [NLM guidance](https://www.nlm.nih.gov/bsd/policy/errata.html) for the distinction between types on an original and on a notice.

After probing for February 2025 records, we selected the interval [20480000000, 20520000000) of part 2. We retrieved ten contiguous four-million-byte segments, with SHA-256 values in segments.csv. We ignored the two boundary fragments and checked 26,251 complete interior records. We matched PMID and the exact DOI in the identifier list. historical.csv gives the 22 hits for 18 original-notice pairs, along with byte locations, lengths and hashes including line endings. Of the eleven originals and eleven notices, respectively seven and seven carried an explicit retraction type. Five flagged notices and one flagged original belong to different pairs first matched in the CSV during 2026. Four pairs with both sides in the segment show a title/type mismatch. These are observations of the extract. We have no contemporaneous original PubMed XML to attribute the difference to a particular party. The mirror was selected after exploring the data. No prevalence estimates apply.

comparison.csv adds Europe PMC fields where collected. Blank current fields are unchecked. The 23 originals in crossref.csv come from the 25 reference cases, separate from this non-random archive segment. Only one original overlaps. We checked Crossref update-to on each notice and updated-by on each original against the DOI on the other side, matching the Retraction Watch record ID and inspecting publisher links separately. python3 compare.py --rest optionally refreshes 46 API records. The hashes reflect the original full response bytes, which can change. A changed response needs review. The [Crossref explanation of date fields](https://community.crossref.org/t/date-fields-in-crossref/14861) distinguishes member deposits from later indexing. Neither current metadata nor the effective date of a retraction establishes the first date a link became visible.

## How many were still missing a year later?

**122 of 1,477** selected pairs were absent from the tracked export one year after Europe PMC indexed the notice.

Of 1,485 selected pairs, 1,484 had a matched index date and 1,477 had a full year of follow-up. At 30, 60, 90, 180 and 365 days, the last export available by the end of the UTC day contained 551, 766, 956, 1,118 and 1,355 pairs, respectively, under the broad identifier match. This measures one file in a selected cohort. It cannot establish when other warning channels became available.

Run from this folder [`python3 year_check.py`](year_check.py).
