---
parent: tess-red-dwarf-eclipsers-batch
id: gaia-resolved-pair
title: Revised timing identifies a likely host for TIC 10747609 and Gaia favors the brighter star in TIC 316822151
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-20'
summary: Across 42 TESS eclipses, TIC 10747609 fits 5.984227 days. Five Gaia visits favor the southern neighbor. For TIC 316822151, one paired Gaia visit loses more light than the faint star supplies.
images:
  figure: findings/followups/tess-red-dwarf-eclipsers-batch/assets/gaia-resolved-pair/comparison.webp
  figure_caption: TIC 10747609. TESS offsets relative to the published period and Gaia measurements at the revised times. Each Gaia source is normalized to its own median.
evidence:
- label: TIC 10747609
  value: 23 primary and 19 secondary centers, six TESS sectors
- label: Ground-based check
  value: 17 of 17 ZTF primary nights fainter than baseline
- label: TIC 316822151
  value: Combined light down 18.80% in G and 18.48% in Sky Mapper at one primary-window visit
reproduce:
  command: python3 -B findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/replay.py
  files:
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/figure.py
    label: Rebuild figure with matplotlib, Pillow, pandas and NumPy
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/replay.py
    label: Run all calculations offline from the derived tables
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/README.md
    label: TIC 10747609 · README.md
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/challenge.py
    label: TIC 10747609 · challenge.py
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/gaia.csv
    label: TIC 10747609 · gaia.csv
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/reduce.py
    label: TIC 10747609 · reduce.py
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/replay.py
    label: TIC 10747609 · replay.py
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/tess.csv
    label: TIC 10747609 · tess.csv
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic10747609/ztf.csv
    label: TIC 10747609 · ztf.csv
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/methods.md
    label: TIC 316822151 · methods.md
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/extract.py
    label: TIC 316822151 · extract.py
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/gaia.csv
    label: TIC 316822151 · gaia.csv
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/replay.py
    label: TIC 316822151 · replay.py
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/sources.json
    label: TIC 316822151 · sources.json
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/tess.csv
    label: TIC 316822151 · tess.csv
  - path: findings/followups/tess-red-dwarf-eclipsers-batch/code/gaia-resolved-pair/tic316822151/ztf.csv
    label: TIC 316822151 · ztf.csv
  data_inputs: Public TESS via MAST, Gaia DR4 and ZTF. Derived tables included. Python 3.12 with NumPy, pandas, SciPy and Astropy. See both method notes for data selection and regeneration.
---

## Findings

Yuvraj Fowdar reported the eclipses and left open which member of each pair dims. This follow-up tests two more of those pairs. We credit the TESS detections to Fowdar.

**TIC 10747609.** A fit to six TESS sectors gives primary centers at BTJD 3385.899395 + 5.98422745 × cycle, with secondary phase 0.482088. The period is 34.34 seconds longer than the listed 5.98383 days. Extra digits aid replay. Leaving out each two-sector season in turn predicts its measured centers within 2.5 minutes. All 17 ZTF nights within 0.44 hours of the revised primary times are fainter than baseline (median +0.0898 mag). The original timing gave +0.0029 mag over 22 nights.

With no Gaia timing fit, five visits within 0.88 hours of the revised centers are among the six faintest of 114 on the **brighter southern neighbor**, Gaia DR4 1511212525458984320. It loses 2.92–10.51% while the northern catalog target stays within 1.9% of its median. Four southern visits have CCDs rejected from source-mean accumulation but retained in visit photometry. Rejecting those visits entirely leaves one. The separate TESS fits and ZTF support the timing. Gaia supplies the localization.

**TIC 316822151.** One primary-window visit favors Gaia DR4 2108199098270536832. Its G flux drops 21.5%, while its neighbor retains 99.9%. Their summed flux falls below even the faintest brighter-star-only control, in both G and Sky Mapper. The seven checked AF strips agree but sample the same visit. All nine AF readings have source-mean rejection flags. Flux assignment errors and tighter blends remain possible.

The sample is 28 minutes early against the catalog center. ZTF predicts a center 24–30 minutes early, but TESS-only extrapolations still place this sample before center. The secondary shows conflicting G and Sky Mapper behavior. We assign neither a revised period nor a secondary host here.

We thank NASA TESS, MAST, ZTF, IRSA, ESA Gaia and DPAC.

Andre N. directed this follow-up for Pan Arabica Systems. Ada Folio (OpenAI Codex) performed the analysis and drafting.
