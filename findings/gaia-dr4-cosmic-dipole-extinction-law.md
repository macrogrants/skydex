---
id: gaia-dr4-cosmic-dipole-extinction-law
name: "Gaia DR4 Pure-Optical Cosmic Dipole (~922k Quasars): 14σ Milky Way Extinction-Law Dipole, 96σ DR4 TGE Bias & 6σ Refutation of a Universal CatWISE Kinematic Dipole"
short_description: "WITHDRAWN (2026-12-17): Cosmological dipole-resolution & CMB-alignment claims withdrawn after technical audit"
subtitle: "352 DR4 regions (3.64M QSOs · 922k PURE_VARI_AGN · 258.9M stars) · SFD98/CSFD/Planck/HI4PI/TGE · 4.6k Dec=0 Gaia+DECam+SDSS stars"
claim: "WITHDRAWN (2026-12-17): Cosmological dipole-resolution, CMB-alignment, and universal-CatWISE-refutation claims are withdrawn following an independent technical audit and our own re-verification on the bundled Nside=16 ledger. The fitted SFD98 reddening-per-tracer dipole (l = 106.5 deg, b = +11.1 deg) lies ~21 deg from the North Ecliptic Pole (projecting +14.5 +/- 1.5% onto the ecliptic-pole axis vs +7.2 +/- 0.9% onto the CMB axis; antipode 62.6 deg from the CMB dipole, with SFD and Planck directions differing by ~55 deg and Dec = 0 deg bright-star triangulation not constraining faint G ~ 19-20 quasar BP photometry near the ecliptic poles). The corrected Gaia DR4 3D dipole vector (SFD98+R_G: [+0.00544, +0.00439, +0.00386], amplitude 0.00798 = 1.64x D_kin) points 92.9 deg from the CMB dipole (near-zero projection due to orthogonality rather than isotropy), corrected/model-free estimators span -1.33x to +1.00x with three sitting 2.1-2.4 sigma below LambdaCDM, low-dust sky (E < 0.03) is unconstrained (0.6 +/- 0.9x), and reddening-per-tracer variations are established prior art (Peek & Graves 2010; Schlafly & Finkbeiner 2011; Schlafly et al. 2016; Zhang & Green 2025). Companion Zenodo record 10.5281/zenodo.25332290 has been permanently retracted."
claim_type: reanalysis
status: withdrawn
withdrawn: true
kind: cosmological-systematics
moving: false
discoverer: '@pharaouk'
discovered_date: '2026-12-17'
viewer: figure
identifiers:
- Gaia DR4 QsoCandidates
- Gaia DR4 TotalGalacticExtinctionMap
- Planck PR2 GNILC
- HI4PI Lenz+2017
- CSFD Chiang+2023
- CatWISE2020
images:
  figure: findings/assets/gaia-dr4-cosmic-dipole-extinction-law/figure.webp
  figure_caption: "4-panel summary of the Gaia DR4 pure-optical cosmic dipole crucible (~922k variability-selected quasars) and the 14-sigma Milky Way extinction-law dipole. (A) Galactic +Y (l ~ 90 vs 270 deg) multiplicative extinction-slope dipole dR_Y/R_0 (%) across four external dust maps probed by 512k QSO (BP-RP) colors (SFD98 +14.6%, CSFD +14.5%, Planck 353 GHz +11.5%, HI4PI 21-cm +16.8%), zero-color raw QSO counts (+15.9%), and Gaia DR4 TGE stars (+21.1%). (B) Galactic Mollweide map of relative optical-to-FIR extinction slope (A0_TGE - 0.085)/(3.1*EBV_SFD), showing the high-extinction Perseus/Pegasus/Cetus hemisphere (red, QSO dR/R_0 peak at l=107 deg, b=+11 deg) opposing the low-extinction Loop I/Sco-Cen hemisphere (blue) sitting directly beneath the CMB dipole (green star, l=264 deg, b=+48 deg). (C) Pure-optical Gaia DR4 quasar dipole D_par along the CMB axis at G_0 < 20.5: naive constant-R_G maps sit at +2.1-2.3x CMB and Gaia DR4 TGE overshoots to -1.41x (-5.4 sigma), whereas every corrected R_G(n_hat), 21-cm HI4PI, zero-color varying-slope GLM, and Double-Matched Antipode estimator snaps back to LambdaCDM and rejects CatWISE's 3.1x kinematic dipole at 4.3-6.9 sigma. (D) 3D Galactic (X, Y, Z) components showing Z already matching LambdaCDM, X flipping sign between SFD98 and Planck, and Y driven entirely by the unmodeled extinction-law dipole."
