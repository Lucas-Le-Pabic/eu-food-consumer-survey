# Power BI dashboard: design and data model

**Status:** data model, measures and page design are specified here; the report pages are in progress and will be added with screenshots.

**Audience:** the (fictional) marketing team of Maison Verdier. **Purpose:** explore the survey by country, wave and segment with the uncertainty visible. Python is the source of truth for tests (Holm correction) and segmentation; Power BI displays and slices the results.

## 1. Data model (star schema)

![Star schema](star_schema.png)

| Table | Grain | Key columns |
|---|---|---|
| `fact_answer` | respondent x indicator answered (about 298,000 rows, 43 indicators) | `respondent_key`, `indicator_key`, `is_selected` (0/1) |
| `dim_respondent` | one respondent (7,070 rows) | `respondent_key`, `response_id`, `wave_key`, `country_key`, `segment_key`, `age_key`, `gender_key`, `bills_key`, `weight` |
| `dim_wave` | wave | 2022 (EB 97.2), 2025 |
| `dim_country` | country | France, Germany, Spain |
| `dim_segment` | segment | Price and taste, Health-first, Origin and value |
| `dim_age` | age group | 15-24 to 65+, plus `age_band` (15-34, 35-54, 55+) |
| `dim_gender`, `dim_bills` | profile | gender; difficulty paying bills (with a yes/no flag) |
| `dim_indicator` | indicator | block (Purchase criteria, Trust, Sources, Interest, Health vs risk, Concerns) and label |
| `result_change_2022_2025` | indicator x country | change 2022-2025 with 95 % interval and Holm p-value (computed in Python) |

**Relationships (many to one, single direction):** `fact_answer[respondent_key]` to `dim_respondent`; `fact_answer[indicator_key]` to `dim_indicator`; each key of `dim_respondent` to its dimension; `result_change_2022_2025[country]` to `dim_country[country]`.

**Why this shape:** the weight and the keys to the dimensions describe the respondent, so they sit once on `dim_respondent` instead of being repeated on each of the 43 answers; the fact table keeps three columns. "Don't know" answers are absent from `fact_answer`, so a weighted share divides by the weight of the respondents who answered, with no special case in the measures. Filters flow from a dimension to `dim_respondent`, then to `fact_answer`.

## 2. Measures

The DAX definitions are in [`powerbi/measures.dax`](../powerbi/measures.dax). In words:

- **Share** = sum of (is_selected x weight) divided by the sum of weights of the answers present.
- **Effective n** (Kish) = (sum of weights)^2 divided by the sum of squared weights; it feeds the confidence intervals.
- **CI low / high** = share plus or minus 1.96 standard errors, bounded between 0 and 1.
- **Small sample flag** when fewer than 100 unweighted respondents.
- **Share 2022 / 2025, change** and their interval for the wave comparison (the Holm-corrected tests stay in `result_change_2022_2025`).
- **Segment share** = weight of the respondents in a segment divided by the weight of all respondents in the same country and wave, computed on `dim_respondent`.

**Validity rule:** share, effective n and the interval measures are valid only with **one indicator at a time** in context. Shares are never added across indicators.

## 3. Pages

| # | Page | Business question | Main visuals | Slicers |
|---|---|---|---|---|
| 1 | **Overview** | What should we test first? | KPI cards (respondents, effective n per country, waves); the three northstar metrics | Wave |
| 2 | **Purchase criteria** | Q1 | Criteria by country with intervals; cost by difficulty paying bills | Wave, segment, age band, gender |
| 3 | **Trust and channels** | Q3 | Trust by source and country; gap between doctors and the food industry; channels by age band | Wave, segment, interest |
| 4 | **Concerns** | Q2 | Top concerns by country with intervals; health versus risk | Wave, segment |
| 5 | **Segments** | Q4 | Segment size by country; profile matrix (criteria by segment); profile cards (age, bills, interest) | Wave, country |
| 6 | **Change 2022-2025 (exploratory)** | Q5 | Change in points with interval and significance marker, from `result_change_2022_2025`; segment size change | Country, block |
| 7 | **Method and limits** | Can the results be trusted? | Comparability table (crosswalk), weights, data quality log, limits | none |

## 4. Design principles

- Fixed colours: France blue, Germany grey, Spain orange, on every page; segments have their own colours (Health-first green, Price and taste purple, Origin and value brown).
- Uncertainty is always visible (error bars or interval labels); tooltips show effective n, unweighted n and the small-sample flag.
- Default wave 2025; a banner on page 6: "Exploratory: rules not fixed before opening the 2022 data."
- One message sentence per page, with the same wording as the insights note.
- Readable field names, keys hidden, no colour-only encoding, alt text on visuals.
- Limited number of visuals per page and no static blocks that do not respond to the slicers.

## 5. Validation of the model

The model is checked against the Python results: [`powerbi/expected_values.csv`](../powerbi/expected_values.csv) lists 48 expected values (shares, effective n, unweighted n and segment sizes by country and wave). Reference points:

- `Respondents` (count of `dim_respondent`) is 7,070 in total (France 1,034 / 1,001; Germany 1,519 / 1,506; Spain 1,003 / 1,007 for 2022 / 2025).
- France, cost: 66.4 % in 2025 and 55.8 % in 2022 (effective n 868.1 in 2025).
- The three segments add up to 100 % in each country and wave.
- `result_change_2022_2025` values equal `report/tables/q5_change_*.csv`.

## 6. Limits

- Segments are built on 2025 purchase criteria; 2022 respondents are assigned to the nearest 2025 segment.
- The change page shows differences between two waves, not a trend, and its rules were not fixed in advance.
- Germany 2025 includes 250 video interviews (conclusions unchanged without them).
- Weights: `weight` (2022, and France and Spain in 2025) and `weight_germany` (Germany 2025); the 2025 definition is inferred from the 2022 datamap.
