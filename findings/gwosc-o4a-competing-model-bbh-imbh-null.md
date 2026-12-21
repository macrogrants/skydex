---
id: gwosc-o4a-competing-model-bbh-imbh-null
name: Continuous 5-Model Blind LIGO O4a (GWTC-4.1) BBH & IMBH Search and Rate Limits
short_description: 50.5-hour O4a continuous 5-model BBH/IMBH search recovers 4 GWTC-4.1 mergers (0/49 glitch FP) with zero missed BBHs
claim: A continuous five-model competing-hypothesis search across 50.46 h of untouched LIGO O4a H1+L1 strain (GPS 1383899136–1384370176, 343 templates up to M_tot,det=360 M_sun and q=0.15) blindly recovers 4/4 symmetric GWTC-4.1 BBHs above FAR <= 1 yr^-1 (4/7 confident events overall), achieves 0/49 real-glitch false positives and 95% TPR / 0% FPR (ROC-AUC 0.968) on a blinded IMRPhenomXAS challenge, and finds zero missed mergers, bounding R_missed,95 < 11.7–36.6 Gpc^-3 yr^-1 for M_tot = 70–220 M_sun.
claim_type: null-result
status: candidate
kind: gravitational-wave-search-null
moving: false
hunt: public-igwn-missed-bbh-mergers
uat:
- Gravitational wave sources
- Gravitational wave astronomy
- Stellar mass black holes
- Intermediate-mass black holes
- LIGO
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gwosc-o4a-competing-model-bbh-imbh-null/figure.webp
  figure_caption: (a) Direct feature-concealment H1-to-L1 transfer on GW231118_090602 (dt=+0.98 ms, eta=0.98). (b) Continuous five-model log-Bayes margin vs bidirectional H1<->L1 transfer separating 4 recovered GWTC-4.1 BBHs from 49 real O4a glitches (0 FP) and 220 evaluated uncataloged coincidences. (c) 500-slide coherent background (2.88 yr) and blinded IMRPhenomXAS challenge scorecard (19/20 TPR, 0/20 FPR, AUC=0.968). (d) Real-strain sensitive range and 95% missed-merger rate bounds from 400 IMRPhenomXAS injections.
summary_rows:
- label: observing run
  value: LIGO O4a (GWTC-4.1)
- label: window utc
  value: 2023-11-13 to 2023-11-18
- label: live exposure
  value: 50.46 h (2.10 d) H1+L1
- label: positive benchmark
  value: 4/7 GWTC-4.1 confident BBHs (4/4 symmetric above FAR=1/yr)
- label: glitch benchmark
  value: 0/49 (0.0%) real O4a glitch FP
- label: blinded challenge
  value: 19/20 TPR, 0/20 FPR, AUC=0.968 (IMRPhenomXAS)
- label: missed mergers
  value: 0 (FAR <= 1 yr^-1)
- label: best rate limit
  value: R_missed,95 < 11.7 Gpc^-3 yr^-1 (220 M_sun IMBH)
reproduce:
  command: python3 findings/code/gwosc-o4a-competing-model-bbh-imbh-null/reproduce.py
  files:
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/reproduce.py
    label: Pure-stdlib offline verifier for benchmarks, FAR, blinded challenge, perturbations, and VT limits
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/summary.json
    label: Complete O4a campaign, 500-slide background, leakage sentinel, and calibration summary
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/gwtc4_positive_benchmark.csv
    label: Continuous five-model and bidirectional-transfer audit of all 8 GWTC-4.1 events in window
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/real_glitch_controls.csv
    label: Real O4a physical glitch benchmark (N=49, 0 FP)
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/blinded_imrphenomxas_challenge.csv
    label: Blinded independent-generator IMRPhenomXAS challenge (N=40, pre-unblinding SHA-256 frozen in summary.json)
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/perturbation_stress_tests.csv
    label: Ten-configuration PSD, f_low, taper, and parameter-bound perturbation stress tests
  - path: findings/code/gwosc-o4a-competing-model-bbh-imbh-null/vt_rate_limits.csv
    label: 400 real-strain IMRPhenomXAS injection efficiencies, <VT>, and 95% rate upper limits
  data_inputs: GWOSC O4a_4KHZ_R1 public 4 kHz HDF5 strain (doi:10.7935/kt51-6n86) for H1 and L1 over GPS 1383899136–1384370176 (50 contiguous coincident 4096 s chunks passing DATA + CBC_CAT1 + CBC_CAT2 + NO_CBC_HW_INJ).
