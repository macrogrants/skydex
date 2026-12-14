---
id: euclid-dr1-qso-covar-crn-3-lensed-quasars
name: "Three Unclaimed Euclid DR1 Compact Lensed-Quasar Candidates (QSO-CoVar-CRN v2)"
batch_count: 3
short_description: "Three unclaimed Euclid DR1 compact lensed-quasar candidates (1.18–1.97\") isolated by zero-leak QSO-CoVar-CRN v2"
subtitle: "Wave 5 QSO-CoVar-CRN v2 batch · 3 KEEP_GOLD compact pairs (W5G017, W5G011, W5G018) · ΔBIC_2vS 430–1191 · Headline no-MER AUC 0.9637"
claim: "Batch catalog of three high-confidence, 100% unclaimed compact lensed-quasar candidates in ESA Euclid DR1 (W5G017 / J113117.43+751236.9 at sep = 1.204\", z = 0.70, ΔBIC_2vS = 1190.8; W5G011 / J042955.46-482138.8 at sep = 1.973\", z = 2.0391, C2 PHZ z = 2.05, ΔBIC_2vS = 539.6; W5G018 / J183538.06+625224.2 at sep = 1.185\", z = 1.8597, shared Mg II i-band excess, ΔBIC_2vS = 430.3) discovered across 21,292 unique quasars by zero-leak QSO-CoVar-CRN v2 (headline Euclid-49 no-MER ROC-AUC = 0.9637; Full-237 Gaia-only 0.8810 with 3.60x Star-QSO rejection at 90% TPR). All three pass 6-gate astrometry, Euclid PHZ, 4-band empirical-PSF 2-PSF modeling, 8–9-band optical+NIR lens-vs-star SED vetting, and live 21-catalog prior-claim clearance, and require spatially resolved follow-up spectroscopy to confirm gravitational lensing versus dual AGN. Three KEEP_SILVER candidates, three red-team-killed contaminants, and fifteen blindly recovered known lens controls are transparently logged under Left out."
claim_type: "candidate detection"
status: candidate
kind: lensed-quasar-candidate
known_host: true
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-14"
viewer: figure
coords:
  ra_deg: 172.8226119
  dec_deg: 75.2102561
  epoch_mjd: null
identifiers:
  - "J113117.43+751236.9"
  - "SDSS J113117.57+751236.7"
  - "Gaia DR3 1079489898991571584"
  - "J042955.46-482138.8"
  - "Gaia DR3 4787886089673932672"
  - "J183538.06+625224.2"
  - "Gaia DR3 2160102708593050368"
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 20
  survey: auto
  blink_surveys: ["dss2", "ps1", "legacy", "unwise"]
  scale_label: '5" (lead W5G017 J113117.43+751236.9, sep 1.204")'
  figure: "findings/assets/euclid-dr1-qso-covar-crn-3-lensed-quasars.webp"
  figure_caption: "Euclid DR1 40×40 px cutouts and 8–9-band optical+NIR AB SEDs for the three KEEP_GOLD unclaimed compact lensed-quasar candidates (rows: W5G017 / J113117.43+751236.9 at z = 0.70, W5G011 / J042955.46-482138.8 at z = 2.04, and W5G018 / J183538.06+625224.2 at z = 1.86). Columns from left to right: Euclid VIS with 1.0\" scale bar and cyan/green C1/C2 centroids; empirical-PSF VIS 2-PSF residual with ΔBIC_2vS and reduced χ²_ν; Euclid NIR_H with forced H magnitudes; and 8–9-band optical+NIR AB SEDs comparing C1 (blue), C2 (red), and the SMC-reddened lens model (dashed green), including the shared Mg II 2798 Å i-band excess at 8001 Å in W5G018."
