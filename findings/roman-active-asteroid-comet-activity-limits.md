---
id: roman-active-asteroid-comet-activity-limits
name: 'Active-asteroid and fresh-comet activity search in Roman commissioning images: Af*rho limits and ramp-jump coma systematics'
short_description: 'Motion-convolved coma search of 177 Roman movers and 9,124 comets/Centaurs: Af*rho limits and JUMP_DET systematics'
claim: 'A two-channel, motion-convolved PSF and tail-wedge search across public Roman Space Telescope WFI commissioning images (4,080 JPL SBDB comets, 1,136 Centaurs, 3,859 T_J < 2.8 cometary-orbit asteroids, 42 known active asteroids, plus 621 near-ecliptic known asteroids and 1,245 blind tracklets) recovers the known active comet C/2024 R4 (PANSTARRS) blind at +75.4 and +71.9 sigma (Af*rho = 3,394 and 3,416 cm) and finds no new confirmed active asteroids or newly active comets among 177 cleanly detected moving objects, placing a median 5-sigma dust-production limit of Af*rho < 1.82 cm (IQR 0.96-3.51 cm) on 136 main-belt asteroids while identifying and quantifying three dominant Roman false-coma mechanisms (romancal JUMP_DET 0x0004 ramp core clipping on trailed movers, static background-galaxy overlaps, and first-exposure slew trailing).'
claim_type: upper-limit
status: verified
kind: active-asteroid-comet-search
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  cutouts:
  - src: findings/assets/roman-active-asteroid-comet-activity-limits/cutout_posctrl_C2024R4.webp
    label: 'Blind positive control C/2024 R4 (PANSTARRS) in r0108702036001001016_0001 wfi18 f146 (4.5" x 4.5"): raw L2 image, motion-convolved empirical PSF, and PSF-subtracted residual showing the +75.4 sigma coma (Af*rho = 3,394 cm, 0% JUMP_DET core pixels; excluded from new claims per PR 693).'
  - src: findings/assets/roman-active-asteroid-comet-activity-limits/cutout_vetoes_jumpdet_bggalaxy.webp
    label: 'Two dominant Roman false-coma mechanisms (4.5" x 4.5"): top row shows inert MBA 12697 Verhaeren (L=5.6 px trail) where romancal JUMP_DET (0x0004) flags 98% of r <= 4 px core pixels, creating an isotropic +28 sigma fake halo; bottom row shows blind tracklet TRK1083_6113 where an off-epoch Roman frame taken 2.2 h later exposes the static background galaxy and diffraction spike at the exact epoch coordinates.'
  figure: findings/assets/roman-active-asteroid-comet-activity-limits/overview_activity_limits.webp
  figure_caption: 'Four-panel summary of the Roman WFI active-asteroid and comet activity search: (A) synthetic 1/r coma injection recovery efficiency on real f146 backgrounds (720 trials; 0% false positives at Af*rho = 0 cm; 70-100% recovery at Af*rho >= 1-3 cm for AB = 23); (B) motion-convolved growth excess dG_mot vs trail length L showing the romancal JUMP_DET core-clipping trend across 177 moving objects vs C/2024 R4 (+10.06, +8.86); (C) azimuthal wedge controls (anti-solar, -v, 90 deg rotated, sunward) and core-immune outer-halo excess (median +0.86 sigma vs C/2024 R4 at +211 and +173 sigma); (D) per-object 5-sigma Af*rho upper limits (cm) vs heliocentric distance across dynamical classes.'
coords:
  ra_deg: 303.190000
  dec_deg: -19.970000
  epoch_mjd: 61313.92800
