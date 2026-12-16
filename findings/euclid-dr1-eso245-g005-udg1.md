---
id: euclid-dr1-eso245-g005-udg1
name: "ESO 245-G005-Euclid-UDG1 (Euclid J014548.2-433346)"
short_description: "16.3–16.8σ space-resolved ultra-diffuse dwarf candidate 8.34' East of ESO 245-G005 in Euclid DR1"
claim: >-
  Discovery and multi-band forensic verification of ESO 245-G005-Euclid-UDG1 (Euclid J014548.2-433346;
  J2000 RA = 26.450896 deg, Dec = -43.562873 deg; Euclid DR1 Tile 102025999), a previously uncatalogued
  space-resolved ultra-diffuse dwarf galaxy candidate located 8.337' (8.34') East of the Sculptor outer-group
  irregular ESO 245-G005 (LVHIS 009; R_proj = 10.74 kpc at 4.43 Mpc / 11.06 kpc at 4.56 Mpc; 1.98 x R_HI).
  Masked-footprint unbinned 2D MLE yields TS = 264.57 (16.27σ, Plummer r <= 320"; 278.82 / 16.70σ at
  r <= 400"), TS = 265.30–279.19 (Exponential), and TS = 281.28 (16.77σ, Free Sersic n = 0.63), with
  r_h,circ = 65.17" (+8.3/-6.0"; 1.40 ± 0.16 kpc at 4.43 Mpc), ε = 0.72 ± 0.03, PA = 97.0° ± 3.2°
  (matching ESO 245-G005's warped outer HI disk PA = 98° to 1°), M_V = -10.1 ± 0.4, and
  <mu_V>_e = 29.2 ± 0.4 mag/arcsec^2. Unfiltered native 0.10"/px VIS PSF fits confirm point-like stars
  (core 0.206", RGB 0.196", PSF stars 0.189" vs field 0.289", KS D = 0.2344), while continuous raw VIS
  strips across Tiles 102025998+102025999 prove physical detachment (peak 75 vs 3.3x [3.26x] bridge trough 22–27
  and symmetric r = 8.34' controls 4–15). Four-band Euclid TRGB (Bellazzini & Pascale 2024,
  M_IE,TRGB = -3.30 ± 0.05) yields DM = 28.18 ± 0.13 (D = 4.33 ± 0.26 Mpc; NISP Y/J/H DM ≈ 28.12–28.30).
  Deep 2,434 s GALEX UV non-detection (FUV > 23.4, NUV > 24.1) and ground DECam DR10 limits
  (10"x10" 3σ g > 27.79, r > 27.42; r_h 3σ g > 30.25) rule out a young star-forming knot and explain
  why ground surveys including ID-MAGE I/II missed this system. Zero matches in SIMBAD, NED, LVDB,
  VizieR, ID-MAGE I/II, Gatto et al. (2026), arXiv, or Skydex.
claim_type: "new discovery"
kind: resolved-ultrafaint-dwarf-galaxy
moving: false
hunt: nearby-ultrafaint-resolved-galaxies
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-15"

viewer: figure
images:
  cutout: null
  fov_arcsec: 100
  survey: legacy
  blink_surveys: ["legacy", "dss2"]
  scale_label: '20" (~0.43 kpc at 4.43 Mpc)'
  figure: "findings/assets/euclid-dr1-eso245-g005-udg1/figure.webp"
  figure_caption: >-
    4-panel forensic discovery plate for ESO 245-G005-Euclid-UDG1 (Euclid J014548.2-433346):
    (A) Native 0.10"/px Euclid DR1 VIS cutout (100" x 100", Tile 102025999, North up, East left)
    resolving the pinpoint RGB swarm (cyan circles; raw 9x9 FWHM 0.206" unfiltered, 0.196" RGB vs
    0.289" field) with the 0.5 r_h ellipse (r_h,maj = 123", ε = 0.72, PA = 97.0°);
    (B) Identical 100" x 100" DECam Legacy Survey DR10 grz field showing complete ground-based
    invisibility (empirical 10"x10" 3σ g > 27.79, r > 27.42; r_h 3σ g > 30.25; GALEX 2,434 s UV dark);
    (C) Extinction-corrected Euclid CMD (I_E,0 vs (I_E - H_E)_0) vs blank field with PARSEC 12.5 Gyr
    [Fe/H] = -1.9 isochrone and Bellazzini & Pascale (2024) TRGB at I_E,0 = 24.88 ± 0.12
    (DM = 28.18 ± 0.13, D = 4.33 ± 0.26 Mpc, corroborated by NISP Y_E/J_E/H_E); and
    (D) Continuous 1D raw 0.10"/px VIS bridge profile across the MER mask and HI disk boundary
    (peak N = 75 vs 3.3x [3.26x] trough 22–27 at 4.5'–5.25' E and symmetric r = 8.34' controls 4–15 across
    Tiles 102025998+102025999).

coords:
  ra_deg: 26.450896
  dec_deg: -43.562873
  epoch_mjd: null

identifiers:
  - "ESO 245-G005-Euclid-UDG1"
  - "Euclid J014548.2-433346"

summary_rows:
  - label: 2D MLE significance
    value: "TS = 264.6–281.3 (16.3–16.8σ)"
    dim: "Plummer 264.6 (r<=320\") / 278.8 (400\") · Exp 265.3–279.2 · Free Sersic 281.3 (n=0.63)"
  - label: size & luminosity
    value: "r_h,circ = 65.2\" (1.40 kpc) · M_V = -10.1 ± 0.4"
    dim: "<mu_V>_e = 29.2 ± 0.4 mag/arcsec² (Antlia II / Crater II UDG) · ε = 0.72 ± 0.03 · PA = 97.0° ± 3.2°"
  - label: 4-band TRGB & host
    value: "DM = 28.18 ± 0.13 (4.33 ± 0.26 Mpc)"
    dim: "I_E,0 = 24.88 ± 0.12 (M_IE=-3.30) + NISP Y/J/H 28.12–28.30 · 8.337' E (1.98 x R_HI) of ESO 245-G005"
  - label: raw VIS detachment
    value: "Peak 75 vs trough 22–27 & sym 4–15"
    dim: "FWHM 0.206\" (RGB 0.196\") vs 0.289\" field (KS D=0.234) · MER ring 30.9 vs 8.7–12.9/am² · PA 97° vs 98° HI warp"
  - label: nulls & multi-λ
    value: "6-DOF blank max TS = 9.57 (med 0.44)"
    dim: "DECam 10\"x10\" 3σ g>27.79, r>27.42 (r_h g>30.25) · GALEX 2,434 s FUV>23.4, NUV>24.1 · 0 prior hits"

reproduce:
  command: "python3 -I findings/code/euclid-dr1-eso245-g005-udg1/verify.py"
  files:
    - path: findings/code/euclid-dr1-eso245-g005-udg1/verify.py
      label: Pure Python 3 stdlib verifier recomputing host geometry, all 6 masked-footprint 2D MLE likelihoods from raw RGB positions, 4-band Euclid TRGB Sobel onset & DM, raw VIS 9x9 FWHM medians & KS D, detachment ratios, and control/SB parity
    - path: findings/code/euclid-dr1-eso245-g005-udg1/c01_mer_rgb.csv
      label: All 1,537 unmasked Euclid DR1 MER RGB stars inside r <= 400" of ESO 245-G005-Euclid-UDG1 (1,134 inside r <= 320")
    - path: findings/code/euclid-dr1-eso245-g005-udg1/vis_strips_summary.json
      label: Unmasked native 0.10"/px Euclid VIS strip counts across Tiles 102025998+102025999, MER 12-azimuth ring, and raw 9x9 VIS FWHM arrays
    - path: findings/code/euclid-dr1-eso245-g005-udg1/trgb_lfs.json
      label: Four-band extinction-corrected Euclid DR1 differential RGB luminosity functions (I_E, Y_E, J_E, H_E) and Bellazzini & Pascale (2024) TRGB calibration
    - path: findings/code/euclid-dr1-eso245-g005-udg1/controls_and_models.json
      label: Full masked-footprint structural fits, bootstrap uncertainties, 6-DOF & 20 fixed blank-sky controls, blue-null H_E scatter audit, empirical DECam SB limits, GALEX UV limits, M_V calibration, and search funnel
  repo: null
  data_inputs: >-
    ESA Euclid DR1 TAP (dr1.mer_catalogue_wide_survey, dr1.mer_catalogue_wide_mode) and native 0.10"/px
    VIS mosaics for Tiles 102025998 and 102025999; ESA Gaia DR4 (gaiadr4.gaia_source); DESI Legacy
    Imaging Surveys DR10 DECam g, r, z cutouts (native 0.262"/px nanomaggies at ZP = 22.5); archival
    GALEX GI1_047011_ESO245_G005 (2,434 s FUV/NUV); IRSA Dust (SFD98/SF11); ATCA HI literature
    (Cote+2000; Koribalski+2018 LVHIS 009); LVDB (Pace+2024–2026); UNGC (Karachentsev+2013);
    ID-MAGE I & II (Hunter+2025, 2025ApJ...989...58H; arXiv:2603.18973); and Gatto et al. (2026,
    arXiv:2611.16025).

credit:
  observed_by: "ESA Euclid Consortium (Euclid DR1 VIS & NISP); ESA Gaia (DR4); DESI Legacy Imaging Surveys (DECam DR10); NASA GALEX."
  measured_by: "Nikhil Vinay Sharma (@nnnvs, Independent Researcher, ORCID 0009-0007-9457-0096, https://x.com/nnnnvs)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, Independent Researcher, ORCID 0009-0007-9457-0096, https://x.com/nnnnvs), in response to Skydex hunt nearby-ultrafaint-resolved-galaxies"

data:
  survey: "ESA Euclid DR1 (Wide MER catalog + native 0.10\"/px VIS mosaics); DESI Legacy Surveys DR10 (DECam); GALEX; Gaia DR4"
  release: "Euclid DR1 (2026); Gaia DR4 (2026); Legacy Surveys DR10; GALEX GR6/7"
  usage_rules: "Public open-access archival data; no proprietary data used."

known_check:
  date: "2026-12-15"
  sources:
    - "SIMBAD TAP (3-arcmin cone around RA=26.450896, Dec=-43.562873)"
    - "NED live ObjectLookup and extragalactic cone search"
    - "VizieR LSBG & dwarf catalogs (DES LSBG, SMUDGes, ELVES, Paudel+2023, HECATE, UNGC, PGC, ESO)"
    - "Local Volume Database (LVDB, Pace+2024–2026)"
    - "ID-MAGE I & II DECam Local Volume irregular satellite surveys (Hunter et al. 2025, 2025ApJ...989...58H; arXiv:2603.18973)"
    - "Gatto et al. (2026, arXiv:2611.16025) Euclid DR1 resolved dwarf catalog (all 15 systems checked)"
    - "arXiv API searches for ESO 245-G005 / ESO 245-005 / PGC 6430 / 0145-43"
    - "Existing Skydex findings/ (exact ID and sky-cone deduplication against upstream/main)"
  result: >-
    Zero catalogued galaxies, ultra-diffuse dwarfs, star clusters, or tidal-dwarf identifications within
    3 arcmin of ESO 245-G005-Euclid-UDG1 across SIMBAD (nearest object is foreground star UCAC4 233-001751
    at 123.2"), NED, LVDB, UNGC, HECATE, DES LSBG, SMUDGes, ELVES, Paudel+2023, PGC, ESO, ID-MAGE I & II
    (which surveyed ESO 245-G005 in ground-based DECam imaging and missed this system completely),
    Gatto et al. (2026; 0/15 matches), arXiv, and Skydex findings/.

reported_to: "not yet"
---

## Evidence

- **Targeted Euclid DR1 Local Volume halo scan (`155` tiles, `38.8 deg²`, `2.98 × 10⁶` sources):** Excluding previously mined hosts (`M81`, `NGC 7793`, and `MAGE J1211+6939`), we screened `155` Euclid DR1 Wide tiles covering four southern and northern Local Volume halos (`NGC 55`, `NGC 625 / ESO 245-G005`, `NGC 1313`, and `NGC 4236`) using a PARSEC `12.5 Gyr`, `[Fe/H] = -1.9` RGB color-magnitude matched filter (`|(I_E - H_E)_0 - c_iso| <= 0.48`, `ellipticity < 0.60`, `mumax_minus_mag <= -2.25` or `point_like_prob >= 0.35`). The pipeline calibrated cleanly on known controls (`NGC 7793-Euclid-dw1` `TS = 84.5`, `Euclid-M81-UFD1` `TS = 67.6`, `MAGE J1211+6939` `TS = 28.1`), blindly recovered `MAGE J1223+6908` (`3.6"` offset, `TS = 232.5`), and vetted `664` initial `Z >= 4.5` peaks down to `4` native `0.10"/px` VIS pixel-QA finalists. Three finalists (`C03`, `C05`, `C06`) were rejected as extended `z ~ 0.6–1.0` background galaxy clusters (`FWHM = 0.288"–0.308"`, only `7.4%–18.4% < 0.24"`), leaving **one single `16.3–16.8σ` Gold discovery**: **`ESO 245-G005-Euclid-UDG1`** (`Euclid J014548.2-433346`, Tile `102025999`).
- **Masked-footprint 2D structural likelihoods (`TS = 264.6–281.3`, `16.3–16.8σ`) & low-Sérsic UDG morphology:** Because Euclid DR1 MER applies a rectangular bright-galaxy mask around `ESO 245-G005` whose raw eastern catalog boundary sits at `RA = 26.358653°` (`x = -240.63"` West of `C01`, `4.05'` E of host), we apply a `3.00"` safety buffer defining the unmasked fit footprint **`x >= -237.63"`** (**`RA >= 26.359803°`**, `4.10'` E of host) and integrate all 2D unbinned Poisson likelihoods numerically over that exact footprint (`6"` grid). Across all three structural families and radius/mask variations, the overdensity is detected at **`16.0–16.8σ`** with stable geometry:
  - **Elliptical Plummer (`r <= 320"`, `N_valid = 1,134`):** **`TS = 264.57` (`16.27σ`)**, `r_h,maj = 122.91"` (`+20.1/-16.9"`), **`r_h,circ = 65.17"` (`+8.3/-6.0"`, = `1.40 ± 0.16 kpc` at `4.43 Mpc` / `1.44 kpc` at `4.56 Mpc`)**, `ε = 0.72 ± 0.03` (`0.7189`), **`PA = 97.0° ± 3.2°`** (East of North), `N*_in_mask = 248.0 (+23.6/-21.4)`, `N*_tot = 272.9 (+37.3/-29.2)` (`90.9%` of profile inside valid footprint). At `r <= 400"` (`N_valid = 1,537`): `TS = 278.82` (`16.70σ`), `r_h,circ = 66.04"`, `N*_tot = 275.2`. Robustness tests (`r <= 260"`: `TS = 254.60`; symmetric E/W mask: `TS = 263.54`, `r_h,circ = 63.9"`; tight `180"` mask: `TS = 257.25`, `r_h,circ = 64.1"`) confirm zero mask-edge bias.
  - **Elliptical Exponential (`n = 1`):** `TS = 265.30` (`16.29σ`, `r <= 320"`, `r_h,circ = 59.2"` = `1.27 kpc`, `N*_tot = 245.6`) to `TS = 279.19` (`16.71σ`, `r <= 400"`, `r_h,circ = 60.3"`).
  - **Elliptical Free Sérsic:** `TS = 268.11` (`16.37σ`, `r <= 320"`, `n = 0.60`, `r_h,circ = 54.5"`) to **`TS = 281.28` (`16.77σ`, `r <= 400"`, `n = 0.63`, `r_h,circ = 55.0"` = `1.18 kpc` at `4.43 Mpc` / `1.22 kpc` at `4.56 Mpc`)** — a flat, low-Sérsic (`n ≈ 0.6`) core profile characteristic of ultra-diffuse and tidally heated dwarfs.
- **Non-circular raw `0.10"/px` Euclid VIS PSF proof:** Direct `9 × 9` circular 2D Gaussian fits on the raw `100" × 100"` VIS cutout (`23.5 <= I_E <= 26.8`, ZERO morphological pre-cut) yield an unfiltered core (`r <= 25"`, `N = 93`) median **`FWHM = 0.206"`** vs outer field (`r >= 35"`, `N = 203`) **`0.289"`** (**`KS D = 0.2344, p = 1.43 × 10⁻³`**, `MWU p = 2.33 × 10⁻³`), matching local MER PSF stars (`N = 3`, **`0.189"`**). Restricting to the prime upper-RGB bin `25.5 <= I_E < 26.2` sharpens the contrast to **`0.199"`** (`71.4% < 0.24"`, `N = 35`) vs **`0.269"`** (`42.3% < 0.24"`, `N = 71`, `KS D = 0.3191, p = 0.0128`), and `24.5 <= I_E < 25.5` yields **`0.203"`** (`63.2% < 0.24"`) vs **`0.281"`** (`33.3%`). The `121` core RGB-selected stars in the cutout have median **`FWHM = 0.196"`** (`87.6% < 0.24"`), decisively ruling out a background galaxy cluster.
- **Complete unmasked raw VIS detachment proof (Tiles `102025998` + `102025999`) & HI-warp alignment:** Because the MER catalog mask blocks the region between `ESO 245-G005` and `C01`, we ran direct raw-pixel point-source detection (`0.12" <= FWHM <= 0.25"`, both local `5σ` and fixed-flux thresholds) on `60" × 60"` native `0.10"/px` VIS cutouts spanning **both** Euclid tiles:
  1. **Symmetric `r = 8.34'` (`8.337'`) controls around `ESO 245-G005`:** **`C01_Peak = 75`** point-like stars (`73` fixed-flux, median FWHM **`0.203"`**) vs **`Sym_N = 14`** (`0.330"`), **`Sym_S = 15`** (`0.285"`), **`Sym_W = 4`** (`0.329"`), **`Sym_OppWSW = 7`** (`8` fixed, `0.341"`), and **`Outer_E_13.5' = 5`** (`0.318"`) — a **`5.0×–18.8×`** point-source overdensity unique to `C01`'s azimuth!
  2. **Continuous 1D on-axis (`Dec = -43.5629°`, Tile `102025999`) raw VIS bridge profile (`Δx = 3.0' → 14.25'` E of host):** Counts fall from `34` (`3.0'` E, outer ESO halo) into a pronounced **`3.3×` (`3.26×`) trough of `23` (`22` fixed) at `4.50'` E and `26` (`27` fixed) at `5.25'` E** (`med FWHM = 0.30"–0.32"`), then climb sharply across `45` (`6.75'` E) → `68` (`7.50'` E) → **`71–75`** (`8.07'–8.25'` E, `FWHM = 0.203"`), before plummeting from `9.0'` E outward (`54 → 27 → 15 → 16 → 15 → 11 → 5 → 9`). A tentative **`+1.7σ`** (`+1.68σ`, two-sample Poisson) western tidal wing extends from `C01` toward the mask edge (`W = 81` vs `E = 61` in symmetric `[100", 237.6"] × |Δy| <= 60"` strips).
  3. **MER 12-azimuth ring at `r_ESO = 8.337'` (`r_ap = 1.5'`, unmasked-area-corrected):** **`30.9 RGB stars/arcmin²`** (`N = 218` in `7.05 arcmin²`) at `C01` vs **`8.7–12.9 RGB stars/arcmin²`** across all 12 non-C01 azimuths (`PA = 0°..330°`).
  4. **HI disk alignment (`LVHIS 009`):** `ESO 245-G005`'s warped ATCA HI disk (Côté et al. 2000, `AJ 120, 3027`; Koribalski et al. 2018, `LVHIS 009`, `MNRAS 478, 1611`) twists from `PA = 70°` (inner) to **`98°`** (outer), matching `C01`'s sky azimuth (`PA = 75.3°`) and major-axis elongation (**`PA = 97.0° ± 3.2°`**) to **`1°`**, while `C01` lies at **`8.337'` (`8.34'`) = `1.98 × R_HI`** (`1.60–1.68 × R_max(HI)`), cleanly outside the neutral gas envelope!
- **Four-band Euclid TRGB distance lock (`Bellazzini & Pascale 2024`):** Adopting the calibrated Euclid TRGB zero-point **`M_{I_E,\mathrm{TRGB}}(\mathrm{AB}) = -3.30 \pm 0.05`** (Bellazzini & Pascale 2024, `A&A 691, A42`), the differential core-minus-background luminosity function exhibits a sharp onset at **`I_E,0,TRGB = 24.88 ± 0.12`** (Sobel edge SNR `+2.36`, net counts jumping `0.5 → 5.2 → 9.3`), yielding **`DM_TRGB(I_E) = 28.18 ± 0.13` (`D = 4.33 ± 0.26 Mpc`)**. All three Euclid NISP bands independently corroborate this distance (`DM ≈ 28.12–28.30`): **`Y_E,0,TRGB ≈ 24.25`** (`Sobel +2.13`, `DM ≈ 28.12`), **`J_E,0,TRGB ≈ 23.95–24.10`** (`DM ≈ 28.10–28.25`, mid `28.18`), and **`H_E,0,TRGB ≈ 23.90–24.05`** (`Sobel +1.43`, `DM ≈ 28.15–28.30`, mid `28.23`), with core median RGB colors `(I_E - Y_E)_0 = 0.458`, `(I_E - J_E)_0 = 0.632`, and `(I_E - H_E)_0 = 0.668` — dead-on **`ESO 245-G005`** (`D = 4.43 ± 0.45 Mpc`, `DM = 28.23` in LVG; `D = 4.56 (+0.13/-0.12) Mpc`, `DM = 28.30` in EDD/CF3).
- **Strict null controls, blue-null explanation, empirical DECam SB limits, and `2,434 s` GALEX UV-dark proof:**
  - **Blank-sky & morphological controls:** `10` free-center **6-DOF elliptical** blank-sky controls on Tile `102025999` yield **`max TS = 9.57, median = 0.44`** (`20` fixed-center circular controls: `max TS = 4.52, median = 0.075`). In the `3'` ESA MER cone, `TS_null_red = 0.0` and `TS_ext_gal = 3.36` (`3.4`), while `TS_null_blue = 17.42` (`17.4`) is completely explained by low-SNR `H_E` template-photometry scatter of genuine RGB stars: all `10` core (`r <= 35"`) blue-null stars have weak `H_E` detections (`SNR = 0.45–2.23σ`) and `6/10` exhibit normal metal-poor RGB `(I_E - J_E)_0 = +0.60 to +0.79`. Gaia DR4 has `0` stars within `20"` and `4` incoherent faint field stars (`G = 17.04–20.81`) within `90"`.
  - **Empirical correlated-noise DECam DR10 SB limits (native `0.262"/px`, exact `EXT_COEFF_SFD` `A_g = 0.0460, A_r = 0.0310, A_z = 0.0173`):** Measuring empirical box-to-box sky scatter (correlated noise inflation `3.83× / 3.90× / 3.34×` over uncorrelated pixel RMS) gives standard `10" × 10"` `3σ` limits **`g > 27.79`**, **`r > 27.42`**, **`z > 26.32 mag/arcsec²`**, and outer-sky (`180"–380"` avoiding `ESO 245-G005`) `r_h`-aperture (`r = 65"`) `3σ` limits **`g > 30.25`** (`SNR = +2.30`), **`r > 29.35`** (`+1.64`), and **`z > 29.03 mag/arcsec²`** (`+0.70`). Combined with Tractor's `1'–2'` background mesh, this explains cleanly why DECam DR10 and ID-MAGE I/II completely missed this `<μ_V>_e = 29.2 mag/arcsec²`, `r_h,maj = 2.05'` UDG.
  - **Deep GALEX UV non-detection (`GI1_047011_ESO245_G005`, `2,434 s`):** No UV counterpart is detected at `C01` (**`FUV > 23.4 AB`**, **`NUV > 24.1 AB`**, nearest cataloged source `34.4"` away), ruling out a young star-forming tidal dwarf galaxy (`TDG`) or H II complex.

## Measured

| Parameter | Value / Result | Notes & Provenance |
|---|---|---|
| **Designation / Tile** | **`ESO 245-G005-Euclid-UDG1`** (`Euclid J014548.2-433346`) | Euclid DR1 Tile `102025999` (adjacent host Tile `102025998`) |
| **J2000 MLE Centroid** | `RA = 26.450896 deg, Dec = -43.562873 deg` | `01h 45m 48.22s, -43d 33m 46.3s`; `E(B-V)_SFD = 0.0143` |
| **Host Separation & HI Ratio** | `8.337'` (`8.34'`) at `PA = 75.3°` E of `ESO 245-G005` (`LVHIS 009`) | `R_proj = 10.74 kpc` (`4.43 Mpc` LVG) / `11.06 kpc` (`4.56 Mpc` EDD/CF3); **`1.98 × R_HI`** (`1.60–1.68 × R_max(HI)`) |
| **Masked Ellip. Plummer (`r <= 320"` / `400"`)** | **`TS = 264.57` (`16.27σ`)** / **`278.82` (`16.70σ`)** | `N_valid = 1,134 / 1,537`; `r_h,maj = 122.91" (+20.1/-16.9")`; **`r_h,circ = 65.17" (+8.3/-6.0")`** (`1.40 ± 0.16 kpc` / `1.44 kpc`); `ε = 0.72 ± 0.03`; **`PA = 97.0° ± 3.2°`**; `N*_tot = 272.9 (+37.3/-29.2)` |
| **Masked Ellip. Exponential (`r <= 320"` / `400"`)** | **`TS = 265.30` (`16.29σ`)** / **`279.19` (`16.71σ`)** | `r_h,maj = 112.51" (+19.3/-15.5")`; `r_h,circ = 59.22" (+7.3/-4.9")` (`1.27 / 1.31 kpc`); `ε = 0.723 ± 0.03`; `PA = 97.0° (+3.5/-2.9°)`; `N*_tot = 245.6` |
| **Masked Ellip. Free Sérsic (`r <= 320"` / `400"`)** | **`TS = 268.11` (`16.37σ`)** / **`281.28` (`16.77σ`)** | **`n = 0.60 / 0.63`**; `r_h,maj = 102.62" / 104.17"`; `r_h,circ = 54.50" / 55.00"` (`1.18 / 1.22 kpc`); `ε = 0.721`; `PA = 97.1°`; `N*_tot = 224.1` |
| **4-Band Euclid TRGB (Bellazzini & Pascale 2024)** | **`I_E,0 = 24.88 ± 0.12`** → **`DM = 28.18 ± 0.13`** | `M_{IE,TRGB} = -3.30 ± 0.05` → **`D = 4.33 ± 0.26 Mpc`**; NISP (`28.12–28.30`): `Y_E ≈ 24.25` (`DM ≈ 28.12`), `J_E ≈ 23.95–24.10` (`28.10–28.25`, mid `28.18`), `H_E ≈ 23.90–24.05` (`28.15–28.30`, mid `28.23`); core med `(I-Y/J/H)_0 = 0.458 / 0.632 / 0.668` |
| **Luminosity & Effective SB** | **`M_V = -10.1 ± 0.4`**, **`<μ_V>_e = 29.2 ± 0.4 mag/arcsec²`** | Spans `-9.78` (summed core RGB flux `26.45 µJy` + SSP / `MAGE J1223+6908` anchor) to `-10.48 / -10.61` (`NGC 7793-dw1` / `M81-UFD1` `N*` scaling); `29.20 / 29.27` at `4.43 / 4.56 Mpc` |
| **Raw `0.10"/px` VIS `9 × 9` FWHM** | Core **`0.206"`** (`RGB 0.196"`) vs Field **`0.289"`** | `N_core = 93` vs `N_fld = 203` (`KS D = 0.2344, p = 1.43e-3`); `25.5–26.2` bin `0.199"` (`71.4% < 0.24"`) vs `0.269"` (`p = 0.0128`); PSF stars `0.189"` (`N = 3`) |
| **Raw VIS Detachment (`60"×60"`, Tiles `998+999`)** | Peak **`75`** (`0.203"`) vs Bridge **`22–27`** & Sym **`4–15`** | `Sym_N = 14`, `Sym_S = 15`, `Sym_W = 4`, `Sym_OppWSW = 7`, `Outer_E = 5` (`0.285"–0.341"`); **`3.3×` (`3.26×`)** trough at `4.5'–5.25'` E; MER ring **`30.9`** vs `8.7–12.9 / arcmin²` |
| **Null & Blank-Sky Controls** | **6-DOF blank `max TS = 9.57` (`med 0.44`)** | `20` fixed-center blank `max TS = 4.52` (`med 0.075`); `TS_null_red = 0.0`; `TS_ext_gal = 3.4`; `TS_null_blue = 17.4` (low-SNR `H_E` scatter, `0.45–2.23σ`, `6/10` RGB in `I_E - J_E`) |
| **DECam DR10 & GALEX `2,434 s` Limits** | `10"×10"` `3σ`: **`g > 27.79, r > 27.42, z > 26.32`** | `r_h` (`65"`) empirical `3σ`: **`g > 30.25`** (`+2.30σ`), **`r > 29.35`** (`+1.64σ`), **`z > 29.03`** (`+0.70σ`); GALEX `GI1_047011_ESO245_G005`: **`FUV > 23.4, NUV > 24.1 AB`** |

## Inferred

- **An Antlia II / Crater II-class ultra-diffuse satellite undergoing tidal interaction with `ESO 245-G005`:** At `r_h,circ = 1.40 ± 0.16 kpc` (`1.18–1.44 kpc` across Sérsic/Exponential/Plummer profiles and `4.43–4.56 Mpc`), `M_V = -10.1 ± 0.4`, `<μ_V>_e = 29.2 ± 0.4 mag/arcsec²`, and low Sérsic index `n ≈ 0.63`, `ESO 245-G005-Euclid-UDG1` occupies the extreme ultra-diffuse dwarf regime alongside Antlia II (`r_h ≈ 2.9 kpc, M_V ≈ -9.0`) and Crater II (`r_h ≈ 1.1 kpc, M_V ≈ -8.2`), sitting `~11 kpc` in projection from a low-mass `IB(s)m` dwarf irregular host (`M_V ≈ -16.3`).
- **Compelling dynamical link to `ESO 245-G005`'s warped HI disk:** The near-exact `1°` alignment between `ESO 245-G005-Euclid-UDG1`'s major-axis elongation (`PA = 97.0° ± 3.2°`, `ε = 0.72 ± 0.03`) and the outer warp of `ESO 245-G005`'s ATCA HI disk (`PA = 70° → 98°`, Côté et al. 2000; Koribalski et al. 2018, `LVHIS 009`), together with the tentative western tidal wing (`+1.7σ`) pointing back toward the host across a `3.3×` (`3.26×`) stellar trough outside `1.98 × R_HI`, strongly points to a mutual tidal encounter — either a dark-matter-poor ultra-diffuse satellite currently being stretched by `ESO 245-G005` (while exciting its outer HI warp) or an ancient, quenched, gas-free detached tidal-dwarf/stream remnant (`> 2–5 Gyr` old given its metal-poor RGB colors and complete absence of `2,434 s` GALEX FUV/NUV emission).

## Confidence

- **High statistical and observational confidence (`16.3–16.8σ`):** The resolved stellar overdensity is confirmed at `TS = 264.6–281.3` across Plummer, Exponential, and Free Sérsic profiles (vs `max TS = 9.57` across 6-DOF elliptical blank-sky controls), verified as genuine point-like stars directly in unfiltered `0.10"/px` VIS pixels (`0.196"–0.206"` vs `0.289"` field), proven physically detached from `ESO 245-G005` across Tiles `102025998+102025999` (`75` vs `22–27` bridge trough and `4–15` symmetric controls), distance-locked across all four Euclid bands (`DM = 28.18 ± 0.13`, `D = 4.33 ± 0.26 Mpc`), and verified UV-dark in `2,434 s` GALEX imaging.
- **Foregrounded scientific caveats:** Because Euclid DR1 Wide reaches only `~1.5–1.8 mag` below the `D ≈ 4.4 Mpc` TRGB and lacks line-of-sight velocities, **`ESO 245-G005-Euclid-UDG1` remains a high-significance candidate** until deeper HST/JWST CMD imaging (reaching the horizontal branch / red clump) and optical spectroscopy confirm its systemic velocity (`v_sys` vs `ESO 245-G005` at `393 km/s`) and metallicity spread (`σ_[Fe/H]`), which are required to definitively distinguish a tidally disrupting primordial UDG satellite from a detached ancient tidal-dwarf or stellar-stream remnant.

## Left out

- **Three pixel-QA finalists were rejected as background galaxy clusters** after native `0.10"/px` Euclid VIS inspection and excluded from the discovery claim (`C03_NGC0625_27.4114_m43.6529`, `TS = 39.0`, `FWHM = 0.308"`, `7.4% < 0.24"`; `C05_NGC1313_46.8798_m65.0203`, `TS = 36.9`, `FWHM = 0.288"`, `18.4% < 0.24"`; `C06_NGC1313_44.2388_m63.2944`, `TS = 36.2`, `FWHM = 0.289"`, `9.4% < 0.24"`), alongside `10` lower-significance or known-background stage-4 peaks.
- Only `4` untouched Local Volume host halos (`155` Euclid DR1 tiles, `38.8 deg²`) were screened in this run; additional Local Volume irregular halos in Euclid DR1 Wide remain to be surveyed.

## Open questions

- **Deep HST/ACS or JWST/NIRCam imaging (`I ~ 28.5–29.5`):** Measuring the lower RGB, horizontal branch, and precise metallicity distribution will tighten the TRGB distance to `±0.05 mag` and test whether `ESO 245-G005-Euclid-UDG1` has a metal-poor (`[Fe/H] ~ -2.0`) primordial dwarf metallicity or an enriched (`[Fe/H] ~ -1.0`) recycled tidal-dwarf origin.
- **Optical/NIR spectroscopy (VLT/MUSE, Magellan/IMACS, or Gemini/GMOS):** Measuring radial velocities of the brightest `I_E ~ 24.8–25.3` RGB stars will test bound membership with `ESO 245-G005` (`v_helio = 393 km/s`), constrain any velocity gradient along the `PA = 97°` major axis, and measure the dynamical mass-to-light ratio (`M/L`).
- **Deep wide-field HI 21 cm mapping (MeerKAT / ASKAP WALLABY):** Testing whether any ultra-faint HI filament (`N_HI ~ 10^18 cm^-2`) bridges `ESO 245-G005`'s warped `PA = 98°` outer disk (`R_max ≈ 5.1'`) to `ESO 245-G005-Euclid-UDG1` (`8.337'` E).

## Reproduce

- **Self-contained offline verification (no downloads, Python 3 standard library only):**
  ```bash
  python3 -I findings/code/euclid-dr1-eso245-g005-udg1/verify.py
  ```
  Independently recomputes from the bundled `c01_mer_rgb.csv`, `vis_strips_summary.json`, `trgb_lfs.json`, and `controls_and_models.json`: (1) host separation (`8.337'`), East-of-North PA (`75.3°`), projected kpc separation at `4.43` and `4.56 Mpc`, exact MER mask `RA ↔ x` buffer conversion (`-240.63"` raw / `-237.63"` buffered), and `R_HI` / `R_max(HI)` ratios; (2) all six masked-footprint unbinned 2D Poisson log-likelihoods (`Plummer`, `Exponential`, `Free Sérsic` at `r <= 320"` and `400"`) and the tentative `+1.68σ` western wing directly from the `1,537` RGB star coordinates; (3) four-band Euclid TRGB exact Poisson-variance Sobel edge responses across all `73` interior bins and Bellazzini & Pascale (2024) `DM_TRGB` / `D_Mpc`; (4) unfiltered raw `9 × 9` VIS FWHM medians, `< 0.24"` fractions, and exact two-sample KS `D` statistic from raw FWHM arrays; (5) symmetric `r = 8.34'` control ratios, 1D bridge trough contrast (`3.26×`), and MER 12-azimuth ring contrast; and (6) 6-DOF and 20-control (`median = 0.075`) blank-sky statistics, blue-null `H_E` SNR scatter audit, DECam `EXT_COEFF_SFD` extinction parity, and `<μ_V>_e` consistency.
- **Archival reproduction from raw data:** All source catalogs and cutouts are publicly retrievable from ESA Euclid DR1 TAP (`dr1.mer_catalogue_wide_survey`, Tiles `102025998` and `102025999`), native `0.10"/px` Euclid VIS mosaics, ESA Gaia DR4, DESI Legacy Surveys DR10 DECam (`0.262"/px`), and archival GALEX `GI1_047011_ESO245_G005`.

## Corrections

- 2026-12-15: Initial Skydex submission incorporating full dual-audit remediations: empirical correlated-noise DECam DR10 `3σ` SB limits (`10"×10"` and outer-sky `r_h = 65"`), Bellazzini & Pascale (2024) `M_{IE,TRGB} = -3.30 ± 0.05` four-band TRGB calibration, complete symmetric N/S/W/Opposite-WSW and continuous 1D raw VIS bridge detachment across Tiles `102025998+102025999`, `LVHIS 009` HI-warp citation, updated `M_V = -10.1 ± 0.4` / `<μ_V>_e = 29.2 ± 0.4`, Free Sérsic (`n = 0.63`) and Exponential fits with bootstrap uncertainties and 6-DOF blank-sky controls, blue-null `H_E` scatter audit, deep `2,434 s` GALEX UV non-detection, and ID-MAGE I/II + Gatto et al. (2026) literature cross-checks.
