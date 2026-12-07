# Project brief: insights and test plan for a food brand in France, Germany and Spain

> **Fictional case on public data.** "Maison Verdier" and everyone at the company are invented. The analysis uses the public EFSA Eurobarometer on Food Safety (2025 and 2022). It describes stated attitudes, not sales, prices paid or return on investment.

## 1. Context and request

**Client:** Maison Verdier, a mid-sized brand of chilled ready meals sold in supermarkets in France, Germany and Spain.

**Trigger:** over the last two years, retailer own-label products have gained share and the brand worries about a price-led market. The marketing team is preparing next year's **communication platform** and has asked the insights team for evidence.

**Request (from the Marketing Manager):**
> What do consumers in each market want, which segments deserve priority, and **what should we test** before committing to a platform?

**Who decides what.** The brand and finance teams decide budgets and the platform. The insights analyst's job is to produce **evidence, prioritised hypotheses and a test plan**. This study does not recommend how much to spend, because the data cannot support that.

## 2. Stakeholders and what each needs

| Role | Need | What the deliverable gives them |
|---|---|---|
| Marketing Manager (requester) | A clear view of what to test in each market | Insights by country and a prioritised test plan |
| Category / Pricing Manager | Keep competitiveness on price | Share of price-driven consumers, by country and segment |
| Quality Manager | Know whether safety and traceability claims are credible | Who consumers trust, and which messenger fits |
| Media Planner | Which channels for which audience | Channel use by age band |
| Insights Lead | Rigour and honesty about limits | Weights, intervals, tests, sensitivity, limits |

Where the data cannot settle a disagreement, the report says so.

## 3. Business questions

| # | Question | Analyses | Main variables |
|---|---|---|---|
| Q1 | Which criteria weigh most in food purchases, and do they differ by country? | Weighted proportions with confidence intervals; tests between countries | `QE1ab.1` to `.7`, `B`, weights |
| Q2 | Which concerns are strongest, and which can a brand address? | Ranking of concerns by country; health vs risk balance | `QE4ab`, `QE6T` |
| Q3 | Whom do consumers trust and where do they get information? | Trust by source and country; channels by age band | `QE10_1` to `_12`, `QE7ab`, `D11R` |
| Q4 | Which consumer segments exist, and how do they differ by country? | Gower distance and k-medoids on purchase criteria; profiling on trust, channels and demographics | `QE1ab`, then `QE10`, `QE7ab`, `QE13`, profile variables |
| Q5 | Have priorities moved since 2022? (exploratory) | Wave comparison on items with identical wording | 2022 and 2025 files, crosswalk |

## 4. Prioritisation rules (which hypotheses to test first)

> **Disclosure.** The first version used an absolute threshold (cost cited by more than 40 %), which did not discriminate between countries. I revised the rules after seeing Q1, Q3 and Q4. The rules below are relative. Q5 rules were not fixed before opening the 2022 data.

1. **The control is a price and value message** in every test, when cost exceeds the best quality criterion (origin, safety or nutrition) by at least **10 points** with non-overlapping 95 % intervals.
2. **Quality angle tested first (per country):** the criterion that defines the largest quality-oriented segment. If the two quality segments' intervals overlap, test both angles in a three-arm test.
3. **Messenger:** if trust in doctors exceeds trust in the food industry by more than **30 points** (interval excluding 30), include a third-party relay arm next to the brand voice.
4. **Channels:** if the 15-34 / 55+ gap in use of social media or television exceeds **20 points**, plan media by age group.
5. **Evidence standards:** no recommendation rests on a group with fewer than **100** unweighted respondents; a difference counts only if its Holm-adjusted p-value is below **0.05** within its family of tests; hypotheses that are not confirmed are reported as such.

## 5. Constraints

- **Timing:** the platform brief is due in six weeks, so the main report is two pages with a technical appendix.
- **Data:** one declarative survey, no sales, prices paid or brand variables.
- **Scope:** recommendations are hypotheses and tests, never budget allocations or forecasts.

## 6. Deliverables

1. One-page insights note with a test plan (recommendations by country, owners, success thresholds).
2. Two-page report with charts.
3. Methodology and limitations (weights, tests, segmentation, sensitivity).
4. Power BI dashboard (model and specification in the repository).
5. Excel explorer with PivotTable plan.
6. Reproducible repository.

## 7. Success criteria

- Every insight links numbers to a **so-what** and to a **testable recommendation** with a metric and a success threshold fixed before the test.
- Uncertainty (95 % interval, effective sample size) is visible for every share.
- Borderline results are flagged, not smoothed.
- A "what the data can say / cannot say" list is included.

## 8. Known limitations

- **Stated, not observed:** attitudes about food safety do not predict purchases.
- **No causal claims** and no trend from two waves.
- **Scope:** the survey is about food safety; it has no brand perception or price paid.

## 9. Scoping questions to the client (and working assumptions)

| Question I would ask | Working assumption used here |
|---|---|
| Which products and price tier does the brand cover? | Chilled ready meals, mid-priced |
| Which consumers matter most? | All adults 15+, as in the survey |
| What counts as success of the platform? | Higher purchase intent in tests; real success needs sales data |
| Are the three markets equally important? | Yes, no weighting by market size |
| Is there a baseline for purchase intent? | None: the sample-size table assumes 30 % and must be replaced |

## 10. Next steps after this study

1. Run the message and messenger tests described in the insights note (online A/B or monadic concept tests).
2. Measure willingness to pay on real respondents (Van Westendorp or Gabor-Granger; the module in this project uses simulated data only).
3. Qualitative interviews with the priority segments.
4. Validate the segments on the brand's own customer data.
5. Repeat the survey analysis when the next wave is published.

## 11. Context data

Context only, not inputs to the analysis. Each figure carries its source; secondary sources must be checked at the primary source before reuse.

| Indicator | France | Germany | Spain | Source and date |
|---|---|---|---|---|
| Food price inflation, 2025 vs 2024 | 0.7 % | 2.1 % | 2.1 % | Eurostat, as reported by Euronews (3 February 2026) |
| Private label value share, 2025 | 36 % | 44 % | 52 % | NielsenIQ (October 2025), as reported by Flipflow |

Other context: EU annual inflation was 10.4 % in December 2022 (Eurostat, January 2023), after the 2022 survey fieldwork (March-April 2022) and before the 2025 one.

**To add from the primary source:** annual food inflation by country for 2022 to 2025 (Eurostat HICP, food, datasets `prc_hicp_aind` or `prc_hicp_manr`).
