# Retry the dates whose extraction in stage 8 ended in an error. Reads data/recovered_remaining_values.csv; writes data/recovered_final_retry.csv.
# Original file name: retry_final_9_dates.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd
import requests
import rasterio
import tempfile
import os
import time
from datetime import datetime


# ============================================================
# SETTINGS
# ============================================================

INPUT_FILE = "data/recovered_remaining_values.csv"
OUTPUT_FILE = "data/recovered_final_retry.csv"

MAX_RETRIES = 10
WAIT_SECONDS = 10

CITIES = {
    "Hamedan_mm": (48.514, 34.798),
    "Amsterdam_mm": (4.904, 52.368),
}


# ============================================================
# LOAD PREVIOUS RESULTS
# ============================================================

df = pd.read_csv(INPUT_FILE)

# Select only the 9 dates that previously failed
failed_df = df[df["Status"].str.startswith("ERROR", na=False)].copy()

print("=" * 60)
print("FINAL RETRY - 9 REMAINING DATES")
print("=" * 60)

print(f"Dates to retry: {len(failed_df)}")
print()

print(failed_df[["Date", "Status"]].to_string(index=False))
print()


# ============================================================
# URL BUILDER
# ============================================================

def build_url(date_string):

    dt = datetime.strptime(date_string, "%Y-%m-%d")

    return (
        "https://data.source.coop/"
        f"wfp/chirps-rnl-daily/v3.0/"
        f"{dt.year:04d}/{dt.month:02d}/{dt.day:02d}/"
        f"chirps-v3.0.rnl.{dt.year:04d}.{dt.month:02d}.{dt.day:02d}.tif"
    )


# ============================================================
# EXTRACT PIXEL VALUES
# ============================================================

def extract_values(tif_path):

    values = {}

    with rasterio.open(tif_path) as src:

        for city, (lon, lat) in CITIES.items():

            sample = list(src.sample([(lon, lat)]))[0][0]

            nodata = src.nodata

            if nodata is not None and sample == nodata:
                values[city] = None
            else:
                values[city] = float(sample)

    return values


# ============================================================
# PREPARE OUTPUT
# ============================================================

if os.path.exists(OUTPUT_FILE):

    existing = pd.read_csv(OUTPUT_FILE)

    processed_dates = set(existing["Date"].astype(str))

    print(
        f"Existing recovered dates in output: "
        f"{len(processed_dates)}"
    )

else:

    existing = pd.DataFrame(
        columns=[
            "Date",
            "Hamedan_mm",
            "Amsterdam_mm",
            "Status",
        ]
    )

    processed_dates = set()


# ============================================================
# SESSION
# ============================================================

session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0"
})


# ============================================================
# RETRY LOOP
# ============================================================

for _, row in failed_df.iterrows():

    date = str(row["Date"])

    # Skip if already successfully processed
    if date in processed_dates:
        print(f"SKIPPED: {date}")
        continue

    url = build_url(date)

    print("=" * 60)
    print(f"Processing {date}")
    print(f"URL: {url}")

    success = False

    for attempt in range(1, MAX_RETRIES + 1):

        print(
            f"Attempt {attempt}/{MAX_RETRIES}..."
        )

        temp_path = None

        try:

            response = session.get(
                url,
                timeout=90
            )

            print(
                f"HTTP status: {response.status_code}"
            )

            if response.status_code != 200:

                print(
                    f"HTTP ERROR: {response.status_code}"
                )

                if attempt < MAX_RETRIES:
                    print(
                        f"Waiting {WAIT_SECONDS} seconds..."
                    )
                    time.sleep(WAIT_SECONDS)

                continue

            # ------------------------------------------------
            # SAVE TIFF TEMPORARILY
            # ------------------------------------------------

            with tempfile.NamedTemporaryFile(
                suffix=".tif",
                delete=False
            ) as tmp:

                tmp.write(response.content)
                temp_path = tmp.name

            # ------------------------------------------------
            # EXTRACT VALUES
            # ------------------------------------------------

            values = extract_values(temp_path)

            result = pd.DataFrame([{
                "Date": date,
                "Hamedan_mm": values["Hamedan_mm"],
                "Amsterdam_mm": values["Amsterdam_mm"],
                "Status": "OK",
            }])

            # ------------------------------------------------
            # SAVE IMMEDIATELY
            # ------------------------------------------------

            result.to_csv(
                OUTPUT_FILE,
                mode="a",
                header=not os.path.exists(OUTPUT_FILE),
                index=False
            )

            print()
            print("SUCCESS")
            print(
                f"Hamedan:    {values['Hamedan_mm']}"
            )
            print(
                f"Amsterdam:  {values['Amsterdam_mm']}"
            )

            success = True
            processed_dates.add(date)

            break

        except Exception as e:

            print(
                f"ERROR: {type(e).__name__}"
            )
            print(str(e))

            if attempt < MAX_RETRIES:

                print(
                    f"Waiting {WAIT_SECONDS} seconds..."
                )

                time.sleep(WAIT_SECONDS)

        finally:

            if temp_path is not None:
                try:
                    os.remove(temp_path)
                except:
                    pass

    if not success:

        result = pd.DataFrame([{
            "Date": date,
            "Hamedan_mm": None,
            "Amsterdam_mm": None,
            "Status": "FAILED_FINAL",
        }])

        result.to_csv(
            OUTPUT_FILE,
            mode="a",
            header=not os.path.exists(OUTPUT_FILE),
            index=False
        )

        print()
        print(f"FAILED AFTER {MAX_RETRIES} ATTEMPTS")


# ============================================================
# FINAL SUMMARY
# ============================================================

print()
print("=" * 60)
print("FINAL RETRY COMPLETED")
print("=" * 60)

if os.path.exists(OUTPUT_FILE):

    final_df = pd.read_csv(OUTPUT_FILE)

    print(f"Rows saved: {len(final_df)}")
    print()

    print("Status:")
    print(final_df["Status"].value_counts())
    print()

    print("Results:")
    print(
        final_df[
            ["Date", "Hamedan_mm",
             "Amsterdam_mm", "Status"]
        ].to_string(index=False)
    )

    print()
    print(f"Output: {OUTPUT_FILE}")

else:

    print("No output file was created.")