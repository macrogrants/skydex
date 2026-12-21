---
id: native-uvis-jwst-highz-lyc-leaker-null
name: "Native-Exposure HST/UVIS x JWST/NIRSpec High-z Lyman-Continuum Leaker Audit"
short_description: "Native-exposure 2D competing-model audit of 717 JWST-NIRSpec z=2.45-4.10 tests sets calibrated LyC leaker bounds"
claim: "A joint 2D competing-model Lyman-continuum search across 717 deep multi-exposure HST WFC3/UVIS x JWST NIRSpec DJA v4.4 galaxy-band tests (678 unique grade-3 z=2.45-4.10 galaxies in GOODS-S, GOODS-N, EGS, COSMOS, and previously unaudited SSA22/LACES, each covered by >=8 native _flc.fits frames registered to Gaia DR3) blindly recovers 2 known AGN LyC emitters (including LACES-86861/AGN04 at +24.61 sigma across 5 independent visits), exposes all 47 uncatalogued native-audited leads as offset foreground interlopers (21), wrong or blended redshifts (15), drizzle/noise collapses (8), single-visit or bidirectional transfer failures (2), or an unconfirmed faint lead (SSA22 10007), and establishes 95% CL bounds of f_leaker < 0.42% nominal (< 0.74% real-control-gap-adjusted) at m_LyC <= 28.0 AB alongside aperture-matched clean-sample stack limits f_esc,abs < 5.8% (F275W) and < 2.3% (F336W)."
claim_type: null-result
status: candidate
kind: null-result
moving: false
hunt: high-z-lyman-continuum-leakers
topic: extragalactic
uat:
  - Reionization
  - High-redshift galaxies
  - HST photometry
  - James Webb Space Telescope
  - Lyman-alpha galaxies
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
reported_to: "not yet"
survey: "HST WFC3/UVIS (UVCANDELS, HDUV, LACES, UVUDF) + JWST NIRSpec/NIRCam (DJA v4.4) + Gaia DR3"
data_release: "HST HAP native _flc.fits (PIDs 12534, 13872, 14747, 15647), DJA NIRSpec v4.4, Gaia DR3"
identifiers:
  - "LACES-86861 / AGN04 (SSA22 positive control, z=3.1058)"
  - "GOODS-N QSO 7185 (positive control, z=3.415)"
  - "SSA22 10007 (open lead, z=3.3184, unconfirmed)"
  - "HST WFC3/UVIS F275W/F336W native _flc.fits (674 exposures)"
viewer: figure
images:
  figure: findings/assets/native-uvis-jwst-highz-lyc-leaker-null/figure.webp
  figure_caption: "Four-panel summary of the native-exposure HST WFC3/UVIS x JWST NIRSpec Lyman-continuum audit across 717 galaxy-band tests in 5 fields. (A) Real 1.2\"x1.2\" native F336W visit-split stacks showing blind recovery of known positive control LACES-86861 (+24.6 sigma; Visit A +15.7 sigma, Visit B +18.7 sigma), a single-visit artifact exposed only by visit splitting (GOODSS 105581; Visit 20 spurious vs Visit 19 empty), and an H2 offset foreground interloper (SSA22 1005, 0.36\" off, dBIC=-288). (B) Minimum bidirectional out-of-sample S/N vs full-stack H1 S/N showing 0/715 uncatalogued survivors, 0/36 full-pipeline real negative false positives, and clear separation of LACES-86861. (C) Blinded N=50 Moffat+Poisson synthetic ROC (AUC=0.995; 80.0% TPR, 0.0% FPR) contrasted with real-control calibration (45.2% TPR, 0.0% full-pipeline FPR) illustrating the measured -34.8% simulation-to-real TPR gap. (D) 210-trial real-native-FLC injection completeness C(m_LyC) and resulting 95% CL f_leaker upper bounds (nominal and real-gap-adjusted) plus clean-sample stack limits."
summary_rows:
  - label: "audited sample"
    value: "717 galaxy-band tests (678 unique DJA v4.4 grade-3 z=2.45-4.10 galaxies, >=8 native _flc.fits each, 5 fields)"
  - label: "blind recoveries"
    value: "2 known AGN LyC controls recovered (LACES-86861 +24.61 sigma, 5/5 visits, 8/8 perturbations); 0/715 new leakers"
  - label: "calibration & gap"
    value: "Blinded N=50 AUC=0.995 (80.0% TPR, 0% FPR) vs real controls 45.2% TPR (14/31), 0% full FPR (0/36); gap -34.8%"
  - label: "95% CL LyC limits"
    value: "f_leaker < 0.42% (< 0.74% gap-adj.) at <=28.0 AB; stacks f_esc,abs < 5.8% (F275W) & < 2.3% (F336W)"
