---
parent: roman-commissioning-tde-search-null
id: artefact-tests-and-9166
title: "Detector-artefact and latent-image tests of every object; the open nuclear transient in five filters; one field added"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-12
summary: "Pixel, footprint, detector-position and latent-image tests of all 108 objects above threshold: no change beyond the published correction, none a candidate. The open nuclear transient passes every artefact test; a Type Ia supernova fits it as well as a blackbody; one field added."
images:
  figure: findings/followups/roman-commissioning-tde-search-null/assets/artefact-tests-and-9166/pixel_frames.webp
  figure_caption: "Difference frames in detector pixels (11 x 11 pixels, later date minus earlier date), one panel per detector position. Rows 1-5: real changes, spread like a star. Rows 6-7: the two reclassified objects, one pixel on the date with a single detector position."
plot:
  mode: timeseries
  x_label: Days since 2026-10-01
  y_label: "pfac1084_9166: change of the nuclear flux (per cent)"
  series:
    - label: "F087, 0.2 arcsec (transient search)"
      color: "#1d4ed8"
      style: line
      points:
        - [13, 0.0]
        - [66, 28.28]
    - label: "F106, 0.2 arcsec (transient search)"
      color: "#0891b2"
      style: line
      points:
        - [9, 0.0]
        - [16, 1.29]
        - [61, 19.02]
    - label: "F129, 0.2 arcsec (transient search)"
      color: "#16a34a"
      style: line
      points:
        - [2, -0.29]
        - [6, 0.29]
        - [36, 5.24]
        - [61, 9.3]
    - label: "F158, 0.2 arcsec (transient search)"
      color: "#d97706"
      style: line
      points:
        - [0, -0.34]
        - [4, 0.38]
        - [6, -0.33]
        - [9, 0.28]
        - [13, 1.41]
        - [28, 1.81]
        - [36, 3.57]
        - [61, 6.1]
        - [67, 6.71]
    - label: "F184, 0.2 arcsec (transient search)"
      color: "#b91c1c"
      style: line
      points:
        - [0, 0.55]
        - [2, 0.04]
        - [6, -0.18]
        - [9, -0.41]
        - [13, 1.01]
        - [28, 1.1]
        - [36, 3.36]
        - [61, 3.44]
    - label: "F087, 0.3 arcsec (this search)"
      color: "#1d4ed8"
      style: points
      points:
        - [13, 0.0]
        - [66, 25.7]
    - label: "F129, 0.3 arcsec (this search)"
      color: "#16a34a"
      style: points
      points:
        - [2, 0.0]
        - [6, 0.12]
        - [36, 2.47]
        - [61, 8.08]
evidence:
  - label: "Data"
    value: "the 100 objects above threshold of the entry's four fields and 8 of the added fields; 0.3-arcsec fluxes and 27-pixel stamps of every exposure; for pfac1084_9166 also the 186-exposure, five-filter photometry of the project's general transient search"
  - label: "Detector artefacts"
    value: "18 of 108 objects: one to three pixels carry >= 0.85 of the change on a date with a single detector position; 16 were already classed so; changed: hltds1062_37065, pfac1084_104260"
  - label: "pfac1084_9166, F087"
    value: "+1011, +992, +998 nJy at the three detector positions of 2026-12-06; the six exposures of 2026-10-14 span 3866 to 3922 nJy"
  - label: "pfac1084_9166, blackbody"
    value: "T = 19,000 K (15,100 to 23,900), L = 5.6e+43 erg/s at z_phot 0.69 (0.4 arcsec, empirical errors); 2 per cent calibration floor: T > 8,400 K"
  - label: "pfac1084_9166, Type Ia template"
    value: "chi-square 25.6 for 19 d.o.f. against 27.3 for 17 (blackbody); peak M_B = -19.25 with the amplitude free"
  - label: "Latent images"
    value: "108 objects, 5312 exposure-predecessor pairs read: 0 with another source brighter than AB 18 on the pixel"
  - label: "Added fields"
    value: "gap1089: 24,571 galaxies, 0.008 expected detections; total 192,789 -> 217,360 galaxies, 0.232 -> 0.240 expected"
