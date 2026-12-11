---
id: roman-j174700-285411-microlensing-candidate
name: Roman J174700.75-285411.4
short_description: Star near the Galactic centre brightened five-fold over three weeks, equally in every infrared filter
claim: 'Candidate microlensing event: a star 0.3 degrees from the Galactic centre, constant in VVV from 2010 to 2019, rose and fell by about 1.8 mag in public Roman WFI images between 2026-09-15 and 2026-10-20
  with the same change in F146, F184 and F213; with five dates a symmetric non-lensing outburst is not excluded.'
claim_type: new discovery
status: candidate
kind: microlensing-event-candidate
moving: false
discoverer: '@pmcao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j174700-285411-microlensing-candidate/f213_2026-09-16.webp
    label: 2026-09-16 · F213 (N up, E left)
  - src: findings/assets/roman-j174700-285411-microlensing-candidate/f213_2026-09-30.webp
    label: 2026-09-30 · F213, 0.73 mag brighter
  - src: findings/assets/roman-j174700-285411-microlensing-candidate/f213_2026-10-08.webp
    label: 2026-10-08 · F213, near peak
  - src: findings/assets/roman-j174700-285411-microlensing-candidate/f213_2026-10-19.webp
    label: 2026-10-19 · F213, fading
  - src: findings/assets/roman-j174700-285411-microlensing-candidate/f184_2026-10-07.webp
    label: 2026-10-07 · F184, near peak
  - src: findings/assets/roman-j174700-285411-microlensing-candidate/f184_2026-10-20.webp
    label: 2026-10-20 · F184, 1.23 mag fainter
  cutout_label: Roman WFI single exposures · same linear stretch per filter
  fov_arcsec: 20.48
  scale_label: 5" (45 Roman pixels)
coords:
  ra_deg: 266.753121
  dec_deg: -28.903165
  epoch_mjd: 61320.4
identifiers:
- VIRAC2 13530075010182
- Roman program 1054 two-epoch candidate S00200
- ICRS 266.753121 -28.903165 (l = 0.19, b = -0.24)
summary_rows:
- label: peak
  value: about 1.76 mag above baseline (F213)
  dim: peak near 2026-10-07; baseline from VVV 2010-2019, uncertain by 0.13 mag
- label: colour change
  value: 'none: 0.013 ± 0.043 and 0.003 ± 0.017 mag'
  dim: F146 vs F213 on the rise; F184 vs F213 on the fall
- label: pre-event
  value: Ks = 15.20, rms 0.07 mag
  dim: 223 VVV detections on 99 nights, 2010-08 to 2019-03
- label: point-lens fit
  value: tE = 18.9 d (17.2-21.0), u0 = 0.19
  dim: illustrative, no blending; chi-square 2.0 for 4 degrees of freedom
- label: dates
  value: 5 independent dates
  dim: 2026-09-15/16, 09-29/30, 10-07/08, 10-12, 10-19/20
- label: alternative
  value: symmetric outburst fits about as well
  dim: Gaussian chi-square 4.4 for 4 degrees of freedom
