---
id: roman-8band-metallic-asteroid-search
name: "Roman 7-to-8-band asteroid spectrophotometry: metallic M-type search and ramp-jump trail bias"
short_description: "Roman 7-8-band asteroid search finds 1 Tier-2 Xk/M candidate and quantifies L4 ramp-jump trail bias"
subtitle: "825 known asteroids in Roman Programs 1020 & 1052 · 16 zero-trailing 7-8-band spectra · 1 Tier-2 Xk/M candidate · JUMP_DET trail bias proved"
claim: "A pre-registered 7-to-8-band (0.62-2.13 um) Roman WFI spectrophotometric search for metallic M-type (Xk/M) asteroid candidates across commissioning Programs 1020 (7,675 detections of 825 known asteroids across 16 ecliptic/near-ecliptic fields) and 1052 (10 strictly on-silicon asteroids in all 8 bands over 57 min, calibrated with 218 in-field Gaia DR4 G2V solar analogs) reveals two main results: (1) in 120-307 s Program 1020 exposures, romancal 1.2.0 up-the-ramp JUMP_DET flags suppress short-wavelength (F062-F158) flux relative to F184/F213 whenever an asteroid trails by >=0.25 arcsec (>=2.3 px), creating a spurious 2.0-3.2x (+0.7 to +1.2 mag) 2 um excess even on 21 known dark C-types (p_V < 0.08) verified flat in ESA Gaia DR4; and (2) across the 16 zero-trailing (<=0.20 arcsec) 7-to-8-band asteroids free of this bias, 0 pass Tier-1 albedo-confirmed M-type cuts (0.10 <= p_V <= 0.35 and S' >= 2.0 %/100 nm; 95% binomial upper limit < 60% among 4 albedo-measured untrailed bodies) while 1 middle main-belt asteroid, (545220) 2011 CR47 (a = 2.57 au, V = 21.1), passes all pre-registered Tier-2 Xk/M spectral cuts (S' = +4.81 +/- 0.96 %/100 nm, absent 1 um and 2 um silicate bands, delta-chi2 = +5.76 over S/Q/V templates vs 0.05 +/- 0.22 expected from wavelength-shuffled controls), with thermal albedo p_V still required to break the M-type vs dark P/D-type degeneracy."
claim_type: new discovery
status: candidate
kind: asteroid-spectrophotometry-metallic-search
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
batch_count: 16
coords:
  ra_deg: 88.599355
  dec_deg: 15.584437
  epoch_mjd: 61311.4078
identifiers:
  - "(545220) 2011 CR47 (Tier-2 Xk/M candidate)"
  - "(415806) 2001 PS (near-threshold Xk/M)"
  - "(121827) 2000 BG12 (p_V=0.123, Xc/C-like)"
  - "(256345) 2006 XG39 (p_V=0.122, Xc/C-like)"
  - "(155789) 2000 TD9 (p_V=0.115, Jupiter Trojan)"
  - "(92531) 2000 OD14 (8-band S-type control)"
  - "(121346) 1999 TB33 (p_V=0.068, 7-band C-type control)"
  - "(12697) Verhaeren (p_V=0.046, JUMP_DET trail-bias proof)"
images:
  figure: findings/assets/roman-8band-metallic-asteroid-search/fig2_8band_reflectance_spectra.webp
  figure_caption: "Zero-trailing Roman WFI 7-to-8-band (0.62-2.13 um) reflectance spectra calibrated via in-field Gaia DR4 G2V solar analogs, overlaid with Bus-DeMeo M/Xk, S, and C templates for (545220) 2011 CR47 (Tier-2 Xk/M candidate), (415806) 2001 PS, moderate-albedo bodies (121827) and (155789), and silicate/carbonaceous controls (92531), (121346), and (2015 KV239)."
  cutouts:
    - src: findings/assets/roman-8band-metallic-asteroid-search/fig4_8band_pixel_stamps.webp
      label: "Program 1052 L2 pixel cutouts (3.4 x 3.4 arcsec, all 8 filters F062-F213, 9.5-12.6 s exposures)"
    - src: findings/assets/roman-8band-metallic-asteroid-search/fig1_jump_clipping_systematic.webp
      label: "Wavelength-dependent JUMP_DET trail-clipping bias across 167 trailed asteroids & pixel-level proof"
    - src: findings/assets/roman-8band-metallic-asteroid-search/fig3_diagnostic_plane_and_mc.webp
      label: "Pre-registered (S', D_1um) taxonomic plane (N=16 untrailed) & 132,000 Bus-DeMeo+rotation MC injections"