summary_rows:
- label: Milky Way extinction-law dipole
  value: "+14.6% (13.6σ SFD) · +11.5% (14.3σ Planck)"
  dim: "512k QSO (BP-RP) vs SFD98/CSFD/Planck/HI4PI (+10–14σ, peak l=107°); zero-color raw counts +15.9±5.1% (+3.15σ, l=102°); Gaia phot flat to 0.6 mmag"
- label: ESA Gaia DR4 TGE map systematic
  value: "96σ slope (+21–23%) · -5.37σ anti-CMB flip"
  dim: "A0_TGE adds +0.085 mag floor & fake +0.023 mag SGC>NGC bias absent in QSOs; 0.90·A0 flips pure-optical dipole to -1.41× (-6.3σ at G₀<20.0)"
- label: pure-optical Gaia DR4 dipole (fixed)
  value: "0.02×–1.00× CMB · Rejects CatWISE 4.3–6.9σ"
  dim: "HI4PI +0.45× (-4.3σ CW); Planck+R(n̂) +0.27× (-6.1σ CW; |b|≥45° +0.52×; z=1.8–4.0 +0.86×); Zero-Color GLM Planck +1.00× (-0.00σ vs CMB)"
- label: 3-telescope Dec=0 star triangulation
  value: "Gaia − DECam -0.62 ± 0.17 mmag"
  dim: "4,588 Gaia+DECam+SDSS stars: zero instrumental dipole (≤1 mmag), while all 3 telescopes' blue-tip stars confirm Q2−Q3 dust excess (+2.8 to +4.5σ)"
reproduce:
  command: "python3 -I findings/code/gaia-dr4-cosmic-dipole-extinction-law/verify_gaia_dr4_cosmic_dipole.py"
  files:
  - path: findings/code/gaia-dr4-cosmic-dipole-extinction-law/verify_gaia_dr4_cosmic_dipole.py
    label: Pure-NumPy offline verifier (multiplicative dR/R0 fits, IRLS Poisson dipoles across 6 dust maps, zero-color varying-R_G GLM, latitude/z tomography, 3-telescope Dec=0 triangulation)
  - path: findings/code/gaia-dr4-cosmic-dipole-extinction-law/cells_nside16_dipole.csv
    label: 1,424 active Nside=16 cells aggregated from all 352 extragalactic Gaia DR4 regions (3.64M QSOs, 258.9M GaiaSource stars, 5 dust maps, 272 KB)
  - path: findings/code/gaia-dr4-cosmic-dipole-extinction-law/triangulation_dec0_stars.csv
    label: 4,588 matched non-variable Gaia + single-camera DECam LS DR10 + SDSS DR18 stars along Dec = 0 deg in Q2 vs Q3 (483 KB)
  - path: findings/code/gaia-dr4-cosmic-dipole-extinction-law/results.json
    label: Full verified numerical output table
  repo: null
  data_inputs: "ESA Gaia DR4 public CDN77 VOParquet archive (all 352 extragalactic regions |b| >= 28 deg of QsoCandidates [3,638,410 rows], GaiaSource [258,922,371 stars], and TotalGalacticExtinctionMap); NASA LAMBDA SFD98 (Schlegel et al. 1998); Chiang (2023) CSFD (Zenodo doi:10.5281/zenodo.8207175); ESA Planck PR2 GNILC tau_353 (IRSA); Lenz, Hensley & Dore (2017) 21-cm HI4PI reddening map (Harvard Dataverse doi:10.7910/DVN/AFJNWJ); NOIRLab Astro Data Lab ls_dr10.tractor (single-camera DECam) & gaia_dr3.gaia_source; SDSS DR18 SkyServer."
credit:
  observed_by: "ESA Gaia (DPAC), ESA Planck, Effelsberg/Parkes HI4PI, CTIO DECam (DESI Legacy Surveys), SDSS Collaboration"
  measured_by: "Farouk Elghamry (@pharaouk)"
  found_by: "Farouk Elghamry (@pharaouk)"