summary_rows:
  - label: batch catalog
    value: "3 KEEP_GOLD Euclid DR1 candidates"
    dim: "0/3 prior lens/dual-AGN claims · 15 known lens controls recovered · spectroscopy needed"
  - label: W5G017 (lead)
    value: "J113117.43+751236.9 (sep 1.204\", z 0.70)"
    dim: "VLA radio-loud · ΔBIC_2vS = 1190.8 · SMC lens RMS 0.159 vs K0V star 0.328 mag"
  - label: W5G011
    value: "J042955.46-482138.8 (sep 1.973\", z 2.039)"
    dim: "DECam match 0.003–0.056 mag · C2 QSO PHZ z = 2.05 · ΔBIC_2vS = 539.6 · SMC 0.198 vs G5V 0.243"
  - label: W5G018
    value: "J183538.06+625224.2 (sep 1.185\", z 1.860)"
    dim: "Shared Mg II 8001 Å i-z excess (-0.067/-0.105) · ΔBIC_2vS = 430.3 · SMC 0.158 vs K4V 0.191"
  - label: zero-leak ML
    value: "Headline no-MER AUC 0.9637 (with-MER 0.9722)"
    dim: "MER-only 0.7479 · Full-237 Gaia 0.8810 (43.9% vs 12.2% = 3.60× Star-QSO rej at 90% TPR)"
  - label: left-out ledger
    value: "3 KEEP_SILVER + 3 killed + 15 controls"
    dim: "W5M006/W5G013/W5G009 held Silver; W5G015/W5T01/W5M020 killed; 15 known lenses excluded"
reproduce:
  command: "python3 -I findings/code/euclid-dr1-qso-covar-crn-3-lensed-quasars/verify.py"
  files:
    - path: findings/code/euclid-dr1-qso-covar-crn-3-lensed-quasars/verify.py
      label: "Pure Python 3 stdlib clean-room verifier (3-Gold CSV<->JSON parity, 7-band pure/SMC lens OLS regressions, Mg II & DECam checks, zero-leak benchmark & funnel)"
    - path: findings/code/euclid-dr1-qso-covar-crn-3-lensed-quasars/catalog.csv
      label: "Locked 3-row KEEP_GOLD candidate catalog (W5G017, W5G011, W5G018) with astrometry, 2-PSF fits, 8–9-band AB photometry/colors, SED RMS, and QSO PHZ"
    - path: findings/code/euclid-dr1-qso-covar-crn-3-lensed-quasars/summary.json
      label: "Complete locked summary: zero-leak benchmark & null audits, sweep funnel, 3 KEEP_GOLD, 3 KEEP_SILVER, 15 known controls, and 3 killed contaminants"
  repo: null
  data_inputs: "Public ESA Euclid DR1 VIS, NIR-Y, NIR-J, NIR-H mosaics, MER, and PHZ catalogs; ESA Gaia DR4 and DR3 astrometry/photometry; Quaia; Milliquas v8; unWISE; DESI DR1; CDS SIMBAD and 21 live CfA VizieR strong-lens/dual-QSO/double-star catalogs."
credit:
  observed_by: "ESA Euclid mission (DR1 VIS, NIR-Y, NIR-J, NIR-H, MER, PHZ); ESA Gaia mission (DR4, DR3); CFHT MegaCam, Subaru HSC, Pan-STARRS1, CTIO DECam; NASA WISE/unWISE; NRAO VLA"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "ESA Euclid DR1 (VIS, NIR-Y/J/H, MER, PHZ), ESA Gaia DR4/DR3, Quaia, Milliquas v8, unWISE, DESI DR1"
  release: "Euclid DR1 (2026); Gaia DR4 (2026-12-02) & DR3; Milliquas v8; Quaia; DESI DR1"
  usage_rules: "Public archival data (ESA Euclid, ESA Gaia, CDS SIMBAD/VizieR, Quaia/unWISE, DESI DR1); no proprietary restrictions."
