"""Compare SAS calendar-lag output against all 48 Python reference rows."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

TABLES = Path(__file__).resolve().parents[1] / "outputs" / "tables"
KEYS = ["series", "minimum_sites", "lag_weeks"]
VALUES = ["n_weeks", "pearson_r"]


def reference():
    levels = pd.read_csv(TABLES / "coverage_sensitivity.csv").assign(series="level")
    changes = pd.read_csv(TABLES / "change_lag_correlations.csv").assign(
        series="change", minimum_sites=0
    )
    matched = pd.read_csv(TABLES / "matched_week_comparison.csv")
    matched = matched.melt(
        id_vars=["minimum_sites", "n_weeks"],
        value_vars=["same_week_r", "two_week_lead_r"],
        var_name="comparison",
        value_name="pearson_r",
    )
    matched["lag_weeks"] = matched["comparison"].map({"same_week_r": 0, "two_week_lead_r": 2})
    matched["series"] = "matched"
    return pd.concat([levels, changes, matched])[KEYS + VALUES]


def compare(actual, expected):
    actual = actual.rename(columns=str.lower).copy()
    actual["series"] = actual["series"].str.strip().str.lower()
    actual["pearson_r"] = pd.to_numeric(actual["pearson_r"].replace(".", np.nan), errors="raise")
    joined = expected.merge(actual, on=KEYS, suffixes=("_python", "_sas"),
                            how="outer", indicator=True, validate="one_to_one")
    if not joined["_merge"].eq("both").all():
        raise ValueError("SAS and Python result keys differ.")
    same_counts = joined["n_weeks_python"].eq(joined["n_weeks_sas"])
    same_estimates = np.isclose(joined["pearson_r_python"], joined["pearson_r_sas"],
                                atol=1e-8, rtol=0, equal_nan=True)
    if not (same_counts & same_estimates).all():
        raise ValueError(joined.loc[~(same_counts & same_estimates), KEYS + [
            "n_weeks_python", "n_weeks_sas", "pearson_r_python", "pearson_r_sas"
        ]].to_string(index=False))
    return len(joined)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sas_csv", type=Path)
    args = parser.parse_args()
    print(f"PASS: {compare(pd.read_csv(args.sas_csv), reference())} SAS/Python rows agree")
