---
id: euclid-dr1-l011037-dspl
name: "EUCL-DR1-L011037 (J104915.44+781317.0): Double-Source-Plane Strong Lens Candidate in Euclid DR1"
batch_count: null
short_description: "Double-source-plane strong lens candidate in Euclid DR1 (theta_E1 = 1.05\", theta_E2 = 2.06\", beta = 0.507)"
subtitle: "Euclid DR1 Wide (VIS, Y, J, H) | z_phot = 0.95 | beta = 0.5072 +/- 0.0076 | dBIC = +1233.5 vs 1-Sersic unlensed arc | 10.7 sigma East residual"
claim: >-
  Evaluates EUCL-DR1-L011037 (EUCL-DR1 J104915.439+781317.02; z_phot = 0.95, VIS = 21.53), previously cataloged
  in the Euclid DR1 ECLIPSE catalog as a Grade B single-lens candidate, as a candidate double-source-plane strong
  gravitational lens (DSPL). Lenstronomy modeling of 5,856 edge-masked VIS pixels with explicit light and an SIS
  mass perturber for the red East companion at 3.77" (theta_E_pert = 0.182" +/- 0.130") yields
  theta_E1 = 1.047" +/- 0.025", theta_E2 = 2.064" +/- 0.068", and beta = 0.5072 +/- 0.0076. This DSPL model
  improves BIC over a single-source lens (dBIC = +2144.8) and over a single-source lens plus one unlensed Sersic
  arc (dBIC = +1233.5), and a 10.7 sigma VIS residual excess is present in a 28-pixel aperture at the predicted
  East counter-image position (-1.3", 0.0"). Four-band PSF-matched Euclid photometry separates the outer West arc
  from the deflector (18.6 sigma in VIS - H) and from the inner ring (4.8 sigma in VIS - H, 9.3 sigma in J - H).
  Spectroscopic confirmation is required because a two-component unlensed Sersic model along the West arc achieves
  a lower BIC (dBIC = -133.1) and the candidate East counter-image lies close to the inner ring.
claim_type: confirmation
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
  cutout_label: "Euclid DR1 H/Y/VIS RGB cutout and 8-panel lenstronomy model comparison with East companion SIS perturber"
  cutouts:
    - src: findings/assets/euclid-dr1-l011037-dspl/euclid_rgb_cutout.webp
      label: "Euclid DR1 H/Y/VIS RGB cutout (9.0\" x 9.0\", N up, E left): red deflector, inner blue ring (1.05\"), outer West arc (2.06\"), and red East companion (3.77\")"
    - src: findings/assets/euclid-dr1-l011037-dspl/l011037_perturber_test.webp
      label: "8-panel lenstronomy model comparison including explicit East companion light and SIS mass perturber (dBIC = +1233.5 vs H0b_pert; 10.7 sigma residual at predicted East counter-image)"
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
    dim: "+/- 0.025\" (S1) and +/- 0.068\" (S2); East SIS perturber 0.182\" +/- 0.130\""
  - label: scaling factor beta
    value: "0.5072 +/- 0.0076"
    dim: "Consistent with Planck 2018 flat LCDM at z_d = 0.95"
  - label: model selection (VIS)
    value: "dBIC = +1233.5"
    dim: "H1_pert vs H0b_pert (+2144.8 vs H0a_pert; -133.1 vs H0b2_pert)"
  - label: East counter-image
    value: "10.7 sigma (VIS)"
    dim: "Observed 0.132 +/- 0.012 vs predicted 0.101 at (-1.3\", 0.0\")"
  - label: 4-band color contrast
    value: "9.3 sigma (J - H)"
    dim: "S2 vs S1: +0.516 +/- 0.055 mag (J - H), +0.341 +/- 0.071 (VIS - H, 4.8 sigma)"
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

## Summary

Prior catalog credit: this system is already cataloged as a Grade B strong-lens candidate (`EUCL-DR1-L011037`) in the Euclid DR1 ECLIPSE catalog; this finding evaluates a double-source-plane lensing interpretation of that cataloged candidate.

From a search of the 8,949 Grade B strong-lens candidates in the Euclid DR1 ECLIPSE catalog, **EUCL-DR1-L011037** (`EUCL-DR1 J104915.439+781317.02`; RA = 162.314332 deg, Dec = +78.221395 deg, Euclid MER ID `1623143322782214000`, Tile `102164596`) is evaluated as a candidate double-source-plane strong gravitational lens (DSPL). The red early-type deflector has a Euclid DR1 PHZ median photometric redshift of `z_phot = 0.950` (`phz_flags = 0`, Sersic magnitudes `VIS = 21.53`, `Y = 20.12`, `J = 19.67`, `H = 19.26`). While ECLIPSE DR1 catalogs the system as a Grade B single lens, the presence of a second, outer tangential arc to the West with distinct near-infrared colors motivates testing a two-source-plane lensing geometry.

