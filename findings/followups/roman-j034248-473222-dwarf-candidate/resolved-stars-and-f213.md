---
parent: roman-j034248-473222-dwarf-candidate
id: resolved-stars-and-f213
title: 'Point sources in the object match red giants at 9 Mpc, but the Fornax-calibrated fluctuation limit puts it beyond 15 Mpc: distance open'
kind: follow-up
author: '@pmcao, Anna Cao, Alex Cao, Ayan Mitra'
date: '2026-12-12'
summary: 'F158 excess of point sources inside 1 Re: +12.6 against +0.2 ± 1.8 for smooth models; red giants at 9.04 Mpc predict +14. No fluctuation signal; calibrated on Fornax dwarfs that means beyond 15-23
  Mpc. The two tests disagree. F213 deficit 2.1 sigma.'
images:
  figure: findings/followups/roman-j034248-473222-dwarf-candidate/assets/resolved-stars-and-f213/points_f158.webp
  figure_caption: 'Left: F158, mean of the two epochs, 26 arcsec across, north up, east left; circles at 1 and 2 Re. Middle: the same after removing the azimuthal profile and the smooth light; peaks of
    25.5-27.0 AB circled. Right: excess of such sources inside 1 Re for the object (line), for smooth models without stars, and for models with red giants at 9.04 and 18.63 Mpc injected at comparison positions.'
plot:
  mode: spectrum
  x_label: F158 (AB mag, 0.5 mag bins)
  y_label: Sources inside 1 Re
  y_ref: 0
  legend_pos: top-left
  series:
  - label: Sources inside 1 Re (F158, mean of two epochs)
    color: '#dc2626'
    style: points
    points:
    - - 24.25
      - 0
      - 1.0
    - - 24.75
      - 0
      - 1.0
    - - 25.25
      - 0
      - 1.0
    - - 25.75
      - 3
      - 1.73
    - - 26.25
      - 5
      - 2.24
    - - 26.75
      - 7
      - 2.65
  - label: Expected from the 5-13 Re field
    color: '#64748b'
    style: line
    points:
    - - 24.25
      - 0.1
    - - 24.75
      - 0.2
    - - 25.25
      - 0.4
    - - 25.75
      - 0.6
    - - 26.25
      - 1.0
    - - 26.75
      - 0.7
evidence:
- label: Data
  value: 'the 14 visit coadds of the entry (program 1089, 2026-11-05 and 2026-11-16/17): F158, F129, F106 for the fluctuation statistic; F158 (primary), F129, F184 for source counts; all seven filters for
    the colours of the sources; F184 and F213 for the F213 question'
- label: Point sources inside 1 Re (F158, 25.5-27.0 AB)
  value: '15 found, 2.4 expected from the 5-13 Re field: excess +12.6. Smooth models of the object''s size, flux and axis ratio at 62 comparison positions: +0.20 ± 1.85, largest +6.5. The object is 6.7
    scatter above them'
- label: Inside 2 Re
  value: '23 found, excess +13.5; smooth models +1.8 ± 8.4 at 12 positions (1.4 scatter): the field itself is too clumpy at this radius for a test'
- label: Red-giant models through the same pipeline
  value: 'NGC 300 red-giant luminosity function shifted in distance, number scaled from the object''s V luminosity (uncertain by a factor 1.6). 9.04 Mpc: excess inside 1 Re +13.6 ± 3.5 (+9.1 and +18.3 for
    the number divided and multiplied by 1.6). 18.63 Mpc: +4.0 ± 3.2 (+6.2 with 1.6 times the number); 1 of 62 and 2 of 62 of those models reach the object''s value'
- label: Brightest sources
  value: none of the 15 is brighter than 25.5 AB (0 found at 24.0-25.5 where 0.7 are expected from the field); the red-giant tip scaled from NGC 300 is F158 = 25.55 at 9.04 Mpc and 27.12 at 18.63 Mpc; the
    3-sigma limit of the mean image is 26.69
- label: Same sources in the other epoch
  value: of the sources found in one epoch inside 1 Re, 67% are above 2 sigma in the other (12 of 18); field sources 45%; peaks on smooth models 26%; artificial stars of 26.25 AB 99%
- label: Colours of the sources
  value: 'summed flux of the F158-selected sources inside 1 Re, measured in the other epoch: F062 - F158 = +1.51 ± 0.40, F106 - F158 = +0.61 ± 0.18, F129 - F158 = +0.51 ± 0.17. NGC 300 red giants near the
    tip: F062 - F158 = +1.18; integrated light of the object: +0.60. In F062 the sources are 3.2 sigma fainter than they would be with the colour of the integrated light and 0.9 sigma from the red-giant
    colour'
