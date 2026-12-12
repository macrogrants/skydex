## Findings
The parent entry is a transient candidate at RA 58.66332, Dec -49.38262 (called T03 below). Three things were done on 2026-12-11, all with public data: the Roman prism exposures at the position were reduced and examined; the photometry was measured again with separate code and every supernova class was fitted to it; and the parent entry's statement about the RAPID pipeline's reports in this field was checked and found wrong. Nothing here confirms or classifies the candidate.

- **Prism: no spectrum of the candidate, no redshift for the neighbouring galaxy.** Twelve exposures cover the position (six before the event, six on the detection night). The candidate is too faint for them and its trace is blended with the galaxy's. The galaxy shows continuum only: no emission line and no break.
- **Class: still unknown.** Type Ia, Type II and stripped-envelope supernovae all fit the six-filter photometry, with or without the galaxy's photometric redshift. Type IIn and the superluminous stand-in are excluded or disfavoured. A simulation with the same sampling shows that these rules cannot separate Type Ia from core-collapse events with one detection date.
- **Correction: RAPID reported eight transients in this field, not three.** All eight brightened between the two Roman dates in our forced photometry. The candidate is not among them.

## What was done
- **Prism.** Program 1062 took 12 prism exposures of 303 s whose detector footprint contains the position, in four visits of three. They are public only as Level-1 raw ramps at MAST; there is no Level-2 image and no extracted spectrum. The 2026-09-29 exposures are missing from the MAST observation table and were found by product name. Each ramp was reduced to a count-rate image (reference-pixel correction, jump repair, straight-line fit). The three exposures of a visit were median-combined, the reference dark rate was subtracted, the F158 imaging flat was applied and static bad pixels were masked. The trace was registered on field stars of each visit. The wavelength scale is the reference sensitivity grid (0.75 to 1.80 micron) anchored on the red cut-off. Fluxes use the reference prism sensitivity, scaled per visit so that isolated stars reproduce their catalogue fluxes. Errors come from the same extraction at 300 blank positions per visit.
- **Photometry.** Forced photometry in a 0.2 arcsec aperture on the same exposures as the parent entry, with separate code: 4 detector-exposures per date and filter, aperture correction from stars on the same detector-exposure, noise from sky apertures. The same measurement was made at 11 other positions on a ring of radius 1.31 arcsec around the neighbouring galaxy.
- **Class fits.** Twelve points were fitted (six filters on each of two dates). Models: SALT3-NIR for Type Ia; 7 Type II, 3 Type IIn and 10 stripped-envelope spectral templates with free host dust; a blackbody with a rise and a decline as a stand-in for superluminous supernovae. Each class has a peak-luminosity range. The rules were written to a dated file before the fits. A class is excluded at a chi-square difference of 11.8 or more from the best class together with p below 0.01, and disfavoured at 6.2 or more.
- **RAPID objects.** The Transient Name Server list was read through the public copy held by the Fink broker (control object AT 2026amvp returned at 0.03 arcsec). The eight RAPID positions in this field were measured on both dates with the same forced-photometry code, and the nearest extended source was taken from the Roman catalogues.
- **Other checks.** Rubin alert objects within 5 arcsec were queried through the ALeRCE broker on 2026-12-11 at 23:32 UT; a control position returned its alert object. The field was searched again at catalogue level with cuts frozen on 2026-12-11 at 20:43 UT; six dated amendments to those cuts were made afterwards, four of them after this field's survivors had been seen, and the counts below are after all of them (the attached cuts file records each with its reason). The candidate passes both before and after the amendments.

## Measured

### Prism exposures

| Visit | Start (UT) | Detector | Exposures | Pixel of the position without the prism |
|---|---|---|---|---|
| before | 2026-09-29 03:56 | WFI01 | 3 x 303 s | (996, 2449) |
| before | 2026-09-29 06:54 | WFI01 | 3 x 303 s | (572, 2373) |
| detection night | 2026-10-11 18:37 | WFI01 | 3 x 303 s | (105, 2330) |
| detection night | 2026-10-11 22:01 | WFI10 | 3 x 303 s | (4062, 2329) |

- Trace registration on field stars: 0.1 to 0.2 px across the dispersion, 0.4 to 0.5 px for the red cut-off.
- Flux control after scaling, prism over catalogue for 22 to 39 isolated compact sources per visit: 1.05 to 1.10 (F087), 0.99 to 1.02 (F106), 1.02 to 1.06 (F129), 0.97 (F158).
- The blank-sky scatter of a band average is about twice the white-noise expectation.

