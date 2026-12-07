"""Segmentation helpers: Gower distance, clustering, stability."""
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score, silhouette_score


def gower_matrix(X: pd.DataFrame, ranges: dict | None = None) -> np.ndarray:
    """Gower distance for numeric/binary columns, ignoring missing pairs (NaN)."""
    A = X.to_numpy(float)
    n, p = A.shape
    rng = np.array([(ranges or {}).get(c, np.nanmax(A[:, j]) - np.nanmin(A[:, j]))
                    for j, c in enumerate(X.columns)], float)
    rng[rng == 0] = 1.0
    num = np.zeros((n, n))
    den = np.zeros((n, n))
    for j in range(p):
        col = A[:, j]
        ok = ~np.isnan(col)
        v = np.where(ok, col, 0.0)
        d = np.abs(v[:, None] - v[None, :]) / rng[j]
        m = ok[:, None] & ok[None, :]
        num += np.where(m, d, 0.0)
        den += m
    den[den == 0] = 1.0
    D = num / den
    np.fill_diagonal(D, 0.0)
    return D


def cluster(D: np.ndarray, k: int, method: str = "average") -> np.ndarray:
    Z = linkage(squareform(D, checks=False), method=method)
    return fcluster(Z, k, criterion="maxclust")


def stability(D, labels, k, method="average", n_rep=30, frac=0.8, seed=42):
    """Mean Adjusted Rand Index between the full solution and solutions on random subsamples."""
    rng = np.random.default_rng(seed)
    n = D.shape[0]
    scores = []
    for _ in range(n_rep):
        idx = np.sort(rng.choice(n, int(frac * n), replace=False))
        sub = cluster(D[np.ix_(idx, idx)], k, method)
        scores.append(adjusted_rand_score(labels[idx], sub))
    return float(np.mean(scores)), float(np.std(scores))


def silhouette(D, labels):
    return float(silhouette_score(D, labels, metric="precomputed"))


def kmedoids(D: np.ndarray, k: int, n_init: int = 10, max_iter: int = 100, seed: int = 42):
    """Alternating k-medoids (Voronoi iteration) on a precomputed distance matrix."""
    rng = np.random.default_rng(seed)
    n = D.shape[0]
    best_cost, best_lab, best_med = np.inf, None, None
    for _ in range(n_init):
        med = rng.choice(n, k, replace=False)
        for _ in range(max_iter):
            lab = np.argmin(D[:, med], axis=1)
            new = med.copy()
            for c in range(k):
                idx = np.where(lab == c)[0]
                if len(idx):
                    new[c] = idx[np.argmin(D[np.ix_(idx, idx)].sum(axis=1))]
            if np.array_equal(new, med):
                break
            med = new
        lab = np.argmin(D[:, med], axis=1)
        cost = D[np.arange(n), med[lab]].sum()
        if cost < best_cost:
            best_cost, best_lab, best_med = cost, lab, med.copy()
    return best_lab + 1, best_med


def stability_kmedoids(D, labels, k, n_rep=20, frac=0.8, seed=42):
    rng = np.random.default_rng(seed)
    n = D.shape[0]
    out = []
    for r in range(n_rep):
        idx = np.sort(rng.choice(n, int(frac * n), replace=False))
        sub, _ = kmedoids(D[np.ix_(idx, idx)], k, n_init=3, seed=int(rng.integers(1e9)))
        out.append(adjusted_rand_score(labels[idx], sub))
    return float(np.mean(out)), float(np.std(out))


def assign_to_medoids(X_new: pd.DataFrame, medoid_rows: pd.DataFrame) -> np.ndarray:
    """Assign new respondents to the nearest medoid (mean absolute difference, Gower on 0/1 variables)."""
    A = X_new.to_numpy(float)
    M = medoid_rows.to_numpy(float)
    d = np.stack([np.nanmean(np.abs(A - m), axis=1) for m in M], axis=1)
    return np.argmin(d, axis=1)
