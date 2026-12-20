---
id: jwst-cycle23-3field-z14-frontier-null
name: Competing-Model z > 14 Frontier Null Across 3 Disjoint Cycle 2–3 JWST Fields
short_description: Five-model search across 3 disjoint Cycle 2–3 JWST fields (32.75 arcmin²) finds 0 novel z>14 galaxies (0/27,890 pos)
claim: A full-pixel five-model search across three strictly disjoint public Cycle 2–3 JWST NIRCam 8-band fields — Bullet Cluster (GO-4598), SPT-CL J0615-5746 (GO-4212), and POPPIES pure-parallel blank field f138 (GO-5398) — totaling 32.75 arcmin² (27,890 positive and 5,802 negative-image detections) recovers the known in-field z~15 benchmark SJ0615-3584 but yields 0 novel vetted z > 14 galaxies (calibrated Planck 2018 95% CL Σ_95 < 0.186–0.725 arcmin⁻² at m_UV = 27.0–28.0 AB; Φ_95 < 3.42 × 10⁻⁵ to 1.41 × 10⁻⁴ Mpc⁻³ mag⁻¹ across z = 14.5–20.0).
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
  figure: findings/assets/jwst-cycle23-3field-z14-frontier-null/figure.webp
  figure_caption: 'Four-panel verification across 3 disjoint Cycle 2–3 JWST NIRCam fields: (A) real 1.9" × 1.9" cutouts (F090W→F444W and F277W Half-A/B dither splits) contrasting live prior-art recovery SJ0615-3584 against rejected dither-jump artifact poppies_0006 and negative BCG-halo trough bullet_1160; (B) 8-band SEDs comparing competing M3 (z>14), M2b (low-z ELG), and M1 (brown dwarf) fits for SJ0615-3584 vs. rejected poppies_0115; (C) ΔBIC vs. P(z>14) separation across 31 real benchmarks, the N=40 blinded real-sky challenge, and 37 field finalists; (D) 2,520-injection completeness curves (C_clean vs. C_full) and calibrated Planck 2018 95% CL Φ_95 UVLF bounds.'
