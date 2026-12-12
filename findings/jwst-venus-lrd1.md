---
id: jwst-venus-lrd1
name: "JWST-VENUS-LRD1"
short_description: "Ultra-bright unresolved Little Red Dot / compact obscured AGN (F444W = 23.41, 202σ, z < 6.5) in JWST Cycle 4 VENUS"
subtitle: "MACSJ0308+2645 (GO-6882) · F444W = 23.41 ± 0.005 (202σ, 1.57 μJy) · PSF ratio 1.003× · β_UV = −0.41 · β_opt = +2.42 · F090W 4.4σ (z < 6.5)"
claim: "Unclaimed ultra-bright unresolved point-source Little Red Dot / compact obscured AGN candidate discovered in JWST Cycle 4 VENUS (GO-6882, jw06882-o015_t015, MACSJ0308+2645, observed 2025-08-23) at RA 47.2120254 deg, Dec +26.7894167 deg: F444W = 23.41 ± 0.005 (202.2σ, 1.57 μJy), F277W - F444W = +2.26, F356W - F444W = +1.11, F150W - F444W = +3.96, clean small-aperture V-shaped slopes β_UV(115-200) = -0.41 ± 0.19 and β_opt(277-444) = +2.42 ± 0.19, and exact point-source morphology (F444W FWHM/PSF = 1.003). Two-component V-LRD modeling (χ² = 1.75) decisively rejects a single power law (χ² = 40.1), Galactic YSO (132.0), reddened star (177.7), and Sonora Y0 brown dwarf (314.1); genuine F090W (28.35, 4.4σ) and F115W (27.88, 6.1σ) detections strictly exclude z > 6.5, favoring a z_phot ~ 3.5-6.2 LRD or z ~ 2-5 obscured AGN. Verified across 4/4 clean Stage-2 *_cal.fits dithers (DQ = 0, std = 0.008 mag, astro_rms = 1.8 mas); candidate tier pending NIRSpec spectroscopy."
claim_type: "new discovery"
status: reported
kind: little-red-dot-agn-candidate
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-12"
viewer: data-plot
coords:
  ra_deg: 47.2120254
  dec_deg: 26.7894167
  epoch_mjd: 60910.69
identifiers:
  - "JWST-VENUS-LRD1"
  - "JWST GO-6882 jw06882-o015_t015"
  - "MACSJ0308+2645 VENUS Field"
images:
  cutout: "findings/assets/jwst-venus-lrd1/cutout_f444w.webp"
  cutout_label: "2.0″×2.0″ JWST/NIRCam multi-band blinker centered on F444W centroid (N up, E left)"
  cutouts:
    - src: "findings/assets/jwst-venus-lrd1/cutout_f090w.webp"
      label: "JWST NIRCam F090W (0.90 μm) · genuine 4.4σ point detection (28.35, caps z < 6.5)"
    - src: "findings/assets/jwst-venus-lrd1/cutout_f115w.webp"
      label: "JWST NIRCam F115W (1.15 μm) · clean 6.1σ detection (27.88, peak 10.7σ)"
    - src: "findings/assets/jwst-venus-lrd1/cutout_f200w.webp"
      label: "JWST NIRCam F200W (1.99 μm) · 12.9σ unresolved core (26.84, 1.021× PSF)"
    - src: "findings/assets/jwst-venus-lrd1/cutout_f444w.webp"
      label: "JWST NIRCam F444W (4.42 μm) · 202σ point source (23.41, 1.003× PSF)"
  fov_arcsec: 2.0
  scale_label: '0.5" (~3.2 kpc at z ≈ 5)'
  figure: "findings/assets/jwst-venus-lrd1/discovery_figure.webp"
  figure_caption: "Seven-band North-Up, East-Left raw JWST/NIRCam cutouts (2.0″×2.0″) showing the genuine F090W/F115W detections and 202σ unresolved F444W core, Stage-2 F444W *_cal.fits four-dither verification on NRCALONG (std = 0.008 mag, DQ = 0, astro_rms = 1.8 mas), and audited seven-band small-aperture SED fitted by a two-component V-LRD model (χ² = 1.75) vs rejected single power law (40.1) and Sonora Y0 450 K brown dwarf (314.1)."
