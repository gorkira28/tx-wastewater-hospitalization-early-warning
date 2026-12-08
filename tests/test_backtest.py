import pandas as pd
import pytest
from scipy.linalg import lstsq

from src.backtest import ROOT, backtest


def test_exact_calendar_and_training_cutoff():
    weekly = pd.read_csv(ROOT / "data/processed/analytic_weekly.csv", parse_dates=["week_ending"])
    for coverage in (5, 10):
        rows = backtest(weekly, coverage)
        assert rows.target_week.sub(rows.origin).eq(pd.Timedelta(days=14)).all()
        assert rows.train_through.le(rows.origin).all()
        dated = weekly.set_index("week_ending").to_dict("index")
        for row in rows.itertuples():
            design, targets = [], []
            for date, record in dated.items():
                target = date + pd.Timedelta(days=14)
                if target in dated and target <= row.origin and record["sites_reporting"] >= coverage:
                    design.append([1, record["covid_admissions_per_100k"], record["wastewater_signal_z"]])
                    targets.append(dated[target]["covid_admissions_per_100k"])
            origin = dated[row.origin]
            features = [1, origin["covid_admissions_per_100k"], origin["wastewater_signal_z"]]
            assert row.n_train == len(targets)
            for width, estimate in [(2, row.admissions_only), (3, row.admissions_plus_wastewater)]:
                coefficients = lstsq([x[:width] for x in design], targets, lapack_driver="gelsy")[0]
                assert estimate == pytest.approx(max(0, coefficients @ features[:width]), abs=1e-10)
