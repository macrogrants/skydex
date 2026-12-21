---
id: jwst-venus12-disjoint-z14-frontier-null
name: Competing-Model z > 14.44 Frontier Null Across 12 Disjoint Cycle 4 JWST VENUS Clusters
short_description: Five-model search across 12 untouched JWST VENUS clusters (134.7 arcmin²) finds 0 z>14.44 galaxies (0/44,545 pos)
claim: A full-pixel five-model search across 12 strictly disjoint Cycle 4 JWST VENUS (GO-6882) 10-band NIRCam clusters (134.67 arcmin², 44,545 blind positive and 35,139 negative-image detections, including three 33.2 ks double-depth fields and 22.4 ks MIRI F770W on MACSJ1931-2635) yields 0 vetted z > 14.44 galaxies (calibrated 95% CL Σ_95 < 0.0286 arcmin⁻² at m_UV ≤ 27.5 AB; Φ_95 < 9.78 × 10⁻⁶ Mpc⁻³ mag⁻¹ at z ~ 16, M_UV = −20.7).
claim_type: null-result
status: finding
kind: high-redshift-null-constraint
topic: extragalactic
moving: false
hunt: redshift-frontier-z14
uat:
- High-redshift galaxies
- Lyman-break galaxies
- Reionization
- Luminosity function
- James Webb Space Telescope
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/jwst-venus12-disjoint-z14-frontier-null/figure.webp
  figure_caption: 'Four-panel Modelling-First verification across 12 disjoint Cycle 4 JWST VENUS clusters: (A) blind recovery of MoM-z14 and JADES-GS-z14-0 vs. refuted impostors CEERS-93316 and spike-masked MACSJ1931_3369; (B) real NIRCam cutouts of the top two refuted VENUS artifacts/impostors; (C) ΔBIC separation across the N=40 blinded real-sky challenge, 22 real spectroscopic/brown-dwarf impostors, and VENUS finalists; (D) calibrated real-sky completeness curves and 95% CL frontier limits.'
summary_rows:
- label: Disjoint VENUS area
  value: 134.67 arcmin² (12 clusters, 0% overlap)
- label: Blind detections
  value: 44,545 pos / 35,139 neg (0 vetted z>14.44)
- label: Blinded challenge
  value: TPR 90.0% (18/20), FPR 0.0% (0/20), AUC 0.983
- label: Calibrated 95% limit
  value: Σ_95 < 0.0286 arcmin⁻² (m_UV ≤ 27.5 AB)
reproduce:
  command: python3 findings/code/jwst-venus12-disjoint-z14-frontier-null/reproduce.py
  files:
  - path: findings/code/jwst-venus12-disjoint-z14-frontier-null/reproduce.py
    label: Pure-stdlib offline verifier recomputing totals, SHA-256 blind receipts, and Planck 2018 limits
  - path: findings/code/jwst-venus12-disjoint-z14-frontier-null/clusters_12_audit.csv
    label: 12-cluster strictly disjoint VENUS footprint, empirical 500-aperture RMS, and detection funnel
  - path: findings/code/jwst-venus12-disjoint-z14-frontier-null/summary_and_controls.json
    label: Complete 5-model controls, 22 real impostors, Stage-2 dither receipts, perturbations, and UVLF limits
  - path: findings/code/jwst-venus12-disjoint-z14-frontier-null/blinded_predictions_frozen.json
    label: Pre-unblinding frozen predictions for the N=40 blinded independent-generator real-sky challenge
  data_inputs: Public STScI S3 JWST GO-6882 Stage-3 i2d.fits mosaics (10 NIRCam filters across 12 clusters) and Stage-2 cal.fits raw dithers, GO-12299 MIRI F770W i2d.fits, and DJA v7 / NIRSpec v4.4 public catalogs.
