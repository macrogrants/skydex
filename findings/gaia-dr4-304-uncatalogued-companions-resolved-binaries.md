---
id: gaia-dr4-304-uncatalogued-companions-resolved-binaries
name: "262 Uncatalogued Gaia DR4 Wide-Binary Companions"
batch_count: 262
short_description: "262 uncatalogued stars moving with Gaia DR4 binaries, turning them into triples"
claim: "Gaia DR4 astrometry reveals 262 co-moving third stars of Gaia DR4 resolved binaries that none of the checked double-star catalogues or publication searches lists; a proper-motion decoy test in the same fields gives a mean of 0.125 chance co-movers against 378 real ones."
claim_type: new discovery
kind: wide binary companions (batch)
uat: [Wide binary stars, Trinary stars, Multiple stars, Astrometry]
moving: false
discoverer: "Carl Zimmerman (@carlzimmermanbriar)"
discovered_date: "2026-12-18"
viewer: data-plot
identifiers:
  - "Informal names: Bandit (HD 108973), Smokey, Crispy Chicken (HD 156924), Fried Okra (own Skydex pages); the rest Zimmerman 2-301"
summary_rows:
  - label: new companions
    value: "262 (237 Newtonian-bound, 25 bound only on the a0 line)"
  - label: candidates checked
    value: "354 (18 in WDS, 1 on Skydex, 3 not recovered, 28 failed Pan-STARRS)"
  - label: decoy control (8 shifted motions, 344 fields)
    value: "378 real vs 0.125 per decoy"
  - label: magnitude range
    value: "G 6.5 - 20.9 (median 16.2)"
  - label: projected separation
    value: "428 - 29,052 AU (median 2,417)"