known_check:
  date: "2026-12-14"
  sources:
    - "CDS SIMBAD (15\" cone search across all three systems)"
    - "21 live CfA VizieR strong-lens, dual-quasar, QSO, and double-star catalogs (10\" cone, including Gaia DR3 I/361/lensout, Lemon/GRAL J/MNRAS/520/3305, J/A+A/618/A56, Milliquas v8, CatNorth, WDS)"
    - "VizieR keyword search (lens, Euclid, dual) and web search"
    - "arXiv, Zenodo, and Skydex internal findings catalog"
  result: "0/3 prior gravitational-lens, dual-AGN, or binary-quasar claims across all checked catalogs and literature as of 2026-12-14 (UNCLAIMED_NOVEL_VERIFIED). W5G017 appears in SIMBAD/VizieR only as a single VLA radio quasar (SDSS J113117.57+751236.7), W5G018 only as a single Gaia DR3 AGN (2160102708593050368, z = 1.8597), and W5G011 has zero SIMBAD or lens-catalog matches. Fifteen blindly recovered known lens controls are excluded from this 3-object batch and documented under Left out."
reported_to: "Zenodo preprint (2026-12-14): Concept DOI https://doi.org/10.5281/zenodo.25208011 · Version 1 https://doi.org/10.5281/zenodo.25208012 (https://zenodo.org/records/25208012)"
---

## Evidence

- **Zero-leak `QSO-CoVar-CRN v2` multi-modal benchmark & null audits:** We pair a Gaia DR4 epoch-astrometry and photometric null-space covariance residual network with empirical-PSF two-component Euclid DR1 VIS + NIR (`Y, J, H`) modeling to isolate compact (`0.32"–2.50"`) lensed quasars and dual AGN. Three potential leakage vectors were audited and closed prior to deployment: uniform Wide+Deep MER querying, uniform 40×40 px 4-band cutout extraction with all five protocol availability flags dropped, and 5-fold `StratifiedGroupKFold` with 30" physical-system grouping (`237` rows → `233` unique groups, `0` fold overlaps; analytical gradient checks `< 1.2e-7`). Under zero-leak cross-validation:

| Benchmark Track / Audit | Sample (`N_pos / N_neg`) | ROC-AUC | Key Operational / Null Metric |
|---|---:|---:|---|
| **Headline Euclid 2-PSF + 4-band (`no_mer`)** | `49` (`13 / 36`) | **`0.9637`** | `84.6%` recall @ 5% FPR; `91.7%` all-neg rej @ 90% TPR |
| Euclid 2-PSF + 4-band (`with_mer`) | `49` (`13 / 36`) | `0.9722` | `100.0%` recall @ 5% FPR (disclosed secondary to `no_mer`) |
| Euclid MER-only ablation (`mer_only`) | `49` (`13 / 36`) | `0.7479` | `7.7%` recall @ 5% FPR; `38.9%` all-neg rej @ 90% TPR |
| Full-237 Gaia-only `QSO-CoVar-CRN` | `237` (`123 / 114`) | **`0.8810`** | **`43.9%` Star-QSO rej @ 90% TPR** (`3.60×` vs Gaia IPD RF `12.2%`) |
| Full-237 baseline `gaia_ipd_rf` | `237` (`123 / 114`) | `0.8902` | `12.2%` Star-QSO rej @ 90% TPR (slightly higher overall AUC) |
| Full-237 baseline scalar RUWE+AEN | `237` (`123 / 114`) | `0.5150` | `9.8%` Star-QSO rej @ 90% TPR |
| Missingness-only null (Full-237 / Euclid-49) | `237` / `49` | `0.5171` / `0.3226` | **PASS** (zero availability-shortcut leakage) |
| 20-trial group-permutation null (Full-237) | `237` (`20` trials) | `0.5178 ± 0.0432` | **PASS** (range `0.4464–0.6114`) |
| 20-trial group-permutation null (Euclid-49 fused) | `49` (`20` trials) | `0.5137 ± 0.1372` | **PASS** (range `0.2949–0.7158`) |
| 20-trial group-permutation null (Headline `no_mer`) | `49` (`20` trials) | `0.4739 ± 0.1086` | **PASS** (independent adversarial audit) |

  An additional Wide-vs-Deep depth check confirms that Deep-field negatives (`N = 35`) have `3.9×` higher median peak S/N (`10,174` vs `2,613`) than Wide positives (`N = 13`) yet exhibit negative median `ΔBIC_2v1 = -6.4` versus `+1620.7` for positives; headlining `no_mer = 0.9637` avoids any Wide/Deep MER FWHM bias.

