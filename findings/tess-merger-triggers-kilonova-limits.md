---
id: tess-merger-triggers-kilonova-limits
name: "Kilonova limits from TESS at 37 merger-type GRBs and Einstein Probe X-ray flashes"
batch_count: 37
short_description: "No kilonova seen by TESS after 37 merger-like bursts; 211211A-like events would have been caught"
claim: >-
  TESS FFI difference imaging at 37 high-energy triggers that fell on TESS silicon while a sector was running finds no
  kilonova or new afterglow in the 0–10 days after any of them. The triggers are 6 Swift GRBs with T90 ≥ 2 s whose GCN
  circulars discuss extended emission or a merger origin, 3 Fermi GBM short GRBs with 5–10° errors (98 galaxies ≤ 150 Mpc
  in their error circles) and 27 Einstein Probe fast X-ray transients, plus GRB 230307A as a control. The pipeline
  recovers GRB 230307A as its only surviving signal and also picks up the published TESS detections of GRB 241030A and
  GRB 241030B. Kilonova + afterglow light curves like GRB 211211A or GRB 230307A injected at each trigger's own time and
  position would have been recovered 90% and 85% of the time; a bare AT2017gfo-like kilonova only 8% (M = −15) to 33%
  (M = −16), at 150 Mpc unless a distance is known.
claim_type: null-result
kind: kilonova search
uat:
  - Gamma-ray bursts
  - Transient detection
  - X-ray transient sources
  - Neutron stars
moving: false
hunt: kilonovae-in-tess

discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-20"

viewer: data-plot
images:
  cutout: null
  cutout_label: null

coords: null
identifiers: ["kilonovae-in-tess round 4", "TESS GRB control set (230307A, 241030A, 241030B)"]

summary_rows:
  - label: triggers on TESS
    value: "37 (6 Swift merger-type, 3 Fermi short, 27 EP, GRB 230307A)"
  - label: positions / cutouts
    value: "132 positions, 162 sector cutouts, 158 covering 0–10 d"
  - label: survivors after vetoes
    value: "1 = GRB 230307A afterglow (control)"
  - label: depth (5σ, 6 h)
    value: "T ≈ 18.2–19.9 (median 19.6)"
  - label: recovery at trigger time
    value: "211211A-like 90% · 230307A-like 85% · AT2017gfo M=−16 33% · M=−15 8%"
  - label: Rubin at 94 GRB/EP positions (Fink)
    value: "0 real alerts in 0–10 d"

viewer_data:
  plot:
    mode: timeseries
    x_label: "trigger date (year)"
    y_label: "TESS 5σ depth, 6 h stack (mag)"
    invert_y: true
    series:
      - label: "Einstein Probe FXTs"
        points: [[2024.463, 18.2], [2024.504, 18.87], [2024.747, 19.63], [2024.816, 19.32], [2024.83, 19.39], [2024.835, 19.23], [2024.843, 19.25], [2024.917, 19.19], [2025.022, 19.66], [2025.123, 19.85], [2025.249, 19.5], [2025.594, 19.65], [2025.646, 19.77], [2025.66, 19.18], [2025.676, 19.53], [2026.074, 19.6], [2026.14, 19.68], [2026.148, 19.61], [2026.331, 19.62], [2026.383, 19.71], [2026.424, 18.95], [2026.487, 19.58], [2026.498, 19.63], [2026.736, 19.64], [2026.786, 19.12], [2026.868, 18.53]]
      - label: "Swift merger-type GRBs"
        points: [[2020.126, 19.45], [2022.211, 19.54], [2024.816, 19.32], [2024.83, 19.34], [2025.591, 19.7], [2025.597, 19.91]]
      - label: "Fermi GBM short GRBs (median over galaxies)"
        points: [[2022.756, 19.57], [2025.548, 19.55], [2026.682, 19.27]]
      - label: "GRB 230307A (control)"
        points: [[2023.178, 19.83]]

reproduce:
  command: "python3 findings/code/tess-merger-triggers-kilonova-limits/a1_triggers.py && python3 findings/code/tess-merger-triggers-kilonova-limits/a2_targets.py && python3 findings/code/tess-1230-uncovered-galaxies-kilonova-null/run_v2.py tess_target_positions.csv results_grb4 cut_tgt4 && VER=v3 python3 findings/code/tess-1230-uncovered-galaxies-kilonova-null/tgt_analyze_par.py results_grb4 tess_target_positions.csv && python3 findings/code/tess-merger-triggers-kilonova-limits/a4_inject.py tess_target_positions.csv cut_tgt4 inj4 && python3 findings/code/tess-merger-triggers-kilonova-limits/a5_injsum.py && python3 findings/code/tess-merger-triggers-kilonova-limits/a6_table.py"
  files:
    - path: findings/code/tess-merger-triggers-kilonova-limits/tess_trigger_limits.csv
      label: "Per-trigger table: sectors, days covered, 5σ 6 h depth, recovery per injected model, native-cadence z at trigger"
    - path: findings/code/tess-merger-triggers-kilonova-limits/trigger_list_all.csv
      label: "All 422 triggers considered (public positions and times) with TESS coverage"
    - path: findings/code/tess-merger-triggers-kilonova-limits/tess_target_positions.csv
      label: "The 132 searched positions (trigger positions and catalogued galaxies)"
    - path: findings/code/tess-merger-triggers-kilonova-limits/tess_coverage_per_cutout.csv
      label: "Per-cutout coverage, depth and native-cadence check"
    - path: findings/code/tess-merger-triggers-kilonova-limits/trigger_time_injections.csv
      label: "Trigger-time injection results per position"
    - path: findings/code/tess-merger-triggers-kilonova-limits/rubin_fink_coverage.csv
      label: "Rubin alerts (Fink LSST cone search) at 94 GRB/EP positions, 0–10 d"
    - path: findings/code/tess-merger-triggers-kilonova-limits/a1_triggers.py
      label: "Trigger list from GCN circulars, Swift GRB table and Fermi GBM catalogue; TESS coverage"
    - path: findings/code/tess-merger-triggers-kilonova-limits/a2_targets.py
      label: "Trigger positions and GBM error-circle galaxies to pipeline targets"
    - path: findings/code/tess-merger-triggers-kilonova-limits/a4_inject.py
      label: "Kilonova and kilonova+afterglow injections at the trigger time"
    - path: findings/code/tess-merger-triggers-kilonova-limits/a5_injsum.py
      label: "Injection summary"
    - path: findings/code/tess-merger-triggers-kilonova-limits/a6_table.py
      label: "Per-trigger limits table"
    - path: findings/code/tess-merger-triggers-kilonova-limits/a3b_fink.py
      label: "Rubin check via the Fink LSST API"
  repo: null
  data_inputs: "GCN circulars archive (gcn.nasa.gov/circulars/archive.json.tar.gz, 20 Dec 2026); Swift GRB table; HEASARC fermigbrst; TESS orbit times (tess.mit.edu); MAST TESScut 15×15 px cutouts; GLADE+ (VizieR VII/291); Fink LSST API. Pipeline: findings/code/tess-1230-uncovered-galaxies-kilonova-null/"

