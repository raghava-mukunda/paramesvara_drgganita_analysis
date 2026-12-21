"""Pure numerical helpers for angular ephemeris validation."""
import numpy as np


def wrap180(angle):
    return (np.asarray(angle, dtype=float) + 180.0) % 360.0 - 180.0


def angular_separation(lon1_deg, lat1_deg, lon2_deg, lat2_deg):
    """Great-circle separation between two spherical directions, in degrees."""
    l1, b1, l2, b2 = np.deg2rad([lon1_deg, lat1_deg, lon2_deg, lat2_deg])
    cosd = np.sin(b1)*np.sin(b2) + np.cos(b1)*np.cos(b2)*np.cos(l1-l2)
    return np.rad2deg(np.arccos(np.clip(cosd, -1.0, 1.0)))


def metrics(error_deg):
    e = np.asarray(error_deg, dtype=float)
    e = e[np.isfinite(e)]
    if e.size == 0:
        raise ValueError("No finite residuals available")
    return {
        "n": int(e.size),
        "bias_deg": float(np.mean(e)),
        "mae_deg": float(np.mean(np.abs(e))),
        "rmse_deg": float(np.sqrt(np.mean(e**2))),
        "median_abs_deg": float(np.median(np.abs(e))),
        "max_abs_deg": float(np.max(np.abs(e))),
        "p95_abs_deg": float(np.percentile(np.abs(e), 95)),
    }
