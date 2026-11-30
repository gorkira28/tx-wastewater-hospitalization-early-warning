"""Fail-fast quality checks for inputs and derived outputs."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    ww = json.loads((ROOT / "data/raw/wastewater_tx.json").read_text(encoding="utf-8"))
    hosp = json.loads((ROOT / "data/raw/hospital_tx.json").read_text(encoding="utf-8"))
    assert ww and hosp, "Input downloads must not be empty"
    assert all(row.get("state_territory") == "tx" for row in ww)
    assert all(row.get("pcr_target_units") == "copies/l wastewater" for row in ww)
    assert all(row.get("jurisdiction") == "TX" for row in hosp)
    analytic = pd.read_csv(ROOT / "data/processed/analytic_weekly.csv")
    assert analytic["week_ending"].is_unique
    assert analytic["wastewater_signal_z"].notna().all()
    assert analytic["covid_admissions_per_100k"].notna().all()
    assert (analytic["sites_reporting"] > 0).all()
    assert len(analytic) >= 20, "Insufficient overlap for even a descriptive lag analysis"
    print(f"PASS: {len(ww):,} wastewater rows, {len(hosp):,} hospital rows, {len(analytic)} analytic weeks")

if __name__ == "__main__":
    main()
