# Pre-Registered Search & Classification Rules — Roman 7–8-Band Metallic (M-Type) Asteroid Search

- **Frozen date (UTC)**: `2026-12-12` (frozen strictly BEFORE extracting or unblinding any asteroid photometry or candidate spectra)
- **Workspace**: `agy/metallic_asteroids/`
- **Programs scoped**: Public Roman Space Telescope commissioning multi-filter imaging ($\ge 5$ filters spanning `F062` through `F184`/`F213`), prioritized by ecliptic latitude (`1020`, `1052`, `1093`, `1083`, `1009`; `1054` evaluated for same-day multi-filter visits).

## 1. Ephemeris & Moving-Object Matching Rules
1. **Observer position**: All asteroid sky positions and rates MUST be computed from Roman's exact Sun–Earth L2 heliocentric state (`meta.ephemeris` from L2 `_wcs.asdf` converted via Sun barycentric state to ICRF heliocentric `(R, V)`), passed via `xobs-hel` to JPL `sb_ident` and JPL Horizons (`-211` / exact per-exposure propagation). Geocentric ephemerides are strictly prohibited.
2. **Per-exposure propagation**: Each asteroid's predicted sky position `(ra_pred, dec_pred)` is propagated to each individual exposure's exact mid-exposure MJD (`mjd_mid`) using JPL Horizons `CENTER='500@-211'` (or `xobs-hel` / linear rate propagation verified to `< 0.15"` over the 2.5–7.7 hr visit span).
3. **Catalogue match radius**: `<= 2.0"` from the propagated per-exposure position (tightened to `<= 1.0"` after verifying empirical astrometric residual distribution on bright known asteroids). Any exposure where a static background source lies within `1.5"` of the asteroid position (verified in other exposures at different times when the asteroid has moved away by `>= 2.0"`) is flagged `BLENDED` and excluded from that filter's flux average.
4. **Intra-filter repeatability & outlier rejection**: Each Program 1020 filter visit has 3 dithered exposures. Within each filter, the median flux is used if `>= 2` clean unblended detections exist; detections flagged with severe PSF failures or `> 3.5 sigma` cosmic-ray spikes relative to sibling exposures in the same filter are rejected. Per `AGENTS_COMMON.md`, `OTHER_BAD_PIXEL` is NOT blindly rejected without measuring its impact.

## 2. Empirical In-Field G2V Solar-Analog Zero-Point Calibration
1. **Solar-analog selection**: In each Roman field-epoch, cross-match Roman L4 stellar sources (isolated, unsaturated `AB > 17.0`, `S/N > 20`, point-like `|sharpness| < 0.15`) against ESA Gaia DR4 (`gaiadr4.gaia_source` / DR3 `astrophysical_parameters`) within `0.5"`. Select solar-analog stars with dereddened $(G_{\rm BP}-G_{\rm RP})_0 \in [0.75, 0.89]$ (or $T_{\rm eff} \in [5600, 5950]\;\text{K}$, $\log g > 4.0$).
2. **Foreground Galactic dust correction**: Because field G2V stars lie behind Milky Way foreground dust while Solar System asteroids lie at $E(B-V) = 0$, deredden each field's median G2V star color using Gaia `ebpminrp_gspphot` (or Schlafly & Finkbeiner 2011 dust curve at Roman pivot wavelengths: $A_\lambda / E(B-V) = [2.62, 1.54, 1.09, 0.78, 0.62, 0.56, 0.43, 0.34]$ for `F062, F087, F106, F129, F146, F158, F184, F213`).
3. **Fallback & cross-check**: Cross-check the empirical field-median G2V colors against the synthetic CALSPEC Solar spectrum convolved with Roman WFI filter passbands (`sun_AB_colors`); require agreement within `0.05 mag` (systematic floor `0.02 mag` added in quadrature to per-band reflectance uncertainties).
4. **Reflectance definition**:
   $$R(f) = 10^{-0.4 \left[(m_{\rm ast}(f) - m_{\rm ast}(f_{\rm ref})) - (m_\odot(f) - m_\odot(f_{\rm ref}))\right]}$$
   normalized such that the continuum linear fit satisfies $R_{\rm fit}(0.620\;\mu\text{m}) \equiv 1.0$.