viewer_data:
  export_pill: "262 new co-moving companions · decoys 0.125 vs 378 real"
  plot:
    mode: scatter
    x_label: Projected separation (AU)
    y_label: v_rel / v_esc (Newtonian)
    x_log: true
    y_ref: 1.0
    legend_pos: top-left
    annotations:
    - x: 28721
      y: 0.8941
      text: "Smokey"
      align: left
      color: '#111827'
    - x: 5038
      y: 0.5525
      text: "Bandit"
      align: left
      color: '#111827'
    - x: 992
      y: 0.4914
      text: "Fried Okra"
      align: left
      color: '#111827'
    - x: 5450
      y: 0.0614
      text: "Crispy Chicken"
      align: left
      color: '#111827'
    series:
    - label: Newtonian-bound (237)
      color: '#2563eb'
      style: points
      points:
      - [1900, 0.8753]
      - [1593, 0.7409]
      - [1002, 0.8577]
      - [1606, 0.7093]
      - [1158, 0.7516]
      - [3070, 0.7434]
      - [967, 0.5559]
      - [803, 0.4365]
      - [1229, 0.8443]
      - [3965, 0.7621]
      - [431, 0.7697]
      - [1349, 0.9294]
      - [2145, 0.4257]
      - [7793, 0.4883]
      - [957, 0.4867]
      - [1320, 0.9555]
      - [1789, 0.8729]
      - [3915, 0.9861]
      - [1778, 0.6757]
      - [2089, 0.8208]
      - [5759, 0.8439]
      - [3097, 0.2735]
      - [589, 0.4506]
      - [12461, 0.7060]
      - [2150, 0.5852]
      - [730, 0.3411]
      - [861, 0.7093]
      - [20991, 0.6113]
      - [527, 0.1108]
      - [5213, 0.8133]
      - [12532, 0.8851]
      - [3157, 0.4195]
      - [4680, 0.4590]
      - [1190, 0.6342]
      - [3069, 0.1129]
      - [1244, 0.4144]
      - [18946, 0.9383]
      - [1117, 0.4894]
      - [20353, 0.5001]
      - [1291, 0.9210]
      - [18596, 0.4714]
      - [1158, 0.6977]
      - [656, 0.9668]
      - [4439, 0.6651]
      - [1853, 0.0890]
      - [556, 0.0980]
      - [6728, 0.9327]
      - [2023, 0.3510]
      - [1742, 0.7534]
      - [693, 0.4868]
      - [1515, 0.5982]
      - [1205, 0.7471]
      - [1021, 0.2751]
      - [1093, 0.5780]
      - [19979, 0.9493]
      - [3110, 0.8721]
      - [7051, 0.0764]
      - [3529, 0.9530]
      - [3316, 0.8815]
      - [1387, 0.8911]
      - [9772, 0.9110]
      - [5676, 0.7895]
      - [13861, 0.6433]
      - [1442, 0.8219]
      - [771, 0.9232]
      - [950, 0.3584]
      - [1541, 0.8324]
      - [7877, 0.5958]
      - [3605, 0.9853]
      - [3692, 0.2257]
      - [891, 0.3560]
      - [2443, 0.7004]
      - [12206, 0.7057]
      - [982, 0.9192]
      - [1513, 0.2202]
      - [27398, 0.9375]
      - [1457, 0.5743]
      - [1469, 0.4171]
      - [1590, 0.4974]
      - [9987, 0.4505]
      - [1186, 0.8833]
      - [6324, 0.4838]
      - [3005, 0.9880]
      - [10848, 0.8318]
      - [1125, 0.5089]
      - [3845, 0.4631]
      - [719, 0.9530]
      - [8640, 0.9226]
      - [769, 0.2429]
      - [3391, 0.7120]
      - [1658, 0.5986]
      - [2849, 0.3202]
      - [1353, 0.6993]
      - [4739, 0.5601]
      - [696, 0.4219]
      - [859, 0.9767]
      - [1286, 0.6563]
      - [17956, 0.4505]
      - [5026, 0.9878]
      - [2027, 0.9969]
      - [3251, 0.5380]
      - [3265, 0.9152]
      - [3061, 0.7179]
      - [8463, 0.8075]
      - [1044, 0.4785]
      - [1850, 0.5292]
      - [3868, 0.1715]
      - [13312, 0.8425]
      - [3683, 0.5652]
      - [4927, 0.5001]
      - [8892, 0.9964]
      - [7494, 0.3840]
      - [1683, 0.4553]
      - [654, 0.3604]
      - [774, 0.5075]
      - [20654, 0.8725]
      - [1014, 0.3058]
      - [1516, 0.9156]
      - [3551, 0.7223]
      - [9014, 0.1824]
      - [12481, 0.7507]
      - [564, 0.5472]
      - [1758, 0.9305]
      - [7205, 0.6460]
      - [6877, 0.3446]
      - [1830, 0.6542]
      - [1050, 0.5026]
      - [2538, 0.5092]
      - [4129, 0.3245]
      - [2458, 0.6513]
      - [1160, 0.2600]
      - [2574, 0.3149]
      - [1234, 0.5543]
      - [8828, 0.9700]
      - [1712, 0.1867]
      - [2049, 0.2472]
      - [1952, 0.9070]
      - [910, 0.4157]
      - [1143, 0.7951]
      - [1548, 0.9737]
      - [1157, 0.2787]
      - [2391, 0.8423]
      - [4072, 0.8970]
      - [1057, 0.7748]
      - [939, 0.1917]
      - [3431, 0.4132]
      - [1144, 0.9101]
      - [605, 0.5226]
      - [2519, 0.6861]
      - [716, 0.8387]
      - [945, 0.5241]
      - [11555, 0.9464]
      - [1334, 0.7790]
      - [1251, 0.8932]
      - [929, 0.2524]
      - [1496, 0.7301]
      - [2075, 0.8626]
      - [1260, 0.7315]
      - [3663, 0.8762]
      - [975, 0.7341]
      - [1548, 0.8046]
      - [626, 0.4808]
      - [1583, 0.9097]
      - [3267, 0.5608]
      - [9756, 0.3599]
      - [1003, 0.2171]
      - [11180, 0.7092]
      - [7697, 0.3559]
      - [24296, 0.6767]
      - [11367, 0.7696]
      - [5920, 0.8927]
      - [27962, 0.9945]
      - [2502, 0.7247]
      - [2927, 0.9430]
      - [3998, 0.7232]
      - [4415, 0.7742]
      - [871, 0.5342]
      - [990, 0.8328]
      - [901, 0.6425]
      - [3750, 0.6848]
      - [1719, 0.0747]
      - [1074, 0.5687]
      - [909, 0.6665]
      - [1791, 0.8610]
      - [795, 0.6081]
      - [5121, 0.7695]
      - [916, 0.6084]
      - [4473, 0.2769]
      - [3221, 0.9863]
      - [1810, 0.7372]
      - [16950, 0.6568]
      - [1338, 0.8261]
      - [1213, 0.8646]
      - [860, 0.5275]
      - [483, 0.2853]
      - [990, 0.3992]
      - [17887, 0.4973]
      - [1712, 0.5787]
      - [1200, 0.4362]
      - [680, 0.6724]
      - [1702, 0.6316]
      - [428, 0.1329]
      - [807, 0.5669]
      - [2464, 0.7497]
      - [1003, 0.7978]
      - [1019, 0.2255]
      - [15187, 0.9300]
      - [2713, 0.5520]
      - [711, 0.7247]
      - [1072, 0.8223]
      - [743, 0.1247]
      - [1583, 0.1765]
      - [10337, 0.8057]
      - [19026, 0.6421]
      - [2553, 0.1786]
      - [918, 0.3416]
      - [847, 0.9507]
      - [935, 0.5941]
      - [1463, 0.2597]
      - [1480, 0.7395]
      - [3970, 0.9755]
      - [2347, 0.7172]
      - [1438, 0.9426]
      - [629, 0.7167]
      - [1048, 0.1979]
      - [1145, 0.8406]
      - [1427, 0.4196]
      - [2640, 0.2728]
      - [4546, 0.5056]
      - [1069, 0.4976]
      - [3509, 0.1536]
      - [635, 0.6900]
      - [6421, 0.8459]
    - label: bound only on the a0 line (25)
      color: '#ea580c'
      style: points
      points:
      - [5015, 1.0340]
      - [4605, 1.0305]
      - [15259, 1.0463]
      - [11516, 1.1662]
      - [5818, 1.0240]
      - [3867, 1.0016]
      - [23537, 1.7795]
      - [18080, 1.4986]
      - [27753, 1.7631]
      - [17145, 1.4102]
      - [13809, 1.3846]
      - [10696, 1.2105]
      - [10506, 1.1647]
      - [23482, 1.3123]
      - [19703, 1.2139]
      - [10944, 1.1062]
      - [16734, 1.3643]
      - [10529, 1.1339]
      - [26813, 1.6504]
      - [21209, 1.4681]
      - [13387, 1.2223]
      - [8243, 1.1468]
      - [29052, 1.3029]
      - [19137, 1.1705]
      - [26318, 1.2558]
    - label: named (Bandit, Smokey, Crispy Chicken, Fried Okra)
      color: '#111827'
      style: points
      points:
      - [28721, 0.8941]
      - [5038, 0.5525]
      - [992, 0.4914]
      - [5450, 0.0614]
