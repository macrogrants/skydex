---
id: hot-subdwarf-binary-candidates-gaia-dr4-ztf
name: 49 Hot Subdwarf Binary Candidates
batch_count: 49
short_description: 49 hot subdwarf candidates whose Gaia DR4 period is confirmed by ZTF and is in no period catalogue
subtitle: 'lead: Gaia DR4 1985860695759886592, 3.1-hour period, 0.42 mag peak to peak (this star''s period is also in Gaia DR4''s short-timescale table)'
claim: '70 stars from the Culpan et al. (2022) hot subdwarf candidate catalogue show the same photometric period (median 0.30 d) in Gaia DR4 epoch photometry and in ZTF, pass a shuffle test in both surveys, and are absent from VSX, the ZTF and ATLAS variable catalogues, Barlow et al. (2022) and the Gaia eclipsing-binary tables. Most are probably close binaries. Corrected 2026-12-19: 21 of the original 70 have a matching period in Gaia DR4''s short-timescale table and are no longer claimed; 49 remain (see Corrections).'
claim_type: new discovery
status: candidate
kind: hot-subdwarf-close-binary-candidates
moving: false
discoverer: '@joce, with Claude (Anthropic)'
discovered_date: '2026-12-15'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 60
  survey: ps1
  blink_surveys: [ps1, dss2]
