"""Provisional Kali-epoch Dṛggaṇita mean and true longitude research model.

Historical inputs are transcribed from Dṛggaṇita Part I, chs. 1–3
(K. V. Sarma ed., 1963) and cross-checked against the decoded Part II
kaṭapayādi readings; equation parameters and computational reconstruction
follow Hirose (2021).

This module does NOT use JPL or modern Kepler elements to generate a
Dṛggaṇita prediction. Its ahargana/calendar mapping and signed true-longitude
sequence remain provisional pending source-critical verification.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

import numpy as np

from drigganita.historical.equations import (
    EquationParameters,
    slow_equation,
    fast_equation,
)

DEFAULT_CONSTANTS = Path(__file__).resolve().parents[1] / "historical_constants.json"
KALI_EPOCH_JD = 588465.5

def load_historical_constants(path: str | Path = DEFAULT_CONSTANTS) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    required = ("Sun", "Jupiter", "Saturn")
    for name in required:
        for key in ("revolutions", "civil_days", "dhruva_deg"):
            if key not in data[name]:
                raise ValueError(f"Missing {name}.{key} in {path}")
    return data

CONSTANTS = load_historical_constants()

def ahargana(jd, epoch_jd=KALI_EPOCH_JD):
    """Elapsed civil days from a supplied epoch.

    ``epoch_jd`` may be a scalar or an array broadcastable against ``jd``.
    Array epochs are needed by the epoch-calibration search, which evaluates
    many candidate starting epochs simultaneously.
    """
    return np.asarray(jd, dtype=float) - np.asarray(epoch_jd, dtype=float)

def mean_longitude(planet: str, jd, constants: dict = CONSTANTS, epoch_jd: float = KALI_EPOCH_JD):
    """Mean sidereal longitude from revolutions/day, dhruva and bija correction."""
    if planet not in constants:
        raise ValueError(f"No historical mean-motion constants for {planet}")
    c = constants[planet]
    days = ahargana(jd, epoch_jd=epoch_jd)
    base_rate = 360.0 * float(c["revolutions"]) / float(c["civil_days"])
    corr = c.get("long_period_correction", {})
    correction_rate = (
        int(corr.get("direction", 0))
        * float(corr.get("arcseconds", 0.0))
        / 3600.0
        / float(corr.get("every_days", np.inf))
    )
    return (float(c["dhruva_deg"]) + days * (base_rate + correction_rate)) % 360.0

def _quadrant(anomaly_deg: float) -> int:
    return int((float(anomaly_deg) % 360.0) // 90.0)

def _manda_sign(anomaly_deg: float) -> float:
    """Signed manda longitude correction from the eccentric-circle geometry.

    With anomaly measured forward from mandocca, the eccentric centre is
    displaced toward the apogee. The true radius is therefore rotated
    backward relative to the mean radius in the first half-revolution and
    forward in the second: (−, −, +, +). This is continuous at 90°/270°
    and changes sign only where the base sine vanishes (0°/180°).
    """
    return (-1.0, -1.0, +1.0, +1.0)[_quadrant(anomaly_deg)]

def _sighra_sign(anomaly_deg: float) -> float:
    """Signed śīghra longitude correction for the superior-planet branch.

    The mean fast anomaly is κσ = mean-planet − mean-Sun. In the Dṛggaṇita
    construction the fast epicycle correction is applied in the same signed
    longitude sense as the manda displacement for the superior-planet class: it
    decreases longitude over the first half-turn and increases it over the
    second. Its magnitude is the positive arc reconstructed by Hirose §3.8.
    Thus the sign is (−,−,+,+), continuous at 90° and 270°.
    """
    return (-1.0, -1.0, +1.0, +1.0)[_quadrant(anomaly_deg)]

def _planet_parameters(planet: str, constants: dict):
    p = constants["equation_parameters"][planet]
    return (
        EquationParameters(**p["manda"]),
        EquationParameters(**p["sighra"]),
    )

def true_longitude(
    planet: str,
    jd,
    constants: dict = CONSTANTS,
    radial_method: Literal["approx", "sqrt"] = "approx",
    return_components: bool = False,
    epoch_jd: float = KALI_EPOCH_JD,
):
    """Compute provisional geocentric true longitude for Jupiter or Saturn.

    Sequence follows Dṛggaṇita I.3.18–22 for the superior-planet class
    (Mars, Jupiter, Saturn):
      1. derive mean planet from Kali ahargana and dhruva;
      2. apply half manda and half sighra corrections to form the intermediate;
      3. recompute the manda anomaly and apply the full manda correction;
      4. from that manda-corrected longitude, recompute the sighra anomaly
         and apply the full sighra correction.

    This preserves the sequential dependency in I.3.18–19. It is not the
    alternative fast-first sequence that I.3.20–21 assigns to Mercury/Venus.
    Signed corrections are obtained from the positive base/upright great-sines
    (I.3.4cd–5ab; Hirose §3.2) and the orientation of the epicycle displacement:
    for the superior-planet branch both longitude corrections have sign
    (−,−,+,+) over the four successive quadrants.
    These sign functions are continuous across 90° and 270°; they reverse
    only at 0° and 180°, where the base sine and equation vanish.
    """
    if planet not in ("Jupiter", "Saturn"):
        raise ValueError("This historical true-longitude implementation covers Jupiter and Saturn.")
    if radial_method not in ("approx", "sqrt"):
        raise ValueError("radial_method must be 'approx' or 'sqrt'")

    jd_arr = np.asarray(jd, dtype=float)
    mean = mean_longitude(planet, jd_arr, constants, epoch_jd=epoch_jd)
    sun_mean = mean_longitude("Sun", jd_arr, constants, epoch_jd=epoch_jd)
    manda_apogee = float(constants[planet]["manda_apogee_deg"])
    manda, sighra = _planet_parameters(planet, constants)

    def correction_at(lon):
        km = (lon - manda_apogee) % 360.0
        ks = (lon - sun_mean) % 360.0
        mm = np.vectorize(lambda x: float(slow_equation(float(x), manda)))(km)
        ss = np.vectorize(lambda x: float(fast_equation(float(x), sighra, method=radial_method)))(ks)
        sm = np.vectorize(_manda_sign)(km)
        sg = np.vectorize(_sighra_sign)(ks)
        return mm * sm, ss * sg, km, ks

    # Vectorized two-stage correction.
    m1, s1, km0, ks0 = correction_at(mean)
    intermediate = (mean + 0.5*m1 + 0.5*s1) % 360.0
    # I.3.18–19: Jupiter/Saturn use the slow-first branch. The śīghra
    # anomaly is therefore recomputed after the full manda correction.
    km1 = (intermediate - manda_apogee) % 360.0
    m2_mag = np.vectorize(lambda x: float(slow_equation(float(x), manda)))(km1)
    m2 = m2_mag * np.vectorize(_manda_sign)(km1)
    manda_corrected = (intermediate + m2) % 360.0

    ks1 = (manda_corrected - sun_mean) % 360.0
    s2_mag = np.vectorize(lambda x: float(fast_equation(float(x), sighra, method=radial_method)))(ks1)
    s2 = s2_mag * np.vectorize(_sighra_sign)(ks1)
    true = (manda_corrected + s2) % 360.0

    if return_components:
        return {
            "ahargana_days": ahargana(jd_arr, epoch_jd=epoch_jd),
            "mean_longitude_deg": mean,
            "mean_sun_longitude_deg": sun_mean,
            "manda_anomaly_initial_deg": km0,
            "sighra_anomaly_initial_deg": ks0,
            "manda_half_correction_deg": 0.5*m1,
            "sighra_half_correction_deg": 0.5*s1,
            "intermediate_longitude_deg": intermediate,
            "manda_anomaly_final_deg": km1,
            "manda_full_correction_deg": m2,
            "manda_corrected_longitude_deg": manda_corrected,
            "sighra_anomaly_final_deg": ks1,
            "sighra_full_correction_deg": s2,
            "true_longitude_deg": true,
        }
    return true

def predict_jupiter_saturn(jd, constants: dict = CONSTANTS, radial_method="approx"):
    """Return a dictionary of independent historical predictions for both planets."""
    return {
        p: true_longitude(p, jd, constants, radial_method=radial_method)
        for p in ("Jupiter", "Saturn")
    }
