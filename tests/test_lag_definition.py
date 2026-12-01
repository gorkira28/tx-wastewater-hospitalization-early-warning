import numpy as np
import pandas as pd
from src.analysis import lag_table

def test_positive_lag_means_wastewater_leads():
    x = pd.Series(np.random.default_rng(42).normal(size=20))
    df = pd.DataFrame({"week_ending": pd.date_range("2026-04-18", periods=20, freq="W-SAT"),
                       "wastewater_signal_z": x, "covid_admissions_per_100k": x.shift(1)})
    result = lag_table(df)
    best = result.loc[result["pearson_r"].idxmax()]
    assert best["lag_weeks"] == 1
    assert best["pearson_r"] > .99

    # Removing a week must not bring its two neighbors into a one-week pair.
    with_gap = lag_table(df.drop(index=8)).set_index("lag_weeks")
    assert with_gap.loc[1, "n_weeks"] == 17
    assert with_gap.loc[1, "pearson_r"] > .99