identifiers:
- JPL SBDB all-comet catalog (4,080 comets, incl. 132 2024-2026 & 3I/ATLAS = C/2025 N1)
- MPC CometEls.txt live epoch (983 rows)
- JPL SBDB Centaurs (1,136), T_J < 2.8 cometary asteroids (3,859), and known MBCs (42)
- Roman WFI commissioning release (all 53 programs; 44 imaging programs, 2026-09-14 to 2026-12-08)
summary_rows:
- label: Channel B + A1 sweep
  value: '9,124 objects'
  dim: '4,080 SBDB comets (incl. 132 2024-2026 & 3I/ATLAS), 1,136 Centaurs, 3,859 T_J < 2.8 asteroids, 42 known MBCs across all 53 programs -> 189 exact detector hits (15 objects)'
- label: Channel A2 ecliptic
  value: '621 known + 1,245 blind'
  dim: 'JPL sb_ident at exact Roman L2 state across 14 pointings (1020, 1049, 1053, 1060, 1061, 1083, 1086) plus blind 1083 linear tracklets (97 high-quality)'
- label: Pixel-measured movers
  value: '177 clean objects'
  dim: '300 C1-clean exposures (222 objects / 407 exposures attempted on 218 L2 frames) spanning MBA, OMB, TJN, APO, MCA, IMB, TNO, JFc, and uncatalogued tracklets'
- label: Positive control
  value: 'C/2024 R4: 2/2 (+75σ, +72σ)'
  dim: 'Blind recovery in prog 1087 (Af*rho = 3,394 and 3,416 cm; 0% JUMP_DET; excluded from new claims per PR 693)'
- label: Controls & injections
  value: '8,289 stars; 720 injections'
  dim: '0.097% star FP rate (8/8,289); 0.0% injection FP at Af*rho=0; 70-100% recovery at Af*rho=1-3 cm (AB=23) and 90-100% at 3-10 cm (AB=21)'
- label: MBA 5σ Af*rho limit
  value: '1.82 cm median'
  dim: 'IQR 0.96-3.51 cm across 136 clean main-belt asteroids; 0 new confirmed active asteroids or newly active comets'
- label: 2025-2026 comets & 3I
  value: '0 intersections'
  dim: 'Closest 2025-2026 comet: C/2025 B2 (1.56 deg); 3I/ATLAS (C/2025 N1): 19.01 deg (prog 1093)'
viewer_data:
  export_pill: Roman active-asteroid & comet activity search — 177 clean movers, median MBA Af*rho < 1.82 cm, JUMP_DET systematics
reproduce:
  command: sh findings/code/roman-active-asteroid-comet-activity-limits/run_all.sh
  files:
  - path: findings/code/roman-active-asteroid-comet-activity-limits/run_all.sh
    label: Reproducible pipeline command order
  - path: findings/code/roman-active-asteroid-comet-activity-limits/RULES.md
    label: Pre-registered frozen cuts (2026-12-12) with dated Amendment 1
  - path: findings/code/roman-active-asteroid-comet-activity-limits/tables_bundle.txt
    label: Bundled summary tables (Channel B/A1 hits, 2025-2026/3I closest approaches, C/2024 R4 control, 720 injections, JUMP_DET benchmark, C4/C5/C6 vetting, crossval, per-object Af*rho limits)
  - path: findings/code/roman-active-asteroid-comet-activity-limits/comet_utils.py
    label: Shared Roman L2 ephemeris, Kepler propagator, WCS polygon, and Af*rho library
  - path: findings/code/roman-active-asteroid-comet-activity-limits/01_channelB_and_A1_sweep.py
    label: Channel B (4,080 SBDB + MPC comets/ISOs) and Channel A1 (Centaurs/MBCs/T_J<2.8) all-program sweep
  - path: findings/code/roman-active-asteroid-comet-activity-limits/02_channelA2_ecliptic_movers.py
    label: Channel A2 JPL sb_ident Roman-L2 sweep and blind 1083 tracklet finder
  - path: findings/code/roman-active-asteroid-comet-activity-limits/02b_build_master_targets.py
    label: Unified master target builder with JPL SBDB dynamical classification
  - path: findings/code/roman-active-asteroid-comet-activity-limits/03_coma_engine.py
    label: Motion-convolved PSF radial growth, tail-wedge, and synthetic 1/r coma injection engine
  - path: findings/code/roman-active-asteroid-comet-activity-limits/04_vet_candidates.py
    label: Off-epoch Roman background-galaxy, Legacy DR10/PS1, persistence, and Skydex vetting suite
  - path: findings/code/roman-active-asteroid-comet-activity-limits/05_jumpdet_and_remaining_check.py
    label: romancal JUMP_DET (0x0004) core-clipping benchmark and 3I/ATLAS closest-approach audit
  - path: findings/code/roman-active-asteroid-comet-activity-limits/06_make_figures_and_tables.py
    label: Figure and summary-table bundler
  repo: null
  data_inputs: Roman public commissioning release L2 _wcs.asdf, L2 _cal.asdf (deleted after stamp extraction), and L4 _cat.parquet across all 53 programs; JPL SBDB & Horizons API; JPL sb_ident API (Roman heliocentric state); MPC CometEls.txt; Legacy Survey DR10 & Pan-STARRS1 static catalogs; isolated Skydex mirror and 58-archive crossval registry.
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs (all 53 in the first public release, 2026-09-14 to 2026-12-08); data processed and served by STScI/MAST. Orbital catalogs and ephemerides: JPL Small-Body Database, JPL Horizons, and the Minor Planet Center.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, first public release (2026-09-14 to 2026-12-08)
  release: First public commissioning release
  usage_rules: Public, non-proprietary STScI S3 data products; read-only public API queries only.
