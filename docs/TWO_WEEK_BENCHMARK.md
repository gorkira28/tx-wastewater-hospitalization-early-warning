# Does wastewater improve two-week admission estimates?

For hospital preparedness and surveillance teams, compare a simple carry-forward baseline against regression on current admissions, with and without wastewater.

| Wastewater sites | Scored weeks | Carry-forward MAE | Admissions-only MAE | Admissions + wastewater MAE |
| --- | ---: | ---: | ---: | ---: |
| 5 or more | 15 | 0.296 | 0.443 | 0.405 |
| 10 or more | 13 | 0.305 | 0.501 | 0.420 |

MAE is mean absolute error in weekly COVID-19 admissions per 100,000. The combined regression improved on the admissions-only regression at both cutoffs. The carry-forward rule had the lowest MAE and RMSE at both cutoffs. Results summarize a short evaluation window and do not establish how these methods would perform over other seasons.

## Reproduce and verify

Run `python src/backtest.py` from the repository root using the existing requirements and checked-in `analytic_weekly.csv`. See the [SAS Studio program and comparison command](../sas/README.md) for the parallel workflow. Run `python -m pytest -q` to check date alignment and reproduce the estimates with an independent SciPy fit. SAS syntax was checked against the official procedure reference and runtime execution is pending.

Validation for this revision included three passing pytest tests, the existing input checks, a comparison-command smoke test using the Python reference file, and visual inspection of the chart.

Each eligible origin uses admissions and wastewater measured that week. The outcome is the admissions rate exactly 14 days later. Each regression expands its training set to include only target weeks ending on or before the origin and requires 12 eligible training pairs. Both regressions and the carry-forward rule use the same scoring origins at each threshold. Regression estimates are clipped at zero. The 5-site cutoff includes all available wastewater weeks in the extract. The 10-site cutoff excludes two lower-coverage weeks from eligible origin rows.

The [estimates CSV](../outputs/tables/two_week_estimates.csv) identifies coverage threshold, origin and target week, training count and last eligible training target date, observed rate and three estimates. The [metrics CSV](../outputs/tables/two_week_metrics.csv) reports model, threshold, number of origins, MAE and root mean squared error (RMSE).

The analysis uses the existing public [CDC wastewater](https://data.cdc.gov/d/j9g8-acpt) and [CDC admissions](https://data.cdc.gov/d/vdzy-6i9v) extract. Wastewater was standardized retrospectively and reporting vintages are unavailable, so the exercise simulates model refitting with ordered labels but does not establish what data would have been available in real time. Target weeks are serially related. Treat errors as descriptive and avoid applying them to individual facilities or communities. The inputs contain public surveillance data and no person-level records.

## Review and publication

- [ ] Confirm the comparison against both baselines and the limitations.
- [ ] Review the [chart](../outputs/figures/two_week_backtest.png), [website copy](WEBSITE_CASE_STUDY.md) and [LinkedIn draft](LINKEDIN_POST_DRAFT.md).
- [ ] Approve GitHub and website publication. Include any desired profile or LinkedIn change separately.

The [public GitHub profile](https://github.com/gorkira28) already links to the portfolio and highlights regulatory, clinical and surveillance work. Keep the current bio and website fields. Once approved, consider replacing the provisional overdose pin with the wastewater project and adding one sentence to Featured Work about testing lead time against a carry-forward baseline. Keep the current slug and topics, and propose adding `time-series-analysis` alongside `sas`. Proposed description: “Texas CDC wastewater and COVID-19 admissions. Calendar-lag analysis and two-week benchmarking with Python, DuckDB and SAS replication.”

## Exact file inventory

- Added `src/backtest.py`, `src/compare_backtest.py`, `tests/test_backtest.py`, `sas/two_week_backtest.sas`, `docs/TWO_WEEK_BENCHMARK.md`.
- Generated `outputs/tables/two_week_estimates.csv`, `outputs/tables/two_week_metrics.csv`, `outputs/figures/two_week_backtest.png`.
- Updated `README.md`, `sas/README.md`, `docs/WEBSITE_CASE_STUDY.md`, `docs/LINKEDIN_POST_DRAFT.md`.
