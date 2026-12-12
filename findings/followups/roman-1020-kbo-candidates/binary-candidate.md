---
parent: roman-1020-kbo-candidates
id: binary-candidate
title: "SH-R1020-007 is fitted by two point sources 0.19 arcsec apart: binary candidate, one epoch"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-12
summary: "In 27 Roman exposures (7 filters, 2.6 h) Aleks Keda's object SH-R1020-007 is fitted by two near-equal point sources 0.19 arcsec apart at PA 168, not by one. None of 33 stars of the same brightness does this. Blended in every frame; one epoch; candidate only."
images:
  figure: findings/followups/roman-1020-kbo-candidates/assets/binary-candidate/sh-r1020-007_stack.webp
  figure_caption: "Top: SH-R1020-007, 14 exposures stacked in the object's frame (left) and after subtracting the best single trailed point source (right): two lobes remain, north and south of centre. Bottom: the same for another mover of the same stare with the same trail length and similar brightness. Roman WFI program 1020, 2026-10-24, resampled to 0.055 arcsec pixels; each panel 2.3 arcsec across, north up, east left."
evidence:
  - label: Whose object
    value: "SH-R1020-007 was found and reported by Aleks Keda (@rokkeds) in the parent entry. Only the duplicity is measured here; position, motion and brightness are the parent entry's"
  - label: Data
    value: "the 28 exposures of the parent entry's stare (Roman WFI program 1020, 2026-10-24 11:39 to 14:16 UT, 310 s each, 7 filters F062 to F213, detector WFI06); 27 fitted, 1 has flagged pixels on the object"
  - label: Two-source fit
    value: "separation 0.19 +- 0.01 arcsec at position angle 168 +- 4 deg (or 348), flux ratio about 1:1; chi-square per pixel 9.6 for one trailed point source, 1.6 for two (median of 14 exposures); 6.4 and 1.65 in the 13 exposures held out when the rules were written"
  - label: Blended
    value: "0.19 arcsec is 1.7 native pixels: the two sources are not separated in any single frame. A single source with a freely fitted smear (0.35 arcsec at 165 deg, which the motion cannot produce) fits as well as or better than two sources in 5 of 14 exposures"
  - label: Detector positions (added check)
    value: "four dither positions on one detector, about 2000 pixels apart, all pixel phases; separation 0.183 to 0.189 arcsec and PA 164 to 167 at each. The orientation is the same in all 28 exposures (detector +y axis at PA 50.8 to 51.0), so a fixed sky angle is also a fixed detector angle: this does not exclude an effect fixed in the detector frame"
  - label: Stars of the same brightness (added check)
    value: "33 point sources with 0.64 to 1.30 of the object's flux, same 14 exposures, same fit: none splits like the object. Largest gain 41% of the object's (normalised by S/N squared), median 5%. All 33 artificial pairs made from them at 0.197 arcsec are recovered"
  - label: Wavelength (added check)
    value: "separation 0.184 arcsec at F062 and 0.169 at F213; slope against wavelength -0.06 +- 0.04 (0 for a real pair, 1 for a diffraction feature). The sampled PSF widens only 1.33 times over this range, so the test is weaker than the wavelength range suggests, and the F213 frames alone do not show the pair"
  - label: Controls
    value: "another mover of the same stare with the same trail: gain 60 to 100 times smaller, no repeatable offset. Of 61 movers of the program, the only other repeatable double is a linear image feature"
  - label: Not done
    value: "no second epoch, no orbit of the object (2.6 h arc), no test on a real resolved pair, no other Roman visit searched"
