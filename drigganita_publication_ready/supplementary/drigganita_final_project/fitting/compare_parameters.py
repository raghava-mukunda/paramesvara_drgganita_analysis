import argparse, json
from pathlib import Path
import pandas as pd

FIELDS = [
    "mean_longitude_at_epoch_deg", "mean_motion_deg_per_day",
    "slow_apogee_deg", "fast_apogee_deg",
    "slow_a", "slow_b", "fast_a", "fast_b",
]


def main():
    p = argparse.ArgumentParser(description="Compare Kepler-fitted and JPL-fitted parameters")
    p.add_argument("--planet", choices=["Jupiter", "Saturn"], default="Jupiter")
    p.add_argument("--input", default="outputs/fitting")
    p.add_argument("--output", default="outputs/fitting/parameter_comparison.csv")
    a = p.parse_args()
    root = Path(a.input); stem = a.planet.lower()
    files = [root / f"fitted_constants_{stem}_kepler.json",
             root / f"fitted_constants_{stem}_jpl.json"]
    records = []
    for f in files:
        if not f.exists(): raise FileNotFoundError(f"Missing {f}; run both fitting scripts first")
        records.append(json.loads(f.read_text(encoding="utf-8")))
    rows = []
    for field in FIELDS:
        k, j = records[0][field], records[1][field]
        delta = ((j-k+180) % 360 - 180) if field.endswith("_deg") and field != "mean_motion_deg_per_day" else j-k
        rows.append({"parameter": field, "fit_to_kepler": k, "fit_to_jpl": j, "JPL_minus_Kepler": delta})
    out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\nSaved: {out}")
    summary = pd.DataFrame([{
        "planet": a.planet,
        "reference": r["reference"],
        "train_count": r["train_count"],
        "validation_count": r["validation_count"],
        "train_mae_deg": r["train_mae_deg"],
        "train_rmse_deg": r["train_rmse_deg"],
        "validation_mae_deg": r["validation_mae_deg"],
        "validation_rmse_deg": r["validation_rmse_deg"],
    } for r in records])
    summary_path = out.parent / "fitting_results.csv"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(summary_path, index=False)
    print(f"Saved fit metrics: {summary_path}")

if __name__ == "__main__": main()
