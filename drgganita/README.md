# Dṛggaṇita equation reconstruction — presentation kit

This folder contains an offline simulator and a reproducible numerical-analysis package for the Jupiter and Saturn manda and śīghra equation procedures described in the supplied research manuscript.

## Start the demo

Open `index.html` in a current browser. No installation, network connection, server, or external API is required. Choose planet, equation, anomaly, branch, radial-distance mode, and parameter offset. The **Demo steps** button walks through a short interaction.

To regenerate the CSV analysis with the bundled Python runtime used in this session, run:

```powershell
python analysis.py
```

The script uses only the Python standard library. It writes the CSV and JSON files beside itself.

## Contents

- `index.html` — interactive live calculation, continuous curve, interpolation experiment, radial-distance comparison, sensitivity view, and demo sequence.
- `analysis.py` — reconstruction and reproducible data generation.
- `madhava_sine_table.csv` — 24 source sine entries plus the 0° origin.
- `continuous_sweep.csv` — 901 samples for each of six branches (5,406 rows).
- `interpolation_accuracy.csv` — 126 independent within-interval positions per branch (756 rows).
- `parameter_sensitivity.csv` — centered finite differences for (a) and (b).
- `adaptive_grid_optimization.csv` — minimax node placement versus a uniform 6° grid.
- `table_node_audit.csv` — 90 table-node rows with residual provenance disclosed in each row.
- `published_table_values.csv` — 90 integer table entries with user-confirmed source-check status.
- `results.json` — summary metrics and provenance note.
- `methodology.md`, `results.md`, `demo_guide.md` — research and presentation notes.

## Research boundary

This is a reconstruction of equation magnitudes, not a date-specific ephemeris or a Kali-epoch prediction. The supplied referee manuscript identifies Hirose (2021) as the source of its parameters and table entries, cross-checked against Sarma (1963), and gives the pointwise unrounded residuals. The user has checked the supplied table readings against the original text and confirms that they are reliable. The `published_table_values.csv` and table audit are packaged on that basis; the residual values are carried over from the manuscript. The original implementation repository mentioned in the manuscript was not available, so the historical radial-distance routine is not independently reconstructed here. The main continuous, interpolation, and adaptive-grid experiments are generated from the stated equations and sine table.

Before journal submission, replace this audit staging with a manually checked transcription of the primary table verses and the exact historical radial-distance routine from the source repository, and add full bibliographic citations in the target journal style.
