import numpy as np
import pandas as pd
from src.analysis import lag_table

def test_positive_lag_means_wastewater_leads():
    x = pd.Series(np.random.default_rng(42).normal(size=20))
    df = pd.DataFrame({"wastewater_signal_z": x, "covid_admissions_per_100k": x.shift(1)})
    result = lag_table(df)
    best = result.loc[result["pearson_r"].idxmax()]
    assert best["lag_weeks"] == 1
    assert best["pearson_r"] > .99
