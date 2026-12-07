"""Cleaning of the EFSA Eurobarometer on Food Safety 2022 (EB 97.2), harmonised with the 2025 output.

Same columns as src/cleaning.py so that the two waves can be stacked. Differences handled here:
  * file separator is "~" (2025: ";"), variables are prefixed QC (2025: QE), interest is QC14 (2025: QE13);
  * Germany is coded 41 (West) and 42 (East) (2025: 101 and 102);
  * `weight` already rebalances East/West in 2022 (East = 19.6 % of German weight);
  * QC6T is stored as six 0/1 columns (2025: one 1-6 variable);
  * D63 codes 7 and 8 are swapped between waves (all of 6-9 are set to missing here).
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/raw/efsa_2022.csv")
OUT = Path("data/processed/survey_clean_2022.csv")

COUNTRY_MAP = {16: "France", 14: "Spain", 41: "Germany", 42: "Germany"}
CRITERIA = {1: "ethics", 2: "safety", 3: "cost", 4: "nutrition", 5: "taste", 6: "origin", 7: "environment"}
TRUST = {1: "ngo", 2: "influencers", 3: "univ_scientists", 4: "industry_scientists", 5: "retailers",
         6: "eu_institutions", 7: "journalists", 8: "national_authorities", 9: "food_industry",
         10: "farmers", 11: "consumer_orgs", 12: "doctors"}
SOURCES = {2: "family_friends", 3: "social_media", 5: "newspapers", 7: "search_engine",
           9: "television", 12: "institutional_sites"}
LONG_INTERVIEW_MIN = 180   # same threshold and assumed unit (minutes) as in 2025


def load_raw(path: Path = RAW) -> pd.DataFrame:
    return pd.read_csv(path, sep="~", low_memory=False)


def clean(df: pd.DataFrame):
    log = {"rows_raw": len(df), "duplicate_ids": int(df["Unique_ID"].duplicated().sum())}
    s = df[df["B"].isin(COUNTRY_MAP)].copy()
    s["country"] = s["B"].map(COUNTRY_MAP)
    s["de_area"] = s["B"].map({41: "West", 42: "East"})
    log["rows_by_country"] = s["country"].value_counts().to_dict()
    s["w"] = s["weight"]
    log["missing_weight"] = int(s["w"].isna().sum())

    out = s[["Unique_ID", "country", "de_area", "w", "CAPI_CAWI", "DG023", "LOIXMINUTESXTIMER"]].copy()
    out = out.rename(columns={"CAPI_CAWI": "mode", "DG023": "dg023", "LOIXMINUTESXTIMER": "P4"})
    for k, name in CRITERIA.items():
        out[f"crit_{name}"] = s[f"QC1T.{k}"]
    out["crit_dk_other"] = s[["QC1T.8", "QC1T.9"]].max(axis=1)
    for k, name in TRUST.items():
        t = s[f"QC10_{k}"].replace(5, np.nan)
        out[f"trust_{name}"] = t
        out[f"trusts_{name}"] = (t <= 2).astype(float).where(t.notna())
    for k in range(1, 16):
        out[f"concern_{k}"] = s[f"QC4T.{k}"]
    for k, name in SOURCES.items():
        out[f"src_{name}"] = s[f"QC7T.{k}"]

    # QC6T: six 0/1 columns -> one 1-6 variable (6 = don't know)
    q6 = s[[f"QC6T.{k}" for k in range(1, 7)]].to_numpy()
    one = (q6.sum(axis=1) == 1)
    log["qc6t_rows_not_exactly_one"] = int((~one).sum())
    hvr = np.where(one, q6.argmax(axis=1) + 1, np.nan)
    out["health_vs_risk"] = pd.Series(hvr, index=s.index).replace(6, np.nan)
    out["interest"] = s["QC14"].map({1: 1.0, 2: 0.0})

    out["gender"] = s["D10"].map({1: "Man", 2: "Woman"})
    out["age_group"] = s["D11R"].replace(7, np.nan).clip(upper=6)      # 6 = 65+ in both waves
    out["bills_difficulty"] = s["D60"].replace(4, np.nan)
    out["social_class"] = s["D63"].replace({6: np.nan, 7: np.nan, 8: np.nan, 9: np.nan})
    out["area_type"] = s["D25"].replace(4, np.nan)

    out["flag_long_interview"] = (out["P4"] > LONG_INTERVIEW_MIN).astype(int)
    out["flag_low_cooperation"] = out["dg023"].isin([3, 4]).astype(int)
    out["flag_one_criterion_only"] = (s[[f"QC1T.{k}" for k in range(1, 8)]].sum(axis=1) < 2).astype(int)
    log["flags"] = {c: int(out[c].sum()) for c in out.columns if c.startswith("flag_")}
    log["dk_health_vs_risk_%"] = round(out["health_vs_risk"].isna().mean() * 100, 1)
    log["rows_clean"] = len(out)
    return out.reset_index(drop=True), log


if __name__ == "__main__":
    d, info = clean(load_raw())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT, index=False)
    for k, v in info.items():
        print(k, ":", v)
