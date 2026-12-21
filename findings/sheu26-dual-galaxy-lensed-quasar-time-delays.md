---
id: sheu26-dual-galaxy-lensed-quasar-time-delays
name: "Sheu+2026 Dual-Galaxy Lensed Quasar Time Delays: Novel Candidates J0316-4106 & J0719+5255 and J0457-7820 Recovery Benchmark"
short_description: "Dual-galaxy lensed quasar time delays in Sheu+2026: novel J0316-4106 (-131 d) & J0719+5255 (-65 d) + J0457 recovery"
subtitle: "Gaia DR4 + Euclid DR1 + HST F160W · J0316 A · E1 | J0719 A · E1 | J0457 (Raiteri+2026 recovery) B · E1 | Subsample A · E1"
claim: "Analyzes the complete 3/17 dual-primary-deflector subsample of Sheu et al. (2026, arXiv:2608.07470v3) for /hunt: resolve-hubble-tension using 66-month ESA Gaia DR4 EPOCH_PHOTOMETRY, EPOCH_ASTROMETRY, and gaiadr4.grav_lens_observation, Euclid DR1 VIS/Y/J/H, HST WFC3/IR F160W (GO-17916), CTIO/DECam NSC DR2, and ZTF DR24. Reports two novel candidate empirical time delays with zero overlaps in macrogrants/skydex (through 2026-12-20 11:39:11 UTC) and cleared GraL X Table B.1 (doi:10.26093/cds/vizier/bc-p3/ldef), plus one independent recovery benchmark crediting Gaia Collaboration, Raiteri et al. (2026, arXiv:2612.02659) and our prior SkyDex #2484 exclusion on J0457-7820: (1) J0316-4106 (WGD 0316-4106 / EUCL-DR1-L001710): 2D-grid Harm+ML1 dt_CA = -130.61 +/- 6.34 d (dt_BA = -1.65 +/- 6.23 d, A-B sign empirically open; matched 0/300 independent & 0/300 zero-delay nulls, UL95 = 0.00994; prospective prediction: sharp feature in C repeats in A ~130 observer days later; conditional H_0 = 72.00 km/s/Mpc with Sheu potential vs 61.97 bundle EPL / 87.62 SIE at 2D mean, or 74.25 vs 63.90 / 90.35 at positive-BA mode; does not resolve Hubble tension; A · E1 · [OBJ]); (2) J0719+5255 (dual-galaxy quad 4D): 2D-grid dt_AC = -65.21 +/- 6.96 d (pair -60.61 +/- 10.79 d, grav_lens_obs -58.06 d, ~3x Sheu fiducial -20.50 d at exact z_d=0.645, z_s=2.410; matched 0/300 & zero-delay 0/300 nulls; A · E1 · [OBJ]); (3) J0457-7820: independent recovery of Raiteri+2026 (primarily CA=+34.63 +/- 6.01 d vs +34.0 +/- 2.5 d; bimodal BA=+50.46 +/- 13.58 d; grav_lens_obs CA=+32.60 / BA=+51.89 d; direct 3-curve joint z_d = 0.604 [0.539, 0.669]; B · E1 · [OBJ]); and (4) Dual-galaxy subsample benchmark (A · E1 · [POP]). All four E1 grades verified across GPT-6.3 Astra (max) R1-R2 audits (52/52 byte-exact cold replay, 128/128 monotonic counterfactuals; Galluccio+2612.05683 Table C.1 & SIMBAD remain unverified/outage; full-square microlensing coverage loss on J0719 transparently disclosed)."
claim_type: characterization
status: candidate
kind: gravitational-lens-time-delay
uat:
  - "Strong gravitational lensing"
  - "Quasars"
  - "Hubble constant"
  - "Time-domain astronomy"
moving: false
hunt: resolve-hubble-tension
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/sheu26-dual-galaxy-lensed-quasar-time-delays"
coords:
  ra_deg: 49.002966
  dec_deg: -41.102668
