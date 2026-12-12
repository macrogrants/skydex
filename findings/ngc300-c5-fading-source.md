---
id: ngc300-c5-fading-source
name: 'c5: fading source toward NGC 300'
short_description: Source toward NGC 300 faded in optical and near-infrared; nature unresolved
claim: Archival measurements support optical fading relative to HST 2014 and an approximately sixfold JWST F150W decrease from 2025 to 2026 at c5, with a persistent infrared counterpart; novelty and physical
  classification remain unestablished.
claim_type: link
kind: fading-source-candidate
moving: false
discoverer: Thomas Wolf (@thomwolf), with AI-assisted analysis by Claude, Codex and Gemini
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 13.8001418
  dec_deg: -37.7346935
  epoch_mjd: 56838
identifiers:
- c5 (local analysis label, not an official designation)
summary_rows:
- label: Measured F150W change
  value: 1.91 to 0.313 microJy, 2025-11-18 to 2026-11-30
  dim: Ratio about 0.17; model sensitivity tests are not confidence intervals
- label: Optical history
  value: HST 2014 bright state; later optical measurements support fading
  dim: FORS2 states at observed visits only; no certified physical flux upper limit
- label: Interpretation
  value: Unclassified fading source with an IR counterpart
  dim: No demonstrated disappearance, failed supernova, mass, bolometric decline or novelty
viewer_data:
  plot:
    mode: timeseries
    title: 'c5: measured JWST F150W flux at two epochs'
    x_label: UTC calendar date (MJD at 00:00)
    y_label: Approximate aperture-corrected flux density (microJy)
    series:
    - label: JWST/NIRCam F150W
      points:
      - - 60997
        - 1.9076483142792946
      - - 61374
        - 0.3127448931117585
