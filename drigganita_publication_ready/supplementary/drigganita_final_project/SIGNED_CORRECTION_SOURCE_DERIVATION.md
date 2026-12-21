# Signed manda and śīghra corrections: source derivation and implementation audit

## Primary-source scope

The primary text is K. V. Sarma (ed.), *Dṛggaṇita* (1963), Part I, chapter III, printed p. 10 (scan PDF p. 26), verses I.3.18–22. The page image is preserved in the research workspace. The relevant procedural verses distinguish two calculation orders:

- I.3.18–19: apply the half manda and half śīghra corrections to the mean longitude, then complete the manda correction and subsequently the śīghra correction. I.3.22 identifies Mars, Jupiter and Saturn with this branch.
- I.3.20–21: the alternate order is used for Mercury and Venus.

The text therefore establishes the superior-planet order used for Jupiter and Saturn. It does not present a modern four-entry sign array in the form used by the program.

## Positive magnitudes and quadrant geometry

Dṛggaṇita I.3.4cd–5ab defines the base and upright portions. Hirose (2021), §3.2, translates the rule: a quadrant is three signs; in odd quadrants the base and upright are the elapsed and remaining portions, respectively, and the assignments are reversed in even quadrants. The associated great sines are always treated as positive magnitudes. Thus the unsigned equation magnitude is not itself the signed longitude correction.

Hirose §§3.7–3.8 reconstructs the manda and śīghra epicycle geometries and equations. The sign of the longitude displacement follows the orientation of the corresponding epicycle vector, not the sign of the positive sine table entry. For the superior-planet convention implemented here, with manda anomaly measured from mandocca and fast anomaly defined as mean planet minus mean Sun, the oriented longitude corrections are:

| Quadrant | Anomaly interval | Manda sign | Śīghra sign |
|---|---:|---:|---:|
| I | 0°–90° | − | − |
| II | 90°–180° | − | − |
| III | 180°–270° | + | + |
| IV | 270°–360° | + | + |

The sign changes occur at 0° and 180°, where the base sine and equation magnitude vanish. There must be no sign reversal at 90° or 270°; those are extrema of the base sine, not zero crossings. This removes the artificial discontinuities produced by the former arrays.

## Implemented sequence for Jupiter and Saturn

Let L0 be the mean geocentric longitude and λ☉ the mean Sun. Let M(κμ) and S(κσ) be the nonnegative equation magnitudes computed from the reconstructed great-sine tables and radial-distance procedure. Let εμ and εσ be the signs above.

1. Half-correction stage:

   L1 = L0 + 1/2 εμ(κμ,0) M(κμ,0) + 1/2 εσ(κσ,0) S(κσ,0).

2. Full manda stage:

   L2 = L1 + εμ(κμ,1) M(κμ,1), with κμ,1 = L1 − λμ.

3. Full śīghra stage:

   Ltrue = L2 + εσ(κσ,2) S(κσ,2), with κσ,2 = L2 − λ☉.

All longitudes are reduced modulo 360° after each stage. The final śīghra anomaly is recalculated after the full manda correction.

## Numerical replay

The revised model was run offline against the exact 121 monthly JPL Horizons vector rows per planet supplied in `three_model_validation.zip` (2020-01-01 through 2030-01-01). No historical parameter was fitted or altered. The JPL reference series was reused verbatim.

| Planet | n | Bias | MAE | RMSE | Median absolute | 95th percentile | Maximum absolute |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jupiter | 121 | +1.4951° | 4.2679° | 5.2661° | 3.9450° | 10.6078° | 11.6438° |
| Saturn | 121 | −4.7399° | 4.8775° | 5.5588° | 4.9073° | 9.1082° | 9.7438° |

Maximum month-to-month changes in computed Dṛggaṇita longitude are 9.5376° (Jupiter) and 5.1296° (Saturn); the prior discontinuous arrays produced 35.742° and 19.988° respectively in the archived original series. The new series is continuous across the 90° and 270° quadrant boundaries. This is a diagnostic of correct sign continuity, not by itself a proof of absolute historical accuracy.

## Scope limitation retained explicitly

The sign derivation does not resolve the separate calendar issue: `ahargana()` currently uses continuous Julian-day subtraction from the conventional Kali epoch. That implementation must be audited against Sarma I.1.7–9 before the date-to-position model is described as a complete historical calendar implementation. Likewise, the fixed J2000 Lahiri offset in the comparison remains a declared modern comparison convention, not a Dṛggaṇita source parameter.

## References

- Parameśvara, *Dṛggaṇita*, ed. K. V. Sarma, Vishveshvaranand Indological Series 30 (Hoshiarpur, 1963), I.3.4cd–5ab and I.3.18–22, printed p. 10 (scan PDF p. 26).
- Sho Hirose, “Equation Tables in the *Dṛggaṇita* of Parameśvara,” in M. Husson, C. Montelle and B. van Dalen (eds.), *Editing and Analysing Numerical Tables*, PALS 2 (Turnhout: Brepols, 2021), pp. 331–362, especially §§3.1–3.8, DOI: 10.1484/M.PALS-EB.5.127701.
