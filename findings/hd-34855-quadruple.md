---
id: hd-34855-quadruple
name: HD 34855 and 2MASS J05205385+0943292 quadruple candidate
short_description: Two Gaia binaries 9.49″ apart at 89 pc form a candidate 2+2 hierarchical quadruple.
subtitle: Gaia DR4 2+2 candidate · inner periods 1,006 d and 572 d · 290 light-years
claim: Gaia DR4 resolves HD 34855 and 2MASS J05205385+0943292 as two sources 9.49″ apart at 89.0 pc. Gaia publishes
  an inner orbit for each. Independent epoch refits, HD 34855’s radial velocities, and the wide pair’s matched
  parallaxes and projected motion support a four-body 2+2 hierarchical quadruple candidate, ((Aa+Ab)+(Ba+Bb)).
claim_type: archival candidate
status: candidate
kind: hierarchical-quadruple-candidate
moving: false
discoverer: Rohan Bhatt (@risingmoonscholar)
discovered_date: '2026-12-11'
viewer: data-plot
coords:
  ra_deg: 80.22177180988172
  dec_deg: 9.724794205459167
  epoch_mjd: 57936.375
identifiers:
- HD 34855
- HIP 24971
- BD+09 806
- SAO 112654
- TYC 703-1653-1
- TIC 371690297
- 2MASS J05205322+0943287
- 2MASS J05205385+0943292
- Gaia DR4 3338718017530563840
- Gaia DR4 3338718116314494464
images:
  cutout: findings/assets/hd-34855-quadruple/cutout.webp
  cutout_label: 2MASS Ks, 40″ field (north up, east left). A’s core is saturated.
  fov_arcsec: 40
  scale_label: 10″ (about 890 au at 89.0 pc)
summary_rows:
- label: Aa+Ab
  value: Gaia period 1,005.72 ± 1.18 d · photocentre 9.25 mas
  dim: 58 epoch RVs fit the astrometric orbit with one ≥0.81 M☉ companion
- label: Ba+Bb
  value: Gaia period 572.15 ± 2.19 d · photocentre 1.63 mas
  dim: 37 transits clear of the diffraction-spike geometry still give a 572.86 d orbit
- label: Wide pair
  value: 9.49″ · 845 au projected · 89.0 pc
  dim: Tangential speed 1.33 km/s · projected escape speed 2.56 km/s
- label: Stability
  value: 5.08× (A) and 6.56× (B) above the Mardling–Aarseth threshold
  dim: At outer eccentricity 0.9 with outer semimajor axis set to the projected separation
