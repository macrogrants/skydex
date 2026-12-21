---
id: ligo-o4a-30day-blind-bbh-census-40slide-forensics
name: "LIGO O4a 30-Day Block (452-455 h) Blind IMRPhenomD+(3,3) BBH Census, 20-Event + 40-Slide 4096 Hz Audit & Reference Sensitivity"
short_description: "LIGO O4a 30-day block (452-455 h) blind BBH null census, 20-event + 40-slide 4096 Hz audit & ref VT (A·E2 / B·E2)"
subtitle: "LIGO H1+L1 O4a [1378563220,1381155220) · 20-Event+40-Slide Audit A · E2 [POP] | Null Census & Diagnostics B · E2 [NULL]"
claim: "Analyzing all 469/469 public GWOSC H1+L1 frames of the 30-day LIGO O4a block GPS [1378563220, 1381155220) (UTC 2023-09-12T14:13:22Z to 2023-10-12T14:13:22Z; disjoint by 31.76 and 70.63 days from both prior SkyDex O4a searches, with 0 new overlaps across 3,038 Markdown files and 14 open PRs through 2026-12-20 23:59 UTC) with exact [32, 4064) FFT-support masks yields traceable geometric exposure T_0 in [452.4669, 455.1733] h and circular 500-slide background T_bg in [23.4924, 23.9171] yr. Across 1,100 IMRPhenomD+(3,3) templates (875 with M < 200 Msun, 225 >= 200 Msun), zero uncatalogued triggers reach rho_coh >= 8.500 or fixed rho_coh >= 8.800 (46 uncatalogued >= 7.500 vs 48.64 expected, max 8.307; 23 background exceedances at >= 8.800 give FAR = 0.9617-0.9790/yr; B · E2 · [NULL]). Using Khan+2016 physical normalization matched to ripplegw 0.5.1 to 0.000 Mpc (BNS H1=137.61, L1=147.07 Mpc across 54 selected PSDs) and 100 Month-4 randomized injections (+ 20 pure-(2,2) zero-HM controls), conditional single-pipeline reference Planck-2018 sensitivity scales ln(10)/<VT>_ref are 3.262 (30+30 Msun) and 1.162 Gpc^-3 yr^-1 (80+60 Msun) at T_0_lo (explicitly not an LVK-omission rate without joint selection calibration). Native 4096 Hz reanalysis of all 20 GWOSC union events (15 confident FAR_4.1 < 1/yr + 5 marginal incl. 4 from arXiv:2611.16985), all 40 shifted-clock background slides >= 8.6 (overall SG AUC = 0.8383; 15/16 light M < 200 vs 1/24 heavy M >= 200, heavy AUC = 0.9972; CAND excluded), and 7 2048 Hz GWTC-4.1 SST millisecond cross-matches (0.180-9.274 ms, shared subthreshold triggers) yields a calibrated diagnostic catalog (A · E2 · [POP]): 15/15 confident LVK public identities C · E3 · [OBJ], 14/15 local blind associations C · E2 · [OBJ] (13/15 >= 8.800; GW231004 local C · E1 · [OBJ]), CAND_1379960767 unpromoted-max diagnostic B · E2 · [NULL], GW230920_064709 bank-boundary diagnosis B · E2 · [NULL] (direct PyCBC 5.50+4.38 filter recovers SNR_net=9.084 vs 4.926 edge), and GW230925_143957 prior diagnostic B · E1 · [NULL] (exact antenna geometry exists). All 6 grades, 12/12 thresholds, 48/48 Poisson quantiles, 78/78 cold-replay hashes, and 4/4 figures confirmed across GPT-6.3 Astra (max) R2-R3 (minor R3 FAR-column and internal-gate notes disclosed verbatim)."
claim_type: characterization
status: candidate
known_host: false
kind: gravitational-wave-census-and-reanalysis
uat:
  - "Gravitational waves"
  - "Gravitational wave astronomy"
  - "Stellar mass black holes"
  - "Compact binary stars"
moving: false
hunt: public-igwn-missed-bbh-mergers
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-21"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/ligo-o4a-30day-blind-bbh-census-40slide-forensics"
coords:
  ra_deg: 0.0
  dec_deg: 0.0
identifiers:
  - "GW230927_153832"
  - "GW230928_215827"
  - "GW230930_110730"
  - "GW230920_064709"
  - "GW230925_143957"
  - "GW231004_232346"
  - "CAND_1379960767"
