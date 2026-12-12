---
parent: roman-commissioning-close-quasar-pair-search-null
id: warm-pixel-companion-variability
title: 'One grade-1 companion was a warm pixel; no open companion varies independently; sensitivity outside COSMOS'
kind: correction
author: '@pmcao, Anna Cao, Alex Cao'
date: '2026-12-12'
summary: 'The companion of F24_00425 is a warm pixel on detector wfi01: 60 grade-1 companions remain, 34 of unknown nature. No open companion varies independently of its primary. In F35 the injection plateau is 0.85 (COSMOS 0.97).'
plot:
  mode: scatter
  x_label: Injected separation (arcsec, bin centre)
  y_label: Fraction of injected companions confirmed (flux ratio 0.3-1, primary S/N 60 or more)
  x_log: true
  series:
  - label: F35 (F146 and F158), this follow-up
    color: '#257de0'
    style: line+points
    points:
    - - 0.059
      - 0.043
      - 0.043
    - - 0.084
      - 0.167
      - 0.088
    - - 0.118
      - 0.312
      - 0.116
    - - 0.167
      - 0.467
      - 0.091
    - - 0.237
      - 0.611
      - 0.115
    - - 0.335
      - 0.8
      - 0.073
    - - 0.49
      - 0.938
      - 0.061
    - - 0.735
      - 0.966
      - 0.034
    - - 1.122
      - 0.806
      - 0.071
    - - 1.755
      - 0.92
      - 0.054
    - - 2.735
      - 0.828
      - 0.07
    - - 4.123
      - 0.75
      - 0.082
  - label: COSMOS F19 (F158), the entry
    color: '#f47230'
    style: line+points
    points:
    - - 0.059
      - 0.032
      - 0.032
    - - 0.084
      - 0.143
      - 0.054
    - - 0.118
      - 0.158
      - 0.059
    - - 0.167
      - 0.156
      - 0.064
    - - 0.237
      - 0.184
      - 0.063
    - - 0.335
      - 0.923
      - 0.043
    - - 0.49
      - 0.98
      - 0.02
    - - 0.735
      - 0.976
      - 0.024
    - - 1.122
      - 0.965
      - 0.024
    - - 1.755
      - 0.978
      - 0.022
    - - 2.735
      - 1.0
      - 0.015
    - - 4.123
      - 0.93
      - 0.039
evidence:
- label: F24_00425 companion
  value: 'a warm pixel, not a source: in all 8 exposures on detector wfi01 (F087, F146, F158, F184) the companion has 235-490 nJy; in all 8 exposures of the same visits on wfi10 it has 14 +- 37 (F087), 13 +- 54 (F146), 42 +- 37 (F158) and 156 +- 27 nJy (F184). Its wfi01 pixel (1282, 1603) carries DQ flag 2048 and is 10.2 and 32.6 sigma above its surroundings in two of three unrelated pointings'
- label: Changed counts
  value: 'grade-1 companions 61 of 60 objects become 60 of 59; companions of unknown nature 35 become 34. Strong parents inside 1.2 arcsec: corrected same-field 3 against 11.2 +- 3.7 becomes 2; pooled 4 against 15.9 +- 2.8 becomes 3; all separations 52 against 55.3 becomes 51, 69 against 78.1 becomes 68'
- label: Corrected upper limit
  value: 'no more than 11.9 similar-colour companions beyond the control expectation (95 per cent), 0.51 per cent of the 2,340 eligible strong parents (the correction had 13, 0.56 per cent)'
- label: The other 34 open companions
  value: '14 have the same flux on two or more detectors, 15 were detected at pixel positions 3 to 4,388 pixels apart, 4 sit on pixels that are clean in three unrelated pointings; F02_00308 is undecided (one unrelated image of three bright at that pixel, with a single-image DQ flag)'
- label: Variability
  value: '29 objects fitted in every exposure; 16 of the 35 open companions (F24_00425 included) and 7 star-classed objects have a filter with two dates of two exposures each. No open object has both components independently variable; the star control has 0 of 26 component-filter tests variable'
- label: F35 flags explained
  value: 'F35_00240 and F35_00819 appear to brighten by 0.4-0.6 mag in F146 only on 2026-11-28/29, the only dates with 600 s exposures; the public catalogue gives F35_00240 a 600 s / 66 s flux ratio of 0.999 (184 reference stars: 1.002); with 66 s dates only, no component varies (largest 0.13 mag, 1.9 sigma)'