viewer_data:
  export_pill: Five-fold achromatic brightening · 5 dates · Roman F146/F184/F213
  plot:
    mode: timeseries
    x_label: Days since 2026-09-15 00:00 UTC (MJD 61298.0)
    y_label: Flux relative to 2026-09-29/30 in the same filter
    y_ref: 0.41
    legend_pos: top-left
    annotations:
    - x: 3.0
      y: 0.33
      text: 'reference level: pre-event brightness from VVV 2010-2019 (±13%)'
      align: left
    series:
    - label: F146 (2 nights)
      color: '#0f766e'
      style: points
      points:
      - - 0.9629
        - 0.5035
        - 0.0152
      - - 14.9588
        - 1.0
        - 0.0117
    - label: F213 (4 nights)
      color: '#b91c1c'
      style: points
      points:
      - - 1.0182
        - 0.5095
        - 0.0111
      - - 15.1631
        - 1.0
        - 0.0064
      - - 23.0858
        - 2.0826
        - 0.0163
      - - 34.9474
        - 0.6726
        - 0.0068
    - label: F184 (2 nights; tied to F213 on Oct 8)
      color: '#d97706'
      style: points
      points:
      - - 22.9824
        - 2.0826
        - 0.0104
      - - 35.0297
        - 0.6707
        - 0.0051
    - label: Illustrative point-lens curve (no blending)
      color: '#64748b'
      style: line
      points:
      - - -2.0
        - 0.4745
      - - -1.6
        - 0.4775
      - - -1.2
        - 0.4806
      - - -0.8
        - 0.4839
      - - -0.4
        - 0.4873
      - - 0.0
        - 0.4909
      - - 0.4
        - 0.4946
      - - 0.8
        - 0.4986
      - - 1.2
        - 0.5027
      - - 1.6
        - 0.5071
      - - 2.0
        - 0.5117
      - - 2.4
        - 0.5165
      - - 2.8
        - 0.5216
      - - 3.2
        - 0.5269
      - - 3.6
        - 0.5326
      - - 4.0
        - 0.5385
      - - 4.4
        - 0.5448
      - - 4.8
        - 0.5514
      - - 5.2
        - 0.5584
      - - 5.6
        - 0.5658
      - - 6.0
        - 0.5736
      - - 6.4
        - 0.5819
      - - 6.8
        - 0.5906
      - - 7.2
        - 0.6
      - - 7.6
        - 0.6098
      - - 8.0
        - 0.6203
      - - 8.4
        - 0.6314
      - - 8.8
        - 0.6433
      - - 9.2
        - 0.6559
      - - 9.6
        - 0.6694
      - - 10.0
        - 0.6837
      - - 10.4
        - 0.6991
      - - 10.8
        - 0.7156
      - - 11.2
        - 0.7331
      - - 11.6
        - 0.752
      - - 12.0
        - 0.7723
      - - 12.4
        - 0.794
      - - 12.8
        - 0.8176
      - - 13.2
        - 0.8429
      - - 13.6
        - 0.8702
      - - 14.0
        - 0.8997
      - - 14.4
        - 0.9318
      - - 14.8
        - 0.9666
      - - 15.2
        - 1.0042
      - - 15.6
        - 1.0453
      - - 16.0
        - 1.0898
      - - 16.4
        - 1.1385
      - - 16.8
        - 1.1914
      - - 17.2
        - 1.2489
      - - 17.6
        - 1.3114
      - - 18.0
        - 1.379
      - - 18.4
        - 1.452
      - - 18.8
        - 1.53
      - - 19.2
        - 1.6126
      - - 19.6
        - 1.6984
      - - 20.0
        - 1.7858
      - - 20.4
        - 1.8717
      - - 20.8
        - 1.9522
      - - 21.2
        - 2.0225
      - - 21.6
        - 2.077
      - - 22.0
        - 2.111
      - - 22.4
        - 2.1209
      - - 22.8
        - 2.1057
      - - 23.2
        - 2.0671
      - - 23.6
        - 2.0087
      - - 24.0
        - 1.9359
      - - 24.4
        - 1.8539
      - - 24.8
        - 1.7673
      - - 25.2
        - 1.68
      - - 25.6
        - 1.5947
      - - 26.0
        - 1.513
      - - 26.4
        - 1.436
      - - 26.8
        - 1.3642
      - - 27.2
        - 1.2977
      - - 27.6
        - 1.2363
      - - 28.0
        - 1.1797
      - - 28.4
        - 1.1278
      - - 28.8
        - 1.08
      - - 29.2
        - 1.0363
      - - 29.6
        - 0.996
      - - 30.0
        - 0.959
      - - 30.4
        - 0.9248
      - - 30.8
        - 0.8933
      - - 31.2
        - 0.8643
      - - 31.6
        - 0.8373
      - - 32.0
        - 0.8124
      - - 32.4
        - 0.7893
      - - 32.8
        - 0.7679
      - - 33.2
        - 0.7479
      - - 33.6
        - 0.7293
      - - 34.0
        - 0.7119
      - - 34.4
        - 0.6957
      - - 34.8
        - 0.6806
      - - 35.2
        - 0.6664
      - - 35.6
        - 0.6531
      - - 36.0
        - 0.6407
      - - 36.4
        - 0.629
      - - 36.8
        - 0.618
      - - 37.2
        - 0.6077
      - - 37.6
        - 0.5979
      - - 38.0
        - 0.5887
      - - 38.4
        - 0.5801
      - - 38.8
        - 0.5719
      - - 39.2
        - 0.5642
      - - 39.6
        - 0.5569
      - - 40.0
        - 0.5499
