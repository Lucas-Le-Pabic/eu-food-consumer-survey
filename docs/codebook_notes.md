# Codebook notes

Variables used and how they are recoded (`src/cleaning.py` for 2025, `src/cleaning_2022.py` for 2022). Full wave comparison: `crosswalk_2022_2025.csv`.

| Concept | 2025 variable | 2022 variable | Recoding |
|---|---|---|---|
| Country | `B` | `B` | 2025: France 16, Spain 14, Germany 101 + 102; 2022: France 16, Spain 14, Germany 41 + 42 |
| Weight | `weight` (France, Spain), `weight_germany` (Germany) | `weight` | Both rebalance East/West in Germany |
| Purchase criteria (up to 3) | `QE1ab.1` to `.7` | `QC1T.1` to `.7` | 0/1; 8 "other" and 9 "don't know" kept aside |
| Topics of concern (up to 5) | `QE4ab.1` to `.15` | `QC4T.1` to `.15` | 0/1 |
| Information sources (up to 4) | `QE7ab` (items 2, 3, 5, 7, 9, 12) | `QC7T` (same items) | 0/1 |
| Trust in 12 sources | `QE10_1` to `_12` | `QC10_1` to `_12` | Scale 1 to 4; 5 "don't know" to missing; "trusts" = 1 or 2 |
| Health vs food risks | `QE6T` | `QC6T.1` to `.6` | 1 to 5; 6 "don't know" to missing; 2022 recoded from six 0/1 columns |
| Interest in food safety | `QE13` | `QC14` | 1 yes, 0 no; 3 "don't know" to missing |
| Gender | `D10` | `D10` | Man, Woman; other codes to missing |
| Age group | `D11R` | `D11R` | 65-74 and 75+ merged into 65+ |
| Difficulty paying bills | `D60` | `D60` | 4 "refusal" to missing |
| Quality flags | `dg023`, `P4`, `QE1ab` | `DG023`, `LOIXMINUTESXTIMER`, `QC1T` | Flagged (low cooperation, long interview, fewer than 2 criteria), never silently removed |

**Not used for trends:** open-ended concerns (different coding frames), education `D8c` (different coding), `D63` (codes 7 and 8 swapped between waves).
**Choices made upstream:** `QE1ab` rather than `QE1b` (cumulative); `QE6T` rather than `QE6a` and `QE6b` (opposite scales in the two questionnaire versions).
