---
id: tyc-8150-4177-1-quadruple
name: TYC 8150-4177-1 hierarchical quadruple candidate
short_description: Two binaries 248 light-years away may orbit each other, but one has a disputed radial velocity.
subtitle: Gaia DR4 · 76.0 pc · 15.37″ apart · inner periods of 1,286.46 and 637.72 days
claim: Two published Gaia binaries may form a 2+2 hierarchy. Their parallaxes and motion across the sky
  agree with a bound pair. A conflicting radial velocity for the southern binary leaves binding unresolved.
claim_type: archival candidate
status: candidate
kind: hierarchical-quadruple-candidate
moving: false
discoverer: Rohan Bhatt (@risingmoonscholar)
discovered_date: '2026-12-11'
viewer: data-plot
coords:
  ra_deg: 127.61419804602454
  dec_deg: -45.79169713241054
  epoch_mjd: 57936.375
identifiers:
- TYC 8150-4177-1
- TIC 140203128
- 2MASS J08302748-4547308
- 2MASS J08302741-4547462
- Gaia DR4 5522595225543308032
- Gaia DR4 5522595225543308544
- Gaia DR3 5522595225543308032
- Gaia DR3 5522595225543308544
- Gaia DR4 nss_masses 5522595225543308032
- Gaia DR4 nss_masses 5522595225543308544
images:
  cutout: findings/assets/tyc-8150-4177-1-quadruple/cutout.webp
  cutout_label: 2MASS Kₛ · 48″ field · north up, east left
  fov_arcsec: 48
  scale_label: 10″ (760 au)
summary_rows:
- label: A · north
  value: 1,286.46 ± 0.92 d · 85 transits
  dim: Systemic velocity +27.34 km/s from a joint fit with 42 velocities
- label: B · south
  value: 637.72 ± 2.56 d · 80 transits
  dim: 0/41 valid epoch velocities · combined velocity in dispute
- label: Wide pair
  value: 15.37″ · about 1,169 au projected
  dim: Relative sky speed 0.791 km/s · projected escape speed 1.29–1.36 km/s
- label: Stability
  value: At least 8.1× the critical separation in the two mass models
  dim: Assumes outer eccentricity 0.9 and semimajor axis equal to projected separation
