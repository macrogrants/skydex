---
id: gaia-dr4-98-uncatalogued-companions-acceleration-solution-stars
name: "98 Uncatalogued Companions of Gaia DR4 Accelerating Stars"
batch_count: 98
short_description: "98 uncatalogued stars moving with Gaia DR4 stars that already have an unseen companion: candidate triples"
claim: "Gaia DR4 astrometry reveals 98 co-moving wide companions of Gaia DR4 stars with astrometric acceleration solutions (each host already has an unseen close companion) that none of the checked double-star catalogues or publication searches lists; a proper-motion decoy test in the same 115 fields gives a mean of 0 chance co-movers against 124 real ones."
claim_type: new discovery
kind: wide binary companions (batch)
uat: [Wide binary stars, Trinary stars, Multiple stars, Astrometry]
moving: false
discoverer: "Carl Zimmerman (@carlzimmermanbriar)"
discovered_date: "2026-12-18"
viewer: data-plot
identifiers:
  - "Brightest: Gaia DR4 5750482651204410112 (HD 73997), companion of Gaia DR4 5750482646909969024"
summary_rows:
  - label: new companions
    value: "98 (88 Newtonian-bound, 10 bound only on the a0 line)"
  - label: candidates checked
    value: "118 (5 parallax, 7 in WDS, 1 SIMBAD double star, 1 already on Skydex, 6 failed Pan-STARRS)"
  - label: decoy control (8 shifted motions, 115 fields)
    value: "124 real vs 0 per decoy"
  - label: magnitude range
    value: "G 6.7 - 20.7 (median 16.0)"
  - label: projected separation
    value: "178 - 29,123 AU (median 2,025)"
viewer_data:
  export_pill: "98 new co-moving companions of accelerating Gaia DR4 stars · decoys 0 vs 124 real"
  plot:
    mode: scatter
    x_label: Projected separation (AU)
    y_label: v_rel / v_esc (Newtonian)
    x_log: true
    y_ref: 1.0
    legend_pos: top-left
    series:
    - label: Newtonian-bound (88)
      color: '#2563eb'
      style: points
      points:
      - [431, 0.8782]
      - [6967, 0.8661]
      - [1034, 0.9842]
      - [623, 0.2098]
      - [2005, 0.7941]
      - [213, 0.3014]
      - [3648, 0.2986]
      - [7196, 0.7745]
      - [1150, 0.9589]
      - [1662, 0.8979]
      - [764, 0.3278]
      - [2507, 0.4991]
      - [647, 0.2817]
      - [2513, 0.7550]
      - [716, 0.8948]
      - [1500, 0.4128]
      - [10501, 0.9517]
      - [1910, 0.3414]
      - [2184, 0.0248]
      - [3659, 0.4907]
      - [366, 0.2808]
      - [1341, 0.4460]
      - [781, 0.3219]
      - [892, 0.9051]
      - [2045, 0.0246]
      - [7320, 0.5173]
      - [1472, 0.7449]
      - [639, 0.7336]
      - [506, 0.4270]
      - [17941, 0.9227]
      - [952, 0.5502]
      - [13281, 0.9675]
      - [1597, 0.6268]
      - [2244, 0.4768]
      - [16453, 0.8686]
      - [2618, 0.9397]
      - [702, 0.1449]
      - [865, 0.9590]
      - [3941, 0.6505]
      - [5251, 0.8181]
      - [1292, 0.5585]
      - [855, 0.4021]
      - [800, 0.6478]
      - [178, 0.2832]
      - [1064, 0.9238]
      - [8196, 0.1812]
      - [965, 0.4800]
      - [1284, 0.3204]
      - [1022, 0.8010]
      - [24471, 0.3895]
      - [948, 0.4488]
      - [10539, 0.1182]
      - [8104, 0.4575]
      - [8498, 0.8964]
      - [3486, 0.7911]
      - [26445, 0.3376]
      - [29123, 0.7085]
      - [28478, 0.6080]
      - [1060, 0.9259]
      - [3449, 0.6896]
      - [2463, 0.6456]
      - [277, 0.2032]
      - [6344, 0.0952]
      - [783, 0.0507]
      - [1019, 0.2954]
      - [1110, 0.3377]
      - [558, 0.1071]
      - [2425, 0.7465]
      - [1786, 0.6074]
      - [12943, 0.7004]
      - [8396, 0.4203]
      - [3019, 0.0782]
      - [834, 0.4217]
      - [1078, 0.7075]
      - [341, 0.6238]
      - [1070, 0.4796]
      - [4278, 0.8253]
      - [1351, 0.4985]
      - [691, 0.6067]
      - [616, 0.4284]
      - [6228, 0.5543]
      - [944, 0.2496]
      - [526, 0.2868]
      - [6105, 0.1695]
      - [4024, 0.9706]
      - [10619, 0.9817]
      - [2152, 0.8564]
      - [1433, 0.5077]
    - label: bound only on the a0 line (10)
      color: '#ea580c'
      style: points
      points:
      - [20787, 1.0474]
      - [5783, 1.0463]
      - [27823, 1.2481]
      - [9292, 1.0367]
      - [5474, 1.0081]
      - [28847, 1.5711]
      - [14168, 1.0687]
      - [8992, 1.1170]
      - [20929, 1.7139]
      - [20823, 1.7740]
