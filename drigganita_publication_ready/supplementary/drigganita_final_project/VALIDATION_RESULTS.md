# Validation report

The audit evaluates 15 arguments (6° through 90° in 6° increments) for Jupiter manda, Jupiter śīghra Capricorn, Jupiter śīghra Cancer, Saturn manda, Saturn śīghra Capricorn and Saturn śīghra Cancer: 90 entries total.

Expected values are Hirose (2021)'s published integer-arcminute entries. Intermediate precision is retained and the final equation arc is rounded to integer arcminutes. The tests require a maximum absolute discrepancy of 1 arcminute per table.

This validates numerical reproduction of selected published tables under the adopted reconstruction and interpolation scheme. It does not independently validate the Sanskrit reading, manuscript stemma, complete signed true-longitude algorithm, historical epoch/time-count convention, comparison zero-point, or long-term predictive accuracy.

Commands:
```powershell
py -m drigganita.historical.validate_tables --planet both --radial-method approx
py -m drigganita.historical.validate_tables --planet both --radial-method sqrt
py -m pytest -q
```
