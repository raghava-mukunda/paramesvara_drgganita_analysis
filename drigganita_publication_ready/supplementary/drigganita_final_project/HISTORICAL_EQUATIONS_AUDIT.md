# Historical Dṛggaṇita equation engine

This is a new, isolated implementation in `drigganita/historical/`. It does
not overwrite the earlier provisional `drigganita/model.py`.

## Source basis

- Hirose (2021), §3.2 and Table 3: positive base/upright great sines and
  Mādhava's 24-entry sine table (3°45′ spacing).
- Hirose (2021), §3.7, equations (12)–(13): slow equation.
- Hirose (2021), §3.8, equations (14)–(19): fast equation, exact radial
  distance and historical approximation.
- Hirose (2021), Tables 10 and 12: Jupiter and Saturn equation-table checks.
- Sarma (1963), DG 1.3.4cd–18ab and DG 2.32–40.

The great-sine radius is R = 3437;44,48. Table interpolation is linear.
Intermediate fractions are retained; equation-table values are rounded only
at the final step to integer arcminutes.

## Run table validation

From the project root:

```powershell
py -m drigganita.historical.validate_tables --planet both --radial-method approx
py -m drigganita.historical.validate_tables --planet both --radial-method sqrt
py -m pytest -q
```

The validation compares 15 entries at 6-degree intervals for the slow
equation and both fast radial branches for Jupiter and Saturn. The acceptance
criterion in the tests is a maximum discrepancy of one arcminute against
Hirose's published integer tables. Differences of up to one minute can arise
from the source table's integer rounding and the digitized interpolation
values; the full report records every individual difference.

## Equations

Corrected divisor:

    h = a + Sin(kappa)/b

Results:

    pB = 10 Sin(kappa)/h
    pU = 10 Sin(90 degrees - kappa)/h

Slow equation:

    mu = arcSin(pB)

Fast equation:

    sigma = arcSin(pB R / R_sigma)

Exact radial distance:

    R_sigma = sqrt(pB^2 + (R +/- pU)^2)

The upright result is subtracted in quadrants II and III, and added in I
and IV.

Historical approximation:

    d = R +/- pU
    q1 = pB^2/(2d)
    d1 = d + q1
    q2 = (q1^2/2 + q1/34)/d1
    R_sigma = d1 - q2

## Important limitation: signed longitude corrections

Hirose §3.1 describes the two-stage sequence: apply half of both equations,
then recompute and apply both full equations. The table entries are unsigned
equation magnitudes. The two-stage function therefore requires explicit
`slow_sign(anomaly)` and `fast_sign(anomaly)` callbacks instead of silently
assuming a sign convention. Those sign callbacks must be transcribed and
checked against the relevant true-planet verses in Sarma's edition before
using this module for final longitudes.

This release validates equation magnitudes and the two radial-distance
methods. It does NOT claim a fully validated signed true-longitude algorithm.


## 5. Clause-level reconstruction of the superior-planet correction order

The Sarma critical-edition scan was re-opened at Part I, printed p. 10 (PDF p. 26), containing I.3.17–22. Verses I.3.18–19 give the slow-first sequence: the mean longitude is first corrected by the half manda and half śīghra terms; the full manda term is then applied to the intermediate longitude; the full śīghra term is evaluated from the longitude after that full manda correction. Verses I.3.20–21 state the converse fast-first sequence. I.3.22 assigns the slow-first branch to Mars, Jupiter and Saturn, and the fast-first branch to Mercury and Venus.

Accordingly, the Jupiter/Saturn implementation now computes

\[
L_{1}=L_{m}+\frac{1}{2}\Delta_{M}(L_m)+\frac{1}{2}\Delta_{S}(L_m),
\]
\[
L_{2}=L_{1}+\Delta_{M}(L_{1}),
\qquad
L_{\mathrm{true}}=L_{2}+\Delta_{S}(L_{2}),
\]

where each correction is evaluated using its own anomaly and the sign selected by the corresponding quadrant. The important implementation detail is that the final śīghra anomaly is recomputed from \(L_2\), not from \(L_1\). The earlier implementation evaluated both full corrections at \(L_1\); that shortcut has been removed. The regression test `test_superior_planet_full_sighra_anomaly_is_recomputed_after_manda` checks this dependency for both planets.

The half-correction stage is commutative at the level of the two scalar additions because both are evaluated from the original mean longitude. The final stage is not commutative: the second correction's anomaly depends on the first full correction. This is why the order in I.3.22 matters computationally.
