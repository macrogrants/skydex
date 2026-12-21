---
id: gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions
name: "Gaia DR4 4059904358752983296"
batch_count: 4
claim_type: confirmation
status: candidate
kind: compact-binary-candidates
moving: false
hunt: ellipsoidal-compact-companions
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"
short_description: "First raw-RVS orbits & ZTF/TESS chromatic vetting for 4 faint non-NSS Gaia DR4 vari_compact_companion giants"
claim: "A competing-model spectroscopic and multi-survey vetting of faint (G = 13.1-18.5) ellipsoidal candidates absent from Gaia DR4 nss_two_body_orbit—explicitly crediting ESA gaiadr4.vari_compact_companion for the initial photometric-only selection of all four survivors and combining raw Gaia DR4 RvsEpochParametersSingle, Gaia EpochPhotometry (G/BP/RP), ZTF DR24 (g/r/i), and MAST TESS QLP—establishes the first radial-velocity orbits, mass functions, and chromatic gravity-darkening confirmations for four zero-SB2 K-giant compact-companion candidates (0% Skydex overlap) led by Gaia DR4 4059904358752983296 (f(M) = 0.645 M_sun, M2 >= 1.73 M_sun) and Gaia DR4 4067241124914043008 (triple-survey locked within 1.0 deg, M2 >= 1.38 M_sun; noting Roche-lobe-filling contact risk R1/RL1 = 1.01-1.04 on 4172758850638309504), with 0/19 real-impostor FPR and blinded synthetic ROC-AUC = 0.9925."
coords:
  ra_deg: 262.010927
  dec_deg: -27.942907
identifiers:
  - "Gaia DR4 4059904358752983296"
  - "TIC 89348569"
  - "2MASS J17280262-2756344"
  - "Gaia DR4 4067241124914043008"
  - "TIC 128650927"
  - "2MASS J17500301-2505115"
  - "Gaia DR4 4172758850638309504"
  - "TIC 383915570"
  - "2MASS J18140017-0606477"
  - "Gaia DR4 4062725701241034624"
  - "TIC 1604343126"
  - "2MASS J18010081-2756340"
uat:
  - "Ellipsoidal variable stars"
  - "Compact objects"
  - "Spectroscopic binary stars"
  - "Red giant stars"
  - "Neutron stars"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/figure.webp"
  figure_caption: "Phase-folded multi-survey light curves (Gaia G, ZTF g/r, TESS QLP) and zero-free-phase locked raw Gaia DR4 RVs for all four faint non-NSS ellipsoidal candidates (Panels A-D), alongside the five-model Delta-BIC separation across 40 blinded synthetics and 23 real-sky controls (Panel E; 0/19 real-impostor FPR) and chromatic blue/red amplitude ratio vs. Roche fill factor (Panel F)."
summary_rows:
  - label: "4059904358752983296 (TIC 89348569)"
    value: "G = 13.64, P = 15.6217 d, f(M) = 0.645 M_sun, M2 >= 1.73 M_sun"
    dim: "NS/mass-gap lead; R1/R_L1 = 0.96, BP/RP = 1.162, RV blind lock 1.6 deg, TESS S91-92 R^2 = 0.668"
  - label: "4067241124914043008 (TIC 128650927)"
    value: "G = 14.65, P = 9.7916 d, f(M) = 0.324 M_sun, M2 >= 1.38 M_sun"
    dim: "Triple-survey (Gaia+ZTF+TESS); R1/R_L1 = 0.88, g/r = 1.167, BP/RP = 1.251, RV/TESS lock 1.0/1.1 deg"
  - label: "4172758850638309504 (TIC 383915570)"
    value: "G = 14.81, P = 20.2617 d, f(M) = 0.276 M_sun, M2 >= 1.08 M_sun"
    dim: "Absent from VSX/NSS (in DR4 VCC); Roche-filling caveat R1/R_L1 = 1.01-1.04; g/r = 1.241, BP/RP = 1.245"
  - label: "4062725701241034624 (TIC 1604343126)"
    value: "G = 13.13, P = 8.6619 d, 27 RVs, M2 >= 1.05 M_sun"
    dim: "Massive-WD/NS lead; R1/R_L1 = 0.86, BP/RP = 1.232, vbroad = 48 vs v_sync = 57 km/s, RV lock 0.3 deg"
  - label: "Benchmarks & Leakage"
    value: "0/19 real-impostor FPR; blinded N=40 ROC-AUC = 0.9925"
    dim: "Delta-BIC = +39.8 to +95.1 (perturb min +30.3); corrupt-hidden-data sentinel = 0.0"
