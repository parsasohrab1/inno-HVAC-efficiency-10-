"""TRL 5 tests: Fornes public-building meter validation (predeclared golden numbers)."""
import pytest

from hvac_opt.fornes_validation import (
    GOLDEN,
    load_results_json,
    persistence_beats_trained,
    trl5_summary,
    validate_building,
)


@pytest.mark.parametrize("building", ["Town hall", "Nursery"])
def test_recomputed_bounds_match_manuscript(building):
    computed, checks = validate_building(building)
    assert all(checks.values()), f"{building} checks failed: {checks}; computed={computed}"
    g = GOLDEN[building]
    assert computed["days"] == pytest.approx(g["days"], abs=2)
    assert computed["energy_kwh"] == pytest.approx(g["energy_kwh"], abs=0.6)
    assert computed["standby_share_pct"] == pytest.approx(g["standby_share_pct"], abs=0.6)
    assert computed["windows"]["07-15"]["all_off_outside_pct"] == pytest.approx(
        g["windows"]["07-15"]["all_off_outside_pct"], abs=0.6
    )


def test_results_json_coherent_with_golden():
    r = load_results_json()
    for building, g in GOLDEN.items():
        b = r["buildings"][building]
        assert b["days"] == g["days"]
        assert b["energy_kwh"] == g["energy_kwh"]
        assert b["standby_share_pct"] == g["standby_share_pct"]
        assert b["windows"]["07-15"]["standby_cut_pct"] == g["windows"]["07-15"]["standby_cut_pct"]
        assert b["windows"]["07-15"]["all_off_outside_pct"] == g["windows"]["07-15"]["all_off_outside_pct"]


def test_persistence_beats_trained_models():
    flags = persistence_beats_trained()
    assert flags["Town hall"] and flags["Nursery"]


def test_trl5_summary_claims_level_5():
    s = trl5_summary()
    assert s["level"] == 5
    assert "Fornes" in s["environment"]
    assert len(s["gaps"]) >= 2
