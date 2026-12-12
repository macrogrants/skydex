---
id: gct-archive-407-tnos
name: "GCT survey (lead: GCT0136)"
batch_count: 426
short_description: "426 distant Solar System objects found by one amateur in public telescope archives"
claim: "426 trans-Neptunian objects and Centaurs, each with an orbit from at least two oppositions, found in public archival images (mainly DECam, plus CFHT MegaCam and Subaru HSC) and not identified with any known object at registration; 198 have been submitted to the MPC and 2 are now designated (2026 WM7, 2026 XB1)."
claim_type: new discovery
status: candidate
kind: trans-neptunian-object-candidates
moving: true
discoverer: "Gioele Cerati (@gioelecerati)"
discovered_date: "2026-10-30"
viewer: solar-orbit
identifiers:
  - "GCT/GCP internal survey numbers (full list in catalog.csv)"
  - "arXiv:2611.14330"
summary_rows:
  - label: objects
    value: "426 with orbits from ≥ 2 oppositions"
    dim: "median arc 4.3 yr · 3–76 nights each"
  - label: classes
    value: "129 hot classical · 70 scattered disk · 57 plutinos · 43 cold classical"
    dim: "34 scattering · 27 detached · 25 other resonant · 11 Centaurs · 7 extreme TNOs · 6 Neptune Trojans · 2 retrograde"
  - label: lead object
    value: "GCT0136: retrograde, i 110°, a ≈ 208 AU (barycentric), q 22.8 AU"
    dim: "Find_Orb, 38 positions 2015–2023, rms 0.10″"
  - label: MPC
    value: "200 of 426 submitted (Oct–Dec 2026)"
    dim: "2 designated: 2026 WM7, 2026 XB1 · others pending"
  - label: overlap
    value: "13 also posted here by others"
    dim: "listed in catalog.csv, column also_reported_by"
viewer_data:
  export_pill: "426 TNOs and Centaurs · archival DECam, CFHT, HSC · lead GCT0136 retrograde"
  orbits_file: findings/code/gct-archive-407-tnos/catalog.csv
  el:
    a: 214.669879
    e: 0.8938037
    i: 110.38132
    node: 198.54692
    peri: 51.71898
    M0: 358.98376039
    n: 0.00031336
    epoch: 2460103.5
  obs_jd:
  - 2457131.667968
  - 2457133.680816
  - 2457134.666703
  - 2457134.669938
  - 2458578.628477
  - 2458584.762044
  - 2458584.779547
  - 2459291.772905
  - 2459299.729025
  - 2459299.73161
  - 2460019.819043
  - 2460019.820078
  - 2460022.80846
  - 2460022.809677
  - 2460025.822703
  - 2460031.800831
  - 2460034.828973
  - 2460037.754095
  - 2460037.75531
  - 2460043.776748
  - 2460046.767053
  - 2460061.734925
  - 2460061.735977
  - 2460062.67046
  - 2460062.671674
  - 2460064.752985
  - 2460064.754398
  - 2460076.703697
  - 2460079.687351
  - 2460082.666626
  - 2460082.667661
  - 2460085.674254
  - 2460085.675469
  - 2460089.676494
  - 2460089.677515
  - 2460100.648067
  - 2460100.649468
  - 2460103.616512
images:
  cutouts:
  - src: findings/assets/gct-archive-407-tnos/2019-04-05_VR.webp
    label: "GCT0136 · DECam VR · 2019-04-05 · 380 s · S/N 26.7"
    crosshair: [0.5, 0.5]
  - src: findings/assets/gct-archive-407-tnos/2023-03-22_r.webp
    label: "GCT0136 · DECam r · 2023-03-22 · 70 s · S/N 10.2"
    crosshair: [0.5, 0.5]
  - src: findings/assets/gct-archive-407-tnos/2023-04-27_r.webp
    label: "GCT0136 · DECam r · 2023-04-27 · 70 s · S/N 14.1"
    crosshair: [0.5, 0.5]
  - src: findings/assets/gct-archive-407-tnos/2023-05-25_r.webp
    label: "GCT0136 · DECam r · 2023-05-25 · 70 s · S/N 10.3"
    crosshair: [0.5, 0.5]
