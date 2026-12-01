"""Build the Texas wastewater early-warning analysis and publication figures."""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "outputs" / "figures"
TABLES = ROOT / "outputs" / "tables"
BLUE, ORANGE, NAVY, GREY = "#1778B5", "#D95F02", "#17324D", "#6B7280"


def build_weekly(min_stream_samples: int = 12) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("SET VARIABLE wastewater_path = ?", [str(ROOT / "data/raw/wastewater_tx.json")])
    con.execute("SET VARIABLE hospital_path = ?", [str(ROOT / "data/raw/hospital_tx.json")])
    con.execute("SET VARIABLE min_stream_samples = ?", [min_stream_samples])
    sql = (ROOT / "sql/01_build_weekly_signal.sql").read_text(encoding="utf-8")
    # DuckDB parameters are referenced as getvariable() in statements.
    sql = sql.replace("$wastewater_path", "getvariable('wastewater_path')")
    sql = sql.replace("$hospital_path", "getvariable('hospital_path')")
    sql = sql.replace("$min_stream_samples", "getvariable('min_stream_samples')")
    con.execute(sql)
    con.sql("SELECT * FROM statewide_weekly").df().to_csv(PROCESSED / "statewide_weekly.csv", index=False)
    con.sql("SELECT * FROM site_week").df().to_csv(PROCESSED / "site_week.csv", index=False)
    con.sql("SELECT * FROM hospital_weekly").df().to_csv(PROCESSED / "hospital_weekly.csv", index=False)
    con.close()


def lag_table(df: pd.DataFrame) -> pd.DataFrame:
    df = df.set_index("week_ending").sort_index().asfreq("W-SAT")
    rows = []
    for lag in range(-3, 5):
        # Positive lag: wastewater at week t is compared with admissions at t + lag.
        pair = pd.DataFrame({
            "wastewater": df["wastewater_signal_z"],
            "admissions": df["covid_admissions_per_100k"].shift(-lag),
        }).dropna()
        estimable = len(pair) >= 3 and pair.nunique().min() > 1
        rows.append({
            "lag_weeks": lag,
            "n_weeks": len(pair),
            "pearson_r": pearsonr(pair["wastewater"], pair["admissions"]).statistic if estimable else np.nan,
            "spearman_rho": spearmanr(pair["wastewater"], pair["admissions"]).statistic if estimable else np.nan,
        })
    return pd.DataFrame(rows)


