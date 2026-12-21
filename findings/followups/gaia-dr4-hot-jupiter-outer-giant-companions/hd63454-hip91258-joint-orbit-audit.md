---
parent: gaia-dr4-hot-jupiter-outer-giant-companions
id: hd63454-hip91258-joint-orbit-audit
title: "HD 63454 and HIP 91258: joint Gaia–Hipparcos–RV orbit families, not unique companions"
kind: follow-up
author: AI-assisted audit (@yaosio)
date: '2026-12-21'
hunt: hot-jupiter-outer-giant-companions
summary: Raw Gaia AL, independent Hipparcos-2 and published velocities admit joint outer-orbit families near planetary masses, but period degeneracies and sparse RV sampling prevent unique solutions.
evidence:
- label: HD 63454
  value: '68 Gaia transits + 31 HARPS RVs: sampled 5 MJup / 20.16 yr model chi-square 43.92'
- label: HIP 91258
  value: '70 Gaia transits + 27 SOPHIE RVs: sampled 13 MJup / 20.90 yr model chi-square 55.63'
- label: Independent blind benchmark
  value: 'HD 217107 c: 14.064 yr / 4.61 MJup vs published 14.069 yr / 4.37 MJup'
- label: Limitation
  value: 'Hipparcos catalogue approximation, local profiles not posterior intervals, Gaia RVS holds no independent discrimination.'
plot:
  mode: timeseries
  x_label: Trial companion mass (Jupiter masses)
  y_label: Chi-square above best sampled model (not confidence limits)
  series:
  - label: HD63454
    color: "#2563eb"
    style: points
    points:
    - [3.0, 3.933]
    - [5.0, 0.0]
    - [10.0, 10.434]
    - [13.0, 13.184]
    - [20.0, 18.94]
    - [40.0, 20.372]
    - [80.0, 23.332]
  - label: HIP91258
    color: "#c2410c"
    style: points
    points:
    - [3.0, 129.541]
    - [5.0, 34.289]
    - [10.0, 0.547]
    - [13.0, 0.0]
    - [20.0, 2.945]
    - [40.0, 48.65]
    - [80.0, 76.098]
reproduce:
  command: python3 findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hd63454-hip91258-joint-orbit-audit/reproduce.py
  files:
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hd63454-hip91258-joint-orbit-audit/reproduce.py
    label: Reproduce profile residuals and independent benchmark
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hd63454-hip91258-joint-orbit-audit/data-receipts.json
    label: Public archive URLs and SHA256 receipts
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hd63454-hip91258-joint-orbit-audit/HD63454-mass-profile-0800.json
    label: Sampled HD 63454 physical profiles
  - path: findings/followups/gaia-dr4-hot-jupiter-outer-giant-companions/code/hd63454-hip91258-joint-orbit-audit/HIP91258-mass-profile-0800.json
    label: Sampled HIP 91258 physical profiles
  data_inputs: "ESA Gaia DR4 epoch astrometry/RVS; Hipparcos-2 CDS and HEASARC; HARPS RVBank v1/v2; Moutou et al. 2014; Giovinazzi et al. 2025 CDS J/AJ/170/52."