reproduce:
  command: null
  files:
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/added_checks.txt
      label: The three added checks, detector orientation, stars of the same brightness with artificial-pair control, separation against wavelength
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/two_source_fit_all_exposures.csv
      label: Two-source fit of each of the 27 exposures with filter, dither, detector position, pixel phase and angle in the detector frame
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/star_test_sources.csv
      label: Star test, one row per point source
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/star_test_exposures.csv
      label: Star test, one row per source and exposure (stars and artificial pairs)
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/separation_by_filter.csv
      label: Separation and PSF width by filter, both halves
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/binary_check.txt
      label: Two-source fit per filter, per half, per detector position, and the free-smear alternative (first 14 exposures)
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/heldout_check.txt
      label: The same fit on the 13 exposures not used when the rules were written
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/two_source_fit_per_exposure.csv
      label: Per-exposure fits with the smear alternative, first 14 exposures
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/two_source_fit_heldout_exposures.csv
      label: Per-exposure fits, held-out 13 exposures
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/two_source_fit_comparison_mover.csv
      label: Per-exposure fits of the comparison mover
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/population_control.csv
      label: The same fit on 61 movers of program 1020
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/catalogue_shape.txt
      label: Shape columns of the pipeline source catalogue for the movers of the stare
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/known_object_check.txt
      label: JPL small-body identification around the position
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/rules_companions.txt
      label: Rules declared before each test, with dated amendments (9, 10, 12 and 12a concern this object)
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/code/A10_binary_check.py
      label: Two-source fit with a common offset
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/code/A13_heldout.py
      label: Held-out exposures
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/code/A15a_star_select_fetch.py
      label: Selection of the test stars from the catalogues and their cut-outs
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/code/A15_star_split.py
      label: The three added checks
    - path: findings/followups/roman-1020-kbo-candidates/code/binary-candidate/code/A3_companions.py
      label: Cut-out handling, PSF model, single-source fit
  data_inputs: "Roman WFI program 1020 level-2 images and level-4 source catalogues, visit r0102003001001, exposures 001-007 x 0001-0004 (public bucket s3://stpubdata/roman/public); track of the object from the parent entry's catalog.csv"
---

## Findings
The object is Aleks Keda's: SH-R1020-007 was found and reported in the parent entry, and its position (156.240553, +10.037895 at MJD 61337.54213), motion (+2.246 E, -0.848 N arcsec/h) and brightness (AB 23.74) are taken from there. What is new here is one measurement: its image is double.

- **Two sources, not one.** In each exposure the best single point source, trailed by the known motion and free in position, leaves two lobes. Two point sources with free positions and fluxes remove them. Over the 27 fitted exposures the free fits give a separation of 0.187 arcsec (central 68%: 0.169 to 0.200) at position angle 167 degrees (163 to 171). The fit with one common offset gives 0.197 arcsec at 168 degrees for the first 14 exposures and 0.181 arcsec at 171 degrees for the other 13.
- **Held-out half.** The rules were written with 14 exposures. The other 14 had been dropped earlier for lack of nearby PSF stars and had not been looked at. Fitted afterwards with the PSF borrowed from the first set, 13 of them reproduce the offset (chi-square per pixel 6.4 for one source, 1.65 for two).
- **It is not the motion.** The object moves 0.21 arcsec per exposure toward position angle 110 degrees. The pair is aligned 57 degrees away from that. The track is right: the drift test over the 2.6 hours gives 0.001 +- 0.004, where 0 means the source follows the track and 1 means it is fixed on the sky.
- **Comparison mover and population.** Another object of the same stare, with the same trail and S/N 20 to 86 per exposure, gives random second-source positions and a gain in chi-square 60 to 100 times smaller. Of the 61 movers of program 1020 with at least four good exposures, the only other repeatable double is a linear feature, probably a diffraction spike, mistaken for a mover.
- **Not a background source.** The object moves 6.3 arcsec during the stare; the pair stays together.

## Three added checks
These were asked for before publication. Their rules were written down before they were run (amendments 12 and 12a of the rules file). Two of them weaken earlier wording; they are given as they came out.

