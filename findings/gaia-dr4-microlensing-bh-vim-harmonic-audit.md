---
id: gaia-dr4-microlensing-bh-vim-harmonic-audit
name: "Static VIM-Blend & Scan-Angle Harmonic Audit of the 28 Gaia DR4 Microlensing Dark-Remnant Candidates (arXiv:2612.06217)"
short_description: "Open-code Static VIM & 3ψ/5ψ audit of arXiv:2612.06217 validates Izanamisia, refutes Anubysia f_s=1 & Velysia BH"
subtitle: "9 deep targets (8 Gold/Silver/Bronze + Donnisia) + 28-target ledger · AGIS & clean K26 Sec. 2.1 · Locked π_E || μ_rel · H₀=PureGR bootstrap"
claim: "Open-code, self-contained verification audit of Kaczmarek et al. (2026, arXiv:2612.06217v1; 8/8 = 100% of Gold, Silver, and Bronze candidates plus harmonic showcase Donnisia in full coupled photometry+astrometry, alongside a 27/28 preliminary screening ledger with 1/28 non-BH Thanatysia [0.46 M_sun] returning ESA DataLink HTTP 500) testing the exact 2-parameter linear Static Unresolved Blend (Variability-Induced Mover, VIM) kernel alongside 3psi+5psi and 2-7psi scan-angle harmonics, physically locked vec(pi_E) || vec(mu_rel) GR, Kaczmarek Eq. 7-8 Coupled Luminous-Lens, and exact 5,000-trial H_0 = Pure Dark GR parametric bootstraps under both AGIS-used and per-CCD 5-sigma cleaned Kaczmarek Section 2.1 (K26_SEC2) cuts (zero intra_rchi2 > 5 corrupt CCDs, unified Astropy ephemeris to <= 1e-6 AU, OOT >5-sigma phot outliers clipped, astrometry-only rchi2_joint scaling, exact 2-dof chi2_2 z_2dof sigma). Building on Varun Mathur's prior Gaia DR4 brightness-tracking validation of Izanamisia and brief non-confirmation note on Anubysia (2026, doi:10.5281/zenodo.25104126; skydex.org/izanamisia-probable-isolated-black-hole-gaia-dr4), this audit provides the first standalone offline pure-NumPy code+data bundle dissecting per-target VIM vs Luminous-Lens Eq. 7-8, free-f_s degeneracy, and scan-angle systematics: (1) Gold positive control Izanamisia (5.44 M_sun) passes identically under AGIS and clean K26_SEC2 (5p+3,5psi GR-VIM = +74.66 AGIS / +75.34 K26_SEC2; locked +74.00 / +74.70; GR|VIM = +78.25 [z_2dof = 8.57 sigma] / +79.20 [8.63 sigma]; theta_E_joint = 5.60 +/- 0.68 / 5.56 +/- 0.67 mas; LODO min +48.32 / +48.97; 0/5,000 H_0 = PureStaticVIM bootstrap; Daily 2-7psi +62.46). (2) Silver candidate Anubysia (GaiaDR4-ULENS-0521, claimed 8.5 M_sun BH under fs = 1) is strongly VIM-dominated along PA_VIM = 305.8 +/- 6.0 deg: Pure Static VIM beats Pure Dark GR by dchi2 = +47.63 (5p) / +39.74 (5p+3,5psi; locked -40.09) on AGIS and +42.09 (locked -42.40) on clean K26_SEC2 (rchi2 = 1.01), beats Coupled Luminous-Lens (Eq. 7+8, non-negative fs in [0.02, 1]) by +29.98 (5p) / +22.91 (5p+3,5psi) AGIS and +25.35 K26_SEC2, survives every LODO drop (min +23.76 AGIS / +26.68 K26_SEC2), Daily 3,5psi (-36.29) and 2-7psi (-23.44), and yields 0/5,000 exceedances under H_0 = Pure Dark GR on both AGIS and K26_SEC2 (p < 2e-4), accompanied by marginal peak reddening d(BP-RP) = +0.075 +/- 0.035 mag (+2.11 sigma; DR3 IPD phase 124.7 deg vs PA_VIM mod 180 = 125.8 deg, while higher-SNR DR4 IPD phase 102.2 deg lies 23.6 deg away). Crucially, this invalidates K26's unblended fs = 1 / 100% dark assumption and makes theta_E degenerate with unknown blend fraction f_s under the physically consistent diluted GR kernel (theta_E_joint = 1.20 +/- 0.40 mas at fs = 1.00, 1.44 +/- 0.48 at fs = 0.80 [rho = 23.8 mas], 2.57 +/- 0.87 at fs = 0.40 [7.9 mas], and 3.83 +/- 1.32 mas at fs = 0.25 [6.4 mas], with VIM beating GR by 41.5-53.1 across all fs and residual GR|VIM staying marginal at z_2dof = 2.48-2.62 sigma) — so Anubysia cannot be confirmed as an 8.5 M_sun BH without high-resolution AO/interferometry to measure f_s. (3) Silver candidate Velysia (GaiaDR4-ULENS-0323 / OGLE-2018-BLG-0417, claimed 12.6 M_sun BH, D_L = 19 kpc, v_L = 900 km/s) fails as an astrometric BH detection (GR|VIM = +1.40 [z_2dof = 0.68 sigma, theta_E_joint = 0.59 +/- 0.52 mas] AGIS / +1.68 [z_2dof = 0.79 sigma, 0.47 +/- 0.37 mas] K26_SEC2), driven by crowded Bulge sampling (24 transits in one 3-day sweep containing a -10.5 sigma mp = 0, bl = 0 window-intrusion spike at t = 2865.86 and sparse post-peak epochs), strong baseline ellipsoidal variability of OGLE-BLG-ELL-010538 (OOT Gaia G ptp = 0.100 mag, rchi2 = 19.0 vs constant), and unconstrained PA_VIM = 245.2 +/- 51.8 deg (VIM vs H_0 = PureGR p = 0.060 AGIS / 0.0046 K26_SEC2). (4) Remaining targets: Silver Acherysia (13.1 M_sun) is VIM-clean (VIM|GR <= +0.34) but sub-3 sigma marginal (z_2dof = 2.25 sigma AGIS / 2.43 sigma K26_SEC2); Bronze Arawnisia (4.3 M_sun, already noted as blended by K26) retains real GR (z_2dof = 4.48 / 4.46 sigma); Bronze Asphodelysia (2.59 M_sun, s35 = 8.21, ipd_ha = 0.40) retains 3.72 sigma AGIS / 3.29 sigma clean K26_SEC2 under 3,5psi but softens to z_2dof = 1.99 sigma under ALL-8 (2-5psi); Bronze Nyxia (z_2dof = 1.59 / 1.58 sigma; locked GR-VIM = -0.19 / -0.41) and Erebysia (0.90 / 0.38 sigma) are non-detections (consistent with K26's own Bronze contamination warnings); and high-s35 Donnisia (s35 = 10.09, K26 |pi_E| = 0.550) drops from dx_GR = +52.55 (5p) to +11.29 (5p+3,5psi; coupled GR|VIM z_2dof = 1.36 sigma)."
claim_type: reanalysis
kind: astrometric-microlensing-systematics
moving: false
discoverer: '@pharaouk'
discovered_date: '2026-12-19'
viewer: figure
uat:
- Gravitational microlensing
- Astrometric microlensing effect
- Stellar mass black holes
- Astrometry
identifiers:
- arXiv:2612.06217
- GaiaDR4-ULENS-0521
- GaiaDR4-ULENS-0323
- GaiaDR4-ULENS-0648
- Gaia DR4 5254312773454650880
- Gaia DR4 4055680099471023616
- Gaia DR4 5968055622725412736
- Gaia DR4 4258874624245218304
images:
  figure: findings/assets/gaia-dr4-microlensing-bh-vim-harmonic-audit/figure.webp
  figure_caption: "Four-panel Static VIM-blend and 3psi+5psi scan-angle harmonic audit of Kaczmarek et al. (2026, arXiv:2612.06217) using coupled photometry + raw Gaia DR4 EPOCH_ASTROMETRY under AGIS and per-CCD 5-sigma cleaned K26 Sec. 2.1 cuts. (A) Gold positive control Izanamisia (5.44 M_sun): textbook antisymmetric GR S-curve; Pure GR beats Static VIM by +74.7 AGIS / +75.3 K26_SEC2 (0/5,000 H_0 = PureStaticVIM bootstrap, z_2dof = 8.57 / 8.63 sigma). (B) Silver candidate Anubysia (claimed 8.5 M_sun under fs = 1): monotonic symmetric excursion along PA_VIM = 305.8 +/- 6.0 deg; Static VIM beats Dark GR by +39.7 AGIS / +42.1 K26_SEC2 (0/5,000 H_0 = PureDarkGR bootstrap) and beats Coupled Luminous-Lens Eq. 7-8 by +22.9 / +25.4, invalidating fs = 1 and leaving diluted theta_E degenerate with unknown f_s (1.20-3.83 mas, z_2dof = 2.5-2.6 sigma). (C) Silver candidate Velysia (claimed 12.6 M_sun; K26 Sec. 2.1, dropping the -10.5 sigma mp = 0, bl = 0 window-intrusion spike at t = 2865.86): crowded 24-transit sweep plus ellipsoidal variability (OOT rchi2 = 19.0) leaves GR|VIM = +1.7 (z_2dof = 0.79 sigma; AGIS 0.68 sigma) with unconstrained PA_VIM = 245 +/- 52 deg. (D) Published GR-only theta_E vs Joint GR+VIM (5p+3,5psi) theta_E +/- 1 sigma (bars: AGIS at fs = 1; black diamonds: clean K26 Sec. 2.1; labels show exact 2-dof z_2dof sigma) across all 8 Gold/Silver/Bronze candidates plus Donnisia (s35 = 10.09)."
