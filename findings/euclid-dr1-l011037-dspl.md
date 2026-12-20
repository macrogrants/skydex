---
id: euclid-dr1-l011037-dspl
name: "EUCL-DR1-L011037 (J104915.44+781317.0): Silver Double-Source-Plane Strong Lens Candidate in Euclid DR1"
batch_count: null
short_description: "Silver double-source-plane strong lens candidate in Euclid DR1 (theta_E1=1.05\", theta_E2=2.06\", beta=0.507)"
subtitle: "Euclid DR1 Wide (VIS, Y, J, H) | z_phot = 0.95 | beta = 0.5072 +/- 0.0076 | dBIC = +1233.5 vs unlensed arc | 10.7 sigma East counter-image"
claim: >-
  Identifies EUCL-DR1-L011037 (EUCL-DR1 J104915.439+781317.02; z_phot = 0.95, VIS = 21.53), previously listed only as an
  ECLIPSE DR1 Grade B single-lens candidate, as a Silver double-source-plane strong gravitational lens (DSPL) candidate.
  Lenstronomy modeling on 5,856 edge-masked VIS pixels with explicit light and SIS mass perturbation for the red East
  companion at 3.77" (theta_E_pert = 0.182" +/- 0.130") yields theta_E1 = 1.047" +/- 0.025", theta_E2 = 2.064" +/- 0.068",
  and beta = 0.5072 +/- 0.0076, outperforming the single-lens + unlensed-arc null model by dBIC = +1233.5 (+2144.8 vs
  single-source lens). A 10.7 sigma VIS residual matches the predicted East counter-image (-1.3", 0.0"), and 4-band
  PSF-matched photometry separates the outer West arc from the deflector (18.6 sigma in VIS-H) and inner ring (4.8 sigma
  in VIS-H, 9.3 sigma in J-H). Spectroscopy remains needed because a two-Sersic unlensed model reaches dBIC = -133.1 and
  the East counter-image lies close to the inner ring.
claim_type: new discovery
status: candidate
kind: strong-gravitational-lens-dspl
uat:
  - Strong gravitational lensing
  - Einstein rings
  - Gravitational lensing
author: "@seryn33"
date: "2026-12-20"
known_host: false
moving: false
discoverer: "Samuel De Queiroz (@seryn33)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  crosshair: false
  fov_arcsec: 9.0
  scale_label: "ESA Euclid DR1 Wide (VIS 0.10\"/px, NISP Y/J/H) · 9.0\" x 9.0\" (N up, E left)"
  cutout_label: "Euclid DR1 H/Y/VIS RGB cutout and 8-panel lenstronomy referee stress-test (with East companion SIS perturber)"
  cutouts:
    - src: findings/assets/euclid-dr1-l011037-dspl/euclid_rgb_cutout.webp
      label: "Euclid DR1 H/Y/VIS RGB cutout (9.0\" x 9.0\", N up, E left): red deflector, inner blue ring (1.05\"), outer West arc (2.06\"), red East companion (3.77\")"
    - src: findings/assets/euclid-dr1-l011037-dspl/l011037_perturber_test.webp
      label: "8-panel lenstronomy referee stress-test with explicit East companion light + SIS perturber (dBIC = +1233.5 vs H0b_pert, 10.7 sigma East counter-image)"
coords:
  ra_deg: 162.3143322554
  dec_deg: 78.221394657
  epoch_mjd: null
identifiers:
  - EUCL-DR1-L011037
  - EUCL-DR1 J104915.439+781317.02
  - Euclid MER 1623143322782214000
  - WISEA J104915.66+781317.3
