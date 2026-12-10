---
id: roman-1084-at2026amwd
name: AT 2026amwd
batch_count: 2
short_description: "Two new supernova candidates in the first public Roman Space Telescope deep-field images"
claim: "Two transients that appeared between 2026-10-14 and 2026-10-29 in public Roman WFI images of the PFAC deep field (programme 1084), each seen in every later F158 visit at different detector positions and in two or three other filters, and absent from TNS and Skydex before our report; reported to TNS as AT 2026amwd and AT 2026amwe. Candidates: no spectra."
claim_type: new discovery
status: candidate
kind: supernova-candidates
moving: false
discoverer: "Aleks Keda (@rokkeds)"
discovered_date: "2026-12-10"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-1084-at2026amwd/amwd_before_f158.webp
    label: "AT 2026amwd · F158 before · median of 20 visits, 2026-10-01 to 10-14"
  - src: findings/assets/roman-1084-at2026amwd/amwd_after_f158.webp
    label: "AT 2026amwd · F158 after · median of 17 visits, 2026-12-01"
  - src: findings/assets/roman-1084-at2026amwd/amwd_diff_f158.webp
    label: "AT 2026amwd · F158 after minus before"
  - src: findings/assets/roman-1084-at2026amwd/amwe_diff_f158.webp
    label: "AT 2026amwe · F158 2026-12-01 minus 2026-10-01/07/10"
  cutout_label: "Roman WFI F158, L3 per-visit mosaics (N up, E left)"
  fov_arcsec: 7.8
  scale_label: "7.8″ across, 0.055″ pixels; orange ticks mark the transient"
coords:
  ra_deg: 264.226270
  dec_deg: 73.272150
  epoch_mjd: 61342.548
identifiers:
  - "AT 2026amwd"
  - "AT 2026amwe"
  - "SH-R1084-SN1"
  - "SH-R1084-SN2"
summary_rows:
  - label: AT 2026amwd
    value: "RA 264.226270 · Dec +73.272150"
    dim: "F158 26.7 (Oct 29) → 26.2 (Nov 7) → 26.4 AB (Dec 1) · 25 of 25 F158 visits · F106, F129, F184"
  - label: AT 2026amwe
    value: "RA 263.448993 · Dec +73.226181"
    dim: "F158 26.6 (Oct 29) → 26.9 AB (Dec 1) · slow rise from ~27.5 on Oct 14 · F129, F184"
  - label: before
    value: "not detected on Oct 1–10/14"
    dim: "5σ limits 26.7–27.4 AB in F158"
  - label: known transients recovered blind
    value: "AT 2026amvp, amvq, amvr, SN 149014"
    dim: "same search, no positions given; PFAC-SN-F1 missed (bright-star spike mask)"
  - label: reported
    value: "IAU TNS, 2026-12-10"
    dim: "AT 2026amwd (SH-R1084-SN1) · AT 2026amwe (SH-R1084-SN2)"
  - label: data
    value: "Roman WFI PID 1084 (PFAC), L3 mosaics"
    dim: "9 days, 2026-10-01 to 2026-12-01 · public MAST release"
viewer_data:
  export_pill: "2 new Roman PFAC supernova candidates · AT 2026amwd + AT 2026amwe"
  plot:
    mode: timeseries
    x_label: "Days since 2026-10-01 (MJD 61314)"
    y_label: "F158 AB magnitude (difference image)"
    invert_y: true
    x_min: -2
    x_max: 65
    y_min: 25.9
    y_max: 27.6
    series:
    - label: "AT 2026amwd · F158"
      color: "#d97706"
      style: line+points
      points:
      - [28.61, 26.69, 0.17]
      - [36.25, 26.4, 0.1]
      - [37.65, 26.21, 0.05]
      - [61.36, 26.39, 0.06]
    - label: "AT 2026amwe · F158"
      color: "#2563eb"
      style: line+points
      points:
      - [28.62, 26.58, 0.18]
      - [36.3, 26.57, 0.14]
      - [37.65, 26.79, 0.15]
      - [61.36, 26.9, 0.13]
reproduce:
  command: null
  files:
    - path: findings/code/roman-1084-at2026amwd/photometry.csv
      label: "F158 difference photometry for every day, both objects: flux, error, S/N, AB magnitude, 5σ limit"
  repo: null
  data_inputs: "Public NASA Roman WFI programme 1084 (PFAC deep field) Level-3 per-visit sky-cell mosaics from MAST (s3 roman/public/1084/L3/), sky cells 261p72x37y69 and 261p72x40y68, filters F106/F129/F158/F184, 2026-10-01 to 2026-12-01."
credit:
  observed_by: "NASA Nancy Grace Roman Space Telescope, WFI (programme 1084, PFAC deep field)"
  measured_by: "Aleks Keda, with Claude (Anthropic) as AI research assistant"
  found_by: "Aleks Keda (@rokkeds)"
data:
  survey: "NASA Roman Space Telescope WFI"
  release: "Public MAST release of programme 1084 Level-3 mosaics (December 2026)"
  usage_rules: "Public NASA archive data; no proprietary period."
