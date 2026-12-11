---
id: gaia-dr4-preregistered-predictions
name: "Pre-registered Gaia DR4 predictions, scored"
batch_count: 4
short_description: "Predictions frozen before Gaia DR4, scored hits and misses"
claim: "Predictions frozen before Gaia DR4 (2026-12-01) and scored against it (2026-12-03): the orbit of Gaia DR3 2813020961166816512 is confirmed (247.7 d vs 249.4 d predicted); the WD 0310-688 planet claim and the RR Cae and QS Vir eclipse-timing companion models are refuted; the dark-companion ranking, planet-wobble calibration and microlensing stack did not pass."
claim_type: confirmation and refutation (pre-registered test)
kind: "astrometric companions, planets and microlensing (Gaia DR4)"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-12-01"
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 351.33436317893
  dec_deg: 14.06151048278
  epoch_mjd: null
identifiers: ["Gaia DR3 2813020961166816512", "WD 0310-688", "RR Cae", "QS Vir", "Proxima Centauri"]
summary_rows:
  - label: "Gaia DR3 2813020961166816512"
    value: "orbit confirmed: 247.7 d vs 249.4 d, 1.385 vs 1.482 mas"
  - label: "WD 0310-688 planet"
    value: "refuted over 89% of the prior"
  - label: "RR Cae, QS Vir companion models"
    value: "refuted by DR4 accelerations"
  - label: "dark-companion ranking"
    value: "not better than chance (p = 0.283)"
reproduce:
  command: "Download code.zip from https://doi.org/10.5281/zenodo.24774006 and follow its README"
  files:
    - path: findings/code/gaia-dr4-preregistered-predictions/README.md
      label: "Scored results (RESULTS_DR4.md of the Zenodo record)"
  repo: "https://doi.org/10.5281/zenodo.24774006"
  data_inputs: "Gaia DR3 (frozen predictions); Gaia DR4 NSS tables and epoch astrometry (scoring)"
credit:
  observed_by: "ESA Gaia"
  measured_by: "Gaia DPAC (DR3, DR4)"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "Gaia"
  release: "Gaia DR3 and DR4"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-12-01"
  sources: ["frozen scoring scripts (SHA-256 in MANIFEST.sha256)", "Gaia DR4 NSS and epoch astrometry", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "Every prediction is reported, hits and misses. Predictions were deposited before the release (doi:10.5281/zenodo.24739415)."
reported_to: "Zenodo doi:10.5281/zenodo.24739415 (predictions, 2026-12-01), 10.5281/zenodo.24774007 (results, 2026-12-03)"
---

## Evidence
- Predictions and scoring rules were frozen and deposited on Zenodo before the Gaia DR4 release (2026-12-02); every verdict comes from the frozen scripts, whose SHA-256 hashes still match the freeze. Data-access changes are listed as deviations (transport only).

## Measured
- Gaia DR3 2813020961166816512: DPAC period 247.7 d vs predicted 249.4 d; photocentre amplitude 1.385 mas vs predicted 1.482 mas.
- WD 0310-688: blind fit failed the period, S/N (3.1) and delta-BIC (-17.2) cuts; DR4 excludes 88.7% of 20,000 prior draws.
- RR Cae: acceleration 0.065 +/- 0.023 mas/yr2, below the model's minimum 0.136. QS Vir: 0.029 +/- 0.032, below 0.202.
- Planet wobbles: 19 of 39 predicted detections (pass mark 70%); false alarms 5 of 198 controls. Proxima c inconclusive (2 of 11 controls also trigger).
- Microlensing stack: A = 0.49 +/- 0.28; control test failed, so no lensing claim.

## Inferred
- None beyond the pre-registered verdicts.

## Confidence
Computed by the frozen scoring rules.

## Left out
- Nothing: hits and misses are all reported.

## Open questions
- Later Skydex entry gaia-dr4-wd-dark-companions (posted 2026-12-08) has Gaia DR3 2813020961166816512 as one of its three flagship systems; its orbit was predicted here on 2026-12-01 and scored as confirmed on 2026-12-03.

## Corrections