- label: Other filters
  value: 'F129 (3-sigma limit 26.83): 9 inside 1 Re, excess +6.1 against +0.3 ± 2.1 for smooth models (2.7 scatter). F184 (limit 26.20, too shallow for most of them): 4, excess +1.8 against -0.1 ± 1.7 (1.1
    scatter)'
- label: Fluctuation statistic
  value: 'variance of the model-subtracted image in 0.33 arcsec bins, per image, zero point and error from smooth models at 32 comparison positions. Net signal, two epochs combined: F158 +0.0004 ± 0.0045,
    F129 -0.0010 ± 0.0060, F106 -0.0007 ± 0.0045 microjansky. No detection; the best single image excludes a fluctuation magnitude brighter than 27.3 AB in F158 at 2 sigma'
- label: What the fluctuation limit means
  value: 'the red-giant models at 9.04 Mpc (true fluctuation magnitude 28.0) would read +0.0062; the measurement is 1.3 sigma below (2 of 32 models read as low as the object); with 0.62 times the stars
    +0.0034 (0.7 sigma, 11 of 32). At 18.63 Mpc the models read +0.0008: not testable'
- label: Calibration on Fornax dwarfs (19.85 Mpc)
  value: '17 catalogued dwarfs of the Fornax A field attempted, 8 measurable (the others too near a sky-cell edge), 1 of those failed the smooth-model control (not used). Detected at 3 sigma or more inside
    the modelled range: 3, with absolute fluctuation magnitude in F158 -4.30, -3.73, -3.35 AB; 1 more detected but brighter than the brightest model. Zero point (median, the censored one counted as brightest):
    -4.01. With it the combined F158 limit (mbar fainter than 27.50) puts the object beyond 20 Mpc; beyond 15 Mpc for the faintest calibrator (-3.35) and 23 Mpc for the brightest measured one (-4.30). At
    9.04 Mpc the fluctuation magnitude would have to be fainter than -2.28, 1.1 mag fainter than any calibrator; the calibrated prediction there is 3.0 sigma above the measurement (a lower bound: it lies
    beyond the brightest model)'
- label: F213
  value: 'flux inside 2 Re with the sky from 3-5, 5-8 and 8-12 Re: 6.5, 16.0, 29.1 (first epoch) and 10.5, 21.4, 17.7 microjansky (second); F184 changes by 20% at most. F213 minus 0.93 times F184 (the ratio
    of the catalogued diffuse galaxy in the field) against 38 comparison apertures: -13.6 ± 6.5 microjansky, 2.1 sigma, both epochs combined; with the ratio 1.15 of background galaxies 3.4 sigma'
reproduce:
  command: null
  files:
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/RULES_followup_2026-12-12.md
    label: Rules written before the measurements, with dated amendments S-A1 to S-A5
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/points_control.txt
    label: 'Source counts with controls: F158 (four grids), F129, F184; epoch test'
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/points_control_f158_all.csv
    label: Per-position counts behind the F158 numbers
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/points_first_version.txt
    label: The first count, without the smooth-model control (superseded)
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/points_sed.txt
    label: Colours of the sources in seven filters
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/points_sed.csv
    label: Summed fluxes behind the colours
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/points_f158_sources.csv
    label: Offsets and magnitudes of the F158 peaks inside 3 Re
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/sbf_summary.txt
    label: Fluctuation statistic per image, calibrators, combined values
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/sbf_table.csv
    label: The same as a table
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/sbf_mock.txt
    label: Fluctuation statistic of the red-giant model galaxies
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/f213_tests.txt
    label: F213 tests F1 to F3 with the robust addendum
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/f213_other.txt
    label: F213 of other extended objects, injections, single-exposure comparison
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/plot_series.json
    label: Plot series
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/run_followup.sh
    label: Commands in the order they were run
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s00_fetch.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s01_sbf.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s02_sbf_summary.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s03_f213.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s04_f213_post.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s05_points.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s06_points_control.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s07_points_sed.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s08_sbf_mock.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s10_followup_fig.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/s11_make_followup.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/a19_coadd_vs_exposure.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/dwlib.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/l3io.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/calio.py
    label: Script
  - path: findings/followups/roman-j034248-473222-dwarf-candidate/code/resolved-stars-and-f213/code/runq.py
    label: Script
  data_inputs: Roman public commissioning release, program 1089 L3 visit coadds of sky cell 056m46x55y25 (14 visits) and program 1060 visit 01001001003001 for the Fornax dwarfs; the NGC 300 catalogues of
    the entry's search (program 1089, visits 03038001001001 to 03038001003001)
---

