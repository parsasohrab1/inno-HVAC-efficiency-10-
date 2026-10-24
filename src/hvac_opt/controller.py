"""Setpoint control: ASHRAE comfort band, time-of-day profile, peak-hour offset, occupancy setback, delay before setback."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Config:
    comfort_low: float = 22.0
    comfort_high: float = 24.0
    cooling_setpoint: float = 23.5
    peak_offset: float = 2.0          # cooling mode: raise the setpoint during peak hours (configurable, FR-07)
    peak_hours: tuple = (13, 17)
    setback_offset: float = 4.0       # unoccupied setback
    empty_delay_min: int = 15         # FR-14
    occupancy_start: float = 8.0      # scheduled start of occupancy (hour); the room is recovered before it (optimal start)
    recovery_lead_h: float = 2.5


def is_peak(hour, cfg):
    return cfg.peak_hours[0] <= hour % 24 < cfg.peak_hours[1]


def setpoint(hour, occupied_long_enough, cfg, peak_allowed=True):
    sp = cfg.cooling_setpoint
    if is_peak(hour, cfg) and peak_allowed:
        sp += cfg.peak_offset
    h = hour % 24
    recovering = cfg.occupancy_start - cfg.recovery_lead_h <= h < cfg.occupancy_start
    if not occupied_long_enough and not recovering:   # empty for longer than the delay -> low-power mode (not during pre-start recovery)
        sp += cfg.setback_offset
    return sp


def control_power_kw(zone, t_in, sp, deadband=0.3):
    """Proportional cooling demand (kW thermal) saturated to the plant capacity."""
    return float(np.clip((t_in - sp) / deadband, 0, 1) * zone.q_cool_max_kw)


def empty_for_minutes(occupied_series, i, dt_min):
    """Minutes the space has been continuously empty at sample i."""
    n = 0
    while i - n >= 0 and not occupied_series[i - n]:
        n += 1
    return n * dt_min
