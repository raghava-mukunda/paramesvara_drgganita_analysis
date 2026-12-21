# Tonight's next run: three-model planetary validation

## What this run does

It calculates Jupiter and Saturn at the same 121 monthly epochs from 2020-01-01 to 2030-01-01 using:

1. the source-parameterised Dṛggaṇita implementation (provisional date algorithm);
2. the fixed-J2000 two-body Kepler comparator;
3. JPL Horizons geometric geocentric vectors.

No historical parameter is fitted to JPL. The script writes the raw reference vectors, aligned per-epoch predictions, residual plots and a JSON summary.

## Run on macOS / Linux

Open Terminal in the extracted `drigganita_final_project` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest -q
python -m research.run_three_model_validation --start 2020-01-01 --end 2030-01-01 --cadence MS
```

If the virtual environment already exists and dependencies are installed, run only:

```bash
python -m research.run_three_model_validation --start 2020-01-01 --end 2030-01-01 --cadence MS
```

## Send back

Send the complete terminal output and the generated `outputs/three_model_validation/summary.json`. If the command fails, send the complete traceback. Do not edit `historical_constants.json` or change the Dṛggaṇita constants to improve the residuals.

## Scientific warning

The Dṛggaṇita residuals are exploratory only. The current source-critical report still marks (a) the complete Sarma I.1.7–9 ahargana/calendar conversion and (b) the signed two-stage longitude sequence in I.3.18cd–22 as unresolved. The Kepler–JPL values are a modern baseline, not a measure of the historical model's accuracy.