summary_rows:
  - label: "Tier-1 M-type (albedo-confirmed)"
    value: "0 of 4 with p_V"
    dim: "95% upper limit < 60% for S' >= 2.0 %/100 nm; 2 moderate-albedo bodies (121827, 256345) are flat Xc/C-like"
  - label: "Tier-2 Xk/M candidate"
    value: "(545220) 2011 CR47"
    dim: "a=2.57 au, 8 bands in 57 min, S'=+4.81%/100nm, dchi2=+5.76 vs S/Q/V (shuffled null: 0.05 +/- 0.22); p_V unknown"
  - label: "Zero-trailing census"
    value: "16 asteroids (<=0.20 arcsec)"
    dim: "10 in Prog 1052 (8 bands, 9.5-12.6 s) + 6 in Prog 1020 quadrature/TNOs (7 bands)"
  - label: "Commissioning systematic"
    value: "2.0-3.2x F184/F213 excess"
    dim: "romancal 1.2.0 JUMP_DET clips narrow short-wave trails >=0.25 arcsec; proved on 12697 (70.5% jump px) vs 121346 (12%)"
  - label: "MC purity & completeness"
    value: "82-91% purity (S/N 30-60)"
    dim: "132,000 Bus-DeMeo + rotation injections; S/C/P/D -> M false-positive rate <= 0.65%"
  - label: "G2V solar calibration"
    value: "218 (1052) & 16 fields (1020)"
    dim: "In-field Gaia DR4 dereddened G2V stars remove 0.12-1.12 mag filter/unit offsets"
reproduce:
  command: "sh findings/code/roman-8band-metallic-asteroid-search/run_all.sh"
  files:
    - path: "findings/code/roman-8band-metallic-asteroid-search/run_all.sh"
      label: "Reproduces zero-trailing classifications and 200-permutation shuffled null controls"
    - path: "findings/code/roman-8band-metallic-asteroid-search/taxonomy_lib.py"
      label: "Pre-registered Bus-DeMeo templates, spectral metrics (S', D_1um, D_2um), and Tier-1/Tier-2 classifier"
    - path: "findings/code/roman-8band-metallic-asteroid-search/analyze_unified_sample.py"
      label: "Verification and shuffled-control script"
    - path: "findings/code/roman-8band-metallic-asteroid-search/RULES_preregistered_2026-12-12.md"
      label: "Pre-registered classification and vetting rules frozen before unblinding"
    - path: "findings/code/roman-8band-metallic-asteroid-search/zero_trailing_asteroids_16.csv"
      label: "All 16 zero-trailing Roman 7-to-8-band asteroid spectra, SBDB albedos, orbits, and classifications"
    - path: "findings/code/roman-8band-metallic-asteroid-search/prog1052_l2_measurements.csv"
      label: "Per-exposure L2 pixel aperture photometry (160 measurements across 8 bands, r=4 and r=6 px, DQ jump fractions)"
    - path: "findings/code/roman-8band-metallic-asteroid-search/calibration_controls_and_vetting_bundle.txt"
      label: "Bundled MC purity table, empirical Gaia DR4 G2V solar calibrations, JUMP_DET pixel proof, Gaia SSO, latent & crossval logs"
  data_inputs: "Public Roman WFI commissioning L2 (_wcs.asdf, _cal.asdf) and L4 (_cat.parquet) products for Programs 1020 and 1052 (stpubdata.s3.amazonaws.com/roman/public/); JPL sb_ident (Roman L2 xobs-hel) and SBDB; ESA Gaia DR4 (gaia_source and sso_reflectance_spectrum)."
