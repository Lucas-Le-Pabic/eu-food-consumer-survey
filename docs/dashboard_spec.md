# Power BI dashboard: structure and data model

**Audience:** the (fictional) marketing team of Maison Verdier. **Purpose:** explore the survey by country, wave and segment, with the uncertainty visible. Python stays the source of truth for tests (Holm) and segmentation; Power BI shows and slices the results.

## 1. Data model (star schema)

```
                        dim_wave        dim_country       dim_segment
                            \               |               /
 dim_age ------------------  fact_answer (one row per respondent x indicator) ------------------ dim_gender
                            /               |               \
                      dim_bills       dim_indicator          (agg_change: Python results, linked on country)
```

| Table | Grain | Key columns |
|---|---|---|
| `fact_answer` | respondent x indicator (297,925 rows, 7,070 respondents, 43 indicators) | `response_id`, `wave_key`, `country_key`, `segment_key`, `age_key`, `gender_key`, `bills_key`, `indicator_key`, `value` (0/1), `w` (weight) |
| `dim_wave` | wave | 2022 (EB 97.2), 2025 |
| `dim_country` | country | France, Germany, Spain |
| `dim_segment` | segment | Price and taste, Health-first, Origin and value |
| `dim_age` | age group | 15-24 to 65+, plus `age_band` (15-34, 35-54, 55+) |
| `dim_gender`, `dim_bills` | profile | gender; difficulty paying bills (+ yes/no flag) |
| `dim_indicator` | indicator | block (Purchase criteria, Trust, Sources, Interest, Health vs risk, Concerns) and label |
| `agg_change` | indicator x country | change 2022-2025 with 95% CI and Holm p-value (from Python) |

**Relationships:** every `fact_answer` key to its dimension, many-to-one, single direction. `agg_change[country]` to `dim_country[country]`, many-to-one.

**Why long format:** "don't know" answers are simply absent, so a weighted share divides by the weight of respondents who answered. No special case in DAX.

## 2. Core measures (DAX)

```
Share % = DIVIDE(SUMX(fact_answer, fact_answer[value] * fact_answer[w]), SUM(fact_answer[w]))

Effective n = DIVIDE(SUM(fact_answer[w]) ^ 2, SUMX(fact_answer, fact_answer[w] ^ 2))

Unweighted n = COUNTROWS(fact_answer)

CI half-width = 1.96 * SQRT(DIVIDE([Share %] * (1 - [Share %]), [Effective n]))
CI low  = MAX(0, [Share %] - [CI half-width])
CI high = MIN(1, [Share %] + [CI half-width])

Small sample flag = IF([Unweighted n] < 100, "n < 100: do not interpret", BLANK())

Share 2025 = CALCULATE([Share %], dim_wave[wave_key] = 2025)
Share 2022 = CALCULATE([Share %], dim_wave[wave_key] = 2022)

Respondents = DISTINCTCOUNT(fact_answer[response_id])

Segment share =
  DIVIDE(
    CALCULATE(SUM(fact_answer[w]), dim_indicator[indicator] = "Cost"),
    CALCULATE(SUM(fact_answer[w]), dim_indicator[indicator] = "Cost", ALL(dim_segment)))
```

**Validity rule:** `Share %`, `Effective n` and the CI measures are valid only when **one indicator at a time** is in context (indicators as rows of a matrix or as the axis of a chart). Never add shares across indicators. `Segment share` relies on "Cost", which every respondent answered.

## 3. Pages

| # | Page | Business question | Main visuals | Slicers |
|---|---|---|---|---|
| 1 | **Overview** | What should we test first? | Insights and test plan by country (static text), KPI cards (respondents, effective n per country, waves), notes on data | Wave |
| 2 | **Purchase criteria** | Q1 | Dot plot with CI by criterion and country; cost by bill difficulty | Wave, segment, age band, gender |
| 3 | **Trust and channels** | Q3 | Dot plot trust by actor and country; gap food industry vs doctors; channels by age band | Wave, segment, interest |
| 4 | **Concerns** | Q2 | Top concerns by country with CI; health vs risk | Wave, segment |
| 5 | **Segments** | Q4 | 100% stacked bar of segment size by country; profile matrix (criteria shares per segment); profile cards (age, bills, interest) | Wave, country |
| 6 | **Change 2022-2025 (exploratory)** | Q5 | Diverging bars of change in points with CI from `agg_change`; significance marker; segment size change | Country, block |
| 7 | **Method and limits** | Can I trust this? | Comparability table (crosswalk), weights, data quality log, limits, links | none |

## 4. Design rules

- Fixed colours: France blue, Germany grey, Spain orange, on every page.
- Always show uncertainty (error bars or CI labels). Show `Small sample flag` in tooltips.
- Default wave = 2025. A banner on page 6: "Exploratory: rules not fixed before opening the 2022 data."
- Put the **so-what** in a text box on each page (one sentence, same wording as the decision note).
- Tooltips: effective n, unweighted n, CI, and the question wording.
- Names of fields are readable (no `_key` in visuals), keys hidden.
- Accessibility: contrast, no colour-only encoding (add markers or labels), alt text on visuals.

## 5. Import steps

1. `Get data` > `Text/CSV` for the 9 files in `powerbi/`. Set `fact_answer[w]` to decimal, keys to whole numbers.
2. Create the relationships of section 1 and hide key columns.
3. Create the measures of section 2 in a dedicated `_Measures` table.
4. Build pages 2 to 7 in order. Publish to Power BI Service or export screenshots and a 60-second video for the portfolio.

## 6. QA checklist (before publishing)

- [ ] `Respondents` = 7,070 in total (France 1,034 / 1,001; Germany 1,519 / 1,506; Spain 1,003 / 1,007 for 2022 / 2025).
- [ ] France, cost, 2025 = **66.4 %**; France, cost, 2022 = **55.8 %** (same as the Python results).
- [ ] The three segments sum to 100 % per country and wave.
- [ ] Changing the wave slicer changes every visual except page 6 and page 7.
- [ ] No visual sums shares across indicators.
- [ ] `agg_change` values match `report/tables/q5_*.csv`.

## 7. Limits to state on page 7

- Segments are built on 2025 purchase criteria; 2022 respondents are assigned to the nearest 2025 segment.
- The change page shows differences between two waves, not a trend, and its rules were not fixed in advance.
- Germany 2025 includes 250 video interviews (conclusions unchanged without them).
- Weights: `weight` (2022 and France/Spain 2025) and `weight_germany` (Germany 2025); the 2025 definition is inferred from the 2022 datamap.
