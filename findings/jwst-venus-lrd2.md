---
id: jwst-venus-lrd2
name: "JWST-VENUS-LRD2"
short_description: "Resolved 0.204″ dual F090W-dropout (z ≈ 6.5–8.0) Little Red Dot and blue UV companion in JWST Cycle 4 VENUS"
subtitle: "MACSJ1931−2635 (GO-6882) · 0.204″ ± 0.006″ pair (PA = 244.4°) · Comp 1 F444W = 23.51 (190σ, PSF 1.019×) · Comp 2 β_UV = −2.08 · Both F090W > 28.9"
claim: "Unclaimed spatially resolved (0.204 ± 0.006 arcsec, PA = 244.4 ± 0.6 deg) dual-component F090W-dropout (z_phot ≈ 6.5–8.0) Little Red Dot and blue UV companion pair discovered in JWST Cycle 4 VENUS (GO-6882, jw06882-o038_t041, MACSJ1931-2635, observed 2025-09-01): an unresolved long-wavelength ENE red LRD core (RA 292.9657289 deg, Dec -26.5406932 deg; F444W = 23.51, 190σ, 91.3% of F444W flux; F356W - F444W = +1.16; F277W - F444W = +1.99; β_UV = -0.49 ± 0.05; F090W > 28.91 3σ; F444W FWHM/PSF = 1.019) paired with a WSW blue UV-bright companion (RA 292.9656718 deg, Dec -26.5407176 deg; F115W = 26.77, 18.0σ; β_UV = -2.08 ± 0.18; F090W > 28.95 3σ), verified across 4/4 unique Stage-2 *_cal.fits detector positions (with Dither #4's four core NaN/DO_NOT_USE pixels disclosed). Candidate tier pending JWST NIRSpec spectroscopy."
claim_type: "new discovery"
status: reported
kind: little-red-dot-candidate
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-12"
viewer: data-plot
coords:
  ra_deg: 292.9657289
  dec_deg: -26.5406932
  epoch_mjd: 60919.08
identifiers:
  - "JWST-VENUS-LRD2"
  - "JWST GO-6882 jw06882-o038_t041"
  - "MACSJ1931-2635 VENUS Field"
images:
  cutout: "findings/assets/jwst-venus-lrd2/cutout_f200w.webp"
  cutout_label: "2.0″×2.0″ JWST/NIRCam multi-band blinker centered on Comp 1 ENE core (N up, E left)"
  cutouts:
    - src: "findings/assets/jwst-venus-lrd2/cutout_f090w.webp"
      label: "JWST NIRCam F090W (0.90 μm) · complete dropout (C1 >28.91, C2 >28.95 3σ)"
    - src: "findings/assets/jwst-venus-lrd2/cutout_f115w.webp"
      label: "JWST NIRCam F115W (1.15 μm) · resolved 0.204″ C1 (27.12) + C2 (26.77) pair"
    - src: "findings/assets/jwst-venus-lrd2/cutout_f200w.webp"
      label: "JWST NIRCam F200W (1.99 μm) · C1 (26.21, 28σ) + WSW C2 (26.82, 16σ)"
    - src: "findings/assets/jwst-venus-lrd2/cutout_f444w.webp"
      label: "JWST NIRCam F444W (4.42 μm) · unresolved C1 core (23.51, 190σ, 1.019× PSF)"
  fov_arcsec: 2.0
  scale_label: '0.5" (~2.5 kpc at z ≈ 7)'
  figure: "findings/assets/jwst-venus-lrd2/discovery_figure.webp"
  figure_caption: "Seven-band North-Up, East-Left raw JWST/NIRCam cutouts (2.0″×2.0″) resolving the 0.204″ dual F090W-dropout pair (C1 ENE red core + C2 WSW blue UV companion), Stage-2 F444W *_cal.fits four-dither verification on NRCBLONG (explicitly showing Dither #4's four core NaN pixels), and audited deblended seven-band SED vs rejected Sonora Y0 450 K brown-dwarf template (χ²_r = 42.6)."
