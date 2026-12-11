---
id: roman-1042-at2026amwt
name: AT 2026amwt
short_description: "A new transient in a faint galaxy in public Roman Space Telescope images near the north ecliptic pole"
claim: "A point source that appeared between 2026-10-27 and 2026-11-11 on a faint galaxy in public Roman WFI images of programme 1042 (field near the north ecliptic pole), seen in all 11 later F146 visits up to 2026-11-30 and weakly in F062 and F184, and absent from TNS and Skydex before our report; reported to TNS as AT 2026amwt. Candidate: no spectrum."
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: "Aleks Keda (@rokkeds)"
discovered_date: "2026-12-11"
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-1042-at2026amwt/amwt_before_f146.webp
    label: "AT 2026amwt · F146 before · 2026-10-27"
  - src: findings/assets/roman-1042-at2026amwt/amwt_after_f146.webp
    label: "AT 2026amwt · F146 after · 2026-11-30"
  - src: findings/assets/roman-1042-at2026amwt/amwt_diff_f146.webp
    label: "AT 2026amwt · F146 after minus before"
  cutout_label: "Roman WFI F146, L3 per-day mosaics (N up, E left)"
  fov_arcsec: 4.5
  scale_label: "4.5″ across, 0.055″ pixels; orange ticks mark the transient"
coords:
  ra_deg: 268.115616
  dec_deg: 64.643571
  epoch_mjd: 61355.97
identifiers:
  - "AT 2026amwt"
  - "SH-R1042-SN1"
summary_rows:
  - label: AT 2026amwt
    value: "RA 268.115616 · Dec +64.643571"
    dim: "17:52:27.748 +64:38:36.86 (ICRS) · uncertainty ≈0.1″"
  - label: light curve (F146)
    value: "26.1 (Nov 11) → 25.7 (Nov 15) → 25.8 AB (Nov 30)"
    dim: "11 of 11 single F146 visits ≥4.5σ · weak in F062 and F184"
  - label: before
    value: "not seen on Oct 24 and Oct 27"
    dim: "marginal 2.9σ on Nov 6"
  - label: search sensitivity
    value: "34 of 40 planted fakes found"
    dim: "same sky cell, same cuts; depth about 26.5 AB"
  - label: reported
    value: "IAU TNS"
    dim: "AT 2026amwt (SH-R1042-SN1), discovery date 2026-11-11 23:17 UT"
  - label: data
    value: "Roman WFI PID 1042, L3 mosaics"
    dim: "8 days, 2026-10-24 to 2026-11-30 · public MAST release"
viewer_data:
  export_pill: "New Roman transient AT 2026amwt · PID 1042"
  plot:
    mode: timeseries
    x_label: "Days since 2026-10-24 (MJD 61337)"
    y_label: "F146 AB magnitude (difference image)"
    invert_y: true
    x_min: 0
    x_max: 40
    y_min: 25.3
    y_max: 26.5
    series:
    - label: "AT 2026amwt · F146"
      color: "#d97706"
      style: line+points
      points:
      - [18.97, 26.08, 0.21]
      - [22.45, 25.66, 0.15]
      - [25.88, 25.72, 0.19]
      - [37.98, 25.77, 0.27]
reproduce:
  command: null
  files:
    - path: findings/code/roman-1042-at2026amwt/photometry.csv
      label: "Difference photometry for every day in F146, F062 and F184: flux, error, S/N, AB magnitude, 5σ limit"
  repo: null
  data_inputs: "Public NASA Roman WFI programme 1042 Level-3 per-visit sky-cell mosaics from MAST (s3 roman/public/1042/L3/), sky cell 270p65x61y51, filters F146/F062/F184, 2026-10-24 to 2026-12-01."
credit:
  observed_by: "NASA Nancy Grace Roman Space Telescope, WFI (programme 1042)"
  measured_by: "Aleks Keda, with Claude (Anthropic) as AI research assistant"
  found_by: "Aleks Keda (@rokkeds)"
data:
  survey: "NASA Roman Space Telescope WFI"
  release: "Public MAST release of programme 1042 Level-3 mosaics (December 2026)"
  usage_rules: "Public NASA archive data; no proprietary period."
