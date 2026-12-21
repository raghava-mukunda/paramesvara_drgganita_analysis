"""Infer Kali-epoch dhruvas from modern fitted longitude models.

The epoch is fixed at 5121 Julian years before J2000. For each planet and
reference fit (JPL or Kepler), the mean longitude at that epoch is propagated
back from the fitted reference epoch. The resulting dhruva is then used by the
existing Dṛggaṇita two-correction model to predict geocentric ecliptic longitude
on 2030-01-01.

This is an empirical back-extrapolation, not a claim that the inferred dhruva
equals Parameśvara's historical dhruva. It inherits the current model's
equation implementation and the fitted constant mean motion.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.time import Time

from drigganita.model import PlanetConstants, true_longitude

J2000_JD = 2451545.0
JULIAN_YEAR_DAYS = 365.25
# Ārdharātrika convention: midnight at the beginning of 18 February 3102 BCE
# in the Julian calendar (astronomical year -3101), JD 588465.5.
KALI_EPOCH_JD = 588465.5
KALI_EPOCH_LABEL = "18 February 3102 BCE (Julian calendar, Ārdharātrika)"
TARGET_DATE = "2030-01-01"

# Source-derived Parameśvara zero-Kali dhruvas, as read in the source notes
# comparing Part I and Part II of K. V. Sarma's 1963 edition.
# Sign convention: Jupiter's correction is negative; Saturn's is additive.
HISTORICAL_DHRUVA_DEG = {
    "Jupiter": - (2.0 + 59.0 / 60.0),
    "Saturn": 4.0 + 8.0 / 60.0,
}


def wrap360(x):
    return float(x % 360.0)


def wrap180(x):
    return float((x + 180.0) % 360.0 - 180.0)


def get_jd(date_string: str) -> float:
    return float(Time(date_string, format="iso", scale="utc").jd)


def main():
    parser = argparse.ArgumentParser(
        description="Back-extrapolate fitted planetary longitudes to a fixed Kali epoch"
    )
    parser.add_argument("--reference", choices=["jpl", "kepler"], required=True)
    parser.add_argument("--input", default="outputs/fitting")
    parser.add_argument("--comparison-dir", default="outputs")
    parser.add_argument("--output-dir", default="outputs/kali_anchored")
    args = parser.parse_args()

    input_dir = Path(args.input)
    comparison_dir = Path(args.comparison_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    kali_jd = KALI_EPOCH_JD
    target_jd = get_jd(TARGET_DATE)
    target_time = Time(target_jd, format="jd", scale="utc")

    rows = []
    details = {}
    for planet in ("Jupiter", "Saturn"):
        fit_path = input_dir / f"fitted_constants_{planet.lower()}_{args.reference}.json"
        if not fit_path.exists():
            raise FileNotFoundError(
                f"Missing {fit_path}. Run fitting.fit_{args.reference} for {planet} first."
            )
        fit = json.loads(fit_path.read_text(encoding="utf-8"))

        # The fit's L0 is at fit['epoch_jd']; propagate its mean longitude
        # to the fixed Kali epoch to obtain the inferred dhruva.
        n = float(fit["mean_motion_deg_per_day"])
        fit_epoch_jd = float(fit["epoch_jd"])
        fit_l0 = float(fit["mean_longitude_at_epoch_deg"])
        inferred_dhruva = wrap360(fit_l0 + n * (kali_jd - fit_epoch_jd))

        constants = PlanetConstants(
            epoch_jd=kali_jd,
            mean_longitude_at_epoch_deg=inferred_dhruva,
            mean_motion_deg_per_day=n,
            slow_apogee_deg=float(fit["slow_apogee_deg"]),
            fast_apogee_deg=float(fit["fast_apogee_deg"]),
            slow_a=float(fit["slow_a"]),
            slow_b=float(fit["slow_b"]),
            fast_a=float(fit["fast_a"]),
            fast_b=float(fit["fast_b"]),
        )
        drigganita_lon = float(true_longitude(np.array([target_jd]), constants)[0])

        comp_path = comparison_dir / f"{planet.lower()}_comparison.csv"
        if not comp_path.exists():
            raise FileNotFoundError(
                f"Missing {comp_path}. Run `py main.py --planet {planet}` first."
            )
        comp = pd.read_csv(comp_path)
        date_col = "date_utc"
        comp_dates = pd.to_datetime(comp[date_col], utc=True, errors="coerce")
        target_rows = comp.loc[comp_dates.dt.strftime("%Y-%m-%d") == TARGET_DATE]
        if target_rows.empty:
            raise ValueError(
                f"{comp_path} has no {TARGET_DATE} row. Regenerate with the configured date range."
            )
        target = target_rows.iloc[0]
        jpl_lon = float(target["jpl_lon_deg"])
        kepler_lon = float(target["kepler_lon_deg"])

        hist = HISTORICAL_DHRUVA_DEG[planet]
        dhruva_diff = wrap180(inferred_dhruva - (hist % 360.0))
        row = {
            "planet": planet,
            "reference_fit": args.reference.upper(),
            "kali_epoch_label": KALI_EPOCH_LABEL,
            "kali_epoch_jd": kali_jd,
            "inferred_dhruva_deg_0_to_360": inferred_dhruva,
            "historical_dhruva_deg_signed": hist,
            "inferred_minus_historical_dhruva_deg": dhruva_diff,
            "mean_motion_deg_per_day": n,
            "slow_apogee_deg_from_fit": constants.slow_apogee_deg,
            "fast_apogee_deg_from_fit": constants.fast_apogee_deg,
            "prediction_date_utc": TARGET_DATE,
            "drigganita_geocentric_lon_deg": drigganita_lon,
            "jpl_geocentric_lon_deg": jpl_lon,
            "kepler_geocentric_lon_deg": kepler_lon,
            "drigganita_minus_jpl_deg": wrap180(drigganita_lon - jpl_lon),
            "drigganita_minus_kepler_deg": wrap180(drigganita_lon - kepler_lon),
            "kepler_minus_jpl_deg": wrap180(kepler_lon - jpl_lon),
        }
        rows.append(row)
        details[planet] = {
            "fit_source": str(fit_path),
            "constants_used": constants.__dict__,
            "result": row,
        }

    df = pd.DataFrame(rows)
    csv_path = output_dir / f"dhruva_anchored_2030_{args.reference}.csv"
    json_path = output_dir / f"dhruva_anchored_2030_{args.reference}.json"
    df.to_csv(csv_path, index=False)
    json_path.write_text(json.dumps({
        "description": "Empirical dhruva back-extrapolation to fixed epoch",
        "reference_fit": args.reference.upper(),
        "kali_epoch_label": KALI_EPOCH_LABEL,
        "kali_epoch_jd": kali_jd,
        "target_date_utc": TARGET_DATE,
        "results": details,
        "caution": (
            "Not a historical identification. Dhruvas are inferred by linear "
            "back-extrapolation of modern fitted mean motions. The longitude "
            "prediction inherits the current reconstructed Dṛggaṇita correction "
            "equations. Compare inferred dhruvas with the historical source values."
        ),
    }, indent=2), encoding="utf-8")

    print("\nKALI-EPOCH-ANCHORED DHRUVA BACK-EXTRAPOLATION")
    print(f"Reference fit : {args.reference.upper()}")
    print(f"Assumed epoch : {KALI_EPOCH_LABEL}")
    print(f"Kali epoch JD : {kali_jd:.6f}")
    print(f"Prediction    : {TARGET_DATE} UTC")
    print("\n")
    cols = [
        "planet", "inferred_dhruva_deg_0_to_360",
        "historical_dhruva_deg_signed",
        "inferred_minus_historical_dhruva_deg",
        "drigganita_geocentric_lon_deg",
        "jpl_geocentric_lon_deg", "kepler_geocentric_lon_deg",
        "drigganita_minus_jpl_deg", "drigganita_minus_kepler_deg",
    ]
    print(df[cols].to_string(index=False, float_format=lambda x: f"{x:.6f}"))
    print(f"\nSaved: {csv_path}")
    print(f"Saved: {json_path}")
    print("\nInterpretation: the inferred dhruvas are effective fitted initial phases,")
    print("not automatically Parameśvara's historical values.")


if __name__ == "__main__":
    main()
