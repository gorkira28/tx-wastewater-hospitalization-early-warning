# Texas Wastewater and Hospital Burden

**Python · DuckDB SQL · CDC NWSS · CDC NHSN · time-series surveillance**

## The question

Could SARS-CoV-2 wastewater data give Texas public-health teams a consistent lead over confirmed COVID-19 hospital admissions?

## The approach

I combined 18,116 CDC wastewater records with 30 weekly hospital-admission records. Because CDC advises against directly comparing concentrations across sampling locations, I standardized log concentrations within stable site, source, target, and laboratory-method streams before creating a weekly statewide median. I then tested lags from three weeks behind to four weeks ahead and repeated the analysis using week-to-week changes and minimum site-coverage thresholds.

## What I found

Wastewater and admissions were strongly aligned, but their full-window correlation peaked in the same week (*r* = 0.888), not at a clear lead. Week-to-week changes showed only modest evidence of a two-week lead (*r* = 0.365). Restricting to weeks with at least 10 sites strengthened a two-week level association, but that result depends on the coverage rule.

## Why it matters

The project shows how to evaluate an attractive early-warning claim without overselling it. Wastewater added useful situational awareness during this period, but the short, autocorrelated series is not enough to validate a stand-alone forecast for hospital demand.

**Deliverables:** reproducible CDC API acquisition, DuckDB transformation pipeline, Python lead–lag analysis, coverage sensitivity checks, QA tests, and three publication-ready figures.