credit:
  observed_by: "NASA/ESA Hubble Space Telescope (WFC3/UVIS Programs 12534, 13872, 14747, 15647); NASA/ESA/CSA James Webb Space Telescope (DAWN JWST Archive NIRSpec v4.4); ESA Gaia DR3"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "HST WFC3/UVIS (UVCANDELS, HDUV, LACES, UVUDF), JWST NIRSpec/NIRCam (DJA v4.4), Gaia DR3"
  release: "MAST HST HAP _flc.fits, DJA NIRSpec v4.4, Gaia DR3"
  usage_rules: "Public archival data via MAST AWS Open Data, DAWN JWST Archive, and ESA Gaia Archive"
known_check:
  date: "2026-12-19"
  sources:
    - "Fletcher et al. (2019, arXiv:1806.01741) and Nakajima et al. (2020, arXiv:1909.07396) for SSA22/LACES"
    - "Zhu et al. (2024, arXiv:2409.20349) and Kerutt et al. (2024, arXiv:2312.08791) for GOODS-S/UVUDF"
    - "Wang et al. (2025, arXiv:2308.09064) and Smith et al. (2024, arXiv:2401.03094) for UVCANDELS"
    - "SIMBAD 2\" coordinate cross-matches and prior Skydex LyC audits (coadd-aperture and UVUDF-MUSE studies)"
  result: "Two recovered detections match published AGN LyC emitters (LACES-86861/AGN04 and GOODS-N QSO 7185) and are held out as positive controls. All 16 SSA22/LACES targets and all 674 native _flc.fits exposure-level fits are new relative to prior coadd-aperture Skydex audits."
reproduce:
  command: "python3 findings/code/native-uvis-jwst-highz-lyc-leaker-null/reproduce.py"
  files:
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/reproduce.py
      label: "Offline pure-stdlib script verifying sample counts, lead dispositions, sim-real gap, completeness bounds, stacks, and SHA-256 audit receipt"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/summary.json
      label: "Machine-readable summary of five-field counts, control calibration, completeness grid, and 95% CL bounds"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/modeling_experiment.json
      label: "SHA-256-sealed modeling-experiment/v1 bundle (bidirectional visit transfer, 8 perturbations, leakage check, Moffat concealment, real/blind controls)"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/modeling_audit_receipt.json
      label: "Machine-generated modeling audit receipt (verdict: pass, 0 vetoes, 0 unconstraining nulls)"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/native_leads_audit.csv
      label: "Per-target native _flc.fits competing-model, bidirectional transfer, and NIRSpec dispositions for all 60 native-audited leads and SSA22 targets"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/real_controls_calibration.csv
      label: "Real positive (31) and negative (36) control scores used to calibrate the simulation-to-real gap"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/completeness_and_limits.csv
      label: "210-trial real-native-FLC Moffat+Poisson injection-recovery completeness grid (F275W and F336W)"
    - path: findings/code/native-uvis-jwst-highz-lyc-leaker-null/clean_stack_photometry.csv
      label: "Fixed-center 1.35x aperture-corrected photometry for all 717 audited galaxy-band tests used in the clean-sample stacks"
---

## Evidence

Earlier high-redshift Lyman-continuum (LyC) searches on drizzled Hubble Space Telescope (HST) mosaics used circular apertures that miss compact sub-kiloparsec clumps while admitting nearby foreground interlopers, single-visit artifacts, and correlated drizzle noise. We indexed 674 native charge-transfer-efficiency-corrected WFC3/UVIS `_flc.fits` exposures across four archival programs (UVCANDELS, HDUV, LACES, and UVUDF) in five deep fields: GOODS-S, GOODS-N, EGS, COSMOS, and previously unaudited SSA22.

We matched these exposures to deduplicated grade-3 JWST NIRSpec redshifts from DAWN JWST Archive (DJA) v4.4 with strict red-leak cutoffs (`z >= 2.45` in F275W; `z >= 3.10` in F336W) and at least eight native frames per test, yielding 717 galaxy-band tests across 678 unique galaxies (GOODS-S F336W: 274; GOODS-N F336W: 240, F275W: 75; EGS F275W: 110; COSMOS F275W: 2; SSA22 F336W: 16). Registering 135 of 155 visits directly to Gaia DR3 stars measured an empirical native PSF width of `0.0897"` and removed astrometric shifts up to `0.17"`.

Every SSA22 galaxy and every Stage-1 multi-band lead (`>= 2.8 sigma`) was fitted directly on native `_flc.fits` pixels using an unbiased sky-annulus variance likelihood—eliminating the `-2` to `-6 sigma` negative bias from low-count Poisson `ERR` weighting. Four continuous models competed within `0.44"`: null sky (`H0`), co-spatial LyC (`H1`, `r <= 0.19"`), offset interloper (`H2`, `0.21"-0.44"`), and detector-Y CTE streak or sky blob (`H3`), paired with out-of-sample bidirectional half-exposure/visit transfer and NIRSpec 1D line vetting.

## Measured

Two published AGN LyC emitters inside the blind footprint were recovered as positive controls: `LACES-86861 / AGN04` (`z = 3.1058`, 20 SSA22 FLCs across 5 visits) reached `+24.61 sigma` (`m_F336W = 27.66 AB`, `Delta BIC(H1-H0) = +570.1`, `Delta BIC(H1-H2) = +539.6`, `Delta BIC(H1-H3) = +240.1`), passing odd/even and visit-split bidirectional transfer (`OOS +15.70/+18.67 sigma`), `8/8` perturbation sweeps with zero bound hits, and two-radius Moffat core concealment (`0.055"` and `0.090"`). `GOODS-N QSO 7185` (`z = 3.415`) was also recovered (`+4.62 sigma`).

