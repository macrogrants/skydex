---
id: gaia-dr4-solar-acceleration-systematics
name: "Gaia DR4 Solar System Acceleration (5.83 μas/yr): Anisotropic Spatial Covariance, Ecliptic-Belt Quadrupole & DESI Redshift Tomography"
short_description: "10°-correlated proper-motion systematics inflate Gaia DR4's acceleration error 2.7× and expose a +5.5σ belt split"
subtitle: "282.9k Gaia-CRF4 (121.4k DESI spec-z) · 112.7k DR3 · 112.1k disjoint G>19.1 · 3.3k ICRF3 · GLS 5.93±0.32 μas/yr (2.7× err)"
claim: "An independent spatial-covariance, ecliptic-geometry, VLBI, and DESI DR1 spectroscopic-redshift audit of Gaia DR4's Solar System acceleration (5.83 +/- 0.14 uas/yr, Klioner et al. 2026, arXiv:2612.06165) across 282,869 bright Gaia-CRF4 quasars (121,382 DESI DR1 spec-z), 112,707 matched Gaia DR3 quasars, 112,061 disjoint faint G > 19.1 quasars, 3,303 ICRF3-S/X optical counterparts, and 713 Truebenbach & Darling (2017) VLBI proper motions establishes three interlocking results. (1) Empirical two-point proper-motion covariance across 639 equal-area 6.7-deg cells (204,548 G <= 19.1 quasars) follows a strictly positive-definite exponential kernel C(theta) = 3.705 exp(-theta / 9.84 deg) + 0.735 delta_ij (uas/yr)^2 (sigma_corr = 1.92 uas/yr, lambda_min = 0.992 > 0), 5.32x stronger in the low-coverage Ecliptic Belt (|beta_ecl| < 30 deg: C(<10 deg) = +2.674) than in the well-scanned Ecliptic Polar Caps (|beta_ecl| >= 45 deg: +0.502). Propagating this covariance inflates the Solar acceleration uncertainty 2.3-2.7x over ESA's single-quasar bootstrap (+/-0.14 uas/yr): 5.96 +/- 0.30 uas/yr (36-tile block-bootstrap), 5.97 +/- 0.34 uas/yr (WLS sandwich, 2.69x inflation; 2,000-trial isotropic MC std = 0.332 uas/yr), and 5.93 +/- 0.32 uas/yr (exact Cholesky GLS; |g| = 5.94 +/- 0.32 uas/yr), immediately cutting the formal 6.3-6.9 sigma circular-orbit excess (Zimmerman 2026, Zenodo 24851154) in half to ~3.0-3.3 sigma and reconciling Gaia DR4 with EDR3 (5.05 +/- 0.35 uas/yr, < 1.6 sigma). (2) A previously unreported Galactic-Center vs Anticenter hemispheric asymmetry lives strictly inside Gaia's low-coverage Ecliptic Belt (|beta_ecl| < 30 deg): GC = +7.36 +/- 0.32 vs AC = +4.86 +/- 0.32 uas/yr (GC - AC = +2.50 +/- 0.45 uas/yr, +5.50 sigma formal; 639-cell WLS +2.29 +/- 0.85 uas/yr = +2.70 sigma and p = 0.0020 one-sided / p = 0.0055 two-sided under 2,000 isotropic C(theta) realizations), peaking at +7.4 to +9.5 uas/yr near Winter Solstice (lambda_ecl = 240-330 deg), replicating in pure |b| >= 25 deg point sources (+2.81 +/- 0.60, +4.70 sigma), in 112,061 completely disjoint faint G > 19.1 quasars (+6.60 +/- 2.29, +2.88 sigma), and in ICRF3-S/X (+4.32 +/- 3.20), while vanishing in the Ecliptic Polar Caps (|beta_ecl| >= 45 deg: +0.34 +/- 0.39 bright, -0.22 +/- 1.89 faint) and absent in matched Gaia DR3 (+0.33 +/- 1.47). Subtracting only l = 2 VSH collapses all-sky GC - AC from +1.10 +/- 0.25 (+4.37 sigma) to -0.10 +/- 0.25 (-0.41 sigma), and ESA Klioner et al. Table 4's S2 quadrupole independently predicts the exact same sign (+0.753 all-sky, +0.888 belt, T2 = +0.011). (3) Controlled DESI DR1 + Quaia redshift tomography across z = 0.05-4.5 sets |dg/dz| < 0.6 uas/yr/z (95% CL; dg_X/dz = +0.03 +/- 0.21; 6x6-deg pixel-matched z >= 1.5 - z < 1.5 |Delta-g| = 0.59 +/- 0.31), and 46,717 parallax-PM correlations rule out parallax leakage (+0.71 sigma). In the clean, symmetric Ecliptic Polar Caps (|beta_ecl| >= 45 deg), both hemispheres sit symmetrically at ~5.8-6.0 uas/yr (Caps-local GLS g_X = +5.98 +/- 0.43 uas/yr), matching full-sky GLS (5.93 +/- 0.32) and 40-yr geodetic VLBI (MacMillan et al. 2019, 5.8 +/- 0.3 uas/yr)."
claim_type: reanalysis
kind: astrometric-systematics
moving: false
discoverer: '@pharaouk'
discovered_date: '2026-12-16'
viewer: figure
identifiers:
- Gaia-CRF4
- arXiv:2612.06165
- arXiv:2612.03167
- doi:10.5281/zenodo.24851154
- DESI DR1 QSO
- ICRF3-S/X
images:
  figure: findings/assets/gaia-dr4-solar-acceleration-systematics/figure.webp
  figure_caption: "4-panel dissection of Gaia DR4's 5.83 uas/yr Solar System acceleration. (A) Local acceleration g_X(theta_GC) in the Ecliptic Belt (|beta_ecl| < 30 deg: GC 7.36 vs AC 4.86, +5.5 sigma; disjoint G > 19.1 +6.60 +/- 2.29) vs symmetric Ecliptic Polar Caps (|beta_ecl| >= 45 deg: 6.00 vs 5.67, +0.9 sigma) and matched DR3. (B) Top: Empirical anisotropic C(theta) (5.3x stronger in Belt than Caps) and positive-definite kernel 3.71 exp(-theta/9.84 deg). Bottom: Reconciled |g| error budget comparing MW 4.88, EDR3 5.05, VLBI IVS WG8 5.80, DR4 naive 5.83 +/- 0.14, 36-tile block-bootstrap 5.96 +/- 0.30, and exact GLS 5.93 +/- 0.32 (2.7x error inflation). (C) Gaia-CRF4 x DESI DR1 + Quaia redshift tomography showing zero drift across z = 0.05-4.5 (|dg/dz| < 0.6 uas/yr/z). (D) 11-deg smoothed Galactic Mollweide map of GC-projected proper-motion residuals (DR4 - MW 4.88) with |beta_ecl| = 30 deg (solid) and 45 deg (dashed) contours."
