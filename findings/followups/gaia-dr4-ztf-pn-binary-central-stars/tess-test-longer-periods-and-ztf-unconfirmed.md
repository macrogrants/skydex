---
parent: gaia-dr4-ztf-pn-binary-central-stars
id: tess-test-longer-periods-and-ztf-unconfirmed
title: 'TESS test of two more groups: first period for PHR J1510-6754; H 1-29 is a known Cepheid'
kind: follow-up
author: '@joce, with Claude (Anthropic)'
date: '2026-12-15'
summary: Same frozen TESS test on 65 more stars. PHR J1510-6754, a known binary with no published period, varies at 1.8676 d. H 1-29 passes but is a known OGLE Cepheid. None of 45 Gaia periods that ZTF failed to confirm passes.
reproduce:
  command: python3 findings/followups/gaia-dr4-ztf-pn-binary-central-stars/code/tess-test-longer-periods-and-ztf-unconfirmed/25_tierA3_tess.py results/a4_sample.csv data/gaia_epoch data/tess_a4 results/tierA4_tess.csv 3 adaptive
  files:
  - {path: findings/followups/gaia-dr4-ztf-pn-binary-central-stars/code/tess-test-longer-periods-and-ztf-unconfirmed/amendment4_tess_test.csv, label: 'All 65 stars: per-sector p-values, amplitudes and phase offsets'}
  - {path: findings/followups/gaia-dr4-ztf-pn-binary-central-stars/code/tess-test-longer-periods-and-ztf-unconfirmed/ephemeris_PHRJ1510-6754.json, label: PHR J1510-6754 ephemeris from Gaia DR4}
  - {path: findings/followups/gaia-dr4-ztf-pn-binary-central-stars/code/tess-test-longer-periods-and-ztf-unconfirmed/PHRJ1510-6754_gaia_dr4_g.csv, label: PHR J1510-6754 Gaia DR4 G light curve}
  - {path: findings/followups/gaia-dr4-ztf-pn-binary-central-stars/code/tess-test-longer-periods-and-ztf-unconfirmed/25_tierA3_tess.py, label: TESS light curves and the frozen test}
  - {path: findings/followups/gaia-dr4-ztf-pn-binary-central-stars/code/tess-test-longer-periods-and-ztf-unconfirmed/PREREGISTRATION.md, label: 'Frozen rules, including Amendment 4 and its correction'}
  data_inputs: Gaia DR4 EPOCH_PHOTOMETRY via ESA DataLink; TESS full-frame cutouts via MAST TESScut.
