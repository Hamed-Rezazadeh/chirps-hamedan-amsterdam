# Check whether the source file can be opened for each missing date. Reads data/missing_dates.csv; writes data/chirps_source_check.csv.
# Original file name: check_chirps_source.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd
import rasterio
import os
import time


# ============================================================
# SETTINGS
# ============================================================

MISSING_FILE = "data/missing_dates.csv"

BASE_URL = (
    "https://data.source.coop/wfp/chirps-rnl-daily/"
    "v3.0/{year}/{month}/{day}/"
    "chirps-v3.0.rnl.{date}.tif"
)


# ============================================================
# LOAD MISSING DATES
# ============================================================

df = pd.read_csv(MISSING_FILE)

df["Date"] = pd.to_datetime(df["Date"])

print("=" * 60)
print("CHIRPS SOURCE CHECK")
print("=" * 60)

print(f"Missing dates to check: {len(df)}")


# ============================================================
# CHECK EACH SOURCE FILE
# ============================================================

results = []

for i, row in df.iterrows():

    date = row["Date"]

    date_string = date.strftime("%Y.%m.%d")

    url = BASE_URL.format(
        year=date.year,
        month=f"{date.month:02d}",
        day=f"{date.day:02d}",
        date=date_string
    )

    print(
        f"[{i + 1}/{len(df)}] "
        f"{date.strftime('%Y-%m-%d')} ... ",
        end=""
    )

    try:

        with rasterio.open(url) as src:

            print("FILE EXISTS")

            results.append({
                "Date": date,
                "URL": url,
                "Source_Status": "EXISTS",
                "Raster_Status": "OPENED"
            })

    except Exception as e:

        error_message = str(e)

        print("FAILED")

        results.append({
            "Date": date,
            "URL": url,
            "Source_Status": "FAILED",
            "Raster_Status": error_message[:300]
        })

    time.sleep(0.2)


# ============================================================
# SAVE RESULTS
# ============================================================

result_df = pd.DataFrame(results)

output_file = "data/chirps_source_check.csv"

result_df.to_csv(
    output_file,
    index=False
)


# ============================================================
# SUMMARY
# ============================================================

print("\n")
print("=" * 60)
print("CHECK COMPLETED")
print("=" * 60)

print(f"Total dates checked: {len(result_df)}")

print("\nSource status:")
print(result_df["Source_Status"].value_counts())

print("\nResults saved to:")
print(output_file)

print("=" * 60)