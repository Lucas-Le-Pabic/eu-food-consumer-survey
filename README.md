# Which messages should a food brand test first in France, Germany and Spain?

*A consumer insights case for Maison Verdier (fictional): insights and an A/B test plan from the EFSA Eurobarometer on Food Safety, 2022 and 2025.*

> **Simulated business case on public data.** The client ("Maison Verdier") and its managers are fictional. The analysis uses the public EFSA Eurobarometer on Food Safety (2025 and 2022 waves). It describes **stated attitudes**, not purchases or sales, and no company data is used.

**Contents:** [1 Decision](#1-decision) · [2 Northstar metrics](#2-northstar-metrics) · [3 Recommendations](#3-recommendations) · [4 Evidence and analysis](#4-evidence-and-analysis) · [5 Hypotheses and open questions](#5-hypotheses-and-open-questions) · [Appendix](#appendix-technical-details)

| | |
|---|---|
| **Context** | A mid-sized brand of chilled ready meals (France, Germany, Spain) sees retailer own-label products gaining share |
| **My role** | Junior insights analyst answering a request from the Marketing Manager |
| **Audience** | Marketing, Pricing, Quality and Media teams |
| **Data and period** | EFSA Eurobarometer, spring 2025 (3,514 adults: France 1,001; Germany 1,506; Spain 1,007), compared with spring 2022 |
| **Answer in one line** | Keep price and value as the control; test **origin first in France, nutrition first in Spain, both in Germany**; test a **third-party messenger** in France and Germany; plan media **by age** |

Two-page report: [`report/brand_report.pdf`](report/brand_report.pdf). Brief: [`docs/brief.md`](docs/brief.md).

## 1. Decision

The Marketing Manager is preparing next year's communication platform and must decide, **for each market, which messages enter A/B testing first**:

- **Platform:** stay price-only, or add a quality angle (**origin** or **nutrition**) on top of price and value?
- **Messenger:** the brand's own voice, or a third party (dietitian, consumer organisation)?
- **Channels:** one plan for all adults, or a plan split by age?

Budgets and the final platform choice belong to the brand and finance teams, and the data cannot support them. A variant is worth scaling only if it beats the price-and-value control by **at least 5 points of purchase intent** in a test (threshold fixed before testing).

## 2. Northstar metrics

Three plain-language metrics guide the analysis (2022 values are descriptive; only the rise of cost in France and Germany was tested, and it is significant).

| Metric | What it tells us | France | Germany | Spain |
|---|---|---|---|---|
| **Price pressure**: % of adults citing cost among their top-3 purchase criteria | How much price decides | **66 %** (2022: 56 %) | **62 %** (48 %) | **66 %** (63 %) |
| **Quality pull**: % of adults in the two quality-oriented segments ("Health-first", "Origin and value") | How large the audience for a quality message is | **56 %** (63 %) | **59 %** (65 %) | **60 %** (61 %) |
| **Credibility gap**: trust in doctors minus trust in the food industry (points) | Whether the brand can speak for itself | **61** (67) | **57** (59) | **32** (35) |

## 3. Recommendations

Four actions, in priority order. Impact is a **hypothesis** the tests will confirm or reject; sample sizes are in the [appendix](#a-test-plan-details).

| # | Action | Evidence | Team | Expected impact | Target metric |
|---|---|---|---|---|---|
| 1 | **Test quality angles against a price-and-value control**: origin in France, nutrition in Spain, origin and nutrition in Germany | Cost leads everywhere (62 % to 66 %). Origin 55 % / 43 % / 33 %, nutrition 27 % / 38 % / 48 % (FR / DE / ES) | Marketing Manager | Find the angle that adds intent without losing price-sensitive buyers | Purchase intent uplift of at least 5 points |
| 2 | **Test a third-party messenger** (dietitian, consumer organisation) in France and Germany; brand voice first in Spain | Industry trusted by 33 % (FR) and 35 % (DE) against 92 % to 97 % for doctors; Spain 64 % | Quality Manager with the brand team | A quality claim that is believed | Credibility score and intent by messenger |
| 3 | **Split media by age** and A/B test creatives on social media for 15-34; keep television (and newspapers in Germany) for 55+ | Social media 41 % to 51 % of the 15-34 vs 11 % to 12 % of the 55+; television 57 % to 69 % of the 55+ | Media Planner | Better reach per euro in each age group | Click-through and conversion by age and creative |
| 4 | **Test "quality without a premium" and local claims for the "Price and taste" segment** ("no additives" in France, "controlled meat origin" in Germany, after a regulatory check) | Largest segment (40 % to 44 %): more financial strain, less interest in safety; additives cited by 45 % in France, antibiotic or hormone residues by 43 % in Germany | Pricing / Category Manager with Regulatory | Quality messages that reach the price-driven majority | Intent in the segment; claim credibility |

## 4. Evidence and analysis

Weighted shares of adults with 95 % confidence intervals. Seven visuals in all: the six below and the data model in the appendix.

### 4.1 Price pressure is widespread, rises under financial strain, and grew since 2022

Cost is cited by 66 % (France), 62 % (Germany) and 66 % (Spain). Among adults who struggle to pay bills it is 74 %, 77 % and 78 %, against 62 %, 56 % and 61 % for the others (+13, +21 and +17 points, all significant). Since 2022 it rose in France (56 % to 66 %) and Germany (48 % to 62 %); Spain, already high, is stable.

![Cost under financial strain](report/figures/5_cost_under_financial_strain.png)
![Change since 2022](report/figures/7_change_2022_2025.png)

**Probable cause (hypothesis, untested):** pressure on household budgets after the 2022 inflation peak; interviews would test it. **Confidence:** high for the levels, moderate for the change (two waves, exploratory).

### 4.2 The quality criterion that matters differs by country

Origin is cited by 55 % (France), 43 % (Germany) and 33 % (Spain); nutrition by 27 %, 38 % and 48 %. Every pairwise gap is significant after correction. Since 2022, origin fell in Germany and Spain while nutrition stayed stable, which makes nutrition the steadier angle there.

![Purchase criteria by country](report/figures/1_criteria_top5.png)

**Confidence:** high for the gaps; the tests will show whether stated interest turns into intent.

### 4.3 Three segments: the largest is the least receptive to technical messages

"Price and taste" is the largest segment (40 % to 44 %) but never a majority; it has more financial strain (35 % versus 26 % to 29 %) and less interest in food safety (68 % versus 81 % to 82 %). "Health-first" (23 % France, 31 % Germany, 38 % Spain) and "Origin and value" (33 %, 28 %, 22 %) add up to 56 % to 60 %.

![Segments by country](report/figures/4_segments_by_country.png)

**Confidence:** moderate (stability ARI 0.48, silhouette 0.31). In Spain, "Price and taste" (40 %) and "Health-first" (38 %) are not distinguishable. Profiles differ by country: origin is cited by 41 % of "Price and taste" in France versus 14 % in Spain.

### 4.4 Trust decides who should deliver the message

Doctors are trusted by 92 % to 97 % in each country. The food industry is trusted by 33 % in France, 35 % in Germany and 64 % in Spain: gaps with doctors of 61, 57 and 32 points.

![Trust in sources](report/figures/2_trust_top5.png)

**Confidence:** high; Spain is borderline against the 30-point threshold of the brief.

### 4.5 Channels split by age, not by country

Social media is used to learn about food risks by 51 % of French 15-34 year olds against 12 % of those aged 55+ (Germany 41 % versus 11 %, Spain 44 % versus 12 %). Television is the reverse: 69 %, 62 % and 57 % of the 55+ against 45 %, 31 % and 35 % of the 15-34.

![Channels by age](report/figures/6_channels_by_age.png)

**Confidence:** high.

### 4.6 Concerns are shared, with local accents

Pesticide residues lead everywhere (52 %, 44 %, 43 %). Additives matter more in France (45 % against 28 % in Germany), residues of antibiotics or hormones in meat in Germany (43 %), animal diseases in Spain (40 %). Respondents could only choose topics they had heard of, so gaps partly reflect awareness.

![Concerns by country](report/figures/3_concerns_top5.png)

*Charts 1, 2 and 3 show the top five; the full versions with all categories and a value table are in [`report/figures/additional/`](report/figures/additional/).*

### How the findings connect

The price-driven segment is the largest, the most strained and the least interested in safety, so technical claims made by the brand reach it poorly. That explains why the plan combines a **value-based message**, a **third-party messenger** where the industry is little trusted, and **age-specific channels**. In France even the price segment cites origin (41 %), which is why origin is tested first there; in Spain, nutrition and a credible brand voice (64 %) make a direct nutrition message the natural first test.

## 5. Hypotheses and open questions

**Hypotheses tested** (outcomes in [`docs/hypotheses.md`](docs/hypotheses.md)): cost rises under financial strain (confirmed), origin differs by country (confirmed), industry trust is below doctors' (confirmed, gap varies), young adults use social media more (confirmed), interested adults use institutional sites more (partly).

**Questions to clarify with the stakeholders**
1. **Marketing Manager:** what is the current purchase intent for the range in each market (the sample sizes assume 30 %)? Is a 5-point gain commercially meaningful?
2. **Pricing Manager:** which own-label products are the real reference, and at what price gap?
3. **Quality / Regulatory:** which claims ("no additives", "controlled origin") can be used in each country?
4. **Media Planner:** can creatives be split by age group on social platforms and television?
5. **CRM:** is there customer data to check that the three segments exist among current buyers?
6. **Insights Lead:** can the survey weighting be confirmed? The 2025 documentation does not describe `weight` and `weight_germany`.

## Appendix: technical details

### A. Test plan details

Tests are online A/B or monadic concept tests on a consumer panel, with purchase intent (top-2 box) as the primary metric. **A variant is adopted only if it beats the control by at least 5 points** (Holm-adjusted p below 0.05), decided before the test. The baseline of 30 % intent is an assumption: replace it with the client's figure.

| # | Market | Hypothesis | Arms | Target | Sample (80 % power, 5-point gain) |
|---|---|---|---|---|---|
| A | France | Origin-led beats price-only | Control (price and value); origin plus value | "Origin and value" and "Price and taste" | 1,377 per arm, 2,754 total |
| B | Germany | Origin or nutrition beats price-only | Control; origin; nutrition | All adults, read by segment | 1,667 per arm, 5,001 total |
| C | Spain | Nutrition-led beats price-only | Control; nutrition | "Health-first" and "Price and taste" | 1,377 per arm, 2,754 total |
| D | France, Germany | A third-party messenger raises credibility and intent | Brand voice; dietitian-validated; consumer organisation | All adults | 1,667 per arm, 5,001 total |
| E | All | "Quality without a premium" works for the price segment | Control; value plus quality | "Price and taste" | 1,377 per arm per market |
| F | All, 15-34 | A quality-led creative beats a price-led one on social media | Two creatives, platform A/B | 15-34 on social media | Platform tool: sample depends on the click rate |

Reading a test by segment divides the sample, so pre-specify the segment read and size the test for it. Sample sizes come from [`notebooks/08_test_plan.py`](notebooks/08_test_plan.py) (two-sided test of two proportions, Bonferroni split for three arms). A smaller gain needs much more: for a 3-point gain from a 30 % baseline, 3,763 per arm. If a test targets a single segment, the panel to screen is larger (for example about 7,300 respondents to reach "Health-first" in Spain), see [`report/tables/q7_test_panel_by_segment.csv`](report/tables/q7_test_panel_by_segment.csv).

### Other analyses and actions to follow

1. **Willingness to pay** on real respondents (Van Westendorp or Gabor-Granger); the module here runs on simulated data only.
2. **Qualitative interviews** with the priority segments to understand why origin or nutrition matters.
3. **Validate the segments on the brand's own customer data** and build a short screener to recruit by segment.
4. **Sales and price data** (retail panel, own-label gap), if available, to estimate price sensitivity rather than stating it.
5. **Track the same indicators** when the next survey wave is published, and add the 2019 wave after checking its questionnaire.

### B. How robust is this?

Removing respondents with low cooperation or very long interviews (6 % to 12 % of each sample) moves shares by 3 points at most, and re-clustering gives similar segments (agreement 0.61 to 0.73). A few borderline results change significance: the Spanish "largest segment" tie, the 11-point cost lead in France (about 10 without flagged respondents), and a handful of change tests (for example trust in the food industry in France). Details: [`report/tables/q6_sensitivity_*.csv`](report/tables/).

### C. External context (not used in the analysis)

These facts frame the case; they are **not** inputs to any test or segment, and three countries allow no statistical link between country-level indicators and survey results. Secondary sources are marked: check the primary source before reuse.

| Context | France | Germany | Spain | Source |
|---|---|---|---|---|
| Food price inflation, 2025 vs 2024 | 0.7 % | 2.1 % | 2.1 % | Eurostat data as reported by [Euronews, 3 Feb 2026](https://www.euronews.com/2026/02/03/food-inflation-across-europe-which-products-saw-the-biggest-price-increases-in-2025) |
| Private label value share, 2025 | 36 % | 44 % | 52 % | NielsenIQ (Oct 2025) as reported by [Flipflow](https://www.flipflow.io/en/blog/analysis-of-private-brands-in-europe-2025/); definitions differ by source (value vs units) |

- The 2022 wave (March-April 2022) precedes the late-2022 inflation peak (EU annual inflation 10.4 % in December 2022, [Eurostat](https://ec.europa.eu/eurostat/documents/2995521/15725179/2-18012023-AP-EN.pdf/)), and the 2025 wave follows it. This is context for reading the rise of cost as a criterion, not an explanation.
- Spain had the largest private label share gain in 2024 (+1.2 points, NielsenIQ for PLMA, as reported by [Food & Drink Technology](https://www.foodanddrinktechnology.com/news/57764/private-label-food-and-drink-sales-drive-european-market-growth-plma/)). In the survey, Spain is also the country with the highest trust in the food industry. The two facts are not shown to be linked.
- An independent consumer survey (EIT Food TrustTracker, July-August 2025) reports farmers as the most trusted actors (68 % of Europeans), as reported by the [Irish Examiner](https://www.irishexaminer.com/farming/arid-41914285.html); trust in farmers also rises in the EFSA data (France and Germany). Questions and samples differ, so this is a consistency check only.

### D. Data

| Wave | Source | Respondents | Fieldwork |
|---|---|---|---|
| 2025 | [EFSA Eurobarometer on Food Safety 2025, Zenodo](https://zenodo.org/records/17130600) (CC BY 4.0, DOI 10.5281/zenodo.17130600) | 33,043 rows in the file (France 1,001; Germany 1,506; Spain 1,007) | Spring 2025, mostly face to face |
| 2022 | [EFSA Eurobarometer on Food Safety 2022, Zenodo](https://zenodo.org/records/7112932) (see the licence on the page) | 26,509 rows (France 1,034; Germany 1,519; Spain 1,003) | March to April 2022 |

The Zenodo page of the 2025 wave announces a slightly different respondent count (33,309) than the downloaded file; this is noted in the data quality log. Raw files are **not stored in this repository**: download them and save them as `data/raw/efsa_2025.csv` and `data/raw/efsa_2022.csv` (file separators differ: `;` for 2025, `~` for 2022).

### E. Approach

1. **Cleaning** ([`src/cleaning.py`](src/cleaning.py), [`src/cleaning_2022.py`](src/cleaning_2022.py)): recoding of "don't know", harmonised columns across waves, quality flags (nothing removed silently). Log: [`docs/data_quality_log.md`](docs/data_quality_log.md) and [`docs/data_quality_log_2022.md`](docs/data_quality_log_2022.md).
2. **Weighting:** `weight` (2022, and France and Spain in 2025) and `weight_germany` (Germany 2025), which both rebalance East and West Germany. Confidence intervals use Kish effective sample sizes (868 to 1,322 per country).
3. **Tests:** two-proportion z-tests on weighted shares, Holm correction within each family; paired bootstrap for the trust gap.
4. **Segmentation** ([`src/segmentation.py`](src/segmentation.py)): Gower distance and k-medoids on purchase criteria, k = 3 chosen for stability and interpretability, then profiling on trust, channels and demographics.
5. **Wave comparison:** a variable-by-variable crosswalk ([`docs/crosswalk_2022_2025.csv`](docs/crosswalk_2022_2025.csv)); only items with identical wording and scales are compared.
6. **Price module** ([`notebooks/05_price_module.py`](notebooks/05_price_module.py), [`src/van_westendorp.py`](src/van_westendorp.py)): a Van Westendorp Price Sensitivity Meter implemented in Python. The survey has no price questions, so it runs on **synthetic data** (outputs are named `SIMULATED`). It demonstrates the method and supports no price conclusion.
7. **Power BI:** star schema export ([`src/export_powerbi.py`](src/export_powerbi.py)), DAX measures ([`powerbi/measures.dax`](powerbi/measures.dax)), theme, expected values to validate the model, and the design and data model documentation ([`docs/dashboard_spec.md`](docs/dashboard_spec.md)).
8. **Test plan:** sample sizes for the proposed A/B tests ([`notebooks/08_test_plan.py`](notebooks/08_test_plan.py)), with an assumed baseline to replace by the client's figure.
9. **Excel explorer:** [`src/build_excel.py`](src/build_excel.py) builds a workbook with the data (wide and long format), formula-based weighted tables, a sheet that checks them against the Python results, and a plan of the nine PivotTables worth building, each with a reference value to check against.

### F. Data model

![Star schema](docs/star_schema.png)

| Table | Grain | Key columns |
|---|---|---|
| `fact_answer` | respondent x indicator answered (about 298,000 rows, 43 indicators) | `respondent_key`, `indicator_key`, `is_selected` |
| `dim_respondent` | one respondent (7,070 rows) | `respondent_key`, `response_id`, `wave_key`, `country_key`, `segment_key`, `age_key`, `gender_key`, `bills_key`, `weight` |
| `dim_wave`, `dim_country`, `dim_segment` | one row per wave, country, segment | the matching `_key` |
| `dim_age`, `dim_gender`, `dim_bills` | profile attributes | the matching `_key` |
| `dim_indicator` | one row per indicator, with its block | `indicator_key` |
| `result_change_2022_2025` | indicator x country | change 2022-2025, interval, Holm p-value (from Python) |

Joins: `fact_answer` to `dim_respondent` and to `dim_indicator`; each key of `dim_respondent` to its dimension (many to one); `result_change_2022_2025[country]` to `dim_country[country]`. The weight and the keys to the dimensions sit once on `dim_respondent`. "Don't know" answers are absent from `fact_answer`, so a weighted share is `SUM(is_selected x weight) / SUM(weight)`. Details: [`docs/dashboard_spec.md`](docs/dashboard_spec.md).

### G. Limitations

- **Stated, not observed:** attitudes on food safety do not predict purchases. Recommendations are hypotheses to test, for example with a message test on a consumer panel.
- **Associations only:** no causal claim. Two waves cannot show a trend or its causes.
- **Moderate segment stability** and a few borderline calls (Spain, France), listed above.
- **Weights:** the 2025 datamap does not describe `weight` and `weight_germany`; their use is inferred from the 2022 datamap and from their sums.
- **Pooled profiles hide country differences.** Segment profiles pooled across countries use within-country weights; using population weights changes shares by at most 1.3 points, but segments differ by country (for example origin is cited by 41 % of "Price and taste" in France vs 14 % in Spain). Country-level profiles are more reliable than the pooled profile.
- **Mode:** 250 German interviews in 2025 were by video, all others face to face; conclusions for Germany are unchanged without them.
- **Approximate variance:** Kish effective sample sizes ignore clustering and stratification, which the datamap does not describe.
- The decision rules were revised after seeing the descriptive results (see [`docs/brief.md`](docs/brief.md) and [`docs/hypotheses.md`](docs/hypotheses.md)).

### H. Reproduce

Python 3.10 or later.

```bash
git clone <repository URL>
cd eu-food-consumer-survey
pip install -r requirements.txt
# put the two raw files in data/raw/ (see "Data"), then:
bash run_all.sh
```

`run_all.sh` rebuilds every table, figure, the Power BI star schema, the Excel explorer and the PDF report. All random choices use fixed seeds. Re-running it produced identical result tables. The scripts in `notebooks/` use `# %%` cells: open them in VS Code or convert them with `jupytext --to notebook`.

### I. Repository structure

```
├── README.md
├── run_all.sh
├── requirements.txt
├── data/raw/              # not versioned (see "Data")
├── data/processed/        # not versioned, rebuilt by the scripts
├── src/                   # cleaning, analysis, segmentation, Van Westendorp, exports
├── notebooks/             # 03 analysis, 03b concerns, 04 segmentation, 05 price (simulated), 06 trends, 07 sensitivity, 08 test sample sizes
├── docs/                  # brief, hypotheses, codebook, data quality logs, crosswalk, dashboard spec
├── powerbi/               # star schema CSVs (the large fact table is rebuilt locally)
└── report/                # brand report (PDF), figures, result tables
```

### J. Credits and licence

Code: MIT licence ([`LICENSE`](LICENSE)). Data: EFSA Eurobarometer on Food Safety, 2025 (CC BY 4.0) and 2022 (see the licence on its Zenodo page); cite the source when reusing. Built by Lucas Le Pabic as part of a data portfolio.
