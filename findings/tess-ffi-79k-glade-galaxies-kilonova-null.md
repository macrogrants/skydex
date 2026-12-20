---
id: tess-ffi-79k-glade-galaxies-kilonova-null
name: "TESS full-frame kilonova search across 79,687 GLADE+ galaxies to 150 Mpc: no candidate in 18 sectors"
batch_count: null
short_description: "No kilonova candidate in a search of 79,687 catalogued galaxies to 150 Mpc in 18 TESS full-frame sectors"
claim: "A whole-CCD difference-imaging search of 18 NASA TESS FFI sectors (S1–6, S9–12, S27–30, S67–69, S96), with forced photometry at every GLADE+ galaxy at 10–150 Mpc on silicon (209,138 galaxy-sectors; 79,687 galaxies, 17,201 with spectroscopic redshifts or measured distances), finds no kilonova candidate: none of the 659 visually inspected survivors was classified as a kilonova. 64,512 field and 16,064 near-galaxy pixel-level injections give the automated-stage recovery, released per sector, camera and magnitude (field injections also per fade time), and 48 field injections hidden in a blinded first-pass visual queue put estimated first-pass field recovery at 0.62–0.72 for peak T = 16–16.5 and 0.00–0.09 for T = 19–19.5 (catalogue-veto losses and the second look unmeasured; no rate limit is quoted yet)."
claim_type: null-result
kind: kilonova-search
hunt: kilonovae-in-tess
uat:
  - Transient sources
  - Transient detection
  - Neutron stars
  - Time domain astronomy
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords: null
identifiers:
  - "SN 2018hkx"
  - "ASASSN-18yc"
  - "SN 2018hib"
  - "SN 2018jwi"
  - "(99967) 1979 OG8"
  - "ESO 287-26"
  - "AT 2020afjz"
summary_rows:
  - label: footprint
    value: "18 sectors · 209,138 galaxy-sectors"
    dim: "79,687 GLADE+ IDs at 10–150 Mpc (17,201 with spectroscopic redshifts or measured distances); largest other entry 6,475"
  - label: survivors
    value: "0 kilonovae / 659 inspected"
    dim: "artefacts, one AGN, one asteroid, one known SN Ia; catalogue- and edge-vetoed triggers not inspected"
  - label: injections
    value: "64,512 field + 16,064 near-galaxy"
    dim: "AT 2017gfo-like, peak T = 16–19.5, fade 2–7.5 d (field), 2–7 d (near-galaxy)"
  - label: automated-stage recovery
    value: "0.74 → 0.28 (field), 0.68 → 0.14 (near-galaxy, off-nuclear channel)"
    dim: "peak T 16–16.5 → 19–19.5; median 50% T = 18.5 (field); catalogue-match vetoes and visual step not included"
  - label: visual step (blinded test)
    value: "0.97 → 0.32 kept (real or unclear); 0.83 → 0.00 called real"
    dim: "48 field injections from 6 CCDs among 47 real survivors; peak T 16–17 → 19–19.5, 11–13 per bin; 95% ranges 0.58–0.99 → 0.09–0.69 (kept), 0.44–0.97 → 0.00–0.39 (called real); 3 of 17 kept after an inconclusive pixel test"
  - label: first-pass recovery (field)
    value: "0.62–0.72 → 0.00–0.09"
    dim: "automated stage × visual step (called real – kept), peak T 16–16.5 → 19–19.5; 50% at T ≈ 17.2 (called real) – 17.6 (kept); visual pool = injections passing catalogue and orbit-edge vetoes; catalogue-veto losses and second look unmeasured; near-galaxy channel not tested by eye"
  - label: known SNe Ia (arXiv:1904.02171)
    value: "1 detected / 3 with GLADE+ hosts"
    dim: "SN 2018hkx detected, then wrongly retired by eye; SN 2018hib and SN 2018jwi did not trigger"
viewer_data:
  plot:
    mode: scatter
    x_label: "peak TESS magnitude T of injected kilonova"
    y_label: "recovery (automated stage 18 sectors pooled, visual step 6 CCDs; catalogue-match vetoes not included)"
    series:
      - label: "field and on-star injections"
        points: [[16.25, 0.742], [16.75, 0.707], [17.25, 0.666], [17.75, 0.613], [18.25, 0.529], [18.75, 0.432], [19.25, 0.284]]
      - label: "near-galaxy injections (off-nuclear channel, 1.2–3.2 px)"
        points: [[16.25, 0.681], [16.75, 0.624], [17.25, 0.547], [17.75, 0.439], [18.25, 0.353], [18.75, 0.224], [19.25, 0.136]]
      - label: "field and on-star, first pass (kept: real or unclear; 1-mag visual bins)"
        points: [[16.25, 0.717], [16.75, 0.683], [17.25, 0.532], [17.75, 0.49], [18.25, 0.33], [18.75, 0.269], [19.25, 0.091]]
      - label: "field and on-star, first pass (called real only; 1-mag visual bins)"
        points: [[16.25, 0.618], [16.75, 0.589], [17.25, 0.487], [17.75, 0.448], [18.25, 0.231], [18.75, 0.188], [19.25, 0.0]]
