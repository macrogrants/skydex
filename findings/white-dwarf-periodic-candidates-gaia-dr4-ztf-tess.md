---
id: white-dwarf-periodic-candidates-gaia-dr4-ztf-tess
name: 35 White Dwarf Candidates with Two-Survey Periods in No Period Catalogue
batch_count: 35
short_description: 35 white dwarf candidates whose Gaia DR4 period is confirmed by ZTF or TESS and is in no period catalogue
subtitle: 'lead: WDJ022152.87+561430.85, 15.7-hour period'
claim: '35 high-confidence white dwarf candidates (Gentile Fusillo et al. 2021, G < 18) show the same photometric period (median 0.36 d) in Gaia DR4 epoch photometry and in ZTF (24) or TESS (11), under rules frozen beforehand, and are in no period catalogue searched. Gaia DR4''s classifier-feature table lists a matching Lomb-Scargle frequency for 34 of them, from the same Gaia photometry; what is new here is the second survey. They are candidates: spotted magnetic white dwarfs, heated companions and eclipsing or ellipsoidal binaries all give such a signal.'
claim_type: new discovery
status: candidate
kind: white-dwarf-periodic-variable-candidates
uat: [White dwarf stars, Periodic variable stars, Close binary stars]
moving: false
discoverer: '@joce, with Claude (Anthropic)'
discovered_date: '2026-12-18'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: ps1
  blink_surveys: [ps1, dss2]