reproduce:
  command: sh findings/code/roman-j174700-285411-microlensing-candidate/run_s00200.sh
  files:
  - path: findings/code/roman-j174700-285411-microlensing-candidate/lightcurve.csv
    label: Pixel-level photometry per date and filter, with non-detection limits and the VVV baseline
  - path: findings/code/roman-j174700-285411-microlensing-candidate/lightcurve_f146_visits.csv
    label: F146 within-night series on 2026-09-29/30
  - path: findings/code/roman-j174700-285411-microlensing-candidate/fits_S00200.json
    label: Point-lens, Gaussian and exponential fits with MCMC ranges; within-night slope; baseline estimates
  - path: findings/code/roman-j174700-285411-microlensing-candidate/forced_S00200.csv
    label: Forced aperture photometry in all 77 exposure-detectors that contain the position
  - path: findings/code/roman-j174700-285411-microlensing-candidate/coverage_S00200.csv
    label: Every Roman exposure and detector containing the position
  - path: findings/code/roman-j174700-285411-microlensing-candidate/chromatic_pixel.csv
    label: Colour-change test on 28 catalogued variables measured the same way
  - path: findings/code/roman-j174700-285411-microlensing-candidate/chromatic_null.csv
    label: Colour-change null from constant stars in the same stamps
  - path: findings/code/roman-j174700-285411-microlensing-candidate/chromatic_controls2.txt
    label: Summary of the colour-change controls
  - path: findings/code/roman-j174700-285411-microlensing-candidate/archives.json
    label: Archive and catalogue queries with times, radii and control results
  - path: findings/code/roman-j174700-285411-microlensing-candidate/twoepoch_cutflow.csv
    label: Two-date selection counts, real and split-night controls
  - path: findings/code/roman-j174700-285411-microlensing-candidate/tierA_pspl_screen.csv
    label: Point-lens screen of the 126 sources that passed vetting
  - path: findings/code/roman-j174700-285411-microlensing-candidate/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j174700-285411-microlensing-candidate/tns_mirror.py
    label: Cone search of the Fink copy of the Transient Name Server catalogue
  - path: findings/code/roman-j174700-285411-microlensing-candidate/cutouts.json
    label: Metadata of the cutouts on this page
  - path: findings/code/roman-j174700-285411-microlensing-candidate/run_s00200.sh
    label: Command sequence
  - path: findings/code/roman-j174700-285411-microlensing-candidate/make_entry.py
    label: Assembles this entry and its plot from the tables
  - path: findings/code/roman-j174700-285411-microlensing-candidate/common.py
    label: Shared helpers
  - path: findings/code/roman-j174700-285411-microlensing-candidate/lcproc.py
    label: Light-curve helpers
  - path: findings/code/roman-j174700-285411-microlensing-candidate/07_twoepoch.py
    label: Night-1 versus night-2 catalogue photometry
  - path: findings/code/roman-j174700-285411-microlensing-candidate/11_twoepoch_select.py
    label: Two-date selection and controls
  - path: findings/code/roman-j174700-285411-microlensing-candidate/17_twoepoch_vet.py
    label: Vetting tiers
  - path: findings/code/roman-j174700-285411-microlensing-candidate/12_multiband.py
    label: Measurements in other filters
  - path: findings/code/roman-j174700-285411-microlensing-candidate/21_tierA_pspl_screen.py
    label: Achromatic point-lens screen
  - path: findings/code/roman-j174700-285411-microlensing-candidate/18_pixel2.py
    label: Pixel-level check of the two-date change
  - path: findings/code/roman-j174700-285411-microlensing-candidate/22_s00200_coverage.py
    label: Coverage search over all programs
  - path: findings/code/roman-j174700-285411-microlensing-candidate/23_s00200_archives.py
    label: Archive and catalogue queries
  - path: findings/code/roman-j174700-285411-microlensing-candidate/24_forced_phot.py
    label: Forced pixel photometry
  - path: findings/code/roman-j174700-285411-microlensing-candidate/25_s00200_lightcurve.py
    label: Epoch table, within-night slope, model fits
  - path: findings/code/roman-j174700-285411-microlensing-candidate/26_chromatic_control.py
    label: Colour-change controls
  - path: findings/code/roman-j174700-285411-microlensing-candidate/28_s00200_virac.py
    label: VVV baseline, astrometric identity, calibration transfer
  - path: findings/code/roman-j174700-285411-microlensing-candidate/27_s00200_assets.py
    label: Cutouts and tables for this page
  repo: null
  data_inputs: Roman WFI program 1054 (CAR-910 Early GBTDS observations), L2 calibrated images and L4 per-exposure catalogues, public bucket s3://stpubdata/roman/public/1054/ (anonymous HTTPS), as listed
    on 2026-12-11. VVV VIRAC2 time series from the ESO catalogue TAP service.
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 ''CAR-910 Early GBTDS observations''; data processed and served by the Roman Science Operations Center
    at STScI (MAST). Pre-event baseline: VISTA Variables in the Via Lactea survey (ESO), VIRAC2 catalogue.'
  measured_by: '@pmcao, with the analysis carried out by Claude (AI agents) on the public L2 and L4 products'
  found_by: '@pmcao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054 (Galactic bulge)
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-11'
  sources:
  - 'SIMBAD: nothing within 5 arcsec; within 120 arcsec a YSO candidate (25 arcsec), Mira candidates (37 arcsec) and the X-ray burster SAX J1747.0-2853 (77 arcsec, a different object)'
  - 'OGLE Early Warning System 2026 and KMTNet 2026 event lists: no event within 2 arcsec'
  - 'AAVSO VSX, VIVACE, two VVV microlensing lists, Gaia DR3, 2MASS, Pan-STARRS, Hubble Source Catalog, GALACTICNUCLEUS: no entry (each query path confirmed on a known object)'
  - 'VVV VIRAC2: source 13530075010182 at 0.05 arcsec is the same star (0.025 arcsec after aligning frames on 90 stars); constant from 2010 to 2019'
  - 'Chandra CSC 2.1: no source within 9.5 arcsec. 4XMM-DR13: nothing within 10 arcsec. Swift 2SXPS J174700.9-285414 lies 4.0 arcsec away (90% error 5.6 arcsec, poor-detection flag); association cannot
    be excluded on position alone'
  - 'Skydex position index (commit aa1cdf0, 376 findings): no entry within 60 arcsec; the nearest bulge entry is a microlensing candidate 0.48 degrees away listed in roman-wfi-blazar-1043-hendrik'
  - 'Transient Name Server, through the public copy held by the Fink broker (82,360 objects of 2024 to 2026, latest discovery 2026-12-10; the control AT 2026amvp is returned): nothing within 60 arcsec,
    nearest AT 2024rzs at 777 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly'
  - 'NED (run by the Skydex checker): two 2MASS point sources at 4.1 and 5.9 arcsec; these are neighbouring stars in this crowded field, not the target'
  - 'NOT CHECKED: MOA 2026 and PRIME alert pages (host timed out), Gaia Science Alerts (connection timeout), Muno 2006 and 1SXPS X-ray catalogues (control query returned nothing)'
  - 'Weak check: the ESO VVV variable table has no entry within 157 arcsec, but coverage at this position was not demonstrated'
  result: No catalogued variable, transient or microlensing event at this position in the sources that could be queried. Several microlensing alert lists could not be reached, so an existing alert is not
    excluded.