credit:
  observed_by: JWST Cycle 4 VENUS (GO-6882, PI Fujimoto) & MIRI GO-12299; DJA v7 / NIRSpec v4.4
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: JWST NIRCam & MIRI (public STScI S3 stpubdata; DJA v7.2-v7.4 & NIRSpec v4.4 controls)
  release: Public MAST/STScI S3 JWST GO-6882 (Aug 2025–Jan 2026 releases) & GO-12299; DJA v7 / v4.4
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources: Prior Skydex redshift-frontier-z14 entries (jwst-38-fields-z14-frontier-null, jwst-dja-roman-p1084-z14-frontier-null, roman-1023-8band-f213-z15-frontier-null, jwst-published-z14-candidates-audit), Naidu+2025 (MoM-z14), Carniani+2024 (JADES-GS-z14-0), NED, and MAST/eJWST
  result: 100% spatially disjoint from all 38+11 previously audited JWST fields, Roman P1023/P1084, and all 32 published z > 14.5 candidates (0 matches within 15 arcmin).
---

## Evidence

We searched 12 strictly disjoint public Cycle 4 JWST VENUS (`GO-6882`) 10-band NIRCam lensing clusters (`F090W, F115W, F150W, F200W, F210M, F277W, F300M, F356W, F410M, F444W`, plus 22.4 ks MIRI `F770W` on `MACSJ1931-2635`), including all three 33.2 ks double-depth fields (`MACSJ0553-3342`, `MACSJ0717+3745`, `RXCJ0032+1808`), with zero overlap against all 49 previously audited Skydex JWST fields, Roman `P1023`/`P1084`, and all 32 published `z > 14.5` candidates. Every source was detected directly on full-frame `SCI` mosaics (bypassing shallow default catalog thresholds) and evaluated jointly across five continuously optimized competing models: `H1` (`z = 14.44–22.0` IGM-attenuated Lyman-break galaxy), `H2` (`z = 1.2–7.8` dusty Balmer break), `H3` (`z = 1.0–6.8` extreme `[O III]+Hβ`/`Hα` emission-line galaxy), `H4` (`T_eff = 400–2,200 K` Milky Way `L/T/Y` brown dwarf), and `H5` (sub-PSF hot pixels, 2D linear diffraction spikes, and Stage-2 single-dither snowballs).

Two high-leverage forensic refutations illustrate why multi-pillar vetting is mandatory:

- **`MACSJ0553-3342_POS_2054_1766` (Airy diffraction-spike impostor):** Appeared as a clean 5-LW-band `F200W`-dropout (`F090W–F210M` all `< 0.5σ`; `F277W–F444W = +4.1` to `+7.9σ`) surviving 4/4 Stage-2 `F277W` dithers, yet 2D spike-ridge modeling and visual inspection revealed a bright horizontal diffraction spike whose wavelength-scaled Airy fringe (`θ ∝ λ`) places a constructive peak on the target in LW and a destructive null in SW.
- **`MACSJ1931-2635_POS_3369_295` (Foreground-mask perturbation refutation):** The sole compact finalist exceeding our calibrated `ΔBIC ≥ 4.0` threshold (`ΔBIC = +4.88`, `z_H1 = 15.84`, passing Odd↔Even wavelength transfer and 4/4 Stage-2 `F356W` dithers) collapsed to **`ΔBIC = −18.53`** once a bright horizontal diffraction spike `1.3"` south was excluded from the sky annulus, uncovering genuine `F090W (+2.52σ)`, `F150W (+3.30σ)`, and `F200W (+6.87σ)` light well fit by a `z = 3.81` `H3` ELG (`χ² = 5.99` vs. `24.83` for `H1`).

## Measured