summary_rows:
  - label: F444W & PSF
    value: "23.41 ± 0.005 (202σ) · 1.003× PSF"
    dim: "1.57 μJy · F356W PSF 0.979× · C(0.4″/0.2″) = 1.678 · pure point source"
  - label: V-shaped SED
    value: "β_UV = −0.41 ± 0.19 · β_opt = +2.42"
    dim: "F277W−F444W = +2.26 · F356W−F444W = +1.11 · F150W−F444W = +3.96"
  - label: redshift cap
    value: "z < 6.5 (F090W = 28.35, 4.4σ)"
    dim: "F115W = 27.88 (6.1σ, peak 10.7σ) · favors z ~ 3.5–6.2 LRD or z ~ 2–5 AGN"
  - label: model tests
    value: "V-LRD χ² = 1.75 vs PL 40.1 / BD 314.1"
    dim: "Galactic YSO χ² = 132.0 · reddened star χ² = 177.7 (A_V = 50–68)"
  - label: Stage-2 dithers
    value: "4/4 clean cal.fits · std = 0.008 mag"
    dim: "NRCALONG · DQ = 0 (4/4) · SNR 102–146 · astro_rms = 1.8 mas"
  - label: cluster field
    value: "MACSJ0308+2645 (GO-6882)"
    dim: "Observed 2025-08-23 · 124.6″ from cluster (z_cl = 0.356, |b| = 26.8°)"
viewer_data:
  export_pill: "JWST-VENUS-LRD1 · Ultra-bright unresolved LRD / AGN · F444W = 23.41 (202σ) · z < 6.5"
  plot:
    mode: scatter
    title: "Audited 7-Band Clean Small-Aperture JWST/NIRCam AB SED vs Two-Component V-LRD Fit (χ² = 1.75)"
    x_label: "Effective Wavelength (μm)"
    y_label: "AB Magnitude"
    invert_y: true
    legend_pos: top-left
    series:
      - label: "2-component V-shaped LRD / obscured AGN model (χ² = 1.75)"
        color: "#7c3aed"
        style: line
        points:
          - [0.85, 28.32]
          - [1.0, 28.11]
          - [1.2, 27.86]
          - [1.4, 27.61]
          - [1.6, 27.36]
          - [1.8, 27.1]
          - [2.0, 26.82]
          - [2.2, 26.53]
          - [2.5, 26.08]
          - [2.8, 25.63]
          - [3.1, 25.18]
          - [3.4, 24.75]
          - [3.7, 24.33]
          - [4.0, 23.94]
          - [4.3, 23.57]
          - [4.55, 23.28]
      - label: "JWST NIRCam clean small-aperture photometry (F090W–F444W)"
        color: "#1d4ed8"
        style: points
        points:
          - [0.901, 28.35]
          - [1.154, 27.88]
          - [1.501, 27.37]
          - [1.99, 26.84]
          - [2.786, 25.67]
          - [3.563, 24.52]
          - [4.421, 23.41]
reproduce:
  command: "python3 -I findings/code/jwst-venus-lrd1/verify.py"
  files:
    - path: findings/code/jwst-venus-lrd1/verify.py
      label: "Zero-dependency stdlib verifier: 7-band AB fluxes, V-shaped slopes, 2-comp LRD vs power-law chi^2, PSF ratios, Stage-2 dithers, and card/asset parity"
    - path: findings/code/jwst-venus-lrd1/summary.json
      label: "Audited small-aperture 7-band photometry, model falsification metrics, empirical PSF table, Stage-2 cal.fits four-dither logs, and prior-claim gate receipts"
  repo: null
  data_inputs: "Public JWST Cycle 4 VENUS Treasury Program GO-6882 (MACSJ0308+2645, jw06882-o015_t015, obs 2025-08-23) Stage-3 drizzled mosaics (*_i2d.fits across F090W–F444W) and individual Stage-2 calibrated exposures (jw06882015001_04101_0000[1-4]_nrcalong_cal.fits and 06101_0000[1-4]_nrcalong_cal.fits) from STScI/MAST."
credit:
  observed_by: "JWST Cycle 4 VENUS Treasury Program GO-6882 (PI S. Fujimoto), served by STScI/MAST"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent researcher, USA)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent researcher, USA)"
