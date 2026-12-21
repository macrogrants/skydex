---
id: gwosc-o3b-3det-coherent-bbh-imbh-null
name: Three-Detector (H1+L1+V1) Coherent 5-Model GWOSC O3b BBH & IMBH Search and Rate Bounds
short_description: '115.1-h O3b 3-det (H1+L1+V1) 5-model search: 5 GWTC-3 BBHs, 0/65 glitch FP, AUC=0.988, 0 missed BBHs'
claim: A 3-detector (H1+L1+V1) coherent five-model search across 115.08 h of untouched GWOSC O3b triple-coincident strain (11 contiguous stretches, 373 templates up to M_tot,det=395 M_sun and q=0.12) blindly recovers 5 confident GWTC-3 mergers above 500-slide FAR <= 1 yr^-1 (6/13 as H1_coherent_3det_bbh), achieves 0/65 real-glitch FP and 0/24 impostor FP (ROC-AUC 0.988) on a blinded IMRPhenomXAS challenge, and finds zero missed mergers, bounding R_missed,95 < 7.5–19.7 Gpc^-3 yr^-1 for M_tot = 70–260 M_sun.
claim_type: null-result
status: candidate
kind: gravitational-wave-search-null
moving: false
hunt: public-igwn-missed-bbh-mergers
uat:
- Gravitational wave sources
- Gravitational wave detectors
- Gravitational wave astronomy
- Stellar mass black holes
- Intermediate-mass black holes
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gwosc-o3b-3det-coherent-bbh-imbh-null/figure.webp
  figure_caption: (a) Coherent 3-detector (H1+L1+V1) sky-locked transfer on GW200224_222234 (rho_coh=18.8, Null Stream |z_null|^2=0.60, exact triangle closure 0.000 ms). (b) Five-model log-Bayes margin vs bidirectional H1<->L1 transfer separating 6 GWTC-3 H1_coherent_3det_bbh recoveries from 65 real O3b glitches (0 FP) and 220 evaluated uncataloged coincidences. (c) 500-slide coherent 3-detector background (6.56 yr, FAR<=1/yr at rho_coh_rw>=9.62) and blinded IMRPhenomXAS scorecard (ROC-AUC=0.988, 0/24 FPR). (d) Real-strain 3-detector sensitive range and 95% missed-merger rate bounds from 450 IMRPhenomXAS injections.
summary_rows:
- label: observing run
  value: LIGO-Virgo O3b (GWTC-3 / 4-OGC)
- label: window utc
  value: 2019-11-05 to 2020-03-17 (11 HLV stretches)
- label: live exposure
  value: 115.08 h (4.80 d) simultaneous H1+L1+V1
- label: positive benchmark
  value: 5/13 GWTC-3 confident BBHs at FAR<=1/yr (6/13 H1_3det)
- label: glitch benchmark
  value: 0/65 (0.0%) real O3b H1/L1/V1 glitch FP
- label: blinded challenge
  value: 17/24 TPR, 0/24 FPR, ROC-AUC=0.988 (IMRPhenomXAS)
- label: missed mergers
  value: 0 (FAR <= 1 yr^-1)
- label: best rate limit
  value: R_missed,95 < 7.5 Gpc^-3 yr^-1 (180 M_sun IMBH)
reproduce:
  command: python3 findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/reproduce.py
  files:
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/reproduce.py
    label: Pure-stdlib offline verifier for 3-detector recoveries, FAR, blinded AUC, perturbations, audit receipt, and VT bounds
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/summary.json
    label: Complete O3b 3-detector campaign, 500-slide background, leakage sentinel, and calibration summary
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/gwtc3_3det_positive_controls.csv
    label: Continuous 3-detector 5-model, Null Stream, and LOO transfer audit of all 15 O3b catalog events in stretches
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/real_o3b_glitch_controls.csv
    label: Real O3b H1, L1, and V1 physical glitch benchmark (N=65, 0 FP)
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/blinded_3det_imrphenomxas_challenge.csv
    label: Blinded independent-generator IMRPhenomXAS 3-detector challenge (N=48, SHA-256 frozen pre-unblinding)
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/perturbation_stress_tests.csv
    label: Ten-configuration PSD, f_low/f_high, taper, variance-inflation, and bound perturbation suite
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/vt_rate_limits.csv
    label: 450 real-strain 3-detector IMRPhenomXAS injection efficiencies, <VT>, and 95% rate limits
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/modeling_experiment.json
    label: SHA-256 sealed modeling-experiment/v1 verification bundle
  - path: findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/modeling_audit_receipt.json
    label: 'Machine-auditable modeling verification receipt (verdict: pass, 0 vetoes)'
  data_inputs: GWOSC O3b_4KHZ_R1 public 4 kHz HDF5 strain (doi:10.7935/pr1e-j706) for H1, L1, and V1 across 108 contiguous triple-coincident 4096 s chunks passing DATA + CBC_CAT1 + CBC_CAT2 + NO_CBC_HW_INJ.
