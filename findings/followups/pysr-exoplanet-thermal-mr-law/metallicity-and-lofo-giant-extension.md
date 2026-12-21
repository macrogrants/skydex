---
parent: pysr-exoplanet-thermal-mr-law
id: metallicity-and-lofo-giant-extension
title: Exploratory Hand-Added Host-Metallicity Extension to C=13 and 5-Survey Giant-Planet LOFO Benchmark
kind: follow-up
author: Joshua Wolk (@WoshuaJolk)
date: 2026-12-20
summary: Adding a hand-built giant-planet [Fe/H] term to C=13 modestly reduces giant RMSE across 4 non-TESS LOFO surveys (0.0652 to 0.0639 dex, p=0.007) and the post-opening TESS check (0.0798 to 0.0783 dex, perm p=0.004), while benchmarking giant-only envelope-weighted models.
reproduce:
  command: python3 findings/followups/pysr-exoplanet-thermal-mr-law/code/metallicity-and-lofo-giant-extension/run_metallicity_lofo_extension.py --data-dir ./exo_parent_data --out-dir findings/followups/pysr-exoplanet-thermal-mr-law/code/metallicity-and-lofo-giant-extension
  files:
    - path: findings/followups/pysr-exoplanet-thermal-mr-law/code/metallicity-and-lofo-giant-extension/run_metallicity_lofo_extension.py
      label: Auto-downloading NASA ps pipeline, 4-form non-TESS CV selection, 5-survey LOFO benchmark, and frozen 2026-12-20 checkpoint
    - path: findings/followups/pysr-exoplanet-thermal-mr-law/code/metallicity-and-lofo-giant-extension/c13_metallicity_cv.csv
      label: Non-TESS 5-fold CV comparison of four hand-added metallicity forms on C13_tau and C13_logS
    - path: findings/followups/pysr-exoplanet-thermal-mr-law/code/metallicity-and-lofo-giant-extension/lofo_unified_giants.csv
      label: 5-survey Leave-One-Facility-Out (LOFO) giant RMSE and sMAD across 8 models (N = 669)
    - path: findings/followups/pysr-exoplanet-thermal-mr-law/code/metallicity-and-lofo-giant-extension/summary_followup.json
      label: Paired bootstrap 95% CIs, [Fe/H] permutation p-values, and frozen 2026-12-20 parameters for future blind tests
  data_inputs: "Public NASA Exoplanet Archive Planetary Systems table (`ps`, default_flag=1, tran_flag=1, rv_flag=1 or ttv_flag=1, pl_bmassprov='Mass'; N = 1,019 all-mass, N = 669 giants >= 0.10 M_J)."
images:
  figure: findings/followups/pysr-exoplanet-thermal-mr-law/assets/metallicity-and-lofo-giant-extension/lofo_metallicity_figure.webp
  figure_caption: "Exploratory giant-planet metallicity extension and 5-survey LOFO check: (A) held-out giant RMSE across 5 discovery facilities comparing Weiss+13 (150 M_E split), base C13_tau, C13_tau + hand-added giant [Fe/H], and post-hoc giant-only Env-M9b-Z1; (B) base C13_tau giant residuals vs. host [Fe/H] showing the negative contraction slope and stripped TESS hot-Neptune cores."
evidence:
  - label: Extension (hand-added)
    value: "C13_tau + c*[Fe/H]*(M>=0.1 M_J), c = −0.0488 dex/dex (chosen by non-TESS 5-fold CV)"
  - label: Non-TESS 5-fold CV (N=398 giants)
    value: "0.0639 → 0.0630 dex (ΔRMSE = −0.0008 [−0.0017, −0.0000], p = 0.022; sMAD unchanged)"
  - label: 4-survey Non-TESS LOFO (N=398)
    value: "C13_tau+Ext2 0.0639 vs base 0.0652 (p = 0.007) vs Weiss+13 split 0.0743 (p < 10⁻⁴)"
  - label: TESS check (N=271, NOT blind)
    value: "0.0798 → 0.0783 dex (ΔRMSE = −0.0015, p = 0.0008; [Fe/H] perm p = 0.0040)"
  - label: Giant-only models (post-hoc)
    value: "Env-M9b-Z1 0.0576 dex on 4 non-TESS surveys, 0.0943 dex on TESS check (0.0747 pooled)"
  - label: Frozen blind checkpoint
    value: "2026-12-20 all-data fits saved in summary_followup.json for post-2026-12-20 confirmations"
---

## Exploratory Metallicity Extension (Added by Hand)

Using the exact parent `ps` dynamical sample ($N = 1,019$ all-mass planets; $N = 669$ giants $M_p \ge 0.10\,M_J = 31.78\,M_\oplus$), we tested four **hand-added** 1-parameter host-metallicity extensions on top of the all-mass temperature and insolation versions of `C=13` (`C13_tau` and `C13_logS`), selecting strictly via **non-TESS 5-fold host-grouped CV** ($N = 549$ all-mass, $N = 398$ giants). Because TESS had already been opened during parent evaluation and parallel giant-planet explorations, all TESS scores are reported strictly as a **post-opening check**, not a blind test.

