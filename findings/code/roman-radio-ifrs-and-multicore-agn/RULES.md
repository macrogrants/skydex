# Pre-Registered Search Protocol — Wave A3 (`radio_roman_ifrs`)

**Status:** FROZEN before unblinding any Roman WFI pixels or L4 source catalogs.
**Timestamp (UTC):** 2026-12-13T20:42:00Z
**Scope:** Multi-wavelength cross-match of VLASS (3 GHz), ASKAP RACS-low (888 MHz) / RACS-mid (1368 MHz), and LOFAR LoTSS DR2 (144 MHz) against all extragalactic Roman Space Telescope WFI public imaging programs.

---

## 1. Extragalactic Roman Footprint
- Source index: `work/transients/followup/CT1_third_roman_visits.csv` (`exposure_type == "WFI_IMAGE"`).
- Extragalactic sky cut: $|b| > 15^\circ$, excluding Magellanic Cloud cores ($d_{\rm LMC} > 4^\circ$, $d_{\rm SMC} > 3^\circ$).
- Yields **29 extragalactic programs**, **3,388 WFI_IMAGE exposures**, grouped into **85 distinct sky fields** (`work/roman_extragal_fields.csv`).
- Known Galactic/stellar-cluster targets at $|b| > 15^\circ$ (e.g., Orion `F46`, M13 `F49`) are explicitly flagged and excluded from extragalactic IFRS/AGN claims unless confirmed extragalactic.
- Priority is given to multi-band fields with both optical (`F062`/`F087`) and red NIR (`F158`/`F184`/`F213`) Roman coverage, plus red-only fields (`F01`, etc.) paired with deep external optical limits (Legacy DR10 / PS1).