credit:
  observed_by: "NASA TESS (FFIs via MAST TESScut); triggers from Swift, Fermi GBM and Einstein Probe via GCN; Rubin alerts via Fink"
  measured_by: "Danielius Stasiulis, with AI assistance (Anthropic Claude) for code and analysis"
  found_by: "Danielius Stasiulis, with AI assistance (Anthropic Claude)"

data:
  survey: "TESS FFIs; Swift/BAT+XRT; Fermi/GBM; Einstein Probe WXT/FXT; Rubin LSST alerts (Fink)"
  release: "TESS Sectors 22–110; GCN circulars to #46518"
  usage_rules: "public archival data"

known_check:
  date: "2026-12-20"
  sources: ["GCN circulars (TESS reports for GRB 230307A #33453, GRB 241030A #38050/#38134, GRB 241030B #38158)", "earlier kilonovae-in-tess entries (round 1 covered T90 < 2 s Swift bursts and Fermi bursts with errors < 5°)", "Fink LSST statistics"]
  result: "No new optical transient at any trigger. The three TESS GRB detections recovered were already published by the TESS/TESSELLATE teams. One by-catch is published separately: ep261114a-tess-optical-flare."

reported_to: "not yet"
---

## Plain-language summary
When two neutron stars merge they can give off a short gamma-ray or X-ray burst and, over the following days, a kilonova glow. We checked every merger-like burst and Einstein Probe X-ray flash since 2018 that the TESS satellite happened to be watching, 37 in all, and found no kilonova. Fake events added to the real data show TESS would have caught a bright one like GRB 211211A almost every time, but not a fainter one like the 2017 kilonova.

## Introduction
This continues the `kilonovae-in-tess` hunt. Our earlier entry [`tess-1230-uncovered-galaxies-kilonova-null`](https://skydex.org/tess-1230-uncovered-galaxies-kilonova-null) covered short (T90 < 2 s) Swift GRBs and well-localised Fermi bursts. Two of the best kilonova cases, GRB 211211A and GRB 230307A, were long-duration bursts, so here we add merger-type long GRBs, poorly localised Fermi short GRBs and Einstein Probe fast X-ray transients.

## Methods
- **Triggers.** Built from the full GCN circular archive, the Swift GRB table and the HEASARC Fermi GBM catalogue. TESS coverage needs the position on silicon while a sector was running, 0 to +10 d (tess-point plus the MIT orbit-times table).
- **Search.** The unchanged earlier pipeline (TESScut cutouts, systematics regression, 1/2/6/12 h stacks, matched filters, the same v3 vetoes), plus a native-cadence check at the trigger position.
- **Injections.** At each trigger's own time and position: AT2017gfo-like kilonovae at peak M = −15 and −16, and kilonova + forward-shock afterglow models tuned to look like GRB 211211A and GRB 230307A.
- **Rubin.** Fink LSST cone searches at all GRB/EP positions since February 2026.

## Results
- 79 pipeline triggers fell in the 0–10 d windows. The only one surviving the vetoes is GRB 230307A's own afterglow at +0.33 d.
- At native cadence the pipeline recovers GRB 230307A (z = 67), GRB 241030A (z = 483) and GRB 241030B (z = 6), all previously reported TESS detections. No other trigger has a signal above z = 8, except EP261114a, which is a stellar flare (separate entry).
- Of the 37 triggers, 30 have TESS data at the trigger time itself. The recovery fractions for those are given above. Per-trigger values are in `tess_trigger_limits.csv`.
- Rubin: 94 positions checked; only EP260707a had alerts, and EP retracted that event.

## Discussion
- **Distances.** Most EP and GRB triggers have no redshift, so 150 Mpc is assumed. Some Swift bursts are at z > 1, where only an afterglow limit applies.
- **Coverage.** The search radius is 95″, so for the 12 EP transients with only 3′ WXT errors about a quarter of the error circle is searched.
- **Not done.** The ZTF alert check at the same positions could not be run (ALeRCE unavailable on 20 Dec), and Rubin sent no alerts between 15 July and 29 October 2026.
- **What would improve it.** Prompt TESS follow-up of the next LVK neutron-star merger, from 2027.
- **AI assistance.** Code, analysis and this text were produced with AI assistance (Anthropic Claude), under the direction of Danielius Stasiulis.
