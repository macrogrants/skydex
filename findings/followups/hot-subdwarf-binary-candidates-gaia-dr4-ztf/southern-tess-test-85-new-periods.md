---
parent: hot-subdwarf-binary-candidates-gaia-dr4-ztf
id: southern-tess-test-85-new-periods
title: 'Southern sky: TESS confirms 55 more hot subdwarf candidates with Gaia-only periods (corrected from 85)'
kind: follow-up
author: '@joce, with Claude (Anthropic)'
date: '2026-12-17'
summary: 'Corrected 2026-12-19: of the 85 stars first reported here as having no published period, 30 have a matching period in Gaia DR4''s short-timescale table; 55 remain. See Corrections.'
reproduce:
  command: python3 findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/25_tierA3_tess.py results/tierB.csv data/gaia_epoch data/tess results/tierA3_tess.csv 4 adaptive
  files:
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/no_published_period_85.csv, label: 'Stars with no published period: ids, positions, periods, checks, earlier variability flags'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/reported_variable_first_period_21.csv, label: Reported variables with no tabulated period before this}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/published_period_34.csv, label: 'Stars with a published period, and how it compares with mine'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/tess_test_all_480.csv, label: 'All 480 stars tested, with per-sector p-values and phase offsets'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/tess_null_mismatched_pairs.csv, label: 'Null test: every mismatched pairing and its outcome'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/gaia_shuffle_test.csv, label: Gaia shuffle test for the TESS passers}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/25_tierA3_tess.py, label: TESS light curves and the frozen test}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h12_a3_permutation.py, label: Gaia shuffle test for the TESS passers}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h14_a3_null.py, label: 'Null: each star''s TESS data against another star''s Gaia ephemeris'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h08_a3_novelty.py, label: SIMBAD and Gaia DR3/DR4 table checks}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h13_a3_vet.py, label: 'Neighbours, split halves, second period method'}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h15_vizier_lit.py, label: Cone search in 28 VizieR variability catalogues}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h16_zenodo_openalex.py, label: Zenodo and OpenAlex search by Gaia id and name}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h16b_openalex_retry.py, label: Retry of rate-limited OpenAlex lookups}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h18_classify.py, label: Sorts stars by what was already published}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/h19_followup_south.py, label: Builds this entry}
  - {path: findings/followups/hot-subdwarf-binary-candidates-gaia-dr4-ztf/code/southern-tess-test-85-new-periods/dr4_period_audit.csv, label: 'Correction of 2026-12-19: Gaia DR4 periods for every star, and which stars are still claimed'}
  data_inputs: Gaia DR4 EPOCH_PHOTOMETRY; TESS full-frame cutouts (MAST TESScut); VSX; SIMBAD; Gaia DR3 and DR4 variability tables; 28 VizieR catalogues (listed in h15_vizier_lit.py); Zenodo; OpenAlex; the Skydex repository.
