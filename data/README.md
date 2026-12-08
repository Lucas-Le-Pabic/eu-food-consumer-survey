# Data folder

This folder is intentionally almost empty. The raw survey files are **not stored in the repository**; they are downloaded from their official source, and the processed files are rebuilt by the scripts.

| Folder | Content | In Git? |
|---|---|---|
| `data/raw/` | The two original survey files (see below) | No (listed in `.gitignore`) |
| `data/processed/` | Cleaned respondent-level files created by `src/cleaning.py` and `src/cleaning_2022.py` | No (rebuilt on demand) |

## Files to download into `data/raw/`

| Wave | Source | Save as | Separator |
|---|---|---|---|
| 2025 | [EFSA Eurobarometer on Food Safety 2025, Zenodo](https://zenodo.org/records/17130600) (CC BY 4.0, DOI 10.5281/zenodo.17130600): the file named `..._CSV_v2_data.csv` | `data/raw/efsa_2025.csv` | `;` |
| 2022 | [EFSA Eurobarometer on Food Safety 2022, Zenodo](https://zenodo.org/records/7112932): the file named `eb972_food_safety_v3.csv` | `data/raw/efsa_2022.csv` | `~` |

The scripts read the separators above. The variable documentation (datamaps) of each wave is on the same Zenodo pages; the variables used and how they are recoded are in [`docs/codebook_notes.md`](../docs/codebook_notes.md), and the comparison of the two questionnaires in [`docs/crosswalk_2022_2025.csv`](../docs/crosswalk_2022_2025.csv).

## Why the raw data is not committed

- The original files belong to EFSA and are available at a stable public address, so the repository links to them instead of copying them.
- Keeping them out of Git avoids large files and keeps the repository readable.
- Running `bash run_all.sh` after downloading the two files recreates every table, figure and report.
