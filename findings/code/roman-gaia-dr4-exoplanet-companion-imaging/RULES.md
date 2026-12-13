# Pre-Registered Analysis Rules: Roman × Gaia DR4 Exoplanet & Substellar Companion Vetting

- **Date frozen (UTC):** 2026-12-13T05:30:00Z (frozen BEFORE inspecting any Roman L4 source catalogs or L2 calibrated pixel cutouts for any target).
- **Sample definition (blindly established via `_wcs.asdf` geometry only):**
  - Source catalogs: ESA Gaia DR4 `gaiadr4.gaia_exoplanet_candidates` (9,586 rows; 9,572 unique `source_id`s) and `gaiadr4.vari_planetary_transit` (1,007 rows; 100% subset of `gaia_exoplanet_candidates`). Note: `gaiadr4.astrometric_satellite_detections` (1,200 rows) and `gaiadr4.astrometric_satellite_phys_model` (719 rows) were inspected at the schema level and confirmed to be Solar System minor-planet (asteroid) satellites (`number_mp`, negative `source_id`), not stellar exoplanet hosts, and are therefore excluded from stellar companion vetting.
  - Footprint match: All 53 public Roman Space Telescope commissioning programs (`roman_pointings_all.parquet`, 15,307 pointings), verified via exact L2 `_wcs.asdf` pixel bounds (`0 <= x <= 4087`, `0 <= y <= 4087`) after proper-motion propagation from Gaia J2017.5 to Roman epoch ~2026.9.
  - Verified on-detector sample: **158 unique Gaia DR4 exoplanet/substellar candidates** across **15 Roman programs** and **4,089 imaging exposures** (69 newly reported Gaia DR4 candidates with no `known_system`; 89 known exoplanet systems; 25 `vari_planetary_transit` targets; 8 targets with `F158` and/or `F213` imaging).

---

## Track A: Roman L4 Resolved Sub-Arcsecond Companion & Blend-Impostor Vetting (All 158 Targets)

1. **Multi-exposure L4 neighborhood extraction:**
   - For every target, inspect Roman L4 `_cat.parquet` catalogs across all available exposures (up to 6 dithered/multi-filter exposures per `(target, prog, filt)`).
   - Search radius around the proper-motion-propagated primary position: `0.15" <= rho <= 3.00"` (spanning Roman's sub-arcsecond resolution to Gaia's `~0.7"–2.0"` blend contamination window).
2. **Pre-registered L4 companion detection cuts:**
   - **C1 (Multi-exposure persistence):** Companion candidate must be independently detected in **>= 2 distinct Roman exposures** at consistent sky coordinates (`<= 0.12"` RMS across exposures) AND at different detector pixel positions (dithered, or across distinct visits/filters).
   - **C2 (Significance):** `psf_flux / psf_flux_error >= 10.0` (or `aper02_flux / aper02_flux_error >= 10.0`) in at least 2 exposures.
   - **C3 (Point-source morphology / non-artifact):** Exclude diffraction-spike knots via azimuthal symmetry test (not located within `+-5 deg` of the 6 Roman WFI diffraction spike position angles relative to a saturated primary, or verified via empirical single-star PSF subtraction in Track B). Do NOT blindly reject `OTHER_BAD_PIXEL` (`AGENTS_COMMON.md` lesson); record flags and verify at pixel level.
   - **C4 (Gaia DR4 novelty / blend-impostor classification):**
     - **Category 1 — Sub-arcsecond / Gaia-unresolved companion (`rho < 1.5"` and absent from `gaiadr4.gaia_source` within `0.25"` of the companion position):** Previously unresolved stellar/substellar companion or blend impostor contaminating Gaia's `0.7"–2"` window!
     - **Category 2 — Gaia-resolved close neighbor (`0.5" <= rho <= 3.0"` present in `gaiadr4.gaia_source`):** Check parallax & proper-motion common motion (`|d_pm| <= 3 sigma` or `< 3 mas/yr`) vs background star, and quantify NIR dilution (`Delta_mag_Roman`) for transit-depth bias.
   - **C5 (Mandatory predecessor-exposure persistence check):** Every claimed companion must pass `agy/common/latent_check_agy.py` (`PASS_CLEAN` or `PASS_WITH_DISPERSED_PREDECESSOR_CAVEAT`; any `FAIL_LATENT_ALL_EXPOSURES` is rejected).

---

## Track B: High-Contrast L2 PSF-Subtraction Direct Imaging (`F158` / `F213` + High-Priority `F146` Targets)

