"""Optional re-download of Fornes Zenodo meter archives (CC-BY-4.0).

Processed 5-minute series under data/fornes/ are enough for TRL 5 pytest.
Use this script only when regenerating analysis from raw smart-switch CSVs.
"""
from __future__ import annotations

import hashlib
import sys
import urllib.request
from pathlib import Path

RECORDS = {
    "23099351": "https://zenodo.org/records/23099351/files",
    "23099489": "https://zenodo.org/records/23099489/files",
}


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data") / "fornes_raw"
    out.mkdir(parents=True, exist_ok=True)
    print("Fornes raw download helper.")
    print("Prefer the processed files already in data/fornes/ for reproducible TRL 5 tests.")
    print(f"Target directory: {out.resolve()}")
    print("Zenodo records:")
    for rid, base in RECORDS.items():
        print(f"  {rid}: {base}")
    print("Full file lists and MD5 hashes: data/fornes/manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
