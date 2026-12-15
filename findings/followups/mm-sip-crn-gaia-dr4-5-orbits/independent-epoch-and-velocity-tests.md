---
parent: mm-sip-crn-gaia-dr4-5-orbits
id: independent-epoch-and-velocity-tests
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "All five periods recovered, with corrections to the APOGEE velocities, HD 282147 geometry and abundance sources"
summary: "433 Gaia transits recover all five periods. HD 291796 spans 16.6 km/s in DR17 VHELIO. HD 282147’s velocity drop survives, but Gaia’s free RV angle misses by 68.5°. Three quoted metallicities come from ESP-HS."
evidence:
  - label: Astrometry
    value: "3,832 CCDs in 433 transits. Orbit beats five-parameter model in 26 of 27 held-out time blocks."
  - label: HD 291796
    value: "12 APOGEE DR17 visits. VHELIO spans 16.57 km/s and Br11 refits span 21.75 km/s versus 75.42 submitted."
  - label: HD 282147
    value: "APOGEE drop 29.83 km/s. Gaia K = 31.51 km/s with free ω, 8.21 km/s with astrometric ω allowing either node."
  - label: Gaia DR4 atmosphere fields
    value: "Three ap_hot and two ap_xp values. Direct GSP-Phot [M/H] is below −1 for three stars."
images:
  figure: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/assets/independent-epoch-and-velocity-tests/audit.webp
  figure_caption: "A shows offset circular-search fractional variance reductions and refined periods. B compares identical APOGEE visits. C fits the 14 published Gaia velocities with two angle assumptions. D separates GSP-Phot [M/H] and ESP-HS [Fe/H] with rings on the values used in the parent."
  crosshair: false
reproduce:
  command: python3 findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/audit.py
  files:
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/audit.py
      label: Offline orbit search, held-out tests, velocities, kinematics and figure
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/rebuild.py
      label: Optional archive retrieval and spectrum reduction with Albireo
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/al.csv
      label: Along-scan transit medians
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/apo.csv
      label: APOGEE visit velocities, flags and three hydrogen-line fits
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/catalog.csv
      label: Gaia source, AP and NSS fields
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/gaia.csv
      label: Valid Gaia single-transit velocity measurements
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/matches.csv
      label: Six Gaia DR4 archive cross-checks
    - path: findings/followups/mm-sip-crn-gaia-dr4-5-orbits/code/independent-epoch-and-velocity-tests/rvs.csv
      label: Two independent template reductions and correlation profiles
  data_inputs: "ESA Gaia DR4 TAP and DataLink epoch astrometry, single-transit RVS parameters and spectra, SDSS DR17 apogeeVisit and apVisit FITS, BOSZ 2024, parent catalog.csv and summary.json for comparison."
---

## Findings

**I recover all five astrometric signals.** The strongest changes concern the evidence for an inner binary in HD 291796, the claimed spectroscopic alignment in HD 282147 and the attribution of the abundance measurements. The parent verifier passes using its supplied arrays. The checks below start from separate archive downloads.

### Astrometry and velocities