- **Euclid DR1 blind sweep funnel (`722.72 MB < 900 MB` total transfer):** Screening `21,292` unique quasars (from `54,582` Quaia/quasar catalog rows overlapping Euclid DR1) identified `125` compact (`0.32"–2.50"`) Euclid MER pairs. Euclid PHZ star-probability vetting removed `74` pairs and Gaia DR3 proper-motion/parallax vetting removed `19` pairs, leaving `32` survivors: **`15` blindly recovered known lens controls** (excluded from this batch and documented under `## Left out`) and **`17` unclaimed pairs**. Four-band 40×40 px empirical-PSF 2-PSF + Sérsic modeling, all-sky 8–9-band optical+NIR SED fitting, and an independent adversarial red-team audit removed `7` post-4-band vetoes, hard-killed `1` red northern contaminant (`W5G015`), and held `3` risk-bearing pairs at `KEEP_SILVER`, yielding **`3 KEEP_GOLD` unclaimed compact lensed-quasar candidates**:
  - **`W5G017` (`J113117.43+751236.9`, `sep = 1.204"`, `z = 0.70`, `ΔBIC_2vS = 1190.75`):** VLA radio-loud quasar (`SDSS J113117.57+751236.7`, `W1 − W2 = 1.242`) resolved by Euclid VIS and NIR (`Y, J, H`) into two compact point-source cores (`r_rms = 1.50 / 1.55 px`, `χ²_ν = 0.695`, zero Gaia PM at `1.058σ`, `max_phz_star = 0.0069`). Across 8 northern optical+NIR bands (`g_hsc, r_megacam, i_panstarrs, z_hsc, VIS, Y, J, H`), C2 shows blue optical colors (`g − r = +0.179`, `r − z = +0.097`) paired with a rising NIR continuum (`Y − H = +0.495`, `J − H = +0.227`): an SMC-reddened lens model (`ΔE(B−V) = 0.067`) fits 7 bands to **`0.159 mag` RMS** (pure achromatic lens `0.195 mag`), decisively outperforming the best main-sequence star (`K0V`, `0.328 mag` RMS, failing by `0.50 mag` in `g` and `0.36 mag` in `H`), while Euclid QSO PHZ independently places C1 at `z = 0.70` and C2 at `z = 0.90`.
  - **`W5G011` (`J042955.46-482138.8`, `sep = 1.973"`, `z = 2.0391`, `ΔBIC_2vS = 539.57`):** Cleanly resolved twin point sources across all four Euclid bands (`r_rms = 1.54 / 1.53 px`, `χ²_ν = 0.423`, `W1 − W2 = 1.230`, zero Gaia PM at `1.085σ`, `max_phz_star = 0.0123`) and four resolved ground-based DECam bands (`g, r, i, z`). Component optical colors match to **`Δ(g − r) = +0.056`**, **`Δ(r − i) = −0.027`**, and **`Δ(i − z) = −0.003 mag`**, SMC-reddened lensing (`ΔE(B−V) = 0.181`) beats the best stellar template (`0.198` vs `G5V` `0.243 mag` RMS, max error `0.310` vs `0.422 mag`), and Euclid QSO PHZ independently places C2 at **`z = 2.05`** (`logL = -6.26`), matching Quaia's `z = 2.0391`.
  - **`W5G018` (`J183538.06+625224.2`, `sep = 1.185"`, `z = 1.8597`, `ΔBIC_2vS = 430.29`):** Spectroscopically confirmed `z = 1.8597` quasar (`Gaia DR3 2160102708593050368`, `W1 − W2 = 1.279`, DR1 Wide survey `5.055°` outside the Euclid Q1 EDF-N footprint) resolved into twin compact cores (`r_rms = 1.51 / 1.60 px`, `χ²_ν = 0.536`, zero Gaia PM at `1.482σ`, `max_phz_star = 0.0034`). At `z = 1.8597`, `Mg II 2798 Å` shifts to **`8001.4 Å`** inside Pan-STARRS `i`-band: **both C1 (`i − z = −0.067`) and C2 (`i − z = −0.105`) exhibit the exact same `i`-band excess over `z_hsc`**, alongside rising forced NIR colors (`Y − H = +0.524`, `J − H = +0.283`; MER `Y − H = +0.519`, `J − H = +0.337`). SMC-reddened lensing fits the 7-band SED to **`0.158 mag` RMS** versus `0.191 mag` for a `K4V` star (which underpredicts `H`-band flux by `0.35 mag` and cannot produce the `i − z = −0.105` dip), with Euclid QSO PHZ assigning C2 `z = 1.55`.