coords: {ra_deg: 344.334167, dec_deg: 49.659261, epoch_mjd: null}
identifiers: [Gaia DR4 1985860695759886592, Gaia DR4 6890604496138900992, Gaia DR4 404233147851724928, Gaia DR4 6836768803364909056, Gaia DR4 5694405943289480192, Gaia DR4 4377255570857421952, Gaia DR4 4596183218012137728, Gaia DR4 4081247494274264704, Gaia DR4 3030785694385862528, Gaia DR4 1821044834773863040, Gaia DR4 4202377116941956096, Gaia DR4 4077855329137356928]
summary_rows:
- {label: lead star, value: 'P = 0.129656 d · G = 17.52 · semi-amplitude 0.211 (Gaia G), 0.181 (ZTF g), 0.230 (ZTF r) mag', dim: 'Gaia DR4 class ECL, no period published'}
- {label: sample, value: '61,585 candidates → 3,236 most variable → 1,468 with Gaia and ZTF data → 382 two-survey matches', dim: 'chance matches per run: 6.2'}
- {label: blind benchmark, value: 212 of 234 stars with a VSX period recovered at that period, dim: or its double or half}
- {label: new, value: 70 stars; 16 are spectroscopically confirmed hot subdwarfs, dim: 'corrected 2026-12-19: 49 after removing 21 with Gaia DR4 short-timescale periods'}
- {label: colour, value: amplitude larger in r than in g for 48 of 66, dim: as a heated cool companion gives}
viewer_data:
  plot:
    mode: phase
    x_label: Phase (P = 0.129656 d, 0 = Gaia maximum light)
    y_label: Magnitude minus median
    invert_y: true
    series:
    - label: Gaia DR4 G minus median (113 visits)
      color: '#1d4ed8'
      style: points
      points:
      - [0.0068, -0.3447, 0.0787]
      - [0.0225, -0.287, 0.0041]
      - [0.0229, -0.2889, 0.0061]
      - [0.0311, -0.2775, 0.0051]
      - [0.0333, -0.2755, 0.0056]
      - [0.0339, -0.2869, 0.0058]
      - [0.0386, -0.2848, 0.0033]
      - [0.0417, -0.2747, 0.0052]
      - [0.0439, -0.2776, 0.0046]
      - [0.0465, -0.2682, 0.0064]
      - [0.0729, -0.2171, 0.0049]
      - [0.0731, -0.255, 0.005]
      - [0.0777, -0.2503, 0.0052]
      - [0.0859, -0.2384, 0.0037]
      - [0.0957, -0.2351, 0.0046]
      - [0.1091, -0.2197, 0.006]
      - [0.113, -0.2029, 0.0055]
      - [0.1155, -0.209, 0.0044]
      - [0.1318, -0.1973, 0.0059]
      - [0.1674, -0.1527, 0.0063]
      - [0.1834, -0.1138, 0.0072]
      - [0.1868, -0.1097, 0.0085]
      - [0.1883, -0.1157, 0.0052]
      - [0.1929, -0.1125, 0.0041]
      - [0.1985, -0.1134, 0.0053]
      - [0.2103, -0.095, 0.0065]
      - [0.2433, -0.0511, 0.0131]
      - [0.2517, -0.0287, 0.0062]
      - [0.2831, 0.0125, 0.0072]
      - [0.2863, 0.0156, 0.0027]
      - [0.2903, 0.0201, 0.008]
      - [0.2919, 0.0168, 0.0054]
      - [0.2951, 0.0183, 0.0066]
      - [0.3132, 0.0474, 0.006]
      - [0.322, 0.0559, 0.0029]
      - [0.3421, 0.0743, 0.0054]
      - [0.3441, 0.0683, 0.0108]
      - [0.349, 0.0832, 0.0055]
      - [0.3568, 0.082, 0.005]
      - [0.3609, 0.0965, 0.011]
      - [0.3625, 0.0919, 0.005]
      - [0.3725, 0.1109, 0.0054]
      - [0.3861, 0.1189, 0.0052]
      - [0.3926, 0.1108, 0.0051]
      - [0.3972, 0.1125, 0.0054]
      - [0.3986, 0.1255, 0.0069]
      - [0.401, 0.1118, 0.008]
      - [0.4024, 0.1138, 0.0073]
      - [0.4041, 0.1111, 0.0037]
      - [0.4069, 0.1181, 0.006]
      - [0.4103, 0.1202, 0.006]
      - [0.4111, 0.1193, 0.0069]
      - [0.4362, 0.1256, 0.0062]
      - [0.4496, 0.1383, 0.0046]
      - [0.4545, 0.1107, 0.0045]
      - [0.4678, 0.121, 0.004]
      - [0.4691, 0.1294, 0.0085]
      - [0.4694, 0.1255, 0.0045]
      - [0.4708, 0.1236, 0.0054]
      - [0.4717, 0.1295, 0.0074]
      - [0.4904, 0.0572, 0.0145]
      - [0.507, 0.1326, 0.011]
      - [0.5073, 0.1321, 0.0055]
      - [0.5241, 0.1285, 0.0077]
      - [0.5388, 0.1575, 0.0069]
      - [0.5422, 0.1343, 0.0057]
      - [0.5428, 0.126, 0.0093]
      - [0.5776, 0.114, 0.0045]
      - [0.5933, 0.1223, 0.0075]
      - [0.6018, 0.1152, 0.0047]
      - [0.6043, 0.1075, 0.0041]
      - [0.6066, 0.1215, 0.0063]
      - [0.6175, 0.1025, 0.0077]
      - [0.6175, 0.1013, 0.0133]
      - [0.6199, 0.1103, 0.0097]
      - [0.6438, 0.1182, 0.0091]
      - [0.6438, 0.0901, 0.0168]
      - [0.6448, 0.0847, 0.0082]
      - [0.6567, 0.0607, 0.0079]
      - [0.6725, 0.0494, 0.0075]
      - [0.6819, 0.052, 0.006]
      - [0.688, 0.0556, 0.0099]
      - [0.7126, 0.0176, 0.0045]
      - [0.7142, 0.01, 0.0093]
      - [0.7195, 0.0, 0.0028]
      - [0.7241, -0.0098, 0.0073]
      - [0.7384, -0.0258, 0.0081]
      - [0.7411, -0.0281, 0.0078]
      - [0.7425, -0.0265, 0.005]
      - [0.7488, -0.0454, 0.0195]
      - [0.7568, -0.1686, 0.2018]
      - [0.7575, -0.0614, 0.003]
      - [0.7637, -0.0535, 0.0076]
      - [0.7697, -0.0013, 0.0611]
      - [0.7811, -0.0779, 0.0049]
      - [0.7901, -0.0904, 0.0055]
      - [0.8016, -0.0963, 0.006]
      - [0.809, -0.14, 0.006]
      - [0.8225, -0.1328, 0.0053]
      - [0.8278, -0.1358, 0.0045]
      - [0.8282, -0.1427, 0.0056]
      - [0.8362, -0.1463, 0.0058]
      - [0.8393, -0.1533, 0.0043]
      - [0.8572, -0.1747, 0.0069]
      - [0.8629, -0.1875, 0.007]
      - [0.8662, -0.2343, 0.0312]
      - [0.9016, -0.2563, 0.0075]
      - [0.9198, -0.2634, 0.007]
      - [0.9276, -0.2625, 0.0041]
      - [0.9362, -0.2647, 0.0055]
      - [0.9531, -0.2745, 0.0057]
      - [0.9633, -0.2794, 0.007]
      - [0.9722, -0.272, 0.0069]
    - label: ZTF g minus median (83 points)
      color: '#15803d'
      style: points
      points:
      - [0.0468, -0.1639, 0.0206]
      - [0.0504, -0.1683, 0.0205]
      - [0.0596, -0.1637, 0.0206]
      - [0.0713, -0.1627, 0.0206]
      - [0.0743, -0.1572, 0.0206]
      - [0.0778, -0.1374, 0.0208]
      - [0.1651, -0.0979, 0.0212]
      - [0.1715, -0.1081, 0.0211]
      - [0.1774, -0.0841, 0.0213]
      - [0.1809, -0.0625, 0.0215]
      - [0.1905, -0.0448, 0.0217]
      - [0.2072, 0.0, 0.0222]
      - [0.2139, -0.0188, 0.022]
      - [0.2174, -0.0684, 0.0215]
      - [0.2372, 0.0, 0.0222]
      - [0.2406, 0.011, 0.0223]
      - [0.2499, 0.0173, 0.0224]
      - [0.2534, 0.0262, 0.0225]
      - [0.2691, 0.051, 0.0228]
      - [0.2719, 0.0689, 0.023]
      - [0.2796, 0.0419, 0.0227]
      - [0.2837, 0.0999, 0.0233]
      - [0.302, 0.044, 0.0227]
      - [0.3293, 0.1423, 0.0239]
      - [0.3299, 0.1047, 0.0234]
      - [0.4476, 0.1459, 0.0239]
      - [0.451, 0.1606, 0.0241]
      - [0.466, 0.17, 0.0242]
      - [0.4671, 0.2009, 0.0246]
      - [0.4705, 0.1624, 0.0241]
      - [0.4767, 0.237, 0.0251]
      - [0.4933, 0.2135, 0.0248]
      - [0.5021, 0.2044, 0.0247]
      - [0.5056, 0.204, 0.0247]
      - [0.5192, 0.165, 0.0242]
      - [0.5845, 0.1723, 0.0243]
      - [0.5879, 0.1612, 0.0241]
      - [0.5889, 0.1904, 0.0245]
      - [0.6058, 0.1435, 0.0239]
      - [0.6097, 0.1839, 0.0244]
      - [0.6563, 0.1545, 0.024]
      - [0.6787, 0.1135, 0.0235]
      - [0.6788, 0.1244, 0.0236]
      - [0.6822, 0.0892, 0.0232]
      - [0.6965, 0.0834, 0.0231]
      - [0.7, 0.0658, 0.0229]
      - [0.7063, 0.0901, 0.0232]
      - [0.7098, 0.122, 0.0236]
      - [0.7138, 0.1331, 0.0238]
      - [0.7178, 0.1028, 0.0234]
      - [0.7241, 0.124, 0.0236]
      - [0.7276, 0.0673, 0.023]
      - [0.738, 0.1187, 0.0236]
      - [0.7576, 0.0785, 0.0231]
      - [0.7612, 0.0521, 0.0228]
      - [0.7947, -0.0041, 0.0222]
      - [0.818, -0.0075, 0.0221]
      - [0.8316, -0.0457, 0.0217]
      - [0.8351, -0.0302, 0.0219]
      - [0.8493, -0.0788, 0.0214]
      - [0.8519, -0.0674, 0.0215]
      - [0.8737, -0.0797, 0.0214]
      - [0.8773, -0.0756, 0.0214]
      - [0.883, -0.1133, 0.021]
      - [0.8855, -0.0952, 0.0212]
      - [0.8922, -0.1016, 0.0212]
      - [0.9074, -0.1027, 0.0211]
      - [0.9078, -0.1216, 0.021]
      - [0.9115, -0.1361, 0.0208]
      - [0.9352, -0.1264, 0.0209]
      - [0.9369, -0.1421, 0.0208]
      - [0.9404, -0.1774, 0.0204]
      - [0.9456, -0.1466, 0.0207]
      - [0.9491, -0.1416, 0.0208]
      - [0.9612, -0.1209, 0.021]
      - [0.9629, -0.1736, 0.0205]
      - [0.9646, -0.1621, 0.0206]
      - [0.9681, -0.1417, 0.0208]
      - [0.9689, -0.1404, 0.0208]
      - [0.9716, -0.1681, 0.0205]
      - [0.9757, -0.1486, 0.0207]
      - [0.9926, -0.1713, 0.0205]
      - [0.9961, -0.1595, 0.0206]
    - label: ZTF r minus median (93 points)
      color: '#b91c1c'
      style: points
      points:
      - [0.0014, -0.2395, 0.0181]
      - [0.0049, -0.2558, 0.0179]
      - [0.0112, -0.2324, 0.0181]
      - [0.0298, -0.2404, 0.0181]
      - [0.0332, -0.2402, 0.0181]
      - [0.0337, -0.2353, 0.0181]
      - [0.0601, -0.2256, 0.0182]
      - [0.0788, -0.1987, 0.0184]
      - [0.0791, -0.1853, 0.0186]
      - [0.0826, -0.2066, 0.0184]
      - [0.0832, -0.2167, 0.0183]
      - [0.0909, -0.196, 0.0185]
      - [0.1138, -0.1904, 0.0185]
      - [0.1366, -0.1309, 0.0191]
      - [0.1401, -0.1521, 0.0189]
      - [0.1681, -0.1391, 0.019]
      - [0.1763, -0.1193, 0.0192]
      - [0.1772, -0.0919, 0.0194]
      - [0.1808, -0.0725, 0.0196]
      - [0.1868, -0.0665, 0.0197]
      - [0.2113, -0.0838, 0.0195]
      - [0.2241, -0.0276, 0.0201]
      - [0.2276, -0.0125, 0.0202]
      - [0.2349, -0.0153, 0.0202]
      - [0.2384, -0.0394, 0.02]
      - [0.2571, -0.0154, 0.0202]
      - [0.2606, -0.0125, 0.0202]
      - [0.272, 0.1009, 0.0215]
      - [0.2755, 0.0885, 0.0214]
      - [0.2807, 0.0747, 0.0212]
      - [0.2841, 0.0809, 0.0213]
      - [0.2849, 0.0569, 0.021]
      - [0.3491, 0.1063, 0.0216]
      - [0.3659, 0.1358, 0.0219]
      - [0.3899, 0.186, 0.0225]
      - [0.4108, 0.1951, 0.0227]
      - [0.4143, 0.1885, 0.0226]
      - [0.4213, 0.2241, 0.023]
      - [0.4527, 0.2211, 0.023]
      - [0.4637, 0.2388, 0.0232]
      - [0.4672, 0.2015, 0.0227]
      - [0.476, 0.2177, 0.0229]
      - [0.4957, 0.2435, 0.0233]
      - [0.4966, 0.2427, 0.0233]
      - [0.4986, 0.1948, 0.0226]
      - [0.5, 0.2219, 0.023]
      - [0.5019, 0.2419, 0.0233]
      - [0.5022, 0.2386, 0.0232]
      - [0.5051, 0.1917, 0.0226]
      - [0.5053, 0.2232, 0.023]
      - [0.5144, 0.2342, 0.0232]
      - [0.5285, 0.2248, 0.023]
      - [0.5319, 0.2045, 0.0228]
      - [0.5453, 0.2281, 0.0231]
      - [0.5503, 0.2132, 0.0229]
      - [0.552, 0.2235, 0.023]
      - [0.5539, 0.2268, 0.0231]
      - [0.5571, 0.2261, 0.0231]
      - [0.5605, 0.2273, 0.0231]
      - [0.609, 0.1952, 0.0227]
      - [0.6187, 0.1618, 0.0222]
      - [0.6227, 0.1997, 0.0227]
      - [0.6273, 0.174, 0.0224]
      - [0.634, 0.1624, 0.0222]
      - [0.6375, 0.1532, 0.0221]
      - [0.6825, 0.1144, 0.0217]
      - [0.6984, 0.1443, 0.022]
      - [0.7156, 0.0831, 0.0213]
      - [0.7345, 0.083, 0.0213]
      - [0.759, 0.0075, 0.0204]
      - [0.7625, -0.018, 0.0202]
      - [0.7658, 0.0424, 0.0208]
      - [0.7734, 0.0409, 0.0208]
      - [0.7735, 0.0181, 0.0206]
      - [0.7924, 0.0, 0.0204]
      - [0.8495, -0.082, 0.0195]
      - [0.8529, -0.0941, 0.0194]
      - [0.8597, -0.166, 0.0187]
      - [0.8632, -0.0988, 0.0194]
      - [0.8779, -0.1458, 0.0189]
      - [0.8815, -0.1572, 0.0188]
      - [0.8828, -0.1107, 0.0192]
      - [0.8839, -0.1245, 0.0191]
      - [0.8875, -0.136, 0.019]
      - [0.8932, -0.1437, 0.0189]
      - [0.896, -0.179, 0.0186]
      - [0.8996, -0.1726, 0.0187]
      - [0.9184, -0.1664, 0.0187]
      - [0.92, -0.1911, 0.0185]
      - [0.922, -0.1703, 0.0187]
      - [0.9235, -0.2171, 0.0183]
      - [0.9385, -0.1905, 0.0185]
      - [0.9811, -0.2136, 0.0183]
