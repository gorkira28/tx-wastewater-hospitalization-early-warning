-- DuckDB pipeline: assay-aware normalization, site-week collapse, statewide signal.
-- Concentrations are never compared directly across sites; log10 concentrations are
-- standardized within a stable site/source/target/lab-method stream first.
CREATE OR REPLACE TABLE wastewater_clean AS
SELECT
    site,
    source,
    COALESCE(pcr_gene_target_agg, 'unknown') AS gene_target,
    COALESCE(major_lab_method, 'unknown') AS lab_method,
    TRY_CAST(sample_collect_date AS DATE) AS sample_date,
    TRY_CAST(pcr_target_avg_conc AS DOUBLE) AS concentration,
    TRY_CAST(population_served AS DOUBLE) AS population_served
FROM read_json_auto($wastewater_path)
WHERE TRY_CAST(pcr_target_avg_conc AS DOUBLE) > 0
  AND LOWER(pcr_target_units) = 'copies/l wastewater';

CREATE OR REPLACE TABLE stream_daily AS
SELECT
    site,
    source,
    gene_target,
    lab_method,
    sample_date,
    MEDIAN(LOG10(concentration)) AS log10_concentration,
    MEDIAN(population_served) AS population_served
FROM wastewater_clean
GROUP BY ALL;

CREATE OR REPLACE TABLE eligible_streams AS
SELECT site, source, gene_target, lab_method
FROM stream_daily
GROUP BY ALL
HAVING COUNT(*) >= $min_stream_samples
   AND STDDEV_SAMP(log10_concentration) > 0;

CREATE OR REPLACE TABLE normalized_daily AS
SELECT
    d.*,
    (d.log10_concentration - AVG(d.log10_concentration) OVER stream_window)
      / NULLIF(STDDEV_SAMP(d.log10_concentration) OVER stream_window, 0) AS stream_z
FROM stream_daily d
SEMI JOIN eligible_streams e USING (site, source, gene_target, lab_method)
WINDOW stream_window AS (
    PARTITION BY site, source, gene_target, lab_method
);

CREATE OR REPLACE TABLE site_week AS
SELECT
    site,
    sample_date + CAST(((6 - DAYOFWEEK(sample_date)) % 7) AS INTEGER) AS week_ending,
    MEDIAN(stream_z) AS site_signal_z,
    MEDIAN(population_served) AS population_served,
    COUNT(*) AS daily_stream_observations
FROM normalized_daily
GROUP BY site, week_ending;

CREATE OR REPLACE TABLE statewide_weekly AS
SELECT
    week_ending,
    MEDIAN(site_signal_z) AS wastewater_signal_z,
    COUNT(DISTINCT site) AS sites_reporting,
    SUM(population_served) AS represented_population
FROM site_week
GROUP BY week_ending
ORDER BY week_ending;

CREATE OR REPLACE TABLE hospital_weekly AS
SELECT
    TRY_CAST(weekendingdate AS DATE) AS week_ending,
    TRY_CAST(totalconfc19newadmper100k AS DOUBLE) AS covid_admissions_per_100k,
    TRY_CAST(totalconfc19newadm AS DOUBLE) AS covid_admissions,
    TRY_CAST(totalconfc19newadmperchosprep AS DOUBLE) AS hospitals_reporting_pct
FROM read_json_auto($hospital_path)
ORDER BY week_ending;