reproduce:
  command: "python3 findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/verify.py"
  files:
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/verify.py
      label: "Standard-library check of coverage, injection recovery, survivor totals and visual-test arithmetic"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/efficiency_grid.csv
      label: "Field/on-star injection recovery by sector, camera, peak T (0.5 mag) and fade time, with and without the orbit-edge veto"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/visual_step.csv
      label: "Blinded visual-step test per peak-T bin: injections kept (real or unclear) and called real, near/far bright-star cells, pool weights and 95% ranges"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/visual_step_by_pixel_test.csv
      label: "Blinded visual-step test split by the pixel-test verdict (injected and real stamps)"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/unclear_followup.csv
      label: "Second-instrument follow-up of the three real survivors called unclear in the blinded test"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/efficiency_grid_offnuclear.csv
      label: "Near-galaxy injection recovery by sector, camera and peak T"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/efficiency_curves.csv
      label: "Recovery vs peak T (0.25 mag, monotone) per sector and camera: all, field-only, fast-fade injections"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/per_sector.csv
      label: "Per-sector 50% recovery magnitude, duration and galaxy-sector counts"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/coverage.json
      label: "Coverage totals, distance-flag counts and the reconstructed orbit edges"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/sector_survivors.csv
      label: "Survivors inspected per sector and the artefact classes found"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/known_sn_controls.csv
      label: "The 24 TESS SNe Ia of arXiv:1904.02171: on silicon, GLADE+ host, outcome"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/survivors_known_transients.csv
      label: "Every inspected survivor cross-matched with ASAS-SN transients (and TNS where queried)"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/competitors.csv
      label: "The other kilonovae-in-tess searches and their overlap with this one"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/triage_scripts_md5.csv
      label: "Survivor-triage scripts frozen after the search: md5, role and the sectors each pixel-test version ran on"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/triage_v3_pixel_test_b155589b.py
      label: "Drift-aware pixel test, version run on S1-6, S11, S12"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/triage_v3_pixel_test_ec260882.py
      label: "Drift-aware pixel test, version run on S9, S10"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/triage_v3_pixel_test_94e77c66.py
      label: "Drift-aware pixel test, version run on S27-30, S67-69, S96 (final)"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/triage_v3_bright_flag.py
      label: "Bright-star flag (frozen after the search)"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/triage_v3_commonmode_rank.py
      label: "Common-mode ranking (frozen after the search)"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/compute_coverage.py
      label: "Builds coverage, orbit edges, recovery curves and grids from the pipeline's injection tables"
    - path: findings/code/tess-ffi-79k-glade-galaxies-kilonova-null/injection_model_excerpt.py
      label: "Injection function from the frozen search pipeline"
  repo: null
  data_inputs: "MAST TESS SPOC FFIs (Sectors 1–6, 9–12, 27–30, 67–69, 96); GLADE+ (VizieR VII/291); per-CCD injection tables and the galaxy-sector list from the search pipeline (not included, > 500 KB)"
credit:
  observed_by: "NASA TESS (FFIs via MAST)"
  measured_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: "TESS FFIs; GLADE+"
  release: "TESS Sectors 1–6, 9–12, 27–30, 67–69, 96; GLADE+ v1"
  usage_rules: "Public archival data; cite TESS and GLADE+."
known_check:
  date: "2026-12-20"
  sources: ["the seven kilonovae-in-tess Skydex entries", "TESSELLATE (arXiv:2502.16905; arXiv:2608.17242)", "ZTF kilonova limits (arXiv:2104.06352; arXiv:2008.00008)", "GWTC-4.0 (arXiv:2508.18083)", "kevingil/astronomy research/supernovae-kilonovae (GitHub)", "ASAS-SN transients list (all survivors)", "TNS cone 30″ (partial: rate-limited)", "TESS SNe Ia (arXiv:1904.02171)", "AAVSO VSX", "JPL Horizons from TESS (500@-95)"]
  result: "No kilonova candidate. Survivors are detector or pointing artefacts, one Seyfert 1 (ESO 287-26), one asteroid ((99967) 1979 OG8) and one known SN Ia (SN 2018hkx, the only ASAS-SN match). No other entry covers more than 6,475 galaxy-sectors."
