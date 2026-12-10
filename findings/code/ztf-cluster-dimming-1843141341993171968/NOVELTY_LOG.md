# Prior-report check, 2026-12-09

Every lookup was run with a positive control in the same run. `CHECKED n` = control matched and the query completed, with n matches; `NOT CHECKED` = the control or the query failed on every host (this is not a non-match).

## Controls

| Lookup | host A | host B |
|---|---|---|
| VSX | pass (1 match) [KH 15D] | pass (1 match) [KH 15D] |
| SIMBAD | pass (2 match) [KH 15D] | pass (2 match) [KH 15D] |
| SIMBAD refs | pass (210 match) [KH 15D] | pass (210 match) [KH 15D] |
| Gaia Science Alerts | pass (1 match) [Gaia21bcv] | pass (1 match) [Gaia21bcv] |
| TNS | pass (1 match) [SN 2023ixf] | pass (1 match) [SN 2023ixf] |
| ALeRCE | pass (1 match) [ZTF19acgfuql] | pass (1 match) [ZTF19acgfuql] |
| Fink | pass (1 match) [ZTF19acgfuql] | pass (1 match) [ZTF19acgfuql] |
| VizieR all tables | FAIL (FAILED None) [KH 15D] | FAIL (FAILED None) [KH 15D] |
| ASAS-SN variables (II/366) | pass (20 match) [600as cone at NGC 2264] | pass (20 match) [600as cone at NGC 2264] |
| ATLAS variables (J/AJ/156/241) | pass (20 match) [600as cone at NGC 2264] | pass (20 match) [600as cone at NGC 2264] |
| Chen+2020 ZTF periodic (J/ApJS/249/18) | pass (20 match) [600as cone at NGC 2264] | pass (20 match) [600as cone at NGC 2264] |
| Gaia DR3 vari_summary via VizieR (I/358) | pass (20 match) [600as cone at NGC 2264] | pass (20 match) [600as cone at NGC 2264] |
| VSX via VizieR (B/vsx) | pass (20 match) [600as cone at NGC 2264] | pass (20 match) [600as cone at NGC 2264] |
| Gaia DR3 vari_summary (ESA) | pass (1 match) [a row of the table] | pass (1 match) [a row of the table] |
| Gaia DR3 phot_variable_flag (ESA) | pass (1 match) [same source] | pass (1 match) [same source] |
| Gaia DR4 phot_variable_flag (ESA) | pass (1 match) [a source of vari_rotation_modulation] | pass (1 match) [a source of vari_rotation_modulation] |
| arXiv API | pass (46 match) ['KH 15D'] | pass (46 match) ['KH 15D'] |
| OpenAlex full text | pass (250 match) ['KH 15D'] | pass (250 match) ['KH 15D'] |
| list johantgen2025_asassn.csv | pass (1 match) [its own first row] | pass (1 match) [its own first row] |
| list tzanidakis2025_partial.csv | pass (1 match) [its own first row] | pass (1 match) [its own first row] |
| Skydex | not run | pass (1 match) [cep-ob3b position] |

## Gaia DR3 253473271710973952

