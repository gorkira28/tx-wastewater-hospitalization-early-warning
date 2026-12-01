# Calendar alignment revision

## What changed

The original sensitivity analysis removed low-coverage rows before shifting the series. After a row was removed, a shift of two rows could span more than two calendar weeks. The revision retains a continuous Saturday calendar and masks only low-coverage wastewater values.

The full-window same-week result remains 0.888 across 30 weeks. The earlier coverage-restricted two-week coefficient of 0.923 changes to 0.912. In the [matched-week comparison](../outputs/tables/matched_week_comparison.csv), the same-week coefficient is 0.908 on those same 26 weeks. Thresholds of 10, 15 and 20 sites select identical weeks in this snapshot. Estimates remain descriptive given the short, serially correlated series and retrospective standardization.

## Validation and review

- [ ] Review the revised [README](../README.md) and [coverage chart](../outputs/figures/coverage_lag_sensitivity.png).
- [ ] Confirm the scope of the proposed GitHub and portfolio website update.
- [ ] Review the [LinkedIn draft](LINKEDIN_POST_DRAFT.md) separately if you want to post it.

The Python/DuckDB pipeline ran from the retained CDC inputs. Validation passed for 18,116 wastewater rows and 30 admissions weeks, and pytest passed the lag direction and missing-week assertions. A separate pandas calculation reproduced both matched-week coefficients. The new figure was inspected.

## Recruiter-facing GitHub update

The public profile has a portfolio link and a featured FDA project. The wastewater repo was absent from the visible profile links. Keep the existing bio and website field. Consider swapping the provisional overdose pin for this wastewater project after publishing the correction. Keep the profile README concise and label this revision as pending until published.

Keep the existing repository name, visibility, homepage and topics. Proposed description: “Calendar-aligned analysis of Texas CDC wastewater and COVID-19 admissions using Python and DuckDB SQL, with reporting-coverage checks.”

## Exact file inventory

- `README.md`
- `src/analysis.py`
- `tests/test_lag_definition.py`
- `docs/CALENDAR_LAG_REVIEW.md`
- `docs/LINKEDIN_POST_DRAFT.md`
- `docs/METHODOLOGY.md`
- `docs/WEBSITE_CASE_STUDY.md`
- `outputs/figures/coverage_lag_sensitivity.png`
- `outputs/tables/coverage_sensitivity.csv`
- `outputs/tables/matched_week_comparison.csv`
- Regenerated outputs: `data/processed/analytic_weekly.csv`, `data/processed/site_week.csv`, `data/processed/statewide_weekly.csv`, `outputs/tables/change_lag_correlations.csv`, `outputs/tables/lag_correlations.csv`.