known_check:
  date: "2026-12-11"
  sources:
    - "IAU TNS (10″ cone, asked twice, with a known-object canary)"
    - "Skydex (all findings, 2026-12-11)"
    - "Gaia DR3 (bright-star mask of the sky cell)"
    - "SIMBAD, NED, Gaia DR3, AAVSO VSX, ALeRCE/ZTF (Skydex checker)"
  result: "Nothing in TNS or Skydex within 10″ before our TNS report; no Gaia star at the position. TNS now lists only our report, AT 2026amwt. The Skydex checker lists a ZTF alert object with a single detection 11″ away (ZTF19abyxqko, from 2019) and a catalogued galaxy 14″ away (WISEA J175227.19+643823.0); neither is at the position."
reported_to: "IAU TNS: AT 2026amwt (SH-R1042-SN1), discovery date 2026-11-11 23:17 UT"
---

## Evidence
- **Seen in every later visit.** In F146 each of the 11 single-visit mosaics from 2026-11-11 to 2026-11-30 shows the source at 4.5–8.5σ against the median of the earlier days (20σ combined). The four days are 4–19 days apart, so a flaw of one exposure or one detector position cannot explain it.
- **Seen in two other filters, weakly.** F062: 8.5σ combined over the later visits, strongest on 2026-11-11 (4.3σ in a single visit). F184: 7.9σ combined, 4.0σ on 2026-11-18 alone. Neither filter alone would be convincing; together with F146 they show the same spot brightening.
- **Absent before.** Nothing at the position on 2026-10-24 or 2026-10-27 (S/N 0.2 and −0.2 in the search's daily differences). On 2026-11-06 it is marginal (2.9σ in F146, 3.9σ in F062), as expected for a rising source.
- **Point-like, on a galaxy.** The light in the difference images is compact and stays at the same place within about two pixels (0.1″) on every day. It sits on a faint, extended galaxy; at this depth it cannot be told whether it is at the galaxy's centre or off it. No Gaia star is at the position and it is not on a bright-star spike.
- **The search is sensitive enough.** 60 artificial point sources were planted in the same sky cell before the search; 34 of the 40 that landed on usable sky were recovered (85%). The search depth is about 26.5 AB in F146.

## Measured
Position (ICRS, from the Roman L3 mosaic WCS): 268.115616 +64.643571 (17:52:27.748 +64:38:36.86); uncertainty ≈0.1″.

F146 AB magnitudes, mean of the visits of each day (difference images, 0.33″ radius aperture, reference = median of 2026-10-27):

| Date (2026) | Visits | F146 AB |
|---|---|---|
| Nov 06 | 8 | marginal, 2.9σ (5σ limit 26.0) |
| Nov 11 | 4 | 26.08 ± 0.21 |
| Nov 15 | 3 | 25.66 ± 0.15 |
| Nov 18 | 2 | 25.72 ± 0.19 |
| Nov 30 | 2 | 25.77 ± 0.27 |

F184 on Nov 18: 24.94 ± 0.27 (4.0σ). All days and all three filters, with non-detections and limits, are in `photometry.csv`. Zero point from the mosaics' MJy/sr calibration; aperture correction 0.20 mag as for AT 2026amwd. **Systematic uncertainty ≈0.15 mag.**

## Inferred
A new transient in a faint background galaxy. In F146 it brightened by about 0.4 mag between Nov 11 and Nov 15 and then stayed roughly constant until Nov 30, which fits a supernova near peak. Because it may lie close to the galaxy's centre, a flare of an active nucleus or a tidal disruption event cannot be ruled out. Without a spectrum or a redshift, the type and distance are unknown.

## Confidence
High that it is a real change on the sky (judgment, based on 11 of 11 later F146 visits and the two other filters). What kind of transient it is: unknown.

## Left out
In the same sky cell 16 sources passed all image tests. 14 of them were then read in every single visit and filter, and 13 were dropped there, not seen in enough separate visits or filters. Two weaker signals were not reported: one that faded with no image of it appearing, and one short flash in a galaxy core. No split-half null control was run for this cell.

## Open questions
A spectrum would give the type and redshift. Later Roman visits of the field would show whether and how it fades.

## Reproduce
Found with SkyHunter, a personal Mac app (search code not yet public). Steps: one F146 mosaic per day for the sky cell; Gaussian smoothing to a common sharpness; median reference from the early days; per-day differences; cuts on compactness, Gaia spikes, dipoles, flicker and single-day signals; then every single visit in every filter is read at the candidate position. `photometry.csv` holds every measured number quoted here.

## Corrections