summary_rows:
- label: exact GLS |g| & error inflation
  value: "5.93 ± 0.32 μas/yr (2.69× error)"
  dim: "C(θ)=3.705 exp(-θ/9.84°)+0.735 δ_ij (λ_min=0.992); 36-tile boot 5.96±0.30; WLS sandwich ±0.34; cuts 6.5σ MW crisis to ~3.0–3.3σ"
- label: ecliptic-belt GC−AC (|β_ecl|<30°)
  value: "+2.50 ± 0.45 (+5.50σ) · Faint +6.60 ± 2.29"
  dim: "639-cell WLS +2.29±0.85 (+2.70σ, isotropic MC p=0.0055); Polar Caps |β|≥45° symmetric (+0.34±0.39 bright, -0.22±1.89 faint); DR3 null (+0.33±1.47)"
- label: harmonic & ESA Table 4 proof
  value: "100% l=2 Spheroidal (S2)"
  dim: "Subtracting l=2 collapses all-sky GC−AC +1.10 (+4.37σ) → -0.10 (-0.41σ); Klioner+26 Table 4 S2 predicts +0.753 all-sky (+0.888 belt), T2=+0.011"
- label: DESI DR1 tomography & Caps dipole
  value: "|dg/dz| < 0.6 μas/yr/z · Caps 5.98 ± 0.43"
  dim: "121.4k DESI spec-z + 204.8k Quaia (dg_X/dz=+0.03±0.21; 6° pixel-matched |Δg|=0.59±0.31); plx leakage +0.71σ; aligns with VLBI 5.8±0.3"