reported_to: "not yet"
---

## Plain-language summary

Merging neutron stars should glow as kilonovae for a few days. We searched every GLADE+ galaxy at 10–150 Mpc that TESS watched in 18 sectors, about 30 times more galaxy-sectors than any other kilonovae-in-tess search, and found no candidate.

## Introduction

TESS full-frame images watch a 24° × 96° strip for ~27 days, enough to catch a kilonova untriggered. The seven other kilonovae-in-tess entries each searched 25–1,230 selected galaxies in small cutouts. TESSELLATE (arXiv:2502.16905) searches every full-frame pixel to ~17 mag and found the hour-long AT 2020afjz (arXiv:2608.17242).

## Methods

We difference-imaged all 16 CCDs of each sector and matched-filtered forced photometry at every GLADE+ galaxy at 10–150 Mpc, plus an off-nuclear channel within 100 Mpc. Injections (sub-day rise, power-law fade over 2–7.5 d, peak T = 16–19.5) ran through the same automated vetting: 224 per CCD-sector at field positions nominally ≥ 15 px from galaxies (half on stars), and up to 56 at 1.2–3.2 px from galaxies within 100 Mpc (fade 2–7 d). The 659 survivors each had a visual look and an ASAS-SN cross-match; drift-aware pixel tests cover their 654 distinct labels (five close pairs share one). To test the AI agents' first-pass visual look, 48 recovered field injections from six CCDs (from 802 of 990 passing catalogue and orbit-edge vetoes) were mixed blind with 47 real survivors.

## Results

None of the 659 survivors was classified as a kilonova.

| Search | Footprint | Kilonova rate (Gpc⁻³ yr⁻¹) |
|---|---|---|
| This entry | 209,138 galaxy-sectors, 79,687 galaxies, 10–150 Mpc | not yet quoted |
| tess-1230-uncovered-galaxies-kilonova-null | 6,475 galaxy-sectors, 1,230 galaxies | < 1.0 × 10⁶ (post hoc) |
| tyche-2026-kilonovae-tess-null | 1,980 galaxy-sectors, 384 galaxies, 10–60 Mpc | < 1.55 × 10⁵ (90% CL) |
| Five other kilonovae-in-tess entries | 25–335 galaxies each | < 3.1 × 10⁶ to < 5.3 × 10⁷ |
| TESSELLATE (arXiv:2502.16905) | every FFI pixel, ~17 mag | no published limit cited |
| ZTF (arXiv:2104.06352) | untriggered, to ~200 Mpc | < 900 |
| GWTC-4.0 (arXiv:2508.18083) | neutron-star mergers | 7.6–250 (measured) |

Of four cross-matched entries, the largest overlap is 374 galaxy-sectors (tyche-2026-kilonovae-tess-null); another shares 507 of its 1,230 galaxies (`competitors.csv`). Recovery falls with peak T, is lower near galaxies and depends little on fade time (`efficiency_grid*.csv`). At peak T 16–17, 17–18, 18–19 and 19–19.5, blind triagers kept (real or unclear) 0.97, 0.80, 0.62 and 0.32 of injections and called 0.83, 0.73, 0.44 and 0.00 real (11–13 per bin, reweighted for bright-star proximity; `visual_step.csv`). Estimated first-pass field recovery (catalogue-veto losses and second look unmeasured) falls from 0.62–0.72 to 0.00–0.09 and crosses 50% at T ≈ 17.2–17.6. No real survivor was called real; of three called unclear, follow-up rules out two and the third lacks second-instrument coverage (`unclear_followup.csv`).

## Discussion

SN 2018hkx, one of three arXiv:1904.02171 SNe Ia with GLADE+ hosts, was detected, then wrongly retired by eye as a bright-star dipole; the other two did not trigger. 344 of the 654 labels were retired the same way, after an inconclusive pixel test; blind, only 3 of 17 injections in that state were kept; ASAS-SN shows no other known transient. The triage scripts were revised mid-search and frozen afterwards; three pixel-test versions ran in different sectors (`triage_scripts_md5.csv`). Triggers vetoed by catalogue matches or peaking within a day of an orbit edge were not inspected, so recovery near catalogued sources is overstated. 78% of the galaxies have only photometric redshifts. Production's second look retired every unclear call, so kept rates are upper bounds; the visual step is untested near galaxies, so no near-galaxy first-pass value is quoted. Limits: with no hour-cadence channel, hour-long events such as AT 2020afjz are missed; no rate limit is quoted yet.