coords: {ra_deg: 35.470264, dec_deg: 56.241922, epoch_mjd: null}
identifiers: [Gaia DR4 5763017182543888640, Gaia DR4 8578256576520320, Gaia DR4 2474288985158936960, Gaia DR4 1001088333316993536, Gaia DR4 3597350571454888448, Gaia DR4 6388071096051230848, Gaia DR4 633911196927706880, Gaia DR4 6475733199629368704, Gaia DR4 5728258080939094784, Gaia DR4 6675429078446110720, Gaia DR4 1709387775398437760, Gaia DR4 5388350903096825472]
summary_rows:
- {label: lead star, value: 'P = 0.655902 d · G = 17.92 · semi-amplitude 0.038 (Gaia G), 0.037 (ZTF g), 0.042 (ZTF r) mag', dim: Gaia DR4 458252738239635584}
- {label: sample, value: '22,983 candidates → 1,118 most variable → 701 with Gaia and ZTF data → 180 two-survey matches', dim: 'chance matches per run: 1.4'}
- {label: blind benchmark, value: 87 of 93 matches with a VSX period agree with it, dim: or its double or half}
- {label: TESS arm, value: 63 of 120 Gaia-only periods confirmed; benchmark 24 of 32, dim: 'null: 0 of 1,010 mismatched pairings pass'}
- {label: literature, value: 'of 123 passers without a VSX period: 56 published, 31 reported variable, 36 neither', dim: 35 claimed after consistency flags}
viewer_data:
  plot:
    mode: phase
    x_label: Phase (P = 0.655902 d, 0 = Gaia maximum light)
    y_label: Magnitude minus median
    invert_y: true
    series:
    - label: Gaia DR4 G minus median (115 visits)
      color: '#1d4ed8'
      style: points
      points:
      - [0.0215, -0.0464, 0.0063]
      - [0.0263, -0.0167, 0.0034]
      - [0.0319, -0.0369, 0.0055]
      - [0.0366, -0.0221, 0.0057]
      - [0.0393, -0.0618, 0.063]
      - [0.0465, -0.044, 0.0052]
      - [0.0468, -0.032, 0.0081]
      - [0.0544, -0.0429, 0.0102]
      - [0.0623, -0.0225, 0.0077]
      - [0.0814, -0.0372, 0.0063]
      - [0.089, -0.0277, 0.0135]
      - [0.1089, -0.0295, 0.0057]
      - [0.1172, -0.0306, 0.0047]
      - [0.1396, -0.0361, 0.0067]
      - [0.1428, -0.0151, 0.005]
      - [0.1527, -0.0199, 0.0061]
      - [0.1529, -0.0161, 0.0085]
      - [0.161, -0.0402, 0.0146]
      - [0.1632, -0.0187, 0.0079]
      - [0.1729, -0.0123, 0.0075]
      - [0.1946, -0.0138, 0.0077]
      - [0.2018, -0.009, 0.0062]
      - [0.2019, -0.0164, 0.0081]
      - [0.204, -0.0215, 0.0108]
      - [0.2057, -0.002, 0.0061]
      - [0.2334, 0.0, 0.0038]
      - [0.2405, 0.0136, 0.0089]
      - [0.2483, 0.0023, 0.0073]
      - [0.2557, -0.005, 0.0041]
      - [0.2765, 0.0018, 0.004]
      - [0.2858, 0.0014, 0.0081]
      - [0.3052, 0.0029, 0.0055]
      - [0.3074, 0.0263, 0.0103]
      - [0.3079, 0.0164, 0.0078]
      - [0.3177, 0.0003, 0.0546]
      - [0.3186, 0.0151, 0.0071]
      - [0.3229, -0.0311, 0.0582]
      - [0.346, 0.001, 0.0059]
      - [0.3462, 0.0264, 0.0104]
      - [0.3621, 0.0243, 0.0085]
      - [0.3631, 0.0321, 0.0094]
      - [0.3931, 0.031, 0.0029]
      - [0.403, 0.0466, 0.0123]
      - [0.4133, 0.0259, 0.0077]
      - [0.418, 0.063, 0.0061]
      - [0.4207, 0.033, 0.0075]
      - [0.4318, 0.0336, 0.0098]
      - [0.4357, 0.0414, 0.0074]
      - [0.4627, 0.035, 0.0102]
      - [0.4749, 0.0329, 0.0106]
      - [0.4763, 0.007, 0.0412]
      - [0.4789, 0.0282, 0.0106]
      - [0.4973, 0.04, 0.0029]
      - [0.5059, 0.0427, 0.0092]
      - [0.5159, 0.053, 0.0111]
      - [0.5194, 0.0382, 0.0095]
      - [0.5229, 0.0352, 0.0101]
      - [0.5242, 0.0714, 0.0269]
      - [0.5262, 0.0397, 0.0082]
      - [0.5424, 0.0498, 0.0093]
      - [0.5446, 0.0502, 0.0084]
      - [0.5451, 0.0389, 0.0091]
      - [0.5539, 0.0386, 0.0111]
      - [0.5543, 0.0306, 0.0037]
      - [0.576, 0.0535, 0.0062]
      - [0.5766, 0.0259, 0.0086]
      - [0.5832, 0.024, 0.0074]
      - [0.5871, 0.0397, 0.0072]
      - [0.5892, 0.0528, 0.0089]
      - [0.6102, -0.0038, 0.0507]
      - [0.624, 0.0345, 0.0058]
      - [0.6297, 0.0389, 0.0079]
      - [0.6322, 0.0236, 0.0124]
      - [0.6357, 0.0334, 0.0122]
      - [0.6552, 0.0178, 0.0088]
      - [0.6579, 0.0158, 0.0037]
      - [0.6657, 0.0369, 0.0057]
      - [0.6672, 0.0098, 0.0069]
      - [0.6677, 0.0183, 0.0077]
      - [0.675, 0.0117, 0.009]
      - [0.6777, 0.0513, 0.0283]
      - [0.6926, 0.0215, 0.0106]
      - [0.7, 0.02, 0.0029]
      - [0.7167, -0.0033, 0.0059]
      - [0.7275, -0.0019, 0.0084]
      - [0.7312, -0.0003, 0.008]
      - [0.7367, -0.004, 0.0252]
      - [0.7426, 0.0139, 0.0206]
      - [0.7634, 0.0111, 0.0063]
      - [0.7782, -0.0046, 0.0073]
      - [0.7786, -0.002, 0.0253]
      - [0.7879, -0.0278, 0.0063]
      - [0.7905, -0.0165, 0.0091]
      - [0.7994, -0.0059, 0.0061]
      - [0.8054, -0.029, 0.0097]
      - [0.8132, -0.0269, 0.0048]
      - [0.8204, -0.0171, 0.0061]
      - [0.8205, -0.0225, 0.0035]
      - [0.8295, -0.0206, 0.0059]
      - [0.8387, -0.0378, 0.0129]
      - [0.8441, 0.0167, 0.0416]
      - [0.8828, -0.0348, 0.0071]
      - [0.9087, -0.0158, 0.0061]
      - [0.9238, -0.0314, 0.0074]
      - [0.926, -0.0135, 0.0107]
      - [0.9265, -0.0298, 0.007]
      - [0.9337, -0.0056, 0.0098]
      - [0.9354, -0.037, 0.0077]
      - [0.9362, -0.0288, 0.0084]
      - [0.9415, -0.0379, 0.0076]
      - [0.9515, -0.0444, 0.0107]
      - [0.9646, -0.0463, 0.0075]
      - [0.9685, -0.032, 0.0068]
      - [0.9734, -0.0343, 0.0061]
      - [0.9955, -0.0483, 0.0157]
    - label: ZTF g minus median (68 points)
      color: '#15803d'
      style: points
      points:
      - [0.0722, -0.0261, 0.0248]
      - [0.0729, 0.0173, 0.0253]
      - [0.0749, 0.0294, 0.0255]
      - [0.0756, -0.0065, 0.025]
      - [0.0838, -0.0061, 0.0251]
      - [0.0845, -0.0214, 0.0249]
      - [0.0903, -0.0123, 0.025]
      - [0.1122, -0.0094, 0.025]
      - [0.1295, -0.001, 0.0251]
      - [0.1301, -0.0065, 0.025]
      - [0.1302, -0.0122, 0.025]
      - [0.1308, -0.0026, 0.0251]
      - [0.1497, -0.0284, 0.0248]
      - [0.1971, -0.0189, 0.0249]
      - [0.1974, -0.0153, 0.0249]
      - [0.1977, 0.0233, 0.0254]
      - [0.1978, -0.0057, 0.0251]
      - [0.1981, -0.025, 0.0248]
      - [0.1985, 0.0113, 0.0253]
      - [0.2245, 0.0381, 0.0256]
      - [0.2252, 0.0296, 0.0255]
      - [0.2534, 0.0209, 0.0254]
      - [0.2548, -0.0439, 0.0246]
      - [0.2555, 0.0738, 0.0261]
      - [0.2763, 0.0468, 0.0257]
      - [0.277, 0.0601, 0.0259]
      - [0.3056, 0.0035, 0.0252]
      - [0.3344, 0.0195, 0.0254]
      - [0.3351, 0.0179, 0.0254]
      - [0.3751, 0.0472, 0.0257]
      - [0.3755, 0.0708, 0.026]
      - [0.3762, 0.0698, 0.026]
      - [0.4072, 0.0769, 0.0261]
      - [0.4075, 0.0666, 0.026]
      - [0.4079, 0.0695, 0.026]
      - [0.4113, 0.0412, 0.0257]
      - [0.4658, 0.0427, 0.0257]
      - [0.4665, 0.054, 0.0258]
      - [0.4801, 0.0417, 0.0257]
      - [0.4947, -0.0156, 0.0249]
      - [0.5326, 0.0433, 0.0257]
      - [0.5333, 0.0849, 0.0262]
      - [0.5705, 0.0329, 0.0255]
      - [0.5712, 0.0519, 0.0258]
      - [0.6459, 0.0274, 0.0255]
      - [0.647, 0.007, 0.0252]
      - [0.6542, 0.0126, 0.0253]
      - [0.6549, -0.0053, 0.0251]
      - [0.6702, -0.041, 0.0246]
      - [0.7136, 0.0577, 0.0259]
      - [0.7252, 0.001, 0.0251]
      - [0.7512, 0.0219, 0.0254]
      - [0.7717, -0.0085, 0.025]
      - [0.7724, -0.0011, 0.0251]
      - [0.7813, -0.0199, 0.0249]
      - [0.8117, -0.0189, 0.0249]
      - [0.8265, -0.0341, 0.0247]
      - [0.8272, -0.0215, 0.0249]
      - [0.8334, -0.0123, 0.025]
      - [0.8341, -0.0216, 0.0249]
      - [0.8633, -0.0038, 0.0251]
      - [0.8664, -0.0563, 0.0244]
      - [0.8729, -0.0733, 0.0242]
      - [0.9046, -0.019, 0.0249]
      - [0.9053, 0.015, 0.0253]
      - [0.9141, -0.0109, 0.025]
      - [0.9154, -0.0248, 0.0248]
      - [0.9709, -0.0411, 0.0246]
    - label: ZTF r minus median (106 points)
      color: '#b91c1c'
      style: points
      points:
      - [0.0085, -0.0731, 0.0283]
      - [0.0099, -0.0726, 0.0283]
      - [0.0168, 0.0061, 0.0297]
      - [0.0287, 0.0163, 0.0299]
      - [0.0294, -0.0185, 0.0293]
      - [0.0498, -0.074, 0.0283]
      - [0.0567, -0.0354, 0.029]
      - [0.0636, 0.0693, 0.0309]
      - [0.0655, -0.0481, 0.0287]
      - [0.0858, -0.0818, 0.0281]
      - [0.0865, 0.001, 0.0296]
      - [0.11, 0.0088, 0.0298]
      - [0.1107, -0.0374, 0.0289]
      - [0.1189, 0.0035, 0.0297]
      - [0.1243, -0.0134, 0.0293]
      - [0.1307, -0.0053, 0.0295]
      - [0.1862, 0.0096, 0.0298]
      - [0.1932, -0.0175, 0.0293]
      - [0.1939, 0.006, 0.0297]
      - [0.2122, 0.0148, 0.0299]
      - [0.2182, -0.0481, 0.0287]
      - [0.2243, 0.0326, 0.0302]
      - [0.2392, 0.0068, 0.0297]
      - [0.2399, 0.0156, 0.0299]
      - [0.2442, -0.007, 0.0295]
      - [0.2448, -0.0066, 0.0295]
      - [0.2493, 0.0489, 0.0305]
      - [0.2581, 0.0463, 0.0305]
      - [0.2588, 0.01, 0.0298]
      - [0.2605, 0.0443, 0.0304]
      - [0.2658, 0.0238, 0.03]
      - [0.2711, -0.0247, 0.0291]
      - [0.3175, 0.0527, 0.0306]
      - [0.3182, 0.0284, 0.0301]
      - [0.3479, 0.0313, 0.0302]
      - [0.3667, 0.0189, 0.0299]
      - [0.3674, 0.053, 0.0306]
      - [0.3802, 0.0419, 0.0304]
      - [0.3809, 0.0499, 0.0305]
      - [0.3925, 0.142, 0.0324]
      - [0.3932, 0.0048, 0.0297]
      - [0.4092, 0.0467, 0.0305]
      - [0.4166, 0.0378, 0.0303]
      - [0.4266, -0.0034, 0.0295]
      - [0.4529, 0.0004, 0.0296]
      - [0.4536, 0.003, 0.0296]
      - [0.4856, 0.0397, 0.0303]
      - [0.4923, 0.1696, 0.0329]
      - [0.5012, 0.0328, 0.0302]
      - [0.5021, 0.0032, 0.0296]
      - [0.5069, 0.014, 0.0298]
      - [0.5173, 0.0417, 0.0304]
      - [0.521, 0.1052, 0.0316]
      - [0.5236, 0.0629, 0.0308]
      - [0.5243, -0.0344, 0.029]
      - [0.5268, 0.0207, 0.03]
      - [0.5275, 0.0681, 0.0309]
      - [0.5288, -0.0062, 0.0295]
      - [0.5331, 0.0191, 0.0299]
      - [0.5338, 0.0414, 0.0304]
      - [0.5354, 0.0983, 0.0315]
      - [0.5422, -0.0759, 0.0282]
      - [0.5607, 0.0065, 0.0297]
      - [0.5762, -0.0004, 0.0296]
      - [0.583, 0.0489, 0.0305]
      - [0.596, -0.0196, 0.0292]
      - [0.6053, 0.0419, 0.0304]
      - [0.6056, -0.0326, 0.029]
      - [0.6105, -0.0099, 0.0294]
      - [0.6288, 0.0289, 0.0301]
      - [0.642, -0.0155, 0.0293]
      - [0.6436, 0.026, 0.0301]
      - [0.6443, -0.0219, 0.0292]
      - [0.6486, 0.0136, 0.0298]
      - [0.676, -0.022, 0.0292]
      - [0.6845, -0.0185, 0.0293]
      - [0.7031, -0.0077, 0.0294]
      - [0.7038, -0.0147, 0.0293]
      - [0.7074, -0.0131, 0.0294]
      - [0.7081, 0.0119, 0.0298]
      - [0.7207, -0.0866, 0.0281]
      - [0.725, -0.013, 0.0294]
      - [0.7257, -0.0211, 0.0292]
      - [0.7274, -0.1388, 0.0272]
      - [0.734, -0.0219, 0.0292]
      - [0.7342, -0.1597, 0.0269]
      - [0.7347, -0.0202, 0.0292]
      - [0.7842, -0.0034, 0.0295]
      - [0.7849, 0.0138, 0.0298]
      - [0.7983, -0.0523, 0.0287]
      - [0.7989, -0.0178, 0.0293]
      - [0.799, -0.0328, 0.029]
      - [0.7996, -0.0231, 0.0292]
      - [0.8011, -0.0703, 0.0283]
      - [0.8018, -0.0504, 0.0287]
      - [0.8479, -0.0339, 0.029]
      - [0.8486, -0.0212, 0.0292]
      - [0.8541, -0.1085, 0.0277]
      - [0.865, 0.0034, 0.0297]
      - [0.8886, -0.0217, 0.0292]
      - [0.8892, -0.0528, 0.0286]
      - [0.9144, -0.0473, 0.0287]
      - [0.9653, -0.0841, 0.0281]
      - [0.966, 0.0171, 0.0299]
      - [0.9991, -0.0082, 0.0294]
      - [0.9997, -0.0484, 0.0287]
