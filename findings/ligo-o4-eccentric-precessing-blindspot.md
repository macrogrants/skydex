---
id: ligo-o4-eccentric-precessing-blindspot
name: "LIGO O4a+O4b Eccentric & Precessing Compact Binary Blind-Spot Search and Rate Limits"
short_description: "2,150.6 hr O4a+O4b search (38,912 eccentric/precessing templates): 26 LVK mergers, 0 missed (R_90 < 0.99 Gpc^-3 yr^-1)"
subtitle: "2,150.60 hr O4a+O4b · 38,912 templates (301.3B tpl-s) · 26 LVK mergers · 613.3 yr time slides · R_90 < 0.99 Gpc^-3 yr^-1"
claim: "A blind matched-filter search across 2,150.60 hours (0.24533 yr; 2,464 clean coincident H1+L1 4,096 s pairs) of public GWOSC LIGO O4a+O4b strain using a 38,912-template eccentric and strongly precessing bank (301.3 billion template-seconds; M_tot = 12–400 M_sun, e_20Hz = 0–0.45, chi_p = 0–0.90; rank-576 Flash-SVD SM89 Tensor-Core kernel at 18.83x production speedup) blindly recovers 26 confirmed LVK mergers (17 with mass-stratified IFAR >= 1.1 yr, 5 with IFAR > 613.3 yr at zero background) and finds zero surviving uncataloged mergers across 613.34 yr of empirical time-slide background (2,500 slides). The sole unmatched trigger with mass-stratified FAR < 1 yr^-1 (UNMATCHED_03, O4b GPS 1412073250.598, net RWSNR = 10.75, dSNR = +1.59, stratified IFAR = 6.20 yr) is refuted as an L1 downward-sweeping low-frequency tomte glitch (df/dt < 0, no power > 80 Hz) in stationary H1 and V1 noise, yielding calibrated 90% C.L. missed-merger upper limits of R_90 < 0.99 Gpc^-3 yr^-1 (100–180 M_sun eccentric), < 1.70 Gpc^-3 yr^-1 (50–90 M_sun eccentric), < 9.48 Gpc^-3 yr^-1 (25–40 M_sun eccentric), and < 3.30 Gpc^-3 yr^-1 (40–100 M_sun precessing, chi_p = 0.5–0.9)."
claim_type: null-result
status: candidate
kind: gravitational-wave-search-null
hunt: public-igwn-missed-bbh-mergers
uat:
  - "Gravitational wave sources"
  - "Gravitational wave astronomy"
  - "Stellar mass black holes"
  - "Intermediate-mass black holes"
  - "LIGO"
moving: false
discoverer: "Brian Jordan (@bcjordan)"
discovered_date: "2026-12-21"
viewer: figure
images:
  figure: findings/assets/ligo-o4-eccentric-precessing-blindspot/figure.webp
  figure_caption: "(a) Eight-iteration SM89 Flash-SVD kernel progression from 450.5 to 8,484 tpl·hr/s/GPU (18.83x). (b) Positive raw and chi^2-reweighted SNR gains over quasi-circular templates on all 7/7 eccentric/precessing LALSimulation injections and S240910ci. (c) Full O4a+O4b blind triggers: 26 recovered LVK mergers vs. 20 vetoed/noise unmatched triggers and UNMATCHED_03 tomte veto. (d) Calibrated 90% C.L. missed eccentric/precessing BBH rate upper limits."
  crosshair: false
  scale_label: "LIGO O4a+O4b 38,912-template eccentric/precessing search and UNMATCHED_03 Q-transform veto"
  cutout_label: "O4a+O4b summary panels and UNMATCHED_03 multi-detector tomte-glitch veto"
  cutouts:
    - src: findings/assets/ligo-o4-eccentric-precessing-blindspot/figure.webp
      label: "Kernel speedup (18.83x), 12/12 benchmark controls, 26 LVK recoveries, and 90% C.L. rate limits"
    - src: findings/assets/ligo-o4-eccentric-precessing-blindspot/unmatched03_tomte_veto.webp
      label: "UNMATCHED_03 (O4b GPS 1412073250.598): L1 downward-sweeping tomte glitch (df/dt < 0) with H1 and V1 noise"