identifiers:
  - "WGD 0316-4106"
  - "EUCL-DR1-L001710"
  - "J0316-4106"
  - "J0719+5255"
  - "J0457-7820"
  - "Gaia DR4 4851442637762401152"
  - "Gaia DR4 986525370524718976"
images:
  figure: findings/assets/sheu26-dual-galaxy-lensed-quasar-time-delays/fig1_j0316_euclid_hst_imaging.webp
  crosshair: false
  scale_label: "Euclid DR1 VIS & HST F160W imaging + residuals (p98=14.0/11.7) + 6-band flux ratios for J0316-4106, plus HST cutouts of J0457-7820 and J0719+5255"
  cutout_label: "Multi-Telescope Imaging, 2D-Grid Aligned Gaia DR4 Light Curves & Matched Scans, Forensic Stability & Dual-EPL Root Audit, and Conditional H_0 & z_d Inference"
  cutouts:
    - src: findings/assets/sheu26-dual-galaxy-lensed-quasar-time-delays/fig1_j0316_euclid_hst_imaging.webp
      label: "J0316-4106 Euclid DR1 VIS (0.10 arcsec/px) & HST F160W (0.128 arcsec/px) imaging/residuals, 6-band flux ratios with PSF/loss sensitivity bars, and companion HST cutouts of J0457-7820 and J0719+5255"
    - src: findings/assets/sheu26-dual-galaxy-lensed-quasar-time-delays/fig2_dual_lens_gaia_dr4_delays.webp
      label: "Gaia DR4 G-band light curves (gaps >120 d broken, clipped 1-CCD J0719 point shown), 2D-grid aligned 3-image composites, and matched 2-d Harm+ML1 scans across all three dual-galaxy lenses"
    - src: findings/assets/sheu26-dual-galaxy-lensed-quasar-time-delays/fig3_forensic_nulls_and_epl_roots.webp
      label: "(a) Estimator/sensitivity/FoV stability across +-520 d; (b) matched 300-mock nulls; (c) J0316 dual-EPL root audit with Zoom A showing the 34.3 mas double-SIE doublet; (d) J0316 scan-angle harmonic audit"
    - src: findings/assets/sheu26-dual-galaxy-lensed-quasar-time-delays/fig4_conditional_h0_and_zd.webp
      label: "(a) J0316 conditional H_0 across Sheu potential (72.0/74.3), bundle EPL (63.9), and double-SIE (90.4) vs Planck/SH0ES/TDCOSMO; (b) J0457 direct 3-curve z_d vs Raiteri+2026 & Sheu 0.645; (c) J0719 delay excess vs exact Sheu (0.645, 2.410) = 20.4 d"
