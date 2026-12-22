---
id: ligo-o4-subsolar-pbh-search
name: "LIGO O4a+O4b Sub-Solar Primordial Black Hole Search and Dark-Matter Fraction Bounds"
short_description: "2,177.7 hr O4a+O4b search (32,768 sub-solar 3.5PN templates, 0.20–1.30 M_sun): 0 candidates, f_PBH < 1.4%–20.3%"
subtitle: "2,177.69 hr O4a+O4b · 32,768 3.5PN templates (10.30B FFTs) · 298.1 yr slides · f_PBH < 1.4%–20.3% (90% C.L.)"
claim: "A full-archive native CUDA matched-filter search for sub-solar primordial black hole (PBH) binaries across 2,177.69 hours (0.2484 yr; 945.73 hr O4a + 1,231.96 hr O4b across 630 dynamically scheduled shards) of public GWOSC H1+L1 strain using 32,768 3.5PN TaylorF2 templates (m1, m2 in [0.20, 1.50] M_sun, M_c in [0.174, 1.30] M_sun, plus a [1.30, 2.25] M_sun BNS/NSBH control band; 10.30 billion 131,072-pt FP16 FFTs with exact FP64 16-band Allen chi^2_r) recovers real O4a NSBH GW230529 (SNR = 11.0604, chi^2_r = 0.918) and 4/4 blind time-domain PBH injections (0.25+0.25 to 0.90+1.10 M_sun) within < 0.025 sigma of an independent FP64 oracle, and finds zero surviving sub-solar mergers against 298.11 yr of empirical time-slide background (1,200 slides, 1,630,581 coincidences). The sole zero-lag coincidence with FAR < 1 yr^-1 (GPS 1411937291.156, M_c = 0.645 M_sun, net RWSNR = 10.23, FAR = 0.238 yr^-1) is refuted by same-template FP64 verification as an opposite-spin Gaussian noise coincidence (L1 SNR = 2.13 on H1's chi = -0.2 template; H1 SNR = 2.05 on L1's chi = +0.2 template), placing calibrated 90% C.L. PBH dark-matter fraction bounds of f_PBH < 20.3% (0.25 M_sun), < 9.7% (0.37 M_sun), < 3.8% (0.57 M_sun), < 2.0% (0.85 M_sun), and < 1.4% (1.15 M_sun)."
claim_type: null-result
status: candidate
kind: gravitational-wave-search-null
uat:
  - "Primordial black holes"
  - "Gravitational wave sources"
  - "Dark matter"
  - "LIGO"
  - "Compact objects"
moving: false
discoverer: "Brian Jordan (@bcjordan)"
discovered_date: "2026-12-21"
viewer: figure
images:
  figure: findings/assets/ligo-o4-subsolar-pbh-search/figure.webp
  figure_caption: "(a) Phase-2 FP16 CUDA vs. independent FP64 oracle parity on real O4a merger GW230529 and 4/4 blind sub-solar PBH injections (max |ΔSNR| = 0.0237σ). (b) Top-15 zero-lag sub-solar coincidences vs. 298.11 yr time-slide background floor (loudest BG = 10.65), showing the opposite-spin veto on Rank #1 (GPS 1411937291.156). (c) Calibrated 90% C.L. sub-solar volumetric merger rate limits R_90(m). (d) Calibrated 90% C.L. monochromatic PBH dark-matter fraction upper limits f_PBH(m) < 20.3% to < 1.4%."
  crosshair: false
  scale_label: "LIGO O4a+O4b sub-solar PBH matched-filter validation, background, and f_PBH bounds"
coords: null
identifiers:
  - "GW230529"
  - "S230529ay"
summary_rows:
  - label: live exposure
    value: "2,177.69 hr (0.2484 yr) H1+L1"
    dim: "945.73 hr O4a + 1,231.96 hr O4b across 630 / 630 verified shards"
  - label: template bank
    value: "32,768 3.5PN TaylorF2 templates"
    dim: "M_c = 0.174–1.30 M_sun (68 s window, 45–480 Hz); 10.30B 131k-pt FFTs"
  - label: validation parity
    value: "GW230529 + 4/4 PBH inj (< 0.025σ)"
    dim: "Native CUDA FP16 cuFFT + FP64 Allen chi^2_r vs. pure-Python complex128 oracle"
  - label: background & veto
    value: "298.11 yr (1,200 time slides)"
    dim: "1,630,581 BG coincs (max 10.65); Rank #1 vetoed as opposite-spin noise"
  - label: f_PBH (90% C.L.)
    value: "< 1.4% (1.15 M_sun) to < 20.3% (0.25 M_sun)"
    dim: "R_90 < 762 to 1.34×10^5 Gpc^-3 yr^-1 (early-universe clustering S_supp = 0.24)"
