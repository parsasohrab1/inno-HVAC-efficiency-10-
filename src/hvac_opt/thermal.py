"""SYNTHETIC single-zone RC thermal model and cooling plant (illustrative parameters) used to validate the controller in the lab."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Zone:
    c_kj_k: float = 40000.0          # thermal capacity
    ua_kw_k: float = 1.2             # envelope conductance
    q_cool_max_kw: float = 25.0      # maximum cooling capacity
    cop: float = 3.0
    gain_kw_occupied: float = 4.0    # internal gains when occupied
    gain_kw_empty: float = 0.8


def outdoor_temp(hours, mean=36.0, swing=7.0):
    h = np.asarray(hours, float) % 24
    return mean + swing * np.sin(2 * np.pi * (h - 9) / 24)


def occupancy_schedule(hours, start=8, end=17, weekday_mask=None):
    h = np.asarray(hours, float) % 24
    return ((h >= start) & (h < end)).astype(bool)


def step(zone, t_in, t_out, q_cool_kw, occupied, dt_h=1 / 6):
    gain = zone.gain_kw_occupied if occupied else zone.gain_kw_empty
    dT = (zone.ua_kw_k * (t_out - t_in) + gain - q_cool_kw) * dt_h * 3600 / zone.c_kj_k
    return t_in + dT