viewer_data:
  export_pill: Photocentre refits · A 1,286.46 d · B 637.72 d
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
    - label: A Keplerian refit (1,286.46 d)
      style: line
      color: '#126794'
      points:
      - [-3.235236, -1.957597]
      - [-3.305848, -1.654111]
      - [-3.360711, -1.342743]
      - [-3.399704, -1.025032]
      - [-3.422872, -0.702545]
      - [-3.430418, -0.376846]
      - [-3.422695, -0.049463]
      - [-3.400181, 0.278142]
      - [-3.363466, 0.604593]
      - [-3.313225, 0.928621]
      - [-3.2502, 1.249076]
      - [-3.17518, 1.564931]
      - [-3.088978, 1.875284]
      - [-2.992418, 2.17936]
      - [-2.886321, 2.476499]
      - [-2.77149, 2.766156]
      - [-2.648708, 3.047886]
      - [-2.518722, 3.321339]
      - [-2.382249, 3.586246]
      - [-2.239963, 3.842413]
      - [-2.0925, 4.08971]
      - [-1.940454, 4.328062]
      - [-1.784381, 4.557442]
      - [-1.624796, 4.777861]
      - [-1.462176, 4.989366]
      - [-1.296961, 5.192032]
      - [-1.12956, 5.385954]
      - [-0.960347, 5.571251]
      - [-0.789666, 5.748051]
      - [-0.617836, 5.916497]
      - [-0.445147, 6.07674]
      - [-0.271867, 6.228939]
      - [-0.098241, 6.373255]
      - [0.075505, 6.509853]
      - [0.249165, 6.638901]
      - [0.42255, 6.760567]
      - [0.595484, 6.875016]
      - [0.767809, 6.982416]
      - [0.939378, 7.082929]
      - [1.110056, 7.176717]
      - [1.279719, 7.26394]
      - [1.448254, 7.344752]
      - [1.615555, 7.419307]
      - [1.781527, 7.487753]
      - [1.946081, 7.550236]
      - [2.109136, 7.606899]
      - [2.270615, 7.657879]
      - [2.43045, 7.703311]
      - [2.588576, 7.743327]
      - [2.744935, 7.778053]
      - [2.899471, 7.807613]
      - [3.052134, 7.832129]
      - [3.202877, 7.851717]
      - [3.351657, 7.86649]
      - [3.498432, 7.87656]
      - [3.643167, 7.882033]
      - [3.785826, 7.883015]
      - [3.926376, 7.879605]
      - [4.064787, 7.871903]
      - [4.201032, 7.860004]
      - [4.335084, 7.844001]
      - [4.466918, 7.823985]
      - [4.596511, 7.800044]
      - [4.723841, 7.772264]
      - [4.848889, 7.740726]
      - [4.971635, 7.705514]
      - [5.092061, 7.666705]
      - [5.210149, 7.624377]
      - [5.325883, 7.578604]
      - [5.439249, 7.52946]
      - [5.55023, 7.477016]
      - [5.658814, 7.421341]
      - [5.764987, 7.362503]
      - [5.868735, 7.30057]
      - [5.970046, 7.235605]
      - [6.068909, 7.167672]
      - [6.165311, 7.096833]
      - [6.259241, 7.023148]
      - [6.350689, 6.946678]
      - [6.439643, 6.86748]
      - [6.526093, 6.785612]
      - [6.610029, 6.701128]
      - [6.69144, 6.614086]
      - [6.770316, 6.524538]
      - [6.846647, 6.432537]
      - [6.920424, 6.338136]
      - [6.991636, 6.241386]
      - [7.060273, 6.142338]
      - [7.126326, 6.041041]
      - [7.189785, 5.937545]
      - [7.250639, 5.831898]
      - [7.308879, 5.724148]
      - [7.364495, 5.614343]
      - [7.417476, 5.50253]
      - [7.467812, 5.388754]
      - [7.515492, 5.273062]
      - [7.560507, 5.1555]
      - [7.602845, 5.036113]
      - [7.642496, 4.914945]
      - [7.679448, 4.792041]
      - [7.71369, 4.667447]
      - [7.74521, 4.541206]
      - [7.773997, 4.413362]
      - [7.800039, 4.28396]
      - [7.823324, 4.153044]
      - [7.843839, 4.020657]
      - [7.861572, 3.886844]
      - [7.876509, 3.751649]
      - [7.888638, 3.615117]
      - [7.897944, 3.477291]
      - [7.904415, 3.338216]
      - [7.908036, 3.197938]
      - [7.908792, 3.056501]
      - [7.906669, 2.913952]
      - [7.901651, 2.770336]
      - [7.893724, 2.625701]
      - [7.882872, 2.480092]
      - [7.869078, 2.333557]
      - [7.852326, 2.186146]
      - [7.8326, 2.037907]
      - [7.809882, 1.888889]
      - [7.784155, 1.739144]
      - [7.755401, 1.588722]
      - [7.723601, 1.437677]
      - [7.688739, 1.286061]
      - [7.650793, 1.13393]
      - [7.609746, 0.98134]
      - [7.565577, 0.828347]
      - [7.518267, 0.67501]
      - [7.467795, 0.521389]
      - [7.414141, 0.367547]
      - [7.357284, 0.213546]
      - [7.297202, 0.059451]
      - [7.233875, -0.09467]
      - [7.167279, -0.248748]
      - [7.097393, -0.402712]
      - [7.024195, -0.556487]
      - [6.947662, -0.709998]
      - [6.867771, -0.863166]
      - [6.7845, -1.015908]
      - [6.697825, -1.168141]
      - [6.607723, -1.319775]
      - [6.514171, -1.470721]
      - [6.417147, -1.620882]
      - [6.316628, -1.77016]
      - [6.21259, -1.918451]
      - [6.105012, -2.065649]
      - [5.993871, -2.211641]
      - [5.879146, -2.35631]
      - [5.760818, -2.499534]
      - [5.638864, -2.641185]
      - [5.513268, -2.781128]
      - [5.38401, -2.919225]
      - [5.251075, -3.055327]
      - [5.114448, -3.18928]
      - [4.974116, -3.320921]
      - [4.830068, -3.450082]
      - [4.682298, -3.576582]
      - [4.530799, -3.700233]
      - [4.37557, -3.820837]
      - [4.216614, -3.938184]
      - [4.053938, -4.052056]
      - [3.887553, -4.16222]
      - [3.717478, -4.26843]
      - [3.543737, -4.370431]
      - [3.366364, -4.467948]
      - [3.185398, -4.560695]
      - [3.00089, -4.648369]
      - [2.812903, -4.73065]
      - [2.621511, -4.807201]
      - [2.426803, -4.877667]
      - [2.228884, -4.941674]
      - [2.027876, -4.998827]
      - [1.823922, -5.048713]
      - [1.617188, -5.090897]
      - [1.407867, -5.124924]
      - [1.196176, -5.150319]
      - [0.982369, -5.166584]
      - [0.766732, -5.173207]
      - [0.549591, -5.169655]
      - [0.331314, -5.15538]
      - [0.112316, -5.129823]
      - [-0.106937, -5.092418]
      - [-0.325924, -5.042595]
      - [-0.544067, -4.97979]
      - [-0.760726, -4.903451]
      - [-0.975197, -4.813051]
      - [-1.186713, -4.708095]
      - [-1.394443, -4.58814]
      - [-1.597491, -4.452809]
      - [-1.79491, -4.301803]
      - [-1.985699, -4.134927]
      - [-2.168823, -3.952104]
      - [-2.343221, -3.753395]
      - [-2.507828, -3.539015]
      - [-2.661595, -3.309348]
      - [-2.803512, -3.064954]
      - [-2.932631, -2.806577]
      - [-3.048097, -2.535138]
      - [-3.149168, -2.25173]
      - [-3.235236, -1.957597]
    - label: A transit projections (85)
      style: points
      color: '#389ccc'
      points:
      - [0.144572, 6.59979]
      - [0.145045, 6.610561]
      - [2.012773, 7.575774]
      - [1.988613, 7.565672]
      - [2.614036, 7.744077]
      - [2.625185, 7.688353]
      - [3.587154, 7.852197]
      - [4.252209, 7.855955]
      - [4.212781, 7.838772]
      - [5.536395, 7.484484]
      - [5.545688, 7.478541]
      - [5.713616, 7.266092]
      - [5.937536, 7.367365]
      - [6.462853, 6.875204]
      - [6.455502, 6.80404]
      - [6.701582, 6.603496]
      - [6.695196, 6.607859]
      - [7.164825, 6.071818]
      - [7.593367, 5.05804]
      - [7.452685, 5.126224]
      - [7.811574, 4.258745]
      - [7.776718, 4.253997]
      - [7.874087, 3.692508]
      - [7.879557, 3.726739]
      - [7.906075, 2.89887]
      - [7.892902, 2.146016]
      - [7.484654, 0.569833]
      - [7.368081, 0.178714]
      - [6.615675, -1.297817]
      - [6.632222, -1.318424]
      - [5.4947, -2.78061]
      - [4.944726, -3.42327]
      - [4.884673, -3.380335]
      - [3.879163, -4.168781]
      - [3.759084, -4.151291]
      - [3.147464, -4.572658]
      - [3.133374, -4.594323]
      - [0.138073, -5.14241]
      - [0.168646, -5.075079]
      - [-1.250701, -4.68916]
      - [-1.775657, -4.315776]
      - [-2.844154, -2.999735]
      - [-3.259199, -1.97137]
      - [-3.421562, -0.391856]
      - [-3.232952, 1.314481]
      - [-3.267052, 1.265018]
      - [-2.872436, 2.572851]
      - [-2.850493, 2.552141]
      - [-1.909378, 4.277652]
      - [-1.95313, 4.298353]
      - [-1.285626, 5.206565]
      - [-1.258856, 5.237653]
      - [-0.370551, 6.115231]
      - [-0.38471, 6.168082]
      - [0.631262, 6.889401]
      - [1.196458, 7.230059]
      - [1.212908, 7.249139]
      - [2.277191, 7.659864]
      - [2.708925, 7.756716]
      - [3.648598, 7.918874]
      - [4.131939, 7.872735]
      - [4.133472, 7.872697]
      - [4.71492, 7.764352]
      - [4.77511, 7.757678]
      - [5.478152, 7.540051]
      - [5.444793, 7.510291]
      - [5.897063, 7.260195]
      - [5.873189, 7.310241]
      - [5.889027, 7.281625]
      - [6.498495, 6.81315]
      - [6.908622, 6.430401]
      - [7.186279, 5.967316]
      - [7.459024, 5.294041]
      - [7.669676, 4.947755]
      - [7.638092, 4.918083]
      - [7.609535, 4.893908]
      - [7.794618, 4.360673]
      - [7.830074, 4.282519]
      - [7.911068, 3.501774]
      - [7.869294, 3.526141]
      - [7.923505, 2.872919]
      - [7.906364, 2.859957]
      - [7.860007, 2.163102]
      - [7.688847, 1.370084]
      - [7.696236, 1.364922]
    - label: B Keplerian refit (637.72 d)
      style: line
      color: '#ab481a'
      points:
      - [0.680199, -0.265115]
      - [0.658137, -0.341734]
      - [0.631731, -0.416099]
      - [0.60121, -0.487755]
      - [0.566862, -0.556308]
      - [0.529015, -0.621432]
      - [0.488025, -0.682868]
      - [0.444266, -0.740434]
      - [0.39811, -0.794013]
      - [0.349924, -0.843551]
      - [0.300059, -0.889048]
      - [0.248842, -0.93055]
      - [0.196576, -0.968138]
      - [0.143534, -1.001923]
      - [0.089965, -1.032036]
      - [0.036085, -1.058622]
      - [-0.017911, -1.081837]
      - [-0.071856, -1.101839]
      - [-0.125604, -1.118789]
      - [-0.179029, -1.132846]
      - [-0.232022, -1.144165]
      - [-0.284492, -1.152898]
      - [-0.336361, -1.15919]
      - [-0.387563, -1.16318]
      - [-0.438042, -1.165]
      - [-0.487754, -1.164776]
      - [-0.536661, -1.162626]
      - [-0.584731, -1.158662]
      - [-0.63194, -1.152991]
      - [-0.678268, -1.145711]
      - [-0.723699, -1.136915]
      - [-0.768223, -1.126693]
      - [-0.81183, -1.115126]
      - [-0.854516, -1.102292]
      - [-0.896276, -1.088265]
      - [-0.93711, -1.073112]
      - [-0.977018, -1.056898]
      - [-1.016002, -1.039684]
      - [-1.054065, -1.021527]
      - [-1.091211, -1.002481]
      - [-1.127445, -0.982597]
      - [-1.162772, -0.961923]
      - [-1.197198, -0.940503]
      - [-1.230731, -0.918381]
      - [-1.263377, -0.895597]
      - [-1.295144, -0.872189]
      - [-1.326038, -0.848194]
      - [-1.356068, -0.823646]
      - [-1.385241, -0.798577]
      - [-1.413566, -0.773019]
      - [-1.441049, -0.747001]
      - [-1.467699, -0.720551]
      - [-1.493524, -0.693695]
      - [-1.518532, -0.66646]
      - [-1.54273, -0.63887]
      - [-1.566126, -0.610947]
      - [-1.588728, -0.582714]
      - [-1.610543, -0.554193]
      - [-1.631578, -0.525403]
      - [-1.651841, -0.496364]
      - [-1.671338, -0.467096]
      - [-1.690077, -0.437615]
      - [-1.708065, -0.40794]
      - [-1.725307, -0.378087]
      - [-1.741812, -0.348072]
      - [-1.757585, -0.317911]
      - [-1.772632, -0.287618]
      - [-1.786959, -0.257209]
      - [-1.800573, -0.226697]
      - [-1.81348, -0.196095]
      - [-1.825684, -0.165418]
      - [-1.837192, -0.134678]
      - [-1.848008, -0.103887]
      - [-1.858139, -0.073057]
      - [-1.867589, -0.042201]
      - [-1.876364, -0.011329]
      - [-1.884467, 0.019546]
      - [-1.891904, 0.050415]
      - [-1.89868, 0.081266]
      - [-1.904799, 0.112089]
      - [-1.910265, 0.142874]
      - [-1.915082, 0.17361]
      - [-1.919255, 0.204288]
      - [-1.922787, 0.234898]
      - [-1.925683, 0.26543]
      - [-1.927946, 0.295874]
      - [-1.92958, 0.326222]
      - [-1.930588, 0.356465]
      - [-1.930974, 0.386592]
      - [-1.93074, 0.416596]
      - [-1.929892, 0.446467]
      - [-1.92843, 0.476196]
      - [-1.926359, 0.505774]
      - [-1.923682, 0.535193]
      - [-1.920401, 0.564445]
      - [-1.916518, 0.593519]
      - [-1.912038, 0.622409]
      - [-1.906961, 0.651104]
      - [-1.901292, 0.679597]
      - [-1.895031, 0.707879]
      - [-1.888182, 0.73594]
      - [-1.880747, 0.763774]
      - [-1.872727, 0.79137]
      - [-1.864126, 0.81872]
      - [-1.854944, 0.845815]
      - [-1.845185, 0.872647]
      - [-1.83485, 0.899207]
      - [-1.82394, 0.925485]
      - [-1.812458, 0.951472]
      - [-1.800405, 0.97716]
      - [-1.787783, 1.002539]
      - [-1.774594, 1.0276]
      - [-1.760838, 1.052333]
      - [-1.746519, 1.076729]
      - [-1.731636, 1.100778]
      - [-1.716192, 1.12447]
      - [-1.700188, 1.147794]
      - [-1.683625, 1.170742]
      - [-1.666504, 1.193302]
      - [-1.648828, 1.215464]
      - [-1.630597, 1.237217]
      - [-1.611812, 1.258549]
      - [-1.592475, 1.279451]
      - [-1.572586, 1.299909]
      - [-1.552148, 1.319913]
      - [-1.531161, 1.339451]
      - [-1.509627, 1.358509]
      - [-1.487546, 1.377076]
      - [-1.464921, 1.395138]
      - [-1.441751, 1.412683]
      - [-1.41804, 1.429696]
      - [-1.393787, 1.446164]
      - [-1.368995, 1.462072]
      - [-1.343665, 1.477405]
      - [-1.317798, 1.492148]
      - [-1.291397, 1.506286]
      - [-1.264462, 1.519801]
      - [-1.236996, 1.532678]
      - [-1.209001, 1.544899]
      - [-1.180479, 1.556447]
      - [-1.151432, 1.567302]
      - [-1.121862, 1.577446]
      - [-1.091772, 1.586859]
      - [-1.061166, 1.595521]
      - [-1.030046, 1.603411]
      - [-0.998416, 1.610506]
      - [-0.96628, 1.616785]
      - [-0.933641, 1.622223]
      - [-0.900505, 1.626795]
      - [-0.866875, 1.630478]
      - [-0.832759, 1.633243]
      - [-0.798161, 1.635064]
      - [-0.763088, 1.635913]
      - [-0.727548, 1.635759]
      - [-0.691548, 1.634571]
      - [-0.655097, 1.632318]
      - [-0.618205, 1.628965]
      - [-0.580883, 1.624478]
      - [-0.543143, 1.618821]
      - [-0.504997, 1.611954]
      - [-0.46646, 1.60384]
      - [-0.427548, 1.594435]
      - [-0.388279, 1.583697]
      - [-0.348673, 1.571581]
      - [-0.30875, 1.558041]
      - [-0.268536, 1.543026]
      - [-0.228056, 1.526486]
      - [-0.187341, 1.508368]
      - [-0.146423, 1.488616]
      - [-0.10534, 1.467174]
      - [-0.064131, 1.443981]
      - [-0.022842, 1.418976]
      - [0.018477, 1.392095]
      - [0.059769, 1.363272]
      - [0.100973, 1.33244]
      - [0.142018, 1.29953]
      - [0.182829, 1.264473]
      - [0.223317, 1.227197]
      - [0.263388, 1.187632]
      - [0.302936, 1.14571]
      - [0.341841, 1.101362]
      - [0.379972, 1.054526]
      - [0.417184, 1.005143]
      - [0.453315, 0.953161]
      - [0.48819, 0.898541]
      - [0.521613, 0.841253]
      - [0.553374, 0.781287]
      - [0.583241, 0.718654]
      - [0.610969, 0.653388]
      - [0.636295, 0.585557]
      - [0.658943, 0.515266]
      - [0.678626, 0.442662]
      - [0.695056, 0.367939]
      - [0.707946, 0.291347]
      - [0.71702, 0.213188]
      - [0.722026, 0.133824]
      - [0.722747, 0.053669]
      - [0.719007, -0.026815]
      - [0.710691, -0.107126]
      - [0.697748, -0.186737]
      - [0.680199, -0.265115]
    - label: B transit projections (80)
      style: points
      color: '#e49147'
      points:
      - [-0.432083, -1.088191]
      - [-0.555963, -1.139009]
      - [-0.916612, -1.240961]
      - [-0.967336, -0.946759]
      - [-1.533333, -0.659182]
      - [-1.282389, -0.895518]
      - [-1.679726, -0.55118]
      - [-1.432475, -0.452864]
      - [-1.840602, 0.072158]
      - [-2.124975, 0.261159]
      - [-2.013823, 0.246299]
      - [-1.927915, 0.286249]
      - [-1.908636, 0.620616]
      - [-1.907623, 0.627624]
      - [-1.782009, 0.781903]
      - [-1.716602, 0.734752]
      - [-1.291741, 1.463092]
      - [-0.896218, 1.624188]
      - [-1.148361, 1.600884]
      - [-0.692933, 1.549034]
      - [-0.67042, 1.69712]
      - [0.293531, 1.249411]
      - [0.775566, -0.141325]
      - [0.354441, -0.526844]
      - [-0.396713, -1.110273]
      - [-0.378081, -1.131731]
      - [-1.254344, -0.978018]
      - [-1.414375, -0.755268]
      - [-1.642796, -0.580671]
      - [-1.659934, -0.333193]
      - [-1.888322, -0.296754]
      - [-1.766331, 0.145174]
      - [-1.875318, -0.085649]
      - [-1.971364, 0.601515]
      - [-1.758278, 1.032592]
      - [-1.874514, 1.420328]
      - [-1.288775, 1.5369]
      - [-1.076203, 1.501079]
      - [-0.792777, 1.634861]
      - [-0.357294, 1.625634]
      - [-0.376676, 1.594165]
      - [-0.092937, 1.484796]
      - [-0.056621, 1.443162]
      - [0.364729, 0.962339]
      - [0.589041, 0.198692]
      - [0.768532, 0.398842]
      - [0.588014, -0.418052]
      - [0.576086, -0.383975]
      - [0.215617, -1.077157]
      - [-0.315195, -1.185476]
      - [-0.405062, -1.29598]
      - [-0.792526, -1.407934]
      - [-1.085034, -0.998735]
      - [-1.227331, -0.962981]
      - [-1.369793, -0.566754]
      - [-1.628929, -0.566438]
      - [-1.702045, -0.380411]
      - [-1.806634, -0.176611]
      - [-2.00814, 0.09607]
      - [-1.71675, 0.341555]
      - [-1.989251, 0.535623]
      - [-1.809617, 0.170868]
      - [-1.94615, 0.452254]
      - [-2.104499, 0.949783]
      - [-1.840534, 0.991922]
      - [-1.61372, 1.287186]
      - [-1.5818, 1.047329]
      - [-1.314727, 1.47112]
      - [-1.259245, 1.491822]
      - [-1.125601, 1.598353]
      - [-1.30082, 1.460039]
      - [-0.963637, 1.727044]
      - [-0.93773, 1.673759]
      - [-0.220611, 1.455923]
      - [-0.33489, 1.531355]
      - [-0.190147, 1.348656]
      - [0.190895, 1.598735]
      - [0.293099, 1.311773]
      - [0.441772, 0.568162]
      - [0.891298, 0.371169]
