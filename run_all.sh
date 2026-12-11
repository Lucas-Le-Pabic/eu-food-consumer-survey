#!/usr/bin/env bash
# Rebuilds every result from the raw files. Run from the repository root.
# Needs data/raw/efsa_2025.csv and data/raw/efsa_2022.csv (see README, "Data").
set -euo pipefail
export PYTHONPATH=src
python src/cleaning.py
python src/cleaning_2022.py
python notebooks/03_analysis.py
python notebooks/04_segmentation.py
python notebooks/03b_concerns.py       # needs the segments from 04
python notebooks/05_price_module.py    # simulated data
python notebooks/06_trends_2022_2025.py
python src/make_figures.py   # final charts, drawn from the result tables
python src/export_powerbi.py           # needs q5 tables from 06
python notebooks/07_sensitivity.py     # needs the star schema from export_powerbi
python notebooks/08_test_plan.py        # sample sizes (assumed baseline)
python src/build_excel.py
python report/build_report.py