credit:
  observed_by: "Nancy Grace Roman Space Telescope commissioning WFI public release (Programs 1020 and 1052, STScI/NASA); ESA Gaia DR4; JPL SBDB/Horizons"
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
data:
  survey: "Nancy Grace Roman Space Telescope Commissioning WFI Imaging"
  release: "Public commissioning release (Programs 1020 and 1052, romancal 1.2.0)"
  usage_rules: "Public NASA/STScI Roman archive, ESA Gaia DR4 TAP, and JPL SSD APIs; read-only anonymous queries only"
known_check:
  date: "2026-12-13"
  sources:
    - "JPL sb_ident (from Roman Sun-Earth L2 heliocentric state xobs-hel) and JPL SBDB physical parameters"
    - "ESA Gaia DR4 sso_reflectance_spectrum (157 matches in Program 1020; 2 in Program 1052 wide FOV)"
    - "Skydex isolated live mirror index (Programs 1020 & 1052 and 30 arcsec cone search across all 16 zero-trailing targets)"
    - "Multi-archive cross-validation registry (20 public archives around lead candidate (545220) 2011 CR47)"
  result: "All 16 zero-trailing objects are known numbered/provisional Solar System bodies from JPL sb_ident. Zero prior Skydex entries exist for Program 1052 or for any of the 14 main-belt/Trojan asteroids (only the 2 known TNOs (2001 ON108) and (523730) 2014 OH394 appeared as single-band tracklets in roman-1020-kbo-candidates). None of the Program 1052 targets have published NIR 0.62-2.13 um spectra in JPL SBDB."
---