Across the 715 uncatalogued tests (`187` F275W, `528` F336W), zero confirmed LyC leakers survived. All 47 native-audited leads decomposed cleanly: 21 (`44.7%`) `H2` offset interlopers (e.g., `SSA22 1005`, `0.36"` off, `Delta BIC = -288.3`), 15 (`31.9%`) wrong or blended DJA redshifts (e.g., `GOODSN 82961`, `z_phot = 1.56`; `SSA22 20044`, unexplained `3.3487 um` line), 8 (`17.0%`) sub-4-sigma collapses on native exposures, 2 (`4.3%`) single-visit or bidirectional failures (`GOODSS 105581`, spurious in Visit 20 vs empty in Visit 19; `GOODSS 109613`, `0.174"` offset), and 1 (`2.1%`) faint unconfirmed open lead (`SSA22 10007`, `z = 3.3184`, `+4.99 sigma`, `O3/O2 = 6.57`, withheld for failing bidirectional transfer `OOS +2.38/+1.17 sigma` and hitting the PSF-width bound).

## Inferred

Injecting 210 Moffat (`beta = 2.5`) plus Poisson leakers into real native blank-sky stacks gives `100.0%` full-gate completeness to `m_LyC = 28.0 AB` in F275W (`+11.44 sigma`) and F336W (`+16.50 sigma`), dropping to `40.0% / 93.3%` at `28.5 AB` and `13.3% / 73.3%` at `29.0 AB`. Zero uncatalogued detections yield nominal 95% CL bounds `f_leaker < 0.42%` (`<= 28.0 AB`), `< 0.53%` (`28.5 AB`), and `< 0.73%` (`29.0 AB`). Scaling by our measured simulation-to-real sensitivity factor (`0.4516 / 0.8000 = 0.5645`) gives conservative gap-adjusted limits of `< 0.74%`, `< 0.93%`, and `< 1.29%`.

Unbiased `1.35x` encircled-energy-corrected stacks of clean non-interlopers show no flux (`F275W`: `N = 159`, `SNR = -0.72`, `m_LyC > 31.86 AB`; `F336W`: `N = 416`, `SNR = -0.73`, `m_LyC > 33.17 AB`; native `SSA22`: `N = 12`, `SNR = +0.27`, `m_LyC > 31.91 AB`). Assuming `(L_1500/L_900)_int = 3.0`, stacked absolute escape fractions are `f_esc,abs < 5.8%` (`F275W`, `z_med = 3.27`) and `< 2.3%` (`F336W`, `z_med = 3.48`) under Inoue et al. (2014) IGM transmission, or `< 5.2%` and `< 2.1%` under Steidel et al. (2018).

## Confidence

High confidence in the null bounds. A frozen blinded synthetic challenge (`N = 50`) reached `ROC AUC = 0.9952`, `80.0%` TPR (`20/25`), and `0.0%` FPR (`0/25`). Real-control calibration across 31 positives (7 Gold LyC leakers plus 24 compact F435W-selected low-z UV galaxies) and 36 negatives (11 forensic interlopers plus 25 blank-sky stacks) achieved `45.2%` TPR (`14/31`) and `0.0%` full-pipeline FPR (`0/36`; `5.6%` imaging-only before NIRSpec vetting, `rank fraction = 0.8575`). The `-34.8%` simulation-to-real TPR gap stems from extended UV morphology and faint 8-exposure Gold controls near the half-split floor and is folded directly into the gap-adjusted limits. Held-out pixel corruption (`+1e9`, 8 folds) yielded an exact `0.0` leakage delta, and the modeling bundle passes automated audit with zero vetoes.

## Left out

GOODS-S F275W and 17 COSMOS F275W footprints lacked aligned multi-band F275W cutouts in the Stage-1 service and are excluded from the 717-test denominator. Targets with fewer than eight native frames or below DJA grade 3 were omitted, and individual leakers fainter than `m_LyC ~ 29.0 AB` remain in the low-completeness regime.

## Open questions

Whether `SSA22 10007` (`z = 3.3184`, `+4.99 sigma`, `O3/O2 = 6.57`, single optical/IR host) is a faint `m_LyC ~ 29.1 AB` leaker just below the half-split threshold or a compact noise spike requires deeper rest-UV imaging or high-S/N Ly-alpha peak-separation spectroscopy.

## Reproduce

Run `python3 findings/code/native-uvis-jwst-highz-lyc-leaker-null/reproduce.py` (Python 3 standard library, offline, under 1 second) to verify bundle integrity, zero audit vetoes, sample counts, lead dispositions, real-control calibration, completeness-adjusted `f_leaker` limits, and clean-sample `m_LyC` and `f_esc,abs` stacks from the bundled CSV and JSON files.
