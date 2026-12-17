---
id: jmrd258
name: JMRD258
short_description: "A proposed 23-year orbit for a candidate moon of Jupiter"
claim: "I propose that three later tracklets from 2021, 2024 and 2026 belong to JMRD258, the moon candidate Sam Deen and collaborators identified in images from 2003. A retrograde orbit fits 23 positions with a radial RMS of 0.211 arcseconds."
claim_type: link
status: candidate
kind: jovian-satellite-linkage
uat: ["Jovian satellites", "Irregular satellites", "Orbit determination", "Astrometry"]
moving: true
discoverer: "Aditya Singh (@adonis-singh)"
discovered_date: "2026-12-17"
identifiers: ["JMRD258", "S85294b", "j4c1111", "j3c023a", "j1150c8", "S03B004"]
coords:
  ra_deg: 137.4337375
  dec_deg: 16.80946944
  epoch_mjd: 52675.468217
viewer: figure
images:
  cutouts:
    - src: findings/assets/jmrd258/decam-1.webp
      label: "DECam VR · 23 March 2017 · 06:02:18 UTC"
      crosshair: [0.31875, 0.74375]
    - src: findings/assets/jmrd258/decam-2.webp
      label: "DECam VR · 23 March 2017 · 06:34:29 UTC"
      crosshair: [0.74014, 0.59191]
  cutout_label: "The crosshairs mark predictions from the original 16-position fit. Both exposures show the same field."
  fov_arcsec: 20.96
  scale_label: "20.96″ across, north up and east left"
  figure: findings/assets/jmrd258/orbit.webp
  figure_caption: "Jupiter’s system barycenter is the origin. Gold dots mark the four seasons in the 23-position fit. The view looks down from ecliptic north. Jupiter is enlarged."
summary_rows:
  - label: Proposed arc
    value: "5 Feb 2003 to 20 Jan 2026"
    dim: "8,384.69 days"
  - label: Original fit
    value: "16 MPC positions"
    dim: "0.336″ radial RMS"
  - label: Check against JMRD258
    value: "0.425″ radial RMS"
    dim: "11 positions, 3 exposures in common"
  - label: Combined fit
    value: "0.211″ radial RMS"
    dim: "23 positions, maximum residual 0.404″"
reproduce:
  repo: "https://github.com/adonis-singh/jovian-candidate/tree/2c2b949a491a0e079781d909b279dd99570ab9bb"
  command: "uv run --locked python reproduce.py && uv run --locked python orbit/jmrd258.py"
  data_inputs: "Run from the linked checkout. It includes the MPC records and calibrated cutouts. The commands fetch JPL DE440s and two pinned versions of the JMRD258 astrometry."
credit:
  observed_by: "Scott S. Sheppard and collaborators at Subaru and Magellan, and the original CFHT and Blanco survey teams."
  measured_by: "Sam Deen measured the JMRD258 positions on Subaru and CFHT images. The later MPC tracklets carry Sheppard’s program codes."
  found_by: "Sam Deen and collaborators identified JMRD258. Maia K published their astrometry. Aditya Singh used Codex to link the four MPC tracklets. David J. Alba recognized the match to JMRD258."
data:
  survey: "MPC Isolated Tracklet File, Subaru, CFHT MegaCam, Magellan-Baade and Blanco DECam"
  release: "Public MPC records and archives. The displayed DECam exposures come from NOIRLab program 2017A-0367, detector N16."
  usage_rules: "Public archival images and astrometry. The cutouts use Gaia DR3 registration, background subtraction and Gaussian filtering."
known_check:
  date: "2026-12-17"
  sources: ["MPC WAMO and near-duplicate service", "MPC satellite observations", "JPL Horizons and JUP347–349", "Deen et al. via thunkii/jovian-moon-hunt"]
  result: "The original orbit matches JMRD258. The closest nominal JPL trajectory was 313″ away at the 16 input times. We found no published identification joining the later three tracklets to JMRD258."
reported_to: "Sam Deen submitted the 2003 astrometry to the MPC. I have not submitted this proposed extension to the MPC."
---

## Plain-language summary

Sam Deen and collaborators found [JMRD258](https://github.com/thunkii/jovian-moon-hunt/blob/7b146771687be70d3e6ec963a1f33cdf186f87d0/README.md) in images taken over 30 days in 2003. If three later sets of sightings belong to the same moon, we can follow it around Jupiter for almost 23 years.

## Introduction

I used Codex to search the Minor Planet Center’s Isolated Tracklet File for repeat sightings near Jupiter. After I shared the orbit, David J. Alba pointed out the [earlier report](https://groups.io/g/mpml/message/42484) that I had missed.

## Methods

Codex paired observations from December 2024 and January 2026, then searched earlier tracks for matches in 2021 and 2003. We fit the 16 positions with REBOUND IAS15, accounting for solar and planetary gravity, the observatory locations and light travel time. A separate Gemini 4 Neon run started with the same positions and 65 preselected exposure IDs, with the original orbit withheld.

## Results

Across the 65 exposures, the largest difference between the two predicted positions was 0.086″. Using the original orbit unchanged, I predicted all eleven positions to within 0.588″ of the [reported measurements](https://github.com/adonis-singh/jovian-candidate/blob/2c2b949a491a0e079781d909b279dd99570ab9bb/tables/jmrd258.csv), including eight exposures outside the original fit. Three exposures overlap, so I replaced all four original 2003 measurements with Deen’s eleven and kept the twelve later positions for the [combined fit](https://github.com/adonis-singh/jovian-candidate/blob/2c2b949a491a0e079781d909b279dd99570ab9bb/orbit/jmrd258.json).

## Discussion

I left both [Chile images](https://github.com/adonis-singh/jovian-candidate/blob/2c2b949a491a0e079781d909b279dd99570ab9bb/tables/exposures.csv) out of the orbit fits. We predicted 9.39″ of motion in 32 minutes, but each spot is faint and we selected the field using the original orbit. A useful next test would be to predict the position for another observing season before inspecting the images, then compare the measured motion with alternative orbits.