reported_to: not yet
---

## Evidence
- **How it was found.** Catalogue photometry of more than a million stars in the six F146 fields of Roman program 1054 was compared between 2026-09-15 and 2026-09-29/30. The comparison alone is not a clean selection: 11,224 stars changed by 5 sigma and 0.25 mag or more, against 38,665 when the first night is split against itself, because the first night's exposures are trailed. After requiring consistency in every first-night exposure and in three apertures (1,543 left), a stable second night and confirmation in another filter (126 left), each of the 126 was compared with an achromatic point-lens curve across all filters and dates. This source stood out and was then measured at pixel level. Its case rests on the measurements below, not on selection statistics.
- **Rise and fall on five dates.** Forced 0.4 arcsec aperture photometry on the calibrated images, differential against 29 to 101 stars in the same 33 arcsec stamp, in all 77 exposure-detectors that contain the position: 0.73 to 0.75 mag fainter than the 09-29/30 level on 09-15/16, 0.80 mag brighter on 10-08, and 0.43 mag fainter on 10-19. On 10-08 the star is on three different detectors.
- **Still rising within a night.** Over 35 F146 exposures in 5.0 hours on 2026-09-29/30 the flux rises by 13.4 ± 2.5 percent per day; none of 35 comparison stars shows a slope as large.
- **Same change in every filter.** On the rise, F146 changed by 0.745 and F213 by 0.732 mag (difference 0.013 ± 0.043). On the fall, F184 changed by 1.230 and F213 by 1.227 mag (difference 0.003 ± 0.017). Constant stars of similar flux in the same stamps scatter by 0.026 and 0.007 mag in these differences.
- **The colour test can fail, but not always.** Of 24 catalogued variables measured the same way that changed by more than 0.2 mag, the median ratio of the F213 change to the F146 change is 0.72, against 0.98 ± 0.06 here; 7 differ from colourless at more than 2 sigma, but 5 would look as colourless as this source at its precision. The fall comparison, which is the tighter one for this source, has only one usable control.
- **Constant for nine years before.** The VVV VIRAC2 source at the same position has 223 Ks detections on 99 nights from 2010-08 to 2019-03: median 15.203, rms 0.071, reduced chi-square 0.96 against a constant. Its scatter is at the 8th percentile of 1,644 stars of similar brightness within 90 arcsec, and no night is more than 0.07 mag above the median. UKIDSS in 2006 gives K = 15.37 ± 0.06.
- **It is the same star.** After aligning the frames on 90 stars the Roman and VIRAC2 positions differ by 0.025 arcsec (frame stars: median 0.039). The centroid in the Roman images stays within about 0.02 arcsec of the position predicted from comparison stars at every date.
- **Two measurement methods agree.** The catalogue PSF photometry gives a rise of 0.766 ± 0.035 mag between the first two dates; the pixel-level aperture photometry gives 0.745 ± 0.033.

