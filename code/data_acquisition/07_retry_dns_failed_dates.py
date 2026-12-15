# Retry 7 dates that failed with temporary DNS errors in stage 5. Writes data/retry_7_dates.csv.
# Original file name: retry_7_dates.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd
import requests
import time


INPUT_FILE = "data/recovered_missing_values.csv"

OUTPUT_FILE = "data/retry_7_dates.csv"

DATES = [
    "2008-04-01",
    "2015-05-25",
    "2018-06-09",
    "2020-02-28",
    "2020-10-29",
    "2021-04-16",
    "2021-04-17"
]

MAX_RETRIES = 10

WAIT_SECONDS = 10


# ============================================================
# LOAD URLS
# ============================================================

df = pd.read_csv(INPUT_FILE)

df["Date"] = pd.to_datetime(df["Date"])

target_dates = pd.to_datetime(DATES)

df = df[df["Date"].isin(target_dates)].copy()

print("=" * 60)
print("RETRYING 7 DNS-FAILED DATES")
print("=" * 60)

print(f"Dates found: {len(df)}")


# ============================================================
# PROCESS
# ============================================================

results = []

for _, row in df.iterrows():

    date = row["Date"]
    url = row["URL"]

    print("\n" + "-" * 60)

    print(
        f"Date: {date.strftime('%Y-%m-%d')}"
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

            print(
                f"HTTP {response.status_code}"
            )

            results.append({
                "Date": date,
                "URL": url,
                "HTTP_Status": response.status_code,
                "Status": (
                    "OK"
                    if response.status_code == 200
                    else f"HTTP_{response.status_code}"
                )
            })

            success = True
            break

        except Exception as e:

            print(
                f"ERROR: {str(e)[:150]}"
            )

            if attempt < MAX_RETRIES:

                print(
                    f"Waiting {WAIT_SECONDS} seconds..."
                )

                time.sleep(WAIT_SECONDS)

    if not success:

        results.append({
            "Date": date,
            "URL": url,
            "HTTP_Status": None,
            "Status": "FAILED_AFTER_RETRIES"
        })


# ============================================================
# SAVE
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
print("FINAL RETRY RESULT")
print("=" * 60)

print(
    result_df["Status"].value_counts()
)

print("\nHTTP codes:")

print(
    result_df["HTTP_Status"].value_counts(
        dropna=False
    )
)

print("\nOutput:")
print(OUTPUT_FILE)

print("=" * 60)