## Evidence
- **Survey scope (Roman Sun-Earth L2 observer frame)**: Using Roman's exact `meta.ephemeris` barycentric state converted to heliocentric `xobs-hel` for JPL `sb_ident`, we indexed 420 exposures across 20 seven-band (`F062, F087, F106, F129, F158, F184, F213`) field-epochs in Program 1020 (3,771 unique known asteroids inside 0.7 deg search boxes; 7,675 L4 catalog detections of 825 unique asteroids; 169 passing pre-registered quality cuts) and 100 short-exposure (`9.5-12.6 s`) eight-band (`F062` through `F213`, including `F146`) exposures over 57 minutes in Program 1052 at ecliptic latitude `-7.5 deg` (232 known asteroids in the wider box, 29 strictly on silicon throughout the visit, 10 bright `V = 20.2-22.2` targets extracted directly from L2 `_cal.asdf` pixels across 6 detectors).
- **In-field Gaia DR4 G2V solar-analog calibration**: Matching unsaturated, dereddened Gaia DR4 G2V stars (`5500 <= T_eff <= 6050 K` or dereddened `0.75 <= BP-RP <= 0.89`, corrected via Gaia DR4 `ebpminrp`) inside the exact same Roman detectors and apertures removes `0.12 mag` (`F158` in Program 1020 L4) to `1.12 mag` (`F146` in Program 1052 L2 DN/s scaling) filter zero-point offsets, achieving `0.01-0.05 mag` color precision across 218 G2V stars in Program 1052 and 16 nominal-focus Oct-Nov 2026 fields in Program 1020.
- **Discovery and pixel-level proof of the `romancal 1.2.0` `JUMP_DET` trail-clipping bias**: Across 167 nominal-focus Program 1020 asteroids, every trailed bin (`trail >= 0.25"` = `2.3 px`) exhibits a spurious `2.0-3.2x` (`+0.7 to +1.2 mag`) brightening in `F184` and `F213` relative to `F062-F158`. Crucially, this excess appears identically on **21 known dark carbonaceous asteroids (`p_V < 0.08`)** whose independent ESA Gaia DR4 `sso_reflectance_spectrum` optical slopes are flat/blue (`median -2.60 %/100 nm`, `n = 6` with both `p_V < 0.08` and Gaia SSO). Direct L2 `_cal.asdf` DQ inspection in the same Program 1020 quadrature field (`U1020_08`, `306.8 s` exposures) proves the mechanism: untrailed C-type `(121346) 1999 TB33` (`p_V = 0.068`, `trail = 0.107"`) has only `6.0-13.4%` of pixels within `r <= 7 px` flagged `JUMP_DET` (bit 4) and yields a textbook flat C-type reflectance (`R_F213 = 1.00`), whereas trailed C-type `(12697) Verhaeren` (`p_V = 0.046`, `trail = 0.584"`) has `51.0-70.5%` of pixels flagged `JUMP_DET` (`105` pixels in `F062` and `F106`), producing a fake `R_F213 = 2.56` excess.
- **Zero-trailing 7-to-8-band taxonomic census (`N = 16`, `trail <= 0.20"`)**: Combining the 10 Program 1052 short-exposure asteroids (`jump_frac = 0.003-0.015` for 9 of 10; all 8 bands in 57 min with non-monotonic filter order `F087->F146->F184->F158->F129->F106->F062->F213`) and 6 Program 1020 untrailed quadrature/TNO asteroids (`trail = 0.065"-0.178"`) eliminates ramp-jump clipping and recovers textbook Bus-DeMeo classes:
  - **Tier-1 albedo-confirmed M-type (`0.10 <= p_V <= 0.35`, `2.0 <= S' <= 12.0`, `D_1um < 4%`, `D_2um < 4%`, `chi2_nu_xk <= 2.5`, `dchi2 >= 4.0`)**: **0 survivors** among 4 zero-trailing asteroids with SBDB albedos. Two moderate-albedo outer-belt bodies, `(121827) 2000 BG12` (`p_V = 0.123`, `D = 5.23 km`, `S' = +0.95 %/100 nm`, `dchi2 = +7.93`) and `(256345) 2006 XG39` (`p_V = 0.122`, `D = 2.76 km`, `S' = +0.01 %/100 nm`, `dchi2 = +7.09`), have featureless flat/weak-red spectra (`Xc/C`-like) that fall below our pre-registered `S' >= 2.0 %/100 nm` slope cut; moderate-albedo Jupiter Trojan `(155789) 2000 TD9` (`p_V = 0.115`, `D = 11.28 km`, `a = 5.21 au`) shows a red concave `L/D`-like spectrum (`S' = +4.19`, `D_2um = +14.8%`).
  - **Tier-2 spectrophotometric Xk/M-type metallic candidate (albedo unknown)**: **1 pre-registered survivor**, middle main-belt asteroid **`(545220) 2011 CR47`** (`a = 2.57 au`, `V = 21.1`, `med_snr = 24.6`, `trail = 0.102"`, `jump_frac = 0.015`), with `S' = +4.81 +/- 0.96 %/100 nm`, `D_1um = -17.4 +/- 8.5%`, `D_2um = -7.1 +/- 12.7%`, `chi2_nu_xk = 2.09`, and `delta-chi2(S/Q/V - Xk) = +5.76` (200 wavelength-shuffled null permutations yield `0.050 +/- 0.218` false Tier-2 survivors). A second bright middle-belt body, `(415806) 2001 PS` (`a = 2.55 au`, `med_snr = 37.0`, `S' = +3.96 %/100 nm`, `D_1um = -3.3%`, `chi2_nu_xk = 1.21`, `dchi2 = +9.31`), narrowly misses the frozen `D_2um < 4%` cut (`D_2um = +10.7%` at `F184` while `F213` returns to `1.52`).
  - **Silicate & carbonaceous positive controls**: `(92531) 2000 OD14` (8-band S-type, `D_1um = +7.2%`, `D_2um = +27.4%`, `dchi2 = -39.8`), `(2015 KV239)` (7-band S-type, `S/N = 85.6`, `D_1um = +9.4%`, `D_2um = +11.6%`), and `(121346) 1999 TB33` (7-band albedo-confirmed C-type, `p_V = 0.068`, `S/N = 224.2`, `S' = +1.28`).