### The candidate in the prism data
- The neighbouring galaxy lies 1.31 arcsec away, almost exactly along the dispersion direction. The two traces are 0.5, 0.4, 1.5 and 2.5 px apart across the dispersion in the four visits (the stellar profile has sigma 1.4 px) and 12 px apart along it. The galaxy is 3 times brighter in F087 and 21 times brighter in F158 (Kron fluxes 0.58 to 3.10 micro-Jy against 0.15 to 0.19 micro-Jy for the candidate).
- Noise in the six exposures of 2026-10-11, 1 sigma per resolution element of 2 px: 0.54 micro-Jy at 0.9 micron and 0.32 to 0.36 micro-Jy from 1.1 to 1.7 micron. A source of 0.19 micro-Jy would have a signal-to-noise of 0.4 to 0.6 per resolution element. Over a whole filter band the candidate would reach 0.7 (F087), 1.2 (F106), 1.3 (F129) and 1.0 (F158) if it were isolated.
- Difference of the blended spectrum between the two dates. The error is the scatter of the same difference for non-variable field galaxies (111 on WFI01, 19 on WFI10):

| Band | 2026-10-11 minus 2026-09-29 (micro-Jy) | 1 sigma from field galaxies | Candidate from imaging | Expected signal-to-noise |
|---|---|---|---|---|
| F087 | +0.05 | 0.47 | 0.17 | 0.4 |
| F106 | -0.01 | 0.45 | 0.19 | 0.4 |
| F129 | -0.01 | 0.42 | 0.18 | 0.4 |
| F158 | +0.15 | 0.30 | 0.15 | 0.5 |

### The neighbouring galaxy in the prism data
- Continuum is detected in all four visits at the predicted trace position. In the four visits combined (3636 s) the median signal-to-noise is 9.7 per resolution element. In bins of 6 samples it is 3.0 from 0.8 to 1.0 micron, 11.2 from 1.0 to 1.4 micron and 15.8 from 1.4 to 1.78 micron.
- Band averages in micro-Jy (errors are blank-sky scatter per visit):

| Visit | F087 | F106 | F129 | F158 |
|---|---|---|---|---|
| 2026-09-29 03:56 UT WFI01 | 0.66 ± 0.33 | 2.04 ± 0.27 | 2.88 ± 0.24 | 3.52 ± 0.27 |
| 2026-09-29 06:54 UT WFI01 | 1.06 ± 0.39 | 1.81 ± 0.27 | 2.51 ± 0.24 | 3.25 ± 0.21 |
| 2026-10-11 18:37 UT WFI01 | 0.98 ± 0.36 | 2.01 ± 0.29 | 2.94 ± 0.24 | 3.73 ± 0.23 |
| 2026-10-11 22:01 UT WFI10 | 1.24 ± 0.43 | 1.97 ± 0.29 | 2.88 ± 0.26 | 3.64 ± 0.26 |
| Imaging catalogue (Kron) | 0.58 | 1.46 | 2.17 | 3.10 |

- The mean of the four visits is above the imaging Kron flux by 14 percent in F158, 29 percent in F129, 34 percent in F106 and 70 percent in F087 (where the error of one visit is a third of the value). The fixed extraction profile (sigma 2.0 px) overestimates a compact source by up to 16 percent, and the candidate adds about 0.09 micro-Jy to the four-visit mean.
- Line search with a matched filter for an unresolved line: the highest peak is 2.5 sigma at 1358 nm. 80 percent of the 300 blank-sky pseudo-spectra have a higher maximum, and so do 76 percent of 113 field galaxies of similar brightness.
- 5 sigma limits on an unresolved line, in units of 1e-17 erg/s/cm2: 6.6 at 850 nm, 5.1 at 1000 nm, 4.5 at 1150 nm, 4.3 at 1300 nm, 3.6 at 1450 nm, 3.1 at 1600 nm, 3.5 at 1750 nm.
- At the published redshift candidates (photometric 1.08; Euclid grism 1.253, 1.321, 1.816) the statistic at the expected place of H-alpha, [O III], H-beta and [O II] is between -2.2 and +1.4 sigma, and nothing exceeds 2.5 sigma within 9 samples of an expected place.
- Continuum shape from 0.79 to 1.30 micron: a straight line gives chi-square 15.5 for 27 degrees of freedom; a two-level step gives 36.1.

