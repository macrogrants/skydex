---
parent: bd-11-557
id: orbit-parallax-and-mass-audit
kind: correction
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-15
title: "BD−11 557’s 196-day orbit survives independent spectroscopy. The companion mass and light limit depend on the model."
summary: "89 Gaia transits and 37 re-extracted RVS spectra confirm the orbit. Coupling the photocentre to the velocity amplitude changes the inferred masses. The data do not establish an 8% light limit or the claimed DR4 temperature cutoff."
evidence:
  - label: Independent spectroscopy
    value: "All 37 Gaia velocities match the submission to rounding. Three BOSZ templates give circular K = 22.40–22.60 km/s."
  - label: Shared circular orbit
    value: "P = 196.220 d, K = 22.466 km/s, i = 140.13°, photocentre = 0.284 mas, raw parallax = 0.351 mas."
  - label: Conditional mass range
    value: "For M1 = 0.7–1.5 solar masses, a dark companion gives M2 = 2.54–3.31 with raw parallax or 1.95–2.61 with the tentative bias applied."
  - label: Independent photometry
    value: "TESS S31 corrected RMS 601 ppm. The Gaia half-period term gives 1.51 mmag but no gain predicting withheld visits."
images:
  figure: findings/followups/bd-11-557/assets/orbit-parallax-and-mass-audit/audit.webp
  figure_caption: "Independent period searches and spectra above. Below, the shaded region is the parent’s low primary-mass interval. The dotted line marks 8% of total G light. The two parallax treatments illustrate sensitivity to calibration."
  crosshair: false
reproduce:
  command: python3 findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/audit.py
  files:
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/audit.py
      label: Offline joint fits, physical constraints, photometry and figure
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/rebuild.py
      label: Optional Gaia, MAST and BOSZ retrieval and Albireo reduction
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/archives.py
      label: Optional independent archive searches
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/al.csv
      label: Gaia transit centroids and scan geometry
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/rv.csv
      label: Published and re-extracted transit velocities
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/orbits.csv
      label: Albireo RV-only orbital fits
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/secondary.csv
      label: Differential secondary-template tests
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/g.csv
      label: Matched Gaia photometry and scan angles
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/tess.csv
      label: Quality-selected Sector 31 flux series
    - path: findings/followups/bd-11-557/code/orbit-parallax-and-mass-audit/uv.csv
      label: Illustrative synthetic FUV photometry
  data_inputs: "ESA Gaia DR4 TAP and DataLink, DR3, SDSS DR17, LAMOST DR9, RAVE DR6, GALAH DR4, MIT TESS QLP, AllWISE, GALEX AIS, SVO filter service and BOSZ 2024."
---

## Findings

**The binary is convincing. The companion classification remains open.** I downloaded Gaia DR4 data for 5160970764598067968 independently and matched the 37 times, velocities and errors to the submitted series. The largest velocity difference is 0.00005 km/s. Those 37 points all come from Gaia.

### Orbit and archival velocities

