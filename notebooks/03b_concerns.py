# %% [markdown]
# # 03b - Q2: concerns about food, by country and segment
# Variable: QE4ab (up to 5 topics among those the respondent has heard of), QE6T (health vs risks).
# Classification of topics into "addressable by a brand" vs "systemic" is an ASSUMPTION made
# before looking at the results (see below) and can be changed in one place.

# %%
import sys
sys.path.insert(0, "src")
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})
from analysis import prop_table, country_tests, two_group_test, holm, COUNTRIES

Path("report/figures").mkdir(parents=True, exist_ok=True)
Path("report/tables").mkdir(parents=True, exist_ok=True)
df = pd.read_csv("data/processed/survey_clean.csv")
seg = pd.read_csv("data/processed/survey_segments.csv")
df = df.merge(seg, on="Unique_ID")

LABELS = {1: "GM ingredients", 2: "Additives", 3: "Food poisoning (bacteria, viruses)",
          4: "Pesticide residues", 5: "Antibiotic/hormone residues in meat",
          6: "Environmental pollutants (fish, meat, dairy)", 7: "Packaging materials in food",
          8: "New biotechnology (genome editing)", 9: "Farm animal welfare",
          10: "Animal diseases", 11: "Plant diseases", 12: "Nanotechnology",
          13: "Poisonous moulds", 14: "Microplastics", 15: "Antibiotic-resistant bacteria"}
# Assumption (documented in docs/hypotheses.md): topics a food brand can act on through
# ingredients, sourcing, packaging and product safety, versus systemic/upstream topics.
ADDRESSABLE = [1, 2, 3, 4, 5, 7, 13, 14]
SYSTEMIC = [6, 8, 9, 10, 11, 12, 15]

# %%
cols = [f"concern_{k}" for k in range(1, 16)]
df["addressable_any"] = (df[[f"concern_{k}" for k in ADDRESSABLE]].sum(axis=1) > 0).astype(float)
df["systemic_any"] = (df[[f"concern_{k}" for k in SYSTEMIC]].sum(axis=1) > 0).astype(float)

# %% [markdown]
# ## 1. Concerns by country

# %%
t = prop_table(df, cols + ["addressable_any", "systemic_any"])
t["label"] = t["variable"].map(lambda v: LABELS.get(int(v.split("_")[1])) if v.startswith("concern_") else v)
t.round(1).to_csv("report/tables/q2_concerns_by_country.csv", index=False)
piv = t.pivot(index="label", columns="country", values="pct").round(1)
print(piv.sort_values("France", ascending=False))

# %%
tests = country_tests(df, cols + ["addressable_any", "systemic_any"])
tests["label"] = tests["variable"].map(lambda v: LABELS.get(int(v.split("_")[1])) if v.startswith("concern_") else v)
tests.round(4).to_csv("report/tables/q2_country_tests.csv", index=False)
print(tests[tests.p_holm < 0.05].sort_values("p_holm")[["label", "pair", "diff_pts", "p_holm"]].round(3).to_string(index=False))

# %%
top = piv.mean(axis=1).drop(["addressable_any", "systemic_any"]).sort_values().tail(10).index
colors = {"France": "#2b6cb0", "Germany": "#718096", "Spain": "#dd6b20"}
fig, ax = plt.subplots(figsize=(8, 5.4))
for k, c in enumerate(COUNTRIES):
    s = t[t.country == c].set_index("label").loc[top]
    y = np.arange(len(top)) + (k - 1) * 0.22
    ax.errorbar(s["pct"], y, xerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]],
                fmt="o", color=colors[c], label=c, capsize=2)
ax.set_yticks(range(len(top)))
ax.set_yticklabels(top)
ax.set_xlabel("% citing the topic (max. 5 answers), 95% CI")
ax.set_title("Pesticide residues lead everywhere; local accents elsewhere")
ax.legend()
plt.tight_layout()
plt.savefig("report/figures/q2_concerns.png", dpi=150)

# %% [markdown]
# ## 2. Health diet vs food risks (QE6T)

# %%
df["more_health"] = df["health_vs_risk"].map(lambda v: np.nan if pd.isna(v) else float(v <= 2))
df["more_risk"] = df["health_vs_risk"].map(lambda v: np.nan if pd.isna(v) else float(v >= 4))
hv = prop_table(df, ["more_health", "more_risk"])
hv.round(1).to_csv("report/tables/q2_health_vs_risk.csv", index=False)
print(hv.pivot(index="variable", columns="country", values="pct").round(1))
print(country_tests(df, ["more_health", "more_risk"]).round(4).to_string(index=False))

# %% [markdown]
# ## 3. By segment (from Q4)

# %%
rows = []
for sname, g in df.groupby("segment"):
    for c in ["addressable_any", "systemic_any", "more_health", "more_risk"] + cols:
        ok = g[[c, "w"]].dropna()
        rows.append({"segment": sname, "variable": c, "pct": 100 * np.average(ok[c], weights=ok["w"])})
sp = pd.DataFrame(rows).pivot(index="variable", columns="segment", values="pct")
sp.index = [LABELS.get(int(i.split("_")[1])) if i.startswith("concern_") else i for i in sp.index]
sp.round(1).to_csv("report/tables/q2_concerns_by_segment.csv")
print(sp.sort_values("Health-first", ascending=False).round(0).astype(int))
