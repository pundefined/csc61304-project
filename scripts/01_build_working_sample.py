# Step 1: build the working sample from the raw OpenPowerlifting CSV.
# Filtering ONLY (no subsampling). No cleaning here, so that the data quality
# assessment (B2) and preparation (B3) in the notebook are done on visibly messy data.
# Decisions behind each setting are logged in DECISIONS.md.
#
# Run:  python scripts/01_build_working_sample.py

from pathlib import Path

import numpy as np
import pandas as pd

# Settings (DECISIONS.md D-003 to D-008, D-020)
START_YEAR = 2026   # D-020: single-year window (2026 to 22 Nov), supersedes 2015
RANDOM_STATE = 42   # only used for the lifter_id shuffle now, there is no row sampling
CHUNK_SIZE = 500_000

project_dir = Path(__file__).resolve().parent.parent
raw_path = next((project_dir / "data_raw" / "extracted").glob("*/openpowerlifting-*.csv"))
out_dir = project_dir / "data_work"
out_path = out_dir / "working_sample.csv"

if out_path.exists():
    raise SystemExit(f"{out_path} already exists - move or delete it first, not overwriting.")

# Columns kept. Fourth attempts (99% empty) and Event/MeetState/MeetTown/State are not needed.
# Leakage columns (Best3DeadliftKg, TotalKg, Place, Dots, Wilks, Glossbrenner, Goodlift) are
# deliberately KEPT here so the notebook can show them being dropped and explain why.
use_cols = [
    "Name", "Sex", "Event", "Equipment", "Age", "AgeClass", "Division",
    "BodyweightKg", "WeightClassKg",
    "Squat1Kg", "Squat2Kg", "Squat3Kg", "Best3SquatKg",
    "Bench1Kg", "Bench2Kg", "Bench3Kg", "Best3BenchKg",
    "Deadlift1Kg", "Deadlift2Kg", "Deadlift3Kg", "Best3DeadliftKg",
    "TotalKg", "Place", "Dots", "Wilks", "Glossbrenner", "Goodlift",
    "Tested", "Country", "Federation", "ParentFederation",
    "Date", "MeetCountry", "MeetName", "Sanctioned",
]

# 1. Read in chunks and filter early (the raw file is ~830 MB)
kept = []
n_raw = 0
for chunk in pd.read_csv(raw_path, usecols=use_cols, chunksize=CHUNK_SIZE, low_memory=False):
    n_raw += len(chunk)
    chunk = chunk[chunk["Event"] == "SBD"]                                   # full-power meets only
    chunk = chunk.dropna(subset=["Deadlift1Kg", "Deadlift2Kg", "Deadlift3Kg"])  # all 3 deadlift attempts recorded
    chunk = chunk[chunk["Date"].str[:4].astype(int) >= START_YEAR]           # recent window
    kept.append(chunk)

df = pd.concat(kept, ignore_index=True)
print("Raw rows read:", n_raw)
print(f"After SBD + 3 deadlift attempts + year >= {START_YEAR}:", len(df))

# 2. Pseudonymise lifters: replace Name with a random integer ID (kept only so we can split by lifter)
codes, uniques = pd.factorize(df["Name"])
rng = np.random.default_rng(RANDOM_STATE)
df["lifter_id"] = rng.permutation(len(uniques))[codes]
df = df.drop(columns=["Name"])
print("Distinct lifters in filtered data:", df["lifter_id"].nunique())

# 3. No subsampling (D-006 revised): keep every row in the window, just sort by date
df = df.sort_values("Date").reset_index(drop=True)

# 4. Save
out_dir.mkdir(exist_ok=True)
df.to_csv(out_path, index=False)
print("Saved", len(df), "rows x", df.shape[1], "columns to", out_path)
print("Date range:", df["Date"].min(), "to", df["Date"].max())
print("Share of third deadlifts failed (sign < 0):", round((df["Deadlift3Kg"] < 0).mean(), 4))