known_check:
  date: '2026-12-13'
  sources:
  - 'JPL SBDB (4,080 comets, 1,136 Centaurs, 3,859 T_J < 2.8 asteroids, 42 known MBCs) and live MPC CometEls.txt (983 rows): verified on blind recovery of C/2024 R4 (PANSTARRS) and 621 known near-ecliptic asteroids via Roman-L2 JPL sb_ident.'
  - 'Isolated Skydex index (30 arcsec cone check on all 17 vetted candidates): matches known asteroid tables in roman-ecliptic-stare-asteroids (Program 1083) and excludes C/2024 R4 (roman-commissioning-comet-activity-candidate, PR 693) from new claims.'
  - 'Multi-archive cross-validation (agy/common/crossval_registry.py across 20 dedicated REST/TAP connectors including Gaia DR4, DESI DR1, NSC DR2, SDSS DR18, Legacy DR10, Pan-STARRS1, NEOWISE, Spitzer, VizieR, and Fink TNS mirror) on 6 benchmark positions.'
  - 'Release-wide predecessor-exposure persistence test (agy/common/latent_check_agy.py) across all 53 programs: 0 FAIL_LATENT exposures among all vetted candidates.'
  result: 'No new confirmed active asteroids or newly active comets beyond the previously published C/2024 R4 (PANSTARRS) positive control (PR 693). Quantitative 5-sigma Af*rho upper limits and Roman L2 JUMP_DET ramp-clipping systematics are reported.'
reported_to: not yet
---