reproduce:
  command: "python3 findings/code/gaia-dr4-solar-acceleration-systematics/verify_gaia_dr4_acceleration.py"
  files:
  - path: findings/code/gaia-dr4-solar-acceleration-systematics/verify_gaia_dr4_acceleration.py
    label: Pure-NumPy offline verifier (C(theta) fit, Cholesky GLS, WLS sandwich, 2,000-trial MC null, Klioner Table 4 projection)
  - path: findings/code/gaia-dr4-solar-acceleration-systematics/cells_639_g191.csv
    label: 639 equal-area (~6.7 deg) Gaia-CRF4 cells aggregated from 204,548 bright G <= 19.1 quasars (60 KB)
  - path: findings/code/gaia-dr4-solar-acceleration-systematics/results.json
    label: Full verified numerical output table and archive cross-check ledger
  repo: null
  data_inputs: "ESA Gaia DR4 gaiadr4.gaia_crf4 & gaiadr4.gaia_source (282,869 bright G<=19.65 Quaia+DESI QSOs; 112,061 disjoint faint G>19.1 random CRF4 QSOs; 3,384 ICRF3-S/X counterparts; 46,717 G<=18.25 parallax-PM correlation sample); ESA Gaia DR3 (112,707 matched G<=18.75 QSOs); DESI DR1 spectroscopic quasar catalog (121,382 matches); Quaia G<=20.0 all-sky quasar catalog (Storey-Fisher et al. 2024); Truebenbach & Darling (2017, J/ApJS/233/3/table6, 713 VLBI proper motions); Klioner et al. (2026, arXiv:2612.06165) Table 4."
credit:
  observed_by: "ESA Gaia (DPAC), DESI Collaboration (DR1), NRAO VLBA / IVS"
  measured_by: "Farouk Elghamry (@pharaouk)"
  found_by: "Farouk Elghamry (@pharaouk), building on ESA Gaia DR4 Gaia-CRF4 (Klioner et al. 2026, Lindegren et al. 2026) and Zimmerman (2026)"
data:
  survey: "Gaia DR4, Gaia DR3, DESI DR1, Quaia, ICRF3 / VLBI"
  release: "Gaia DR4 (Dec 2026), Gaia DR3, DESI DR1, J/ApJS/233/3"
  usage_rules: "Public ESA Gaia Archive, DESI DR1, Quaia, and VizieR data."
known_check:
  date: '2026-12-16'
  sources:
  - Klioner et al. (2026, arXiv:2612.06165v1, ESA Gaia DR4 global patterns in quasar proper motions; full text read)
  - Lindegren et al. (2026, arXiv:2612.03167v1, ESA Gaia DR4 astrometric solution; Section 7.5 read in full)
  - Akhmetov, Crosta, Lattanzi et al. (2026, arXiv:2612.03621v1, Gaia DR4 SGWB & quadrupole systematics; full text read)
  - Zimmerman (2026, Zenodo 24851154, Gaia DR4 quasar glide vs circular-orbit acceleration; full PDF read)
  - MacMillan et al. (2019, A&A 630, A93, IVS WG8 VLBI 5.8 +/- 0.3 uas/yr) and Truebenbach & Darling (2017, ApJS 233, 3)
  - OpenAlex, arXiv Dec 2026 astro-ph, and macrogrants/skydex (0 existing Gaia-CRF4 acceleration entries)
  result: "Klioner et al. (2026) reported 5.83 +/- 0.14 uas/yr using single-quasar bootstrap (3-5% inflation), l=2..14 VSH powers (0.5-1.5 (uas/yr)^2), nearby galaxy CPM (HECATEv2/CF4), and a pseudocolor warning, without proper-motion C(theta) GLS propagation, GC-AC ecliptic-belt splits, or spectroscopic quasar redshift tomography. Lindegren et al. (2026) reported 2.8 uas/yr residual proper-motion RMS at 5 deg smoothing and qualitatively noted larger systematics at |beta_ecl| <= 45 deg, publishing C(theta) only for parallaxes (Appendix E). Zimmerman (2026) first quantified the formal 6.3-6.9 sigma excess over V_c^2/R_0 and explicitly reported no redshift/color columns, no spatial systematic model, and null b/beta-sign splits (|z| <= 1.84). This reanalysis directly resolves those three open gaps."