data:
  survey: "JWST NIRCam Cycle 4 VENUS Treasury (GO-6882)"
  release: "Public MAST JWST archive (MACSJ0308+2645, jw06882-o015_t015, observed 2025-08-23)"
  usage_rules: "Public MAST JWST archival data (dataRights = PUBLIC); zero proprietary restrictions."
known_check:
  date: "2026-12-12"
  sources:
    - "SIMBAD TAP (10″ cone): 0 matches"
    - "NED TAP (NEDTAP.objdir, HTTP 200, 10″ box): 0 matches within 10″ (nearest unrelated WISEA entry lies outside 10″)"
    - "VizieR targeted cones (3″ across 9 catalogs: Gaia DR3, CatWISE2020, AllWISE, PS1 DR1, DES DR2, Milliquas v8, SkyMapper DR4, WDS, Asiago SN): 0 matches"
    - "Live arXiv API and Zenodo exact-title record audit (including published MACSJ0308+2645 VENUS preprints such as SN Ares / Cosmic Spear): 0 matches"
    - "Skydex repository (macrogrants/skydex main, all 588 existing findings): 0 matches within 60″"
  result: "Unclaimed as of 2026-12-12 across SIMBAD (10″), NED (10″), 9 VizieR catalogs (3″), arXiv, Zenodo, and all 588 Skydex findings."
reported_to: "Zenodo preprint (2026-12-12): Concept DOI https://doi.org/10.5281/zenodo.25128907 · v2 https://doi.org/10.5281/zenodo.25131462"
---

## Evidence

- **Ultra-bright unresolved point source matching the empirical same-mosaic stellar PSF (`1.003×`).** Located `124.6″` from `MACSJ0308+2645` (`z_cl = 0.356`, `|b| = 26.8°`, `jw06882-o015_t015`, observed `2025-08-23`), `JWST-VENUS-LRD1` (`RA = 47.2120254°`, `Dec = +26.7894167°`) is detected at **`202.2σ`** in `F444W` (`23.41 ± 0.005`, `1,571.0 ± 7.8 nJy`). Benchmarked directly against cleaned, isolated unsaturated field stars in the same mosaic (`N = 3–4` stars per band after scrubbing sub-PSF artifacts), its 2D Gaussian FWHM matches a pure point source across long wavelengths: **`FWHM_target / FWHM_PSF = 1.003`** in `F444W` (`0.1603″` vs `0.1598″ ± 0.0017″`), **`0.979`** in `F356W` (`0.1407″` vs `0.1437″ ± 0.0040″`), and **`1.021`** in `F200W` (`0.0762″` vs `0.0746″ ± 0.0007″`), with aperture compactness `C(0.4″/0.2″) = 1.678` and `C(0.6″/0.2″) = 1.928`.
- **Clean small-aperture forced photometry establishes BOTH the V-shaped SED and the `z < 6.5` redshift cap.** Curve-of-growth auditing on the raw short-wavelength cutouts showed that an oversized aperture (`r = 0.20″–0.24″`) diluted `F115W` by `0.40 mag` (`28.28` vs true `27.88`). Using clean small apertures (`r = 0.12″` SW) with empirical empty-aperture correlated-noise RMS confirms genuine point detections in both **`F090W` (`16.61 ± 3.75 nJy`, `28.35 mag`, photometric `4.4σ`, empirical `3.8σ`, peak pixel `3.8σ` at `0.022″`)** and **`F115W` (`25.68 ± 4.23 nJy`, `27.88 mag`, photometric `6.1σ`, empirical `4.9σ`, peak pixel `10.7σ` at `0.012″`)**. The audited 7-band continuum exhibits a clean V-shaped inflection (`β_UV(115–200) = -0.41 ± 0.19`, `β_UV(090–200) = -0.35 ± 0.11`, `β_opt(277–444) = +2.42 ± 0.19`; `F150W - F444W = +3.96`, `F277W - F444W = +2.26`, `F356W - F444W = +1.11`).
- **Decisive falsification of Galactic contaminants and single-component power laws (`5%` systematic floor).** A two-component V-shaped LRD / obscured AGN model (`β_UV = -0.94`, `β_red = +3.05`) fits the 7-band SED at **`χ² = 1.75`** (`χ²_r = 0.58`), decisively outperforming a single red power law (`f_ν ∝ λ^3.90`, **`χ² = 40.08`**, `Δχ² = 38.33`), a Galactic YSO / reddened star + warm dust (`T_dust = 300–1800 K`, **`χ² = 132.0`**), a reddened Milky Way star (**`χ² = 177.7–196.3`**, requiring an unphysical `A_V = 50–68 mag` at `|b| = 26.8°`), and a Sonora Y0 `450 K` brown dwarf (**`χ² = 314.1`**, `χ²_r = 62.8`).
- **Rock-solid individual JWST pipeline Stage-2 `*_cal.fits` four-dither verification.** Extracted across `4/4` independent `NRCALONG` detector positions shifted by `~95 px` (`~6″`) between exposures, all four dithers have `DQ = 0` at the centroid and agree to **`std = 0.008 mag`** in `F444W` (`23.398, 23.377, 23.394, 23.392`, `SNR = 102–146`, **`astro_rms = 1.8 mas`**) and **`std = 0.020 mag`** in `F356W` (`24.511, 24.471, 24.481, 24.520`, `SNR = 49–51`, `astro_rms = 3.4 mas`). A single `DO_NOT_USE`/NaN pixel `2.3–3.0 px` from center in `F444W` Dither #3 has negligible flux impact (`23.394` vs median `23.393`).

