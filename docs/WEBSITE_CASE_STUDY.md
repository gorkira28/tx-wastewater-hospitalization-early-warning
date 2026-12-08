# Texas Wastewater and Hospital Burden

### How the two-week estimates performed

Over 15 evaluation weeks, adding wastewater reduced average absolute error from 0.443 to 0.405 admissions per 100,000 compared with an admissions-only regression. Carrying forward the current admissions rate yielded the lowest error, 0.296. The comparison uses a frozen CDC extract and assumes prior admission rates were available by each forecast date. Python results have an independent numerical check, and the SAS Studio replication is ready for a runtime check.

**Python · DuckDB SQL · CDC NWSS · CDC NHSN · time-series surveillance**

## The question

Could SARS-CoV-2 wastewater data give Texas public-health teams a consistent lead over confirmed COVID-19 hospital admissions?

## The approach

I combined 18,116 CDC wastewater records with 30 weekly hospital-admission records. Because CDC advises against directly comparing concentrations across sampling locations, I standardized log concentrations within stable site, source, target, and laboratory-method streams before creating a weekly statewide median. I then tested lags from three weeks behind to four weeks ahead and repeated the analysis using week-to-week changes and minimum site-coverage thresholds.

## What I found

Across 30 weeks the strongest level correlation was same-week (*r* = 0.888). For week-to-week changes, the largest correlation was 0.365 at two weeks. On the same 26 wastewater weeks with sufficient coverage and both hospital observations available, the two-week correlation was 0.912 and the same-week value was 0.908.

## Why it matters

The project shows how to evaluate an attractive early-warning claim without overselling it. Wastewater added useful situational awareness during this period, but the short, autocorrelated series is not enough to validate a stand-alone forecast for hospital demand.

The repository includes CDC acquisition code, DuckDB transformations, Python analysis, calendar alignment checks and four figures. A SAS Studio replication independently pairs calendar dates and calculates Pearson correlations. Runtime verification in SAS is pending.