plot:
  mode: phase
  x_label: Phase (P = 1.76370 d), Gaia DR4 4979061719744699264
  y_label: Gaia G magnitude minus median
  invert_y: true
  series:
  - label: Gaia DR4 G minus median (216 visits)
    color: '#1d4ed8'
    style: points
    points:
    - [0.0015, 0.0309, 0.0077]
    - [0.0031, 0.0082, 0.0023]
    - [0.0053, 0.0117, 0.0012]
    - [0.0107, 0.0074, 0.0018]
    - [0.0138, 0.0008, 0.0017]
    - [0.0203, 0.0055, 0.0015]
    - [0.0271, 0.0029, 0.0016]
    - [0.0274, 0.0052, 0.0018]
    - [0.0279, 0.0057, 0.0017]
    - [0.0343, 0.0106, 0.002]
    - [0.0345, 0.0023, 0.0016]
    - [0.0416, 0.0097, 0.0016]
    - [0.0435, 0.0176, 0.0021]
    - [0.0442, -0.001, 0.0016]
    - [0.0451, 0.0061, 0.0009]
    - [0.0482, 0.009, 0.0034]
    - [0.0553, 0.0169, 0.0027]
    - [0.0624, 0.0088, 0.002]
    - [0.0656, -0.0003, 0.0012]
    - [0.0691, -0.0016, 0.0016]
    - [0.0698, 0.0049, 0.0022]
    - [0.071, 0.006, 0.0013]
    - [0.0763, 0.0057, 0.0016]
    - [0.0765, -0.0035, 0.0018]
    - [0.078, 0.0083, 0.0008]
    - [0.0791, 0.0028, 0.0022]
    - [0.0792, 0.0146, 0.0022]
    - [0.0862, -0.001, 0.0011]
    - [0.087, 0.0017, 0.0014]
    - [0.0972, -0.0053, 0.0038]
    - [0.1116, 0.0165, 0.0014]
    - [0.113, 0.0068, 0.0015]
    - [0.1147, -0.0031, 0.0016]
    - [0.1154, 0.0033, 0.001]
    - [0.1201, -0.0067, 0.0117]
    - [0.121, -0.0005, 0.0014]
    - [0.1218, -0.0071, 0.0016]
    - [0.1536, -0.0009, 0.0021]
    - [0.1622, -0.0049, 0.0019]
    - [0.169, 0.0027, 0.0022]
    - [0.1693, -0.0083, 0.0009]
    - [0.1761, 0.0013, 0.0019]
    - [0.1764, -0.0063, 0.0017]
    - [0.1779, 0.004, 0.0009]
    - [0.1835, -0.0003, 0.0019]
    - [0.1841, -0.0028, 0.0011]
    - [0.1995, 0.0001, 0.0026]
    - [0.2042, -0.0063, 0.0028]
    - [0.2074, -0.0084, 0.0014]
    - [0.211, -0.0036, 0.0012]
    - [0.2122, 0.0033, 0.0016]
    - [0.2181, -0.0086, 0.0013]
    - [0.2183, -0.0132, 0.0012]
    - [0.22, -0.0017, 0.0017]
    - [0.2209, -0.005, 0.001]
    - [0.2217, -0.0114, 0.0014]
    - [0.226, -0.0155, 0.003]
    - [0.2288, -0.0099, 0.002]
    - [0.2391, -0.0101, 0.0033]
    - [0.2398, 0.0088, 0.001]
    - [0.2415, -0.0005, 0.0026]
    - [0.2494, -0.0178, 0.0016]
    - [0.2542, -0.009, 0.0018]
    - [0.2565, -0.0155, 0.0014]
    - [0.2602, 0.0056, 0.0022]
    - [0.262, -0.0037, 0.0019]
    - [0.2629, -0.011, 0.0014]
    - [0.2637, -0.0171, 0.0014]
    - [0.2708, -0.0176, 0.0018]
    - [0.2844, -0.0126, 0.0015]
    - [0.2861, -0.001, 0.0014]
    - [0.3108, -0.0075, 0.0016]
    - [0.311, -0.0055, 0.0007]
    - [0.3111, -0.0125, 0.0008]
    - [0.3179, -0.0091, 0.001]
    - [0.3182, -0.0147, 0.0014]
    - [0.3253, -0.0095, 0.0021]
    - [0.3281, -0.0063, 0.0012]
    - [0.338, -0.0116, 0.0014]
    - [0.339, -0.002, 0.002]
    - [0.3414, -0.013, 0.0024]
    - [0.3461, -0.0018, 0.0026]
    - [0.3493, -0.0272, 0.011]
    - [0.353, -0.0123, 0.002]
    - [0.3531, -0.0183, 0.001]
    - [0.3601, -0.0293, 0.0062]
    - [0.3618, -0.0115, 0.0015]
    - [0.3635, -0.0172, 0.0012]
    - [0.3673, -0.0149, 0.0021]
    - [0.3707, -0.0134, 0.0018]
    - [0.3833, 0.0006, 0.0014]
    - [0.3843, -0.0186, 0.0018]
    - [0.3984, -0.018, 0.002]
    - [0.4038, -0.0206, 0.0022]
    - [0.4055, -0.0157, 0.0013]
    - [0.4236, -0.0069, 0.0011]
    - [0.4263, -0.0074, 0.0013]
    - [0.4292, -0.0015, 0.0019]
    - [0.4379, -0.0119, 0.0012]
    - [0.4529, -0.0084, 0.0013]
    - [0.4531, -0.0087, 0.0018]
    - [0.4598, -0.0121, 0.0024]
    - [0.46, -0.0072, 0.0014]
    - [0.4672, -0.0014, 0.0016]
    - [0.4675, -0.0007, 0.0018]
    - [0.4708, 0.0064, 0.0019]
    - [0.4711, -0.005, 0.0012]
    - [0.4808, 0.0052, 0.0021]
    - [0.4879, 0.0051, 0.002]
    - [0.4911, -0.0077, 0.0017]
    - [0.5037, -0.0078, 0.0016]
    - [0.5041, 0.0045, 0.0012]
    - [0.5091, -0.0036, 0.0018]
    - [0.5095, -0.0086, 0.0013]
    - [0.5125, -0.0063, 0.002]
    - [0.5127, 0.0074, 0.0026]
    - [0.5164, 0.0033, 0.0012]
    - [0.5265, -0.0046, 0.0074]
    - [0.5331, -0.0147, 0.0013]
    - [0.5402, -0.0072, 0.0012]
    - [0.5433, 0.0008, 0.0009]
    - [0.5456, -0.0057, 0.0011]
    - [0.5461, -0.0001, 0.0012]
    - [0.5473, -0.0092, 0.0012]
    - [0.553, 0.003, 0.001]
    - [0.5852, 0.0025, 0.0011]
    - [0.5874, 0.0052, 0.0013]
    - [0.5948, 0.0037, 0.0017]
    - [0.595, 0.0027, 0.002]
    - [0.6008, 0.0136, 0.0019]
    - [0.6016, 0.0053, 0.0012]
    - [0.6019, 0.001, 0.0014]
    - [0.609, 0.0028, 0.0011]
    - [0.6096, 0.0026, 0.0013]
    - [0.618, 0.0013, 0.0014]
    - [0.6226, 0.0124, 0.0031]
    - [0.6298, 0.0083, 0.0029]
    - [0.6329, 0.0014, 0.0016]
    - [0.6367, -0.0057, 0.0012]
    - [0.6401, -0.0025, 0.0015]
    - [0.6427, 0.0065, 0.0016]
    - [0.6436, -0.0044, 0.0025]
    - [0.6438, 0.0092, 0.0197]
    - [0.6455, 0.0006, 0.0017]
    - [0.6543, -0.0026, 0.0015]
    - [0.6584, 0.0035, 0.0017]
    - [0.6646, -0.0094, 0.0037]
    - [0.6749, -0.0139, 0.0024]
    - [0.682, -0.0034, 0.0013]
    - [0.6822, 0.0149, 0.0032]
    - [0.6826, 0.0032, 0.0014]
    - [0.6853, -0.0006, 0.0021]
    - [0.6875, 0.0004, 0.0025]
    - [0.6892, -0.004, 0.0023]
    - [0.6948, 0.0012, 0.0008]
    - [0.7018, 0.0136, 0.0019]
    - [0.7242, 0.0053, 0.0012]
    - [0.7248, 0.0015, 0.005]
    - [0.7272, -0.0002, 0.0009]
    - [0.7359, 0.0071, 0.0009]
    - [0.7366, 0.0006, 0.0018]
    - [0.7435, 0.003, 0.0014]
    - [0.7437, 0.0005, 0.0012]
    - [0.7508, 0.0023, 0.0012]
    - [0.7583, 0.0078, 0.0017]
    - [0.7605, 0.0031, 0.0024]
    - [0.7645, 0.0072, 0.0056]
    - [0.7668, 0.0044, 0.0015]
    - [0.7707, 0.0032, 0.0017]
    - [0.7716, 0.0071, 0.0033]
    - [0.7748, 0.0001, 0.0018]
    - [0.7778, 0.0036, 0.0012]
    - [0.7786, -0.0009, 0.0014]
    - [0.7819, -0.0035, 0.0017]
    - [0.7855, -0.0008, 0.0023]
    - [0.7857, -0.0053, 0.0022]
    - [0.7874, 0.0032, 0.0021]
    - [0.7962, -0.0038, 0.002]
    - [0.8025, 0.0038, 0.0023]
    - [0.811, 0.0031, 0.0014]
    - [0.8127, 0.0012, 0.0023]
    - [0.8136, -0.0018, 0.0035]
    - [0.8136, 0.0102, 0.001]
    - [0.8228, 0.0074, 0.0024]
    - [0.8239, -0.0051, 0.0023]
    - [0.8248, 0.0149, 0.0014]
    - [0.831, -0.0023, 0.0012]
    - [0.8381, -0.0019, 0.001]
    - [0.853, -0.0019, 0.0018]
    - [0.8648, 0.0086, 0.0015]
    - [0.872, 0.0084, 0.0022]
    - [0.8721, -0.0015, 0.002]
    - [0.8785, 0.0036, 0.0022]
    - [0.8853, 0.0045, 0.0033]
    - [0.8856, 0.0029, 0.0021]
    - [0.9, 0.0084, 0.0012]
    - [0.9024, 0.0022, 0.0011]
    - [0.9128, 0.0132, 0.0014]
    - [0.9134, 0.0153, 0.0028]
    - [0.9166, 0.0006, 0.0019]
    - [0.9237, 0.0012, 0.0015]
    - [0.9292, 0.0058, 0.0016]
    - [0.9373, 0.0073, 0.0023]
    - [0.938, -0.0016, 0.0012]
    - [0.9419, 0.0049, 0.0015]
    - [0.9443, -0.0068, 0.0015]
    - [0.9529, 0.0099, 0.002]
    - [0.9548, 0.0075, 0.0009]
    - [0.9554, -0.0017, 0.0036]
    - [0.9657, -0.0007, 0.0009]
    - [0.9688, 0.0084, 0.0013]
    - [0.9712, 0.0043, 0.0011]
    - [0.9718, 0.0081, 0.0009]
    - [0.972, 0.0046, 0.0018]
    - [0.9728, 0.0007, 0.0013]
    - [0.98, -0.0008, 0.0012]
