---
id: gaia-dr4-three-bright-ellipsoidal-compact-companions
name: "TIC 12189121 (Gaia DR4 6772575122655104640)"
batch_count: 3
claim_type: new discovery
status: candidate
kind: compact-binary-candidates
moving: false
hunt: ellipsoidal-compact-companions
discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"
short_description: "Three zero-overlap bright (G=12.1-13.9) Gaia DR4 SB1 + TESS ellipsoidal giants led by TIC 12189121 (M2>=1.94 Msun)"
claim: "A whole-sky search of bright (G < 14.5), short-period (0.25-16 d), high-mass-function (f(M) >= 0.25 M_sun) Gaia DR4 NssTwoBodyOrbit SB1 binaries—jointly vetted with raw ESA Gaia DR4 RvsEpochParametersSingle, Gaia EpochPhotometry (G/BP/RP), and multi-sector TESS SAP light curves under four competing physical models—identifies three zero-overlap, zero-SB2, zero-eclipse, gravity-darkened K-giant compact-companion candidates led by detached Southern system TIC 12189121 (Gaia DR4 6772575122655104640, f(M) = 0.838 M_sun, M2 >= 1.94 M_sun, R/RL1 = 0.78, vbroad = 35.2 vs v_sync = 31.2 km/s), plus TIC 69590117 and TIC 191520404 (explicitly flagging their R_FLAME/R_L1 = 0.55-0.58 vs A2 = 36-54 ppt stripped-giant/radius caveat), passing bidirectional Gaia <-> TESS transfer, 7/7 perturbations, 0/15 real-impostor FPR, and N=44 blinded ROC-AUC = 1.000."
coords:
  ra_deg: 290.269249
  dec_deg: -22.514821
identifiers:
  - "Gaia DR4 6772575122655104640"
  - "TIC 12189121"
  - "2MASS J19210461-2230533"
  - "Gaia DR4 4298051567869380352"
  - "TIC 69590117"
  - "2MASS J19481110+0800093"
  - "Gaia DR4 6026165022757146624"
  - "TIC 191520404"
  - "2MASS J16504147-3403121"
uat:
  - "Ellipsoidal variable stars"
  - "Compact objects"
  - "Spectroscopic binary stars"
  - "Red giant stars"
  - "Neutron stars"
viewer: figure
images:
  figure: "findings/assets/gaia-dr4-three-bright-ellipsoidal-compact-companions/figure.webp"
  figure_caption: "Phase-folded TESS SAP (blue) and raw Gaia DR4 G (orange) light curves with zero-free-phase locked raw Gaia DR4 RvsEpochParametersSingle radial velocities (red) for all three zero-overlap bright ellipsoidal candidates (Panels A-C), alongside the real-sky control and chromatic gravity-darkening (A2_BP/A2_RP vs. Delta-BIC) separation rejecting 15/15 real impostors (Panel D; two additional vultur systems are plotted as cited prior Skydex confirmations and isolated into a separate follow-up)."
summary_rows:
  - label: "6772575122655104640 (TIC 12189121)"
    value: "Dec -22.5°, G = 12.07, P = 14.9223 d, f(M) = 0.838 M_sun, M2 >= 1.94 M_sun"
    dim: "Clean detached Southern lead; fixes DR3 0.569 d alias; R/RL1 = 0.78, vbroad = 35.2 vs v_sync = 31.2 km/s, BP/RP = 1.14"
  - label: "4298051567869380352 (TIC 69590117)"
    value: "Dec +8.0°, G = 13.64, P = 15.2058 d, f(M) = 0.637 M_sun, M2 >= 2.27 M_sun*"
    dim: "dBIC = +49.0, BP/RP = 1.22, G<->T R² = +0.877/+0.888; *caveat: R_FLAME/R_L1 = 0.55 vs A2 = 53.5 ppt (stripped-giant test needed)"
  - label: "6026165022757146624 (TIC 191520404)"
    value: "Dec -34.1°, G = 13.85, P = 14.6014 d, f(M) = 0.356 M_sun, M2 >= 1.73 M_sun*"
    dim: "Southern 4-sector; 34 RVs (0 SB2), BP/RP = 1.05, G<->T R² = +0.869/+0.898; *caveat: R_FLAME/R_L1 = 0.58 vs A2 = 40.1 ppt"
  - label: "Benchmarks & Leakage"
    value: "0/15 real-impostor FPR (rank 0.960); blind N=44 ROC-AUC = 1.000"
    dim: "All 3 pass strict modeling audit (7/7 perturbations, 2-radius concealment, 0.0 leakage sentinel); 0% Skydex overlap"
credit:
  observed_by: "ESA Gaia (DR4); NASA TESS (SPOC/HLSP QLP SAP); 2MASS; AllWISE; GALEX"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "ESA Gaia DR4, NASA TESS (QLP/SPOC SAP), 2MASS, AllWISE, GALEX AIS"
  release: "Gaia DR4 (Dec 2026); TESS Sectors 7-93; AllWISE; 2MASS; GALEX GR6/7"
  usage_rules: "Public archival data only; no proprietary observations used"
