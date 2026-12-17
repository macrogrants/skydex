---
id: sadie-bd01-254
name: "Sadie (BD+01 254)"
short_description: "Two unequal eclipses repeat every 3.24 days in K2 and TESS observations."
claim: "Eclipse timings spanning nearly eight years support an eclipsing binary candidate associated with BD+01 254 at a period of 3.236933 days."
claim_type: candidate
kind: eclipsing binary candidate
uat: ["Eclipsing binary stars"]
moving: false
discoverer: "@yaosio (AI-assisted archival search)"
github: [yaosio]
discovered_date: "2026-12-17"
viewer: data-plot
images:
  survey: auto
  fov_arcsec: 90
coords: {ra_deg: 20.890296, dec_deg: 2.724701}
identifiers: ["BD+01 254", "TYC 24-23-1", "EPIC 220304223", "TIC 399723316", "Gaia DR3 2559617237867109888", "2MASS J01233369+0243298"]
summary_rows:
  - {label: Period, value: "3.236933 d", dim: "29 primary timings"}
  - {label: Primary minimum, value: "2457431.5514", dim: "BJD TDB"}
  - {label: Primary depth, value: "2.65–2.92%", dim: "K2 and TESS"}
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (primary eclipse at zero)"
    y_label: "Flux change from median (%)"
    series: [{"label": "K2 C8", "points": [[-0.1975, 0.0877], [-0.1925, 0.2077], [-0.1875, 0.1136], [-0.1825, 0.1139], [-0.1775, 0.1325], [-0.1725, 0.1189], [-0.1675, 0.115], [-0.1625, 0.069], [-0.1575, 0.0571], [-0.1525, 0.028], [-0.1475, -0.0078], [-0.1425, 0.0341], [-0.1375, -0.0322], [-0.1325, -0.0054], [-0.1275, -0.0391], [-0.1225, -0.0055], [-0.1175, -0.0612], [-0.1125, -0.0928], [-0.1075, -0.0288], [-0.1025, -0.1219], [-0.0975, -0.0432], [-0.0925, -0.0737], [-0.0875, -0.1031], [-0.0825, -0.0911], [-0.0775, -0.1388], [-0.0725, -0.131], [-0.0675, -0.1326], [-0.0625, -0.1385], [-0.0575, -0.1481], [-0.0525, -0.2114], [-0.0475, -0.1746], [-0.0425, -0.1603], [-0.0375, -0.1953], [-0.0325, -0.1711], [-0.0275, -0.1893], [-0.0225, -0.2013], [-0.0175, -0.3868], [-0.0125, -1.0668], [-0.0075, -2.0462], [-0.0025, -2.6194], [0.0025, -2.6528], [0.0075, -2.0772], [0.0125, -1.0066], [0.0175, -0.3269], [0.0225, -0.1571], [0.0275, -0.1477], [0.0325, -0.1176], [0.0375, -0.1066], [0.0425, -0.0543], [0.0475, -0.1067], [0.0525, -0.1013], [0.0575, -0.1073], [0.0625, -0.0804], [0.0675, -0.0961], [0.0725, -0.1226], [0.0775, -0.1185], [0.0825, -0.1016], [0.0875, -0.0217], [0.0925, -0.0375], [0.0975, -0.0099], [0.1025, -0.0102], [0.1075, -0.0018], [0.1125, 0.0028], [0.1175, 0.0231], [0.1225, 0.0374], [0.1275, 0.0435], [0.1325, 0.0577], [0.1375, 0.0413], [0.1425, 0.0663], [0.1475, 0.1009], [0.1525, 0.1155], [0.1575, 0.1185], [0.1625, 0.0944], [0.1675, 0.1292], [0.1725, 0.1439], [0.1775, 0.1414], [0.1825, 0.1597], [0.1875, 0.1809], [0.1925, 0.1818], [0.1975, 0.1594], [0.2025, 0.2225], [0.2075, 0.2629], [0.2125, 0.2886], [0.2175, 0.2803], [0.2225, 0.3049], [0.2275, 0.3046], [0.2325, 0.3689], [0.2375, 0.2787], [0.2425, 0.2705], [0.2475, 0.2298], [0.2525, 0.3129], [0.2575, 0.3637], [0.2625, 0.3849], [0.2675, 0.389], [0.2725, 0.4057], [0.2775, 0.4148], [0.2825, 0.4231], [0.2875, 0.3959], [0.2925, 0.3878], [0.2975, 0.4096], [0.3025, 0.3681], [0.3075, 0.356], [0.3125, 0.2868], [0.3175, 0.2974], [0.3225, 0.2132], [0.3275, 0.2298], [0.3325, 0.2208], [0.3375, 0.1979], [0.3425, 0.306], [0.3475, 0.2317], [0.3525, 0.1845], [0.3575, 0.1909], [0.3625, 0.1919], [0.3675, 0.1832], [0.3725, 0.1347], [0.3775, 0.1229], [0.3825, 0.097], [0.3875, 0.0866], [0.3925, 0.0823], [0.3975, 0.0548], [0.4025, 0.0002], [0.4075, 0.0379], [0.4125, 0.0025], [0.4175, 0.0128], [0.4225, -0.0317], [0.4275, -0.0169], [0.4325, -0.0747], [0.4375, -0.0605], [0.4425, -0.0673], [0.4475, -0.0558], [0.4525, -0.0634], [0.4575, -0.1213], [0.4625, -0.066], [0.4675, -0.1211], [0.4725, -0.1405], [0.4775, -0.1563], [0.4825, -0.1594], [0.4875, -0.3063], [0.4925, -0.4896], [0.4975, -0.6335], [0.5025, -0.6468], [0.5075, -0.5491], [0.5125, -0.3806], [0.5175, -0.2551], [0.5225, -0.2413], [0.5275, -0.2279], [0.5325, -0.2329], [0.5375, -0.2176], [0.5425, -0.2071], [0.5475, -0.2785], [0.5525, -0.1982], [0.5575, -0.1803], [0.5625, -0.1787], [0.5675, -0.1478], [0.5725, -0.1289], [0.5775, -0.1316], [0.5825, -0.1125], [0.5875, -0.1447], [0.5925, -0.1473], [0.5975, -0.0462], [0.6025, -0.1756], [0.6075, -0.0373], [0.6125, -0.0439], [0.6175, -0.0005], [0.6225, -0.0353], [0.6275, -0.0057], [0.6325, -0.0152], [0.6375, -0.1028], [0.6425, 0.0356], [0.6475, 0.034], [0.6525, 0.0375], [0.6575, 0.0394], [0.6625, 0.0622], [0.6675, 0.073], [0.6725, 0.0811], [0.6775, 0.1366], [0.6825, 0.0832], [0.6875, 0.1708], [0.6925, 0.1208], [0.6975, 0.1315], [0.7025, 0.1385], [0.7075, 0.1329], [0.7125, 0.1247], [0.7175, 0.1604], [0.7225, 0.1427], [0.7275, 0.147], [0.7325, 0.1604], [0.7375, 0.1443], [0.7425, 0.1586], [0.7475, 0.1719], [0.7525, 0.1547], [0.7575, 0.1397], [0.7625, 0.1839], [0.7675, 0.1411], [0.7725, 0.1432], [0.7775, 0.0787], [0.7825, 0.0891], [0.7875, 0.0988], [0.7925, 0.0977], [0.7975, 0.1569]]}, {"label": "TESS 42, 43, 70", "points": [[-0.1975, 0.0055], [-0.1925, 0.0173], [-0.1875, 0.006], [-0.1825, -0.0001], [-0.1775, -0.0089], [-0.1725, -0.0002], [-0.1675, -0.0218], [-0.1625, 0.0098], [-0.1575, 0.0097], [-0.1525, 0.0012], [-0.1475, 0.0069], [-0.1425, 0.0077], [-0.1375, 0.0091], [-0.1325, -0.0105], [-0.1275, 0.0199], [-0.1225, 0.0062], [-0.1175, 0.0019], [-0.1125, 0.0026], [-0.1075, 0.0208], [-0.1025, 0.0095], [-0.0975, 0.0146], [-0.0925, 0.0039], [-0.0875, 0.0001], [-0.0825, 0.033], [-0.0775, 0.0023], [-0.0725, 0.0051], [-0.0675, 0.0129], [-0.0625, -0.0153], [-0.0575, 0.0132], [-0.0525, 0.019], [-0.0475, -0.0082], [-0.0425, -0.0066], [-0.0375, 0.0024], [-0.0325, 0.0], [-0.0275, 0.0037], [-0.0225, 0.0037], [-0.0175, -0.1174], [-0.0125, -1.0203], [-0.0075, -1.9818], [-0.0025, -2.6116], [0.0025, -2.5772], [0.0075, -1.9892], [0.0125, -0.9661], [0.0175, -0.1037], [0.0225, -0.0173], [0.0275, -0.0193], [0.0325, -0.0066], [0.0375, 0.0066], [0.0425, -0.0034], [0.0475, 0.0147], [0.0525, -0.0049], [0.0575, 0.0152], [0.0625, -0.0111], [0.0675, -0.0092], [0.0725, 0.0073], [0.0775, 0.0194], [0.0825, 0.0013], [0.0875, 0.0013], [0.0925, 0.0158], [0.0975, -0.009], [0.1025, -0.0008], [0.1075, 0.0076], [0.1125, 0.0009], [0.1175, 0.0063], [0.1225, 0.002], [0.1275, 0.0153], [0.1325, 0.0113], [0.1375, 0.0013], [0.1425, 0.0185], [0.1475, 0.0078], [0.1525, 0.0176], [0.1575, 0.0215], [0.1625, 0.0227], [0.1675, 0.0057], [0.1725, 0.0187], [0.1775, 0.009], [0.1825, 0.0217], [0.1875, 0.0202], [0.1925, 0.0148], [0.1975, 0.0158], [0.2025, 0.008], [0.2075, 0.0195], [0.2125, 0.0232], [0.2175, 0.0076], [0.2225, 0.012], [0.2275, 0.0053], [0.2325, 0.0113], [0.2375, 0.0177], [0.2425, 0.0107], [0.2475, -0.0058], [0.2525, 0.0113], [0.2575, -0.0007], [0.2625, 0.019], [0.2675, 0.0215], [0.2725, -0.0047], [0.2775, 0.0165], [0.2825, -0.0042], [0.2875, 0.0016], [0.2925, 0.0027], [0.2975, -0.0081], [0.3025, 0.0001], [0.3075, -0.0083], [0.3125, -0.0155], [0.3175, -0.0004], [0.3225, -0.0138], [0.3275, 0.0106], [0.3325, -0.0093], [0.3375, -0.0056], [0.3425, -0.0076], [0.3475, 0.0042], [0.3525, -0.0044], [0.3575, -0.009], [0.3625, -0.0173], [0.3675, -0.0096], [0.3725, 0.0002], [0.3775, -0.0075], [0.3825, -0.0131], [0.3875, -0.0085], [0.3925, -0.0138], [0.3975, 0.0083], [0.4025, -0.0007], [0.4075, -0.0049], [0.4125, 0.0066], [0.4175, 0.0011], [0.4225, -0.019], [0.4275, 0.0073], [0.4325, -0.0004], [0.4375, 0.027], [0.4425, -0.0002], [0.4475, 0.0232], [0.4525, 0.0248], [0.4575, 0.0184], [0.4625, 0.0197], [0.4675, 0.0343], [0.4725, 0.0249], [0.4775, 0.0155], [0.4825, -0.0103], [0.4875, -0.2102], [0.4925, -0.4592], [0.4975, -0.6405], [0.5025, -0.6384], [0.5075, -0.4778], [0.5125, -0.202], [0.5175, -0.0186], [0.5225, 0.0365], [0.5275, 0.0272], [0.5325, 0.0397], [0.5375, 0.0329], [0.5425, 0.0244], [0.5475, 0.0289], [0.5525, 0.0182], [0.5575, 0.0383], [0.5625, 0.0241], [0.5675, 0.0102], [0.5725, 0.006], [0.5775, 0.0185], [0.5825, 0.0162], [0.5875, 0.0094], [0.5925, -0.0033], [0.5975, -0.0069], [0.6025, 0.0155], [0.6075, 0.007], [0.6125, 0.0019], [0.6175, -0.0205], [0.6225, 0.0027], [0.6275, -0.0052], [0.6325, -0.0138], [0.6375, 0.0065], [0.6425, 0.0111], [0.6475, 0.0149], [0.6525, 0.0061], [0.6575, 0.0148], [0.6625, 0.0063], [0.6675, 0.0056], [0.6725, 0.0098], [0.6775, 0.0071], [0.6825, 0.0013], [0.6875, -0.0018], [0.6925, 0.0223], [0.6975, 0.0038], [0.7025, 0.0227], [0.7075, -0.0089], [0.7125, -0.007], [0.7175, 0.0134], [0.7225, 0.0039], [0.7275, 0.0139], [0.7325, 0.0082], [0.7375, 0.0016], [0.7425, 0.0128], [0.7475, -0.006], [0.7525, 0.0111], [0.7575, 0.0045], [0.7625, 0.0017], [0.7675, -0.0], [0.7725, -0.003], [0.7775, 0.0032], [0.7825, 0.0159], [0.7875, 0.0018], [0.7925, -0.0001], [0.7975, 0.0047]]}]
