---
id: "rubin-ztf-bulge-recurrent-dwarf-novae"
name: "J184220.03-212638.4"
batch_count: 6
short_description: "Six faint uncatalogued stars that flare up again and again: new dwarf nova candidates toward the bulge"
subtitle: "Rubin LSST caught each in outburst in May–July 2026; ZTF alerts show the same star erupting in 4 to 8 separate seasons since 2019"
claim: "Six previously uncatalogued recurrent dwarf nova candidates in Sagittarius, Ophiuchus and Serpens, each detected in outburst by Rubin LSST alerts (May–July 2026) 2.2–4.1 mag above its Rubin template brightness, and each with repeated earlier outbursts in ZTF alerts at the same position (within 1 arcsec) in 4–8 separate seasons from 2019 to 2026, with ZTF non-detections between outbursts; lead object J184220.03-212638.4 (Gaia DR3 4079415673575926912, G = 20.428) shows outbursts in all 8 ZTF seasons."
claim_type: "new discovery"
kind: "dwarf-nova-candidate"
moving: false
discoverer: "Neil (@ncvedi)"
discovered_date: "2026-12-14"
viewer: data-plot
images:
  fov_arcsec: 60
  survey: ps1
  blink_surveys:
    - ps1
    - dss2
  scale_label: '60" (N up, E left)'
coords:
  ra_deg: 280.583452
  dec_deg: -21.444001
  epoch_mjd: 61228.193743
identifiers:
  - "Rubin diaObjectId 170446371099248912"
  - "ZTF19aaxtvsq"
  - "ZTF19adcpmap"
  - "Gaia DR3 4079415673575926912"
  - "ANTARES ANT2020g2w6u"
summary_rows:
  - label: "Sample"
    value: "6 recurrent outbursting stars, none in VSX, SIMBAD or TNS"
    dim: "Galactic l = 358.5 to 14.2 deg, b = -12.2 to +15.2 deg; full table in catalog.csv"
  - label: "Rubin outburst vs Rubin template"
    value: "2.2–4.1 mag"
    dim: "e.g. J170740.35-175155.3: z = 19.07 (2026-07-06) vs template z = 23.2"
  - label: "Earlier ZTF outburst seasons"
    value: "4–8 per object (2019–2026)"
    dim: "ZTF alert detections at <= 1 arcsec, ZTF limits fainter than the peaks between outbursts"
  - label: "Lead object J184220.03-212638.4"
    value: "outbursts to R = 18.08 / Rubin r = 18.03"
    dim: "85 ZTF detections in 2019–2026; quiescent Gaia DR3 G = 20.428, BP-RP = 0.843"