known_check:
  date: "2026-12-19"
  sources:
    - "All live Skydex ellipsoidal/compact-binary submissions as of 2026-12-19 including vultur-tidal-dark-companion-candidates (@bO-05)"
    - "ESA Gaia DR3/DR4 nss_two_body_orbit, vari_compact_companion, vari_eclipsing_binary, bh_two_body_orbit, Gomel+23, Rowan+21, El-Badry+22, Bashi+22, Shahaf+23, SB9"
    - "AAVSO VSX, ASAS-SN Variable Stars, GALEX AIS UV, eRASS1/XMM/Chandra X-ray catalogs, OpenAlex, and arXiv across Gaia, TIC, and 2MASS IDs"
  result: "Zero overlap with live Skydex (including vultur-tidal-dark-companion-candidates), zero Gaia DR3/DR4 vari_compact_companion or vari_eclipsing_binary hits, zero GALEX UV detections, and zero X-ray detections across all three stars. Two additional survivors that overlapped vultur-tidal-dark-companion-candidates were isolated into a dedicated follow-up."
reproduce:
  command: "python3 findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/reproduce.py"
  files:
    - path: "findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/reproduce.py"
      label: "Pure-stdlib offline verifier checking RV orbits, Roche fill, chromaticity, phase locks, controls, blind commitment, and leakage"
    - path: "findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/candidates_summary.csv"
      label: "Measured orbital, astrometric, photometric, chromatic, transfer, and May 2027 quadrature table for all three zero-overlap discoveries"
    - path: "findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/controls_summary.csv"
      label: "Real-sky calibration table (10 known ellipsoidal controls + 15 real physical impostors; 0/15 FPR)"
    - path: "findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/blind_synthetic_predictions.json"
      label: "Frozen blinded N=44 independent-generator challenge predictions (TPR 22/22, FPR 0/22, AUC 1.000)"
    - path: "findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/modeling_experiment.json"
      label: "Sealed modeling-experiment audit bundle for lead Southern discovery 6772575122655104640"
    - path: "findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/bundle.json"
      label: "Frozen raw Gaia DR4 epoch RVs, Gaia G/BP/RP photometry, TESS SAP phase bins, and competing-model fits"
  data_inputs: "ESA Gaia DR4 whole-sky NssTwoBodyOrbit, NssMasses, GaiaSourceWithRv, ApRvs, ap_xp, all_source_rvs, RvsEpochParametersSingle, EpochPhotometry; MAST TESS QLP/SPOC SAP_FLUX; VizieR VSX/ASAS-SN/GALEX/eRASS1/2MASS/AllWISE"
---

## Evidence

We mined the complete whole-sky ESA Gaia DR4 `NssTwoBodyOrbit` archive (5.9 million orbits) for bright ($G < 14.5$), short-period ($0.25\text{–}16$ d), circularized ($e < 0.15$) `SB1`/`AstroSpectroSB1` binaries with $f(M) \ge 0.25\,M_\odot$, strictly excluding all live Skydex ellipsoidal/compact-binary submissions (including `vultur-tidal-dark-companion-candidates` by `@bO-05`) and all Gaia DR4 `vari_compact_companion`, `vari_eclipsing_binary`, and `bh_two_body_orbit` rows. Screening 1,505 bright high-$f(M)$ orbits against Gaia DR4 sibling tables, VSX, and SIMBAD isolated 74 cool primaries ($T_{\rm eff} < 7200$ K, zero SB2 flag, `RUWE < 2.0`, $\varpi/\sigma_\varpi \ge 8$).

For the top 55 targets and 32 real-sky controls, we streamed raw Gaia DR4 `RvsEpochParametersSingle` and `EpochPhotometry` (`G, BP, RP`), extracted multi-sector TESS `SAP_FLUX` light curves (avoiding QLP Cycles 1–4 `KSPSAP_FLUX` attenuation of $P > 5$ d signals), and pitted four continuously optimized physical models (`H1_dark_ellipsoidal`, `H2_luminous_eb_wuma`, `H3_spotted_rotator`, `H0_null`). **Three zero-overlap K-giant binaries** pass every audit gate (`Joint ΔBIC = +20.3` to `+49.0`, `7/7` perturbations, `0.0` leakage). Two additional passing systems already published in `vultur-tidal-dark-companion-candidates` were isolated out of this batch into a separate Skydex follow-up.

## Measured

| Gaia DR4 `source_id` (`TIC`) | Dec | $G$ | $P_{\rm orb}$ (d) | $N_{\rm RV}$ | $K_1$ (km/s) | $f(M)$ ($M_\odot$) | $M_{2,\min}$ ($M_\odot$) | $R_1/R_{L1}$ | $A_{2,\rm BP/RP}$ | $A_2$ (T/G ppt) | Lock (T/G) | $R^2$ (G→T / T→G) | $\Delta\mathrm{BIC}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `6772575122655104640` (`12189121`) | `-22.5°` | 12.07 | 14.92233 | 16 | 81.1 ± 1.4 | 0.838 | 1.94 | 0.78 | 1.14 | 50.1 / 66.2 | 0.7° / 0.5° | +0.850 / +0.843 | +20.3 |
| `4298051567869380352` (`69590117`) | `+8.0°` | 13.64 | 15.20581 | 33 | 74.0 ± 1.7 | 0.637 | 2.27* | 0.55* | 1.22 | 47.0 / 53.5 | 0.5° / 0.3° | +0.877 / +0.888 | +49.0 |
| `6026165022757146624` (`191520404`) | `-34.1°` | 13.85 | 14.60135 | 34 | 61.6 ± 1.9 | 0.356 | 1.73* | 0.58* | 1.05 | 36.3 / 40.1 | 0.2° / 0.6° | +0.869 / +0.898 | +22.9 |

