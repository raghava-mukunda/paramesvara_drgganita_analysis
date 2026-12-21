"""Calibrate a common Dṛggaṇita epoch against present-day JPL longitudes.

This is an epoch-fit experiment, not proof of the historical Kali epoch.
The source-derived dhruvas, revolutions, apogees and Hirose equation parameters
are held fixed. Only the epoch JD is varied.

Coordinate convention:
- Dṛggaṇita output is treated as sidereal longitude.
- JPL geometric geocentric ecliptic longitude is converted to the comparison
  frame by subtracting the configured J2000 Lahiri ayanamsa.
- This is an explicit comparison convention, not a source-derived constant.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from astropy.time import Time
from scipy.optimize import minimize_scalar
from scipy.signal import find_peaks

from ephemeris.horizons import query_horizons
from drigganita.historical_model import true_longitude, CONSTANTS, KALI_EPOCH_JD

PLANETS = ("Jupiter", "Saturn")
AYANAMSA_J2000 = float(CONSTANTS["metadata"]["comparison_ayanamsa_j2000_deg"])


def wrap_deg(x):
    return (np.asarray(x, dtype=float) + 180.0) % 360.0 - 180.0


def julian_calendar_jd(year_astronomical: int, month: int, day: int) -> float:
    """JD at 0h UT for a proleptic Julian-calendar date; astronomical year numbering."""
    y, m = int(year_astronomical), int(month)
    if m <= 2:
        y -= 1
        m += 12
    return (np.floor(365.25 * (y + 4716))
            + np.floor(30.6001 * (m + 1))
            + day - 1524.5)


def search_bounds_jd():
    # 4000 BCE = astronomical year -3999; 1000 BCE = astronomical year -999.
    return (julian_calendar_jd(-3999, 1, 1),
            julian_calendar_jd(-999, 12, 31))


def get_jpl_targets(date_text: str):
    targets = {}
    for planet in PLANETS:
        tab = query_horizons(planet, [date_text])
        tropical = float(tab.loc[0, "jpl_lon_deg"])
        targets[planet] = {
            "jpl_tropical_lon_deg": tropical,
            "comparison_sidereal_lon_deg": (tropical - AYANAMSA_J2000) % 360.0,
            "jpl_lat_deg": float(tab.loc[0, "jpl_lat_deg"]),
            "jd": float(tab.loc[0, "jd"]),
        }
    return targets


def model_longitudes(planet: str, observation_jd: float, epoch_grid: np.ndarray):
    # The historical model is evaluated independently at every candidate epoch.
    return np.asarray(true_longitude(
        planet, np.full(epoch_grid.shape, observation_jd, dtype=float),
        epoch_jd=epoch_grid, radial_method="approx"
    ), dtype=float)


def local_refinements(grid, objective, count=40):
    """Refine the best grid-local minima and return sorted candidates."""
    minima, _ = find_peaks(-objective)
    if len(minima) == 0:
        minima = np.array([int(np.argmin(objective))])
    selected = minima[np.argsort(objective[minima])[:count]]
    refined = []
    for idx in selected:
        lo = grid[max(0, idx - 1)]
        hi = grid[min(len(grid) - 1, idx + 1)]
        if hi <= lo:
            continue
        result = minimize_scalar(
            lambda t: float(objective_at_epoch(t)),
            bounds=(lo, hi), method="bounded",
            options={"xatol": 1e-7},
        )
        refined.append((float(result.fun), float(result.x)))
    # Include best grid point in case a minimum sits at a boundary.
    i = int(np.argmin(objective))
    refined.append((float(objective[i]), float(grid[i])))
    refined.sort(key=lambda q: q[0])
    unique = []
    for score, jd in refined:
        if all(abs(jd - old_jd) > 0.05 for _, old_jd in unique):
            unique.append((score, jd))
    return unique


def objective_at_epoch(epoch_jd):
    # Set by main() so the scalar refinements use the exact same targets/date.
    vals = []
    for planet in PLANETS:
        pred = float(true_longitude(
            planet, _FIT_OBS_JD, epoch_jd=float(epoch_jd),
            radial_method="approx"
        ))
        vals.append(float(wrap_deg(pred - _FIT_TARGETS[planet])))
    return sum(v*v for v in vals)


def main():
    parser = argparse.ArgumentParser(
        description="Fit one common historical-model epoch to present-day JPL Jupiter/Saturn longitudes."
    )
    parser.add_argument("--date", default="2026-12-04",
                        help="Calibration observation date (UTC), default 2026-12-04")
    parser.add_argument("--start-bce", type=int, default=4000)
    parser.add_argument("--end-bce", type=int, default=1000)
    parser.add_argument("--step-days", type=float, default=10.0,
                        help="Coarse search spacing in days; refine minima continuously")
    parser.add_argument("--top", type=int, default=50)
    parser.add_argument("--validation-dates", nargs="*", default=[],
                        help="Optional independent validation dates, e.g. 2020-01-01 2030-01-01")
    parser.add_argument("--output-dir", default="outputs/epoch_fit")
    args = parser.parse_args()

    if args.start_bce <= args.end_bce:
        parser.error("--start-bce must be larger (older) than --end-bce")
    if args.step_days <= 0:
        parser.error("--step-days must be positive")

    global _FIT_OBS_JD, _FIT_TARGETS
    obs = get_jpl_targets(args.date)
    _FIT_OBS_JD = obs["Jupiter"]["jd"]
    _FIT_TARGETS = {
        p: obs[p]["comparison_sidereal_lon_deg"] for p in PLANETS
    }

    # Explicit Julian-calendar BCE bounds, with astronomical year numbering.
    jd_min = julian_calendar_jd(1 - args.start_bce, 1, 1)
    jd_max = julian_calendar_jd(1 - args.end_bce, 12, 31)
    grid = np.arange(jd_min, jd_max + args.step_days, args.step_days, dtype=float)
    grid = grid[grid <= jd_max]
    if grid.size < 3:
        parser.error("Search interval/grid is too small")

    print(f"Calibration date: {args.date} UTC")
    print(f"Search: {args.start_bce} BCE to {args.end_bce} BCE")
    print(f"Grid: {len(grid):,} candidates at {args.step_days:g}-day spacing")
    print(f"Comparison ayanamsa: {AYANAMSA_J2000:.7f}° (J2000 Lahiri)")
    print("Computing historical Dṛggaṇita predictions for every candidate epoch...")

    predictions = {}
    residuals = {}
    for planet in PLANETS:
        predictions[planet] = model_longitudes(planet, _FIT_OBS_JD, grid)
        residuals[planet] = wrap_deg(
            predictions[planet] - _FIT_TARGETS[planet]
        )

    j2 = residuals["Jupiter"] ** 2
    s2 = residuals["Saturn"] ** 2
    joint = j2 + s2

    # Refine the best local minima using the full two-planet model.
    joint_candidates = local_refinements(grid, joint, count=max(args.top * 3, 100))

    # Individual planet minima are also reported, independently.
    individual = {}
    for planet in PLANETS:
        idx = int(np.argmin(residuals[planet] ** 2))
        lo, hi = grid[max(0, idx-1)], grid[min(len(grid)-1, idx+1)]
        res = minimize_scalar(
            lambda t, pl=planet: float(wrap_deg(
                float(true_longitude(pl, _FIT_OBS_JD, epoch_jd=float(t)))
                - _FIT_TARGETS[pl]
            ) ** 2),
            bounds=(lo, hi), method="bounded",
            options={"xatol": 1e-7},
        )
        individual[planet] = {
            "epoch_jd": float(res.x),
            "epoch_date_utc": Time(res.x, format="jd", scale="utc").isot,
            "absolute_longitude_residual_deg": float(np.sqrt(res.fun)),
        }

    # Full candidate list with per-planet residuals.
    candidates = []
    for score, epoch_jd in joint_candidates[:args.top]:
        jpred = float(true_longitude("Jupiter", _FIT_OBS_JD, epoch_jd=epoch_jd))
        spred = float(true_longitude("Saturn", _FIT_OBS_JD, epoch_jd=epoch_jd))
        jr = float(wrap_deg(jpred - _FIT_TARGETS["Jupiter"]))
        sr = float(wrap_deg(spred - _FIT_TARGETS["Saturn"]))
        candidates.append({
            "epoch_jd": epoch_jd,
            "epoch_utc": Time(epoch_jd, format="jd", scale="utc").isot,
            "joint_objective_deg2": jr*jr + sr*sr,
            "joint_rms_deg": float(np.sqrt((jr*jr + sr*sr)/2)),
            "jupiter_residual_deg": jr,
            "saturn_residual_deg": sr,
            "jupiter_prediction_sidereal_deg": jpred,
            "saturn_prediction_sidereal_deg": spred,
        })

    best = candidates[0]
    best_epoch = float(best["epoch_jd"])

    # Optional held-out-date validation using the fitted epoch without refitting.
    validation = []
    for date_text in args.validation_dates:
        vtargets = get_jpl_targets(date_text)
        vjd = vtargets["Jupiter"]["jd"]
        for planet in PLANETS:
            pred = float(true_longitude(planet, vjd, epoch_jd=best_epoch))
            target = vtargets[planet]["comparison_sidereal_lon_deg"]
            validation.append({
                "date": date_text, "planet": planet,
                "drigganita_sidereal_lon_deg": pred,
                "jpl_comparison_sidereal_lon_deg": target,
                "residual_deg": float(wrap_deg(pred-target)),
            })

    outdir = Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir/"epoch_fit_results.json").write_text(json.dumps({
        "calibration_date_utc": args.date,
        "calibration_jd": _FIT_OBS_JD,
        "search_interval": f"{args.start_bce} BCE to {args.end_bce} BCE",
        "grid_step_days": args.step_days,
        "comparison_ayanamsa_j2000_deg": AYANAMSA_J2000,
        "targets": obs,
        "individual_best_epochs": individual,
        "best_joint_candidate": best,
        "top_joint_candidates": candidates,
        "validation": validation,
        "interpretation": "Empirical common epoch fit with source dhruvas and mean motions held fixed; not historical proof of Kali epoch.",
    }, indent=2), encoding="utf-8")

    with (outdir/"epoch_fit_candidates.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(candidates[0].keys()))
        writer.writeheader()
        writer.writerows(candidates)

    # Plot objective over BCE years. Lower is better.
    bce_years = 1.0 - (np.asarray(Time(grid, format="jd", scale="utc").jyear))
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(bce_years, joint, linewidth=0.8)
    ax.axvline(args.start_bce, linestyle="--", alpha=0.5, label="Search start")
    ax.axvline(args.end_bce, linestyle="--", alpha=0.5, label="Search end")
    ax.scatter([1-Time(best_epoch, format="jd", scale="utc").jyear],
               [best["joint_objective_deg2"]], color="red", zorder=5,
               label="Best refined candidate")
    ax.set_xlabel("Years BCE (astronomical-year conversion)")
    ax.set_ylabel(r"Joint squared longitude residual (deg$^2$)")
    ax.set_title(f"Common Dṛggaṇita epoch fit to JPL — {args.date} UTC")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(outdir/"epoch_fit_objective.png", dpi=220)
    plt.close(fig)

    print("\nINDIVIDUAL BEST EPOCHS")
    for planet, result in individual.items():
        print(f"{planet:7s}: JD {result['epoch_jd']:.6f} | "
              f"{result['epoch_date_utc']} | residual {result['absolute_longitude_residual_deg']:.6f}°")
    print("\nBEST COMMON EPOCH CANDIDATE")
    print(f"JD: {best_epoch:.8f}")
    print(f"UTC: {best['epoch_utc']}")
    print(f"Jupiter residual: {best['jupiter_residual_deg']:+.8f}°")
    print(f"Saturn residual : {best['saturn_residual_deg']:+.8f}°")
    print(f"Joint RMS       : {best['joint_rms_deg']:.8f}°")
    print(f"\nSaved outputs to: {outdir.resolve()}")
    print("\nIMPORTANT: This is a fitted epoch under fixed historical constants,")
    print("not a historical identification of the Kali epoch. Inspect candidate")
    print("aliases and held-out-date validation before interpreting it.")


if __name__ == "__main__":
    main()