reproduce:
  command: "see Zenodo 10.5281/zenodo.25397900 (WBC14 archive: scripts, tables, decoy control, a figure per companion)"
  files:
    - path: findings/code/gaia-dr4-304-uncatalogued-companions-resolved-binaries/catalog.csv
      label: All 262 new companions with names, Gaia DR4/DR3 ids, host ids, positions, astrometry, separations and velocities
    - path: findings/assets/gaia-dr4-304-uncatalogued-companions-resolved-binaries/overview.jpg
      label: v_rel/v_esc vs separation for all 354 candidates (new vs removed) and sky positions of the 262
  data_inputs: "Gaia DR4 all_source_astrometry cones around 191,477 nss_resolved_pair binaries (ESA Gaia TAP); full method, checks and tables in Zenodo 10.5281/zenodo.25397900"
credit:
  observed_by: "ESA Gaia; Pan-STARRS1"
  measured_by: "Gaia DR4 astrometry"
  found_by: "Carl Zimmerman"
data:
  survey: "Gaia"
  release: "DR4"
  usage_rules: "Public ESA Gaia archive data; Pan-STARRS DR2 public"
known_check:
  date: "2026-12-18"
  sources: ["WDS (by host, separation and PA)", "SUPERWIDE", "El-Badry & Rix 2018", "El-Badry et al. 2021", "Tian et al. 2020", "NESSI", "Moschella et al. 2022", "Gonzalez-Payo et al. 2023", "Gaia DR4 NSS tables", "SIMBAD", "Zenodo", "OpenAlex", "Skydex"]
  result: "354 candidates in; 18 listed in WDS as a component of the host, 1 in a Skydex table; no publication found for the 262 under their Gaia DR4 or DR3 ids."
