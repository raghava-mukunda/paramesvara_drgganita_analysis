# Dṛggaṇita computational reconstruction paper package

## Main manuscript
- `manuscript.pdf`: compiled 15-page double-anonymous manuscript.
- `manuscript.tex`: editable LaTeX source.
- `sn-jnl.cls`: Springer Nature class used to compile the manuscript.
- Figure assets are included alongside the manuscript.

## Supplementary software
- `supplementary/drigganita_final_project/`: Python implementation, equation-table audits, tests, source audits, and validation outputs.

## Scope of the paper
The paper's principal validated result is the computational reconstruction of the Jupiter and Saturn manda/śīghra equation magnitudes and their comparison against 90 published table entries. All 90 computed entries are within one arcminute; 59 match exactly.

The fixed-J2000 two-body Kepler versus JPL Horizons comparison is reported as a separate modern baseline. It is not used as a test of Parameśvara's historical model.

The paper does not claim a complete source-level date-specific historical ephemeris, nor does it claim that the modern JPL residuals measure the intrinsic historical accuracy of Dṛggaṇita. The full traditional-calendar converter and historical zodiacal zero-point transformation are outside the validated scope.

## Reproducibility
The supplementary project contains its own README, requirements, tests, and output files. From `supplementary/drigganita_final_project/`, install dependencies with `python3 -m pip install -r requirements.txt` and run `python3 -m pytest -q`.