reproduce:
  command: null
  files:
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/object_tests.csv
      label: "Every object: detector positions per date, pixel shares, footprint, latent test, verdict of the entry, change"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/pixel_frames.csv
      label: "Every difference frame in detector pixels: aperture sum, shares of the brightest pixels, resampling error, same-date null"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/detector_positions.csv
      label: "Distinct detector positions per object, date and filter, with the roll angle"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/latent_summary.csv
      label: "Latent-image test per object"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/star_shares.csv
      label: "How concentrated real stars are, per filter"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/NOTES_pixtest_2026-12-12.txt
      label: "Definition of the pixel test and every change to it, with times"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_exposures.csv
      label: "9166: every exposure, raw and calibrated flux, zero point, detector position"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_pixel_frames.csv
      label: "9166: difference frames"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_displaced_vs_roll.csv
      label: "9166: displaced-aperture changes against roll change"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_compare_photometry.csv
      label: "9166: this search beside the transient search, per date"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_difference_sed.csv
      label: "9166: gained light per filter and date"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_fits.csv
      label: "9166: blackbody and supernova-template fits"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_fits.txt
      label: "9166: the same as text"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_fit_residuals.csv
      label: "9166: residuals per date of the blackbody and Type Ia fits"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_within_roll.csv
      label: "9166: change between dates at the same roll"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/obj9166_spike_bound.csv
      label: "9166: diffraction-spike light from aligned Gaia stars, upper bound"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/added_fields_summary.csv
      label: "Added fields: counts, controls, efficiency"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/added_fields_objects.csv
      label: "Added fields: objects above threshold with verdicts"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/expected_all_fields.csv
      label: "Expected numbers, all fields and models"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/not_searched_fields.csv
      label: "Repeat-visit fields not searched, with the reason"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/23_pixtest.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/pixshare.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/23b_starshares.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/24_9166_sed.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/33_9166_spikes.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/34_9166_withinroll.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/25_latent.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/26_make_followup.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/28_pixfig.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/00b_fetch_cat.py
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/gate_lib.sh
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/run_new_field.sh
      label: "code"
    - path: findings/followups/roman-commissioning-tde-search-null/code/artefact-tests-and-9166/code/run_all.sh
      label: "code"
  data_inputs: "Roman WFI commissioning release, public bucket (L2 images by HTTP range, L4 catalogues); tables of the project's general transient search for pfac1084_9166; sncosmo templates (Hsiao, Nugent)"
---
## Findings
- **Two classifications of the entry changed (published as a correction to the entry on 2026-12-12; no candidate is gained or lost). The test behind it is described below.** *hltds1062_37065* (RA 58.72628, Dec -49.79227), listed in the entry as "off-nuclear transient (supernova candidate)", is a detector artefact: 0.98 of the F062 change (158 nJy in a 0.2-arcsec aperture, S/N 18) sits in one detector pixel, (741,3944) of detector 18, on 2026-10-11, the only detector position of that date; that pixel is high in each of the 2 exposures of the date (188, 121 nJy); the F129 exposures of the same date, which cover the same detector pixel, show 20 nJy there (S/N 2.2). *pfac1084_104260* (RA 264.24012, Dec +73.01675), listed in the entry as "compact object", is a detector artefact: 0.95 of the F129 change (286 nJy in a 0.2-arcsec aperture, S/N 31) sits in one detector pixel, (1280,2546) of detector 1, on 2026-11-06, the only detector position of that date; that pixel is high in each of the 3 exposures of the date (272, 273, 270 nJy).
  A star puts at most 0.49 (F062) and 0.39 (F129) of that sum into one pixel (99th percentile of 581 and 620 star stamps). A signal confined to one pixel cannot have passed through the telescope. The entry's counts become: off-centre transients (supernova candidates) 6 -> 5 and artefacts 4 -> 5 among the 61 galaxies; single-pixel events 17 -> 18 among the 39 compact objects. Neither object was a candidate or one of the closest objects described in the entry.
- **Test.** For each object above threshold (100 in the four fields of the entry and 8 in the added fields) and each selected pair of dates: the number of distinct detector positions per date and filter (same detector, within 1.5 pixels); the calibrated flux at every position; and the difference image in detector pixels, made in the frame of every position of each date by resampling the other date's exposures onto its pixel grid (the two dates never share a detector position in these fields). A frame is called pixel-concentrated when its 0.2-arcsec sum has S/N >= 5, the brightest pixel carries more than 1.25 times the most a star puts in one pixel, and the brightest three carry >= 0.85 of the sum; thresholds written before any stamp was looked at, later changes to the measurement dated in `NOTES_pixtest_2026-12-12.txt`. A fixed-pixel artefact is excluded by position only when both dates have two or more positions and every position of one date differs from every position of the other.
- **Outcome per object** (`object_tests.csv`, one row each; `pixel_frames.csv`, one row per frame):

