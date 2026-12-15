---
parent: elg-52-bhoi085-072
id: conjunction-vim-and-archival-pulsation
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "FY Car dims near conjunction, but simple VIM leaves the orbit too large. BHOI-072 repeats at 78.43 days."
summary: "ASAS-SN puts FY Car’s minimum at 261° versus Gaia’s 259°. Inverse-flux motion shifts the fitted orbit by only 0.015 mas. A Gaia waveform at 78.43 d predicts 74% of later ZTF variance for BHOI-072, whose RV amplitude remains model dependent."
evidence:
  - label: FY Car photometry
    value: "54 Gaia visits and 395 ASAS-SN points. Minimum light at 258.8° and 260.5° in the catalog orbit."
  - label: FY Car along-scan refit
    value: "757 CCD samples in 86 transits. Orbit 0.537 mas, orbit plus VIM 0.522 mas, RV equivalent 0.335 mas."
  - label: BHOI-072 photometry
    value: "31 Gaia visits, 242 ASAS-SN points, 49 clean ZTF epochs. Two harmonics at 78.43 d explain 78%, 80%, 81% respectively."
  - label: BHOI-072 velocities
    value: "10 RVs in 8 visits. Fitting 78.43 d alone gives signed K = 7.4 km/s. Including its first harmonic gives 15.5 km/s."
images:
  figure: findings/followups/elg-52-bhoi085-072/assets/conjunction-vim-and-archival-pulsation/audit.webp
  figure_caption: "Top panels show separate fits to each survey. The dashed lines mark 270° and the catalog-based predicted K of 9.66 km/s. Orange dots show all-epoch velocity fits and blue segments give visit-deletion ranges, not confidence intervals."
  crosshair: false
reproduce:
  command: python3 findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/audit.py
  files:
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/audit.py
      label: "Offline fits and figure. Add --live to regenerate input tables from the archives."
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/light72.csv
      label: light72 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/light85.csv
      label: light85 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/orbit72.csv
      label: orbit72 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/orbit85.csv
      label: orbit85 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/rv72.csv
      label: rv72 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/rv85.csv
      label: rv85 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/scan72.csv
      label: scan72 derived inputs
    - path: findings/followups/elg-52-bhoi085-072/code/conjunction-vim-and-archival-pulsation/scan85.csv
      label: scan85 derived inputs
  data_inputs: "ESA Gaia DR4 bh_two_body_orbit, epoch astrometry, photometry and RVS single-transit velocities, ASAS-SN variable-star V light curves, IRSA ZTF g photometry."
---

## Findings

### FY Car dimming survives an independent photometric check