## 3. Pre-Registered Spectrophotometric & Albedo Classification Cuts
Roman WFI pivot wavelengths: `F062=0.620`, `F087=0.869`, `F106=1.060`, `F129=1.293`, `F146=1.464`, `F158=1.577`, `F184=1.842`, `F213=2.125` µm.

### Quality & Rotational-Phase Cuts (Required for Taxonomic Classification)
- **Filter coverage**: Detected cleanly in **`>= 5` filters**, MUST include **`F062`**, at least one 1 µm band (**`F087` or `F106`**), **`F158`** (or `F129`), and at least one 2 µm band (**`F184` or `F213`**).
- **Photometric S/N**: Median per-band `S/N >= 10` (and `S/N >= 5` in every retained band used for band-depth measurement).
- **Rotational light-curve stability guard**:
  - Total multi-filter visit span `<= 8.0 hours` (all Program 1020 visits are 2.4–7.7 hours; Program 1052 is 1.0 hour).
  - Measure intra-filter flux drift across the 3 dithered exposures (`dm/dt` in mag/hr) and check whether filter ordering is monotonic in wavelength (`F062 -> F213`) or interleaved/random. Any asteroid whose intra-visit light-curve rate extrapolated across the filter-epoch baseline could shift the apparent slope by `> 2.5 %/100 nm` (i.e., `|dm_rot| > 0.15 mag` monotonic trend across the filter sequence) is flagged `ROTATION_RISK` and cannot pass Tier-1 M-type without explicit rotational-phase modeling / multi-epoch check.

### Diagnostic Spectral Metrics
- **Continuum chord (`0.620` to `1.577` µm)**:
  $$R_{\rm cont}(\lambda) = R(0.620) + \frac{R(1.577) - R(0.620)}{1.577 - 0.620}(\lambda - 0.620)$$
- **1 µm silicate band depth ($D_{1\mu\text{m}}$)**: inverse-variance weighted mean depth at `F087` and `F106`:
  $$D_{1\mu\text{m}} = 1 - \left\langle \frac{R(\lambda)}{R_{\rm cont}(\lambda)} \right\rangle_{\lambda \in \{0.869, 1.060\}}$$
- **2 µm pyroxene band depth ($D_{2\mu\text{m}}$)**: depth at `F184` (and cross-checked with `F213`) relative to $R_{\rm cont}(\lambda)$:
  $$D_{2\mu\text{m}} = 1 - \frac{R(1.842)}{R_{\rm cont}(1.842)}$$
