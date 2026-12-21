# Mathematical methodology

## Source conventions

The reconstruction follows the equations summarized in the supplied referee manuscript, drawing on Hirose (2021). The great-sine radius is `R = 3437;44,48 = 3437 + 44/60 + 48/3600` arcminute units. Mādhava's 24 great-sine entries are spaced at 3°45′; a zero origin is added for interpolation. Both forward and inverse great-sine operations use piecewise-linear interpolation, so inverse values are consistent with that interpolant.

The four source parameter pairs `(a,b)` are: Jupiter manda `(114;17, −311)`, Jupiter śīghra `(50, 1031)`, Saturn manda `(84;13, −1586)`, Saturn śīghra `(90;13, 300)`. Sexagesimal semicolon values are converted as `x;y = x+y/60`.

## Equation evaluation

For reduced anomaly κ in [0°,90°], let `S(κ)` be the interpolated great sine and `S⊥=S(90°−κ)`. The corrected divisor and components are:

```text
h  = a + S(κ)/b
pB = 10 S(κ)/h
pU = 10 S⊥/h
```

For manda, the correction magnitude is `μ = inverseGreatSine(pB)`, converted from degrees to arcminutes. For śīghra, define `d = R + pU` in the Capricorn branch and `d = R − pU` in the Cancer branch. The direct Euclidean radius is `r = sqrt(pB²+d²)`, and the correction is `σ = inverseGreatSine(pB R/r)`, in arcminutes. The dashboard's selectable second-order radial approximation is explicitly a modern comparator, `d + pB²/(2d) − pB⁴/(8d³)`; it is not represented as Parameśvara's historical iterative algorithm.

## Continuous sweep

Each branch is evaluated at 0.1° increments over 0–90° (901 values). Manda is zero at 0° and rises to its maximum at 90° under this magnitude convention. The two śīghra branches differ because the upright component lengthens or shortens the radial distance. The equatorward behavior is thus a geometric branch effect; the plotted magnitudes should not be read as signed longitude corrections across an entire orbit.

## Interpolation experiment

For each branch, values at 6°, 12°, …, 90° define linear, natural cubic-spline, and PCHIP interpolants. At nine points within each interval (0.6° spacing), compare each interpolated value to direct evaluation of the reconstructed equation. This yields 126 independent intermediate positions per branch. Reported error is interpolant minus direct value, in absolute arcminutes; RMS is the square root of mean squared signed error. The 0–6° initial interval and node values are excluded from this between-node error score. Methods are modern comparators, not historical techniques.

## Sensitivity and rounding

Centered differences use a perturbation of 0.1% of the absolute source parameter: `[f(a+δ)-f(a−δ)]/(2δ)` and the corresponding expression for `b`. These are local derivatives in arcminutes per parameter unit, not historical uncertainty estimates. Integer quantization uses Python's nearest-even `round` for the audit staging and truncation toward zero. Since exact half-integer results are rare, nearest-even and conventional nearest-integer agree on this dataset; this convention should be confirmed against the original source before publication.

## Table comparison provenance

The referee manuscript provides the 90 residuals `computed − published integer` in Appendix A and reports 59/90 exact matches with a maximum integer discrepancy of 1′. The user confirms that the corresponding table entries were checked against the original text. The project publishes the 90 checked integer entries in `published_table_values.csv`, together with the source-verification note, and calculates the audit fields from the reconstructed equation. The residual column is the manuscript's reported unrounded residual, retained for comparison.
