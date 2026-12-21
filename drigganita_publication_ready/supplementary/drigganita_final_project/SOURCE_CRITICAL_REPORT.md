# Source-critical reconstruction status (6 December 2026)

## Scope and evidence

The primary text used here is K. V. Sarma (ed.), *Dṛggaṇita of Parameśvara* (Hoshiarpur, 1963), a 48-page scan of the printed critical edition. The equation-table analysis is Sho Hirose, “Equation Tables in the Dṛggaṇita of Parameśvara,” *Editing and Analysing Numerical Tables* (2021), pp. 331–362, DOI 10.1484/M.PALS-EB.5.127701.

The Sarma scan's PDF page numbers differ from the printed pagination: the mathematical text begins around PDF page 18 (printed page 1). Hirose's printed pages are 331–362; the PDF is 32 pages.

## 1. Source-to-code reconstruction: what is established

### 1.1 Mean-motion inputs

Sarma Part I, I.1.10–24, gives revolution counts and civil-day denominators. The scan shows the following entries (Sarma PDF pages 18–20):

| Body | Revolutions | Civil-day denominator | Mean period (days) |
|---|---:|---:|---:|
| Sun | 116 | 42,370 | 365.25862069 |
| Jupiter | 53 | 229,613 | 4,332.32075472 |
| Saturn | 13 | 139,955 | 10,765.76923077 |

The mean-motion arithmetic in the software uses `360 * revolutions / civil_days`. The corresponding Part II kaṭapayādi data are a second representation in the same treatise, not an independent observational dataset. These constants are suitable for transcription-level checks, but not yet proof of the epoch/time-conversion implementation.

### 1.2 Dhruvas, apogees, and equation parameters

Sarma Part I, II.1–6 gives the zero-Kali dhruvas. For the two planets in scope:

- Jupiter: subtract 2°59′.
- Saturn: add 4°08′.

Sarma I.3.1–4ab supplies the manda and śīghra reference rules; Hirose's reconstruction identifies Jupiter's manda apogee as 202° and Saturn's as 266°, with the fast reference at the mean Sun.

Hirose (2021), Table 5, p. 345, gives the equation parameters used in the code:

| Planet | Manda `a` | Manda `b` | Śīghra `a` | Śīghra `b` |
|---|---:|---:|---:|---:|
| Jupiter | 114;17 | −311 | 50 | 1031 |
| Saturn | 84;13 | −1586 | 90;13 | 300 |

The great-sine radius is 3437;44,48 (Hirose, Table 3, p. 340). The Mādhava sine entries are tabulated at 3°45′ intervals and the reconstruction uses linear interpolation.

### 1.3 Equation equations and radial distance

The code's equation-magnitude implementation follows Hirose §§3.2–3.8 and Sarma I.3.4cd–18ab:

- Positive base and upright great sines are selected by quadrant.
- Corrected divisor: `h = a + Sin(kappa)/b`.
- Base and upright results: `p_B = 10 Sin(kappa)/h`, `p_U = 10 Sin(90°−kappa)/h`.
- Manda equation: convert `p_B` to an arc using the inverse Mādhava table.
- Śīghra equation: `sigma = arcsin(p_B R / R_sigma)`.
- Exact radial distance: `R_sigma = sqrt(p_B² + (R ∓ p_U)²)`.
- Alternative historical construction: `q1 = p_B²/(2d)`, `d1 = d+q1`, `q2 = (q1²/2 + q1/34)/d1`, `R_sigma = d1−q2`.

The code keeps the two radial-distance methods separate. Hirose reports that the approximation is increasingly low as the fast equation grows and that its difference from the square-root method exceeds 1′ around fast equations above 2000′ (pp. 350–351). For Jupiter and Saturn, the tabulated fast equations remain below that threshold, but both methods should still be retained for reproducibility.

### 1.4 Arc versus sine

A critical source interpretation: the numerical entries in the Part II equation verses are arc lengths, despite being called *jīva/jyā* in some verses. Hirose §4.1, pp. 351–352, demonstrates this and explains that the arcs are what is needed for true-planet calculations. The code's table comparison is therefore in integer arcminutes of equation arc, not raw sine values.

