# First-pass extraction of all days 1981-01-01..2025-12-31 for both points (about 17 hours). Writes data/chirps_hamadan_amsterdam_1981_2025.csv.
# Original file name: extract_chirps_1981_2025.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import os
import time
import pandas as pd
import rasterio


# =========================================================
# SETTINGS
# =========================================================

START_DATE = "1981-01-01"
END_DATE = "2025-12-31"

OUTPUT_DIR = "data"

CITIES = {
    "Hamedan": {
        "lon": 48.514,
        "lat": 34.798,
    },
    "Amsterdam": {
        "lon": 4.904,
        "lat": 52.368,
    },
}


# =========================================================
# CREATE OUTPUT DIRECTORY
# =========================================================

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =========================================================
# FUNCTION: BUILD CHIRPS URL
# =========================================================

def build_url(date):

    year = date.year
    month = date.month
    day = date.day

    date_string = date.strftime("%Y.%m.%d")

    url = (
        "https://data.source.coop/"
        "wfp/chirps-rnl-daily/"
        f"v3.0/{year}/{month:02d}/{day:02d}/"
        f"chirps-v3.0.rnl.{date_string}.tif"
    )

    return url


# =========================================================
# FUNCTION: EXTRACT ONE DAY
# =========================================================

def extract_day(date):

    url = build_url(date)

    result = {
        "Date": date.strftime("%Y-%m-%d")
    }

    with rasterio.open(url) as src:

        for city, coord in CITIES.items():

            value = list(
                src.sample(
                    [(coord["lon"], coord["lat"])]
                )
            )[0][0]

            if value == src.nodata:
                value = None

            result[f"{city}_mm"] = float(value)

    return result


# =========================================================
# MAIN
# =========================================================

dates = pd.date_range(
    START_DATE,
    END_DATE,
    freq="D"
)

total_days = len(dates)

print("=" * 60)
print("CHIRPS v3 Daily RNL extraction")
print("=" * 60)
print(f"Start date : {START_DATE}")
print(f"End date   : {END_DATE}")
print(f"Total days : {total_days}")
print()

all_results = []

for i, date in enumerate(dates, start=1):

    print(
        f"[{i}/{total_days}] "
        f"Processing {date.strftime('%Y-%m-%d')} ..."
    )

    success = False

    for attempt in range(1, 4):

        try:

            row = extract_day(date)
            all_results.append(row)

            success = True
            break

        except Exception as e:

            print(
                f"  Attempt {attempt}/3 failed: {e}"
            )

            if attempt < 3:
                time.sleep(3)

    if not success:

        print(
            f"  ERROR: Could not process "
            f"{date.strftime('%Y-%m-%d')}"
        )

        all_results.append({
            "Date": date.strftime("%Y-%m-%d"),
            "Hamedan_mm": None,
            "Amsterdam_mm": None,
        })


# =========================================================
# SAVE FINAL CSV
# =========================================================

df = pd.DataFrame(all_results)

output_file = os.path.join(
    OUTPUT_DIR,
    "chirps_hamadan_amsterdam_1981_2025.csv"
)

df.to_csv(
    output_file,
    index=False
)

print()
print("=" * 60)
print("Extraction completed")
print("=" * 60)

print(f"Rows: {len(df)}")
print(f"Output: {output_file}")

print()
print(df.head())

print()
print(df.tail())

print()
print("Missing values:")
print(df.isna().sum())