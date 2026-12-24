---
id: tic-422223672-planet-candidate
name: TIC 422223672
short_description: "Possible planet near V345 Lac with three shallow notches about 41.48 days apart"
claim: "TIC 422223672 (V = 11.76, Gaia DR3 2005172797171247872) shows three shallow notches of about 1% on a P = 41.47677 d clock in TESS QLP sectors 16, 17, and 83, with phase 0.5 flat. This is a possible planet candidate only: three events, one of them sparsely sampled, do not confirm a planet."
claim_type: new discovery
kind: exoplanet-candidate
uat:
  - Exoplanets
  - Transit photometry
moving: false
discoverer: "Sean League (@nadventr2)"
discovered_date: "2026-11-11"
viewer: figure
images:
  cutout: null
  cutout_label: "Public survey cutout centered on TIC 422223672"
  fov_arcsec: 240
  survey: auto
  blink_surveys:
    - dss2
    - ps1
  figure: findings/assets/tic-422223672-planet-candidate/phase.webp
  figure_caption: "TIC 422223672 folded on 41.47677 d (left) and a zoom on the dip in 0.03-day medians (right)."
coords:
  ra_deg: 335.85175
  dec_deg: 55.130056
  epoch_mjd: null
identifiers:
  - "TIC 422223672"
  - "GSC 03986-02368"
  - "Gaia DR3 2005172797171247872"
summary_rows:
  - label: "period"
    value: "41.47677 d"
    dim: "Min = BTJD 1744.9513 + 41.47677 E"
  - label: "notches"
    value: "3 covered"
    dim: "sectors 16 and 83 about 1% deep; sector 17 sampled every 30 min"
  - label: "phase 0.5"
    value: "flat"
    dim: "in sectors 56 and 84"
  - label: "T0_bjd_tdb"
    value: "2458744.9513"
  - label: "next_transit_utc"
    value: "2026-12-24 23:07"
    dim: "next transit after 2026-12-24 10:00 UTC; about ±1 h, because sector 17 is sampled every 30 min"
  - label: "contamination ratio"
    value: "0.13"
    dim: "not turned into a radius"
reproduce:
  command: null
  files:
    - path: findings/code/tic-422223672-planet-candidate/tic422223672_folded_sap.csv
      label: "TIC 422223672: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
  repo: null
  data_inputs: "TESS Quick-Look Pipeline (QLP) FFI light curves from MAST, sectors 16, 17, 56, 57, 76, 77, 83, 84, SAP_FLUX with QUALITY = 0, each sector divided by its median"
credit:
  observed_by: "NASA TESS mission (MAST)"
  measured_by: "Sean League"
  found_by: "Sean League"
data:
  survey: "TESS"
  release: "TESS Quick-Look Pipeline (QLP) FFI light curves; Gaia DR3"
  usage_rules: "Public NASA MAST and ESA Gaia archive products."
known_check:
  date: "2026-12-24"
  sources:
    - "Skydex llms.txt index, findings/*.md, findings/_aliases.json, and open pull requests: 0 matches by TIC ID or Gaia DR3 ID"
    - "SIMBAD (IDIA mirror): GSC 03986-02368, object type *; no planet or variable classification"
    - "AAVSO VSX (VizieR B/vsx mirror at CfA), 90 arcsec cone: no VSX entry on the target"
    - "ExoFOP-TESS JSON: 0 TOIs, 0 CTOIs"
    - "NASA Exoplanet Archive TAP (toi and ps tables): 0 rows for TIC 422223672"
    - "arXiv API, OpenAlex, Zenodo: 0 records matching TIC 422223672 or its Gaia DR3 ID"
    - "Sean's checks of 21 November 2026: not in the Villanova TESS EB catalogue, Prša et al. (2022), or IJspeert et al. (2021)"
  result: "No catalog, literature, or Skydex entry reports a planet candidate or eclipsing binary at TIC 422223672 as of 2026-12-24."
reported_to: "not yet"
---

## Plain-language summary
TIC 422223672 is a star in Lacerta that dimmed by about 1 percent at three times spaced 41.48 days apart in TESS data, while staying at full light halfway between them. That is the pattern a transiting planet makes, but three events are too few to be sure.

## Introduction
Sean League flagged TIC 422223672 as a possible planet detection on 11 November 2026 while searching TESS QLP light curves around V345 Lacertae for repeating dips. The star is kept apart from the eclipsing-binary discoveries on that site.

## Methods
The sector 16 notch and the sector 83 notch, 44 cycles apart, give Min = BTJD 1744.9513 + 41.47677 E, and the sector 17 event falls on the same line. The sector 16 and sector 83 notches are not shared with neighboring apertures, and the centroid shifts by only a few hundredths of a pixel. The contamination ratio of 0.13 was not turned into a radius.

## Results
Both well-sampled notches are about 1% deep and a couple of hours wide; in sector 83 the deepest point is about 1.5%. The 2022 predicted time fell in a sector 57 gap, so three covered times each dip, and phase 0.5 is flat in sectors 56 and 84. Gaia DR3 shows no non-single-star orbit and no significant radial-velocity variability. The next predicted transit is 2026-12-24 23:07 UTC.

## Discussion
Three events, one of them sparse, keep this a possible detection, and an eclipsing blend is not excluded. No VSX object lies within 60 arcsec, and SIMBAD lists the star (GSC 03986-02368) without a variable or planet classification. Camera photometry through a predicted transit is the decisive next test. Full details, light curves, and updated transit predictions are on the [TIC 422223672 star page](https://seansastronomyshop.com/tess-eclipses/tic-422223672/), the [TESS eclipses index](https://seansastronomyshop.com/tess-eclipses/), and the [TESS papers page](https://seansastronomyshop.com/tess-papers/).