reproduce:
  command: null
  files:
    - path: findings/code/gct-archive-407-tnos/catalog.csv
      label: "Catalog of the 426 objects: class, a, e, i, q, Q, node, argument of perihelion, H, arc, nights, MPC status, overlaps"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part2_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T20:12:25.155_0000COa5: 5 objects (GCT0049, GCT0052, GCT0053, GCT0118, GCT0208)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part1_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T20:17:26.683_0000COa6: 10 objects (GCT0098, GCT0113, GCT0174, GCT0177, GCT0185, GCT0199, GCT0238, GCT0314, GCT0373, GCT0416)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part3_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T20:30:27.399_0000COa8: 4 objects (GCT0059, GCT0156, GCT0200, GCT0219) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part4_part2_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T20:43:43.068_0000COaF: 18 objects (GCT0138, GCT0148, GCT0159, GCT0160, GCT0161, GCT0162, GCT0163, GCT0164, GCT0172, GCT0191, GCT0203, GCT0205, GCT0210, GCT0213, GCT0225, GCT0232, GCT0389, GCT0419) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part5_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T20:57:36.738_0000COaI: 5 objects (2026 XB1, GCT0110, GCT0220, GCT0338, GCT0367) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part6_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T21:03:47.566_0000COaO: 6 objects (GCT0154, GCT0217, GCT0231, GCT0369, GCT0396, GCT0418) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part4_resend_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T23:06:10.616_0000CObS: 19 objects (GCT0048, GCT0050, GCT0051, GCT0054, GCT0056, GCT0057, GCT0101, GCT0107, GCT0109, GCT0111, GCT0112, GCT0114, GCT0116, GCT0119, GCT0126, GCT0128, GCT0129, GCT0130, GCT0137) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part4_resend_part2_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T23:06:12.432_0000CObT: 13 objects (GCT0048, GCT0101, GCT0107, GCT0109, GCT0111, GCT0112, GCT0114, GCT0116, GCT0126, GCT0128, GCT0129, GCT0130, GCT0137) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part7_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-10T22:14:16.006_0000CObD: 7 objects (GCT0117, GCT0134, GCT0176, GCT0196, GCT0280, GCT0309, GCT0382) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part8_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T01:39:30.935_0000CObh: 8 objects (GCT0066, GCT0070, GCT0078, GCT0248, GCT0304, GCT0337, GCT0381, GCT0461) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_extras_x1_W84_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T01:44:55.475_0000CObj: 10 objects (GCT0003, GCT0004, GCT0009, GCT0010, GCT0025, GCT0104, GCT0110, GCT0136, GCT0138, GCT0160) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_extras_c568_1_568_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T01:44:56.906_0000CObk: 1 objects (GCT0389)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_extras_t09_1_T09_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T01:56:42.645_0000CObo: 2 objects (GCT0389, GCT0396)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_extras_c568_2_568_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T02:30:01.951_0000COc2: 1 objects (GCT0078)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_extras_x2_W84_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T02:44:17.634_0000COcA: 10 objects (GCT0009, GCT0011, GCT0017, GCT0025, GCT0049, GCT0280, GCT0286, GCT0367, GCT0373, GCT0419)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part11_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T06:47:36.448_0000COdX: 13 objects (GCT0063, GCT0068, GCT0072, GCT0079, GCT0094, GCT0239, GCT0282, GCT0339, GCT0346, GCT0362, GCT0441, GCT0489, GCT0490) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part9_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T06:54:28.168_0000COdb: 10 objects (GCT0047, GCT0273, GCT0274, GCT0310, GCT0321, GCT0354, GCT0388, GCT0393, GCT0414, GCT0437)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part10_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T06:54:30.885_0000COdc: 10 objects (GCT0449, GCT0453, GCT0455, GCT0457, GCT0458, GCT0478, GCT0479, GCT0483, GCT0485, GCT0486)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part12_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T06:54:34.038_0000COdd: 9 objects (GCT0448, GCT0450, GCT0452, GCT0454, GCT0471, GCT0476, GCT0477, GCT0484, GCT0487)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part13_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T06:54:37.087_0000COde: 2 objects (GCT0472, GCT0473)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part14_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T06:54:39.982_0000COdg: 2 objects (GCT0474, GCT0475)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_wave2_part15_part1_catalog_objects.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T07:17:10.243_0000COdr: 1 objects (GCT0480) (rows of objects in this catalog only)"
    - path: findings/code/gct-archive-407-tnos/mpc_all_20261210_extras_x3_W84_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T07:17:15.858_0000COdt: 4 objects (GCT0051, GCT0059, GCT0087, GCT0110)"
    - path: findings/code/gct-archive-407-tnos/GCT0296_W84.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-11T12:40:57.339_0000COgI: 1 objects (GCT0296)"
    - path: findings/code/gct-archive-407-tnos/GCT0495.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:21:54.500_0000COlc: 1 objects (GCT0495)"
    - path: findings/code/gct-archive-407-tnos/GCT0496.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:21:55.935_0000COld: 1 objects (GCT0496)"
    - path: findings/code/gct-archive-407-tnos/GCT0497.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:21:57.156_0000COle: 1 objects (GCT0497)"
    - path: findings/code/gct-archive-407-tnos/GCT0498.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:21:58.406_0000COlf: 1 objects (GCT0498)"
    - path: findings/code/gct-archive-407-tnos/GCT0499.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:21:59.656_0000COlg: 1 objects (GCT0499)"
    - path: findings/code/gct-archive-407-tnos/GCT0500.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:00.907_0000COlh: 1 objects (GCT0500)"
    - path: findings/code/gct-archive-407-tnos/GCT0501.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:02.109_0000COli: 1 objects (GCT0501)"
    - path: findings/code/gct-archive-407-tnos/GCT0502.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:03.352_0000COlj: 1 objects (GCT0502)"
    - path: findings/code/gct-archive-407-tnos/GCT0503.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:04.603_0000COlk: 1 objects (GCT0503)"
    - path: findings/code/gct-archive-407-tnos/GCT0504.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:05.825_0000COll: 1 objects (GCT0504)"
    - path: findings/code/gct-archive-407-tnos/GCT0505.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:07.050_0000COlm: 1 objects (GCT0505)"
    - path: findings/code/gct-archive-407-tnos/GCT0506.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:08.296_0000COln: 1 objects (GCT0506)"
    - path: findings/code/gct-archive-407-tnos/GCT0507.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:09.574_0000COlo: 1 objects (GCT0507)"
    - path: findings/code/gct-archive-407-tnos/GCT0508.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:10.795_0000COlp: 1 objects (GCT0508)"
    - path: findings/code/gct-archive-407-tnos/GCT0509.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:12.011_0000COlq: 1 objects (GCT0509)"
    - path: findings/code/gct-archive-407-tnos/GCT0510.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:13.271_0000COlr: 1 objects (GCT0510)"
    - path: findings/code/gct-archive-407-tnos/GCT0511.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T00:22:14.500_0000COls: 1 objects (GCT0511)"
    - path: findings/code/gct-archive-407-tnos/mpc_gct0512_20261212_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T10:20:33.836_0000COpg: 1 objects (GCT0512) (rows sent inside a merged file with other objects; this is its block, byte-identical)"
    - path: findings/code/gct-archive-407-tnos/mpc_cfhtv_031_20261212_part1.psv
      label: "ADES (PSV) as sent to the MPC, submission 2026-12-12T13:49:37.196_0000COrH: 1 objects (GCT0513)"
  repo: "https://github.com/gioelecerati/OrbitSift/tree/v0.1.0"
  data_inputs: "NOIRLab Astro Data Archive (DECam images, NSC DR2), CADC (CFHT MegaCam), SMOKA and HSC-SSP PDR (Subaru HSC); Rubin public alerts for a few arc extensions"
