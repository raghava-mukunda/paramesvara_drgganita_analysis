"""Estimate a common Jupiter-Saturn mean-longitude phase epoch.

IMPORTANT: This is a conditional phase-alignment experiment, NOT a historical
identification of the Kali Yuga epoch. The target phases must ultimately come
from a documented historical convention/source (e.g. decoded dhruvas). The
zero-degree defaults are only a clearly-labelled exploratory hypothesis.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from astropy.time import Time


def wrap_deg(x: float) -> float:
    return (x + 180.0) % 360.0 - 180.0


def cycle_dates(record: dict, target_phase: float, jd_min: float, jd_max: float):
    """Return all dates when the fitted mean longitude reaches target_phase."""
    n = float(record["mean_motion_deg_per_day"])
    l0 = float(record["mean_longitude_at_epoch_deg"])
    t0 = float(record["epoch_jd"])
    if abs(n) < 1e-14:
        raise ValueError("Mean motion is zero; cannot extrapolate an epoch")

    x1 = l0 + n * (jd_min - t0)
    x2 = l0 + n * (jd_max - t0)
    lo, hi = sorted((x1, x2))
    k_min = math.ceil((lo - target_phase) / 360.0)
    k_max = math.floor((hi - target_phase) / 360.0)
    dates = []
    for k in range(k_min, k_max + 1):
        jd = t0 + (target_phase + 360.0 * k - l0) / n
        if jd_min <= jd <= jd_max:
            dates.append(jd)
    return dates


def main():
    p = argparse.ArgumentParser(
        description="Find common Jupiter-Saturn fitted mean-longitude phase epochs"
    )
    p.add_argument("--reference", choices=["jpl", "kepler"], default="jpl",
                   help="Which independently fitted parameter sets to use")
    p.add_argument("--input", default="outputs/fitting",
                   help="Folder containing fitted_constants_<planet>_<reference>.json")
    p.add_argument("--min-years-before-j2000", type=float, default=0.0)
    p.add_argument("--max-years-before-j2000", type=float, default=10000.0)
    p.add_argument("--jupiter-phase", type=float, default=0.0,
                   help="Assumed Jupiter mean-longitude phase at epoch, degrees")
    p.add_argument("--saturn-phase", type=float, default=0.0,
                   help="Assumed Saturn mean-longitude phase at epoch, degrees")
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--output", default=None)
    a = p.parse_args()

    if a.min_years_before_j2000 < 0 or a.max_years_before_j2000 <= a.min_years_before_j2000:
        p.error("Require 0 <= min-years-before-j2000 < max-years-before-j2000")
    if a.top < 1:
        p.error("--top must be at least 1")

    root = Path(a.input)
    records = {}
    for planet in ("Jupiter", "Saturn"):
        path = root / f"fitted_constants_{planet.lower()}_{a.reference}.json"
        if not path.exists():
            raise FileNotFoundError(
                f"Missing {path}. Fit BOTH Jupiter and Saturn to {a.reference.upper()} first."
            )
        records[planet] = json.loads(path.read_text(encoding="utf-8"))

    jd_j2000 = 2451545.0
    jd_min = jd_j2000 - a.max_years_before_j2000 * 365.25
    jd_max = jd_j2000 - a.min_years_before_j2000 * 365.25
    j_dates = cycle_dates(records["Jupiter"], a.jupiter_phase % 360.0, jd_min, jd_max)
    s_dates = cycle_dates(records["Saturn"], a.saturn_phase % 360.0, jd_min, jd_max)
    if not j_dates or not s_dates:
        raise RuntimeError("No phase crossings found in the requested search interval")

    nj = float(records["Jupiter"]["mean_motion_deg_per_day"])
    ns = float(records["Saturn"]["mean_motion_deg_per_day"])
    lj0 = float(records["Jupiter"]["mean_longitude_at_epoch_deg"])
    ls0 = float(records["Saturn"]["mean_longitude_at_epoch_deg"])
    tj0 = float(records["Jupiter"]["epoch_jd"])
    ts0 = float(records["Saturn"]["epoch_jd"])
    candidates = []
    now_jd = float(Time.now().jd)

    # For each pair of individual phase-crossing dates, find the epoch that
    # minimizes the sum of squared unwrapped phase residuals locally.
    for tj in j_dates:
        for ts in s_dates:
            t = (nj * nj * tj + ns * ns * ts) / (nj * nj + ns * ns)
            rj = wrap_deg(lj0 + nj * (t - tj0) - a.jupiter_phase)
            rs = wrap_deg(ls0 + ns * (t - ts0) - a.saturn_phase)
            rms = math.sqrt((rj * rj + rs * rs) / 2.0)
            years = (jd_j2000 - t) / 365.25
            if a.min_years_before_j2000 <= years <= a.max_years_before_j2000:
                candidates.append({
                    "epoch_jd": t,
                    "epoch_utc_iso": Time(t, format="jd", scale="utc").isot,
                    "years_before_j2000": years,
                    "years_before_current_date": (now_jd - t) / 365.25,
                    "jupiter_phase_residual_deg": rj,
                    "saturn_phase_residual_deg": rs,
                    "joint_phase_rms_deg": rms,
                    "jupiter_individual_crossing_jd": tj,
                    "saturn_individual_crossing_jd": ts,
                })

    candidates.sort(key=lambda x: x["joint_phase_rms_deg"])
    candidates = candidates[:a.top]
    out = Path(a.output) if a.output else root / f"kali_epoch_candidates_{a.reference}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(candidates[0].keys()))
        writer.writeheader()
        writer.writerows(candidates)

    best = candidates[0]
    print("\nJOINT JUPITER-SATURN MEAN-LONGITUDE PHASE ALIGNMENT")
    print(f"Reference fits : {a.reference.upper()}")
    print(f"Assumed phases : Jupiter={a.jupiter_phase % 360.0:.6f}°, "
          f"Saturn={a.saturn_phase % 360.0:.6f}°")
    print(f"Search window  : {a.min_years_before_j2000:.1f} to "
          f"{a.max_years_before_j2000:.1f} years before J2000")
    print("\nBest conditional candidate")
    print(f"Epoch JD       : {best['epoch_jd']:.6f}")
    print(f"Epoch date     : {best['epoch_utc_iso']}")
    print(f"Years before J2000: {best['years_before_j2000']:.3f}")
    print(f"Years before today : {best['years_before_current_date']:.3f}")
    print(f"Jupiter residual: {best['jupiter_phase_residual_deg']:+.6f}°")
    print(f"Saturn residual : {best['saturn_phase_residual_deg']:+.6f}°")
    print(f"Joint phase RMS : {best['joint_phase_rms_deg']:.6f}°")
    print(f"\nTop {len(candidates)} candidates saved to: {out}")
    print("\nCAUTION: This is NOT yet a measured/identified Kali Yuga epoch.")
    print("It is conditional on the supplied target phases and extrapolates modern-fit")
    print("mean motions thousands of years beyond their fitted interval. Replace the")
    print("zero-degree phase assumptions with historically decoded starting values")
    print("before making a historical claim. Compare candidate stability across JPL/Kepler.")


if __name__ == "__main__":
    main()
