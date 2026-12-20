---
id: gwosc-o3a-highq-hm-bbh-null
name: Coherent Higher-Mode (2,2)+(3,3) GWOSC O3a High-Mass-Ratio BBH Search and Rate Bounds
short_description: '45.8-h O3a high-q (2,2)+(3,3) search: GW190814 & GW190412 recovered, 0/50 glitch FP, AUC=0.81, 0 missed BBHs'
claim: A coherent higher-mode (2,2)+(3,3) competing-model search across 45.81 h of GWOSC O3a H1+L1 strain (1,080 templates covering q=0.05–0.25, 400 time slides, 2.09 yr background) blindly recovers GW190814 (#1 in bulk L1+V1; 6.14 sigma (3,3) in H1+L1+V1; +8.26 held-out H1->L1 gain), GW190412, and GW190413_052954, achieves 0/50 real-glitch FP and blind TaylorT4+QNM ROC-AUC=0.810, and finds zero missed mergers at FAR<1 yr^-1, bounding R_90 = 130–31,177 Gpc^-3 yr^-1 across m_1=20–65 M_sun and q=0.06–0.24.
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
- Compact binary stars
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/gwosc-o3a-highq-hm-bbh-null/figure.webp
  figure_caption: (a) 400-slide O3a H1+L1 empirical background FAR (2.09 yr; FAR=1 yr^-1 at rho_HM,rank=11.04) vs. all 55 zero-lag H1+L1 triggers, marking glitch-vetoed NOVEL_01/02, cleanest fluctuation NOVEL_03 (FAR=64.8 yr^-1), blind GW190412/GW190413_052954 recoveries, and GW190814 (L1+V1 bulk #1 and 3-det H1+L1+V1). (b) Independent constant-Q time-frequency forensics contrasting GW190814's upward L1 chirp (Q_pk=36.1, Delta rho^2_33=28.4 indep / 37.7 3-det) against NOVEL_01's vertical single-detector H1 glitch (Q_H1=1,209, Q_L1=10.0, chi^2_r=32.9). (c) Calibrated raw-strain 90% CL rate upper-limit surface R_90=2.303/<VT> across m_1=20–65 M_sun and q=0.06–0.24 annotated with median (3,3) power.
summary_rows:
- label: observing run
  value: LIGO-Virgo O3a (GWTC-2 / 2.1 / 4-OGC / IAS-HM)
- label: live exposure
  value: 45.81 h CAT1 (45.75 h CAT2) H1+L1 across 50 chunks
- label: excluded catalog
  value: 77 unique O3a events across 10 catalogs (5 in stretches)
- label: positive benchmark
  value: Blind recovery of GW190814 (#1 L1+V1; 6.14 sigma (3,3)), GW190412, GW190413_052954
- label: glitch benchmark
  value: 0/50 (0.0%) real O3a off-catalog glitch FP
- label: blinded challenge
  value: 14/20 TPR, 7/20 FPR (all rho<=7.36), 0/10 real-glitch FP, ROC-AUC=0.810
- label: missed mergers
  value: 0 (FAR < 1 yr^-1, rho_HM,rank >= 11.04)
- label: best rate limit
  value: R_90 < 130 Gpc^-3 yr^-1 (m_1=65 M_sun, q=0.24)
reproduce:
  command: python3 findings/code/gwosc-o3a-highq-hm-bbh-null/reproduce.py
  files:
  - path: findings/code/gwosc-o3a-highq-hm-bbh-null/reproduce.py
    label: Pure-stdlib offline verifier for O3a exposure, recoveries, FAR, blind challenge, perturbations, sealed bundle, and R_90 bounds
  - path: findings/code/gwosc-o3a-highq-hm-bbh-null/o3a_segments_summary.json
    label: O3a CAT1/CAT2 live-time, Stretch A/B GPS windows, 77-event catalog exclusion, bank, and validation summary
  - path: findings/code/gwosc-o3a-highq-hm-bbh-null/benchmarks_and_triggers.csv
    label: Competing-model M0-M4 metrics and independent constant-Q/harmonic forensics for 5 O3a benchmarks and top 10 novel triggers
  - path: findings/code/gwosc-o3a-highq-hm-bbh-null/vt_upper_limits.csv
    label: 320 raw-strain injection efficiencies, <VT>, 90% CL rate upper limits R_90, and median (3,3) power across 16 (m_1, q) bins
  - path: findings/code/gwosc-o3a-highq-hm-bbh-null/modeling_experiment.json
    label: Sealed modeling-experiment/v1 verification bundle (audit verdict pass, 0 vetoes, 0.0 leakage)
  data_inputs: GWOSC O3a_4KHZ_R1 public 4 kHz HDF5 strain (doi:10.7935/nfnt-hm34) across 50 H1+L1 chunks (plus 5 V1 chunks) in Stretch A (GPS 1239068672–1239203840) and Stretch B (GPS 1249779712–1249886208), plus the GWOSC GW190814 v3 H1 event cutout audited separately.
credit:
  observed_by: LIGO Scientific and Virgo Collaborations (GWOSC O3a_4KHZ_R1 public strain release)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: Gravitational Wave Open Science Center (GWOSC)
  release: O3a_4KHZ_R1 (doi:10.7935/nfnt-hm34), 2 O3a stretches across April and August 2019 (GPS 1239068672–1239203840 and 1249779712–1249886208)
  usage_rules: Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summary tables, figures, and verification receipts only.
known_check:
  date: '2026-12-19'
  sources:
  - GWTC-2, GWTC-2.1 confident/marginal/auxiliary, O3_Discovery_Papers, and O3_IMBH_marginal (GWOSC Event Portal)
  - 4-OGC confident and subthreshold catalogs (4OGC_top.txt, 4OGC_sub30.txt)
  - IAS O3a and IAS higher-harmonics O3a catalogs (IAS-O3a, arXiv:2312.06631)
  - Prior Skydex Hunt entries (O3b, O4a, O4b, and O4c searches — strictly disjoint observing runs)
  result: Zero temporal overlap with prior O3b/O4 entries; 77 unique published O3a events across 10 catalogs excluded; zero uncataloged high-mass-ratio mergers survive above FAR < 1 yr^-1.
---

## Evidence

We searched **45.81 hours (`CAT1`, `164,913 s`; `45.75 h CAT2`)** of public LIGO–Virgo **O3a** strain (`O3a_4KHZ_R1`, `doi:10.7935/nfnt-hm34`) across 50 coincident `H1+L1` 4096-s chunks in two stretches: April 2019 (`GPS 1239068672–1239203840`, `25.52 h`) and August 2019 (`GPS 1249779712–1249886208`, `20.29 h`), disjoint from prior O3b and O4 searches. All **77 unique published O3a events** merged across 10 catalogs (`GWTC-2`, `GWTC-2.1`, `O3_Discovery_Papers`, `O3_IMBH_marginal`, `4-OGC`, `IAS-O3a`, `IAS-HM-O3a`) were excluded, with five in-stretch events retained as blind benchmarks.

A **1,080-template** coherent `(2,2)+(3,3)` matched filter (`768` asymmetric templates spanning `q = 0.05–0.25`, `m_1 = 15–65 M_sun`, `m_2 = 2–12 M_sun`, plus `156` overlap and `156` symmetric anchors) screened every chunk with orthogonalized `(3,3)` projection, Allen `chi^2_r` reweighting, and **400 time slides (`2.09 yr` background)**. Benchmarks and top triggers underwent continuous competing-model evaluation (`M0` noise, `M1` single-detector glitch / incoherent blip / scattered-light arch, `M2` `(2,2)`-only chirp, `M3` `(2,2)+(3,3)` chirp, `M4` slide `FAR`), bidirectional `H1 <-> L1` transfer, 7-configuration PSD/band/bound perturbations, a 6-fold leakage sentinel (`max_abs_delta = 0.0`), and independent time-domain `TaylorT4`+`QNM` constant-`Q` forensics.

## Measured

- **Blind O3a benchmarks:** In bulk `L1+V1` data (`H1` non-observing in bulk O3a), `GW190814` ranked **#1 loudest** (`rho_HM,rank = 10.85` vs. 400-slide max `10.58`; continuous `12.44`). Adding the separate `H1` cutout (`H1+L1+V1`) gave `rho_HM,rank = 12.91`, coherent `(3,3)` `Delta rho^2_33 = 37.68` (`6.14 sigma`), `Delta ln B = +30.84`, **7/7** perturbation wins with zero bound hits, independent time-domain `Delta rho^2_33 = 28.42` (`L1` upward chirp `Q_pk = 36.1`), and bidirectional transfer gains over `(2,2)`-only (`+8.26 Delta log L` `H1 -> L1`, `+0.12` `L1 -> H1`, sky coherence `0.9996`). Both `GW190412` (`rho = 8.42`, independent `Delta rho^2_33 = 12.60`, passing forensics) and `GW190413_052954` (`rho = 7.54`, passing `M3`) were blindly recovered in `H1+L1`.
- **Uncataloged search and real glitches:** Across 55 zero-lag `H1+L1` triggers (`53` uncataloged), **zero** exceeded `FAR < 1 yr^-1` (`rho_HM,rank >= 11.04`; slide max `11.48`). The loudest uncataloged triggers, `NOVEL_01` (`rho = 9.91`, `FAR = 4.07 yr^-1`) and `NOVEL_02` (`rho = 8.91`, `FAR = 17.5 yr^-1`), were vetoed as single-detector `H1` glitches (`chi^2_r = 32.9` and `25,927`, `Delta ln B = -2,706` and `-2.54e6`, `Q_H1 = 1,209` and `27,100` vs. `Q_L1 = 10.0` and `13.1`). The cleanest fluctuation, `NOVEL_03` (`rho = 8.32`, `FAR = 64.8 yr^-1`, `p_astro = 0.19`), failed time-delay forensics (`dt = -17.1 ms`). On **50 real O3a glitches**, false positives were **0/50 (0.0%)**.
- **Blinded independent-generator challenge:** Across 40 shuffled real-noise snippets (`20` `TaylorT4`+`QNM` asymmetric injections + `20` real glitches, noise, and synthetic bursts, frozen pre-unblinding), the engine scored **ROC-AUC = 0.810**, **14/20 (70%) TPR**, **0/10 (0%) real-glitch FPR**, and **7/20 (35%) total FPR** (4 noise fluctuations and 3 bursts, all at `rho_HM,rank <= 7.36`, far below `11.04`).

| `m_1` (`M_sun`) | `q=0.06` (`R_90`) | `q=0.10` (`R_90`) | `q=0.16` (`R_90`) | `q=0.24` (`R_90`) |
| ---: | ---: | ---: | ---: | ---: |
| 20 | Unconstr. (`0/20`) | 25,933 | 15,264 | 9,814 |
| 35 | 31,177 | 5,857 | 3,521 | 533 |
| 50 | 1,970 | 752 | 344 | 262 |
| 65 | 805 | 350 | 267 | 130 |

## Inferred

Injecting **320 isotropic `(2,2)+(3,3)` signals** into real O3a `H1+L1` noise across a 4x4 `(m_1, q)` grid under Planck18 flat `LambdaCDM` (`H_0 = 67.4 km s^-1 Mpc^-1`, `Omega_m = 0.315`) at `FAR = 1 yr^-1` (`rho_HM,rank >= 11.04`) recovers `135/320` (`134/320` `(2,2)`-only; separation `15.28 sigma`). With zero missed mergers, 90% CL Poisson upper limits (`R_90 = 2.303 / <VT>`, `Gpc^-3 yr^-1`) tighten from `31,177` at `(35 M_sun, q = 0.06)` to **`130 Gpc^-3 yr^-1`** at `(65 M_sun, q = 0.24)`, while `(20 M_sun, q = 0.06)` remains unconstrained (`0/20`).

## Confidence

High for the null result (`0` candidates at `FAR < 1 yr^-1`), glitch rejection (`0/50` real glitches, `0/10` blind real glitches, `0.0` leakage, modeling audit verdict `pass`, `0` vetoes), and `<VT>` bounds. We document an explicit sim-to-real gap (`Delta TPR = +0.10`, `Delta FPR = -0.35`): the stationary-phase approximant over-penalizes late-merger `chi^2_r` on loud high-mass signals like `GW190412` (`chi^2_L1 = 4.0`, `Delta ln B = -3.7`), replicated on `6/20` blind `TaylorT4` positives.

## Left out

- **Catalog events outside core bank:** Near-equal-mass `GW190413_134308` (`51.3+30.4 M_sun`) and IAS-O3a-only `GW190814_192009` (`SNR = 7.96`) missed the blind bulk scan, though targeted `M3` recovered `GW190814_192009` (`Delta ln B = +4.08`).
- **Scope:** The remaining ~98 days of O3a live time, modes beyond `(3,3)`, precession/eccentricity, and single-detector triggers were excluded.

## Open questions

Replacing the stationary-phase approximant with full inspiral-merger-ringdown higher-mode templates (`IMRPhenomXHM` / `SEOBNRv5HM`) across all O3a `H1+L1+V1` live time would remove the late-merger `chi^2_r` penalty on `GW190412` and push asymmetric rate bounds below `5 Gpc^-3 yr^-1`.

## Reproduce

Run `python3 findings/code/gwosc-o3a-highq-hm-bbh-null/reproduce.py` (Python 3 stdlib, offline) to verify the sealed modeling experiment, O3a exposure and catalog exclusions, `FAR = 1 yr^-1` threshold, `GW190814` and `GW190412` benchmarks, glitch rejection, blind challenge metrics, and all 16 `<VT>` / `R_90` rate limits (`O3a_4KHZ_R1`, `doi:10.7935/nfnt-hm34`).

## Corrections

None yet.