viewer_data:
  export_pill: Gaia DR4 photocentre refits · Aa+Ab and Ba+Bb
  plot:
    mode: scatter
    x_label: Photocentre Δα* (mas, east left)
    y_label: Photocentre Δδ (mas, north up)
    equal_aspect: true
    invert_x: true
    x_ref: 0
    y_ref: 0
    legend_pos: bottom-left
    series:
    - label: Aa+Ab · 1,006 d photocentre fit
      style: line
      color: '#13699d'
      points:
      - [-2.149951, -1.422056]
      - [-1.36623, -2.316432]
      - [-0.430511, -2.962582]
      - [0.544488, -3.373475]
      - [1.493239, -3.60113]
      - [2.38894, -3.695994]
      - [3.224469, -3.69585]
      - [4.000886, -3.62704]
      - [4.722167, -3.507758]
      - [5.393024, -3.350734]
      - [6.018051, -3.165059]
      - [6.601432, -2.957363]
      - [7.146866, -2.732588]
      - [7.657591, -2.494486]
      - [8.136431, -2.245956]
      - [8.585848, -1.989272]
      - [9.007996, -1.726247]
      - [9.404767, -1.458339]
      - [9.777827, -1.186741]
      - [10.128656, -0.912432]
      - [10.458565, -0.636229]
      - [10.76873, -0.358816]
      - [11.060202, -0.080774]
      - [11.33393, 0.197403]
      - [11.59077, 0.475291]
      - [11.831498, 0.752523]
      - [12.056822, 1.028779]
      - [12.267386, 1.303778]
      - [12.463779, 1.577274]
      - [12.646543, 1.849047]
      - [12.816174, 2.118903]
      - [12.973132, 2.386665]
      - [13.11784, 2.652175]
      - [13.25069, 2.915289]
      - [13.372045, 3.175875]
      - [13.482242, 3.433813]
      - [13.581595, 3.68899]
      - [13.670397, 3.941302]
      - [13.748919, 4.190652]
      - [13.817418, 4.436946]
      - [13.87613, 4.6801]
      - [13.925278, 4.920028]
      - [13.96507, 5.156651]
      - [13.995703, 5.389892]
      - [14.017359, 5.619677]
      - [14.030211, 5.845933]
      - [14.034419, 6.068588]
      - [14.030136, 6.287571]
      - [14.017504, 6.502813]
      - [13.996657, 6.714244]
      - [13.96772, 6.921795]
      - [13.930811, 7.125396]
      - [13.886042, 7.324977]
      - [13.833516, 7.520466]
      - [13.773332, 7.711792]
      - [13.70558, 7.89888]
      - [13.630347, 8.081657]
      - [13.547712, 8.260046]
      - [13.45775, 8.433968]
      - [13.360532, 8.603342]
      - [13.256122, 8.768085]
      - [13.144581, 8.928111]
      - [13.025964, 9.083331]
      - [12.900323, 9.233653]
      - [12.767706, 9.378982]
      - [12.628156, 9.519217]
      - [12.481713, 9.654257]
      - [12.328412, 9.783991]
      - [12.168286, 9.908309]
      - [12.001362, 10.027093]
      - [11.827668, 10.140218]
      - [11.647223, 10.247556]
      - [11.460047, 10.348972]
      - [11.266154, 10.444322]
      - [11.065558, 10.533456]
      - [10.858267, 10.616217]
      - [10.644287, 10.692438]
      - [10.423622, 10.761943]
      - [10.196271, 10.824545]
      - [9.962234, 10.880047]
      - [9.721504, 10.928239]
      - [9.474074, 10.968899]
      - [9.219934, 11.001789]
      - [8.959074, 11.026658]
      - [8.691477, 11.043235]
      - [8.417129, 11.051232]
      - [8.136012, 11.050341]
      - [7.848108, 11.040228]
      - [7.553397, 11.020538]
      - [7.251858, 10.990885]
      - [6.943474, 10.950852]
      - [6.628226, 10.89999]
      - [6.306096, 10.837809]
      - [5.977073, 10.763775]
      - [5.641148, 10.677307]
      - [5.29832, 10.577766]
      - [4.948597, 10.464451]
      - [4.591999, 10.336589]
      - [4.228563, 10.193323]
      - [3.858349, 10.033701]
      - [3.481443, 9.85666]
      - [3.097973, 9.661008]
      - [2.708113, 9.445399]
      - [2.312106, 9.208308]
      - [1.910285, 8.947997]
      - [1.503099, 8.662471]
      - [1.091161, 8.349423]
      - [0.675305, 8.006169]
      - [0.256677, 7.629562]
      - [-0.163146, 7.215881]
      - [-0.581957, 6.76069]
      - [-0.996634, 6.258668]
      - [-1.402677, 5.70339]
      - [-1.793478, 5.0871]
      - [-2.159113, 4.400515]
      - [-2.484323, 3.632904]
      - [-2.745192, 2.773043]
      - [-2.904048, 1.812775]
      - [-2.90387, 0.757101]
      - [-2.671115, -0.354015]
      - [-2.149951, -1.422056]
    - label: A Gaia transit projections
      style: points
      color: '#4394c0'
      points:
      - [10.936947, -0.272082]
      - [10.871096, -0.213158]
      - [11.820776, 0.741088]
      - [11.860916, 0.784892]
      - [12.368641, 1.432796]
      - [13.982182, 5.735148]
      - [14.003746, 6.659678]
      - [14.049569, 6.600972]
      - [13.91442, 7.036643]
      - [13.998892, 7.191446]
      - [13.882436, 6.990878]
      - [12.401308, 9.722544]
      - [12.414049, 9.712067]
      - [11.864478, 10.290247]
      - [11.789371, 10.211036]
      - [11.435342, 10.38463]
      - [11.453126, 10.299933]
      - [8.759654, 11.070948]
      - [8.751286, 11.107398]
      - [8.751676, 11.063573]
      - [8.40009, 11.064372]
      - [8.448506, 11.012788]
      - [8.305442, 11.1497]
      - [8.368128, 11.084857]
      - [7.152446, 11.065041]
      - [5.439885, 10.691365]
      - [5.449322, 10.585572]
      - [5.468153, 10.457511]
      - [5.424078, 10.671969]
      - [5.431147, 10.607698]
      - [5.42039, 10.62968]
      - [5.427015, 10.558294]
      - [5.39935, 10.71664]
      - [5.410576, 10.599046]
      - [5.406163, 10.568336]
      - [5.409026, 10.505336]
      - [5.397496, 10.537714]
      - [5.393977, 10.538072]
      - [5.38607, 10.532884]
      - [5.385244, 10.489745]
      - [5.370227, 10.617459]
      - [5.368902, 10.578919]
      - [5.361816, 10.431409]
      - [5.349912, 10.642845]
      - [5.34848, 10.430555]
      - [5.34065, 10.661175]
      - [5.335844, 10.481402]
      - [5.331532, 10.653808]
      - [5.32844, 10.639608]
      - [5.323055, 10.665056]
      - [1.392498, 8.529321]
      - [1.312806, 8.660613]
      - [1.301897, 8.661085]
      - [1.352446, 8.559914]
      - [0.769955, 8.09311]
      - [0.772831, 8.106784]
      - [0.736067, 8.028597]
      - [-1.015391, 6.257688]
      - [-1.029456, 6.262347]
      - [-2.762191, 2.721445]
      - [-2.741919, 2.755903]
      - [-2.759579, 2.713125]
      - [-2.744228, 2.739348]
      - [-2.773297, 2.668226]
      - [-2.749472, 2.716449]
      - [-2.794375, 2.603101]
      - [-2.772081, 2.649372]
      - [-2.768184, 2.656072]
      - [-2.779565, 2.618251]
      - [-2.739233, 2.725308]
      - [-2.793021, 2.569348]
      - [-2.803966, 2.534166]
      - [-2.81118, 2.50329]
      - [-2.816056, 2.484312]
      - [-2.788971, 2.561594]
      - [-2.800707, 2.521]
      - [-2.798348, 2.522835]
      - [-2.819352, 2.447318]
      - [4.915615, -3.440987]
      - [4.926828, -3.448525]
      - [6.336126, -3.08296]
      - [8.326493, -2.143988]
      - [12.837789, 2.014724]
      - [12.769576, 2.092517]
      - [13.489219, 3.720239]
      - [13.768206, 7.380803]
      - [13.855661, 7.563019]
      - [13.293591, 8.592964]
      - [10.980089, 10.561295]
      - [10.910042, 10.62257]
      - [10.434367, 10.952003]
      - [4.740172, 10.364503]
      - [4.733841, 10.360438]
      - [3.510075, 9.855]
      - [3.509399, 9.856504]
      - [2.35791, 9.211117]
    - label: Ba+Bb · 572 d photocentre fit
      style: line
      color: '#a6531b'
      points:
      - [-0.374858, -1.121193]
      - [-0.464352, -1.110102]
      - [-0.551136, -1.092529]
      - [-0.634721, -1.068615]
      - [-0.714658, -1.038558]
      - [-0.790542, -1.002608]
      - [-0.862018, -0.961066]
      - [-0.928784, -0.914269]
      - [-0.990589, -0.862587]
      - [-1.04724, -0.806415]
      - [-1.098596, -0.746162]
      - [-1.144563, -0.682248]
      - [-1.185097, -0.615092]
      - [-1.220195, -0.545112]
      - [-1.249892, -0.472717]
      - [-1.274254, -0.398302]
      - [-1.29338, -0.322249]
      - [-1.307388, -0.244918]
      - [-1.316419, -0.166653]
      - [-1.320629, -0.087775]
      - [-1.320186, -0.008587]
      - [-1.315268, 0.070632]
      - [-1.306058, 0.149623]
      - [-1.292746, 0.228145]
      - [-1.275523, 0.305978]
      - [-1.254578, 0.38292]
      - [-1.230104, 0.458786]
      - [-1.202288, 0.533407]
      - [-1.171317, 0.60663]
      - [-1.137374, 0.678314]
      - [-1.100637, 0.748334]
      - [-1.061281, 0.816574]
      - [-1.019476, 0.882931]
      - [-0.975386, 0.94731]
      - [-0.929173, 1.009628]
      - [-0.880992, 1.069809]
      - [-0.830994, 1.127784]
      - [-0.779324, 1.183493]
      - [-0.726126, 1.23688]
      - [-0.671535, 1.287897]
      - [-0.615685, 1.3365]
      - [-0.558705, 1.38265]
      - [-0.500719, 1.426314]
      - [-0.44185, 1.46746]
      - [-0.382214, 1.506063]
      - [-0.321926, 1.542099]
      - [-0.261099, 1.575549]
      - [-0.199839, 1.606394]
      - [-0.138253, 1.63462]
      - [-0.076445, 1.660215]
      - [-0.014514, 1.683168]
      - [0.047439, 1.703471]
      - [0.109318, 1.721118]
      - [0.171029, 1.736104]
      - [0.232477, 1.748427]
      - [0.293571, 1.758084]
      - [0.35422, 1.765076]
      - [0.414335, 1.769405]
      - [0.473827, 1.771073]
      - [0.532608, 1.770085]
      - [0.590591, 1.766445]
      - [0.64769, 1.760161]
      - [0.703819, 1.75124]
      - [0.758892, 1.739693]
      - [0.812824, 1.72553]
      - [0.86553, 1.708763]
      - [0.916923, 1.689405]
      - [0.966918, 1.667473]
      - [1.01543, 1.642982]
      - [1.062372, 1.615951]
      - [1.107657, 1.5864]
      - [1.151199, 1.554352]
      - [1.192908, 1.519831]
      - [1.232697, 1.482863]
      - [1.270476, 1.443477]
      - [1.306154, 1.401706]
      - [1.339642, 1.357583]
      - [1.370845, 1.311147]
      - [1.399673, 1.262438]
      - [1.42603, 1.211501]
      - [1.449822, 1.158386]
      - [1.470953, 1.103145]
      - [1.489326, 1.045836]
      - [1.504845, 0.986523]
      - [1.517411, 0.925276]
      - [1.526927, 0.862168]
      - [1.533294, 0.797284]
      - [1.536414, 0.730712]
      - [1.536189, 0.662549]
      - [1.532524, 0.592904]
      - [1.525323, 0.521891]
      - [1.514492, 0.449638]
      - [1.499942, 0.376281]
      - [1.481587, 0.30197]
      - [1.459344, 0.226868]
      - [1.433139, 0.151151]
      - [1.402902, 0.075011]
      - [1.368573, -0.001348]
      - [1.330105, -0.0777]
      - [1.287459, -0.153807]
      - [1.240614, -0.229411]
      - [1.189564, -0.304236]
      - [1.134325, -0.377986]
      - [1.074932, -0.450351]
      - [1.011449, -0.521]
      - [0.943965, -0.589585]
      - [0.872603, -0.655745]
      - [0.797519, -0.719104]
      - [0.718905, -0.779279]
      - [0.636996, -0.835876]
      - [0.552064, -0.888503]
      - [0.464426, -0.93677]
      - [0.374441, -0.980297]
      - [0.28251, -1.018722]
      - [0.189072, -1.051704]
      - [0.094601, -1.078937]
      - [-0.000395, -1.10015]
      - [-0.095387, -1.115123]
      - [-0.18983, -1.123685]
      - [-0.283171, -1.125725]
      - [-0.374858, -1.121193]
    - label: B Gaia transit projections
      style: points
      color: '#ce8751'
      points:
      - [-0.162521, -1.189865]
      - [-0.43694, -0.964324]
      - [-0.727493, -0.953474]
      - [-0.80836, -1.039367]
      - [-0.95658, -0.978347]
      - [-0.562829, 1.411211]
      - [-0.194685, 1.559612]
      - [-0.215076, 1.587888]
      - [-0.035331, 1.625707]
      - [-0.036468, 1.62204]
      - [-0.004919, 1.676082]
      - [1.499121, 1.195014]
      - [1.334414, 1.331591]
      - [1.457103, 0.806753]
      - [1.489124, 0.840132]
      - [1.531095, 0.701373]
      - [1.491549, 0.841366]
      - [0.536414, -0.941079]
      - [0.351912, -0.756167]
      - [0.61447, -1.024738]
      - [0.504597, -0.917895]
      - [-0.285421, -1.1728]
      - [-0.947809, -0.895589]
      - [-0.988099, -0.683847]
      - [-1.178042, 0.397867]
      - [-1.261632, 0.546576]
      - [-1.209064, 0.457539]
      - [-1.251428, 0.537169]
      - [-1.17377, 0.586789]
      - [-1.08829, 0.808209]
      - [-1.164153, 0.613588]
      - [-0.825287, 1.151613]
      - [-0.874943, 1.197587]
      - [-0.395549, 1.375132]
      - [-0.303253, 1.56841]
      - [-0.308393, 1.555697]
      - [-0.311141, 1.545736]
      - [-0.266304, 1.648834]
      - [-0.334036, 1.484186]
      - [-0.299384, 1.566585]
      - [-0.334106, 1.474116]
      - [-0.292388, 1.579047]
      - [-0.299739, 1.555471]
      - [-0.300836, 1.550429]
      - [-0.316148, 1.501494]
      - [-0.238947, 1.721919]
      - [-0.309185, 1.511336]
      - [-0.287072, 1.576078]
      - [-0.280909, 1.59066]
      - [-0.265506, 1.639058]
      - [-0.34678, 1.35793]
      - [-0.26141, 1.649292]
      - [-0.241506, 1.719846]
      - [0.930989, 1.606719]
      - [0.995364, 1.838512]
      - [1.144446, 1.558736]
      - [1.144432, 1.558848]
      - [1.469619, 1.377996]
      - [0.979142, -0.570485]
      - [1.021824, -0.619258]
      - [0.213759, -1.22087]
      - [-1.218904, 0.46501]
      - [-1.312052, 0.277411]
      - [-0.797231, 1.165297]
      - [0.626145, 1.865707]
      - [0.967046, 1.564097]
      - [0.986463, 1.558105]
      - [1.007192, -0.299685]
      - [1.199215, -0.473052]
      - [0.513963, -1.019679]
      - [0.92451, -0.542738]
      - [0.084855, -0.810121]
      - [0.377277, -1.193345]
