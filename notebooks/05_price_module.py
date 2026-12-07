# %% [markdown]
# # 05 - Van Westendorp Price Sensitivity Meter (SIMULATED DATA)
# The EFSA survey contains no price questions. This module shows the method on a **synthetic**
# panel (600 respondents per country, illustrative parameters below). The numbers are NOT
# findings about real consumers or about any real product.
#
# Four questions per respondent: too cheap (quality doubts), cheap (good value), getting
# expensive (still considered), too expensive (would not buy).
# Points: PMC = marginal cheapness (too cheap x not cheap), OPP = optimal price (too cheap x
# too expensive), IPP = indifference price (cheap x expensive), PME = marginal expensiveness
# (too expensive x not expensive). Acceptable range = PMC to PME.

# %%
import sys
sys.path.insert(0, "src")
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from van_westendorp import simulate_panel, clean, price_points, bootstrap

Path("report/figures").mkdir(parents=True, exist_ok=True)
Path("report/tables").mkdir(parents=True, exist_ok=True)

# Documented simulation parameters (EUR, chilled ready meal, illustrative only)
PARAMS = {"France": 4.2, "Germany": 3.8, "Spain": 3.5}   # median reference price
N = 600

# %%
rows, panels = [], {}
for i, (country, med) in enumerate(PARAMS.items()):
    raw = simulate_panel(n=N, median_ref=med, seed=100 + i)
    d, share_removed = clean(raw)
    pts, grid, c = price_points(d)
    lo, hi = bootstrap(d, n_boot=500)
    panels[country] = (grid, c, pts)
    rows.append({"country": country, "n_raw": N, "n_clean": len(d),
                 "removed_inconsistent_%": round(100 * share_removed, 1),
                 **{f"{k}": round(v, 2) for k, v in pts.items()},
                 **{f"{k}_ci": f"[{lo[k]:.2f}, {hi[k]:.2f}]" for k in pts}})
res = pd.DataFrame(rows)
res.to_csv("report/tables/q_price_van_westendorp_SIMULATED.csv", index=False)
print(res.T)

# %%
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
style = {"too_cheap": ("#2b6cb0", "--"), "cheap": ("#2f855a", "-"),
         "expensive": ("#dd6b20", "-"), "too_expensive": ("#c53030", "--")}
for ax, (country, (grid, c, pts)) in zip(axes, panels.items()):
    for k, (col, ls) in style.items():
        ax.plot(grid, 100 * c[k], color=col, ls=ls, label=k.replace("_", " "))
    ax.axvspan(pts["PMC"], pts["PME"], color="grey", alpha=0.12)
    ax.axvline(pts["OPP"], color="black", lw=1)
    ax.set_title(f"{country} (SIMULATED)")
    ax.set_xlabel("Price (EUR)")
axes[0].set_ylabel("% of respondents")
axes[0].legend(fontsize=8)
plt.tight_layout()
plt.savefig("report/figures/price_van_westendorp_SIMULATED.png", dpi=150)

# %% [markdown]
# ## Limits to state in the report
# - Synthetic data: the exercise validates the implementation (curves, intersections,
#   bootstrap), not any market conclusion.
# - Van Westendorp is declarative and ignores competitors and in-store reference prices;
#   complement it with Gabor-Granger or conjoint on real data.
# - Definitions of "not cheap" and "not expensive" vary between textbooks; the ones used here
#   are in `src/van_westendorp.py`.
