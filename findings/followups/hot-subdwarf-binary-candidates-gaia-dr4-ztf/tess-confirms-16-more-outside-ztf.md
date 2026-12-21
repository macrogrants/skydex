---
parent: hot-subdwarf-binary-candidates-gaia-dr4-ztf
id: tess-confirms-16-more-outside-ztf
title: TESS confirms 10 more hot subdwarf candidates with Gaia-only periods (corrected from 16)
kind: follow-up
author: '@joce, with Claude (Anthropic)'
date: '2026-12-15'
summary: 'For stars without ZTF data, the frozen TESS test confirms 61 of 115 strong Gaia-only periods: 41 of 46 catalogued periods (the benchmark) and 16 stars with no published period. Corrected 2026-12-19: 10, not 16, are absent from Gaia DR4''s period tables.'
reproduce:
  command: python3 findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/tess-confirms-16-more-outside-ztf/25_tierA3_tess.py results/tierB.csv data/gaia_epoch data/tess results/tierA3_tess.csv 4 adaptive
  files:
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/tess-confirms-16-more-outside-ztf/tess_confirmed_16.csv, label: 'The new stars: ids, positions, periods, TESS sectors'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/tess-confirms-16-more-outside-ztf/tess_test_all_115.csv, label: 'All 115 stars tested, with per-sector p-values and phase offsets'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/tess-confirms-16-more-outside-ztf/25_tierA3_tess.py, label: TESS light curves and the frozen test}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/tess-confirms-16-more-outside-ztf/h08_a3_novelty.py, label: Catalogue checks}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/tess-confirms-16-more-outside-ztf/dr4_period_audit.csv, label: 'Correction of 2026-12-19: Gaia DR4 periods for every star, and which stars are still claimed'}
  data_inputs: Gaia DR4 EPOCH_PHOTOMETRY; TESS full-frame cutouts (MAST TESScut); VSX; SIMBAD; Gaia DR3 and DR4 variability tables.