### Photometry of the candidate, measured again

| Filter | AB on 2026-10-11, this work | AB, parent entry | Difference (mag) | Flux on 2026-09-29 (nJy) | 3 sigma limit on 2026-09-29 |
|---|---|---|---|---|---|
| F062 | 26.80 ± 0.10 | 26.72 ± 0.11 | +0.08 | 14.6 ± 5.9 | 28.28 |
| F087 | 25.85 ± 0.05 | 25.83 ± 0.05 | +0.02 | 9.9 ± 7.2 | 28.07 |
| F106 | 25.70 ± 0.05 | 25.70 ± 0.04 | 0.00 | 10.7 ± 8.2 | 27.93 |
| F129 | 25.72 ± 0.05 | 25.76 ± 0.05 | -0.04 | 14.5 ± 8.5 | 27.88 |
| F158 | 25.93 ± 0.06 | 25.97 ± 0.10 | -0.04 | 13.2 ± 9.1 | 27.81 |
| F184 | 26.13 ± 0.11 | 26.12 ± 0.14 | +0.01 | 18.9 ± 11.8 | 27.53 |

- The two measurements use the same exposures and the same kind of aperture. The agreement checks the arithmetic and the calibration path, not the data.
- The four exposures of each filter agree with each other on both dates (chi-square 0.4 to 5.5 for 3 degrees of freedom).
- On 2026-09-29 the six filters combine to 13.0 ± 3.2 nJy at the position (formally 4.0 sigma). The 11 ring positions give a mean of -0.8 nJy with a scatter of 6.7 nJy, about twice the formal error; one of them reaches 15.0 nJy. Against that scatter the value at the position is 2.1 sigma.
- No source is catalogued at the position in any exposure of 2026-09-29.
- A hot pixel that the data-quality array marks without the do-not-use bit corrupted one ring position. Masking such pixels changes the candidate's fluxes by less than 0.5 nJy.
- Low-response pixels. In the first visit of 2026-10-11 (WFI01) the position falls on a patch of about 110 pixels with flat-field values down to 0.2 (x 97 to 108, y 2319 to 2342). The second visit (WFI10) is on clean pixels. In the parent entry's per-detector table, WFI01 minus WFI10 is within 0.6 sigma in F062, F087, F106 and F129, +1.8 sigma in F158 and -2.4 sigma in F184 (chi-square 9.5 for the six comparisons).

### Neighbouring galaxy and catalogue checks
- The nearest galaxy has half-light radius 0.17 arcsec and semi-major axis 0.20 arcsec. The offset divided by the semi-major axis is 6.5. The rule used for every object in this work adopts a host below 4.
- Redshift of that galaxy: no spectroscopic value in NED, SIMBAD or DESI DR1 (6 arcsec). Photometric: Euclid deep 1.08 (0.98 to 1.21), Euclid wide 1.20 (1.05 to 1.34), Euclid Q1 0.80 (0.63 to 0.99), Legacy Surveys DR10 0.99 (0.76 to 2.17), DR9 1.12 (0.90 to 1.28). The Euclid grism candidates 1.253, 1.321 and 1.816 carry catalogue probabilities 0.33, 0.57 and 0.32 and differ between releases.
- Transient Name Server, through the Fink mirror: no entry within 30 arcsec of the position.
- Rubin alerts (ALeRCE, 5 arcsec, 2026-12-11 23:32 UT): no alert object at the position.
- DECam entries of 2013-2014. The three single-exposure NOIRLab Source Catalog DR2 entries within 6 arcsec (g and r on 2014-01-23, z on 2013-12-13) all come from CCD S28. The compact feature sits at the same CCD pixel (x 1197 to 1198, y 3205 to 3206) in all three exposures, while its sky position differs by up to 6 arcsec. The other CCD that covered the position on the same nights (N8) shows nothing.

### The eight RAPID transients in this field
All eight have discovery date 2026-10-11 in the Transient Name Server copy. F129 magnitudes are our forced photometry; the change is the six-filter mean in units of its error.

