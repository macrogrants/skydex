# Pre-Registered Search & Vetting Rules (`agy/bh_remnants/work/RULES.md`)

- **Frozen Date (UTC)**: `2026-12-12T12:18:00Z` (written and frozen **before** running any Roman × Gaia DR4 cross-match query or inspecting any candidate).
- **Scope**: All 53 public Nancy Grace Roman Space Telescope WFI commissioning programs (`3` dark-frame calibration programs `1025, 1039, 1051` excluded from sky area by construction; `50` sky-pointing programs spanning `~209 deg²` union sky area across all imaging, slitless grism/prism, and WFSC/LOLO visits) cross-matched against ESA Gaia DR4 (`gaiadr4`).
- **Blind Positive Controls (Never Re-Claimed as New)**:
  1. `Gaia DR4 4829970416919005824` (Skydex `roman-dark-remnant-4829970416919005824`, Roman `P1062`, `P = 144.21 d`, `M2 ≈ 1.31–1.47 M_sun`, Shahaf Class III `AMRF = 0.894`) — blind positive control for Channel B (`Tier-1-NS` / Chandrasekhar-boundary dark remnant).
  2. `Gaia DR4 4677316352822404864` (Skydex `roman-dark-wd-4677316352822404864`, Roman `P1024`, `P = 478.46 d`, `M2 ≈ 0.97–1.12 M_sun`, Shahaf Class III dark WD) — blind positive control for Channel B (`Tier-1-WD`).
  3. `Gaia DR4 1440791069146031104` (Skydex `roman-wd-m6-binary-1440791069146031104`, Roman `P1042/1015/1012`, `0.643"` resolved DA WD + M6V binary) — reference pixel-resolution benchmark.

---

## 1. Exact Footprint Definition & Empirical Controls

1. **Footprint Geometry (`Cut F0`)**:
   - The 18-detector WFI focal-plane polygon layout is measured directly from the 18 `_wcs.asdf` `s_region` polygons of `P1062` (`r0106201001001001001_0001`, `f062`) relative to the `WFI01` reference pointing `(ra_ref, dec_ref, roll_ref)` and verified on `P1049` (`< 0.65"` worst corner error across all 18 detectors).
   - Every Gaia DR4 candidate's J2017.5 coordinates are proper-motion propagated to `J2026.80` (`Δt = +9.30 yr`; when proper motion is unmeasured, J2017.5 coordinates are used) and tested for exact convex-quadrilateral inclusion (`margin >= 0.0"`) inside at least one active detector of a non-dark Roman exposure.
2. **4× Galactic-Latitude-Matched Displaced Control Footprints (`CTRL_1..4`)**:
   - Every Roman sky pointing center `(l, b)` is shifted in Galactic longitude by `Δl ∈ {+20°, -20°, +35°, -35°}` at **identical Galactic latitude `b`**, preserving the exact 18-detector WFI polygon geometry and roll angle at each displaced pointing.
   - All Gaia DR4 catalog cuts (`F0`, `A1..A2`, `B1..B4`, `C1..C3`, `D1..D3`) are executed identically on `REAL` and on `CTRL_1..4` (giving a `4×` sky-area empirical expectation and per-cut real-vs-control yield table).
3. **Matched Single-Star & Luminous-Binary Roman Pixel Controls**:
   - For every survivor advancing to Roman pixel analysis, `>= 5` isolated field single stars (`RUWE < 1.15`, not in any Gaia NSS table, matched within `±0.8 mag` on the same Roman detector/skycell) and luminous Class I astrometric binaries (`AMRF < 0.42`) in the same Roman program are run through the identical PSF-shape, 2-PSF fit, and synthetic companion-injection contrast pipeline.

---

## 2. Four Pre-Registered Search Channels & Cut Hierarchy