Using the parent’s orbit convention, a sinusoid in argument of latitude u = ν + ω reaches minimum light at **258.8°** in Gaia G and **260.5°** in [ASAS-SN V](https://asas-sn.osu.edu/variables/744543aa-37d5-5bfb-9390-73c53b6b90d0). The fitted peak-to-peak changes are 0.424 and 0.609 mag. Adding a 27.13 d sinusoid and its first harmonic to Gaia gives 258.9°. Using 26.179 d and its harmonic in ASAS-SN gives 261.5°. Dropping one observing group at a time, separated by gaps above four days, gives 255.5–264.1° and 253.1–266.1° in the simple fits. The V data span 913 days overlapping Gaia, shorter than one 1,031 d orbit. They support the phase with an independent instrument but cannot establish long-term recurrence.

I reproduce the 0.471 mag Gaia wave and nominal p = 2.21 × 10⁻⁶ for a sinusoid **in time** at the orbital period. The sinusoid **in u** gives p = 2.49 × 10⁻⁴. Both compare against a constant under independent Gaussian visit errors. Neither measures the probability of chance alignment with 270°. Pulsations and sampling matter even after grouping observations within half a day.

### Can brightness changes account for the astrometric excess?

I matched Gaia transits to G by transit ID and took the median along-scan centroid over CCDs used by AGIS. I fit equal-weight transits with position, proper motion, parallax and four Thiele–Innes constants at fixed catalog period, eccentricity and periastron time. This reproduces the catalog 0.535 mas semimajor axis to 0.002 mas.

Adding a free sky vector scaled by inverse flux relative to the median minus one, projected at each scan angle, changes the orbit from **0.537 to 0.522 mas**. Held-out RMS changes little, from 0.0807 to 0.0800 mas with the same four-day gap rule. Inclination changes from 117.35° to 121.41° and raw parallax from 0.1163 to 0.1196 mas. Applying the same tentative catalog bias to each fit, identifying the orbit with the primary would predict K of 30.0 and 27.5 km/s.

I also allowed constant light at a fixed position relative to the barycenter. This multiplies the orbital displacement by 1 − F_constant/F_total in addition to the free offset term. For constant fractions of 5%, 10%, 20% and 30% at median flux, the implied stellar axes grow to 0.549, 0.577, 0.644 and 0.727 mas. **Neither simple model explains the excess.** A moving scattering region, asymmetric obscuration or chromatic calibration errors could behave differently. These conditional fits cannot exclude motion degenerate with the orbit itself.

Fitting a constant plus K[cos(u) + e cos(ω)] to 20 Gaia RVS velocities gives **18.76 ± 2.37 km/s** (formal residual-based error), or 17.71–19.66 across 18 visit deletions. This implies 0.335 mas using the catalog inclination and bias-corrected parallax. The spectroscopic mass function with catalog inclination gives **1.61 solar masses** for a 0.60 solar mass primary and **3.90** for 4.44. The lower estimate is independent of distance conditional on the primary mass and inclination. The 8.32 solar mass interpretation looks doubtful, but the companion type and the origin of the mismatch remain open.

### BHOI-072 has a predictive 78.43 d waveform

I tested the [ASAS-SN period](https://asas-sn.osu.edu/variables/8f62366d-9042-576f-9255-159bd1f9947c) already noted in the parent against 30.26 and 60.53 d with equal model complexity. Each trial uses sine and cosine at the fundamental and twice its frequency. The [IRSA ZTF light curve](https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE%20264.2801857%20-28.389807%200.00055&FORMAT=CSV) supplies 49 later g measurements with catflags = 0 for object 233116200021938, median separation 0.087 arcsec.

| Trial period | Gaia G | ASAS-SN V | ZTF g |
| --- | ---: | ---: | ---: |
| 30.26 d | 46.6% | 2.3% | 6.2% |
| 60.53 d | 42.9% | 7.4% | 25.5% |
| 78.43 d | 78.1% | 79.9% | 81.3% |

Entries give variance explained relative to a survey or camera offset model. **Transferring the Gaia 78.43 d coefficients unchanged** to ZTF and adjusting only the magnitude zero point explains 74.2% of ZTF variance. Both shorter templates perform worse than a constant on transfer. The 30.26 d Gaia peak alone is a poor guide to scheduling spectroscopy. The waveform does not establish the stellar class or disk geometry.

With only ten Gaia velocities in eight half-day groups, signed orbital K changes from −0.4 km/s without pulsations to 7.4 with a 78.43 d term, 16.6 with 39.215 d alone and 15.5 with both. The two-term fit lowers visit-held-out RMS from 19.9 to 9.3 km/s but uses six coefficients. Varying the fundamental across 78.15–78.61 d, roughly the spread of survey-specific local optima, moves that K from 7.2 to 16.2 km/s. These are sensitivity tests, not mass bounds. Sample several phases of the 78.43 d cycle at each of several orbital phases before assigning a companion mass. A [separate Chandra analysis](https://github.com/macrogrants/skydex/pull/1621) addresses the proposed X-ray counterpart.

### Reproduction

The script uses NumPy, SciPy and Matplotlib with Pillow. Add --live with requests to rebuild the derived tables. Times are days from J2017.5 using Gaia TCB and approximate HJD offsets for ground data. Gaia G uses half-day visit means. ASAS-SN uses the public plotted V measurements with errors below 0.1 mag and separate camera intercepts. RV fits use equal weights given stellar jitter and the published epoch velocities, without re-extracting spectra. This audit targets the two named sources and does not repeat the 126-source selection or SED analysis.
