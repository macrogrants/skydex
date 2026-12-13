# Pre-Registered Selection Rules & Vetting Protocol (`agy/sn_untouched`)

- **Frozen UTC**: `2026-12-12T12:23:30Z`
- **Status**: Frozen **BEFORE** downloading or inspecting any candidate comparisons in our untouched extragalactic search fields (`F1_1028`, `F2_1013_1016`, `F3_1033_1034`, `F4_PFAC_EARLY`).
- **Scope**: Multi-epoch supernova and extragalactic transient search across four untouched high-latitude Roman WFI commissioning field groups:
  1. **`F1_1028`**: Program `1028` high-latitude extragalactic pointings:
     - `F1A_229p72` (`RA ~ 229.30°`, `Dec +71.84°`, `b = +41°`): `2026-10-20/21` (`F129`, 12 evenly spaced 600.9 s exposures spanning the 14.1-hr `0.57°` roll drift; all 72 exposures available for light-curve extraction) vs `2026-12-04` (`F146`, 3 x 120.2 s exposures; 44.7-day baseline).
     - `F1B_NEP_268p65` (`RA ~ 268.23°`, `Dec +64.78°`, `b = +30°`): `2026-11-28/29` (`F146`, 12 x 600.9 s exposures) cross-matched against `1034` (`2026-10-01` `F146`) and `1033` (`2026-10-14..30` `F146`; 58.3-day same-filter `F146` baseline).
     - `F1C_PFAC_1028` (`RA ~ 263.3–264.4°`, `Dec +73.1°`, `b = +31°`): `2026-10-05` (`F146`, 2 exps), `2026-10-29/30` (`F129`, 6 x 600.9 s exps), `2026-11-05` (`F129`, 8 x 600.9 s exps), combined with `F4_PFAC_EARLY`.
  2. **`F2_1013_1016`**: Programs `1013 + 1016` (`RA ~ 204.95°`, `Dec +70.35°`, `b = +46°`; 30.77-day `F158` baseline across `2026-11-01`, `2026-11-08`, and `2026-12-01`, plus subfield `F2B` at `RA ~ 140.9°`, `Dec +81.84°` across `2026-11-01` and `2026-11-08`).
  3. **`F3_1033_1034`**: Programs `1033 + 1034` (`RA ~ 268.98°`, `Dec +65.26°`, `b = +30°`; 36.65-day `F146` baseline across `2026-10-01`, `10-14`, `10-18`, `10-22`, `10-30`, and `11-07`, plus `1028` `11-28/29` extension to 58.3 days).
  4. **`F4_PFAC_EARLY`**: Programs `1031 + 1035 + 1036 + 1037` (`WFI_WFSC` in-focus `IM_135_8` L2 exposures starting `2026-09-14` MJD `61297.32` — 17.0 days before Program `1084` — through `2026-12-07` MJD `61381.20`, 83.9-day baseline, plus all 8 filters `F062..F213` on `2026-10-15/16` in `1036`, plus `1028` and `1033` PFAC visits, cross-matched against `1084` L4 epochs).

---

## 1. Per-Exposure Detection Quality Rules (`D1`–`D5`)
1. **`D1` Signal-to-Noise**:
   - L4 catalogs: `psf_flux / psf_flux_err >= 5.5` AND `aper02_flux / aper02_flux_err >= 3.5`.
   - L2 direct pixel extraction (`1035` / `1031` in-focus `IM_135_8` exposures): local matched-PSF peak `S/N >= 5.5` AND `r = 2.0 px` (`0.22"`) background-subtracted aperture `S/N >= 4.0`.
2. **`D2` Data-Quality Bit Discipline (`AGENTS_COMMON.md` lesson)**:
   - Reject **ONLY** `DO_NOT_USE` (bit 0 = `1`) and `SATURATED` (bit 1 = `2`) at catalog association stage (`(image_flags & 3) == 0`).
   - Do **NOT** cut `OTHER_BAD_PIXEL` (bit 30), `JUMP_DET` (bit 2), `WARM` (bit 12), or `LOW_QE` (bit 13) during candidate generation; explicitly measure flag rates and costs on field stars and positive controls, and defer pixel-defect rejection to detector-shift (`C2`) and L2 pixel-level verification (`V5`).