reproduce:
  command: python3 -I findings/code/tyc-8150-4177-1-quadruple/verify_orbit.py
  files:
  - path: findings/code/tyc-8150-4177-1-quadruple/verify_orbit.py
    label: Refit both inner orbits and test the projected hierarchy
  - path: findings/code/tyc-8150-4177-1-quadruple/results.json
    label: Gaia transit averages, velocities, catalogue inputs and reference values
  repo: null
  data_inputs: Gaia DR4 5522595225543308032 (A) and 5522595225543308544 (B).
    ESA DataLink EPOCH_ASTROMETRY, gaia_source, nss_two_body_orbit, nss_masses,
    RvsEpochParametersSingle and epoch spectra. 2MASS Kₛ via CDS HiPS2FITS.
credit:
  observed_by: ESA Gaia and 2MASS
  measured_by: ESA Gaia (catalogue solutions) and Rohan Bhatt (refits and hierarchy analysis)
  found_by: Rohan Bhatt
data:
  survey: Gaia DR4 and 2MASS
  release: DR4
  usage_rules: public archive
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD (IDIA mirror)
  - WDS
  - SB9
  - Multiple Star Catalog
  - El-Badry et al. 2021
  - Kervella et al. 2022
  - Gaia Catalogue of Nearby Stars
  - Gaia DR3 and DR4 NSS
  - arXiv
  - Zenodo
  - Skydex
  result: NEW for the proposed 2+2 association only. Gaia DR4 published both inner orbits.
    No earlier explicit link surfaced in the searches.
