# Audit: which of the originally missing dates were recovered, and which are still missing.
# Original file name: final_recovery_audit.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd


# ============================================================
# FILES
# ============================================================

MAIN_FILE = "data/chirps_hamadan_amsterdam_1981_2025.csv"

RECOVERY_1 = "data/recovered_missing_values.csv"
RECOVERY_2 = "data/recovered_remaining_values.csv"
RECOVERY_3 = "data/recovered_final_retry.csv"
RECOVERY_4 = "data/recovered_2021_04_15.csv"

MISSING_FILE = "data/missing_dates.csv"


# ============================================================
# LOAD
# ============================================================

main = pd.read_csv(MAIN_FILE)
rec1 = pd.read_csv(RECOVERY_1)
rec2 = pd.read_csv(RECOVERY_2)
rec3 = pd.read_csv(RECOVERY_3)
rec4 = pd.read_csv(RECOVERY_4)
missing = pd.read_csv(MISSING_FILE)


# ============================================================
# DATE FORMAT
# ============================================================

for df in [main, rec1, rec2, rec3, rec4, missing]:
    df["Date"] = pd.to_datetime(df["Date"])


# ============================================================
# DATE SETS
# ============================================================

missing_dates = set(missing["Date"])

recovered_dates = (
    set(rec1["Date"])
    | set(rec2["Date"])
    | set(rec3["Date"])
    | set(rec4["Date"])
)


# ============================================================
# RESULTS
# ============================================================

print("=" * 70)
print("FINAL RECOVERY AUDIT")
print("=" * 70)

print()

print(f"Original missing dates : {len(missing_dates)}")
print(f"Recovered unique dates : {len(recovered_dates)}")

still_missing = missing_dates - recovered_dates

print(f"Still missing dates    : {len(still_missing)}")

print()

if still_missing:

    print("DATES STILL MISSING")
    print("-" * 70)

    for date in sorted(still_missing):
        print(date.strftime("%Y-%m-%d"))

else:

    print("ALL ORIGINAL MISSING DATES RECOVERED")

print()

# ============================================================
# CHECK RECOVERY 4
# ============================================================

print("2021-04-15 CHECK")
print("-" * 70)

print(
    rec4[
        ["Date", "Hamedan_mm",
         "Amsterdam_mm", "Status"]
    ].to_string(index=False)
)

print()

# ============================================================
# CHECK DUPLICATES
# ============================================================

print("DUPLICATES")
print("-" * 70)

print(
    "Recovery 1:",
    rec1["Date"].duplicated().sum()
)

print(
    "Recovery 2:",
    rec2["Date"].duplicated().sum()
)

print(
    "Recovery 3:",
    rec3["Date"].duplicated().sum()
)

print(
    "Recovery 4:",
    rec4["Date"].duplicated().sum()
)

print()

# ============================================================
# FINAL EXPECTATION
# ============================================================

print("=" * 70)

if len(still_missing) == 1 and pd.Timestamp("1990-01-01") in still_missing:

    print("EXPECTED FINAL STATE CONFIRMED")
    print()
    print("Only unavailable date:")
    print("1990-01-01")

elif len(still_missing) == 0:

    print("ALL 522 MISSING DATES HAVE BEEN RECOVERED")

else:

    print("UNEXPECTED RECOVERY STATE")
    print("Review the dates above.")

print("=" * 70)