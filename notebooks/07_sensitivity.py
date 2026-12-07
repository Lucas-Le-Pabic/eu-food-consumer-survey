# %% [markdown]
# # 07 - Sensitivity: main results without flagged respondents
# Scenarios (applied to both waves):
#  A baseline: nobody removed
#  B without low-cooperation and very long interviews (flag_low_cooperation, flag_long_interview)
#  C without B plus respondents who ticked fewer than 2 purchase criteria (flag_one_criterion_only)
# Weights are not renormalised: weighted shares are ratios, effective n is recomputed.

# %%
import sys
sys.path.insert(0, "src")
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import adjusted_rand_score
from cleaning import weighted_prop
from analysis import prop_table, country_tests, holm, COUNTRIES
from segmentation import gower_matrix, kmedoids, silhouette

Path("report/tables").mkdir(parents=True, exist_ok=True)
d25 = pd.read_csv("data/processed/survey_clean.csv").assign(wave=2025)
d22 = pd.read_csv("data/processed/survey_clean_2022.csv").assign(wave=2022)
f = pd.read_csv("powerbi/fact_answer.csv")
dseg = pd.read_csv("powerbi/dim_segment.csv").set_index("segment_key")["segment"]
segmap = f.drop_duplicates("response_id").set_index("response_id")["segment_key"].map(dseg)
for d in (d22, d25):
    d["segment"] = (d["wave"].astype(str) + "_" + d["Unique_ID"].astype(str)).map(segmap)

SCEN = {"A_baseline": lambda d: d,
        "B_no_lowcoop_long": lambda d: d[(d.flag_low_cooperation == 0) & (d.flag_long_interview == 0)],
        "C_no_flags": lambda d: d[(d.flag_low_cooperation == 0) & (d.flag_long_interview == 0) & (d.flag_one_criterion_only == 0)]}
rows = [{"scenario": k, "wave": w, "country": c, "n": len(fn(d)[fn(d).country == c]),
         "removed": int((d.country == c).sum() - len(fn(d)[fn(d).country == c]))}
        for k, fn in SCEN.items() for w, d in [(2022, d22), (2025, d25)] for c in COUNTRIES]
n_tab = pd.DataFrame(rows)
print(n_tab.pivot_table(index=["scenario", "wave"], columns="country", values=["n", "removed"]))

# %%
crit = [f"crit_{c}" for c in ["cost", "taste", "safety", "origin", "nutrition", "environment", "ethics"]]
trust = [c for c in d25.columns if c.startswith("trusts_")]
srcint = [c for c in d25.columns if c.startswith("src_")] + ["interest"]
FAM = {"criteria": crit, "trust": trust, "sources_interest": srcint}

def change_tab(a, b, cols):
    out = []
    for c in COUNTRIES:
        for v in cols:
            p22, _, _, n22 = weighted_prop(a[a.country == c], v)
            p25, _, _, n25 = weighted_prop(b[b.country == c], v)
            se = np.sqrt(p22 * (1 - p22) / n22 + p25 * (1 - p25) / n25)
            z = (p25 - p22) / se
            out.append({"country": c, "variable": v, "change": 100 * (p25 - p22), "p_raw": 2 * (1 - stats.norm.cdf(abs(z)))})
    t = pd.DataFrame(out); t["sig"] = holm(t["p_raw"]) < 0.05
    return t

summary = []
base_share, base_ct, base_chg = {}, {}, {}
for sname, fn in SCEN.items():
    a, b = fn(d22), fn(d25)
    for fam, cols in FAM.items():
        sh = prop_table(b, cols).set_index(["country", "variable"])["pct"]
        ct = country_tests(b, cols).assign(sig=lambda t: t.p_holm < 0.05).set_index(["variable", "pair"])["sig"]
        ch = change_tab(a, b, cols).set_index(["country", "variable"])
        if sname == "A_baseline":
            base_share[fam], base_ct[fam], base_chg[fam] = sh, ct, ch
            continue
        summary.append({"scenario": sname, "family": fam,
                        "max_abs_share_shift_pts": float((sh - base_share[fam]).abs().max()),
                        "median_abs_share_shift_pts": float((sh - base_share[fam]).abs().median()),
                        "country_test_flips": f"{int((ct != base_ct[fam]).sum())} of {len(ct)}",
                        "change_sig_flips": f"{int((ch['sig'] != base_chg[fam]['sig']).sum())} of {len(ch)}",
                        "max_abs_change_shift_pts": float((ch['change'] - base_chg[fam]['change']).abs().max())})
