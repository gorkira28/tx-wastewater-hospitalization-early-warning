# Methodology

## Question and audience

Can a standardized Texas SARS-CoV-2 wastewater signal provide an operational lead over confirmed COVID-19 hospital admissions? The intended audience is state and local epidemiologists, syndromic-surveillance analysts, and healthcare preparedness teams deciding how to combine complementary surveillance systems.

## Data snapshot

- NWSS: 18,116 Texas records reported in copies per liter, downloaded November 20, 2026. Sample dates span June 21, 2021 through November 10, 2026.
- NHSN: 30 Texas jurisdiction-week records, covering April 18 through November 7, 2026.
- Analytic overlap: 30 weeks.

The raw download is filtered through the CDC Socrata API. Dataset identifiers, filters, and returned row counts are stored in `data/raw/manifest.json`.

## Wastewater signal construction

1. Retain Texas records in `copies/l wastewater` with positive numeric concentration.
2. Define a stable assay stream as site × source × aggregated PCR gene target × major laboratory method.
3. Collapse duplicate stream-date records to the median log10 concentration.
4. Require at least 12 daily observations and nonzero variance per stream.
5. Standardize log10 concentrations within stream using its mean and sample standard deviation.
6. Collapse multiple stream observations to a site-week median.
7. Calculate the statewide weekly signal as the median across sites.

This design follows CDC's warning against direct cross-site concentration comparisons. It reduces, but cannot eliminate, laboratory and sampling heterogeneity.

## Hospital outcome

The outcome is CDC NHSN's weekly confirmed COVID-19 admissions per 100,000 population for jurisdiction `TX`. Percent of hospitals reporting is retained for QA and interpretation.

## Lead–lag convention

For lag +2, wastewater in week *t* is correlated with hospital admissions in week *t + 2*. Negative lags mean admissions precede wastewater. Pearson correlation measures linear agreement; Spearman correlation checks monotonic agreement.

Correlations are computed for lags −3 through +4 weeks. The primary table uses signal levels. A second table uses first differences, which reduces shared trend and makes turning-point agreement more visible. Neither approach is a prospective forecasting validation.

## Sensitivity analysis

The level analysis is repeated after requiring at least 5, 10, 15, or 20 wastewater sites in each included week. This addresses the substantial range in weekly coverage. These thresholds were pre-specified in code and are reported together rather than selecting only the strongest result.

## Interpretation guardrails

- Similar correlations at adjacent lags are expected for smooth, autocorrelated epidemic curves.
- A maximum correlation in a short series is exploratory and subject to selection optimism.
- The coverage-restricted result cannot be generalized to low-coverage periods.
- Correlation is not causation and does not estimate clinical risk.
- A deployable forecast would require multiple seasons, rolling-origin validation, calibration, error metrics, and comparison against an admissions-only baseline.