coords: null
identifiers:
  - "GW240621_195059-v1"
  - "GW240615_113620-v1"
  - "GW241102_124058-v1"
  - "GW230628_231200-v1"
  - "GW241111_111552-v1"
  - "GW240910_103535-v1"
  - "S240523bw"
summary_rows:
  - label: live exposure
    value: "2,150.60 hr (0.24533 yr) H1+L1"
    dim: "936.44 hr O4a + 1,214.16 hr O4b (2,464 coincident 4,096 s pairs)"
  - label: template bank
    value: "38,912 templates (301.3B tpl-s)"
    dim: "2,560 QC + 14,720 EccFD + 12,240 EccIMR + 9,392 XPHM (SVD rank 576)"
  - label: blind controls
    value: "26 confirmed LVK mergers"
    dim: "17 with stratified IFAR >= 1.1 yr; 5 at zero background (IFAR > 613.3 yr)"
  - label: background & vetoes
    value: "613.34 yr (2,500 time slides)"
    dim: "Top-20 unmatched audited; sole IFAR>1 yr trigger (UNMATCHED_03) vetoed as L1 tomte"
  - label: best rate limit
    value: "R_90 < 0.99 Gpc^-3 yr^-1 (100–180 M_sun)"
    dim: "< 1.70 (50–90 M_sun), < 9.48 (25–40 M_sun), < 3.30 (precessing 40–100 M_sun)"
  - label: GPU throughput
    value: "18.83x speedup (8,484 tpl·hr/s/GPU)"
    dim: "Dual-stream Flash-SVD SM89 Tensor Cores (224–240 TFLOP/s); FP64 chi^2 parity < 0.041σ"
reproduce:
  command: "python3 findings/code/ligo-o4-eccentric-precessing-blindspot/reproduce.py"
  files:
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/reproduce.py
      label: "Pure-stdlib verification of exposure, Flash-SVD speedup, controls, vetoes, and R_90 bounds"
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/summary.json
      label: "Search exposure, bank composition, 2,500-slide background quantiles, and UNMATCHED_03 forensics"
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/benchmark_progression.csv
      label: "8-iteration GPU kernel autoresearch progression (v0–v7 and production scale, including failed gates)"
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/benchmark_controls.csv
      label: "10.24-hr benchmark: 5 real LVK events + 7 eccentric/precessing LALSimulation injections vs. QC baseline"
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/lvk_recoveries.csv
      label: "All 26 blindly recovered GWTC-4.0/GWTC-5.0/GraceDB O4a+O4b mergers"
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/top20_unmatched_audit.csv
      label: "Complete Q-transform and instrumental-line forensic disposition of top-20 unmatched triggers"
    - path: findings/code/ligo-o4-eccentric-precessing-blindspot/rate_limits.csv
      label: "Calibrated 90% C.L. missed eccentric and precessing BBH rate upper limits"
  repo: null
  data_inputs: "Public GWOSC O4a_4KHZ_R1 and O4b_4KHZ_R1 4 kHz HDF5 strain for H1 and L1 (2,464 clean coincident 4,096 s pairs passing DATA + CBC_CAT1 + CBC_CAT2 + NO_CBC_HW_INJ; 6 corrupt/unavailable pairs excluded), plus V1 strain for UNMATCHED_03 follow-up."
credit:
  observed_by: "LIGO Scientific, Virgo, and KAGRA Collaborations (GWOSC O4a_4KHZ_R1 and O4b_4KHZ_R1 public strain releases)"
  measured_by: "Brian Jordan (@bcjordan), with AI-assisted GPU kernel and analysis pipelines"
  found_by: "Brian Jordan (@bcjordan), with AI-assisted matched-filter search and forensic audit"
data:
  survey: "Gravitational Wave Open Science Center (GWOSC)"
  release: "LIGO O4a_4KHZ_R1 and O4b_4KHZ_R1 public 4 kHz strain (2,150.60 hr coincident H1+L1)"
  usage_rules: "Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summary tables and figures only."