All three show zero SB2 transits (`0/16`–`0/34`), zero conjunction eclipses, sub-degree TESS quadrature locks (`0.2°–0.7°`), positive bidirectional `Gaia DR4 ↔ TESS` out-of-sample `ΔBIC`, `7/7` perturbation wins, and two-radius quarter-phase concealment (`±0.08, ±0.12` cycles).

## Inferred

- **Flagship clean detached candidate — `6772575122655104640` (`TIC 12189121`):** Resolves a spurious `0.569 d` Gaia DR3 alias (`RUWE = 1.05`, $\varpi/\sigma_\varpi = 44$), fills `78%` of its Roche lobe (`R_FLAME = 9.20 R_sun`, `R_L1 = 11.85 R_sun`), and shows direct tidal synchronization in Gaia DR4 RVS (`v_broad = 35.2 km/s` vs `v_sync = 31.2 km/s`) with gravity-darkened blue enhancement (`BP/RP = 1.14`), zero GALEX UV, and zero eRASS1/XMM/Chandra X-rays (`M_2 >= 1.94–2.01 M_sun`).
- **Explicit physical caveat on `4298051567869380352` (`TIC 69590117`) and `6026165022757146624` (`TIC 191520404`):** Although both pass every chromatic (`BP/RP = 1.22, 1.05`), RV-lock, and zero-eclipse test, their nominal `ap_xp` Roche fill factors (`R_FLAME/R_L1 = 0.55` and `0.58`) are lower than expected for observed ellipsoidal amplitudes of `36–53.5 ppt` (since $A_2 \propto (R_1/R_{L1})^3$ normally caps at $\sim 10\text{–}15$ ppt at `fill ~ 0.55`). This tension indicates either an underestimated `R_FLAME` (extinction/distance) **or a stripped low-mass giant primary** (V723 Mon class, where $M_1 \approx 0.4\text{–}0.6\,M_\odot$ brings `R_1/R_L1 -> 0.9` while reducing $M_{2,\min}$ into the massive-WD/NS range, $\sim 1.1\text{–}1.4\,M_\odot$). High-resolution blue spectroscopy (`log g`, `[C/N]`, He/Balmer lines) is required to break this degeneracy.

## Confidence

Blinded synthetic challenge ($N = 44$, frozen pre-unblinding): `TPR = 22/22 (100%)`, `FPR = 0/22 (0.0%)`, `ROC-AUC = 1.000`. Real-sky controls ($N = 25$): **`0/15 (0.0%)` real-impostor FPR** and `5/10` real-positive recovery (`rank_fraction = 0.960`), with `0.0` leakage sentinel. Confidence in compact-object candidacy is **high** for `TIC 12189121` and **moderate** for `TIC 69590117` / `TIC 191520404` pending spectroscopic `log g` and blue-flux verification.

## Left out

- **Isolated to dedicated Skydex follow-up on `vultur-tidal-dark-companion-candidates` (`@bO-05`):** Two passing systems from the same whole-sky sweep (`TIC 12248288` / `2061375330473497984` and `TIC 60374011` / `5512392891500765184`) overlapped `vultur` and were removed from this batch so all three discoveries here are 100% zero-overlap.
- **Withheld open lead:** `6887824518425870848` ($G = 11.82$, $M_2 \ge 1.55\,M_\odot$, `6/7` perturbations) tripped strict out-of-sample transfer vetoes; `6` blue-diluted Algols ($A_{2,\rm BP}/A_{2,\rm RP} = 0.53\text{–}0.92$) and `2` grazing eclipsers were rejected.

## Open questions

Falsifiable May 2027 quadrature RV ephemerides (full table in `candidates_summary.csv`): `6772575122655104640` (`MJD 61534.49/61541.95`, `-136.0/+27.0 km/s`), `4298051567869380352` (`61543.59/61551.19`, `-108.7/+39.2`), and `6026165022757146624` (`61544.72/61552.02`, `-54.0/+69.5`).

## Reproduce

Run `python3 findings/code/gaia-dr4-three-bright-ellipsoidal-compact-companions/reproduce.py` (pure Python 3 stdlib, offline). It refits all three RV orbits, Roche fill factors, chromaticity, and phase locks from `bundle.json`, validates `candidates_summary.csv`, `0/15` FPR in `controls_summary.csv`, the blinded challenge commitment, and `0.0` leakage in `modeling_experiment.json`.

## Corrections

None yet; initial candidate submission staged on 2026-12-19.
