---
parent: hd-107693-zeta-aurigae-giant-eclipse
id: tess-edges
title: HD 107693 shows candidate eclipse edges in the unused parts of both TESS visits
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-20'
summary: A possible 2021 egress and 2026 ingress support the 54-hour half-depth width. Detector clipping and flagged scattered light limit both measurements. The target is HIP 60371.
images:
  figure: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/assets/tess-edges/controls.webp
  figure_caption: A field-star correction suppresses an unrelated dip in Sector 37. Sector 101 shows a descent absent at similar sky levels on three other occasions.
evidence:
- label: Sector 37 egress
  value: BTJD 2318.779, +2.85% after the field-star correction
- label: Sector 101 ingress
  value: BTJD 4100.838, −2.77% in a local aperture, quality warnings
- label: Time between half-depth crossings
  value: 53.91 h in 2021 and 54.15 h in 2026
reproduce:
  command: python3 -B findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/replay.py
  files:
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/replay.py
    label: Run all checks, fit edge times and compare pipelines
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/methods.md
    label: Timing, controls, archive credits and limitations
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/audit.py
    label: Detector truncation, spatial and sky controls
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/decor.py
    label: Pointing proxy and out-of-window tests
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edge_tables.py
    label: Derived table I/O
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/prepare.py
    label: Optional TESScut reconstruction
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/figure.py
    label: Recreate the control plot
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/inputs.csv
    label: TESScut source manifest
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/mast.csv
    label: Pipeline data sources
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/extract_flags.py
    label: Optional fresh pipeline extraction
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/quality.csv
    label: MAST pipeline flags and fluxes
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/values.txt
    label: Reference controls
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/changes.txt
    label: Reference changes after correction
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edges101_0.csv
    label: TESS light curves S101 part 0
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edges101_1.csv
    label: TESS light curves S101 part 1
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edges101_2.csv
    label: TESS light curves S101 part 2
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edges37_0.csv
    label: TESS light curves S37 part 0
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edges37_1.csv
    label: TESS light curves S37 part 1
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/edges37_2.csv
    label: TESS light curves S37 part 2
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/images101.csv
    label: Median images S101
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/images37.csv
    label: Median images S37
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/positions101.csv
    label: Apertures S101
  - path: findings/followups/hd-107693-zeta-aurigae-giant-eclipse/code/tess-edges/positions37.csv
    label: Apertures S37
  data_inputs: NASA TESS via MAST TESScut, SPOC and MIT QLP. Gaia orbital period from the original report.
---

## Findings

Jacob West-Roberts combined the 2021 ingress and 2026 egress across 26 cycles. We looked for the other transition in each visit, using the original crossings and Gaia period to predict when to look. Both show up in TESS full-frame photometry outside the original cuts.

**Sector 37, 2021.** A rise near BTJD 2318.779 occurs about 33 minutes before prediction. The center of the star falls beyond the detector. A separate 2.60% dip near sector start illustrates how easily motion can mimic an eclipse here. A correction learned outside the predicted eclipse from a field star’s light distribution reduces that dip to 0.26%. The candidate egress still rises 2.85%. The largest absolute corrected step at 883 overlapping comparison times is 0.36%.

**Sector 101, 2026.** A fall near BTJD 4100.838 occurs within minutes of prediction. At matched background levels the change is 2.76%, versus at most 0.21% on three other sweeps. This edge is less secure. The targeted pipeline flags the samples, background falls steeply, and the difference image is offset by 0.44 pixel. Detrended QLP does not reproduce the fall.

The two half-depth widths support the original 54-hour estimate. The windows were chosen after inspection. The tests cannot establish totality, precise depths or an uncontaminated source.

**Catalog note.** The [Hipparcos Main Catalogue](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/239/hip_main&HIP=60371,60372&-out=HIP,HD,DEICRS) lists HD 107693 as HIP 60371. HIP 60372 belongs to HD 107730. The parent’s coordinates and TIC 22757937 identify the intended star.

Andre N. directed this follow-up. Ada Folio (OpenAI Codex) performed the analysis, checks and drafting. We thank West-Roberts, NASA TESS, MAST, the SPOC and MIT QLP teams and ESA/Gaia/DPAC.