summary_rows:
  - label: Einstein radii
    value: "1.047\" / 2.064\""
    dim: "+/- 0.025\" (S1) and +/- 0.068\" (S2); East SIS pert 0.182\" +/- 0.130\""
  - label: scaling factor beta
    value: "0.5072 +/- 0.0076"
    dim: "Cosmologically viable at z_d = 0.95 (Planck 2018)"
  - label: model selection (VIS)
    value: "dBIC = +1233.5"
    dim: "H1_pert vs H0b_pert (+2144.8 vs H0a_pert; -133.1 vs H0b2_pert)"
  - label: East counter-image
    value: "10.7 sigma (VIS)"
    dim: "Obs 0.132 +/- 0.012 vs pred 0.101 at (-1.3\", 0.0\")"
  - label: 4-band color contrast
    value: "9.3 sigma (J-H)"
    dim: "S2 vs S1: +0.516 +/- 0.055 mag (J-H), +0.341 +/- 0.071 (VIS-H, 4.8 sigma)"
  - label: deflector photo-z
    value: "z_phot = 0.95"
    dim: "Euclid DR1 PHZ median (VIS Sersic = 21.53, H = 19.26)"
viewer_data:
  export_pill: "EUCL-DR1-L011037: 4-band PSF-matched AB magnitudes (Euclid VIS, Y, J, H)"
  plot:
    mode: scatter
    title: "EUCL-DR1-L011037: 4-Band PSF-Matched Aperture SED (VIS, Y, J, H)"
    x_label: "Effective wavelength (microns: VIS=0.71, Y=1.08, J=1.37, H=1.77)"
    y_label: "PSF-matched aperture AB magnitude"
    invert_y: true
    x_min: 0.60
    x_max: 1.90
    y_min: 20.2
    y_max: 25.3
    legend_pos: bottom-right
    series:
      - label: "Deflector (VIS-H = 2.485 +/- 0.007)"
        color: "#ef4444"
        style: line
        points:
          - [0.71, 23.078]
          - [1.08, 21.432]
          - [1.37, 20.997]
          - [1.77, 20.593]
      - label: "East companion at 3.77\" (VIS-H = 2.313 +/- 0.010)"
        color: "#f59e0b"
        style: line
        points:
          - [0.71, 23.484]
          - [1.08, 22.023]
          - [1.37, 21.556]
          - [1.77, 21.171]
      - label: "Source 1 inner ring (VIS-H = 0.964 +/- 0.032)"
        color: "#38bdf8"
        style: line
        points:
          - [0.71, 24.052]
          - [1.08, 23.299]
          - [1.37, 23.139]
          - [1.77, 23.088]
      - label: "Source 2 outer West arc (VIS-H = 1.305 +/- 0.063)"
        color: "#a855f7"
        style: line
        points:
          - [0.71, 24.940]
          - [1.08, 24.493]
          - [1.37, 24.202]
          - [1.77, 23.635]
reproduce:
  data_inputs: "Public ESA Euclid DR1 Wide cutouts (Tile 102164596; VIS, NIR_Y, NIR_J, NIR_H) and MER/PHZ catalogs for EUCL-DR1-L011037. Machine-readable fit and photometry receipt: findings/code/euclid-dr1-l011037-dspl/l011037_perturber_test.json."
reported_to: "not yet"
---

## Summary & Novelty