summary_rows:
  - label: pair geometry
    value: "0.204″ ± 0.006″ · PA 244.4° ± 0.6°"
    dim: "ENE red LRD core (C1) + WSW blue UV companion (C2) across F115W–F200W"
  - label: Comp 1 (LRD core)
    value: "F444W = 23.51 (190σ) · 91.3% LW flux"
    dim: "F356W−F444W = +1.16 · F277W−F444W = +1.99 · β_UV = −0.49 ± 0.05"
  - label: Comp 2 (UV knot)
    value: "F115W = 26.77 (18.0σ) · β_UV = −2.08"
    dim: "F090W−F115W > +2.18 (3σ) · flat UV continuum (F115W−F200W = −0.05)"
  - label: F090W dropout
    value: "C1 > 28.91 · C2 > 28.95 (3σ clean sky)"
    dim: "Spike-masked sky · z_phot ≈ 6.5–8.0 (pending NIRSpec z_spec)"
  - label: PSF & dithers
    value: "F444W PSF 1.019× · 4/4 cal.fits dithers"
    dim: "Dithers #1–3 std = 0.015 mag, RMS 3.6 mas (Dither #4: 4 core NaNs)"
  - label: X-ray / NED
    value: "0 counterparts within 4.0″"
    dim: "Nearest NED source 2CXO J193152.0-263224 at 4.05″ (X-ray non-detection)"
viewer_data:
  export_pill: "JWST-VENUS-LRD2 · Dual 0.204″ F090W-dropout LRD + UV pair · F444W = 23.51 · z_phot ≈ 6.5–8.0"
  plot:
    mode: scatter
    title: "Audited 7-Band Deblended JWST/NIRCam AB SED (Comp 1 Red LRD Core + Comp 2 Blue Companion; F090W = 3σ UL)"
    x_label: "Effective Wavelength (μm)"
    y_label: "AB Magnitude"
    invert_y: true
    legend_pos: top-left
    series:
      - label: "Comp 1 ENE Red LRD Core (β_UV = −0.49, F356W−F444W = +1.16)"
        color: "#dc2626"
        style: line+points
        points:
          - [1.154, 27.12]
          - [1.501, 26.65]
          - [1.99, 26.21]
          - [2.786, 25.5]
          - [3.563, 24.67]
          - [4.421, 23.51]
      - label: "Comp 2 WSW 0.204″ Blue UV Companion (β_UV = −2.08)"
        color: "#2563eb"
        style: line+points
        points:
          - [1.154, 26.77]
          - [1.501, 26.7]
          - [1.99, 26.82]
      - label: "Spike-masked F090W 3σ Upper Limits (C1 >28.91, C2 >28.95)"
        color: "#64748b"
        style: points
        points:
          - [0.901, 28.91]
          - [0.901, 28.95]
reproduce:
  command: "python3 -I findings/code/jwst-venus-lrd2/verify.py"
  files:
    - path: findings/code/jwst-venus-lrd2/verify.py
      label: "Zero-dependency stdlib verifier: AB fluxes, UV slopes, dual-component sep/PA, PSF ratios, Stage-2 dither stats, and card/asset parity"
    - path: findings/code/jwst-venus-lrd2/summary.json
      label: "Audited deblended 7-band photometry, empirical PSF comparison, Stage-2 cal.fits four-dither logs, and prior-claim gate receipts"
  repo: null
  data_inputs: "Public JWST Cycle 4 VENUS Treasury Program GO-6882 (MACSJ1931-2635, jw06882-o038_t041, obs 2025-09-01) Stage-3 drizzled mosaics (*_i2d.fits across F090W, F115W, F150W, F200W, F277W, F356W, F444W) and individual Stage-2 calibrated exposures (jw06882038001_04101_0000[1-4]_nrcblong_cal.fits and 06101_0000[1-4]_nrcblong_cal.fits) from STScI/MAST."
credit:
  observed_by: "JWST Cycle 4 VENUS Treasury Program GO-6882 (PI S. Fujimoto), served by STScI/MAST"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent researcher, USA)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent researcher, USA)"
data:
  survey: "JWST NIRCam Cycle 4 VENUS Treasury (GO-6882)"
  release: "Public MAST JWST archive (MACSJ1931-2635, jw06882-o038_t041, observed 2025-09-01)"
  usage_rules: "Public MAST JWST archival data (dataRights = PUBLIC); zero proprietary restrictions."