3. **`D3` Detector Edge Margin**: `8.0 <= x <= 4079.0` and `8.0 <= y <= 4079.0` (on the `4088 x 4088` science array).
4. **`D4` Point-Source / Supernova Morphology**:
   - Single-pixel spike rejection (`roman-wfi-hot-pixel-false-transients` & `AM1b` lesson): `0.15 <= median(sharpness) < 1.15` (for L4) and `0.18 <= median(f_peak / f_3x3) <= 0.58` (for L2 pixel extraction).
   - Compactness: `median(fwhm) < 0.65` (catalog units, for `median S/N < 30`; `< 0.85` for `S/N >= 30`), so shredded extended low-surface-brightness knots are excluded while supernovae blended on compact host nuclei remain eligible.

---

## 2. Epoch Association & Multi-Dither Detector-Shift Rules (`C1`–`C3`)
1. **`C1` Sky Association**: Associate detections across exposures within `r_assoc = 0.18"` (`1.6 px`), requiring RMS sky scatter across active-state detections `sigma_ra <= 0.07"` and `sigma_dec <= 0.07"`.
2. **`C2` Multi-Exposure & Distinct Detector-Pixel Requirement**:
   - Active state (`S`) must contain **`>= 2` detections** across **`>= 2` distinct detector pixel locations**, defined as either `>= 2` different WFI detectors OR `max_pairwise_hypot(dx_det, dy_det) >= 2.0 px` (preventing fixed `(det, x, y)` hot/warm pixels on undithered exposures from passing).
   - Active detection completeness: detected in **`>= 60%` of covering exposures** in the active epoch (`S`) and `min(S/N_psf) >= 6.0` (with combined active `stack_SN >= 8.0`).
3. **`C3` Baseline Coverage**: Reference baseline (`R`, separated by `>= 7.0 days` from `S`) must cover the sky position (`>= 5.0"` inside detector `s_region` polygon) in **`>= 2` exposures**.

---

## 3. Flux-Evolution Channels (`T` Appear/Disappear & `F` Host-Blended Change)
1. **Channel `T` (Appear / Disappear)**:
   - Zero catalog detections of any quality (`S/N >= 3.5`) within `0.30"` in `R` (same filter, and in any other contemporaneous filter of `R` per `AM2` lesson so threshold-jitter galaxies present in adjacent filters are vetoed).
   - Implied flux ratio: active weighted-mean flux `F_S` exceeds `7.0 * sigma_R_stack` AND exceeds the `3-sigma` baseline upper limit by **`>= 0.75 mag`** (`F_S / (max(F_R_forced, 0) + 3 * sigma_R_stack) >= 2.0`).
   - *Cross-band rule for `F1A_229p72` (`F129` Oct 20/21 vs `F146` Dec 04)*: Empirical field-locus calibration `Delta_c = median(m_F129 - m_F146)` and 99th-percentile spread `W_99` measured on steady S/N > 20 sources; require excess beyond color locus **`>= 1.25 mag`** and **`>= 8.0 sigma`**.
2. **Channel `F` (Flux Change on Host / Persistent Counterpart)**:
   - Detected or covered in both `S` and `R` (`>= 7.0 days` apart), with per-exposure local zero-point normalization on constant compact reference stars.
   - Weighted-mean `0.2"` (`aper02`) AND `0.4"` (`aper04`) aperture fluxes BOTH change in the same direction by **`>= 5.0 sigma`** (with a `2%` systematic photometric error floor in quadrature) AND **`>= 0.75 mag`** (in total aperture magnitude, OR difference flux `|Delta F| >= 8.0 sigma` and `>= 150 nJy` with point-like difference ratio `0.30 <= d(f02)/d(f04) <= 1.15` for supernovae embedded on bright `AB < 23.5` host galaxies where total galaxy+SN magnitude changes by `< 0.75 mag` while the point-source transient itself appears/fades by `>= 0.75 mag` above baseline!).
   - Strict epoch separation: `min(F_S) > max(F_R)` for brightening (`max(F_S) < min(F_R)` for fading).

---