reproduce:
  command: 'python3 findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/scripts/h06_final.py   # after the steps in README.md'
  files:
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/README.md, label: Step-by-step rebuild commands}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/PREREGISTRATION.md, label: Frozen rules and one dated amendment}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/catalog.csv, label: 'The 70 candidates: ids, positions, periods, epochs, amplitudes, shape, classes'}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/all_119_tier_a_not_in_vsx.csv, label: 'All 119 passing stars not in VSX, with the reason each was or was not claimed'}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/screen_passes_382_with_vsx.csv, label: All 382 two-survey matches with VSX names and periods (the benchmark)}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/summary.json, label: Every number quoted on this page}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/scripts/pnlib.py, label: 'Cleaning, periodogram and frozen match rule'}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/scripts/h06_final.py, label: Novelty status and consistency flags}
  - {path: findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/dr4_period_audit.csv, label: 'Correction of 2026-12-19: Gaia DR4 periods for every star, and which stars are still claimed'}
  repo: null
  data_inputs: Culpan et al. (2022) hotsd table (VizieR J/A+A/662/A40); Gaia DR4 vari_summary and EPOCH_PHOTOMETRY (ESA archive); ZTF light curves (db.ztf.snad.space); VSX, Chen et al. (2020), Heinze et al. (2018), Barlow et al. (2022) via VizieR.
