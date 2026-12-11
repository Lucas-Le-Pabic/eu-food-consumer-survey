"""Export a star schema (CSV) for Power BI from the cleaned 2022 and 2025 waves.

Tables:
  fact_answer      one row per respondent x indicator (respondent_key, indicator_key, is_selected)
  dim_respondent   one row per respondent (keys to the dimensions below, plus the weight)
  dim_wave, dim_country, dim_segment, dim_age, dim_gender, dim_bills, dim_indicator
  result_change_2022_2025   Python results (tests are not recomputed in DAX)
Missing answers ("don't know") are simply absent from fact_answer, so a weighted share in DAX
is SUM(is_selected * weight) / SUM(weight) over the rows that exist.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from segmentation import gower_matrix, kmedoids, assign_to_medoids

OUT = Path("powerbi")
OUT.mkdir(exist_ok=True)

d25 = pd.read_csv("data/processed/survey_clean.csv").assign(wave=2025)
d22 = pd.read_csv("data/processed/survey_clean_2022.csv").assign(wave=2022)
seg25 = pd.read_csv("data/processed/survey_segments.csv")

CRIT = ["cost", "taste", "safety", "origin", "nutrition", "environment", "ethics"]
crit_cols = [f"crit_{c}" for c in CRIT]

# Segments: 2025 labels from the clustering; 2022 respondents assigned to the nearest 2025 medoid
D = gower_matrix(d25[crit_cols])
lab, med = kmedoids(D, 3, n_init=30, seed=7)
prof = d25.assign(seg=lab).groupby("seg").apply(lambda g: pd.Series(
    {c: np.average(g[f"crit_{c}"], weights=g["w"]) for c in CRIT}))
names = {prof["nutrition"].idxmax(): "Health-first", prof["taste"].idxmax(): "Price and taste"}
names[[i for i in prof.index if i not in names][0]] = "Origin and value"
med_names = [names[i + 1] for i in range(3)]
medoids = d25.iloc[med][crit_cols].reset_index(drop=True)
d22["segment"] = [med_names[i] for i in assign_to_medoids(d22[crit_cols], medoids)]
d25 = d25.merge(seg25, on="Unique_ID")
agree = np.mean(np.array([med_names[i] for i in assign_to_medoids(d25[crit_cols], medoids)]) == d25["segment"].values)
print("2025: nearest-medoid assignment vs clustering labels agree:", round(100 * agree, 1), "%")

df = pd.concat([d22, d25], ignore_index=True)
df["response_id"] = df["wave"].astype(str) + "_" + df["Unique_ID"].astype(str)
df["age_group"] = df["age_group"].replace(7, 6)
df["more_health"] = df["health_vs_risk"].map(lambda v: np.nan if pd.isna(v) else float(v <= 2))
df["more_risk"] = df["health_vs_risk"].map(lambda v: np.nan if pd.isna(v) else float(v >= 4))

# Dimensions (key 0 = unknown where relevant)
dim_wave = pd.DataFrame({"wave_key": [2022, 2025], "wave": ["2022 (EB 97.2)", "2025"]})
dim_country = pd.DataFrame({"country_key": [1, 2, 3], "country": ["France", "Germany", "Spain"]})
dim_segment = pd.DataFrame({"segment_key": [1, 2, 3], "segment": ["Price and taste", "Health-first", "Origin and value"]})
dim_age = pd.DataFrame({"age_key": [0, 1, 2, 3, 4, 5, 6],
                        "age_group": ["No answer", "15-24", "25-34", "35-44", "45-54", "55-64", "65+"],
                        "age_band": ["No answer", "15-34", "15-34", "35-54", "35-54", "55+", "55+"]})
dim_gender = pd.DataFrame({"gender_key": [0, 1, 2], "gender": ["Other / no answer", "Man", "Woman"]})
dim_bills = pd.DataFrame({"bills_key": [0, 1, 2, 3],
                          "bills_difficulty": ["No answer", "Most of the time", "From time to time", "Almost never"],
                          "bills_hard": ["No answer", "Struggles", "Struggles", "Does not struggle"]})
ck = dict(zip(dim_country.country, dim_country.country_key))
sk = dict(zip(dim_segment.segment, dim_segment.segment_key))
gk = {"Man": 1, "Woman": 2}

# Indicators
CONCERN = {1: "GM ingredients", 2: "Additives", 3: "Food poisoning", 4: "Pesticide residues",
           5: "Antibiotic/hormone residues in meat", 6: "Environmental pollutants", 7: "Packaging materials",
           8: "New biotechnology", 9: "Farm animal welfare", 10: "Animal diseases", 11: "Plant diseases",
           12: "Nanotechnology", 13: "Poisonous moulds", 14: "Microplastics", 15: "Antibiotic-resistant bacteria"}
TRUST_L = {"ngo": "NGOs", "influencers": "Influencers", "univ_scientists": "University scientists",
           "industry_scientists": "Industry scientists", "retailers": "Retailers", "eu_institutions": "EU institutions",
           "journalists": "Journalists", "national_authorities": "National authorities", "food_industry": "Food industry",
           "farmers": "Farmers", "consumer_orgs": "Consumer organisations", "doctors": "Doctors"}
SRC_L = {"family_friends": "Family and friends", "social_media": "Social media and blogs", "newspapers": "Newspapers",
         "search_engine": "Search engines", "television": "Television", "institutional_sites": "Institutional websites"}
ind = []
for c in CRIT: ind.append((f"crit_{c}", "Purchase criteria", c.capitalize()))
for k, v in TRUST_L.items(): ind.append((f"trusts_{k}", "Trust in sources", v))
for k, v in SRC_L.items(): ind.append((f"src_{k}", "Information sources", v))
ind.append(("interest", "Interest", "Interested in food safety"))
ind.append(("more_health", "Health vs risk", "More concerned about a healthy diet"))
ind.append(("more_risk", "Health vs risk", "More concerned about food risks"))
for k, v in CONCERN.items(): ind.append((f"concern_{k}", "Concerns", v))
dim_ind = pd.DataFrame(ind, columns=["column", "block", "indicator"])
dim_ind.insert(0, "indicator_key", range(1, len(dim_ind) + 1))

# One row per respondent: the keys to the dimensions and the weight live here, not on every answer
dim_resp = pd.DataFrame({
    "respondent_key": np.arange(1, len(df) + 1), "response_id": df["response_id"].values,
    "wave_key": df["wave"].values, "country_key": df["country"].map(ck).values,
    "segment_key": df["segment"].map(sk).values, "age_key": df["age_group"].fillna(0).astype(int).values,
    "gender_key": df["gender"].map(gk).fillna(0).astype(int).values,
    "bills_key": df["bills_difficulty"].fillna(0).astype(int).values, "weight": df["w"].round(5).values})
dim_resp.to_csv(OUT / "dim_respondent.csv", index=False)

# One row per respondent x indicator the respondent answered
parts = []
for _, r in dim_ind.iterrows():
    v = df[r["column"]]
    ok = v.notna().values
    parts.append(pd.DataFrame({"respondent_key": dim_resp["respondent_key"].values[ok],
                               "indicator_key": r["indicator_key"], "is_selected": v[ok].astype(int).values}))
fact = pd.concat(parts, ignore_index=True)
fact.to_csv(OUT / "fact_answer.csv", index=False)

for name, t in [("dim_wave", dim_wave), ("dim_country", dim_country), ("dim_segment", dim_segment), ("dim_age", dim_age),
                ("dim_gender", dim_gender), ("dim_bills", dim_bills), ("dim_indicator", dim_ind.drop(columns="column"))]:
    t.to_csv(OUT / f"{name}.csv", index=False)

# Python results table for the change page
lab_map = dict(zip(dim_ind["column"], zip(dim_ind["block"], dim_ind["indicator"])))
rows = []
for f in ["criteria", "trust", "sources_interest"]:
    t = pd.read_csv(f"report/tables/q5_change_{f}.csv")
    for _, r in t.iterrows():
        b, l = lab_map[r["variable"]]
        rows.append([b, l, r["country"], r["pct_2022"], r["pct_2025"], r["change_pts"], r["ci_low"], r["ci_high"], r["p_holm"]])
sg = pd.read_csv("report/tables/q5_change_segments.csv")
for _, r in sg.iterrows():
    rows.append(["Segment size", r["segment"], r["country"], r["pct_2022"], r["pct_2025"], r["change_pts"], np.nan, np.nan, r["p_holm"]])
agg = pd.DataFrame(rows, columns=["block", "indicator", "country", "pct_2022", "pct_2025", "change_pts", "ci_low", "ci_high", "p_holm"])
agg["significant_holm"] = np.where(agg["p_holm"] < 0.05, "Yes", "No")
agg.round(3).to_csv(OUT / "result_change_2022_2025.csv", index=False)

print("fact_answer rows:", len(fact), "| respondents:", len(dim_resp), "| indicators:", len(dim_ind))
print(dim_resp.groupby(["wave_key", "country_key"]).size().unstack())
print("segment shares 2022 / 2025 (unweighted counts):\n", df.groupby(["wave", "segment"]).size().unstack())

# Expected values to validate the Power BI model (same formulas as the DAX measures)
x = (fact.merge(dim_resp, on="respondent_key").merge(dim_ind.drop(columns="column"), on="indicator_key")
     .merge(dim_country, on="country_key").merge(dim_segment, on="segment_key"))
r_ = dim_resp.merge(dim_country, on="country_key").merge(dim_segment, on="segment_key")
rows = []
for indicator in ["Cost", "Origin", "Nutrition", "Food industry", "Doctors"]:
    for wave in [2025, 2022]:
        for country in ["France", "Germany", "Spain"]:
            g = x[(x.indicator == indicator) & (x.wave_key == wave) & (x.country == country)]
            wsum, wt = (g["is_selected"] * g["weight"]).sum(), g["weight"].sum()
            p, neff = wsum / wt, wt ** 2 / (g["weight"] ** 2).sum()
            se = np.sqrt(p * (1 - p) / neff)
            rows.append([f"{indicator} / {country} / {wave}", indicator, country, wave, round(p * 100, 1), round(neff, 1),
                         len(g), round(max(0, p - 1.96 * se) * 100, 1), round(min(1, p + 1.96 * se) * 100, 1)])
for wave in [2025, 2022]:
    for country in ["France", "Germany", "Spain"]:
        g = r_[(r_.wave_key == wave) & (r_.country == country)]
        for s in ["Price and taste", "Health-first", "Origin and value"]:
            rows.append([f"Segment share / {s} / {country} / {wave}", "Segment share", country, wave,
                         round(100 * g[g.segment == s]["weight"].sum() / g["weight"].sum(), 1), np.nan, np.nan, np.nan, np.nan])
pd.DataFrame(rows, columns=["check", "indicator", "country", "wave", "share_pct", "effective_n", "unweighted_n",
                            "ci_low_pct", "ci_high_pct"]).to_csv(OUT / "expected_values.csv", index=False)
