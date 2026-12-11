---
id: hd-42490-quadruple
name: HD 42490 and HD 42490B quadruple candidate
short_description: Gaia DR4 adds a second inner orbit to the known HD 42490 triple, supporting a 2+2 quadruple.
subtitle: Gaia DR4 2+2 candidate · inner periods 675.6 d and 981.4 d · 5.31″ apart
claim: HD 42490 and HD 42490B form a candidate 2+2 hierarchical quadruple at 101.44 pc. The wide pair and the
  inner binary in A were already catalogued. Gaia DR4 adds B's 981.4-day orbit. Independent Gaia epoch refits
  recover both inner orbits, and their motions and separation support a bound hierarchy.
claim_type: archival candidate
status: candidate
kind: hierarchical-quadruple-candidate
moving: false
discoverer: Rohan Bhatt (@risingmoonscholar)
discovered_date: '2026-12-11'
viewer: data-plot
coords:
  ra_deg: 91.89424868159772
  dec_deg: -55.705617610353976
  epoch_mjd: 57936.375
identifiers:
- HD 42490
- HD 42490B
- HIP 29039
- TIC 260078030
- Gaia DR4 5499229332131673984
- Gaia DR4 5499229332131674112
- Gaia DR4 nss_masses 5499229332131673984
- Gaia DR4 nss_masses 5499229332131674112
images:
  cutout: findings/assets/hd-42490-quadruple/cutout.webp
  cutout_label: VISTA Hemisphere Survey Ks band, north up and east left. The bright A core is saturated.
  fov_arcsec: 51.2
  scale_label: 10″ (about 1,014 au at 101.44 pc)
summary_rows:
- label: Aa+Ab inner orbit
  value: Gaia period 675.6 d · photocentre 4.41 mas
  dim: RV-only amplitude 4.712 km/s · Gaia companion mass 0.42 M☉
- label: Ba+Bb inner orbit
  value: Gaia period 981.4 d · photocentre 3.55 mas
  dim: First published for B in Gaia DR4
- label: Epoch model comparison
  value: ΔBIC 124,370 (A) and 12,983 (B) against the closest non-orbit models
  dim: 68 transits for A and 64 for B
- label: Outer pair
  value: 5.31″ · 538 au projected · 101.44 pc (331 light-years)
  dim: Tangential relative speed 0.69 km/s · projected escape speed 2.6–3.0 km/s
