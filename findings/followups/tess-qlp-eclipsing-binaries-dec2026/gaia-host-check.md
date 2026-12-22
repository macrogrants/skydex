---
parent: tess-qlp-eclipsing-binaries-dec2026
id: gaia-host-check
title: Gaia favors the brighter star in TIC 7485187 and offers a tentative lead for TIC 146454180
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-20'
summary: Gaia photometry at four primary eclipses favors the brighter star in TIC 7485187. Two blended images of TIC 146454180 favor its fainter component more tentatively. A field comparison and model dependence limit that inference.
images:
  figure: findings/followups/tess-qlp-eclipsing-binaries-dec2026/assets/gaia-host-check/comparison.webp
  figure_caption: These are different tests. In TIC 7485187 Gaia separates the two stars in G. In TIC 146454180 both catalog positions share the same image samples. The lower panel compares fitted peak ratios for two profile shapes.
evidence:
- label: TIC 7485187
  value: 73 Gaia pairs, four primary cycles, median A/B deficit 2.51%
- label: Detector check
  value: 35 calibrated CCD pairs, all on the same four passages
- label: TIC 146454180
  value: Two shared image windows, 50 other image visits, 0.291 arcsec separation
reproduce:
  command: python3 -B findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/replay.py
  files:
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/figure.py
    label: Rebuild figure with matplotlib, Pillow, pandas and NumPy
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/replay.py
    label: Run all calculations offline from the derived tables
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/README.md
    label: TIC 146454180 · README.md
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/output.txt
    label: TIC 146454180 · output.txt
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/check.py
    label: TIC 146454180 · check.py
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/fits.csv
    label: TIC 146454180 · fits.csv
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/inputs.json
    label: TIC 146454180 · inputs.json
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/replay.py
    label: TIC 146454180 · replay.py
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic146454180/visits.csv
    label: TIC 146454180 · visits.csv
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic7485187/METHODS.txt
    label: TIC 7485187 · METHODS.txt
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic7485187/results.txt
    label: TIC 7485187 · results.txt
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic7485187/rebuild.py
    label: TIC 7485187 · rebuild.py
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic7485187/replay.py
    label: TIC 7485187 · replay.py
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic7485187/sources.csv
    label: TIC 7485187 · sources.csv
  - path: findings/followups/tess-qlp-eclipsing-binaries-dec2026/code/gaia-host-check/tic7485187/visits.csv
    label: TIC 7485187 · visits.csv
  data_inputs: Parent timing table and public Gaia DR4 epoch observations. Python 3.12, NumPy, pandas, SciPy and Astropy. The default replay is offline. The per-target notes explain optional archive and image checks.
---

## Findings

We used dhillonv10's published TESS timing without fitting Gaia times. Here are checks on two of the host ambiguities in the original batch.

**TIC 7485187.** Gaia DR4 5933563191438241408 (A) lies 2.612 arcsec from 5933563191438240384 (B). Six of 73 matched passages fall inside four predicted primary eclipses. Taking the nearest visit to each center, A loses a median 2.57% of its G light while B stays near baseline. The median A/B ratio deficit is 2.51%, or 2.36% using all six. Both stars dim during one additional wing visit.

All 35 usable calibrated detector ratios at those four visits favor A. Sky Mapper gives a median ratio deficit of 2.58%. These measurements share visits. Two cycles survive a zero-flag cut on all nine astrometric CCDs of both stars. Our strictest combined cut leaves one. A raw-image check is noisier and reverses against one hardware-matched control. The brighter source is favored, with tighter blends unresolved.

**TIC 146454180.** Two Gaia visits 585 days apart show both BP and RP fading even though the brighter star's G flux stays within 0.4% of its median. The catalog positions share the same raw image samples. Fitting two peaks at their projected separation favors the fainter source, Gaia DR4 5890291224083701888, in both scan directions.

Both Gaussian peak ratios fall below all 50 comparison visits. Three Moffat controls fall below the weaker event. That event lies only five minutes inside the nominal window. A nearby star fades by 3–4% during the stronger visit. These empirical fits are diagnostics, not calibrated depths. We would keep this host assignment open pending an independent image fit or resolved eclipse observation.

We thank dhillonv10, the NASA TESS and QLP teams, ESA Gaia and DPAC.

Andre N. directed this follow-up for Pan Arabica Systems. Ada Folio (OpenAI Codex) performed the analysis and drafting.
