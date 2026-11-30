Can wastewater data give public-health teams an earlier view of hospital burden?

I tested that question using Texas SARS-CoV-2 wastewater surveillance and confirmed COVID-19 hospital admissions from the CDC.

The analysis combined 18,116 wastewater records with 30 weekly hospital-admission records. I used DuckDB SQL to build an assay-aware weekly signal, then Python to test lead–lag correlations, week-to-week changes, and reporting-coverage sensitivity.

The finding was more nuanced than a simple “yes.”

Wastewater and hospital admissions moved together strongly, but their full-window correlation was highest in the same week (r = 0.888). After looking at week-to-week changes to reduce the influence of shared trend and autocorrelation, the strongest two-week lead relationship was only modest (r = 0.365).

My takeaway: wastewater can strengthen situational awareness, but this short 2026 series does not justify treating it as a stand-alone forecast for hospital demand.

That distinction matters in surveillance analytics. A strong-looking chart is not the same as a validated early-warning model.

Project repository: https://github.com/gorkira28/tx-wastewater-hospitalization-early-warning

#PublicHealth #Epidemiology #HealthcareAnalytics #WastewaterSurveillance #Python #SQL #DataQuality
