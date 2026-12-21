"""Run the common-epoch Dṛggaṇita / fixed-J2000 Kepler / JPL experiment.

IMPORTANT: Dṛggaṇita outputs are explicitly provisional until the source-critical
ahargana and signed true-longitude gates documented in SOURCE_CRITICAL_REPORT.md
are closed. This script does not fit or tune historical constants.

Example (121 monthly epochs, 2020-01-01 through 2030-01-01):
    python -m research.run_three_model_validation \
      --start 2020-01-01 --end 2030-01-01 --cadence MS

Requires the project's requirements.txt (notably astroquery and astropy).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.time import Time

from ephemeris.horizons import query_horizons
from ephemeris.kepler import geocentric_kepler
from drigganita.historical_model import true_longitude
from historical_constants import load_comparison_offset
from research.validation_metrics import wrap180, angular_separation, metrics


def _dates(start: str, end: str, cadence: str):
    dates = list(pd.date_range(start=start, end=end, freq=cadence, tz="UTC"))
    end_ts = pd.Timestamp(end, tz="UTC")
    if not dates or dates[-1] != end_ts:
        dates.append(end_ts)
    return dates


def run_planet(planet: str, dates, fixed_zero_deg: float, radial_method: str, out: Path):
    # JPL: geocentric geometric vector, Earth centre, ecliptic plane, no light-time.
    jpl = query_horizons(planet, dates)
    jd = jpl["jd"].to_numpy(float)

    # Kepler: fixed J2000 heliocentric osculating elements for Earth and target;
    # two-body propagation, then Earth subtraction. This is a deliberately
    # low-order modern baseline, not a precision ephemeris.
    k_lon, k_lat = geocentric_kepler(planet, dates)

    # Dṛggaṇita: independent historical constants and equation engine.
    # Jupiter/Saturn use the slow-first sequence specified in I.3.18-19, 22.
    dg_lon = np.asarray(true_longitude(planet, jd, radial_method=radial_method), float)

    jpl_lon = jpl["jpl_lon_deg"].to_numpy(float)
    jpl_lat = jpl["jpl_lat_deg"].to_numpy(float)
    jpl_sidereal = (jpl_lon - fixed_zero_deg) % 360.0

    k_lon_err = wrap180(k_lon - jpl_lon)
    dg_lon_err = wrap180(dg_lon - jpl_sidereal)
    k_lat_err = np.asarray(k_lat, float) - jpl_lat
    k_sep = angular_separation(k_lon, k_lat, jpl_lon, jpl_lat)

    frame = pd.DataFrame({
        "date_utc": [x.isoformat() for x in dates],
        "jd_utc": jd,
        "jpl_lon_tropical_deg": jpl_lon,
        "jpl_lat_deg": jpl_lat,
        "kepler_lon_tropical_deg": k_lon,
        "kepler_lat_deg": k_lat,
        "kepler_lon_error_deg": k_lon_err,
        "kepler_lat_error_deg": k_lat_err,
        "kepler_angular_separation_deg": k_sep,
        "jpl_lon_fixed_sidereal_deg": jpl_sidereal,
        "drigganita_lon_sidereal_deg_PROVISIONAL": dg_lon,
        "drigganita_lon_error_deg_PROVISIONAL": dg_lon_err,
    })
    frame.to_csv(out / f"{planet.lower()}_three_model_series.csv", index=False)
    jpl.to_csv(out / f"{planet.lower()}_jpl_raw_vectors.csv", index=False)

    summaries = {
        "Kepler_vs_JPL_longitude": metrics(k_lon_err),
        "Kepler_vs_JPL_latitude": metrics(k_lat_err),
        "Kepler_vs_JPL_angular_separation": metrics(k_sep),
        "Dṛggaṇita_provisional_vs_JPL_fixed_sidereal_longitude": metrics(dg_lon_err),
    }

    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(pd.to_datetime(frame.date_utc), k_lon_err, label="Kepler − JPL (tropical)")
    ax.plot(pd.to_datetime(frame.date_utc), dg_lon_err, label="Dṛggaṇita − JPL (fixed sidereal; provisional)")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylabel("Wrapped longitude residual (deg)")
    ax.set_xlabel("Epoch (UTC)")
    ax.set_title(f"{planet}: multi-epoch residuals against JPL Horizons")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / f"{planet.lower()}_residuals.png", dpi=200)
    plt.close(fig)

    return summaries


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start", default="2020-01-01")
    ap.add_argument("--end", default="2030-01-01")
    ap.add_argument("--cadence", default="MS", help="Pandas date frequency; MS = month start")
    ap.add_argument("--fixed-zero-deg", type=float, default=None,
                    help="Fixed J2000 sidereal comparison offset; defaults to project constant")
    ap.add_argument("--radial-method", choices=["approx", "sqrt"], default="approx")
    ap.add_argument("--output", default="outputs/three_model_validation")
    args = ap.parse_args()

    dates = _dates(args.start, args.end, args.cadence)
    jd = Time(dates, scale="utc").jd
    fixed_zero = load_comparison_offset() if args.fixed_zero_deg is None else args.fixed_zero_deg
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    result = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "epochs": {"start": args.start, "end": args.end, "cadence": args.cadence,
                   "n": len(dates), "first_jd": float(jd[0]), "last_jd": float(jd[-1])},
        "JPL_reference": {
            "service": "JPL Horizons",
            "targets": {"Jupiter": "599", "Saturn": "699"},
            "observer": "500@399 (geocentric Earth centre)",
            "vector_type": "geometric vectors",
            "reference_plane": "ecliptic",
            "light_time_and_aberration": "not applied",
        },
        "Kepler_model": "fixed J2000 osculating elements; two-body propagation; Earth subtraction",
        "Dṛggaṇita_model": {
            "radial_method": args.radial_method,
            "historical_constants": "source-transcribed project constants",
            "status": "Source-transcribed Jupiter/Saturn model; slow-first signed correction order follows Sarma I.3.18-19, 22",
            "modern_fitting": "none; no Dṛggaṇita parameters fitted to JPL",
        },
        "comparison": {
            "fixed_sidereal_offset_deg": fixed_zero,
            "offset_status": "comparison convention only; not a Dṛggaṇita source constant",
            "warning": "Kepler is compared in the JPL tropical frame. Dṛggaṇita zodiacal longitude is compared after the declared fixed J2000 offset; this is a comparison convention, not a Dṛggaṇita source parameter.",
        },
        "planets": {},
    }

    for planet in ("Jupiter", "Saturn"):
        print(f"Running {planet}: {len(dates)} epochs")
        result["planets"][planet] = run_planet(planet, dates, fixed_zero, args.radial_method, out)
        print(json.dumps(result["planets"][planet], indent=2))

    (out / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"\nSaved all raw vectors, aligned series, residual plots and summary to: {out.resolve()}")
    print("Interpret Dṛggaṇita residuals with the declared epoch and fixed-zero comparison convention.")


if __name__ == "__main__":
    main()
