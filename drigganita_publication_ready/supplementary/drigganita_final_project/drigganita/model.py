"""Source-parameterised Dṛggaṇita computation.

This module deliberately refuses to invent the historical epoch, mean-motion
constants, dhruvas, or apogees. Those values must be transcribed and checked
against K. V. Sarma's 1963 edition before the historical model is run.

The equation-parameter reconstruction below follows the numerical structure
explained by Sho Hirose (2021). Angles are degrees; sine radius R is 3437; the
sexagesimal parameter values are represented as decimal numbers in the same
units as the source table.
"""
from dataclasses import dataclass
import json
from pathlib import Path
import numpy as np

R = 3437.0

@dataclass(frozen=True)
class PlanetConstants:
    epoch_jd: float
    mean_longitude_at_epoch_deg: float
    mean_motion_deg_per_day: float
    slow_apogee_deg: float
    fast_apogee_deg: float
    slow_a: float
    slow_b: float
    fast_a: float
    fast_b: float


def load_constants(path, planet):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    entry = data.get(planet)
    if not entry or any(entry.get(k) is None for k in PlanetConstants.__annotations__):
        raise ValueError(
            f"Historical constants for {planet} are incomplete in {path}. "
            "Do not substitute modern JPL elements: transcribe the epoch, "
            "mean longitude, mean motion, dhruva-derived starting value, "
            "apogees and source parameters from the critical edition first."
        )
    return PlanetConstants(**entry)


def mean_longitude(jd, c: PlanetConstants):
    return (c.mean_longitude_at_epoch_deg + c.mean_motion_deg_per_day *
            (np.asarray(jd, dtype=float) - c.epoch_jd)) % 360.0


def _sexagesimal_sine(angle_deg):
    """Historical great-sine scale, R=3437 (not unit-radius sine)."""
    return R * np.sin(np.deg2rad(angle_deg))


def _equation_arc(anomaly_deg, a, b):
    """Hirose's reconstruction of the base/upright and divisor procedure.

    Returns a signed correction arc in degrees. The historical quadrant
    convention is handled by retaining the sign of the base sine and using
    the positive upright sine magnitude in the divisor correction.
    """
    k = np.asarray(anomaly_deg, dtype=float)
    base = _sexagesimal_sine(k)
    upright = _sexagesimal_sine(90.0 - (k % 90.0))
    divisor = a + upright / b
    p_base = 10.0 * base / divisor
    # Arc is obtained from the base/upright triangle, preserving quadrant sign.
    return np.rad2deg(np.arctan2(p_base, R + upright))


def true_longitude(jd, c: PlanetConstants):
    """Compute the source-parameterised two-epicycle longitude.

    Historical sequence: apply half slow and half fast equations, then apply
    the two full equations to the intermediate longitude. This is kept
    explicit so the sequence can be audited and altered if the edition's
    precise ordering/reading requires it.
    """
    mean = mean_longitude(jd, c)
    slow_anom = (mean - c.slow_apogee_deg) % 360.0
    fast_anom = (mean - c.fast_apogee_deg) % 360.0
    slow_half = _equation_arc(slow_anom, c.slow_a, c.slow_b) / 2.0
    fast_half = _equation_arc(fast_anom, c.fast_a, c.fast_b) / 2.0
    intermediate = (mean + slow_half + fast_half) % 360.0
    slow_full = _equation_arc((intermediate - c.slow_apogee_deg) % 360.0,
                              c.slow_a, c.slow_b)
    fast_full = _equation_arc((intermediate - c.fast_apogee_deg) % 360.0,
                              c.fast_a, c.fast_b)
    return (intermediate + slow_full + fast_full) % 360.0
