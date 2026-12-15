---
id: jwst-nircam-goods-s-37617
name: "One JWST detector pixel, two GOODS-S sky positions"
short_description: "One pixel links two apparent high-redshift sources in a JWST catalog"
claim: "Two DAWN v7.2 F277W peaks map to one known NIRCam pixel on different pointings. Applying the 37611 flux difference to just the 37617 F277W measurement moves its photometric fit from z = 17.16 to 5.79. A real source persists at 37617."
claim_type: audit
kind: "JWST NIRCam galaxy photometry and detector artifact"
moving: false
discoverer: "Luke Heitman (@lheitman0)"
discovered_date: "2026-12-15"
viewer: figure
images:
  cutout: findings/assets/jwst-nircam-goods-s-37617/cutout.webp
  cutout_label: "DJA GOODS-S v7.2 F277W at 37617, before remeasurement"
  fov_arcsec: 1.8
  figure: findings/assets/jwst-nircam-goods-s-37617/pair.webp
  figure_caption: "Top: 37611. Bottom: 37617. From left: DAWN F277W, remeasured F277W, then two JADES 1180 module-B F335M visit groups (medium23 and medium-obs223). The two right panels use a different filter, not a flux subtraction. Each stamp is 0.90 arcsec wide, north up, east left. Fixed crosshairs; common stretch and 0.03 arcsec Gaussian smoothing for display only. Credit: NASA/ESA/CSA JWST, PANORAMIC, DJA and JADES; analysis by Luke Heitman with AI assistance."
coords: {ra_deg: 53.09923244914819, dec_deg: -27.803233253003377, epoch_mjd: 60231.226460833335}
identifiers:
  - "DJA gds-grizli-v7.2-fix 37617"
  - "JADES GOODS-S DR5 320129"
  - "DJA gds-grizli-v7.2-fix 37611 (comparison position)"
summary_rows:
  - {label: "Detector", value: "NRCALONG (1669, 809)", dim: "FITS, one-based"}
  - {label: "Pointing change", value: "1.049 arcsec", dim: "1,095 s apart"}
  - {label: "F277W decrease", value: "28.51 / 28.28 nJy", dim: "37611 / 37617"}
  - {label: "37617 fit", value: "17.16 to 5.79", dim: "one band changed"}
  - {label: "Other visits", value: "5.94 / 5.94", dim: "photometric, not a spectrum"}
viewer_data: {}
reproduce:
  command: >-
    git clone https://github.com/lheitman0/jwst-pixel-audit.git && cd jwst-pixel-audit && git checkout 89d27053e7641d31ccf2c11aef1efe6871bcc47b && python3.14 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt && .venv/bin/python optics/check.py && .venv/bin/python audit.py
  repo: https://github.com/lheitman0/jwst-pixel-audit/tree/89d27053e7641d31ccf2c11aef1efe6871bcc47b
  files:
    - {path: findings/code/jwst-nircam-goods-s-37617/audit.json, label: "Measured positions, model tests and JADES catalog match"}
    - {path: findings/code/jwst-nircam-goods-s-37617/raw.csv, label: "Raw detector rates and sky projections"}
    - {path: findings/code/jwst-nircam-goods-s-37617/sweep.csv, label: "F277W subtraction versus fit preference"}
    - {path: findings/code/jwst-nircam-goods-s-37617/visits.csv, label: "Two nine-filter measurements of 37617"}
    - {path: findings/code/jwst-nircam-goods-s-37617/pairs.csv, label: "Selected same-address pairs, F277W differences in nJy"}
  data_inputs: "Public MAST uncal/cal files and darks; CRDS masks 0063 and 0076; Grizli 1f14ac1; DAWN v7.2 GOODS-S images, alignments, catalog and archived EAZY grid; JADES DR5 PID 1180 submosaics and photometry. Inputs, digests and cutout ranges in the pinned repository."
credit:
  observed_by: "NASA/ESA/CSA JWST; PANORAMIC 2514 (C. Williams), 6541 (E. Egami), JADES 1180 (D. Eisenstein), calibration 1453 (M. Boyer) and 4442 (A. Canipe)."
  measured_by: "DJA and JADES teams for released products; Luke Heitman with AI assistance for remeasurement, forward modeling and fit tests."
  found_by: "Luke Heitman (@lheitman0), with AI-assisted search, code, review and writing. The source and detector defect were known."
