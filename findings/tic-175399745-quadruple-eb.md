---
id: tic-175399745-quadruple-eb
name: TIC 175399745 (Gaia DR4 6549311620110170880)
short_description: "Uncataloged 319 pc solar-type quadruple star hosting a 3.88-day detached eclipsing binary"
claim: "Blind 200-second TESS FFI search and Gaia DR4 epoch photometry identify an uncataloged 319 pc solar-type 2+1+1 hierarchical quadruple (TIC 175399745 / TYC 8006-634-1) whose 0.36-arcsecond inner Component B (Gaia DR4 6549311620110170880) hosts a detached P = 3.8838223 ± 0.0000022 d eclipsing binary verified over an 11-year baseline."
claim_type: new discovery
kind: eclipsing-binary
uat:
  - Eclipsing binary stars
  - Detached binary stars
  - Multiple stars
moving: false
discoverer: "Maddie D. Reese (@maddiedreese)"
discovered_date: "2026-12-18"
viewer: data-plot

images:
  cutout: findings/assets/tic-175399745-quadruple-eb/cutout.webp
  cutout_label: "DSS2 color (54″ × 54″, N up, E left; centered on Comp B)"
  fov_arcsec: 54
  survey: dss2
  blink_surveys:
    - dss2
    - unwise
  scale_label: '10" (~3,190 AU at 319 pc)'

coords:
  ra_deg: 349.567316
  dec_deg: -37.962275
  epoch_mjd: 60911.5

identifiers:
  - "TIC 175399745"
  - "Gaia DR4 6549311620110170880"
  - "Gaia DR4 6549311624405181824"
  - "Gaia DR4 6549311620111081472"
  - "TYC 8006-634-1"
  - "UCAC4 261-198823"
  - "1eRASS J231815.7-375745"

summary_rows:
  - label: period (11-yr joint)
    value: "3.8838223 d"
    dim: "±0.0000022 d"
  - label: T0 (primary)
    value: "3911.988085 BTJD"
    dim: "±0.000246 d (RMS 40.8 s)"
  - label: secondary phase
    value: "0.50071"
    dim: "±0.00017 (e cos ω = +0.0011)"
  - label: depths (Comp B)
    value: "42.1% / 14.3%"
    dim: "0.59 / 0.17 mag undiluted"
  - label: architecture
    value: "(Ba+Bb) + C + A"
    dim: "0.36″ (~115 AU) + 3.42″ (~1,090 AU)"
  - label: distance
    value: "318.4 pc"
    dim: "ϖ = 3.1406 ± 0.0080 mas"

viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 3.8838223 d, T0 = 3911.988085 BTJD)"
    y_label: "Δmag relative to out-of-eclipse (Comp B scale)"
    invert_y: true
    series:
      - label: "TESS S96+S106 (deblended ×2.74 to Comp B)"
        style: line
        color: "#38bdf8"
        points:
          - [-0.2421, 0.0058]
          - [-0.2263, 0.0043]
          - [-0.2104, 0.0038]
          - [-0.1946, 0.0034]
          - [-0.1787, 0.0035]
          - [-0.1629, 0.0026]
          - [-0.1471, 0.0015]
          - [-0.1313, 0.0016]
          - [-0.1154, 0.0008]
          - [-0.0996, 0.0004]
          - [-0.0838, 0.0002]
          - [-0.0679, -0.0005]
          - [-0.0587, -0.0006]
          - [-0.0563, -0.0009]
          - [-0.0537, -0.0005]
          - [-0.0512, -0.0015]
          - [-0.0488, -0.002]
          - [-0.0462, -0.0009]
          - [-0.0437, -0.0005]
          - [-0.0413, -0.0012]
          - [-0.0387, 0.0008]
          - [-0.0362, 0.0004]
          - [-0.0338, 0.0015]
          - [-0.0312, -0.0002]
          - [-0.0288, 0.0019]
          - [-0.0262, 0.0001]
          - [-0.0238, -0.001]
          - [-0.0213, 0.0015]
          - [-0.0187, 0.0222]
          - [-0.0163, 0.0743]
          - [-0.0138, 0.1471]
          - [-0.0112, 0.2326]
          - [-0.0088, 0.3368]
          - [-0.0063, 0.4461]
          - [-0.0037, 0.5379]
          - [-0.0013, 0.5833]
          - [0.0013, 0.5849]
          - [0.0037, 0.5488]
          - [0.0063, 0.4534]
          - [0.0088, 0.3349]
          - [0.0112, 0.2283]
          - [0.0138, 0.1454]
          - [0.0163, 0.0743]
          - [0.0187, 0.0244]
          - [0.0213, 0.0005]
          - [0.0238, -0.0016]
          - [0.0262, -0.0017]
          - [0.0288, -0.0032]
          - [0.0312, -0.0007]
          - [0.0338, -0.0018]
          - [0.0362, -0.0013]
          - [0.0387, -0.0032]
          - [0.0413, -0.0014]
          - [0.0437, -0.0014]
          - [0.0462, -0.0031]
          - [0.0488, -0.0045]
          - [0.0512, -0.0027]
          - [0.0537, -0.0017]
          - [0.0563, -0.0004]
          - [0.0587, -0.0017]
          - [0.0679, -0.0019]
          - [0.0838, -0.0022]
          - [0.0996, -0.0029]
          - [0.1154, -0.0035]
          - [0.1313, -0.0025]
          - [0.1471, -0.0034]
          - [0.1629, -0.0035]
          - [0.1787, -0.0033]
          - [0.1946, -0.0035]
          - [0.2104, -0.004]
          - [0.2263, -0.0033]
          - [0.2421, -0.0038]
          - [0.2579, -0.0039]
          - [0.2737, -0.0038]
          - [0.2896, -0.0034]
          - [0.3054, -0.0027]
          - [0.3212, -0.0031]
          - [0.3371, -0.0024]
          - [0.3529, -0.0026]
          - [0.3688, -0.0023]
          - [0.3846, -0.0024]
          - [0.4004, -0.0027]
          - [0.4163, -0.0019]
          - [0.4321, -0.0024]
          - [0.4412, -0.0008]
          - [0.4437, -0.001]
          - [0.4462, -0.003]
          - [0.4487, -0.0029]
          - [0.4512, -0.0017]
          - [0.4537, -0.0031]
          - [0.4562, -0.0007]
          - [0.4587, -0.0008]
          - [0.4612, -0.002]
          - [0.4637, -0.001]
          - [0.4662, -0.0017]
          - [0.4688, -0.0026]
          - [0.4713, -0.0025]
          - [0.4738, -0.0036]
          - [0.4763, 0.0005]
          - [0.4788, -0.0011]
          - [0.4813, 0.0029]
          - [0.4838, 0.0191]
          - [0.4863, 0.0447]
          - [0.4888, 0.069]
          - [0.4913, 0.101]
          - [0.4938, 0.1244]
          - [0.4963, 0.1521]
          - [0.4988, 0.162]
          - [0.5012, 0.1606]
          - [0.5038, 0.1586]
          - [0.5062, 0.1435]
          - [0.5088, 0.1149]
          - [0.5112, 0.0897]
          - [0.5138, 0.0584]
          - [0.5162, 0.034]
          - [0.5188, 0.012]
          - [0.5212, 0.0013]
          - [0.5238, -0.001]
          - [0.5262, 0.0003]
          - [0.5288, -0.0003]
          - [0.5312, 0.001]
          - [0.5337, 0.0014]
          - [0.5363, -0.0004]
          - [0.5387, 0.0012]
          - [0.5413, -0.0011]
          - [0.5437, 0.0006]
          - [0.5463, 0.0017]
          - [0.5487, 0.001]
          - [0.5513, 0.0009]
          - [0.5537, 0.0022]
          - [0.5563, 0.0001]
          - [0.5587, 0.0008]
          - [0.5679, 0.0009]
          - [0.5837, 0.0024]
          - [0.5996, 0.0026]
          - [0.6154, 0.0025]
          - [0.6312, 0.0048]
          - [0.6471, 0.0054]
          - [0.6629, 0.0064]
          - [0.6787, 0.0063]
          - [0.6946, 0.0061]
          - [0.7104, 0.0071]
          - [0.7262, 0.0064]
          - [0.7421, 0.0056]
      - label: "Gaia DR4 Comp B (6549311620110170880, 2015–2019)"
        style: scatter
        color: "#f97316"
        points:
          - [-0.2348, -0.0151]
          - [-0.2158, -0.0133]
          - [-0.213, -0.0178]
          - [-0.2059, 0.0023]
          - [-0.1939, -0.0159]
          - [-0.1896, 0.0181]
          - [-0.1704, -0.0104]
          - [-0.1605, 0.0018]
          - [-0.1514, -0.007]
          - [-0.1398, -0.0026]
          - [-0.1252, 0.0144]
          - [-0.1207, -0.0017]
          - [-0.1061, 0.0188]
          - [-0.1001, -0.0039]
          - [-0.0608, 0.0093]
          - [-0.0601, 0.0172]
          - [-0.0548, -0.0025]
          - [-0.0417, 0.0075]
          - [0.0036, 0.5671]
          - [0.0062, 0.4281]
          - [0.0227, 0.002]
          - [0.0252, -0.0195]
          - [0.0292, 0.0348]
          - [0.0312, 0.0015]
          - [0.0482, 0.0035]
          - [0.068, 0.0]
          - [0.0835, 0.0039]
          - [0.0871, -0.0015]
          - [0.1288, 0.0172]
          - [0.1325, -0.0003]
          - [0.1336, -0.0096]
          - [0.1479, -0.0051]
          - [0.1515, -0.0033]
          - [0.1684, -0.006]
          - [0.1933, -0.0044]
          - [0.1969, -0.0008]
          - [0.1992, 0.0012]
          - [0.2159, -0.0077]
          - [0.2494, 0.0071]
          - [0.2912, -0.0035]
          - [0.2953, -0.0117]
          - [0.3407, -0.0065]
          - [0.3572, -0.0083]
          - [0.3762, -0.0132]
          - [0.3798, -0.008]
          - [0.3859, -0.0]
          - [0.4049, 0.0009]
          - [0.4196, -0.0028]
          - [0.4251, -0.0121]
          - [0.4386, -0.0042]
          - [0.443, -0.0016]
          - [0.4442, -0.0103]
          - [0.4521, -0.0104]
          - [0.4883, 0.0544]
          - [0.5074, 0.0936]
          - [0.5527, 0.0074]
          - [0.6116, 0.0037]
          - [0.6149, 0.0149]
          - [0.6171, 0.0143]
          - [0.6241, 0.0052]
          - [0.6279, 0.0015]
          - [0.6307, 0.0052]
          - [0.6339, 0.0167]
          - [0.6346, 0.0019]
          - [0.6362, 0.0159]
          - [0.6469, 0.0093]
          - [0.6537, 0.0009]
          - [0.657, 0.0032]
          - [0.6816, 0.0195]
          - [0.7006, 0.0124]
          - [0.7008, -0.0098]
          - [0.7121, -0.0192]
          - [0.7121, -0.0203]
          - [0.7198, -0.0143]
          - [0.7297, 0.003]
          - [0.7312, -0.0156]
          - [0.746, 0.021]
      - label: "Gaia DR4 Comp A control (6549311620111081472, flat)"
        style: scatter
        color: "#94a3b8"
        points:
          - [-0.235, -0.0041]
          - [-0.2348, -0.0001]
          - [-0.225, 0.0004]
          - [-0.2158, -0.0026]
          - [-0.213, 0.001]
          - [-0.2059, -0.0003]
          - [-0.1939, 0.0015]
          - [-0.1896, -0.0108]
          - [-0.1706, 0.0009]
          - [-0.1704, 0.0024]
          - [-0.1605, 0.0001]
          - [-0.1514, -0.0095]
          - [-0.1398, 0.0009]
          - [-0.1252, -0.0067]
          - [-0.1207, 0.0006]
          - [-0.1061, -0.0188]
          - [-0.1001, -0.0001]
          - [-0.0608, 0.0008]
          - [-0.0601, -0.0002]
          - [-0.0548, 0.0013]
          - [-0.0417, -0.0282]
          - [0.0036, 0.0011]
          - [0.0062, 0.0021]
          - [0.0227, -0.0047]
          - [0.0252, 0.0028]
          - [0.0292, 0.0014]
          - [0.0312, -0.0002]
          - [0.0482, 0.0007]
          - [0.0502, 0.0003]
          - [0.068, 0.001]
          - [0.0835, 0.0029]
          - [0.0871, -0.0013]
          - [0.1288, 0.0003]
          - [0.1325, 0.0079]
          - [0.1336, -0.0149]
          - [0.1479, -0.0005]
          - [0.1515, -0.0108]
          - [0.1684, 0.0008]
          - [0.1933, 0.0003]
          - [0.1969, -0.001]
          - [0.1992, -0.0007]
          - [0.2159, -0.0051]
          - [0.2304, -0.0009]
          - [0.2494, -0.0024]
          - [0.2884, 0.0004]
          - [0.2912, 0.0019]
          - [0.2953, -0.0013]
          - [0.3077, -0.0002]
          - [0.3267, -0.0024]
          - [0.3406, 0.0006]
          - [0.3572, 0.0005]
          - [0.3762, -0.0001]
          - [0.3798, -0.0016]
          - [0.3859, 0.0044]
          - [0.4049, 0.001]
          - [0.4196, -0.0039]
          - [0.4251, -0.0003]
          - [0.4386, -0.0094]
          - [0.443, -0.0001]
          - [0.4442, -0.0045]
          - [0.4521, -0.0005]
          - [0.4883, 0.0023]
          - [0.4891, 0.0035]
          - [0.5344, -0.0003]
          - [0.5535, 0.0045]
          - [0.5718, -0.0068]
          - [0.5988, 0.0004]
          - [0.6025, -0.0006]
          - [0.6116, 0.0008]
          - [0.6149, -0.0003]
          - [0.6171, 0.0018]
          - [0.6215, 0.0]
          - [0.6241, 0.0025]
          - [0.6279, 0.0009]
          - [0.6307, -0.0049]
          - [0.6339, -0.0022]
          - [0.6347, 0.0014]
          - [0.6362, 0.0017]
          - [0.6432, 0.0058]
          - [0.6469, 0.0136]
          - [0.6537, 0.0001]
          - [0.657, -0.0008]
          - [0.6816, -0.0005]
          - [0.7006, -0.0222]
          - [0.7008, 0.0019]
          - [0.7121, -0.0]
          - [0.7198, 0.0031]
          - [0.7297, -0.0033]
          - [0.7312, 0.0004]
          - [0.746, -0.0103]