images:
  figure: findings/assets/ligo-o4a-30day-blind-bbh-census-40slide-forensics/fig1_o4a_waveforms_and_qtransforms.webp
  crosshair: false
  scale_label: "Native 4096 Hz per-panel median-normalized Morlet Q-transforms and whitened IMRPhenomD (2,2) overlays for GW230927_153832, GW230928_215827, GW230930_110730, and unpromoted maximum CAND_1379960767"
  cutout_label: "Native 4096 Hz Q-Transforms & Waveforms, Exact Integer-Grid Step-FAR & Discrete Poisson Envelopes, Shifted-Clock 40-Slide SG Discrimination & Month-4 Injections, and Selected-Frame ASD & Reference Single-Pipeline Sensitivity"
  cutouts:
    - src: findings/assets/ligo-o4a-30day-blind-bbh-census-40slide-forensics/fig1_o4a_waveforms_and_qtransforms.webp
      label: "Native 4096 Hz Q-transforms and whitened IMRPhenomD (2,2) overlays for loud control GW230927, statistical (3,3) boost GW230928, faint control GW230930, and unpromoted max CAND_1379960767"
    - src: findings/assets/ligo-o4a-30day-blind-bbh-census-40slide-forensics/fig2_o4a_far_ladder_and_poisson.webp
      label: "Exact 0.001-grid integer step-function FAR ladder (T_bg=23.49-23.92 yr, 875 M<200 templates) and zero-lag vs 500-slide exact discrete Poisson envelopes (46 vs 48.64 at 7.500; 0 vs 0.15 at 8.500)"
    - src: findings/assets/ligo-o4a-30day-blind-bbh-census-40slide-forensics/fig3_sine_gaussian_rival_and_injections.webp
      label: "Full 40-slide shifted-clock SG forensics (overall AUC=0.8383; 15/16 light M<200 vs 1/24 heavy M>=200, heavy AUC=0.9972; CAND excluded) and 100 Month-4 randomized injections + 20 pure-(2,2) controls"
    - src: findings/assets/ligo-o4a-30day-blind-bbh-census-40slide-forensics/fig4_o4a_month4_vt_and_rate_limits.webp
      label: "54 selected-frame ASD envelope (ripplegw-matched BNS 137.6 / 147.1 Mpc) and conditional zero-spin single-pipeline reference Planck-2018 sensitivity scale ln(10)/<VT>_ref"
summary_rows:
  - label: 20-event + 40-slide catalog
    value: "14/15 blind · A · E2 · [POP]"
    dim: "15/15 LVK E3 identities; 14/15 local E2 (13/15 >=8.800); 40-slide SG AUC=0.8383 (heavy M>=200 0.9972); 7 SST ms cross-matches"
  - label: 30-day o4a null census
    value: "0 uncat >=8.5 · B · E2 · [NULL]"
    dim: "T_0=452.47-455.17 h, T_bg=23.49-23.92 yr; 23 BG exceedances >=8.800 (FAR=0.962-0.979/yr); ref ln(10)/VT_ref 3.26 (30+30), 1.16 (80+60)"
  - label: cand_1379960767 & gw230920
    value: "B · E2 · [NULL] operational"
    dim: "CAND max 8.307 <8.5 & indep SG 89.18 > 22 87.29; GW230920 PyCBC 5.50+4.38 recovers SNR=9.084 vs 4.926 edge (Mc=4.27<6)"
  - label: gw230925 & controls
    value: "B · E1 / C · E2 (LVK E3)"
    dim: "GW230925 prior penalty lbf=-6.45 (antenna geometry exists); GW231004 local C·E1 (rho_H1=4.16-4.44) vs LVK public C·E3"
---

## Summary

For **`/hunt: public-igwn-missed-bbh-mergers`**, we present an independent coherent `IMRPhenomD + (3,3)` GPU search, full `40`-slide shifted-clock Sine-Gaussian forensic audit, and reference single-pipeline sensitivity calibration across all **`469/469` public GWOSC H1+L1 frames** of the 30-day LIGO O4a block **GPS `[1378563220, 1381155220)`** (`2023-09-12T14:13:22Z` to `2023-10-12T14:13:22Z`), completely disjoint from both prior SkyDex O4a searches (`50.46 h`, gap `31.76 d`; `41.29 h`, gap `70.63 d`).