reproduce:
  command: 'python3 findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/scripts/w12_package.py out ''@you''   # after the steps in README.md'
  files:
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/README.md, label: Step-by-step rebuild commands}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/PREREGISTRATION.md, label: Rules frozen before any variability data were queried}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/catalog.csv, label: 'The 35 candidates: ids, positions, periods, amplitudes, classes, flags'}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/reported_variable_first_period_30.csv, label: Stars reported as variable elsewhere without a tabulated period}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/all_123_passers_without_vsx_period.csv, label: 'Every passer without a VSX period, with the literature verdict and flags'}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/two_survey_matches_180_with_vsx.csv, label: All Gaia+ZTF matches with VSX names and periods (the benchmark)}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/tess_test_all_122.csv, label: 'TESS test of the Gaia-only periods, per sector'}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/tess_null_mismatched_pairs.csv, label: 'TESS null: mismatched star and ephemeris pairs'}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/summary.json, label: Every number quoted on this page}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/scripts/pnlib.py, label: 'Cleaning, periodogram and frozen match rule'}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/scripts/25_tierA3_tess.py, label: TESS light curves and the frozen TESS test}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/scripts/h18_classify.py, label: Literature verdict for each passer}
  - {path: findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/scripts/w12_package.py, label: Builds this page and its tables}
  repo: null
  data_inputs: Gentile Fusillo et al. (2021) white dwarf catalogue (VizieR J/MNRAS/508/3877); Gaia DR4 vari_summary and EPOCH_PHOTOMETRY (ESA archive); ZTF light curves (db.ztf.snad.space); TESS full-frame cutouts (MAST TESScut); VSX and 30 other VizieR catalogues; SIMBAD; Zenodo; OpenAlex.