reproduce:
  command: python3 -I findings/code/hd-34855-quadruple/verify_orbit.py
  files:
  - path: findings/code/hd-34855-quadruple/verify_orbit.py
    label: Astrometry and radial-velocity refits, glare cuts, binding and stability
  - path: findings/code/hd-34855-quadruple/results.json
    label: Binned Gaia transits, epoch velocities, catalogue inputs and reference calculations
  repo: null
  data_inputs: Gaia DR4 3338718017530563840 and 3338718116314494464. ESA DataLink epoch astrometry and epoch radial
    velocities, gaia_source, nss_two_body_orbit, nss_masses, and 2MASS Ks Atlas imaging via CDS HiPS.
credit:
  observed_by: ESA Gaia DR4 (DPAC), ESA Hipparcos and 2MASS
  measured_by: Gaia DPAC (inner orbits and masses), Kervella et al. (2022, proper-motion anomaly S/N ≈ 21 and the
    wide pair as a bound candidate, table A2), Brandt (2021, HGCA EDR3 χ² = 373) and Rohan Bhatt (epoch refits and
    hierarchy analysis)
  found_by: Rohan Bhatt
data:
  survey: Gaia DR4 and 2MASS
  release: DR4
  usage_rules: public archive
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD
  - WDS
  - SB9
  - Tokovinin Multiple Star Catalog (2018 VizieR edition)
  - CCDM
  - TDSC
  - Hipparcos DMSA/C
  - Kervella et al. 2022
  - El-Badry et al. 2021 (checked 2026-12-23)
  - Tokovinin Multiple Star Catalog (June 2026 edition, checked 2026-12-23)
  - Tokovinin 2023 SOAR survey (checked 2026-12-23)
  - HGCA EDR3
  - Gaia DR3 and DR4 NSS
  - arXiv
  - Zenodo
  - Skydex
  result: HD 34855 was previously identified as accelerating. Gaia DR4 publishes both inner orbits and companion-mass
    constraints. The catalogues and literature searched showed no earlier description of the wide pair as a linked
    2+2 hierarchy. Kervella et al. (2022, table A2) had already listed the two stars as a bound common-proper-motion
    candidate pair. Checks completed on 2026-12-23 found the pair absent from El-Badry et al. (2021), from the June 2026
    edition of Tokovinin’s Multiple Star Catalog and from his 2023 SOAR survey.
