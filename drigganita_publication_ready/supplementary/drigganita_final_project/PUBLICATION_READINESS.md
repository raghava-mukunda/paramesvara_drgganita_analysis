# Publication readiness after source and coordinate audit

## Completed and reproducible

- Jupiter/Saturn equation magnitudes reconstructed from Sarma Part I and Hirose (2021).
- 90 equation-table entries audited; the existing table-audit outputs are retained.
- Superior-planet correction order follows Sarma I.3.18–19 and I.3.22.
- Signed correction implementation uses continuous quadrant signs; regression tests cover both sides of quadrant boundaries.
- 242 JPL Horizons geometric geocentric vector epochs (121 each for Jupiter and Saturn) were archived and compared.
- JPL ecliptic reference plane identified as the fixed ecliptic and mean equinox of the reference epoch (J2000); the fixed J2000 comparison offset is explicitly identified as a comparison convention, not a historical Dṛggaṇita constant.
- Kali-day annual rule and epoch offset independently audited; see `AHARGANA_SOURCE_AUDIT.md`.
- Automated test suite: 57 passed in the packaged environment.

## Numerical results of the corrected-sign comparison

| Metric | Jupiter | Saturn |
|---|---:|---:|
| MAE | 4.2679° | 4.8775° |
| RMSE | 5.2661° | 5.5588° |
| Maximum absolute error | 11.6438° | 9.7438° |

These are model residuals under the declared JD instant mapping and fixed J2000 sidereal comparison origin. They are not asserted as intrinsic historical accuracy limits.

## Required wording in the manuscript

1. Describe `JD - 588465.5` as the continuous elapsed-time coordinate used for modern JPL instant comparisons. Do not call it a literal implementation of the traditional Saka-year/month/tithi converter in I.1.7–9.
2. Explain that the 2010 Kali-ahargaṇa example independently confirms the integer-day epoch offset.
3. State that Horizons vectors use the fixed ecliptic and mean equinox of the reference epoch (J2000); the 23.8530555° offset is a declared Lahiri J2000 comparison convention, not a source-derived Dṛggaṇita constant.
4. Describe the signed quadrant rule as a geometric reconstruction from the oriented epicycle displacement and the positive base/upright magnitudes. Do not claim that Sarma prints an explicit four-sign table.
5. Keep the Kepler comparator described as fixed-J2000 osculating elements propagated in a two-body model, not as a precision modern ephemeris.

## Editorial decision

The computational reconstruction and the stated modern-instant comparison are reproducible. The paper can be submitted as a computational/historical reconstruction study if it uses the limitations and conventions above, includes the source audit and avoids claiming that the residuals are a pure measure of Parameśvara's historical predictive accuracy. A stronger claim about source-literal traditional-calendar date conversion would require a separately validated converter accepting the relevant traditional calendar fields.