plot:
  mode: phase
  x_label: Phase (P = 0.12445 d)
  y_label: Gaia G magnitude
  invert_y: true
  series:
  - label: TYC 3135-86-1, Gaia DR4 G (99 visits)
    color: '#1d4ed8'
    style: points
    points:
    - [0.0199, 11.3796, 0.0008]
    - [0.0199, 11.3792, 0.0009]
    - [0.0211, 11.3712, 0.0005]
    - [0.0274, 11.3677, 0.0008]
    - [0.0468, 11.3713, 0.0008]
    - [0.0523, 11.3674, 0.0009]
    - [0.0526, 11.3731, 0.0008]
    - [0.0549, 11.372, 0.0009]
    - [0.0569, 11.4056, 0.0101]
    - [0.0574, 11.3736, 0.001]
    - [0.0644, 11.3723, 0.0011]
    - [0.0793, 11.3537, 0.0018]
    - [0.0923, 11.3651, 0.0011]
    - [0.1061, 11.3702, 0.0024]
    - [0.114, 11.3611, 0.0006]
    - [0.114, 11.36, 0.0005]
    - [0.1308, 11.3593, 0.0017]
    - [0.134, 11.3729, 0.0008]
    - [0.1431, 11.3657, 0.0006]
    - [0.1534, 11.3693, 0.0083]
    - [0.1553, 11.3628, 0.0009]
    - [0.1832, 11.3575, 0.0013]
    - [0.1909, 11.362, 0.001]
    - [0.2104, 11.3672, 0.0012]
    - [0.2217, 11.3558, 0.0012]
    - [0.2339, 11.3619, 0.0009]
    - [0.2542, 11.3606, 0.001]
    - [0.2607, 11.3619, 0.0016]
    - [0.2644, 11.3741, 0.0152]
    - [0.2677, 11.3637, 0.0011]
    - [0.2772, 11.3562, 0.0009]
    - [0.2781, 11.3688, 0.009]
    - [0.2841, 11.3602, 0.0007]
    - [0.2933, 11.3653, 0.0011]
    - [0.2972, 11.3638, 0.0007]
    - [0.2988, 11.3535, 0.0016]
    - [0.3334, 11.3632, 0.0007]
    - [0.3362, 11.3684, 0.0065]
    - [0.3447, 11.3663, 0.0011]
    - [0.368, 11.3615, 0.0008]
    - [0.4037, 11.3665, 0.0006]
    - [0.4429, 11.3738, 0.0013]
    - [0.4522, 11.3747, 0.0008]
    - [0.4578, 11.3718, 0.001]
    - [0.4621, 11.3603, 0.002]
    - [0.4623, 11.3712, 0.0011]
    - [0.4679, 11.368, 0.0014]
    - [0.4702, 11.3718, 0.0012]
    - [0.4822, 11.3695, 0.0013]
    - [0.4851, 11.3765, 0.0013]
    - [0.4943, 11.3754, 0.004]
    - [0.4974, 11.3734, 0.0009]
    - [0.5111, 11.3727, 0.0011]
    - [0.514, 11.3788, 0.0011]
    - [0.515, 11.3726, 0.0011]
    - [0.5415, 11.3828, 0.0052]
    - [0.5462, 11.3749, 0.001]
    - [0.5571, 11.3764, 0.0035]
    - [0.5586, 11.3832, 0.0011]
    - [0.5588, 11.382, 0.0006]
    - [0.5635, 11.3822, 0.0009]
    - [0.5662, 11.3745, 0.0014]
    - [0.5884, 11.3827, 0.0012]
    - [0.6146, 11.3963, 0.0034]
    - [0.6203, 11.3726, 0.0024]
    - [0.6522, 11.3839, 0.0005]
    - [0.6594, 11.3805, 0.0039]
    - [0.6662, 11.3898, 0.0011]
    - [0.6698, 11.3867, 0.0007]
    - [0.6835, 11.3771, 0.0036]
    - [0.6891, 11.3838, 0.0007]
    - [0.6903, 11.3849, 0.0007]
    - [0.7039, 11.3806, 0.0017]
    - [0.7087, 11.4053, 0.0115]
    - [0.7286, 11.3841, 0.0009]
    - [0.7341, 11.3892, 0.0012]
    - [0.7416, 11.3881, 0.0008]
    - [0.7499, 11.3817, 0.0034]
    - [0.773, 11.3791, 0.0011]
    - [0.7851, 11.3849, 0.0006]
    - [0.7857, 11.3917, 0.0013]
    - [0.7857, 11.3907, 0.0009]
    - [0.7979, 11.3836, 0.0007]
    - [0.8051, 11.3773, 0.0009]
    - [0.8108, 11.3797, 0.0019]
    - [0.8164, 11.3834, 0.0007]
    - [0.8286, 11.386, 0.0005]
    - [0.8439, 11.3886, 0.0014]
    - [0.8621, 11.382, 0.0008]
    - [0.8719, 11.3775, 0.0012]
    - [0.8875, 11.3845, 0.0009]
    - [0.892, 11.3716, 0.0023]
    - [0.8964, 11.3734, 0.0009]
    - [0.8995, 11.3851, 0.0006]
    - [0.9281, 11.3725, 0.0016]
    - [0.9386, 11.3761, 0.0005]
    - [0.9469, 11.3794, 0.0015]
    - [0.9726, 11.3705, 0.0009]
    - [0.9884, 11.3701, 0.0017]
coords: {ra_deg: 294.783372, dec_deg: 37.57186}
evidence:
- {label: Stars tested, value: '115 with Gaia top-peak false-alarm probability under 1e-6, no usable ZTF data, period under 4 d'}
- {label: Blind benchmark, value: 41 of 46 stars with a matching VSX period pass (89%)}
- {label: New, value: '16 stars; brightest TYC 3135-86-1 (G = 11.36, P = 0.1244 d)'}
- {label: Dropped as known, value: FASTT 436 (Gaia DR3 eclipsing binary) and ATO J269.5627-15.1336 (ATLAS variable)}
---

## Findings

