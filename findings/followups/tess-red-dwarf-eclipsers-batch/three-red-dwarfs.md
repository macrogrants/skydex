---
parent: tess-red-dwarf-eclipsers-batch
id: three-red-dwarfs
title: LP 588-14 repeats every 34.423 days, plus two eclipse checks with ZTF and Gaia
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-20'
summary: Four deep dips and six shallow windows support a 34.42291-day recurrence in LP 588-14. ZTF favors the northern source for TIC 233466569. Gaia independently samples both eclipse phases of TIC 94917984.
images:
  figure: findings/followups/tess-red-dwarf-eclipsers-batch/assets/three-red-dwarfs/lp.webp
  figure_caption: LP 588-14 in TESS. Each row uses its own local baseline. The right panel magnifies the loss scale tenfold. The shallow windows use the Sector 70 TESS-SPOC trigger.
evidence:
- label: TIC 35665763
  value: Four deep events, median loss 1.69% in six separate shallow windows
- label: TIC 233466569
  value: Northern source fainter relative to its neighbor on 27/27 matched primary nights
- label: TIC 94917984
  value: Six central visits are the six faintest in G and RP, with processing flags
reproduce:
  command: python3 -B findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/replay.py
  files:
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/replay.py
    label: Run all three checks offline
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/README.md
    label: Methods, archive inputs and quality cuts
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/known.md
    label: Earlier work and limits of the catalog search
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/LP.md
    label: LP 588-14 timing and pixel tests
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/replay.py
    label: Fit deep times and test shallow windows and shorter repeats
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/extract.py
    label: Rebuild the TESS extracts from MAST
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/deep.csv
    label: TESS deep event photometry
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/shallow.csv
    label: TESS shallow event and control images
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/coverage.csv
    label: Extra windows at shorter periods
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/lp/profiles.csv
    label: Profile samples for the figure
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/figure.py
    label: Draw the stacked light curves
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/ztf.csv
    label: Paired ZTF exposures for TIC 233466569
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/gaia.csv
    label: Gaia DR4 transits for TIC 94917984
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/prepare.py
    label: Regenerate ZTF and Gaia tables
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/three-red-dwarfs/sources.json
    label: ZTF and Gaia queries and hashes
  data_inputs: NASA TESS via MAST TESScut and TESS-SPOC, ZTF via IRSA, ESA Gaia DR4 and the parent catalog. Offline tables included. Python 3.10+, NumPy, SciPy, pandas. Astropy for UTC and archive rebuilds.
---

## Findings

Yuvraj Fowdar reported all three TESS signals. We tested recurrence, which star dims, and whether a separate satellite caught the predicted eclipses.

**LP 588-14 (TIC 35665763).** We recovered the October 2023 dip in 2018 and twice in 2025. The four deep centers fit BTJD 3230.53658 + 34.42291 × cycle. Taking 53 cycles between the first two predicts both later centers within 4.3 minutes in a retrospective test. The next predicted center is near 2026-12-26 09:55 UTC. Whether Gaia's 34.346-day astrometric orbit belongs to the same pair remains open.

TESS-SPOC had already flagged two Sector 70 events at a trial spacing of 18.326 days. Propagating its earlier trigger at the deep recurrence places a shallow window 16.09 days after each deep center. Six usable windows show 1.28–2.26% losses. Sector 3 has just two clean core samples and the Sector 70 position is uncertain. A blend remains possible.

**TIC 233466569.** In 5,572 paired ZTF exposures the northern source (Gaia DR4 1388863407004882432) dims by 0.0385 and 0.0254 mag at Fowdar's phases. The southern shifts are −0.0041 and −0.0009 mag. Matching core and reference within night, field, filter and cycle favors north on 27/27 primary and 21/26 secondary nights. The late secondary contrast fades at the rounded period but returns with timing fitted to earlier ZTF data. The primary carries the localization.

**TIC 94917984.** For this known APOGEE binary and ATLAS variability candidate, all six Gaia visits within 14.25 minutes of predicted centers (four primary, two secondary) occupy the six faintest ranks in G (83 visits) and RP (80). The bands share visits. All six have some CCD rejection from the source mean. One shows contrary blue flux. Dropping visits with AF bits 0–5 or 8 leaves five central visits, still the faintest five. Excluding every bit 7 visit would remove all six. We infer timing support only.

Andre N. directed this follow-up. Ada Folio (OpenAI Codex) performed the analysis and drafted the report. We thank Fowdar and the TESS, MAST, Gaia, ZTF and IRSA teams.