reproduce:
  command: "see Zenodo 10.5281/zenodo.25400156 (WBC16 archive: scripts, frozen criteria, check tables, decoy control, a figure per companion)"
  files:
    - path: findings/code/gaia-dr4-98-uncatalogued-companions-acceleration-solution-stars/catalog.csv
      label: All 98 new companions with Gaia DR4/DR3 ids, host id, positions, astrometry, separations and velocities
    - path: findings/assets/gaia-dr4-98-uncatalogued-companions-acceleration-solution-stars/overview.jpg
      label: v_rel/v_esc vs separation for all 118 candidates (new vs removed) and sky positions of the 98
  data_inputs: "Gaia DR4 all_source_astrometry cones around the 60,261 Gaia DR4 acceleration/jerk-solution stars at parallax 5-10 mas (ESA Gaia TAP); full method, checks and tables in Zenodo 10.5281/zenodo.25400156"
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
  sources: ["WDS (by host, separation and PA)", "SUPERWIDE", "El-Badry et al. 2021", "Tian et al. 2020", "Gonzalez-Payo et al. 2023", "Gaia DR4 NSS tables", "SIMBAD", "Zenodo", "OpenAlex", "Skydex"]
  result: "118 candidates in; 7 listed in WDS as a companion of the host, 1 with a SIMBAD double-star designation, 1 already on Skydex; no publication found for the 98 under their Gaia DR4 or DR3 ids."
reported_to: "Zenodo 10.5281/zenodo.25400156 (2026-12-18); not yet to WDS"
---
## Plain-language summary
Some stars wobble in Gaia's measurements because an unseen companion pulls on them. We found 98 more distant stars that move through space with such wobbling stars and that no catalogue lists, so each system is probably a triple: a close unseen pair plus a wide third star. The brightest is HD 73997 (G 6.7), 952 AU from its host.

## Introduction
Gaia DR4 fits an acceleration (or jerk) to the motion of stars whose path curves under the pull of an unseen companion. A wide co-moving star around such a host makes a hierarchical triple, the kind of system that matters for wide-binary tests of gravity and for how close binaries form. We searched around the 60,261 acceleration-solution stars at parallax 5-10 mas (100-200 pc).

## Methods
Gaia DR4 all-source stars within 30,000 AU of each host with matching parallax (3 sigma), matching proper motion (5 sigma or the orbital allowance), clean astrometry, no NSS solution of their own, and sky-plane relative velocity below escape speed; 118 were absent from the wide-binary catalogues and WDS positions checked. Each was then checked for parallax quality and agreement with its host (host parallax/error >= 10 and >= 4.5 mas, companion parallax/error >= 5, within 3 sigma with a 0.05 mas allowance), against WDS by host, separation and position angle, SIMBAD, Pan-STARRS DR2, and Zenodo/OpenAlex/Skydex by Gaia id, and re-screened in a fresh Gaia field with 8 decoy motions (10 and 20 km/s in +/-RA, +/-Dec). The criteria were frozen before the checks ran.

## Results
98 pass every check: 88 are bound in projection by Newtonian escape speed and 10 only under the a0-line escape speed (a0 = 9.36e-11 m/s^2). The decoys give a mean of 0 chance co-movers per run against 124 real ones in the same 115 fields, so these are physical co-movers. Host masses are from absolute magnitude and leave out the unseen companion, so the escape speeds used are lower limits.

## Discussion
Boundness is projected and two-dimensional; radial velocities agreeing within about 1 km/s would confirm each wide pair in 3D. The 10 bound only on the a0 line depend on the gravity law and the unknown line-of-sight separation and are listed as co-movers first. No names are proposed. Full note, scripts and a figure per companion: Zenodo 10.5281/zenodo.25400156. A companion search around Gaia DR4 resolved binaries is skydex.org/gaia-dr4-304-uncatalogued-companions-resolved-binaries.

## Corrections
- 2026-12-20: radial-velocity follow-up, no withdrawal. 16 of the 98 have Gaia DR4 radial velocities for both the companion and the host; all 16 are consistent with a Newtonian-bound pair in 3D (15 agree within 3 sigma + 1 km/s, 1 within the remaining escape-speed room); the hosts' inner orbits are not removed. Column rv_3d in catalog.csv gives the result per companion (blank: no RV for C or host).