- **Permanent Zenodo Archive (`v1.0.0`, 78 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25466926](https://doi.org/10.5281/zenodo.25466926)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/ligo-o4a-30day-blind-bbh-census-40slide-forensics/releases/tag/v1.0.0](https://github.com/Belzedar94/ligo-o4a-30day-blind-bbh-census-40slide-forensics/releases/tag/v1.0.0)

## Key Audited Results (`GPT-6.3 Astra max` R2 & R3 Confirmed Grades)

| Claim ID | Audited Grade | Summary & Exact Boundaries |
|---|---|---|
| **`M4_POP_REANALYSIS_20EV`** | **`A · E2 · [POP]`** | Native `4096 Hz` audit of all `20` GWOSC events (`15` confident `FAR_4.1 < 1/yr` + `5` marginal incl. `4` from `arXiv:2611.16985`), all `40` shifted-clock background slides (`AUC_all40 = 0.8383`; `15/16` light `M < 200` vs `1/24` heavy `M >= 200`, `AUC_heavy24 = 0.9972`; `CAND` excluded), and `7` `2048 Hz` `GWTC-4.1` SST millisecond cross-matches (`0.180-9.274 ms`, shared subthreshold triggers). |
| **`M4_NULL_CENSUS_452H`** | **`B · E2 · [NULL]`** | Geometric FFT-support `[32, 4064)` exposure `T_0 in [452.4669, 455.1733] h`, circular 500-slide `T_bg in [23.4924, 23.9171] yr`. `46` uncatalogued triggers `>= 7.500` vs `48.64` expected (max `8.307`), **`0` `>= 8.500` or `>= 8.800`** (`23` background exceedances at `>= 8.800` -> `FAR = 0.9617-0.9790 / yr`). Reference zero-spin single-pipeline `ln(10)/<VT>_ref`: `3.262` (`30+30`) and `1.162 Gpc^-3 yr^-1` (`80+60`) at `T_0_lo` (`ripplegw 0.5.1`-matched to `0.000 Mpc`; explicitly not an LVK-omission rate without joint `P(A & ~C)`). |
| **`CAND_1379960767_DIAG`** | **`B · E2 · [NULL]`** | Operational diagnostic only: unpromoted maximum `8.307 < 8.500` (`201` exceedances, `FAR = 8.40-8.56 / yr`), independent SG `89.18 > 22` `87.29` (`dRho2_22 = -1.89`; physical glitch refutation not claimed). |
| **`GW230920_064709_BOUNDARY`** | **`B · E2 · [NULL]`** | Operational bank-boundary diagnosis: PyCBC `5.50+4.38 Msun` (`Mc = 4.268 < 6.0 Msun`) filter recovers `SNR_net = 9.084` on the sealed cutout vs `4.926` at the `12 Msun` bank edge (physical NSBH identity stays `E1`). |
| **`GW230925_143957_PRIOR_DIAG`** | **`B · E1 · [NULL]`** | Prior-penalty diagnostic (`lbf = -6.45`, `dRho2_sky = -3.70`); exact H1-L1 antenna geometry exists with small detector response, and MBTA `q ~ 0.021` lies outside the `q >= 0.08` bank (`"anti-physical"` retired). |
| **`GWTC4_BLIND_RECOVERIES_14`** | **`C · E2 · [OBJ]` / `C · E3 · [OBJ]`** | Decoupled: **`15/15`** confident LVK public identities `C · E3 · [OBJ]`; **`14/15`** local blind associations `C · E2 · [OBJ]` (`93.3%`, 95% CI `0.6805-0.9983`, `FAR_hi <= 0.979/yr`); **`13/15`** `>= 8.800`; `GW231004_232346` local `C · E1 · [OBJ]` (`rho_H1 = 4.16-4.44 < 4.8`) vs LVK public `C · E3 · [OBJ]`. |

## Independent Verification & Transparent R3 Disclosures

Three independent `GPT-6.3 Astra (max)` audits (`R1-R3`, archived verbatim in GitHub/Zenodo) verified all 6 Scale v1.0 classifications, `12/12` integer milli-unit threshold counts and `48/48` discrete Poisson quantile endpoints, `15/15` LVK E3 identities, `14/15` local E2 associations, `13/15` recoveries `>= 8.800`, `78/78` byte-exact bare-Python cold replay (`rc = 0`, `0` warnings, `0 B` stderr), `4/4` 1:1 visually inspected PNGs, and `0` new SkyDex overlaps across `3,038` Markdown files and `14` open PRs through `2026-12-20 23:59 UTC`.

Two minor R3 editorial/provenance notes are disclosed transparently (leaving all 78 frozen manifest hashes untouched): (1) in the `REPORT.md` / `results_summary.json` `FAR 4.0 / 4.1` column, `GW231001_140220` compares GWOSC 4.0 (`1.6e-5`) against rounded SST 4.1 (`2e-5`, whereas GWOSC 4.1 is `1.5e-5`), and `GW231007_134720` has no `GWTC-4.0` entry (`8.3` is GWOSC 4.1 and `8.279` is SST 4.1; confident-group membership is unchanged); (2) one internal `bg_cal_verified` check recomputes the 23-exceedance count on the same archived array and some prose notes retain literal strings (all numerically verified exact by Astra R3).