reported_to: not yet
---

HD 34855 (A) is a bright A2 star and 2MASS J05205385+0943292 (B) is a fainter M dwarf. They lie **9.49″ apart** at **89.0 pc (290 light-years)**, a projected separation of about **845 au**. Gaia measures an inner photocentre orbit around each source. The supported architecture is a **four-body 2+2 hierarchical quadruple candidate, `((Aa+Ab)+(Ba+Bb))`**.

## Inner orbits

**Aa+Ab.** A refit of 96 Gaia astrometric transits gives a period of **1,006.14 d**, eccentricity **0.721** and photocentre semimajor axis **9.255 mas**. The Keplerian model improves BIC by about 103,540 over a jerk model with scan-angle harmonics. All **58 valid Gaia radial velocities** fit this astrometric period, eccentricity and periastron time with **one companion**. The fitted semiamplitude is **1.86 ± 0.24 km/s**, and the fitted argument of periastron of **246.6°** agrees with the Gaia spectroscopic solution’s **246.8°**. For a dark companion, the amplitude implies **`i = 171.7°`**, within **0.6σ** of ESA’s nearly face-on **`176.7° ± 8.4°`**. The minimum companion mass is **0.81 M☉** under that assumption. A K dwarf or white dwarf fits the light budget. With the orbit close to face-on, a few degrees of inclination change the expected velocity amplitude substantially. The astrometric and RV residuals provide no significant evidence of an additional companion. Gaia’s RV-only period (856 d) and the free epoch-RV fit (957 d) disagree with each other. The orbit used here is anchored by the astrometry.

