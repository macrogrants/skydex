---
id: ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit
name: Six-Model DECam LS-DR10 × Gaia DR4 Southern Cold-Stream Subhalo Audit & Calibrated Null
short_description: 'Six-model LS-DR10 & Gaia DR4 audit of 9 Southern streams: AAU recovered, 0/12 real FPs, 0/6 fresh target hits'
claim: A continuous 2D six-model audit across 9,672,137 catalog rows (4,742,305 DECam Legacy Survey DR10 South PSF stars to r <= 23.4 across 95 sweep bricks with median 5-sigma depth r = 24.5-25.1, plus 4,929,832 ESA Gaia DR4 stars including 30,789 G <= 12 bright-star masks) spanning three published Southern controls (ATLAS-Aliqa Uma, Jhelum, Phoenix) and six fresh deep-DECam target streams (Jet, Elqui, Orinoco, Ravi, Wambelong—all five untouched on Skydex—plus Indus's first sub-Gaia MSTO audit; 94.0 deg = 39.70 kpc total) pits localized subhalo track kinks, density gaps with epicyclic shoulders, and off-track spurs against equally optimized smooth, survey-completeness/dust/bright-star, and off-CMD background-clump rivals. On a 48-case blinded independent-generator benchmark injected onto real LS-DR10 covariate maps and frozen before unblinding, the pre-registered decision rule (full-sample dBIC >= +10 vs strongest rival plus bidirectional Bright<->Faint held-out transfer) achieves 17/24
  recovery (70.8%; 11/12 = 91.7% for 1e7-1e8 M_sun subhalos; ROC-AUC = 0.8247) with 3/24 false positives and exact 0.0 data leakage. On real sky, it rejects 12/12 real off-CMD and off-track negative strips (0.0% real FPR), recovers ATLAS-Aliqa Uma cleanly (dBIC = +17.82, Bright<->Faint +11.64/+9.29, color +4.11/+27.46, 11/12 perturbations), flags a perturbation-sensitive low-latitude open lead on Jet (dBIC = -5.23 vs H3_bg_clump), and finds zero confirmed new subhalo perturbations—setting 95% CL encounter-rate bounds of < 0.0450 deg^-1 (< 0.1065 kpc^-1) at blind efficiency and < 0.0956 deg^-1 (< 0.2264 kpc^-1) at conservative real-control efficiency across all 6 targets.
claim_type: null-result
status: finding
kind: tidal-stream-kink-audit
topic: extragalactic
moving: false
hunt: tidal-stream-kinks
uat:
- Stellar streams
- Milky Way dark matter halo
- Milky Way stellar halo
- Cold dark matter
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/figure.webp
  figure_caption: 'Six-model 2D DECam LS-DR10 (r <= 23.4) and ESA Gaia DR4 audit of nine Southern cold halo streams: (A) real positive control ATLAS-Aliqa Uma (SNR = 16.4) recovering the 74% density gap (phi1 = -1.43 deg, dBIC = +17.82, Bright<->Faint +11.64/+9.29) and -0.71 deg track kink across the transition; (B) normalized core-excess profiles for AAU, Jhelum, Gaia-invisible Jet (30 kpc, open lead vetoed by H3_bg_clump), and Elqui (50 kpc, smooth); (C) 48-case blinded independent-generator benchmark (17/24 TP, 3/24 FP, ROC-AUC = 0.8247) alongside real controls (1/3 pos, 0/12 neg FP, sim-to-real dTPR = +37.5 pp); (D) AAU 12-sweep perturbation stress test (11/12 passing) and calibrated 95% CL subhalo encounter-rate bounds.'
coords:
  ra_deg: 24.5
  dec_deg: -30.5
identifiers:
- Jet
- Elqui
- Indus
- Orinoco
- Ravi
- Wambelong
- AAU-ATLAS
- AAU-AliqaUma
- Jhelum
- Phoenix
summary_rows:
- label: Southern streams
  value: DECam LS-DR10 (r <= 23.4) x Gaia DR4 cold-stream audit
  dim: 6-model 2D competing-model subhalo kink & gap test
- label: Verdict
  value: Calibrated null (0 new subhalo perturbations)
  dim: Foreground dust, footprint, and smooth-density rivals quantitatively separated
reproduce:
  command: python3 findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/reproduce.py
  files:
  - path: findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/reproduce.py
    label: Pure-stdlib offline verification script (SHA-256, ROC-AUC, transfer, 95% CL bounds)
  - path: findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/results.json
    label: Complete 9-stream audit, 12 real negative controls, perturbations, and bounds
  - path: findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/stream_audit_table.csv
    label: Machine-readable 9-stream summary table
  - path: findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/blind_predictions_frozen.json
    label: Pre-unblinding SHA-256 frozen blinded synthetic predictions (48 cases)
  - path: findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/truth_key_sealed.json
    label: Sealed ground-truth key for independent offline ROC-AUC verification
  - path: findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/modeling_experiment.json
    label: Sealed modeling-experiment/v1 audit receipt bundle
  data_inputs: DECam Legacy Surveys DR10 South Sweep 10.1 (95 bricks, PSF r <= 23.4, stellar locus r-z = 0.635(g-r)-0.128); ESA Gaia DR4 (G <= 20.8, RUWE < 1.4, plus G <= 12 bright-star halos); Mateu (2023) galstreams tracks.
credit:
  observed_by: DECam Legacy Survey DR10 (NOIRLab/NERSC) and ESA Gaia DR4; Legacy Surveys DR10 South Sweep 10.1 & ESA Gaia DR4 Archive
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: LS-DR10 South; ESA Gaia DR4
  release: LS DR10.1; Gaia DR4; Mateu (2023) galstreams
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources:
  - All prior Skydex tidal-stream-kinks submissions (zero overlap with GD-1, Tri-Pis, Willka Yaku, Pal 13, Turranburra, Kwando; Jet, Elqui, Orinoco, Ravi, and Wambelong are strictly untouched on Skydex)
  - Mateu (2023) galstreams catalog and offline SIMBAD cluster cross-match (103 clusters checked)
  - 'Southern stream perturbation literature: Li et al. (2021, AAU); Bonaca et al. (2019) and Shipp et al. (2019, Jhelum); Balbinot et al. (2016) and Tavangar et al. (2022, Phoenix); Ferguson et al. (2022, Jet)'
  result: Five target streams (Jet, Elqui, Orinoco, Ravi, Wambelong) had zero prior Skydex audits, and Indus had only bright Gaia-only (G <= 20.6) coverage. AAU, Jhelum, and Phoenix are explicitly credited as published Southern real-sky controls.
---

## Evidence

Deep Southern cold halo streams ($d = 13\text{--}50\text{ kpc}$) lie largely below Gaia's $G \approx 20.6$ limit, where compact galaxies and depth steps mimic subhalo gaps or spurs. We combine **4,742,305 DECam LS-DR10 South PSF stars** ($r \le 23.4$, $5\sigma$ depth $r = 24.47\text{--}25.14$) with **4,929,832 ESA Gaia DR4 stars** (including 30,789 $G \le 12$ bright-star masks) across three published controls (`AAU`, `Jhelum`, `Phoenix`) and six fresh targets (`Jet`, `Elqui`, `Orinoco`, `Ravi`, `Wambelong`—five untouched on Skydex—plus `Indus`'s first sub-Gaia MSTO audit; $94.0^\circ = 39.70\text{ kpc}$). Applying the empirical DECam stellar locus ($r - z = 0.635(g - r) - 0.128$) and metal-poor isochrone with Gaia DR4 PM cleaning at $r \le 20.6$ detects all nine streams (`SNR = 3.5–16.4`), lifting Gaia-invisible `Jet` (`G = +0.6` to faint `+9.3`) and `50 kpc` `Elqui` (`+6.6`).

