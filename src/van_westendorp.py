"""Van Westendorp Price Sensitivity Meter: simulation, cleaning, curves, intersections, bootstrap.

All data produced by `simulate_panel` is SYNTHETIC. The parameters are illustrative and are
documented so that the method, not the numbers, is the deliverable.
"""
import numpy as np
import pandas as pd

QUESTIONS = ["too_cheap", "cheap", "expensive", "too_expensive"]


def simulate_panel(n=600, median_ref=4.0, sigma_ref=0.25, spread=0.08, share_inconsistent=0.05, seed=42):
    """Synthetic respondents: each has a reference price; the four thresholds are multiples of it."""
    rng = np.random.default_rng(seed)
    ref = np.exp(np.log(median_ref) + sigma_ref * rng.standard_normal(n))
    mult = {"too_cheap": 0.45, "cheap": 0.75, "expensive": 1.25, "too_expensive": 1.60}
    d = pd.DataFrame({q: np.round(ref * m * np.exp(spread * rng.standard_normal(n)), 2)
                      for q, m in mult.items()})
    # Inject realistic inconsistencies: two thresholds swapped for a few respondents.
    bad = rng.choice(n, int(share_inconsistent * n), replace=False)
    d.loc[bad, ["cheap", "expensive"]] = d.loc[bad, ["expensive", "cheap"]].to_numpy()
    return d


def clean(d):
    """Keep respondents whose answers are ordered: too_cheap < cheap < expensive < too_expensive."""
    ok = (d["too_cheap"] < d["cheap"]) & (d["cheap"] < d["expensive"]) & (d["expensive"] < d["too_expensive"])
    return d[ok].reset_index(drop=True), 1 - ok.mean()


def curves(d, grid):
    """Cumulative curves (share of respondents) on a price grid."""
    tc = np.array([(d["too_cheap"] >= p).mean() for p in grid])          # descending
    ch = np.array([(d["cheap"] >= p).mean() for p in grid])              # descending
    ex = np.array([(d["expensive"] <= p).mean() for p in grid])          # ascending
    te = np.array([(d["too_expensive"] <= p).mean() for p in grid])      # ascending
    return {"too_cheap": tc, "not_cheap": 1 - ch, "cheap": ch, "expensive": ex,
            "not_expensive": 1 - ex, "too_expensive": te}


def _cross(grid, a, b):
    """First price where curve a crosses curve b (linear interpolation)."""
    diff = a - b
    idx = np.where(np.diff(np.sign(diff)) != 0)[0]
    if len(idx) == 0:
        return np.nan
    i = idx[0]
    x0, x1, y0, y1 = grid[i], grid[i + 1], diff[i], diff[i + 1]
    return x0 - y0 * (x1 - x0) / (y1 - y0) if y1 != y0 else x0


def price_points(d, step=0.01):
    grid = np.arange(d["too_cheap"].min() * 0.8, d["too_expensive"].max() * 1.1, step)
    c = curves(d, grid)
    return {"PMC": _cross(grid, c["too_cheap"], c["not_cheap"]),
            "OPP": _cross(grid, c["too_cheap"], c["too_expensive"]),
            "IPP": _cross(grid, c["cheap"], c["expensive"]),
            "PME": _cross(grid, c["too_expensive"], c["not_expensive"])}, grid, c


def bootstrap(d, n_boot=1000, seed=42):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_boot):
        s = d.iloc[rng.integers(0, len(d), len(d))]
        out.append(price_points(s, step=0.02)[0])
    b = pd.DataFrame(out)
    return b.quantile(0.025), b.quantile(0.975)