- **Selected form on non-TESS CV (`Ext2`):** $\log_{10}(R_p/R_\oplus) = \tanh[a(m^3 + \log_{10} P)] + b\,\tau + c\,[\mathrm{Fe/H}]_*\,\mathbf{1}_{M_p \ge 0.1\,M_J}$, with $a = 0.1926$, $b = 0.1001$, and $c = -0.0488\text{ dex/dex}$ (for `C13_logS`: $a = 0.1863$, $b = 0.0539$, $c = -0.0576\text{ dex/dex}$). A global linear term (`Ext1`) is diluted ($c = -0.0156$) because sub-giant planets do not share the negative heavy-element contraction slope of gas giants, while mass-weighted (`Ext3`) and log-ratio core-dilution (`Ext4`) terms score slightly worse on non-TESS CV (`0.0634` and `0.0638` vs. `0.0630 dex`).
- **Magnitude and significance:** Adding `Ext2` yields a real, physically signed contraction around metal-rich hosts, but the gain is **modest** (`~0.001–0.002 dex` in RMSE, non-significant in sMAD). On non-TESS 5-fold giant CV ($N=398$), `C13_tau` moves from `0.0639` to `0.0630 dex` ($\Delta\mathrm{RMSE} = -0.0008\text{ dex}$, $p = 0.0215$; `C13_logS`: `0.0678 → 0.0668 dex`, $p = 0.0232$), while leaving all-mass CV intact (`0.0940 → 0.0939 dex`). On the post-opening TESS giant check ($N=271$), `C13_tau + Ext2` moves from `0.0798` to `0.0783 dex` ($\Delta\mathrm{RMSE} = -0.0015\text{ dex}$, $p = 0.0008$; 1,000-draw host-$[\mathrm{Fe/H}]_*$ permutation $p = 0.0040$; `C13_logS + Ext2`: `0.0809 → 0.0789 dex`, permutation $p = 0.0030$).

## Unified 5-Survey Leave-One-Facility-Out (LOFO) Benchmark on Giants

Grouping all $N = 669$ `ps` giants into five discovery-facility folds (fitting each model strictly on the four remaining groups with strict host-star exclusion; all-mass `ps` training for `Weiss+13` and `C=13` models, giant-only training for `M9b-Z1`, post-hoc `Env-M9b-Z1`, and `Hyp2`):

| Held-Out Facility | $N$ | Weiss+13 ($150\,M_\oplus$ split) | `C13_logS` (2p) | `C13_logS+Ext2` (3p) | `C13_tau` (2p) | `C13_tau+Ext2` (3p) | `M9b-Z1` (2p, giant) | `Env-M9b-Z1` (2p, post-hoc) | `Hyp2` (2p, giant) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TESS *(post-opening check)* | 271 | 0.0859 | 0.0809 | 0.0789 | 0.0798 | **0.0783** | 0.1005 | 0.0943 | 0.1008 |
| WASP | 125 | 0.0717 | 0.0641 | 0.0654 | 0.0596 | 0.0604 | **0.0495** | 0.0532 | 0.0497 |
| HATNet/HATSouth | 102 | 0.0682 | 0.0682 | 0.0657 | 0.0646 | 0.0629 | 0.0570 | **0.0551** | 0.0573 |
| Kepler/K2 | 73 | 0.0852 | 0.0749 | 0.0718 | 0.0721 | **0.0693** | 0.0713 | 0.0701 | 0.0720 |
| CoRoT/NGTS/KELT/Other | 98 | 0.0748 | 0.0712 | 0.0689 | 0.0670 | 0.0650 | 0.0565 | **0.0552** | 0.0569 |
| **Pooled 4 Non-TESS** | **398** | 0.0743 | 0.0690 | 0.0676 | 0.0652 | 0.0639 | **0.0576** | **0.0576** | 0.0580 |
| **Pooled All 5** *(incl. TESS)* | **669** | 0.0792 | 0.0741 | 0.0724 | 0.0715 | **0.0701** | 0.0779 | 0.0747 | 0.0782 |

## Caveats & Frozen Post-2026-12-20 Blind Checkpoint

- **Regime trade-off:** `C13_tau + Ext2` improves over base `C13_tau` in 4 of 5 facilities (`0.0652 → 0.0639 dex` across 4 non-TESS surveys, $p = 0.0071$; `0.0715 → 0.0701 dex` pooled across all 5, $p < 10^{-4}$) and beats Weiss+13 ($150\,M_\oplus$ split) in every facility (`-0.0104 dex` non-TESS, $p < 10^{-4}$). Giant-only models with mass-dependent inflation (`M9b-Z1`, `Env-M9b-Z1`, `Hyp2`) are tighter on the 4 non-TESS ground/Kepler surveys (`0.0576–0.0580 dex`) but incur larger log-space errors on TESS (`0.0943–0.1008 dex`), driven heavily by ultra-dense stripped hot-Neptune desert cores (`TOI-332 b`, `TOI-1853 b`) where all-mass `C=13` anchors the low-mass transition.
- **Post-hoc caution:** Both `Ext2` and envelope-weighted `Env-M9b-Z1` (which dampens thermal inflation by $f_{\mathrm{env}} = M_p/(M_p + M_{c,0} 10^{[\mathrm{Fe/H}]_*})$ in response to stripped TESS cores) were formulated after inspecting TESS residuals. Fitted core-mass parameters are model-dependent (not universal constants). Full-snapshot (`2026-12-20`) frozen parameters are saved in `summary_followup.json` (`C13_tau + Ext2`: $a=0.18949$, $b=0.09962$, $c=-0.06112$; `Env-M9b-Z1`: $M_{c,0}=0.05837\,M_J$, $T_0=1267.4\text{ K}$) for a genuinely blind test on post-2026-12-20 TESS/PLATO/NGTS dynamical-mass confirmations.