summary_rows:
- label: Gold control (Izanamisia)
  value: "GR − VIM = +74.7 AGIS / +75.3 K26 (8.6σ)"
  dim: "Locked +74.0/+74.7; LODO min +48.3/+49.0; 0/5,000 H₀=VIM boot; Daily 2–7ψ +62.5 (confirms K26 & Mathur 2026)"
- label: Silver Anubysia (8.5 M☉ claim)
  value: "VIM beats GR +39.7 AGIS / +42.1 K26 (0/5k)"
  dim: "Beats Eq.7–8 LumLens +22.9/+25.4; breaks f_s=1; diluted θE degenerate w/ f_s (1.20–3.83 mas, z₂=2.5–2.6σ); BP-RP +2.1σ"
- label: Silver Velysia (12.6 M☉ claim)
  value: "GR|VIM = 0.68σ AGIS / 0.79σ K26 (non-det)"
  dim: "24-transit sweep w/ -10.5σ mp=0 spike (t=2865.86); OOT ELL phot rχ²=19.0; PA_VIM unconstrained (245°±52°)"
- label: Other Silver / Bronze / Donnisia
  value: "Arawnisia 4.5σ · Asphodelysia 3.3–3.7σ"
  dim: "Acherysia VIM-clean 2.3–2.4σ; Nyxia 1.6σ; Erebysia 0.4–0.9σ; Donnisia (s35=10.1, πE=0.55) 5p +52.6 → 3,5ψ +11.3"