viewer_data:
  export_pill: "6 new recurrent dwarf nova candidates · Rubin LSST + ZTF · Sgr/Oph/Ser"
  plot:
    mode: timeseries
    x_label: "Modified Julian Date (MJD)"
    y_label: "Magnitude (AB; ZTF alert PSF mags and Rubin alert mags)"
    invert_y: true
    series:
      - label: "ZTF g (alert detections)"
        points: [[58640.35490,19.391,0.168],[58667.33455,19.011,0.132],[58750.13081,19.074,0.182],[59041.35667,18.889,0.145],[59353.39688,18.973,0.188],[59366.44905,19.434,0.224],[59368.43986,19.289,0.163],[59396.29323,19.066,0.197],[59409.31441,19.139,0.159],[59411.31434,19.387,0.223],[59423.31444,18.957,0.186],[59452.18267,19.409,0.173],[59467.16891,19.063,0.205],[59723.41859,19.471,0.174],[59739.35536,18.852,0.133],[59759.35858,18.926,0.121],[59798.25198,18.574,0.104],[59818.19123,19.368,0.178],[60082.41934,19.289,0.170],[60094.39692,19.319,0.171],[60114.39706,19.028,0.206],[60117.41608,18.484,0.088],[60120.33455,18.941,0.090],[60153.29326,19.136,0.173],[60171.27287,19.045,0.141],[60223.12898,18.589,0.095],[60446.41778,19.259,0.119],[60460.41811,19.375,0.216],[60479.37770,19.053,0.144],[60519.25115,18.784,0.132],[60558.23175,18.817,0.127],[60824.42933,19.134,0.183],[60843.33558,18.856,0.130],[60845.40247,18.675,0.107],[60847.37579,18.541,0.089],[60849.40096,18.719,0.108],[60881.23190,19.077,0.173],[60897.18961,18.850,0.224],[60897.19054,18.993,0.249],[60898.18734,19.094,0.173],[60898.24183,18.876,0.193],[60899.20676,19.222,0.228],[60914.17049,18.965,0.140],[60916.18722,18.498,0.084],[60918.15277,18.618,0.100],[61207.37399,18.782,0.106],[61229.35476,18.495,0.086],[61231.31877,18.531,0.106]]
      - label: "ZTF r (alert detections)"
        points: [[58667.29810,18.581,0.093],[59041.29228,18.526,0.085],[59368.41795,18.762,0.115],[59396.33485,18.712,0.104],[59450.16869,18.491,0.124],[59721.43851,18.738,0.083],[59759.31381,18.576,0.104],[59793.21954,18.631,0.088],[59798.23047,18.166,0.062],[60082.44125,18.721,0.092],[60117.36959,18.157,0.062],[60120.37697,18.673,0.082],[60153.24525,18.729,0.116],[60171.25072,18.669,0.084],[60200.16894,19.049,0.149],[60221.12807,18.254,0.110],[60446.44152,18.797,0.103],[60479.33564,18.709,0.093],[60494.33602,18.574,0.081],[60519.31355,18.507,0.080],[60824.43918,18.776,0.095],[60845.31413,18.075,0.050],[60850.34565,18.551,0.070],[60850.37811,18.647,0.081],[60881.27873,18.940,0.089],[60882.25221,18.761,0.101],[60897.25034,18.476,0.114],[60914.18955,18.607,0.094],[60916.21066,18.302,0.085],[60918.21699,18.320,0.082],[60932.19318,19.058,0.110],[61105.53882,18.741,0.123],[61108.54002,18.721,0.119],[61229.27172,18.141,0.066],[61230.35525,18.581,0.070],[61231.37683,18.214,0.054]]
      - label: "Rubin r (alert detections)"
        points: [[61185.35150,21.607,0.053],[61228.19374,18.323,0.004],[61232.26542,18.340,0.005],[61234.28991,19.521,0.016]]
      - label: "ZTF 5-sigma limits (no detection)"
        points: [[58635.37626,20.181],[58640.48193,19.451],[58643.42199,19.855],[58643.46038,19.420],[58650.33414,19.047],[58650.43966,18.886],[58654.31346,19.122],[58654.37628,18.775],[58662.42249,20.149],[58722.24148,19.302],[58725.15593,19.378],[58725.23113,19.639],[58750.10991,18.491],[59027.37723,19.423],[59032.35645,19.146],[59037.33569,19.249],[59037.35594,19.115],[59345.41769,20.131],[59345.45854,19.641],[59347.46093,17.810],[59349.41801,20.477],[59353.43944,19.390],[59356.39743,19.521],[59356.41910,19.964],[59359.39723,18.887],[59359.44005,19.001],[59364.37705,19.417],[59370.43969,19.765],[59373.39306,19.712],[59373.41927,19.978],[59375.36306,19.920],[59375.39714,19.583],[59377.35564,20.551],[59377.39751,20.040],[59379.35613,20.427],[59379.41909,20.144],[59383.31505,18.073],[59385.31390,19.211],[59385.33542,18.986],[59387.33463,19.367],[59387.39784,17.996],[59392.29234,19.247],[59392.35520,18.750],[59394.35534,19.146],[59399.29339,20.426],[59399.33685,20.039],[59401.33475,19.874],[59401.35690,19.998],[59403.31392,19.941],[59403.35600,19.642],[59405.31369,20.069],[59407.27274,20.241],[59407.31431,20.067],[59411.25153,19.921],[59414.27052,19.582],[59414.27286,19.597],[59419.31359,18.221],[59419.33579,17.126],[59423.29591,16.946],[59426.25147,19.859],[59428.23056,20.472],[59430.23058,20.127],[59430.27315,19.815],[59439.21074,19.517],[59441.18890,19.753],[59441.23007,19.512],[59443.18874,18.851],[59443.27543,18.838],[59447.17260,18.539],[59450.23123,18.799],[59452.23362,19.531],[59455.20947,20.243],[59458.16767,20.490],[59458.20927,20.236],[59460.17008,20.452],[59462.17000,20.070],[59464.16914,20.244],[59710.43807,19.635],[59712.41904,19.132],[59714.41807,19.274],[59714.44060,19.171],[59725.44022,20.531],[59727.41884,20.006],[59731.37733,19.543],[59731.41858,19.514],[59733.42089,20.090],[59733.43975,20.290],[59735.41925,20.346],[59737.40153,20.351],[59737.43969,19.738],[59739.41992,19.710],[59741.35681,19.548],[59741.39846,19.913],[59743.37707,18.647],[59743.44021,18.964],[59748.33558,19.417],[59748.37731,19.431],[59750.35613,19.043],[59752.31451,20.414],[59752.38338,19.703],[59755.33560,19.908],[59755.37747,20.100],[59757.31365,20.489],[59757.33465,20.190],[59763.32844,20.271],[59763.37698,19.890],[59765.33434,20.537],[59768.29296,20.151],[59770.31409,19.891],[59770.35576,19.804],[59774.31343,18.329],[59774.39390,18.539],[59782.31295,20.106],[59784.29340,20.395],[59784.33700,20.370],[59786.27231,20.441],[59788.27208,19.740],[59790.31190,20.134],[59802.29450,17.411],[59805.23163,19.842],[59805.29561,19.653],[59807.25295,20.104],[59807.27506,19.861],[59809.23238,20.397],[59812.18981,17.624],[59812.23120,20.279],[59814.23027,19.952],[59816.16815,20.202],[60076.41831,19.704],[60076.44189,19.905],[60078.42439,19.837],[60080.41887,17.186],[60084.39729,18.618],[60084.43524,19.622],[60086.39734,20.330],[60086.41898,20.579],[60088.39785,20.040],[60088.45453,20.525],[60090.48573,19.201],[60093.37644,20.320],[60099.38953,18.323],[60102.43697,17.951],[60104.37595,19.997],[60109.39373,20.154],[60111.42565,19.771],[60114.33675,19.944],[60124.39782,19.885],[60126.36808,19.121],[60133.31108,20.114],[60133.35913,20.020],[60135.29409,20.189],[60135.31539,20.386],[60139.27197,20.073],[60141.26946,20.113],[60141.31499,20.079],[60144.27329,20.241],[60144.29377,20.315],[60146.27211,20.241],[60146.36738,19.666],[60148.29079,20.466],[60150.29271,20.313],[60159.29281,19.052],[60161.27328,19.888],[60163.27259,20.260],[60166.25235,20.055],[60169.29301,18.052],[60173.23117,20.175],[60175.18875,19.986],[60185.16823,19.284],[60185.19042,19.320],[60187.21014,19.527],[60191.16875,19.944],[60194.15096,20.224],[60194.18887,19.889],[60196.20137,19.400],[60202.14834,19.938],[60202.17141,20.258],[60204.14007,20.567],[60206.13804,20.349],[60212.16734,19.761],[60214.15126,19.234],[60214.16865,19.175],[60216.12762,19.961],[60441.41804,19.901],[60443.43831,19.970],[60448.43826,19.534],[60450.39791,19.028],[60452.39785,19.002],[60458.39135,19.507],[60458.41927,19.739],[60460.37628,19.669],[60463.39164,19.740],[60463.48273,18.825],[60469.37735,19.674],[60469.41980,20.107],[60471.35568,20.155],[60471.37723,20.218],[60473.33402,20.308],[60473.37642,19.855],[60476.33517,19.833],[60476.35692,19.827],[60481.31487,19.254],[60481.39834,19.503],[60485.33454,16.069],[60485.39794,18.902],[60488.39787,20.011],[60490.35510,20.132],[60500.31478,19.922],[60500.35572,19.706],[60502.29289,20.195],[60502.33433,19.912],[60504.27236,20.173],[60507.29316,19.668],[60507.33317,20.017],[60509.29296,18.507],[60513.27238,19.120],[60515.27199,19.550],[60515.31343,19.343],[60517.29309,19.478],[60528.25140,19.305],[60530.25233,20.191],[60535.19056,20.173],[60535.25126,19.787],[60540.27188,18.957],[60544.18956,20.032],[60544.23122,19.916],[60546.18926,20.182],[60546.25086,19.291],[60548.25196,20.162],[60550.25231,20.106],[60552.16913,20.153],[60554.18943,19.878],[60554.24275,19.841],[60556.16846,19.961],[60556.21058,19.854],[60806.43544,17.145],[60814.39800,19.055],[60817.39635,20.395],[60817.44030,20.351],[60822.43799,20.540],[60829.39840,20.464],[60832.37516,19.587],[60832.41878,19.877],[60834.39921,19.892],[60834.44031,19.777],[60836.41881,18.432],[60840.37572,19.304],[60840.39873,18.999],[60847.31646,19.840],[60852.34861,19.979],[60852.39130,20.044],[60856.31412,20.121],[60856.35720,19.430],[60858.29473,19.890],[60858.34263,20.426],[60860.33549,20.300],[60860.40426,20.024],[60862.33591,19.743],[60862.34690,20.073],[60862.40035,19.780],[60863.31395,19.506],[60864.29394,19.400],[60864.30318,19.177],[60868.31419,18.868],[60868.31650,18.728],[60869.27384,19.122],[60869.33493,19.161],[60869.33587,19.063],[60870.28632,19.182],[60870.28726,19.194],[60871.30657,19.321],[60871.34758,18.867],[60871.34854,18.798],[60872.27105,20.120],[60872.27294,20.038],[60873.29279,19.607],[60875.27117,19.995],[60875.27307,20.362],[60875.27402,20.399],[60875.27731,20.411],[60875.37338,19.499],[60876.26760,19.777],[60877.25383,20.415],[60877.26971,20.427],[60877.29392,19.849],[60877.31036,20.138],[60877.32385,20.337],[60878.26904,20.301],[60879.24179,19.991],[60879.24414,19.893],[60879.27330,20.270],[60880.28271,20.199],[60881.25330,20.449],[60882.25221,19.829],[60883.21720,19.737],[60883.25214,19.917],[60884.21388,20.358],[60884.25249,20.277],[60885.22638,20.406],[60885.22731,20.380],[60885.27692,20.427],[60886.22457,20.016],[60887.23477,20.218],[60887.26324,20.164],[60887.29149,20.354],[60888.31450,19.524],[60889.21029,19.909],[60889.25150,20.264],[60889.25950,20.302],[60891.18919,19.748],[60891.30235,19.131],[60891.30471,19.301],[60895.18860,18.724],[60895.24715,18.780],[60895.24810,18.775],[60895.25484,18.472],[60896.19442,18.671],[60896.27348,18.878],[60897.18867,19.300],[60897.23096,19.135],[60897.25461,19.071],[60898.21380,19.530],[60898.23458,19.416],[60899.20865,19.499],[60899.21009,19.323],[60899.21103,19.355],[60899.27269,18.923],[60899.27789,19.275],[60901.16737,19.990],[60901.23049,20.222],[60902.20691,19.954],[60902.25146,20.224],[60904.23377,20.449],[60908.20921,19.881],[60908.27748,20.048],[60910.25683,19.944],[60923.16756,19.128],[60925.17515,19.222],[60927.14363,19.290],[60927.19080,19.658],[60929.19119,19.654],[60929.21176,19.605],[61096.54858,19.373],[61099.54545,19.761],[61100.54422,19.336],[61101.54350,18.083],[61106.53751,18.507],[61107.53624,18.203],[61180.39641,20.310],[61180.43831,19.501],[61181.41481,19.869],[61181.43976,20.134],[61183.43979,20.237],[61183.45981,19.320],[61184.39971,19.995],[61184.43991,20.020],[61184.45995,19.412],[61185.43959,20.215],[61196.43677,19.413],[61197.35578,19.873],[61197.39859,19.278],[61197.43417,19.977],[61198.37462,19.672],[61198.41663,18.979],[61199.41885,19.770],[61199.44186,19.414],[61200.39653,19.598],[61200.44002,19.631],[61201.41828,20.039],[61201.44035,19.474],[61202.37866,19.684],[61203.40887,20.337],[61205.35963,20.309],[61207.39771,19.514],[61210.37475,19.117],[61212.35690,20.238],[61212.39756,20.102],[61212.44418,19.140],[61214.37669,19.617],[61215.31328,19.894],[61224.37683,19.053],[61225.33431,19.224]]
