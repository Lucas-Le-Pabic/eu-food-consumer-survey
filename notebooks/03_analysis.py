# %% [markdown]
# # 03 - Descriptive analysis (Q1 criteria, Q3 trust and channels)
# Inputs: `data/processed/survey_clean.csv` (from `src/cleaning.py`). All shares are weighted,
# with 95% CIs based on Kish effective sample sizes. Hypotheses: `docs/hypotheses.md`.

# %%
import sys
sys.path.insert(0, "src")
from pathlib import Path
import numpy as np
import pandas as pd
from analysis import prop_table, country_tests, paired_boot_diff, two_group_test, holm, COUNTRIES
from cleaning import weighted_prop

Path("report/figures").mkdir(parents=True, exist_ok=True)
Path("report/tables").mkdir(parents=True, exist_ok=True)
df = pd.read_csv("data/processed/survey_clean.csv")
print(df.groupby("country").size())

# %% [markdown]
# ## Q1 - Purchase criteria by country

# %%
crit = [c for c in df.columns if c.startswith("crit_") and c != "crit_dk_other"]
t1 = prop_table(df, crit)
t1.round(1).to_csv("report/tables/q1_criteria_by_country.csv", index=False)
print(t1.pivot(index="variable", columns="country", values="pct").round(1)
        .sort_values("France", ascending=False))

# %%
tests1 = country_tests(df, crit)
tests1.round(4).to_csv("report/tables/q1_country_tests.csv", index=False)
print(tests1.sort_values("p_holm").round(4).to_string(index=False))

# %%

# %% [markdown]
# ### H1 - Cost is cited more by people struggling to pay bills

# %%
df["bills_hard"] = df["bills_difficulty"].map({1: 1.0, 2: 1.0, 3: 0.0})
rows = []
for c in COUNTRIES:
    g = df[df.country == c]
    diff, z, p = two_group_test(g[g.bills_hard == 1], g[g.bills_hard == 0], "crit_cost")
    rows.append({"country": c, "n_hard": int((g.bills_hard == 1).sum()),
                 "n_not": int((g.bills_hard == 0).sum()), "diff_pts": diff, "p_raw": p})
h1 = pd.DataFrame(rows)
h1["p_holm"] = holm(h1["p_raw"])
h1.round(4).to_csv("report/tables/h1_cost_by_bills.csv", index=False)
print(h1.round(4))

# %% [markdown]
# ## Q3 - Trust and information channels

# %%
trust = [c for c in df.columns if c.startswith("trusts_")]
t3 = prop_table(df, trust)
t3.round(1).to_csv("report/tables/q3_trust_by_country.csv", index=False)
print(t3.pivot(index="variable", columns="country", values="pct").round(1)
        .sort_values("France", ascending=False))

# %%

# %% [markdown]
# ### H3 - Trust gap: food industry vs doctors and university scientists (paired bootstrap)

# %%
rows = []
for c in COUNTRIES:
    g = df[df.country == c]
    for ref in ["trusts_doctors", "trusts_univ_scientists"]:
        est, lo, hi = paired_boot_diff(g, ref, "trusts_food_industry")
        rows.append({"country": c, "reference": ref.replace("trusts_", ""),
                     "gap_pts": est, "ci_low": lo, "ci_high": hi})
h3 = pd.DataFrame(rows)
h3.round(1).to_csv("report/tables/h3_trust_gap.csv", index=False)
print(h3.round(1))

# %% [markdown]
# ### H4 - Channels and trust by age (15-34 vs 55+)

# %%
df["age_band"] = np.where(df.age_group.isin([1, 2]), "15-34", np.where(df.age_group.isin([5, 6, 7]), "55+", None))
rows = []
for c in COUNTRIES:
    g = df[df.country == c]
    for col in ["src_social_media", "trusts_influencers", "src_television", "src_newspapers"]:
        diff, z, p = two_group_test(g[g.age_band == "15-34"], g[g.age_band == "55+"], col)
        rows.append({"country": c, "variable": col, "diff_pts_young_minus_old": diff, "p_raw": p})
h4 = pd.DataFrame(rows)
h4["p_holm"] = holm(h4["p_raw"])
h4.round(4).to_csv("report/tables/h4_age_channels.csv", index=False)
print(h4.round(4).to_string(index=False))

# %% [markdown]
# ### H5 - Interested respondents: trust in institutions and institutional sites

# %%
rows = []
for c in COUNTRIES:
    g = df[df.country == c]
    for col in ["trusts_eu_institutions", "trusts_national_authorities", "src_institutional_sites"]:
        diff, z, p = two_group_test(g[g.interest == 1], g[g.interest == 0], col)
        rows.append({"country": c, "variable": col, "diff_pts_interested_minus_not": diff, "p_raw": p})
h5 = pd.DataFrame(rows)
h5["p_holm"] = holm(h5["p_raw"])
h5.round(4).to_csv("report/tables/h5_interest.csv", index=False)
print(h5.round(4).to_string(index=False))

# %% [markdown]
# ## Figures supporting the recommendations (cost under financial strain; channels by age)

# %%
df["bills_group"] = df["bills_difficulty"].map({1: "Struggles to pay bills", 2: "Struggles to pay bills", 3: "Almost never struggles"})
rows = []
for (c, g), d in df[df.country.notna()].groupby(["country", "bills_group"]):
    p, lo, hi, n = weighted_prop(d, "crit_cost")
    rows.append({"country": c, "group": g, "pct": 100 * p, "ci_low": 100 * lo, "ci_high": 100 * hi, "n": len(d)})
cb = pd.DataFrame(rows)
cb.round(1).to_csv("report/tables/q1_cost_by_bills_group.csv", index=False)
print(cb.round(1).to_string(index=False))

# %%
rows = []
for c in COUNTRIES:
    for col, lab in [("src_social_media", "Social media and blogs"), ("src_television", "Television")]:
        for band in ["15-34", "55+"]:
            d = df[(df.country == c) & (df.age_band == band)]
            p, lo, hi, n = weighted_prop(d, col)
            rows.append({"country": c, "source": lab, "age_band": band, "pct": 100 * p, "ci_low": 100 * lo, "ci_high": 100 * hi})
ca = pd.DataFrame(rows)
ca.round(1).to_csv("report/tables/q3_channels_by_age.csv", index=False)
print(ca.round(1).to_string(index=False))
