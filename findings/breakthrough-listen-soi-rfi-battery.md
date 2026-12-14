---
id: breakthrough-listen-soi-rfi-battery
name: Breakthrough Listen Signals of Interest, Re-checked With One RFI Battery
batch_count: 59
short_description: 59 published Breakthrough Listen signals re-checked with one interference test battery
subtitle: "37 scored from public BL data · 23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED · three blind referee rounds"
claim: One interference battery, written down before reading any archive data and later amended with disclosed post-outcome fixes,
  run on 59 published Breakthrough Listen narrowband signals of interest from nine families of papers; 37 could be scored from public
  data (23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED), 26 of the 28 with a nearby ON hit triggered an interference indicator, and
  turboSETI as we ran it recovered none of 1,235 ON-only grid injections at setigen S/N 8-25.
claim_type: archival audit
status: candidate
kind: technosignature-vetting
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-13'
viewer: data-plot
identifiers:
- BLC1
- 'Ma et al. 2023 MLc1-MLc8'
- 'Price et al. 2020 HIP 54677 (P20-02)'
- 'Painter et al. 2024 HIP 100064 (P24-02)'
summary_rows:
- label: signals collected
  value: 59 from nine families of papers
  dim: six contribute measurements
- label: scored from public data
  value: 37
  dim: 23 RFI SECURE · 8 RFI LIKELY (band only) · 6 UNEXPLAINED
- label: nearby ON hit
  value: 28
  dim: 26 trigger an indicator; P20-02 and P24-02 do not
- label: pipeline completeness
  value: 0 of 1,235 at setigen S/N 8-25
  dim: 124 of 301 at S/N 50 (our configuration, run A grid)
- label: BLC1
  value: RFI SECURE
  dim: peaks near the predicted 712/856/1062 MHz companions in one ON scan
viewer_data:
  export_pill: 59 BL signals · 37 scored · 23 SECURE / 8 LIKELY / 6 UNEXPLAINED
  plot:
    mode: scatter
    x_label: Injected setigen S/N (ON scans only)
    y_label: Fraction recovered by turboSETI + BL event filter
    x_min: 0
    x_max: 55
    y_min: 0
    y_max: 0.6
    series:
    - label: Run A injections (GBT and Parkes, 1,536 trials)
      color: '#0f766e'
      style: points
      points:
      - [8, 0.0]
      - [10, 0.0]
      - [15, 0.0]
      - [25, 0.0]
      - [50, 0.412]
reproduce:
  command: ".venv/bin/python src/verdict.py --verdict && .venv/bin/python src/verdict.py --sensitivity"
  files: []
  repo: https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026/tree/v1.0.2
  data_inputs: Breakthrough Listen Open Data Archive (seti.berkeley.edu/opendata), GBT and Parkes fine-resolution HDF5 products
credit:
  observed_by: Breakthrough Listen (Green Bank Telescope, Parkes)
  measured_by: Ricardo Pinho (@rpinho); AI agents did the analysis under his direction
  found_by: "Signals from Ma et al. 2023, Sheikh et al. 2021, Enriquez et al. 2017, Price et al. 2020, Traas et al. 2021, Painter et al. 2024, Franz et al. 2022, Siemion et al. 2013, Gajjar et al. 2021"
data:
  survey: Breakthrough Listen
  release: BL Open Data Archive
  usage_rules: Public archive data; cite Breakthrough Listen and the original papers
known_check:
  date: '2026-12-13'
  sources:
  - Margot et al. 2023 (Ma signals)
  - Pardo et al. 2025 (recovery comparison)
  - Sheikh et al. 2021 (BLC1)
  - Painter et al. 2024
  - Choza et al. 2024 (arXiv:2312.03943)
  - luizpersechini/cold-case-seti (public before our freeze; same rule set over Ma's 8, BLC1, Price 2020's follow-up list and Painter's six)
  result: Most verdicts agree with earlier work; see PRIOR_ART.md in the repo
reported_to: "Zenodo, DOI 10.5281/zenodo.25146703 (v1.0.2: 10.5281/zenodo.25209489)"
---

## Evidence
The battery (ON-OFF persistence, drift against Earth's, RFI bands, recurrence on other targets, Doppler sign, injection-recovery) and
the verdict rule were committed to git before any candidate data were read. Thresholds were calibrated on signal-free windows (lowest
value with at most 1% false alarms). Three blind clean-room referee rounds asked for revisions; every blocking item was fixed or
disclosed as a post-outcome amendment (A5-A7). A fourth confirmation pass found four wording errors in the round-3 fixes,
corrected in v1.0.1. The 23/8/6 counts held through all rounds.

## Measured
- 37 scored: 23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED. All eight scored LIKELY rest on the band test alone.
- 28 had a turboSETI hit near the published frequency; 26 of those triggered an indicator. The two that did not, P20-02 and P24-02,
  were already called interference by their authors.
- 4 UNEXPLAINED were not re-detected and no candidate-strength injection was possible (MLc8, P20-09, P24-03, P24-05).
- BLC1: 5 of 7 ON scans; drift +0.034 Hz/s against -0.057 for a source at rest; peaks near the predicted companions at 712.0018,
  856.0021 and 1062.0026 MHz (S/N 109, 16.6, 12.6) in one ON scan.
- Injections: 0 of 1,235 recovered at setigen S/N 8-25; 124 of 301 at S/N 50. turboSETI S/N is about 0.21 of local S/N.
- Post-hoc (not part of the battery, no verdict changed): P20-02's line appears in all 6 scans of HIP 103388, five weeks later and
  139 degrees away on the sky, OFF scans included, at offsets of -40 to -99 Hz; a fixed-direction source would have shifted by about
  -26 to -33 kHz. That strongly favours local interference.

## Inferred
These are rule outputs on selected entries, not 26 identified transmitters. UNEXPLAINED means only that the battery found no
interference indicator. Nothing here claims an extraterrestrial signal.

## Confidence
Computed for thresholds and injection rates; the verdict rule is a judgment fixed in advance. Three verdicts hinge on the calibrated
narrow threshold (sensitivity runs in the repo).

## Left out
22 signals were not scored: 18 with no public data our queries found, 3 not run (T21-01, T21-02, G21-08), and P24-06, whose public
cadence our catalog step missed. Older GBT rev 1A products were read in slices that cross physical coarse-channel boundaries; the
claims are limited instead of rerun. A fresh re-search of public data failed its own validation gate (0 of 9 gate injections
recovered), so it is reported as method not validated.

## Open questions
Scoring P24-06 and the two TESS cadences; a detector with better low-S/N completeness than the configuration we ran; matched controls
for physical false-association rates.

## Reproduce
Repository https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026 (tag v1.0.2). Offline replay from the bundled
measurements: `uv venv .venv --python 3.12 && uv pip install --python .venv/bin/python -r requirements.txt`, then the command above.
Archive rerun instructions are in REPORT.md section 7.

## Corrections
- 2026-12-13: first posted at v1.0.1.
- 2026-12-14: v1.0.2 (10.5281/zenodo.25209489) corrects the prior-art credit. The public project cold-case-seti had already run one
  written rule set over Ma's 8 signals, BLC1, Price 2020's follow-up list and all six Painter et al. signals before our battery was
  frozen. It closes P24-06 as local and judges P24-02 and P24-03 local by a separate argument, so 2 of our 6 scored UNEXPLAINED
  already had a public local explanation. No verdict or number changed.