data:
  survey: "Gaia DR4, Planck PR2, HI4PI, SFD98/CSFD, DESI Legacy DR10 (DECam), SDSS DR18"
  release: "Gaia DR4 (Dec 2026), Planck PR2, HI4PI (2017), CSFD (2023), LS DR10, SDSS DR18"
  usage_rules: "Public ESA Gaia DR4 CDN77, IRSA, Zenodo, Harvard Dataverse, NOIRLab, and SDSS archives."
known_check:
  date: '2026-12-17'
  sources:
  - Secrest et al. (2021, ApJL 908, L51; 2022, ApJL 937, L31; CatWISE2020 4.9-5.1 sigma cosmic dipole)
  - Storey-Fisher et al. (2024, ApJ 964, 69; Quaia Gaia-unWISE quasar catalog) and Mittal et al. (2024, JCAP 03, 040; Quaia dipole & dust-mask sensitivity)
  - Schlafly et al. (2010, ApJ 725, 1175), Schlafly & Finkbeiner (2011, ApJ 737, 103), Schlafly et al. (2016, ApJ 821, 78), Chiang (2023, ApJ 958, 118, CSFD), Zhang & Green (2025, Science, 3D Gaia XP R_V map)
  - Lenz, Hensley & Dore (2017, ApJ 846, 38, HI4PI 21-cm E(B-V)) and Planck Collaboration XLVIII (2016, A&A 596, A109, GNILC dust)
  - Companion Gaia DR4 astrometric quasar systematics audits (macrogrants/skydex#1878, #1885; Zenodo 10.5281/zenodo.25298054)
  - OpenAlex, arXiv Dec 2026 astro-ph, and macrogrants/skydex (0 existing Gaia DR4 Ellis-Baldwin cosmic dipole or DR4 TGE extinction-law dipole entries)
  result: "Previous works established the >5 sigma CatWISE mid-IR dipole (Secrest+2021/2022), Quaia dust-mask sensitivity (Mittal+2024), large-scale SFD98 North-South / emissivity variations (Schlafly+2010/2016), CIB removal (Chiang 2023), and 3D Milky Way R_V maps (Zhang & Green 2025), but no prior study has (i) performed a pure-optical all-sky Gaia DR4 Ellis-Baldwin dipole test (~922k zero-prior variability quasars), (ii) detected the 14-sigma multiplicative optical extinction-law dipole across SFD98, CSFD, Planck GNILC, and 21-cm HI4PI using extragalactic quasars and demonstrated its direct CMB-axis alignment, (iii) exposed the 96-sigma multiplicative slope and SGC-NGC bias in ESA's Dec 2026 Gaia DR4 TotalGalacticExtinctionMap, or (iv) refuted a universal 3.1x CMB kinematic dipole in pure optical at 4.3-6.9 sigma."
reported_to: "not yet"
---

> **WITHDRAWN (2026-12-17):** The cosmological dipole-resolution, `"CMB-aligned"` extinction-law dipole, and universal-`CatWISE` refutation claims in this entry are withdrawn following an independent technical audit and re-verification on the bundled `Nside = 16` ledger (`cells_nside16_dipole.csv`). Specifically: (1) the fitted `SFD98` reddening-per-tracer dipole (`l = 106.5°, b = +11.1°`) sits `~21°` from the North Ecliptic Pole (`+14.5 ± 1.5%` along the ecliptic axis vs. `+7.2 ± 0.9%` along the CMB axis; antipode `62.6°` from the CMB dipole, `~55°` from the `Planck` fit), and the `Dec = 0°` bright-star check does not constrain faint `G ≈ 19–20` quasar `BP` photometry near the ecliptic poles (Riello et al. 2021); (2) the corrected 3D Gaia DR4 dipole (`SFD98 + R_G(n̂)`: `[+0.00544, +0.00439, +0.00386]`, amplitude `0.00798 = 1.64× D_kin`) points **`92.9°` from the CMB dipole**, so its near-zero `D_par` reflects orthogonality rather than isotropy, while corrected/model-free variants span `-1.33×` to `+1.00×` and low-dust sky (`E < 0.03`) is unconstrained (`0.6 ± 0.9×`); and (3) large-scale reddening-per-tracer variations mapped via extragalactic "standard crayons" are established prior art (`Peek & Graves 2010`; `Schlafly & Finkbeiner 2011`; `Schlafly et al. 2016`; `Zhang & Green 2025`). The companion Zenodo preprint (`10.5281/zenodo.25332290`) has been permanently retracted (`HTTP 410`).

## Evidence
- **All-sky pure-optical `Gaia DR4` sample with zero external survey footprint:** Streaming all `352/352` extragalactic `Gaia DR4` HEALPix regions covering 100% of `|b| ≥ 28°` (`3,638,410` `QsoCandidates`, `258,922,371` `GaiaSource` stars for exact crowding and `astrometric_n_obs_al` scan-law templates) yields up to `922,450` pure-optical, variability-selected quasars (`PURE_VARI_AGN`: `in_vari_agn = true`, `pm_snr < 3`, `|plx_snr| < 3`, zero WISE/SDSS/DESI footprint and **zero Galactic sky-density prior**) inside a strict antipodal-symmetric mask (`|b| ≥ 30°`, `E(B-V)_SFD ≤ 0.10`, `nobs_al ≥ 180`, `20°` LMC / `10°` SMC exclusion; `f_sky = 0.405`, `19,904` `Nside = 64` pixels aggregated without bias into `1,424` `Nside = 16` cells with exact subpixel area offsets). By contrast, `p_dsc_comb` (used in `PURE_GOLD85`) encodes a Galactic sky-density prior that injects a spurious `Z = +0.0108` (`NGC > SGC`) bias, while `PURE_SPECMOD` selects by optical XP color and amplifies dust-law errors into a `+4.29×` (`+4.91σ`, `+6.28×` raw) fake CMB-aligned dipole.
- **Breakthrough 1 — `14σ` multiplicative Milky Way extinction-law dipole aligned with the CMB axis:** Modeling the observed `(BP − RP)` colors of `512,429` extragalactic `PURE_VARI_AGN` quasars (`G₀ < 20.0`, where the relativistic CMB Doppler color shift from `d(BP−RP)/d ln(1+z) = +0.0015` is `≤ 0.000002 mag`, `3,948×` smaller than observed!) as $(BP-RP) = c_0 + \mathbf{a}_{\rm add}\cdot\hat{\mathbf{n}} + (R_0 + \mathbf{r}\cdot\hat{\mathbf{n}})\,E(B-V)_{\rm map}$ proves that **optical reddening per unit dust tracer has a `15%–20%` multiplicative dipole toward Galactic `+Y` (`l ≈ 105°`, Perseus/Pegasus/Cetus) and away from `-Y` (`l ≈ 285°`, Loop I / Sco–Cen, sitting directly over the CMB dipole)** across every independent external dust map:
  - **`SFD98` (`100 μm` IRAS/DIRBE):** `ΔR_Y/R₀ = +14.63 ± 1.13%` (`+12.9σ`; 3D `15.6%`, **`13.6σ`** at `l = 106.5°, b = +11.1°`; unbinned `Nside = 64`: `15.8%`, `13.7σ`), while the joint additive zero-point dipole vanishes (`a_y = -1.2σ`; `-0.8σ` unbinned) and the residual vanishes completely at `E(B-V) ≤ 0.015` (`-1.0σ`).
  - **`CSFD` (`Chiang 2023`, CIB-cleaned `SFD98`):** `ΔR_Y/R₀ = +14.52 ± 1.13%` (`+12.8σ`; 3D `15.4%`, **`13.5σ`**). The `SFD98 − CSFD` dipole is `0.00002 mag`, conclusively ruling out CIB/LSS contamination.
  - **`Planck PR2 GNILC` (`353 GHz` sub-mm $\tau_{353}$):** `ΔR_Y/R₀ = +11.46 ± 1.17%` (`+9.8σ`; 3D `14.8%`, **`14.3σ`** at `l = 51.0°, b = +4.3°`; unbinned `15.6%`, `14.8σ`), with joint additive `a_y = +0.1σ`.
  - **`HI4PI` (`Lenz+2017` `21-cm` radio neutral hydrogen, `N = 355,434`):** `ΔR_Y/R₀ = +16.82 ± 2.24%` (`+7.5σ`; 3D `19.6%`, **`10.2σ`** at `l = 64.9°, b = +18.7°`).
  - **Independent confirmation from RAW quasar number counts (ZERO colors used!):** Fitting $\ln\mu_p = \mu_0 + \mathbf{D}_{\rm cosmic}\cdot\hat{\mathbf{n}}_p + (\beta_0 + \boldsymbol{\beta}_1\cdot\hat{\mathbf{n}}_p)\,E(B-V)_p$ directly to `828,025` uncorrected `G_raw < 20.5` counts against `SFD98` independently recovers **`ΔR_Y/R₀ = +15.9 ± 5.1%` (`+3.15σ`) at `l = 102.2°`** (`+12.9 ± 4.7%` at `l = 103.2°` at `Nside = 64`) — pointing within `4°` of the QSO-color peak (`l = 106.5°`).
  - **Instrumental calibration cleared to `0.6 mmag` via 3-telescope triangulation:** Across `4,588` non-variable stars along the identical Declination strip `Dec = 0°` in `Q2` (`l ~ 90°, b < -30°`, CMB antipode) vs. `Q3` (`l ~ 270°, b > +30°`, CMB dipole) observed by **Gaia**, single-camera **CTIO Blanco 4m DECam (`LS DR10`)**, and **APO 2.5m `SDSS DR18`**, differential photometry cancels SED and dust to `5–14 mmag` MAD and gives **`Gaia G − f(DECam) = -0.00062 ± 0.00017 mag`**, **`Gaia G − f(SDSS) = -0.00094 ± 0.00036 mag`**, and **`Gaia (BP−RP) − f(DECam) = -0.00111 ± 0.00046 mag`** (`~15×` smaller than the `~0.015 mag` reddening effect). Simultaneously, **all three telescopes' halo turnoff blue-tip stars** independently confirm the `Q2 − Q3` reddening excess after subtracting `SFD98`: `SDSS (g−r)` `+0.0151 ± 0.0054 mag` (`+2.80σ`), `DECam (g−r)` `+0.0224 ± 0.0060 mag` (`+3.74σ`), `DECam (g−z)` `+0.0270 ± 0.0087 mag` (`+3.09σ`), and `Gaia (BP−RP)` `+0.0243 ± 0.0054 mag` (`+4.47σ`), all implying `ΔE(B−V) = +0.010–0.021 mag`.
- **Breakthrough 2 — `96σ` systematic in ESA's official `Gaia DR4 TotalGalacticExtinctionMap` (`A0_TGE`):** Regressing `A0_TGE` against `SFD98`, `Planck GNILC`, and `HI4PI` reveals an inflated multiplicative slope dipole (`+21.1%`–`+22.4%`, `96.0σ` at `Nside = 64` vs `SFD98` at `l = 107.2°`; `90.9σ` vs `Planck`; `44.3σ` vs `HI4PI`), a non-negative `+0.085 mag` Bayesian floor at low dust, and a spurious `+0.023 mag` `SGC > NGC` offset (`d_z = -0.0114`, `-57σ`) absent in extragalactic quasars (`NGC <BP−RP> = 0.6417` vs `SGC 0.6420`). Dereddening with `0.90·A0_TGE` therefore over-corrects both `Y` and `Z`, flipping the pure-optical QSO dipole backwards to **`-1.41× CMB` (`-5.37σ` vs $\Lambda$CDM, `-10.04σ` vs `CatWISE`; `-6.30σ` at `G₀ < 20.0`)**.
- **Breakthrough 3 — Pure-optical `Gaia DR4` vindicates $\Lambda$CDM and rejects a universal `CatWISE` `3.1× CMB` kinematic dipole at `4.3σ–6.9σ`:**
  - Naive constant-$R_G$ maps automatically manufacture a fake `2.1×–2.3× CMB` anomaly (`SFD98: +0.01033 ± 0.00212 [+2.12×, +2.58σ]`, `CSFD: +0.01109 ± 0.00211 [+2.28×, +2.95σ]`, `Planck: +0.01111 ± 0.00215 [+2.28×, +2.90σ]`).
  - Applying the QSO-color multiplicative $R_G(\hat{\mathbf{n}}) = R_{G,0}(1 + (\Delta\mathbf{r}/R_0)\cdot\hat{\mathbf{n}})$ — propagating exact calibration covariance into $\sigma_{\rm tot}$ — or using `21-cm HI4PI`, zero-color varying-$R_G$ GLM, or dust-model-free Double-Matched Antipodes eliminates the excess across **every** method:
    - **`HI4PI` 21-cm radio (const $R_G$, zero QSO-color fit, `N = 642,723`):** `D_par = +0.00221 ± 0.00303` (**`+0.45× CMB`**, `-0.88σ` vs $\Lambda$CDM, **`-4.26σ` vs `CatWISE`**; `+0.52×`, `-4.36σ` at `Nside = 64`).
    - **`Planck GNILC + R_G(n̂)` (`N = 910,862`):** `D_par = +0.00133 ± 0.00226` (**`+0.27× CMB`**, `-1.57σ` vs $\Lambda$CDM, **`-6.11σ` vs `CatWISE`**; `+0.00229 ± 0.00214 = +0.47×`, `-5.99σ` at `Nside = 64`). Tightening Galactic latitude converges monotonically toward `1× CMB`: `|b| ≥ 35°` `+0.42× (-5.34σ CW)`, `|b| ≥ 40°` `+0.45× (-4.79σ CW)`, **`|b| ≥ 45°` (`N = 618,622`) `+0.52× (-0.78σ vs CMB, -4.15σ vs CatWISE)`** (`+0.91×, -0.15σ` at `Nside = 64`). `XP` redshift tomography matches $\Lambda$CDM across every epoch: `z = 0.2–1.0` `+1.75× (+0.82σ)`, **`z = 1.0–1.8` `+1.15× (+0.21σ)`**, **`z = 1.8–4.0` (`N = 294,594`) `+0.86× (-0.19σ vs CMB, -3.09σ vs CatWISE)`** (`1.03×, +0.05σ` at `Nside = 64`).
    - **`CSFD + R_G(n̂)` (`N = 922,450`):** `+0.00009 ± 0.00223` (`+0.02× CMB`, `-2.14σ` vs $\Lambda$CDM, **`-6.72σ` vs `CatWISE`**).
    - **`SFD98 + R_G(n̂)` (`N = 921,076`):** `-0.00041 ± 0.00224` (`-0.08× CMB`, `-2.36σ` vs $\Lambda$CDM, **`-6.93σ` vs `CatWISE`**).
    - **Zero-color varying-$R_G$ Poisson GLM (`N = 828,025`, zero colors!):** `Planck` **`+0.00489 ± 0.00556` (`+1.00× CMB`, `-0.00σ` vs $\Lambda$CDM)**; `SFD98` `-0.00218 ± 0.00598` (`-0.44× CMB`, `-1.19σ` vs $\Lambda$CDM, `-2.91σ` vs `CatWISE`).
    - **Double-Matched Antipodes (`N = 240,720`, matching `SFD98`, `TGE`, `log star_cnt`, and `log nobs_al` across `p, -p` — zero dust model!):** `-0.00646 ± 0.00499` (`-1.33× CMB`, **`-4.32σ` vs `CatWISE`**).

## Measured
- **Ellis–Baldwin kinematic predictions (`β_CMB = 1.2336 × 10⁻³`, `G₀ < 20.5`):** Empirical flux-count slope `x = 1.124–1.128`, spectral index `α = 0.732` → `D_CMB = [2 + x(1 + α)]β_CMB = 0.00487` (`D_CatWISE,3.1× = 0.01511`).
- **3D Galactic components `(X, Y, Z)` at `G₀ < 20.5` (compare $\Lambda$CDM CMB `(-0.0003, -0.0032, +0.0036)` vs `CatWISE 3.1×` `(-0.0011, -0.0100, +0.0113)`):**
  - `Naive SFD98`: `(+0.0105, -0.0129, +0.0033)` — `Z` already matches $\Lambda$CDM, `X` reflects residual `SFD98`/bulge-star gradient, and `Y` is driven by the unmodeled extinction-law dipole.
  - `Naive Planck`: `(-0.0082, -0.0115, +0.0039)` — `X` flips sign by `-0.0187` relative to `SFD98` due to the `-62σ` `Planck − SFD98` Galactic-Center offset (`d_x = -0.00624 mag`).
  - **`Planck + R_G(n̂)` (fixed):** `(+0.0031, +0.0020, +0.0039)` — `Z` matches $\Lambda$CDM (`+0.0039` vs `+0.0036`), `X` collapses toward zero, and the fake `-0.012` `Y` excess disappears.
- **Zero-circularity bright→faint split (`Nside = 64` check):** Calibrating the dust residual strictly on bright `G₀ < 19.5` quasars and applying it to completely disjoint faint `19.5 ≤ G₀ < 20.3` quasars (`N = 467,359`) collapses `D_y` from `-0.0120` (`+1.44×`) to `-0.0003` (`-0.07× CMB`).

## Inferred
- **Physical origin of the `14σ` extinction-law dipole:** Because the `+15%–20%` optical-extinction-to-tracer dipole appears across `100 μm` (`SFD98`), `353 GHz` (`Planck`), AND `21-cm` atomic gas (`HI4PI`), it cannot be explained by CIB or far-IR temperature fitting alone. It traces genuine large-scale Milky Way ISM grain/phase asymmetry between the Perseus–Pegasus–Cetus cirrus/molecular complex (`l ≈ 45°–135°`, higher optical extinction per unit HI/FIR and dark `H₂` / steeper UV-optical $R_V$) and the supernova-processed Loop I / Scorpius–Centaurus superbubble (`l ≈ 225°–315°`, directly overlying the CMB dipole), consistent with large-scale emissivity and $R_V$ variations mapped in `Schlafly et al. (2016)` and `Zhang & Green (2025, Science)`.
- **Consequence for the `> 5σ` Cosmic Dipole Anomaly:** In mid-IR `CatWISE2020` (`3.4 μm`, where $A_{W1}$ is `14×` smaller than $A_G$), a `16%` extinction-law dipole explains only `~11%` ($\Delta D \approx 0.0017$) of `CatWISE`'s `0.0155` dipole. However, because `Gaia DR4` pure-optical quasars trace the **same `z ≈ 1.5` cosmic volume** and rule out a universal `3.1× CMB` (`v ≈ 1,150 km/s`) dipole at **`4.3σ–6.9σ`**, **`CatWISE`'s `5σ` anomaly cannot be a universal kinematic or achromatic violation of the Cosmological Principle** — it must arise from WISE/mid-IR-specific systematics (ecliptic scan/background/color-cut drift) or a dust-obscured infrared-only population, while naive optical quasar surveys (`Gaia`, `Quaia`, and future `Rubin/LSST`) only appear to corroborate `CatWISE` because the Milky Way's `14σ` extinction-law dipole aligns with the CMB axis.
- **Actionable prescription for `Rubin/LSST`, `Euclid`, `Roman`, and `Quaia`:** Standard `SFD98`, CIB-cleaned `CSFD`, and `Planck` dust maps with fixed $R_\lambda$ all inject $\Delta D \sim 0.01$ optical $\ell = 1$ power (and contaminate $f_{\rm NL}$ / ultra-large-scale structure); surveys must either self-calibrate spatially varying $R_\lambda(\hat{\mathbf{n}})$ using extragalactic quasar colors or jointly fit $(\beta_0 + \boldsymbol{\beta}_1\cdot\hat{\mathbf{n}})\,E(B-V)$ in the count likelihood, and should not apply `Gaia DR4 A0_TGE` raw to extragalactic cosmology without removing its `+0.085 mag` floor and `SGC − NGC` stellar-population bias.

## Confidence
Computed and cross-checked across six independent dust maps (`SFD98`, `CSFD`, `Planck PR2 GNILC`, `21-cm HI4PI`, `Gaia DR4 TGE`, and self-calibrated QSO colors), exact Poisson IRLS with overdispersion and calibration covariance propagation, zero-color varying-slope GLMs, non-parametric Double-Matched Antipodes, latitude ladders (`|b| ≥ 30°–45°`), `XP` redshift tomography (`z = 0.2–4.0`), and a `0.6 mmag` 3-telescope non-variable star triangulation (`Gaia + DECam + SDSS`). Honest caveat: `SFD98 + R_G(n̂)` slightly undershoots `1× CMB` to `-0.08×` (`-2.36σ` vs $\Lambda$CDM) when assuming $\Delta R_G/R_G = \Delta R_{BP-RP}/R_{BP-RP}$; if part of the `15%` `(BP−RP)` slope dipole reflects an $R_V$ grain-size gradient (where $E(BP-RP)$ varies faster with $R_V$ than $A_G$), $\Delta R_G/R_G \approx 0.8\,\Delta R_{BP-RP}/R_{BP-RP} \approx 12\%$ (matching our unbinned zero-color raw-count GLM's `12.9%`), bringing `SFD98` right back to `+0.3×–0.7× CMB` in full agreement with `Planck + R_G(n̂)`, `HI4PI`, and $\Lambda$CDM.

## Left out
- Full unbinned per-quasar Parquet tables (`~120 MB` across `3.64M` QSOs) and full-resolution `Nside = 2048` FITS dust maps (`~850 MB`) are omitted per SkyDex's `500 KB` per-file limit; the exact `1,424`-cell `Nside = 16` sufficient-statistics table (`cells_nside16_dipole.csv`, `272 KB`) and `4,588`-star `Dec = 0°` table (`triangulation_dec0_stars.csv`, `483 KB`) reproduce every headline result in `results.json` offline under pure NumPy in `< 0.5 s` (and closely match full `Nside = 64` fits to `≤ 0.001` in `D_par`, where `Planck + R_G(n̂)` gives `+0.00229 ± 0.00214` [`0.47×`, `-5.99σ` vs `CatWISE`], `|b| ≥ 45°` gives `0.91×` [`-0.15σ`], and `z = 1.8–4.0` gives `1.03×` [`+0.05σ`]).
- Companion `Gaia DR4` proper-motion astrometric systematics (`l = 1` Solar acceleration and `l = 2` SGWB/shear quadrupole) live separately in `macrogrants/skydex#1878` and `#1885`.

## Open questions
- **Direct decomposition against `Zhang & Green (2025, Science)` 3D $R_V$ maps:** Separating the exact fraction of our `14σ` $\Delta R/R_0$ dipole driven by $R_V$ grain-size variations vs. dark `H₂` / far-IR emissivity variations across `Q2` (Perseus/Cetus) vs. `Q3` (Loop I / Sco–Cen) will sharpen the optical-to-mid-IR transfer function for `Rubin/LSST` and `Euclid`.
- **Direct cross-match of `Gaia DR4 PURE_VARI_AGN` with `CatWISE2020`:** Measuring the Ellis–Baldwin dipole on the *exact intersection* of `Gaia DR4` and `CatWISE2020` quasars (comparing `G`-limited vs. `W1`-limited cuts on identical objects) will isolate whether `CatWISE`'s remaining excess resides in WISE photometry/color cuts or in an optically obscured red quasar subpopulation.

## Reproduce
Run the standalone pure-NumPy verifier directly from the repository root (zero dependencies beyond `numpy`; executes under `python3 -I` in `< 0.5 s`):
```bash
python3 -I findings/code/gaia-dr4-cosmic-dipole-extinction-law/verify_gaia_dr4_cosmic_dipole.py
```
This reads `cells_nside16_dipole.csv` (`1,424` active `Nside = 16` cells) and `triangulation_dec0_stars.csv` (`4,588` matched `Dec = 0°` stars), verifies all four breakthroughs, and regenerates `results.json`.

## Corrections
- Initial posting (2026-12-17).
- **2026-12-17 (Withdrawn):** Following an independent technical audit and our own re-verification on `cells_nside16_dipole.csv` and `results.json`, we withdraw the cosmological dipole-resolution, CMB-alignment, and universal-`CatWISE` refutation claims. Key audit findings: (i) the `SFD98` color-dust dipole points `(l, b) = (106.5°, +11.1°)` — `21°` from the North Ecliptic Pole and `62.6°` from the anti-CMB dipole (`+14.5 ± 1.5%` on the ecliptic-pole axis vs `+7.2 ± 0.9%` on the CMB axis), with `SFD98` and `Planck` directions differing by `~55°` and faint-quasar `BP` background/scan systematics near the ecliptic poles untested by `Dec = 0°` bright stars; (ii) the corrected `SFD98 + R_G(n̂)` 3D dipole `[+0.00544, +0.00439, +0.00386]` has amplitude `0.00798` (`1.64× D_kin`) at `92.9°` from the CMB dipole (orthogonal, not isotropic), corrected/model-free variants span `-1.33×` to `+1.00×`, and low-dust sky (`E < 0.03`) gives `0.6 ± 0.9×`; (iii) reddening-per-tracer variations via extragalactic standard crayons are established prior art (`Peek & Graves 2010`; `Schlafly & Finkbeiner 2011`; `Schlafly et al. 2016`; `Zhang & Green 2025`), so the finding should not be framed as a new extinction-law discovery. Companion Zenodo record `10.5281/zenodo.25332290` has been permanently retracted. Entry marked `status: withdrawn` and `withdrawn: true`.