## Measured

### Locked 3-Object `KEEP_GOLD` Candidate Catalog (`0/3` Prior Claims, All `UNCLAIMED_NOVEL_VERIFIED`)

| ID | Designation | Gaia DR3 C1 `source_id` | RA, Dec (deg) | `z_best` (`QSO PHZ C1/C2`) | `sep` (") | PA (°) | `VIS` C1 / C2 | `ΔBIC_2v1` / `ΔBIC_2vS` | `χ²_ν` | `max_pm` (σ) | `max_phz*` | `W1−W2` | Forced `VIS−H` (C1/C2) | 7-Band RMS (Pure / SMC / Star) | `CRN v2` (`no_mer` / fused) |
|---|---|---|---|---|---:|---:|---|---|---:|---:|---:|---:|---|---|---|
| `W5G017` | `J113117.43+751236.9` | `1079489898991571584` | `172.82261, +75.21026` | `0.70` (`0.70 / 0.90`) | `1.204` | `104.21` | `18.66 / 20.62` | `1458.6 / 1190.8` | `0.695` | `1.058` | `0.0069` | `1.242` | `0.496 / 0.885` | `0.195 / 0.159 / 0.328 (K0V)` | `0.6555 / 0.6270` |
| `W5G011` | `J042955.46-482138.8` | `4787886089673932672` | `67.48110, -48.36076` | `2.0391` (`1.75 / 2.05`) | `1.973` | `123.47` | `19.17 / 21.65` | `577.7 / 539.6` | `0.423` | `1.085` | `0.0123` | `1.230` | `0.083 / 0.481` | `0.314 / 0.198 / 0.243 (G5V)` | `0.5781 / 0.5626` |
| `W5G018` | `J183538.06+625224.2` | `2160102708593050368` | `278.90856, +62.87338` | `1.8597` (`0.25 / 1.55`) | `1.185` | `160.13` | `19.33 / 21.63` | `586.1 / 430.3` | `0.536` | `1.482` | `0.0034` | `1.279` | `0.502 / 0.867` | `0.447 / 0.158 / 0.191 (K4V)` | `0.5538 / 0.5469` |

### Resolved 8–9-Band Euclid MER Optical + NIR AB Photometry (C1 / C2)

| ID | Optical System | `u` | `g` | `r` | `i` | `z` | `VIS` | `Y` | `J` | `H` | C2 `g−r` | C2 `i−z` | C2 `Y−H` | C2 `J−H` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `W5G017` C1 / C2 | HSC / MegaCam / PS1 | — | `18.69 / 20.51` | `18.66 / 20.33` | `18.58 / 20.66` | `18.66 / 20.23` | `18.68 / 21.10` | `18.36 / 20.00` | `18.17 / 19.73` | `18.07 / 19.50` | `+0.179` | `+0.424` | `+0.495` | `+0.227` |
| `W5G011` C1 / C2 | DECam | — | `19.15 / 21.79` | `19.04 / 21.73` | `18.87 / 21.54` | `18.84 / 21.51` | `19.18 / 21.66` | `19.03 / 21.31` | `19.08 / 21.08` | `18.98 / 20.89` | `+0.054` | `+0.035` | `+0.422` | `+0.192` |
| `W5G018` C1 / C2 | MegaCam / HSC / PS1 | `19.62 / 23.10` | `19.68 / 22.62` | `19.43 / 21.94` | `19.00 / 21.44` | `19.06 / 21.55` | `19.33 / 21.82` | `19.03 / 20.92` | `18.97 / 20.73` | `18.76 / 20.40` | `+0.676` | `−0.105` | `+0.519` | `+0.337` |

Full component astrometry (`c1_ra/dec`, `c2_ra/dec`), Euclid tile indices (`102163551`, `102021022`, `102157313`), forced NIR colors, and PSF diagnostics (`c2_concentration = 0.747–0.765`, `min_edge_dist_px = 11.09–13.35 px`) are bundled in `catalog.csv` and `summary.json`.

## Inferred

- **Compact lensed quasar versus dual AGN interpretation:** All three systems are consistent with doubly imaged galaxy-scale lensed quasars (with mild differential extinction `ΔE(B−V) = 0.067` on `W5G017`, `0.181` on `W5G011`, and dust reddening preserving the shared `Mg II 2798 Å` `i`-band excess on `W5G018`) or physical kpc-scale dual AGN / projected quasar pairs (`θ = 1.185"–1.973"` corresponds to `8.5–16.5 kpc` projected separation at `z = 0.70–2.04`).
- **Spectroscopy required for physical confirmation:** Broadband optical+NIR imaging and photometric redshifts cannot definitively separate gravitational lensing from a physical dual AGN or a rare chance projection of two quasars at distinct redshifts; spatially resolved spectroscopy of both components is required to confirm any lensing or dual-AGN classification.

## Confidence

Presented as **high-confidence unclaimed compact lensed-quasar candidates requiring spatially resolved follow-up spectroscopy** to confirm lensing versus dual AGN.

- **Strengths:** Clean 2-PSF over 1-PSF and Sérsic preference (`ΔBIC_2vS = 430.3–1190.8`, `χ²_ν = 0.423–0.695`), compact point-source cores well away from cutout edges (`>= 11.09 px`), zero proper motion on C1 (`1.06σ–1.48σ`), very low Euclid stellar probabilities on both components (`max_phz_star <= 0.0123`, C2 `<= 0.0041`), 7-band SMC-reddened lens fits beating the best main-sequence star on all 3/3 candidates, blind recovery of 15 known lens controls in the same sweep, and zero prior lens/dual-AGN claims across SIMBAD, 21 CfA VizieR catalogs, arXiv, Zenodo, and Skydex.
- **Explicit caveats and disclosures:**
  1. **No Gaia DR3 proper motion on C2:** Because the fainter secondary components (`VIS = 20.62–21.65`) fall below Gaia DR3's 5-parameter astrometric limit, stellar-interloper rejection on C2 rests on Euclid PHZ (`<= 0.0041`) and 7–9-band optical+NIR SED fitting rather than direct C2 proper motion.
  2. **Benchmark caveats disclosed by independent audit:** On the matched Euclid-49 benchmark, all `13` positives lie in Wide tiles and `35/36` negatives lie in Deep tiles (handled by headlining `no_mer = 0.9637` rather than `with_mer = 0.9722`), only `N = 1` Star-QSO superposition falls inside Euclid DR1 (`star_qso_rej_at_90tpr = 0.0` on Euclid-49), and univariate `log_dbic_2vs1` alone achieves `ROC-AUC = 0.9701`. On Full-237 Gaia-only CV, `gaia_ipd_rf` (`0.8902`) slightly edges `QSO-CoVar-CRN` (`0.8810`) in overall ROC-AUC while `QSO-CoVar-CRN` achieves `3.60×` higher Star-QSO rejection at `90% TPR` (`43.9%` vs `12.2%`).

## Left out

This `batch_count: 3` submission strictly contains ONLY the three red-team-approved `KEEP_GOLD` candidates (`W5G017`, `W5G011`, `W5G018`). All other shortlisted, killed, and control systems from the same campaign are excluded from `catalog.csv` and transparently documented below (and preserved in `summary.json`):

- **Three `KEEP_SILVER` candidates (held out of Gold batch due to explicit risk factors):**
  - **`W5M006` (`J060819.38-494132.8`, `sep = 0.580"`, `ΔBIC_2vS = 2792`, `z_QSOC = 1.8858`):** Strong unclaimed sub-arcsecond Gaia DR4 twin pair (`G = 19.83 / 19.88`, `BP − RP = 1.12 / 0.99`, both zero PM `1.03σ / 1.02σ`, `ΔPA = 0.02°`, `W1 − W2 = 1.307`), held at `KEEP_SILVER` strictly because Euclid NISP `Y, J, H` fall in a 100%-zero chip gap and no spectroscopy exists yet.
  - **`W5G013` (`J054434.70-412527.1`, `sep = 0.699"`, `ΔBIC_2vS = 399.0`, `z_spec = 1.4186`):** Demoted from Gold due to four compounding risk factors: C1 (`Gaia DR3 4804484557725308672`) shows `2.894σ` scalar / `4.08σ` 2D Mahalanobis PM (`PA = 217.4°`, `79.4°` off the pair axis), a sharp `VIS − Y = +0.94` break (`Δ(VIS − H) = −0.817`) with possible blue seeing bleed in DECam at `0.70"`, slightly broader VIS C2 (`r_rms = 1.70` vs `1.51 px`), and `13` masked `NIR_Y` pixels at `4.56–9.5 px` from C2.
  - **`W5G009` (`J051731.78-500200.2`, `sep = 1.867"`, `ΔBIC_2vS = 1071.6`, `z_Quaia = 1.5895`):** Demoted from Gold due to high foreground `K0V/K1V` halo-star risk: C2 matches a `K0V` stellar SED across 7 bands to **`0.085 mag` RMS** (beating SMC-reddened lensing at `0.133 mag`), carries the highest `phz_star_prob` (`0.038`), and has only a 2-parameter Gaia DR3 solution (`4773420884633967488`, `G = 20.93`) with no PM or parallax constraint.

- **Three Red-Team-Killed contaminants (permanently excluded):**
  - **`W5G015` (`J183516.09+632127.1`, Pass 2 hard kill, `sep = 1.005"`, `z_DESI = 1.5872`):** Red northern contaminant (`M0V–M2V` dwarf or compact `z ≈ 1.10` passive galaxy) that bypassed South-only DECam vetting. Northern Euclid MER photometry (`g − r = +1.388`, `r − i = +1.025`, `i − z = +0.711`, `J − H = 0.000`, `Δ(VIS − H) = −1.218`) yields a pure-lens RMS of `1.228 mag` and Euclid QSO PHZ `logL = −58.97` (vs C1 `−10.62`), decisively ruling out a lensed QSO image.
  - **`W5T01` (`J043020.13-663202.1`, Pass 1 kill, `sep = 1.66"`):** Confirmed `z = 2.428` QSO + foreground Milky Way halo G-star (`Teff = 5750 K`) superposition with a severely edge-clipped Euclid NISP cutout.
  - **`W5M020` (`J044510.91-373345.7`, Pass 1 kill, `sep = 1.44"`):** Confirmed `z = 2.5678` QSO + foreground G/K star superposition (`Gaia DR4 PM = 5.33 mas/yr` at `4.61σ` scalar / `5.5–8.3σ` directional, stellar SED `g − r = +0.49`, `J − H = −0.25`, no `z = 2.57` `H-beta` line in the C2 Euclid NISP spectrum).

- **Fifteen blindly recovered known lens controls (pipeline validation only):** `W5G001` (`QSO B0512-3329A`, `ΔBIC_2vS = 7399.7`), `W5G002` (`J032135.25-644957.9`, `ΔBIC_2vS = 604.4`), `W5G003` (`J120008.76+710701.7`, `ΔBIC_2vS = 308.7`), `W5G004` (`J005722.74-534137.2`), `W5G005` (`J024730.05-382216.6`), `W5G006` (`J033745.44-431208.3`), `W5G007` (`J235220.86-570650.0`), `W5G008` (`J010416.57-540333.1`), `W5G010` (`J061328.50-541926.7`, HST GO-17308 target), `W5G016` (`J015841.38-432503.8`), `W5G019` (`J040148.11-251438.1`), `W5G020` (`J031538.36-352257.9`), `W5G021` (`J090751.78+622442.0`), `W5G023` (`J035501.15-344802.3`), and `W5G029` (`J173613.12+553546.9`). All 15 are logged in `summary.json` and excluded from the 3-object batch.

## Open questions

- **Spatially resolved follow-up spectroscopy (`W5G017`, `W5G011`, `W5G018`):** Long-slit or integral-field optical/NIR spectroscopy (e.g., VLT/MUSE or X-shooter, Keck/LRIS or OSIRIS, Gemini/GMOS, GTC/OSIRIS) aligning the slit along `PA = 104.2°` (`W5G017`), `123.5°` (`W5G011`), and `160.1°` (`W5G018`) will measure C2 redshifts and test matching broad-line profiles (confirming strong gravitational lensing) versus distinct line widths or velocity offsets (identifying physical dual AGN or projected quasar pairs).
- **Foreground deflector detection & lens mass modeling:** Deep PSF-subtracted NIR imaging (or future Euclid deeper stacks / AO / JWST) will search for the lensing galaxy between C1 and C2—particularly in `W5G017` and `W5G018`, where differential SMC reddening suggests dust along the C2 sightline.
- **What would refute a candidate:** Spatially resolved spectroscopy demonstrating that C2 is a foreground Galactic star, a compact non-AGN galaxy, or an unrelated quasar at a different redshift (refuting gravitational lensing, though a distinct-redshift QSO pair would still constitute a projected quasar pair).

## Reproduce

- **Companion preprint (Zenodo Preprint #23, 2026-12-14):** Nikhil Vinay Sharma (2026), *QSO-CoVar-CRN v2: Zero-Leak Multi-Modal Discovery of Three Unclaimed Euclid DR1 Compact Lensed Quasar Candidates and Three Silver Candidates*, Zenodo Concept DOI https://doi.org/10.5281/zenodo.25208011 · Version 1 https://doi.org/10.5281/zenodo.25208012 (https://zenodo.org/records/25208012).
- **Self-contained clean-room verification (`< 1 s`, 100% pure Python 3 standard library):**
  `python3 -I findings/code/euclid-dr1-qso-covar-crn-3-lensed-quasars/verify.py`
  (or `cd findings/code/euclid-dr1-qso-covar-crn-3-lensed-quasars && python3 -I verify.py`).
  Independently verifies strictly 3 `KEEP_GOLD` rows in `catalog.csv` with 100% `CSV <-> summary.json` parity and zero prior claims; recomputes pure-stdlib 7-band (`g, r, i, z, Y, J, H`) pure achromatic and SMC-reddened lens OLS regressions to `< 0.002 mag` across all 3 Gold, 2 8-band Silver, and killed `W5G015`; confirms `W5G018`'s `Mg II 2798 Å` (`8001.4 Å`) `i − z` signature and `W5G011`'s `0.003–0.056 mag` DECam match; verifies all zero-leak benchmark AUCs, `StratifiedGroupKFold` zero-overlap, analytical gradients (`< 1.2e-7`), missingness and 20-trial group-permutation nulls, sweep funnel arithmetic, 15 known lens controls, and the 3-object killed ledger.

## Corrections

- 2026-12-14: initial submission of the three-object `KEEP_GOLD` Euclid DR1 compact lensed-quasar candidate batch (`W5G017`, `W5G011`, `W5G018`) isolated by zero-leak `QSO-CoVar-CRN v2`, framed honestly as candidates requiring spatially resolved follow-up spectroscopy, with full disclosure of three `KEEP_SILVER` candidates, three red-team-killed contaminants, and fifteen blindly recovered known lens controls.
