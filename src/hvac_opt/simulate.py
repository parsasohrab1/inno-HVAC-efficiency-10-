"""Closed-loop day simulation: baseline (fixed 23.5 C all day) vs the controller."""
import numpy as np

from . import controller, savings, thermal


def run_day(zone=None, cfg=None, smart=True, dt_h=1 / 6, days=1):
    zone = zone or thermal.Zone(); cfg = cfg or controller.Config()
    n = int(24 * days / dt_h); hours = np.arange(n) * dt_h
    occ = thermal.occupancy_schedule(hours); t_out = thermal.outdoor_temp(hours)
    t_in = np.empty(n); q = np.empty(n); t_in[0] = 23.5
    for i in range(n):
        h = hours[i] % 24
        if smart:
            sp = controller.setpoint(h, controller.empty_for_minutes(occ, i, dt_h * 60) < cfg.empty_delay_min, cfg)
        else:
            sp = cfg.cooling_setpoint
        q[i] = controller.control_power_kw(zone, t_in[i], sp)
        if i + 1 < n:
            t_in[i + 1] = thermal.step(zone, t_in[i], t_out[i], q[i], occ[i], dt_h)
    return dict(hours=hours, t_in=t_in, q_kw=q, occ=occ, kwh=savings.electric_kwh(q, zone.cop, dt_h), peak_kw=savings.peak_kw(q, zone.cop, hours))