reproduce:
  command: "python3 -I findings/code/gaia-dr4-microlensing-bh-vim-harmonic-audit/verify_gaia_dr4_bh_vim_audit.py"
  files:
  - path: findings/code/gaia-dr4-microlensing-bh-vim-harmonic-audit/verify_gaia_dr4_bh_vim_audit.py
    label: Pure-NumPy v2.0 offline verifier (locked pi_E || mu_rel GR, Eq. 7-8 LumLens vs non-negative Static VIM, diluted free-f_s Anubysia scan, H_0 = PureDarkGR 5,000-trial bootstrap, exact 2-dof chi2_2, Donnisia coupled + pi_E=0.55 scan, Anubysia BP-RP & DR3-subset PM compression, Velysia OOT ELL variability)
  - path: findings/code/gaia-dr4-microlensing-bh-vim-harmonic-audit/gaia_dr4_bh_vim_audit_bundle.json
    label: Self-contained raw data bundle (184 KB; AGIS & per-CCD 5-sigma cleaned K26_SEC2 epoch astrometry, Gaia DR4 EpochPhotometry for all 9 deep targets including Donnisia, unified Astropy s_N/s_E to <= 1e-6 AU, plus 28-target preliminary screening ledger)
  - path: findings/code/gaia-dr4-microlensing-bh-vim-harmonic-audit/results.json
    label: Full verified numerical output table (v2.0)
  repo: null
  data_inputs: "ESA Gaia DR4 DataLink EPOCH_ASTROMETRY (raw AF CCD centroids, scan_pos_angle, parallax_factor_al, AGIS and K26 Sec. 2.1 CCD/transit flags); ESA Gaia DR4 CDN77 VOParquet EpochPhotometry (G, BP, RP); ESA Gaia DR4 TAP (gaiadr4.gaia_source, gaiadr4.vari_microlensing, gaiadr4.spurious_signal) and Gaia DR3 TAP (gaiadr3.gaia_source); Astropy/JPL Earth-Sun ephemeris for unified Gould (2004) s_N, s_E. OGLE-IV EWS light curves are not refitted here per OGLE data policy."