- label: Sensitivity in F35
  value: 'flux ratio 0.3 or more, primary S/N 60 or more: 50 per cent point 0.18 arcsec (F146 0.15), plateau 0.6-5 arcsec 0.85 (F146 0.88, F158 0.75; 927 injections on 232 parents); COSMOS: 0.27 arcsec and 0.97'
- label: Why F35 is lower
  value: 'fewer usable exposures: 48 of 142 F35 injections in the plateau have only two (efficiency 0.73), against 14 of 220 in COSMOS; with four, F35 reaches 0.956 and COSMOS 0.984'
- label: F42_00075, second facility
  value: 'Legacy Survey DR10 (DECam, 2019-2021) lists the companion as its own point source 0.05 arcsec from the Roman position: g = 23.35 (S/N 13.7), i = 22.88 (S/N 13.3); primary g = 21.35, i = 20.61. No X-ray source (Chandra CSC, HEASARC); XMM-Newton not checked (archive down); no HST, JWST or Euclid image'
reproduce:
  command: sh findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/run_all.sh
  files:
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/RULES_followup_2026-12-12.md
    label: Rules of the follow-up with every dated amendment (FA3, FA4 and the notes of 05:58 and 09:45 UTC are new here) and whether results had been seen
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/artefact_and_comparison_tables.txt
    label: Detector test, pixel spread, hot-pixel test, verdict per companion; comparison tables before and after removing F24_00425 (concatenated)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/variability_tables.txt
    label: Variability per object and filter, per date, summary; exposure-time check (concatenated)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/injection_F35_tables.txt
    label: F35 injection limits, efficiency table, plateau by number of usable exposures; COSMOS limits for comparison
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/f42_00075_archives.txt
    label: Archive coverage at F42_00075 and its companion, with the catalogue rows
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/plot_series.json
    label: The plotted points
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/assets/warm-pixel-companion-variability/f24_00425_wfi01_vs_wfi10.png
    label: F24_00425 in F087 and F146, wfi01 against wfi10 (top, image; bottom, after subtracting the primary; circle, companion position)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/run_all.sh
    label: Command sequence of the entry and the follow-ups (the steps of this follow-up are at the end)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/29_detector_check.py
    label: Companion flux per filter and detector
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/29b_pixel_spread.py
    label: Pixel spread of the search detections
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/30_hotpixel.py
    label: The companion's pixel in three unrelated pointings
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/29c_artefact_summary.py
    label: One verdict per companion
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/31_compare_drop.py
    label: The corrected comparison with named companions removed
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/25_variability.py
    label: Date-to-date variability of both components (rule F4)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/28_exptime_check.py
    label: 600 s against 66 s exposures in F35
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/10_dossier.py
    label: Two-PSF fit of one object in every exposure
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/08_inject.py
    label: Injection of PSF-model companions
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/15_inject_summary.py
    label: Injection efficiency and limits
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/warm-pixel-companion-variability/code/24_compare.py
    label: Corrected comparison with controls (unchanged)
  data_inputs: Roman WFI L2 calibrated images and L4 per-exposure catalogues of the commissioning programs (public STScI bucket, roman/public), read 2026-12-11 and 2026-12-12; archive answers of 2026-12-12 (MAST, Legacy Survey DR10, Gaia, VizieR, NED, SIMBAD, Chandra CSC, HEASARC; XMM-Newton archive down)
---

This follow-up removes one companion that is a detector artefact, which changes a few counts of the entry and of its correction by one, and adds three checks that the correction listed as not done: variability over the Roman dates, the injection test outside COSMOS, and a second facility at F42_00075. The null result stands: no object in which both components carry independent evidence of an active nucleus.