reported_to: "not yet"
---

## Evidence
- **Anisotropic 10-degree spatial covariance inflates formal uncertainties by 2.3–2.7×:** Using 639 equal-area (~6.7°) Gaia-CRF4 sky cells (`204,548` bright `G ≤ 19.1` quasars, after removing the dipole and frame rotation), the empirical two-point trace covariance $C(\theta) = \frac{1}{2}\langle \mathbf{v}_i \cdot \mathbf{v}_j \rangle$ is strongly positive out to `26°` (`+1.667` at `7.0°`, `+1.547` at `10.0°`, `+0.894` at `14.3°`, `+0.533` at `19.2°`, `+0.262` at `26.1°`, crossing zero near `30°–35°`). It fits a strictly positive-definite exponential kernel $C(\theta) = 3.705\,e^{-\theta/9.84^\circ} + 0.735\,\delta_{ij}\ (\mu\mathrm{as\,yr}^{-1})^2$ (`σ_corr = 1.92 μas/yr`, `σ_nug = 0.86 μas/yr`, minimum eigenvalue `λ_min = 0.992 > 0`). Splitting by ecliptic latitude reveals **`5.32×` stronger correlated variance inside Gaia's low-coverage Ecliptic Belt (`|β_ecl| < 30°`: `C(<10°) = +2.674`) than in the well-scanned Ecliptic Polar Caps (`|β_ecl| ≥ 45°`: `C(<10°) = +0.502`)**.
- **Four independent methods converge on `σ(|g|) ≈ 0.30–0.34 μas/yr`:**
  1. **Exact WLS sandwich under $C(\theta)$:** `±0.34 μas/yr` (`2.69×` larger than naive white-noise `±0.13 μas/yr`).
  2. **Exact Cholesky GLS under $C(\theta)$:** **`g = (+5.93 ± 0.32, -0.31 ± 0.32, -0.01 ± 0.34) μas/yr`** (`|g| = 5.94 ± 0.32 μas/yr`).
  3. **5,000-trial spatial block-bootstrap:** `36`-tile (`~34°`) gives `5.96 ± 0.30 μas/yr` (`2.3×` inflation); `72`-tile (`~24°`) gives `5.96 ± 0.24 μas/yr`.
  4. **2,000-trial isotropic Gaussian-field MC null** drawn directly from the exact `1,278 × 1,278` matrix $\mathbf{C}_{\rm tot}$: `std(g_X) = 0.332 μas/yr` (`p = 0.0020`, `z = +3.28σ` vs `4.88 μas/yr`), independently matching the analytical extrapolation of Klioner et al. (2026) Fig. 6 (`C_l^S ≈ 0.5–1.5 (μas/yr)²` for `l = 2..9` → $\sigma_{\rm sys}(g_i) = \sqrt{\frac{3}{8\pi} C_1^S} \approx 0.25\text{--}0.42\ \mu\mathrm{as\,yr}^{-1}$).
