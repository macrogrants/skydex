---
id: tic-175399745-quadruple-eb
name: TIC 175399745 (Gaia DR4 6549311620110170880)
short_description: "319 pc solar-type 2+1+2 quintuple with a 3.88 d eclipsing binary and a 277 d spectroscopic binary"
claim: "Blind 200-second TESS FFI photometry and Gaia DR4 epoch photometry and RVS spectroscopy identify an uncataloged 319 pc solar-type 2+1+2 hierarchical quintuple (TIC 175399745 / TYC 8006-634-1): 0.36-arcsecond Component B (Gaia DR4 6549311620110170880) hosts a detached P = 3.8838223 ± 0.0000022 d eclipsing binary with phase-aligned 121.7 km/s Gaia RVS velocity swings, and 3.42-arcsecond Component A (Gaia DR4 6549311620111081472) hosts an unreported P = 277.2 d SB1 companion (K = 10.55 km/s, FAP = 2.9e-11)."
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
  - label: Comp B EB period
    value: "3.8838223 d"
    dim: "±0.0000022 d (11-yr joint)"
  - label: Comp B RVS swing
    value: "121.7 km/s"
    dim: "N=21, perm p=0.0066, vbroad→135 km/s"
  - label: Comp A SB1 period
    value: "277.2 d"
    dim: "K=10.55 km/s, γ=−24.7 km/s (N=30, FAP 2.9e-11)"
  - label: depths (Comp B)
    value: "42.1% / 14.3%"
    dim: "0.59 / 0.17 mag undiluted (φ_sec=0.5007)"
  - label: architecture
    value: "(Ba+Bb) + C + (Aa+Ab)"
    dim: "2+1+2 quintuple · 0.36″ (~115 AU) + 3.42″ (~1,090 AU)"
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
      label: Photometric ephemeris, deblending, and Gaia DR4 RVS orbital analysis script (Python stdlib)
    - path: findings/code/tic-175399745-quadruple-eb/tess_eclipses_s96_s106.csv
      label: Measured TESS S96 and S106 primary and secondary eclipse mid-times and depths
    - path: findings/code/tic-175399745-quadruple-eb/tess_phase_binned.csv
      label: Phase-binned 200-s TESS light curve (blended and Comp B deblended)
    - path: findings/code/tic-175399745-quadruple-eb/gaia_dr4_components_epochs.csv
      label: Raw Gaia DR4 VOParquet EpochPhotometry for Components A, B, and C
    - path: findings/code/tic-175399745-quadruple-eb/gaia_dr4_rvs_epochs.csv
      label: Valid Gaia DR4 RvsEpochParametersSingle radial velocities and vbroad for Components A, B, and C
  data_inputs: "MAST TESSCut 200-s FFI cutouts (Sectors 96, 106 at RA 349.56720, Dec -37.96232) and ESA Gaia DR4 bulk VOParquet EpochPhotometry, RvsEpochParametersSingle, and RvsMeanSpectrum (region B11)."

credit:
  observed_by: "NASA TESS Mission (MAST/TESSCut) and ESA Gaia Mission (DR4)"
  measured_by: "Maddie D. Reese (@maddiedreese)"
  found_by: "Maddie D. Reese (@maddiedreese)"

data:
  survey: "TESS 200-s FFI + Gaia DR4 (Photometry & RVS)"
  release: "TESS Sectors 96 & 106 (2025–2026) and Gaia DR4 (2026)"
  usage_rules: "Public NASA/MAST and ESA Gaia archive data; DSS2 optical cutout via CDS HiPS2FITS."

known_check:
  date: "2026-12-20"
  sources:
    - "SIMBAD (CfA & CDS TAP; TYC 8006-634-1 listed only as visual double ** with 0 references)"
    - "AAVSO VSX (B/vsx/vsx, 20 arcsec), Prsa+22 TESS EBs, ASAS-SN, ATLAS"
    - "Gaia DR4 vari_eclipsing_binary, nss_two_body_orbit, rvs_two_body_orbit, and Gaia DR3 vari_summary"
    - "ESO Phase-3 + raw TAP, ExoFOP-TESS, Gemini Archive, SDSS DR18, NOIRLab SPARCL, MAST spectroscopy (all 0 ground/space spectra outside Gaia DR4 RVS)"
    - "OpenAlex, arXiv, Skydex llms.txt, and GitHub Code Search"
  result: "0 prior eclipsing-binary, spectroscopic-orbit, variable-star, ground-spectrum, literature, Skydex, or GitHub hits across all three Gaia DR4 IDs and TIC 175399745. Gaia DR4 flags Comp B only generically as vari_short_timescale (class S) and omits both the 3.88 d Comp B orbit and the 277.2 d Comp A SB1 orbit from all NSS/RVS two-body tables."

reported_to: "not yet"
---

## Plain-language summary
We identified an uncataloged five-star (`2+1+2`) solar-type system 1,040 light-years away by combining NASA TESS 200-second movies with ESA Gaia DR4 brightness snapshots and archival RVS spectra. One inner pair eclipses every 3.88 days with strong Doppler velocity swings, a third star orbits closely nearby, and the wider outer companion turns out to be a second binary with a 277-day spectroscopic orbit.

## Introduction
Bright, solar-type hierarchical quintuples with two measured internal orbits—especially those containing a detached eclipsing binary—are rare dynamical tests of multiple-star formation and long-term orbital stability. `TIC 175399745` (`TYC 8006-634-1`, cataloged only as a visual double with zero literature references) showed repeating eclipses in a blind 200-second TESS FFI scan and no prior orbit in VSX, Prša et al., or Gaia DR4 non-single-star tables.