## 2. Public Radio Catalogs & Quality Cuts
1. **VLASS Epoch 1 Quick Look (3.0 GHz, 2.5" beam, Dec > -40°):**
   - Source: VizieR CfA `J/ApJS/255/30/comp`.
   - Cuts: `Duplicate_flag < 2`, `Quality_flag == 0` (when present), `Ftot >= 2.0 mJy` (or `Fpeak >= 1.5 mJy`), compact (`DCMaj < 3.0"` or `Ftot / Fpeak < 2.0`).
   - Roman match radius: `1.5"` (tight astrometry; also record up to `2.5"` for extended/offset diagnostics).
2. **LOFAR LoTSS DR2 (144 MHz, 6" beam, Northern sky):**
   - Source: ASTRON VO TAP `lotss_dr2.main_sources`.
   - Cuts: `total_flux >= 5.0 mJy`, compact (`maj < 10.0"`, `total_flux / peak_flux < 2.0`, `s_code == 'S'`).
   - Roman match radius: `2.5"`.
3. **ASKAP RACS-mid (1368 MHz, ~9" beam) & RACS-low DR1 (888 MHz, ~15" beam):**
   - Source: CSIRO CASDA TAP `AS110.racs_mid_sources_v01` and `AS110.racs_dr1_sources_galacticcut_v2021_08_v02`.
   - Cuts: `total_flux_source >= 5.0 mJy`, compact (`maj_axis < 18.0"`, `total_flux_source / peak_flux < 2.0`).
   - Roman match radius: `2.5"` (RACS-mid) / `3.0"` (RACS-low).
4. **Multi-Frequency Radio Merging:**
   - Merge radio detections across VLASS / RACS-mid / RACS-low / LoTSS within `3.0"` (anchoring astrometry to VLASS > LoTSS > RACS-mid > RACS-low).
   - Compute two-point radio spectral index $\alpha = \ln(S_2/S_1)/\ln(\nu_2/\nu_1)$ ($S_\nu \propto \nu^\alpha$) whenever $\ge 2$ frequencies are detected.

## 3. Null Controls & Blind Positive Controls (Frozen Prior to Unblinding)
- **4× Displaced-Sky Null Controls:**
  - For every radio source falling inside a Roman WFI detector footprint, generate 4 shifted sky positions at $(\Delta\mathrm{RA}\cos\delta, \Delta\mathrm{Dec}) = (+30'', 0), (-30'', 0), (0, +30''), (0, -30'')$.
  - Run the identical Roman L4 matching and Channel 1 / Channel 2 cuts on the 4× displaced positions to empirically calibrate the chance-alignment probability $P_{\rm chance}(r, m_{\rm NIR})$ inside `1.0"`, `1.5"`, `2.0"`, `2.5"`, and `3.0"` radii, and the expected false-positive rate.
- **Blind Positive Controls:**
  - Known bright VLASS / LoTSS / RACS radio galaxies and quasars inside Roman fields (e.g., COSMOS `1049`, ELAIS-N1 `1009`, EDFS `1062`, `1020`, `1023`, `1084`) must be recovered automatically with astrometric residuals consistent with the radio beam (`< 0.5"` for VLASS) and verified Roman NIR photometry.

## 4. Channel 1 — Optically Dark / Infrared-Faint Radio Sources (IFRS) & High-$z$ Obscured Radio Galaxies
A radio source passes Channel 1 if ALL of the following hold:
1. Compact radio source (`S_3GHz >= 2.0 mJy`, or `S_1368/888MHz >= 5.0 mJy`, or `S_144MHz >= 10.0 mJy`).
2. High radio-to-NIR flux ratio: $S_{\rm radio} / S_{\rm NIR} \ge 500$ (measured using Roman `F158`, `F184`, or `F213` Kron/aperture flux density).
3. Optically dark / extreme dropout:
   - **Zero** Gaia DR4 counterpart within `2.0"`.
   - **Undetected** in Roman `F062` (or `F062 > 25.0 AB` with red color `F062 - F158 > 3.0 mag`), AND undetected in Legacy DR10 / Pan-STARRS1 / SkyMapper optical catalogs (`r/i > 23.5 AB`).
4. **Roman NIR detection:** Detected at $\mathrm{S/N} \ge 7$ in Roman `F158`, `F184`, or `F213` in at least 2 independent exposures (or $\ge 2$ red bands) within the radio search radius (`<= 1.5"` for VLASS, `<= 2.5"` for LoTSS/RACS-mid, `<= 3.0"` for RACS-low).
5. **Artifact & Persistence Rejection:** `PASS_CLEAN` from `agy/common/latent_check_agy.py` across all preceding exposures within 120 min; visually verified in L2 `_cal.asdf` pixel cutouts (no cosmic rays, diffraction spikes, or edge artifacts).
6. **Statistical Significance:** Empirical displaced-sky $P_{\rm chance} < 0.05$ (gold tier: $P_{\rm chance} < 0.01$).

## 5. Channel 2 — Sub-Arcsecond Multi-Core Radio-Loud AGN / Lensed Radio Candidates
A radio source passes Channel 2 if ALL of the following hold:
1. Compact radio source with multi-band Roman coverage ($\ge 2$ filters including at least one red NIR band).
2. Multi-component morphology at `0.25"–2.0"` separation inside the radio error circle:
   - Either $\ge 2$ Roman L4 components within `0.25"–2.0"` of each other and inside the radio error circle, OR
   - Single L4 source showing significant sub-arcsecond dual-core residual ($\Delta\chi^2$ improvement and secondary component $\mathrm{S/N} \ge 8$) when fit with an empirical same-detector PSF + 2D Sérsic / dual-PSF model.
3. Empirical same-detector PSF constructed from $\ge 10$ isolated high-S/N stars on the same WFI detector and exposure; fit dual-PSF and PSF+Sérsic models across available bands to measure separation $\theta$, PA, flux ratio, and inter-band color difference $\Delta c$.
4. **Artifact & Novelty Rejection:** `PASS_CLEAN` from `latent_check_agy.py`; zero duplication against live Skydex (`skydex_agy.py`) and 58-archive cross-validation (`crossval_registry.py`).

## 6. External Cross-Validation & Disk Hygiene
- Every surviving candidate is cross-validated with `agy/common/crossval_registry.py` (58 archives) and `agy/common/skydex_agy.py`.
- All temporary L2 `_cal.asdf` files are deleted immediately after cutout extraction; total disk usage inside `./` is maintained strictly `< 1.5 GB`.
