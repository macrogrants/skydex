# Pre-Registered Search Protocol & Selection Cuts: Gaia DR4 × Roman Strongly Lensed Quasars

- **Date Frozen (UTC):** 2026-12-13T05:20:00Z (BEFORE unblinding any Gaia DR4 `grav_lens_*` candidates in Roman footprints)
- **Subagent:** `gaia_dr4_lenses` (Subagent 12, `agy` wave)
- **Objective:** Cross-match ESA Gaia DR4's Gravitational Lens catalog (`gaiadr4.grav_lens_component`, `gaiadr4.grav_lens_combination`, `gaiadr4.grav_lens_redshift`, joined to `gaiadr4.gaia_source` and `gaiadr4.qso_candidates`) against all 53 public Nancy Grace Roman Space Telescope commissioning programs (`216.85 deg²` deduplicated; `15,307` WFI pointings) to discover new strongly gravitationally lensed quasars (doubles/quads) and directly detect their foreground red lens galaxies in Roman `0.055"/px` NIR imaging.

---

## 1. Survey Footprint & Control Design

1. **Real Footprint (`REAL`):** All 53 public Roman commissioning programs (`15,307` indexed WFI pointings from `roman_pointings_all.parquet`, covered by 350 search cones in `search_cones_real_and_ctrl.csv`, exact WFI detector/sky footprint verified via `wcsinfo` / L2 `_wcs.asdf` or L3 skycells for survivors).
2. **Primary Extragalactic Sample (`|b| >= 15°`, non-LMC/SMC):** 34 non-dark imaging programs (`66.62 deg²` summed program area) excluding Galactic plane/bulge (`|b| < 15°`) and Magellanic Clouds (`sep(LMC) <= 8°`, `sep(SMC) <= 5°`) to suppress dense stellar-crowding false multiplets. Low-latitude programs are still queried and tallied separately to verify cut behavior.
3. **Empirical Null Control 1 (Displaced Sky Cones, `CTRL_1..CTRL_4`):** 4 Galactic-latitude-matched displaced sets of 350 cones (`search_cones_real_and_ctrl.csv`) queried identically through the Gaia DR4 cuts (Cuts 1–4) to measure background multiplet density and verify zero footprint selection bias.
4. **Empirical Null Control 2 (Confirmed Galactic Binary Stars in Roman):** Gaia DR4 `grav_lens_component` multiplets inside Roman passing Cuts 1–2 but FAILING Cut 3 (`parallax_over_error >= 5.0` OR `pm_sig >= 6.0` on at least one component). A representative sample of these confirmed stellar binaries will be passed through the exact same Roman `0.055"/px` 2D PSF + Sérsic lens-galaxy pipeline to empirically verify our false-positive rejection rate.
5. **Blind Positive Controls (Known Strongly Lensed Quasars in Roman):** Known gravitational lenses from public lens catalogs (e.g., SIMBAD `GravLens`/`LensedQ`, VizieR GraL / Lemon+ / CASTLES / Dawes+, including `SDSS J100201.50+020329.4` in Roman Program 1049 COSMOS and any other known lenses falling inside the 53 Roman programs) will be recovered blind through our Gaia DR4 schema and/or Roman 2D PSF + Sérsic pipeline to validate our cuts and lens-galaxy detection threshold.

---

## 2. Pre-Registered Selection Cuts (Frozen Prior to Unblinding)

Calibrated globally on four famous non-Roman known lenses (`Q0957+561`, `PG1115+080`, `HE0435-1223`, `RXJ1131-1231`), which show:
- `n_components` = 2–5, `flag` = 0, `component_flag` = 0, `n_obs` >= 10
- `is_quasar = True` ONLY on the primary input component (NOT on companion images!)
- `grav_lens_combination.wasserstein_distance` = `0.0093 – 0.1396` (whereas `chi2r` can be 3–57 due to high-S/N differential reddening/microlensing)
- `hesiod_score_mean` = `0.78 – 0.84` when populated (may be `NULL`)

### Cut 1 — Multiplet & Extragalactic Footprint
- System in `gaiadr4.grav_lens_component` with `2 <= n_components <= 6` and `flag == 0`.
- Inside a non-dark Roman `WFI_IMAGE` pointing (initial cone match, refined to exact WFI FOV `<= 0.35°` of a pointing center and verified on L2/L3 pixel WCS for finalists).
- Extragalactic latitude: `|b| >= 15.0°`, `sep(LMC) > 8.0°`, `sep(SMC) > 5.0°`.
- Physical systems deduplicated on sky (`<= 6.0"` clustering) because Gaia DR4 creates separate `lens_source_id` entries when multiple images are in `grav_lens_input_list`.

### Cut 2 — Einstein-Radius Separation & Component Quality
- At least one component pair in the physical system has angular separation `0.30" <= sep <= 6.00"`.
- Both components in the pair have `n_obs >= 10` and `component_flag == 0`.

### Cut 3 — Gaia DR4 Astrometric Star Rejection (Zero Parallax / Zero Proper Motion)
- Join each component via `matched_source_id` to `gaiadr4.gaia_source`.
- Require that BOTH components of the candidate pair are consistent with extragalactic stationary sources:
  - `parallax_over_error < 3.0` (or `NULL`), AND
  - `pm_sig = sqrt((pmra / pmra_error)^2 + (pmdec / pmdec_error)^2) < 4.0` (or `NULL`).