## 4. Mandatory Veto & Verification Chain (`V1`–`V6`)
Every candidate passing `T` or `F` (and every control / positive control) is evaluated through:
1. **`V1` Bright-Star Halo / Diffraction-Spike & Shredding Veto**:
   - Reject positions within `60" / 25" / 10" / 4"` of a star with `AB < 12 / 12-14 / 14-16 / 16-18`, or with `> 4` other raw `T` candidates within `25"`.
2. **`V2` Persistent Galactic Point-Source (Variable Star / Flare) Veto**:
   - Reject as an extragalactic SN candidate if matched within `0.40"` to a Gaia DR4 star with `> 3-sigma` parallax or proper motion, OR an isolated unresolved point source (`is_extended == False`, `fwhm < 0.28`) present at baseline in Roman / Pan-STARRS1 / Legacy DR10 (logged separately as stellar variables).
3. **`V3` Solar System Moving-Object Veto (Roman at Sun-Earth L2)**:
   - Check linear sky drift `(dra/dt, ddec/dt)` across active exposures (`< 3-sigma` motion and `< 0.08"/hr` required for stationary extragalactic objects), plus query JPL `sbident` using Roman's L2 spacecraft ephemeris for any single-date active candidate.
4. **`V4` Mandatory Release-Wide Predecessor Latent-Image Persistence Test (`agy/common/latent_check_agy.py`)**:
   - Check preceding 1, 2, and 3 exposures on the **same WFI detector within 120 minutes across all 53 Roman programs**. Reject if `FAIL_LATENT` (`AB < 18.0` within `8 px` or `AB < 13.5` within `25 px` on all active exposures) or if intra-visit flux shows exposure-1-absent / exposure-2,3-decaying persistence signature with flat broad profile.
5. **`V5` Independent L2 `_cal.asdf` (and L3 `_coadd.asdf`) Forced Pixel Photometry & Difference-Stamp Verification**:
   - Extract aligned pixel stamps (`data`, `err`, `dq`) from covering L2 `_cal.asdf` exposures (deleting raw 207 MB `_cal.asdf` files immediately after cutout extraction!).
   - Require forced background-subtracted `r = 0.22"` aperture flux difference **`>= 5.0 sigma`** AND **`>= 0.75 mag`** (relative to pre-explosion/post-fade baseline or host-subtracted baseline), clean PSF concentration (`0.18 <= f_peak / f_3x3 <= 0.58` on the difference stamp), zero central `DO_NOT_USE`/`SATURATED`/`HOT`/`DEAD` DQ bits on clean supporting exposures, clean off-source background control apertures, and zero excess count rate at the fixed detector `(det, x, y)` pixel on other pointings/rolls!
6. **`V6` 56-Archive Multi-Wavelength Cross-Validation & Light-Curve Template Fit**:
   - Query `agy/common/skydex_agy.py` (refreshed live Skydex index), Fink TNS 2024–2026 mirror, and all 56 registered public archives in `agy/common/crossval_registry.py` (Gaia DR4, ZTF/ALeRCE/Fink/ANTARES, Legacy DR10, Pan-STARRS1, DESI DR1, SDSS DR18, AllWISE/NEOWISE, GALEX, VLASS/FIRST/LoTSS, XMM/Chandra/eROSITA, SIMBAD, NED).
   - Fit multi-epoch / multi-band photometry against redshifted supernova spectral-energy/light-curve templates (`Type Ia`, `Type IIP`, `Type Ibc`, `SLSN-I`) constrained by host galaxy photo-z / spec-z where available.

---

## 5. Pre-Registered Empirical Controls, Blind Positive Controls, & Synthetic Injections
1. **Empirical False-Positive Controls**:
   - **Epoch-Shuffled (Scrambled) Control**: Swap half of the exposures/pixel-sets of `S` with half of `R` so true multi-day transients appear on both sides and cancel, measuring pure detector/deblending noise under identical cuts.
   - **Sign-Symmetry Check**: Compare appear (`S = late, R = early`) vs disappear (`S = early, R = late`) counts at every cut stage.
   - **Fixed-Detector-Pixel Hot-Pixel Control & Off-Source Background Control Apertures**: Measure pixel count-rate residuals at fixed `(det, x, y)` across rolls and in 8 surrounding empty-sky apertures (`r = 2.5"` ring) around every pixel-vetted survivor.
