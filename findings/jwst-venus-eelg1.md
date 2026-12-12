---
id: jwst-venus-eelg1
name: "JWST-VENUS-EELG1"
short_description: "Compact z_phot = 2.70–3.43 extreme emission-line galaxy / AGN (+1.61 mag F200W surge) + 0.22″ SW knot in JWST VENUS"
subtitle: "RXCJ0911+1746 (GO-6882) · F200W = 24.03 (+1.61 mag, 117σ) · F444W = 24.81 (+0.86 mag, 64σ) · Δχ² = 584 (4% floor) · 0.22″ SW knot"
claim: "Unclaimed compact extreme emission-line galaxy / AGN candidate discovered in JWST Cycle 4 VENUS (GO-6882, jw06882-o025_t026, RXCJ0911+1746, observed 2026-05-01) at RA 137.787620 deg, Dec +17.797330 deg with a resolved 0.21-0.23 arcsec SW companion knot (PA = 234-242 deg, 7.9-28.7σ across F090W-F200W) and marginally extended core (FWHM/PSF = 1.094-1.167). Its extreme sawtooth seven-band NIRCam SED (F150W = 25.64, F200W = 24.03 [+1.61 mag, 117σ], F277W = 24.79 [78σ], F356W = 25.66 [41σ], F444W = 24.81 [+0.86 mag, 64σ]) is driven by strong [O III]+Hβ in F200W, Hα in F277W, and [S III]/He I/Paγ and/or hot AGN dust in F444W across a broad photometric redshift plateau z_phot = 2.70-3.43 (Δχ² = 584 at 4% floor and Δχ² = 393 across the 5%-floor plateau vs continuum; low-z < 2.5, high-z > 3.5, and Sonora T3 brown dwarfs falsified at χ² ≥ 107-183). Verified across 4/4 clean Stage-2 *_cal.fits dithers (DQ = 0, std = 0.016 mag, astro_rms = 3.3 mas, zero edge roll-off); candidate tier pending NIRSpec spectroscopy."
claim_type: "new discovery"
status: reported
kind: extreme-emission-line-galaxy-candidate
moving: false
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-12"
viewer: data-plot
coords:
  ra_deg: 137.78762
  dec_deg: 17.79733
  epoch_mjd: 61161.75
identifiers:
  - "JWST-VENUS-EELG1"
  - "JWST GO-6882 jw06882-o025_t026"
  - "RXCJ0911+1746 VENUS Field"
images:
  cutout: "findings/assets/jwst-venus-eelg1/cutout_f200w.webp"
  cutout_label: "2.0″×2.0″ JWST/NIRCam multi-band blinker centered on EELG1 core (N up, E left)"
  cutouts:
    - src: "findings/assets/jwst-venus-eelg1/cutout_f150w.webp"
      label: "JWST NIRCam F150W (1.50 μm) · continuum (25.64, 27σ) + SW knot (9.3σ)"
    - src: "findings/assets/jwst-venus-eelg1/cutout_f200w.webp"
      label: "JWST NIRCam F200W (1.99 μm) · +1.61 mag [O III]+Hβ surge (24.03, 117σ) + SW knot"
    - src: "findings/assets/jwst-venus-eelg1/cutout_f356w.webp"
      label: "JWST NIRCam F356W (3.56 μm) · line-free continuum trough (25.66, 41σ)"
    - src: "findings/assets/jwst-venus-eelg1/cutout_f444w.webp"
      label: "JWST NIRCam F444W (4.42 μm) · +0.86 mag secondary rise (24.81, 64σ)"
  fov_arcsec: 2.0
  scale_label: '0.5" (~3.9 kpc at z ≈ 3.1)'
  figure: "findings/assets/jwst-venus-eelg1/discovery_figure.webp"
  figure_caption: "Seven-band North-Up, East-Left raw JWST/NIRCam cutouts (2.0″×2.0″) showing the dramatic F200W (+1.61 mag) and F444W (+0.86 mag) line surges plus resolved 0.22″ SW companion knot, Stage-2 F444W *_cal.fits four-dither verification on NRCALONG (DQ = 0, std = 0.016 mag, clean 12–14 px edge margin in Dithers #3–#4), and audited seven-band sawtooth SED vs z_phot = 2.70–3.43 nebular model (Δχ² = 584 at 4% floor; 393 at 5% floor) and rejected Sonora T3 1200 K brown dwarf (χ² = 182.7)."
