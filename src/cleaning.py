"""Cleaning of the EFSA Eurobarometer on Food Safety 2025 (France, Germany, Spain).

Every decision is documented in docs/data_quality_log.md.
Usage:  python src/cleaning.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw/efsa_2025.csv")
OUT = Path("data/processed/survey_clean.csv")

# B codes: Germany appears only as 101 (West) and 102 (East); code 10 is absent.
COUNTRY_MAP = {16: "France", 14: "Spain", 101: "Germany", 102: "Germany"}
CRITERIA = {1: "ethics", 2: "safety", 3: "cost", 4: "nutrition",
            5: "taste", 6: "origin", 7: "environment"}
TRUST = {1: "ngo", 2: "influencers", 3: "univ_scientists", 4: "industry_scientists",
         5: "retailers", 6: "eu_institutions", 7: "journalists", 8: "national_authorities",
         9: "food_industry", 10: "farmers", 11: "consumer_orgs", 12: "doctors"}
SOURCES = {2: "family_friends", 3: "social_media", 5: "newspapers", 7: "search_engine",
           9: "television", 12: "institutional_sites"}
LONG_INTERVIEW_MIN = 180     # assumed unit: minutes (to confirm in the documentation)


def load_raw(path: Path = RAW) -> pd.DataFrame:
    # The file is semicolon-separated with quoted headers.
    return pd.read_csv(path, sep=";", low_memory=False)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {"rows_raw": len(df), "duplicate_ids": int(df["Unique_ID"].duplicated().sum())}

    s = df[df["B"].isin(COUNTRY_MAP)].copy()
    s["country"] = s["B"].map(COUNTRY_MAP)
    s["de_area"] = s["B"].map({101: "West", 102: "East"})
    log["rows_by_country"] = s["country"].value_counts().to_dict()

    # Weights: weight_germany rebalances East/West; weight is used for FR and ES.
    s["w"] = np.where(s["country"] == "Germany", s["weight_germany"], s["weight"])
    log["missing_weight"] = int(s["w"].isna().sum())

    out = s[["Unique_ID", "country", "de_area", "w", "CAPI_CAVI", "dg023", "P4"]].copy()

    # Purchase criteria: 0/1 indicators. 'Other' (8) and 'Don't know' (9) kept aside.
    for k, name in CRITERIA.items():
        out[f"crit_{name}"] = s[f"QE1ab.{k}"]
    out["crit_dk_other"] = s[["QE1ab.8", "QE1ab.9"]].max(axis=1)

    # Trust: 1-4 scale, 5 = don't know -> NaN (kept as missing, not dropped).
    for k, name in TRUST.items():
        t = s[f"QE10_{k}"].replace(5, np.nan)
        out[f"trust_{name}"] = t
        out[f"trusts_{name}"] = (t <= 2).astype(float).where(t.notna())   # 1 = trusts

    # Concerns about food topics and information sources (0/1).
    for k in range(1, 16):
        out[f"concern_{k}"] = s[f"QE4ab.{k}"]
    for k, name in SOURCES.items():
        out[f"src_{name}"] = s[f"QE7ab.{k}"]

    # Health vs risk concern (QE6T): 1 = much more concerned about healthy diet ... 5 = risks; 6 = DK.
    out["health_vs_risk"] = s["QE6T"].replace(6, np.nan)

    # Interest in food safety: 1 yes / 0 no / NaN don't know.
    out["interest"] = s["QE13"].map({1: 1.0, 2: 0.0})

    # Profile.
    out["gender"] = s["D10"].map({1: "Man", 2: "Woman"})            # 3-4 -> NaN (n very small)
    out["age_group"] = s["D11R"]
    out["education"] = s["D8c"].replace({11: np.nan, 12: np.nan})
    out["bills_difficulty"] = s["D60"].replace(4, np.nan)           # 4 = refusal
    out["social_class"] = s["D63"].replace({6: np.nan, 7: np.nan, 8: np.nan, 9: np.nan})
    out["area_type"] = s["D25"].replace(4, np.nan)

    # Quality flags (nothing is deleted silently).
    out["flag_long_interview"] = (s["P4"] > LONG_INTERVIEW_MIN).astype(int)
    out["flag_low_cooperation"] = s["dg023"].isin([3, 4]).astype(int)
    out["flag_one_criterion_only"] = (s[[f"QE1ab.{k}" for k in range(1, 8)]].sum(axis=1) < 2).astype(int)

    log["flags"] = {c: int(out[c].sum()) for c in out.columns if c.startswith("flag_")}
    log["dk_share_trust_%"] = {k: round(out[f"trust_{k}"].isna().mean() * 100, 1) for k in TRUST.values()}
    log["dk_health_vs_risk_%"] = round(out["health_vs_risk"].isna().mean() * 100, 1)
    log["dk_interest_%"] = round(out["interest"].isna().mean() * 100, 1)
    log["rows_clean"] = len(out)
    return out.reset_index(drop=True), log


def weighted_prop(d: pd.DataFrame, col: str, w: str = "w", z: float = 1.96):
    """Weighted share of a 0/1 indicator with CI based on Kish effective sample size."""
    d = d[[col, w]].dropna()
    x, wt = d[col].to_numpy(), d[w].to_numpy()
    p = np.average(x, weights=wt)
    n_eff = wt.sum() ** 2 / (wt ** 2).sum()
    se = np.sqrt(p * (1 - p) / n_eff)
    return p, max(0.0, p - z * se), min(1.0, p + z * se), n_eff


if __name__ == "__main__":
    clean_df, info = clean(load_raw())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(OUT, index=False)
    for k, v in info.items():
        print(k, ":", v)
