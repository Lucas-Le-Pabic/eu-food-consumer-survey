# %% [markdown]
# # 06 - Change between 2022 and 2025 (Q5)
# Only variables marked "comparable" in `docs/crosswalk_2022_2025.csv` are used.
# A change is reported only if it exceeds the combined uncertainty of both waves (z-test on
# weighted shares with Kish effective sample sizes), with Holm correction within each family.
# Germany: 2025 uses `weight_germany`, 2022 uses `weight` (both rebalance East/West).

# %%
import sys
sys.path.insert(0, "src")
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})
from scipy import stats
from cleaning import weighted_prop
from analysis import holm, COUNTRIES
from segmentation import gower_matrix, kmedoids, assign_to_medoids

Path("report/figures").mkdir(parents=True, exist_ok=True)
Path("report/tables").mkdir(parents=True, exist_ok=True)
d25 = pd.read_csv("data/processed/survey_clean.csv").assign(wave=2025)
d22 = pd.read_csv("data/processed/survey_clean_2022.csv").assign(wave=2022)
print(d22.groupby("country").size(), d25.groupby("country").size())

# %%
def change_table(cols, label_fn=lambda c: c):
    rows = []
    for c in COUNTRIES:
        for v in cols:
            p22, lo22, hi22, n22 = weighted_prop(d22[d22.country == c], v)
            p25, lo25, hi25, n25 = weighted_prop(d25[d25.country == c], v)
            se = np.sqrt(p22 * (1 - p22) / n22 + p25 * (1 - p25) / n25)
            z = (p25 - p22) / se
            rows.append({"country": c, "variable": label_fn(v), "pct_2022": 100 * p22, "pct_2025": 100 * p25,
                         "change_pts": 100 * (p25 - p22),
                         "ci_low": 100 * (p25 - p22 - 1.96 * se), "ci_high": 100 * (p25 - p22 + 1.96 * se),
                         "p_raw": 2 * (1 - stats.norm.cdf(abs(z)))})
    t = pd.DataFrame(rows)
    t["p_holm"] = holm(t["p_raw"])
    t["significant"] = t["p_holm"] < 0.05
    return t

crit = [f"crit_{c}" for c in ["cost", "taste", "safety", "origin", "nutrition", "environment", "ethics"]]
trust = [c for c in d25.columns if c.startswith("trusts_")]
src = [c for c in d25.columns if c.startswith("src_")] + ["interest"]
t_crit, t_trust, t_src = change_table(crit), change_table(trust), change_table(src)
for name, t in [("criteria", t_crit), ("trust", t_trust), ("sources_interest", t_src)]:
    t.round(3).to_csv(f"report/tables/q5_change_{name}.csv", index=False)

# %%
for name, t in [("CRITERIA", t_crit), ("TRUST", t_trust), ("SOURCES / INTEREST", t_src)]:
    print("\n==", name, "(significant changes after Holm)")
    print(t[t.significant].sort_values(["country", "change_pts"])[
        ["country", "variable", "pct_2022", "pct_2025", "change_pts", "ci_low", "ci_high", "p_holm"]].round(1).to_string(index=False))
    print("n comparisons:", len(t), "| significant:", int(t.significant.sum()))

# %% [markdown]
# ## Segments tracked over time
# 2022 respondents are assigned to the nearest 2025 segment medoid (same 7 criteria, same questionnaire).

# %%
crit_all = [f"crit_{c}" for c in ["ethics", "safety", "cost", "nutrition", "taste", "origin", "environment"]]
D = gower_matrix(d25[crit_all])
lab25, med = kmedoids(D, 3, n_init=30, seed=7)             # same call as in 04_segmentation.py
prof = d25.assign(seg=lab25).groupby("seg").apply(lambda g: pd.Series(
    {c.replace("crit_", ""): np.average(g[c], weights=g["w"]) for c in crit_all}))
names = {}
names[prof["nutrition"].idxmax()] = "Health-first"
names[prof["taste"].idxmax()] = "Price and taste"
names[[i for i in prof.index if i not in names][0]] = "Origin and value"
medoid_rows = d25.iloc[med][crit_all].reset_index(drop=True)
medoid_names = [names[i + 1] for i in range(3)]
d22["segment"] = [medoid_names[i] for i in assign_to_medoids(d22[crit_all], medoid_rows)]
d25["segment"] = [medoid_names[i] for i in assign_to_medoids(d25[crit_all], medoid_rows)]
agree = (pd.Series([names[i] for i in lab25]).values == d25["segment"].values).mean()
print("2025 medoid assignment agrees with the k-medoids labels:", round(100 * agree, 1), "%")

seg_rows = []
for wave, d in [(2022, d22), (2025, d25)]:
    for s in medoid_names:
        d[f"seg_{s}"] = (d["segment"] == s).astype(float)
for c in COUNTRIES:
    for s in medoid_names:
        p22, _, _, n22 = weighted_prop(d22[d22.country == c], f"seg_{s}")
        p25, _, _, n25 = weighted_prop(d25[d25.country == c], f"seg_{s}")
        se = np.sqrt(p22 * (1 - p22) / n22 + p25 * (1 - p25) / n25)
        z = (p25 - p22) / se
        seg_rows.append({"country": c, "segment": s, "pct_2022": 100 * p22, "pct_2025": 100 * p25,
                         "change_pts": 100 * (p25 - p22), "p_raw": 2 * (1 - stats.norm.cdf(abs(z)))})
seg = pd.DataFrame(seg_rows)
seg["p_holm"] = holm(seg["p_raw"])
seg.round(3).to_csv("report/tables/q5_change_segments.csv", index=False)
print(seg.round(1).to_string(index=False))

# %%
fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
order = ["cost", "taste", "safety", "origin", "nutrition", "environment", "ethics"]
for ax, c in zip(axes, COUNTRIES):
    s = t_crit[t_crit.country == c].copy()
    s["name"] = s["variable"].str.replace("crit_", "")
    s = s.set_index("name").loc[order]
    y = np.arange(len(order))
    ax.errorbar(s["change_pts"], y, xerr=[s["change_pts"] - s["ci_low"], s["ci_high"] - s["change_pts"]],
                fmt="o", color="#2b6cb0", capsize=2)
    ax.axvline(0, color="grey", lw=1)
    ax.set_yticks(y); ax.set_yticklabels(order)
    ax.set_title(c); ax.set_xlabel("Change 2022 to 2025 (points)")
plt.suptitle("Cost rose in France and Germany; origin fell in Germany and Spain (95% CI)", y=1.02)
plt.tight_layout()
plt.savefig("report/figures/q5_criteria_change.png", dpi=150, bbox_inches="tight")