![EUCL-DR1-L011037 8-panel lenstronomy model comparison](findings/assets/euclid-dr1-l011037-dspl/l011037_perturber_test.webp)

## 4-Band PSF-Matched Photometry and Lenstronomy Modeling

PSF-matched aperture photometry across Euclid `VIS`, `Y`, `J`, and `H` (full values in `findings/code/euclid-dr1-l011037-dspl/l011037_perturber_test.json`) yields:
- Deflector: `VIS - H = 2.485 +/- 0.007`
- Red East companion at `(-3.465", +1.405")` (`3.766"` separation): `VIS - H = 2.313 +/- 0.010`
- Inner blue ring (Source 1): `VIS - H = 0.964 +/- 0.032`, `J - H = 0.051 +/- 0.024`
- Outer West arc (Source 2): `VIS - H = 1.305 +/- 0.063`, `J - H = 0.567 +/- 0.050`

The outer West arc is bluer than the deflector by `-1.180 +/- 0.063` mag in `VIS - H` (`18.6 sigma`), and redder than the inner ring by `+0.341 +/- 0.071` mag in `VIS - H` (`4.8 sigma`) and `+0.516 +/- 0.055` mag in `J - H` (`9.3 sigma`), consistent with two distinct background sources.

To test whether the outer West arc can be explained without a second source plane, we modeled `5,856` edge-masked VIS pixels in `lenstronomy` using an SIE + external shear deflector together with explicit light and an SIS mass perturber for the red East companion:

| Model | Free params (k) | chi2 | red chi2 | BIC | dBIC (vs H1_pert) |
|---|---:|---:|---:|---:|---:|
| `H0a_pert` (S1 + East SIS) | 15 | 9537.7 | 1.633 | 9667.9 | +2144.8 |
| `H0b_pert` (S1 + 1 unlensed Sersic + East SIS) | 22 | 8565.7 | 1.468 | 8756.6 | +1233.5 |
| `H1_pert` (DSPL S1 + S2 + East SIS) | 23 | 7323.6 | 1.256 | 7523.1 | baseline |
| `H0b2_pert` (S1 + 2 unlensed Sersic + East SIS) | 29 | 7138.4 | 1.225 | 7390.0 | -133.1 |

The `H1_pert` fit yields `theta_E1 = 1.047" +/- 0.025"`, `theta_E2 = 2.064" +/- 0.068"`, `beta = 0.5072 +/- 0.0076`, `theta_E_pert(S1) = 0.182" +/- 0.130"`, `e_mass = 0.094`, and `gamma_ext = 0.043`. Under Planck 2018 flat LCDM at `z_d = 0.95`, `beta = 0.5072` corresponds to physically viable source redshift pairs (for example `(z_s1, z_s2) = (1.29, 2.0)` or `(1.45, 3.0)`). In the VIS residual after subtracting the deflector, East companion, and Source 1, a `10.7 sigma` flux excess (`0.132 +/- 0.012` vs. `0.101` predicted) is measured in a 28-pixel aperture at the predicted East counter-image position `(-1.3", 0.0")`.

## Comparison with Published Catalogs and Literature

| Catalog / Source | Result |
|---|---|
| Euclid DR1 ECLIPSE strong-lens catalog | Listed as a Grade B single-lens candidate (`EUCL-DR1-L011037`); not classified as a DSPL |
| Published Euclid DSPL catalogs (88 systems) | Absent; nearest published Euclid DSPL lies `9,065"` (`2.52 deg`) away |
| NED (30" cone search) | Unreferenced IR sources only; closest is `WISEA J104915.66+781317.3` at `0.78"` (0 references, 0 redshifts) |
| NASA ADS | 0 matches |
| `macrogrants/skydex` (`upstream/main`) | 0 matches |
| CDS SIMBAD | Unchecked at verification time (TAP endpoint returned HTTP 404); should be re-queried before submission |

## Limitations and Follow-Up

1. **Two-Component Unlensed Null (`H0b2_pert`):** Placing two unlensed Sersic profiles end-to-end along the West arc (`k = 29`) yields a lower BIC (`dBIC = -133.1`) than `H1_pert` (`k = 23`), although this model does not account for the predicted East counter-image.
2. **Counter-Image Proximity:** The predicted East counter-image at `r ~ 1.3"` sits close to the inner Einstein ring (`1.05"`), so residual light from Source 1 cannot be excluded from VIS imaging alone.
3. **Lack of Spectroscopy:** Both the deflector redshift (`z_phot = 0.95`, photometric) and the two background source redshifts are unmeasured. Spectroscopic redshifts for the deflector, inner ring, and outer West arc are required to confirm or refute the DSPL interpretation.