- **Monte Carlo injections & artifact vetting**: 132,000 synthetic Bus-DeMeo + ellipsoidal-rotation injections sampled at exact Program 1020 filter schedules yield `82.0-90.9%` Tier-1 M-type purity at `S/N = 30-60` (false-positive rate `<= 0.65%` from S-types and `<= 0.15%` from C/P/D types) with `12-28%` completeness because the strict `chi2_nu_xk <= 2.5` cut preferentially selects low-amplitude/slow rotators. Predecessor-exposure persistence checks (`latent_check_agy.py`) yield **0 `FAIL_LATENT` exposures** across all 16 zero-trailing asteroids (`PASS_CLEAN` on all Program 1020 MBAs; 0 failed exposures on Program 1052 where each asteroid shifts across 16 moving detector positions over 57 min, excluding any static-pixel latent). All 32 cutouts of the 4 flagship Program 1052 targets (`fig4`) confirm isolated, unblended moving point sources.

## Measured
- **Program 1020 L4 survey**: 420 exposures (20 seven-band field-epochs), 3,771 unique known JPL asteroids in 0.7 deg search boxes, 7,675 detections of 825 unique asteroids, 169 passing pre-registered quality cuts (`167` in Oct-Nov nominal focus epochs; `53` with SBDB `p_V`; `52` with valid Gaia DR4 `sso_reflectance_spectrum` slopes).
- **Program 1052 L2 pixel extraction**: 16 exposures across all 8 WFI filters (`F062` `9.5 s`, `F087-F213` `12.6 s`) on 6 detectors (`wfi02, 08, 14, 15, 17, 18`), 160 asteroid aperture measurements (`r = 4 px = 0.44"`, cross-checked with `r = 6 px`), calibrated against 218 in-field dereddened Gaia DR4 G2V stars (`0.03-0.09 mag` per-star MAD).
- **Lead Tier-2 Xk/M candidate `(545220) 2011 CR47`**: `RA = 88.599355 deg`, `Dec = 15.584437 deg` at `MJD 61311.4078` (2026-09-28 UT), `V = 21.1`, `med_snr = 24.6`, `trail = 0.102"`, `jump_frac = 0.015`, normalized 8-band reflectance `R(F062..F213) = [1.00, 1.45, 1.46, 1.73, 1.82, 1.68, 2.00, 1.54]`, `S' = +4.81 +/- 0.96 %/100 nm`, `D_1um = -0.174 +/- 0.085`, `D_2um = -0.071 +/- 0.127`, `chi2_nu_xk = 2.09`, `dchi2 = +5.76`.
- **`JUMP_DET` trail-clipping contrast**: `121346` (`trail = 0.107"`, `p_V = 0.068`): `6.0-13.4%` `JUMP_DET` pixels (`r <= 7 px`), `R_F213 = 1.00`; `12697 Verhaeren` (`trail = 0.584"`, `p_V = 0.046`): `51.0-70.5%` `JUMP_DET` pixels, `R_F213 = 2.56`.

