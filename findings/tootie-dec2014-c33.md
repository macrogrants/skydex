---
id: tootie-dec2014-c33
name: "Tootie (working nickname)"
short_description: "An asteroid candidate traced across four nights of archival DECam images"
claim: "Twelve DECam measurements from 2014 March 3–10 fit one candidate main-belt orbit; no match was found in the public checks performed."
claim_type: link
kind: asteroid candidate
moving: true
discoverer: "@yaosio (AI-assisted archival search)"
github: [yaosio]
discovered_date: "2026-12-16"
viewer: solar-orbit
coords: {ra_deg: 154.45794528831, dec_deg: -2.83558404065, epoch_mjd: 56719.02306259413}
identifiers: ["Tootie-C33 (local label only)"]
summary_rows:
  - {label: arc, value: "7.24 days", dim: "12 positions on 4 UTC nights"}
  - {label: orbit fit, value: "0.63 arcsec RMS", dim: "unweighted; preliminary"}
  - {label: semimajor axis, value: "~2.98 AU", dim: "short-arc estimate"}
viewer_data:
  el: {a: 2.97870088, e: 0.08109180, i: 10.23298382, node: 213.08971413, peri: 223.18896351, M0: 73.12925480, n: 0.19171837, epoch: 2456719.27384019}
  obs_jd: 2456719.52306259
reproduce:
  command: "python3 findings/code/tootie-dec2014-c33/fit.py"
  files:
    - {path: findings/code/tootie-dec2014-c33/astrometry.csv, label: "All 12 positions, DECam exposure IDs and exposure times"}
    - {path: findings/code/tootie-dec2014-c33/fit.py, label: "Reproducible two-body refit"}
    - {path: findings/code/tootie-dec2014-c33/fit-summary.json, label: "Orbital elements and per-observation residuals"}
  data_inputs: "NSF NOIRLab Source Catalog DR2, tables nsc_dr2.meas and nsc_dr2.exposure; observatory W84."
credit:
  observed_by: "High Cadence Transient Survey (HiTS), proposal 2014A-0608; DECam on the Blanco 4 m at CTIO (W84)"
  measured_by: "NOIRLab Source Catalog DR2 team; selected centroids independently checked against calibrated DECam pixels"
  found_by: "@yaosio, using OpenAI Dot-assisted archival analysis"
data:
  survey: "DECam / HiTS"
  release: "NOIRLab Source Catalog DR2 and public NOIRLab Astro Data Archive calibrated exposures"
  usage_rules: "Source measurements and calibrated images are publicly accessible. Credit the observing program and NSF NOIRLab."
known_check:
  date: "2026-12-16"
  sources: ["IMCCE SkyBoT at W84", "Minor Planet Center Check Near-Duplicates, public observations"]
  result: "No match in the checks performed. Closest SkyBoT predicted positions were about 145–252 arcsec away on the four nights; no MPC duplicate within 6 arcsec and 60 seconds for any row. Both services returned known-object controls. The separate JPL SB Identification query timed out and was not counted as a clearance."
reported_to: "not yet"
---
## Evidence
A scripted search linked seven measurements on March 3–4. A fit to those measurements predicted a March 5 detection within 1.71 arcsec. An early-arc fit then predicted the March 10 field; a separate search linked four detections that move consistently and lie about 9 arcsec from the predicted nightly track. The strongest independent evidence is that March 10 was not used to select or fit the earlier track. The calibrated March 4 and March 5 image centroids agree with the catalog positions to about 0.12 and 0.05 arcsec, respectively, in simple local fits. No stationary source recurs at the March 5 position in the tested catalog frames; the nearest stationary catalog source is about 9.7 arcsec away.

The initial search covered a 0.38-degree radius around (154.4, −2.5) degrees in five UTC nights. Of 51 two-night links, 45 matched the same known object on both nights; the seven original three-night links were known. This candidate came from testing one of the remaining two-night links against held-out dates.

## Measured
Three detections on March 3, four on March 4, one on March 5, and four on March 10, 2014 UTC. Source magnitudes are about 22.8–23.5 across g and r. Exposure lengths were 160 seconds on March 3–5 and 500 seconds on March 10. Published NSC positions are used as cataloged, not replaced with illustrative cutout positions. Times in the attached CSV are UTC exposure midpoints, using the verified exposure durations. Coordinates are ICRS. We do not assign a per-row astrometric uncertainty here; catalog precision and pixel shape are not substitutes for a per-exposure astrometric error model.

## Inferred
Preliminary topocentric, light-time-corrected solar two-body fit: 12 positions, 0.63 arcsec angular RMS, maximum residual 1.63 arcsec, with the largest residuals on the 500-second exposures. The fitted semimajor axis is about 2.98 AU, consistent with the main belt. The short arc does not establish a high-precision long-term ephemeris. The viewer is an illustration of the fitted orbit, not an independent result.

## Confidence
A plausible asteroid linkage; novelty remains provisional. No match in the stated catalog checks is not proof that the object is new. No formal submission has been made.

## Left out
No linked astrometry was dropped from the reported 12-point fit. Other searched exposures without a credible match were not counted as detections. The March 1 query reached its row cap; the candidate observations do not use March 1.

## Open questions
Can an independent reviewer recover and remeasure all four nights, particularly the long, potentially trailed March 10 exposures? Does a wider or later search identify an existing orbit, or extend this arc? “Tootie” is an informal working nickname only.

## Reproduce
Install Astropy, NumPy, and SciPy, then run the accompanying fit script. The complete detection table has the exposure IDs and exact sky positions. For direct calibrated image checks, the NSF NOIRLab Astro Data Archive serves the following CCDs: [March 3](https://astroarchive.noirlab.edu/api/retrieve/5fc6e53031574809d893e7db5f3a2728/?hdus=57), [March 4](https://astroarchive.noirlab.edu/api/retrieve/e3c39f943036416ba5d3c756efbcc959/?hdus=52), and [March 5](https://astroarchive.noirlab.edu/api/retrieve/037288bdaba7af4a7466e7f7da728200/?hdus=46). The left-side survey plate, if displayed instead of a dated detection cutout, is context only.

## Corrections
No corrections at initial submission.