known_check:
  date: "2026-12-10"
  sources:
    - "IAU TNS (10″ cone, twice, with a known-object canary)"
    - "Skydex (all findings, 2026-12-10 13:57 UTC)"
    - "Gaia DR3 (bright-star mask of each sky cell)"
    - "SIMBAD, NED, Gaia DR3, AAVSO VSX, ALeRCE/ZTF (Skydex checker)"
  result: "Nothing within 10″ of either position in TNS or Skydex before our TNS report on 2026-12-10; the nearest posted Roman PFAC transients (AT 2026amvp/amvq/amvr, PFAC-SN-F1/R4/VAR-R5) are all more than 1′ away. NED: nearest catalogued galaxy to AT 2026amwd is WISEA J173652.63+731622.9 at 7.9″ (not the host)."
reported_to: "IAU TNS (2026-12-10): AT 2026amwd (SH-R1084-SN1), AT 2026amwe (SH-R1084-SN2)"
---

## Evidence
- **Seen in every later visit, at different detector positions.** For AT 2026amwd each of the 25 single F158 mosaics from 2026-10-29 to 2026-12-01 shows the source at ≥3σ against the median of the 20 earlier visits; it is also present in F129 (2 of 2 visits), F184 (4 of 4) and F106 (1 of 1, 5σ). For AT 2026amwe, 23 of 29 later F158 visits are ≥3σ (the source is fainter), plus F129 (2 of 2) and F184 (4 of 5). A flaw of one detector or one exposure cannot appear in all of these.
- **Absent before.** Neither object is detected in F158 on 2026-10-01, 10-05, 10-07 or 10-10 (AT 2026amwd also not on 10-14); 5σ limits 26.7–27.4 AB. AT 2026amwe is marginal (4.7σ, ≈27.5) on 10-14 and then rises.
- **Point-like and in the right place.** The light in the difference images is compact and centred on the same position to within ~1 pixel (0.055″) on every day; both sit on or next to a faint galaxy, off its centre; neither has a Gaia star at the position or lies on a bright-star diffraction spike.
- **The search finds known supernovae without being told where they are.** Run blind on the same data, it recovered AT 2026amvp, AT 2026amvq, AT 2026amvr and SN 149014. It missed PFAC-SN-F1, whose position falls inside our bright-star spike mask.
- **Planted fakes.** Each sky cell searched had 60 artificial point sources added to the images before the search; 70–78% of those that landed on usable sky were recovered.

## Measured
Positions (ICRS, from the Roman L3 mosaic WCS): AT 2026amwd 264.226270 +73.272150 (17:36:54.305 +73:16:19.74); AT 2026amwe 263.448993 +73.226181 (17:33:47.758 +73:13:34.25); uncertainty ≈0.1″.

F158 AB magnitudes, mean of the visits of each day (difference images, 0.33″ radius aperture):

| Date (2026) | AT 2026amwd | AT 2026amwe |
|---|---|---|
| Oct 01 | < 27.4 (5σ) | < 26.9 |
| Oct 10 | < 26.9 | < 26.7 |
| Oct 14 | < 27.0 | 27.54 ± 0.23 (4.7σ) |
| Oct 29 | 26.69 ± 0.17 | 26.58 ± 0.18 |
| Nov 06 | 26.40 ± 0.10 | 26.57 ± 0.14 |
| Nov 07 | 26.21 ± 0.05 | 26.79 ± 0.15 |
| Dec 01 | 26.39 ± 0.06 | 26.90 ± 0.13 |

All days, including non-detections, are in `photometry.csv`. Zero point from the mosaics' MJy/sr calibration; aperture correction 0.20 mag measured on Gaia stars in the same mosaics. **Systematic uncertainty ≈0.15 mag**, and note: the same method gives AT 2026amvp 0.43 mag fainter in F158 on 2026-12-01 than its TNS report, so the two sets of Roman PFAC magnitudes are not on an identical scale yet.

## Inferred
Most likely supernovae in faint background galaxies: they appear from nothing, stay for weeks, are seen in several near-infrared filters and are off the galaxies' centres. Without spectra or redshifts the type and distance are unknown.

## Confidence
High that both are real changes on the sky (judgment, based on the multi-visit, multi-filter checks above). Whether they are supernovae rather than another kind of transient is a judgment call.

## Left out
Two other candidates from the same search were not reported: one in a galaxy core whose day-to-day brightness jumps irregularly (possibly a flickering nucleus or a subtraction residual), and one that faded during October with no image before it appeared. Several candidates seen only on the last day (2026-12-01) and in one filter were dropped. No split-half null control was run; the noise floor comes from leave-one-out scatter of the early visits.

## Open questions
A spectrum, or later Roman visits of the PFAC field, would confirm the type and show the fading. Photometry on a common scale with the other PFAC reports would settle the 0.4 mag offset.

## Reproduce
Found with SkyHunter, a personal Mac app (search code not yet public). Steps: one F158 mosaic per day for each sky cell; Gaussian smoothing to a common sharpness; median reference; per-day differences; cuts on compactness, Gaia spikes, dipoles and flicker; then every single visit in every filter is read at the candidate position. `photometry.csv` holds every measured number quoted here.

## Corrections