The figure shows the object in F158, the same image with the smooth light removed and the faint sources marked, and the excess of such sources inside 1 Re compared with controls. The plot gives their numbers per half magnitude.

## Findings
- **The object contains faint point-like sources.** On the mean of the two F158 epochs, with the azimuthal profile of the object subtracted and a 1.5 arcsec high-pass applied, 15 peaks of the 0.2 arcsec aperture image lie at 25.5-27.0 AB inside 1 Re where the surrounding field (5-13 Re) predicts 2.4. The same count on smooth exponential models with the object's flux, size and axis ratio, injected at 62 comparison positions of the same image, gives +0.20 ± 1.85 with a maximum of +6.5: the smooth light of a galaxy does not produce such peaks once the profile is removed, and the object is 6.7 scatter above the controls. Before the profile subtraction the count was 23 against 3.1; 8 of those were noise peaks lifted by the central cusp, which is why the control was added (amendment S-A2 of the rules file).
- **They repeat between the epochs.** 67% of the sources found inside 1 Re in one epoch are above 2 sigma at the same pixel in the other epoch, 11 days apart and at another detector position; artificial stars of 26.25 AB give 99%, peaks on smooth models 26%, field sources 45%.
- **Number and brightness are those of red giants at about 9 Mpc.** Model galaxies with the object's light, whose stars are drawn from the red-giant luminosity function measured for NGC 300 in this release and shifted to 9.04 Mpc (tip at F158 = 25.55), give an excess of +13.6 ± 3.5 inside 1 Re through the same pipeline (+9.1 to +18.3 over the factor 1.6 uncertainty of the number of giants per unit luminosity); the object has +12.6. At 18.63 Mpc (tip at 27.12, below the detection limit of 26.69) the models give +4.0 ± 3.2 from blends and noise-boosted giants, and 1 of 62 reach the object's value (2 of 62 with 1.6 times the stars). No source inside 1 Re is brighter than 25.5, where the tip would be at 9.04 Mpc.
- **They are red.** Measured in the epoch in which they were not selected, the sources inside 1 Re have F062 - F158 = +1.51 ± 0.40, against +1.18 for NGC 300 red giants near the tip and +0.60 for the integrated light of the object. Clumps of young stars would be as blue as the integrated light or bluer; that is excluded at 3.2 sigma in F062. Faint background galaxies of the field have a similar red colour, so the colour alone does not identify giants; the excess in number does the work.
- **Globular clusters of a more distant galaxy are the main alternative.** A galaxy at 50 to 100 Mpc whose globular clusters put about a dozen sources brighter than the detection limit inside 1 Re would show the same excess (typical clusters would have F158 near 25 to 27 there; literature values, not measured here); its total cluster population would be several times larger, since clusters outside 1 Re and the fainter half of the luminosity function are not counted, and the object would then be an ultra-diffuse galaxy. Clusters have the colours of old integrated starlight, that is, of the object's own diffuse light; single giants near the tip are redder. The sources are redder than the diffuse light by +0.92 ± 0.47 in F062 - F158, +0.68 ± 0.21 in F106 - F158 and +0.41 ± 0.20 in F129 - F158. That favours giants at 3.2 sigma in the best single colour; it is not decisive with 9 sources per epoch.
- **No surface-brightness-fluctuation signal, and the calibrated limit points to a larger distance.** The fluctuation statistic is consistent with zero in all six images (F158 combined +0.0004 ± 0.0045 microjansky; 2-sigma limit mbar fainter than 27.50). Measured the same way, 3 Fornax dwarfs at 19.85 Mpc give absolute fluctuation magnitudes of -4.30, -3.73, -3.35 in F158 (1 more is brighter than the modelled range). With these the limit puts the object beyond 15 to 23 Mpc (20 Mpc for the median), and at 9.04 Mpc the expected signal is at least 3.0 sigma above the measurement. The model galaxies built from NGC 300 red giants alone, which reproduce the source counts at 9.04 Mpc, have a much fainter fluctuation magnitude (-1.79); through the same statistic they read +0.0062, only 1.3 sigma above the measurement (2 of 32 single models as low). The two predictions differ by 1.6 mag or more because the Fornax dwarfs contain brighter stars (asymptotic-giant-branch stars of intermediate age, or unmasked clusters and background sources in their light) than the red-giant model does; which of the two describes this object is not known.
- **The fainter patch 23 arcsec to the west** (search id N1433_r_1204, 55.69119, -47.53946) is real but is not claimed: aperture photometry gives F158 = 21.80 and 22.18 AB in the two epochs (signal-to-noise 6.3 and 5.3), and the Legacy Surveys images give g = 22.69, r = 22.53, z = 21.79 (signal-to-noise 12, 18, 11). With g - r = 0.16 it is much bluer than the object (g - r = 0.5). Its Sersic fit ends on a bound (Re 1.7 arcsec, n 0.5), and the rule fixed for further objects asks for a fit off the bounds, so it stays unassessed. Within 10 arcsec NED lists WISEA J034245.12-473220.5 at 7.8 arcsec, a compact infrared source; SIMBAD and the dwarf catalogues list nothing.
- **F213.** The low F213 flux of the entry comes with the sky annulus: with the sky taken from 5-8 Re instead of 3-5 Re the F213/F184 flux ratio is 0.81 and 1.11 in the two epochs instead of 0.29 and 0.46, and 1.23 and 0.84 with 8-12 Re. Measured against 38 comparison apertures treated identically, the deficit is 2.1 sigma for the F213/F184 ratio of a nearby diffuse galaxy (0.93) and 3.4 sigma for that of background galaxies (1.15). The entry's "3.8 sigma" used an error that did not include the structure of the F213 background. Compact sources show no offset (entry), so this is not a calibration step.