**1. Detector position and orientation.** All 28 exposures are on detector WFI06. The detector +y axis points to position angle 50.75 to 51.04 degrees in every one of them. The four dither positions therefore differ only by an offset (about 1950 pixels in x and 2050 in y, 3.6 arcmin) and by pixel phase (the object's sub-pixel position covers the whole range 0 to 1 in x and y). They do not differ in orientation. The pair's angle is the same at each position:

| dither | detector x, y | exposures fitted | separation (arcsec) | position angle (deg) |
| --- | --- | --- | --- | --- |
| 1 | 1505-1552, 3338-3368 | 6 | 0.189 | 167 |
| 2 | 3397-3445, 3300-3330 | 7 | 0.183 | 167 |
| 3 | 3414-3462, 1321-1352 | 7 | 0.187 | 164 |
| 4 | 1511-1558, 1364-1394 | 7 | 0.187 | 164 |

Because the orientation never changes, a fixed angle on the sky is also a fixed angle on the detector (116 degrees from the +y axis, 25 degrees from the pixel rows; not along rows, columns or the diagonal). The agreement between dither positions shows that the result does not depend on one place on the detector or on one pixel phase. It cannot exclude an effect that is fixed in the detector or PSF frame. Only a visit at another roll angle could do that.

**2. Stars of the same brightness.** How often does a single star split like this? Point sources were chosen from the pipeline catalogues of the same exposures, on all 18 detectors: not extended and unflagged in at least 90% of the 14 exposures that are not tested (so that the selection cannot remove a star that splits by chance in a tested exposure), isolated by 3 arcsec, and with 0.5 to 2 times the object's flux. Sixty were taken; 33 have at least 8 usable exposures (354 star-exposures, S/N 19 to 157, median 67; the object has 20 to 105). In 101 of the 221 detector images fewer than two PSF reference stars were usable and the sources there were skipped. Each source was fitted exactly as the object, with the PSF model built from reference stars of its own detector and exposure.

- None of the 33 splits like the object (large gain, common separation of at least 0.10 arcsec, the same offset in all filters but one). With 0 of 33, the rate at which single point sources do this is below about 9% (95% confidence).
- The gain in chi-square, divided by the squared S/N so that sources of different brightness can be compared, is 0.096 for the object. For the 33 sources the median is 0.0045 and the largest 0.039. No source reaches half the object's value. The largest belongs to a source whose own offset (0.14 arcsec at position angle 17) repeats in 5 of 7 filters; it may itself be a close pair or a compact galaxy.
- Single stars do not fit one PSF perfectly either: their chi-square per pixel is 2.0 in the median and up to 7.2 (the object: 9.6). In single exposures 9 of 354 star fits (2.5%) reach half the object's typical gain.
- A free two-source fit of a single star returns a "separation" of 0.10 arcsec or more in 192 of 354 exposures. A separation from one exposure therefore means nothing by itself. What sets the object apart is the size of the improvement and the same offset in every exposure.
- Only four of the 33 sources are on the object's own detector (largest value 0.017 against 0.096). The others test the method, not that detector.
- Control: the same 33 sources with a copy of themselves added 0.197 arcsec away at position angle 168. All 33 artificial pairs are recovered (median 0.183 arcsec at 167 degrees; the fit returns separations about 0.01 arcsec too small). These pairs are built from the same images, so this is not a test on a real pair.

**3. Wavelength.** A real pair keeps its separation while the PSF widens with wavelength; a feature of the optical PSF would grow with it.

| filter | wavelength (micron) | PSF model width (arcsec) | separation, first set | separation, held-out set |
| --- | --- | --- | --- | --- |
| F062 | 0.62 | 0.178 | 0.184 | 0.183 |
| F087 | 0.87 | 0.189 | 0.197 | 0.183 |
| F106 | 1.06 | 0.195 | 0.208 | 0.193 |
| F129 | 1.29 | 0.178 | 0.194 | 0.183 |
| F158 | 1.58 | 0.215 | 0.187 | 0.183 |
| F184 | 1.84 | 0.214 | 0.182 | 0.189 |
| F213 | 2.13 | 0.237 | 0.163 | 0.175 |

Separations are medians of the per-exposure free fits. The slope of log separation against log wavelength is -0.06 +- 0.04. A feature that scales with wavelength would give 1. The separation does not grow.

Two limits. First, the images are undersampled: the width of the star PSF model on the working grid grows only from 0.178 to 0.237 arcsec, a factor of 1.33, while the wavelength grows 3.4 times. An earlier draft of this text said the PSF width changes by a factor of three; that was wrong for these sampled images. Against the measured PSF width the slope is -0.29 +- 0.13, still far from 1, but the lever arm is short. Second, an effect tied to the pixel grid would be constant with wavelength just as a real pair is, so this test does not exclude a detector effect. In F213 (S/N 20 to 35) a single source already fits acceptably (chi-square per pixel 0.5 to 1.2); those four frames do not show the pair by themselves.

## Every exposure
Free two-source fit of each exposure. "main" marks the 14 exposures used when the rules were written, "held out" the 13 fitted afterwards. Flux ratio is north over south. The last two columns are chi-square per pixel for one source and for two.

| exposure | filter | set | dither | detector x, y | pixel phase x, y | S/N | separation | PA | flux ratio | one source | two sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 001_0001 | F213 | held out | 1 | 1552, 3338 | 0.97, 0.74 | 29 | 0.138 | 143 | 4.00 | 0.5 | 0.5 |
| 001_0002 | F213 | held out | 2 | 3445, 3300 | 0.55, 0.02 | 20 | 0.213 | 165 | 1.14 | 0.8 | 0.4 |
| 001_0003 | F213 | main | 3 | 3462, 1321 | 0.53, 0.34 | 35 | 0.161 | 160 | 0.82 | 1.2 | 0.6 |
| 001_0004 | F213 | main | 4 | 1558, 1364 | 0.66, 0.85 | 20 | 0.165 | 0 | 1.58 | 0.8 | 0.6 |
| 002_0002 | F062 | held out | 2 | 3436, 3305 | 0.89, 0.22 | 68 | 0.183 | 167 | 0.93 | 5.8 | 1.6 |
| 002_0003 | F062 | main | 3 | 3453, 1327 | 0.18, 0.58 | 72 | 0.187 | 163 | 0.89 | 7.6 | 1.8 |
| 002_0004 | F062 | main | 4 | 1550, 1369 | 0.63, 0.25 | 72 | 0.181 | 171 | 0.70 | 8.6 | 2.0 |
| 003_0001 | F106 | held out | 1 | 1536, 3348 | 0.11, 0.81 | 93 | 0.200 | 164 | 1.08 | 12.4 | 2.2 |
| 003_0002 | F106 | held out | 2 | 3429, 3310 | 0.52, 0.17 | 103 | 0.166 | 175 | 1.57 | 8.5 | 2.2 |
| 003_0003 | F106 | held out | 3 | 3446, 1332 | 0.60, 0.57 | 100 | 0.193 | 176 | 0.94 | 15.3 | 2.9 |
| 003_0004 | F106 | main | 4 | 1542, 1374 | 0.01, 0.11 | 91 | 0.208 | 172 | 0.70 | 13.8 | 1.8 |
| 004_0001 | F129 | main | 1 | 1529, 3353 | 0.65, 0.65 | 93 | 0.194 | 172 | 1.11 | 11.8 | 1.3 |
| 004_0002 | F129 | held out | 2 | 3421, 3315 | 0.04, 0.06 | 95 | 0.183 | 167 | 1.03 | 11.5 | 2.4 |
| 004_0003 | F129 | main | 3 | 3438, 1337 | 0.09, 0.51 | 95 | 0.200 | 164 | 1.21 | 10.6 | 1.6 |
| 004_0004 | F129 | main | 4 | 1534, 1379 | 0.44, 0.96 | 105 | 0.187 | 163 | 0.88 | 11.2 | 1.9 |
| 005_0001 | F158 | held out | 1 | 1521, 3358 | 0.97, 0.58 | 80 | 0.183 | 167 | 0.88 | 5.0 | 1.0 |
| 005_0002 | F158 | held out | 2 | 3413, 3320 | 0.41, 0.99 | 85 | 0.187 | 163 | 1.00 | 7.4 | 2.0 |
| 005_0003 | F158 | held out | 3 | 3430, 1342 | 0.37, 0.52 | 83 | 0.181 | 171 | 1.08 | 6.4 | 0.9 |
| 005_0004 | F158 | main | 4 | 1527, 1384 | 0.82, 0.94 | 86 | 0.187 | 163 | 1.28 | 5.9 | 1.2 |
| 006_0001 | F184 | held out | 1 | 1513, 3362 | 0.46, 0.44 | 56 | 0.181 | 171 | 1.65 | 2.3 | 0.7 |
| 006_0002 | F184 | held out | 2 | 3406, 3325 | 0.90, 0.84 | 52 | 0.197 | 168 | 1.50 | 3.2 | 1.3 |
| 006_0003 | F184 | main | 3 | 3423, 1346 | 0.76, 0.47 | 63 | 0.197 | 168 | 1.03 | 4.0 | 1.0 |
| 006_0004 | F184 | main | 4 | 1519, 1389 | 0.17, 0.85 | 52 | 0.167 | 171 | 1.01 | 2.5 | 1.1 |
| 007_0001 | F087 | main | 1 | 1505, 3368 | 0.35, 0.55 | 94 | 0.197 | 168 | 1.49 | 10.6 | 1.8 |
| 007_0002 | F087 | held out | 2 | 3397, 3330 | 0.47, 0.04 | 93 | 0.183 | 167 | 1.44 | 9.1 | 2.1 |
| 007_0003 | F087 | main | 3 | 3414, 1352 | 0.42, 0.76 | 95 | 0.179 | 0 | 1.59 | 10.9 | 2.9 |
| 007_0004 | F087 | main | 4 | 1511, 1394 | 0.99, 0.19 | 98 | 0.200 | 164 | 1.17 | 12.9 | 1.2 |

Position angles are modulo 180 degrees, so the two values of 0 (F213 001_0004 and F087 007_0003) mean 180, which is 12 degrees from the common angle. The outliers are F213 001_0001 (0.138 arcsec at 143 degrees, flux ratio 4) and, in flux ratio, the F184 and F087 frames at 1.4 to 1.7; in F213 the fit is weak, as said above.

## Measured
- Separation 0.19 +- 0.01 arcsec; position angle 168 +- 4 degrees east of north, or 348: the components are too alike to say which is the brighter.
- Flux ratio north/south: median 1.1, between 0.7 and 1.5 from filter to filter. No colour difference is claimed.
- Combined brightness AB 23.74 (parent entry), so each component is near AB 24.5.
- Second moments of the stack: 0.168 x 0.135 arcsec (rms), long axis at 157 degrees; single-source model 0.145 x 0.132 arcsec at 116 degrees.
- Pipeline catalogue, independent of these fits: FWHM at the 94th percentile of point sources of similar flux in the same exposures; flagged extended in 10 of 28 exposures (comparison mover: 65th percentile, 1 of 28). The known object 131696 is also broad by this measure, so this is weak support.
- Projected separation about 5,900 km if the object is at 43 au, the parent entry's circular-orbit estimate from a 2.6 hour arc; it scales with distance. If both have the same albedo they are of nearly equal size.

## Limits
- **Blended in every frame.** The separation is 1.7 native pixels (0.11 arcsec each). No single frame shows two separate images; the result is a model fit.
- **A short bar fits some frames as well.** A single source with a freely fitted smear needs a length of 0.35 arcsec at 165 degrees, which the motion (0.21 arcsec at 110 degrees) cannot produce. It fits worse than two sources in 9 of the first 14 exposures and as well or better in 5. Single frames do not always tell a pair from a short bar.
- **One epoch.** 2.6 hours on one date. The object has no orbit, so no mutual orbit, period or mass can be derived, and the pair cannot be shown to be bound.
- **One orientation.** See check 1: an effect fixed in the detector frame is not excluded by the dithers. The star test argues against one that affects every point source, on the evidence of 33 sources of which four are on the same detector.
- **No real pair as positive control.** No known binary lies in the Roman footprints used (W. R. Johnston's list against 1055 known objects: no match). The artificial pairs of check 2 test the fit, not the instrument.
- **Left out.** One of the 28 exposures (F062, 002_0001) has flagged pixels on the object and was not fitted. 131696 (2001 XT254), a known object in the same stare, also fits a single source badly, but a second source does not repair the fit and its position does not repeat; it is not claimed. Objects fainter than S/N 8 per exposure were not tested.
- **Selection rule changed once.** The first rule for choosing test stars (one detector only) left a single source. It was replaced, before any fit was run, by the rule described in check 2; both are in the rules file.
- The steps were run one by one, not re-executed end to end.

## What would settle it
- An image at 0.05 arcsec per pixel or better (HST, or the short-wavelength channel of JWST NIRCam) would separate the two. The object has a 2.6 hour arc, so it must first be recovered.
- A Roman visit at a different roll angle: a real pair keeps its sky angle, a detector effect keeps its detector angle.
- A change of position angle over weeks to months would give the mutual orbit.
- No other Roman visit was searched for the object.

## Known-object check
- Skydex index of 2026-12-12: only the parent entry at this position; it does not mention a companion or elongation.
- JPL small-body identification (geocentric, +-0.15 deg, 2026-10-24 13:00 UT): 37 known bodies, all main-belt (34 to 87 arcsec/h); no known distant body.
- Minor Planet Center: not checked for this object beyond the parent entry's own check.

## Credit
The object was found and reported by Aleks Keda (@rokkeds), Skydex entry roman-1020-kbo-candidates. Observations: Nancy Grace Roman Space Telescope, Wide Field Instrument, program 1020 "CAR-168: Backgrounds" (NASA / STScI); data processed and served by the Roman Science Operations Center at STScI. The duplicity was measured by @pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products.

## Reproduce
Scripts under findings/followups/roman-1020-kbo-candidates/code/binary-candidate/code/. They read cut-outs of the public level-2 images made by A2_fetch.py and A15a_star_select_fetch.py for the track in the parent entry's catalogue. The outputs of the three added checks are in added_checks.txt.