credit: {observed_by: ESA Gaia (DPAC); Zwicky Transient Facility, measured_by: Survey pipelines; period analysis by the submitter, found_by: '@joce, with Claude (Anthropic). Candidate catalogue: Culpan et al. (2022)'}
data: {survey: Gaia DR4 epoch photometry x ZTF public data release, release: Gaia DR4; ZTF via SNAD mirror (data to 2025), usage_rules: 'All public. Cite Gaia DPAC, ZTF and Culpan et al. (2022).'}
known_check:
  date: '2026-12-15'
  sources: ['AAVSO VSX (VizieR B/vsx copy, 3 arcsec; the AAVSO site blocks scripts)', 'ZTF periodic variables (Chen et al. 2020, J/ApJS/249/18)', 'ATLAS variables (Heinze et al. 2018, J/AJ/156/241)', 'Barlow et al. (2022, J/ApJ/928/20), tables 1 and 5', 'Gaia DR3 classifier, eclipsing-binary and short-timescale tables (ESA archive)', Gaia DR4 eclipsing-binary table, SIMBAD object types (Harvard mirror), Culpan et al. (2022) known hot subdwarfs, skydex.org/llms.txt by Gaia id]
  result: 'Of 119 passing stars not in VSX, 26 are in the ZTF periodic catalogue, 11 have an ATLAS class and period, 4 are in Gaia DR4''s eclipsing-binary table, 1 is in Barlow et al., 1 is already on Skydex and 1 is a SIMBAD variable; those are not claimed. Not checked: the TESS eclipsing-binary catalogue and Schaffenroth et al. (2022), which timed out, and the wider hot-subdwarf literature. Some of the 70 may have published periods I did not find.'