reproduce:
  command: "python3 findings/code/sadie-bd01-254/analyze.py --verify"
  files:
    - {path: findings/code/sadie-bd01-254/analyze.py, label: "Fetch light curves, fit times and regenerate phase bins"}
    - {path: findings/code/sadie-bd01-254/verify.py, label: "Pixel localization, benchmark periods and controls"}
    - {path: findings/code/sadie-bd01-254/timings.csv, label: "65 fitted minima in BJD TDB (integer cycles are primaries)"}
  data_inputs: "Run in a clean directory with Python 3, NumPy, SciPy, pandas, Astropy, Matplotlib and curl. MAST K2 C8 EPIC 220304223, QLP TIC 399723316 and TESSCut sectors 42, 43 and 70. Omit --verify for timing only."
credit:
  observed_by: "NASA Kepler/K2, NASA TESS and ESA Gaia"
  measured_by: "Kepler pipeline, MIT Quick-Look Pipeline, Gaia DPAC and @yaosio with OpenAI Codex"
  found_by: "@yaosio with OpenAI Codex"
data:
  survey: "K2, TESS, Gaia"
  release: "K2 Campaign 8, TESS QLP and full-frame images in sectors 42, 43, 70, Gaia DR3"
  usage_rules: "Public MAST and Gaia Archive products. Derived measurements and code only. Benchmark periods from the AAVSO International Variable Star Index."
