import numpy as np
import pytest

from hvac_opt import controller, demand_response as dr, savings, simulate, thermal


def test_peak_hours_raise_setpoint_and_setback_when_empty():
    cfg = controller.Config()
    assert controller.setpoint(10, True, cfg) == cfg.cooling_setpoint
    assert controller.setpoint(14, True, cfg) == cfg.cooling_setpoint + cfg.peak_offset
    assert controller.setpoint(10, False, cfg) == cfg.cooling_setpoint + cfg.setback_offset
    assert controller.setpoint(14, True, cfg, peak_allowed=False) == cfg.cooling_setpoint


def test_no_setback_during_pre_start_recovery():
    cfg = controller.Config()
    assert controller.setpoint(6.5, False, cfg) == cfg.cooling_setpoint and controller.setpoint(3, False, cfg) == cfg.cooling_setpoint + cfg.setback_offset


def test_empty_delay_counts_minutes():
    occ = np.array([True, True, False, False, False]); assert controller.empty_for_minutes(occ, 4, 10) == 30


def test_controller_saves_energy_and_lowers_peak_vs_fixed_setpoint():
    base = simulate.run_day(smart=False); smart = simulate.run_day(smart=True)
    s = savings.savings(base["kwh"], smart["kwh"])
    assert s["saved_percent"] > 5.0 and smart["peak_kw"] <= base["peak_kw"]


def test_comfort_kept_when_occupied_outside_peak():
    r = simulate.run_day(smart=True); h = r["hours"] % 24
    ok = r["occ"] & (h < 13)                                                 # occupied, before the peak window (the peak offset leaves the band by design)
    assert np.all(r["t_in"][ok] <= 24.5) and np.all(r["t_in"][ok] >= 22.0)


def test_demand_response_authorisation_and_user_priority():
    c = dr.DRController()
    assert c.command("raise_setpoint", 2.0) == 0.0                         # not authorised
    c.authorise("ministry"); assert c.command("raise_setpoint", 2.0) == 2.0
    c.user_set_override(True); assert c.command("raise_setpoint", 2.0) == 0.0
    kinds = [e[0] for e in c.log]
    assert kinds == ["rejected_no_authorisation", "authorised", "applied", "override_on", "ignored_user_override"]


def test_savings_arithmetic():
    assert savings.savings(200.0, 150.0) == {"saved_kwh": 50.0, "saved_percent": 25.0}
    assert savings.electric_kwh([30, 30], 3.0, 0.5) == pytest.approx(10.0)


def test_thermal_step_heats_without_cooling():
    z = thermal.Zone(); t = 23.0
    for _ in range(60): t = thermal.step(z, t, 40.0, 0.0, True)
    assert t > 23.0