data:
  survey: "JWST NIRCam GOODS-S: PANORAMIC, DAWN JWST Archive and JADES"
  release: "DJA gds-grizli-v7.2-fix; JADES DR5 v5.0; public MAST and CRDS products"
  usage_rules: "Public data with attribution. DJA: https://dawn-cph.github.io/dja/about/summary/ ; JADES: https://doi.org/10.17909/8tdj-8n28 . Crops, display processing and annotations are ours."
known_check:
  date: "2026-12-15"
  sources:
    - "DAWN gds-grizli-v7.2 and Grizli 1f14ac1 NRCALONG mask; CRDS 0063/0076"
    - "JADES DR5 GOODS-S 320129, DR4 NIRSpec targets, FRESCO H-alpha sample, Genin et al. GOODS-S Sersic table row 126300"
    - "SIMBAD Harvard TAP 1.5 arcsec about the midpoint, with M87 positive control; NED unavailable"
    - "Skydex findings and pull requests, Grizli issues 200/233, EPOCHS-DR2 I and searches by pair, coordinates and detector address"
  result: "Known source, detector address and class of failure. No earlier account located of this pair and the cross-position one-band test. Not a priority guarantee. The nearby Skydex finding is JADES-GS-35950, a different object 37.6 arcsec away. SIMBAD returned no row in the small cone; the deeper JADES catalog contains the source. NED was unavailable."
reported_to: "not yet"
---

## Evidence

The two bright spots in the first column look alike. When the telescope moved, the same detector pixel fell first on **37617**, then on **37611**. The two peaks fade when that pixel is excluded. But in two other visits a source remains at 37617. This is a test of an automated catalog result, not a claim that a published, vetted galaxy has disappeared.

## Measured