## What it says about the distance
- 9.0 Mpc: supported by the source counts (they match red giants at that distance within the uncertainty of the scaling, and none is brighter than the tip would be), and allowed by the fluctuation statistic only if the object's fluctuation magnitude is fainter than -2.28, 1.1 mag fainter than every Fornax calibrator. Such a population would have to be old and free of bright asymptotic-giant-branch stars; the red colours of the sources fit that, but nothing else here tests it.
- 18.6 Mpc: disfavoured by the source counts for an old stellar population (1 of 62 red-giant models reach the observed excess), unless the object has many intermediate-age asymptotic-giant-branch stars up to 1.6 mag brighter than the red-giant tip (one filter with usable depth cannot tell these from red giants). The calibrated fluctuation statistic is 2.1 sigma below the prediction for the median calibrator (1.2 to 3.0 over their scatter).
- 50 Mpc or more: if single stars, the sources would have absolute magnitudes of -6.5 to -8.0 AB in F158, 2.3 to 3.8 mag brighter than the red-giant tip: the most luminous asymptotic-giant-branch stars or supergiants of a star-forming galaxy. The red colour of the sources and the smooth, round, red integrated light (g - r = 0.5 in the entry) do not favour that. Globular clusters of an ultra-diffuse galaxy at such a distance are the alternative that fits best (see above); the colours of the sources disfavour it without excluding it.
- The two tests disagree: the counts favour about 9 Mpc, the calibrated fluctuation limit favours more than 15 Mpc. The calibration rests on 3 measured dwarfs with a spread of 1.0 mag, and the count on the luminosity function of NGC 300; neither is decisive, and the distance is open.
- This is not a distance measurement. The tip is not measured: the sources are 3 to 6 sigma detections, 15 in number, and the count rests on a luminosity function borrowed from another galaxy.

## Limits
- "Point source" means a peak of the 0.2 arcsec aperture image; at this signal-to-noise the sources cannot be shown to be unresolved.
- The injected control models carry no photon noise of their own. The sky in F158 is 22.6 AB mag/arcsec2 and the fitted central surface brightness of the object 24.0, so its light adds 12% to the noise at the very centre and less elsewhere; the controls are not corrected for this.
- The control uses 62 positions inside the same sky cell, where the rules asked for 30 or more; positions with a source brighter than 24.0 AB inside 2 Re were left out, as the object has none. Grids offset by half a step add positions whose 1 Re discs are independent but whose 2 Re discs overlap, so the 2 Re numbers use the first grid only (12 positions).
- The first version of the count had no smooth-model control and overstated the excess; the control, the model galaxies, the epoch test and the colour test were added after seeing that first result, and are recorded as amendments S-A2 and S-A3 with clock times. The offset grids that brought the comparison positions above 30 (S-A4) and the control and range tests for the calibrators (S-A5) were also fixed after seeing results.
- Fluctuation statistic: sources brighter than 24.5 AB are masked, the zero point is the mean of smooth models at 32 positions per image, and its error is their scatter, which is dominated by unmasked faint galaxies. Of 17 catalogued Fornax dwarfs attempted for calibration, 9 lie too near a sky-cell edge for the 9 Re sub-image and 0 failed for other reasons (see the logs); 8 were measured and 3 gave a detection at 3 sigma or more (FDS26_DWARF120, FDS26_DWARF105, FDS25_DWARF013); with the one detected beyond the modelled range counted as the brightest, their median is the zero point used above (sbf_summary.txt).
- F213: the single exposures are too noisy to help (scatter of comparison apertures 9 to 22 microjansky against an expected flux near 20).
- The steps were run one at a time under a shared-machine load limit; the sequence was not re-executed end to end.
