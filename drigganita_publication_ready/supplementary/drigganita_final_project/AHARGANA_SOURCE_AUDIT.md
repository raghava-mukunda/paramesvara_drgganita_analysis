# Source audit: Kali-day calculation (Dṛggaṇita I.1.7–9)

## Primary source inspected

K. V. Sarma (ed.), *Dṛggaṇita of Parameśvara*, Vishveshvaranand Indological Series 30 (Hoshiarpur, 1963), Part I, printed p. 2 (scan PDF p. 18), verses I.1.7–9. The page image was inspected directly. Sarma's introduction (printed pp. xii–xiii) identifies I.1.7–9 as the Kali-day calculation.

The numerals visible over I.1.7 include 3179, 1461, 42077 and 4. The source transcription in the Dṛggaṇita source notes reads the annual rule as Kali years multiplied by 1461/4, with an additional correction of one part in 42077 of that product. The Saka-to-Kali year offset is 3179. For completed Kali years K, the year-boundary contribution is therefore

\[
D_{\rm year}(K)=K\frac{1461}{4}\left(1+\frac{1}{42077}\right).
\]

This gives an effective year length of 365.25868051429524 days. The source-transcribed solar mean-motion period is 42370/116 = 365.2586206896552 days. Their difference is 5.9824640e-5 day per year, or approximately 0.30636 day over 5121 elapsed Kali years.

## What the comparison establishes

S. R. Sarma (2012), “The Kaṭapayādi system of numerical notation and its spread outside Kerala,” *Revue d'histoire des mathématiques* 18, p. 44 and note 20, gives 1 January 2010 as Kali-ahargaṇa 1,866,732 and Julian day number 2,455,198 at noon. The midnight JD for that date is 2,455,197.5, so

\[
2455197.5-588465.5=1866732.
\]

This independently confirms the project's epoch offset at the integer-day level for that date. Thus JD − 588465.5 is not an arbitrary offset: it agrees with the published Kali-ahargaṇa example when the JD noon/midnight convention is handled correctly.

## What is and is not implemented

For modern ephemeris comparison, the input is an absolute Julian Date instant. Direct subtraction from the epoch is an appropriate continuous elapsed-time coordinate, and it avoids reconstructing a traditional luni-solar date from a Gregorian date. It is not, however, a literal implementation of the traditional-calendar arithmetic in I.1.7–9 for arbitrary Saka year/month/tithi input. The latter requires the full calendrical input and the intercalary/omitted-tithi treatment.

The present validation therefore uses an explicitly stated **JD-to-Kali-epoch elapsed-time mapping**. The paper must not call this a source-literal implementation of the traditional-calendar converter. It should state that the source's annual rule and epoch offset have been independently checked, while the JPL comparison is performed at exact modern instants using JD.

The source's epoch is traditionally described as the commencement of Kali at sunrise. The JPL comparison epochs in this project are UTC midnight instants. This is an instant convention, not a hidden longitude correction. Since the model is evaluated at the same JD instant supplied to Horizons, the comparison is internally time-aligned; the historical epoch anchor remains the stated epoch JD. The manuscript should disclose this convention.
