"""Weighted descriptive statistics and tests for the EFSA food survey project."""
import numpy as np
import pandas as pd
from scipy import stats

from cleaning import weighted_prop

COUNTRIES = ["France", "Germany", "Spain"]


def prop_table(df, cols, by="country"):
    """Weighted share (%) with 95% CI and effective n, for each indicator and group."""
    rows = []
    for g, d in df.groupby(by):
        for c in cols:
            p, lo, hi, n = weighted_prop(d, c)
            rows.append({by: g, "variable": c, "pct": 100 * p, "ci_low": 100 * lo,
                         "ci_high": 100 * hi, "n_eff": n})
    return pd.DataFrame(rows)


def holm(pvals):
    """Holm-Bonferroni adjusted p-values."""
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def two_group_test(a, b, col):
    """z-test on weighted proportions using Kish effective sample sizes."""
    pa, _, _, na = weighted_prop(a, col)
    pb, _, _, nb = weighted_prop(b, col)
    se = np.sqrt(pa * (1 - pa) / na + pb * (1 - pb) / nb)
    z = (pa - pb) / se
    return 100 * (pa - pb), z, 2 * (1 - stats.norm.cdf(abs(z)))


def country_tests(df, cols):
    """Pairwise country comparisons for each indicator, Holm-adjusted across all tests."""
    rows = []
    for c in cols:
        for i, a in enumerate(COUNTRIES):
            for b in COUNTRIES[i + 1:]:
                diff, z, p = two_group_test(df[df.country == a], df[df.country == b], c)
                rows.append({"variable": c, "pair": f"{a} - {b}", "diff_pts": diff, "z": z, "p_raw": p})
    out = pd.DataFrame(rows)
    out["p_holm"] = holm(out["p_raw"])
    return out


def paired_boot_diff(d, col_a, col_b, n_boot=1000, seed=42):
    """Weighted mean(col_a) - mean(col_b) on the same respondents, with bootstrap 95% CI (pts)."""
    d = d[[col_a, col_b, "w"]].dropna()
    x, y, w = d[col_a].to_numpy(), d[col_b].to_numpy(), d["w"].to_numpy()
    est = np.average(x - y, weights=w)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    boots = np.array([np.average((x - y)[i], weights=w[i]) for i in idx])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return 100 * est, 100 * lo, 100 * hi