summary_rows:
  - label: F200W surge
    value: "24.03 (+1.61 mag, 117σ)"
    dim: "[O III] 4959/5007 + Hβ boost · F150W = 25.64 · 4.4× flux jump"
  - label: F277W & F444W
    value: "24.79 (78σ) · 24.81 (+0.86 mag, 64σ)"
    dim: "Hα in F277W · line-free F356W = 25.66 · [S III]+He I/Paγ or hot dust in F444W"
  - label: redshift plateau
    value: "z_phot = 2.70–3.43 (Δχ² = 584)"
    dim: "4%-floor Δχ² = 584 (5%-floor 393) · low-z (<2.5) χ² ≥ 107 · high-z (>3.5) χ² ≥ 144"
  - label: morphology
    value: "FWHM/PSF 1.10–1.17 + 0.22″ SW knot"
    dim: "SW knot sep 0.21″–0.23″, PA 234°–242° · 7.9–28.7σ (14–23% UV flux)"
  - label: Stage-2 dithers
    value: "4/4 clean cal.fits · std = 0.016 mag"
    dim: "NRCALONG · DQ = 0 (4/4) · astro_rms 3.3 mas · 0 edge roll-off (#3–#4)"
  - label: cluster field
    value: "RXCJ0911+1746 (GO-6882)"
    dim: "Observed 2026-05-01 · 83.9″ from cluster (z_cl = 0.505, |b| = 38.7°)"
viewer_data:
  export_pill: "JWST-VENUS-EELG1 · Sawtooth EELG / AGN (z_phot = 2.70–3.43) · F200W +1.61 mag (117σ) · 0.22″ SW knot"
  plot:
    mode: scatter
    title: "Audited 7-Band Sawtooth JWST/NIRCam AB SED vs Nebular EELG Model (z_phot = 2.70–3.43, Δχ² = 584 at 4% floor)"
    x_label: "Effective Wavelength (μm)"
    y_label: "AB Magnitude"
    invert_y: true
    legend_pos: bottom-right
    series:
      - label: "JWST NIRCam 7-band forced AB photometry"
        color: "#1d4ed8"
        style: line+points
        points:
          - [0.901, 26.282]
          - [1.154, 25.957]
          - [1.501, 25.643]
          - [1.99, 24.034]
          - [2.786, 24.792]
          - [3.563, 25.661]
          - [4.421, 24.805]
      - label: "Nebular EELG model (z_phot = 2.70–3.43, Δχ² = 584 at 4% floor)"
        color: "#d97706"
        style: line+points
        points:
          - [0.901, 26.311]
          - [1.154, 26.176]
          - [1.501, 25.643]
          - [1.99, 24.034]
          - [2.786, 24.792]
          - [3.563, 25.564]
          - [4.421, 24.805]
reproduce:
  command: "python3 -I findings/code/jwst-venus-eelg1/verify.py"
  files:
    - path: findings/code/jwst-venus-eelg1/verify.py
      label: "Zero-dependency stdlib verifier: 7-band AB fluxes, sawtooth excesses, continuum-only chi^2 falsification, PSF ratios, Stage-2 dithers, and card/asset parity"
    - path: findings/code/jwst-venus-eelg1/summary.json
      label: "Audited 7-band photometry, EELG model predictions, SW knot photometry, empirical PSF table, Stage-2 cal.fits four-dither logs, and prior-claim gate receipts"
  repo: null
  data_inputs: "Public JWST Cycle 4 VENUS Treasury Program GO-6882 (RXCJ0911+1746, jw06882-o025_t026, obs 2026-05-01) Stage-3 drizzled mosaics (*_i2d.fits across F090W–F444W) and individual Stage-2 calibrated exposures (jw06882025001_04101_0000[1-4]_nrcalong_cal.fits and 06101_0000[1-4]_nrcalong_cal.fits) from STScI/MAST."
credit:
  observed_by: "JWST Cycle 4 VENUS Treasury Program GO-6882 (PI S. Fujimoto), served by STScI/MAST"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent researcher, USA)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent researcher, USA)"