## Measured
| Filter | UT date | Exposures | AB mag (0.4 arcsec) | Change from reference date |
|---|---|---|---|---|
| F146 | 2026-09-15 | 5 | 19.056 | +0.745 ± 0.033 |
| F146 | 2026-09-29/30 | 35 | 18.311 | reference |
| F213 | 2026-09-16 | 1 | 17.025 | +0.732 ± 0.024 |
| F213 | 2026-09-30 | 5 | 16.293 | reference |
| F213 | 2026-10-08 | 3 | 15.496 | -0.796 ± 0.009 |
| F213 | 2026-10-19 | 1 | 16.724 | +0.431 ± 0.011 |
| F184 | 2026-10-07 | 3 | 16.141 | reference |
| F184 | 2026-10-20 | 1 | 17.371 | +1.230 ± 0.010 |
| F158 | 2026-10-12 | 2 | 17.901 | single date |
| F129 | 2026-10-12 | 2 | 20.622 | single date |

- Not detected in F062, F087 or F106 (3 sigma limits AB 24.8 to 25.8); the source is very red, as expected behind heavy extinction at this position.
- VIRAC2 proper motion: (-1.5 ± 1.1, -3.1 ± 1.1) mas/yr.
- A neighbour of equal brightness lies 1.26 arcsec west; it is resolved by Roman.
- In the plot, F184 has no exposure on the reference night, so its two points are shifted together so that the 10-07 point equals the F213 value of 10-08.