plot:
  mode: phase
  x_label: PHR J1510-6754 phase (P = 1.8676022 d, 0 = maximum light)
  y_label: Gaia G magnitude
  invert_y: true
  series:
  - label: PHR J1510-6754, Gaia DR4 G (133 visits)
    color: '#1d4ed8'
    style: points
    points:
    - [0.0063, 15.3254, 0.0018]
    - [0.0137, 15.3451, 0.0019]
    - [0.0145, 15.3647, 0.0042]
    - [0.0195, 15.3341, 0.0012]
    - [0.0298, 15.3659, 0.0021]
    - [0.0401, 15.38, 0.0015]
    - [0.0498, 15.3539, 0.0015]
    - [0.0534, 15.3497, 0.0016]
    - [0.0542, 15.3755, 0.0017]
    - [0.0806, 15.3146, 0.0036]
    - [0.0894, 15.3775, 0.0017]
    - [0.1052, 15.4243, 0.0013]
    - [0.1062, 15.3676, 0.0019]
    - [0.1203, 15.3448, 0.0033]
    - [0.1221, 15.3831, 0.0017]
    - [0.1448, 15.4568, 0.0009]
    - [0.1485, 15.4591, 0.002]
    - [0.1501, 15.4569, 0.0028]
    - [0.1602, 15.4238, 0.0021]
    - [0.1663, 15.479, 0.0021]
    - [0.1881, 15.5183, 0.005]
    - [0.1897, 15.5109, 0.0012]
    - [0.1916, 15.5134, 0.0016]
    - [0.1956, 15.5018, 0.0017]
    - [0.1982, 15.5186, 0.0019]
    - [0.199, 15.4522, 0.0023]
    - [0.1998, 15.4668, 0.0016]
    - [0.2124, 15.4856, 0.002]
    - [0.2165, 15.507, 0.0026]
    - [0.2326, 15.5032, 0.0017]
    - [0.2352, 15.5458, 0.0022]
    - [0.2467, 15.5143, 0.0018]
    - [0.252, 15.5337, 0.002]
    - [0.2561, 15.5671, 0.0013]
    - [0.2754, 15.5551, 0.002]
    - [0.2774, 15.5975, 0.0024]
    - [0.2787, 15.5954, 0.002]
    - [0.2789, 15.5861, 0.0029]
    - [0.2824, 15.6437, 0.0014]
    - [0.2863, 15.5619, 0.0021]
    - [0.2915, 15.6298, 0.0025]
    - [0.2925, 15.6418, 0.0013]
    - [0.2933, 15.575, 0.0015]
    - [0.3083, 15.6389, 0.002]
    - [0.3144, 15.6844, 0.002]
    - [0.3144, 15.6531, 0.0021]
    - [0.3183, 15.6438, 0.0016]
    - [0.3193, 15.6914, 0.002]
    - [0.3312, 15.6741, 0.0006]
    - [0.3377, 15.6898, 0.009]
    - [0.3464, 15.6446, 0.0024]
    - [0.354, 15.724, 0.0018]
    - [0.3541, 15.6884, 0.0026]
    - [0.3663, 15.67, 0.0021]
    - [0.3697, 15.6604, 0.0027]
    - [0.3732, 15.6947, 0.0012]
    - [0.3773, 15.7214, 0.0067]
    - [0.386, 15.6728, 0.0024]
    - [0.4026, 15.7266, 0.0021]
    - [0.4059, 15.6934, 0.0024]
    - [0.4093, 15.6777, 0.0022]
    - [0.4106, 15.694, 0.0026]
    - [0.4127, 15.7351, 0.0014]
    - [0.4128, 15.7185, 0.0026]
    - [0.4163, 15.7749, 0.0026]
    - [0.4497, 15.694, 0.0021]
    - [0.4503, 15.7131, 0.0025]
    - [0.4523, 15.7533, 0.0019]
    - [0.4769, 15.7193, 0.0134]
    - [0.4859, 15.7888, 0.0068]
    - [0.5037, 15.7074, 0.0028]
    - [0.5078, 15.7329, 0.0026]
    - [0.5165, 15.732, 0.0019]
    - [0.5251, 15.7525, 0.0046]
    - [0.5433, 15.7012, 0.0021]
    - [0.544, 15.6974, 0.0019]
    - [0.5441, 15.781, 0.0019]
    - [0.5446, 15.7283, 0.0022]
    - [0.5474, 15.7265, 0.0013]
    - [0.559, 15.7435, 0.0042]
    - [0.5648, 15.7547, 0.0016]
    - [0.5662, 15.7753, 0.0026]
    - [0.5802, 15.7452, 0.0046]
    - [0.5836, 15.6837, 0.0016]
    - [0.5838, 15.7692, 0.0025]
    - [0.5842, 15.7152, 0.0016]
    - [0.5884, 15.7587, 0.0179]
    - [0.6058, 15.7508, 0.0024]
    - [0.6198, 15.7221, 0.004]
    - [0.6369, 15.7313, 0.002]
    - [0.6418, 15.6746, 0.0022]
    - [0.648, 15.7381, 0.0029]
    - [0.6533, 15.6984, 0.0018]
    - [0.6814, 15.6324, 0.0014]
    - [0.6827, 15.6985, 0.0023]
    - [0.6929, 15.6552, 0.0014]
    - [0.7072, 15.6033, 0.0038]
    - [0.7142, 15.6237, 0.0023]
    - [0.7161, 15.648, 0.0024]
    - [0.7177, 15.6547, 0.0023]
    - [0.7297, 15.5413, 0.0013]
    - [0.7312, 15.6108, 0.0024]
    - [0.7468, 15.5591, 0.0079]
    - [0.7693, 15.4901, 0.002]
    - [0.7801, 15.4975, 0.0013]
    - [0.7819, 15.5615, 0.0024]
    - [0.7872, 15.5349, 0.0014]
    - [0.8076, 15.4809, 0.0027]
    - [0.812, 15.5274, 0.0046]
    - [0.8141, 15.4747, 0.002]
    - [0.821, 15.4674, 0.0131]
    - [0.8216, 15.4983, 0.0012]
    - [0.8234, 15.5147, 0.0019]
    - [0.8287, 15.4369, 0.0022]
    - [0.8481, 15.4547, 0.0047]
    - [0.8516, 15.4532, 0.0013]
    - [0.8517, 15.4627, 0.0015]
    - [0.8562, 15.4302, 0.0051]
    - [0.863, 15.4561, 0.0014]
    - [0.8744, 15.3945, 0.0018]
    - [0.8913, 15.4117, 0.0024]
    - [0.8922, 15.4078, 0.0011]
    - [0.8959, 15.3782, 0.002]
    - [0.9159, 15.3886, 0.0011]
    - [0.9202, 15.3961, 0.0015]
    - [0.9318, 15.3571, 0.0036]
    - [0.9355, 15.4015, 0.0015]
    - [0.9467, 15.3164, 0.002]
    - [0.9529, 15.332, 0.0019]
    - [0.9555, 15.3587, 0.0016]
    - [0.9605, 15.3455, 0.0016]
    - [0.9863, 15.2964, 0.0018]
    - [0.9902, 15.3376, 0.0013]
