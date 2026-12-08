"""Check every SAS forecast, date, fold size and observed outcome against Python."""
import argparse
from pathlib import Path

import pandas as pd

from backtest import ROOT


def read_estimates(path):
    data = pd.read_csv(path).rename(columns=str.lower)
    return data.sort_values(["minimum_sites", "origin"]).reset_index(drop=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sas_csv", type=Path)
    args = parser.parse_args()
    expected = read_estimates(ROOT / "outputs/tables/two_week_estimates.csv")
    actual = read_estimates(args.sas_csv)
    pd.testing.assert_frame_equal(expected, actual[expected.columns], check_dtype=False,
                                  check_exact=False, atol=1e-8, rtol=0)
    print(f"PASS: {len(expected)} supplied estimate rows match the Python reference")
