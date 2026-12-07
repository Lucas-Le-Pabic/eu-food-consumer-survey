# %% [markdown]
# # 08 - Sample sizes for the proposed message tests
# The survey has no purchase-intent baseline, so the baseline below is an ASSUMPTION to be replaced
# by the client's own figure. Two-sided test of two proportions, alpha = 0.05, power = 0.80.
# With k variants compared against one control, alpha is split (Bonferroni) across the k comparisons.

# %%
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm

Path("report/tables").mkdir(parents=True, exist_ok=True)

def n_per_arm(p1, delta, alpha=0.05, power=0.80, comparisons=1):
    p2 = p1 + delta
    pbar = (p1 + p2) / 2
    za = norm.ppf(1 - alpha / (2 * comparisons))
    zb = norm.ppf(power)
    n = ((za * np.sqrt(2 * pbar * (1 - pbar)) + zb * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / delta ** 2
    return int(np.ceil(n))

rows = []
for baseline in [0.20, 0.30, 0.40]:
    for delta in [0.03, 0.05, 0.07]:
        for arms in [2, 3]:
            n = n_per_arm(baseline, delta, comparisons=arms - 1)
            rows.append({"baseline_intent": baseline, "min_detectable_gain_pts": int(delta * 100), "arms": arms,
                         "n_per_arm": n, "n_total": n * arms})
t = pd.DataFrame(rows)
t.to_csv("report/tables/q7_test_sample_sizes.csv", index=False)
print(t.pivot_table(index=["baseline_intent", "min_detectable_gain_pts"], columns="arms", values="n_per_arm"))

# %% [markdown]
# ## Panel to recruit when the test targets one segment
# If a segment represents a share s of the target population (from the survey), the panel to
# screen is n_total / s. Segment shares below come from `report/tables/q4_segment_size_by_country.csv`.

# %%
seg = pd.read_csv("report/tables/q4_segment_size_by_country.csv")
seg["segment"] = seg["variable"].str.replace("seg_", "")
base = t[(t.baseline_intent == 0.30) & (t.min_detectable_gain_pts == 5)].set_index("arms")["n_total"]
rows = []
for _, r in seg.iterrows():
    for arms in [2, 3]:
        rows.append({"country": r["country"], "segment": r["segment"], "segment_share_pct": round(r["pct"], 1), "arms": arms,
                     "n_total_needed": int(base[arms]), "panel_to_screen": int(np.ceil(base[arms] / (r["pct"] / 100)))})
p = pd.DataFrame(rows)
p.to_csv("report/tables/q7_test_panel_by_segment.csv", index=False)
print(p[p.arms == 2].to_string(index=False))
