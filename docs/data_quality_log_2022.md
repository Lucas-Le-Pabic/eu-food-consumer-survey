# Data quality log, 2022 wave (EB 97.2)

Source: EFSA Eurobarometer on Food Safety 2022 (Zenodo, CC BY). Script: `src/cleaning_2022.py`.

| # | Issue | Size | Decision |
|---|---|---|---|
| 1 | File separator is "~"; the datamap (v2) matches the CSV (v3): all 424 columns found | 26,509 rows | `read_csv(sep="~")` |
| 2 | Duplicates | `Unique_ID`: 0 (`Respondent_Serial` is not unique and is not used) | None |
| 3 | Germany coded 41 (West) and 42 (East), no code 10 | 1,049 + 470 = 1,519 | Merged, `de_area` kept |
| 4 | Weights | `weight` sums to the sample size for France (1,034) and Spain (1,003); Germany East = 19.6 % of weight | `weight` for all countries |
| 5 | QC6T stored as six 0/1 columns | exactly one flag per respondent (0 exceptions) | Recoded to one 1-6 variable; 6 = don't know to NaN |
| 6 | "Don't know" coded as numbers | same treatment as 2025 | Recoded to NaN |
| 7 | Long interviews | 4 above 180 (assumed minutes), Spain maximum above 1,100 | Flagged, not removed |
| 8 | Low cooperation (codes 3-4) | 266 | Flagged, kept |
| 9 | Age group top category | 65+ in 2022, 65-74 and 75+ in 2025 | Merged to 65+ |
| 10 | D63 codes 7 and 8 swapped between waves | - | All of 6-9 set to NaN |
| 11 | Education, open-ended concerns | different coding frames | Not used for trends |
