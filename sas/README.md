# Replicate the calendar-lag analysis in SAS

## Two-week estimate benchmark

Upload the same weekly CSV described below and run [two_week_backtest.sas](two_week_backtest.sas) as a separate SAS Studio program. Set its folder path at the top. The program checks dates and counts, builds training sets by exact outcome date, fits two regressions per origin with PROC REG and exports `sas_two_week_estimates.csv`. Compare that export with the Python estimates using `python src/compare_backtest.py path/to/sas_two_week_estimates.csv`. Expect 28 scored rows across both thresholds. [PROC REG reference](https://documentation.sas.com/api/collections/pgmsascdc/v_033/docsets/statug/content/reg.pdf?locale=en#page=26)

## Calendar-lag correlations

This SAS Studio program starts with the same analysis-ready public CDC weekly file as Python. It independently checks the dates and case-admission rates, constructs changes and lagged pairs by exact dates, computes Pearson correlations with PROC CORR, and exports 48 results with paired-week counts. It uses the Python and DuckDB workflow only for the upstream weekly input. Python also reports Spearman estimates.

1. In [SAS OnDemand for Academics](https://www.sas.com/en_us/software/on-demand-for-academics.html), open SAS Studio if your account and intended use are eligible.
2. Upload `data/processed/analytic_weekly.csv` to a folder in SAS Studio. Open [calendar_lag.sas](calendar_lag.sas) and replace `REPLACE_WITH_SERVER_FOLDER` with that folder's absolute SAS server path. Run the full program.
3. Download `sas_calendar_lags.csv` from the output folder. From the repo root in the Python environment, run `python src/compare_sas.py path/to/sas_calendar_lags.csv`. A pass requires all 48 keys, exact sample sizes and Pearson differences at most 0.00000001.

Expected checks for the frozen snapshot: 0.888130 for same-week levels (30 pairs), 0.364905 for changes at +2 weeks (27 pairs), and 0.907966 versus 0.912223 on the common 26-week sample at the 10-site threshold.

The program was reviewed against the [SAS PROC CORR documentation](https://documentation.sas.com/api/collections/pgmsascdc/v_071/docsets/procstat/content/procstat.pdf#page=11). An independent Python standard-library implementation checked all 48 reference rows and exercised the comparison code. A SAS runtime execution and comparison of the actual exported SAS file are pending.
