What happens to a two-week lead when a surveillance series skips a week?

I revisited a Texas portfolio project using CDC wastewater and COVID-19 hospital-admission data. Two weeks in the 30-week study had fewer than 10 wastewater sites reporting. Dropping those rows before shifting the series meant some comparisons no longer represented the intended number of calendar weeks.

The revised Python analysis keeps every Saturday on the calendar and masks wastewater observations below the coverage cutoff. I also compared both lags on the same 26 wastewater weeks. The correlations were 0.908 in the same week and 0.912 two weeks later. Across all 30 weeks, the level correlation peaked in the same week.

For a surveillance team, I'd use the two sources together to interpret what's happening now. I'd want multiple seasons and a prospective comparison with an admissions-only baseline before using wastewater to forecast hospital demand.

The repository includes the Python and DuckDB workflow and a SAS Studio program that repeats the date pairing and Pearson correlations. The SAS program is ready for a runtime check.

Project link:
https://github.com/gorkira28/tx-wastewater-hospitalization-early-warning

#Epidemiology #PublicHealth #WastewaterSurveillance
