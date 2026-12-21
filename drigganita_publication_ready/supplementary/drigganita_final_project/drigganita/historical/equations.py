"""Historical Dṛggaṇita equation engine based on Hirose (2021).

Angles are degrees. Sines/results/divisors use the historical sexagesimal
great-sine radius. Table 3 of Hirose gives Mādhava sine values at 3°45'
intervals; interpolation is linear, as in Hirose's reconstruction.

Scope: equation magnitudes and table reproduction. The final signed longitude
correction convention is kept explicit and configurable: do not infer a
historical sign rule from the unsigned equation tables alone.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
from typing import Literal

import numpy as np

R = 3437 + 44/60 + 48/3600

# Hirose (2021), Table 3: arc degrees and great-sine values (R units),
# the latter transcribed to sexagesimal seconds.
_MADHAVA_ARCS_DEG = np.arange(1, 25, dtype=float) * 3.75
_MADHAVA_SINES_SEX = (
    "224;50,22", "448;42,58", "670;40,16", "889;45,15",
    "1105;01,39", "1315;34,07", "1520;28,35", "1718;52,24",
    "1909;54,35", "2092;46,03", "2266;39,50", "2430;51,15",
    "2584;38,06", "2727;20,52", "2858;22,55", "2977;10,34",
    "3083;13,17", "3176;03,50", "3255;18,22", "3320;36,30",
    "3371;41,29", "3408;20,11", "3430;23,11", "3437;44,48",
)

def _sexagesimal_to_decimal(value: str) -> float:
    degrees, rest = value.split(";")
    minutes, seconds = rest.split(",")
    return int(degrees) + int(minutes)/60 + int(seconds)/3600

_MADHAVA_SINES = np.array([_sexagesimal_to_decimal(x) for x in _MADHAVA_SINES_SEX])

def _linear_interp_extrap(x: float, xp: np.ndarray, fp: np.ndarray) -> float:
    """Linear interpolation; below first entry use origin-to-first-entry slope."""
    x = float(x)
    if x < xp[0]:
        return x * float(fp[0]) / float(xp[0])
    if x > xp[-1]:
        return float(fp[-1] + (x-xp[-1]) *
                     (fp[-1]-fp[-2])/(xp[-1]-xp[-2]))
    return float(np.interp(x, xp, fp))

def mahajyā_from_arc(arc_deg: float) -> float:
    """Mādhava great sine from arc, linearly interpolated."""
    x = abs(float(arc_deg)) % 360.0
    if x > 180.0:
        x = 360.0 - x
    if x > 90.0:
        x = 180.0 - x
    return _linear_interp_extrap(x, _MADHAVA_ARCS_DEG, _MADHAVA_SINES)

def arc_from_mahajyā(sine_value: float) -> float:
    """Inverse Mādhava table: arc in degrees for a nonnegative great sine."""
    x = min(max(float(sine_value), 0.0), R)
    return _linear_interp_extrap(x, _MADHAVA_SINES, _MADHAVA_ARCS_DEG)

def sexagesimal_parameter(degrees: int, minutes: int = 0,
                          seconds: int = 0) -> float:
    return degrees + minutes/60 + seconds/3600

@dataclass(frozen=True)
class EquationParameters:
    a: float
    b: float

@dataclass(frozen=True)
class EquationIntermediates:
    quadrant: int
    reduced_anomaly_deg: float
    base_sine: float
    upright_sine: float
    corrected_divisor: float
    base_result: float
    upright_result: float
    radial_distance: float | None
    equation_arc_deg: float

def quadrant_components(anomaly_deg: float) -> tuple[int, float, float, float]:
    """Return quadrant index, reduced anomaly, positive base sine, upright sine.

    Following DG 1.3.4cd–5ab as interpreted by Hirose §3.2: in odd quadrants
    base/upright correspond to elapsed/to-come portions; in even quadrants
    the assignments reverse. The reduced anomaly is the acute distance from
    the relevant quadrant boundary. For table generation, anomaly_deg may be
    supplied directly as the reduced first-quadrant anomaly.
    """
    angle = float(anomaly_deg) % 360.0
    q = int(angle // 90.0)
    u = angle - 90.0*q
    # Base is the great sine of the portion defined as the base in the verse.
    # Odd quadrants: elapsed portion; even quadrants: remaining portion.
    reduced = u if q in (0, 2) else 90.0-u
    base = mahajyā_from_arc(reduced)
    upright = mahajyā_from_arc(90.0-reduced)
    return q, reduced, base, upright

def _components_for_table_anomaly(reduced_anomaly_deg: float):
    """First-quadrant reduced anomaly used by Hirose's six-degree tables."""
    k = abs(float(reduced_anomaly_deg))
    if not 0.0 <= k <= 90.0:
        raise ValueError("Table anomaly must be between 0 and 90 degrees")
    return mahajyā_from_arc(k), mahajyā_from_arc(90.0-k)