### Channel A (`BH_CAT`): Official Gaia DR4 Dormant Black-Hole Table (`gaiadr4.bh_two_body_orbit`, 126 all-sky rows)
- **Cut A1**: Inside an active Roman WFI detector polygon (`Cut F0`), with `refute_reason IS NULL` (not refuted by DPAC) and `confidence_level >= 1`.
- **Cut A2**: Passes Roman pixel blend/triple exclusion (`Section 3`) and 56-archive X-ray/radio/UV/optical/IR cross-validation (`Section 4`).

### Channel B (`ASTRO_CLASS3`): Shahaf+2019 Class III Astrometric & Astro-Spectroscopic Orbits (`gaiadr4.nss_two_body_orbit` + `nss_two_body_orbit_supp` LEFT JOIN `nss_masses` + `nss_masses_supp`)
- **Cut B1 (Astrometric Orbit & VIM Veto)**:
  - Has fitted astrometric photocenter orbit (`semi_major_axis > 0` or Thiele-Innes `A, B, F, G` populated).
  - Not a Variability-Induced Mover (`source_id NOT IN gaiadr4.nss_vim_fl`).
- **Cut B2 (Astrometric Quality, Period Baseline & Blend Hygiene)**:
  - `parallax > 0.20 mas` (`d < 5.0 kpc`) and `parallax / parallax_error >= 5.0`.
  - Photocenter semi-major axis `a0 / sigma_a0 >= 5.0` and `significance >= 10.0`.
  - `astrometric_n_good_obs_al >= 150`, `gof < 5.0`, `tuwe < 2.0` (where non-null), `eccentricity < 0.90`.
  - `period <= 2000.0 d` (`<= 1.06×` the ~5.16 yr Gaia DR4 baseline; unconstrained `P > 2000 d` orbits are diverted to long-period review and cannot enter Tier-1).
  - `gaiadr4.gaia_source` blend hygiene: `ipd_frac_multi_peak <= 10`, `ipd_gof_harmonic_amplitude <= 0.15`.
- **Cut B3 (Primary Host Mass `M1` & Evolutionary State)**:
  - `M1` taken from `nss_masses.m1` (or `nss_masses_supp.m1`) when populated; when `NULL`, derived from dereddened Gaia `ap_xp` (`teff_gspphot`, `logg_gspphot`, `mg0`) using the Pecaut & Mamajek dwarf sequence (for `logg >= 3.8` or main-sequence CMD) or `0.60 ± 0.15 M_sun` on the white-dwarf cooling track (`M_G0 > 9.5, (BP-RP)_0 < 1.2`) or `0.47 ± 0.05 M_sun` on the hot-subdwarf locus (`M_G0 ∈ [3.0, 6.0], (BP-RP)_0 < -0.1`), and `1.00 ± 0.30 M_sun` for evolved giants (`logg < 3.8` and `M_G0 < 3.5` at `(BP-RP)_0 > 0.7`, flagged `GIANT_HOST_UV_CHECK_REQUIRED`).
- **Cut B4 (Shahaf+2019 Class III Triple-Exclusion Gate & Mass Tiers)**:
  - Direct Keplerian computation of `AMRF = (a0 / plx) * M1^(-1/3) * (P / 365.25 d)^(-2/3)` and dark-companion `M2` evaluated **both** at raw DR4 parallax `plx_raw` and zero-point-corrected parallax `plx_zp = plx_raw + 0.025 mas`.
  - Primary-specific Class II equal-mass MS+MS hierarchical-triple ceiling `AMRF_Class_II_max(M1, M_G0)` computed using the observed dereddened `M_G0`.
  - **Pass Cut B4 (`Class III`)**: `AMRF_zp > AMRF_Class_II_max(M1, M_G0)` AND `20,000`-draw Monte Carlo `P(AMRF > AMRF_Class_II_max)_zp >= 0.68` (`>= 1σ` above triple ceiling) AND `M2_zp >= 0.90 M_sun` (or `M2_zp >= 1.35 M_sun` for the primary NS/BH search).
  - Pre-registered mass regimes (classified by `M2_zp` and `3σ` Gaia-only floor `M2_p00135_zp`):
    - **`Tier-1-BH` (Dormant Stellar-Mass Black Hole Candidate)**: `M2_zp >= 2.50 M_sun` (labelled *high-confidence BH* only if `3σ` floor `M2_3sig_zp >= 2.00 M_sun`; otherwise *mass-gap / BH-or-NS candidate*).
    - **`Tier-1-NS` (Neutron Star / Mass-Gap / Chandrasekhar-Boundary Remnant Candidate)**: `1.35 M_sun <= M2_zp < 2.50 M_sun` (explicitly reporting whether `M2_3sig_zp >= 1.38 M_sun` or whether ultra-massive ONe WD remains allowed at `1–3σ`).
    - **`Tier-1-WD` (Ultra-Massive Dark White Dwarf Candidate)**: `0.90 M_sun <= M2_zp < 1.35 M_sun` passing strict Class III (`AMRF_zp > AMRF_Class_II_max`).