| Field | Above threshold | Change seen at every position of both dates (two or more each) | One position on a date, footprint of a point source | One position on a date, not testable or undecided | Detector artefact |
| --- | --- | --- | --- | --- | --- |
| cosmos1049 | 19 | 19 | 0 | 0 | 0 |
| c1020 | 2 | 2 | 0 | 0 | 0 |
| hltds1062 | 24 | 1 | 5 | 7 | 11 |
| pfac1084 | 55 | 43 | 3 | 2 | 7 |
| gap1089 | 8 | 7 | 1 | 0 | 0 |

  Of the 18 artefacts, 16 were already classed as single-pixel events or artefacts in the entry; the same detector pixels recur under different objects and on different dates (for example detector 1 pixel (3314,618) under hltds1062_87477 on 2026-09-29 and under hltds1062_97227 on 2026-10-11), which is what a warm pixel does. hltds1062_65361, which the entry called a local calibration error, is a pixel event at the edge of detector 10 (pixel (853,19)): still an artefact, of a different kind. 5 objects that the entry classed as artefacts are not confirmed as such by this stricter test (cosmos1049_16831, hltds1062_21178, hltds1062_26797, hltds1062_76129, pfac1084_72969: more concentrated than a star but below the threshold, a noisy frame, or no clean reference frame); their class in the entry is kept. The "not testable or undecided" objects are bright unresolved sources, where resampling leaves residuals as large as the change, and frames below S/N 5; none of them carries a claim.