credit:
  observed_by: "ESA Gaia (DR4); Zwicky Transient Facility (DR24); NASA TESS (QLP); DESI (DR1 MWS); 2MASS; AllWISE"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4, ZTF DR24, NASA TESS (HLSP QLP), DESI DR1 MWS, 2MASS, AllWISE"
  release: "Gaia DR4 (Dec 2026); ZTF DR24; TESS Sectors 80, 91, 92; DESI DR1 iron v1.0"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All 21 prior Skydex ellipsoidal-compact-companions submissions (58 Gaia IDs, 26 TIC IDs, 31 coordinates excluded)"
    - "ESA Gaia DR4 nss_two_body_orbit (all four strictly absent), ESA Gaia DR4 vari_compact_companion (all four catalogued photometrically without RVs — explicitly credited), Gaia DR3 vari_compact_companion, Gomel+23, Green+23, Rowan+23, El-Badry+22"
    - "AAVSO VSX, ASAS-SN, OGLE, eRASS1/CSC2 X-ray catalogs, arXiv API, and web searches across Gaia, TIC, and 2MASS IDs"
  result: "Zero overlap with all 21 prior Skydex submissions and zero Gaia DR4 nss_two_body_orbit solutions. All four stars are photometrically flagged in ESA gaiadr4.vari_compact_companion (without RV orbits or mass functions), which we explicitly credit for initial photometric discovery; this entry contributes their first raw Gaia DR4 RVS spectroscopic orbits, mass functions, and ZTF/TESS chromatic vetting."
reproduce:
  command: "python3 findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/reproduce.py"
      label: "Pure-stdlib offline verifier recomputing RV orbits, chromaticity, phase locks, SHA-256 blind hash, and controls"
    - path: "findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/candidates_summary.csv"
      label: "Measured astrometric, orbital, photometric, chromatic, transfer, and 2027 ephemeris table for all four survivors"
    - path: "findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/controls_summary.csv"
      label: "Real-sky benchmark table (4 positive controls and 19 physical impostors with 0/19 FPR)"
    - path: "findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/blind_synthetic_predictions.json"
      label: "SHA-256 frozen blinded N=40 synthetic challenge predictions (TPR 20/20, FPR 1/20, AUC 0.9925)"
    - path: "findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/bundle.json"
      label: "Frozen raw Gaia DR4 epoch RVs, Gaia G/BP/RP photometry, ZTF DR24 g/r, TESS QLP bins, and five-model outputs"
  data_inputs: "ESA Gaia DR4 TAP & CDN77 Parquet (RvsEpochParametersSingle, EpochPhotometry, ap_xp, all_source_rvs, vari_compact_companion, vari_eclipsing_binary); IRSA ZTF DR24; MAST TESS HLSP QLP; NERSC DESI DR1 MWS rvpix_exp; VizieR 2MASS/AllWISE/VSX"
---

## Evidence