coords: {ra_deg: 7.570599, dec_deg: -46.539391}
evidence:
- {label: Stars tested, value: '480 of 545 strong Gaia-only periods (false-alarm probability under 1e-6, no usable ZTF data); the other 65 have periods over 4 d, outside the test'}
- {label: TESS test, value: '257 pass (two or more sectors, right phase); all 257 also pass the Gaia shuffle test'}
- {label: Blind benchmark, value: 105 of 133 stars with a matching VSX period pass (79%)}
- {label: 'Null', value: '0 passes in 2,778 tests of one star''s TESS data against another star''s Gaia frequency and ephemeris'}
- {label: Second benchmark, value: '34 passers turned out to have a published period: 22 equal mine within 2%, 10 are twice mine, 1 three times, 1 unrelated'}
- {label: No published period, value: '85 stars; median G 17.0, median period 0.25 d; 58 carry a Gaia variability class or flag without a period, 27 have no variability report at all'}
---

## Findings

The parent entry and its first TESS follow-up covered the stars whose Gaia light curves arrived before ESA's server failed. The server is back, so the remaining southern stage-1 stars now have light curves, and 545 of them show a strong Gaia-only period with no usable ZTF data. The 480 with periods under 4 d went through the frozen TESS test, unchanged: the Gaia frequency must beat 1,000 nearby control frequencies (p ≤ 0.005) in at least two TESS sectors, with the flux maximum where the Gaia ephemeris predicts.