credit:
  observed_by: "ESA Gaia (DPAC)"
  measured_by: "Farouk Elghamry (@pharaouk)"
  found_by: "Farouk Elghamry (@pharaouk)"
data:
  survey: "Gaia DR4, Gaia DR3"
  release: "Gaia DR4 (Dec 2026), Gaia DR3 (2022)"
  usage_rules: "Public ESA Gaia DR4 DataLink, CDN77 VOParquet, and TAP archives."
known_check:
  date: '2026-12-19'
  sources:
  - Kaczmarek et al. (2026, arXiv:2612.06217v1, "Microlensing black holes from Gaia Data Release 4" — 28 dark-remnant candidates, Table 13; explicitly flags Bronze contamination and Velysia's OGLE-BLG-ELL-010538 baseline variability)
  - Wyrzykowski et al. (2026, arXiv:2612.04044, Gaia DR4 microlensing catalog)
  - Mathur (2026, doi:10.5281/zenodo.25104126; SkyDex izanamisia-probable-isolated-black-hole-gaia-dr4 — prior brightness-tracking centroid gate across all 1,359 DR4 events validating Izanamisia and noting Anubysia was not confirmed at their light-curve geometry)
  - Andrews (2026, SkyDex gaia-dr4-4511290951726598656), James (2026, doi:10.5281/zenodo.24812458), Kadlec (2026, doi:10.5281/zenodo.24964774)
  result: "Mathur (2026, doi:10.5281/zenodo.25104126) previously applied a brightness-tracking centroid gate across all 1,359 DR4 events, validating Izanamisia and briefly noting Anubysia was not confirmed. This entry adds the first standalone, reproducible open-code verification bundle testing Static VIM vs both Dark GR (locked pi_E || mu_rel) and Coupled Luminous-Lens (K26 Eq. 7-8) under both AGIS and per-CCD-cleaned K26 Sec. 2.1 cuts, quantifying Anubysia's H_0 = PureDarkGR bootstrap rejection (0/5,000) and diluted free-f_s degeneracy (1.20-3.83 mas), diagnosing Velysia's 24-transit t = 2865.86 window-intrusion spike and ellipsoidal OOT variability, and documenting 3psi+5psi harmonic suppression in Donnisia."
reported_to: "not yet"
---

## Evidence

### 1. Method & Prior-Art Context
Kaczmarek et al. (2026, `arXiv:2612.06217v1`) analyzed 28 Gaia DR4 dark-remnant candidates (`1` Gold, `3` Silver, `4` Bronze, `20` others) using **Dark GR** (`Eq. 5`) and **Luminous-Lens** (`Eq. 8`) models, explicitly flagging Bronze-tier crowding/blending and `Velysia`'s ellipsoidal source (`OGLE-BLG-ELL-010538`) while omitting a Static Unresolved Blend (Variability-Induced Mover, VIM) model (Section 4.4 describes unrelated blends as high-dimensional) and `3ψ, 5ψ` scan-angle harmonics. Varun Mathur (`2026-12-11`, `doi:10.5281/zenodo.25104126`; `skydex.org/izanamisia-probable-isolated-black-hole-gaia-dr4`) subsequently applied a brightness-tracking centroid gate across all `1,359` Gaia DR4 microlensing events, confirming `Izanamisia` as the only event passing their black-hole rule and noting `Anubysia` was not confirmed at their light-curve geometry.

For a **static unresolved blend** at sky offset $\Delta\vec{\theta}_{\rm sep}$ from the lensed source, the photocenter displacement adds **only 2 linear parameters** $(1-f_s)\Delta\vec{\theta}_{\rm sep}$ — identical in dimensionality to $(\theta_E, \phi_\mu)$ — with exact symmetric kernel $f_{\rm VIM}(t) = \frac{f_s[A(t)-1]}{f_s A(t)+1-f_s}$. Our standalone pure-NumPy verifier (`v2.0`) audits all **8 Gold/Silver/Bronze** targets plus high-`s35` showcase **`Donnisia`** using coupled Gaia DR4 photometry (`> 5σ` OOT glitches clipped) + raw ESA `EPOCH_ASTROMETRY` under **both** `AGIS` and **per-CCD `5σ`-cleaned Kaczmarek Section 2.1 (`K26_SEC2`)** cuts (removing all `intra_rchi2 > 5` single-CCD glitches, unified Astropy ephemeris to `≤ 10⁻⁶ AU`), comparing Dark GR (both free-angle and physically locked $\vec{\pi}_E \parallel \vec{\mu}_{\rm rel}$), Coupled Luminous-Lens (`Eq. 7+8`, physical $f_s \in [0.02, 1]$), Static VIM, and Joint `GR+VIM`, with astrometry-only $\max(1, r\chi^2_{\rm joint})$ rescaling, exact 2-dof $\chi^2_2$ significance (`z_2dof`), `1σ` uncertainties on `PA_VIM`, and `5,000`-trial parametric bootstraps under **$H_0 = \text{Pure Dark GR}$**. *(A preliminary `paczynski0` screening ledger for all 28 Table 13 targets — `27/28` astrometrically screened, `1/28` non-BH `Thanatysia` `449125318559730176` returning ESA DataLink HTTP 500 — is also archived in the bundle for completeness.)*

---

### 2. Reproducible Verification Table — All 8 Gold (`⋆`), Silver (`†`), Bronze (`‡`) + `Donnisia`

*(Every number below is computed directly by `python3 -I verify_gaia_dr4_bh_vim_audit.py` and saved in `results.json`.)*

| Candidate (Tier) | K26 `M_L` / `θ_E` | `5p+3,5ψ` `GR−VIM` (`AGIS` / `K26`) | Locked `π_E‖μ` `GR−VIM` (`AGIS` / `K26`) | `Lum(Eq7–8)−VIM` (`AGIS` / `K26`) | Joint `GR\|VIM` (`AGIS` / `K26`) | Exact `z_2dof` (`AGIS` / `K26`) | Joint `θ_E ± 1σ` (`f_s=1`, `AGIS` / `K26`) | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **`Izanamisia⋆` (G)** | `5.44 M_☉` / `4.68` | **`+74.66` / `+75.34`** | **`+74.00` / `+74.70`** | `+74.66` / `+75.34` | **`+78.25` / `+79.20`** | **`8.57σ` / `8.63σ`** | **`5.60 ± 0.68` / `5.56 ± 0.67`** | **Validated positive control** (`0/5k H₀=VIM`; LODO `+48.3/+49.0`) |
| **`Anubysia†` (S)** | `8.50 M_☉` / `3.00` | **`−39.74` / `−42.09`** (`5p`: `−47.63`) | **`−40.09` / `−42.40`** | **`−22.91` / `−25.35`** (`5p`: `−29.98`) | `+9.42` / `+8.32` | `2.61σ` / `2.42σ` | `1.21 ± 0.40` / `1.12 ± 0.40` *(deg. w/ `f_s`)* | **VIM-dominated** (`0/5k H₀=GR`; breaks `f_s=1`; `θ_E` scales `~1/f_s`) |
| **`Velysia†` (S)** | `12.6 M_☉` / `1.57` | **`−2.95` / `−6.94`** (`5p`: `−6.82`) | `−2.95` / `−7.14` | `−2.66` / `−6.34` | **`+1.40` / `+1.68`** | **`0.68σ` / `0.79σ`** | **`0.59 ± 0.52` / `0.47 ± 0.37`** | **Non-detection (`< 1σ`)** (crowded sweep + `t=2865.86` spike + ELL) |
| **`Acherysia†` (S)** | `13.1 M_☉` / `1.62` | `+7.22` / `+8.06` | `+6.83` / `+7.67` | `+7.05` / `+7.88` | `+7.44` / `+8.41` | `2.25σ` / `2.43σ` | `2.25 ± 0.84` / `2.38 ± 0.84` | VIM-clean (`VIM\|GR ≤ +0.34`), sub-`3σ` marginal (needs DR5) |
| **`Arawnisia‡` (B)** | `4.30 M_☉` / `1.09` | **`+21.05` / `+20.74`** | `+20.14` / `+19.85` | `+19.78` / `+18.36` | **`+23.65` / `+23.38`** | **`4.48σ` / `4.46σ`** | **`1.01 ± 0.21` / `1.01 ± 0.21`** | Real GR survives VIM (K26 notes blended `f_s = 0.89`) |
| **`Asphodelysia‡` (B)** | `2.59 M_☉` / `3.23` | **`+16.09` / `+12.76`** | `+14.56` / `+11.48` | `+15.51` / `+12.75` | `+17.05` / `+13.78` | **`3.72σ` / `3.29σ`** | `3.07 ± 0.78` / `3.19 ± 0.95` | Survives `3,5ψ` (`s35=8.21`); softens to `z_2dof = 1.99σ` on `ALL-8` |
| **`Nyxia‡` (B)** | `4.90 M_☉` / `0.91` | `+2.55` / `+2.35` | **`−0.19` / `−0.41`** | `+2.05` / `+1.86` | `+4.38` / `+4.36` | **`1.59σ` / `1.58σ`** | `0.99 ± 0.51` / `0.93 ± 0.47` | **Non-detection (`1.6σ`)** (consistent with K26 Bronze flag) |
| **`Erebysia‡` (B)** | `1.86 M_☉` / `2.89` | `+1.25` / `−0.31` | `+0.64` / `−0.83` | `+0.71` / `−1.05` | **`+2.01` / `+0.70`** | **`0.90σ` / `0.38σ`** | `2.12 ± 1.97` / `0.72 ± 0.92` | **Non-detection (`< 1σ`)** (`ipd_ha=0.554`, `7` phot glitches clipped) |
| **`Donnisia` (O)** | `0.64 M_☉` / `2.88` | `s35=10.09`, `|π_E|=0.55` | `5p +52.55 → 3,5ψ +11.29` | — | `+3.48` (coupled) | `1.36σ` | `1.95 ± 1.15` (coupled) | Strong `3,5ψ` suppression (`5p as_GR 217` vs `3,5ψ 129`) |

---

### 3. Detailed Physical Dissection of the Two Silver Candidates

1. **`Anubysia` (`GaiaDR4-ULENS-0521` / `5254312773454650880`, claimed `8.5 M_☉` under `f_s = 1`):**
   - **Symmetric 1D VIM Trajectory (`PA_VIM = 305.8° ± 6.0°`):** After clipping the single `10σ` baseline photometric outlier (`t = 1954.18`), sign-aligned in-event `5p+3,5ψ` AL residuals show a monotonic symmetric bump peaking right across `t_0` (`dt/t_E = −0.57`: `+1.932 ± 0.256`; `−0.15` nearly perpendicular at `cos(ψ − PA) = 0.27`: `+0.670, +0.166`; `+0.18`: `+1.870, +1.496`; `+0.73`: `+1.262, +1.464 mas`), with no sign reversal.
   - **Beats Dark GR, Locked-Angle GR, and Coupled Luminous-Lens (`Eq. 7+8`):** Under `5p+3,5ψ`, Pure Static VIM reduces `χ²_as` from `220.3 → 83.5` (`rχ² = 1.01` on `K26_SEC2`), beating Dark GR by **`+39.74` (`AGIS`, locked `+40.09`) / `+42.09` (`K26_SEC2`, locked `+42.40`)** (`5p`: `+47.63`), beating Coupled Luminous-Lens (`Eq. 7+8`) by **`+22.91` / `+25.35`**, surviving every LODO drop (`min = +23.76 AGIS / +26.68 K26_SEC2`), Daily `3,5ψ` (`−36.29`), Daily `2–7ψ` (`−23.44`), and achieving **`0 / 5,000` exceedances under $H_0 = \text{Pure Dark GR}$ (`p < 2 × 10⁻⁴`, max `−2.97`)** on both `AGIS` and `K26_SEC2`.
   - **Diluted Free-$f_s$ Degeneracy & Honest Mass Verdict:** Evaluating the physically consistent **diluted GR kernel** $\frac{f_s A}{f_s A + 1 - f_s}\frac{\vec{u}}{u^2+2}$ jointly with Static VIM across $f_s \in [0.25, 1.00]$ shows VIM wins at every blend fraction (`GR − VIM = −41.46` at $f_s=1.00$ to `−53.13` at $f_s=0.25$), while **`θ_E_joint` scales monotonically as $\sim 1/f_s$** (`1.20 ± 0.40 mas` at $f_s=1.00$; `1.44 ± 0.48` at $f_s=0.80$, $\rho=23.8\text{ mas}$; `1.82 ± 0.61` at $f_s=0.60$, $\rho=11.9\text{ mas}$; `2.57 ± 0.87` at $f_s=0.40$, $\rho=7.9\text{ mas}$; `3.83 ± 1.32 mas` at $f_s=0.25$, $\rho=6.4\text{ mas}$, with `c_ph` improving slightly from `52.4 → 50.4`), and residual `GR|VIM` remains marginal throughout (`z_2dof = 2.48–2.62σ`). **Thus VIM invalidates Kaczmarek et al.'s `f_s = 1 / 100% dark` inference and renders `θ_E` degenerate with unknown `f_s`** — `Anubysia` cannot be confirmed as an `8.5 M_☉` BH without high-resolution AO/interferometry to measure the unresolved blend directly.
   - **Auxiliary Diagnostics (Disclosed Without Overclaiming):** Peak `BP − RP` reddens marginally by `+0.075 ± 0.035 mag` (`+2.11σ`, consistent with a bluer unresolved blend). `PA_VIM mod 180° = 125.8° ± 6.0°` lies `1.1°` from Gaia DR3 `ipd_gof_harmonic_phase = 124.7°` (`ha3 = 0.049`) but **`23.6°` from higher-SNR Gaia DR4 `ipd_gof_harmonic_phase = 102.2°` (`ha4 = 0.066`)**, so IPD phase is not claimed as confirmation. Similarly, Gaia DR3 (`39/88` transits, `t ≤ 2704.5`, a subset of DR4 rather than an independent dataset) shows `Δμ(DR3 − DR4) = (−0.636, +0.320) mas/yr`; synthetic Pure Dark GR reproduces `ΔpmRA = −0.638` alone, whereas only `ΔpmDec` (`+0.320` catalog, `+0.284` local epochs, `+0.420` synthetic VIM vs `−0.038` synthetic GR) favors VIM.

2. **`Velysia` (`GaiaDR4-ULENS-0323` / `OGLE-2018-BLG-0417`, claimed `12.6 M_☉`, `D_L = 19 kpc, v_L = 900 km/s`):**
   - **Zero Significant GR Detection (`z_2dof = 0.68σ AGIS / 0.79σ K26_SEC2`):** Both `AGIS` (`θ_E_joint = 0.59 ± 0.52 mas`, `GR|VIM = +1.40`) and clean `K26_SEC2` (`θ_E_joint = 0.47 ± 0.37 mas`, `GR|VIM = +1.68`) show no significant astrometric microlensing once Static VIM and `3,5ψ` harmonics are included, directly explaining Kaczmarek et al.'s unphysical `D_L = 19 kpc, v_L = 900 km/s`.
   - **True Physical Culprits (Not IPD Alignment):** `24 / 80` Gaia transits are concentrated in a single 3-day Bulge sweep (`t = 2863–2867`) containing a sharp `−10.5σ` (`−5.07 mas`) **`mp = 0, bl = 0`** neighbor window-intrusion spike at `t = 2865.86` (clipped by `K26_SEC2`'s `5σ` residual cut, NOT a `multipeak` flag!), leaving sparse post-peak coverage (`t = 2960, 3009`). Simultaneously, the source is the known ellipsoidal variable `OGLE-BLG-ELL-010538` (OOT Gaia `G` `ptp = 0.100 mag`, `rχ² = 19.0` vs constant; modeled here as constant because OGLE-IV light curves are restricted by data policy). Because the VIM vector is weak (`PA_VIM = 245.2° ± 51.8°`), no IPD phase alignment is claimed, and under $H_0 = \text{Pure Dark GR}$, VIM's advantage is marginal on `AGIS` (`p = 0.060`) and significant only on `K26_SEC2` (`p = 0.0046`, `LODO min = +3.50`).

## Open Questions & Observational Follow-Up
- **High-Contrast AO / Interferometry on `Anubysia` (`5254312773454650880`):** VLT/SPHERE, VLT/ERIS, or VLTI/GRAVITY `K_s` imaging targeting `sep ~ 6–100 mas` along `PA ≈ 126°` (opposite `PA_VIM = 305.8° ± 6.0°`) will directly measure `f_s` and break the `θ_E(f_s)` degeneracy (`1.20–3.83 mas`).
- **Gaia DR5 (`~10.5 yr` baseline):** Will test whether VIM-clean `Acherysia` (`z_2dof = 2.25–2.43σ`) reaches `> 4σ` and resolve `Asphodelysia`'s `2–5ψ` harmonic sensitivity (`3.72σ` on `3,5ψ` vs `1.99σ` on `ALL-8`).

## Reproduce
```bash
python3 -I findings/code/gaia-dr4-microlensing-bh-vim-harmonic-audit/verify_gaia_dr4_bh_vim_audit.py
```
Runs offline using only Python stdlib + NumPy on the bundled `184 KB` JSON file (`RC = 0`, `~73 s`), reproducing every coupled fit, `AGIS` vs clean `K26_SEC2` comparison, locked-angle check, diluted free-$f_s$ curve, `5,000`-trial $H_0 = \text{Pure Dark GR}$ bootstrap, and exact `z_2dof` statistic quoted above.