sens = pd.DataFrame(summary)
sens.round(2).to_csv("report/tables/q6_sensitivity_summary.csv", index=False)
print(sens.round(2).to_string(index=False))

# %% [markdown]
# ## Which results flip? (detail)

# %%
flips = []
for sname in ["B_no_lowcoop_long", "C_no_flags"]:
    a, b = SCEN[sname](d22), SCEN[sname](d25)
    for fam, cols in FAM.items():
        ch = change_tab(a, b, cols).set_index(["country", "variable"])
        for k in ch.index[ch["sig"] != base_chg[fam]["sig"]]:
            flips.append({"scenario": sname, "type": "change 2022-2025", "item": f"{k[0]} {k[1]}",
                          "baseline_sig": bool(base_chg[fam].loc[k, "sig"]), "scenario_sig": bool(ch.loc[k, "sig"]),
                          "baseline_pts": round(base_chg[fam].loc[k, "change"], 1), "scenario_pts": round(ch.loc[k, "change"], 1)})
        ct = country_tests(b, cols).assign(sig=lambda t: t.p_holm < 0.05).set_index(["variable", "pair"])["sig"]
        for k in ct.index[ct != base_ct[fam]]:
            flips.append({"scenario": sname, "type": "country test 2025", "item": f"{k[0]} {k[1]}",
                          "baseline_sig": bool(base_ct[fam][k]), "scenario_sig": bool(ct[k])})
fl = pd.DataFrame(flips)
fl.to_csv("report/tables/q6_sensitivity_flips.csv", index=False)
print(fl.to_string(index=False) if len(fl) else "No significance flips in any scenario")

# %% [markdown]
# ## Decision-rule quantities and segments

# %%
rows = []
for sname, fn in SCEN.items():
    b = fn(d25)
    for c in COUNTRIES:
        g = b[b.country == c]
        cost = weighted_prop(g, "crit_cost")[0] * 100
        best_q = max(weighted_prop(g, v)[0] for v in ["crit_origin", "crit_safety", "crit_nutrition"]) * 100
        gap = (np.average(g["trusts_doctors"].dropna(), weights=g.loc[g["trusts_doctors"].notna(), "w"]) -
               np.average(g["trusts_food_industry"].dropna(), weights=g.loc[g["trusts_food_industry"].notna(), "w"])) * 100
        seg = g.groupby("segment").apply(lambda x: x["w"].sum() / g["w"].sum() * 100)
        rows.append({"scenario": sname, "country": c, "cost_pct": cost, "best_quality_pct": best_q, "cost_minus_quality": cost - best_q,
                     "doctors_minus_industry": gap, "largest_segment": seg.idxmax(), "price_taste_pct": seg["Price and taste"],
                     "health_first_pct": seg["Health-first"], "origin_value_pct": seg["Origin and value"]})
rule = pd.DataFrame(rows)
rule.round(1).to_csv("report/tables/q6_sensitivity_rules.csv", index=False)
print(rule.round(1).to_string(index=False))

# %%
# Re-clustering on the retained 2025 respondents and agreement with the baseline labels
crit7 = [f"crit_{c}" for c in ["ethics", "safety", "cost", "nutrition", "taste", "origin", "environment"]]
rows = []
for sname in ["B_no_lowcoop_long", "C_no_flags"]:
    b = SCEN[sname](d25).reset_index(drop=True)
    D = gower_matrix(b[crit7])
    lab, _ = kmedoids(D, 3, n_init=30, seed=7)
    # label-invariant agreement with baseline segment names
    rows.append({"scenario": sname, "n": len(b), "ARI_vs_baseline_segments": adjusted_rand_score(b["segment"], lab),
                 "silhouette": silhouette(D, lab)})
seg_tab = pd.DataFrame(rows)
seg_tab.round(3).to_csv("report/tables/q6_sensitivity_segments.csv", index=False)
print(seg_tab.round(3).to_string(index=False))
