# A reversal in a retraction label

A database user comparing the same two periods can see opposite trends depending on when they downloaded the file. We counted records with the exact reason **Computer-Aided Content or Computer-Generated Content** among Retraction rows dated January 1 through December 16 in each year. The two snapshots give these results.

| Export | 2024 | 2025 | Change in percentage points |
| --- | ---: | ---: | ---: |
| [31 Dec 2025](https://gitlab.com/crossref/retraction-watch-data/-/tree/9058a15df2f349de16f19663c1eaeaf52365a311) | 1,415 / 5,771 (24.52%) | 1,227 / 4,306 (28.50%) | +3.98 |
| [18 Dec 2026](https://gitlab.com/crossref/retraction-watch-data/-/tree/1dbe1d041cfe4962a22b2e1a0c3bb8188bd40107) | 1,451 / 6,404 (22.66%) | 1,273 / 5,838 (21.81%) | −0.85 |

The counts fell in both comparisons. The denominator grew much more for 2025. Records can have multiple reasons. The broad tag cannot identify generative AI use. This was an exploratory check of several labels. Excluding one publisher string in history.py yields a decline in both snapshots (26.69% to 5.76%, and 24.45% to 4.95%). The reversal depends on composition and does not generalize to the literature.

## Other sensitivity checks

* The full-year 2025 count rose by 1,736 over 162 UTC days with positive net updates, including at most 40 on any day. The 2024 count rose by 645 across 89 days. The final date is 18 December 2026. These windows differ from the partial-year label comparison above.
* In the later file, 2,513 distinct original paper DOIs occurred with multiple recorded statuses. Of those, 753 had both correction and retraction records. We lowercased and trimmed DOI strings and required the format in history.py. A single status per DOI loses information.
* For valid publication and retraction dates between 1 January 2023 and 16 December 2025 by retraction date, the median time from publication to retraction was 574 days among 23,301 already recorded rows and 1,033.5 among 2,436 added later. Restricting to journal and year combinations present in both groups cuts the corresponding gap from 459.5 to 136 days (897 versus 1,033). Differences in coverage and composition prevent a causal interpretation.
* For 1,484 matched notices, the simulated weekly refresh schedules added 1.99 to 3.98 days per notice relative to daily checks, depending on weekday. This uses observable file dates and stops at the last export. These are hypothetical schedules, with right censoring. No readers were tracked.

Run **python3 refresh.py** on the bundled files. To reproduce the DOI, publication age and label comparisons, follow [the original snapshot instructions](README.md#follow-the-file-through-git) to create 2025-12-31.csv and frozen.csv in this directory, then run **python3 history.py**. Avoid committing full exports.
