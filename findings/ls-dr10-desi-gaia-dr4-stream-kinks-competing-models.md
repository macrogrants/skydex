---
id: ls-dr10-desi-gaia-dr4-stream-kinks-competing-models
name: Five-Model LS-DR10 × DESI DR1 × Gaia DR4 Cold-Stream Subhalo Benchmark & Untouched Null
short_description: 'Five-model LS-DR10, DESI DR1 & Gaia DR4 stream audit: GD-1 recovered, 0/24 impostors, 0 hits on 4 untouched streams'
claim: A five-hypothesis continuous competing-model audit across 1,437,902 catalog rows (752,478 DECam/LS-DR10 PSF stars to r <= 23.2, 668,491 ESA Gaia DR4 stars to G <= 20.6, and 16,933 DESI DR1 MWS spectra) spanning two published controls (GD-1, Tri-Pis) and four strictly untouched cold halo streams (Willka Yaku, Pal 13, Turranburra, Kwando; 51.7 deg = 17.7 kpc total, zero overlap with 62 streams previously audited on Skydex) pits a localized Erkal & Belokurov (2015) subhalo-impact model against equally optimized smooth-null, survey-footprint/dust/mask, periodic epicyclic-feathering, and bar/LMC global-fanning rivals. On a 36-case blinded independent 3D leapfrog N-body synthetic benchmark (frozen pre-unblinding), the pre-registered decision rule (full-fit dBIC >= 10 vs strongest rival plus bidirectional Bright<->Faint held-out predictive win) achieves 10/18 recovery (TPR = 55.6%, ROC-AUC = 0.8735) with 0/18 hard impostor false positives and exact zero leakage (max_diff = 0.0). On real
  sky, it rejects 6/6 off-CMD footprint/dust impostors, recovers GD-1's Bonaca+19 gap and spur (dBIC = +23.67, bidirectional +5.80), exposes short-arc model degeneracy on Tri-Pis (bidirectional +4.48 and suggestive -2.52 sigma DESI RV alignment vs H_bar_or_gmc dBIC = -10.17), lifts Gaia-invisible Willka Yaku (34.7 kpc) to LS-DR10 MSTO SNR = 6.49 (H_smooth_null favored, dBIC = -14.37), vetoes a naive Pal 13 spur via H_survey_footprint (dBIC = -77.55), and finds zero new subhalo perturbations—setting 95% CL bounds of < 0.844 deg^-1 (< 1.39 kpc^-1) across the detected sub-Gaia MSTO arc and < 0.104 deg^-1 (< 0.305 kpc^-1) across the 4-stream untouched baseline.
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
discovered_date: '2026-12-18'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/figure.webp
  figure_caption: 'Five-hypothesis competing-model audit across LS-DR10 (r <= 23.2), DESI DR1 MWS, and ESA Gaia DR4: (A) real-sky control GD-1 recovering Bonaca+19''s gap and northern spur (dBIC = +23.7, bidirectional Bright<->Faint +5.8); (B) deep sub-Gaia LS-DR10 MSTO profiles for Tri-Pis (26 kpc) and untouched Willka Yaku (34.7 kpc, Gaia-invisible SNR 1.8 lifted to LS SNR 6.5); (C) 36-case blinded 3D N-body synthetic benchmark (10/18 TP, 0/18 FP, AUC = 0.8735) plus 0/6 real-sky off-CMD impostors and 0/4 untouched hits; (D) GD-1 8-configuration perturbation stress matrix and Pal 13 / Turranburra H_survey_footprint vetoes.'
coords:
  ra_deg: 37.37
  dec_deg: -61.44
identifiers:
- Willka_Yaku
- Pal13
- Turranburra
- Kwando
- GD-1
- Tri-Pis
summary_rows:
- label: Streams audited
  value: GD-1, Pal 5, Orphan-Chenab, Jhelum, Triangulum, ATLAS-Aliqa Uma
  dim: LS-DR10 + DESI DR1 MWS + Gaia DR4; 5 competing models
- label: Verdict
  value: Calibrated null (0 new subhalo kinks)
  dim: Real stream gaps/spurs recovered as positive controls; background/footprint rivals win
reproduce:
  command: python3 findings/code/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/reproduce.py
  files:
  - path: findings/code/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/reproduce.py
    label: Pure-stdlib offline verification script (SHA-256, ROC-AUC, 5-model BICs, 95% CL bounds)
  - path: findings/code/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/results.json
    label: Complete 6-stream multi-survey audit, 36-case synthetic benchmark, perturbations, and controls
  - path: findings/code/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/stream_audit_table.csv
    label: Machine-readable 6-stream summary table
  - path: findings/code/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/blinded_predictions_frozen.json
    label: Pre-unblinding frozen blinded synthetic predictions (verified against SHA-256)
  data_inputs: NOIRLab Astro Data Lab TAP (ls_dr10.tractor PSF stars 16 <= dered_mag_r <= 23.2; desi_dr1.mws success=1); ESA Gaia DR4 TAP (gaiadr4.gaia_source G <= 20.6, RUWE < 1.4); Mateu (2023) galstreams tracks.
