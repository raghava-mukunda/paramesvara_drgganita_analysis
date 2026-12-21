# Historical constants audit: Jupiter and Saturn

## Epoch and elapsed-day variable

- Conventional epoch: beginning of Kali Yuga, 18 February 3102 BCE (Julian calendar).
- Julian Day anchor used by the project: JD 588465.5.
- Elapsed-day variable: `A = JD - 588465.5`.
- Dṛggaṇita I.1.7 gives the Kali-year-to-day rule: Kali years multiplied by 1461/4, with the result increased by its 42077th part. The program accepts a Julian Date and uses the equivalent elapsed civil-day coordinate directly; the calendrical conversion rule is retained here for source audit and should be implemented separately if the input is an Indian civil-calendar date rather than a JD.

## Mean-motion constants

The first-part bhūtasaṃkhyā values are cross-checked against the second-part kaṭapayādi values.

| Body | Revolutions | Civil days | Implied period (days) | Source |
|---|---:|---:|---:|---|
| Sun | 116 | 42,370 | 365.25862 | I.1.10; II.2 |
| Jupiter | 53 | 229,613 | 4,332.32075 | I.1.16; II.6 |
| Saturn | 13 | 139,955 | 10,765.76923 | I.1.18; II.8 |

The base mean daily motion is `360 * revolutions / civil_days` degrees per civil day.

## Long-period corrections

- Sun: subtract 1 arcminute per 45,486 days.
- Jupiter: add 1 arcsecond per 141,478 days.
- Saturn: subtract 1 arcminute per 1,395,953 days.

These are implemented as continuous linear corrections to the mean longitude, proportional to elapsed days from the Kali epoch. This interpretation follows the wording “one minute/second per N days”; it is not a new fitted parameter.

## Zero-Kali dhruvas

The decoded zero-Kali corrections are:

| Body | Source quantity | Decimal degrees | Operation |
|---|---|---:|---|
| Sun | +20′22″ | +0.3394444444° | Add |
| Jupiter | −2°59′ | −2.9833333333° | Subtract |
| Saturn | +4°08′ | +4.1333333333° | Add |

The mean longitude at elapsed day A is `dhruva + mean motion * A`, reduced modulo 360 degrees.

The zero-Kali dhruvas are mean-position offsets, not true longitudes and not the modern J2000 positions.

## Apogees and fast reference

- Jupiter *manda* apogee: 5 signs 22 degrees = 202 degrees.
- Saturn *manda* apogee: 7 signs 26 degrees = 266 degrees.
- For Jupiter and Saturn, the *śīghra* reference is the mean Sun.

## Equation parameters

Hirose (2021), Table 5:

| Planet | Manda a | Manda b | Śīghra a | Śīghra b |
|---|---:|---:|---:|---:|
| Jupiter | 114;17 | -311 | 50 | 1031 |
| Saturn | 84;13 | -1586 | 90;13 | 300 |

Great-sine radius: `R = 3437;44,48`.

## Sign and iteration convention

The implementation applies the two-stage procedure described by Hirose §3.1: half of each equation to the mean planet, followed by recomputation and application of both full equations. The quadrant sign sequence is encoded explicitly in `historical_model.py`. It should be checked against a line-by-line translation of Dṛggaṇita I.3.18cd–22 before describing the complete signed longitude procedure as philologically settled.

## Coordinate-frame warning

Dṛggaṇita's zodiacal longitudes are in a sidereal sign framework. The project converts modern JPL/Kepler J2000 ecliptic longitudes to a comparison frame by subtracting a fixed Lahiri J2000 offset of 23.8530555 degrees. This is a declared modern comparison convention, not a parameter supplied by Parameśvara. A source-specific zero point/ayanāṃśa should replace it if established.

## Sources

1. K. V. Sarma (ed.), *Dṛggaṇita* (1963), Part I, chs. 1–3, especially I.1.7–24, I.2.1–6 and I.3.1–22.
2. Sho Hirose (2021), “Equation Tables in the Dṛggaṇita of Parameśvara,” *Editing and Analysing Numerical Tables*, pp. 331–362, DOI 10.1484/M.PALS-EB.5.127701.
3. “Dṛggaṇita,” Numbers in Sanskrit Verse, decoded text and source notes, which cross-check the Part I bhūtasaṃkhyā values against Part II kaṭapayādi readings.
