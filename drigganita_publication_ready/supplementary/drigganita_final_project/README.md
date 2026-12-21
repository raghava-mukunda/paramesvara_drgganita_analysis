# Computational reconstruction of selected Dṛggaṇita planetary equations

This repository contains a reproducible Python implementation of selected numerical procedures in Parameśvara's *Dṛggaṇita*, initially focused on Jupiter and Saturn. It is a research-development package, **not yet a complete or publication-ready historical ephemeris**.

## Implemented and verified: equation-table layer

`drigganita/historical/equations.py` implements the reconstruction discussed by Hirose (2021): Mādhava's 24-entry great-sine table and linear interpolation; corrected divisors; base/upright results; manda and śīghra equation arcs; and both exact square-root and historical approximate radial-distance procedures.

The validation checks 15 arguments at 6-degree intervals for three tables (manda, fast Capricorn branch, fast Cancer branch) for Jupiter and Saturn: 90 entries total. The maximum absolute discrepancy from Hirose's published integer-arcminute tables is 1 arcminute. This is a computational reproduction of Hirose's reconstruction, not a new independent philological edition.

## Provisional: date-dependent historical model

`drigganita/historical_model.py` contains an exploratory date-dependent model using the constants in `historical_constants.json`. **Do not present it as a fully validated historical ephemeris.** Publication gates remain:

1. Source-to-code derivation of the exact elapsed-time/ahargana convention and epoch's local-meridian/day-boundary convention.
2. Line-by-line verification of the signs and order of the two-stage true-longitude correction against Sarma I.3.18cd–22.
3. Documented coordinate transformation between the historical zodiac and modern comparison frame. Lahiri J2000 is a comparison convention, not a Dṛggaṇita constant.
4. Complete multi-epoch JPL Horizons comparison with matched origin, epoch, reference plane and geometric/apparent conventions.

## Installation (Windows PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -e ".[dev]"
```

## Run tests

```powershell
py -m pytest -q
```

`pytest.ini` configures the project root on the import path.

## Reproduce equation-table audits

```powershell
py -m drigganita.historical.validate_tables --planet both --radial-method approx
py -m drigganita.historical.validate_tables --planet both --radial-method sqrt
```

Detailed outputs are in `outputs/`. The 90-point approximate-method audit is also exported as CSV.

## Generate a modern comparison figure

```powershell
py date_position.py --date 2026-12-04
```

This requires internet access to JPL Horizons. It is not part of the offline test suite.

## Primary sources

1. K. V. Sarma (ed.), *Dṛggaṇita of Parameśvara*, Vishveshvaranand Vedic Research Institute, Hoshiarpur, 1963.
2. Sho Hirose, “Equation Tables in the Dṛggaṇita of Parameśvara,” in *Editing and Analysing Numerical Tables*, Ptolemaeus Arabus et Latinus Studies 2, Brepols, 2021, pp. 331–362. DOI: [10.1484/M.PALS-EB.5.127701](https://doi.org/10.1484/M.PALS-EB.5.127701).

## Research integrity

Keep source-derived quantities, Hirose's mathematical reconstruction, implementation choices, modern ephemeris outputs and exploratory fitted quantities distinct. Do not replace historical inputs with fitted modern values. Table-level reproduction does not establish date-specific predictive accuracy.


## Source-critical research extension

Read `SOURCE_CRITICAL_REPORT.md` before interpreting historical longitude outputs. It records the source-to-code audit, manuscript variants, local parameter-identifiability diagnostics, and the remaining blockers.

Generate the variant register and parameter fits (offline):

```powershell
py -m research.source_critical_audit
py -m research.parameter_identifiability
```

Run the multi-epoch JPL Horizons comparison (requires internet and `astroquery`):

```powershell
py -m research.DE441_validation --start-jd 588465.5 --end-jd 2461400.5 --step-days 9131.25 --fixed-zero-deg 23.8530555
```

**Important:** the historical time-count/epoch mapping and the signed true-longitude sequence remain provisional. The JPL script is a pipeline, not evidence that the historical model has already passed validation. See `SOURCE_CRITICAL_REPORT.md` for exact status and limitations.

## Three-model multi-epoch comparison (new)

A single driver now evaluates Dṛggaṇita, fixed-J2000 two-body Kepler, and JPL Horizons on the same monthly epoch grid. It does not fit historical constants to JPL. The Dṛggaṇita residuals are explicitly exploratory until the ahargana/calendar and signed true-longitude source audits are closed.

```bash
python -m research.run_three_model_validation \
  --start 2020-01-01 --end 2030-01-01 --cadence MS
```

Outputs are written to `outputs/three_model_validation/`:

- `jupiter_three_model_series.csv`, `saturn_three_model_series.csv`
- `jupiter_jpl_raw_vectors.csv`, `saturn_jpl_raw_vectors.csv`
- `jupiter_residuals.png`, `saturn_residuals.png`
- `summary.json` (epoch grid, JPL query conventions, and metrics)

Install dependencies first with `python -m pip install -r requirements.txt`. The fixed J2000 Lahiri offset is a comparison convention only; it is not a Dṛggaṇita source constant. The Kepler branch is compared in the JPL tropical frame; Dṛggaṇita is compared after the declared fixed sidereal offset.