- **Sub-Channel `B-SB1` (Pure Spectroscopic / Combined SB1 High Mass Function)**:
  - Inside `Cut F0`, `semi_amplitude_primary > 0`, `rv_n_good_obs_primary >= 15`, `semi_amplitude_primary / semi_amplitude_primary_error >= 8.0`, `eccentricity < 0.90`, `period <= 2000 d`, not `SB2` (`semi_amplitude_secondary IS NULL`), with spectroscopic mass function `f_spec(M) >= 0.50 M_sun` (requiring `M2_min >= 1.35 M_sun` for `M1 >= 0.80 M_sun`).

### Channel C (`ACCEL_DARK`): Nonlinear Astrometric Accelerators (`gaiadr4.nss_acceleration_astro`)
- **Cut C1**: Inside `Cut F0`, `source_id NOT IN gaiadr4.nss_vim_fl`, `blended = 0`, `tuwe < 1.8` (where populated), `parallax >= 1.0 mas` (`d <= 1.0 kpc`), `parallax / parallax_error >= 10.0`.
- **Cut C2**: Acceleration significance `SNR_accel = hypot(accel_ra, accel_dec) / sigma_accel >= 10.0`.
- **Cut C3 (Conservative `P >= 5.16 yr` Minimum Mass Limit)**: Using `a_perp = |accel| / plx` (`AU/yr^2`) and minimum unclosed period `P_min = 5.16 yr`, the physical Newton+Kepler minimum companion mass `M2_min_accel` satisfying `G * M2 / [(M1 + M2) * (P_min)^2]^(2/3) >= a_perp / (4 pi^2)^(2/3)` exceeds **`1.35 M_sun`**, AND no luminous companion of that mass is present in Roman `0.055"/px` imaging or multi-band SED.

### Channel D (`ELLIPSOIDAL_COMPACT`): Flux-Corrected Ellipsoidal Compact Companions (`gaiadr4.vari_compact_companion`)
- **Cut D1**: Inside `Cut F0`, `source_id NOT IN gaiadr4.nss_vim_fl`, `parallax / parallax_error >= 5.0` in `gaia_source`, `ipd_frac_multi_peak <= 10`.
- **Cut D2 (Gomel+2021 Flux-Amplitude Correction)**: Convert `harmonic_model_params_g` from magnitude harmonics to relative-flux harmonics (`F/F0 = 10^(-0.4 dm)`) and rescale `mod_min_mass_ratio` and `mod_min_mass_ratio_one_sigma` by `(a2_flux / a2_mag)` (the exact DR4 magnitude-to-flux fix). Require flux-corrected `q_min_flux >= 1.20` AND `q_min_1sigma_flux > 1.00`.
- **Cut D3 (Contact-Binary & Eclipse Veto)**: Reject contact W UMa (`EW`) / eclipsing binaries where `P < P_roche_min(R1, M1)` (`fill_factor > 1`), strong odd-harmonic or primary/secondary eclipse depth asymmetry indicates grazing eclipses, or VSX/TESS/ZTF/Roman light curves classify the source as a luminous eclipsing binary.

---