**Author:** Samuel De Queiroz (ORCID [0009-0003-7113-7784](https://orcid.org/0009-0003-7113-7784), `@seryn33`).

From a systematic scan of all 8,949 Grade B strong-lens candidates in the Euclid DR1 ECLIPSE catalog, **EUCL-DR1-L011037** (`EUCL-DR1 J104915.439+781317.02`, `RA = 162.314332 deg`, `Dec = +78.221395 deg`, MER ID `1623143322782214000`, Tile `102164596`) is identified as a **Silver double-source-plane strong lens (DSPL) candidate**. The red early-type deflector sits at `z_phot = 0.95` (Euclid PHZ median `0.950`, `phz_flags = 0`, Sersic `VIS = 21.53`, `Y = 20.12`, `J = 19.67`, `H = 19.26`).

**Novelty checks:** Cataloged in ECLIPSE DR1 only as a Grade B single lens; absent from all 88 published Euclid DSPLs (nearest known DSPL at `9,065"` / `2.52 deg`), NASA ADS (0 hits), and Skydex (0 matches). A 30" NED cone search returns only unreferenced WISEA IR sources (closest `WISEA J104915.66+781317.3` at `0.78"`, 0 references, 0 redshifts). CDS SIMBAD TAP returned HTTP 404 during final verification.

![EUCL-DR1-L011037 8-panel lenstronomy referee stress-test](findings/assets/euclid-dr1-l011037-dspl/l011037_perturber_test.webp)

## 4-Band PSF-Matched Photometry & Lenstronomy Modeling

PSF-matched aperture photometry across Euclid `VIS`, `Y`, `J`, and `H` (full table in `findings/code/euclid-dr1-l011037-dspl/l011037_perturber_test.json`) yields `VIS - H = 2.485 +/- 0.007` for the deflector, `2.313 +/- 0.010` for the red East companion at `(-3.465", +1.405")` (`3.766"` separation), `0.964 +/- 0.032` (`J - H = 0.051 +/- 0.024`) for the inner blue ring (Source 1), and `1.305 +/- 0.063` (`J - H = 0.567 +/- 0.050`) for the outer West arc (Source 2). The outer West arc is **`18.6 sigma` bluer** than the deflector in `VIS - H` (`-1.180 +/- 0.063` mag) and distinct from Source 1 by **`4.8 sigma`** in `VIS - H` (`+0.341 +/- 0.071`) and **`9.3 sigma`** in `J - H` (`+0.516 +/- 0.055`), supporting two separate background sources.

To guard against companion-induced false positives, we modeled `5,856` edge-masked VIS pixels in `lenstronomy` with explicit light and an SIS mass perturber for the red East companion alongside the SIE + external shear deflector:

| Model | Free params (k) | chi2 | red chi2 | BIC | dBIC (H1 vs null) |
|---|---:|---:|---:|---:|---:|
| `H0a_pert` (S1 + East SIS) | 15 | 9537.7 | 1.633 | 9667.9 | **`+2144.8`** |
| `H0b_pert` (S1 + 1 unlensed Sersic + East SIS) | 22 | 8565.7 | 1.468 | 8756.6 | **`+1233.5`** |
| **`H1_pert` (DSPL S1+S2 + East SIS)** | **23** | **7323.6** | **1.256** | **7523.1** | **baseline** |
| `H0b2_pert` (S1 + 2 unlensed Sersic + East SIS) | 29 | 7138.4 | 1.225 | 7390.0 | `-133.1` (caveat) |

The `H1_pert` fit gives `theta_E1 = 1.047" +/- 0.025"`, `theta_E2 = 2.064" +/- 0.068"`, `beta = 0.5072 +/- 0.0076`, `theta_E_pert(S1) = 0.182" +/- 0.130"`, `e_mass = 0.094`, and `gamma_ext = 0.043`. Under Planck 2018 flat LCDM at `z_d = 0.95`, `beta = 0.5072` is cosmologically viable (e.g., `(z_s1, z_s2) = (1.29, 2.0)` or `(1.45, 3.0)`). In the VIS residual after subtracting the deflector, East companion, and S1, a **`10.7 sigma`** excess (`0.132 +/- 0.012` vs `0.101` predicted) is detected in the 28-pixel aperture at the predicted East counter-image position `(-1.3", 0.0")`.

## Honest Caveats

1. **Two-component unlensed null (`H0b2_pert`):** Two unlensed Sersic profiles placed end-to-end along the West arc (`k = 29`) achieve `dBIC = -133.1` relative to `H1_pert`, though they do not predict the East counter-image.
2. **Counter-image proximity:** The predicted East counter-image at `r ~ 1.3"` sits close to the inner ring (`1.05"`), so residual S1 contamination cannot be fully excluded from imaging alone.
3. **Spectroscopy required:** Because `z_d = 0.95` is photometric and both source redshifts are unmeasured, `EUCL-DR1-L011037` remains a **Silver DSPL candidate** pending spectroscopic confirmation.
