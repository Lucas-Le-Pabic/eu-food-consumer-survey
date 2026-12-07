# %% [markdown]
# # 04 - Segmentation on purchase criteria (Q4)
# Method: Gower distance on the 7 purchase-criteria indicators, k-medoids, k chosen on
# silhouette, stability (ARI on 80% subsamples) and interpretability. Segments are then
# profiled on trust, channels and demographics (not used to build them).
# Clustering itself is unweighted; all profiles and sizes below are weighted.

# %%
import sys
sys.path.insert(0, "src")
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})
from sklearn.metrics import adjusted_rand_score
from segmentation import gower_matrix, kmedoids, silhouette
from analysis import prop_table, COUNTRIES

Path("report/figures").mkdir(parents=True, exist_ok=True)
Path("report/tables").mkdir(parents=True, exist_ok=True)
df = pd.read_csv("data/processed/survey_clean.csv")
crit = [f"crit_{c}" for c in ["ethics", "safety", "cost", "nutrition", "taste", "origin", "environment"]]
D = gower_matrix(df[crit])

# %% [markdown]
# ## 1. Choosing k

# %%
def stability(D, labels, k, n_rep=15, frac=0.8, seed=1):
    rng = np.random.default_rng(seed)
    scores = []
    for _ in range(n_rep):
        idx = np.sort(rng.choice(len(labels), int(frac * len(labels)), replace=False))
        sub, _ = kmedoids(D[np.ix_(idx, idx)], k, n_init=10, seed=int(rng.integers(1e9)))
        scores.append(adjusted_rand_score(labels[idx], sub))
    return np.mean(scores), np.std(scores)

rows, solutions = [], {}
for k in [3, 4, 5, 6]:
    lab, med = kmedoids(D, k, n_init=30, seed=7)
    m, s = stability(D, lab, k)
    solutions[k] = lab
    rows.append({"k": k, "silhouette": silhouette(D, lab), "ari_mean": m, "ari_sd": s,
                 "smallest_pct": 100 * np.bincount(lab)[1:].min() / len(lab)})
sel = pd.DataFrame(rows)
sel.round(2).to_csv("report/tables/q4_k_selection.csv", index=False)
print(sel.round(2))

# %% [markdown]
# **Choice: k = 3.** It has the highest stability (ARI 0.48) and a clear interpretation.
# Its silhouette (0.31) is not the highest: k = 6 reaches 0.39, but its segments are small and
# mostly differ by combinations of ticked criteria (maximum 3 answers), which is partly a
# questionnaire artefact. All four solutions are reported in `q4_k_selection.csv`.
# Stability is moderate (ARI below 0.5): the segments describe tendencies, not sharp groups.

# %%
K = 3
df["seg_id"] = solutions[K]
prof = df.groupby("seg_id").apply(
    lambda g: pd.Series({c.replace("crit_", ""): 100 * np.average(g[c], weights=g["w"]) for c in crit}))
names = {}
names[prof["nutrition"].idxmax()] = "Health-first"
names[prof["taste"].idxmax()] = "Price and taste"
names[[i for i in prof.index if i not in names][0]] = "Origin and value"
df["segment"] = df["seg_id"].map(names)
df[["Unique_ID", "segment"]].to_csv("data/processed/survey_segments.csv", index=False)
print(names)

# %% [markdown]
# ## 2. Segment profiles (what defines them)

# %%
prof.index = prof.index.map(names)
prof.round(0).to_csv("report/tables/q4_segment_criteria.csv")
print(prof.round(0).astype(int))

# %% [markdown]
# ## 3. Who they are (not used to build the segments)

# %%
df["woman"] = (df["gender"] == "Woman").astype(float).where(df["gender"].notna())
df["young_15_34"] = df["age_group"].isin([1, 2]).astype(float)
df["age_55plus"] = df["age_group"].isin([5, 6, 7]).astype(float)
df["bills_hard"] = df["bills_difficulty"].map({1: 1.0, 2: 1.0, 3: 0.0})
df["high_educ"] = df["education"].map(lambda x: np.nan if pd.isna(x) else float(x >= 6))
profile_cols = ["trusts_food_industry", "trusts_doctors", "trusts_influencers",
                "trusts_eu_institutions", "src_social_media", "src_television",
                "src_institutional_sites", "interest", "woman", "young_15_34",
                "age_55plus", "bills_hard", "high_educ"]
rows = []
for seg, g in df.groupby("segment"):
    for c in profile_cols:
        ok = g[[c, "w"]].dropna()
        rows.append({"segment": seg, "variable": c, "pct": 100 * np.average(ok[c], weights=ok["w"])})
p2 = pd.DataFrame(rows).pivot(index="variable", columns="segment", values="pct")
overall = {c: 100 * np.average(df[[c, "w"]].dropna()[c], weights=df[[c, "w"]].dropna()["w"]) for c in profile_cols}
p2["All"] = pd.Series(overall)
p2.round(1).to_csv("report/tables/q4_segment_profile.csv")
print(p2.round(0).astype(int))

# %% [markdown]
# ## 4. Segment sizes by country (weighted, 95% CI)

# %%
for s in df["segment"].unique():
    df[f"seg_{s}"] = (df["segment"] == s).astype(float)
size = prop_table(df, [f"seg_{s}" for s in df["segment"].unique()])
size.round(1).to_csv("report/tables/q4_segment_size_by_country.csv", index=False)
print(size.pivot(index="variable", columns="country", values="pct").round(0).astype(int))
print("Smallest segment-country cell (unweighted n):",
      int(df.groupby(["country", "segment"]).size().min()))

# %%
colors = {"Health-first": "#2f855a", "Price and taste": "#805ad5", "Origin and value": "#c05621"}
piv = size.pivot(index="country", columns="variable", values="pct")
piv.columns = [c.replace("seg_", "") for c in piv.columns]
piv = piv.loc[COUNTRIES]
ax = piv.plot(kind="bar", stacked=True, figsize=(7, 4.5),
              color=[colors[c] for c in piv.columns])
ax.set_ylabel("% of adults (weighted)")
ax.set_title("\"Price and taste\" is the largest segment, never a majority")
plt.xticks(rotation=0)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, fontsize=9, frameon=False)
plt.tight_layout()
plt.savefig("report/figures/q4_segments_by_country.png", dpi=150)