known_check:
  date: "2026-12-12"
  sources:
    - "SIMBAD TAP (10″ cone): 0 matches"
    - "NED TAP (NEDTAP.objdir, HTTP 200, 10″ box): 0 matches within 4.0″ (nearest entry is unrelated Chandra X-ray source 2CXO J193152.0-263224 at 4.05″, confirming X-ray non-detection)"
    - "VizieR targeted cones (3″ across 9 catalogs: Gaia DR3, CatWISE2020, AllWISE, PS1 DR1, DES DR2, Milliquas v8, SkyMapper DR4, WDS, Asiago SN): 0 matches"
    - "Live arXiv API and Zenodo exact-title record audit (including published VENUS cluster preprints such as SN Eos in MACSJ1931-2635, A383-LRD1, and dual-LRD systems): 0 matches"
    - "Skydex repository (macrogrants/skydex main, all 588 existing findings): 0 matches within 60″"
  result: "Unclaimed as of 2026-12-12 across SIMBAD (10″), NED (0 within 4.0″; nearest 2CXO J193152.0-263224 at 4.05″), 9 VizieR catalogs (3″), arXiv, Zenodo, and all 588 Skydex findings."
reported_to: "Zenodo preprint (2026-12-12): Concept DOI https://doi.org/10.5281/zenodo.25128907 · v2 https://doi.org/10.5281/zenodo.25131462"
---

## Evidence

