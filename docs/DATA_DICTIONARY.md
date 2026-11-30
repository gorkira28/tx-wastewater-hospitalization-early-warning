# Data dictionary

## Raw NWSS fields used

| Field | Use |
|---|---|
| `site` | Anonymous, stable sampling-location identifier |
| `state_territory` | Filtered to `tx` |
| `source` | Part of the stable assay-stream definition |
| `sample_collect_date` | Assigned to a Saturday week-ending date |
| `pcr_gene_target_agg` | Part of the assay-stream definition |
| `major_lab_method` | Part of the assay-stream definition |
| `pcr_target_avg_conc` | SARS-CoV-2 concentration, log10 transformed |
| `pcr_target_units` | Filtered to `copies/l wastewater` |
| `population_served` | Retained for descriptive coverage; not used as an analytic weight |

## Raw NHSN fields used

| Field | Use |
|---|---|
| `jurisdiction` | Filtered to `TX` |
| `weekendingdate` | Weekly join key |
| `totalconfc19newadm` | Descriptive confirmed admission count |
| `totalconfc19newadmper100k` | Primary hospital outcome |
| `totalconfc19newadmperchosprep` | Reporting-completeness context |

## Derived analytic fields

| Field | Definition |
|---|---|
| `wastewater_signal_z` | Median within-stream z-score across reporting Texas sites |
| `sites_reporting` | Distinct wastewater sites contributing to that week |
| `represented_population` | Sum of reported site catchment populations; descriptive only and may overlap |
| `covid_admissions_per_100k` | Confirmed COVID-19 admissions per 100,000 |
| `admissions_z` | Hospital rate standardized within the 30-week overlap for plotting |
| `lag_weeks` | Positive values indicate wastewater precedes admissions |
| `pearson_r` | Linear correlation at the stated lag |
| `spearman_rho` | Rank correlation at the stated lag |
| `n_weeks` | Number of paired weeks contributing to the correlation |
