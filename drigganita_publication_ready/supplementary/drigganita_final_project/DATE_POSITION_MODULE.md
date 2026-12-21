# Date-specific historical Dṛggaṇita position image

Run from the project root:

```powershell
py date_position.py --date 2026-12-04
```

The active Dṛggaṇita series is independently initialized from the Kali epoch,
the Sun/Jupiter/Saturn dhruvas, historical revolution/day counts, long-period
corrections, and Jupiter/Saturn apogees. It does not use modern Kepler or JPL
positions as model inputs.

The output PNG shows geocentric ecliptic longitude markers for JPL, fixed-J2000
Kepler, and historical Dṛggaṇita for Jupiter and Saturn. CSV and JSON files
include all model longitudes and wrapped longitude residuals.

Dṛggaṇita computes longitude here, not ecliptic latitude. The figure therefore
uses a polar longitude display rather than inventing a Dṛggaṇita latitude.

For the comparison only, JPL and Kepler J2000 ecliptic longitudes are shifted
by the fixed Lahiri J2000 offset declared in historical_constants.json. This
is a modern coordinate-frame convention, not a Parameśvara constant.
