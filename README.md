# Precipitation indices and trend detectability in Hamedan (Iran) and Amsterdam (the Netherlands), CHIRPS v3, 1981–2025

Data and code accompanying the manuscript *"Precipitation regimes and the detectability of monotonic trends in Hamedan (Iran) and Amsterdam (the Netherlands) from CHIRPS v3 daily data, 1981–2025"* (Hamed Rezazadeh; submitted to *Hydrological Sciences Journal*).

**Archive DOI:** https://doi.org/10.5281/zenodo.25228444  
**Contact:** hamedrezazadeh64@gmail.com

> **Scope note.** The results describe the behaviour of the CHIRPS v3 (Daily RNL) product at one 0.05° grid cell per site. No gauge data were used, so the results should not be read as observed trends.

## Contents

```
data/
  chirps_hamadan_amsterdam_1981_2025_final.csv   final daily series (mm), 1981-01-01 to 2025-12-31
code/
  indices.py, trend.py, analysis.py              analysis that generates every table and figure of the manuscript
  data_acquisition/                              scripts used to download the data (stages 1-13, see below)
results/                                         written by analysis.py (tables T1-T8, figures, run_log.txt)
requirements.txt                                 analysis dependencies
requirements-acquisition.txt                     extra dependencies for the acquisition scripts
LICENSE
```

## 1. Data

`data/chirps_hamadan_amsterdam_1981_2025_final.csv` has three columns: `Date`, `Hamedan_mm`, `Amsterdam_mm` (16,436 daily rows). Values are daily precipitation in mm.

| | Hamedan | Amsterdam |
|---|---|---|
| Longitude, latitude | 48.514° E, 34.798° N | 4.904° E, 52.368° N |

