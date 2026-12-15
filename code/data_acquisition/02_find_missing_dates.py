# List the dates without a value after the first pass. Reads the first-pass CSV; writes data/missing_dates.csv.
# Original file name: check_missing.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd

# =========================================================
# LOAD DATA
# =========================================================

file = "data/chirps_hamadan_amsterdam_1981_2025.csv"

df = pd.read_csv(file)

df["Date"] = pd.to_datetime(df["Date"])


# =========================================================
# BASIC INFORMATION
# =========================================================

print("=" * 60)
print("DATASET INFORMATION")
print("=" * 60)

print(f"Total rows: {len(df)}")
print(f"Start date: {df['Date'].min().date()}")
print(f"End date:   {df['Date'].max().date()}")

print()


# =========================================================
# MISSING VALUES
# =========================================================

print("=" * 60)
print("MISSING VALUES")
print("=" * 60)

print(df.isna().sum())

print()


# =========================================================
# MISSING DATES
# =========================================================

hamedan_missing = df[df["Hamedan_mm"].isna()].copy()
amsterdam_missing = df[df["Amsterdam_mm"].isna()].copy()

print("=" * 60)
print("MISSING DATES")
print("=" * 60)

print(f"Hamedan missing days: {len(hamedan_missing)}")
print(f"Amsterdam missing days: {len(amsterdam_missing)}")

print()


# =========================================================
# CHECK WHETHER MISSING DATES ARE THE SAME
# =========================================================

hamedan_dates = set(hamedan_missing["Date"])
amsterdam_dates = set(amsterdam_missing["Date"])

common_missing = hamedan_dates.intersection(amsterdam_dates)

hamedan_only = hamedan_dates - amsterdam_dates
amsterdam_only = amsterdam_dates - hamedan_dates

print("=" * 60)
print("COMPARISON OF MISSING DATES")
print("=" * 60)

print(f"Missing in BOTH cities: {len(common_missing)}")
print(f"Missing only in Hamedan: {len(hamedan_only)}")
print(f"Missing only in Amsterdam: {len(amsterdam_only)}")

print()


# =========================================================
# SHOW MISSING DATES
# =========================================================

print("=" * 60)
print("MISSING DATES")
print("=" * 60)

print(
    hamedan_missing[["Date", "Hamedan_mm", "Amsterdam_mm"]]
    .to_string(index=False)
)


# =========================================================
# SAVE MISSING DATA
# =========================================================

missing_df = df[
    df["Hamedan_mm"].isna() |
    df["Amsterdam_mm"].isna()
].copy()

missing_df.to_csv(
    "data/missing_dates.csv",
    index=False
)

print()
print("=" * 60)
print("DONE")
print("=" * 60)

print("Missing dates saved to:")
print("data/missing_dates.csv")