"""Fit equation parameters to integer tables and quantify local identifiability.

The target table values are rounded to whole arcminutes. Consequently, the
least-squares fit is descriptive, not a claim that the fitted parameters are
historically authentic. The singular values expose parameter trade-offs.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from drigganita.historical.equations import (
    EquationParameters, HIROSE_TABLES, TABLE_ANOMALIES,
    slow_equation, fast_equation,
)
from drigganita.historical.validate_tables import PARAMS
from research.manuscript_variants import table_with_reading


def _pred_slow(x):
    p = EquationParameters(float(x[0]), float(x[1]))
    return np.array([slow_equation(k, p, table_reduced_anomaly=True)*60 for k in TABLE_ANOMALIES])


def _pred_fast(x):
    p = EquationParameters(float(x[0]), float(x[1]))
    cap = [fast_equation(k, p, "approx", table_reduced_anomaly=True,
                         table_radial_branch="add")*60 for k in TABLE_ANOMALIES]
    can = [fast_equation(k, p, "approx", table_reduced_anomaly=True,
                         table_radial_branch="subtract")*60 for k in TABLE_ANOMALIES]
    return np.array(cap + can)


def fit_one(planet: str, series: str, reading: str = "edition") -> dict:
    source = PARAMS[planet][0 if series == "slow" else 1]
    table = table_with_reading(planet, reading)
    if series == "slow":
        y = np.asarray(table["slow"], dtype=float)
        fn = _pred_slow
    else:
        y = np.asarray(table["fast_capricorn"] + table["fast_cancer"], dtype=float)
        fn = _pred_fast
    fit = least_squares(lambda x: fn(x)-y, [source.a, source.b],
                        bounds=([1.0, -20000.0], [1000.0, 20000.0]),
                        x_scale="jac", max_nfev=10000, diff_step=1e-5)
    singular = np.linalg.svd(fit.jac, compute_uv=False)
    condition = float(singular[0]/singular[-1]) if singular[-1] > 0 else float("inf")
    residual = fit.fun
    return {
        "planet": planet, "series": series, "table_reading": reading,
        "source_a": source.a, "source_b": source.b,
        "least_squares_a": float(fit.x[0]), "least_squares_b": float(fit.x[1]),
        "rms_residual_arcmin": float(np.sqrt(np.mean(residual**2))),
        "max_abs_residual_arcmin": float(np.max(np.abs(residual))),
        "jacobian_rank": int(np.linalg.matrix_rank(fit.jac)),
        "jacobian_singular_values": [float(v) for v in singular],
        "jacobian_condition_number": condition,
        "interpretation": "Local numerical identifiability only; integer-rounded table values do not uniquely determine the historical parameters."
    }


def main():
    out = []
    for planet in ("Jupiter", "Saturn"):
        for series in ("slow", "fast"):
            for reading in ("edition", "manuscripts_CDE"):
                out.append(fit_one(planet, series, reading))
    path = Path("outputs/research/parameter_identifiability.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