reproduce:
  command: "python3 findings/code/rubin-ztf-bulge-recurrent-dwarf-novae/build_skydex.py <alert light-curve table> <candidate sheet> <outdir>"
  files:
    - path: findings/code/rubin-ztf-bulge-recurrent-dwarf-novae/catalog.csv
      label: Six-object candidate catalog (positions, IDs, peaks, templates, outburst seasons, catalog checks)
    - path: findings/code/rubin-ztf-bulge-recurrent-dwarf-novae/photometry.csv
      label: Rubin and ZTF alert photometry and ZTF limits for all six objects
    - path: findings/code/rubin-ztf-bulge-recurrent-dwarf-novae/build_skydex.py
      label: Builds the catalog, photometry table and lead light curve
    - path: findings/code/rubin-ztf-bulge-recurrent-dwarf-novae/antares_tnsgrid.py
      label: TNS check (5 arcsec grid of ANTARES catalog searches)
    - path: findings/code/rubin-ztf-bulge-recurrent-dwarf-novae/vsx_live.py
      label: Live VSX cone search
  repo: null
  data_inputs: "Rubin LSST alerts via the ALeRCE-LSST, Fink-LSST and ANTARES brokers; ZTF alert histories via ANTARES /v2/loci/<id>/alerts (May–Dec 2026 queries)"