- **Spectral slope ($S'$ in % / 100 nm)**: weighted linear least-squares slope of $R(\lambda)/R_{\rm fit}(0.620)$ across `F062, F129, F158, F213` (and verified across all 7 bands for featureless objects).
- **Bus-DeMeo template $\chi^2_\nu$**: fit against 7 canonical DeMeo et al. (2009) mean templates (`S`, `Q`, `V`, `A`, `C`, `Xk/M`, `D`) with free overall amplitude normalization.

### Taxonomic Classification Thresholds
1. **Tier-1 Metallic M-Type (Xk/M) Candidate (Albedo-Confirmed)**:
   - Red featureless slope: $2.0 \le S' \le 12.0\;\%/100\;\text{nm}$ (specifically $2.0 \le S' \le 8.5\;\%/100\;\text{nm}$ for classic M/Xk core analogs; $8.5 < S' \le 12.0$ flagged as ultra-red M/T/D-like)
   - Absent 1 µm silicate band: $D_{1\mu\text{m}} < 0.04$ (4%), and $D_{1\mu\text{m}} - 1\sigma_{D1} < 0.04$
   - Absent 2 µm pyroxene band: $D_{2\mu\text{m}} < 0.04$ (4%), and $D_{2\mu\text{m}} - 1\sigma_{D2} < 0.04$
   - Linear/Xk template preference: $\chi^2_{\nu,\text{Xk/M}} \le 2.5$ AND $\Delta\chi^2 = \min(\chi^2_S, \chi^2_Q, \chi^2_V) - \chi^2_{\text{Xk/M}} \ge 4.0$ (excludes S/Q/V silicates at $\ge 2\sigma$)
   - **Moderate-to-high geometric albedo**: $0.10 \le p_V \le 0.35$ from JPL SBDB / WISE / NEOWISE / AKARI / IRAS (separates metallic M-type from dark primitive P/D-type with $p_V < 0.08$, and from high-albedo enstatite E-type with $p_V > 0.35$).
   - **Pixel & artifact vetting**: PASSES multi-filter L2 `_cal.asdf` stamp inspection (unblended in all filters, moving at exact predicted rate), PASSES `latent_check_agy.py` (no saturated predecessor star within 8 px / 120 min), PASSES rotational stability check.
2. **Tier-2 Spectrophotometric Xk/M-Type Candidate (Albedo Unknown or Borderline)**:
   - Passes ALL spectral, S/N, rotational, and pixel-vetting cuts above, but either lacks a published thermal geometric albedo $p_V$ in JPL SBDB / WISE / NEOWISE (hence spectrally degenerate between metallic M-type and primitive dark P/D-type pending thermal IR or radar follow-up) OR has $0.08 \le p_V < 0.10$ (within $1\sigma$ albedo uncertainty of 0.10).
3. **Comparison / Control Taxonomic Classes**:
   - **S/Q/V-complex (Silicate)**: $D_{1\mu\text{m}} \ge 0.05$ (or $D_{2\mu\text{m}} \ge 0.05$) AND best-fit Bus-DeMeo template $\in \{S, Q, V, A\}$.
   - **C/B-complex (Carbonaceous)**: $S' < 1.5\;\%/100\;\text{nm}$, $D_{1\mu\text{m}} < 0.05$, $D_{2\mu\text{m}} < 0.05$ (and $p_V < 0.10$ where known).
   - **P/D-type (Dark Primitive)**: $S' \ge 2.0\;\%/100\;\text{nm}$, $D_{1\mu\text{m}} < 0.04$, $D_{2\mu\text{m}} < 0.04$, AND $p_V < 0.08$.
   - **E-type (Enstatite)**: featureless neutral-to-red slope AND $p_V > 0.35$.

## 4. Controls, Injections, & Epistemic Standard
- **Positive Controls**: Blind taxonomic recovery of asteroids in the Roman sample with pre-existing SMASSII (`spec_B`), Tholen (`spec_T`), or ESA Gaia DR4 (`gaiadr4.sso_reflectance_spectrum`) classifications; report full confusion matrix!
- **Negative / Null Controls**: (a) Wavelength-shuffled filter labels; (b) Displaced static-sky background stars at offset positions; (c) Known dark P/D-type and C-type asteroids with $p_V < 0.08$ verified to be rejected from Tier-1 M-type.
- **Monte Carlo Synthetic Injections**: Inject `N >= 2,000` synthetic asteroids per class (`M/Xk`, `S`, `Q`, `V`, `C`, `D`, `P`, `E`) drawn from Bus-DeMeo templates + realistic Roman photometric noise (`S/N = 10..100`) + random rotational light-curve amplitudes (`A = 0.0..0.4 mag`, random period `2.5..15 h`, random initial phase) sampled at the exact Roman Program 1020 filter-epoch timestamps, to measure Tier-1 M-type **completeness** and **purity** (false-positive contamination rate from rotated S/C/D types!).
- **Epistemic Honesty**: Optical-to-2.1 µm reflectance + geometric albedo identifies **M-type / Xk-type metallic-core asteroid candidates**. Siderophile enrichment (Fe, Ni, Pt, Au, Ir) is inferred strictly by analogy with iron meteorites and radar-confirmed high-radar-albedo M-types (e.g., 16 Psyche, 216 Kleopatra), NOT directly measured via elemental spectral lines.

## Amendments Log
*(None yet. Any amendment after unblinding must be appended here with UTC timestamp and justification.)*