def change_lag_table(df: pd.DataFrame) -> pd.DataFrame:
    changed = df.set_index("week_ending").sort_index().asfreq("W-SAT").rename_axis("week_ending").reset_index()
    changed["wastewater_signal_z"] = changed["wastewater_signal_z"].diff()
    changed["covid_admissions_per_100k"] = changed["covid_admissions_per_100k"].diff()
    return lag_table(changed)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)
    build_weekly()
    ww = pd.read_csv(PROCESSED / "statewide_weekly.csv", parse_dates=["week_ending"])
    hosp = pd.read_csv(PROCESSED / "hospital_weekly.csv", parse_dates=["week_ending"])
    merged = ww.merge(hosp, on="week_ending", how="inner").sort_values("week_ending")
    merged = merged[merged["covid_admissions_per_100k"].notna()].copy()
    merged["admissions_z"] = (
        merged["covid_admissions_per_100k"] - merged["covid_admissions_per_100k"].mean()
    ) / merged["covid_admissions_per_100k"].std(ddof=1)
    merged.to_csv(PROCESSED / "analytic_weekly.csv", index=False)

    lags = lag_table(merged)
    lags.to_csv(TABLES / "lag_correlations.csv", index=False)
    best = lags.loc[lags["pearson_r"].idxmax()]
    change_lags = change_lag_table(merged)
    change_lags.to_csv(TABLES / "change_lag_correlations.csv", index=False)
    best_change = change_lags.loc[change_lags["pearson_r"].idxmax()]

    # Mask the wastewater value only. Hospital observations retain their dates.
    coverage_tables = []
    for minimum_sites in [5, 10, 15, 20]:
        masked = merged.copy()
        masked.loc[masked["sites_reporting"] < minimum_sites, "wastewater_signal_z"] = np.nan
        coverage_tables.append(lag_table(masked).assign(minimum_sites=minimum_sites))
    sensitivity = pd.concat(coverage_tables, ignore_index=True)
    sensitivity.to_csv(TABLES / "coverage_sensitivity.csv", index=False)
    shared_weeks = merged.set_index("week_ending").asfreq("W-SAT")
    shared_weeks["admissions_two_weeks_later"] = shared_weeks["covid_admissions_per_100k"].shift(-2)
    comparison = []
    for threshold in (5, 10, 15, 20):
        pairs = shared_weeks.loc[shared_weeks["sites_reporting"] >= threshold, [
            "wastewater_signal_z", "covid_admissions_per_100k", "admissions_two_weeks_later"
        ]].dropna()
        correlations = pairs.corr()["wastewater_signal_z"]
        comparison.append({
            "minimum_sites": threshold, "n_weeks": len(pairs),
            "same_week_r": correlations["covid_admissions_per_100k"],
            "two_week_lead_r": correlations["admissions_two_weeks_later"],
        })
    pd.DataFrame(comparison).to_csv(TABLES / "matched_week_comparison.csv", index=False)

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for minimum_sites, group in sensitivity.groupby("minimum_sites"):
        if minimum_sites in (5, 10):
            ax.plot(group["lag_weeks"], group["pearson_r"], marker="o", lw=2,
                    label=f"At least {minimum_sites} reporting sites")
    ax.set(title="The strongest lag depends on wastewater coverage",
           xlabel="Calendar lag in weeks (positive = wastewater leads)",
           ylabel="Pearson correlation", xticks=list(range(-3, 5)))
    ax.legend(frameon=False, loc="lower center")
    fig.text(.02, .015, "Thresholds of 10, 15 and 20 sites retain the same wastewater weeks in this snapshot.",
             fontsize=9, color=GREY)
    fig.tight_layout(rect=[0, .045, 1, 1])
    fig.savefig(FIGURES / "coverage_lag_sensitivity.png", dpi=180)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(12, 6.5))
    ax.plot(merged["week_ending"], merged["wastewater_signal_z"], color=BLUE, lw=2.5,
            marker="o", ms=4, label="Wastewater signal (within-site standardized)")
    ax.plot(merged["week_ending"], merged["admissions_z"], color=ORANGE, lw=2.5,
            marker="o", ms=4, label="COVID-19 admissions per 100k (standardized)")
    ax.axhline(0, color="#B8C0C8", lw=1)
    ax.set(title="Texas wastewater and COVID-19 hospital-admission signals, 2026",
           ylabel="Standardized signal (z-score)", xlabel="Week ending")
    ax.legend(frameon=False, loc="upper left")
    fig.text(0.01, 0.01, "Sources: CDC NWSS and NHSN. Signals are descriptive; correlation does not establish prediction or causation.",
             fontsize=9, color=GREY)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(FIGURES / "signal_alignment.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(lags["lag_weeks"], lags["pearson_r"], color=BLUE, lw=2.5, marker="o",
            label="Signal levels")
    ax.plot(change_lags["lag_weeks"], change_lags["pearson_r"], color=ORANGE, lw=2.5,
            marker="o", label="Week-to-week changes")
    ax.axhline(0, color=NAVY, lw=1)
    ax.set(title="Lead–lag correlation across operational windows",
           xlabel="Lag in weeks (positive = wastewater leads admissions)", ylabel="Pearson correlation")
    ax.legend(frameon=False, loc="upper right")
    fig.text(0.01, 0.01, "Each point uses the overlapping paired weeks available at that lag; no causal interpretation.",
             fontsize=9, color=GREY)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(FIGURES / "lag_correlation.png", dpi=180)
    plt.close(fig)

    fig, ax1 = plt.subplots(figsize=(12, 5.5))
    ax1.fill_between(merged["week_ending"], merged["sites_reporting"], color=BLUE, alpha=.25)
    ax1.plot(merged["week_ending"], merged["sites_reporting"], color=BLUE, lw=2)
    ax1.set(title="Wastewater reporting coverage changed across the study window",
            xlabel="Week ending", ylabel="Texas sites contributing to weekly signal")
    fig.text(0.01, 0.01, "Coverage is shown because changes in participating sites can affect a statewide aggregate.",
             fontsize=9, color=GREY)
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(FIGURES / "reporting_coverage.png", dpi=180)
    plt.close(fig)

    metrics = {
        "overlap_start": merged["week_ending"].min().date().isoformat(),
        "overlap_end": merged["week_ending"].max().date().isoformat(),
        "overlap_weeks": int(len(merged)),
        "median_sites_reporting": float(merged["sites_reporting"].median()),
        "site_range": [int(merged["sites_reporting"].min()), int(merged["sites_reporting"].max())],
        "strongest_lag_weeks": int(best["lag_weeks"]),
        "strongest_pearson_r": round(float(best["pearson_r"]), 3),
        "strongest_spearman_rho": round(float(best["spearman_rho"]), 3),
        "paired_weeks_at_strongest_lag": int(best["n_weeks"]),
        "strongest_change_lag_weeks": int(best_change["lag_weeks"]),
        "strongest_change_pearson_r": round(float(best_change["pearson_r"]), 3),
        "paired_change_weeks_at_strongest_lag": int(best_change["n_weeks"]),
    }
    (TABLES / "executive_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