## Measured

| Quantity | Value | Source / Note |
|---|---|---|
| ICRS RA, Dec (deg) | `47.2120254, +26.7894167` | `MACSJ0308+2645`, GO-6882 `jw06882-o015_t015` (`2025-08-23`) |
| `F090W` (`0.901 μm`) | `16.61 ± 3.75 nJy` (`28.35 AB`, `4.4σ`) | Empirical empty-ap `3.8σ`; peak pixel `3.8σ` (`0.022″`) |
| `F115W` (`1.154 μm`) | `25.68 ± 4.23 nJy` (`27.88 AB`, `6.1σ`) | Empirical empty-ap `4.9σ`; peak pixel `10.7σ` (`0.012″`) |
| `F150W` (`1.501 μm`) | `41.00 ± 6.14 nJy` (`27.37 AB`, `6.7σ`) | `FWHM/PSF = 1.124` (`0.0734″` vs `0.0653″ ± 0.0006″`) |
| `F200W` (`1.990 μm`) | `66.69 ± 5.18 nJy` (`26.84 AB`, `12.9σ`) | `FWHM/PSF = 1.021` (`0.0762″` vs `0.0746″ ± 0.0007″`) |
| `F277W` (`2.786 μm`) | `195.76 ± 4.51 nJy` (`25.67 AB`, `43.4σ`) | `F277W - F444W = +2.26` |
| `F356W` (`3.563 μm`) | `562.93 ± 5.59 nJy` (`24.52 AB`, `100.6σ`) | `F356W - F444W = +1.11`; `FWHM/PSF = 0.979` (`0.1407″`) |
| `F444W` (`4.421 μm`) | `1570.98 ± 7.77 nJy` (`23.41 ± 0.005 AB`, `202.2σ`) | **`FWHM/PSF = 1.003`** (`0.1603″` vs `0.1598″ ± 0.0017″`, `N = 4`) |
| Spectral slopes | `β_UV(115–200) = -0.41 ± 0.19`, `β_opt(277–444) = +2.42 ± 0.19` | `β_UV(090–200) = -0.35 ± 0.11`; `F150W - F444W = +3.96` |
| Stage-2 `F444W` dithers | `23.398, 23.377, 23.394, 23.392` (`102–146σ`) | `NRCALONG`, `4/4` pos., `DQ = 0`, **`std = 0.008 mag`**, `RMS = 1.8 mas` |
| Stage-2 `F356W` dithers | `24.511, 24.471, 24.481, 24.520` (`49–51σ`) | `NRCALONG`, `4/4` pos., `DQ = 0`, `std = 0.020 mag`, `RMS = 3.4 mas` |

The interactive right-hand plot displays all `7` audited clean small-aperture NIRCam AB magnitudes overlaid with the smooth two-component V-shaped LRD / obscured AGN continuum fit (`χ² = 1.75`).

## Inferred

