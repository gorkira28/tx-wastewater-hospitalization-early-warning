"""Compare two-week admission estimates on a frozen surveillance extract."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "admissions_only": ["admissions"],
    "admissions_plus_wastewater": ["admissions", "wastewater"],
}


def backtest(data, minimum_sites=5, minimum_train=12):
    weekly = data.set_index("week_ending").sort_index().asfreq("W-SAT").rename(columns={
        "covid_admissions_per_100k": "admissions", "wastewater_signal_z": "wastewater",
    })
    weekly["target"] = weekly["admissions"].shift(-2)
    weekly["target_week"] = weekly.index + pd.Timedelta(weeks=2)
    eligible = weekly.loc[weekly["sites_reporting"].ge(minimum_sites)].dropna(
        subset=["admissions", "wastewater", "target"]
    )
    records = []
    for origin, row in eligible.iterrows():
        train = eligible.loc[eligible["target_week"].le(origin)]
        if len(train) < minimum_train:
            continue
        record = dict(origin=origin, target_week=row.target_week, n_train=len(train),
                      train_through=train.target_week.max(), actual=row.target,
                      persistence=row.admissions)
        for name, predictors in MODELS.items():
            x = np.column_stack([np.ones(len(train)), train[predictors].to_numpy()])
            coef, _, rank, _ = np.linalg.lstsq(x, train["target"].to_numpy(), rcond=None)
            if rank != x.shape[1]:
                raise ValueError(f"Rank-deficient {name} fit at {origin.date()}")
            record[name] = max(0.0, float(np.r_[1, row[predictors].to_numpy(dtype=float)] @ coef))
        records.append(record)
    if not records:
        raise ValueError("No eligible evaluation weeks")
    return pd.DataFrame(records).assign(minimum_sites=minimum_sites)


def main():
    weekly = pd.read_csv(ROOT / "data/processed/analytic_weekly.csv", parse_dates=["week_ending"])
    results = pd.concat([backtest(weekly, coverage) for coverage in (5, 10)], ignore_index=True)
    tables = ROOT / "outputs/tables"
    results.to_csv(tables / "two_week_estimates.csv", index=False)
    metrics = []
    for coverage, rows in results.groupby("minimum_sites"):
        for model in ["persistence", *MODELS]:
            errors = rows[model] - rows["actual"]
            metrics.append(dict(minimum_sites=coverage, model=model, n=len(rows),
                                mae=errors.abs().mean(), rmse=np.sqrt((errors**2).mean())))
    summary = pd.DataFrame(metrics)
    summary.to_csv(tables / "two_week_metrics.csv", index=False)
    print(summary.to_string(index=False))
    primary = results.loc[results.minimum_sites.eq(5)]
    fig, ax = plt.subplots(figsize=(10, 5))
    for col, label, color, style in [
        ("actual", "Observed", "#192d3e", "-"), ("persistence", "Carry-forward baseline", "#747d85", ":"),
        ("admissions_only", "Admissions-only regression", "#1265a3", "--"),
        ("admissions_plus_wastewater", "Admissions + wastewater", "#b64f0d", "-"),
    ]:
        ax.plot(primary.target_week, primary[col], label=label, color=color, linestyle=style, marker="o", ms=3)
    ax.set(title="Texas COVID-19 admissions: retrospective two-week estimates",
           ylabel="Weekly admissions per 100,000", xlabel="Target week ending")
    ax.legend(frameon=False, ncol=2, fontsize=9)
    ax.grid(axis="y", alpha=.2)
    fig.autofmt_xdate()
    fig.text(.02, .015, "CDC NWSS + NHSN frozen extract. Retrospective inputs assume observed week-end availability.",
             fontsize=8)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(ROOT / "outputs/figures/two_week_backtest.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    main()