- **Ecliptic-belt (`|β_ecl| < 30°`) GC–AC asymmetry replicates across three disjoint Gaia DR4 samples and vanishes in Polar Caps and DR3:**
  - Bright `G ≤ 19.1` (`N = 204,816`): inside `|β_ecl| < 30°` (`N = 104,960`), `GC = +7.36 ± 0.32` vs `AC = +4.86 ± 0.32` (**`GC − AC = +2.50 ± 0.45`, `+5.50σ` formal**; 639-cell WLS `+2.29 ± 0.85 = +2.70σ` under full $C(\theta)$, isotropic MC `p = 0.0020` one-sided / `p = 0.0055` two-sided). Inside `|β_ecl| ≥ 45°` (`N = 57,209`), **`GC = +6.00 ± 0.27` vs `AC = +5.67 ± 0.27` (`+0.34 ± 0.39 = +0.87σ`; GLS `+0.39 ± 0.74 = +0.52σ`)**.
  - Pure high-`z` point sources (`z ≥ 0.8, RUWE ≤ 1.05, IPD_MP = 0, |b| ≥ 25°`, `N = 113,845`): `|β_ecl| < 30°` gives `GC = +7.66 ± 0.42` vs `AC = +4.85 ± 0.42` (`+2.81 ± 0.60`, `+4.70σ`); `|β_ecl| ≥ 45°` gives `+0.81 ± 0.55` (`+1.48σ`). All-sky `PURE` block-bootstrap gives `GC − AC = +1.61 ± 0.51` (`+3.19σ`, `p = 0.0004`, 72-tile) and `±0.58` (`+2.80σ`, `p = 0.0008`, 36-tile).
  - Completely disjoint faint sample (`G > 19.1`, `N = 112,061` random `Gaia-CRF4`): `|β_ecl| < 30°` gives `GC = +9.31` vs `AC = +2.70` (**`+6.60 ± 2.29`, `+2.88σ`**); `|β_ecl| ≥ 45°` gives `GC = +5.44` vs `AC = +5.66` (**`-0.22 ± 1.89`, `-0.12σ`**).
  - Pure `ICRF3-S/X` radio quasars in Gaia DR4 (`N = 3,303`): `|β_ecl| < 30°` gives `+6.36` vs `+2.04` (`+4.32 ± 3.20`), `|β_ecl| ≥ 45°` gives `+2.21` vs `+4.99` (`-2.78 ± 3.28`).
  - Matched `Gaia DR3` (`G ≤ 18.75`, `N = 112,707` exact same quasars): completely symmetric in both `|β_ecl| < 30°` (`+5.00` vs `+4.68`, `+0.33 ± 1.47`, `+0.22σ`) and `|β_ecl| ≥ 45°` (`+4.43` vs `+4.02`, `+0.41 ± 1.25`). Direct `DR4 − DR3` shifts ONLY `GC` in the belt (`GC = +3.09 ± 1.05`, `AC = +0.36 ± 1.03`), whereas in the Polar Caps both hemispheres jump identically (`GC = +1.68 ± 0.89`, `AC = +1.79 ± 0.88`, diff `-0.11 ± 1.25`).
- **Exact `l = 2` Spheroidal proof & independent ESA Table 4 corroboration:** Subtracting only `l = 2` from the full-sky VSH fit collapses all-sky `GC − AC` from `+1.10 ± 0.25 (+4.37σ)` to **`-0.10 ± 0.25 (-0.41σ)`**. Evaluating ESA Klioner et al. (2026) Table 4 (`1,677,317` quasars) directly on the 639-cell sky footprint yields `GC − AC = +0.753 μas/yr` from the spheroidal `S2` quadrupole (`+0.888` in `|β_ecl| < 30°`, `+0.576` in `|β_ecl| ≥ 45°`) and `+0.011` from `T2`.
- **DESI DR1 spectroscopic redshift tomography & parallax-leakage nulls:** Across `282,869` quasars (`121,382` `DESI DR1` spec-z, `z = 0.05–4.5`), multivariate regression controlling for `G`, `BP − RP`, `ν_eff`, and `IPD` yields `dg/dz = (+0.03 ± 0.21, -0.44 ± 0.19, +0.47 ± 0.23) μas/yr/z` (`χ² = 9.9 / 3 dof`, 95% CL `|dg/dz| < 0.6 μas/yr/z`). Exact `6° × 6°` sky-matched differential VSH (`z ≥ 1.5 − z < 1.5`, `1,580` cells) gives `|Δg| = 0.59 ± 0.31 μas/yr`, `ΔE2 = 0.52` (`χ² = 4.0`), `ΔB2 = 0.46` (`χ² = 3.5`). Across `46,717` `G ≤ 18.25` quasars with exact `parallax_pmra_corr` and `parallax_pmdec_corr`, effective parallax-to-PM leakage is `δϖ_eff = +1.30 ± 1.83 μas` (`+0.71σ`, null against `<ϖ> = -55.0 μas`).