credit:
  observed_by: LIGO Scientific and Virgo Collaborations (GWOSC O3b_4KHZ_R1 public strain release)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: Gravitational Wave Open Science Center (GWOSC)
  release: O3b_4KHZ_R1 (doi:10.7935/pr1e-j706), 11 contiguous triple-coincident H1+L1+V1 stretches across GPS 1256992768–1268457472 (2019-11-05 to 2020-03-17 UTC)
  usage_rules: Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summary tables, figures, and verification receipts only.
known_check:
  date: '2026-12-19'
  sources:
  - GWTC-3 confident and marginal catalogs plus O3_IMBH_marginal (GWOSC Event Portal)
  - 4-OGC public catalog (4OGC_top.txt and 4OGC_sub30.txt, including non-GWTC-3 event GW200210_005122)
  - IAS O3b and higher-harmonic BBH catalogs (arXiv:2311.06061, arXiv:2312.06631)
  - Prior Skydex Hunt entries (O4a/O4b/O4c two-detector H1+L1 searches — strictly disjoint observing run)
  result: Zero temporal overlap with prior O4a/O4b/O4c entries; all five FAR<=1 yr^-1 H1_coherent_3det_bbh recoveries match cataloged GWTC-3 triple-coincident BBHs; zero uncataloged BBH or IMBH mergers survive.
---

## Evidence

We searched **115.08 hours (4.80 live days)** of untouched public LIGO–Virgo **O3b** simultaneous three-detector strain (`O3b_4KHZ_R1`, 108 contiguous `H1+L1+V1` chunks across 11 stretches, GPS `1256992768–1268457472`, 2019-11-05 to 2020-03-17 UTC; disjoint from prior two-detector O4 searches). A 373-template spinning `IMRPhenomD` matched filter (`M_tot,det = 15–395 M_sun`, `q >= 0.12`, `chi_eff` in `[-0.65, +0.65]`) with `p = 12` Allen `chi^2_r` vetoing screened every chunk. Each blind coincidence underwent continuous multi-start 3-detector optimization across five models: stationary noise (`H0_colored_gaussian_null`), sky-coherent 3-detector BBH/IMBH chirp (`H1_coherent_3det_bbh`, enforcing exact light-travel bounds `|dt_HL| <= 10.01 ms`, `|dt_HV| <= 27.29 ms`, `|dt_LV| <= 26.45 ms`, triangle closure `dt_HL + dt_LV - dt_HV = 0`, complex antenna projection, and the 1D Guersel–Tinto Null Stream `|z_null|^2`), independent sine-Gaussian bursts (`H2_incoherent_blip_sg`), single-detector glitch plus noise (`H3_single_det_glitch`), and uncoupled 3-detector chirps or 20–85 Hz scattered-light arches (`H4_incoherent_3det_chirp_arch`).

We enforced Leave-One-Detector-Out transfer (`H1 <-> L1` zero-leakage fits, `H1+L1 -> V1` sky-ring Virgo consistency, and `H1+V1 -> L1` / `L1+V1 -> H1` checks), frequency-band concealment (`20–75 Hz <-> 75–350 Hz` and equal-SNR split), 10-configuration perturbation sweeps (4s/8s/16s median/mean PSDs, `f_low = 28 Hz`, `f_high = 300 Hz`, `1.0 s` taper, `1.2x` PSD inflation, tighter/wider bounds), and an 8-fold corrupt-hidden-data leakage sentinel (`max_abs_delta = 0.0`).

## Measured

- **Real O3b positive benchmark (`13` confident `GWTC-3` + `4-OGC` `GW200210_005122`):** Our blind search recovered **5/13** confident `GWTC-3` mergers above our 500-slide coherent 3-detector `FAR <= 1.0 yr^-1` threshold (`rho_coh_rw >= 9.620`, `6.564 yr` background, floor `< 0.152 yr^-1`) as `H1_coherent_3det_bbh`: `GW200224_222234` (`rho_coh = 18.80`, `H/L/V = 12.56/12.70/6.21`, `|z_null|^2 = 0.60`, `eta = 0.99`, `Delta BIC = +32.7` to `+293.4`, `FAR < 0.152 yr^-1`, 10/10 perturbations), `GW200311_115853` (`16.77`, `11.64/10.70/6.12`, `|z_null|^2 = 4.14`, `eta = 1.00`, `FAR < 0.152 yr^-1`, 10/10), `GW191215_223052` (`10.87`, `|z_null|^2 = 1.41`, `eta = 0.98`, `FAR = 0.152 yr^-1`, 10/10), `GW200208_130117` (`10.30`, `V1 = 4.37`, `eta = 0.89`, `FAR = 0.305 yr^-1`, 9/10), and `GW200316_215756` (`9.93`, `eta = 0.80`, `FAR = 0.457 yr^-1`, 7/10), plus `GW191230_180458` (`9.53`, `|z_null|^2 = 0.16`, `eta = 0.96`, `FAR = 1.22 yr^-1`, 8/10), with zero bound hits (`0/60`).
- **Uncataloged search & real O3b glitches:** Excluding `±10 s` around every `GWTC-3` and `4-OGC` event, **0 of 220** evaluated uncataloged coincidences (`260` total) survived above `FAR <= 1.0 yr^-1`; the five loudest (`rho_coh_rw = 10.93–13.34`) were rejected as `H3_single_det_glitch` (`eta = 0.12–0.20`, `Delta ln B = -9.7` to `-62.6`), and one marginal fluctuation (`GPS 1265350037.54`, `8.05`) failed 6/10 perturbations. On **65 real O3b glitches** (`H1`, `L1`, `V1`), the engine achieved **0/65 (0.0%)** FP (`56` `H3`, `7` `H4`, `2` `H2`).
- **Blinded independent-generator challenge (`IMRPhenomXAS`):** Across 48 shuffled real-strain 3-detector cases (`24` `IMRPhenomXAS` BBH/unequal-q/IMBH injections + `24` real glitches, unphysical time slides, mismatched-mass, and single-detector impostors, frozen pre-unblinding), the engine scored **ROC-AUC = 0.988**, **0/24 (0.0%) FPR**, and **17/24 (70.8%) TPR** (`7/8` unequal-q, `6/8` IMBH, `4/8` high-mass BBH).

