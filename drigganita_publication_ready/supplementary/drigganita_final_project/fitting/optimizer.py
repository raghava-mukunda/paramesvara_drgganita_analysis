"""Fit the current Dṛggaṇita longitude model to Kepler or JPL series.

The fitted quantities are effective parameters, not historical constants.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.optimize import least_squares, differential_evolution

from drigganita.model import PlanetConstants, true_longitude

# Hirose (2021), Table 5. Sexagesimal a-values converted to decimal.
# These remain fixed during this experiment; only L0, n, Am and As are fitted.
EQUATION_PARAMETERS = {
    "Jupiter": {"slow_a": 114 + 17/60, "slow_b": -311.0,
                "fast_a": 50.0, "fast_b": 1031.0},
    "Saturn":  {"slow_a": 84 + 13/60, "slow_b": -1586.0,
                "fast_a": 90 + 13/60, "fast_b": 300.0},
}

@dataclass
class FitResult:
    planet: str
    reference: str
    epoch_jd: float
    mean_longitude_at_epoch_deg: float
    mean_motion_deg_per_day: float
    slow_apogee_deg: float
    fast_apogee_deg: float
    slow_a: float
    slow_b: float
    fast_a: float
    fast_b: float
    train_count: int
    validation_count: int
    train_mae_deg: float
    train_rmse_deg: float
    validation_mae_deg: float
    validation_rmse_deg: float
    success: bool
    message: str

    def to_dict(self):
        return asdict(self)


def wrap_deg(x):
    return (np.asarray(x, dtype=float) + 180.0) % 360.0 - 180.0


def _make_constants(p, epoch_jd, fixed):
    return PlanetConstants(
        epoch_jd=float(epoch_jd),
        mean_longitude_at_epoch_deg=float(p[0] % 360.0),
        mean_motion_deg_per_day=float(p[1]),
        slow_apogee_deg=float(p[2] % 360.0),
        fast_apogee_deg=float(p[3] % 360.0),
        **fixed,
    )


def _metrics(residual):
    residual = np.asarray(residual, dtype=float)
    return float(np.mean(np.abs(residual))), float(np.sqrt(np.mean(residual**2)))


def fit_series(planet: str, reference: str, jd, target_lon, train_mask=None,
               starts: int = 36, seed: int = 20261112):
    """Fit L0, mean daily motion, slow apogee and fast apogee.

    The reference epoch is the first JD in the supplied data. A chronological
    train/validation split is supplied by the caller.
    """
    if planet not in EQUATION_PARAMETERS:
        raise ValueError(f"Unsupported planet: {planet}")
    jd = np.asarray(jd, dtype=float)
    target = np.asarray(target_lon, dtype=float) % 360.0
    if len(jd) != len(target) or len(jd) < 12:
        raise ValueError("Need matching JD/longitude arrays with at least 12 samples")
    order = np.argsort(jd)
    jd, target = jd[order], target[order]
    if train_mask is None:
        train_mask = np.ones(len(jd), dtype=bool)
    else:
        train_mask = np.asarray(train_mask, dtype=bool)[order]
    if train_mask.sum() < 8 or (~train_mask).sum() < 1:
        raise ValueError("Need at least 8 training samples and 1 validation sample")

    epoch = float(jd[0])
    fixed = EQUATION_PARAMETERS[planet]
    train_jd, train_target = jd[train_mask], target[train_mask]

    # Unwrap target longitudes to obtain a useful initial mean-motion estimate.
    unwrapped = np.rad2deg(np.unwrap(np.deg2rad(train_target)))
    slope = np.polyfit(train_jd - epoch, unwrapped, 1)[0]
    slope = float(np.clip(slope, -1.0, 1.0))
    l0 = float(train_target[0])

    lower = np.array([0.0, -1.0, 0.0, 0.0])
    upper = np.array([360.0, 1.0, 360.0, 360.0])

    def residual(p):
        c = _make_constants(p, epoch, fixed)
        return wrap_deg(true_longitude(train_jd, c) - train_target)

    rng = np.random.default_rng(seed)
    initial_guesses = [
        np.array([l0, slope, am, ass], dtype=float)
        for am, ass in [(0, 0), (90, 270), (180, 180), (270, 90)]
    ]
    for _ in range(max(0, starts - len(initial_guesses))):
        initial_guesses.append(np.array([
            (l0 + rng.uniform(-20, 20)) % 360,
            np.clip(slope + rng.normal(0, 0.01), -1, 1),
            rng.uniform(0, 360), rng.uniform(0, 360)
        ]))

    # Global search first: the two apogee angles create multiple local minima.
    # Refine the global candidate and several deterministic/random starts locally.
    bounds = list(zip(lower, upper))
    global_result = differential_evolution(
        lambda p: float(np.sum(residual(p) ** 2)), bounds,
        seed=seed, popsize=12, maxiter=180, tol=1e-8,
        polish=False, updating="immediate", workers=1,
    )
    initial_guesses.insert(0, global_result.x)
    best = None
    for x0 in initial_guesses:
        result = least_squares(
            residual, x0, bounds=(lower, upper), method="trf",
            x_scale=np.array([30.0, 0.02, 90.0, 90.0]),
            max_nfev=12000, ftol=1e-11, xtol=1e-11, gtol=1e-11,
        )
        score = float(np.sum(result.fun**2))
        if best is None or score < best[0]:
            best = (score, result)

    _, opt = best
    p = opt.x.copy()
    p[0] %= 360.0; p[2] %= 360.0; p[3] %= 360.0
    constants = _make_constants(p, epoch, fixed)
    predicted = true_longitude(jd, constants)
    err = wrap_deg(predicted - target)
    train_mae, train_rmse = _metrics(err[train_mask])
    val_mae, val_rmse = _metrics(err[~train_mask])

    fit = FitResult(
        planet=planet, reference=reference, epoch_jd=epoch,
        mean_longitude_at_epoch_deg=float(p[0]),
        mean_motion_deg_per_day=float(p[1]),
        slow_apogee_deg=float(p[2]), fast_apogee_deg=float(p[3]),
        **fixed, train_count=int(train_mask.sum()),
        validation_count=int((~train_mask).sum()),
        train_mae_deg=train_mae, train_rmse_deg=train_rmse,
        validation_mae_deg=val_mae, validation_rmse_deg=val_rmse,
        success=bool(opt.success), message=str(opt.message),
    )
    details = pd.DataFrame({
        "jd": jd, "reference_lon_deg": target,
        "fitted_drigganita_lon_deg": predicted,
        "error_deg": err,
        "split": np.where(train_mask, "train", "validation"),
    })
    return fit, details


def load_comparison(path: Path, reference: str):
    df = pd.read_csv(path)
    required = {"jd", f"{reference}_lon_deg"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return df["jd"].to_numpy(float), df[f"{reference}_lon_deg"].to_numpy(float)


def save_fit(fit: FitResult, details: pd.DataFrame, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{fit.planet.lower()}_{fit.reference.lower()}"
    (output_dir / f"fitted_constants_{stem}.json").write_text(
        json.dumps(fit.to_dict(), indent=2), encoding="utf-8")
    details.to_csv(output_dir / f"fit_series_{stem}.csv", index=False)
    return output_dir / f"fitted_constants_{stem}.json"