2. **Blind Positive Controls**:
   - Known PFAC transients covered by our cross-program footprint (`AT 2026amvp`, `AT 2026amvq`, `AT 2026amvr`, `AT 2026amwd`, `AT 2026amwe`, `PFAC-SN-F1`, `PFAC-SN-R4`, `PFAC-VAR-R5`, `SN 149014`, `H-E`, `Roman J173931.87+725738.7`, `Roman J174023.13+730300.6`) and any known `1042` NEP transients overlapping `1028` `F1B_NEP_268p65` (`H-F`, `H-G`, `S02`, `S03`, `T05`, `AT 2026amwt`) — evaluated blind without coordinate priors.
3. **Synthetic Point-Source Supernova Light-Curve Injections**:
   - Inject synthetic Roman WFI PSF point-source supernovae (`Ia` and `IIP` light curves across peak `AB = 21.5` to `27.5` in `0.5 mag` steps, stratified across isolated sky, galaxy outskirts `mu_host = 23–25 mag/arcsec^2`, and bright inner hosts `mu_host < 23 mag/arcsec^2`) through the full pipeline (both catalog level and L2 pixel difference level) to measure `50%` and `90%` completeness depths per field.

---

## Amendments Log
*(Any post-freeze amendment must be appended below with exact UTC timestamp, quantitative reason, and effect on real vs control counts.)*

### Amendment `AM1` — `2026-12-12T13:07:00Z` (Single-Filter Channel `T` Baseline Single-Exposure Noise & Point-Source Tightening)
- **Trigger (summary cut-flow counts only; zero individual candidate coordinates or pixels read)**:
  In the initial blinded run of `04_search_controls_injections.py` on `F1A`, `F2`, and `F3`, Channel `F` yielded **0 false positives** in the scrambled controls (`F2_SCRAMBLED: 0`, `F3_Oct30_SCRAMBLED: 0`), whereas single-filter Channel `T` yielded `26` (`F2_SCRAMBLED` vs `34` real), `170` (`F3_Oct30_SCRAMBLED` vs `74` real), and `2,827` (`F1A_Oct21_vs_Oct20_SAME_EPOCH_CTRL`).
- **Physical cause**:
  1. `T` divided active flux `F_S` by the *inverse-variance stacked noise* `sigma_R_stack = sig1_R / sqrt(N_R)` instead of the *2nd-deepest single-exposure noise* `sig1_2nd_R`. Because catalog absence in `R` is evaluated per-exposure (`S/N >= 3.5` catalog floor), steady faint sources with single-exposure `S/N ~ 5.5–7` easily exceed `7 * sigma_R_stack` (`~2 * sig1_R` when `N_R = 12`) while randomly dropping below the per-exposure catalog threshold in `R`.
  2. Allowing extended deblended galaxy knots (`ext_frac > 0.5`, `fwhm` up to `0.65`) and `60%` coverage completeness in single-filter `T` passed clumpy galaxies that `romancal` deblended differently across roll changes (whereas true supernovae blended on extended galaxies are captured cleanly by Channel `F`!).
- **Amended Channel `T` rules (applied identically to all fields, controls, positive controls, and injections)**:
  1. Baseline single-exposure depth test: `F_S / sig1_2nd_R >= 9.0` (so the source would be `>= 9.0 sigma` in at least two individual covering `R` exposures, matching the `transients2` single-filter Tier-2 standard), in addition to `F_S / sigma_R_stack >= 10.0` and `Delta m >= 0.75 mag` above `3 * sig1_2nd_R`.
  2. Active point-source quality: `min(S/N_psf) >= 7.5`, `stack_SN >= 10.0`, active completeness `n_det_S / n_cov_S >= 0.75` (`1.00` when `n_cov_S <= 3`), sky RMS scatter `sigma_ra, sigma_dec <= 0.045"`, `ext_frac <= 0.50`, and `median(fwhm) <= 0.45` (`<= 0.70` if `median S/N >= 30`).