reproduce:
  command: "python3 findings/code/ligo-o4-subsolar-pbh-search/reproduce.py"
  files:
    - path: findings/code/ligo-o4-subsolar-pbh-search/reproduce.py
      label: "Pure-stdlib verification of exposure, Phase-2 parity, top-15 audit, and R_90 / f_PBH bounds"
    - path: findings/code/ligo-o4-subsolar-pbh-search/summary.json
      label: "Full O4a+O4b exposure, 10.30B FFT ledger, 298.11 yr background, and Rank-1 forensic check"
    - path: findings/code/ligo-o4-subsolar-pbh-search/validation_controls.csv
      label: "Phase-2 GW230529 and 4/4 blind PBH injection FP16/FP32/FP64 parity table"
    - path: findings/code/ligo-o4-subsolar-pbh-search/top15_candidates.csv
      label: "Top-15 zero-lag sub-solar coincidences with empirical FAR and forensic verdicts"
    - path: findings/code/ligo-o4-subsolar-pbh-search/pbh_rate_limits.csv
      label: "Calibrated 90% C.L. sub-solar merger-rate and f_PBH dark-matter fraction limits"
  repo: null
  data_inputs: "Public GWOSC O4a_4KHZ_R1 and O4b_4KHZ_R1 4 kHz HDF5 strain for H1 and L1 (2,520 coincident 4,096 s file pairs yielding 2,177.69 hr clean coincident live time across 314,458 128 s segments)."
credit:
  observed_by: "LIGO Scientific, Virgo, and KAGRA Collaborations (GWOSC O4a_4KHZ_R1 and O4b_4KHZ_R1 public strain releases)"
  measured_by: "Brian Jordan (@bcjordan), with AI-assisted CUDA matched-filter engine and analysis"
  found_by: "Brian Jordan (@bcjordan), with AI-assisted search and forensic verification"
data:
  survey: "Gravitational Wave Open Science Center (GWOSC)"
  release: "LIGO O4a_4KHZ_R1 and O4b_4KHZ_R1 public 4 kHz strain (2,177.69 hr coincident H1+L1)"
  usage_rules: "Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summary tables and figures only."
known_check:
  date: "2026-12-21"
  sources:
    - "GWOSC O4a/O4b Event Portal (GW230529 positive control)"
    - "LVK O3b sub-solar compact binary constraints (arXiv:2212.01477)"
    - "Skydex existing gravitational-wave findings (no prior O4a+O4b sub-solar PBH entries)"
  result: "GW230529 recovered dead-on in the control band; zero astrophysical sub-solar compact binary mergers survive same-template spin consistency and 298.11 yr time-slide vetting."
reported_to: "not yet"
---

## Plain-language summary

Any merging black hole lighter than the Sun cannot form through ordinary stellar collapse and would point directly to primordial black holes formed in the early universe or exotic dark-sector compact objects. Searching 2,177.7 hours of public LIGO O4a and O4b data with 32,768 sub-solar waveform templates finds zero genuine mergers, bounding monochromatic primordial black holes to less than 1.4%–20.3% of dark matter between 0.20 and 1.30 solar masses.

## Introduction

Sub-solar compact binary inspirals remain in band for tens to hundreds of seconds, requiring dense template banks and long FFT windows that are computationally expensive in standard pipelines. We deployed a standalone native CUDA C++ matched-filter engine across 100% of public coincident GWOSC LIGO O4a+O4b strain to search the $0.20\text{–}1.30\,M_\odot$ primordial black hole regime with exact FP64 $\chi^2$ vetoing and end-to-end cryptographic shard verification.

## Methods

We evaluated `32,768` register-generated 3.5PN TaylorF2 templates ($m_1, m_2 \in [0.20, 1.50]\,M_\odot$, chirp mass $M_c \in [0.174, 1.30]\,M_\odot$, aligned spin $\chi \in \{-0.2, 0.0, +0.2\}$, plus a $M_c \in [1.30, 2.25]\,M_\odot$ BNS/NSBH control extension) on `131,072`-point 128 s segments ($f_s = 1024\text{ Hz}$, $f \in [45, 480]\text{ Hz}$, `68 s` unaliased chirp window) using a GPU median-of-31 Welch PSD, FP16 cuFFT (`221,157 FFTs/s/GPU` sustained across `10.30 billion` FFTs), and exact FP64 16-band Allen $\chi^2_r$. Before production, we verified exact numerical parity against an independent pure-Python FP64 (`complex128`) oracle on real O4a NSBH `GW230529` and four blind time-domain synthetic sub-solar injections (`0.25+0.25`, `0.40+0.40`, `0.60+0.80`, `0.90+1.10 M_sun`).