- (Systems with `parallax_over_error >= 5.0` or `pm_sig >= 6.0` are diverted to **Empirical Null Control 2**.)

### Cut 4 — Gaia DR4 Quasar & Spectral Similarity
- At least ONE of the following holds for the candidate pair/system:
  - **(4a)** `gaiadr4.grav_lens_combination` exists for the pair with `flag == 0` and `wasserstein_distance <= 0.18`; OR
  - **(4b)** `hesiod_score_mean >= 0.50` on any component in the system; OR
  - **(4c)** Any component matched in `gaiadr4.qso_candidates` (`classprob_dsc_combmod_quasar >= 0.50`) or `gaiadr4.grav_lens_redshift` (`redshift_qsoc >= 0.30` and `redshift_qsoc_prob >= 0.20`).
- **Priority Ranking for Roman Pixel Inspection:** Rank survivors by (i) presence of `grav_lens_combination` with `wasserstein_distance <= 0.15` AND `hesiod_score_mean >= 0.5` or QSO redshift, (ii) `n_components` (quads/triples prioritized alongside clean doubles), and (iii) availability of multi-band Roman imaging (`>= 2` filters spanning blue `F062/F087/F106` to red `F158/F184/F213`).

### Cut 5 — Roman `0.055"/px` Multi-Band Cutout & 2D PSF + Sérsic Lens-Galaxy Modeling
For every prioritized survivor (and positive/null controls) with Roman L2/L3 imaging:
1. **Multi-band Cutouts:** Extract `6" × 6"` (`~55×55` L2 native `0.11"/px` or `~109×109` L3 `0.055"/px` drizzled) cutouts in all available Roman filters (deleting temporary L2 `_cal.asdf` files immediately after cutout extraction).
2. **2D Image Modeling (Model 1 vs Model 2):**
   - **Model 1 (N-PSF):** `N` empirical/Moffat-Gaussian PSFs (PSF width calibrated on nearby isolated Gaia stars on the same detector/tile) at the component positions.
   - **Model 2 (N-PSF + 2D Sérsic Lens Galaxy):** Adds an elliptical 2D Sérsic profile (`n` bounded `[0.5, 6.0]`, `R_e` bounded `[0.08", 1.5"]`) with centroid constrained to the inter-image / lensing region (within `1.2 × sep` of the image midpoint).
3. **Pass Criteria for Strong-Lens Confirmation:**
   - **Resolved Multi-Image Morphology:** At least 2 distinct point-like components detected at `S/N >= 10` in Roman imaging at the Gaia positions (ruling out Gaia scan-angle artefacts on single galaxies).
   - **Achromaticity / Color Consistency:** Pairwise Roman NIR color difference `|Δ(m_blue - m_red)| <= 0.60 mag` between the lensed images (allowing moderate differential lens-galaxy extinction).
   - **Foreground Lens Galaxy Detection:** `Δχ² = χ²(Model 1) - χ²(Model 2) >= 25.0` (`ΔBIC >= 15`), with a physically plausible extended source (`R_e >= 0.08"`) between/adjacent to the images AND redder than the quasar images (`(m_blue - m_red)_lens > (m_blue - m_red)_QSO + 0.30 mag`), OR a clear extended Einstein-arc/host residual.
   - **Mandatory Persistence Check:** Run `agy/common/latent_check_agy.py` on all L2 exposures used (`PASS`, no saturated predecessor star within 8 px / AB < 18 or 25 px / AB < 13.5 within 120 min).

### Cut 6 — Multi-Archive Novelty & Literature Cross-Validation
- Every surviving candidate is checked against:
  - 58-source registry (`agy/common/crossval_registry.py`),
  - Isolated live Skydex index (`agy/common/skydex_agy.py`),
  - Known gravitational lens catalogs (SIMBAD, NED, VizieR GraL / Lemon+2019,2023 / CASTLES / Dawes+ / Milliquas / Quaia, DESI DR1, SDSS DR18).
- **Reporting Classes:**
  - **Class I (New Strongly Lensed Quasar Candidate):** Passes Cuts 1–5 (including Roman red lens galaxy detection) and is NOT previously reported as a gravitational lens in any queried catalog or Skydex.
  - **Class II (Known Lens / Candidate with Newly Resolved Roman Lens Galaxy or Morphology):** Previously listed as a lens candidate (or Gaia multiplet without resolved lens galaxy) where Roman newly resolves the foreground red lens galaxy or sub-arcsec components.
  - **Class III (Blind Positive Control):** Previously confirmed gravitational lens recovered by our pipeline.
  - **Class IV (Achromatic Quasar Pair / Binary QSO Candidate without Detected Lens Galaxy):** Passes Cuts 1–4 and Roman multi-band achromaticity, but shows no foreground lens galaxy (`Δχ² < 25` or upper limit on `m_lens`).

---

## 3. Amendment Log
- *2026-12-13T05:20:00Z:* Initial protocol frozen prior to unblinding.