* **Product:** CHIRPS v3.0 Daily RNL (final), Climate Hazards Center, UC Santa Barbara (https://doi.org/10.15780/G2JQ0P; Funk et al., 2026, *Scientific Data* 13, 718). In the RNL version the pentad totals are distributed to days using ERA5 daily precipitation.
* **Files read:** one global GeoTIFF per day from the Source Cooperative copy of the product, `https://data.source.coop/wfp/chirps-rnl-daily/v3.0/{YYYY}/{MM}/{DD}/chirps-v3.0.rnl.{YYYY.MM.DD}.tif` (0.05° resolution).
* **Extraction:** for each day and each site, the value of the grid cell containing the coordinate was read with `rasterio` (`src.sample`). Only these two cells were read; the global rasters were not stored.
* **Missing data:** one date, **1990-01-01**, is missing for both sites (file not available at the source, HTTP 404) and is kept as missing, not imputed or set to zero. All analysis code treats it as missing (no contribution to totals, counted neither as wet nor dry, interrupts spells).
* The product remains the authoritative source and its terms of use apply.

### Data acquisition workflow (code/data_acquisition/)

The scripts are the author's working scripts, unchanged apart from a header comment and normalised line endings. They read and write relative `data/` paths, so run them from the archive root, in numerical order. Intermediate files are written to `data/`.

| Stage | Script | What it does |
|---|---|---|
| 1 | `01_extract_daily_1981_2025.py` | First-pass extraction of all 16,436 days for both points (about 17 hours). 522 days (3.18%) came back without a value at both sites, because the reads failed rather than because of a site-specific problem. |
| 2 | `02_find_missing_dates.py` | Lists the missing dates (`data/missing_dates.csv`). |
| 3 | `03_check_source_for_missing_dates.py` | Checks whether the source file can be opened for each of them: 232 could, 290 could not. |
| 4 | `04_http_check_existing_files.py` | HTTP status check of the 232 existing files. |
| 5 | `05_recover_values_from_available_files.py` | Downloads the available files and reads the values (224 days recovered; 7 temporary DNS errors). |
| 6 | `06_retry_failed_dates_http_status.py` | Retries the 290 dates that could not be opened (289 reachable, 1 HTTP 404). |
| 7 | `07_retry_dns_failed_dates.py` | Retries the 7 DNS-failed dates. |
| 8 | `08_extract_values_for_remaining_dates.py` | Downloads the files confirmed in stages 6-7 and reads the values. |
| 9 | `09_retry_final_9_dates.py` | Retries the dates whose extraction in stage 8 ended in an error. |
| 10 | `10_retry_2021_04_15.py` | Retries the date 2021-04-15. |
| 11 | `11_merge_final_dataset.py` | Merges the first-pass file with all recovery files into `chirps_hamadan_amsterdam_1981_2025_final.csv`. |
| 12-13 | `12_audit_recovery.py`, `13_audit_final_data.py` | Audits: recovered vs. originally missing dates, overlaps, duplicates. |

Result: 521 of the 522 initially missing days were recovered; the one remaining date is 1990-01-01.

**Provenance notes.**
* The final CSV is the archived data product. The intermediate files (the raw first-pass file and the `recovered_*`, `*_check` and `*_retry` CSV files) are not archived. The acquisition scripts were **not** re-run when preparing this archive (they need internet access to the source and take many hours), but they were syntax-checked. `analysis.py` was run from a clean copy of the archive.
* Not included, because they are not part of the data pipeline: a one-day test script, an Earth Engine connection test, an earlier attempt to read the existing files (`check_existing_missing.py`, output unused), an earlier interim merge (`build_final_dataset.py`, superseded by stage 11) and a diagnostic on an earlier trend-analysis output.
* Exploratory quality-control and earlier exploratory trend scripts used during development are not included, because all numbers in the manuscript are generated by `code/analysis.py`. The annual indices in `analysis.py` reproduce the descriptive statistics and the Sen's slope, Mann–Kendall and Hamed–Rao results reported in the earlier version of the manuscript.

## 2. Analysis

Tested with Python 3.12 and numpy 2.5, pandas 3.0, scipy 1.18, matplotlib 3.11, pymannkendall 1.4.3. Older versions are expected to work but were not tested.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python code/analysis.py
```

The run takes a few seconds. The Monte Carlo power analysis uses a fixed seed, so results are reproducible. Paths can be overridden with the environment variables `CSV` (input file) and `OUT` (output folder). To re-run the acquisition scripts install `requirements-acquisition.txt` as well.

### Outputs and manuscript mapping

| File in `results/` | Manuscript item |
|---|---|
| `T1_descriptive_calendar_year.csv` | Table 1 (`PRCP_ALL` = Ptot, all days; `PRCPTOT` = wet-day total ≥ 1 mm) |
| `T2_trend_tests_all_settings.csv` | Table 2 (`setting` = `calendar_1981_2025`), Table 3 (also `water_year_1982_2025` and `calendar_1981_2020`), Table 6 (observed trends) |
| `T3_seasonal_trends.csv` | Table 4 (seasonal totals, December assigned to the following winter) |
| `T8_wetday_threshold_sensitivity.csv` | Table 5 |
| `T6_power.csv` | Table 6 (minimum detectable trend, 80% power) |
| `T4_monthly_climatology.csv`, `Fig_monthly_climatology.png` | Figure 1 and Section 3.1 |
| `Fig_annual_series.png` | Figure 2 |
| `Fig_forest_trends.png` | Figure 3 |
| `T5_pettitt_Ptot.csv` | Pettitt change-point results (Section 3.4) |
| `T7_daily_structure_diagnostics.csv` | Daily-structure diagnostics (Section 3.2) |
| `run_log.txt` | Console summary of one full run |

Columns of `T2` and `T3`: `sen_per_decade`, `ci_lo`, `ci_hi` (Sen's slope per decade and 95% CI, in the index unit); `pct_per_decade` (slope as % of the series mean per decade); `r1` (lag-1 autocorrelation); `p_mk`, `p_tfpw`, `p_hr` (raw p values of the original Mann–Kendall, TFPW and Hamed–Rao tests); `bh_mk`, `bh_tfpw`, `bh_hr` (Benjamini–Hochberg-adjusted p values, applied per method to 20 tests, or 8 for seasonal totals); `hr_var_ratio` (Hamed–Rao variance divided by original Mann–Kendall variance); `p_hr_capped` and `bh_hr_capped` (Hamed–Rao used only where the variance ratio is ≥ 1); `robust` (significant after BH under all three methods).

### Method summary

* Wet day: precipitation ≥ 1 mm. R95p/R99p thresholds: 95th/99th percentile of wet-day precipitation in 1981–2010.
* Calendar years 1981–2025 (n = 45); water years from 1 October, 1982–2025 (n = 44); seasonal totals 1982–2025.
* Trends: original Mann–Kendall (tie-corrected), TFPW (Yue and Wang, 2002), Hamed–Rao (1998); Sen's slope with 95% CI (Gilbert, 1987).
* Indices that are zero in many years (R25, R50, R99p) are reported descriptively and not tested for trends.

See the manuscript for full details and limitations.

## Notes on use of AI tools

Generative AI tools were used for drafting assistance, code development and checking of calculations; see the declaration in the manuscript. The analysis code in this archive was executed on the data above and its outputs were reproduced from a clean copy of the archive.

## License

Code: MIT License (see `LICENSE`). The extracted daily series is derived from CHIRPS v3; please cite the original dataset (Funk et al., 2026) and follow its terms of use. Results tables and figures: CC BY 4.0.

## How to cite

Rezazadeh, H., 2026. Data and code for: Precipitation regimes and the detectability of monotonic trends in Hamedan (Iran) and Amsterdam (the Netherlands) from CHIRPS v3 daily data, 1981–2025. Zenodo. https://doi.org/10.5281/zenodo.25228444. Please also cite the manuscript once published.