## 2. Manuscript/editorial variants quantified

Hirose's Tables 10 and 12 report the following numerically distinct alternatives for Jupiter and Saturn. They are transcribed into `research/manuscript_variants.py` and `outputs/research/manuscript_variants.csv`.

| Planet | Table series | Anomaly | Printed edition | Mss. C/D/E | Difference |
|---|---|---:|---:|---:|---:|
| Jupiter | Manda | 42° | 215′ | 227′ | +12′ |
| Saturn | Śīghra, Capricorn hemisphere | 78° | 325′ | 315′ | −10′ |
| Saturn | Śīghra, Capricorn hemisphere | 84° | 332′ | 312′ | −20′ |

These alternatives must not be silently averaged. The Jupiter and Saturn equation tables are retained as separate readings. The source gives a broader manuscript-group argument in Hirose §4.3 and Table 15, p. 357: manuscript families do not always transmit the same combination of parameters and equation tables, and the printed edition may conflate readings. However, the three Jupiter/Saturn alternatives above are not, by themselves, proof of a fully coherent alternative Jupiter/Saturn parameter set. They may reflect local corruption or a distinct table state; that question remains open.

A key limitation: the two uploaded PDFs are Sarma's printed critical edition and Hirose's analysis. They do not contain complete images/transcriptions of all five underlying manuscripts. We can report Hirose's apparatus and variants, but cannot claim to have independently collated the palm-leaf manuscripts.

## 3. Parameter sensitivity and identifiability

`research/parameter_identifiability.py` fits the two equation parameters `(a,b)` to the published integer-arcminute tables using the same sine interpolation and radial-distance algorithms. It retains fractional model values during fitting and compares them with integer table entries.

The output `outputs/research/parameter_identifiability.json` includes:

- source parameter values;
- least-squares parameter values;
- RMS and maximum residuals in arcminutes;
- numerical Jacobian rank;
- singular values and Jacobian condition number.

This is a local identifiability diagnostic, not a claim that least-squares values supersede the historical source. Because the table is rounded to whole arcminutes and `a` and `b` can trade off against one another, fitted values are not uniquely established by a small residual. The condition numbers are reported explicitly to expose this issue.

The variant fitting runs are especially important: a few isolated alternative entries can substantially worsen the global fit when all other entries are unchanged. This cautions against interpreting a handful of variant numbers as a coherent parameter revision without a complete manuscript-level argument.

## 4. Historical time count and epoch: not yet closed

Sarma I.1.7–9 (PDF page 18) does not merely define the elapsed time as an arbitrary Julian-Date subtraction. It gives a calendrical procedure beginning with Śaka years and includes the constants 3179, 1461/4 and 42077, followed by further day/tithi adjustments in verses 8–9. The scan's layout and apparatus must be interpreted together before coding a date conversion.

The existing software currently uses `ahargana = JD − 588465.5`. That is a convenient continuous elapsed-day coordinate, but it is **not yet demonstrated to be exactly equivalent** to the full I.1.7–9 procedure for an Indian civil-calendar date, local day boundary and Ujjain meridian. Accordingly:

- `KALI_EPOCH_JD = 588465.5` corresponds to 18 February 3102 BCE (Julian calendar) at 0h UT. It is not automatically equivalent to midnight at a historical Indian reference meridian; the source-specific local-time convention still has to be established.
- The continuous JD difference is an implementation assumption. If the intended epoch is a local midnight, the anchor must be shifted by the longitude/time convention before the historical day count is used.
- No claim is made that the source's full calendar conversion has been reconstructed.

This is a blocking item for publication-quality historical longitudes. A correct reconstruction needs an explicit calendar/date convention, the meridian/time-of-day rule, and a tested conversion from the source's Śaka-year calculation to a common time scale.

## 5. Signed true-longitude algorithm: operation order reconstructed