**Ba+Bb.** The Gaia catalogue period is **572.15 ± 2.19 d**. In the epoch refit, one transit has a roughly 6σ residual at **ψ = −88.8°**, where HD 34855 is almost exactly across-scan from B and its diffraction spike crosses B’s window. Here ψ is the scan angle measured from the position angle of A as seen from B. Removing this transit brings the photocentre amplitude and period into agreement with Gaia. Keeping only the 37 transits at least 30° from either across-scan spike direction still gives a 572.86 d orbit.

| B astrometry selection | Transits | Refit period | Photocentre semimajor axis | ΔBIC vs. jerk plus scan harmonics |
| --- | ---: | ---: | ---: | ---: |
| All | 74 | 568.35 d | 1.805 mas | 638 |
| Diffraction-spike transit removed | 73 | 571.43 d | 1.628 mas | 2,061 |
| At least 30° from either spike direction | 37 | 572.86 d | 1.603 mas | 362 |

Gaia’s mass range for Bb is **0.060–0.336 M☉**, consistent with a brown dwarf or a low-mass star. Only **5 of 35** B epoch RVs are flagged valid, and contamination from A makes B’s velocities unsuitable for an orbital fit. The catalogue’s `OrbitalAlternative` solutions repeat the two published inner orbits.

The viewer shows a closed photocentre curve for each orbit in east-left, north-up coordinates. For each point, the Gaia measurement supplies the along-scan displacement after the position, proper-motion and parallax fit is removed. The Keplerian fit supplies the across-scan coordinate. B’s plotted points use the 73-transit selection.

