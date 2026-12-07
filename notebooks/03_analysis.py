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
import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 11})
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
fig, ax = plt.subplots(figsize=(7.5, 5.2))
order = t1.groupby("variable")["pct"].mean().sort_values().index
colors = {"France": "#2b6cb0", "Germany": "#718096", "Spain": "#dd6b20"}
for k, c in enumerate(COUNTRIES):
    s = t1[t1.country == c].set_index("variable").loc[order]
    y = np.arange(len(order)) + (k - 1) * 0.22
    ax.errorbar(s["pct"], y, xerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]],
                fmt="o", color=colors[c], label=c, capsize=2)
ax.set_yticks(range(len(order)))
ax.set_yticklabels([o.replace("crit_", "") for o in order])
ax.set_xlabel("% of respondents citing the criterion (max. 3 answers), 95% CI")
ax.set_title("Cost leads in every country; origin and nutrition differ")
ax.legend()
plt.tight_layout()
plt.savefig("report/figures/q1_criteria.png", dpi=150)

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
fig, ax = plt.subplots(figsize=(7.5, 5.6))
order = t3.groupby("variable")["pct"].mean().sort_values().index
for k, c in enumerate(COUNTRIES):
    s = t3[t3.country == c].set_index("variable").loc[order]
    y = np.arange(len(order)) + (k - 1) * 0.22
    ax.errorbar(s["pct"], y, xerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]],
                fmt="o", color=colors[c], label=c, capsize=2)
ax.set_yticks(range(len(order)))
ax.set_yticklabels([o.replace("trusts_", "") for o in order])
ax.set_xlabel("% who trust the source (excluding 'don't know'), 95% CI")
ax.set_title("Doctors are trusted; the food industry mainly in Spain")
ax.legend()
plt.tight_layout()
plt.savefig("report/figures/q3_trust.png", dpi=150)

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
fig, ax = plt.subplots(figsize=(7, 4.2))
w = 0.36
for k, grp in enumerate(["Struggles to pay bills", "Almost never struggles"]):
    s = cb[cb.group == grp].set_index("country").loc[COUNTRIES]
    x = np.arange(3) + (k - 0.5) * w
    ax.bar(x, s["pct"], width=w, color=["#c05621", "#a0aec0"][k], label=grp,
           yerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]], capsize=3)
    for xi, v in zip(x, s["pct"]): ax.text(xi, 3, f"{v:.0f}%", ha="center", color="white", fontweight="bold")
ax.set_xticks(range(3)); ax.set_xticklabels(COUNTRIES)
ax.set_ylabel("% citing cost among purchase criteria"); ax.set_ylim(0, 110)
ax.set_title("Cost is cited 13 to 21 points more under financial strain")
ax.legend(loc="upper center", ncol=2, fontsize=9, frameon=False)
plt.tight_layout(); plt.savefig("report/figures/q1_cost_by_bills.png", dpi=150)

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
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, lab in zip(axes, ["Social media and blogs", "Television"]):
    for k, band in enumerate(["15-34", "55+"]):
        s = ca[(ca.source == lab) & (ca.age_band == band)].set_index("country").loc[COUNTRIES]
        x = np.arange(3) + (k - 0.5) * 0.36
        ax.bar(x, s["pct"], width=0.36, color=["#2b6cb0", "#a0aec0"][k], label=band,
               yerr=[s["pct"] - s["ci_low"], s["ci_high"] - s["pct"]], capsize=3)
    ax.set_xticks(range(3)); ax.set_xticklabels(COUNTRIES); ax.set_title(lab)
axes[0].set_ylabel("% using it to learn about food risks")
axes[0].set_ylim(0, 90)
axes[0].legend(title="Age", fontsize=9, loc="upper right")
plt.suptitle("Social media reaches the 15-34, television the 55+ (95% CI)", y=1.0)
plt.tight_layout(); plt.savefig("report/figures/q3_channels_by_age.png", dpi=150, bbox_inches="tight")