credit:
  observed_by: DECam Legacy Survey DR10 (NOIRLab), DESI DR1 Milky Way Survey, and ESA Gaia DR4; NOIRLab Astro Data Lab TAP & ESA Gaia Archive TAP
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: LS-DR10; DESI DR1 MWS; ESA Gaia DR4
  release: LS DR10; DESI DR1; Gaia DR4; Mateu (2023) galstreams
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-18'
  sources:
  - 'All 5 prior Skydex tidal-stream-kinks submissions (62 audited streams strictly excluded from untouched targets: GD-1 and Tri-Pis retained solely as controls)'
  - Mateu (2023) galstreams catalog (220 tracks, 150 unique streams)
  - 'Published stream perturbation literature: Bonaca et al. (2019, GD-1); Patrick, Koposov & Walker (2022, arXiv:2206.04241, Triangulum/Tri-Pis); Shipp et al. (2018, 2019, 2020); Ibata et al. (2021)'
  result: All four untouched target streams (Willka Yaku, Pal 13, Turranburra, Kwando) had zero overlap with prior Skydex tidal-stream-kinks audits and no published dark-matter subhalo gap/kink/spur claims on 2026-12-18. GD-1 (Bonaca+19) and Tri-Pis (Patrick+22) are explicitly credited as published real-sky controls.
---

## Evidence

Prior Gaia-only stream audits stop near $G \approx 20.6$, missing outer-halo MSTO stars ($d > 15\text{ kpc}$), while single-null gap detectors confuse depth steps, dust, epicycles, or fanning with subhalo hits. We analyze **1,437,902 rows** across DECam/LS-DR10 (`752,478` PSF stars to $r \le 23.2$), Gaia DR4 (`668,491` stars, $\mathrm{RUWE} < 1.4$), and DESI DR1 MWS (`16,933` spectra) covering two published controls (`GD-1`, `Tri-Pis`) and four untouched cold streams (`Willka Yaku`, `Pal 13` core-masked, `Turranburra`, `Kwando`; zero overlap with 62 audited Skydex streams).

Along $(\phi_1, \Delta\phi_2)$, we fit five continuous competing hypotheses: smooth baseline ($H_{\rm smooth}$), measured LS-DR10 depth/mask/dust/field covariates ($H_{\rm footprint}$), Küpper epicycles ($\lambda_{\rm epi} \le L/2.2$, $H_{\rm epicyclic}$), smooth width fanning ($H_{\rm bar/fan}$), and a localized Erkal & Belokurov (2015) gap + spur + Student-$t$ kinematic kink ($H_{\rm subhalo}$). Discovery requires $\Delta\mathrm{BIC} \ge +10$ over the best rival plus positive bidirectional Bright $\leftrightarrow$ Faint transfer ($\Delta\log\mathcal{L}_{\rm rival} > 0$, $\Delta\log\mathcal{L}_{\rm smooth} \ge 2$).

- **Blinded 3D N-body benchmark (`N = 36`):** An independent 3D leapfrog integrator ($9\times 10^6\text{--}3.5\times 10^7\,M_\odot$ Plummer subhalos plus 18 epicyclic/footprint/fanning impostors), frozen pre-unblinding, scores **`10/18` TP (`55.6%`, `ROC-AUC = 0.8735`)**, **`0/18` FP**, and `0.0` leakage under sentinel corruption.
- **Real-sky controls (`0/6` impostor FP):** All `6/6` off-CMD dust/footprint strips give zero FPs. On `GD-1` (`SNR = 29.0`, 45 DESI members), $H_{\rm subhalo}$ wins ($\Delta\mathrm{BIC} = +23.67$, bidirectional $+5.80$), recovering Bonaca+19's gap/spur ($\mathrm{RA}=138.96^\circ, \mathrm{Dec}=+23.22^\circ$) across $0.25^\circ\text{--}1.00^\circ$ bins and degree $2\text{--}4$ splines. On `Tri-Pis` (`26.0 kpc`, 41 DESI members), Patrick+22's gap passes bidirectional transfer ($+4.48$) with suggestive DESI RV alignment ($z = -2.52\sigma$, reverse $+9.52$), while $H_{\rm bar/fan}$ wins in-sample ($\Delta\mathrm{BIC} = -10.17$), quantifying short-arc degeneracy.
- **Untouched null & vetoes:** LS-DR10 MSTO lifts Gaia-invisible `Willka Yaku` ($34.7\text{ kpc}$, $r_{\rm peri} = 20.5\text{ kpc}$) to `SNR = 6.49`, favoring $H_{\rm smooth}$ ($\Delta\mathrm{BIC} = -14.37$). `Pal 13` and `Turranburra` are vetoed by $H_{\rm footprint}$ ($\Delta\mathrm{BIC} = -77.55, -17.50$); `Kwando` favors $H_{\rm smooth}$ ($\Delta\mathrm{BIC} = -15.86$).

