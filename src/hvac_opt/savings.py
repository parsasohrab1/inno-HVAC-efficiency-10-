"""Energy and savings accounting (FR-15..FR-19)."""
import numpy as np


def electric_kwh(q_cool_kw, cop, dt_h):
    return float(np.sum(np.asarray(q_cool_kw, float)) / cop * dt_h)


def savings(baseline_kwh, optimised_kwh):
    saved = baseline_kwh - optimised_kwh
    return dict(saved_kwh=float(saved), saved_percent=float(100.0 * saved / baseline_kwh) if baseline_kwh else 0.0)


def peak_kw(q_cool_kw, cop, hours, peak=(13, 17)):
    h = np.asarray(hours, float) % 24; m = (h >= peak[0]) & (h < peak[1])
    return float(np.max(np.asarray(q_cool_kw, float)[m]) / cop) if m.any() else 0.0
