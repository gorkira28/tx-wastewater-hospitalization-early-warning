"""Check the SAS comparison contract using independent date-keyed arithmetic."""
import csv
from datetime import date, timedelta
from pathlib import Path
from statistics import correlation

import pandas as pd
import pytest

from src.compare_sas import KEYS, VALUES, compare, reference


def test_calendar_contract_and_mismatch_detection():
    path = Path(__file__).resolve().parents[1] / "data/processed/analytic_weekly.csv"
    with path.open(newline="", encoding="utf-8") as stream:
        weekly = {
            date.fromisoformat(r["week_ending"]): (
                float(r["wastewater_signal_z"]), float(r["covid_admissions_per_100k"]),
                int(r["sites_reporting"]),
            )
            for r in csv.DictReader(stream)
        }
    week = timedelta(days=7)
    changes = {
        day: (x - weekly[day - week][0], y - weekly[day - week][1], sites)
        for day, (x, y, sites) in weekly.items() if day - week in weekly
    }
    expected = reference()
    rows = []
    for series, minimum, lag in expected[KEYS].itertuples(index=False, name=None):
        observations = changes if series == "change" else weekly
        pairs = [
            (x, observations[day + lag * week][1])
            for day, (x, _, sites) in observations.items()
            if sites >= minimum and day + lag * week in observations
            and (series != "matched" or day + 2 * week in observations)
        ]
        rows.append((series, minimum, lag, len(pairs), correlation(*zip(*pairs))))
    independent = pd.DataFrame(rows, columns=KEYS + VALUES)
    assert compare(independent, expected) == 48
    independent.loc[0, "n_weeks"] -= 1
    with pytest.raises(ValueError, match="n_weeks_python"):
        compare(independent, expected)