## Inferred
- **Pre-event level in the Roman system:** F213 = 17.26 ± 0.13, transferred from VVV Ks by three methods that spread by 0.28 mag. That puts the 10-08 point about 1.76 mag above baseline, and the first Roman date already 0.23 ± 0.13 mag above it.
- **Point-lens fit without blending (illustrative):** peak at MJD 61320.36 ± 0.08 (2026-10-07.4), Einstein time 18.9 days (95 percent range 17.2 to 21.0), impact parameter 0.19, peak magnification 5.3; chi-square 2.0 for 4 degrees of freedom using ten Roman points and two VVV baseline points. With blending allowed there are no degrees of freedom left and the Einstein time is 27 days (95 percent range 18 to 219).
- **A symmetric outburst fits about as well.** A colourless Gaussian gives chi-square 4.4 for 4 degrees of freedom, a two-sided exponential 0.7 for 3. The point-lens fit predicts a within-night slope of 9.5 percent per day, 1.6 sigma below the measured one; the Gaussian matches it. The data cannot tell these shapes apart.
- A timescale of about 19 days is typical of an ordinary stellar lens toward the bulge. Nothing here measures the lens mass.

## Confidence
- A real brightening of this star: high. Five dates, three detectors, two photometry methods, constant neighbours. Judgment call.
- Microlensing as the cause: plausible, not established. In favour: no colour change in two filter pairs, nine quiet years, a smooth rise and fall. Against a firm claim: five dates only, one in five known variables passes the same colour test, and a rare eruptive variable that was quiet in 2010 to 2019 is not excluded.
- An X-ray binary outburst is untested: no X-ray observation was made during the event (last Swift pointing 2024-05, last XMM 2026-04), and a poorly detected Swift source lies 4.0 arcsec away.

## Left out
- The short-event search this came from (events of 0.5 to 2 hours within a night) found nothing: 5 survivors against 3 and 4 in scrambled controls, with 8 percent detection efficiency.
- The two-date comparison recovered none of the 23 known 2026 OGLE and KMTNet events predicted to change by more than 0.1 mag in the footprint, so it is far from complete.
- Four other sources from the same screen were examined and not reported; one of them brightens with a clear colour change.
- No other Roman program covers the position, and MAST lists no Hubble, JWST or Spitzer observation of it.

## Open questions
- Was it alerted by a microlensing survey? The MOA and PRIME alert pages could not be reached; the position is too extincted for most optical surveys.
- Is the baseline flux all from the lensed star? A blended fit needs more dates. Later Roman bulge visits, if released, would give the falling wing and the return to baseline.
- Does any near-infrared survey (VVVX, PRIME) have images from September and October 2026 at this position?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j174700-285411-microlensing-candidate/`. `run_s00200.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, roman_datamodels, astropy and pillow.

## Corrections
- 2026-12-11: added a Transient Name Server check through the Fink broker's public copy of its catalogue (no object within 60 arcsec), which had been listed as not checked. No measurement or conclusion changed.