credit:
  observed_by: "Archival public programs: DECam/Blanco (W84, 372 objects), CFHT MegaCam (568, 86), Subaru HSC (T09, 35)"
  measured_by: "Gioele Cerati"
  found_by: "Gioele Cerati (@gioelecerati)"
data:
  survey: "DECam archival images 2013–2026, NOIRLab Source Catalog DR2, CFHT MegaCam and Subaru HSC archives"
  release: "Public archive data as of Oct–Dec 2026"
  usage_rules: "Public archival data; credit to the original programs, NOIRLab, CADC and NAOJ"
known_check:
  date: "2026-12-10"
  sources: ["MPCORB.DAT and Distant.txt (MPC), MPC comet list, checked per object at registration (Oct–Dec 2026) with orbit fits counted", "Skydex findings (orbit and same-exposure position match, 2026-12-10)"]
  result: "No identification with known numbered or designated objects at registration. 13 objects match candidates later or independently posted on Skydex by others (see catalog.csv)."
reported_to: "MPC: 200 of 426 submitted (2 designated: 2026 WM7, 2026 XB1; the rest pending). The other 226: not yet."
---

## Evidence
All objects come from my own linking of moving sources in public archival data, mostly DECam: the NOIRLab Source Catalog DR2 for 2013–2019 and my own catalogs of DECam images for 2020–2026, with CFHT MegaCam and Subaru HSC archives for other fields and for precoveries. Every link was refitted with Find_Orb (DE440) and kept only with a bound orbit at sub-arcsecond residuals (typically 0.05–0.15″).