| Lookup | Status | Matches |
|---|---|---|
| VSX 5as | CHECKED 1 (host A) | [["WISE J043137.0+442321", "EA", "1.0034766"]] |
| SIMBAD 5as | CHECKED 2 (host A) | [{"main_id": "Gaia DR3 253473271710974464", "otype": "*", "nbref": 1, "sep": 4.847530500938264}, {"main_id": "ZTF J043137.10+442321.3", "otype": "EB*", "nbref": 6, "sep": 0.023784161812894195}] |
| SIMBAD refs 2as | CHECKED 6 (host A) | [{"main_id": "ZTF J043137.10+442321.3", "bibcode": "2023A&A...674A..16M", "title": "{\\em Gaia} Data Release 3 The first {\\em Gaia} catalogue of eclipsing-binary candidates."}, {"main_id": "ZTF J043137.10+442321.3", "bibcode": "2022ApJ...932..118C", "title... |
| Gaia Science Alerts 5as | CHECKED 0 (host A) |  |
| TNS 5as | CHECKED 0 (host A) |  |
| ALeRCE 3as | CHECKED 2 (host A) | [["ZTF18acbykno", 350, null, 58422.42370369984, 61260.49217589991], ["ZTF17aaarpfe", 168, null, 58315.48876160011, 61231.48168980004]] |
| Fink 3as | CHECKED 2 (host A) | ["ZTF17aaarpfe", "ZTF18acbykno"] |
| VizieR all tables 2as | NOT CHECKED (query failed, host A) | "RuntimeError(\"ChunkedEncodingError(ProtocolError('Response ended prematurely'))\")" |
| ASAS-SN variables (II/366) 5as | CHECKED 1 (host A) | ["J043137.29+442320.1\t067.90539\t+44.38891\t13.33\t 0.44\t 1.0034e+00\tEA      \t 1.000\t2458117.74861\t  0.3793\t 0.0149\t    0.514\t 0.015\t   -1.395\t 0.011\t     2.99068\t 2356.27515\tJ043137.08+442321.2\t 0.212\t-0.044\t 1653239\t 0.711\t  1.774\tIX \... |
| ATLAS variables (J/AJ/156/241) 5as | CHECKED 0 (host A) |  |
| Chen+2020 ZTF periodic (J/ApJS/249/18) 5as | CHECKED 1 (host A) | ["ZTFJ043137.10+442321.3\t 92141\t067.90459\t+44.38926\t  1.0034766\t 0.652\t 6.316\t58432.3387589\t13.841\t13.390\t    1.0034766\t    1.0032254\t 119\t 135\t 0.567\t 0.606\t  -8.260\t -10.935\tEA   \tSimbad"] |
| Gaia DR3 vari_summary via VizieR (I/358) 5as | CHECKED 1 (host A) | [" 253473271710973952\t 67.90459545523\t+44.38922794041\t2237.921538\t 925.421940\t13.390965\t2235.752793\t 925.421940\t13.754928\t2234.809271\t 925.421940\t12.837226\t1\t0\t0\t0\t1\t0\t1\t0\t0\t0\t0\t0"] |
| VSX via VizieR (B/vsx) 5as | CHECKED 1 (host A) | ["  634214\tWISE J043137.0+442321         \t0\t 67.90459\t 44.38923\tEA                            \t \t 13.841\t \tg         \tY\t \t  0.567\t \tg       \t \t     1.003476600000\t \t"] |
| Gaia DR3 vari_summary (ESA) | CHECKED 1 (host A) | [{"source_id": 253473271710973952}] |
| Gaia DR3 phot_variable_flag (ESA) | CHECKED 1 (host A) | [{"source_id": 253473271710973952, "phot_variable_flag": "VARIABLE"}] |
| Gaia DR4 phot_variable_flag (ESA) | CHECKED 1 (host A) | [{"source_id": 253473271710973952, "phot_variable_flag": "VARIABLE"}] |
| arXiv API all-fields: Gaia id | CHECKED 0 (host A) |  |
| OpenAlex full text: Gaia id | CHECKED 0 (host A) |  |
| list johantgen2025_asassn.csv 5as | CHECKED 0 (host A) |  |
| list tzanidakis2025_partial.csv 5as | CHECKED 0 (host A) |  |
| Skydex findings (id, 60as cone) | CHECKED 0 (host B) |  |

## Gaia DR3 1843141341993171968

| Lookup | Status | Matches |
|---|---|---|
| VSX 5as | CHECKED 0 (host A) |  |
| SIMBAD 5as | CHECKED 1 (host A) | [{"main_id": "Gaia DR3 1843141341993171968", "otype": "*", "nbref": 6, "sep": 0.10040189124555496}] |
| SIMBAD refs 2as | CHECKED 6 (host A) | [{"main_id": "Gaia DR3 1843141341993171968", "bibcode": "2020A&A...640A...1C", "title": "Painting a portrait of the Galactic disc with its stellar clusters."}, {"main_id": "Gaia DR3 1843141341993171968", "bibcode": "2020A&A...633A..99C", "title": "Clusters ... |
| Gaia Science Alerts 5as | CHECKED 0 (host A) |  |
| TNS 5as | CHECKED 0 (host A) |  |
| ALeRCE 3as | CHECKED 1 (host A) | [["ZTF20achzbbs", 39, null, 59131.19376160018, 59189.18285880005]] |
| Fink 3as | CHECKED 1 (host A) | ["ZTF20achzbbs"] |
| VizieR all tables 2as | NOT CHECKED (control failed, host A) | [] |
| ASAS-SN variables (II/366) 5as | CHECKED 0 (host A) |  |
| ATLAS variables (J/AJ/156/241) 5as | CHECKED 0 (host A) |  |
| Chen+2020 ZTF periodic (J/ApJS/249/18) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary via VizieR (I/358) 5as | CHECKED 0 (host A) |  |
| VSX via VizieR (B/vsx) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary (ESA) | CHECKED 0 (host A) |  |
| Gaia DR3 phot_variable_flag (ESA) | CHECKED 0 (host A) |  |
| Gaia DR4 phot_variable_flag (ESA) | CHECKED 1 (host A) | [{"source_id": 1843141341993171968, "phot_variable_flag": "VARIABLE"}] |
| arXiv API all-fields: Gaia id | CHECKED 0 (host A) |  |
| OpenAlex full text: Gaia id | CHECKED 0 (host A) |  |
| list johantgen2025_asassn.csv 5as | CHECKED 0 (host A) |  |
| list tzanidakis2025_partial.csv 5as | CHECKED 0 (host A) |  |
| Skydex findings (id, 60as cone) | CHECKED 0 (host B) |  |

## Gaia DR3 3108637650283074560

| Lookup | Status | Matches |
|---|---|---|
| VSX 5as | CHECKED 0 (host A) |  |
| SIMBAD 5as | CHECKED 1 (host A) | [{"main_id": "2MASS J07014078-0310439", "otype": "Y*?", "nbref": 1, "sep": 0.018433441867870968}] |
| SIMBAD refs 2as | CHECKED 1 (host A) | [{"main_id": "2MASS J07014078-0310439", "bibcode": "2016A&A...588A.104G", "title": "Molecular clouds and star formation toward the Galactic plane within 216.25deg <= l <= 218.75deg and -0.75deg <= b <= 1.25deg."}] |
| Gaia Science Alerts 5as | CHECKED 0 (host A) |  |
| TNS 5as | CHECKED 0 (host A) |  |
| ALeRCE 3as | CHECKED 1 (host A) | [["ZTF18acpbrom", 157, null, 58431.47888890002, 61380.50999999978]] |
| Fink 3as | CHECKED 1 (host A) | ["ZTF18acpbrom"] |
| VizieR all tables 2as | NOT CHECKED (query failed, host A) | "RuntimeError(\"ChunkedEncodingError(ProtocolError('Response ended prematurely'))\")" |
| ASAS-SN variables (II/366) 5as | CHECKED 0 (host A) |  |
| ATLAS variables (J/AJ/156/241) 5as | CHECKED 0 (host A) |  |
| Chen+2020 ZTF periodic (J/ApJS/249/18) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary via VizieR (I/358) 5as | CHECKED 0 (host A) |  |
| VSX via VizieR (B/vsx) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary (ESA) | CHECKED 0 (host A) |  |
| Gaia DR3 phot_variable_flag (ESA) | CHECKED 0 (host A) |  |
| Gaia DR4 phot_variable_flag (ESA) | CHECKED 1 (host A) | [{"source_id": 3108637650283074560, "phot_variable_flag": "VARIABLE"}] |
| arXiv API all-fields: Gaia id | CHECKED 0 (host A) |  |
| OpenAlex full text: Gaia id | CHECKED 0 (host A) |  |
| list johantgen2025_asassn.csv 5as | CHECKED 0 (host A) |  |
| list tzanidakis2025_partial.csv 5as | CHECKED 0 (host A) |  |
| Skydex findings (id, 60as cone) | CHECKED 0 (host B) |  |

## Gaia DR3 4280702545677588736

| Lookup | Status | Matches |
|---|---|---|
| VSX 5as | CHECKED 0 (host A) |  |
| SIMBAD 5as | CHECKED 1 (host A) | [{"main_id": "2MASS J18555059+0248021", "otype": "Y*?", "nbref": 2, "sep": 0.041226946670837365}] |
| SIMBAD refs 2as | CHECKED 2 (host A) | [{"main_id": "2MASS J18555059+0248021", "bibcode": "2021ApJS..254...33K", "title": "SPICY: the Spitzer/IRAC candidate YSO catalog for the inner Galactic midplane."}, {"main_id": "2MASS J18555059+0248021", "bibcode": "2008AJ....136.2413R", "title": "Intrinsi... |
| Gaia Science Alerts 5as | CHECKED 0 (host A) |  |
| TNS 5as | CHECKED 0 (host A) |  |
| ALeRCE 3as | CHECKED 1 (host A) | [["ZTF18acceara", 167, null, 58425.08968750015, 61200.3309491002]] |
| Fink 3as | CHECKED 2 (host A) | ["ZTF18acceara"] |
| VizieR all tables 2as | NOT CHECKED (query failed, host A) | "RuntimeError('server error page http://vizier.china-vo.org/viz-bin/asu-tsv')" |
| ASAS-SN variables (II/366) 5as | CHECKED 0 (host A) |  |
| ATLAS variables (J/AJ/156/241) 5as | CHECKED 0 (host A) |  |
| Chen+2020 ZTF periodic (J/ApJS/249/18) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary via VizieR (I/358) 5as | CHECKED 0 (host A) |  |
| VSX via VizieR (B/vsx) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary (ESA) | CHECKED 0 (host A) |  |
| Gaia DR3 phot_variable_flag (ESA) | CHECKED 0 (host A) |  |
| Gaia DR4 phot_variable_flag (ESA) | CHECKED 1 (host A) | [{"source_id": 4280702545677588736, "phot_variable_flag": "VARIABLE"}] |
| arXiv API all-fields: Gaia id | CHECKED 0 (host A) |  |
| OpenAlex full text: Gaia id | CHECKED 0 (host A) |  |
| list johantgen2025_asassn.csv 5as | CHECKED 0 (host A) |  |
| list tzanidakis2025_partial.csv 5as | CHECKED 0 (host A) |  |
| Skydex findings (id, 60as cone) | CHECKED 0 (host B) |  |

## Gaia DR3 4280744911231881216

| Lookup | Status | Matches |
|---|---|---|
| VSX 5as | CHECKED 0 (host A) |  |
| SIMBAD 5as | CHECKED 1 (host A) | [{"main_id": "2MASS J18551386+0249482", "otype": "Y*?", "nbref": 1, "sep": 0.16876539319866757}] |
| SIMBAD refs 2as | CHECKED 1 (host A) | [{"main_id": "2MASS J18551386+0249482", "bibcode": "2021ApJS..254...33K", "title": "SPICY: the Spitzer/IRAC candidate YSO catalog for the inner Galactic midplane."}] |
| Gaia Science Alerts 5as | CHECKED 0 (host A) |  |
| TNS 5as | CHECKED 0 (host A) |  |
| ALeRCE 3as | CHECKED 1 (host A) | [["ZTF18abqdbsu", 36, null, 58357.25003470015, 61271.283067100216]] |
| Fink 3as | CHECKED 1 (host A) | ["ZTF18abqdbsu"] |
| VizieR all tables 2as | NOT CHECKED (query failed, host A) | "RuntimeError(\"ChunkedEncodingError(ProtocolError('Response ended prematurely'))\")" |
| ASAS-SN variables (II/366) 5as | CHECKED 0 (host A) |  |
| ATLAS variables (J/AJ/156/241) 5as | CHECKED 1 (host A) | ["J283.8077+02.8300\t283.80774\t+02.83004\t  75.217171\t 17.592989\t17.470638\t 16.351851\t16.281494\t         \t          \t         \t519.4\t17.541\t16.314\t   4.006161\tdubious"] |
| Chen+2020 ZTF periodic (J/ApJS/249/18) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary via VizieR (I/358) 5as | CHECKED 0 (host A) |  |
| VSX via VizieR (B/vsx) 5as | CHECKED 0 (host A) |  |
| Gaia DR3 vari_summary (ESA) | CHECKED 0 (host A) |  |
| Gaia DR3 phot_variable_flag (ESA) | CHECKED 0 (host A) |  |
| Gaia DR4 phot_variable_flag (ESA) | CHECKED 1 (host A) | [{"source_id": 4280744911231881216, "phot_variable_flag": "VARIABLE"}] |
| arXiv API all-fields: Gaia id | CHECKED 0 (host A) |  |
| OpenAlex full text: Gaia id | CHECKED 0 (host A) |  |
| list johantgen2025_asassn.csv 5as | CHECKED 0 (host A) |  |
| list tzanidakis2025_partial.csv 5as | CHECKED 0 (host A) |  |
| Skydex findings (id, 60as cone) | CHECKED 0 (host B) |  |