Along smooth great-circle coordinates $(\phi_1, y_{\rm gc})$, we continuously optimize six 2D Poisson models: smooth curved/fanning baseline ($H_0$), measured `PSFDEPTH_R`/`NOBS_R`/`E(B-V)`/`MASKBITS`/bright-star completeness ($H_2$), off-CMD density plus broad positive background clumps ($H_3$), localized `tanh` track kink ($H_{1,\rm kink}$), gap with epicyclic shoulders ($H_{1,\rm gap}$), and off-track spur ($H_{1,\rm spur}$). Discovery requires $\Delta\mathrm{BIC} \ge +10$ vs strongest rival plus positive bidirectional Bright $\leftrightarrow$ Faint transfer with frozen perturbation parameters.

- **Blinded 48-case synthetic benchmark:** An independent generator (arctan kinks, super-Gaussian Erkal+15 gaps, skewed spurs, plus 24 smooth, depth-hole, dust/bright-star, and galaxy-cluster decoys) on real LS-DR10 covariate maps yields **`17/24` TP (`70.8%`; `11/12 = 91.7%` for $10^7\text{--}10^8\,M_\odot$, `6/12 = 50.0%` for $10^6\text{--}10^7\,M_\odot$)**, **`3/24` FP (`12.5%`; `0/12` smooth/dust)**, **`ROC-AUC = 0.8247`**, and `0.0` leakage under $10^9$ hidden-star corruption.
- **Real controls & sim-to-real gap (`0/12` real FPs):** All `12/12` real off-CMD/off-track strips produce zero false positives (an in-sample $\Delta\mathrm{BIC} = +23.45$ off-track strip is vetoed by Bright $\leftrightarrow$ Faint `+0.40/−0.22`). On `AAU`, $H_{1,\rm gap}$ ($\phi_1 = -1.43^\circ$, `74%` dip) passes cleanly ($\Delta\mathrm{BIC} = +17.82$, Bright $\leftrightarrow$ Faint `+11.64/+9.29`, color `+4.11/+27.46`, `11/12` perts; $H_{1,\rm kink}$ recovers the $-0.71^\circ$ kink). `Jhelum` wins in-sample ($\Delta\mathrm{BIC} = +44.80$, color `+2.20/+21.35`, `7/12` perts) but fails faint-to-bright transfer; short-arc `Phoenix` ($12^\circ$) ties $H_2$ (`-0.20`), yielding a **`+37.5 pp` sim-to-real TPR gap** (`70.8%` vs `33.3%`).
- **Fresh target null (`0/6` hits):** `Elqui`, `Indus`, `Wambelong`, `Orinoco`, and `Ravi` favor smooth/background models ($\Delta\mathrm{BIC} = -39.53\text{ to }+2.06$). `Jet` ($b = +18.2^\circ$) shows a low-latitude `open_lead` ($H_{1,\rm kink}$ transfers `+4.95/+3.40`, passes concealment) that loses BIC to $H_3$ (`-5.23`) and fails `10/12` perturbations.