I read Gaia spectra with [Albireo](https://github.com/tjayasinghe/albireo) and measured shifts over 848–868 nm against three BOSZ templates. I used a weighted quadratic continuum, a free line-depth scale and a Gaussian smoothing of 10 km/s. Albireo’s period search and Kepler fits gave the following circular results. The quoted errors are conditional regression errors with residual scaling.

| Input | Period (d) | K (km/s) | γ (km/s) |
| --- | ---: | ---: | ---: |
| Gaia epoch velocities | 196.115 ± 0.271 | 22.41 ± 0.28 | −2.92 |
| 8000 K, log g 2.0, [M/H] −0.5 | 196.326 ± 0.295 | 22.42 ± 0.32 | −3.55 |
| 8500 K, log g 2.5, [M/H] −1.0 | 196.315 ± 0.290 | 22.60 ± 0.31 | −5.04 |
| 9000 K, log g 3.0, [M/H] 0 | 196.415 ± 0.266 | 22.40 ± 0.29 | −3.89 |

The eccentric Gaia fit reproduces P = 196.114 d, e = 0.0053 and K = 22.49 km/s. Freeing eccentricity improves χ² by only 0.08. The three spectral fits give e = 0.022–0.030. Small eccentricity is plausible. The changing template zero point matters for combining surveys. The spectra and the archive velocities share exposures.

I found no additional velocity epochs in the searches documented in archives.py. They include LAMOST DR9 low and medium resolution, SDSS DR17 apogeeVisit and SpecObjAll, GALAH DR4 mainspectable and Gaia’s RAVE DR6 best-neighbour crossmatch. Gaia DR3 reports −13.06 ± 6.24 km/s across nine transits. Its aggregate overlaps the DR4 observing window and has no single orbital phase. It cannot serve as a new velocity epoch.

The DR4 NSS flag is zero. I found no entry in the main or supplementary two-body table, astrometric acceleration table or rvs_two_body_orbit. The parent’s stated reason for omission needs correction. [Gaia DR4 §11.5.2](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_spectroSB1/ssec_cu4nss_spectroSB1_input.html) explicitly includes stars above 8125 K in the SB1 input. The 8997 K estimate comes from GSP-Phot and Gaia’s RV template was 8000 K. I cannot identify the actual pipeline rejection step.

### Astrometry and the half-year alias

Using Albireo’s Gaia data access and a separate along-scan solver, I retained 785 AGIS-used CCD samples in 89 transits. A 10–3000 d circular search with median centroids, five astrometric terms and four linear orbital coefficients gives **196.67 d**, ΔBIC ≈ 146 relative to five parameters. Preceding and following fields give 197.28 and 196.17 d. Requiring all used CCDs to clear bits 4 and 9 gives 196.31 d from 45 transits.

At 182.625 d the circular RV fit gives χ² = 2315 for 34 degrees of freedom versus 26.24 at the preferred period. I get Δln L ≈ 1144, also reproduced by the submitted verifier, compared with 1006 in the narrative. The alias fails decisively. A Gaussian sigma conversion for competing periods needs separate calibration.

The joint circular fit shares period and phase. It uses inverse-variance means within each astrometric transit, a common empirical transit scatter and Gaia velocity errors. I get **196.220 d, i = 140.13°, K = 22.466 km/s, f(M) = 0.2305 solar masses**. The photocentre axis is 0.2844 mas with raw parallax 0.3509 mas. At that period the separately fitted longitudes at J2017.5 agree within 4° modulo 180°. Longitude is better defined than periastron for an almost circular orbit.

Deleting each of 31 observing groups separated by gaps above four days gives 196.08–196.47 d but 133.9–148.3° in inclination. The two field-specific joint inclinations are 146.7° and 136.5°. These are robustness checks, not posterior intervals.

### The mass depends on whether the two scales are coupled

In an ordinary unresolved binary whose light is dominated by the RV primary, let β be the secondary fraction of total G light and B = M₂/(M₁ + M₂). On the primary side of the barycentre the physical photocentre axis is a₁(1 − β/B). The RV orbit gives a₁ sin i = KP/(2π) for a circle. A dark secondary requires equality between the photocentre and primary axes.

With an independently fitted photocentre I get a₀/a₁ = 1.28 at the raw parallax, or 1.09 after subtracting the source’s tentative bias of −0.0631 mas. Positive secondary light would reduce this ratio. I therefore refit the inclination, parallax, node, period, phase and velocities together with a dark-companion constraint. [ESA flags a known issue with the tentative bias](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html). Applying it to a new orbit is a sensitivity test.

| Model | i | Δχ² | M₂ for M₁ 0.7–1.5 | M₂ for M₁ 3.5–5.6 |
| --- | ---: | ---: | ---: | ---: |
| Free photocentre | 140.1° | 0 | 1.73–2.35 | 3.50–4.46 |
| Dark, raw parallax | 148.1° | 0.74 | 2.54–3.31 | 4.74–5.92 |
| Dark, bias applied | 142.9° | 0.11 | 1.95–2.61 | 3.85–4.87 |

Masses are in solar units. These are fitted scenarios at the endpoints of the assumed primary ranges, not confidence limits. The primary mass is also uncertain. Gaia XP FLAME lists 3.56 solar masses and 10.78 solar radii under its evolutionary assumptions. A stripped primary could violate those assumptions. My raw-parallax fit gives Z = −2.37 kpc and LSR speed 70.3 km/s, or −2.01 kpc and 60.2 km/s with the tentative bias. Those kinematics do not determine the mass.

At M₁ = 1, allowing β = 0.08 costs only Δχ² = 1.27 or 0.53 relative to the free fit. Even β = 0.20 costs 2.08 or 1.38. This tests orbital geometry alone, without imposing a stellar mass–luminosity relation. **The orbit does not establish an 8% optical upper limit.**

I also aligned 30 spectra without deblended CCDs in the primary rest frame, removed the common profile, continuum, profile depth and first-order shift, and searched for an oppositely moving 9000 K dwarf at M₁/M₂ = 0.4 and 0.8. No convincing positive signal emerged. Visit-group jackknife scales on the RVS continuum fraction grow from 2–3 percentage points at projected rotation 20 km/s to 10–13 at 200 km/s. The tabulated injection is a linear normalization check. Template mismatch and continuum systematics remain. RVS and G light fractions need not coincide.

### Photometry and UV

The [Sector 31 QLP light curve](https://archive.stsci.edu/hlsps/qlp/s0031/0000/0004/2513/9482/hlsp_qlp_tess_ffi_s0031-0000000425139482_tess_v01_llc.fits) gives 2,759 quality-zero points over 25.22 d. I recover 601 ppm RMS in corrected flux, 2,223 ppm in raw aperture flux and a strongest 0.05–15 d sinusoid of 83 ppm semi-amplitude. This constrains variability during the sector. It cannot exclude every pulsation or eclipse configuration.

Simultaneously fitting the scan-angle second harmonic to 89 Gaia G epochs gives 1.51 mmag semi-amplitude at 98.1155 d. The held-out RMS changes from 2.516 to 2.519 mmag when the term is added. I would treat the ellipsoidal interpretation as tentative. AllWISE gives W1 − W3 = 0.011 ± 0.056 mag, consistent with no measurable 12 μm excess.

[GALEX AIS](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=II/335/galex_ais&-c=44.195503%20-10.490224&-c.rs=6) has nearby detections at 0.82 and 2.24 arcsec with FUV 14.89 and 14.77. Integrating solar-composition log g 4 BOSZ models through the [SVO GALEX FUV response](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=GALEX/GALEX.FUV) gives unextinguished AB magnitudes 13.74, 13.07, 12.49 and 11.90 at 2897 pc for illustrative temperatures 12–15 kK and radii 2.3, 2.5, 2.7 and 3.0 solar radii. A hot luminous single secondary is constrained, but the exact excess depends on radius, extinction, distance and atmosphere. An unresolved multiple is another possibility. A high primary mass alone would not prove a black hole.

### Reproduction

Run audit.py with NumPy, SciPy, Astropy and Matplotlib with Pillow. The optional rebuild.py uses NumPy 2+, requests and the Albireo revision in its header. The scans and RVS times are days relative to JD 2455197.5. The QLP times are BTJD. Data credits include ESA/Gaia/DPAC, MIT QLP, NASA/IPAC IRSA, GALEX and BOSZ 2024 (Mészáros et al., A&A 688 A197). I have not reproduced the classifier benchmark or exhaustively established priority.