## Findings
- **F24_00425 (206.66623, +49.11272; DESI quasar, z = 2.20): the companion is a warm pixel.** The entry graded it 1 (companion at 0.91 arcsec, flux ratio 0.22 in F158) and listed it among the 35 companions of unknown nature. The visits that cover it put the primary on detector wfi01 in 8 exposures (F087, F146, F158, F184; 2026-11-08 21:43 to 23:25 UTC) and on wfi10 in 8 more (21:50 to 2026-11-09 00:21 UTC). The two-PSF fit gives the companion 431 +- 24 nJy (F158), 492 +- 45 (F184), 235 +- 15 and 407 +- 32 (F146, F087) on wfi01, and 42 +- 37, 156 +- 27, 13 +- 54 and 14 +- 37 nJy on wfi10. The wfi01 exposures do not dither: the primary falls on pixel (1285, 1610-1611) in all 8, so a fixed pixel stays at the same offset. The panels show a single sharp pixel there on wfi01 and nothing on wfi10 (figure). In the L2 images that pixel, (1282, 1603), carries data-quality flag 2048 in every image read, including three of unrelated pointings (programs 1006, 1007, 1008), where it lies 10.2, 32.6 and -8.4 sigma from its surroundings. The search's bad-pixel test did not reject that flag. The "two dates" of the variability table are only the crossing of midnight UTC.
- **Counts that change** (all by one; every expectation from controls is unchanged, because the controls went through the same pipeline and can contain the same kind of artefact). Entry: grade-1 companions 61 (of 60 objects) become 60 (of 59); companions of unknown nature 35 become 34; strong parents against same-field controls, as published, 0.6-1.2 arcsec 1 against 7.1 +- 3.0 becomes 0, inside 1.2 arcsec 3 against 9.1 becomes 2, all separations 61 against 35.8 becomes 60. Correction (both sides with the needed exposures): same field 0.6-1.2 arcsec 1 against 7.7 +- 3.4 becomes 0; inside 1.2 arcsec 3 against 11.2 +- 3.7 becomes 2; all separations 52 against 55.3 +- 6.8 becomes 51; pooled 0.6-1.2 arcsec 2 against 8.2 +- 2.1 becomes 1, inside 1.2 arcsec 4 against 15.9 +- 2.8 becomes 3, all 69 against 78.1 +- 7.2 becomes 68 (matched in usable exposures, 69 against 81.7 becomes 68). The 95 per cent upper limit on similar-colour companions beyond the control expectation goes from 13.0 (0.56 per cent of 2,340 eligible strong parents) to 11.9 (0.51 per cent). Bins beyond 1.2 arcsec do not change.
- **The other 34 open companions** (and the 26 others of the 61, for completeness), tested by rule FA4, written after F24_00425 was found and before the test was run on any other object. 14 open companions have the same flux, within the test, on two or more detectors in one filter. 15 were detected in the search at primary positions 3 to 4,388 pixels apart on one detector, or on two detectors, which a fixed pixel cannot do. That leaves 5 with all detections on one pixel: their pixel was read in three unrelated pointings of the same detector. F24_00339, F25_00364, F25_00204 and F02_00308_b are clean there (no pixel within one of theirs above 5 sigma in any). F02_00308 is undecided by the written rule: one image of three is 10.2 sigma high at that pixel with a data-quality flag (16) set in that image only, which looks like a single event, not a warm pixel. F24_00339 lies on the same detector as F24_00425 and was checked with particular care; its pixel is clean. Of the 26 companions not of unknown nature, 23 pass the detector or pixel-spread test and 3 star-classed ones (F25_00356, F28_00313, F30_00171) were not tested further.
- **Variability over the Roman dates** (rule F4, written before any multi-date photometry was made). Both components were fitted in every usable exposure of 29 objects whose field has a filter with two dates. A date counts when it has two usable exposures; a component is variable when its brightest and faintest dates differ by at least 5 sigma and 0.10 mag; both are independently variable only if both vary in one filter and their changes differ by 3 sigma or have opposite sign. 16 of the 35 open companions (F24_00425 among them) and 3 other open-group objects reach two dates. Result: no object has both components independently variable. The control of the test, 7 objects whose components are classed as stars, gives 0 of 26 component-filter tests variable. Single components flagged: the companion of F24_00425 (the warm pixel, absent on the wfi10 date); the primary of F35_00240 and both components of F35_00819, in F146 only.
- **The F35 flags come from mixing exposure times** (checked after the result was seen; note of 09:45 UTC). Both objects brighten only on 2026-11-28/29, the only F146 dates with 600 s exposures (program 1028); every other date has 66 s exposures (program 1042). The two-PSF fit runs 1.45-1.6 times brighter on the 600 s images, while the single-PSF flux changes by 12-18 per cent, so this is the dependence of the fit on S/N that the entry already reported as a known limitation. Checked in the public catalogues: for F35_00240 the 600 s / 66 s flux ratio of the primary is 0.999, and the median of 184 unrelated point sources with S/N 50 or more in both is 1.002 (scatter 0.014); for F35_00819, whose catalogue entry blends both components, 0.951 against 0.993 for 127 sources. With the 66 s dates alone neither object varies: F35_00240 0.035 mag (0.5 sigma) and 0.064 mag; F35_00819 0.130 mag (1.9 sigma) and 0.073 mag.
- **Sensitivity outside COSMOS and in F146** (rule F3). All search-filter exposures of the F35 parents were cut again (615 detector-exposures, 1,726 cutouts), measured and selected with the frozen thresholds (622 parents: F146 381, F158 233), and PSF-model companions were injected, 4 each, on 300 parents chosen by hash. 927 injections on 232 parents have the two usable exposures that confirmation needs. For flux ratio 0.3 to 1 and primary S/N 60 or more, the efficiency reaches 50 per cent at 0.18 arcsec (F146 alone 0.15; F158 alone not determined, too few injections per bin) and averages 0.85 from 0.6 to 5 arcsec (F146 0.88, F158 0.75). For flux ratio 0.1 to 0.3: 0.21 arcsec and 0.86. The recovered flux ratio is unbiased (median recovered over injected 1.007) and the separation error is 0.009 arcsec rms. In COSMOS the entry measured 0.27 arcsec and 0.97.
- **Why the F35 plateau is lower.** It follows the number of usable exposures: in the plateau 48 of the 142 F35 injections (flux ratio 0.3 or more) have only two usable exposures, and of those 0.73 are confirmed; in COSMOS only 14 of 220 have two (0.79). With four usable exposures F35 reaches 0.956 and COSMOS 0.984. The entry's sensitivity statements hold for COSMOS; outside it the completeness beyond 0.6 arcsec is closer to 85 per cent.
- **F42_00075, second facility** (rule FA3, written before any archive was queried). Legacy Survey DR10 (DECam images of 2019-2021) lists the companion as a separate point source 0.05 arcsec from its Roman position, g = 23.35 (S/N 13.7), i = 22.88 (S/N 13.3), z = 23.00 (S/N 3.1), next to the primary at 1.22 arcsec (g = 21.35, i = 20.61, z = 20.42). So the companion is a real source, seen by a second telescope years earlier at a flux ratio (0.16 in g, 0.12 in i) close to Roman's (0.12 in F062 and F158). Its g - i colour (0.47) is bluer than the primary's (0.74); by the written rule this decides nothing. Pan-STARRS1 and AllWISE have only one blended source, and the Gaia DR3 source is the primary. No X-ray source: Chandra CSC none, HEASARC has no observation, eROSITA DR1 does not cover this hemisphere, and the XMM-Newton archive was down on both tries (not checked). There is no HST, JWST or Euclid image. A spectrum of the companion is still what would decide it.