coords: {ra_deg: 227.591721, dec_deg: -67.906704}
evidence:
- {label: Stars tested, value: 20 Gaia-only periods of 1.2 to 4 d; 45 strong Gaia periods that ZTF did not confirm}
- {label: Blind benchmark, value: '3 of 3 known binaries with the right Gaia period pass (SuWt 2, Sp 1, HaTr 4)'}
- {label: PHR J1510-6754, value: P = 1.8676022 ± 1.8e-05 d; Gaia G semi-amplitude 0.202 mag; TESS passes in 4 of 4 sectors}
- {label: H 1-29, value: 'passes at 1.6628 d, but the star is OGLE-BLG-T2CEP-0040 (1.662734 d): a pulsator, not claimed'}
- {label: ZTF-unconfirmed Gaia periods, value: 0 of 45 pass}
---

## Findings

This applies Amendment 4 of the frozen rules (written before the TESS data were pulled; see `PREREGISTRATION.md`) to two groups the parent entry left untested.

**Group a: Gaia-only periods from 1.2 to 4 d (20 stars).** 5 pass: three known binaries recovered blind (SuWt 2, Sp 1, HaTr 4) and two stars with no period in D. Jones's list.

- **PHR J1510-6754** (PN G315.4-08.4, Gaia DR4 5800264758167606144, G = 15.57). The list gives it as a known irradiated binary (Hillwig et al. 2013) with no period. Gaia DR4 (133 visits) shows one peak, power 0.96, at P = 1.8676022 ± 1.8e-05 d, T0 (maximum light) = BJD 2457952.0154, semi-amplitude 0.202 mag. TESS flux maxima fall on that ephemeris in every sector tested (offset in cycles: S012 +0.012 ± 0.006; S038 +0.008 ± 0.007; S039 -0.005 ± 0.007; S065 +0.016 ± 0.011). Both halves of the Gaia data give the same phase (difference +0.004 ± 0.005 cycles), and scan-angle terms change the amplitude by 1%. I found no published period; if one exists in the 2013 paper or later work, this is an independent measurement.
- **H 1-29** passes at 1.6628 d, but its Gaia source is the catalogued type II Cepheid OGLE-BLG-T2CEP-0040 (P = 1.662734 d, Soszyński et al. 2017). So it is a pulsating star with a known period, the match to the nebula's nucleus is doubtful (reliability 0.62), and nothing is claimed. It shows the value of the variable-star check: the TESS test alone cannot tell a pulsator from a binary.

**Group b: strong Gaia periods that ZTF did not confirm (45 stars).** 0 pass. 28 of the 45 sit within 0.25 cycles/day of a multiple of 4 cycles/day, the harmonics of Gaia's 6-hour spin. This backs the parent entry's rule that a Gaia-only period is not enough.

**Pulsator check on the parent entry's one-day stars.** The H 1-29 case raised the question for PTB 31, Hen 2-112 and PHR J1007-5304, whose periods (0.98, 1.05, 1.18 d) overlap those of short-period Cepheids and long-period RR Lyrae stars. Those pulsators have sawtooth light curves with a second harmonic 0.3 to 0.5 times the first. Measured ratios here: PTB 31 0.066 ± 0.013, Hen 2-112 0.067 ± 0.019, PHR J1007-5304 0.005 ± 0.007. The known irradiated binaries give the same low values: NGC 6326 0.074 ± 0.006, PHR J1510-6754 0.065 ± 0.017, Hen 2-161 0.029 ± 0.018. VSX, which includes the OGLE collections, lists no pulsator at any of the three positions (Hen 2-112 is there only as a suspected variable, NSV 20150). Heated companions remain the better reading; spectra would settle it.

**One correction to the frozen null**, made before any result existed: for periods over about 3 d the Amendment 3 recipe leaves no control frequencies, so the first run hung. For frequencies at or below 0.5 cycles/day, controls are drawn in [0.5 f, 2 f] excluding ± 0.04 cycles/day. It is logged in `PREREGISTRATION.md`.

## Corrections

- 2026-12-19: "first period" for PHR J1510-6754 needs a qualifier. Gaia DR4's `vari_classifier_feature` table lists a Lomb-Scargle period of 1.8676 d for it, from the same Gaia photometry; no period table or paper I found gives one (Gaia DR4's `vari_short_timescale` lists an unrelated 0.0801 d). What this follow-up adds is the TESS confirmation.