credit:
  observed_by: "Vera C. Rubin Observatory LSST (alert stream); Zwicky Transient Facility (public alert stream)"
  measured_by: "Rubin and ZTF alert pipelines (difference-image photometry), retrieved via ALeRCE, Fink and ANTARES"
  found_by: "Neil (@ncvedi); AI-assisted search and write-up"
data:
  survey: "Rubin LSST alerts; ZTF public alerts"
  release: "Rubin alerts 2026-05 to 2026-07; ZTF alerts 2019–2026"
  usage_rules: "Rubin alert packets and ZTF public alerts are world-public"
known_check:
  date: "2026-12-14"
  sources:
    - "AAVSO VSX live API (60 arcsec)"
    - "SIMBAD TAP (30 arcsec)"
    - "TNS public objects via ANTARES catalog search (5 arcsec grid; mirror current to 2026-11-30) and Fink TNS cross-match"
    - "VizieR: OGLE dwarf novae (J/AcA/65/313), ZTF CV catalogues (J/AJ/159/198, J/AJ/162/94), CRTS CVs (J/MNRAS/441/1186), Ritter-Kolb (B/cb), Downes (V/123A), SDSS CVs (J/AJ/134/185), ATLAS variables (J/AJ/156/241), Gaia DR3 variability classes (I/358), 4XMM (IX/69)"
    - "Skydex findings and 350 most recent pull requests (30 arcsec, plus ZTF and Rubin IDs)"
    - "ATels #17700–18214 (Feb–Dec 2026) by coordinates and IDs; arXiv searches on Rubin/ZTF/bulge dwarf novae"
  result: "No match for any of the six. Gaia DR4 variability tables could not be checked (all Gaia DR4 archives unavailable on 2026-12-14)."