Since mid-November 2026, every new candidate and every unusual orbit was also checked on the images: a sum of the exposures along the predicted track, compared with off-track control sums, and a check that the source is absent from the same position on other nights. In the main DECam 2020–2026 run, control runs on shifted data gave 0 false links in 26,514 trials for the link classes that were kept.

The method and the first part of the sample are described in arXiv:2611.14330. The linking code is public (OrbitSift).

## Measured
For each object, catalog.csv lists the orbital elements (a, e, i, longitude of node, argument of perihelion), H_V, the date range of the observations, the number of nights and positions, and the MPC submission status. The full 3D orbit is shown here only for the lead object, GCT0136 (heliocentric osculating elements from Find_Orb; the catalog gives barycentric elements).

## Inferred
Dynamical classes come from the osculating orbits, plus short integrations for the resonant and detached objects. They are marked "(provisional)" where the integration or the orbit is not yet decisive. Diameters assume an albedo between 0.05 and 0.15.

## Confidence
The orbits are well determined (≥ 2 oppositions). The identification check is a judgment based on counted orbit fits against the MPC catalogs. Some objects may have been designated by others after my check.

Eight objects of this catalog were found independently by others, who reported them to the MPC first or on the same day; they should be credited to them:
- Paul Barbaste ([decam-archive-tnos-mpc-2026-11-15](https://skydex.org/decam-archive-tnos-mpc-2026-11-15) and later findings): GCT0438 = PBT08 (MPC 2026-11-07), GCT0124 = PBFP08, GCT0261 = PBFE61, GCT0308 = PBFE27 (MPC 2026-11-15), GCT0253 = PBQ3P13, GCT0254 = PBQ3P08 (MPC 2026-11-17).
- Nassim Louissi: GCT0463 = VRG52A (MPC 2026-12-10).
- Marce Coll: GCT0280 = MC-KBO01, linked from isolated tracklets and sent to the MPC on 2026-12-10, the same day as my positions.
Each match was checked position by position (same-night rows within 5″). My later report of GCT0124 added its 2020–2024 DECam positions.

## Left out
- Mean anomalies, epochs and the measured positions are not published here, except for the lead object and for the objects whose positions have been sent to the MPC (ADES files attached, exactly as sent). The other objects keep their astrometry until it is submitted.
- Objects with a single opposition or an undetermined orbit (38) are not included.
- Objects that turned out to be earlier sightings of objects designated by others (precoveries) are not included: they are not discoveries.

## Open questions
- Follow-up astrometry to confirm the extreme and retrograde orbits.
- Long-term integrations to confirm the resonant classes.

## Reproduce
OrbitSift v0.1.0 (https://github.com/gioelecerati/OrbitSift, Zenodo record 24568670). Input data come from the public NOIRLab archive.

AI disclosure: the search, the fits and the checks were run with AI agents (Claude and Gemini) under my direction. Every object was checked against the images and the MPC catalogs before registration.

## Corrections
- 2026-12-10: first posting.
- 2026-12-10: added the ADES files sent to the MPC on 2026-12-10 (submissions 2026-12-10T20:12:25.155_0000COa5; 5 objects). MPC count updated to 56 of 407.
- 2026-12-10: added DECam cutouts of the lead object GCT0136 (2019 and 2023, single exposures, object at the centre; each frame checked against an earlier exposure of the same spot without the object).
- 2026-12-10: added the ADES files sent to the MPC on 2026-12-10 (submissions 2026-12-10T20:17:26.683_0000COa6; 10 objects). MPC count updated to 66 of 407.
- 2026-12-10: added the ADES files sent to the MPC on 2026-12-10 (submissions 2026-12-10T20:30:27.399_0000COa8; 4 objects). MPC count updated to 70 of 407.
- 2026-12-10: added the ADES files sent to the MPC on 2026-12-10 (submissions 2026-12-10T20:43:36.041_0000COaE, 2026-12-10T20:43:43.068_0000COaF; 37 objects). MPC count updated to 107 of 407.
- 2026-12-10: added the ADES files sent to the MPC on 2026-12-10 (submissions 2026-12-10T20:57:36.738_0000COaI; 5 objects). MPC count updated to 112 of 407.
- 2026-12-10: added the ADES files sent to the MPC on 2026-12-10 (submissions 2026-12-10T21:03:47.566_0000COaO; 6 objects). MPC count updated to 118 of 407.
- 2026-12-11: added the ADES files sent to the MPC on 2026-12-10/11 (submissions 2026-12-10T23:06:10.616_0000CObS, 2026-12-10T23:06:12.432_0000CObT, 2026-12-10T22:14:16.006_0000CObD, 2026-12-11T01:39:30.935_0000CObh, 2026-12-11T01:44:55.475_0000CObj, 2026-12-11T01:44:56.906_0000CObk, 2026-12-11T01:56:42.645_0000CObo, 2026-12-11T02:30:01.951_0000COc2, 2026-12-11T02:44:17.634_0000COcA, 2026-12-11T06:47:36.448_0000COdX, 2026-12-11T06:54:28.168_0000COdb, 2026-12-11T06:54:30.885_0000COdc, 2026-12-11T06:54:34.038_0000COdd, 2026-12-11T06:54:37.087_0000COde, 2026-12-11T06:54:39.982_0000COdg, 2026-12-11T07:17:10.243_0000COdr, 2026-12-11T07:17:15.858_0000COdt; 122 objects). MPC count updated to 180 of 407.
- 2026-12-11: removed the ADES file of submission 2026-12-10T20:43:36.041_0000COaE, which the MPC rejected (more than 99 observation blocks); its rows were resent as 2026-12-10T23:06:10.616_0000CObS and 2026-12-10T23:06:12.432_0000CObT (attached), with 3 rows that matched other observers' unidentified tracklets left out.
- 2026-12-11: credited the eight objects found independently by P. Barbaste, N. Louissi and M. Coll (section Confidence).
- 2026-12-12: +17 objects GCT0495–GCT0511 (archival CFHT MegaCam 2004–2016, ≥ 2 oppositions each), total 424. Added the ADES files of 18 accepted MPC submissions (GCT0296: 2026-12-11T12:40:57.339_0000COgI; GCT0495–GCT0511: 2026-12-12T00:21:54.500_0000COlc to 2026-12-12T00:22:14.500_0000COls). GCT0296 row updated (arc 2013–2023, 21 nights, class resonant 9:4). MPC count updated to 198 of 424.
- 2026-12-12: H_V and diameters recomputed for all objects with one convention: H_V is now the Find_Orb value (orbit from the object's own positions, H-G phase law with G = 0.15, Find_Orb's band-to-V shifts) instead of the median r magnitude + 0.25 at the discovery distance (new values lower by 0.3 mag on median). CFHT MegaCam gri magnitudes are calibrated on Pan-STARRS r and are now treated as r (as w they came out 0.3-0.4 mag too bright). GCT0495-GCT0511 now have H_V and diameters. Same day: our DECam magnitudes measured on the images had been calibrated on Gaia G for every filter and labelled with the exposure's filter (g about 0.8 mag too bright, i and z about 0.5 too faint); they are now recalibrated in the band of each exposure (Gaia G/BP/RP colour terms, the same stars) and H_V and diameters are recomputed from them.
- 2026-12-12: +2 objects GCT0512 and GCT0513 (archival CFHT MegaCam 2010–2013, 2 oppositions each; H_V from the CFHT catalogue magnitudes of the same exposures), total 426. Added the ADES files of their accepted MPC submissions (GCT0512: 2026-12-12T10:20:33.836_0000COpg; GCT0513: 2026-12-12T13:49:37.196_0000COrH). MPC count updated to 200 of 426.
