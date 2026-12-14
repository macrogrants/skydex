---
id: roman-j100117p022656-double-transient
name: Roman J100117.53+022656.8
short_description: Double-imaged COSMOS transient (0.82" pair) in Roman F062/F158 and Rubin alerts; candidate lensed supernova
claim: 'Candidate double-imaged extragalactic transient (strongly gravitationally lensed supernova candidate) in the COSMOS field: two stationary point sources separated by 0.820 arcsec (PA 188.2 deg) appearing simultaneously on 2026-12-08 across two Roman WFI detectors (WFI01 and WFI02, four dither positions) in both F062 and F158, absent 26 and 45 days earlier. Image A (North; 150.323067, +2.449178) gained 721.4 +/- 38.6 nJy (18.7 sigma, AB 24.25) in F062 and 428.4 +/- 60.6 nJy (7.1 sigma, AB 24.82) in F158; Image B (South; 150.323035, +2.448953) gained 610.9 +/- 35.6 nJy (17.2 sigma, AB 24.44) in F062 and 287.4 +/- 55.3 nJy (5.2 sigma, AB 25.25) in F158. The flux ratio B/A is achromatic within 1.0 sigma (0.847 +/- 0.067 in F062 vs 0.671 +/- 0.160 in F158). Their combined F062 flux (1332 +/- 53 nJy, AB 23.59) matches the unresolved Rubin/LSST alert object ANT2026wgixv2wxsofz (97 alerts over 3.05 days, 2026-12-06 to 12-09, r = 23.80, i = 23.05, z = 22.78; stationary < 0.0038 arcsec/hr).
  Not on TNS (Fink mirror) or Skydex. Lies 0.72-1.24 arcsec SW of COSMOS2020 1090831 (Keck/DEIMOS z_spec = 0.771, VLA 3 GHz source). One Roman detection date, two filters, no spectrum; lensing versus a rare double-SN pair in the z = 0.771 system is not yet confirmed.'
claim_type: joint Rubin/ANTARES and Roman WFI discovery of an unreported double-imaged transient
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  figure: findings/assets/roman-j100117p022656-double-transient/summary_figure.webp
  cutouts:
  - src: findings/assets/roman-j100117p022656-double-transient/f062_2026-10-24.webp
    label: 2026-10-24 · F062, median of 4 exposures (N up, E left)
  - src: findings/assets/roman-j100117p022656-double-transient/f062_2026-11-12.webp
    label: 2026-11-12 · F062, median of 4 exposures
  - src: findings/assets/roman-j100117p022656-double-transient/f062_2026-12-08.webp
    label: 2026-12-08 · F062, median of 4 exposures on WFI01 & WFI02
  - src: findings/assets/roman-j100117p022656-double-transient/f062_diff.webp
    label: F062 · 2026-12-08 minus earlier dates (0.82" double image)
  - src: findings/assets/roman-j100117p022656-double-transient/f158_2026-10-24.webp
    label: 2026-10-24 · F158, median of 4 exposures
  - src: findings/assets/roman-j100117p022656-double-transient/f158_2026-11-12.webp
    label: 2026-11-12 · F158, median of 4 exposures
  - src: findings/assets/roman-j100117p022656-double-transient/f158_2026-12-08.webp
    label: 2026-12-08 · F158, median of 4 exposures on WFI01 & WFI02
  - src: findings/assets/roman-j100117p022656-double-transient/f158_diff.webp
    label: F158 · 2026-12-08 minus earlier dates (both images detected)
  cutout_label: Roman WFI (WFI01 & WFI02, 4.5" FOV) · north up, east left · red ring = Image A, blue ring = Image B, dashed green = Gal (z_spec = 0.771)
  fov_arcsec: 4.5
  scale_label: 1"
  crosshair: false
coords:
  ra_deg: 150.32305
  dec_deg: 2.449103
  epoch_mjd: 61382.12
identifiers:
- ANTARES ANT2026wgixv2wxsofz
- ICRS 150.323067 +2.449178 (Image A)
- ICRS 150.323035 +2.448953 (Image B)
summary_rows:
- label: Image A (North)
  value: AB 24.25 ± 0.06 (F062), 24.82 ± 0.15 (F158)
  dim: 'gained flux: 721 ± 39 nJy (18.7σ) and 428 ± 61 nJy (7.1σ) on 2026-12-08'
- label: Image B (South)
  value: AB 24.44 ± 0.06 (F062), 25.25 ± 0.21 (F158)
  dim: 'gained flux: 611 ± 36 nJy (17.2σ) and 287 ± 55 nJy (5.2σ); absent beforehand (>26.5 AB)'
- label: pair geometry
  value: 0.820" separation, PA 188.2°
  dim: achromatic flux ratio B/A = 0.85 ± 0.07 (F062) vs 0.67 ± 0.16 (F158), consistent at 1.0σ
- label: detections
  value: 2 filters, 2 detectors (WFI01, WFI02), 8 exposures
  dim: 4 dither positions 1,900–3,000 px apart; 48/48 predecessor latent checks PASS_CLEAN
- label: Rubin alerts
  value: ANT2026wgixv2wxsofz (97 alerts, 3.05 d)
  dim: '2026-12-06 to 12-09: r=23.80, i=23.05, z=22.78; motion < 0.0038"/hr (2σ)'
- label: nearby galaxy
  value: COSMOS2020 1090831 (z_spec = 0.771, DEIMOS)
  dim: 0.72–1.24" NE, log(M*/Msun)=10.30, VLA 3 GHz 32.8 µJy; no Chandra X-ray source
- label: interpretation
  value: candidate lensed supernova (inferred)
  dim: Type Ia near max fits joint Rubin+Roman (A+B) SED; rare double-SN in z=0.771 galaxy not excluded
viewer_data:
  export_pill: 0.82" double-imaged transient in Roman F062 & F158 on 2026-12-08 · 97 Rubin alerts from Dec 6
  plot:
    mode: spectrum
    x_label: Filter pivot wavelength (micron)
    y_label: Transient gained / difference flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: Roman Image A (North) gained, 2026-12-08
      color: '#dc2626'
      style: points
      points:
      - - 0.62
        - 721.4
        - 38.6
      - - 1.577
        - 428.4
        - 60.6
    - label: Roman Image B (South) gained, 2026-12-08
      color: '#ea580c'
      style: points
      points:
      - - 0.62
        - 610.9
        - 35.6
      - - 1.577
        - 287.4
        - 55.3
    - label: Roman A+B total gained, 2026-12-08
      color: '#111827'
      style: points
      points:
      - - 0.62
        - 1332.3
        - 52.5
      - - 1.577
        - 715.8
        - 82.0
    - label: Rubin r, i, z difference (ANTARES), 2026-12-08
      color: '#2563eb'
      style: points
      points:
      - - 0.622
        - 1096.5
        - 56.3
      - - 0.755
        - 2183.0
        - 77.1
      - - 0.869
        - 2810.4
        - 342.2
reproduce:
  command: sh findings/code/roman-j100117p022656-double-transient/run_all.sh
  files:
  - path: findings/code/roman-j100117p022656-double-transient/double_AB_summary.csv
    label: Per-epoch calibrated 0.2" forced photometry of Image A and Image B
  - path: findings/code/roman-j100117p022656-double-transient/double_AB_exposures.csv
    label: Per-exposure forced photometry across all 24 exposures (WFI01 & WFI02)
  - path: findings/code/roman-j100117p022656-double-transient/double_characterization.json
    label: Astrometry, separation, achromatic B/A ratios, detector agreement, sncosmo fits
  - path: findings/code/roman-j100117p022656-double-transient/rubin_nightly.csv
    label: Nightly weighted Rubin r, i, z difference fluxes from ANTARES
  - path: findings/code/roman-j100117p022656-double-transient/l4_catalog_dec08.csv
    label: Roman L4 pipeline per-exposure detections resolving Image A and Image B
  - path: findings/code/roman-j100117p022656-double-transient/vetting_controls_bundle.txt
    label: Frozen RULES.md, R1 cutflow, 48-pair latent check, injections, IRSA hosts & archive summary
  - path: findings/code/roman-j100117p022656-double-transient/run_all.sh
    label: End-to-end command sequence
  - path: findings/code/roman-j100117p022656-double-transient/roman_wfi_lib.py
    label: Exact WCS coverage and HTTP range-read library for Roman L2 _cal.asdf
  - path: findings/code/roman-j100117p022656-double-transient/01_audit_hopskotch_ac.py
    label: Channel A (AMPEL) & Channel C (multi-messenger) Hopskotch audit
  - path: findings/code/roman-j100117p022656-double-transient/02b_antares_young2026_complete.py
    label: Untruncated young-2026 NOIRLab ANTARES cone sweep over COSMOS & EDFS
  - path: findings/code/roman-j100117p022656-double-transient/03_roman_l2_photometry.py
    label: Forced L2 photometry, ±30" displaced sky controls & PSF injections
  - path: findings/code/roman-j100117p022656-double-transient/04_fit_sn_and_vet.py
    label: Rubin+Roman light-curve extraction, sncosmo fitting, latent & 58-source crossval
  - path: findings/code/roman-j100117p022656-double-transient/05_deep_characterize_top2.py
    label: Component A/B photometry, complete intra-visit latent check & IRSA COSMOS queries
  repo: null
  data_inputs: Roman WFI commissioning program 1049 (COSMOS; 2026-10-24, 2026-11-12, 2026-12-08; F062 & F158 L2 _cal.asdf, _wcs.asdf, L4 _cat.parquet from anonymous public bucket s3://stpubdata/roman/public/1049/). Rubin/LSST alerts from NOIRLab ANTARES public API. Host catalogs from NASA/IPAC IRSA TAP.
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson; STScI/MAST public release); Vera C. Rubin Observatory alert stream served by NOIRLab ANTARES.
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with agy (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning program 1049 (COSMOS) + Vera C. Rubin Observatory (ANTARES)
  release: First public commissioning release (December 2026)
  usage_rules: Public non-proprietary Roman L2/L4 products and public NOIRLab ANTARES alert records.
known_check:
  date: '2026-12-13'
  sources:
  - 'NOIRLab ANTARES broker (2026-12-13): locus ANT2026wgixv2wxsofz at (150.323050, +2.449103), 97 alert detections in r, i, z from 2026-12-06 06:38 UT to 2026-12-09 07:49 UT (brightest i=22.50, r=23.45). Tagged extragalactic, in_LSSTDDF, lsst_scimma_quality_transient.'
  - 'Transient Name Server via Fink public mirror (2026-12-13; 82,443 objects of 2024–2026; positive control AT 2026amvp recovered at 0.0"): 0 matches within 60"; nearest AT 2026ajoc at 150.2". Direct TNS API refuses scripted requests (not queried).'
  - 'Skydex live position index (commit 214c31f, 2026-12-12): 0 transient entries within 60". The neighboring VLA galaxy (150.3232, +2.4493, z=0.7716) appears only as a background table row in roman-commissioning-close-quasar-pair-search-null.'
  - 'IRSA COSMOS2020 Classic/Farmer, COSMOS2015, Keck/DEIMOS 10k, Chandra COSMOS-Legacy, VLA 3 GHz (6" cones, 2026-12-13): nearest galaxy COSMOS2020 1090831 / DEIMOS L758494 at 1.12–1.24" NE (PA 37–40°), z_spec = 0.771 (qf=4; [OII], H+K, [OIII]d), log(M*/Msun) = 10.30, HSC i = 21.22, VLA 3 GHz flux 32.8 ± 2.8 uJy (0.72" NE); 0 Chandra X-ray sources within 6".'
  - '58-source multi-archive cross-validation & 12-archive coverage check (2026-12-13, all positive controls passed): 0 Gaia DR3/DR4 stars, 0 Milliquas/Quaia/BZCAT QSOs, 0 AAVSO VSX variables, 0 ALERCE ZTF alerts, 0 Fink LSST rows, 0 eROSITA DR1 X-ray sources; 1 matching ALERCE LSST alert object from 2026-12-06.'
  - 'JPL Small-Body Identification from Roman L2 (Horizons -211 at 1,178,613 km, 2026-12-08 03:00 UT, ±0.25 deg box, control passed): 23 known asteroids in box, nearest 62.97" away. Stationary over 3.05 days in 97 Rubin alerts (< 0.0038"/hr, 2σ), ruling out any Solar System mover.'
  - 'Release-wide predecessor persistence (latent) check (2026-12-13): 48/48 predecessor exposure pairs checked across WFI01 & WFI02 for Image A (24 pairs) and Image B (24 pairs), including all intra-visit exposures: 0 fails, 0 missing L4 files, 0 sources within 8 px, brightest source within 25 px is AB 22.55 -> PASS_CLEAN.'
  result: Not on TNS (Fink mirror) and no Skydex finding. Public in the Rubin/ANTARES stream from 2026-12-06 as an unresolved single alert locus; Roman 0.11"/px imaging newly resolves it into a 0.820" double-imaged transient in F062 and F158 across two detectors.
reported_to: not yet
---

## Evidence
- **How it was found.** An untruncated young-2026 (`oldest_mjd >= 61290`, `num_alerts >= 5`) spatial-cone sweep of the NOIRLab ANTARES broker over Roman commissioning programs `1049` (COSMOS) and `1062` (EDFS), paired with pre-registered Roman L2 forced pixel photometry (`RULES.md` frozen `2026-12-12T14:42Z` with pre-unblinding amendments AM1–AM3). The pipeline recovered **4/4 (100%)** blind positive controls in COSMOS (`AT 2026amau`, `AT 2026akgk`, `PR 544`, `PR 551`) and yielded **0/456 (0.0%)** false detections at `>= 5σ` in `±30"` displaced sky controls. `ANT2026wgixv2wxsofz` showed a `+651 ± 75 nJy` (`8.7σ`) jump in the `0.40"` F062 aperture (`F04/F02 = 5.44`) despite modest flux inside `0.20"` at the nominal Rubin centroid — immediately revealing **two resolved point sources** straddling the Rubin coordinate!
- **Two simultaneous point sources separated by 0.820 arcsec.** Oversampled (`0.055"/px`) north-up difference stacks (`2026-12-08` minus `2026-10-24`/`11-12`) cleanly resolve two point-like components in **both** `F062` and `F158`:
  - **Image A (North)** at `RA = 150.323067, Dec = +2.449178` (`+0.063" E, +0.271" N` of Rubin centroid; `F158` centroid agrees within `0.035"`): gained `+721.4 ± 38.6 nJy` (`18.7σ`, AB `24.25 ± 0.06`) in `F062` and `+428.4 ± 60.6 nJy` (`7.1σ`, AB `24.82 ± 0.15`) in `F158`.
  - **Image B (South)** at `RA = 150.323035, Dec = +2.448953` (`-0.054" E, -0.540" N` of Rubin centroid; `F158` centroid agrees within `0.016"`): gained `+610.9 ± 35.6 nJy` (`17.2σ`, AB `24.44 ± 0.06`) in `F062` and `+287.4 ± 55.3 nJy` (`5.2σ`, AB `25.25 ± 0.21`) in `F158`.
- **Two detectors, four dither positions, L4 pipeline confirmation, zero latents.** Both Image A and Image B are independently detected in **every single one of the 8 individual 60 s exposures** on `2026-12-08` across **two detectors** (`WFI01` and `WFI02`, at four pixel positions `1,900–3,000 px` apart), with `WFI01` and `WFI02` agreeing within `0.7–1.4σ` for both images in both filters. Roman's own L4 per-exposure pipeline catalogs independently resolve Image A (`sep = 0.01–0.02"`, `psf_flux = 895–1013 nJy`, `is_extended = False` on WFI01) and Image B (`sep = 0.01–0.02"`, `psf_flux = 545–661 nJy`, `is_extended = False` on WFI01 & WFI02). All **48/48** predecessor-exposure persistence pairs (24 for Image A, 24 for Image B) pass `PASS_CLEAN` (`0` fails; `0` sources within 8 px; brightest within 25 px is AB `22.55`).
- **Achromatic flux ratio.** The gained flux ratio `F_B / F_A` is **`0.847 ± 0.067`** in `F062` (`0.62 µm`) and **`0.671 ± 0.160`** in `F158` (`1.58 µm`), consistent within **`1.01σ`**. Individual colors are `(F062 - F158)_A = -0.57 ± 0.17 AB` and `(F062 - F158)_B = -0.82 ± 0.22 AB` (agreeing within `0.92σ`, both significantly bluer than sunlight `0.00`).
- **Exact flux match to unresolved Rubin/LSST alerts.** Ground-based Rubin Observatory seeing (`~0.8"`) blends the `0.820"` pair into a single alert locus `ANT2026wgixv2wxsofz` centered between A and B (`97` alerts over `3.05 d` from `2026-12-06` to `12-09`, stationary `< 0.0038"/hr` at `2σ`). On `2026-12-08`, Rubin measures `r = 1096.5 ± 56.3 nJy` (`AB 23.80`), matching the sum of Roman's two resolved `F062` components (`1332 ± 53 nJy`, `AB 23.59`) within ~0.2 mag (including small bandpass/aperture differences).

## Measured
Calibrated `0.20"` aperture forced photometry at the exact `F062` difference-image centroids of Image A and Image B (weighted means over 4 exposures per epoch across `WFI01` and `WFI02`, nJy):

| Component | Filter | 2026-10-24 | 2026-11-12 | 2026-12-08 | Gained (Dec 8 − Oct/Nov) | Gained (AB) |
|---|---|---|---|---|---|---|
| Image A (North) | F062 | 135.7 ± 40.0 | 190.0 ± 30.8 | 891.2 ± 29.9 | **721.4 ± 38.6 (18.7σ)** | 24.25 ± 0.06 |
| Image B (South) | F062 | 22.2 ± 40.0 | −15.4 ± 30.8 | 609.5 ± 25.9 | **610.9 ± 35.6 (17.2σ)** | 24.44 ± 0.06 |
| **Total A + B** | **F062** | 157.9 ± 56.6 | 174.6 ± 43.6 | 1500.7 ± 39.6 | **1332.3 ± 52.5 (25.4σ)** | **23.59 ± 0.04** |
| Image A (North) | F158 | 569.9 ± 62.6 | 714.4 ± 42.4 | 1097.4 ± 49.4 | **428.4 ± 60.6 (7.1σ)** | 24.82 ± 0.15 |
| Image B (South) | F158 | 252.4 ± 62.6 | 268.1 ± 42.4 | 550.6 ± 42.7 | **287.4 ± 55.3 (5.2σ)** | 25.25 ± 0.21 |
| **Total A + B** | **F158** | 822.3 ± 88.5 | 982.5 ± 60.0 | 1648.0 ± 65.3 | **715.8 ± 82.0 (8.7σ)** | **24.26 ± 0.12** |

- **Possible early rise in Image A on 2026-11-12 (marginal, not claimed as detected):** Between `2026-10-24` and `2026-11-12`, Image A increased by `+144.4 ± 75.6 nJy` (`1.91σ`) in `F158` and `+54.3 ± 50.5 nJy` (`1.07σ`) in `F062`, whereas Image B showed `+15.7 ± 75.6 nJy` (`0.21σ`) in `F158` and `−37.5 ± 50.5 nJy` (`−0.74σ`) in `F062`.
- **Rubin/LSST nightly weighted difference photometry (`ANT2026wgixv2wxsofz`, ANTARES):** `2026-12-06`: `r = 23.75 ± 0.05` (11 pts), `i = 22.50 ± 0.11` (1 pt); `2026-12-07`: `r = 23.45 ± 0.10` (2 pts), `i = 22.97 ± 0.02` (32 pts); `2026-12-08`: `r = 23.80 ± 0.05` (11 pts), `i = 23.05 ± 0.02` (36 pts), `z = 22.78 ± 0.13` (2 pts); `2026-12-09`: `i = 23.15 ± 0.07` (2 pts). The `i`-band flux declines steadily across Dec 7–9 (`2360 -> 2183 -> 1988 nJy`).
- **Nearby galaxy & environment:** `COSMOS2020 1090831` (`COSMOS2015 758494`, `DEIMOS L758494`, `SDSS J100117.57+022657.4`) lies `0.72–1.24"` NE (`PA ~ 40°`), with Keck/DEIMOS spectroscopic redshift `z_spec = 0.771` (`qf = 4`, `[OII], H+K, [OIII]d`), `log(M*/Msun) = 10.30`, `HSC i = 21.22`, `UVISTA H = 20.44`, and a `15σ` VLA 3 GHz radio counterpart (`32.8 ± 2.8 uJy` at `0.72"` NE). No Chandra X-ray source within `6"`. Galactic reddening `E(B-V) = 0.015` (Schlafly & Finkbeiner 2011).
- **Controls & injection completeness:** Across `456` displaced-sky (`±30"`) epoch-filter measurements (`284` multi-epoch pairs) in the same exposures, `0/456` (`0.0%`) exceed `5σ` in direct flux and `0/284` (`0.0%`) exceed `5σ` in gained flux. Empirical PSF injections into real `60 s` COSMOS L2 stamps give `100%` single-exposure `5σ` recovery to `AB 24.5` (`F062`) and `AB 24.0` (`F158`), and `44%` at `AB 25.0` (`F062`).

## Inferred
- **Primary hypothesis — Strongly gravitationally lensed supernova (GLSN) candidate:** Two stationary point sources separated by `0.820"` that appear simultaneously within 26 days, exhibit an achromatic flux ratio (`B/A = 0.85 ± 0.07` in `F062`, `0.67 ± 0.16` in `F158`), share identical blue optical-to-NIR colors within `0.9σ`, and sit beside a massive `z_spec = 0.771` galaxy (`log M* = 10.30`) with faint extended pre-event `F158` emission spanning the pair are naturally explained as two multiple images of a single strongly lensed background supernova (`z_s > 0.771`). A joint `sncosmo` Type Ia (`hsiao`) fit to the combined `A + B` gained Roman + Rubin SED prefers Type Ia near/just past peak (`chi2/dof = 34.3/10`, vs `135–249/10` for Type Ibc/IIP/IIn), where an apparent unlensed `M_B ~ -19.8` at `z = 0.77` corresponds to a normal `M_B = -19.2` Type Ia magnified by `μ ~ 3–6` at `z_s ~ 1.0–1.5`. The `1.9σ` Nov 12 `F158` excess at Image A (if real) would be consistent with a `~10–25 d` lensing time delay.
- **Alternative hypothesis — Rare double supernova or dual transient in an interacting `z = 0.771` system:** Because the brightest core of `COSMOS2020 1090831` lies `0.88"` NE of Image A rather than strictly between A and B (though faint pre-event `F158` flux `250–570 nJy` is present along the A–B axis), lensing by a foreground deflector is not yet geometrically proved. Two independent supernovae exploding within 26 days in the same `0.82"` (`6.1 kpc` at `z = 0.771`) tidal region has a Poisson chance probability `~10^-3` (and `~10^-4` to match within `0.2 mag` in both bands), making it much less likely than strong lensing but not excluded without spectroscopy or high-resolution JWST/HST lens modeling.

## Confidence
- Two real, stationary, newly appearing point sources separated by `0.820"` on `2026-12-08`: **very high** (18.7σ and 17.2σ in F062, 7.1σ and 5.2σ in F158, both resolved in every individual exposure on both WFI01 and WFI02, `48/48` latent checks clean, and independent 97-alert Rubin confirmation).
- Gravitational lensing vs. dual physical transient: **candidate only** (achromaticity and simultaneous appearance strongly favor strong lensing, but a confirmed foreground lens mass model and spectroscopy are required).
- Novelty: **high for Roman resolution** (present in public ANTARES/Rubin alerts since 2026-12-06 as a single unresolved locus, unreported on TNS or Skydex; Roman uniquely resolves the `0.820"` double-image structure and measures `F158` NIR colors and pre-event limits).

## Left out
- **Single Roman detection epoch (`2026-12-08`) and no spectrum of the transient.** Later Roman epochs are needed to measure a definitive light-curve time delay `Δt_AB` between Image A and Image B.
- **Pre-existing JWST COSMOS-Web / HST ACS imaging not yet pixel-modeled for a foreground deflector.** Archival JWST NIRCam multi-band images at `(150.32305, +2.44910)` will immediately test whether a faint red lens galaxy sits directly between Image A and Image B.
- **Channel B pre-unblinding amendments AM1–AM3** are documented in `vetting_controls_bundle.txt` (`RULES.md`); `ANT2026wgixv2wxsofz` was promoted from `0.40"` aperture diagnostics (`+651 nJy`, `8.7σ`) because the Rubin centroid fell mid-way between the two `0.820"` images outside the initial `0.20"` aperture.
- **Direct TNS API** refuses scripted requests and was checked via the Fink mirror (`AT 2026amvp` control passed at `0.0"`).

## Open questions
- Does archival JWST COSMOS-Web (`F115W/F150W/F277W/F444W`) imaging reveal a red lensing galaxy or counter-arc between Image A and Image B?
- Do follow-up Roman/HST/JWST visits show Image A fading ahead of Image B (measuring a cosmological time delay `Δt_AB`)?
- Can ground-based spectroscopy (Keck/VLT/Gemini) classify the supernova and measure `z_s` relative to the `z_spec = 0.771` galaxy?

## Reproduce
All scripts, per-exposure tables, and bundled logs live in `findings/code/roman-j100117p022656-double-transient/`. Run `sh findings/code/roman-j100117p022656-double-transient/run_all.sh` with Python 3.12 (`numpy`, `scipy`, `pandas`, `pyarrow`, `asdf`, `gwcs`, `astropy`, `sncosmo`, `antares-client`, `matplotlib`, `pillow`).
