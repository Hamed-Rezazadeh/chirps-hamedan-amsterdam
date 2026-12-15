# Retry the dates whose source check had failed and record the HTTP status. Reads data/chirps_source_check.csv; writes data/failed_dates_retry.csv.
# Original file name: check_failed_dates.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd
import requests
import os
import time


# ============================================================
# SETTINGS
# ============================================================

SOURCE_CHECK_FILE = "data/chirps_source_check.csv"

OUTPUT_FILE = "data/failed_dates_retry.csv"

MAX_RETRIES = 5

WAIT_SECONDS = 5


# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_csv(SOURCE_CHECK_FILE)

df["Date"] = pd.to_datetime(df["Date"])

failed = df[df["Source_Status"] == "FAILED"].copy()

print("=" * 60)
print("RETRY FAILED CHIRPS DATES")
print("=" * 60)

print(f"Dates to retry: {len(failed)}")


# ============================================================
# PREVIOUS RESULTS
# ============================================================

if os.path.exists(OUTPUT_FILE):

    previous = pd.read_csv(OUTPUT_FILE)

    previous["Date"] = pd.to_datetime(
        previous["Date"]
    )

    processed_dates = set(
        previous["Date"].dt.strftime("%Y-%m-%d")
    )

    print(
        f"Previously processed: "
        f"{len(processed_dates)}"
    )

else:

    previous = pd.DataFrame()

    processed_dates = set()


# ============================================================
# PROCESS
# ============================================================

for i, row in failed.iterrows():

    date = row["Date"]

    date_key = date.strftime("%Y-%m-%d")

    if date_key in processed_dates:
        continue

    url = row["URL"]

    print("\n" + "-" * 60)

    print(
        f"Date: {date_key}"
    )

    success = False

    for attempt in range(1, MAX_RETRIES + 1):

        print(
            f"Attempt {attempt}/{MAX_RETRIES} ... ",
            end=""
        )

        try:

            response = requests.get(
                url,
                timeout=30
            )

            status_code = response.status_code

            print(
                f"HTTP {status_code}"
            )

            result = {
                "Date": date,
                "URL": url,
                "HTTP_Status": status_code,
                "Content_Type": response.headers.get(
                    "Content-Type",
                    ""
                ),
                "Content_Length": response.headers.get(
                    "Content-Length",
                    ""
                ),
                "Status": (
                    "OK"
                    if status_code == 200
                    else f"HTTP_{status_code}"
                )
            }

            success = True

            break

        except Exception as e:

            error_message = str(e)

            print(
                f"ERROR: {error_message[:150]}"
            )

            if attempt < MAX_RETRIES:

                print(
                    f"Waiting {WAIT_SECONDS} seconds..."
                )

                time.sleep(WAIT_SECONDS)

            else:

                result = {
                    "Date": date,
                    "URL": url,
                    "HTTP_Status": None,
                    "Content_Type": "",
                    "Content_Length": "",
                    "Status": error_message[:300]
                }

    # ========================================================
    # SAVE IMMEDIATELY
    # ========================================================

    result_df = pd.DataFrame([result])

    if os.path.exists(OUTPUT_FILE):

        result_df.to_csv(
            OUTPUT_FILE,
            mode="a",
            header=False,
            index=False
        )

    else:

        result_df.to_csv(
            OUTPUT_FILE,
            index=False
        )

    processed_dates.add(date_key)

    time.sleep(1)


# ============================================================
# SUMMARY
# ============================================================

print("\n")
print("=" * 60)
print("RETRY CHECK COMPLETED")
print("=" * 60)

if os.path.exists(OUTPUT_FILE):

    final = pd.read_csv(OUTPUT_FILE)

    print(
        f"Dates processed: {len(final)}"
    )

    print("\nStatus:")

    print(
        final["Status"].value_counts()
    )

    print("\nHTTP codes:")

    print(
        final["HTTP_Status"].value_counts(
            dropna=False
        )
    )

print("\nOutput:")
print(OUTPUT_FILE)

print("=" * 60)