reported_to: not yet
---

## Evidence

**The search.** The catalogue of Culpan et al. (2022) lists 61,585 hot subluminous star candidates. Rules were frozen before any variability data were queried (`PREREGISTRATION.md`); the period test is the one used for [gaia-dr4-ztf-pn-binary-central-stars](https://skydex.org/gaia-dr4-ztf-pn-binary-central-stars), unchanged. 60,677 stars were found in Gaia DR4, 21,572 have variability statistics from 30 or more transits, and the 3,236 with the largest scatter relative to their errors (top 15%) went on. 1,850 of those have ZTF data; Gaia light curves were downloaded for 1,560 before ESA's server began to fail, and 1,468 have enough data in both surveys.

**Two-survey match.** 382 stars have a top-three Lomb-Scargle peak at the same frequency (or a 2:1 harmonic) in Gaia G and in ZTF. Pairing each star's Gaia peaks with another star's ZTF peaks gives [3, 7, 10, 3, 9, 7, 8, 5, 5, 5] matches in ten runs, 6.2 on average.

**Blind benchmark.** 254 of the 382 are in VSX; 234 have a period there, and my period agrees with it (or its double or half) for 212 (91%).

**Shuffle test.** The 128 matches not in VSX and 60 random catalogued ones were shuffle-tested in both surveys: 119 of 128 and 57 of 60 pass.

**Is it new?** The VSX copy I could reach misses stars that other catalogues hold, so each of the 119 was also checked against the ZTF periodic catalogue, ATLAS, Barlow et al. (2022), Gaia DR3 and DR4 tables, SIMBAD and Skydex. 44 turned out to be known (see Known check). Of the 75 left, 5 were dropped for inconsistency between surveys or for periods over 10 days. **70 remain.**

**What they look like.** Amplitudes agree between Gaia and ZTF and the two surveys agree in phase for every claimed star. 57 are near-sinusoidal, 11 show unequal alternate minima (the orbit is then twice the listed period), and 2 are strongly non-sinusoidal. In 48 of the 66 with both ZTF bands the amplitude is larger in r than in g, the mark of a cool companion heated by a hot star.

## Measured

`catalog.csv` lists the 70 stars with Gaia DR4 id, position, period and error, epoch of maximum light, semi-amplitudes in Gaia G, ZTF g and ZTF r, Gaia-to-ZTF phase offsets, light-curve shape terms, false-alarm numbers and classes from other sources. Periods run from 0.09 to 2.7 d (10th to 90th percentile; median 0.30 d); G from 14.1 to 17.2; median Gaia semi-amplitude 0.025 mag.

Lead star, Gaia DR4 1985860695759886592 (RA 344.334167, Dec 49.659261, G = 17.52): P = 0.129656 d, maximum light at BJD 2457914.6706, semi-amplitudes 0.211 (Gaia G), 0.181 (ZTF g), 0.230 (ZTF r) mag; ZTF leads Gaia in phase by +0.020 (g) and +0.015 (r) cycles.

## Inferred

- Most of the 70 are probably close binaries: hot subdwarfs with heated red-dwarf or brown-dwarf companions (reflection effect), or ellipsoidal systems with white-dwarf companions. This rests on period range, sinusoidal shape and the red-heavy amplitudes; none has a radial-velocity orbit here.
- 16 are spectroscopically confirmed hot subdwarfs (Culpan et al.'s known list). The rest are candidates from colour and parallax only; that list also contains blue horizontal-branch stars, cataclysmic variables and white dwarf plus main-sequence pairs.
- 10 have periods under 0.1 d, where slow pulsations of hot subdwarfs are an alternative to orbits.

## Confidence

That these stars vary at the listed periods: high for the set (two surveys, 6 chance matches expected among 382, 91% agreement with catalogued periods), so perhaps one or two of the 70 are chance matches. That each is unpublished: moderate; see Known check for what was and was not searched. That each is a binary: a judgment call, likely for most.

## Left out

- 290 stage-1 stars with ZTF data whose Gaia light curves could not be downloaded (server errors), and all stage-1 stars south of the ZTF footprint (1,386).
- 39,105 catalogue stars with no usable Gaia DR4 variability statistics, and the 85% with smaller scatter: low-amplitude binaries are missed by design.
- 28 of the claimed stars carry ATLAS's "dubious" flag (possible variability, no class); 6 are in Barlow et al.'s list of high-variability candidates without a published period. Both are marked in the catalogue.

## Open questions

- Spectra and radial velocities for the brighter stars, to confirm binarity and companion type.
- A check against the live AAVSO index and the hot-subdwarf binary literature by someone with access.
- TESS for the bright ones; the southern half of the sample once ESA's server recovers.

## Reproduce

Code and tables are in `findings/code/hot-subdwarf-binary-candidates-gaia-dr4-ztf/`. `README.md` lists the commands; `summary.json` holds every number on this page.

## Corrections

- 2026-12-19: I had checked Gaia DR3's short-timescale table but not DR4's. Gaia DR4's `vari_short_timescale` table gives a matching period for 21 of the 70 stars claimed here; those are no longer claimed, which leaves 49. 3 more are in that table with a different period and stay. Gaia DR4's `vari_classifier_feature` table also lists a matching Lomb-Scargle frequency for 66 of the 70: it comes from the same Gaia photometry and is a classifier input, not a vetted period, so the Gaia-side period was already public and what this entry adds is the second survey. `dr4_period_audit.csv` lists every star with both Gaia DR4 values and whether it is still claimed. The lead star plotted here, Gaia DR4 1985860695759886592, is one of the stars no longer claimed.
