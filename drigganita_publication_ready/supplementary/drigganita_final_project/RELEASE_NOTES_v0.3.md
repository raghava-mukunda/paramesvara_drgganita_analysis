# Release 0.3.0

## Added
- Source-critical report based on Sarma (1963) and Hirose (2021).
- Explicit Jupiter/Saturn manuscript alternatives reported by Hirose.
- Reproducible local parameter fitting and Jacobian-conditioning diagnostics.
- Multi-epoch JPL Horizons comparison script.
- Tests for manuscript-variant register.

## Validation
- 37 offline tests pass.
- Python compilation succeeds for research, historical, ephemeris and fitting modules.
- Equation-table reproduction remains within 1 arcminute of published integer tables.

## Limitations
The full historical ahargana/calendar conversion, signed true-longitude source mapping and live JPL comparison remain open. See `SOURCE_CRITICAL_REPORT.md`.
