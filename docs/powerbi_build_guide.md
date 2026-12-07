# Power BI build guide (about 3 to 4 hours)

You build the report; this guide gives the exact fields, measures and checks. Specification and data model: [`dashboard_spec.md`](dashboard_spec.md). Wireframes: [`dashboard_wireframes.png`](dashboard_wireframes.png).

**Prerequisites:** Power BI Desktop (Windows). On a Mac, use a Windows virtual machine or build in the Power BI Service (modelling options are limited there). Run `python src/export_powerbi.py` first so that the `powerbi/` folder contains all nine CSV files.

## 1. Import and model (30 min)

1. `Get data` > `Text/CSV` for each file in `powerbi/`: `fact_answer`, `dim_wave`, `dim_country`, `dim_segment`, `dim_age`, `dim_gender`, `dim_bills`, `dim_indicator`, `agg_change`.
2. In Power Query check the types: keys and `value` as whole numbers, `w`, `pct_*`, `change_pts`, `ci_*`, `p_holm` as decimal numbers, everything else as text. `Close & Apply`.
3. `Model view`: create these relationships (many to one, single direction):
   - `fact_answer[wave_key]` > `dim_wave[wave_key]`, `[country_key]` > `dim_country`, `[segment_key]` > `dim_segment`, `[age_key]` > `dim_age`, `[gender_key]` > `dim_gender`, `[bills_key]` > `dim_bills`, `[indicator_key]` > `dim_indicator`.
   - `agg_change[country]` > `dim_country[country]`.
4. Hide the key columns and `fact_answer[value]`, `fact_answer[w]` from the report view.
5. Set `dim_age[age_group]` to sort by `dim_age[age_key]`, and `dim_indicator[indicator]` to sort by `dim_indicator[indicator_key]`.

## 2. Measures and theme (20 min)

1. `Home` > `Enter data`: create an empty table named `_Measures`.
2. Paste each measure of [`powerbi/measures.dax`](../powerbi/measures.dax) (one `New measure` per block). Format `Share`, `CI low`, `CI high`, `Segment share`, `Segment struggling with bills` as percentage with one decimal.
3. `View` > `Themes` > `Browse for themes` > [`powerbi/theme.json`](../powerbi/theme.json).

## 3. Validate the model before drawing anything (15 min)

In `DAX query view`, run:

```
EVALUATE
SUMMARIZECOLUMNS(
    dim_country[country], dim_wave[wave_key],
    TREATAS({"Cost"}, dim_indicator[indicator]),
    "Share", [Share], "Effective n", [Effective n], "Unweighted n", [Unweighted n]
)
ORDER BY dim_wave[wave_key], dim_country[country]
```

Expected (full list in [`powerbi/expected_values.csv`](../powerbi/expected_values.csv)):

| Country | Wave | Share of cost | Effective n | Unweighted n |
|---|---|---|---|---|
| France | 2025 | 66.4 % | 868.1 | 1,001 |
| Germany | 2025 | 61.8 % | 1,321.6 | 1,506 |
| Spain | 2025 | 65.6 % | 974.8 | 1,007 |
| France | 2022 | 55.8 % | 798.5 | 1,034 |
| Germany | 2022 | 47.5 % | 1,273.8 | 1,519 |
| Spain | 2022 | 63.4 % | 966.8 | 1,003 |

If a number differs, stop and fix the model (types, relationships, duplicated import) before building pages.

## 4. Pages (2 hours)

**General:** default wave = 2025 (select it, then save). Sync the `dim_wave[wave]` slicer on pages 1 to 5 (`View` > `Sync slicers`). Fix colours per country in each visual (France `#2B6CB0`, Germany `#718096`, Spain `#DD6B20`; segments Health-first `#2F855A`, Price and taste `#805AD5`, Origin and value `#C05621`). Add alt text to every visual. Put the one-sentence so-what in a text box, with the same wording as the decision note.