## Evidence
- **Two-channel scope beyond PR 693.** Prior Skydex entry `roman-commissioning-comet-activity-candidate` (PR 693) screened only the 983-row MPC `CometEls.txt` list and reported extended coma on `C/2024 R4 (PANSTARRS)`. Here we exclude `C/2024 R4` from new claims (using it strictly as a blind positive control) and conduct two new searches at Roman's exact Sun-Earth L2 heliocentric state from L2 `_wcs.asdf` `meta.ephemeris`:
  - **Channel B & A1 (all 53 programs, 44 imaging programs, 7,524 WFI_IMAGE visit-boundary rows):** Screened **9,124 objects** — all **4,080 JPL SBDB comets** (4.15x `CometEls.txt`, including **132 comets discovered in 2024–2026** and **2,311 hyperbolic / interstellar objects** such as `3I/ATLAS = C/2025 N1`, `2I/Borisov`, and `1I/'Oumuamua`), live MPC `CometEls.txt` (983 rows), **1,136 Centaurs**, **3,859 cometary-orbit asteroids ($T_J < 2.8$)**, and **42 known active asteroids / main-belt comets (MBCs)**. Exact JPL Horizons + per-detector `s_region` checks yielded **189 exact detector intersections across 15 unique objects**: blind positive control `C/2024 R4` (2/2 exposures), one new comet intersection missed by PR 693 (`P/2019 A6 (Lemmon-PANSTARRS)` in Program 1054 `f062`, undetected at `S/N = -0.5`), confirmations of PR 693's `372P/McNaught`, `52P/Harrington-Abell`, and `P/2024 J1 (PANSTARRS)` (3 exposures), **2 Centaurs** (`(2013 PQ37)` at $r_h = 5.04\text{ au}$ across 7 filters in Program 1020 and `(2025 NE19)` at $r_h = 10.48\text{ au}$ in Program 1086), and **5 bright Jupiter Trojans ($T_J < 2.8$)** (`117447`, `565355`, `558364`, `836534`, `(2012 VN158)`). Zero 2025–2026 comets or interstellar objects intersect any commissioning detector (`C/2025 B2` closest at $1.56^\circ$; `3I/ATLAS = C/2025 N1` closest at $19.01^\circ$ in Program 1093 at $r_h = 12.34\text{ au}$).
  - **Channel A2 (near-ecliptic stares & blind moving tracklets):** Queried JPL `sb_ident` (two-pass, exact Roman `xobs-hel`) across 14 pointing groups in Programs `1020`, `1049`, `1053`, `1060`, `1061`, `1083` (Capricornus $|\beta|=0.03^\circ$), and `1086`, matching **1,862 known asteroid-exposures across 621 unique asteroids** (410 passing catalog C1 isolation & $S/N \ge 15$). Independently ran a blind L4-catalog linear tracklet search across all 120 exposures of Program `1083` Capricornus (8.71M $S/N \ge 15$ detections -> 14,400 non-static transients), recovering **1,336 linear tracklets** (91 known JPL asteroids + 1,245 uncatalogued, 97 passing strict quality cuts $N \ge 5$, RMS $\le 0.20''$, arc $\ge 0.8\text{ hr}$).
- **Motion-convolved PSF pipeline & frozen rules (`RULES.md`, frozen 2026-12-12, Amendment 1 2026-12-13 before unblinding).** For each L2 `_cal.asdf` detector-exposure (deleted immediately after extracting cutouts), we build an empirical local PSF $P_0$ from 15–30 isolated, unsaturated, bright stellar-locus stars ($AB \in [16.5, 22.2]$, $0.85 \le G_{14/4} \le 1.38$), convolve both $P_0$ and every individual control star with the 10x-oversampled sky-plane motion kernel $K_{\vec{v}}$ computed from the local `gwcs` Jacobian, and measure adaptive growth excess ($\Delta G_{\text{mot}}, Z_G$), perpendicular-to-trail width ($\Delta \sigma_\perp, Z_\perp$), four PSF-subtracted residual tail wedges (`anti_solar`, `neg_vel`, `90°-rotated control`, `sunward opposite control`), and core-immune outer-halo surface brightness ($\text{SNR}_{B,\text{excess}}$ outside $r_{\text{in}}$).
- **Controls, blind positive control, and synthetic $1/r$ coma injections:**
  - **Blind positive control `C/2024 R4 (PANSTARRS)`:** Recovered 2/2 exposures (`wfi18` and `wfi16` `f146`) with $\Delta G_{\text{mot}} = +10.06, +8.86$ ($Z_G = +75.4, +71.9$; $Z_\perp = +56.1, +53.2$; core-immune outer halo $+211.4\sigma, +172.7\sigma$) and consistent $Af\rho = 3,394$ and $3,416\text{ cm}$.
  - **Motion-convolved field-star controls:** **8,289** star evaluations yielded **8** C2a false positives (**0.097%**).
  - **Azimuthal wedge controls:** Across 300 clean C1 exposures (177 unique moving objects), median wedge Z-scores are statistically indistinguishable across signal and control directions (`anti_solar` $+1.46$, `neg_vel` $+1.32$, `90°-rotated ctrl` $+1.47$, `sunward ctrl` $+1.60$; $Z \ge 5$ counts: 52, 58, 61, 59).
  - **Synthetic $1/r$ coma injections (`720` trials into real Roman `f146` empty sky):** **0/120 (0.0%)** false positives at $Af\rho = 0\text{ cm}$ ($\Delta G_{\text{med}} = -0.005$); recovery efficiency reaches **70%** at $Af\rho = 1\text{ cm}$ and **100%** at $Af\rho \ge 3\text{ cm}$ for $AB = 23$, **90%** at $3\text{ cm}$ and **100%** at $\ge 10\text{ cm}$ for $AB = 21$, and **100%** at $\ge 30\text{ cm}$ for $AB = 19$ ($r_h = 2.5\text{ au}, \Delta = 2.0\text{ au}$).

