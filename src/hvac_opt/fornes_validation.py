"""Fornes (Spain) public-building HVAC meter validation for TRL 5.

Uses open WeForming Demo 5 smart-switch measurements (Zenodo 23099351 /
23099489, CC-BY-4.0) for a town hall and a public nursery. Processed
5-minute power series shipped under data/fornes/; raw Zenodo downloads are
optional via scripts/download_fornes.py.

TRL 5 scope: schedule/standby analysis and daily baselines in a relevant
building-services environment. No closed-loop BMS intervention was applied,
so realised control savings are not claimed.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "fornes"
STANDBY_W = 20.0
WINDOWS = {"07-15": (7, 15), "07-18": (7, 18), "07-22": (7, 22)}

# Manuscript / results.json golden values (honest, previously computed).
GOLDEN = {
    "Town hall": {
        "days": 176,
        "energy_kwh": 253.0,
        "standby_share_pct": 6.2,
        "windows": {
            "07-15": {"standby_cut_pct": 4.8, "all_off_outside_pct": 45.4},
            "07-22": {"standby_cut_pct": 3.5, "all_off_outside_pct": 13.3},
        },
        "forecast_mae": {"last week": 1.13, "random forest": 1.48},
    },
    "Nursery": {
        "days": 211,
        "energy_kwh": 345.1,
        "standby_share_pct": 2.3,
        "windows": {
            "07-15": {"standby_cut_pct": 1.7, "all_off_outside_pct": 41.0},
            "07-22": {"standby_cut_pct": 1.3, "all_off_outside_pct": 10.3},
        },
        "forecast_mae": {"last week": 1.33, "random forest": 1.80},
    },
}


def data_dir() -> Path:
    return DATA_DIR


def load_results_json(path: Path | None = None) -> dict:
    p = path or (DATA_DIR / "results.json")
    if not p.exists():
        raise FileNotFoundError(f"Fornes results missing: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def load_building_power(building: str) -> pd.DataFrame:
    tag = building.replace(" ", "_")
    p = DATA_DIR / f"power5min_{tag}.csv.gz"
    if not p.exists():
        raise FileNotFoundError(f"Missing processed power series: {p}")
    return pd.read_csv(p, index_col=0, parse_dates=True)


def schedule_bounds(power: pd.DataFrame, standby_w: float = STANDBY_W) -> Dict:
    """Recompute standby share and schedule upper bounds from 5-min power (W)."""
    X = power.dropna()
    if X.empty:
        raise ValueError("Empty power frame")
    day = X.index.normalize()
    hour = X.index.hour
    wkend = X.index.dayofweek >= 5
    # kWh per 5-minute interval across meters
    tot = X.sum(axis=1) / 12000.0
    standby = X.where(X < standby_w, 0).sum(axis=1) / 12000.0

    def share(x: pd.Series) -> float:
        return round(float(x.sum() / tot.sum() * 100.0), 1)

    out = {
        "days": int(day.nunique()),
        "energy_kwh": round(float(tot.sum()), 1),
        "standby_share_pct": share(standby),
        "weekend_share_pct": share(tot.where(wkend, 0)),
        "windows": {},
    }
    for name, (a, z) in WINDOWS.items():
        outside = wkend | (hour < a) | (hour >= z)
        idle = standby.where(outside, 0)
        off = tot.where(outside, 0)
        out["windows"][name] = {
            "standby_cut_pct": share(idle),
            "all_off_outside_pct": share(off),
        }
    return out


def validate_building(building: str, tol_pct: float = 0.6) -> Tuple[dict, dict]:
    """Recompute bounds and compare to golden manuscript numbers."""
    power = load_building_power(building)
    computed = schedule_bounds(power)
    golden = GOLDEN[building]
    checks = {
        "days": abs(computed["days"] - golden["days"]) <= 2,
        "energy_kwh": abs(computed["energy_kwh"] - golden["energy_kwh"]) <= tol_pct,
        "standby_share_pct": abs(computed["standby_share_pct"] - golden["standby_share_pct"]) <= tol_pct,
        "all_off_07_15": abs(
            computed["windows"]["07-15"]["all_off_outside_pct"]
            - golden["windows"]["07-15"]["all_off_outside_pct"]
        )
        <= tol_pct,
        "all_off_07_22": abs(
            computed["windows"]["07-22"]["all_off_outside_pct"]
            - golden["windows"]["07-22"]["all_off_outside_pct"]
        )
        <= tol_pct,
        "standby_cut_07_15": abs(
            computed["windows"]["07-15"]["standby_cut_pct"]
            - golden["windows"]["07-15"]["standby_cut_pct"]
        )
        <= tol_pct,
    }
    return computed, checks


def persistence_beats_trained(results: dict | None = None) -> Dict[str, bool]:
    """Daily last-week persistence should beat ridge/RF MAE in both buildings."""
    r = results or load_results_json()
    out = {}
    for b, block in r["forecast"].items():
        mae = block["mae_kwh"]
        out[b] = mae["last week"] <= min(mae["ridge degree-day"], mae["random forest"])
    return out


def trl5_summary() -> dict:
    """Compact evidence dict for docs / CI reporting."""
    r = load_results_json()
    buildings = {}
    for name in ("Town hall", "Nursery"):
        computed, checks = validate_building(name)
        buildings[name] = {"computed": computed, "checks_pass": all(checks.values()), "checks": checks}
    return {
        "level": 5 if all(b["checks_pass"] for b in buildings.values()) else 4,
        "environment": "Fornes public buildings, Zenodo WeForming Demo 5 meters",
        "period": r["settings"]["period"],
        "buildings": buildings,
        "persistence_beats_trained": persistence_beats_trained(r),
        "gaps": [
            "No closed-loop BMS / actuator intervention (no realised control saving).",
            "Opening hours assumed (dataset has no occupancy schedule).",
            "Two buildings, seven months; not a multi-climate generalisation study.",
        ],
    }