Across `630 / 630` dynamically scheduled shards (`2,520` 4,096 s pairs → `2,177.69 hr` = `0.2484 yr` clean coincident live time; `945.73 hr` O4a + `1,231.96 hr` O4b), every shard carried a unique blind 3.5PN canary signal for end-to-end pipeline verification (`630/648` first-pass verifications; `18` glitch/flat-segment shards auto-requeued and completed after moving canary injection to median-crest segments; `30` expired leases from one flaky-network node seamlessly reclaimed with zero lost shards). Coincidences required $|\Delta t| \le 15\text{ ms}$ and $|\Delta M_c|/M_c \le 1.5\%$, scored against `1,200` unphysical time slides (`298.11 yr` background, `1,630,581` background coincidences).

## Results

All 5/5 Phase-2 validation controls passed with `max |ΔSNR| = 0.0237σ` vs. the FP64 oracle: real O4a merger `GW230529` was recovered at `GPS 1369419318.742` (`M_c = 2.0279 M_sun`, `SNR = 11.0604`, `χ²_r = 0.918`, FP16 vs. FP32 `ΔSNR = 0.0013σ`), and all four blind PBH injections recovered cleanly (`0.0037σ–0.0237σ` parity).

In the full O4a+O4b sweep (`4.565M` clustered H1 and `4.686M` clustered L1 sub-solar triggers → `1,488` zero-lag coincidences; loudest 298.11 yr background coincidence `net_rwsnr = 10.6455`), only **one** zero-lag candidate had `FAR < 1 yr^-1`: Rank #1 at `GPS 1411937291.156` (`M_c = 0.6452 M_sun`, `net_rwsnr = 10.230`, `FAR = 0.238 yr^-1`, Poisson `p_null = 5.74%`). Independent FP64 same-template verification on the raw O4b HDF5 files decisively refuted it as an **opposite-spin Gaussian noise coincidence**: on H1's triggering template (`M_c = 0.64486`, $\chi = -0.2$), H1 gives `SNR = 6.410` while L1 yields `2.128` (noise); on L1's template (`M_c = 0.64550`, $\chi = +0.2$), L1 gives `SNR = 7.822` while H1 yields `2.048` (noise). Ranks `#2–#15` all have `FAR = 5.5–44.3 yr^-1` (several also exceeding the `10 ms` H1–L1 light-travel time).

| Sub-Solar Mass Bin | Rep. Equal Mass $m$ ($M_\odot$) | Chirp Mass $M_c$ ($M_\odot$) | Eff. SNR Frac. | Sense Range $D_{\text{sense}}$ (Mpc) | $\langle VT \rangle$ ($\text{Gpc}^3\,\text{yr}$) | $R_{90}$ ($\text{Gpc}^{-3}\,\text{yr}^{-1}$) | $f_{\text{PBH}}$ (90% C.L.) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `0.20–0.30 M_sun` | 0.25 | 0.2176 | 0.611 | 25.5 | $1.72 \times 10^{-5}$ | $< 1.34 \times 10^{5}$ | **< 20.3%** |
| `0.30–0.45 M_sun` | 0.37 | 0.3221 | 0.704 | 40.7 | $7.00 \times 10^{-5}$ | $< 3.29 \times 10^{4}$ | **< 9.7%** |
| `0.45–0.70 M_sun` | 0.57 | 0.4962 | 0.865 | 71.6 | $3.82 \times 10^{-4}$ | $< 6.03 \times 10^{3}$ | **< 3.8%** |
| `0.70–1.00 M_sun` | 0.85 | 0.7400 | 0.941 | 108.7 | $1.34 \times 10^{-3}$ | $< 1.72 \times 10^{3}$ | **< 2.0%** |
| `1.00–1.30 M_sun` | 1.15 | 1.0011 | 0.960 | 142.7 | $3.02 \times 10^{-3}$ | $< 7.62 \times 10^{2}$ | **< 1.4%** |

## Discussion

Key caveats: (1) our 68 s unaliased chirp window and $45\text{ Hz}$ lower cutoff capture 61.1%–96.0% of full-band optimal SNR (folded explicitly into the calibrated $D_{\text{sense}}$ and $\langle VT \rangle$ column above); (2) $f_{\text{PBH}}$ assumes a monochromatic PBH mass function and standard early-universe binary formation with cluster suppression $S_{\text{supp}} = 0.24$ (Raidal et al. 2019 / LVK O3b convention); and (3) enforcing exact same-spin consistency ($\Delta\chi = 0$) and $|\Delta t| \le 10.5\text{ ms}$ directly at coincidence time would prevent opposite-spin false alarms like Rank #1 from consuming background budget. Extending the search to O4c strain with longer 256 s segments down to $30\text{ Hz}$ and full-archive Monte Carlo injections would further tighten the $0.20\text{–}0.45\,M_\odot$ bounds.