## Wide-pair evidence

**Kervella et al. (2022) had already flagged this pair.** Their table A2 lists B as a candidate bound companion of HD 34855 at 9.48″, with a tangential velocity difference of 0.83 ± 0.58 km/s against an escape velocity of 2.15 km/s. The test below repeats theirs with Gaia DR4 orbit solutions.

Bias-corrected parallaxes of **11.215 ± 0.025 mas** and **11.287 ± 0.040 mas** agree within **1.5σ**. The orbit-solution proper motions differ by **3.146 mas/yr**, giving **Δvₜₐₙ = 1.33 km/s**. The escape speed at the projected separation is **2.56 km/s** for a total mass of about **3.12 M☉**. This comparison supports binding. The actual separation and relative line-of-sight speed remain uncertain. Among 124 Gaia field sources with parallax above 8 mas within 1°, none other than the pair matches the adopted parallax and proper-motion windows. The one-match surface-density estimate gives a local chance-alignment bound of about **7 × 10⁻⁶**.

Setting the outer semimajor axis to the projected separation, the prograde coplanar Mardling–Aarseth test gives margins of **5.08× (A)** and **6.56× (B)** at outer eccentricity **0.9**. The wide orbit and its phase remain unmeasured, so the margins are conditional on the adopted outer semimajor axis. [Mardling & Aarseth (2001)](https://doi.org/10.1046/j.1365-8711.2001.03974.x)

## Prior work and limitations

Gaia DR4’s `nss_two_body_orbit` and `nss_masses` tables provide the two inner orbits and the catalogue mass constraints. HD 34855’s acceleration was already known from the proper-motion anomaly measured by Kervella et al. (2022, **S/N ≈ 21**) and the Hipparcos–Gaia Catalog of Accelerations (HGCA EDR3, **χ² = 373**). The addition here is the analysis of the pair as a common 2+2 system. [Gaia DR4 NSS documentation](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4nss/sec_cu4nss_masses/ssec_cu4nss_masses_intro.html) · [Kervella et al. (2022)](https://www.aanda.org/articles/aa/pdf/2022/01/aa42146-21.pdf) · [Brandt (2021)](https://doi.org/10.3847/1538-4365/abf93c)

- **Wide-binary catalogues.** Checked on 23 December 2026. El-Badry et al. (2021) do not list the pair. The DR3 proper-motion difference of **10.2 mas/yr** exceeds the approximate **6 mas/yr** selection limit for this pair, and the DR3 parallax difference was **1.66 ± 0.43 mas**, which may explain the omission. Tokovinin’s Multiple Star Catalog (June 2026 edition) has no entry within 20″, and his 2023 SOAR survey has no match. [El-Badry et al. (2021)](https://arxiv.org/abs/2101.05282)
- **Fast rotator.** HD 34855 is an A star with a Gaia line broadening of 86 km/s. Epoch velocities of such stars are less reliable, and no control star was tested. The 1.86 km/s semiamplitude, the 171.7° inclination and the 0.81 M☉ minimum mass are provisional. The companion count rests on the astrometry.
- **Glare detections.** Two faint Gaia DR4 detections **1.55″** and **1.62″** from A lack parallaxes and have only four to five visibility periods. They are likely glare artifacts and remain unconfirmed.
- **X-rays.** The ROSAT source **1RXS J052052.0+094310**, **24.7″** from A, has an untested association with the pair.
- **Cutout.** The 2MASS Ks Atlas image was resampled to a 40″ square. A is bright enough to saturate the Atlas core. The markers locate the two 2MASS sources. The milliarcsecond inner orbits are below the image resolution. [2MASS Atlas image notes](https://www.ipac.caltech.edu/2mass/releases/allsky/cautionary.html)

## Corrections

- **2026-12-24.** Credited Kervella et al. (2022), whose table A2 already listed the wide pair as a bound candidate. Completed the two owed catalogue checks and added a caution on the velocities of a fast-rotating A star. No measurement changed.