reported_to: "not yet"
---

## Evidence
- **Two independent surveys.** Each star was flagged in outburst by Rubin LSST alerts in May–July 2026, and separately has ZTF alert detections at the same position (within 1 arcsec) in 4 to 8 different observing seasons between 2019 and 2026.
- **Returns to quiescence between outbursts.** ZTF alert histories show 5-sigma non-detections fainter than the outburst peaks between the detected episodes. Rubin template (deep reference) magnitudes are 2.2–4.1 mag fainter than the Rubin outburst peaks.
- **Real point sources.** All six are clean point sources in the Rubin difference-image cutouts, with ZTF real-bogus scores near 1 (median 0.78–1.00) and no ZTF negative-difference detections for five of the six (two for the lead object).
- **Known-object recovery.** The same pipeline flagged 14 known dwarf novae in these fields (for example MGAB-V504, Gaia18clf, ASASSN-15fe and II Aqr), plus several Mira variables that were rejected by light-curve shape.
- **Supernova and AGN control.** A first version of the cuts that relied on Rubin data alone let through slowly fading supernovae; requiring outbursts in several earlier ZTF seasons removes them, because a supernova does not repeat.

## Measured
| Name | Rubin diaObjectId | ZTF ID | Rubin peak | Rubin template | ZTF peak | ZTF outburst seasons |
|---|---|---|---|---|---|---|
| J184220.03-212638.4 | 170446371099248912 | ZTF19aaxtvsq | r = 18.03 (2026-07-07) | r = 20.2 | R = 18.08 (2025-06-19) | 2019–2026 (8) |
| J190243.12-220324.4 | 170631089703881308 | ZTF19abokbxb | r = 18.57 (2026-07-13) | r = 21.8, i = 21.2 | R = 18.33 (2023-07-24) | 2020–2026 (7) |
| J170740.35-175155.3 | 170631071203329089 | ZTF19abxwjto | z = 19.07 (2026-07-06) | z = 23.2 | g = 18.79 (2026-07-01) | 2019, 2020, 2021, 2023, 2025, 2026 (6) |
| J172650.21-135633.6 | 170525481610774177 | ZTF21abgxtua | i = 19.40 (2026-06-12) | i = 22.6 | g = 18.57 (2022-07-09) | 2021, 2022, 2024, 2026 (4) |
| J171518.09-175337.3 | 170450755437724456 | ZTF21abwpxme | i = 18.61 (2026-06-08) | i = 21.3, z = 21.0 | i = 18.72 (2026-06-08) | 2021, 2024, 2025, 2026 (4) |
| J164648.13-212742.8 | 170631064603067118 | ZTF20abcvanp | z = 19.36 (2026-07-06) | z = 21.9, r = 23.5 | R = 19.31 (2021-07-09) | 2020, 2021, 2022, 2023 + Rubin 2026 (5) |