reproduce:
  command: "python3 findings/code/tic-175399745-quadruple-eb/analyze_tic175399745.py"
  files:
    - path: findings/code/tic-175399745-quadruple-eb/analyze_tic175399745.py
      label: Ephemeris fit, deblending, and Gaia DR4 host-localization script (Python stdlib)
    - path: findings/code/tic-175399745-quadruple-eb/tess_eclipses_s96_s106.csv
      label: Measured TESS S96 and S106 primary and secondary eclipse mid-times and depths
    - path: findings/code/tic-175399745-quadruple-eb/tess_phase_binned.csv
      label: Phase-binned 200-s TESS light curve (blended and Comp B deblended)
    - path: findings/code/tic-175399745-quadruple-eb/gaia_dr4_components_epochs.csv
      label: Raw Gaia DR4 VOParquet EpochPhotometry for Components A, B, and C
  data_inputs: "MAST TESSCut 200-s FFI cutouts (Sectors 96, 106 at RA 349.56720, Dec -37.96232) and ESA Gaia DR4 bulk VOParquet EpochPhotometry (EpochPhotometry_B11_001_017.parquet)."

credit:
  observed_by: "NASA TESS Mission (MAST/TESSCut) and ESA Gaia Mission (DR4)"
  measured_by: "Maddie D. Reese (@maddiedreese)"
  found_by: "Maddie D. Reese (@maddiedreese)"