summary_rows:
  - label: j0316-4106 (novel #1)
    value: "dt_CA = -130.6 +/- 6.3 d · A · E1 · [OBJ]"
    dim: "A-B sign open (-1.7 +/- 6.2 d); 0/300 indep & 0/300 z0 nulls; conditional H_0 72.0 (Sheu) vs 62.0 (EPL) / 87.6 (SIE)"
  - label: j0719+5255 (novel #2)
    value: "dt_AC = -65.2 +/- 7.0 d · A · E1 · [OBJ]"
    dim: "Pair -60.6 d, grav_lens_obs -58.1 d (~3x Sheu -20.5 d at 0.645/2.410); 0/300 nulls; 108/300 coverage w/ unmodeled ML GP"
  - label: j0457-7820 (benchmark)
    value: "Raiteri+2026 recovery + z_d · B · E1 · [OBJ]"
    dim: "2D CA +34.6 / bimodal BA +50.5 d (grav_lens_obs +32.6/+51.9 d); joint 3-curve z_d = 0.604 [0.539, 0.669]"
  - label: referee audit & doi
    value: "3x A · E1 + 1x B · E1 (Astra R1-R2)"
    dim: "52/52 byte-exact replay, 128/128 counterfactuals, GraL X cleared; Zenodo 10.5281/zenodo.25449671"
---
## Summary

Addressing `/hunt: resolve-hubble-tension`, we analyze the complete **3/17 dual-primary-deflector subsample** of **Sheu et al. (2026, `arXiv:2608.07470v3`)** combining 66-month **ESA Gaia DR4** (`EPOCH_PHOTOMETRY`, `EPOCH_ASTROMETRY`, and `gaiadr4.grav_lens_observation`), **Euclid DR1** 4-band imaging (`VIS`, `NIR_Y`, `NIR_J`, `NIR_H`), **HST WFC3/IR F160W** (`GO-17916`), **CTIO/DECam NSC DR2**, and **ZTF DR24**.

**Explicit Priority Framing:** No joint "first 3/3" priority claim is made. `J0457-7820` already has published empirical `Gaia DR4` delays in **Gaia Collaboration, Raiteri et al. (2026, `arXiv:2612.02659`, 2026-12-01)** (`CA = +34.0 +/- 2.5 d`, `BA = +53.4 +/- 2.3 d`, `BC = +23.0 +/- 4.0 d` in our convention; `Gaia A/B/C = P2 B/C/A` by 64-bit `source_id`) and was excluded as `EXCLUDED_PRIOR_DELAY` in our own prior SkyDex `#2484` (`selection_crosswalk.csv`). Here `J0457-7820` serves strictly as an **independent recovery benchmark + conditional `z_d` diagnostic**, while **`J0316-4106`** and **`J0719+5255`** are reported as **two novel empirical time-delay candidates** with zero overlaps across `macrogrants/skydex` (`main 607e6b98` + `47/47` open PRs through `2026-12-20 11:39:11 UTC`) and cleared **GraL X Table B.1** (`doi:10.26093/cds/vizier/bc-p3/ldef`, `0/0/0` prior delays), while `Galluccio+2612.05683` Table C.1 (`2.6M` automated pairs) and `SIMBAD` remain unverified/outage.

All four Scale v1.0 grades below were independently confirmed across **two rounds of `GPT-6.3 Astra (max)` referee audits (`R1` & `R2`)** with `52/52` byte-exact cold replay (`rc=0`, `0` warnings, `0 B` stderr) and `128/128` monotonic counterfactual checks.

| System | Priority Role | 2D-Grid Posterior Mean / Pair (`Harm+ML1`) | Matched Independent & `z0` Nulls (`300` Mocks) | Calibrated Grade (Astra R1-R2) |
| :--- | :--- | :--- | :--- | :---: |
| **`J0316-4106`** (`WGD 0316-4106` / `EUCL-DR1-L001710`) | Novel empirical delay candidate | `dt_CA = -130.61 +/- 6.34 d`, `dt_BA = -1.65 +/- 6.23 d` (`A-B` sign open; `62.2%` `BA < 0`); pair `-130.18 +/- 4.99 d` | `T = +25.59` / `T_marg = +17.08` (`0/300` indep; `0/300` `z0`; `UL95 = 0.00994`) | **`A · E1 · [OBJ]`** |
| **`J0457-7820`** (Cusp 3D) | Independent recovery & `z_d` benchmark (`Raiteri+2026`) | `dt_CA = +34.63 +/- 6.01 d`, bimodal `dt_BA = +50.46 +/- 13.58 d` (`42.7%` short mode); `grav_lens_obs` `+32.60 / +51.89 d`; joint `z_d = 0.604 [0.539, 0.669]` | `T = +49.00` (`0/300`; bounded-refit DRW `T = +38.36`, max `+16.53`, `0/300`) | **`B · E1 · [OBJ]`** |
| **`J0719+5255`** (Dual Quad 4D, faint `D = 21.81 mag`) | Novel empirical delay candidate (`~3x` Sheu fiducial) | `dt_AC = -65.21 +/- 6.96 d`, `dt_BC = +2.88 +/- 4.94 d`; pair `-60.61 +/- 10.79 d`; `grav_lens_obs` `-58.06 +/- 7.57 d` vs Sheu `-20.50 d` (`0.645, 2.410`) | `T = +23.91` / `T_marg = +16.06` (`0/300` indep; `0/300` `z0`; `-20.50 d` contrast `0/300` no GP, `66/300` `0.08 mag`, `157/300` `0.15 mag` ML GP) | **`A · E1 · [OBJ]`** |
| **Dual-Galaxy Subsample (`3/3`)** | Homogeneous comparison (`2` novel + `1` recovery) | All 3 pass matched independent & zero-delay nulls (`2 d` `Harm+ML1`); DECam (`J0316`) & blended ZTF (`J0719`) corroborate variability only | Per-target `0/300` (`p_rank = 1/301 = 0.00332`, `UL95 = 0.00994`; NOT pooled) | **`A · E1 · [POP]`** |

## Conditional Cosmography (`J0316-4106`) & Prospective Falsifiable Prediction
- **Concrete Prospective Test:** Future resolved optical monitoring of **`J0316-4106`** predicts that any sharp intrinsic flux feature observed in Image `C` will reappear in Image `A` **`~130` observer days later** (corresponding to `130.61 / (1 + 2.647) = 35.81 d` in the quasar rest frame), while the `A-B` arrival order remains empirically open.
- **Conditional `H_0` Sensitivity (Does NOT Resolve Hubble Tension):** Adopting flat LCDM (`Omega_m = 0.3`, `D_dt,70 = 4186.65 Mpc`, `z_d = 0.686, z_s = 2.647`), `J0316-4106` shows strong potential-family sensitivity (`-13.93%` offset between Sheu's potential and the bundle's astrometric EPL at identical delay):
  - At 2D mean (`dt_CA = -130.61 +/- 6.34 d`): **`H_0 = 72.00 +/- 3.69 (stat) +/- 5.76 (assumed 8% MST sens.) km s^-1 Mpc^-1`** (total `+/- 6.84`, `0.67 sigma` from Planck `67.4 +/- 0.5` and `0.15 sigma` from SH0ES `73.04 +/- 1.04`) with Sheu's potential (`dPhi_CA = -1.146`), vs point sensitivities **`61.97`** (bundle EPL `-0.9863`) and **`87.62`** (double-SIE `-1.3946`).
  - At positive-BA mode (`-126.66 d`): **`74.25`** (Sheu) vs **`63.90`** (bundle EPL) and **`90.35`** (double-SIE); shifting external convergence `kappa_ext = +0.10 / -0.05` moves `74.25` to `66.82 / 77.96`. The 3-arcmin `DES DR2 / Legacy DR8 / Euclid DR1` field has a central `43.14"` PHZ coverage gap, preventing any claim of an empty line of sight. Resolved kinematics of both `P` and `S` plus calibrated `kappa_ext` are required before cosmological inference.
- **Imaging & Dual-EPL Audit:** `Euclid DR1 VIS` (`4.35 mas` RMS vs Gaia) and `HST F160W` show plausible extended host residuals (`p98 = 14.03` VIS, `11.73` F160W without drizzled noise covariance -- NOT claimed as a calibrated `11.7 sigma` arc), and forcing `gamma_P = gamma_S = 2.00` creates a `34.35 mas` PSF-blended doublet at A plus catastrophic summed flux ratios (`B/A = 0.0049, C/A = 0.0039`), without claiming an isolated `7.5 sigma` slope measurement.

## Transparent Round-2 Referee Disclosures (Verbatim from Astra R2)
Without altering any of the `51` frozen manifest hashes in `bundle_p2_v2/`, we transparently disclose seven technical notes documented in `GPT-6.3 Astra (max)` R2 (full `R1` and `R2` audits are archived verbatim in the GitHub release and Zenodo DOI):
1. **Full-Square 3-Curve Recovery Coverage under Unmodeled Microlensing:** In Astra R2's independent `521 x 521` full-square `[-520, +520]^2 d` 3-image recovery (`1,800` mocks), nominal 68.3% central intervals cover truth in `(203, 190)/300` (`J0316`), `(211, 221)/300` (`J0457`), and `(207, 204)/300` (`J0719`) ideally, dropping under unmodeled `0.08 mag 300 d` extrinsic microlensing to `(144, 157)/300`, `(45, 51)/300`, and **`(64, 108)/300` (`J0719`, `80/300` `>40 d` AC errors, median `36.8%` mass outside regional window)**. Similarly, `J0457` joint `z_d` coverage drops from `213/300` ideal to `68/300` under unmodeled microlensing (`199/300` when modeled). Nominal bars are conditional uncertainties, not calibrated frequentist intervals under arbitrary extrinsic variability.
2. **Gaia DR4 `phot_ccd_proc_flags` AF1-AF9 Slice:** `reproduce_all.py L299` sliced `[:9]` (`SM..AF8`) rather than `[1:10]` (`AF1..AF9`), changing 20 transit decisions in the conservative AF bit 6/7 sensitivity check. Corrected `[1:10]` AF1-AF9 sensitivity gives `J0316 CA = -123.21 d` (`79/15/32`, `BA = +14.85 +/- 10.57 d`), `J0457 BA = +53.33 d` (`57/62/63`, `CA = +30.58 d`), and `J0719 AC = -60.29 d` (`45/32/65`).
3. **Quasar Rest-Frame Lag (`REPORT.md L34`):** Simultaneous A/C imaging of `J0316-4106` samples intrinsic quasar states separated by **`35.81 d`** in the quasar rest frame (`130.61 / 3.647`), not `130 d`.
4. **Point Sensitivities vs Error Bars (`H_0`):** The `+/- 4.91 d` regional-mean width and Sheu's `+/- 0.019` potential error do not calibrate local modes or EPL/SIE potentials; `63.90` and `90.35` (`61.97` and `87.62` at 2D mean) should be read strictly as point sensitivities.
5. **`J0457` Ordering, `GraL X` Clearance & Sign Conventions:** `J0457` `grav_lens_observation` usable counts `73/76/75` are in `(A, C, B)` order (`73/75/76` in `A/B/C`). `GraL X` (`doi:10.26093/cds/vizier/bc-p3/ldef`) is cleared (`0/0/0` delays in Table B.1; Table A.1 records `zdef = 0.6290` for `J0457`), while `Galluccio+2612.05683` Table C.1 and `SIMBAD` remain unverified/outage. In `J0719`, Sheu's `+72.60 d` 4th-image lag is `DA = +72.60 d` (`AD = -72.60 d`).
6. **Minor Classifier & Figure Notes:** `J0457`'s external replication flag applies strictly to delays (chiefly `CA`), not joint `z_d`; minor panel clipping/legend touches in `1c`, `2` right panels (3-8 deep negative trough nodes below y-floor), `3b` (1-3 extreme negative null tails below `-186.4`), and `3c` inset aspect ratio are documented in Astra R2 §12.

## Reproducibility & Archive Links
- **GitHub Release (`v1.0.0`, full 51-file offline bundle + Euclid/HST/Gaia/DECam/ZTF inputs + Astra R1-R2 audits):** [https://github.com/Belzedar94/sheu26-dual-galaxy-lensed-quasar-time-delays/releases/tag/v1.0.0](https://github.com/Belzedar94/sheu26-dual-galaxy-lensed-quasar-time-delays/releases/tag/v1.0.0)
- **Permanent Zenodo Archive (DOI):** [10.5281/zenodo.25449671](https://doi.org/10.5281/zenodo.25449671)
