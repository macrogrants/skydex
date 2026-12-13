# Pre-Registered Search Rules & Cuts: `gaia_dr4_multiples_orbits`

- **Frozen Date (UTC)**: `2026-12-13T06:45:00Z` (written strictly **before** inspecting any Roman L4 source catalog or L2 pixel data of target stars).
- **Mission**: Direct NIR imaging search for previously unresolved faint companions (brown dwarfs, ultra-cool M/L/T dwarfs, cool white dwarfs, hierarchical tertiary stars) at `0.15"–3.50"` separation around ESA Gaia DR4 dynamical multiple-star and nearby astrometric-accelerator hosts across all 53 Nancy Grace Roman Space Telescope public commissioning programs.

## 1. Host Sample Selection (Gaia DR4 × Roman Commissioning)
1. **Input Gaia DR4 Catalogs**:
   - `gaiadr4.nss_multiple_orbits` (16,681 rows) + `gaiadr4.nss_multiple_orbits_supp` (1,153 rows)
   - `gaiadr4.resolved_pair_orbit` (480 rows; blind positive controls)
   - `gaiadr4.nearest_stars_dynamics` (1,077 rows; 0 in Roman footprints)
   - `gaiadr4.nss_acceleration_astro` with `parallax > 5.0 mas` (`d < 200 pc`)
2. **Epoch Propagation**: Propagate Gaia DR4 J2017.5 positions to the Roman 2026.x exposure MJD using Gaia DR4 `(pmra, pmdec)` before any Roman matching.
3. **Exact Footprint & Quality Cut**:
   - Host must fall on an active Roman WFI detector (`WFI_IMAGE`, `>= 10 px` from detector border) in `>= 2` dithered exposures with available L4 catalogs and/or L2 `_cal.asdf` images.
   - **Discovery Sample**: Hosts with **no** Gaia DR4 secondary source in `gaiadr4.gaia_source` within `0.15"–3.50"` (epoch 2017.5) and **not** already listed in `gaiadr4.nss_resolved_pair` with a secondary in `0.15"–3.50"`.
   - **Blind Positive Control Sample**: Hosts in `gaiadr4.resolved_pair_orbit` or `gaiadr4.nss_resolved_pair` falling on Roman detectors.

## 2. Companion Detection Criteria (Frozen)
1. **Separation Range**: `0.15" <= rho <= 3.50"` from the epoch-propagated host centroid, outside the host saturated-pixel core (`r > r_sat + 2 px`).
2. **Multi-Exposure Consistency**:
   - Detected in `>= 2` independent dithered exposures at the same sky position (`<= 0.15"` sky scatter across dithers), ruling out cosmic rays, hot pixels, and detector-fixed artifacts.
   - For pixel-level empirical PSF subtraction (cutouts `61x61 px` around host using matched-magnitude single-star PSF from `N >= 5` Gaia DR4 `RUWE < 1.1` non-NSS stars on the same detector/exposure): peak residual `SNR >= 7.0` in the median-combined sky-aligned residual image AND `SNR >= 5.0` in at least 2 individual exposures.
   - For multi-exposure L4 catalogue detections (`rho >= 0.35"`): `SNR >= 7.0` in `>= 2` dithered exposures, confirmed at pixel level on L2 `_cal.asdf` cutouts.
3. **Morphology & Spike Veto**:
   - Point-source FWHM within `[0.6, 2.0] × PSF_FWHM` (rejects extended galaxies and broad persistence ghosts).
   - Veto residuals within `±8°` of the 6 Roman WFI diffraction spike position angles unless `SNR >= 12` and confirmed with clean point-source radial profile or second filter.

## 3. Controls & Sensitivity Calibration
1. **Empirical Single-Star PSF Controls**: Matched-magnitude (`|ΔG| < 0.5`), same-detector Gaia DR4 single stars (`RUWE < 1.1`, not in any NSS table) run through the identical PSF-subtraction pipeline to measure empirical false-positive rate (FPR).
2. **Displaced-Sky Chance-Alignment Controls**: 20 random sky positions (`15"–60"` offset on the same detector) per host to measure local background surface density `Σ_bg(<= m_comp)` and compute `P_chance = 1 - exp(-π rho^2 Σ_bg)`.
3. **Synthetic Companion Injections**: Empirical single-star PSF injected into single-star controls across `rho in {0.15, 0.25, 0.4, 0.6, 1.0, 1.5, 2.5, 3.5}"` and `Δmag in {1..9}` to derive 5σ/7σ contrast curves and completeness.
4. **Blind Positive Controls**: Known Gaia-resolved pairs (`resolved_pair_orbit` / `nss_resolved_pair`) processed blindly through the same pipeline.

## 4. Mandatory Confirmation & Vetting Gates
1. **Predecessor-Exposure Persistence Check**: Run `agy/common/latent_check_agy.py` on all candidate detection-exposure pairs. Reject `FAIL_LATENT_ALL_EXPOSURES` or exposures 2+3-only slew latents.
2. **Common Proper Motion (CPM) & Archival Epoch Check**: Compare Roman 2026.x companion position against PS1/Legacy/2MASS/WISE/HST/Euclid archival epochs + Gaia DR4 proper motion. Reject confirmed stationary background stars.
3. **Dynamical & Photometric Plausibility**: Compute `M_filt`, NIR color (if multi-band), projected separation `a_proj = rho / plx`, and dynamical mass consistency with Gaia DR4 astrometric acceleration (`a_astro` vs `G M_comp / a_proj^2`).
4. **Archive & Skydex Dedup**: Cross-validate via 58-source registry (`agy/common/crossval_registry.py`), WDS (`B/wds/wds`), Gaia DR4 `nss_resolved_pair`, and live Skydex index (`agy/common/skydex_agy.py`).

## 5. Candidate Tier Definitions
- **Tier 1 (High-Confidence New Companion Candidate)**: Passes all imaging, PSF, and persistence gates; `P_chance < 0.01`; dynamically & photometrically plausible at host distance; CPM confirmed or stationary background ruled out by archival epoch; novel in WDS/Gaia/SIMBAD/Skydex.
- **Tier 2 (Strong Companion Candidate — Needs 2nd-Epoch CPM)**: Passes all imaging, PSF, and persistence gates; `P_chance < 0.05`; photometrically & dynamically plausible; archival epochs too shallow for CPM test; novel.
- **Tier 3 (Probable Background / Rejected)**: `P_chance >= 0.05`, stationary background confirmed, extended galaxy, or PSF/persistence artifact.

## Amendments Log
- *(None as of 2026-12-13T06:45:00Z.)*
