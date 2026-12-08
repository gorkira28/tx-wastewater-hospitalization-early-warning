# Can Texas wastewater provide an early signal of COVID-19 hospital burden?

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB) ![DuckDB](https://img.shields.io/badge/DuckDB-SQL-FFF000) ![Data](https://img.shields.io/badge/data-CDC%20NWSS%20%2B%20NHSN-0056A6)

Wastewater surveillance can detect community infection without relying on individual testing. But a useful operational question is more specific: **does a statewide wastewater signal consistently lead confirmed hospital admissions enough to support earlier decisions?**

This reproducible analysis combines Texas SARS-CoV-2 wastewater samples from CDC's National Wastewater Surveillance System (NWSS) with confirmed COVID-19 hospital-admission rates from CDC's National Healthcare Safety Network (NHSN). It uses assay-aware normalization, DuckDB SQL, lead–lag analysis, sensitivity checks, and explicit coverage monitoring.

![Texas wastewater and hospital-admission signals](outputs/figures/signal_alignment.png)

## Executive answer

The two signals were strongly aligned during the 30 overlapping weeks from April 18 through November 7, 2026, but the full-window correlation was strongest **in the same week** (Pearson *r* = 0.888; Spearman ρ = 0.860), not at a clear lead.

Week-to-week changes had their highest correlation at a two-week lead (*r* = 0.365, 27 pairs). Among the same 26 wastewater weeks with at least 10 sites and both hospital observations available, the two-week and same-week level correlations were 0.912 and 0.908.

**Decision interpretation:** wastewater was a useful complementary situational-awareness signal in this window, but these data do not support treating it as a stand-alone two-week forecast for hospital demand.

![Lead-lag correlations](outputs/figures/lag_correlation.png)

## What this project demonstrates

- **Surveillance design:** separates a promising early-warning hypothesis from what the data can actually support.
- **DuckDB SQL:** imports, types, validates, standardizes, and aggregates 18,116 Texas wastewater records.
- **Python:** performs lead–lag correlation, change analysis, coverage sensitivity checks, and publication-quality visualization.
- **QA/QC:** checks jurisdiction, unit consistency, row availability, unique week keys, missingness, and lag direction with an automated test.
- **Communication:** distinguishes signal alignment from prediction and association from causation.

## Study design

| Component | Operational definition |
|---|---|
| Exposure signal | Weekly median of within-stream standardized log10 SARS-CoV-2 concentration across Texas wastewater sites |
| Outcome | Weekly confirmed COVID-19 hospital admissions per 100,000 in Texas |
| Stable stream | Site × source × gene target × major laboratory method, with at least 12 daily observations |
| Weekly aggregation | Median within site-week, then median across reporting sites |
| Primary comparison | Pearson and Spearman correlations at lags −3 through +4 weeks |
| Positive lag | Wastewater at week *t* compared with admissions at week *t + lag* |
| Sensitivity checks | Week-to-week changes and minimum statewide reporting coverage of 5, 10, 15, or 20 sites |

CDC cautions that concentrations should not be directly compared across sampling locations. This workflow therefore standardizes log concentrations **within a stable assay stream before** combining sites. The statewide series is deliberately unweighted so that a few large systems do not dominate; population-weighted alternatives belong in a future extension.

## Key results

| Result | Estimate |
|---|---:|
| Overlapping weeks | 30 |
| Median sites reporting per week | 27 (range 6–56) |
| Strongest level correlation | Same week, *r* = 0.888 |
| Rank-based check at same week | Spearman ρ = 0.860 |
| Strongest week-to-week change correlation | Wastewater leads by 2 weeks, *r* = 0.365 |
| Coverage ≥10 sites, identical wastewater weeks | Same week: *r* = 0.908. Two weeks later: *r* = 0.912. 26 weeks |

![Lead–lag curves by minimum wastewater site coverage](outputs/figures/coverage_lag_sensitivity.png)

The calendar-aligned sensitivity analysis corrects an earlier version that dropped low-coverage weeks before shifting the series. See the [revision notes](docs/CALENDAR_LAG_REVIEW.md) for the correction and validation.

The [SAS Studio replication](sas/README.md) independently constructs date pairs and runs PROC CORR on the weekly input. The project includes a Python comparison command for 48 SAS outputs. The reference calculations have been independently checked in Python, and a SAS runtime check is pending.

### Two-week estimate benchmark

On 15 scored weeks, the average absolute error was **0.296 admissions per 100,000** when carrying forward the current rate, **0.443** for admissions-only regression, and **0.405** for admissions plus wastewater. The carry-forward rule also had the lowest error at the 10-site cutoff. See the [benchmark methods and review checklist](docs/TWO_WEEK_BENCHMARK.md) and the [estimate chart](outputs/figures/two_week_backtest.png).

The high level correlations across adjacent lags partly reflect smooth, autocorrelated epidemic curves. The weaker change correlation is an important guardrail against presenting a visually aligned time series as a validated forecasting model.

![Weekly reporting coverage](outputs/figures/reporting_coverage.png)

## Repository structure

```text
├── data/
│   ├── raw/manifest.json          # source IDs, API filters, and row counts
│   └── processed/                 # analysis-ready weekly and site-week files
├── docs/                          # dictionary, methods, references, case study, post draft
├── outputs/
│   ├── figures/                   # portfolio-ready PNGs
│   └── tables/                    # lag and sensitivity results
├── sql/01_build_weekly_signal.sql # DuckDB transformation pipeline
├── src/acquire.py                 # CDC Socrata API acquisition
├── src/analysis.py                # analysis and visualization
├── src/validate.py                # fail-fast QA checks
└── tests/test_lag_definition.py   # confirms lag direction
```

## Reproduce the analysis

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/acquire.py
python src/analysis.py
python src/validate.py
pytest -q
```

The raw 24 MB wastewater extract is intentionally not versioned. `src/acquire.py` retrieves the filtered data, while `data/raw/manifest.json` records the dataset IDs, filters, and snapshot row counts used for this analysis. Processed results and figures are included for review.

## Limitations

- The hospitalization series begins in April 2026, leaving only 30 overlapping weeks and few independent epidemic cycles.
- Both signals are serially correlated; ordinary correlations do not measure prospective forecast performance.
- Reporting coverage ranged from 6 to 56 sites, and changes in participating sites can alter the statewide median.
- Laboratory methods, sampling frequency, catchment population, and sewershed characteristics vary across sites even after within-stream standardization.
- Hospital reporting metrics are based on participating facilities and may not represent every Texas hospital.
- The analysis is state-level and cannot identify local transmission or hospital-capacity needs.
- Results are descriptive and should not be interpreted as causal, diagnostic, or clinical guidance.

## Ethics and privacy

Both inputs are public, aggregate surveillance datasets. No person-level records, PHI, confidential employer information, or proprietary Texas DSHS data are used. Wastewater signals describe communities, not individuals; public communication should avoid stigmatizing places with higher viral activity.

## Data sources

- [CDC Wastewater Data for SARS-CoV-2 (NWSS)](https://data.cdc.gov/Public-Health-Surveillance/CDC-Wastewater-Data-for-SARS-CoV-2/j9g8-acpt/about_data)
- [CDC Weekly Hospital Respiratory Admission Levels and Rates by Jurisdiction (NHSN)](https://data.cdc.gov/Public-Health-Surveillance/Weekly-Hospital-Respiratory-Admission-Levels-and-R/vdzy-6i9v)
- [CDC: About wastewater data](https://www.cdc.gov/nwss/about-data.html)
- [CDC NHSN respiratory reporting data methods](https://www.cdc.gov/nhsn/psc/hospital-respiratory-reporting/data-methods.html)

See [methodology](docs/METHODOLOGY.md), [data dictionary](docs/DATA_DICTIONARY.md), and [full references](docs/REFERENCES.md).

## Author

**Kira Gor, BDS, MPH**<br>
Epidemiology · healthcare analytics · surveillance · reproducible public-health evidence<br>
[Portfolio](https://gorkira28.github.io/) · [LinkedIn](https://www.linkedin.com/in/dr-kira-gor/)

## License

Code is released under the [MIT License](LICENSE). CDC source data are U.S. Government public-domain data; review the source documentation and attribution requirements before reuse.