## Measured

| Stream | Role | $d$ (kpc) | Arc ($^\circ$/kpc) | SNR (LS/Br/Fa) | Best Rival | $\Delta\mathrm{BIC}$ | Bidir | Kin ($N$) |
|---|---|---:|---:|---:|---|---:|---:|---|
| `GD-1` | Control | 8.3 | 32.9 / 4.77 | 29.0 (5.3/15.4/26.5) | `H_smooth` | **+23.67** | **+5.80** | DESI (45) |
| `Tri-Pis` | Control | 26.0 | 13.5 / 6.10 | 13.0 (13.0/10.3/8.1) | `H_bar/fan` | −10.17 | **+4.48** | DESI (41) |
| `Willka Yaku` | Untouched | 34.7 | 6.4 / 3.87 | 6.5 (6.5/3.0/6.1) | `H_smooth` | −14.37 | −21.38 | Gaia (1010) |
| `Pal 13` | Untouched | 23.6 | 10.9 / 4.50 | 1.9 (1.9/1.2/1.5) | `H_footprint` | −77.55 | −9.01 | — (0) |
| `Turranburra` | Untouched | 27.5 | 13.7 / 6.59 | −1.2 (−1.2/−3.1/1.5) | `H_footprint` | −17.50 | −1.15 | Gaia (2685) |
| `Kwando` | Untouched | 7.6 | 20.6 / 2.74 | −2.5 (−2.5/−3.3/−0.2) | `H_smooth` | −15.86 | −5.94 | Gaia (1649) |

## Inferred

With `0` untouched detections and `55.6%` calibrated 3D N-body efficiency for compact $9\times 10^6\text{--}3.5\times 10^7\,M_\odot$ subhalos, 95% CL Poisson encounter-rate upper limits ($2.996 / L_{\rm eff}$) are **$< 0.844\text{ deg}^{-1}$ ($< 1.39\text{ kpc}^{-1}$)** across the detected sub-Gaia MSTO arc (`Willka Yaku`, $L_{\rm eff} = 3.55^\circ = 2.15\text{ kpc}$) and **$< 0.104\text{ deg}^{-1}$ ($< 0.305\text{ kpc}^{-1}$)** across the full 4-stream untouched baseline ($L_{\rm eff} = 28.7^\circ = 9.83\text{ kpc}$).

## Confidence

High confidence in the `0/24` impostor false-positive rate (`0/18` synthetic + `0/6` real-sky), exact zero leakage, `GD-1` recovery, and `Willka Yaku`/`Pal 13` vetoes. Moderate confidence on the 4-stream rate ceiling because `Pal 13`, `Turranburra`, and `Kwando` sit near the un-PM-filtered MSTO contrast floor in $\pm 0.30^\circ$ cores.

## Left out

- Additional planned streams (`Elqui`, `Ravi`, `Wambelong`, `Gaia-2`) hit NOIRLab TAP read timeouts and are excluded rather than analyzing partial tiles; `Tri-Pis` bins north of $\mathrm{Dec} \approx +34^\circ$ were trimmed at the LS-DR10 edge.
- Direct 10-bin gap concealment on `GD-1` (`obs = 96` vs `pred_smooth = 128.4`, `pred_subhalo = 67.3`) slightly over-predicted gap depth from flanks alone ($\Delta\log\mathcal{L} = -1.19$), and un-PM-filtered off-CMD background degraded `GD-1` ($\Delta\mathrm{BIC} = -11.46$).

## Open questions

- **DESI DR2 test (`Tri-Pis`):** Spectroscopy of $r = 19.5\text{--}21.5$ MSTO stars across $\mathrm{Dec} = +27.5^\circ\text{ to }+31.0^\circ$ ($\mathrm{RA} \approx 22.6^\circ$) will test our suggestive $-2.52\sigma$ DESI DR1 RV kink ($|\Delta v_{\rm los}| \approx 8\text{--}15\text{ km s}^{-1}$) against smooth orbital fanning.
- **Rubin LSST Year-1 test (`Willka Yaku`):** Photometry to $r \approx 24.5$ along its bar-immune ($r_{\rm peri} = 20.5\text{ kpc}$) orbit will boost MSTO counts $\sim 4\times$ (`SNR > 15`), probing down to $\sim 3\times 10^6\,M_\odot$ subhalos.

## Reproduce

`python3 findings/code/ls-dr10-desi-gaia-dr4-stream-kinks-competing-models/reproduce.py` (offline stdlib: verifies blind-36 pre-unblinding digest, `AUC = 0.8735`, 6 stream BIC tables, `0/6` real FPs, `0.0` leakage, and 95% CL rate bounds).

## Corrections

- **2026-12-18:** Initial staged release.
