"""Predict Jupiter/Saturn geocentric ecliptic longitude on 2030-01-01.

Three-way comparison:
  1. JPL Horizons geometric geocentric ecliptic longitude
  2. Fixed-J2000-element two-body Kepler comparator
  3. Dṛggaṇita model, with mean-longitude phase back-extrapolated to the
     fixed Ārdharātrika Kali epoch (JD 588465.5).

The inferred Kali-epoch phase is empirical, not automatically the historical
Parameśvara dhruva. The current Dṛggaṇita equation implementation is provisional.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.time import Time

from config import PLANET_IDS
from astroquery.jplhorizons import Horizons
from ephemeris.kepler import geocentric_kepler
from drigganita.model import PlanetConstants, true_longitude

KALI_EPOCH_JD = 588465.5
KALI_EPOCH_LABEL = "18 February 3102 BCE, Julian calendar, Ārdharātrika"
TARGET_DATE = "2030-01-01"


def wrap180(x):
    return float((float(x) + 180.0) % 360.0 - 180.0)


def jpl_geocentric_longitude(planet: str, jd: float) -> float:
    table = Horizons(
        id=PLANET_IDS[planet], location="500@399", epochs=[jd]
    ).vectors(refplane="ecliptic", aberrations="geometric")
    x = float(table["x"][0])
    y = float(table["y"][0])
    return float(np.rad2deg(np.arctan2(y, x)) % 360.0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--reference", choices=["jpl", "kepler"], required=True,
                   help="Which modern fit supplies Dṛggaṇita's mean motion/apogees")
    p.add_argument("--input", default="outputs/fitting")
    p.add_argument("--output-dir", default="outputs/kali_anchored")
    args = p.parse_args()

    fit_dir = Path(args.input)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    target_jd = float(Time(TARGET_DATE, format="iso", scale="utc").jd)
    rows = []

    for planet in ("Jupiter", "Saturn"):
        fit_path = fit_dir / f"fitted_constants_{planet.lower()}_{args.reference}.json"
        if not fit_path.exists():
            raise FileNotFoundError(
                f"Missing {fit_path}. Fit both planets to {args.reference.upper()} first."
            )
        fit = json.loads(fit_path.read_text(encoding="utf-8"))

        n = float(fit["mean_motion_deg_per_day"])
        fit_epoch_jd = float(fit["epoch_jd"])
        fit_l0 = float(fit["mean_longitude_at_epoch_deg"])

        # Back-extrapolate the fitted mean longitude to the fixed Kali epoch.
        inferred_dhruva = (fit_l0 + n * (KALI_EPOCH_JD - fit_epoch_jd)) % 360.0

        constants = PlanetConstants(
            epoch_jd=KALI_EPOCH_JD,
            mean_longitude_at_epoch_deg=inferred_dhruva,
            mean_motion_deg_per_day=n,
            slow_apogee_deg=float(fit["slow_apogee_deg"]),
            fast_apogee_deg=float(fit["fast_apogee_deg"]),
            slow_a=float(fit["slow_a"]),
            slow_b=float(fit["slow_b"]),
            fast_a=float(fit["fast_a"]),
            fast_b=float(fit["fast_b"]),
        )
        d_lon = float(true_longitude(np.array([target_jd]), constants)[0])

        # Independently compute JPL and the project's fixed-element Kepler result
        # at the exact requested instant; no pre-existing monthly CSV is needed.
        jpl_lon = jpl_geocentric_longitude(planet, target_jd)
        k_lon_array, _ = geocentric_kepler(planet, [TARGET_DATE])
        k_lon = float(k_lon_array[0])

        rows.append({
            "planet": planet,
            "prediction_date_utc": TARGET_DATE,
            "kali_epoch_convention": KALI_EPOCH_LABEL,
            "kali_epoch_jd": KALI_EPOCH_JD,
            "fit_reference_for_drigganita_parameters": args.reference.upper(),
            "inferred_kali_mean_longitude_dhruva_deg": inferred_dhruva,
            "mean_motion_deg_per_day": n,
            "slow_apogee_deg": constants.slow_apogee_deg,
            "fast_apogee_deg": constants.fast_apogee_deg,
            "jpl_geocentric_ecliptic_longitude_deg": jpl_lon,
            "kepler_geocentric_ecliptic_longitude_deg": k_lon,
            "drigganita_geocentric_ecliptic_longitude_deg": d_lon,
            "kepler_minus_jpl_deg": wrap180(k_lon - jpl_lon),
            "drigganita_minus_jpl_deg": wrap180(d_lon - jpl_lon),
            "drigganita_minus_kepler_deg": wrap180(d_lon - k_lon),
        })

    df = pd.DataFrame(rows)
    csv_path = out_dir / f"position_comparison_2030-01-01_{args.reference}.csv"
    json_path = out_dir / f"position_comparison_2030-01-01_{args.reference}.json"
    df.to_csv(csv_path, index=False)
    json_path.write_text(json.dumps({
        "target_date_utc": TARGET_DATE,
        "target_jd_utc": target_jd,
        "kali_epoch": {"label": KALI_EPOCH_LABEL, "jd": KALI_EPOCH_JD},
        "drigganita_fit_reference": args.reference.upper(),
        "coordinate_definition": "geocentric geometric ecliptic longitude, degrees, ecliptic of J2000",
        "results": rows,
        "caveats": [
            "Dṛggaṇita's Kali-epoch mean-longitude phase is back-extrapolated from a modern fit.",
            "The constant mean motion is extrapolated over millennia.",
            "The implemented Dṛggaṇita correction equations are provisional and require source audit.",
            "The Kepler result is a fixed-J2000-osculating-elements two-body comparator, not a full ephemeris."
        ]
    }, indent=2), encoding="utf-8")

    print("\nGEOCENTRIC ECLIPTIC LONGITUDE — 1 JANUARY 2030 (UTC)")
    print(f"Kali epoch: {KALI_EPOCH_LABEL}; JD {KALI_EPOCH_JD:.1f}")
    print(f"Dṛggaṇita parameters fitted to: {args.reference.upper()}")
    print("\n" + df[[
        "planet",
        "jpl_geocentric_ecliptic_longitude_deg",
        "kepler_geocentric_ecliptic_longitude_deg",
        "drigganita_geocentric_ecliptic_longitude_deg",
        "kepler_minus_jpl_deg",
        "drigganita_minus_jpl_deg",
    ]].to_string(index=False, float_format=lambda x: f"{x:.6f}"))
    print(f"\nCSV : {csv_path}")
    print(f"JSON: {json_path}")
    print("\nAngles are wrapped to 0–360°; differences are wrapped to −180–+180°.")
    print("Caution: Dṛggaṇita is an empirical Kali-anchored extrapolation, not yet")
    print("a validated historical reconstruction.")


if __name__ == "__main__":
    main()