| Metric | Value | Notes |
|---|---|---|
| Disjoint 10-band area | `134.67 arcmin²` (`0.0374 deg²`) | 12 VENUS clusters (`114.47 arcmin²` unblended `f=0.85`) |
| Empirical `1σ` LW noise | `2.97–4.25 nJy` (`F356W 6σ = 28.0–28.3 AB`) | 500 blank-sky apertures per band per cluster |
| Blind detections & funnel | `44,545` pos → `668` phys-PSF → `0` vetted | `332` 2D spikes, `183` 7-band SED, `111` blue, `42` `ΔBIC`/mask |
| Negative-image null | `0 / 35,139` false triggers | `81` raw negative triggers → `0` survive 5-model SED |
| Real-sky controls | `4/4` unblended `z=11.6–14.4` recovered; `0/22` real impostor FP | `MoM-z14` (`+6.6`), `GS-z14-0` (`+42.5`), `CEERS-93316` (`−15.5`) |
| Blinded real-sky challenge | `TPR = 90.0%` (`18/20`), `FPR = 0.0%` (`0/20`), `AUC = 0.9825` | `N = 40` independent-generator injections; `median |Δz| = 0.348` |
| Leakage sentinel | `max_param_diff = 0.0` (exact bitwise zero) | Held-out bands corrupted by `+10⁶ nJy` prior to fitting |

## Inferred

With zero vetted `z > 14.44` survivors across `134.67 arcmin²` and calibrated blank-sky completeness `C = 100%` (`z = 15.2`) / `83.3%` (`z = 16.5`) at `m_UV ≤ 27.5 AB` (conservatively scaled by `f_unblended = 0.85` for foreground cluster-member/ICL crowding), the 95% CL image-plane surface-density bound is **`Σ_95 < 0.0286 arcmin⁻²` (`< 102.9 deg⁻²`; raw `< 0.0222 arcmin⁻²`)**. Under Planck 2018 cosmology (`V_raw = 4.33 × 10⁵ Mpc³` across `z = 14.5–17.5`), the calibrated UV luminosity function upper limits are **`Φ_95 < 8.14 × 10⁻⁶ Mpc⁻³ mag⁻¹`** at `M_UV = −21.7` and `−21.2`, **`< 9.78 × 10⁻⁶ Mpc⁻³ mag⁻¹`** at `M_UV = −20.7` (`z ~ 16`), and **`< 1.20 × 10⁻⁵ Mpc⁻³ mag⁻¹`** at `M_UV = −21.3` (`z ~ 17.5`).

## Confidence

High confidence in the calibrated null, the `0%` false-positive rate across 22 real spectroscopic/brown-dwarf impostors, 20 blinded impostors, and 35,139 negative-image detections, and the two diffraction-spike refutations. We explicitly document a real-vs-simulation gap: blank-sky recovery is `90%` (`AUC = 0.983`), whereas random unmasked cluster-core patches suffer foreground galaxy and intracluster-light blending, motivating our conservative `f_unblended = 0.85` factor and mandatory spike-masked annulus checks.

## Left out

The remaining 20 public Cycle 4 VENUS clusters (`~235 arcmin²`), source-plane gravitational-lensing magnification maps (which shrink effective source-plane area while deepening intrinsic `M_UV` sensitivity), and galaxies fainter than `m_UV ~ 28.0 AB` where single-cluster `F356W` completeness drops below `25%` are left outside this image-plane null.

## Open questions

- Full-pixel five-model vetting of the remaining 20 public VENUS clusters combined with lens-model source-plane magnification reconstructions (`μ > 3`) to push intrinsic `z > 15` UVLF constraints below `M_UV ≈ −19.5`.
- Deep NIRSpec PRISM follow-up of any marginal `F200W`-dropouts near `m_UV ≈ 28.5–30 AB` where extrapolated `z ~ 16` luminosity functions predict `< 0.2` galaxies per `135 arcmin²` at `m_UV ≤ 27.5`.

## Reproduce

Run the offline pure-stdlib verifier (`reproduce.py`) to confirm all 12-cluster totals, pre-unblinding integrity of the `N = 40` blinded challenge, control/impostor tallies, leakage sentinel, and Planck 2018 95% CL limits from the attached frozen tables.

## Corrections

- 2026-12-19: Initial submission.