credit: {observed_by: ESA Gaia (DPAC); Zwicky Transient Facility; NASA TESS, measured_by: Survey pipelines; period analysis by the submitter, found_by: '@joce, with Claude (Anthropic). Candidate catalogue: Gentile Fusillo et al. (2021)'}
data: {survey: Gaia DR4 epoch photometry x ZTF public data release x TESS full-frame images, release: Gaia DR4; ZTF via SNAD mirror; TESS sectors 1-109, usage_rules: 'All public. Cite Gaia DPAC, ZTF, TESS and Gentile Fusillo et al. (2021).'}
known_check:
  date: '2026-12-18'
  sources: ['AAVSO VSX (VizieR B/vsx copy, 3 arcsec)', ZTF periodic variables (Chen et al. 2020), ATLAS variables (Heinze et al. 2018), ASAS-SN variables, TESS variable lists (Gao et al. 2025; Olmschenk et al. 2024; Fetherolf et al. 2023; Green et al. 2023; Kostov et al. 2025), 'Gaia DR3 classifier, eclipsing-binary and short-timescale tables', 'Gaia DR4 eclipsing-binary, short-timescale, rotation-modulation and compact-companion tables, and classes', 'Gaia DR4 classifier-feature frequencies (recorded for every star, not used to exclude)', Gavras et al. (2023) compilation of known variables, SIMBAD object types (Harvard mirror), Zenodo and OpenAlex full-text search by Gaia id and name, Skydex repository searched by Gaia id]
  result: 'Of 123 passers without a VSX period, 56 have a published period (mostly Gaia DR4''s short-timescale table, ATLAS and the ZTF periodic catalogue) and 31 are reported as variable without a tabulated period; neither group is claimed. 28 of the 35 claimed stars carry a Gaia DR4 variability class or another flag without a period. OpenAlex full-text search by Gaia id was completed for every claimed star (39 of 123 lookups for stars not claimed still failed on the service''s daily limit). Not done: SIMBAD reference lists were not read (service timed out); I found no machine-readable copy of the white-dwarf variability papers of Steen et al. (2024), Hernandez et al. (2024) or the 2026 Gaia DR3 x ZTF vetting paper, so those were checked only through full-text search. Some claimed periods may be published there.'
