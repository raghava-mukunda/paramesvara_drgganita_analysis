"""LEGACY HYBRID DEMONSTRATOR — not used by the historical workflow.

Retained only for reproducibility of earlier experiments. The active historical model is historical_model.py.
modern fixed-J2000 Kepler elements supply mean geocentric input proxies;
Hirose's reconstructed Dṛggaṇita equation parameters and equations supply
the manda/śīghra corrections. The historical Kali epoch, dhruvas and mean
motions are not yet transcribed into historical_constants.json.
"""
from __future__ import annotations
import numpy as np

from drigganita.historical.equations import EquationParameters, slow_equation, fast_equation

# Hirose (2021), Table 5, printed p. 345.
PARAMETERS = {
    "Jupiter": {
        "slow": EquationParameters(a=114 + 17/60, b=-311.0),
        "fast": EquationParameters(a=50.0, b=1031.0),
    },
    "Saturn": {
        "slow": EquationParameters(a=84 + 13/60, b=-1586.0),
        "fast": EquationParameters(a=90 + 13/60, b=300.0),
    },
}

def _signed(magnitude: float, anomaly_deg: float) -> float:
    """Conventional sign from sin(anomaly); sign convention remains provisional."""
    s = np.sin(np.deg2rad(anomaly_deg))
    return float(np.sign(s) * magnitude)

def corrected_longitude(planet: str, mean_geocentric_longitude_deg: float,
                        slow_apogee_proxy_deg: float,
                        fast_apogee_proxy_deg: float,
                        radial_method: str = "approx") -> dict:
    """Apply half-corrections, recompute anomalies, then apply full corrections."""
    if planet not in PARAMETERS:
        raise ValueError("Only Jupiter and Saturn are parameterised by Hirose here.")
    if radial_method not in ("approx", "sqrt"):
        raise ValueError("radial_method must be 'approx' or 'sqrt'")

    p = PARAMETERS[planet]
    mean = float(mean_geocentric_longitude_deg) % 360.0
    slow0 = (mean - slow_apogee_proxy_deg) % 360.0
    fast0 = (mean - fast_apogee_proxy_deg) % 360.0

    sm0 = float(slow_equation(slow0, p["slow"]))
    sf0 = float(fast_equation(fast0, p["fast"], method=radial_method))
    intermediate = (mean + 0.5*_signed(sm0, slow0)
                    + 0.5*_signed(sf0, fast0)) % 360.0

    slow1 = (intermediate - slow_apogee_proxy_deg) % 360.0
    fast1 = (intermediate - fast_apogee_proxy_deg) % 360.0
    sm1 = float(slow_equation(slow1, p["slow"]))
    sf1 = float(fast_equation(fast1, p["fast"], method=radial_method))
    corrected = (intermediate + _signed(sm1, slow1)
                 + _signed(sf1, fast1)) % 360.0

    return {
        "mean_geocentric_proxy_deg": mean,
        "slow_anomaly_deg": slow1,
        "fast_anomaly_deg": fast1,
        "manda_correction_deg": _signed(sm1, slow1),
        "sighra_correction_deg": _signed(sf1, fast1),
        "drigganita_hybrid_lon_deg": corrected,
        "model_status": "Hirose equations with modern Kepler mean-element proxies",
    }