data:
  survey: "TESS 200-s FFI + Gaia DR4"
  release: "TESS Sectors 96 & 106 (2025–2026) and Gaia DR4 (2026)"
  usage_rules: "Public NASA/MAST and ESA Gaia archive data; DSS2 optical cutout via CDS HiPS2FITS."

known_check:
  date: "2026-12-18"
  sources:
    - "SIMBAD (CfA & CDS TAP; TYC 8006-634-1 listed as visual double ** with 0 references; UCAC4 261-198823/198824 as PM*)"
    - "AAVSO VSX (B/vsx/vsx, 20 arcsec)"
    - "Prsa+22 TESS Eclipsing Binary Catalog (J/ApJS/258/16)"
    - "ASAS-SN Variable Stars (II/366/catalog) & ATLAS (J/AJ/156/241)"
    - "Gaia DR4 vari_eclipsing_binary & Gaia DR3 vari_summary"
    - "NASA Exoplanet Archive (TOI & confirmed planets)"
    - "OpenAlex, arXiv, Skydex llms.txt, and GitHub Code Search"
  result: "0 eclipsing-binary, variable-star, TOI, arXiv, OpenAlex, Skydex, or GitHub hits across all three co-moving Gaia DR4 IDs and TIC 175399745. SIMBAD lists TYC 8006-634-1 only as a visual double (**) with zero literature references; Gaia DR4 flags Comp B only generically as vari_short_timescale (class S) and not in vari_eclipsing_binary."