The parent entry covered stars with ZTF data. Its frozen rules send stars without ZTF, but with a strong Gaia-only period, to a TESS test: the Gaia frequency must stand out against 1,000 nearby control frequencies (p ≤ 0.005) in at least two TESS sectors, with the flux maximum where the Gaia ephemeris predicts (Amendments 3 and 4 of the planetary-nebula search, unchanged).

Gaia light curves were in hand for 280 southern stage-1 stars before ESA's server failed, plus the northern stars with too little ZTF data. 115 of them qualified and had TESS data; 61 pass.

- **Benchmark:** 41 of 46 stars whose Gaia period matches a VSX period pass.
- **No catalogued period:** 18 pass. Two are dropped as known (see evidence rows). The other 16:

| Gaia DR4 source | Name | G | Period (d) | TESS sectors passed | Class notes |
|---|---|---|---|---|---|
| 2048977409147123712 | TYC 3135-86-1 | 11.36 | 0.12445 | 4 of 4 | Gaia DR4 class SDB |
| 6161776759649387904 | GALEX J133231.9-390939 | 15.07 | 0.36393 | 4 of 4 | Gaia DR4 class SDB |
| 6665506123444557056 | 2MASS J20081106-5301395 | 15.22 | 0.17660 | 4 of 4 |  |
| 6598017683118776192 | 2MASS J22201602-3656548 | 15.35 | 1.64465 | 3 of 4 |  |
| 1059785555405762432 | PG1030+665 | 15.45 | 0.42426 | 4 of 4 | spectral class He-sdO; Gaia DR4 class SDB |
| 6458088786782625024 | EC20577-5504 | 15.82 | 0.25431 | 2 of 4 | spectral class He-sdO; Gaia DR4 class SDB |
| 6130872717612496768 | GALEX J120450.7-480021 | 15.95 | 0.51132 | 4 of 4 | Gaia DR4 class SDB |
| 5498464037679147008 |  | 16.04 | 0.34486 | 3 of 4 | Gaia DR4 class SDB |
| 5946647448452709504 |  | 16.28 | 0.23714 | 3 of 4 | Gaia DR4 class ECL |
| 6662018953600375424 |  | 16.31 | 0.07335 | 4 of 4 | Gaia DR4 class SDB |
| 6081051268780267136 |  | 16.60 | 0.15519 | 2 of 3 | Gaia DR4 class S |
| 6359461872217496704 |  | 16.73 | 0.10725 | 4 of 4 | Gaia DR4 class SDB |
| 5856360741911875840 | 2MASS J12212401-6813504 | 16.76 | 0.11746 | 4 of 4 | Gaia DR4 class ECL |
| 5298763863908921984 |  | 16.78 | 0.61740 | 3 of 4 |  |
| 5225251547257550464 |  | 17.19 | 0.14295 | 4 of 4 | Gaia DR4 class ECL |
| 5300518031634067456 |  | 17.19 | 0.15466 | 4 of 4 | Gaia DR4 class ECL |

Periods are from Gaia DR4; TESS confirms frequency and phase. Two are spectroscopically confirmed helium-rich hot subdwarfs (PG 1030+665 and EC 20577-5504); the rest are candidates by colour and parallax. As in the parent entry, a period alone does not prove a binary, and I did not search the hot-subdwarf literature beyond VSX, SIMBAD object types, Gaia DR3/DR4 tables and Skydex, so some of these periods may be published. The remaining 1,100 southern stage-1 stars await ESA's light-curve server.

## Corrections

- 2026-12-19: I had checked Gaia DR3's short-timescale table but not DR4's. Gaia DR4's `vari_short_timescale` table gives a matching period for 6 of the 16 stars claimed here; those are no longer claimed, which leaves 10. Gaia DR4's `vari_classifier_feature` table also lists a matching Lomb-Scargle frequency for 16 of the 16: it comes from the same Gaia photometry and is a classifier input, not a vetted period, so the Gaia-side period was already public and what this entry adds is the second survey. `dr4_period_audit.csv` lists every star with both Gaia DR4 values and whether it is still claimed.