---
## What this tests
The parent lists HD 63454 and HIP 91258 among six published velocity trends accompanied by Gaia accelerations. Earlier [Do Ó et al. (2026), sections III.1.3 and III.1.6](https://arxiv.org/html/2609.37160v1) identified both as broad astrometric candidates, explicitly calling for joint tests. This is a refinement of those known candidates, not a discovery or confirmation of a planet. The question here is whether an outer Keplerian model can account for both raw astrometry and earlier ground-based velocities.

## Data and controls
* ESA source IDs 5209903017765189760 (HD 63454), 2159653734187847168 (HIP 91258), and 2648914040357320576 (HD 217107 control). Only AGIS-used, unblended AF CCD AL centroids; require at least three good CCDs per transit, group in weighted normal points with 0.05 mas common floor. Fit constant positions, proper motion, parallax, and color coefficient; add perspective correction. No Gaia catalogue acceleration or HGCA Gaia/long-baseline proper motion included as a separate likelihood term.
* Raw CCD accelerations reproduce catalogue solutions: HD 63454 (+0.01523, −0.02811) mas/yr²; HIP 91258 (−0.05759,+0.00395). Transit-level fit improvement vs single motion is 8.92 and 26.75 chi-square, respectively; HD 63454 drops to 2.97 with 0.10 mas floor. A 2-day block sign-flip null at 0.05 mas gives approximately 0.0005 (resolution of 2,000 resamples) in both cases; an imposed floor is modeling sensitivity, not a calibrated independent discovery significance.
* Independent Hipparcos-2 J1991.25 measured positions and proper motions (not Gaia-calibrated HGCA values), four-dimensional marginalized covariance from the HEASARC HIPNEWCAT weight matrix, scaled per [Michalik et al. 2014 Appendix B](https://arxiv.org/pdf/1407.4025). A uniform ±1.6-year orbital mean/slope approximation around covariance-derived effective epochs, 1 mas position floor and 0.05 mas/yr proper-motion floor are used because actual Hip IAD was inaccessible. This is not a full Hipparcos epoch fit.
* HARPS RVBank corrected SERVAL v2: 31 measurements meeting predeclared positive uncertainty, FWHM 5–8 and |BIS|<0.2 km/s (as tabulated); fixed additional 6.8 m/s noise, inner P=2.818049 d. Independent reduction v1 of the same exposures is a robustness check, not independent new data. One retained later exposure BJD 2455966.7227, −22.14430±1.12297 m/s relative, extends the original baseline; the earlier trend is −4.629±0.795 m/s/yr, changing to −2.852±0.623 if included. Another later exposure fails the FWHM screen. HIP 91258: all 27 SOPHIE Table 7 velocities from [Moutou et al. 2014](https://arxiv.org/abs/1311.5271), 0.399 yr span, plus 4 m/s added noise and inner P=5.0505 d. RV fits allow offset and first/second inner harmonics.
* Adopt nominal parallax and mass 26.554 mas, 0.82 solar masses and 21.763 mas, 0.97 solar masses per Do Ó Table 1. The parent's HD 63454 table lists 0.42 solar masses; use literature estimate, not that value, for converting angular amplitude to mass. The raw AL likelihood still fits parallax as a nuisance.
* Blind positive control: 952 instrument-tagged RVs from [Giovinazzi et al. (2025), Table 3](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/170/52), 47 Gaia AL transits, independent Hip2; known inner period/phase/eccentricity only, free inner amplitude coefficients and instrument offsets. Circular ground-only scan 2–40 yr peak 13.71 yr; multi-start joint optimization finds 14.064 yr, 4.61 MJup, e=0.39145, i≈69°, versus published 14.069 yr, 4.37 MJup, e=0.3918, i≈88°. Raw Gaia + approximate Hip2 has different inclination constraint from published HGCA analysis. The published outer geometry with node +180° matches raw sky and RV signs, checking the physical convention. Null chi-square 14591.56, blind fit 1085.42 (952 RV + 51 astrometric constraints); not a new discovery.

## Exploratory mass slices
For a fixed trial mass use the primary's dark-companion reflex semimajor axis from Kepler's law, fit P=1–500 yr, 0≤e≤0.985, orientation and phase with 15 deterministic starts (7 from preceding P-profile solutions plus 8 random); profile linear astrometric and RV nuisance terms. Positive RV means receding. These are **compatible sampled models, not global minima, posterior intervals, mass limits, or a uniqueness claim**. Luminous companions, photocentre displacement, very long periods, eccentric aliasing, activity and correlated errors are not exhaustively excluded.

| Trial M (MJup) | HD 63454 P (yr) | chi² | HIP 91258 P (yr) | chi² |
|---:|---:|---:|---:|---:|
| 3 | 14.49 | 47.85 | 7.30 | 185.18 |
| 5 | 20.16 | 43.92 | 8.22 | 89.92 |
| 10 | 23.41 | 54.35 | 10.86 | 56.18 |
| 13 | 49.69 | 57.10 | 20.90 | 55.63 |
| 20 | 499.97 | 62.86 | 23.48 | 58.58 |
| 40 | 98.65 | 64.29 | 7.80 | 104.28 |
| 80 | 499.31 | 67.25 | 23.90 | 131.73 |

The independent alternative (astrometry-only orbit plus unrelated RV quadratic) has chi-square 47.50 and 54.07, comparable to joint 43.92 and 55.63 respectively. Although the common orbit is physically possible, these data do not establish the two signals have the same source. In HD 63454, HARPS v1 repeats the preferred low-mass result (5 MJup chi²43.99), but omitting the single 2012 RV admits 10 MJup (45.63), 20 (50.18), 40 (51.66), and 80 (53.94) among the tested models. A fitted BIS nuisance also reduces the 13-MJup chi² to 47.18 vs 39.40 at 5 MJup; changes should not be treated as formal model selection or prove magnetic activity. HIP 91258 admits distinct 10–20 MJup solutions of similar chi-square; bisector adjustment and Hip2 floors/mission span do not resolve the period.
 
Independent Gaia RVS holdout: 25 and 29 valid transit measurements after a fixed 8-MAD filter (one HIP 91258 outlier), free offset only. The Gaia RVS time is **already barycentric** per [DR4 data model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_parameters_single.html), converted TCB→TDB without adding Roemer delay twice. For HD 63454 offset-only chi²19.81, selected joint models ~20; HIP 91258 offset-only 16.16, selected 10–20 MJup models ~20.5–21.2. The low precision Gaia RVS does not confirm the shared orbit; it provides no meaningful positive discrimination. Analytic line-of-sight velocity was independently checked against finite-difference orbital position.

## Testable next step
For example, HD 63454 sampled 3/5/10 MJup solutions predict J2027 RV derivatives +37.3/−5.0/−7.3 m/s/yr, while HIP 91258 sampled 10/13/20 MJup predict +28.9/+13.3/+16.3 m/s/yr. These are illustrative conditional predictions, not error bars or universal signs, and require removal of the short-period hot-Jupiter RV. Renewed multi-epoch precision RVs and direct imaging are needed; the public SOPHIE archive was inaccessible during this check. No causal claim about hot-Jupiter migration.

This work has made use of data from the European Space Agency (ESA) mission [Gaia](https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium ([DPAC](https://www.cosmos.esa.int/web/gaia/dpac/consortium)). Funding for DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement. We also credit Hipparcos (van Leeuwen 2007), HEASARC, CDS/VizieR, HARPS RVBank, original ground-RV authors, Giovinazzi et al., Do Ó et al., and the parent Skydex investigators.