| Page | Visual | Fields | Notes |
|---|---|---|---|
| **1 Overview** | Cards | `Respondents` (by wave); `Effective n` filtered on indicator Cost, one card per country | Static table of insights and tests by country: `Enter data` with the table of the README |
| **2 Purchase criteria** | Clustered bar | Y `dim_indicator[indicator]`, legend `dim_country[country]`, X `[Share]` | Visual filter: `dim_indicator[block]` = Purchase criteria. `Format` > `Error bars`: upper `[CI high]`, lower `[CI low]` |
| | Clustered column | X `dim_bills[bills_hard]`, legend country, Y `[Share]` | Filter indicator = Cost; exclude "No answer" |
| **3 Trust and channels** | Clustered bar | Same as above with block = Trust in sources | Error bars as above |
| | Card | `[Trust gap doctors minus industry (pts)]` | By country with a small multiple. Differs by up to 0.3 point from the paired Python estimate: quote the Python interval |
| | Clustered column | X `dim_age[age_band]` (exclude No answer), legend country, Y `[Share]` | Filter indicator in Social media and blogs, Television, Newspapers |
| **4 Concerns** | Clustered bar | Block = Concerns, `Top N` 10 by `[Share]` | Note "topics heard of only" in a text box |
| | Clustered column | Indicators "More concerned about a healthy diet" and "... about food risks" | |
| **5 Segments** | 100% stacked column | X country, legend `dim_segment[segment]`, Y `[Segment share]` | Same numbers as the report |
| | Matrix | Rows indicator (block = Purchase criteria), columns segment, values `[Share]` | `Conditional formatting` > background colour scale |
| | Cards | `[Segment struggling with bills]` and `[Share]` of "Interested in food safety" by segment | |
| **6 Change** | Clustered bar | Y `agg_change[indicator]`, X `agg_change[change_pts]` (average), legend `agg_change[significant_holm]` | Error bars: min `ci_low`, max `ci_high`. Slicers on `dim_country[country]` and `agg_change[block]`. Add the banner "Exploratory: rules not fixed in advance". Wave slicer must **not** apply (`Edit interactions` or no sync) |
| | Table | `agg_change` segment rows (block = Segment size) | |
| **7 Method and limits** | Text boxes | Content of the README sections "Data", "Approach" and "Limitations" | Optional table of `docs/crosswalk_2022_2025.csv` |

**Tooltip page (optional, 10 min):** `Page information` > `Tooltip`; add `[Effective n]`, `[Unweighted n]`, `[CI low]`, `[CI high]`, `[Small sample flag]`. Assign it to the bar charts.

## 5. Quality checks (20 min)

- [ ] Section 3 numbers match exactly.
- [ ] `Respondents` totals 7,070 (France 1,034 / 1,001; Germany 1,519 / 1,506; Spain 1,003 / 1,007 for 2022 / 2025).
- [ ] The three segments sum to 100 % for each country and wave.
- [ ] No visual sums shares across indicators (see the validity rule in `measures.dax`).
- [ ] Page 6 values equal `report/tables/q5_change_*.csv`.
- [ ] Every chart shows its uncertainty or a note explaining why not.
- [ ] Banner "exploratory" on page 6, and "simulated data" nowhere needed (the price module is not in the dashboard).

## 6. Publish for the portfolio (20 min)

1. Export screenshots of pages 1, 2, 5 and 6 (`File` > `Export` > `PDF`, or `Win + Shift + S`) into `report/dashboard/`.
2. Record a 60-second screen capture: choose the wave, click a country, show a segment.
3. Power BI Service publishing needs a work or school account; if you do not have one, keep screenshots, the video and the `.pbix` file in the repository (check its size).
4. Add the screenshots to the README under "Deliverables".

## 7. Common problems

| Symptom | Likely cause |
|---|---|
| Shares above 100 % | Several indicators in context: add a visual filter on the indicator or block |
| Blank error bars | `[CI low]` and `[CI high]` not chosen as bounds, or a single data point per axis item |
| Wave slicer changes page 6 | Slicer synced to page 6: remove the sync for that page |
| Totals do not match Python | `w` imported as text, or a file imported twice |
| Segment share differs from the report | `dim_segment` relationship missing, or "Cost" filter removed |