viewer_data:
  export_pill: Gaia inner periods · Aa+Ab 675.6 d · Ba+Bb 981.4 d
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
    - label: Aa+Ab refit 675.50 d (Gaia 675.6 d)
      style: line
      color: '#13699d'
      points:
      - [-2.405488, -0.874886]
      - [-2.35993, -1.095854]
      - [-2.297582, -1.309698]
      - [-2.218712, -1.515503]
      - [-2.123657, -1.712388]
      - [-2.012825, -1.899509]
      - [-1.886689, -2.076064]
      - [-1.745791, -2.241299]
      - [-1.590733, -2.394506]
      - [-1.42218, -2.535027]
      - [-1.240852, -2.662263]
      - [-1.047528, -2.775667]
      - [-0.843034, -2.874755]
      - [-0.628246, -2.959101]
      - [-0.404084, -3.028346]
      - [-0.171507, -3.082191]
      - [0.068487, -3.120407]
      - [0.314872, -3.14283]
      - [0.566592, -3.149364]
      - [0.82257, -3.139982]
      - [1.08171, -3.114722]
      - [1.342901, -3.073693]
      - [1.605025, -3.017072]
      - [1.866961, -2.9451]
      - [2.127585, -2.858086]
      - [2.385783, -2.756402]
      - [2.640448, -2.640484]
      - [2.89049, -2.510828]
      - [3.134839, -2.36799]
      - [3.372447, -2.21258]
      - [3.602298, -2.045265]
      - [3.823408, -1.866761]
      - [4.034828, -1.677832]
      - [4.235655, -1.479287]
      - [4.425027, -1.271977]
      - [4.602135, -1.056789]
      - [4.76622, -0.834645]
      - [4.916579, -0.606496]
      - [5.052568, -0.373319]
      - [5.173605, -0.136112]
      - [5.279171, 0.104108]
      - [5.368816, 0.346314]
      - [5.442154, 0.589468]
      - [5.498871, 0.832528]
      - [5.538726, 1.074454]
      - [5.561546, 1.31421]
      - [5.567235, 1.55077]
      - [5.555768, 1.783119]
      - [5.527194, 2.010265]
      - [5.481636, 2.231232]
      - [5.419288, 2.445077]
      - [5.340418, 2.650881]
      - [5.245363, 2.847766]
      - [5.134531, 3.034887]
      - [5.008396, 3.211443]
      - [4.867497, 3.376677]
      - [4.712439, 3.529884]
      - [4.543886, 3.670406]
      - [4.362558, 3.797641]
      - [4.169234, 3.911045]
      - [3.96474, 4.010133]
      - [3.749952, 4.094479]
      - [3.52579, 4.163724]
      - [3.293214, 4.217569]
      - [3.053219, 4.255785]
      - [2.806834, 4.278208]
      - [2.555114, 4.284742]
      - [2.299136, 4.27536]
      - [2.039996, 4.2501]
      - [1.778805, 4.209072]
      - [1.516681, 4.15245]
      - [1.254745, 4.080478]
      - [0.994121, 3.993464]
      - [0.735923, 3.891781]
      - [0.481258, 3.775862]
      - [0.231216, 3.646207]
      - [-0.013133, 3.503368]
      - [-0.250741, 3.347958]
      - [-0.480592, 3.180643]
      - [-0.701701, 3.002139]
      - [-0.913122, 2.81321]
      - [-1.113949, 2.614665]
      - [-1.303321, 2.407355]
      - [-1.480429, 2.192167]
      - [-1.644514, 1.970023]
      - [-1.794873, 1.741874]
      - [-1.930862, 1.508697]
      - [-2.051899, 1.27149]
      - [-2.157465, 1.03127]
      - [-2.247109, 0.789064]
      - [-2.320447, 0.54591]
      - [-2.377165, 0.30285]
      - [-2.417019, 0.060924]
      - [-2.43984, -0.178832]
      - [-2.445529, -0.415392]
      - [-2.434062, -0.647741]
      - [-2.405488, -0.874886]
    - label: A along-scan transit projections (68)
      style: points
      color: '#58a2d3'
      points:
      - [5.077908, -0.327132]
      - [5.06409, -0.353758]
      - [5.400686, 0.525078]
      - [5.610348, 1.28576]
      - [5.520009, 2.064573]
      - [5.323226, 2.685802]
      - [5.312828, 2.704955]
      - [4.967377, 3.34888]
      - [3.589163, 4.113398]
      - [2.830133, 4.275383]
      - [2.862597, 4.274111]
      - [1.751279, 4.276158]
      - [1.672851, 4.174779]
      - [-0.557444, 3.087362]
      - [-1.695161, 1.896388]
      - [-1.709144, 1.87939]
      - [-1.251993, -2.549419]
      - [-0.184792, -3.08165]
      - [1.400897, -3.075557]
      - [2.313933, -2.78798]
      - [3.560256, -2.124353]
      - [4.852624, -0.671297]
      - [4.81691, -0.701541]
      - [5.543506, 0.928942]
      - [5.622169, 1.756535]
      - [5.534741, 1.693619]
      - [5.428522, 2.409946]
      - [5.422365, 2.462749]
      - [5.128428, 3.039675]
      - [5.005002, 3.100099]
      - [4.615609, 3.619024]
      - [4.07456, 3.940141]
      - [2.290166, 4.2311]
      - [1.036156, 4.064755]
      - [1.031935, 3.987095]
      - [0.0589, 3.541305]
      - [-1.328388, 2.421528]
      - [-1.259161, 2.457293]
      - [-2.128616, 1.119772]
      - [-2.130846, 1.054854]
      - [-2.442282, -0.622524]
      - [-1.966101, -2.17267]
      - [-1.807548, -2.107527]
      - [-0.655362, -2.936166]
      - [0.633447, -3.168444]
      - [2.014121, -2.897873]
      - [2.922828, -2.481175]
      - [2.934662, -2.402398]
      - [4.601062, -1.099043]
      - [5.164559, -0.146568]
      - [5.160661, -0.165265]
      - [5.472278, 0.482117]
      - [5.608124, 1.39545]
      - [5.505547, 2.083532]
      - [4.299544, 3.842937]
      - [4.26738, 3.762696]
      - [3.556964, 4.214013]
      - [2.711942, 4.296332]
      - [1.770581, 4.182265]
      - [1.774107, 4.19939]
      - [0.383298, 3.711445]
      - [0.420955, 3.653217]
      - [-0.568477, 3.121424]
      - [-0.497734, 3.129572]
      - [-2.42224, 0.404723]
      - [-2.347106, 0.302931]
      - [-1.537422, -2.528729]
      - [-0.083444, -3.043088]
    - label: Ba+Bb refit 980.75 d (Gaia 981.4 d)
      style: line
      color: '#a8470c'
      points:
      - [1.325983, 2.790642]
      - [1.527405, 2.700869]
      - [1.721529, 2.597934]
      - [1.907522, 2.482279]
      - [2.084589, 2.354399]
      - [2.251971, 2.214841]
      - [2.408951, 2.064202]
      - [2.554858, 1.903129]
      - [2.689066, 1.732311]
      - [2.811001, 1.552478]
      - [2.92014, 1.364402]
      - [3.016017, 1.168887]
      - [3.09822, 0.966771]
      - [3.166398, 0.75892]
      - [3.220259, 0.546223]
      - [3.259572, 0.329591]
      - [3.284168, 0.109952]
      - [3.293943, -0.111754]
      - [3.288855, -0.334577]
      - [3.268925, -0.557564]
      - [3.234239, -0.779758]
      - [3.184945, -1.000209]
      - [3.121254, -1.217973]
      - [3.043439, -1.432118]
      - [2.951834, -1.641725]
      - [2.84683, -1.845899]
      - [2.728877, -2.043763]
      - [2.59848, -2.234472]
      - [2.456198, -2.417209]
      - [2.30264, -2.59119]
      - [2.138464, -2.755671]
      - [1.964372, -2.909948]
      - [1.78111, -3.05336]
      - [1.589463, -3.185293]
      - [1.390251, -3.305181]
      - [1.184328, -3.412513]
      - [0.972575, -3.506827]
      - [0.755899, -3.58772]
      - [0.535227, -3.654846]
      - [0.311506, -3.707917]
      - [0.085692, -3.746706]
      - [-0.141246, -3.771047]
      - [-0.368339, -3.780835]
      - [-0.594612, -3.776029]
      - [-0.819097, -3.75665]
      - [-1.040833, -3.72278]
      - [-1.25887, -3.674564]
      - [-1.472275, -3.612209]
      - [-1.680134, -3.535981]
      - [-1.881556, -3.446208]
      - [-2.075679, -3.343274]
      - [-2.261673, -3.227619]
      - [-2.438739, -3.099738]
      - [-2.606121, -2.96018]
      - [-2.763102, -2.809542]
      - [-2.909008, -2.648469]
      - [-3.043216, -2.47765]
      - [-3.165151, -2.297818]
      - [-3.274291, -2.109741]
      - [-3.370167, -1.914227]
      - [-3.452371, -1.712111]
      - [-3.520549, -1.504259]
      - [-3.57441, -1.291562]
      - [-3.613722, -1.07493]
      - [-3.638319, -0.855291]
      - [-3.648094, -0.633585]
      - [-3.643006, -0.410762]
      - [-3.623076, -0.187776]
      - [-3.588389, 0.034419]
      - [-3.539095, 0.25487]
      - [-3.475404, 0.472634]
      - [-3.39759, 0.686778]
      - [-3.305984, 0.896386]
      - [-3.20098, 1.100559]
      - [-3.083027, 1.298424]
      - [-2.952631, 1.489133]
      - [-2.810349, 1.671869]
      - [-2.656791, 1.84585]
      - [-2.492615, 2.010332]
      - [-2.318523, 2.164609]
      - [-2.135261, 2.30802]
      - [-1.943613, 2.439953]
      - [-1.744402, 2.559842]
      - [-1.538478, 2.667173]
      - [-1.326725, 2.761487]
      - [-1.110049, 2.84238]
      - [-0.889378, 2.909506]
      - [-0.665657, 2.962577]
      - [-0.439843, 3.001366]
      - [-0.212904, 3.025707]
      - [0.014188, 3.035496]
      - [0.240461, 3.03069]
      - [0.464946, 3.01131]
      - [0.686682, 2.97744]
      - [0.90472, 2.929224]
      - [1.118124, 2.866869]
      - [1.325983, 2.790642]
    - label: B along-scan transit projections (64)
      style: points
      color: '#d88942'
      points:
      - [2.431379, 2.300296]
      - [2.303584, 2.047824]
      - [2.831672, 1.519914]
      - [3.236592, 0.081744]
      - [3.297112, -0.530647]
      - [3.271958, -0.487225]
      - [2.385237, -2.526446]
      - [2.462121, -2.709337]
      - [1.350393, -3.318658]
      - [1.38002, -3.278279]
      - [-0.453301, -3.72947]
      - [-0.570535, -3.864467]
      - [-2.152296, -3.139504]
      - [-2.647232, -2.959449]
      - [-3.142028, -2.358125]
      - [-3.393457, -1.985526]
      - [-3.607415, -1.125884]
      - [-3.667265, -0.024612]
      - [-3.635671, 0.004468]
      - [-3.024049, 1.284826]
      - [-2.649068, 1.862594]
      - [-2.529033, 1.951621]
      - [-2.060454, 2.471539]
      - [-2.045539, 2.365002]
      - [-1.348059, 2.707374]
      - [-1.509573, 2.786602]
      - [-0.715923, 2.899743]
      - [0.062472, 3.122479]
      - [1.535118, 2.675536]
      - [2.312105, 2.302513]
      - [2.310823, 2.169245]
      - [2.968836, 1.566939]
      - [2.979076, 0.896187]
      - [3.171164, 0.99987]
      - [3.265529, 0.360391]
      - [3.264445, 0.221724]
      - [2.810263, -0.149511]
      - [3.309863, -1.076765]
      - [3.077625, -1.179036]
      - [2.85554, -1.915659]
      - [2.87418, -1.760886]
      - [2.619623, -2.441008]
      - [1.917269, -2.921116]
      - [1.52456, -3.212585]
      - [1.525876, -3.191593]
      - [0.389917, -3.676819]
      - [-0.458193, -3.829739]
      - [-0.444699, -3.765656]
      - [-1.153975, -3.58899]
      - [-1.593604, -3.548533]
      - [-2.166705, -3.35001]
      - [-2.480455, -3.085048]
      - [-3.330972, -1.878977]
      - [-3.397516, -2.052776]
      - [-3.6609, -1.274076]
      - [-3.557834, 0.016705]
      - [-3.613216, -0.142531]
      - [-3.337251, 0.533185]
      - [-3.461689, 0.710204]
      - [-2.792736, 1.596641]
      - [-2.181766, 2.216784]
      - [-2.143933, 2.17786]
      - [-0.88224, 2.980353]
      - [0.062576, 2.911258]