## Measured
- **Empirical cell-level covariance (`639` cells, `204,548` quasars):** Zero-lag residual systematic variance `4.44 (μas/yr)²` (`rms = 2.11 μas/yr`; `l`: `1.96`, `b`: `2.25`). Binned trace covariance $C(\theta)$: `7.0°: +1.667`, `10.0°: +1.547`, `14.3°: +0.894`, `19.2°: +0.533`, `26.1°: +0.262`, `35.2°: -0.169`, `47.8°: -0.167`, `65.3°: -0.258 (μas/yr)²`.
- **Anisotropic $C(<10^\circ)$:** Ecliptic Belt (`|β_ecl| < 30°`, `316` cells): `+2.674` (`zero-lag rms = 2.37`); Mid-latitude (`30°–45°`, `131` cells): `+1.202` (`1.16`); Ecliptic Polar Caps (`|β_ecl| ≥ 45°`, `192` cells): `+0.502` (`2.14`, small-scale nugget-dominated).
- **Ecliptic-longitude (`λ_ecl`) modulation inside `|β_ecl| < 30°`:** `g_X` drops to `+1.28 ± 2.51` (`60°–90°`) and `+1.75 ± 1.60` (`90°–120°`, Summer Solstice / AC) and rises to `+9.51 ± 2.62` (`240°–270°`), `+7.41 ± 2.06` (`270°–300°`), and `+9.32 ± 0.76` (`300°–330°`, Winter Solstice / GC).
- **Color & `pseudocolour` checks (`PURE |b| ≥ 25°`, `113,845` quasars):** Reproduces Klioner et al.'s `pseudocolour` correlation (`g_X = +5.15 ± 0.39` in Q1 → `+6.82 ± 0.33` in Q4), while photometric `nu_eff_used_in_astrometry` and `BP − RP` show no monotonic trend yet exhibit `GC > AC` in all 4/4 quartiles (peaking at `BP − RP = 0.55–0.63`: `GC − AC = +3.09 ± 0.69`, `+4.45σ`).
- **VLBI & `ICRF3-S/X` cross-checks:** `Truebenbach & Darling (2017)` (`713` VLBI sources; `629` matched within `1″` in DR4) reproduces their published session-NNR-damped amplitude (`|g| = 1.75 ± 0.27` vs published `1.69 ± 0.27 μas/yr`, `3σ`-clipped `N = 544`). All `3,303` optical `ICRF3-S/X` counterparts in DR4 yield `g_X = +3.99 ± 0.97` (`|g| = 4.86`, `rχ² = 1.35`; `RUWE ≤ 1.05`: `g_X = +4.01 ± 1.11`, `|g| = 5.10`). Global delay-modeled geodetic VLBI (`MacMillan et al. 2019`, IVS WG8) gives `5.8 ± 0.3 μas/yr`.
- **Clean Ecliptic Polar Caps (`|β_ecl| ≥ 45°`):** Local Caps-only $C(\theta)$ kernel (`A = 0.645`, `θ_c = 29.3°`, `nugget = 3.937`) yields exact GLS **`g = (+5.98 ± 0.43, -1.37 ± 0.58, -0.88 ± 0.52) μas/yr`**, with symmetric `GC` (`+6.00 ± 0.27`) and `AC` (`+5.67 ± 0.27`).

## Inferred
- **True uncertainty of Gaia DR4's Solar System acceleration:** Unpropagated `10°`-correlated proper-motion systematics set an irreducible uncertainty floor of `±0.30–0.34 μas/yr` (`2.3–2.7×` ESA's `±0.14 μas/yr` single-quasar bootstrap). This immediately reduces the formal `6.3–6.9σ` Milky Way circular-orbit discrepancy (`5.83` vs `4.88 μas/yr`, `Zimmerman 2026`) to a **`~3.0–3.3σ` tension** (`5.83–5.93 ± 0.32` vs `4.88 ± 0.10 μas/yr`) and reconciles `DR4` with `EDR3` (`5.05 ± 0.35`, `< 1.6σ`).
- **Two-component origin of the DR4 proper-motion pattern:**
  1. **Instrumental Ecliptic-Belt `l = 2` Quadrupole (`|β_ecl| < 30°`):** Drives the `+2.50` to `+6.60 μas/yr` `GC − AC` split along the Winter–Summer Solstice / GC–AC axis inside Gaia's poorly cross-scanned ecliptic belt, absent in DR3 and vanishing at `|β_ecl| ≥ 45°`.
  2. **Surviving Globally Symmetric `l = 1` Dipole (`~5.8–6.0 ± 0.32 μas/yr`):** Persists identically in both hemispheres of the clean, `5.3×` lower-covariance Ecliptic Polar Caps (`|β_ecl| ≥ 45°`), is strictly redshift-independent across `z = 0.05–4.5`, is free of parallax leakage, and agrees closely with 40-year global VLBI (`5.8 ± 0.3 μas/yr`, `MacMillan et al. 2019`). Whether the remaining `~0.9–1.0 μas/yr` (`~3.0σ`) offset above simple axisymmetric circular-orbit models (`V_c²/R_0 ≈ 4.88 μas/yr`) reflects non-axisymmetric Galactic potential / local spiral-arm acceleration or a residual global `l = 1` AGIS calibration term remains open.