def corrected_divisor(base_sine: float, p: EquationParameters) -> float:
    """h = a + Sin(kappa)/b; Sin(kappa) is the positive base great sine."""
    h = p.a + base_sine / p.b
    if h <= 0:
        raise ValueError(f"Non-positive corrected divisor {h}")
    return h

def base_upright_results(base_sine: float, upright_sine: float,
                         p: EquationParameters) -> tuple[float, float, float]:
    """DG 1.3.12cd: multiply both great sines by 10 and divide by h."""
    h = corrected_divisor(base_sine, p)
    return 10.0*base_sine/h, 10.0*upright_sine/h, h

def slow_equation(anomaly_deg: float, p: EquationParameters,
                  *, table_reduced_anomaly: bool = False,
                  return_intermediates: bool = False):
    """Manda equation arc, DG 1.3.12cd–13; Hirose §3.7, eqs. (12)–(13)."""
    if table_reduced_anomaly:
        q = 0
        k = float(anomaly_deg)
        base, upright = _components_for_table_anomaly(k)
    else:
        q, k, base, upright = quadrant_components(anomaly_deg)
    pb, pu, h = base_upright_results(base, upright, p)
    # The historical verse says the base result is converted into an arc.
    arc = arc_from_mahajyā(pb)
    result = EquationIntermediates(q, k, base, upright, h, pb, pu, None, arc)
    return result if return_intermediates else arc

def radial_distance_exact(pb: float, pu: float, quadrant: int) -> float:
    """DG 1.3.15cd–16ab; Hirose eq. (16).

    Upright result is subtracted in quadrants II and III, added in I and IV.
    """
    d = R - pu if quadrant in (1, 2) else R + pu
    return math.hypot(pb, d)

def radial_distance_approx(pb: float, pu: float, quadrant: int) -> float:
    """Historical non-square-root construction, DG 1.3.16cd–18ab; Hirose eq. (18)."""
    d = R - pu if quadrant in (1, 2) else R + pu
    q1 = (pb*pb/2.0) / d
    corrected = d + q1
    q2 = (q1*q1/2.0 + q1/34.0) / corrected
    return corrected - q2

def fast_equation(anomaly_deg: float, p: EquationParameters,
                  method: Literal["sqrt", "approx"] = "sqrt",
                  *, table_reduced_anomaly: bool = False,
                  table_radial_branch: Literal["add", "subtract"] | None = None,
                  return_intermediates: bool = False):
    """Śīghra equation arc, DG 1.3.14ab–19; Hirose §3.8, eqs. (14)–(19).

    For equation-table reproduction, specify table_reduced_anomaly=True and
    table_radial_branch='add'/'subtract'. The two branches correspond to the
    two fast-table hemispheres in Hirose Tables 8–12.
    """
    if method not in ("sqrt", "approx"):
        raise ValueError("method must be 'sqrt' or 'approx'")
    if table_reduced_anomaly:
        if table_radial_branch not in ("add", "subtract"):
            raise ValueError("Table mode requires table_radial_branch='add' or 'subtract'")
        q = 0 if table_radial_branch == "add" else 1
        k = float(anomaly_deg)
        base, upright = _components_for_table_anomaly(k)
    else:
        q, k, base, upright = quadrant_components(anomaly_deg)
    pb, pu, h = base_upright_results(base, upright, p)
    if table_reduced_anomaly:
        # The table's two series represent the two radial-distance sign cases.
        d = R + pu if table_radial_branch == "add" else R - pu
        if method == "sqrt":
            radius = math.hypot(pb, d)
        else:
            q1 = pb*pb/(2.0*d)
            corrected = d + q1
            q2 = (q1*q1/2.0 + q1/34.0)/corrected
            radius = corrected - q2
    else:
        radius = (radial_distance_exact(pb, pu, q) if method == "sqrt"
                  else radial_distance_approx(pb, pu, q))
    sine_equation = pb * R / radius
    arc = arc_from_mahajyā(sine_equation)
    result = EquationIntermediates(q, k, base, upright, h, pb, pu, radius, arc)
    return result if return_intermediates else arc

