---
id: marbles-decam-201403
name: "Marbles (working nickname)"
short_description: "Asteroid candidate recovered on three consecutive nights in archival DECam images"
claim: "Eleven DECam positions from 2014 March 1–3 fit one candidate main-belt orbit, with no match in the public catalog checks performed."
claim_type: link
kind: asteroid candidate
moving: true
discoverer: "@yaosio (AI-assisted archival search)"
github: [yaosio]
discovered_date: "2026-12-16"
viewer: solar-orbit
coords: {ra_deg: 151.63093920405, dec_deg: -2.72510869387, epoch_mjd: 56717.12342618813}
identifiers: ["Marbles-W31 (local label only)"]
summary_rows:
  - {label: arc, value: "2.17 days", dim: "11 positions on 3 nights"}
  - {label: orbit fit, value: "0.10 arcsec RMS", dim: "preliminary"}
  - {label: held-out check, value: "0.91–1.17 arcsec", dim: "four predicted positions"}
viewer_data:
  el: {a: 3.18773271, e: 0.12725616, i: 16.40016806, node: 189.20955103, peri: 33.03616271, M0: 306.03250356, n: 0.17317342, epoch: 2456717.37420378}
  obs_jd: 2456717.62342619
reproduce:
  command: "python3 findings/code/marbles-decam-201403/fit.py"
  files:
    - {path: findings/code/marbles-decam-201403/astrometry.csv, label: "All 11 positions, DECam exposure IDs and exposure times"}
    - {path: findings/code/marbles-decam-201403/fit.py, label: "Reproducible two-body refit"}
    - {path: findings/code/marbles-decam-201403/fit-summary.json, label: "Orbital elements and per-observation residuals"}
  data_inputs: "Public NOIRLab Source Catalog DR2, tables nsc_dr2.meas and nsc_dr2.exposure; observatory W84."
credit:
  observed_by: "High Cadence Transient Survey (HiTS), proposal 2014A-0608; DECam on the Blanco 4 m at CTIO (W84)"
  measured_by: "NOIRLab Source Catalog DR2 team; we spot-checked centroids in calibrated DECam pixels"
  found_by: "@yaosio, using OpenAI Dot-assisted archival analysis"
data:
  survey: "DECam / HiTS"
  release: "NOIRLab Source Catalog DR2 and public NOIRLab Astro Data Archive calibrated exposures"
  usage_rules: "Public archive and catalog. Credit HiTS and NSF NOIRLab."
known_check:
  date: "2026-12-16"
  sources: ["IMCCE SkyBoT at W84", "Minor Planet Center Check Near-Duplicates", "JPL Horizons for nearest known object 286081"]
  result: "No match in the public checks performed. MPC CND: none within 6 arcsec and 60 seconds for any row; known control 2020 KJ29 returned. Closest SkyBoT object 286081 (2001 TT9) was at least 57 arcsec away on all tested nights with subarcsecond quoted errors and a different motion; JPL Horizons independently places it away from the track and predicts V~19.8."
reported_to: "not yet"
---
## Evidence
Seven blind-linked March 2–3 measurements formed an initial solution. A separate search of the March 1 exposures found four earlier positions. Propagating the first fit without using those March 1 measurements predicts all four positions to 0.91–1.17 arcsec. The independently refitted three-night solution gives 0.102 arcsec two-dimensional angular RMS and 0.174 arcsec maximum residual. A local PSF centroid on one calibrated exposure each night agrees with the NSC position within 0.08, 0.06 and 0.29 arcsec, in date order.

## Measured
Four positions on March 1, four on March 2 and three on March 3, 2014 UTC. The span is 2.17 days. NSC g-band magnitudes range from 23.04 to 23.83. Exposure lengths are 160 or 174 seconds. The attachment gives ICRS coordinates, observatory code W84, and UTC midpoints using half of each archived exposure duration added to its start time.

## Inferred
The preliminary light-time-corrected, topocentric solar two-body fit is consistent with an outer main-belt orbit (semimajor axis about 3.19 AU). The short observing arc does not justify a precise long-term ephemeris. The viewer illustrates this fit, not an independently confirmed orbit.

## Confidence
Strong archival linkage candidate, but not a confirmed new object. None of the checks rules out a known object with a very uncertain ephemeris or a prior unindexed linkage. Two independent point matches beyond this apparition would be useful.

## Left out
The 11 fit positions are all retained. We did not claim any March 4–5 association: later coverage was incomplete and no clean later track was verified.

## Open questions
Can a second analyst reproduce the three-night link, check a current MPC orbit/isolated-tracklet snapshot, or recover the source in other public images? “Marbles” is an informal nickname only.

## Reproduce
Run the attached fit with Python, Astropy, NumPy and SciPy. The exact exposure names are in the CSV. Direct calibrated image checks from NSF NOIRLab: [March 1](https://astroarchive.noirlab.edu/api/retrieve/7b079e2b190d5a8d2591da301c054504/?hdus=50), [March 2](https://astroarchive.noirlab.edu/api/retrieve/b484074dbe2fcfb0105d9011cb364533/?hdus=44), and [March 3](https://astroarchive.noirlab.edu/api/retrieve/6d6f52df1333dd70dfeb93a7b4f146a9/?hdus=44). Any automatically generated survey plate is context, not a detection image.

## Corrections
No corrections at initial submission.