## Measured

| Stream | Role | $d$ (kpc) | Arc ($^\circ$/kpc) | SNR (All/Br/Fa) | Best $H_1$ vs Rival | $\Delta\mathrm{BIC}$ | Br$\leftrightarrow$Fa | $(g{-}r)\leftrightarrow(r{-}z)$ |
|---|---|---:|---:|---:|---|---:|---:|---:|
| `AAU` | Control | 22.9 | 33.0 / 13.19 | 16.4 (12.4/11.3) | `gap` vs `H3` | **+17.82** | **+11.64/+9.29** | **+4.11/+27.46** |
| `Jhelum` | Control | 13.0 | 30.0 / 6.81 | 8.1 (9.5/6.3) | `kink` vs `H0` | **+44.80** | −4.80/−26.33 | **+2.20/+21.35** |
| `Phoenix` | Control | 17.5 | 12.0 / 3.66 | 12.2 (9.2/8.9) | `kink` vs `H2` | −0.20 | +0.56/−4.30 | +6.44/−2.36 |
| `Jet` | Untouched | 29.5 | 14.0 / 7.21 | 8.7 (2.0/9.3) | `gap` vs `H3` | −5.23 | −5.93/−0.09 | +27.83/−6.54 |
| `Elqui` | Untouched | 50.1 | 11.0 / 9.62 | 7.8 (4.2/6.6) | `spur` vs `H3` | −39.53 | −1.50/−0.13 | −47.81/−7.25 |
| `Indus` | Deep MSTO | 16.6 | 18.0 / 5.22 | 5.4 (4.2/4.0) | `gap` vs `H0` | −14.33 | −1.20/+0.15 | +2.23/+9.32 |
| `Orinoco` | Untouched | 20.6 | 20.5 / 7.37 | 4.5 (2.9/3.5) | `spur` vs `H3` | +2.06 | −5.12/+0.93 | +23.24/+14.06 |
| `Ravi` | Untouched | 22.9 | 16.5 / 6.60 | 3.5 (2.3/2.6) | `gap` vs `H3` | +0.67 | −7.23/+1.63 | −4.71/+10.76 |
| `Wambelong` | Untouched | 15.1 | 14.0 / 3.69 | 3.8 (−0.8/4.3) | `gap` vs `H0` | −18.73 | −2.13/−0.35 | −0.57/+3.35 |