reproduce:
  command: python3 -I findings/code/hd-42490-quadruple/verify_orbit.py
  files:
  - path: findings/code/hd-42490-quadruple/verify_orbit.py
    label: Epoch orbit refits, scan-angle harmonics, binding and stability
  - path: findings/code/hd-42490-quadruple/results.json
    label: Binned Gaia transits, catalogue measurements and reference calculations
  repo: null
  data_inputs: Gaia DR4 5499229332131673984 (A) and Gaia DR4 5499229332131674112 (B). ESA DataLink EPOCH_ASTROMETRY,
    the Gaia DR4 bulk epoch radial velocities, gaiadr4.gaia_source, gaiadr4.nss_two_body_orbit, gaiadr4.nss_masses,
    and gaiadr3.nss_two_body_orbit. VISTA Hemisphere Survey Ks imagery via CDS HiPS. TESS asteroseismic mass
    from 2025ApJ...993...96G, table 1, TIC 260078030.
credit:
  observed_by: ESA Gaia DR3 and DR4, NASA TESS, VISTA Hemisphere Survey
  measured_by: ESA Gaia (catalogue orbits), Grusnis et al. (seismic mass), and Rohan Bhatt (epoch refits and
    hierarchy)
  found_by: Rohan Bhatt
data:
  survey: Gaia DR4, TESS and VISTA Hemisphere Survey
  release: DR4
  usage_rules: public archive
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD
  - WDS
  - SB9
  - Multiple Star Catalog
  - El-Badry, Rix & Heintz 2021
  - Kervella et al. 2019
  - Geneva-Copenhagen Survey
  - Gaia DR3 and DR4 NSS
  - Grusnis, Tayar & Godoy-Rivera 2025
  - arXiv
  - Zenodo
  - Skydex
  result: The wide pair and the inner orbit in A established the previously known triple. Gaia DR4 supplies
    the first published orbit of B identified in the searches. The additions here are the linked 2+2 interpretation,
    independent epoch refits, scan-angle contamination tests, and projected binding and stability calculations.