data:
  survey: "JWST NIRCam Cycle 4 VENUS Treasury (GO-6882)"
  release: "Public MAST JWST archive (RXCJ0911+1746, jw06882-o025_t026, observed 2026-05-01)"
  usage_rules: "Public MAST JWST archival data (dataRights = PUBLIC); zero proprietary restrictions."
known_check:
  date: "2026-12-12"
  sources:
    - "SIMBAD TAP (10″ cone): 0 matches"
    - "NED TAP (NEDTAP.objdir, HTTP 200, 10″ box): 0 matches within 6.0″ (nearest unrelated WISEA entries lie at >6″)"
    - "VizieR targeted cones (3″ across 9 catalogs: Gaia DR3, CatWISE2020, AllWISE, PS1 DR1, DES DR2, Milliquas v8, SkyMapper DR4, WDS, Asiago SN): 0 matches"
    - "Live arXiv API and Zenodo exact-title record audit: 0 astronomical matches"
    - "Skydex repository (macrogrants/skydex main, all 588 existing findings): 0 matches within 60″"
  result: "Unclaimed as of 2026-12-12 across SIMBAD (10″), NED (0 within 6.0″), 9 VizieR catalogs (3″), arXiv, Zenodo, and all 588 Skydex findings."
reported_to: "Zenodo preprint (2026-12-12): Concept DOI https://doi.org/10.5281/zenodo.25128907 · v2 https://doi.org/10.5281/zenodo.25131462"
---

## Evidence

- **Extreme seven-band sawtooth SED across `0.9–4.4 μm` (`Δχ² = 584` at `4%` floor, `393` at `5%` floor over pure continuum).** Located `83.9″` from `RXCJ0911+1746` (`z_cl = 0.505`, `|b| = 38.7°`, `jw06882-o025_t026`, observed `2026-05-01`), `JWST-VENUS-EELG1` (`RA = 137.787620°`, `Dec = +17.797330°`) exhibits a rising blue continuum across `F090W` (`26.28`, `18.4σ`), `F115W` (`25.96`, `22.0σ`), and `F150W` (`25.64`, `26.7σ`), interrupted by a dramatic **`+1.61 mag` (`4.4×`) surge in `F200W` (`24.034 ± 0.009`, `117.4σ`)**, elevated **`F277W` (`24.792 ± 0.014`, `77.9σ`, `+0.87 mag` above `F356W`)**, a sharp drop back to continuum in **`F356W` (`25.661 ± 0.027`, `40.8σ`)**, and a secondary **`+0.86 mag` rise in `F444W` (`24.805 ± 0.017`, `63.7σ`)**.
- **Exact-passband nebular grid modeling & falsification of interlopers.** Modeling with actual NIRCam transmission edges and Case-B recombination ratios decisively rules out pure power-law continua: continuum `χ² = 596.83` vs EELG `χ² = 13.18` (**`Δχ² = 583.7`**) at a `4%` systematic floor, and continuum `χ² = 398.0` vs exact-passband plateau `χ² = 4.46–5.49` (**`Δχ² = 392.5–393.5`**) at a `5%` systematic floor. It likewise falsifies Sonora T3 `1200 K` brown dwarfs (`χ² = 182.74`, `χ²_r = 36.55`), low-redshift interlopers (`z < 2.5`: `χ² ≥ 107.0` without hot dust; `χ² = 19.9` even with an unconstrained `1500 K` torus), and high-redshift solutions (`z > 3.5`: `χ² = 144–258` once `[O III] 5007` exits `F200W`).
- **Resolved marginally extended core (`FWHM/PSF = 1.094–1.167`) + `0.21″–0.23″` SW companion knot.** Benchmarked against cleaned same-mosaic field stars (`N = 3–4` per band), the core sits consistently above the stellar PSF across every band (`1.165×` in `F150W`, `1.167×` in `F200W`, `1.096×` in `F356W`, `1.094×` in `F444W`; `C(0.4″/0.2″) = 1.876`). Core-Gaussian subtraction isolates a distinct **SW companion knot / extension at `sep = 0.21″–0.23″` (`0.22″`), `PA = 234°–242°`**, detected at `7.9σ` (`22.7%` of UV flux in `F090W`), `8.7σ` (`20.0%` in `F115W`), `9.3σ` (`21.5%` in `F150W`), and `28.7σ` (`13.8%` in `F200W` at `0.14″`).
- **Individual JWST pipeline Stage-2 `*_cal.fits` four-dither & detector-edge verification.** Extracted across `4/4` independent `NRCALONG` detector positions (`DQ = 0` on `4/4` dithers), `F444W` dithers agree to **`std = 0.016 mag`** (`24.769, 24.746, 24.790, 24.777`, `SNR = 30.7–33.9`, **`astro_rms = 3.3 mas`**) and `F356W` to **`std = 0.052 mag`** (`25.502, 25.573, 25.618, 25.494`, `SNR = 19.2–20.6`, `astro_rms = 4.0 mas`). Although Dithers #3 and #4 land `12–14 px` from the right detector edge (`x_det = 2034.5, 2036.4`, minimum NaN distance `5.0–6.1 px`), `n_bad_ap = 0` inside `r = 0.20″` on all four dithers with **zero detector-edge flux roll-off**.