## 3. Transit-Level Astrometry Audit & Roman Pixel / SED Vetting Gates (Applied to Survivors)

1. **Gate V1 (Raw Gaia DR4 Epoch Astrometry Audit)**:
   - Retrieve raw along-scan transits from ESA Gaia DR4 (`EpochAstrometryGoldenSample` via CDN77 or `data-server/data` `EPOCH_ASTROMETRY`; if unavailable for non-Golden-Sample sources, document explicitly and run full covariance Monte Carlo + scan-angle harmonic diagnostics).
   - When raw transits exist: require blind 12-param Thiele-Innes refit `rchi2 <= 2.0`, Powell vs Nelder-Mead agreement `< 2%` in `(P, a0)`, contiguous 5-fold cross-validation `CV_5p / CV_12p >= 2.0` and `CV_scan9 / CV_12p >= 2.0`, split-half RMS ratio `<= 2.5`, and 200-trial cadence-preserving shuffle null `p <= 0.02`.
2. **Gate V2 (Roman WFI `0.055"/px`–`0.11"/px` Pixel Inspection, Synthetic Injections & Latent Check)**:
   - Extract calibrated Roman pixel cutouts across all available filters (L3 `0.055"/px` skycells and/or L2 `0.11"/px` exposures) and L4 PSF/aperture photometry.
   - Measure PSF FWHM, ellipticity, 1-PSF vs 2-PSF `Δχ²` calibrated against `>= 5` matched isolated single stars on the same detector/skycell, and `5σ` synthetic-companion injection contrast curves `Δm_5σ(r)` from `r = 0.11"` to `2.00"`.
   - Veto any system whose astrometric wobble or colour is explained by a resolved visual blend within `1.5"` (any close neighbour detected is also tested with `agy/common/latent_check_agy.py` for predecessor-exposure persistence and checked for common proper motion).
3. **Gate V3 (UV-to-Mid-IR Multi-Band SED Luminous-Companion & Triple Exclusion)**:
   - Assemble full `0.15–4.6 μm` SED (`GALEX` + `SkyMapper/SDSS/PS1/Legacy/NSC` + `Gaia DR4` + `Roman WFI` + `2MASS/VHS` + `AllWISE/CatWISE/NEOWISE`).
   - Require single-star photosphere consistency (`L2 = 0`) and formal rejection (`Δχ² >= +25`) of a luminous MS companion of mass `M2` and of an equal-mass `0.5 M2 + 0.5 M2` MS+MS inner binary (plus UV hot-companion exclusion for giant hosts).

---

## 4. Multi-Archive Cross-Validation & Skydex Novelty Gate

- **Gate V4 (56-Archive Cross-Validation & Skydex Dedup)**:
  - Run `agy/common/crossval_registry.py --csv <survivors.csv> --out agy/bh_remnants/work/crossval` across all 56 registered public archives (Chandra, XMM-Newton, eROSITA DR1, HEASARC X-ray; VLASS, FIRST, NVSS, SUMSS, LoTSS, RACS/CASDA radio; GALEX UV; DESI DR1, SDSS DR18, PS1, SkyMapper DR4, Legacy Survey, NSC DR2 optical/spectra; 2MASS, AllWISE, NEOWISE 10-yr time series, Spitzer SEIP, Euclid IR; ZTF/ALeRCE, Fink/LSST, ANTARES, Fink TNS mirror, AAVSO VSX, ASAS-SN variability; SIMBAD, NED, OpenAlex/arXiv literature).
  - Run `agy/common/skydex_agy.py csv <survivors.csv> --radius 30` against the refreshed 560-finding Skydex index. Any object already published on Skydex (including the blind positive controls `4829970416919005824` and `4677316352822404864` or all-sky Gaia DR4 entries that lacked Roman imaging) is explicitly identified and credited; never re-claimed as an uncredited new discovery.

---

## Amendments Log
- None at freeze time (`2026-12-12T12:18:00Z`). Any post-unblinding addition or modification will be dated and appended below with its exact rationale.