## Measured
- **Pixel sample:** 407 target-exposures across 222 unique moving objects processed on 218 unique L2 `_cal.asdf` frames; **300 exposures across 177 unique objects** pass strict pixel-level C1 cuts ($S/N \ge 15$, unsaturated clean core), spanning `139 MBA`, `26 UNCAT`, `3 OMB`, `3 TJN`, `2 APO`, `1 IMB`, `1 MCA`, `1 TNO`, and `1 JFc` (plus 11 undetected Centaur/comet/outer-belt intersections).
- **Adjudication of all 17 top multi-exposure & directed-tail C2 outliers (`candidates_vetted.csv`, `jumpdet_benchmark.csv`):**
  1. **Background-galaxy / static-source overlaps (10/17 vetoed by C4 off-epoch Roman L2 & Legacy DR10):** `665012 (2008 WZ37)` (static galaxy, inter-exposure motion $0.02''$ vs $0.74''$ predicted), `612006 (2007 MG27)`, `404455 (2013 GB111)`, `109198 (2001 QP76)`, `805180 (2016 CY371)`, `TRK1083_6113`, `TRK1083_3865`, `TRK1083_5528`, `192075 (2006 BW101)`, and `630636 (2006 DY188)` all show static background sources within $3''$ in off-epoch Roman L2 frames and/or Legacy DR10.
  2. **`romancal` ramp-fitting `JUMP_DET` (`0x0004`) core suppression on trailed movers (6/17 explained):** Bright trailed inert asteroids (`658 Asteria`, `12697 Verhaeren`, `52128 (4693 P-L)`, `117447 (2005 AX46)`, `3026 Sarastro`, `65372`) have **81.6% to 100.0% of their $r \le 4\text{ px}$ core pixels flagged as `JUMP_DET` (`0x0004`)** (vs **0.0%** for untrailed `C/2024 R4` and **18.4%** for slow `TRK1083_1733`). Suppressing the core slope during multi-accum ramp fitting leaves intact outer PSF wings, producing an artificial isotropic halo ($\Delta G_{\text{mot}} \approx +0.25\text{ to }+0.65$, $Z_G = +9\text{ to }+36\sigma$). Switching to our core-immune outer-halo ratio removes this bias completely (population median $\text{SNR}_{B,\text{excess}} = +0.86\sigma$ vs `C/2024 R4` at $+211.4\sigma, +172.7\sigma$).
  3. **First-exposure visit slew trailing in Program 1086 (1/17 + overlap explained):** Same-exposure field stars in `r0108601001001001006_0001` are severely horizontally trailed ($G_{\text{cat}} = 6.42$), explaining the single-exposure streak on `53514 (2000 AS136)` (and contributing to `109198` and `65372`).
  4. **Predecessor-exposure persistence check (`latent_check_agy.py`):** 0 `FAIL_LATENT` exposures across all 30 vetted detection-exposure pairs (7 `PASS_CLEAN`, 10 `INCOMPLETE_CHECK` where intermediate exposures were outside the visit-boundary timeline; none showed a bright predecessor star within 8 px).