| Target | Transits | Period (d) | e | a₀ (mas) | i (deg) | ΔBIC | Held-out wins | RVS spectra | Signed K (km/s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TYC 6609-313-1 | 162 | 1196.16 | .242 | .675 | 51.0 | 417 | 6/6 | 85 | +6.9 ± 3.7 |
| HD 291796 | 91 | 1408.63 | .280 | .917 | 86.7 | 372 | 5/5 | 30 | −0.3 ± 3.8 |
| CD-41 4504 | 94 | 311.34 | .092 | .624 | 83.7 | 265 | 5/6 | 12 | −3.0 ± 6.7 |
| HD 282147 | 44 | 152.40 | .608 | .308 | 60.2 | 86 | 5/5 | 14 | −5.1 ± 6.4 |
| HD 315642 | 42 | 1056.75 | .430 | .737 | 111.6 | 161 | 5/5 | 9 | +15.1 ± 10.7 |

I took the median along-scan centroid per transit over CCDs used by AGIS. A circular scan over 30–3,000 d selects the initial period independently of the submission. I then optimize period, eccentricity and periastron time with linear position, proper motion, parallax and four Thiele–Innes constants. The table uses equal transit weights and ΔBIC = N ln(RSS₅/RSS₁₂) − 7 ln N. The sample, error model and selection differ from the parent. I did not replicate the exact bit cuts or the stated precision.

For prediction I refit around the submitted periods, withholding successive 365.25 d blocks starting at each first transit. The sole loss is a final two-transit block for CD-41 4504. Deleting the two largest absolute residuals leaves all periods within 0.5% of my full fits. Separate [preceding and following fields](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry_ccd.html) give HD 315642 periods of 1063 and 1052 d. For HD 282147 they give 153.34 and 151.10 d but eccentricities of 0.47 and 0.85. The period is more robust than the periastron geometry.

I used [Albireo](https://github.com/tjayasinghe/albireo) to read **150 epoch spectra**. I projected out a quadratic continuum and cross-correlated 848–868 nm against rotationally broadened BOSZ templates, then fit an offset and signed K at the parent’s P, e, T and ω. The sign allows either astrometric node. Errors are residual-scaled regression errors conditional on that shape. A second template changes some amplitudes appreciably. These are reductions of the same Gaia exposures. TYC 6609-313-1 has 85 valid single-transit velocities despite the empty parent RV entry. Gaia’s tabulated velocities alone give +2.9 ± 3.8 km/s there. None of the five fixed-shape primary template fits reaches 3σ.

Under the zero-light assumption, using my raw orbital parallaxes and the low ends of the parent’s primary mass intervals, the implied companion masses in table order are **0.50, 0.61, 0.61, 1.03 and 0.41 solar masses**. These are conditional estimates. The primary masses, parallax systematics and light contribution are not independently established. In particular, the HD 282147 orbit implies about 21 km/s under those assumptions, so the velocity tension matters.

### HD 291796 — the reported swing does not reproduce in DR17

I matched all 12 dates for 2M06335626+0007219 in SDSS DR17 apogeeVisit and checked [VizieR III/286/allvis](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=III/286/allvis&-c=98.484431%200.122749&-c.rs=4). Using [SDSS’s recommended VHELIO field](https://www.sdss4.org/dr17/irspec/use-radial-velocities/), the full range is **10.98 to 27.55 km/s**. The submitted extremes of 7.54 and 82.97 are 10.98 and 22.32 on the corresponding dates. These discrepancies cannot be removed with a constant zero point.

| MJD pair | Submitted change | DR17 change | Br11 refit change |
| --- | ---: | ---: | ---: |
| 56236 → 56238 | +42.10 | −2.38 | −19.62 |
| 56256 → 56257 | +38.62 | −11.67 | +9.96 |

All entries are km/s. All 12 visits carry [SUSPECT_BROAD_LINES](https://www.sdss4.org/dr17/irspec/apogee-bitmasks/), ten carry RV_SUSPECT and two RV_REJECT. The range above includes rejected visits for like-for-like comparison only. I fit the Br11, Br12 and Br13 regions independently in the apVisit spectra using the visit barycentric corrections. Br11 spans 21.75 km/s and the per-visit three-line median spans 26.93 km/s. The line centers disagree enough to discourage a precise orbit from these spectra. I would retain the long-period binary and withhold the proposed inner-orbit interpretation pending provenance for the 75.4 km/s series or new optical data.

### HD 282147 — a real velocity drop with weaker orbital agreement

For 2M04292235+3107214, [DR17](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=III/286/allvis&-c=67.343113%2031.122628&-c.rs=4) gives +4.48, −25.35, −9.00 and −20.41 km/s in time order. All four have broad-line and RV-suspect flags. Importantly, the first two visits 11.09 d apart give changes of **−31.2, −33.1 and −33.5 km/s** from the three hydrogen lines. This supports the rapid drop near the proposed periastron despite the different catalog values. The later recovery is less certain.

Using the parent’s ephemeris and all 14 Gaia velocities with their published errors, the minimum at phase 0.081 is indeed about 9.1 cycles after the second APOGEE visit. With free coefficients on cos(ν) + e and −sin(ν), I recover **K = 31.51 ± 8.81 km/s** formally. That fit implies **ω = 171.03°**, differing from 282.48° by **68.55°** after allowing the 180° ambiguity. I cannot reproduce the quoted 17.9° from that fit.

Enforcing the astrometric angle gives signed K = −8.21 km/s with formal error 3.26 and residual-scaled error 6.11. The constant, fixed-angle and free-angle fits give χ² of 48.39, 42.06 and 31.40 for 13, 12 and 11 degrees of freedom. Withholding groups separated by gaps above half a day gives summed squared standardized prediction errors of **61.4, 79.3 and 91.8**, respectively. Lower is better. The large free amplitude extrapolates into a phase gap. This weakens the case for exact spectroscopic confirmation. It does not refute the eccentric orbit. These tests condition on an ephemeris and do not marginalize over its uncertainty.

### Population and novelty

I reproduce the reported heliocentric heights and LSR speeds to rounding with Gaia catalog distances from inverse parallax, proper motions, catalog RVs and solar peculiar velocity (11.1, 12.24, 7.25) km/s. Using orbital parallaxes corrected by Gaia’s tentative bias and refitted proper motions gives 7.8–18.8 km/s. The kinematics favor disk membership, subject to unknown systemic velocities.

The five values labeled GSP-Phot actually track gaia_source.mh. For TYC 6609-313-1, CD-41 4504 and HD 315642, ap_origin is **ap_hot** and the values match feh_esphs. Their actual ap_xp.mh_gspphot values are −0.54, −1.18 and −0.64. Only the two HD stars with APOGEE observations use ap_xp in the source table. ESP-HS temperature estimates of 10,394 and 12,690 K for those two differ substantially from the XP fits. The discrepancy merits spectroscopy. Thin-disk velocities alone cannot establish a shared GSP-Phot defect or exact spectral types.

I confirm all five all_source_flags.non_single_star values are zero and find no matches in the six DR4 tables listed in matches.csv. The same five IDs have zero DR3 non_single_star flags. Separately, querying gaiadr4.nss_acceleration_astro by the four IDs in the exclusion ledger returns JerkColour for all four, with significances 27.69, 22.74, 42.23 and 16.78 in ledger order. This is a limited prior-catalog check. I cannot establish universal novelty or independently score the 185-object classifier from the aggregate metrics in the [preprint bundle](https://zenodo.org/records/25203300).

### Reproduction

Run audit.py with NumPy, SciPy, Astropy and Matplotlib with Pillow. The optional rebuild.py refreshes the derived tables using requests and the Albireo revision in its header. Times are days from JD 2455197.5. Data credit goes to ESA/Gaia/DPAC, SDSS-IV APOGEE DR17 and BOSZ 2024 (Mészáros et al., A&A 688 A197). The comparison points in panel B and the fixed ephemerides are from Sharma’s parent submission.