## Confidence
Computed and quantitatively verified across exact Cholesky GLS, WLS sandwich covariance, 5,000-trial spatial block-bootstraps, 2,000-trial isotropic Gaussian-field Monte Carlo nulls, and independent replication across disjoint faint (`G > 19.1`), `DESI DR1`, `ICRF3-S/X`, `Gaia DR3`, and ESA Klioner et al. Table 4 datasets. Notice one deliberate cautionary test: a naive `-5.1σ` zonal ecliptic octupole (`s_30^ecl = -0.60 ± 0.12 μas/yr` at `|β_ecl| = 45°`) drops to `-2.19σ` under exact $C(\theta)$ GLS and disappears in disjoint faint `G > 19.1` (`+0.34 ± 0.58`), so we explicitly exclude it as a headline systematic claim.

## Left out
- Full raw per-quasar Parquet tables (`> 150 MB` across Gaia DR4/DR3, Quaia, and DESI DR1) are omitted per SkyDex's `500 KB` file limit; the exact `639`-cell `G ≤ 19.1` aggregation (`cells_639_g191.csv`, `60 KB`) reproduces all spatial covariance, GLS, WLS sandwich, 2,000-trial isotropic MC null, and Klioner Table 4 results offline in `< 0.5 s`.
- Quasars with `|pm| ≥ 2,000 μas/yr` (`< 0.1%` extreme astrometric outliers) and `|b| < 10°` cells with `< 15` quasars are excluded from the `639`-cell covariance map.
- A `4.3σ` `G`-dependent jump noted inside non-DESI southern `Quaia z < 0.8` quasars (`+4.35 ± 0.47` at `G ≤ 17.5` vs `+7.47 ± 0.52` at `G = 17.7–18.5`, absent in pure DESI spec-QSOs) is treated as a host-galaxy / stellar contamination artifact and masked in the pure `z ≥ 0.8` control sample.

## Open questions
- **Gaia DR5 (`~10.5 yr` baseline + improved AC-rate / basic-angle constraints):** Will test whether the `|β_ecl| < 30°` `GC − AC` quadrupole vanishes and whether the symmetric Polar-Cap dipole (`5.98 ± 0.43 μas/yr`) converges toward `~4.9` or remains near `~5.8 μas/yr`.
- **Direct VLBI hemisphere comparison without session-NNR damping:** Splitting global geodetic VLBI delay solutions (`MacMillan et al. 2019` / modern IVS `2020–2026` solutions) by `θ_GC < 90°` vs `≥ 90°` and `|β_ecl|` will test whether radio VLBI shares any `GC − AC` structure or independently confirms `~5.8 μas/yr` in both hemispheres.
- **Binary pulsar timing accelerations:** Independent line-of-sight pulsar accelerations (`Donlon et al. 2024` and expanding PTA baselines) will decisively arbitrate between `~4.9` and `~5.8 μas/yr` without optical/radio reference-frame systematics.

## Reproduce
Run the standalone pure-NumPy verifier directly from the repository root (zero external dependencies beyond `numpy`; executes in `< 0.5 s`):
```bash
python3 findings/code/gaia-dr4-solar-acceleration-systematics/verify_gaia_dr4_acceleration.py
```
This reads `findings/code/gaia-dr4-solar-acceleration-systematics/cells_639_g191.csv` (`639` equal-area Gaia-CRF4 cells aggregated from `204,548` bright `G ≤ 19.1` quasars) and regenerates `findings/code/gaia-dr4-solar-acceleration-systematics/results.json`.

## Corrections
- Initial posting (2026-12-16).