| Object | RA | Dec | From T03 (arcsec) | F129 AB 2026-09-29 | F129 AB 2026-10-11 | Change (sigma) | On a galaxy | Nearest extended source (arcsec) |
|---|---|---|---|---|---|---|---|---|
| AT 2026amqv | 58.505440 | -49.397472 | 374 | 25.15 | 23.81 | 153 | no | 3.80 |
| AT 2026amqt | 58.466097 | -49.586295 | 866 | 22.29 | 21.90 | 306 | yes | 0.39 |
| AT 2026amrc | 58.877769 | -49.674761 | 1165 | 25.43 | 24.51 | 40 | yes | 0.92 |
| AT 2026amrb | 58.162004 | -49.476677 | 1222 | 24.54 | 24.10 | 61 | yes | 0.55 |
| AT 2026amqz | 58.119067 | -49.302976 | 1308 | 26.09 | 24.85 | 72 | yes | 0.58 |
| AT 2026amra | 58.454068 | -49.029855 | 1362 | 23.53 | 23.27 | 56 | yes | 0.05 |
| AT 2026amqw | 59.293321 | -49.434292 | 1487 | 24.12 | 23.92 | 24 | yes | 0.51 |
| AT 2026amqx | 59.059530 | -48.987786 | 1700 | 25.39 | 24.78 | 22 | yes | 0.44 |

- Each of the eight brightened by more than 5 sigma in 6 of 6 filters.
- Seven lie on a resolved galaxy. AT 2026amqv does not: an unresolved source was already at its position on 2026-09-29, and the nearest resolved galaxy is 3.80 arcsec away.
- The magnitudes are total aperture fluxes at the reported positions and include galaxy light. They are not magnitudes of the transients.
- RAPID has three further objects in the same copy (AT 2026amqr, amqu, amqy). They are in a different field, at RA 294.5 to 294.9, Dec +46.2 to +46.4.

### Catalogue-level search of the field with frozen cuts
- The candidate is recovered: appear channel, tier 1, in F087, F106, F129 and F158.
- Twelve known transients change between the two dates in this field. The search recovers four: the candidate, AT 2026ahmo, AT 2026amqv, and a brightening source at RA 58.92129, Dec -49.44007 reported by others (H-B in the attached table).
- It misses eight: seven RAPID objects and AT 2026akho. All eight sit on or beside a resolved galaxy. Seven have no usable catalogue row of their own on the two dates, so the search never tests them; the eighth, AT 2026amra, coincides with a galaxy nucleus whose catalogue row brightened (F062 by 0.92 mag, 19.9 sigma) but fails the search's row-quality cuts. AT 2026akho brightened by 19 to 25 percent in four filters in forced photometry.

## Inferred
- **No spectrum of the candidate can be extracted from these exposures.** At 0.4 to 0.6 per resolution element the data would be too shallow even without the galaxy, and the two traces cannot be separated. The date difference is consistent with zero and with the imaging flux alike. Broad supernova features cannot be tested.
- **The prism gives no redshift for the galaxy.** It neither confirms nor excludes any of the four published candidates. The red slope agrees with the imaging colours and adds no redshift information.
- **The flux at the position 12 days before detection is not a detection**, and the ring mean near zero shows no galaxy wing under the aperture.
- **The galaxy is the nearest one, not a secure host** under the rule applied here. The parent entry calls the association likely; chance alignment stays open.
- **Class fits** (verdict, chi-square over degrees of freedom, difference from the best class). The difference includes the penalty from the redshift prior, so it is not always the difference of the chi-square values shown.

| Class | Galaxy photo-z 1.08 (0.98 to 1.21) as a prior | Redshift free (0.1 to 2.5) |
|---|---|---|
| Ia | allowed, 5.7/7 | allowed, 4.8/7 |
| II | allowed, 7.0/8, +1.3 | allowed, 5.0/8, +0.3 |
| IIn | excluded, 23.0/8, +23.0 | disfavoured, 17.2/8, +12.4 |
| Stripped-envelope | allowed, 9.2/8, +3.5 | allowed, 5.2/8, +0.5 |
| Superluminous stand-in | excluded, 18.0/6, +12.3 | disfavoured, 14.7/6, +9.9 |