- **5-sigma dust-production ($Af\rho$) upper limits (`per_object_activity_limits.csv`):**
  - **Main-Belt Asteroids (`136` clean MBAs with valid limits):** median **$Af\rho < 1.82\text{ cm}$** (IQR `0.96–3.51 cm`).
  - **Uncatalogued Program 1083 tracklets (`26` clean):** median **$Af\rho < 2.60\text{ cm}$** (`0.73–76.35 cm`, assuming dynamical rate-inferred $r_h, \Delta$).
  - **Outer Main-Belt / Hildas (`3` clean):** median **$Af\rho < 3.24\text{ cm}$** (`2.79–7.09 cm`).
  - **Jupiter Trojans ($T_J < 2.8$, `3` clean):** median **$Af\rho < 8.02\text{ cm}$** (`4.89–10.40 cm`).
  - **Non-R4 comets & Centaurs:** `P/2024 J1` ($< 13.7\text{ cm}$), `52P/Harrington-Abell` ($< 375\text{ cm}$), Centaur `(2025 NE19)` ($< 203\text{ cm}$ in `f106`; undetected).

## Inferred
- No new active asteroid (main-belt comet), active Centaur, or newly active 2024–2026 comet is detected in the searched Roman commissioning frames. For typical main-belt asteroids ($r_h \sim 2.5\text{ au}$, $AB \sim 21\text{--}23$), Roman WFI commissioning exposures already reach dust-production sensitivities ($Af\rho \sim 1\text{--}4\text{ cm}$) comparable to or deeper than dedicated HST/JWST main-belt comet monitoring.
- Crucially, **naive motion-convolved PSF growth curves on standard STScI L2 `_cal.asdf` images suffer a severe systematic false-coma bias for trailed moving objects ($L \gtrsim 3\text{ px}, AB \lesssim 22$)** driven by `romancal` multi-accum `JUMP_DET` (`0x0004`) core suppression. Future Roman Solar System activity pipelines should either disable/re-tune jump detection on moving-object cutouts from L1 ramps or use core-immune outer-halo surface-brightness estimators combined with off-epoch Roman static-sky subtraction.

## Confidence
- End-to-end sensitivity is calibrated directly on real Roman detector backgrounds via 720 synthetic $1/r$ coma injections and validated blind on `C/2024 R4 (PANSTARRS)` (2/2 recovery, 0.6% $Af\rho$ agreement between detectors `wfi18` and `wfi16`).
- Every multi-exposure and directed-tail outlier was checked against off-epoch Roman L2 pixels, Legacy DR10, Pan-STARRS1, `JUMP_DET` DQ bitmaps, same-exposure field-star morphology, and `latent_check_agy.py`.

## Left out
- Pixel measurements were not run on the remaining ~230 single-exposure C1-passing known asteroids in `1086`/`1049`/`1020` outside the packed 218-frame master set, nor on Level-1 uncalibrated ramps (re-fitting ramps with `JUMP_DET` disabled would further sharpen limits for bright $AB < 20$ fast movers).
- Centaur `(2013 PQ37)` ($r_h = 5.04\text{ au}$) fell within 45 px of the `wfi08` detector edge (`OFF_EDGE`) in the selected Program 1020 frames; dedicated edge-clipped photometry was not attempted.
- Uncatalogued tracklet $Af\rho$ limits assume nominal rate-inferred heliocentric distances ($r_h = 2.7, 5.2, 10\text{ au}$). No astrometry or reports were sent to the MPC, TNS, or any external service.

## Open questions
- Re-processing L1 ramps of bright trailed asteroids (e.g., `658 Asteria`, `12697 Verhaeren`, `117447`) with `JUMP_DET` disabled around the moving-object ephemeris would quantify exact flux-loss vs trail-speed curves for `romancal` Solar System calibration.
