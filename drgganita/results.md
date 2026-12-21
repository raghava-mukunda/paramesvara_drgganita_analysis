# Results and interpretation

## Reproducible computations

The bundled script produces **5,406 continuous sweep values** (901 for each of six branches), **756 intermediate interpolation checks** (126 per branch), and **1,092 centered sensitivity estimates** (91 anomaly positions × two parameters × six branches). All figures in the simulator are generated from the same equations; the CSV files contain the plotted data.

## Between-node interpolation accuracy

The reference is direct evaluation of the reconstructed equation. Nine equally spaced test positions in each 6° interval are not used to build the interpolants. Errors below are absolute arcminutes; RMS uses signed error before squaring.

| Branch | Linear max | Linear RMS | Natural cubic max | Natural cubic RMS |
|---|---:|---:|---:|---:|
| Jupiter manda | 0.601 | 0.259 | 0.268 | 0.066 |
| Jupiter śīghra · Capricorn | 0.810 | 0.351 | 0.397 | 0.094 |
| Jupiter śīghra · Cancer | 1.261 | 0.698 | 0.409 | 0.136 |
| Saturn manda | 0.712 | 0.325 | 0.313 | 0.078 |
| Saturn śīghra · Capricorn | 0.455 | 0.225 | 0.211 | 0.053 |
| Saturn śīghra · Cancer | 0.555 | 0.325 | 0.214 | 0.065 |

Natural cubic interpolation has lower RMS than linear interpolation in **6 of 6 branches**. PCHIP shares the same reported RMS values as the natural spline in this dataset because both act on smooth, monotone node sequences; their local shapes still differ. The śīghra curves show larger interpolation errors than manda for Jupiter, with the largest tested RMS at Jupiter's additive branch. Values are error relative to this reconstructed continuous model; they do not measure error against an unknown historical continuous function.

## Table-node comparison reported by the supplied manuscript

Using the user-checked integer entries, the nearest-integer audit yields 59 of 90 exact matches (65.6%) and a maximum discrepancy of 1′; truncation yields 43/90 exact matches and maximum discrepancy 2′. The supplied manuscript reports that its historical iterative radial-distance implementation differs from direct square-root radius by at most `9.47×10⁻⁵′` at tabulated nodes. That exact historical implementation was not available, so the dashboard labels its own selectable second-order approximation as a modern comparator instead of claiming to reproduce the historical iterative routine.

## Interpretation and limits

The calculation captures how the corrected divisor, interpolated great sine, and fast-epicycle radial geometry shape the correction magnitude. The original table readings were checked by the user against the supplied primary text. The project does **not** predict Kali epoch or give a full planetary position on a calendar date; those require additional epoch, motion, calendar, and signed-correction inputs.


## Original investigation: minimax anomaly grid

A dynamic program selects 16 nodes from a 1° candidate grid (including 0° and 90°), minimizing maximum piecewise-linear interpolation error on a 0.1° evaluation grid. The baseline is uniform 0°, 6°, …, 90° spacing.

| Branch | Uniform max error | Adaptive max error | Reduction |
|---|---:|---:|---:|
| Jupiter manda | 0.601′ | 0.354′ | 41.1% |
| Jupiter śīghra · Capricorn | 0.835′ | 0.564′ | 32.5% |
| Jupiter śīghra · Cancer | 1.261′ | 1.065′ | 15.6% |
| Saturn manda | 0.712′ | 0.476′ | 33.1% |
| Saturn śīghra · Capricorn | 0.455′ | 0.366′ | 19.5% |
| Saturn śīghra · Cancer | 0.555′ | 0.507′ | 8.6% |

The optimized grid lowers worst-case error by 8.6–41.1% for the same number of nodes. For Jupiter manda, the error falls from 0.601′ to 0.354′. This is an original modern design experiment on the reconstructed curves, not a claim about Parameśvara’s historical table-node choices. Candidate nodes are restricted to integer degrees, so the result is optimal only within that discrete search grid.