summary_rows:
- label: Disjoint 8-band area
  value: 32.75 arcmin² (3 fields, ≥1,021.5' from 93 prior fields)
- label: Blind detections
  value: 27,890 pos / 5,802 neg (0 novel z>14 survivors)
- label: Controls & blind test
  value: 0/22 real impostor FP; 0/20 blind FP; SJ0615-3584 recovered
- label: Calibrated 95% UVLF
  value: Φ_95 < 3.42×10⁻⁵–1.41×10⁻⁴ Mpc⁻³ mag⁻¹ (z = 14.5–20.0)
reproduce:
  command: python3 findings/code/jwst-cycle23-3field-z14-frontier-null/reproduce.py
  files:
  - path: findings/code/jwst-cycle23-3field-z14-frontier-null/reproduce.py
    label: Pure-stdlib offline verifier recomputing footprint totals, blind commitments, and Planck 2018 UVLF limits
  - path: findings/code/jwst-cycle23-3field-z14-frontier-null/fields_3_audit.csv
    label: Per-field disjointness, empirical 500-aperture depths, correlated-noise f_corr, and dropout funnel
  - path: findings/code/jwst-cycle23-3field-z14-frontier-null/summary_and_controls.json
    label: Frozen 31 real benchmarks, in-field controls, 8 native cal.fits audits, N=40 blind test, and 2,520-injection UVLF grid
  - path: findings/code/jwst-cycle23-3field-z14-frontier-null/blind_predictions_frozen.json
    label: Pre-unblinding sealed predictions for the N=40 blinded real-sky injection challenge
  - path: findings/code/jwst-cycle23-3field-z14-frontier-null/modeling_experiment.json
    label: Sealed modeling-audit experiment bundle covering transfer, perturbations, concealment, and zero-leakage checks
  data_inputs: Public MAST/STScI JWST NIRCam Stage-3 i2d.fits mosaics and Stage-2 cal.fits dithers for GO-4598 (Bullet Cluster), GO-4212 (SPT-CL J0615-5746), and GO-5398 (POPPIES f138), plus public spectroscopic z=10–14.44 and physical impostor benchmark photometry.
credit:
  observed_by: JWST GO-4598 (PI Bradac), GO-4212 (PI Bradley), and GO-5398 (PI Kartaltepe); public archival benchmark catalogs
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: JWST NIRCam (8-band archival mosaics and native Stage-2 cal.fits dithers)
  release: Public MAST/STScI JWST Cycle 2–3 releases (GO-4212, GO-4598, GO-5398)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources: Prior Skydex redshift-frontier-z14 audits (93 excluded JWST footprints across DJA v7 and VENUS GO-6882), Kokorev+2026 (SJ0615-3584), Naidu+2025 (MoM-z14), Carniani+2024 (JADES-GS-z14-0), and NED
  result: 0.0% spatial overlap with all 93 previously audited JWST fields (minimum center separation 1,021.5 arcmin; minimum edge clearance 1,011.8 arcmin). Known in-field prior-art candidate SJ0615-3584 is recovered as a live benchmark and excluded from novel counts.
---

## Evidence

We searched three strictly disjoint public Cycle 2–3 JWST NIRCam 8-band fields — Bullet Cluster (`GO-4598`, `15.10 arcmin²`), SPT-CL J0615-5746 (`GO-4212`, `10.10 arcmin²`), and POPPIES `f138` (`GO-5398`, `7.55 arcmin²`) — totaling `32.75 arcmin²` with `0.0%` overlap and `≥ 1,021.5'` separation (`1,011.8'` edge clearance) from all 93 previously audited JWST fields. All 8 bands were aligned to `F444W` (`0.0629"/px`) with disjoint `Half-A/B` long-wavelength (`LW`) splits built from 84 native Stage-2 `cal.fits` exposures (`48` Bullet, `24` SPT0615, `12` POPPIES) and empirical noise calibrated via 500 blank apertures per band (`f_corr = 0.90–1.33`, `d = 0.25"`).

All `437` strict dropouts from `27,890` blind `+SCI` detections (`5,802` `-SCI`) were evaluated across five competing models: `M0` (single-dither/sub-PSF artifact), `M1` (`L/T/Y` brown dwarf), `M2a/M2b` (low-z dusty Balmer-break and extreme `[O III]+Hβ`/`Hα` ELGs), `M3` (`z = 14–20.5` Lyman-break galaxy), and `M4` (2D diffraction spikes and movers). Three real-data diagnostics show why joint SED, image, and native-dither vetting is required:

- **`SJ0615-3584` (live prior-art recovery, Kokorev+2026):** Recovered within `0.023"` in `GO-4212` (`F090W–F150W` blank; `F277W = 8.8σ`, `F356W = 7.0σ`, `F444W = 4.6σ`; `Half-A = 4.8σ`, `Half-B = 6.5σ`), with `M3` winning cleanly (`z_fit = 15.10`, `ΔBIC = +5.18`, `P(z > 14) = 0.835`) and passing bidirectional `Odd↔Even` transfer, two-radius concealment, five perturbations, and zero-leakage corruption (`0.0` delta). Excluded as prior art; the `z = 10.2` Cosmic Gems arc is rejected (`ΔBIC = −691.6`, `P(z > 14) = 0.0`).
- **`poppies_p5398_f138_cand_0006` (dither-jump artifact):** Reached `ΔBIC = +3.98`, `P(z > 14) = 0.940` on the stack, yet native `F277W cal.fits` dithers jumped fivefold (`Half-A = 1.43σ` vs. `Half-B = 7.64σ`), while `M2b` beat `M3` in raw `χ²` (`9.08 < 9.26`) with a `1.78 mag` break.
- **`bullet_p4598_cand_1160` and `poppies_p5398_f138_cand_0115`:** `bullet_1160` (`ΔBIC = +4.60`) sits in a `−16.6σ` SW BCG-halo trough (`F150W = −16.8σ`, `χ² = 394.9`) and fails transfer; `poppies_0115` (`ΔBIC = +4.08`) is beaten in raw `χ²` by a `z = 4.87` `M2b` ELG (`0.41 < 0.49`), hits the `β = −3.19` bound, fails the `≥ 2.5 mag` break gate (`2.14 mag`), and fails bidirectional transfer.

## Measured

| Metric | Value | Notes |
|---|---|---|
| Disjoint 8-band area | `32.7517 arcmin²` (`0.00910 deg²`) | Bullet `15.10`, SPT0615 `10.10`, POPPIES `7.55` |
| Empirical `5σ` `F356W` depth | `29.65 / 29.66 / 28.82 AB` | Bullet / SPT0615 / POPPIES (`d = 0.25"`) |
| Blind funnel | `27,890` `+SCI` → `437` strict → `37` `ΔBIC > 0` → `0` novel | `5,802` `-SCI`; `0/7` novel pass `cal.fits` |
| Real benchmarks (`N = 31`) | `2/2` `z > 14` SED wins; `0/22` impostor FP | `MoM-z14` (`+3.75`), `GS-z14-0` (`+160.7`), `CEERS-93316` (`−8.78`) |
| Blind challenge (`N = 40`) | `TPR = 10.0%` (`2/20`), `FPR = 0.0%` (`0/20`), `AUC = 0.688` | Sealed pre-unblinding; `median |Δz| = 0.193` |
| Completeness (`N = 2,520`) | `C_clean = 39.4%`, `C_full = 30.6%` (`m_UV ≤ 28.0`) | `f_unblended = 0.775`; `C = 0%` at `m_UV ≥ 29.0` |
| Leakage sentinel (`22` folds) | `max_abs_prediction_delta = 0.0` (exact zero) | Held-out bands corrupted by `+10⁶ nJy` |

## Inferred

With `0` novel `z > 14` survivors across `32.75 arcmin²`, we calibrate 95% CL (Poisson `N = 0` factor `2.9957`) limits via `2,520` `z = 14.5–19.5` injections into real mosaics across clean sky (`C_clean`) and full unmasked footprints (`C_full`). Across `z = 14.5–18.5`, full-footprint surface-density bounds are **`Σ_95 < 0.186 arcmin⁻²` (`< 669 deg⁻²`)** at `m_UV = 27.0 AB` (`C_full = 49.2%`), **`< 0.328`** at `27.5 AB` (`27.9%`), and **`< 0.725`** at `28.0 AB` (`12.6%`), vs. raw `0.0915 arcmin⁻²`. Planck 2018 flat `ΛCDM` integration (`H_0 = 67.4`, `Ω_m = 0.315`, `V_raw = 1.79 × 10⁵ Mpc³` for `z = 14.5–20.0`) yields calibrated UVLF limits **`Φ_95 < 3.42 × 10⁻⁵ Mpc⁻³ mag⁻¹`** at `M_UV = −21.28`, **`< 5.46 × 10⁻⁵`** at `−20.78`, and **`< 1.41 × 10⁻⁴`** at `−20.28` (`< 7.78 × 10⁻⁵` for `z = 14.5–16.5`, `M_UV = −21.15`; `< 1.04 × 10⁻⁴` for `z = 16.5–18.5`, `M_UV = −21.32`).

## Confidence

High confidence in the `0%` false-positive rate (`0/22` real impostors, `0/20` blinded impostors, `0/7` novel finalists in native `cal.fits`) and live `SJ0615-3584` recovery. We explicitly document the simulation-vs-real gap: blinded strict recovery is conservative (`TPR = 10%` across `m_UV = 27.2–29.5` vs. `66.7%` on bright spectroscopic controls) because `≥ 2.5 mag` break and `M4` spike gates reject marginal or crowded injections, while crowding reduces bright recovery by `ΔC = 0.089` (`f_unblended = 0.775`). Using `C_full` propagates both losses into `Σ_95` and `Φ_95`; `m_UV ≥ 29.0 AB` is flagged unconstraining (`C = 0%`).

## Left out

Source-plane lensing magnification maps for Bullet Cluster and SPT-CL J0615-5746, galaxies fainter than `m_UV ≥ 29.0 AB` (`C = 0%`), and POPPIES pointings lacking 8-band coverage remain outside this image-plane null.

## Open questions

- Applying calibrated lensing maps (`μ > 3`) for Bullet Cluster and SPT-CL J0615-5746 to constrain intrinsic `z > 15` UVLF fainter than `M_UV = −19.5`.
- Deep NIRSpec PRISM spectroscopy of `SJ0615-3584` and future 8-band POPPIES dropouts near `m_UV ≈ 28–29 AB`.

## Reproduce

Run `reproduce.py` (pure Python 3 stdlib, offline) to verify 3-field totals, disjointness clearances, sealed commitments, benchmark tallies, zero-leakage checks, and Planck 2018 `Σ_95` / `Φ_95` integration (`< 0.02%` agreement).

## Corrections

- 2026-12-19: Initial submission.