- **257 of 480 pass.** All of them also pass the Gaia shuffle test.
- **Benchmark:** 105 of 133 stars whose Gaia period matches a VSX period pass.
- **Null:** I tested each star's TESS light curves against the Gaia frequency and ephemeris of other stars of similar period. 0 of 2,778 such tests pass. This control was added after the main run; the rules did not ask for it.
- **Literature check:** 140 passers have no VSX period. I searched 28 VizieR variability catalogues, Gaia DR3 and DR4 tables, SIMBAD types, Zenodo, OpenAlex and the Skydex repository for each. 34 have a published period, 21 are reported as variable without a tabulated period (mostly the TESS lists of Sahoo et al. 2020, 2023), and **85 have no published period** that I could find. Of those, 58 carry a Gaia DR4 variability class (SDB, ECL or S, given without a period) or a Gaia DR2 large-amplitude flag (Mowlavi et al. 2021); 27 have no variability report at all.

The 34 published periods were looked up after the test and so act as a second blind benchmark: 22 equal the Gaia period within 2%, 10 are twice it, 1 is three times it and 1 is unrelated (an ATLAS entry its authors class as dubious). The Gaia search finds the strongest sinusoid, so for ellipsoidal and eclipsing systems the orbital period is often twice the value listed here. Among the 34 are three stars already on Skydex (in `gaia-short-period-followup-targets`, in @SinatrasC's southern sdB entry and in the BPS CS 22956-0094 entry) and one on Zenodo (Flanagan 2026).

The twelve brightest of the 85:

| Gaia DR4 source | Name | G | Period (d) | TESS sectors passed | Notes |
|---|---|---|---|---|---|
| 6164746746713510784 |  | 14.31 | 3.76664 | 3 of 4 |  |
| 4979061719744699264 | LB1558 | 14.32 | 1.76370 | 3 of 3 | spectral class sdO; Gaia DR4 class SDB |
| 5822413457839226368 |  | 14.43 | 0.23188 | 3 of 4 |  |
| 5930325198379752320 |  | 14.56 | 0.41775 | 4 of 4 | Gaia DR4 class SDB |
| 5972494905244407936 | [DSH2001] 333-1 | 14.67 | 0.54633 | 4 of 4 | Gaia DR4 class SDB |
| 4984722246122846592 | 2MASS J01095486-4149196 | 14.83 | 3.46360 | 3 of 4 |  |
| 6642605598340817920 | 2MASS J19423493-5254283 | 15.03 | 0.71689 | 4 of 4 |  |
| 5543171314346590976 |  | 15.24 | 0.05133 | 2 of 4 | Gaia DR4 class SDB |
| 6479757549625889536 | EC21077-4815 | 15.24 | 0.81360 | 4 of 4 | spectral class He-sdO; Gaia DR4 class SDB |
| 5956800231430499584 |  | 15.44 | 0.12446 | 4 of 4 | Gaia DR4 class SDB |
| 6467069666477281536 | EC21241-4917 | 15.44 | 2.43507 | 2 of 4 | spectral class sdB |
| 5825487211318184064 |  | 15.46 | 0.06059 | 3 of 4 | Gaia DR4 class SDB |

5 of the 85 are spectroscopically classified hot subdwarfs; the rest are candidates by colour and parallax. 2 have a Gaia neighbour within 3 arcsec less than 2.5 mag fainter, and for 4 low-amplitude stars a second period method (phase-dispersion minimisation) on the Gaia data alone prefers another period; both are flagged in the table file. No star fails the split-half test. I did not run the scan-angle check of the frozen rules: TESS shares nothing with Gaia's scan law, so a TESS match in frequency and phase rules that artefact out.

Caveats: a period does not prove a binary; pulsation and rotation give the same signal. SIMBAD's bibliography service was down on 2026-12-17, so reference lists were not read, and a period published only in a paper's text or figures would have been missed. 223 stars fail the TESS test; many are faint or crowded in TESS's 21-arcsec pixels, and a miss is not a refutation.

## Corrections

- 2026-12-19: I had checked Gaia DR3's short-timescale table but not DR4's. Gaia DR4's `vari_short_timescale` table gives a matching period for 30 of the 85 stars claimed here; those are no longer claimed, which leaves 55. Gaia DR4's `vari_classifier_feature` table also lists a matching Lomb-Scargle frequency for 83 of the 85: it comes from the same Gaia photometry and is a classifier input, not a vetted period, so the Gaia-side period was already public and what this entry adds is the second survey. `dr4_period_audit.csv` lists every star with both Gaia DR4 values and whether it is still claimed.
