# Audit: counts, overlaps and duplicates across the main file and the recovery files.
# Original file name: final_data_audit.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd


# ============================================================
# FILES
# ============================================================

MAIN_FILE = "data/chirps_hamadan_amsterdam_1981_2025.csv"

RECOVERED_1 = "data/recovered_missing_values.csv"
RECOVERED_2 = "data/recovered_remaining_values.csv"
RECOVERED_3 = "data/recovered_final_retry.csv"

MISSING_FILE = "data/missing_dates.csv"


# ============================================================
# LOAD FILES
# ============================================================

main = pd.read_csv(MAIN_FILE)
rec1 = pd.read_csv(RECOVERED_1)
rec2 = pd.read_csv(RECOVERED_2)
rec3 = pd.read_csv(RECOVERED_3)
missing = pd.read_csv(MISSING_FILE)


# ============================================================
# DATE FORMAT
# ============================================================

for df in [main, rec1, rec2, rec3, missing]:
    df["Date"] = pd.to_datetime(df["Date"])


# ============================================================
# BASIC INFORMATION
# ============================================================

print("=" * 70)
print("FINAL DATA AUDIT")
print("=" * 70)

print()

print("MAIN DATASET")
print("-" * 70)

print(f"Rows: {len(main)}")
print(f"Unique dates: {main['Date'].nunique()}")
print(f"Date range: {main['Date'].min().date()} -> {main['Date'].max().date()}")

print()

print("MISSING VALUES IN MAIN DATASET")
print("-" * 70)

print(main[["Hamedan_mm", "Amsterdam_mm"]].isna().sum())

print()

# ============================================================
# RECOVERY FILES
# ============================================================

print("RECOVERY FILES")
print("-" * 70)

print(f"recovered_missing_values.csv : {len(rec1)} rows")
print(f"recovered_remaining_values.csv: {len(rec2)} rows")
print(f"recovered_final_retry.csv    : {len(rec3)} rows")

print()

# ============================================================
# UNIQUE DATES
# ============================================================

dates_main = set(main["Date"])
dates_rec1 = set(rec1["Date"])
dates_rec2 = set(rec2["Date"])
dates_rec3 = set(rec3["Date"])
dates_missing = set(missing["Date"])


print("UNIQUE DATE COUNTS")
print("-" * 70)

print(f"Main dataset:       {len(dates_main)}")
print(f"Recovery 1:         {len(dates_rec1)}")
print(f"Recovery 2:         {len(dates_rec2)}")
print(f"Recovery 3:         {len(dates_rec3)}")
print(f"Original missing:   {len(dates_missing)}")

print()

# ============================================================
# OVERLAPS
# ============================================================

print("OVERLAP CHECK")
print("-" * 70)

print(
    "Main ∩ Recovery 1:",
    len(dates_main & dates_rec1)
)

print(
    "Main ∩ Recovery 2:",
    len(dates_main & dates_rec2)
)

print(
    "Main ∩ Recovery 3:",
    len(dates_main & dates_rec3)
)

print(
    "Recovery 1 ∩ Recovery 2:",
    len(dates_rec1 & dates_rec2)
)

print(
    "Recovery 1 ∩ Recovery 3:",
    len(dates_rec1 & dates_rec3)
)

print(
    "Recovery 2 ∩ Recovery 3:",
    len(dates_rec2 & dates_rec3)
)

print()

# ============================================================
# RECOVERED DATES
# ============================================================

all_recovered = (
    dates_rec1
    | dates_rec2
    | dates_rec3
)

print("RECOVERY ACCOUNTING")
print("-" * 70)

print(
    f"Original missing dates: {len(dates_missing)}"
)

print(
    f"Unique recovered dates: {len(all_recovered)}"
)

still_missing = dates_missing - all_recovered

print(
    f"Still missing dates:    {len(still_missing)}"
)

print()

if still_missing:

    print("DATES STILL MISSING")
    print("-" * 70)

    for date in sorted(still_missing):
        print(date.strftime("%Y-%m-%d"))

else:

    print("ALL ORIGINAL MISSING DATES HAVE BEEN RECOVERED.")

print()

# ============================================================
# CHECK RECOVERED DATES AGAINST ORIGINAL MISSING DATES
# ============================================================

unexpected_1 = dates_rec1 - dates_missing
unexpected_2 = dates_rec2 - dates_missing
unexpected_3 = dates_rec3 - dates_missing

print("UNEXPECTED RECOVERY DATES")
print("-" * 70)

print(f"Recovery 1 outside missing list: {len(unexpected_1)}")
print(f"Recovery 2 outside missing list: {len(unexpected_2)}")
print(f"Recovery 3 outside missing list: {len(unexpected_3)}")

print()

# ============================================================
# CHECK DUPLICATES
# ============================================================

print("DUPLICATE DATES")
print("-" * 70)

print(
    "Main duplicates:",
    main["Date"].duplicated().sum()
)

print(
    "Recovery 1 duplicates:",
    rec1["Date"].duplicated().sum()
)

print(
    "Recovery 2 duplicates:",
    rec2["Date"].duplicated().sum()
)

print(
    "Recovery 3 duplicates:",
    rec3["Date"].duplicated().sum()
)

print()

# ============================================================
# EXPECTED FULL DATASET
# ============================================================

expected_start = pd.Timestamp("1981-01-01")
expected_end = pd.Timestamp("2025-12-31")

expected_dates = pd.date_range(
    expected_start,
    expected_end,
    freq="D"
)

print("EXPECTED DATE RANGE")
print("-" * 70)

print(f"Expected rows: {len(expected_dates)}")
print(f"Actual main rows: {len(main)}")

missing_from_main = set(expected_dates) - dates_main

print(
    f"Dates absent from main dataset: "
    f"{len(missing_from_main)}"
)

print()

print("=" * 70)
print("AUDIT COMPLETED")
print("=" * 70)