- **Spatially resolved `0.204″ ± 0.006″` dual-component morphology across `F115W`, `F150W`, and `F200W`.** Simultaneous 2D double-Gaussian fitting to the raw drizzled NIRCam short-wavelength mosaics (`jw06882-o038_t041`, `MACSJ1931-2635`, observed `2025-09-01`) cleanly splits `JWST-VENUS-LRD2` into two distinct compact components separated by **`0.204″ ± 0.006″`** at sky position angle **`PA(C1 → C2) = 244.4° ± 0.6°`** (band-by-band: `0.1967″ ± 0.0052″` in `F115W`, `0.2072″ ± 0.0024″` in `F150W`, and `0.2075″ ± 0.0021″` in `F200W`). Single-Gaussian long-wavelength centroids lock directly onto **Comp 1** (ENE red core) to within `2.0 mas` (`F277W`), `5.4 mas` (`F356W`), and `7.6 mas` (`F444W`), and simultaneous fixed-position two-Gaussian long-wavelength decomposition proves Comp 1 supplies **`77.5%` (`F277W`)**, **`86.9%` (`F356W`)**, and **`91.3%` (`F444W`)** of the system's red flux.
- **Spike-masked `F090W` dropout confirmed independently on BOTH components.** A faint horizontal diffraction spike crosses the southern edge of the native cutout (`dy ≈ -0.60″ to -1.03″` in detector orientation, elevating surface brightness to `0.3419–0.3471 MJy/sr` vs `0.3341–0.3355 MJy/sr` in clean northern sky). Masking out the spike completely (`dy > -0.35″` clean northern sky and same-row local sky) confirms zero `F090W` detection on either component: Comp 1 measures **`-1.84 ± 3.30 nJy` (`-0.56σ`, `3σ UL > 28.91 mag`, `F090W - F115W > +1.79`)** and Comp 2 measures **`-8.95 ± 3.18 nJy` (`-2.81σ`, `3σ UL > 28.95 mag`, `F090W - F115W > +2.18`)**, with zero positive peak in the `5×5` pixel map.
- **Empirical same-mosaic field-PSF match (`F444W` ratio `1.019`).** Measured against `N = 4` cleaned, isolated unsaturated stars in the same `MACSJ1931-2635` mosaic (with sub-PSF hot-pixel artifacts scrubbed), Comp 1's long-wavelength core is morphologically unresolved: `FWHM_target / FWHM_PSF = 1.019` in `F444W` (`0.1608″` vs `0.1578″ ± 0.0026″`) and `0.972` in `F356W` (`0.1436″` vs `0.1477″ ± 0.0039″`).
- **Individual JWST pipeline Stage-2 `*_cal.fits` four-dither proof (with Dither #4 caveat disclosed).** Direct HTTP byte-range extraction of all four individual `NRCBLONG` `F444W` and `F356W` calibrated exposures recovers the source at `4/4` independent detector coordinates shifted by `~95 px` (`~6″`) between dithers (`astro_rms = 3.6 mas` in `F444W`, `5.0 mas` in `F356W`). Dithers #1–#3 in `F444W` agree tightly (`23.586, 23.563, 23.558`, `std = 0.015 mag`; Dither #1 carries nine ramp-repaired `JUMP_DET` `DQ = 4` pixels in the `5×5` core with no flux bias). **Dither #4** at `det = (113.8, 1849.7)` lands on **four NaN/`DO_NOT_USE` pixels `0.9–1.0 px` from the core** in both `F444W` and `F356W`, depressing single-dither flux by `0.14 mag` (`23.695` in `F444W`; `24.809` in `F356W`)—cleanly excluded in the inverse-variance-weighted Stage-3 drizzled mosaic.
- **Galactic brown dwarf falsification & X-ray non-detection.** Best-fit Sonora Y0 `450 K` brown-dwarf templates fail badly (`χ² = 212.78`, `χ²_r = 42.56`). The nearest NED catalog object is unrelated Chandra X-ray source `2CXO J193152.0-263224` at `4.05″`, confirming no X-ray counterpart at the LRD position.

## Measured

| Quantity | Comp 1 (ENE Red LRD Core) | Comp 2 (WSW Blue UV Companion) | Notes |
|---|---|---|---|
| ICRS RA, Dec (deg) | `292.9657289, -26.5406932` | `292.9656718, -26.5407176` | `sep = 0.204″ ± 0.006″`, `PA = 244.4° ± 0.6°` |
| `F090W` (`0.901 μm`) | `-1.84 ± 3.30 nJy` (`>28.91`, `3σ`) | `-8.95 ± 3.18 nJy` (`>28.95`, `3σ`) | Spike-masked clean sky (`r = 0.08″` EE-corr.) |
| `F115W` (`1.154 μm`) | `51.70 ± 3.84 nJy` (`27.12`, `13.5σ`) | `71.12 ± 3.96 nJy` (`26.77`, `18.0σ`) | `F090W - F115W > +1.79` (C1), `>+2.18` (C2) |
| `F150W` (`1.501 μm`) | `79.4 ± 4.35 nJy` (`26.65`, `18.2σ`) | `75.5 ± 4.34 nJy` (`26.70`, `17.4σ`) | C1 `FWHM/PSF = 1.025` (`0.0667″` vs `0.0651″`) |
| `F200W` (`1.990 μm`) | `119.0 ± 4.21 nJy` (`26.21`, `28.2σ`) | `67.9 ± 4.19 nJy` (`26.82`, `16.2σ`) | C1 `FWHM/PSF = 1.055` (`0.0792″` vs `0.0751″`) |
| `F277W` (`2.786 μm`) | `229.8 ± 4.2 nJy` (`25.50`, `54.8σ`) | `~60 nJy` (`~26.9` debl.) | C1 supplies `77.5%` LW flux (`2.0 mas` offset) |
| `F356W` (`3.563 μm`) | `493.4 ± 5.2 nJy` (`24.67`, `94.5σ`) | `~65 nJy` (`~26.9` debl.) | C1 supplies `86.9%` LW flux (`FWHM/PSF = 0.972`) |
| `F444W` (`4.421 μm`) | `1429.6 ± 7.5 nJy` (`23.51`, `190.0σ`) | `~118 nJy` (`~26.2` debl.) | C1 supplies `91.3%` LW flux (`FWHM/PSF = 1.019`) |
| UV slope `β_UV(115–200)` | `-0.49 ± 0.05` | `-2.08 ± 0.18` | C1 passes `β_UV < -0.37`; C2 is blue SF galaxy |
| Red optical colors | `F277W - F444W = +1.99`, `F356W - F444W = +1.16` | Flat UV (`F115W - F200W = -0.05`) | — |
| Stage-2 `F444W` dithers | `23.586, 23.563, 23.558, 23.695` (`88–137σ`) | — | `NRCBLONG`, `4/4` pos., `#1–3 std = 0.015 mag`, `#4` 4 core NaNs |

The interactive right-hand plot displays the deblended AB magnitudes of Comp 1 (`F115W–F444W`) and Comp 2 (`F115W–F200W`) together with the spike-masked `F090W` `3σ` upper limits (`>28.91` and `>28.95`).

## Inferred

- **High-redshift (`z_phot ≈ 6.5–8.0`) Little Red Dot + blue UV companion pair.** Simultaneous `>1.79 mag` and `>2.18 mag` `F090W` dropouts across both compact peaks separated by only `0.204″` (`~1.0–1.1 kpc` proper at `z ≈ 7`, before modest lensing correction) strongly favor a physically associated high-redshift Lyman-break system rather than a chance foreground projection. Comp 1 combines an unresolved `F444W` core (`1.019×` PSF), a V-shaped UV continuum (`β_UV = -0.49 ± 0.05`), and a steep red optical slope (`F277W - F444W = +1.99`, `F356W - F444W = +1.16`), whereas Comp 2 exhibits a classic blue star-forming continuum (`β_UV = -2.08 ± 0.18`), closely analogous to lensed VENUS LRD+companion pairs such as A383-LRD1.
- **Modest cluster lensing magnification.** At `130.4″` from the center of `MACSJ1931-2635` (`z_cl = 0.352`), cluster lensing magnification is expected to be modest (`μ ~ 1.1–1.5`), indicating intrinsically luminous rest-optical emission (`F444W = 23.51`).

## Confidence

- **Astrophysical reality & resolved `0.204″` dual-component morphology:** high (computed across `7` drizzled NIRCam bands, `4/4` independent Stage-2 `*_cal.fits` detector positions with `3.6 mas` astrometric RMS, empirical field-PSF matching, and spike-masked background controls).
- **Redshift `z_phot ≈ 6.5–8.0` and AGN/LRD physical nature:** **candidate tier** (rests solely on broadband `F090W` dropouts; JWST NIRSpec spectroscopy is required to measure `z_spec`, test for broad `Hβ`/`Hα` emission, and verify physical association of Comp 1 and Comp 2).

## Left out

- **Naive fixed-aperture long-wavelength photometry on Comp 2:** Simple `r = 0.12″` apertures placed on Comp 2 in `F277W–F444W` suffer PSF-wing spillover from the `~10×` brighter Comp 1 (`0.204″` away); therefore Comp 2's long-wavelength fluxes (`~60, ~65, ~118 nJy`) are reported from fixed-position simultaneous two-Gaussian decomposition rather than raw circular apertures, and are omitted from the clean short-wavelength AB curve in the interactive viewer.
- **Southern diffraction-spike pixels (`dy ≈ -0.60″ to -1.03″`):** Explicitly excluded from sky background estimation in `F090W` to prevent background over-subtraction.
- **Stage-2 Dither #4 in `std` dispersion:** Dither #4 (`23.695` in `F444W`, `24.809` in `F356W`) lands on four core NaN/`DO_NOT_USE` pixels (`0.9–1.0 px` from centroid) and is reported explicitly alongside the `std = 0.015 mag` dispersion of unaffected Dithers #1–#3.

## Open questions

- **JWST NIRSpec PRISM / G395M spectroscopy (decisive test):** Directly measures the `Lyα` break redshift (`z_spec`) for both Comp 1 and Comp 2, tests whether they lie at the same redshift (`Δv ≲ 500 km/s`), and searches Comp 1 for broad Balmer (`Hβ` / `Hα`) lines indicative of an obscured AGN versus a compact dusty starburst.
- **Deep sub-mm / X-ray stacking:** Tests whether Comp 1 shares the X-ray weakness (`2CXO J193152.0-263224` lies `4.05″` away) characteristic of spectroscopically confirmed Little Red Dots.

## Reproduce

- **Self-contained verification (no downloads, Python standard library only):**
  `python3 -I findings/code/jwst-venus-lrd2/verify.py`
  Independently recomputes Comp 1 and Comp 2 AB magnitudes from nanojansky fluxes, `F090W` `3σ` dropout limits, colors (`F277W - F444W = +1.99`, `F356W - F444W = +1.16`), weighted UV slopes (`β_UV = -0.49` and `-2.08`), dual-component astrometric separation (`0.204″`) and position angle (`244.4°`), empirical field-PSF ratios (`F444W` `1.019×`), Stage-2 `F444W` dither statistics (`std = 0.015 mag` on Dithers #1–#3 plus the `+0.14 mag` Dither #4 core-NaN dip), and exact point-for-point parity with the card and WebP assets.
- **Companion Zenodo Preprint:** Concept DOI https://doi.org/10.5281/zenodo.25128907 · Version 2 https://doi.org/10.5281/zenodo.25131462.

## Corrections

- 2026-12-12: initial submission to Skydex as a candidate-tier spatially resolved `0.204″` dual-component `F090W`-dropout (`z_phot ≈ 6.5–8.0`) Little Red Dot + blue UV companion pair in JWST Cycle 4 VENUS (`MACSJ1931-2635`, GO-6882), with full deblended photometry, spike-masked `F090W` dropout verification, and explicit disclosure of Stage-2 Dither #4's four core NaN/`DO_NOT_USE` pixels.