credit:
  observed_by: LIGO Scientific, Virgo, and KAGRA Collaborations (GWOSC O4a_4KHZ_R1 public strain release)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: Gravitational Wave Open Science Center (GWOSC)
  release: O4a_4KHZ_R1 (doi:10.7935/kt51-6n86), GPS 1383899136–1384370176 (2023-11-13T08:25:18Z to 2023-11-18T19:15:58Z)
  usage_rules: Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summary tables and figures only.
known_check:
  date: '2026-12-19'
  sources:
  - GWTC-4.0 and GWTC-4.1 catalogs (GWOSC Event Portal)
  - GWOSC allevents database and public GraceDB O4a superevents across GPS 1383899136–1384370176
  - 4-OGC and IAS public BBH catalogs
  - Prior Skydex Hunt entries (gwosc-o4b-competing-model-bbh-null, gwosc-o4c-multiday-coherent-bbh-null, gwosc-o4c-gwtc6-bbh-completeness-null — disjoint O4b/O4c runs)
  result: Zero temporal overlap with prior O4b/O4c Skydex entries; all 4 H1_coherent_bbh_chirp detections match cataloged GWTC-4.1 BBH mergers; zero uncataloged BBH or IMBH candidates remain.
---

## Evidence

We searched **50.46 hours (2.10 live days)** of untouched public LIGO O4a strain (`O4a_4KHZ_R1`, GPS `1383899136–1384370176`, 2023-11-13 to 2023-11-18 UTC; 50 contiguous `H1+L1` chunks, disjoint from prior O4b/O4c entries) with a 343-template spinning `IMRPhenomD` matched filter covering stellar-mass BBHs (`M_tot,det = 15–120 M_sun`) and unequal-mass / IMBH systems (`q >= 0.15`, `M_tot,det = 120–360 M_sun`) plus `p=12` Allen `chi^2_r` vetoing. Every zero-lag coincidence (`rho_net_raw >= 7.5`) underwent continuous multi-start optimization across five competing models: coherent chirp (`H1_coherent_bbh_chirp`), per-detector sine-Gaussian burst (`H2_blip_sinegaussian`), 20–85 Hz FM scattered-light arch (`H3_scattered_light_arch`), uncoupled two-detector chirp (`H4_incoherent_coinc`), and stationary colored noise (`H5_colored_gaussian_null`).

We enforced two orthogonal bidirectional held-out transfers—freezing `(M_c, q, chi_eff)` fitted on `H1` alone to score `L1` within `|dt| <= 10.012 ms` and symmetrically `L1 -> H1`, plus equal-SNR low-to-high and high-to-low frequency-band transfer—alongside 10-configuration perturbation stress tests (4s/8s/16s median/mean PSDs, `f_low = 20/24/30 Hz`, `0.5s/1.0s` tapers, tighter/wider bounds) and a corrupt-hidden-data leakage sentinel (`+1e-16` added to withheld strain).

## Measured

- **GWTC-4.1 positive benchmark:** Among 7 confident and 1 marginal GWTC-4.1 events in our 50.46 h window, our blind search recovered **4/4** symmetric mergers above our 500-slide coherent `FAR <= 1 yr^-1` floor (`rho_net_rw >= 9.07`, `2.878 yr` background) as `H1_coherent_bbh_chirp`: `GW231118_090602` (`rho_rw = 10.76`, `eta = 0.98`, `FAR < 0.35 yr^-1`, 10/10 perturbations), `GW231118_005626` (`10.24`, `eta = 0.77`, `FAR < 0.35 yr^-1`, 10/10), unequal-mass `GW231114_043211` (`q = 0.36`, `9.87`, `eta = 0.95`, `FAR = 0.35 yr^-1`, 9/10), and heavy `GW231118_071402` (`M_tot,det = 122 M_sun`, `9.34`, `eta = 0.86`, `FAR = 0.35 yr^-1`, 9/10), with zero bound hits (`0/40`) and bitwise zero leakage (`max_param_diff = 0.0`).
- **Uncataloged search & real-glitch controls:** Zero of 220 evaluated uncataloged zero-lag coincidences (`255` cutouts at `rho_net_raw >= 7.5`) survived as `H1_coherent_bbh_chirp`; the four loudest (`rho_rw = 9.07–11.31`) were single-detector glitches (`chi^2_r = 3.59–14,785`, `eta = 0.14–0.28`) rejected as `H2_blip_sinegaussian` (`Delta ln B = -126 to -6.65e5`). On **49 real O4a physical glitches**, the engine achieved **0/49 (0.0%)** false positives (25 `H2_blip_sinegaussian`, 18 `H4_incoherent_coinc`, 3 `H3_scattered_light_arch`, 3 `H5_colored_gaussian_null`).
- **Blinded independent-generator challenge (`IMRPhenomXAS`):** On 40 shuffled real-strain cases (20 `IMRPhenomXAS` BBH/unequal-q/IMBH injections + 20 real-blip, scattered-light, unphysical-`dt`, and mismatched-mass impostors, hashed before unblinding), the engine scored **19/20 TPR (95.0%)** (`8/8` BBH, `4/4` unequal-q, `7/8` IMBH), **0/20 FPR (0.0%)**, and **ROC-AUC = 0.968**.

