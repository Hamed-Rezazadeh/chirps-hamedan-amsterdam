# Merge the first-pass file with the recovery files into the final dataset. Writes data/chirps_hamadan_amsterdam_1981_2025_final.csv.
# Original file name: build_final_dataset-final.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd


# ============================================================
# FILES
# ============================================================

MAIN_FILE = "data/chirps_hamadan_amsterdam_1981_2025.csv"

RECOVERY_FILES = [
    "data/recovered_missing_values.csv",
    "data/recovered_remaining_values.csv",
    "data/recovered_final_retry.csv",
    "data/recovered_2021_04_15.csv",
]

OUTPUT_FILE = (
    "data/chirps_hamadan_amsterdam_1981_2025_final.csv"
)


# ============================================================
# LOAD MAIN DATASET
# ============================================================

main = pd.read_csv(MAIN_FILE)

main["Date"] = pd.to_datetime(main["Date"])


# ============================================================
# LOAD RECOVERY DATA
# ============================================================

recovery_frames = []

for file in RECOVERY_FILES:

    df = pd.read_csv(file)

    df["Date"] = pd.to_datetime(df["Date"])

    # Keep only successful recovery rows
    if "Status" in df.columns:
        df = df[df["Status"] == "OK"].copy()

    recovery_frames.append(df)


recovery = pd.concat(
    recovery_frames,
    ignore_index=True
)


# ============================================================
# REMOVE DUPLICATE RECOVERY DATES
# ============================================================

recovery = recovery.drop_duplicates(
    subset="Date",
    keep="last"
)


# ============================================================
# CHECK RECOVERY COUNT
# ============================================================

print("=" * 70)
print("BUILDING FINAL DATASET")
print("=" * 70)

print()

print(
    f"Unique recovered dates: {len(recovery)}"
)

print()


# ============================================================
# MERGE
# ============================================================

main_indexed = main.set_index("Date")

recovery_indexed = recovery.set_index("Date")


# Only replace missing values
main_indexed["Hamedan_mm"] = (
    main_indexed["Hamedan_mm"]
    .fillna(recovery_indexed["Hamedan_mm"])
)

main_indexed["Amsterdam_mm"] = (
    main_indexed["Amsterdam_mm"]
    .fillna(recovery_indexed["Amsterdam_mm"])
)


# ============================================================
# SORT
# ============================================================

final = (
    main_indexed
    .reset_index()
    .sort_values("Date")
    .reset_index(drop=True)
)


# ============================================================
# SAVE
# ============================================================

final.to_csv(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# FINAL QC
# ============================================================

print("FINAL DATASET")
print("-" * 70)

print(f"Rows: {len(final)}")
print(f"Unique dates: {final['Date'].nunique()}")

print(
    f"Date range: "
    f"{final['Date'].min().date()} -> "
    f"{final['Date'].max().date()}"
)

print()

print("Missing values:")
print(
    final[
        ["Hamedan_mm", "Amsterdam_mm"]
    ].isna().sum()
)

print()

missing_dates = final[
    final["Hamedan_mm"].isna()
    | final["Amsterdam_mm"].isna()
]["Date"]

print("Remaining missing dates:")

for date in missing_dates:
    print(date.strftime("%Y-%m-%d"))

print()

print("Duplicate dates:")
print(
    final["Date"].duplicated().sum()
)

print()

print("Negative rainfall values:")

print(
    "Hamedan:",
    (final["Hamedan_mm"] < 0).sum()
)

print(
    "Amsterdam:",
    (final["Amsterdam_mm"] < 0).sum()
)

print()

print("=" * 70)
print("FINAL DATASET CREATED")
print("=" * 70)

print(f"Output: {OUTPUT_FILE}")