On 2023-10-14 at 05:26:06 and 05:44:21 UTC, the [PANORAMIC](https://panoramic-jwst.github.io/) F277W exposures `jw02514236001_04201_00001` and `jw02514236001_06201_00001` put the respective sky positions within 0.14 and 0.05 native pixel of the same NRCALONG address. At the other pointing each was more than 16 pixels away. The comparison position is (53.0989031721, −27.8032388837) degrees, 1.04874 arcsec from 37617.

In the uncalibrated reads the excess follows the detector, not the sky. It persists in all 49 adjacent read intervals of seven exposures, and in dark frames taken before and after the observation. The pixel's raw rate and the two alignments predict the shapes of the two F277W spikes without fitting their positions or brightness. On 9 × 9 patches the detector model gives R² of 0.980 and 0.989 versus 0.872 and 0.898 for a variable ideal point source. Shift the detector prediction one native pixel in any direction and even refitting its amplitude and background gives R² below 0.05. These are descriptive fits, not confidence levels.

| DAWN row | Released photo-z | F277W released | F277W remeasured | Difference |
| --- | ---: | ---: | ---: | ---: |
| 37611 | 16.89 | 31.16 | 2.65 ± 3.11 | 28.51 |
| 37617 | 17.16 | 41.34 | 13.06 ± 2.10 | 28.28 |

Fluxes are nJy in fixed 0.50 arcsec diameter apertures. Differences use unrounded values. The remeasurement combines currently calibrated exposures, excluding unusable samples. Errors are local offset-aperture scatter, not uncertainties on the differences. In 53 selected pairs the median absolute difference between decreases is 2.73 nJy at the same address versus 14.89 nJy when crossed between addresses. This comparison was made after selection.

**Change one input.** Subtract the **37611** difference from 37617 in F277W, using 37617's original aperture-to-fit conversion. Keep the other 16 fluxes and statistical errors fixed; recompute the 5% positive-flux term. On the released template grid, best χ² above z = 14 minus best χ² at or below 14 goes from −10.81 to +9.66. The preference changes sign after subtracting 16.58 nJy. The fitted redshift moves from 17.16 to 5.79. Using 37617's own difference instead gives 5.79 as well.

**Check on different observations.** In two separate [JADES DR5](https://doi.org/10.17909/8tdj-8n28) visit groups, 37617 measures 6.58 ± 1.11 and 5.61 ± 0.91 nJy in F115W, and 21.43 ± 1.07 and 21.46 ± 1.33 nJy in F335M. These use 0.25 arcsec diameter apertures, not the table's aperture. At 37611, F335M is −1.09 ± 1.27 and −1.07 ± 1.36 nJy. The separate nine-filter fits for 37617 give 5.943 and 5.940. JADES 320129 is 0.0144 arcsec away; its catalog estimates are 5.99 and 5.98, with no catalog spectroscopic redshift. That catalog can share these images.

## Inferred

One recurrent detector excess likely dominates both original F277W peaks. The real light at 37617 includes wavelengths that would be below the Lyman limit at z ≈ 17. A single galaxy at that redshift is a poor explanation. The detector association and sensitivity of the fit are the finding, **not** a new redshift measurement. For 37611 there is no secure persistent counterpart at the original brightness and no defensible distance from this test.

## Confidence

Strong for the F277W association and the numerical fit change. Two fresh AI-assisted reviews separately challenged the detector and spectral explanations; neither is external expert validation. The optical alternative is an ideal diffraction model, not a measured JWST point-spread function. The spectral review identified a competing Hα interpretation near z ≈ 4 for what could be [O III] near z ≈ 6. Dropping all three long-wave broadband points from the original fit gives a weakly constrained 1.34, not a precise recovery. The withheld visits, not that omission, support the lower-redshift interpretation.

## Left out

The [Grizli mask at the mosaic's source revision](https://github.com/gbrammer/grizli/tree/1f14ac1a9c1702400f42ea5555c7dad277d31437/grizli/data) already includes this pixel. CRDS 0063 gives 0 and 0076 gives 16795649, including HOT and DO_NOT_USE. The older mosaic and today's masked products differ in more than one processing step. Frame weights are proxies for unknown historical local weights. No particular code path, ignored flag or exact contaminating flux is established. F356W is adjacent, not another exact pixel hit. The fixed comparison sample cannot estimate a survey-wide rate.

[Genin et al.](https://doi.org/10.1051/0004-6361/202555504) already have a generic Sérsic-fit warning for 37611 in the [matched release](https://dawn-cph.github.io/dja/blog/2024/08/16/morphological-data); that is not a pixel diagnosis. Their GOODS-S morphology record 126300 lies 0.012 arcsec from 37617. Neither position is within 0.3 arcsec of a member of the [2,081-object JADES DR5 z > 8 sample](https://doi.org/10.5281/zenodo.18306484).

[Austin et al.](https://arxiv.org/html/2609.24987v1#S3.SS1.p4) describe dithered hot pixels mimicking extreme dropouts in other fields. [Johnson et al.](https://arxiv.org/html/2601.15954#S3.SS2.SSS4) already use detector-versus-sky checks. See also [Grizli issue 200](https://github.com/gbrammer/grizli/issues/200), [233](https://github.com/gbrammer/grizli/issues/233) and the analogous [Roman detector audit](https://skydex.org/roman-wfi-hot-pixel-false-transients). No claim of discovering the method, phenomenon or galaxy.

## Open questions

Would the original per-pixel weights reproduce both flux differences exactly? Can resolved spectroscopy distinguish the F335M line alternatives or an unresolved superposition? A fainter coincident source at either position is not excluded.

## Reproduce

Start with the [pinned analysis](https://github.com/lheitman0/jwst-pixel-audit/tree/89d27053e7641d31ccf2c11aef1efe6871bcc47b). `optics/check.py` runs offline on included public slices; `audit.py` retrieves public inputs, verifies digests, checks all 615 fixed-sample baseline grid minima and regenerates the attached files. The UCSC data mirror had an expired certificate; the reader requires the recorded certificate fingerprint and slice hashes. See the repository for sample selection, commands, limitations and program credits.

Some of the data products presented herein were retrieved from the Dawn JWST Archive (DJA). DJA is an initiative of the Cosmic Dawn Center (DAWN), which is funded by the Danish National Research Foundation under grant DNRF140. [Grizli](https://doi.org/10.5281/zenodo.1146904) · [JADES imaging](https://arxiv.org/abs/2601.15954) · [JADES photometry](https://arxiv.org/abs/2601.15956).

## Corrections

None at submission.