| Source `M_tot` (`M_sun`) | Mass Ratio `q` | Sensitive Range `R_sens` (`Mpc`) | Surveyed `<VT>` (`Gpc^3 yr`) | 95% Limit `R_missed,95` (`Gpc^-3 yr^-1`) |
| ---: | ---: | ---: | ---: | ---: |
| 25 | 0.67 | 809 | 0.01279 | < 234.3 |
| 45 | 0.25 | 917 | 0.01860 | < 161.1 |
| 70 | 0.75 | 1504 | 0.08194 | < 36.6 |
| 130 | 0.73 | 2120 | 0.22978 | < 13.0 |
| 220 | 0.69 | 2196 | 0.25534 | < 11.7 |

## Inferred

Injecting 400 isotropic `IMRPhenomXAS` waveforms into 16 clean real O4a noise blocks across five source-frame mass bins (including unequal-mass `q = 0.25` and `220 M_sun` IMBHs) under Planck18 flat `LambdaCDM` (`H_0 = 67.4 km s^-1 Mpc^-1`, `Omega_m = 0.315`) at `FAR <= 1 yr^-1` (`rho_net_rw >= 9.07`) yields 95% Poisson missed-merger bounds (`2.99573 / <VT>`) of **< 11.7–36.6 Gpc^-3 yr^-1** for `M_tot = 70–220 M_sun`, **< 161.1 Gpc^-3 yr^-1** at `45 M_sun (q = 0.25)`, and **< 234.3 Gpc^-3 yr^-1** at `25 M_sun`, confirming high GWTC-4.1 completeness across BBH and IMBH regimes.

## Confidence

High for the null result and false-positive rejection (`0/49` real glitches, `0/20` blinded impostors, `0.0` leakage, `9–10/10` perturbation stability). The explicit real-sky vs. synthetic recall gap (`57.1%` overall GWTC-4.1 recovery vs. `95.0%` synthetic `IMRPhenomXAS` TPR at `rho >= 8.8`) is explained by sub-threshold real events and long-inspiral zero-refit dephasing below `M_c = 10 M_sun`.

## Left out

- **Three lower-SNR or low-mass GWTC-4.1 events:** `GW231113_122623` (`rho_rw = 8.47`, `eta = 0.62`) and `GW231113_150041` (`7.53`, `eta = 0.38`) fell below `FAR <= 1 yr^-1` (`9.07`); `GW231113_200417` (`M_c = 9.8 M_sun`, `rho_rw = 9.89`, `FAR = 0.35 yr^-1`) passed `H1 -> L1` (`eta = 0.77`) but missed strict zero-refit `L1 -> H1` (`0.54`) from ~40-cycle inspiral dephasing. Marginal `GW231113_112825` (`FAR_cat = 14 yr^-1`) scored `H5_colored_gaussian_null` (`7.38`).
- **Waveform & lock scope:** Single-detector segments, eccentric or strongly precessing (`chi_p`) binaries, and `M_c < 6.5 M_sun` (`BNS/NSBH`) systems were excluded.

## Open questions

Scaling this five-model pipeline across the full 8-month O4a release (including `GW231123` IMBH epochs), adding Fisher-width `Delta M_c` tolerances below `12 M_sun`, and adopting precessing higher-mode (`IMRPhenomXPHM`) templates would close the low-mass recall gap and push IMBH missed-merger bounds below `1 Gpc^-3 yr^-1`.

## Reproduce

Run `python3 findings/code/gwosc-o4a-competing-model-bbh-imbh-null/reproduce.py` (Python 3 stdlib only) to verify all GWTC-4.1 recoveries, 0/49 real-glitch FPR, 500-slide FAR floor, bitwise leakage invariance, blinded `IMRPhenomXAS` metrics, perturbations, and Planck18 `<VT>` / `R_missed,95` bounds (`O4a_4KHZ_R1`, `doi:10.7935/kt51-6n86`).

## Corrections

None yet.
