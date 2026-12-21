# Coordinate-frame audit for the JPL comparison

## Horizons reference plane

The archived Horizons vectors were requested with `vectors(refplane="ecliptic", aberrations="geometric")` from geocentric centre `500@399`. The Horizons manual defines the standard-epoch ecliptic as the fixed ecliptic plane and mean equinox of the reference epoch; the astroquery API documents `refplane="ecliptic"` as the ecliptic and mean equinox of the reference epoch. This is a fixed J2000 frame, not an ecliptic-of-date frame.

## Transformation used

Dṛggaṇita's output is a zodiacal (sidereal) longitude. The modern JPL vector longitude is measured from the J2000 mean equinox. The comparison converts the JPL tropical/J2000 longitude to the adopted J2000 sidereal comparison origin by

\[
\lambda_{\rm J2000,sid}=\operatorname{wrap}_{360}
(\lambda_{\rm J2000,trop}-A_{\rm Lahiri,J2000}),
\]

where the project uses \(A_{\rm Lahiri,J2000}=23.8530555^\circ\). This is a declared comparison convention, not a parameter attributed to Parameśvara. A fixed offset is appropriate here because both coordinates are expressed in a fixed J2000 ecliptic/equinox frame. A date-varying ayanāṃśa would instead be required if the JPL output were ecliptic-of-date.

## Comparison limitations

This transformation aligns the longitude origins by a stated modern convention; it does not prove that the historical Dṛggaṇita zero-point is exactly identical to the adopted Lahiri realization. The manuscript should call the result a fixed-origin sidereal comparison and include a sensitivity analysis for plausible zero-point perturbations. Do not label the offset a Dṛggaṇita source constant.
