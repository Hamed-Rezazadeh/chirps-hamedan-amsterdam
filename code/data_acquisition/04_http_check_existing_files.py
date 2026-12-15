# HTTP status check of the files found to exist in stage 3. Reads data/chirps_source_check.csv; writes data/chirps_http_check.csv.
# Original file name: check_chirps_http.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import pandas as pd
import requests
import time


SOURCE_CHECK_FILE = "data/chirps_source_check.csv"
OUTPUT_FILE = "data/chirps_http_check.csv"


# ------------------------------------------------------------
# Load source check
# ------------------------------------------------------------

df = pd.read_csv(SOURCE_CHECK_FILE)

df["Date"] = pd.to_datetime(df["Date"])

existing = df[df["Source_Status"] == "EXISTS"].copy()

print("=" * 60)
print("CHIRPS HTTP CHECK")
print("=" * 60)

print(f"Dates to check: {len(existing)}")


# ------------------------------------------------------------
# HTTP check
# ------------------------------------------------------------

results = []

for i, row in existing.iterrows():

    date = row["Date"]
    url = row["URL"]

    print(
        f"[{i + 1}/{len(existing)}] "
        f"{date.strftime('%Y-%m-%d')} ... ",
        end=""
    )

    try:

        r = requests.get(
            url,
            timeout=30,
            stream=True
        )

        status_code = r.status_code

        content_type = r.headers.get(
            "Content-Type",
            ""
        )

        content_length = r.headers.get(
            "Content-Length",
            ""
        )

        print(
            f"HTTP {status_code} | "
            f"{content_type} | "
            f"{content_length}"
        )

        results.append({
            "Date": date,
            "URL": url,
            "HTTP_Status": status_code,
            "Content_Type": content_type,
            "Content_Length": content_length,
            "Status": "OK" if status_code == 200 else "FAILED"
        })

    except Exception as e:

        print(f"FAILED | {str(e)[:150]}")

        results.append({
            "Date": date,
            "URL": url,
            "HTTP_Status": None,
            "Content_Type": None,
            "Content_Length": None,
            "Status": str(e)[:300]
        })

    time.sleep(0.2)


# ------------------------------------------------------------
# Save
# ------------------------------------------------------------

result_df = pd.DataFrame(results)

result_df.to_csv(
    OUTPUT_FILE,
    index=False
)


# ------------------------------------------------------------
# Summary
# ------------------------------------------------------------

print("\n")
print("=" * 60)
print("HTTP CHECK COMPLETED")
print("=" * 60)

print("\nStatus:")
print(result_df["Status"].value_counts())

print("\nHTTP codes:")
print(result_df["HTTP_Status"].value_counts(dropna=False))

print("\nOutput:")
print(OUTPUT_FILE)

print("=" * 60)