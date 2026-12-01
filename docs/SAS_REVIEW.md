# SAS replication review · December 1, 2026

The [calendar correction](CALENDAR_LAG_REVIEW.md) is extended with a Base SAS workflow and a cross-software comparison command. The public portfolio can present the SAS program as a replication workflow, with runtime verification pending.

## Review checklist

- [ ] Review the [calendar sensitivity chart](../outputs/figures/coverage_lag_sensitivity.png) and [SAS Studio instructions](../sas/README.md).
- [ ] Review the [website case study](WEBSITE_CASE_STUDY.md) and [LinkedIn draft](LINKEDIN_POST_DRAFT.md).
- [ ] Approve the repository and website updates. Approve a pin change or LinkedIn post separately if desired.

The frozen public CDC snapshot contains 30 overlapping weeks. For 26 common wastewater weeks with at least 10 sites, the same-week level correlation was 0.907966 and the +2 week correlation was 0.912223. The full-window same-week value was 0.888130. The short, retrospective series limits what these numbers say about future hospital demand.

Validation passed for 18,116 wastewater rows, 30 hospital rows and 30 analytic weeks. Two pytest tests passed. Exact date-keyed Python standard-library arithmetic independently reproduced the pair counts and Pearson coefficients across all 48 rows. SAS syntax was reviewed against the official procedure guide. The actual SAS export still requires a run in SAS Studio.

## Public profile and repository metadata

The [public profile](https://github.com/gorkira28) still has a portfolio link and six pins. Its featured projects omit the wastewater case study. Keep the name, bio and site fields. After approval, link the correction in Featured Work or replace the provisional overdose pin with the wastewater repository. Include the SAS verification status when describing the analysis.

- Repository slug, homepage and visibility stay as published.
- Proposed description: “Texas CDC wastewater and COVID-19 admissions with calendar-aligned lags, coverage checks, and a SAS and Python replication workflow.”
- Keep the existing topics and add `sas`.

## Exact files added or updated in this run

- Added `sas/calendar_lag.sas`, `sas/README.md`, `src/compare_sas.py`, `tests/test_compare_sas.py`, and `docs/SAS_REVIEW.md`.
- Updated `README.md`, `docs/LINKEDIN_POST_DRAFT.md`, and `docs/WEBSITE_CASE_STUDY.md`.
- The [calendar correction inventory](CALENDAR_LAG_REVIEW.md#exact-file-inventory) lists the earlier pending changes included in the review.