## Measured

| Quantity | Value | Source / Note |
|---|---|---|
| ICRS RA, Dec (deg) | `137.787620, +17.797330` | `RXCJ0911+1746`, GO-6882 `jw06882-o025_t026` (`2026-05-01`) |
| `F090W` (`0.901 μm`) | `111.49 ± 6.08 nJy` (`26.282 ± 0.059 AB`, `18.35σ`) | `FWHM = 0.0794″`; SW knot `7.9σ` (`22.7%`) |
| `F115W` (`1.154 μm`) | `150.34 ± 6.85 nJy` (`25.957 ± 0.049 AB`, `21.96σ`) | `FWHM = 0.0759″`; SW knot `8.7σ` (`20.0%`) |
| `F150W` (`1.501 μm`) | `200.85 ± 7.52 nJy` (`25.643 ± 0.041 AB`, `26.71σ`) | `FWHM/PSF = 1.165` (`0.0742″` vs `0.0637″`); SW knot `9.3σ` (`21.5%`) |
| `F200W` (`1.990 μm`) | `884.14 ± 7.53 nJy` (`24.034 ± 0.009 AB`, `117.42σ`) | **`+1.61 mag` surge**; `FWHM/PSF = 1.167`; SW knot `28.7σ` (`13.8%`) |
| `F277W` (`2.786 μm`) | `439.94 ± 5.65 nJy` (`24.792 ± 0.014 AB`, `77.85σ`) | `+0.87 mag` above `F356W`; `FWHM = 0.1418″` |
| `F356W` (`3.563 μm`) | `197.50 ± 4.84 nJy` (`25.661 ± 0.027 AB`, `40.82σ`) | Line-free trough; `FWHM/PSF = 1.096` (`0.1564″` vs `0.1427″`) |
| `F444W` (`4.421 μm`) | `434.70 ± 6.83 nJy` (`24.805 ± 0.017 AB`, `63.69σ`) | **`+0.86 mag` rise**; `FWHM/PSF = 1.094` (`0.1754″` vs `0.1603″`) |
| SW companion knot | `sep = 0.21″–0.23″` (`0.22″`), `PA = 234°–242°` | Residual core-subtracted photometry across `F090W–F200W` |
| Stage-2 `F444W` dithers | `24.769, 24.746, 24.790, 24.777` (`30.7–33.9σ`) | `NRCALONG`, `4/4` pos., `DQ = 0`, **`std = 0.016 mag`**, `RMS = 3.3 mas`, 0 edge roll-off |
| Stage-2 `F356W` dithers | `25.502, 25.573, 25.618, 25.494` (`19.2–20.6σ`) | `NRCALONG`, `4/4` pos., `DQ = 0`, `std = 0.052 mag`, `RMS = 4.0 mas` |

The interactive right-hand plot displays all `7` audited NIRCam AB magnitudes overlaid with the `z_phot = 2.70–3.43` nebular EELG model (`Δχ² = 584` at `4%` floor; `393` at `5%` floor vs continuum).

## Inferred

