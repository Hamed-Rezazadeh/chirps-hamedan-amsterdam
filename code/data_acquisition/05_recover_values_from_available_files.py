# Download the files with HTTP 200 from stage 4 and read the values. Writes data/recovered_missing_values.csv.
# Original file name: recover_existing_missing.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd
import requests
import rasterio
import numpy as np
import os
import time


# ============================================================
# SETTINGS
# ============================================================

SOURCE_CHECK_FILE = "data/chirps_http_check.csv"

OUTPUT_FILE = "data/recovered_missing_values.csv"

TEMP_DIR = "data/temp_chirps"

CITIES = {
    "Hamedan": (48.514, 34.798),
    "Amsterdam": (4.904, 52.368)
}


# ============================================================
# CREATE TEMP DIRECTORY
# ============================================================

os.makedirs(TEMP_DIR, exist_ok=True)


# ============================================================
# LOAD HTTP CHECK
# ============================================================

df = pd.read_csv(SOURCE_CHECK_FILE)

df["Date"] = pd.to_datetime(df["Date"])

df = df[df["HTTP_Status"] == 200].copy()

print("=" * 60)
print("RECOVERING EXISTING CHIRPS DATA")
print("=" * 60)

print(f"Files to recover: {len(df)}")


# ============================================================
# PROCESS FILES
# ============================================================

results = []

for i, row in df.iterrows():

    date = row["Date"]
    url = row["URL"]

    date_string = date.strftime("%Y.%m.%d")

    local_file = os.path.join(
        TEMP_DIR,
        f"chirps_{date.strftime('%Y%m%d')}.tif"
    )

    print(
        f"[{i + 1}/{len(df)}] "
        f"{date.strftime('%Y-%m-%d')} ... ",
        end=""
    )

    try:

        # ----------------------------------------------------
        # DOWNLOAD TIFF
        # ----------------------------------------------------

        response = requests.get(
            url,
            timeout=60
        )

        response.raise_for_status()

        with open(local_file, "wb") as f:
            f.write(response.content)

        # ----------------------------------------------------
        # READ LOCAL TIFF
        # ----------------------------------------------------

        result = {
            "Date": date,
            "URL": url
        }

        with rasterio.open(local_file) as src:

            for city, (lon, lat) in CITIES.items():

                value = list(
                    src.sample([(lon, lat)])
                )[0][0]

                if src.nodata is not None:

                    if np.isclose(value, src.nodata):
                        value = np.nan

                result[f"{city}_mm"] = value

        result["Status"] = "OK"

        print(
            f"Hamedan={result['Hamedan_mm']}, "
            f"Amsterdam={result['Amsterdam_mm']}"
        )

        results.append(result)

    except Exception as e:

        print("FAILED")

        results.append({
            "Date": date,
            "URL": url,
            "Hamedan_mm": np.nan,
            "Amsterdam_mm": np.nan,
            "Status": str(e)[:300]
        })

    finally:

        # ----------------------------------------------------
        # DELETE TEMP FILE
        # ----------------------------------------------------

        if os.path.exists(local_file):
            os.remove(local_file)

    time.sleep(0.2)


# ============================================================
# SAVE RESULTS
# ============================================================

result_df = pd.DataFrame(results)

result_df.to_csv(
    OUTPUT_FILE,
    index=False
)


# ============================================================
# SUMMARY
# ============================================================

print("\n")
print("=" * 60)
print("RECOVERY COMPLETED")
print("=" * 60)

print(f"Rows processed: {len(result_df)}")

print("\nStatus:")
print(result_df["Status"].value_counts())

print("\nMissing values:")
print(
    result_df[
        ["Hamedan_mm", "Amsterdam_mm"]
    ].isna().sum()
)

print("\nOutput:")
print(OUTPUT_FILE)

print("=" * 60)