## Inferred
- **Epistemic boundary for metallic composition**: Optical-to-2.13 um reflectance combined with geometric optical albedo identifies **M-type / Xk-type metallic-core asteroid candidates**. High metal and siderophile enrichment (Fe, Ni, Pt, Au, Ir) is inferred strictly by analogy with iron meteorites and radar-confirmed high-radar-albedo M-type asteroids (e.g., 16 Psyche, 216 Kleopatra), **not** directly detected via elemental spectral lines.
- Because `(545220) 2011 CR47` lacks a published thermal geometric albedo `p_V`, its featureless red 8-band spectrum is degenerate between a metallic M-type (`p_V = 0.10-0.35`) and a dark primitive P/D-type (`p_V < 0.08`); thermal-IR radiometry (e.g., NEO Surveyor / JWST) or radar albedo follow-up is required to distinguish these classes.
- The two moderate-albedo featureless neutral bodies `(121827) 2000 BG12` (`p_V = 0.123`) and `(256345) 2006 XG39` (`p_V = 0.122`) are consistent with Bus-DeMeo `Xc`-type (low-slope X-complex, analogous to 21 Lutetia) or transitional C/X compositions rather than red-sloped Psyche-like `Xk/M` surfaces.
- Future Roman WFI moving-object spectrophotometry requires either short exposures (`trail <= 0.20"`, `< 1.8 px`) or custom ramp-level reprocessing with moving-object-aware `JUMP_DET` masking to avoid `+0.7 to +1.2 mag` artificial 2 um excesses.

## Confidence
- **High** for the `romancal 1.2.0` wavelength-dependent `JUMP_DET` trail-clipping systematic (proved independently by trail-length binning across 167 asteroids, 21 dark `p_V < 0.08` C-types, 52 ESA Gaia DR4 SSO optical spectra, and direct L2 pixel DQ maps of `121346` vs `12697`).
- **Moderate-to-high** for the 16 zero-trailing 7-to-8-band reflectance classifications (all verified on unblended L2 pixels with in-field Gaia DR4 G2V solar calibration and 57-minute non-monotonic cadence in Program 1052).
- **Moderate (candidate)** for `(545220) 2011 CR47` as a metallic M-type candidate: its 8-band spectrum passes all pre-registered Xk/M spectral cuts, but it has `max|dm_exp12| = 0.46 mag` in `F213` (noise at `S/N ~ 6-8` in `F213` plus possible short-period rotation) and lacks a thermal albedo `p_V` measurement to rule out a dark P/D-type asteroid.

## Left out
- Program 1020 trailed asteroids (`trail >= 0.25"`, `N = 159`) are excluded from metallic M-type candidate selection due to the proved `JUMP_DET` ramp-clipping bias (re-fitting raw L1/L2 ramps without jump flagging was outside this commissioning catalog/L2 scope).
- Program 1052 asteroids fainter than `V = 22.4` or landing on the remaining 3 low-yield detectors (`wfi05, 10, 11`, 3 bright objects) were not extracted from L2 `_cal.asdf` to respect shared-machine bandwidth limits; Program 1054 (Galactic bulge, <=3 filters/day) and high-ecliptic-latitude programs (`|b_ecl| > 33 deg`) were excluded by cadence/geometry.
- Uncatalogued moving-object tracklet discovery was not prioritized once 4,003 known asteroids were identified in Programs 1020 and 1052.

## Open questions
- What are the thermal geometric albedos `p_V` of `(545220) 2011 CR47` and `(415806) 2001 PS` from NEOWISE-R/WISE single-exposure stacking or future NEO Surveyor thermal IR observations?
- Can raw Roman L1 ramp refitting with moving-aperture jump suppression recover unbiased 7-band reflectance for the 159 trailed Program 1020 main-belt asteroids?

## Reproduce
Run `sh findings/code/roman-8band-metallic-asteroid-search/run_all.sh` to verify all 16 zero-trailing pre-registered classifications and reproduce the 200-permutation wavelength-shuffled null controls directly from the bundled tables.

## Skydex entries tested
- Checked the full isolated Skydex findings mirror (`2026-12-13`) for Programs 1020 and 1052 and via 30 arcsec cone searches around all 16 zero-trailing asteroids. Program 1052 has 0 existing Skydex entries. None of the 14 main-belt/Trojan asteroids match any existing entry; only the 2 known TNOs `(2001 ON108)` and `(523730) 2014 OH394` appear as astrometric tracklets in `roman-1020-kbo-candidates` (no 7-band spectrophotometric taxonomy).

## Corrections