- The Type Ia fit with the prior has z 1.17, x1 -1.60, c -0.06 and peak M_B -19.4, inside the normal range. This is compatibility, not a classification. The model is not usable above z = 1.30 with these filters.
- The Type IIn exclusion comes from the non-detection 12 days earlier: with the detection date alone Type IIn is allowed. It fails if the event is beyond z of about 1.3. It rests on three templates.
- The superluminous stand-in already fails on the colours of the detection date. It is a blackbody model, not observed superluminous spectra.
- At the fixed grism candidate z = 1.253 only Type Ia is allowed (Type II and stripped-envelope are disfavoured by 13.5 and 15.5). That redshift has a catalogue probability of 0.33 and belongs to a galaxy that is not a secure host, so this is a conditional statement.
- How little the fits constrain, from 16 simulated objects with the candidate's sampling, noise and redshift prior (4 per class, from templates outside the fit library): the true class was never excluded. A simulated Type Ia always left another class allowed (stripped-envelope 4 of 4, Type II 3 of 4). Simulated core-collapse events left Type Ia allowed in 5 of 12 cases with the prior and 8 of 12 with free redshift. Simulated Type IIn had Type Ia disfavoured or excluded in 4 of 4. Four objects per class is a small sample.
- Label under the fixed rules: unclassified, confidence none. A non-supernova origin is not ruled out by one detection date.
- **The DECam entries of 2013-2014 are a fixed feature of one CCD, not sources on the sky.** This replaces the guess in the parent entry's correction note.
- **The eight RAPID objects are real brightenings in the Roman images.** The catalogue-level search is largely blind to transients on resolved galaxies, most of which get no catalogue row of their own, which is why it finds 4 of 12.

## What this changes in the parent entry
- "The RAPID pipeline reported three other transients from the same Roman visit to the Transient Name Server (the nearest, AT 2026amqv, is 374 arcsec away)" is wrong in its count. RAPID reported eight transients in this field with discovery date 2026-10-11: AT 2026amqt, amqv, amqw, amqx, amqz, amra, amrb and amrc, at 374 to 1700 arcsec from the candidate. The nearest is still AT 2026amqv at 374 arcsec, and the candidate is still not among them.
- "Six Roman prism exposures cover the position on the detection night. They have not been examined" is now answered, and so is the open question about them. There are also six from 12 days earlier. They give no spectrum of the candidate and no redshift for the galaxy.
- "Class: unknown. No light curve, no spectrum examined" stays unknown. Type Ia, Type II and stripped-envelope are allowed.
- The parent entry says its first search missed AT 2026ahmo in this field. The search with frozen cuts recovers it, but still misses 8 of 12 known transients.
- The photometry, the position and the limits of the parent entry are unchanged. The limits on 2026-09-29 measured here are within 0.2 mag of the published ones.

## Not done
- The wavelength zero point is not verified against any line. The water band of red stars has its minimum at 1415 to 1475 nm in the four visits against about 1400 nm expected, so an error of up to about 50 nm near 1.4 micron is possible. The line table allows for it.
- No prism flat and no linearity correction were applied. The flux scale is tied to field stars of each visit.
- No joint model of the two overlapping traces was attempted.
- The simulations are limited: 16 objects with the candidate's sampling. A second set with general sampling was stopped early and is indicative only; a third set was not run.
- VizieR and the NOIRLab Astro Data Lab were down on 2026-12-11, so the search for a spectroscopic redshift is incomplete.
- The Transient Name Server was read only through the Fink mirror, not directly.
- Tidal disruption events, kilonovae, active nuclei, novae and foreground variable stars were not tested.
- The hosts and classes of the eight RAPID objects were not studied here.
- Two faults in the fitting code were found and fixed during this work, each recorded as a dated amendment before the candidate was fitted again: an optimiser shortcut that missed good Type Ia fits, and templates that carried constant flux before explosion. The earlier runs are kept aside and not used.
- The steps were run one by one; the sequence was not re-executed end to end.

## Files
The plot attached to this follow-up is the four-visit prism spectrum of the neighbouring galaxy, as in `spec_host_prism_spectrum.csv`. Figures are under `findings/followups/roman-j035439-492257-transient/assets/prism-null-and-classification/`: `spec_prism_spectrum.webp`, `spec_prism_2d.webp`, `spec_prism_controls.webp`, `spec_prism_linesearch.webp`, `cls_fit.webp`, `cls_chi2_vs_z.webp`. Tables and scripts are under `findings/followups/roman-j035439-492257-transient/code/prism-null-and-classification/`; `spec_run_all.sh` and `cls_run.sh` list the commands in order.