Positions are Rubin diaObject positions (ICRS). Magnitudes are alert-pipeline difference-image PSF magnitudes, as published, in AB. The full photometry is in `photometry.csv`.

## Inferred
- Outburst amplitudes of 2–4 mag, individual outbursts lasting a few days to about two weeks where ZTF sampling resolves them, and recurrence over many years are typical of dwarf novae (UG class). This classification rests on the light curves alone.
- Outburst recurrence: the lead object J184220.03-212638.4 is detected in outburst in every ZTF season, which suggests recurrence times of weeks to months (a frequently outbursting system). The others are consistent with recurrence times of months to about a year, given ZTF's seasonal sampling.
- No distances are claimed. Only the lead object has a Gaia DR3 counterpart; it has no significant parallax.

## Confidence
Judgment call. High that each object is a real, recurrent, large-amplitude outbursting point source, because two independent surveys see repeated outbursts at the same position. Moderate to high that each is a dwarf nova, because there is no spectroscopy yet. Alternatives considered and judged unlikely: supernovae (they don't recur), AGN (low latitude, point-like, outbursts with returns to faint quiescence), Miras (wrong timescale and amplitude pattern), and microlensing (it doesn't repeat).

## Left out
- Four further Rubin+ZTF candidates are held back as weaker: J191747.86-193340.5 (ZTF detections near the survey limit every season, small amplitude relative to the PS1 counterpart, three negative-difference detections), J171917.11-195510.5 (only two short ZTF episodes plus one Rubin point), J184333.80-212429.2 (one ZTF episode plus a single-point 2023 detection) and J171539.77-155848.1 (16 negative-difference ZTF detections, suggesting a variable source near the reference level rather than clean outbursts).
- Six candidates with thin ZTF histories, and seven objects that already have TNS designations (for example AT 2021qaf and AT 2022aeyb) but no variable-star catalogue entry, are not part of this claim.
- Known dwarf novae, Miras, supernovae, AGN, moving objects and difference-image artefacts were removed. Counts are in the search write-up.

## Open questions
- A spectrum of any of the six in outburst (blue continuum with Balmer absorption) or quiescence (Balmer emission) would confirm its dwarf nova nature.
- Time-resolved photometry during the next outburst could reveal superhumps (SU UMa type) or eclipses.
- Gaia DR4 epoch photometry and variability classifications should be checked once the archives are back up.

## Reproduce
`build_skydex.py` rebuilds `catalog.csv` and `photometry.csv` from the broker light-curve table. Alert data were retrieved from the ALeRCE-LSST, Fink-LSST and ANTARES APIs between 2026-12-09 and 2026-12-14. The novelty checks are `vsx_live.py` (live VSX) and `antares_tnsgrid.py` (TNS through ANTARES).

## Corrections
- 2026-12-14: first posted.
