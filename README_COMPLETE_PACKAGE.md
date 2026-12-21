# Dṛggaṇita — Complete Project Package

This bundle consolidates the project files that are available in the current working environment.

## Main project: reconstruction and numerical investigation

`core_offline_simulator_source_archive.zip` contains the offline browser simulator and Python analysis package:
- `index.html` — interactive dashboard
- `analysis.py` — numerical reconstruction and analysis
- source great-sine table and published table values
- continuous sweep, interpolation, sensitivity and adaptive-grid CSV outputs
- methodology, results and demonstration guide

Extract that ZIP and open `drgganita/index.html` in a modern browser for the offline simulator.
To regenerate its analysis outputs, run `python analysis.py` from the extracted project directory.

## Presentation deliverables
`presentation_and_poster/` contains the editable PowerPoint presentation, editable A3 portrait poster, and PDF exports.

## Manuscript and audit
`manuscript_and_numerical_audit/` contains the referee-revised LaTeX manuscript and PDF, table-ablation CSVs, residual plots, and the restored epicycle geometry figure.

## Supplementary project
`supplementary_historical_reconstruction_and_date_position_project.zip` contains a broader historical reconstruction/date-position research branch. It is separate from the core adaptive-table-design simulator and should not be conflated with the presentation's principal numerical study.

## Important revision-status note
The user previously reported completing “Revision 1”, including corrected PCHIP endpoint slopes, recomputed interpolation metrics, a revised dashboard, separate parameter controls, selectable node budgets, and a 30/30 independent minimax check.

The exact Revision 1 ZIP that was stored in the user's Windows Codex output directory is not present in the current working files. Therefore, this bundle includes the available `drgganita.zip` core simulator archive, not a verified byte-for-byte copy of that Windows Revision 1 archive. The revised manuscript, figures, presentation, and audit materials are included separately. Before treating the bundled dashboard's PCHIP implementation as the corrected Revision 1 version, compare it against the Revision 1 source: the available dashboard source predates that correction.

## Scope
The project reconstructs and numerically investigates correction magnitudes for Jupiter and Saturn. It is not, in its core presentation version, a complete date-specific planetary ephemeris predictor.