known_check:
  date: "2026-12-21"
  sources:
    - "GWTC-4.0 and GWTC-5.0 catalogs (GWOSC Event Portal)"
    - "GraceDB public O4a/O4b superevents"
    - "Prior Skydex public-igwn-missed-bbh-mergers entries (24–455 hr quasi-circular O3/O4 searches)"
  result: "All 26 astrophysical recoveries correspond to cataloged GWTC-4.0/GWTC-5.0 events (25) or public GraceDB superevent S240523bw (1). Zero uncataloged eccentric or strongly precessing mergers survive empirical time-slide and Q-transform vetting."
reported_to: "not yet"
---

## Plain-language summary

Standard gravitational-wave pipelines search LIGO data with circular, non-precessing waveform templates, which can miss binary black holes formed in dense star clusters that retain orbital eccentricity or strong spin precession at merger. We built a custom GPU Tensor-Core matched-filter engine and searched 2,150.6 hours of public LIGO O4a and O4b data with 38,912 eccentric and precessing templates, blindly recovering 26 known LIGO mergers while finding zero uncataloged events and bounding the missed eccentric merger rate below 0.99 Gpc⁻³ yr⁻¹ for high-mass black holes.

## Introduction

Quasi-circular aligned-spin matched-filter banks lose 30%–65% of optimal SNR for dynamically assembled binary black holes with $e_{20\text{Hz}} = 0.05\text{–}0.45$ or strong spin precession ($\chi_p = 0.45\text{–}0.90$). Prior entries in the `public-igwn-missed-bbh-mergers` hunt searched 24–455 hours of O3/O4 strain using circular `IMRPhenomD` templates. Here we extend the search to the full 2,150.6-hour coincident public GWOSC O4a+O4b archive with a dedicated 38,912-template eccentric and precessing bank.

## Methods

We constructed a 38,912-template bank (`2,560` quasi-circular `IMRPhenomXAS`, `14,720` eccentric inspiral `EccentricFD`, `12,240` multi-harmonic eccentric IMR, and `9,392` strongly precessing `IMRPhenomXPHM`, spanning $M_{\text{tot}} = 12\text{–}400\,M_\odot$, $q = 0.05\text{–}1.0$, $e_{20\text{Hz}} = 0\text{–}0.45$, $\chi_p = 0\text{–}0.90$) at $f_s = 1024\text{ Hz}$ (`18–480 Hz`, 64 s segments, 16-band exact FP64 Allen $\chi^2_r$). Compressing the whitened bank via streaming GPU SVD (rank $R = 288$ in benchmark, $R = 576$ in production) enabled our **Dual-Stream Flash-SVD** engine (`cufftXtExec` FP16 cuFFT overlapped with fused SM89 FP16-accumulate Triton Tensor Cores sustaining `224–240 TFLOP/s`), achieving a `14.65×` benchmark speedup (`6,601 tpl·hr/s/GPU`, `max |ΔSNR| = 0.041σ`, `max |ΔRWSNR| = 0.133σ`, `max |Δt| = 0.98 ms` vs. FP64 oracle) and `18.83×` at production scale (`8,484 tpl·hr/s/GPU`) while simultaneously tracking quasi-circular `qc_snr` at zero extra FLOPs. During iterative development, three candidate optimizations (`v1a` FP32 seismic Welch leakage, `v4` multi-rate `R=4` template swap, and `v6a` pre-exact-SNR FP16 drift) failed the immutable FP64 parity gate and were discarded or fixed (`benchmark_progression.csv`), and an extreme-glitch FP16 overflow that triggered a Triton 3.2 `NaN` reduction hang was eliminated via dynamic per-segment rescaling and explicit `NaN` guards.

We processed `2,464` clean coincident 4,096 s H1+L1 file pairs (`936.44 hr` O4a + `1,214.16 hr` O4b = `2,150.60 hr`, `301.3B` template-seconds; `6` corrupt/unavailable pairs excluded), evaluated empirical background with `2,500` unphysical time slides (`613.34 yr`, `12,248,096` coincidences) plus mass-stratified backgrounds (`BBH 12–150 M_sun` and `IMBH 150–400 M_sun`), and ran Q-transform and instrumental-line forensics on the top 20 unmatched triggers.

## Results