## Methods
We extracted per-frame 2D sky-subtracted 200-second photometry from TESSCut Sectors 96 and 106 (18,450 cadences), modeled 60-arcsecond TESS PRF flux fractions, and pulled raw Gaia DR4 VOParquet `EpochPhotometry`, `RvsEpochParametersSingle`, and `R = 11,500` `RvsMeanSpectrum` data for all three resolved visual components (`A`, `B`, and `C`). We also ran positive-controlled searches across ESO (Phase-3 + raw), ExoFOP-TESS, Gemini, SDSS DR18, NOIRLab SPARCL, and MAST spectroscopy, confirming zero external archival spectra.

## Results
**What is established:** TESS records 10 primary (blended depth 15.39%, FWHM 1.93 hr) and 9 secondary eclipses (5.23%, phase `0.50071 ± 0.00017`, `e cos ω = +0.0011`); fitting the 9 complete primaries gives `P_TESS = 3.8838205 ± 0.0000043 d` (RMS 40.8 s), refined by four matching Gaia DR4 Component B eclipse transits (`p = 8.1e-7`) to `P_joint = 3.8838223 ± 0.0000022 d` (42.1% / 14.3% undiluted depths). Gaia DR4 RVS independently confirms Component B (`SNR = 50.7`, `Teff = 5,687 K`) as a large-amplitude spectroscopic binary (`N = 21`, peak-to-peak `121.7 km/s` from `−83.0` to `+38.7 km/s`): folded at the fixed TESS period, single-component RVs align with the photometric eclipses (`Δφ = +0.039`, `K_eff = 40.3 ± 8.9 km/s`, permutation `p = 0.0066`), quadrature epochs split into positive (`+27` to `+39 km/s`) and negative (`−44` to `−66 km/s`) values with per-transit `vbroad` rising from `14–22` to `85–135 km/s`, and mean Ca II 8544 Å FWHM (`131.6 km/s`) is 1.5× broader than Component A (`87.7 km/s`). Crucially, 30 valid Gaia DR4 RVS transits of 3.42″ Component A (`SNR = 47.9`, `Teff = 5,349 K`, 15 independent visits over 1,885 d) reveal an unreported `P = 277.2 d` SB1 orbit (`K = 10.55 km/s`, `γ = −24.74 km/s`, circular `χ² = 48.8/26 dof` vs. null `484.7`, `FAP = 2.9e-11`, beating the next period alias by `Δχ² = 59.3` and persisting as #1 in cluster-averaged visits at `pwr = 0.932`), matching Components B and C in systemic velocity and physically explaining Component A's `RUWE = 3.44`.

| Component | Gaia DR4 source ID | Sep (″) | G / Teff (K) | Gaia DR4 photometry & RVS summary |
|---|---|---|---|---|
| **A (`Aa+Ab`)** | `6549311620111081472` | 3.42 | 11.87 / 5,349 | Photometrically flat (`σ=0.0057 mag`); **new 277.2 d SB1 (`K=10.55 km/s`, `γ=−24.7 km/s`, `N=30`, `RUWE=3.44`)** |
| **B (`Ba+Bb`)** | **`6549311620110170880`** | **0.00** | **12.02 / 5,687** | **3.8838223 d EB host; `121.7 km/s` RVS swing (`N=21`, `perm p=0.0066`), quadrature `vbroad` up to `135 km/s`** |
| C (inner visual) | `6549311624405181824` | 0.36 | 12.60 / 5,525 | 0 eclipse dimmings (6 B+C scan blends); bound RV (`mean −20.3 km/s`, `N=5`) |

![Gaia DR4 RVS confirmation of Comp A 277 d SB1 and Comp B 3.88 d EB](findings/assets/tic-175399745-quadruple-eb/gaia_dr4_rvs_confirmation.webp)

## Discussion
**What remains open and what was excluded:** Two photometric points remain transparently excluded (and flagged in the CSVs): sector-end truncated TESS eclipse `E = 90` (`BTJD 4261.522`) and one off-eclipse Gaia Component B scan-angle B↔C window swap (`BTJD 1040.109`). On the spectroscopy side, Gaia DR4 provides only single-star RVs (`RvsEpochParametersDouble` has 0 rows) and Component B+C are separated by just 0.36″, so Gaia RVS alone cannot cleanly separate `Ba`, `Bb`, and `C` to measure precise dynamical masses (`K1`, `K2`). For Component A, sparse phase sampling around phases `0.0–0.2` and `0.6–0.85` leaves eccentricity poorly constrained (circular `χ²/dof = 1.88` allows mild-to-moderate eccentricity) and cannot yet distinguish a faint main-sequence secondary (`M_Ab,min ≈ 0.36 M_sun` for `M_Aa = 0.90 M_sun`) from a white dwarf. Multi-epoch ground optical echelle spectroscopy (R ≳ 30,000) of B+C and A separately, plus 0.03″ speckle imaging and future eclipse timings, will determine dynamical masses, Component A's eccentricity, and any eclipse-timing variations from Component C.

## Corrections
- **2026-12-20:** Added Gaia DR4 `R = 11,500` RVS spectroscopy and individual epoch radial velocities (`RvsEpochParametersSingle`, attached as `gaia_dr4_rvs_epochs.csv`) for Components A, B, and C, plus a calibrated multi-archive null check confirming zero ground-based archival spectra. Component B's 3.8838223 d orbit is spectroscopically confirmed (`121.7 km/s` swing, `perm p = 0.0066`, quadrature `vbroad` modulation), and Component A (`RUWE = 3.44`) is newly shown to be a `P = 277.2 d` SB1 binary (`Δχ² = 436`, `FAP = 2.9e-11`), upgrading the system classification from a `2+1+1` quadruple to a `2+1+2` hierarchical quintuple while documenting remaining mass and eccentricity uncertainties.
