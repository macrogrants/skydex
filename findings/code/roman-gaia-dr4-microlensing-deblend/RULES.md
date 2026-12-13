# Pre-Registered Analysis Rules — Gaia DR4 Microlensing & Science Alerts × Roman WFI

- **Date Frozen**: 2026-12-13T05:17:00Z (BEFORE unblinding any Roman pixel images, L3 coadds, or L4 source catalogs for any candidate)
- **Agent**: Subagent 14 (`gaia_dr4_microlens`)
- **Catalogs**:
  - ESA Gaia DR4 `gaiadr4.vari_microlensing` (1,360 rows; 55 cone matches within 0.55° of Roman WFI_IMAGE pointings)
  - ESA Gaia DR4 `gaiadr4.science_alerts` (10,856 rows; 5,900 with `gaia_source` astrometry; 80 cone matches within 0.55° of Roman WFI_IMAGE pointings)
  - Nancy Grace Roman Space Telescope public commissioning release (53 programs; 12,830 `WFI_IMAGE` exposures across 44 imaging programs)

## 1. Geometric Footprint Containment (Pre-Unblinding)
1. Starting from the 0.55° cone matches, identify exact L3 `0.055"/px` sky-cell coadds and L4/L2 exposures covering each Gaia DR4 position using Roman sky-cell naming / WCS footprints.
2. Only sources falling on active Roman silicon with non-zero weight in at least one L3 coadd (and >=10 px from chip/coadd edge) enter the analyzed sample.

## 2. Empirical PSF Model & Single-Star Control Sample
1. For each sky-cell and filter analyzed, select isolated, unsaturated Gaia DR4 stars within the same L3 sky-cell satisfying:
   - `RUWE < 1.10`
   - `ipd_frac_multi_peak == 0`
   - No other Gaia DR4 source within `0.8"`
   - Brightness within `±1.5 mag` of the target (and unsaturated in the Roman coadd)
2. Build a `21×21` px (`1.155" × 1.155"` at `0.055"/px`) empirical PSF by sub-pixel-centering and median-stacking `N >= 15` PSF stars.
3. Hold out an independent set of `N >= 20` matched single-star controls in the same sky-cell/filter and run the exact same 1-PSF vs 2-PSF deblending and second-moment elongation pipeline to calibrate the empirical null distribution of `Δχ²`, `ΔBIC`, and ellipticity.

## 3. Pre-Registered Selection Cuts — Resolved Close Companion / Luminous Lens Candidate
A microlensing event or science alert is classified as a **Resolved Close Companion / Luminous Lens Candidate** if and only if ALL of the following hold:
1. **Statistical significance**: 2-PSF vs 1-PSF improvement `Δχ² > 50` AND `ΔBIC > 30` AND `Δχ²` strictly exceeds the 99.5th percentile (and maximum) of the matched single-star control sample in that filter/sky-cell.
2. **Separation window**:
   - **Close lens–source regime**: `30 mas <= ρ <= 350 mas`
   - **Resolved neighbor/blend regime**: `350 mas < ρ <= 1500 mas` (cataloged separately as resolved ambient/blend stars, distinct from close post-event lens–source separation unless justified by high `μ_rel Δt`).
3. **Multi-filter / independent-data consistency**: Companion separation `ρ` agrees within `25 mas` and position angle `PA` agrees within `20°` across at least **2 independent Roman filters** (or independent L2 exposures), with physically consistent NIR colors (not a single-band cosmic ray, bad pixel, or diffraction spike).
4. **Persistence check**: Passes `agy/common/latent_check_agy.py` (`PASS` across detections; no saturated/bright predecessor star on the same detector/pixel within 120 min).

## 4. Pre-Registered Dark-Lens / Unresolved Upper Limits & Synthetic Injections
1. For microlensing events consistent with a single Roman PSF (failing Cut 3.1), perform 2D synthetic 2-PSF injection-recovery tests using the empirical PSF injected on a grid of:
   - Separation `ρ ∈ {30, 50, 75, 100, 150, 200, 300} mas`
   - Contrast `Δm ∈ {0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0} mag`
   - Random position angles (≥4 PAs per grid point)
2. Report the 90% recovery contrast curve `Δm_90(ρ)` and translate to late-time Roman NIR apparent magnitude limits (and main-sequence lens mass upper limits for long-timescale `t_E > 60 d` dark-lens candidates).

## 5. Blind Positive Controls
1. Inject and recover synthetic binaries (`30–300 mas`) to verify separation (`σ_ρ`), PA (`σ_PA`), and flux ratio (`σ_Δm`) accuracy.
2. Run the same pipeline blind on known Gaia DR4 close double stars (`80–400 mas` or `ipd_frac_multi_peak > 20`) and known Gaia Science Alerts in the same Roman sky-cells to verify recovery rate.

## 6. Archive Cross-Validation & Deduplication
1. Cross-validate all primary targets and candidates via `agy/common/crossval_registry.py` (58-source registry) and `code/skydex/tns_mirror.py` (Fink TNS mirror, including mandatory control `cone 263.03981 73.05540 10 -> AT 2026amvp`).
2. Deduplicate against the live Skydex index via `agy/common/skydex_agy.py`.

## Amendments Log
*(None as of 2026-12-13T05:17:00Z; any post-unblinding amendment will be logged here with timestamp and justification.)*