## Inferred

With `0` confirmed target detections ($94.0^\circ = 39.70\text{ kpc}$), 95% CL Poisson bounds on $10^6\text{--}10^8\,M_\odot$ subhalo encounter rates are **$< 0.0450\text{ deg}^{-1}$ ($< 0.1065\text{ kpc}^{-1}$)** at `70.8%` blind efficiency and **$< 0.0956\text{ deg}^{-1}$ ($< 0.2264\text{ kpc}^{-1}$)** at `33.3%` real-control efficiency. For the five untouched streams alone ($76.0^\circ = 34.48\text{ kpc}$), bounds are **$< 0.0556\text{ deg}^{-1}$ ($< 0.1226\text{ kpc}^{-1}$)** blind-calibrated and **$< 0.1183\text{ deg}^{-1}$ ($< 0.2606\text{ kpc}^{-1}$)** real-calibrated.

## Confidence

High confidence in the `0/12` real negative FPR, `0.0` leakage, `AAU` recovery (`11/12` perturbations), and smooth null on `Elqui`/`Indus`. Moderate confidence on `Orinoco`, `Ravi`, and `Wambelong` (`SNR = 3.5–4.5`), bracketed by the real-control-calibrated rate limit.

## Left out

- `Jet` is trimmed to the $14.0^\circ$ arc inside LS-DR10 South ($b > 15^\circ$).
- Core concealment on `AAU` (`0.6°`/`1.2°`) slightly over-predicted core counts from flanks alone (`1.08/1.05`), and linear `bg_poly_deg1` failed across its $33^\circ$ arc.

## Open questions

- **Rubin LSST + Gaia DR5 (`Jet`):** Deeper star/galaxy separation and faint proper motions across $\phi_1 = +3^\circ\text{ to }+7^\circ$ will test `Jet`'s `open_lead` against $b = +18^\circ$ disk structure.
- **50 kpc halo (`Elqui`):** Rubin photometry to $r \approx 24.8$ will triple MSTO counts (`SNR > 15`), probing $\sim 3\times 10^6\,M_\odot$ subhalos outside the Galactic bar.

## Reproduce

Run `python3 findings/code/ls-dr10-gaia-dr4-southern-cold-streams-subhalo-audit/reproduce.py` (pure Python 3 stdlib, offline) to verify the frozen blind challenge (`TP = 17/24`, `FP = 3/24`, `ROC-AUC = 0.8247`), `0/12` real negative FPs, `11/12` `AAU` perturbations, `0.0` leakage, and all 95% CL rate bounds.

## Corrections

- **2026-12-19:** Initial staged release.