The primary Sarma scan was re-opened at Part I, printed p. 10 (PDF p. 26), and I.3.18–22 was mapped clause by clause to the computational sequence. I.3.18–19 state the slow-first branch: half manda and half śīghra are used to form the intermediate longitude; the full manda correction is then applied; the full śīghra correction is evaluated from the longitude after the full manda correction. I.3.20–21 state the reverse fast-first branch. I.3.22 assigns slow-first to Mars, Jupiter and Saturn, and fast-first to Mercury and Venus.

The Jupiter/Saturn implementation now follows that sequential dependency. In particular, the final śīghra anomaly is recomputed after the full manda correction; it is no longer evaluated from the earlier half-corrected intermediate longitude. A regression test verifies the dependency for both planets. The quadrant sign functions remain explicit and are tied to the kṣaya-dhana-dhana-kṣaya sequence for manda and its reverse for śīghra, as described in the text's correction verses and the traditional rule.

The remaining calendrical distinction is narrower: the code accepts Julian Date and computes continuous elapsed days from the conventional Kali epoch. I.1.7–9 express the corresponding elapsed-day count from a Śaka-calendar input, with the 3179-year offset, 1461/4 factor, 42077th-part correction and day/tithi adjustments. Since the present validation grid is already expressed as JD, the input is not being reconstructed from a Śaka civil date; the manuscript should state this JD-to-ahargana convention explicitly rather than claim to implement the Śaka-date conversion routine. This is a documented input convention, not a missing equation model.

## 6. Modern ephemeris validation: pipeline supplied, results not yet claimed

`research/DE441_validation.py` supplies a multi-epoch JPL Horizons comparison pipeline for Jupiter and Saturn. It queries geometric geocentric vectors, records raw coordinates, computes wrapped longitude residuals, and writes per-planet CSVs and a JSON summary.

The comparison offset (default 23.8530555°) is a fixed J2000 Lahiri convention, exposed as a command-line argument. It is a modern comparison convention, not a Dṛggaṇita parameter. The output must be labelled provisional until the historical time conversion and signed true-longitude algorithm are resolved. The query uses the Horizons ecliptic vector reference plane and geometric convention; the exact service solution/metadata must be archived with each run.

This environment did not have `astroquery` installed during the audit, and no live DE441/Horizons dataset was downloaded in this run. The pipeline is included but no numerical JPL residual result is asserted here.

## 7. Error evolution and final claim boundary

Once the two blocking source reconstructions are closed, run the supplied multi-epoch comparison on a dense grid and on a separate held-out date set. Report:

- wrapped longitude residual versus epoch;
- bias, median absolute error, RMS and maximum absolute error;
- residual trends and periodic structure;
- separate effects of equation-table variant choice, radial-distance method, and coordinate zero-point;
- sensitivity to historical parameters without fitting them to the validation dates.

Do not optimize epoch, zero-point and mean motion together without an identifiability analysis. A single-date fit is highly alias-prone and is not historical evidence.

## 8. Status summary

| Workstream | Status | Publication gate |
|---|---|---|
| Equation magnitudes | Reconstructed and tested against Hirose | Complete for Jupiter/Saturn table scope |
| Published table variants | Three Jupiter/Saturn numerical alternatives encoded | Partial: manuscript-level collation unavailable |
| Parameter sensitivity | Local least-squares/Jacobian analysis generated | Partial: uncertainty model should be expanded |
| Ahargana/calendar conversion | Source verses located; interpretation not implemented | Blocking |
| Signed true-longitude sequence | Sanskrit verses located; operation mapping not finalized | Blocking |
| JPL DE441 comparison | Reproducible pipeline supplied; not run here | Blocking until historical model is closed |
| Error evolution | Analysis plan/pipeline supplied; no validated residual series yet | Blocking |

## Conclusion

The project has advanced beyond a simple code reproduction: it now explicitly represents numerical manuscript variants and tests local parameter identifiability. The strongest defensible current result is a reproducible equation-table reconstruction and a source-critical quantitative audit. A complete historical ephemeris validation is not yet established. The paper should be framed around the equation reconstruction and variant/sensitivity analysis unless and until the time-count and signed true-longitude gates are closed.