- **pfac1084_9166 (the open nuclear transient): not a detector artefact.** F087: 6 exposures at 2 positions on 2026-10-14 (calibrated 0.3-arcsec flux 3866 to 3922 nJy; position means 3892, 3893) and 3 exposures at 3 positions on 2026-12-06 (4884 to 4903; position means 4903, 4884, 4891). The brightening is present at every one of the three later positions at the same level (+1011, +992, +998 nJy against the earlier mean) and absent in every earlier exposure. Pixel frames: 5 frames of 5 positions, aperture sums 861 to 934 nJy, brightest pixel 0.24 to 0.62 of the sum, brightest three 0.58 to 0.79 (resampling error up to 0.33). F129 (2026-10-07 to 12-01): 8 frames of 6 positions, aperture sums 488 to 597 nJy, brightest pixel 0.23 to 0.52 of the sum, brightest three 0.61 to 1.05 (resampling error up to 0.30). In the single-exposure frames of the later dates up to 0.62 of the sum sits in one pixel and 0.95 in two; the null made by comparing the positions of one date with each other, where nothing changed, leaves a pixel of 0.10 to 0.33 of the sum, so that concentration is resampling residual of the galaxy's compact core, not signal.
- **9166, roll angle.** The apertures displaced by 0.6 arcsec along the detector axes change by 8 and 8 nJy between the two F129 dates taken at the same roll, and by -217 to 187 nJy (both signs) in the 6 comparisons where the roll differs by 24 to 57 degrees, while the nuclear change in those comparisons runs from 157 to 1000 nJy (`obj9166_displaced_vs_roll.csv`). The displaced-aperture residuals follow the roll, as detector-fixed apertures on a rotated galaxy must; the nuclear brightening does not.
- **9166, same roll, and diffraction spikes.** The rise does not need a roll change. Between 2026-10-10 and 2026-11-06, both at roll 236.4 to 236.6 degrees, the transient search's means rise by 286 nJy (+3.3 per cent) in F158 and 391 nJy (+3.8 per cent) in F184: 3.2 and 4.5 sigma with the date-to-date scatter of the baseline (0.41 per cent) as floor, 1.1 and 1.3 sigma with a 2 per cent floor, so this part of the evidence is suggestive rather than decisive. The 7 same-roll comparisons at roll 265 (2026-10-01 to 10-07) change by -76 to 62 nJy (`obj9166_within_roll.csv`). Diffraction spikes: 17 Gaia stars brighter than G 16 within 200 arcsec (G 13 within 600) were checked; at some roll 10 of them put a spike within 2 degrees of the object. Scaling the spike light measured on a G 8.19 star of the same field (median along the spikes, 0.2-arcsec aperture, F158) by brightness and distance gives at most 2.1 nJy at roll 178 and 1.7 nJy at roll 211, the rolls of the brightened dates, and 50 nJy at roll 236 (two G 8 stars at 565 arcsec; at that distance the spike is not detected and the noise level is used), against changes of 286 to 1000 nJy (`obj9166_spike_bound.csv`). Spike light at roll 236 is the same on every date at that roll, so it cancels in the same-roll comparison above, and in the comparisons with rolls 178 and 211 it would raise the baseline, not the late dates.
- **9166, a dependence the entry did not state.** The brightening is measured after the zero-point surface of each detector and exposure is divided out, and the later dates fall on detectors with zero points 0.943 (F087, 2026-12-06) and 0.955 (F129, 2026-12-01) against 1.013 and 0.998 to 1.014 earlier. In uncalibrated counts the change is +17.0 per cent in F087 (calibrated +25.7) and +3.4 per cent in F129 from 2026-10-03 to 12-01 (calibrated +8.1); the entry's sentence that every late exposure lies above every earlier one holds for the calibrated fluxes and, in F129, not for the raw ones (raw 6754 and 7009 nJy on 12-01 against up to 7020 earlier). The calibration is supported by the neighbours (local medians within 0.2 per cent in F129 and 0.8 per cent in F087, entry) and by the independent photometry below.
- **9166, independent photometry in five filters.** The general transient search of this project measured the object on 186 exposures with its own zero points (0.2 and 0.4 arcsec apertures; `obj9166_compare_photometry.csv`). The two photometries agree: F087 +25.7 per cent here (0.3 arcsec) between its +28.3 (0.2) and +22.6 (0.4); F129 on 12-01 +8.1 against +9.6 and +6.6; on 2026-11-06 this search gives +2.5 per cent against +5.5 and +3.1, a difference of the size of the zero-point uncertainty. Its series is flat through 2026-10-10 and rises afterwards in every filter: by 12-01 F106 +19.0, F158 +6.5, F184 +2.9 per cent (0.2 arcsec). It reports no step at the roll changes, no bright source on the pixel in the preceding exposures (183 of 186 checked), and a difference source within 0.014 to 0.050 arcsec of the host centroid.
- **9166, colour, temperature, luminosity.** Gained light on 2026-12-01 (F087: 12-06), corrected to total for a point source: F087 1303 +- 109, F106 1254 +- 119, F129 640 +- 267, F158 620 +- 94, F184 459 +- 123 nJy, with errors that include the date-to-date scatter of the baseline (0.59 per cent); with a 2 per cent calibration floor instead the errors are 205 to 420 nJy. Spectral index F_nu ~ nu^alpha: alpha = 1.24 (1.06 to 1.45), or 0.74 (0.28 to 1.25) with the 2 per cent floor. A blackbody of constant temperature whose luminosity rises as a power of time fits the 26 date-and-filter fluxes with chi-square 27.3 for 17 degrees of freedom: T = 19,000 K (15,100 to 23,900, 68 per cent; rest frame at the photometric redshift 0.69 +- 0.067) and L = 5.6e+43 erg/s on 2026-12-01 (2.3e+43 to 9.8e+43 including the redshift error) in the 0.4-arcsec aperture; 13,400 K (13,400 to 15,100) and 2.7e+43 erg/s in the 0.2-arcsec aperture. With the 2 per cent floor only a lower limit remains: T > 8,400 K at 95 per cent. Letting the temperature change between 2026-11-06 and 12-01 improves chi-square by 4.1 (0.4 arcsec, towards hotter) and 1.6 (0.2 arcsec, towards cooler) for two more parameters: no colour evolution is detected, and none at the size expected of a supernova is excluded.
- **9166, supernova templates.** The same fluxes, with a free host level per filter, a free amplitude and a free date: a normal Type Ia supernova (Hsiao template) at z = 0.69 gives chi-square 25.6 for 19 degrees of freedom (0.4 arcsec; 23.3 in the 0.2-arcsec aperture against 19.5 for the blackbody), with maximum light near MJD 61366 and a peak absolute B magnitude of -19.25 (-19.11 to -19.41 over the redshift error): the standard luminosity of a Type Ia supernova, although the amplitude was free. The other templates fit worse: SN Ib/c (Nugent) 60.6; broad-lined SN Ic (Nugent) 72.4; SN II-P (Nugent) 81.2; SN II-L (Nugent) 86.6; SN IIn (Nugent) 43.1. In the Type Ia fit the last F087 date is 13 days after the F087 maximum, so F087 should already be fading and the colour reddening; a tidal disruption event keeps its blue colour while it fades over months. One more epoch in F087 or F106 separates the two. The early part of the rise does not: at the 6 points of 2026-10-14 to 10-29 the squared residuals sum to 7.0 for the blackbody and 9.3 for the Type Ia template (1.2 and 1.0 with the 2 per cent floor).
- **9166, what this does to the three readings.** Detector artefact, latent image, roll and diffraction spikes are excluded as causes. (a) Supernova: a Type Ia at the photometric redshift fits as well as the blackbody and, with its amplitude left free, lands on the standard luminosity of its class, so it cannot be set aside; it requires a supernova within about 0.03 arcsec (0.2 kpc at 7.1 kpc per arcsec) of the nucleus. (b) Tidal disruption event: allowed; the blackbody temperature (13,400 to 19,000 K in the two apertures) and luminosity (2.7e+43 to 5.6e+43 erg/s) are at the cool, faint end of the optical events of Yao et al. 2023, and the rise, seen from 2026-10-14 to 12-07, has lasted at least 54 observed days (32 in the rest frame) without turning over. (c) Active nucleus: a flat ten days followed by a smooth two-month rise with a blue difference spectrum is not the usual pattern, but nothing excludes it; the entry found no active-nucleus indicator in the catalogues that reach this position. No reading is excluded and none is preferred by the data; the entry's wording (open nuclear transient, no claim) stands.
- **hltds1062_9197 (blue fading source 0.08 arcsec from a nucleus).** Detector positions per date: 2 and 2. The change is present at every position of both dates. F062: 4 frames of 4 positions, aperture sums 325 to 403 nJy, brightest pixel 0.34 to 0.50 of the sum, brightest three 0.72 to 0.81 (resampling error up to 0.16). F129: 2 frames, in all of which the resampling error exceeds half of the sum: shape not testable. Footprint D(0.2)/D(0.4) at the catalogue position = 0.82 against 0.88 for a point source. Centroid of the difference light 0.08 arcsec from the catalogue position. Verdict of the entry unchanged.
- **hltds1062_81109 (D1062_003 of the general transient search; off-nuclear transient in the entry).** Detector positions per date: 1 and 2. One date has a single detector position, so the position count alone excludes nothing; the shape test decides. F062: 3 frames of 3 positions, aperture sums 128 to 169 nJy, brightest pixel 0.26 to 0.35 of the sum, brightest three 0.66 to 0.75 (resampling error up to 0.13). F129: 3 frames of 3 positions, aperture sums 186 to 196 nJy, brightest pixel 0.28 to 0.41 of the sum, brightest three 0.66 to 0.73 (resampling error up to 0.09). Footprint D(0.2)/D(0.4) at the catalogue position = 0.64 against 0.88 for a point source, and it differs between the two filters by 0.09 against 0.07 for a point source, i.e. it grows with wavelength as the telescope's image does; the ratio is low because the source sits 0.13 arcsec from that position, and the pixel shares, measured about the centroid of the difference light, are the valid shape test here. Centroid of the difference light 0.13 arcsec from the catalogue position. Verdict of the entry unchanged.
- **hltds1062_23427 (D1062_004; red nuclear brightening in the entry).** Detector positions per date: 1 and 1. One date has a single detector position, so the position count alone excludes nothing; the shape test decides. F062: 2 frames of 2 positions, aperture sums 151 to 162 nJy, brightest pixel 0.21 to 0.25 of the sum, brightest three 0.61 to 0.68 (resampling error up to 0.10). F129: 2 frames of 2 positions, aperture sums 489 to 523 nJy, brightest pixel 0.25 to 0.32 of the sum, brightest three 0.70 to 0.79 (resampling error up to 0.16). Footprint D(0.2)/D(0.4) at the catalogue position = 0.55 against 0.82 for a point source, and it differs between the two filters by 0.07 against 0.07 for a point source, i.e. it grows with wavelength as the telescope's image does; by this ratio the difference light is broader than a point source although its core has the pixel shares of one, so part of the 0.4-arcsec change is spread like the galaxy. Centroid of the difference light 0.04 arcsec from the catalogue position. Verdict of the entry unchanged.
- **Latent images of saturated stars.** For every exposure of every object (both filters, all dates) the one and two exposures taken just before it on the same detector were looked up (any filter, any program) and the catalogue of that detector searched within 6 pixels of the object's pixel: 108 objects above threshold, 5312 exposure-predecessor pairs read, 244 without a predecessor within 12 hours, 0 failed. A source brighter than AB 18 that is not the object itself was on the pixel for 0 of them. Brightest source found on the pixel of an object fainter than AB 18: AB 18.2.
- **Fields added.** gap1089 (program 1089, F062+F129, 0.27 deg2). Same frozen rules, same chain. Galaxies with a nuclear measurement on two or more dates: gap1089 24,571; with the four fields of the entry 192,789 -> 217,360. Expected number of detections (baseline model of the entry): 0.008 in the added fields; total 0.232 -> 0.240. Galaxies above threshold in the added fields: 4 (controls: 0 scrambled, 0 same-night); none meets the three conditions. Per field:

| Field | Pairs of dates | Galaxies | Area (deg2) | 50% / 80% efficiency (AB) | Plateau | Above threshold (galaxies / compact) | Expected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gap1089 | 1 | 24,571 | 0.27 | 24.76 / 24.17 | 0.96 | 4 / 4 | 0.008 |

  - *gap1089_2323* (RA 55.53037, Dec -47.20264): change in a point-like core that was already there at the low state: variable nucleus (AGN), or a transient already on at the first date; the galaxy centre cannot be taken from the low state
  - *gap1089_25647* (RA 55.43849, Dec -47.55956): transient without an established host (no pre-event catalogue object within 0.5 arcsec)
  - *gap1089_39559* (RA 55.47941, Dec -47.22820): moving object (difference source at different places in the two filters)
  - *gap1089_42216* (RA 55.48240, Dec -47.22647): moving object (difference source at different places in the two filters)
- **Repeat-visit fields not searched, and why.** nep1042: qualifies (F062 40 visits on 11 dates (2026-10-24 to 2026-12-06); F146 49 visits on 14 dates (2026-10-01 to 2026-12-06)) but the frozen rules fail their controls there, so it gives no result: rows passing all cuts 220 real against 211 with scrambled dates (22 same-night); objects in tier 2 44 real against 54 scrambled (galaxies 11 against 7); tier 1 6 real against 0 scrambled and 0 same-night. The rules were not changed after seeing this (most scrambled rows are bright compact sources in F062 dates 2026-10-27 to 11-11). std1009: qualifies (F087 35 visits on 3 dates (2026-10-15 to 2026-10-31); F158 35 visits on 3 dates (2026-10-15 to 2026-10-31)) but the search was not attempted: it had the lowest priority in this follow-up (shallow, three dates), and the shared machine was at its load ceiling when the other fields finished; only the start of a catalogue fetch exists. k1043: qualifies on paper (F062 53 visits on 18 dates (2026-09-20 to 2026-12-06); F087 39 visits on 17 dates (2026-09-20 to 2026-12-06); all eight filters present) but lies at Galactic latitude +12.0 deg in the crowded Kepler field, where the galaxy sample is small and blended with stars; 73 GB of catalogues; not attempted. p1028hi: does not qualify: F129 72 visits on 2 dates (2026-10-20 to 2026-10-21); F146 3 visits on 1 date (2026-12-04); one filter on two consecutive nights and a second filter on one later date: neither two filters on a common pair of dates nor a long series. kepler1087: does not qualify: one filter only (F146 265 visits on 4 dates (2026-10-09 to 2026-11-03)) spread over 12 deg of sky, so few positions repeat. grism1013: does not qualify: F158 6 visits on 3 dates (2026-11-01 to 2026-12-01) at pointings spread over 21.6 x 11.7 deg; no position has two dates in an imaging filter.

## Not checked, or failed
- The shape test needs one date resampled onto the other's pixel grid. For bright unresolved objects the residual of that step is as large as the change; for those the test decides nothing (`object_tests.csv`, column pixel_test).
- The limit for a real point source comes from star stamps of F062, F129 and F146 only (the fields whose full stamp sets were on disk); for F087 and F158 the PSF model alone is used, which understates how concentrated stars are in the filters where both exist.
- Latent-image test: the order of exposures comes from the public file index and the visit start times of the project's census; a predecessor in a visit that the census does not list is not seen. The catalogues give the brightness on the pixel, not whether the star saturated.
- 9166: the redshift is photometric; no spectrum, no X-ray coverage, no host extinction applied. The supernova templates are the ones shipped with sncosmo (Hsiao; Nugent), with top-hat approximations of the Roman bands. The five-filter fluxes are the transient search's measurement, not repeated here outside F087 and F129.