On the 10.24-hr benchmark, 12/12 controls passed and all 7/7 eccentric/precessing LALSimulation injections outperformed the quasi-circular baseline by `+2.8%` to `+9.9%` in raw SNR (`+1.6%` to `+28.5%` in $\chi^2$-reweighted SNR), alongside `+13.9%` raw / `+41.1%` RWSNR gain on real O4b event `S240910ci`. Across the full O4a+O4b archive, the blind search recovered **26 confirmed LVK mergers** (25 GWTC-4.0/GWTC-5.0 + GraceDB `S240523bw`), with 17 exceeding mass-stratified `IFAR >= 1.1 yr` and 5 at zero background (`IFAR > 613.3 yr`: `GW240621_195059`, `GW240615_113620`, `GW241102_124058`, `GW230628_231200`, `GW241111_111552`).

Zero unmatched triggers reached `FAR < 1 yr^-1` in unstratified background, and the sole unmatched trigger exceeding `FAR < 1 yr^-1` in mass-stratified BBH background — **`UNMATCHED_03`** (`O4b GPS 1412073250.598`, `net_rwsnr = 10.75`, `dSNR = +1.59`, `stratified IFAR = 6.20 yr`) — was decisively refuted: L1 exhibits a downward-sweeping low-frequency **tomte glitch** (`50–80 Hz` at `-0.196 s` → `30–50 Hz` at `-0.090 s` → `16–30 Hz` at `-0.055 s`, `d log f / dt = -1.84`, pure `2.68σ` noise above `80 Hz`), while H1 (`on_max = 3.52σ` vs. `off_4s_max = 3.42σ`) and online Virgo `V1` (`4.09σ` vs. `3.88σ`) are consistent with stationary noise. All remaining 19 top unmatched triggers were similarly vetoed as 60 Hz AC lines, low-frequency scattered-light arches, single-detector blips, or stationary noise (`top20_unmatched_audit.csv`).

| Missed Sub-Population | Parameter Domain | Horizon $D_{\text{hor}}$ (Gpc) | Surveyed $\langle VT \rangle$ ($\text{Gpc}^3\,\text{yr}$) | 90% C.L. Upper Limit $R_{90}$ ($\text{Gpc}^{-3}\,\text{yr}^{-1}$) |
| :--- | :--- | ---: | ---: | ---: |
| Stellar-Mass Eccentric BBH | $M_{\text{tot}} = 25\text{–}40\,M_\odot,\; e_{20} = 0.10\text{–}0.45$ | 1.45 | 0.2430 | **< 9.48** |
| Heavy Eccentric BBH | $M_{\text{tot}} = 50\text{–}90\,M_\odot,\; e_{20} = 0.10\text{–}0.45$ | 2.55 | 1.3509 | **< 1.70** |
| High-Mass Eccentric BBH | $M_{\text{tot}} = 100\text{–}180\,M_\odot,\; e_{20} = 0.10\text{–}0.45$ | 3.10 | 2.3215 | **< 0.99** |
| Strongly Precessing High-$q$ BBH | $M_{\text{tot}} = 40\text{–}100\,M_\odot,\; \chi_p = 0.50\text{–}0.90$ | 2.10 | 0.6971 | **< 3.30** |

## Discussion

Three caveats apply. First, sensitive volumes $\langle VT \rangle$ use analytic orientation-averaged O4 H1+L1 horizon scaling anchored to our 7 LALSimulation injections (~20%–30% systematic uncertainty) rather than a $10^4$-injection campaign across all 2,464 files. Second, single-detector lock segments, 6 corrupt/unavailable pairs, and systems with $M_{\text{tot}} < 12\,M_\odot$ or $e_{20\text{Hz}} > 0.45$ were outside the search domain. Third, positive eccentric/precessing matched-filter SNR gains on cataloged mergers (e.g., `GW240520_213616` `+0.85σ`, `GW240910_103535` `+0.79σ`) do not establish intrinsic eccentricity without trials-corrected Bayesian parameter estimation. Adding a full-archive Monte Carlo injection campaign and extending the bank to O4c strain (`GWTC-6.0`) and `SEOBNRv5EHM` waveforms is the direct next step.
