# Data quality log

Source: EFSA Eurobarometer on Food Safety 2025 (Zenodo, CC BY 4.0). Script: `src/cleaning.py`.
Figures below come from running the script on the downloaded file.

| # | Issue | Where | Size | Decision | Impact |
|---|---|---|---|---|---|
| 1 | File is semicolon-separated with quoted headers | whole file | 457 columns | `read_csv(sep=";")` | Default parsing would return one column |
| 2 | Row count differs from the figure in the Zenodo description (33,309) | whole file | 33,043 rows | Kept the file as is; **to check** in the documentation (version v2?) | None on FR / DE / ES analysis, but state the figure in the README |
| 3 | Duplicates | `Unique_ID`, `responseid` | 0 | None needed | - |
| 4 | Germany has no code 10 in `B`; it appears only as 101 (West) and 102 (East) | `B` | 1,014 West + 492 East | Merged into one country, East/West kept in `de_area` | n = 1,506 for Germany |
| 5 | Weight choice | `weight`, `weight_germany` | - | France, Spain: `weight` (sums to the sample size). Germany: `weight_germany` (sums to 1,506; East 293, West 1,213) | East = 19.5 % of German weight instead of 32.7 % of the sample. The datamap does not describe these weights: choice inferred from their sums, **to confirm** in the survey documentation |
| 6 | Design effect from weighting | France, Germany, Spain | Effective n: 868, 1,322, 975 | Confidence intervals use Kish effective sample size | Intervals about 7 % to 13 % wider than with raw n |
| 7 | "Don't know" coded as a number | `QE10_1..12`, `QE6T`, `QE13` | trust 1.6 % to 8.0 %; `QE6T` 2.5 %; `QE13` 0.7 % | Recoded to NaN, kept as missing (not dropped) | Shares are computed on respondents with an answer |
| 8 | Refusals and "other" in profile variables | `D10`, `D60`, `D63`, `D8c`, `D25` | very small (e.g. `D10` codes 3-4: 6 respondents) | Recoded to NaN | Not usable as segment categories |
| 9 | Very long interviews | `P4` | 31 above 180 (unit assumed to be minutes: **to confirm**); maximum above 12,000 | Flagged (`flag_long_interview`), not removed | Outliers likely left-open sessions; excluded from duration statistics only |
| 10 | Low respondent cooperation | `dg023` codes 3-4 | 265 (7.5 %) | Flagged (`flag_low_cooperation`), kept | Sensitivity check planned: rerun main results without them |
| 11 | Mode of collection | `CAPI_CAVI` | Germany: 250 video interviews (CAVI); France and Spain: face-to-face only | Kept, mode noted | Possible mode effect in Germany; to mention in limitations |
| 12 | Respondents with fewer than 2 purchase criteria | `QE1ab` | 85 | Flagged (`flag_one_criterion_only`), kept | Check segmentation stability with and without them |
| 13 | Multi-choice questions are cumulative | `QE1ab`, `QE4ab`, `QE7ab` | - | `ab` versions used (first choice + next choices) | Shares add up to more than 100 % by design |
| 14 | Inverted scales between versions | `QE6a` vs `QE6b` | - | `QE6T` used (harmonised: 1 = healthy diet, 5 = food risks) | Avoids mixing opposite coding |
| 15 | Alternative age variables | `AGE`, `D11`, `D11R`, `D11bis`, `D11G` | - | `D11R` (7 groups) used | - |

## Known unknowns
- The survey documentation does not describe `weight` and `weight_germany` (2025) or the unit of `P4` (assumed minutes); their use is inferred from the 2022 datamap and from the sums of weights.
- The downloaded 2025 file has 33,043 rows, while the Zenodo description announces 33,309 respondents; the difference is not explained.
- The sensitivity analysis without flagged respondents is documented in `notebooks/07_sensitivity.py` and `report/tables/q6_sensitivity_*.csv`.