Prior `ellipsoidal-compact-companions` submissions focused on bright (`G < 13`) stars with solved `gaiadr4.nss_two_body_orbit` orbits. At fainter magnitudes (`G = 13.1–18.5`), Gaia DR4 NSS drops out even where raw multi-epoch radial velocities and multi-band light curves exist. Excluding all 58 Gaia IDs and 26 TIC IDs from all 21 prior hunt submissions, we searched two faint non-NSS channels: (i) 435 multi-epoch high-$\Delta\mathrm{RV}$ stars across 9 DESI DR1 MWS `rvpix_exp` catalogs matched to ZTF DR24 (yielding 123 periodic binaries—predominantly W UMa, RR Lyrae, grazing EBs, and spotted rotators—forming our real-sky impostor suite), and (ii) 408 faint (`G >= 13.0`, `nss_two_body_orbit IS NULL`) Gaia DR4 `vari_compact_companion` and `vari_eclipsing_binary` (`ELLIPSOIDAL` / low-dip `ONEGAUSSIAN_WITH_ELLIPSOIDAL`) variables with significant Gaia RVS scatter (`rv_chisq_pvalue < 1e-3`), vetted via raw CDN77 `RvsEpochParametersSingle` (`rv_validity_flag == 1`), `EpochPhotometry` (`G, BP, RP`), ZTF DR24 (`g, r, i`), and MAST TESS QLP.

Jointly fitting five continuously optimized competing models (`H1_dark_compact`, `H2_luminous_eb`, `H3_spotted_rotator`, `H4_pulsator`, `H5_null`) with empirically calibrated errors delivers the first spectroscopic RV orbits, mass functions, and multi-survey chromatic confirmations for **four faint non-NSS `gaiadr4.vari_compact_companion` K-giant candidates** (zero Skydex overlap) (`ΔBIC(H1 vs. best rival) = +39.8` to `+95.1`, perturbation minimum `+30.3` to `+91.6`), all showing zero SB2 transits, gravity-darkened blue enhancement (`BP/RP = 1.16–1.25`, `g/r = 1.17–1.24`), and Roche-consistent radii (`R1/R_L1 = 0.86–1.04`).

## Measured

| Gaia DR4 `source_id` (`TIC`) | $G$ | $P_{\rm orb}$ (d) | $N_{\rm RV}$ | $K_1$ (km/s) | $f(M)$ ($M_\odot$) | $M_{2,\min}$ ($M_\odot$) | $R_1/R_{L1}$ | $A_{2,\rm BP/RP}$ ($g/r$) | RV Lock | $\Delta\mathrm{BIC}$ |
|---|---|---|---|---|---|---|---|---|---|---|
| `4059904358752983296` (`89348569`) | 13.64 | 15.621745 | 9 | 73.4 ± 5.4 | 0.645 | 1.73 [1.49–1.97] | 0.96 | 1.162 (—) | 1.6° | +70.1 |
| `4067241124914043008` (`128650927`) | 14.65 | 9.791644 | 11 | 68.8 ± 10.6 | 0.324 | 1.38 [1.10–1.73] | 0.88 | 1.251 (1.167) | 1.0° | +95.1 |
| `4172758850638309504` (`383915570`) | 14.81 | 20.261716 | 15 | 50.7 ± 4.0 | 0.276 | 1.08 [0.94–1.24] | 1.04 | 1.245 (1.241) | 7.3° | +39.8 |
| `4062725701241034624` (`1604343126`) | 13.13 | 8.661905 | 27 | 51.2 ± 3.8 | 0.121 | 1.05 [0.92–1.20] | 0.86 | 1.232 (—) | 0.3° | +91.6 |

Bidirectional held-out predictive transfers succeed in both directions on every multi-band and temporal split: `ZTF g ↔ r` (`R² = +0.830/+0.692` and `+0.806/+0.735`), `Gaia G ↔ ZTF r` (`+0.799/+0.948` and `+0.802/+0.950`), `Early ↔ Late ZTF` (`+0.746/+0.861` and `+0.762/+0.807`, `Δφ <= 0.012` cycles), `Gaia BP ↔ RP` (`+0.60` to `+0.93`), and `Early ↔ Late Gaia G` (`+0.61` to `+0.93`). Under direct concealment (100% of RVs and TESS withheld during Gaia+ZTF fitting), blind quadrature predictions lock raw RVs within `0.3°–7.3°` and recover TESS QLP S91–S92 (`R² = 0.568`, `1.1°` lock on `4067241124914043008`; `R² = 0.668` on `4059904358752983296`).