known_check:
  date: "2026-12-17"
  sources: ["Skydex", "SIMBAD", "AAVSO VSX", "SB9", "Gaia DR3 and DR4", "Villanova TESS EB catalog", "NASA Exoplanet Archive"]
  result: "The host is known. No matching binary ephemeris identified in these checks. VSX returned no entry within 0.01 degree. Literature and catalog coverage are incomplete. No claim of priority."
reported_to: "not yet"
---

## Plain-language summary

Every 3.24 days, BD+01 254 dims by almost three percent. A shallower dip halfway through each cycle suggests that two stars take turns blocking each other's light. Sadie is a working nickname for the candidate system.

## Introduction

A search of 150 Gaia DR3 sources with large radial velocity ranges and no DR3 non-single-star flag led to this target. Its robust velocity range of 129 km/s prompted a search for eclipses in [K2 and TESS](https://exofop.ipac.caltech.edu/tess/target.php?id=399723316).

## Methods

We fitted Gaussian dips with local linear baselines to quality-zero K2 and MIT QLP photometry, requiring coverage on both sides of minimum. We fitted a linear ephemeris to primary times and plotted median relative flux in phase bins of width 0.005. We checked the source in difference images and performed post-selection controls with a separate box least squares search over 0.7–7 days on Sector 42 pixels.

## Results

Eleven K2 and 18 TESS primary minima give a period of 3.236933 days with formal event-bootstrap scatter of 0.00000026 day, excluding correlated systematics. The 36 secondary minima fall near phase 0.5, with median depths of 0.50% in K2 and about 0.74% in TESS. Across three TESS sectors the primary difference centroids lie 0.010–0.015 pixel from the stellar image center.

| Sector 42 check | Result |
|---|---|
| Independent period search | 3.236736 days |
| Three VSX benchmarks with periods withheld | KQ Psc recovered within 0.02%, two others at half-period |
| Box search score | 220.33 versus maxima of 127.91 for 12 field controls and 163.95 for 200 daily block shifts |

## Discussion

These controls test coherence, without establishing a survey-wide false-alarm probability. Apparent saturation limits K2 localization, and the TESS offsets cannot exclude an unresolved blend. Phase-resolved spectroscopy could test whether the velocity of BD+01 254 follows the eclipse ephemeris and constrain the companion mass.