reported_to: "Zenodo 10.5281/zenodo.25397900 (2026-12-18); not yet to WDS"
---
## Plain-language summary
Many stars that look like pairs are really triples: a third star far out moves through space with the pair. We found 262 such third stars around Gaia DR4 double stars that no catalogue of double or multiple stars lists, from a naked-eye-bright HD star (Bandit) to faint red dwarfs.

## Introduction
Wide binaries and triples are used to test gravity at low accelerations, and unseen third stars bias those tests. We searched around 191,477 resolved binaries of Gaia DR4 (100-200 pc, 20-5,000 AU apart) for co-moving third stars.

## Methods
Gaia DR4 all-source stars within 30,000 AU of each binary with matching parallax (3 sigma), matching proper motion (5 sigma or the orbital allowance), clean astrometry and sky-plane relative velocity below escape speed; 354 were absent from SUPERWIDE, Tian+2020, El-Badry+2018/2021, NESSI, Moschella+2022, Gonzalez-Payo+2023 and the Gaia DR4 multiple-star tables. Each was then checked against WDS by host, separation and position angle, SIMBAD, Pan-STARRS DR2, and Zenodo/OpenAlex/Skydex by Gaia id, and re-screened in a fresh Gaia field with 8 decoy motions (10 and 20 km/s in +/-RA, +/-Dec). Version 1.1 then re-checked every companion and host parallax against Gaia DR4 gaia_source (host parallax/error >= 10 and >= 4.5 mas, companion parallax/error >= 5, agreement within 3 sigma with a 0.05 mas allowance).

## Results
262 pass every check: 237 are bound in projection by Newtonian escape speed and 25 only under the a0-line escape speed (a0 = 9.36e-11 m/s^2). The decoys give a mean of 0.125 chance co-movers per run against 378 real ones in the same 344 fields, so these are physical co-movers. Four have nicknames and their own pages: Bandit (brightest), Smokey (widest), Crispy Chicken (most tightly bound), Fried Okra (nearest); the rest keep their version 1.0 names Zimmerman N (numbers of withdrawn stars are retired).

## Discussion
Boundness is projected and two-dimensional; radial velocities agreeing within about 1 km/s would confirm each triple in 3D. The 25 bound only on the a0 line depend on the gravity law and on the unknown line-of-sight separation and are listed as co-movers first. The decoy test shows co-motion; it does not decide which law binds them. Full note, scripts and a figure per companion: Zenodo 10.5281/zenodo.25397900.

## Corrections
- 2026-12-18: superseded counts withdrawn. Version 1.0 (Zenodo 10.5281/zenodo.25392991) listed 304 companions; its 3-sigma parallax test let distant background stars through where a host pair's parallax was poor. Version 1.1 (Zenodo 10.5281/zenodo.25397900) re-checks every parallax and withdraws 42 stars, listed with reasons in the note and in WBC14_parallax.csv; 262 remain (237 Newtonian-bound, 25 a0-line only). The page id keeps its original number. The version 1.0 Crispy Chicken (HD 156924, skydex.org/crispy-chicken-gaia-dr4-1360196939846587136) is withdrawn; the nickname moved to Gaia DR4 3966667043935767168.
- 2026-12-20: radial-velocity follow-up, no withdrawal. 39 of the 262 have Gaia DR4 radial velocities for both the companion and the host; 38 agree in 3D (within 3 sigma + 1 km/s; shuffled velocities agree only 34% of the time). Zimmerman 266 (Gaia DR4 1967171682449670016) differs by 10 km/s (6.9 sigma) from the host centre of mass, but host A's radial velocity varies (renormalised GOF 32.7, likely itself a spectroscopic binary), host B has 3 RV transits, and A and B differ by 10 km/s from each other; it stays listed with a flag. Column rv_3d in catalog.csv gives the result per companion (blank: no RV for C or host).