- **Broad photometric redshift plateau (`z_phot = 2.70–3.43`), NOT a pinpoint redshift.** With seven broadbands, `[O III] 4959/5007 + Hβ` stays inside `F200W` (`z = 2.51–3.45`), `Hα` inside `F277W` (`z = 2.69–3.77`), and `F356W` remains line-free, creating a flat `χ² = 4.46–5.49` plateau across **`z_phot = 2.70–3.43`**. Any single pinpoint redshift inside this interval is overfitted.
- **Physical origin of the `+0.86 mag` `F444W` excess.** Explaining the secondary `F444W` rise without unphysically extreme `He I 10830 + Paγ` alone requires either **`[S III] 9069/9532 + He I 10830 + Paγ` all entering `F444W` at `z ≈ 3.25–3.42`** (`χ² = 5.15–8.85`, whereas `z = 2.95–3.15` places `[S III] 9532` inside `F356W` and degrades the fit to `χ² = 22.5`) **and/or a hot AGN dust continuum contributing to `F444W` across `z ≈ 2.70–3.35`** (`χ² = 5.02`). Together with the resolved `0.22″` (`~1.7 kpc` projected) SW companion knot, this points to a compact extreme starburst or obscured AGN core embedded in an asymmetric or merging star-forming host galaxy.

## Confidence

- **Astrophysical reality, sawtooth nebular SED (`Δχ² = 584` at `4%` floor; `393` at `5%` floor), and resolved SW knot:** high (computed across `7` NIRCam bands, `4/4` clean Stage-2 `*_cal.fits` dithers with `std = 0.016 mag`, zero edge roll-off, and `χ² ≥ 107–183` rejection of low-`z`, high-`z`, and brown-dwarf interlopers).
- **Exact redshift within `z_phot = 2.70–3.43` and `[S III]+He I/Paγ` vs hot AGN dust contribution to `F444W`:** **candidate tier** (requires JWST NIRSpec spectroscopy for `z_spec` and line-ratio diagnostics).

## Left out

- **Pinpoint single-redshift reporting (`z = 3.43`):** Explicitly refrained from claiming a pinpoint redshift because exact-passband `χ²(z)` profiling proved a flat `z = 2.70–3.43` plateau and showed that `z = 3.43` puts `[O III] 5007` on the red edge roll-off of `F200W`.
- **Sub-PSF reference artifacts:** Scrubbed from the same-mosaic field-PSF star catalog prior to computing reference FWHM medians.

## Open questions

- **JWST NIRSpec PRISM / G235M / G395M spectroscopy (decisive test):** Directly measures `z_spec`, rest-frame equivalent widths of `[O III] 5007`, `Hβ`, and `Hα`, tests for broad Balmer components (AGN vs extreme starburst), and cleanly separates `[S III] 9069/9532 + He I 10830 + Paγ` line emission from a rising hot-dust continuum in `F444W`.
- **Spatially resolved slit / IFU spectroscopy across `PA ≈ 238°`:** Tests whether the `0.22″` SW companion knot shares the core's redshift and ionization state (interacting pair / star-forming clump).

## Reproduce

- **Self-contained verification (no downloads, Python standard library only):**
  `python3 -I findings/code/jwst-venus-eelg1/verify.py`
  Independently recomputes all `7` AB magnitudes from nanojansky fluxes, sawtooth band excesses (`F150W - F200W = +1.61`, `F356W - F277W = +0.87`, `F356W - F444W = +0.86`), pure-stdlib continuum-only vs EELG `χ²` (`Δχ² = 583.65` at `4%` floor; `392.5–393.5` across the `5%`-floor plateau), extended empirical field-PSF ratios (`1.094–1.167`), Stage-2 four-dither dispersion (`0.016 mag` `F444W`, `0.052 mag` `F356W`) with edge-margin roll-off check, and exact card and WebP asset parity.
- **Companion Zenodo Preprint:** Concept DOI https://doi.org/10.5281/zenodo.25128907 · Version 2 https://doi.org/10.5281/zenodo.25131462.

## Corrections

- 2026-12-12: initial submission to Skydex as a candidate-tier compact extreme emission-line galaxy / AGN (`z_phot = 2.70–3.43`, `F200W = 24.03` `+1.61 mag` excess, `F444W = 24.81` `+0.86 mag` excess) with a resolved `0.22″` SW companion knot in JWST Cycle 4 VENUS (`RXCJ0911+1746`, GO-6882), explicitly documenting the broad redshift plateau, `[S III]+He I/Paγ` vs hot-dust degeneracy, and clean Stage-2 detector-edge margins.
