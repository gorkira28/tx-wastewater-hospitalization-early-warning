# Delivery manifest — November 20, 2026

## Commit-ready files created

```text
.gitignore
CITATION.cff
LICENSE
README.md
requirements.txt
data/raw/manifest.json
data/processed/analytic_weekly.csv
data/processed/hospital_weekly.csv
data/processed/site_week.csv
data/processed/statewide_weekly.csv
docs/DATA_DICTIONARY.md
docs/DELIVERY_MANIFEST.md
docs/FIGURE_ALT_TEXT.md
docs/GITHUB_PORTFOLIO_RECOMMENDATIONS.md
docs/LINKEDIN_POST_DRAFT.md
docs/METHODOLOGY.md
docs/REFERENCES.md
docs/REPOSITORY_METADATA.md
docs/REVIEW_CHECKLIST.md
docs/WEBSITE_CASE_STUDY.md
outputs/figures/lag_correlation.png
outputs/figures/reporting_coverage.png
outputs/figures/signal_alignment.png
outputs/tables/change_lag_correlations.csv
outputs/tables/coverage_sensitivity.csv
outputs/tables/executive_metrics.json
outputs/tables/lag_correlations.csv
sql/01_build_weekly_signal.sql
src/__init__.py
src/acquire.py
src/analysis.py
src/validate.py
tests/test_lag_definition.py
```

## Local reproducibility inputs not staged

`data/raw/wastewater_tx.json` and `data/raw/hospital_tx.json` were downloaded and validated locally. They are intentionally excluded from Git because the wastewater extract is 24 MB and is reproducible through `src/acquire.py`.

## Validation completed

- Acquisition returned 18,116 filtered wastewater rows and 30 hospital rows.
- Fail-fast data validation passed for jurisdiction, units, missingness, unique weekly keys, positive site counts, and minimum overlap.
- Automated lag-direction test passed (`1 passed`).
- All internal Markdown links resolve.
- Primary CDC dataset pages and the portfolio website returned HTTP 200; other CDC reference pages were verified through indexed official pages after HEAD requests were refused.
- All three figures were visually inspected.
- Git whitespace check passed after corrections.
- Credential-pattern scan found no secrets.