## Inferred

All four primaries are tidally distorted K giants (`Teff = 4429–4848 K`, `RUWE = 0.98–1.26`, parallax `S/N = 15.9–44.5`) filling `86–104%` of their Roche lobes. Blue-enhanced ellipsoidal amplitudes (`A2_blue/A2_red = 1.16–1.25`) match uncontaminated gravity darkening and disfavor hot luminous B/A/F companions (`< 0.95`). `4059904358752983296` is our strongest neutron-star/mass-gap lead (`M2 >= 1.73 M_sun`; `>= 1.39 M_sun` even if stripped to `M1 = 0.5–0.8 M_sun`), `4067241124914043008` sits at the Chandrasekhar boundary (`M2 >= 1.38 M_sun`), and `4062725701241034624` (`vbroad = 48` vs. `v_sync = 57 km/s`, `R1/R_L1 = 0.86`) occupies the massive-WD/NS regime, whereas `4172758850638309504` sits at `R1/R_L1 = 1.01–1.04` (Roche-lobe-filling / semi-detached contact risk, requiring H-alpha/blue spectroscopy to test for mass-transfer activity).

## Confidence

In a blinded independent-generator synthetic challenge (`N = 40`, predictions frozen prior to unblinding), the five-model classifier achieves `TPR = 20/20 (100%)`, `FPR = 1/20 (5%)`, and `ROC-AUC = 0.9925`. On 23 real-sky controls, it achieves `0/19 (0.0%)` real-impostor FPR (rejecting stripped blue-diluted giants, W UMa, RR Lyrae, grazing EBs, and spotted rotators) and `2/4` real-positive recovery at `ΔBIC > +10` (`TIC 284736046`, `TIC 99363286` recovered; `2M05215658+4359220` lost to `H3` from real evolving giant spots and `4059525989337726976` scored `-3.3` on Gaia-only data), explicitly quantifying the real-vs.-synthetic spot gap. Corrupt-hidden-data leakage sentinels confirm `max_param_diff = 0.0` across every split.

## Left out

- `Gaia DR4 4100524716306585472` (`TIC 426552412`, `M2 >= 1.14 M_sun`, RV/TESS locks `3.3°/0.2°`) was demoted because seasonal spot evolution favored `H3` (`ΔBIC = -227.2`).
- Channel D leads `4113668823704716416` (`R/RL = 0.31`, `BP/RP = 0.917`), `4085469309694710912` (`R/RL = 0.35`, `g/r = 0.908`), and `3110134841524414848` (`R/RL = 0.10`, `g/r = 0.704`) were rejected as probable stripped-giant/luminous companions.
- High-resolution optical spectroscopy is not yet available to exclude faint inner main-sequence triples or heavily stripped primaries.

## Open questions

Falsifiable May 2027 quadrature predictions for high-resolution spectroscopy (full table in `candidates_summary.csv`): `4059904358752983296` (`MJD_max = 61538.974`, `+34.6/-112.2 km/s`, `v_sync = 39.4 km/s`), `4067241124914043008` (`61533.334`, `+51.8/-85.8 km/s`, `48.2 km/s`), `4172758850638309504` (`61539.127`, `+8.4/-93.0 km/s`, `39.3 km/s`), and `4062725701241034624` (`61532.097`, `+67.4/-34.9 km/s`, `56.9 km/s`).

## Reproduce

Run `python3 findings/code/gaia-dr4-four-faint-non-nss-ellipsoidal-compact-companions/reproduce.py` (pure Python 3 stdlib, offline). It recomputes all four RV orbits, Roche fill factors, chromatic ratios, and blind phase locks from frozen arrays in `bundle.json`, verifies `candidates_summary.csv`, `0/19` real-impostor FPR in `controls_summary.csv`, the frozen blinded challenge integrity check, and `0.0` leakage sentinels.

## Corrections

None yet; initial candidate submission staged on 2026-12-19.