reported_to: "not yet"
---

## Plain-language summary
We discovered an uncataloged eclipsing pair of stars hidden inside a four-star solar-type system 1,040 light-years away, where two inner stars eclipse each other every 3.88 days while orbited by two co-moving companion stars. By combining recent NASA TESS 200-second movies with 2015–2019 ESA Gaia brightness snapshots, we pinpointed exactly which star in the tight 0.36-arcsecond inner pair is eclipsing and locked the orbit across 11 years.

## Introduction
Bright, solar-type hierarchical quadruple stars containing a detached eclipsing binary (`2+1+1` architecture) are rare dynamical benchmarks for multiple-star formation and secular Kozai-Lidov evolution. During a blind 200-second TESS full-frame image scan, `TIC 175399745` (`TYC 8006-634-1`, cataloged only as a visual double with zero literature references) showed deep, repeating eclipses absent from VSX, the Prša et al. TESS EB catalog, and `gaiadr4.vari_eclipsing_binary`.

## Methods
We extracted per-frame 2D sky-subtracted 200-second light curves from TESSCut Sectors 96 and 106 (18,450 cadences, 354-day baseline) and computed 60-arcsecond TESS Point Response Function (PRF) flux fractions for all six nearby Gaia DR4 stars. To break TESS's 21-arcsecond pixel ambiguity across the co-moving triple, we pulled raw 5.5-year Gaia DR4 VOParquet `EpochPhotometry` for all three resolved components (`A`, `B`, and `C`) and matched their transit times and magnitudes directly against the deblended TESS eclipse profile.

## Results
TESS records 10 primary eclipses (blended depth 15.39%, FWHM 1.93 hr) and 9 secondary eclipses (5.23%, FWHM 2.10 hr) at phase `0.50071 ± 0.00017` (`e cos ω = +0.0011`); fitting the 9 complete primary eclipses gives `P_TESS = 3.8838205 ± 0.0000043 d` (`T0 = 3911.988085 ± 0.000246 BTJD`, RMS 40.8 s). Gaia DR4 resolves the host unambiguously onto 0.36-arcsecond inner Component B (`6549311620110170880`, G = 12.02, PRF flux fraction 36.53%), whose two non-swap primary dimmings (`+0.567` and `+0.428 mag`, simultaneous with flat Component C readings at `Δt = 0.0 s`) and two secondary dimmings (`+0.054` and `+0.094 mag`) match the deblended TESS profile (42.1% / 0.594 mag primary, 14.3% / 0.168 mag secondary) to 0.02–0.04 mag across 11 years, refining `P_joint = 3.8838223 ± 0.0000022 d` (chance 4-transit alignment `p = 8.1e-7`).

| Component | Gaia DR4 source ID | Sep (″) | G (mag) | Parallax (mas) | Gaia DR4 epochs & role |
|---|---|---|---|---|---|
| A (outer) | `6549311620111081472` | 3.42 | 11.871 | 3.018 ± 0.043 | N=90, σ=0.0057 mag, 0 dimmings (flat control) |
| **B (EB host)** | **`6549311620110170880`** | **0.00** | **12.023** | **3.141 ± 0.008** | **N=80; 2 primary + 2 secondary eclipses match TESS** |
| C (inner visual) | `6549311624405181824` | 0.36 | 12.601 | 3.137 ± 0.009 | N=51, 0 dimmings; 6 bright B+C scan-angle blends |

## Discussion
Two data points were transparently excluded from the ephemeris fit: the sector-end truncated TESS Sector 106 eclipse `E = 90` (`BTJD 4261.522`) and one off-eclipse Gaia DR4 Component B point (`BTJD 1040.109`, G = 12.608, phase −0.447, matching Component C's baseline magnitude 1.8 hr after a blended B+C transit with Component C absent), which is a 1D scan-angle window swap across the 0.36-arcsecond pair. Both omitted points remain flagged in the attached CSV files, and note that Component A (`RUWE = 3.44`) could itself harbor a sub-arcsecond companion making the system quintuple. Double-lined radial-velocity spectroscopy of Component B (and speckle/AO imaging of B+C and A) will measure dynamical masses and test for eclipse-timing variations driven by Component C.