1. **Target scope:**
   - All **8 targets** with `F158` and/or `F213` imaging (6 brand-new `Gaia-ASOI-*` astrometric exoplanet candidates + 2 multi-filter `Gaia-TROI-*` hosts), PLUS top-priority unsaturated/nearby `Gaia-ASOI-*` candidates and any Track A companion candidates requiring pixel-level verification.
2. **Empirical Single-Star PSF Library & Subtraction:**
   - For each target detector and filter, build a matched-magnitude empirical PSF reference from **>= 5 Gaia DR4 single stars** on the **same Roman WFI detector** (`RUWE < 1.10`, `ipd_frac_multi_peak == 0`, `|G_ref - G_target| <= 1.5 mag`, isolated with no Gaia neighbor within `4"`).
   - Register target and reference stamps via sub-pixel centroiding / cross-correlation (masking saturated core pixels if `peak > saturation_threshold`), scale PSF flux in an unsaturated annulus (`0.3"–1.2"`), and subtract the median/PCA reference PSF.
   - Derotate/stack across multiple dithered exposures (and compare across filters where available).
3. **Pre-registered PSF-subtraction companion detection cuts:**
   - **P1 (SNR):** Residual peak `S/N >= 5.5` relative to the azimuthal robust scatter (`1.4826 * MAD`) in the same radial annulus (`dr = 1.5 px`), with Student-t small-sample correction at `rho < 0.5"`.
   - **P2 (Multi-exposure / multi-filter confirmation):** Residual peak must persist at the same sky `(RA, Dec)` within `<= 1.0 px` (`0.11"`) in **>= 2 independent dithered exposures** (and/or across >= 2 filters), and must NOT appear in matched empirical single-star control subtractions (target-free null test).
   - **P3 (Synthetic companion injection & 5σ contrast curves):** Inject scaled empirical PSFs at separations `rho = [0.15", 0.25", 0.35", 0.50", 0.75", 1.0", 1.5", 2.0", 3.0"]` and 6 position angles per radius, run through the exact same PSF-subtraction pipeline, and measure the 50% recovery 5σ contrast curve `Delta_mag(rho)` in `F158`, `F213`, and `F146`.
   - **P4 (Blind positive controls):** Run the identical L4 + L2 PSF-subtraction pipeline blindly on **>= 5 known close binaries / known exoplanet-host visual binaries** (`WDS` / `Gaia DR4` close pairs with `0.3" <= rho <= 2.5"`) on the same Roman detectors to verify empirical recovery rate and astrometric/photometric accuracy.

---

## Track C: Gaia DR4 Transiting Exoplanet Ephemeris & In-Transit Recovery (`vari_planetary_transit`)

1. **De-duplication against prior published Skydex entries:**
   - Explicitly exclude transit-recovery claims for any Kepler systems already published in PR #775 (`roman-kepler-transit-recovery-exomoon-limits`) or PR #509.
2. **Focus:**
   - Check all **25 on-detector `vari_planetary_transit` targets** (especially the **5 brand-new `Gaia-TROI-*` candidates** with no `known_system`, plus any non-PR#775 systems) for Roman exposure epochs falling inside the predicted Gaia DR4 transit window (`|phase| <= 0.6 * duration / period`, accounting for propagated ephemeris uncertainty from Gaia DR4 `transit_reference_time` to 2026.9).
   - Pre-registered transit detection cut: differential light curve detrended against >= 10 same-detector comparison stars showing in-transit flux dip `>= 5 sigma` consistent with `transit_depth` and `transit_duration`, with matching null test on out-of-transit comparison stars.

---

## Cross-Validation & Publication Gates
- Query all resolved companions and priority candidates against:
  1. Live Skydex index (`agy/common/skydex_agy.py`)
  2. 58-source public archive registry (`agy/common/crossval_registry.py`: Gaia DR4, 2MASS, WISE/NEOWISE, PS1, Legacy Survey, Euclid, HST, JWST, etc.)
  3. Washington Double Star Catalog (WDS) via VizieR (`B/wds/wds`) and NASA Exoplanet Archive (`pscomppars`)
- Properly distinguish **measured** (astrometry, Δmag, colors, contrast limits) from **inferred** (companion spectral type/mass from evolutionary models, physical boundness vs chance alignment probability).
- Never use `"null result"` in Skydex title; follow exact `agy` credit lines and `<= 95` files / `<= 4 MB` / `<= 150 KB` per `.webp` figure limits.
