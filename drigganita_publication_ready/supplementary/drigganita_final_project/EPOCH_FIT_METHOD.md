# Common epoch fit methodology

The script `fit_kali_epoch_today.py` calibrates one epoch parameter against
JPL Jupiter and Saturn geocentric longitudes on a selected observation date.

## Held-fixed quantities
- Zero-Kali *dhruva* values in `historical_constants.json`.
- Revolution counts and civil-day denominators.
- Long-period correction rates.
- *Manda* apogees.
- Hirose (2021) *manda* and *śīghra* equation parameters.
- The signed correction rules currently encoded in `historical_model.py`.

## Varied quantity
Only the epoch Julian Day is varied. For each candidate epoch, the code
recomputes elapsed days, mean Jupiter/Saturn longitudes, mean Sun, anomalies,
and the complete two-stage *manda–śīghra* corrected longitudes.

## Objective
JPL geometric ecliptic longitude is converted to the configured J2000 Lahiri
sidereal comparison frame. The joint objective is the sum of squared wrapped
longitude residuals for Jupiter and Saturn. Separate single-planet optima are
also reported.

## Search
A coarse grid spans 4000 BCE through 1000 BCE using the proleptic Julian
calendar for interval boundaries. The best grid-local minima are refined
using bounded scalar minimization. The top candidate epochs are saved.

## Interpretation and limitations
A fit to one modern date is calibration, not out-of-sample validation. Due to
the periodicity of longitude, the objective may have multiple alias minima.
The result depends on the adopted coordinate zero point and on the encoded
signed correction sequence. The current historical model computes longitude,
not an independent ecliptic latitude; therefore latitude is not included in
the fit. Historical identification requires additional primary-source
validation and held-out-date performance, and must not be inferred solely
from the lowest single-date residual.