def two_stage_true_longitude(mean_longitude_deg: float,
                             slow_apogee_deg: float,
                             fast_apogee_deg: float,
                             slow: EquationParameters,
                             fast: EquationParameters,
                             *,
                             slow_sign,
                             fast_sign,
                             radial_method: Literal["sqrt", "approx"] = "approx") -> float:
    """Two-stage correction with explicit caller-supplied sign conventions.

    Hirose §3.1 describes half-slow + half-fast, followed by full corrections
    recomputed at the intermediate longitude. The unsigned tables do not
    determine the sign convention by themselves; callers must supply
    slow_sign(anomaly_deg) and fast_sign(anomaly_deg), each returning +/-1.
    This prevents silently embedding an unverified sign rule.
    """
    mean = float(mean_longitude_deg) % 360.0
    sm = (mean - slow_apogee_deg) % 360.0
    sf = (mean - fast_apogee_deg) % 360.0
    mu1 = float(slow_equation(sm, slow)) * float(slow_sign(sm))
    sig1 = float(fast_equation(sf, fast, radial_method)) * float(fast_sign(sf))
    half = (mean + 0.5*mu1 + 0.5*sig1) % 360.0

    sm2 = (half - slow_apogee_deg) % 360.0
    sf2 = (half - fast_apogee_deg) % 360.0
    mu2 = float(slow_equation(sm2, slow)) * float(slow_sign(sm2))
    sig2 = float(fast_equation(sf2, fast, radial_method)) * float(fast_sign(sf2))
    return (half + mu2 + sig2) % 360.0

# Table 10 and Table 12, Hirose (2021), integer arc-minute values.
# Columns: slow, fast Capricorn-group, fast Cancer-group.
HIROSE_TABLES = {
    "Jupiter": {
        "slow": [32,64,96,127,158,187,215,241,265,285,303,316,326,331,333],
        "fast_capricorn": [59,118,176,231,284,335,384,429,472,511,546,576,601,621,637],
        "fast_cancer": [89,175,256,330,398,458,510,553,589,615,634,646,649,646,637],
    },
    "Saturn": {
        "slow": [43,85,127,168,207,244,278,309,337,362,383,398,410,417,420],
        "fast_capricorn": [36,70,104,135,164,192,218,242,263,282,299,313,325,332,337],
        "fast_cancer": [44,87,127,163,197,227,255,277,297,313,325,333,338,338,337],
    },
}
TABLE_ANOMALIES = list(range(6, 91, 6))

def generate_planet_table(planet: str, slow: EquationParameters,
                          fast: EquationParameters,
                          radial_method: Literal["sqrt", "approx"] = "approx"):
    if planet not in HIROSE_TABLES:
        raise ValueError("Table validation is implemented for Jupiter and Saturn")
    out = {"anomaly_deg": TABLE_ANOMALIES}
    out["slow"] = [round(slow_equation(k, slow, table_reduced_anomaly=True)*60)
                   for k in TABLE_ANOMALIES]
    out["fast_capricorn"] = [
        round(fast_equation(k, fast, radial_method, table_reduced_anomaly=True,
                            table_radial_branch="add")*60)
        for k in TABLE_ANOMALIES
    ]
    out["fast_cancer"] = [
        round(fast_equation(k, fast, radial_method, table_reduced_anomaly=True,
                            table_radial_branch="subtract")*60)
        for k in TABLE_ANOMALIES
    ]
    return out

def compare_with_hirose(planet: str, slow: EquationParameters,
                        fast: EquationParameters,
                        radial_method: Literal["sqrt", "approx"] = "approx"):
    calculated = generate_planet_table(planet, slow, fast, radial_method)
    expected = HIROSE_TABLES[planet]
    report = {}
    for column in ("slow", "fast_capricorn", "fast_cancer"):
        diffs = [c-e for c,e in zip(calculated[column], expected[column])]
        report[column] = {
            "calculated": calculated[column],
            "expected": expected[column],
            "difference_arcmin": diffs,
            "max_abs_difference_arcmin": max(abs(x) for x in diffs),
            "exact_match_count": sum(x == 0 for x in diffs),
        }
    return report