- **Redshift ceiling (`z < 6.5`) and LRD vs compact obscured AGN interpretation.** Because `F090W` (`0.80–1.00 μm`) is genuinely detected at `4.4σ` (empirical `3.8σ`) and `F115W` at `6.1σ` (peak `10.7σ`), the Lyman break must lie blueward of `~0.90 μm`, **strictly ruling out `z > 6.5`**. Within `z < 6.5`, the unresolved `1.003×` point-source PSF, V-shaped continuum (`β_UV = -0.41`, `β_opt = +2.42`), and decisive rejection of Galactic stars, YSOs, brown dwarfs, and single power laws (`Δχ² = 38–312`) favor either a bright **`z_phot ~ 3.5–6.2` Little Red Dot** (sitting on the red boundary of Kocevski et al. `β_UV < -0.37`) or a **`z ~ 2–5` compact heavily obscured AGN**. A dusty starburst + UV-leak template (`A_V ≈ 4.4`, `χ² = 9.65`) is morphologically disfavored by the exact point-source profile, though spectroscopy is required to confirm broad Balmer lines.

## Confidence

- **Astrophysical reality, point-source morphology, and extragalactic V-shaped SED:** high (computed across `7` NIRCam bands, `4/4` clean Stage-2 `*_cal.fits` dithers with `std = 0.008 mag` and `1.8 mas` RMS, empirical field-PSF matching `1.003×`, and `Δχ² = 38–312` rejection of single power-law and Galactic stellar/YSO/BD contaminants).
- **Exact redshift (`z ~ 3.5–6.2` LRD vs `z ~ 2–5` obscured AGN):** **candidate tier** (broadband photometry alone cannot distinguish between these two extragalactic obscured-AGN regimes; JWST NIRSpec spectroscopy is required for `z_spec`).

## Left out

- **Oversized initial SW aperture photometry (`r = 0.20″–0.24″`):** Excluded for `F090W` and `F115W` because curve-of-growth auditing proved an oversized aperture diluted the compact `F115W` signal by `0.40 mag` (`28.28` vs true `27.88`, masking the UV inflection).
- **Sub-PSF reference artifacts (`FWHM = 0.030″–0.076″`):** Scrubbed from the empirical same-mosaic field-PSF star list prior to computing reference medians and dispersions.

## Open questions

- **JWST NIRSpec PRISM / G395M spectroscopy (decisive test):** At `F444W = 23.41` (`1.57 μJy`), a short NIRSpec PRISM exposure will immediately measure `z_spec`, test for broad `Hα` / `Hβ` emission (`FWHM > 1,000 km/s`), and distinguish between a `z ~ 3.5–6.2` Little Red Dot and a `z ~ 2–5` compact obscured AGN.
- **MIRI mid-IR photometry (`7.7–18 μm`):** Discriminates between a hot AGN dusty torus rising into the mid-IR versus a turnover characteristic of dense-gas-enshrouded LRD black-hole envelopes.

## Reproduce

- **Self-contained verification (no downloads, Python standard library only):**
  `python3 -I findings/code/jwst-venus-lrd1/verify.py`
  Independently recomputes all `7` AB magnitudes from nanojansky fluxes, red colors (`F150W - F444W = +3.96`, `F277W - F444W = +2.26`, `F356W - F444W = +1.11`), weighted UV and optical slopes, pure-stdlib weighted two-component V-LRD vs single power-law `χ²` comparison, empirical field-PSF ratios (`F444W` `1.003×`), Stage-2 four-dither dispersions (`0.008 mag` `F444W`, `0.020 mag` `F356W`), and exact card and WebP asset parity.
- **Companion Zenodo Preprint:** Concept DOI https://doi.org/10.5281/zenodo.25128907 · Version 2 https://doi.org/10.5281/zenodo.25131462.

## Corrections

- 2026-12-12: initial submission to Skydex as a candidate-tier ultra-bright (`F444W = 23.41`, `202σ`) unresolved point-source Little Red Dot / compact obscured AGN (`z < 6.5`) in JWST Cycle 4 VENUS (`MACSJ0308+2645`, GO-6882), using audited small-aperture `F090W`/`F115W` photometry and explicitly disclosing the `z < 6.5` ceiling and broadband LRD vs obscured-AGN degeneracy.