reproduce:
  command: python3 findings/code/ngc300-c5-fading-source/summarize.py
  files:
  - path: findings/code/ngc300-c5-fading-source/photometry.csv
    label: Measured photometry with separate uncertainty categories
  - path: findings/code/ngc300-c5-fading-source/summarize.py
    label: Recomputes the tabulated same-band fading ratio only
  - path: findings/code/ngc300-c5-fading-source/c5_sed_inputs.csv
    label: Per-epoch photometry table (HST, Roman, JWST) with uncertainty categories
  - path: findings/code/ngc300-c5-fading-source/dolphot_c5.param
    label: DOLPHOT 2.1 parameters, HST ACS prog. 13515 field
  - path: findings/code/ngc300-c5-fading-source/dolphot_near.py
    label: DOLPHOT output parser near the target
  - path: findings/code/ngc300-c5-fading-source/psfphot_roman.py
    label: Per-exposure empirical ePSF on native Roman L2 frames
  - path: findings/code/ngc300-c5-fading-source/calib_f062.py
    label: External calibration of Roman F062/F158 PSF photometry on common HST stars
  - path: findings/code/ngc300-c5-fading-source/roman_pair_frac.py
    label: Joint c5+neighbour fit with physical per-exposure injections (200 controls)
  - path: findings/code/ngc300-c5-fading-source/roman_pair_frac_combine.py
    label: Combination of the 8 exposures, binomial bounds
  - path: findings/code/ngc300-c5-fading-source/roman_pair_frac_f062_result.txt
    label: Output of the combination (tested threshold, not certified coverage)
  - path: findings/code/ngc300-c5-fading-source/pred_c5_f062_perframe.json
    label: Per-exposure predicted flux of an unchanged c5
  - path: findings/code/ngc300-c5-fading-source/dusty_make_grid2.py
    label: DUSTY 4.0 input grid generator (spherical r^-2 shell, Rout/Rin=1000)
  - path: findings/code/ngc300-c5-fading-source/dusty_fit_c5_v2.py
    label: Filter-integrated fit of DUSTY spectra to the 2026 NIRCam SED
  - path: findings/code/ngc300-c5-fading-source/README.md
    label: Inputs, external codes and scope of each script (Roman, DUSTY)
  - path: findings/code/ngc300-c5-fading-source/jwst-native/README.md
    label: Native JWST/NIRCam pipeline for the F150W/F277W/F300M/F360M measurements (scripts, exposure metadata, frozen empirical PSFs, CRDS encircled-energy columns); not replayed from a clean checkout
  repo: null
  data_inputs: 'Public MAST: HST ACS program 13515 (jcfp02* FLC/DRC), JWST NIRCam programs 9320 and 10046 (native exposures listed in the photometry table notes); public Roman WFI commissioning program
    1089 L2 (s3://stpubdata/roman/public/1089/); ESO archive VLT/FORS2 2018-2019. Paths in scripts are placeholders (BASTI_DIR, DUSTY_GRID_DIR, FILTER_DIR); DOLPHOT 2.1 and DUSTY 4.0 are external codes.'
credit:
  observed_by: NASA/ESA Hubble Space Telescope (program 13515); NASA/ESA/CSA JWST (GO-9320, PI S. Laycock; GO-10046, PI A. Leroy; public epochs only); NASA Roman Space Telescope (WFI commissioning program
    1089); ESO VLT/FORS2 archival program 0102.D-0535(B)
  measured_by: AI-assisted analyses by Claude, Codex and Gemini, directed by Thomas Wolf; independent checks apply to specified measurements, not every step
  found_by: Thomas Wolf, with AI-assisted analysis by Claude, Codex and Gemini
data:
  survey: HST ACS/WFC, JWST NIRCam, Roman WFI, VLT/FORS2
  release: Public archive exposures examined in December 2026; no proprietary epochs used
  usage_rules: Public data only; final data-use acknowledgement text to check per archive
known_check:
  date: '2026-12-12'
  sources:
  - 'SIMBAD CfA Harvard: c5 cone 30 arcsec; no coincident individual entry; nearest association 6.43 arcsec. CDS announces this mirror as ingested through 2026-10-14. AT 2008jd positive control recovered.'
  - 'AAVSO VSX via VizieR Harvard B/vsx/vsx: zero rows within 60 arcsec at c5; NGC 300 OT2008-1 positive control recovered.'
  - 'TNS public web CSV: one record within 60 arcsec, SN 2020acli at 39.90 arcsec; zero within 1 arcsec of c5. Same-format positive cone recovers AT 2008jd.'
  - 'NED TAP: SSTSL2 J005512.04-374405.0 at 0.245 arcsec; unresolved infrared association, not assigned to c5 or the red neighbour. OT2008-1 positive control recovered.'
  - 'Khan et al. 2015 J/ApJS/219/42/psc: source 112233 at 0.41 arcsec, unresolved attribution; 12 catalogue rows in 15 arcsec.'
  - 'Mennickent et al. 2004 J/MNRAS/350/679: all 147 variables examined; no source within 15 arcsec, nearest at 20.03 arcsec; limited optical survey selection.'
  - 'Kasliwal et al. 2017 J/ApJ/839/88: the 14-object sprites subset contains no NGC 300 transient. The positive field row was the galaxy in table1, not a transient; not a complete NGC 300 SPIRITS check.'
  - 'Jencson et al. 2019 J/ApJ/886/40/trans: 24-event position table has no NGC 300 object; a selected published sample, not the complete survey.'
  - 'Gaia DR3 (ESA archive TAP) cone 5 arcsec: 0 sources (c5 too faint for Gaia)'
  - '2MASS PSC via VizieR (CfA mirror) cone 5 arcsec: 0 entries'
  - 'Karambelkar+2019 SPIRITS variables: does not cover NGC 300'
  - 'Official skydex scripts/check_finding.py (online, 2026-12-12): SIMBAD nearest [PGF2001] AS 101a at 6.4 arcsec; Gaia DR3 nearest at 5.3 arcsec; AAVSO VSX (20"), ALeRCE/ZTF (15"), Gaia DR3/DR4 NSS orbits
    and BH candidates: clear'
  result: No published variable/transient association has been established individually at c5 in these checked references. The optical source was previously detected in HSC, and unresolved infrared associations
    are catalogued nearby. Source novelty, novelty of its variability, classification and infrared attribution remain unestablished. Catalogue freshness, selection and recent/unindexed literature limit
    this result; repeat checks on actual submission day.
reported_to: not yet
images:
  cutout: findings/assets/ngc300-c5-fading-source/cutout.webp
  cutout_label: 'Each panel 8″ × 8″, N up E left: HST ACS F606W and F814W (2014-06-30) | Roman WFI F062 and F158 (2026-11-05). Red circle: c5; cyan dashed: red neighbour 0.71″ SE'
  crosshair: false
  scale_label: Each panel 8" (≈ 75 pc at an assumed 1.93 Mpc)
---

## Evidence
- HST/ACS 2014 native-exposure DOLPHOT measurements confirm a point source in F606W and F814W; an independent PSF method agrees approximately. Artificial-star tests assess the HST measurement, not a population-wide confidence in disappearance.
- Native FORS2 analysis supports a weak optical state at the actually observed visits in late 2018 and January, June and July 2019. The six additional groups retain 93 of 102 exposures; November 2018 was checked separately. No continuous absence, physical flux upper bound or period exclusion is claimed.
- Roman F062 joint scene fitting on eight native exposures gives a low target amplitude relative to an unchanged-source prediction. In the physical-injection pilot, 133 of 200 null controls were at or below the target, not above it; this does not establish a detection or calibrated physical confidence bound.
- Six native JWST F150W exposures over two epochs, with neighbour fitting and field-star aperture calibration, support a flux ratio near 0.17. Changing PSF, scene depth and position preserves strong fading; the perturbation range is not a confidence interval. Ten further native exposures measure F277W in 2025 and F300M/F360M in 2026. Different filters are not treated as one fading light curve.
- Independent instruments and separately implemented checks support particular measurements. Agreement between AI agents is not itself independent confirmation or external scientific review. Several tests were designed after candidate selection.

## Measured
The attached table separates formal HST errors, conditional JWST uncertainty propagation and scene/PSF sensitivity ranges. Total calibrated errors remain unvalidated; missing total-error columns are intentional. The graph shows only the same-band F150W comparison. Calendar dates on its x axis are daily labels, not exposure-midpoint timestamps.

2014 HST approximate AB magnitudes: F606W 23.585 and F814W 22.445. JWST approximate aperture-corrected total fluxes (microJy): 2025 F150W 1.908 and F277W 18.17; 2026 F150W 0.313, F300M 11.89 and F360M 20.67. The three 2026 bands were acquired within approximately one hour.

## Inferred
The position is projected on NGC 300; adopting 1.93 Mpc is an assumption for luminosity estimates, not a measured distance to this source. Dust shells can fit the 2026 near-infrared measurements, but the result depends on error weighting, a blackbody central source, grain assumptions and the fixed spherical r^-2 shell with outer/inner radius ratio 1000. No particular luminosity, stellar mass, conservation of bolometric energy or new dust formation is established. Variable, dust-obscured, transient-in-2014 and collapse scenarios are not distinguished. No claim of a failed supernova or a new object is made.

## Confidence
Strong fading is supported by the specified measurements and sensitivity checks; a complete end-to-end uncertainty model, catalogue novelty assessment and external review are outstanding. No computed probability of a physical classification or discovery is claimed.

## Left out
- Spitzer IRAC emission cannot be uniquely assigned to c5 rather than neighbours. A nearby NED/Spitzer catalogue source does not identify which member emits or varies.
- No HST near-infrared measurement of c5 in 2014 exists in this analysis; a later F158 deficit relative to an optical colour extrapolation is not an observed infrared decline.
- FORS2 HST-equivalent fluxes and uncertified limits are not physical SED constraints.
- Proprietary JWST epochs, inaccessible catalogue services, superseded aperture estimates, unsupported null significances and earlier overstrong classifications are not evidence here.

## Open questions
Is the optical/NIR variability already reported under another identifier? Is the counterpart associated with NGC 300? Does repeated same-band monitoring show recurrent variability? Can properly deblended mid-infrared photometry distinguish the tested dust families? Could the 2014 visit have caught a transient? Spectroscopy, multi-epoch photometry and domain-expert scrutiny could constrain these questions. No single MIRI measurement or molecular feature would prove collapse or survival.

## Reproduce
`findings/code/ngc300-c5-fading-source/README.md` lists each script, what it reproduces and the external inputs it needs (MAST/ESO/Roman public files, DOLPHOT 2.1, DUSTY 4.0, SVO filter curves). `jwst-native/` contains the native JWST/NIRCam multi-source PSF pipeline with exposure metadata, frozen empirical PSFs and CRDS encircled-energy columns. `summarize.py` only recomputes the tabulated F150W ratio. The assembled package has not been replayed end to end from a clean checkout, and it is not presented as an independently reproduced raw-to-result publication.

## Corrections
2026-12-12: first posted. This entry uses revised native PSF fluxes and corrected uncertainty interpretations, and supersedes earlier exploratory (unpublished) descriptions of a disappearance.
