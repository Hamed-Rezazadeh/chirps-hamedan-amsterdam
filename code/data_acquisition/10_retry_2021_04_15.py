# Retry the single date 2021-04-15. Writes data/recovered_2021_04_15.csv.
# Original file name: retry_2021_04_15.py. Content unchanged from the author's working copy (this header added; line endings normalised).
# Run from the archive root so that the relative "data/" paths resolve. Requires requirements-acquisition.txt.

import requests
import rasterio
import tempfile
import os
import time


DATE = "2021-04-15"

URL = (
    "https://data.source.coop/"
    "wfp/chirps-rnl-daily/v3.0/"
    "2021/04/15/"
    "chirps-v3.0.rnl.2021.04.15.tif"
)

HAMEDAN = (48.514, 34.798)
AMSTERDAM = (4.904, 52.368)

MAX_RETRIES = 15
WAIT_SECONDS = 10

OUTPUT_FILE = "data/recovered_2021_04_15.csv"


print("=" * 60)
print("RETRY 2021-04-15")
print("=" * 60)

print(f"URL: {URL}")
print()


session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0"
})


for attempt in range(1, MAX_RETRIES + 1):

    print(f"Attempt {attempt}/{MAX_RETRIES}")

    temp_path = None

    try:

        response = session.get(
            URL,
            timeout=90
        )

        print(f"HTTP status: {response.status_code}")

        if response.status_code == 200:

            with tempfile.NamedTemporaryFile(
                suffix=".tif",
                delete=False
            ) as tmp:

                tmp.write(response.content)
                temp_path = tmp.name

            with rasterio.open(temp_path) as src:

                hamedan = list(
                    src.sample([HAMEDAN])
                )[0][0]

                amsterdam = list(
                    src.sample([AMSTERDAM])
                )[0][0]

                if src.nodata is not None:

                    if hamedan == src.nodata:
                        hamedan = None

                    if amsterdam == src.nodata:
                        amsterdam = None

            result = {
                "Date": DATE,
                "Hamedan_mm": float(hamedan)
                if hamedan is not None else None,
                "Amsterdam_mm": float(amsterdam)
                if amsterdam is not None else None,
                "Status": "OK"
            }

            import pandas as pd

            pd.DataFrame([result]).to_csv(
                OUTPUT_FILE,
                index=False
            )

            print()
            print("SUCCESS")
            print(f"Hamedan:   {result['Hamedan_mm']}")
            print(f"Amsterdam: {result['Amsterdam_mm']}")
            print()
            print(f"Output: {OUTPUT_FILE}")

            break

        else:

            print(
                f"HTTP ERROR: {response.status_code}"
            )

    except Exception as e:

        print(
            f"ERROR: {type(e).__name__}"
        )

        print(str(e))

    finally:

        if temp_path is not None:

            try:
                os.remove(temp_path)
            except:
                pass

    if attempt < MAX_RETRIES:

        print(
            f"Waiting {WAIT_SECONDS} seconds..."
        )

        time.sleep(WAIT_SECONDS)

else:

    print()
    print("=" * 60)
    print("FAILED")
    print("=" * 60)
    print("2021-04-15 could not be recovered.")