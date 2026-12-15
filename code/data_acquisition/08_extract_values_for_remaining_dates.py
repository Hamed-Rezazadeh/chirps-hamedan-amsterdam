# Download the files with HTTP 200 from stages 6-7 and read the values. Writes data/recovered_remaining_values.csv.
# Original file name: extract_remaining_values.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import os
import time
import requests
import pandas as pd
import numpy as np
import rasterio


# ============================================================
# SETTINGS
# ============================================================

DATA_DIR = "data"

FAILED_FILE = os.path.join(DATA_DIR, "failed_dates_retry.csv")
RETRY_7_FILE = os.path.join(DATA_DIR, "retry_7_dates.csv")

OUTPUT_FILE = os.path.join(
    DATA_DIR,
    "recovered_remaining_values.csv"
)

TEMP_DIR = os.path.join(DATA_DIR, "temp_tif")

os.makedirs(TEMP_DIR, exist_ok=True)


# ============================================================
# CITY COORDINATES
# ============================================================

CITIES = {
    "Hamedan": {
        "lon": 48.514,
        "lat": 34.798
    },
    "Amsterdam": {
        "lon": 4.904,
        "lat": 52.368
    }
}


# ============================================================
# LOAD HTTP-200 FILES
# ============================================================

df1 = pd.read_csv(FAILED_FILE)
df2 = pd.read_csv(RETRY_7_FILE)

df1 = df1[df1["HTTP_Status"] == 200].copy()
df2 = df2[df2["HTTP_Status"] == 200].copy()

df = pd.concat([df1, df2], ignore_index=True)

# Remove duplicate dates
df = df.drop_duplicates(subset=["Date"])

# Sort by date
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)


print("=" * 60)
print("REMAINING CHIRPS VALUE EXTRACTION")
print("=" * 60)

print(f"Total HTTP-200 dates: {len(df)}")


# ============================================================
# RESUME SUPPORT
# ============================================================

if os.path.exists(OUTPUT_FILE):

    existing = pd.read_csv(OUTPUT_FILE)

    if not existing.empty:
        existing["Date"] = pd.to_datetime(existing["Date"])

        processed_dates = set(existing["Date"])

        df = df[
            ~df["Date"].isin(processed_dates)
        ].copy()

        print(
            f"Already processed: {len(processed_dates)}"
        )

        print(
            f"Remaining: {len(df)}"
        )

else:

    existing = pd.DataFrame(
        columns=[
            "Date",
            "Hamedan_mm",
            "Amsterdam_mm",
            "Status"
        ]
    )


# ============================================================
# EXTRACTION FUNCTION
# ============================================================

def extract_rainfall(local_file):

    results = {}

    with rasterio.open(local_file) as src:

        for city, coord in CITIES.items():

            point = [(coord["lon"], coord["lat"])]

            value = next(src.sample(point))[0]

            # Handle nodata
            if src.nodata is not None:
                if value == src.nodata:
                    value = np.nan

            results[f"{city}_mm"] = float(value)

    return results


# ============================================================
# MAIN LOOP
# ============================================================

new_rows = []

for i, row in df.iterrows():

    date = row["Date"]

    date_string = date.strftime("%Y.%m.%d")

    url = row["URL"]

    temp_file = os.path.join(
        TEMP_DIR,
        f"chirps_{date.strftime('%Y%m%d')}.tif"
    )

    print(
        f"[{i + 1}/{len(df)}] Processing {date.strftime('%Y-%m-%d')} ..."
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

        with open(temp_file, "wb") as f:
            f.write(response.content)

        # ----------------------------------------------------
        # EXTRACT VALUES
        # ----------------------------------------------------

        values = extract_rainfall(temp_file)

        new_row = {
            "Date": date.strftime("%Y-%m-%d"),
            "Hamedan_mm": values["Hamedan_mm"],
            "Amsterdam_mm": values["Amsterdam_mm"],
            "Status": "OK"
        }

        new_rows.append(new_row)

        print(
            f"    Hamedan: {values['Hamedan_mm']:.4f} mm"
        )

        print(
            f"    Amsterdam: {values['Amsterdam_mm']:.4f} mm"
        )

        # ----------------------------------------------------
        # SAVE IMMEDIATELY
        # ----------------------------------------------------

        new_df = pd.DataFrame([new_row])

        if os.path.exists(OUTPUT_FILE):

            new_df.to_csv(
                OUTPUT_FILE,
                mode="a",
                header=False,
                index=False
            )

        else:

            new_df.to_csv(
                OUTPUT_FILE,
                index=False
            )

        # ----------------------------------------------------
        # DELETE TEMP FILE
        # ----------------------------------------------------

        if os.path.exists(temp_file):
            os.remove(temp_file)

    except Exception as e:

        print(
            f"    ERROR: {type(e).__name__}: {e}"
        )

        error_row = {
            "Date": date.strftime("%Y-%m-%d"),
            "Hamedan_mm": np.nan,
            "Amsterdam_mm": np.nan,
            "Status": f"ERROR: {type(e).__name__}"
        }

        new_rows.append(error_row)

        # Save error immediately too
        error_df = pd.DataFrame([error_row])

        if os.path.exists(OUTPUT_FILE):

            error_df.to_csv(
                OUTPUT_FILE,
                mode="a",
                header=False,
                index=False
            )

        else:

            error_df.to_csv(
                OUTPUT_FILE,
                index=False
            )

        if os.path.exists(temp_file):
            os.remove(temp_file)

    # Small delay
    time.sleep(0.2)


# ============================================================
# FINAL SUMMARY
# ============================================================

print()
print("=" * 60)
print("EXTRACTION COMPLETED")
print("=" * 60)

if os.path.exists(OUTPUT_FILE):

    final = pd.read_csv(OUTPUT_FILE)

    print(f"Rows saved: {len(final)}")

    print()
    print("Status:")
    print(final["Status"].value_counts())

    print()
    print("Missing values:")

    print(
        final[
            ["Hamedan_mm", "Amsterdam_mm"]
        ].isna().sum()
    )

    print()
    print("Output:")
    print(OUTPUT_FILE)

else:

    print("No output file was created.")