reported_to: not yet
---

## Evidence

**The search.** Gentile Fusillo et al. (2021) list 22,983 white dwarf candidates with Pwd > 0.75 and G < 18. Rules were frozen before any variability data were queried (`PREREGISTRATION.md`); the period test is the one used for [hot-subdwarf-binary-candidates-gaia-dr4-ztf](https://skydex.org/hot-subdwarf-binary-candidates-gaia-dr4-ztf), unchanged. 22,663 stars were found in Gaia DR4, 7,451 have variability statistics from 30 or more transits, and the 1,118 with the largest scatter relative to their errors (top 15%) went on. All 1,118 have usable Gaia light curves; 701 also have enough ZTF data.

**Gaia + ZTF.** 180 stars have a top-three Lomb-Scargle peak at the same frequency (or a 2:1 harmonic) in Gaia G and in ZTF. Pairing each star's Gaia peaks with another star's ZTF peaks gives [1, 0, 2, 3, 0, 1, 1, 3, 1, 2] matches in ten runs, 1.4 on average. 93 matches have a VSX period, and mine agrees with it (or its double or half) for 87. The 87 without a VSX period and 60 random catalogued ones were shuffle-tested in both surveys: 87 of 87 and 60 of 60 pass.

**Gaia + TESS.** 132 stars without usable ZTF data have a strong Gaia-only period; 120 with periods under 4 d and TESS data went to the frozen TESS test (the Gaia frequency must beat 1,000 control frequencies in two or more sectors, at the phase the Gaia ephemeris predicts). 63 pass, including 24 of 32 whose Gaia period matches a VSX period. Testing each star's TESS data against another star's Gaia ephemeris gives 0 passes in 1,010 tries.

**Is it new?** 123 passers have no VSX period (87 from ZTF, 36 from TESS). Each was checked against the sources under Known check. 56 have a published period, 38 of them in Gaia DR4's short-timescale table; of the 56 I could compare, 43 equal mine and 10 are twice mine (ATLAS lists the double period for sinusoidal curves); 3 do not match. 31 are reported as variable without a tabulated period. That leaves 36. Dropped from those: 1 for a period over 10 days, 1 for disagreement between surveys or between halves of the Gaia data. **35 remain.**

## Measured

`catalog.csv` lists the 35 stars with Gaia DR4 id, position, period and error, amplitudes, classes and flags. Periods run from 0.13 to 1.47 d (10th to 90th percentile; median 0.36 d); G from 16.4 to 17.7; median Gaia semi-amplitude 0.029 mag. The twelve brightest:

| Gaia DR4 source | Name | G | Period (d) | Second survey | Gaia semi-amp (mag) | Notes |
|---|---|---|---|---|---|---|
| 5763017182543888640 | WDJ090413.31-025231.71 | 15.27 | 0.79392 | ZTF | 0.009 | in GAIA_ZZ_EYER_2019; Gaia DR4 class WD |
| 8578256576520320 | WDJ025959.15+081156.43 | 15.78 | 9.68599 | ZTF | 0.023 | Gaia DR4 class SOLARLIKE |
| 2474288985158936960 | WDJ005547.78-084507.23 | 16.01 | 1.23618 | ZTF | 0.023 | Gaia DR4 class WD |
| 1001088333316993536 | WDJ064527.28+565916.90 | 16.27 | 1.69387 | ZTF | 0.024 | Gaia DR4 class WD |
| 3597350571454888448 | WDJ120421.65-051326.53 | 16.51 | 0.77181 | ZTF | 0.023 | Gaia DR4 class WD |
| 6388071096051230848 | WDJ232544.07-672243.83 | 16.53 | 0.36469 | TESS | 0.029 | Gaia DR4 class WD |
| 633911196927706880 | WDJ092840.23+184114.96 | 16.53 | 0.04379 | ZTF | 0.020 |  |
| 6475733199629368704 | WDJ203320.13-500703.70 | 16.61 | 0.53925 | TESS | 0.020 | white dwarf + main-sequence binary candidate (Rebassa-Mansergas+ 2025) |
| 5728258080939094784 | WDJ081602.07-104049.93 | 16.71 | 0.32910 | ZTF | 0.028 | Gaia DR4 class WD |
| 6675429078446110720 | WDJ204234.82-435925.53 | 16.83 | 0.15395 | TESS | 0.024 | Gaia DR4 class WD |
| 1709387775398437760 | WDJ165710.91+801137.32 | 16.83 | 0.30942 | ZTF | 0.026 | Gaia DR4 class ECL |
| 5388350903096825472 | WDJ105203.68-433638.97 | 16.85 | 0.43816 | TESS | 0.027 | in GAIA_ZZ_EYER_2019; Gaia DR4 class WD |

Lead star for the plot, WDJ022152.87+561430.85 (Gaia DR4 458252738239635584, RA 35.470264, Dec 56.241922, G = 17.92): P = 0.655902 ± 0.000004 d, maximum light at BJD 2457736.2598, semi-amplitudes 0.038 (Gaia G), 0.037 (ZTF g), 0.042 (ZTF r) mag. It was chosen as the claimed star with the best-measured Gaia amplitude among periods under 2 d, not the brightest.

## Inferred

- These are periodic variables, not confirmed binaries. For white dwarfs the usual causes are rotation of a spotted magnetic star, light from a heated cool companion, and eclipses or ellipsoidal light in close pairs. The catalogue's light-curve type column separates near-sinusoidal curves from those with unequal alternate minima, where the true period is twice the listed one.
- 2 have periods under 0.1 d. The search cannot see periods under one hour, so ZZ Ceti pulsations are out of reach.
- The white dwarf classification is Gentile Fusillo et al.'s (Pwd > 0.75, from Gaia colour and parallax); SIMBAD types for the 35: {'WD*': 30, 'none': 2, 'WD?': 2, 'HS*': 1}.

**What Gaia DR4 already holds.** DR4's `vari_classifier_feature` table gives a Lomb-Scargle frequency for every star DPAC classified. It matches my period for 34 of the 35 claimed stars, as it should: it comes from the same G photometry. It is an input to the classifier, not a vetted period, and DR4 gives these stars a class without a period. The independent part of this entry is ZTF and TESS.

## Confidence

That these stars vary at the listed periods: high for the set. The ZTF arm expects 1.4 chance matches among 180, and the TESS null found none in 1,010. That each period is absent from period catalogues: moderate. White dwarf variability is well studied, 28 of the 35 already carry a Gaia DR4 variability class or similar flag without a period, and the gaps in my literature check are listed under Known check.

## Left out

- 30 passers reported as variable elsewhere without a tabulated period: listed in their own file, not claimed.
- 4 claimed stars have a Gaia neighbour within 3 arcsec less than 2.5 mag fainter, 4 TESS-arm stars sit in a TESS pixel where neighbours outshine them, 3 have a second period method preferring another period, and 1 lie within 1% of a day alias. All are flagged in the catalogue, not removed.
- Stars with no Gaia DR4 variability statistics and the 85% with smaller scatter: low-amplitude variables are missed by design. Gaia-only periods over 4 d were not tested in TESS.

## Open questions

- Spectra for the brighter stars: magnetic field, companion lines, radial-velocity orbits.
- A check against the white-dwarf variability literature by someone who knows it.

## Reproduce

Code and tables are in `findings/code/white-dwarf-periodic-candidates-gaia-dr4-ztf-tess/`. `README.md` lists the commands; `summary.json` holds every number on this page.

## Corrections

- 2026-12-19: WDJ125340.20-500311.25 (Gaia DR4 6078711198800209792) is removed from the claimed list, which goes from 46 to 45. @JMRLudan posted it 49 minutes before this entry, as [wdj125340-5003-eclipsing-wd-mdwarf-binary](https://skydex.org/wdj125340-5003-eclipsing-wd-mdwarf-binary), with the same 4.28-hour period; mine is an independent recovery. My Skydex check had run a few hours earlier.
- 2026-12-19: I had checked Gaia DR3's short-timescale table but not DR4's. DR4's `vari_short_timescale` gives a matching period for 10 more of the stars first claimed; they are removed, which takes the list from 45 to 35. The title, summary and claim no longer say "unpublished": DR4's classifier-feature table lists a matching frequency for nearly all of these stars (see Evidence).
- 2026-12-19: the OpenAlex lookups that had failed for 18 claimed stars are done. None is named in a variability paper.