reported_to: not yet
---

## Evidence for a second inner binary

**HD 42490 and HD 42490B** are **5.31″** apart at **101.44 pc (331 light-years)**. Each has its own Gaia photocentre orbit, supporting a four-body **2+2 hierarchical quadruple candidate** `((Aa+Ab)+(Ba+Bb))`.

El-Badry, Rix & Heintz (2021) catalogued the wide pair at **551 au**. Kervella et al. (2019) reported a proper-motion anomaly for A, and the Geneva-Copenhagen Survey flagged A as binary. Gaia DR3's `nss_two_body_orbit` table published A's **668.7 d** orbit. Together those records established the triple. Gaia DR4's `nss_two_body_orbit` publishes B's **981.4 d** orbit and `nss_masses` supplies its companion-mass constraints. That additional inner binary supports the multiplicity upgrade. [Wide-binary catalogue](https://academic.oup.com/mnras/article/506/2/2269/6131876) · [Kervella et al.](https://ui.adsabs.harvard.edu/abs/2019A%26A...623A..72K/abstract) · [Geneva-Copenhagen Survey](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=V/130) · [ESA Gaia Archive](https://gea.esac.esa.int/archive/)

| Inner pair | Gaia DR4 period | Independent epoch refit | ΔBIC against scan harmonics | ΔBIC against jerk |
| --- | ---: | ---: | ---: | ---: |
| Aa+Ab | 675.6 d | 675.50 ± 0.38 d | 124,370 | 125,406 |
| Ba+Bb | 981.4 d | 980.75 ± 2.51 d | 15,175 | 12,983 |

The independent astrometric fits use **68 A transits** and **64 B transits**. For each star the competing models use the same transits and weights. Adding scan-angle glare harmonics 2–5 to the orbit leaves the photocentre semimajor axis essentially unchanged, from **4.412 to 4.410 mas** for A and **3.562 to 3.544 mas** for B. The other star's orbit adds just **0.04 mas** to A and **0.005 mas** to B, consistent with negligible cross-talk. In the plot, the two closed curves show the fitted photocentre paths about their respective orbital foci. Each transit point adds its measured along-scan residual to the model position. The perpendicular coordinate comes from the fit. The plot uses the same angular scale for both orbits, with east left. The VHS Ks cutout resolves the wide pair and A's bright core is saturated. [VISTA Hemisphere Survey](https://www.eso.org/qi/catalog/show/290)

A's radial velocities independently give **K₁ = 4.712 ± 0.073 km/s**, matching Gaia's **4.711 km/s**. The photocentre-to-primary semimajor axis ratio **a₀/a₁ = 0.985** implies a faint Ab. Gaia's `nss_masses` fit gives **0.42 M☉** for Ab with an isochrone mass of **1.24 M☉** for Aa, consistent with a faint M dwarf. Grusnis, Tayar & Godoy-Rivera (2025ApJ...993...96G) give an independent TESS seismic mass of **1.42 ± 0.22 M☉** for Aa (TIC 260078030, Table 1). Using that central mass with the RV mass function and Gaia inclination gives **about 0.46 M☉** for Ab. For Ba, Gaia's isochrone estimate is **0.48 M☉** and the alternative colour-based estimate is **0.24 M☉**. Light from A affects B's colour, and the primary-mass uncertainty propagates to Gaia's **0.13–0.34 M☉** range for Bb. [Grusnis et al., Table 1](https://arxiv.org/html/2509.12513v1#S5.T1)

## Wide-pair binding and stability

The zero-point-corrected parallaxes agree within **0.57σ**. The orbit solutions imply a sky-plane relative speed of **0.69 km/s**, below the **2.6–3.0 km/s** escape speed at the **538 au** projected separation under the adopted Gaia mass range. A 3° Gaia control cone gives a chance-alignment estimate of **4.8 × 10⁻⁷** under the adopted parallax and proper-motion cuts.

With outer semimajor axis set to the projected separation and prograde coplanar geometry, both inner binaries pass the Mardling–Aarseth stability criterion. At outer eccentricity **0.9**, the nominal margins are **4.63×** for A and **3.38×** for B, or **3.4×** for the tighter margin at one decimal place. The tested mass extremes give **3.25–3.49×** for B. The true outer orbit and the relative line-of-sight speed remain unmeasured. [Mardling & Aarseth 2001](https://doi.org/10.1046/j.1365-8711.2001.03974.x)

## Gaia RVS contamination

B's accepted velocities span **46.7 km/s**. Five rejected velocities with magnitudes of about **540–700 km/s** match A's spectrum shifted by its along-scan offset to within **2–19 km/s**, at approximately **145 km/s per arcsecond**. Those epochs also put bright A closest across the scan to B's spectroscopic window. The same leakage can affect the accepted epochs. The velocity spread is evidence of spectral contamination, and the residual astrometry supplies no independent support for a fifth body.