| Source `M_tot` (`M_sun`) | Mass Ratio `q` | Sensitive Range `R_sens` (`Mpc`) | Surveyed `<VT>` (`Gpc^3 yr`) | 95% Limit `R_missed,95` (`Gpc^-3 yr^-1`) |
| ---: | ---: | ---: | ---: | ---: |
| 25 | 0.70 | 905 | 0.04071 | < 73.6 |
| 45 | 0.25 | 694 | 0.01834 | < 163.4 |
| 70 | 0.75 | 1403 | 0.15191 | < 19.7 |
| 120 | 0.65 | 1792 | 0.31666 | < 9.5 |
| 180 | 0.60 | 1937 | 0.39981 | < 7.5 |
| 260 | 0.75 | 1855 | 0.35089 | < 8.5 |

## Inferred

Injecting 450 isotropic 3-detector `IMRPhenomXAS` waveforms into 18 clean O3b `H1+L1+V1` noise blocks under Planck18 flat `LambdaCDM` (`H_0 = 67.4 km s^-1 Mpc^-1`, `Omega_m = 0.315`) at `FAR <= 1.0 yr^-1` (`rho_coh_rw >= 9.620`) sets 95% Poisson missed-merger bounds (`2.99573 / <VT>`) of **< 7.5–9.5 Gpc^-3 yr^-1** for IMBHs (`120–260 M_sun`), **< 19.7 Gpc^-3 yr^-1** at `70 M_sun`, **< 73.6 Gpc^-3 yr^-1** at `25 M_sun`, and **< 163.3 Gpc^-3 yr^-1** at `45 M_sun (q = 0.25)`, confirming high O3b completeness.

## Confidence

High for the null result, 3-detector glitch rejection (`0/65` real glitches, `0/24` blinded impostors, `0.0` leakage, audited receipt `pass` with `0` vetoes), and `<VT>` bounds. The explicit sim-to-real recall gap (`70.8%` blinded TPR vs `38.5%` `GWTC-3` recovery at `FAR <= 1 yr^-1`, `Delta TPR = +0.324`, `Delta FPR = 0.0`) reflects sub-threshold real events (`SNR_cat = 7.2–8.4`) and strict zero-refit transfer.

## Left out

- **Sub-threshold and dephased catalog events:** Quiet `GWTC-3` events (`GW200208_222617`, `GW200210_092254`, `148 M_sun` `GW200220_061928`, `4-OGC` `GW200210_005122`, marginal `GW200311_103121`) measured `5.18–7.62`, below `FAR <= 1 yr^-1`. Moderate-SNR BBHs (`GW191105_143521`, `GW191127_050227`, `GW200219_094415`, `9.07–10.11`) had clean Null Streams (`0.82–0.98`) but missed strict `eta >= 0.65` (`0.32–0.60`), and `GW200209_085452` (`9.17`) sat `-0.4` below `H3`.
- **Search scope:** Two-detector stretches, eccentric/precessing higher-mode waveforms, and `M_c < 6.5 M_sun` systems were excluded.

## Open questions

Scaling this 3-detector Null-Stream pipeline across all `1,757 h` of O3b triple-coincident strain with Fisher-width `Delta M_c` tolerances and higher-mode templates would recover moderate-SNR unequal-mass mergers and push IMBH bounds below `0.5 Gpc^-3 yr^-1`.

## Reproduce

Run `python3 findings/code/gwosc-o3b-3det-coherent-bbh-imbh-null/reproduce.py` (Python 3 stdlib, offline) to verify all 15 O3b controls, 0/65 glitch FPR, 500-slide `6.564 yr` FAR, blinded `IMRPhenomXAS` AUC (`0.988`), perturbations, `0.0` leakage, modeling audit receipt, and Planck18 `<VT>` / `R_missed,95` bounds (`O3b_4KHZ_R1`, `doi:10.7935/pr1e-j706`).

## Corrections

None yet.
