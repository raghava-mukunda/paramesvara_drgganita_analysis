import argparse
from pathlib import Path
from .optimizer import fit_series, load_comparison, save_fit


def main():
    p = argparse.ArgumentParser(description="Fit Dṛggaṇita model to the Kepler series")
    p.add_argument("--planet", choices=["Jupiter", "Saturn"], default="Jupiter")
    p.add_argument("--input", default=None, help="Comparison CSV; default outputs/<planet>_comparison.csv")
    p.add_argument("--output", default="outputs/fitting")
    p.add_argument("--starts", type=int, default=36)
    a = p.parse_args()
    source = Path(a.input or f"outputs/{a.planet.lower()}_comparison.csv")
    jd, lon = load_comparison(source, "kepler")
    # Chronological holdout: 2020–2027 train, 2028 onward validation.
    import pandas as pd
    dates = pd.to_datetime(pd.read_csv(source)["date_utc"], utc=True)
    mask = dates.dt.year.to_numpy() <= 2027
    fit, details = fit_series(a.planet, "Kepler", jd, lon, mask, starts=a.starts)
    path = save_fit(fit, details, Path(a.output))
    print(f"Saved: {path}")
    print(f"Train MAE/RMSE: {fit.train_mae_deg:.6f} / {fit.train_rmse_deg:.6f} deg")
    print(f"Validation MAE/RMSE: {fit.validation_mae_deg:.6f} / {fit.validation_rmse_deg:.6f} deg")
    print(f"L0={fit.mean_longitude_at_epoch_deg:.9f} deg; n={fit.mean_motion_deg_per_day:.12f} deg/day")
    print(f"Am={fit.slow_apogee_deg:.9f} deg; As={fit.fast_apogee_deg:.9f} deg")

if __name__ == "__main__": main()