## Statements this replaces
- Entry, "61 companions of 60 objects" and "35 have a companion of unknown nature": 60 of 59 and 34; the companion of F24_00425 is a detector artefact.
- Entry, same-field series inside 1.2 arcsec, and the correction, evidence rows "Corrected, 0.27 to 5 arcsec", "Corrected, inside 1.2 arcsec" and "Corrected limit": the observed counts as listed above (one less each); the limit becomes 11.9, 0.51 per cent.
- Correction, rows "Sensitivity outside COSMOS" and "Variability over the Roman dates" ("not done"): now done, as above.
- Not changed: the parent counts, the thresholds, the other 60 companions and their outcomes, every expectation from controls, the conclusion that there is no excess of similar-colour companions at any separation.

## Limits and what was not checked
- The F24_00425 pixel carries data-quality flag 2048 in every image read. Whether other companions or control companions sit on flagged pixels was not counted; the controls went through the same rule, so the comparison stays like with like, but the absolute companion rates may include a few such pixels.
- F02_00308 stays undecided by the written hot-pixel rule. Three star-classed companions were not tested beyond the first two tests.
- 19 of the 35 open companions (now 18 of 34) have no filter with two dates and cannot be tested for variability, F42_00075 among them.
- The 600 s / 66 s check was made after the variability result was seen, on one pair of exposures per object.
- The new fields (F03, F05, F09, F37, rest of F34) and the inactive-galaxy control remain not done.