reported_to: not yet
---

## Evidence

The two points of light in the infrared image each trace a small orbit in Gaia’s observations. They lie at nearly the same distance and move together across the sky. Yet Gaia reports a velocity for the fainter source that would put the two binaries **495 km/s apart along the line of sight**. A bound pair at this separation can tolerate only about 1 km/s.

The coordinates mark the northern source **A**, [TYC 8150-4177-1](https://simbad.idia.ac.za/simbad/sim-id?Ident=TYC%208150-4177-1), also 2MASS J08302748-4547308. The southern source **B** is 2MASS J08302741-4547462. The [2MASS Kₛ image](https://alasky.cds.unistra.fr/hips-image-services/hips2fits?hips=CDS%2FP%2F2MASS%2FK&width=128&height=128&fov=0.017777778&projection=TAN&coordsys=icrs&ra=127.6144&dec=-45.7935&format=fits) resolves A and B. Each inner binary remains unresolved.

## The spectrum that could rule out the pair

A’s joint orbit fit gives a systemic velocity of **+27.34 km/s**. B has **0/41 valid Gaia epoch radial velocities**. Its published combined estimate of **−468 ± 18 km/s** carries a **53% outlier probability**. Gaia supplies no systemic velocity for B. At this brightness, a combined measurement can still be meaningful even when individual transits yield no velocity.

Reanalysing the same 41 spectra gives conflicting peaks. A calcium triplet template favours −492 km/s, A’s spectrum favours −468 km/s and a colour-matched template favours +18 km/s. The last peak breaks up into +440 and −732 km/s in alternating halves of the data. These checks share the same photons. We cannot dismiss the extreme velocity.

**Three-dimensional binding remains unresolved.** Take one spatially resolved red optical or near-infrared spectrum of B. A repeat near −468 km/s would rule out the association. A result near +27 km/s would include B’s own orbital motion. In that case, observe several phases of the 638-day orbit, check for double lines and fit the systemic velocity and amplitude at the astrometric phase, testing both node choices. Aim for a systemic velocity uncertainty of 0.3 km/s or better.

## Two independent orbital signals

| Measurement | A · north | B · south |
|---|---:|---:|
| Gaia DR3 and DR4 source ID | 5522595225543308032 | 5522595225543308544 |
| Gaia DR4 period (days) | 1,286.45 ± 0.71 | 638.37 ± 2.68 |
| Epoch refit (days) | 1,286.46 ± 0.92 | 637.72 ± 2.56 |
| Eccentricity | 0.409 ± 0.003 | 0.470 ± 0.044 |
| Photocentre semimajor axis (mas) | 7.236 ± 0.013 | 1.568 ± 0.060 |
| Retained transits | 85 | 80 |
| Astrometric RMS before and after fitting the orbit (mas) | 3.949 → 0.044 | 0.899 → 0.152 |

We averaged usable along-scan measurements within each transit and searched periods from 30 to 3,000 days without a catalogue period prior. A’s fit includes all 42 valid radial velocities. B’s uses astrometry alone. Both refits use the same Gaia observations as the published solutions. The plot centres the two photocentre orbits separately. Each dot moves the model position by the measured residual along the scan direction. Gaia measures one coordinate per transit.

Could A’s signal leak into B at nearly half the period? Fitting A’s projected motion to B gives χ² of 2,408 against 68 for B’s own orbit. Adding A’s motion to B’s fit gives a coefficient of −0.0033 ± 0.0047. The reverse gives +0.0019 ± 0.0055. Residuals across 77 nearly simultaneous transits have a correlation of −0.029. These tests disfavor cross-talk.

Scan-angle harmonics of orders two through five also fit poorly. Adding them to the orbits worsens BIC by 31 for A and 29 for B. Forcing B to the nearby 613.62-day scanning alias raises χ² by 96.5.

## What could Bb be?

A’s companion has an estimated mass of 0.229 ± 0.027 M☉, consistent with a faint dwarf. For B, Gaia measures the orbit of the centre of light. Assuming a 0.189 M☉ primary and negligible light from Bb gives **about 31 Jupiter masses**, in the brown dwarf range. A faint low-mass star of 0.15 M☉ supplying 32.5% of B’s light in Gaia’s G band also fits. Bb’s classification remains open.

## Binding and stability

Subtracting Gaia’s tentative parallax biases gives 13.1560 and 13.1702 mas, consistent within 0.41σ. Their weighted mean implies **76.01 pc** and **1,169 au** projected separation at 15.3746″. The transverse speed difference of 0.791 km/s falls below the projected escape speed of 1.289–1.358 km/s. The two mass models therefore allow systemic velocity differences below 1.02–1.10 km/s at most. Greater line-of-sight separation tightens that limit. The formal depth uncertainty alone is 0.20 pc.

For a bound outer orbit, we set its semimajor axis equal to the projected separation and applied the prograde, coplanar [Mardling–Aarseth criterion](https://academic.oup.com/mnras/article/493/4/5583/5801038) to each binary with the other treated as a point mass. Margins above one pass.

| Outer eccentricity | Dark Bb · A / B margins | Luminous Bb · A / B margins |
|---|---:|---:|
| 0 | 172.3 / 250.8 | 165.3 / 247.7 |
| 0.5 | 63.8 / 92.8 | 61.2 / 91.7 |
| 0.7 | 32.9 / 47.8 | 31.5 / 47.2 |
| 0.8 | 19.7 / 28.7 | 18.9 / 28.4 |
| 0.9 | 8.4 / 12.2 | 8.1 / 12.1 |

Even at apocentre in the sky plane at eccentricity 0.9, the smallest margin exceeds 4.2. This approximation cannot establish binding or guarantee long-term four-body stability.

## Prior work and reproduction

[Gaia DR4](https://gea.esac.esa.int/archive/) published both inner orbits. The proposed **2+2 association** is the only new claim. Searches of the [Multiple Star Catalog](https://www.ctio.noirlab.edu/~atokovin/stars/), WDS, SB9 and nearby-star catalogues found no earlier link. The [Kervella et al. catalogue](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/A%2BA/657/A7/tablea3) lists each source with zero companions. Searches by identifier can miss unindexed work.

The included verifier starts at the published orbital elements, refits the transit averages and A’s velocities locally, then calculates the projected velocity limits and stability margins. The blind search, uncertainty estimates, scan-angle and cross-talk tests, and spectral comparisons are separate analyses.
