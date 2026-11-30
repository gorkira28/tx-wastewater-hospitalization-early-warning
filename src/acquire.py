"""Download the two CDC datasets used in this project through Socrata APIs."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

DATASETS = {
    "wastewater_tx": {
        "id": "j9g8-acpt",
        "where": "state_territory='tx' AND pcr_target_units='copies/l wastewater'",
    },
    "hospital_tx": {"id": "vdzy-6i9v", "where": "jurisdiction='TX'"},
}


def fetch_all(dataset_id: str, where: str, limit: int = 50000) -> list[dict]:
    rows: list[dict] = []
    offset = 0
    while True:
        query = urlencode({"$where": where, "$limit": limit, "$offset": offset})
        with urlopen(f"https://data.cdc.gov/resource/{dataset_id}.json?{query}") as response:
            page = json.load(response)
        rows.extend(page)
        if len(page) < limit:
            return rows
        offset += limit


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, config in DATASETS.items():
        rows = fetch_all(config["id"], config["where"])
        path = RAW / f"{name}.json"
        path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        manifest[name] = {
            **config,
            "rows": len(rows),
            "api": f"https://data.cdc.gov/resource/{config['id']}.json",
        }
        print(f"Wrote {len(rows):,} rows to {path.relative_to(ROOT)}")
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
