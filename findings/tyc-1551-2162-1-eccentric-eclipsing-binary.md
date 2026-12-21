---
id: tyc-1551-2162-1-eccentric-eclipsing-binary
name: TYC 1551-2162-1
batch_count: null
short_description: Eccentric twin detached eclipsing binary (P = 26.643 d, e = 0.598) correcting the 75.52 d Gaia DR4 photometric period
subtitle: TESS S26, S52-53, S79-80 | P = 26.64304 d | Min I 36.0% (0.49 mag), Min II 5.4% at phi = 0.6836 | Gaia DR4 SB2
claim: >-
  Determines the eclipsing ephemeris, 36.0% (0.49 mag) periastron primary eclipse, and 5.4% (0.060 mag)
  apastron secondary eclipse (phase 0.68364 +/- 0.00032) of the eccentric twin spectroscopic binary TYC 1551-2162-1
  (TIC 43733152, Gaia DR3 4548894459853316224; G = 10.366, Tmag = 10.031). Five full eclipses across five TESS
  sectors (S26, S52, S53, S79, S80; 2020-2024) yield P = 26.643040 +/- 0.000206 d and
  Min I = BJD_TDB 2460467.2374 +/- 0.0023, agreeing with the independent Gaia DR4 SB2 orbital period
  (P = 26.64442 +/- 0.00236 d, e = 0.5979 +/- 0.0117, q = 0.9963) at 0.58 sigma and correcting the erroneous
  75.516 d photometric period published in Gaia DR4 vari_eclipsing_binary.
claim_type: confirmation
status: candidate
kind: eclipsing-binary-variable-star
uat:
- Eclipsing binary stars
- Detached binary stars
- Spectroscopic binary stars
author: '@seryn33'
date: '2026-12-20'
known_host: true
moving: false
discoverer: Samuel De Queiroz (@seryn33)
discovered_date: '2026-11-22'
viewer: data-plot
images:
  cutout: findings/assets/tyc-1551-2162-1-eccentric-eclipsing-binary/cutout.webp
  cutout_label: Pan-STARRS1 DR1 color (z/g), 4' x 4' (N up, E left); TYC 1551-2162-1 at centre
  fov_arcsec: 240
  survey: auto
  blink_surveys:
  - ps1
  - dss2
  scale_label: null
  figure: findings/assets/tyc-1551-2162-1-eccentric-eclipsing-binary/lightcurve.webp
  figure_caption: Phase-folded TESS light curve of TYC 1551-2162-1 across Sectors 26, 52-53, and 79-80 (left) and
    zoomed comparison of the periastron primary eclipse (36.0%) and grazing apastron secondary eclipse (5.4%
    at phi = 0.6836) (right).
coords:
  ra_deg: 265.30378
  dec_deg: 16.04648
  epoch_mjd: null
identifiers:
- TYC 1551-2162-1
- TIC 43733152
- Gaia DR3 4548894459853316224
- 2MASS J17411291+1602474
summary_rows:
- label: period
  value: 26.643040 d
  dim: +/- 0.000206 d (5 eclipses over 4.1 yr; Gaia DR4 SB2 26.64442 +/- 0.00236 d)
- label: epoch (Min I)
  value: BJD_TDB 2460467.2374
  dim: +/- 0.0023 d (HJD_UTC 2460467.2365)
- label: variability type
  value: EA (eccentric)
  dim: e = 0.5979 +/- 0.0117, q = 0.9963 (Gaia DR4 SB2)
- label: primary eclipse
  value: 36.0% (0.49 mag)
  dim: near periastron (S79 & S80); missed in Gaia DR4 vari_eclipsing_binary
- label: secondary eclipse
  value: 5.4% (0.060 mag)
  dim: phase 0.68364 +/- 0.00032 (Gaia DR4 SB2 predicts ~0.696)
- label: minimum masses
  value: 1.453 + 1.447 M_sun
  dim: M1 sin^3 i = 1.453 M_sun, M2 sin^3 i = 1.447 M_sun (a sin i = 53.53 R_sun)
- label: contamination
  value: < 0.59% total
  dim: 7 Gaia neighbors < 25" (brightest dG = +5.72 at 21.3")
viewer_data:
  export_pill: P = 26.643040 d · Min I BJD 2460467.2374 · TESS S26, S52-53, S79-80
  plot:
    mode: phase
    x_label: Orbital phase (P = 26.643040 d, Min I = BJD_TDB 2460467.2374)
    y_label: 'TESS magnitude (zero point: Tmag 10.031 at median flux)'
    invert_y: true
    x_min: -0.25
    x_max: 1.25
    y_min: 9.98
    y_max: 10.56
    legend_pos: bottom-right
    annotations:
    - x: 0.0
      y: 10.53
      text: Min I (36.0%, 0.49 mag)
      align: center
    - x: 0.6836
      y: 10.12
      text: Min II (5.4%, phi=0.6836)
      align: center
    series:
    - label: TESS photometry, phase-binned median
      color: '#111827'
      style: points
      points:
      - - -0.24659
        - 10.03051
      - - -0.23977
        - 10.03062
      - - -0.23295
        - 10.03053
      - - -0.22614
        - 10.03052
      - - -0.21932
        - 10.03041
      - - -0.2125
        - 10.03045
      - - -0.20568
        - 10.03014
      - - -0.19886
        - 10.03067
      - - -0.19205
        - 10.0304
      - - -0.18523
        - 10.03045
      - - -0.17841
        - 10.03081
      - - -0.17159
        - 10.03129
      - - -0.16477
        - 10.02995
      - - -0.15795
        - 10.02875
      - - -0.15114
        - 10.02859
      - - -0.14432
        - 10.02945
      - - -0.1375
        - 10.03022
      - - -0.13068
        - 10.03114
      - - -0.12386
        - 10.03055
      - - -0.11705
        - 10.03047
      - - -0.11023
        - 10.03037
      - - -0.10341
        - 10.03039
      - - -0.09659
        - 10.03078
      - - -0.08977
        - 10.03056
      - - -0.08295
        - 10.03002
      - - -0.07614
        - 10.03013
      - - -0.06932
        - 10.03019
      - - -0.0625
        - 10.03021
      - - -0.05568
        - 10.03058
      - - -0.04886
        - 10.03045
      - - -0.04205
        - 10.03074
      - - -0.03523
        - 10.03082
      - - -0.02841
        - 10.03151
      - - -0.02159
        - 10.03124
      - - -0.01477
        - 10.03047
      - - -0.00795
        - 10.03092
      - - -0.00114
        - 10.40896
      - - 0.00568
        - 10.05854
      - - 0.0125
        - 10.03117
      - - 0.01932
        - 10.03106
      - - 0.02614
        - 10.03079
      - - 0.03295
        - 10.03067
      - - 0.03977
        - 10.03036
      - - 0.04659
        - 10.03027
      - - 0.05341
        - 10.0304
      - - 0.06023
        - 10.03043
      - - 0.06705
        - 10.03048
      - - 0.07386
        - 10.03051
      - - 0.08068
        - 10.03059
      - - 0.0875
        - 10.03054
      - - 0.09432
        - 10.03048
      - - 0.10114
        - 10.03036
      - - 0.10795
        - 10.03029
      - - 0.11477
        - 10.03045
      - - 0.12159
        - 10.03039
      - - 0.12841
        - 10.0304
      - - 0.13523
        - 10.03034
      - - 0.14205
        - 10.03056
      - - 0.14886
        - 10.03049
      - - 0.15568
        - 10.03056
      - - 0.1625
        - 10.03059
      - - 0.16932
        - 10.03032
      - - 0.17614
        - 10.03015
      - - 0.18295
        - 10.03035
      - - 0.18977
        - 10.03048
      - - 0.19659
        - 10.03059
      - - 0.20341
        - 10.03047
      - - 0.21023
        - 10.03042
      - - 0.21705
        - 10.03039
      - - 0.22386
        - 10.03019
      - - 0.23068
        - 10.03081
      - - 0.2375
        - 10.03038
      - - 0.24432
        - 10.0303
      - - 0.25114
        - 10.03122
      - - 0.25795
        - 10.03107
      - - 0.26477
        - 10.03095
      - - 0.27159
        - 10.03071
      - - 0.27841
        - 10.03045
      - - 0.28523
        - 10.03037
      - - 0.29205
        - 10.03033
      - - 0.29886
        - 10.03043
      - - 0.30568
        - 10.03025
      - - 0.3125
        - 10.03031
      - - 0.31932
        - 10.03063
      - - 0.32614
        - 10.03031
      - - 0.33295
        - 10.03056
      - - 0.33977
        - 10.03025
      - - 0.34659
        - 10.03111
      - - 0.35341
        - 10.03088
      - - 0.36023
        - 10.03027
      - - 0.36705
        - 10.02924
      - - 0.37386
        - 10.02924
      - - 0.38068
        - 10.02956
      - - 0.3875
        - 10.03008
      - - 0.39432
        - 10.03066
      - - 0.40114
        - 10.03052
      - - 0.40795
        - 10.03026
      - - 0.41477
        - 10.03027
      - - 0.42159
        - 10.03054
      - - 0.42841
        - 10.03049
      - - 0.43523
        - 10.03049
      - - 0.44205
        - 10.0306
      - - 0.44886
        - 10.03083
      - - 0.45568
        - 10.03082
      - - 0.4625
        - 10.03074
      - - 0.46932
        - 10.03073
      - - 0.47614
        - 10.02996
      - - 0.48295
        - 10.03051
      - - 0.48977
        - 10.03137
      - - 0.49659
        - 10.0311
      - - 0.50341
        - 10.031
      - - 0.51023
        - 10.0305
      - - 0.51705
        - 10.03017
      - - 0.52386
        - 10.03015
      - - 0.53068
        - 10.03048
      - - 0.5375
        - 10.03073
      - - 0.54432
        - 10.03055
      - - 0.55114
        - 10.03037
      - - 0.55795
        - 10.03057
      - - 0.56477
        - 10.03055
      - - 0.57159
        - 10.03039
      - - 0.57841
        - 10.03014
      - - 0.58523
        - 10.03016
      - - 0.59205
        - 10.03044
      - - 0.59886
        - 10.03054
      - - 0.60568
        - 10.03032
      - - 0.6125
        - 10.03043
      - - 0.61932
        - 10.03013
      - - 0.62614
        - 10.03032
      - - 0.63295
        - 10.03018
      - - 0.63977
        - 10.03027
      - - 0.64659
        - 10.03052
      - - 0.65341
        - 10.03047
      - - 0.66023
        - 10.03064
      - - 0.66705
        - 10.0305
      - - 0.67386
        - 10.04727
      - - 0.68068
        - 10.08544
      - - 0.6875
        - 10.0824
      - - 0.69432
        - 10.04107
      - - 0.70114
        - 10.03016
      - - 0.70795
        - 10.03034
      - - 0.71477
        - 10.03012
      - - 0.72159
        - 10.03028
      - - 0.72841
        - 10.03024
      - - 0.73523
        - 10.03043
      - - 0.74205
        - 10.03048
      - - 0.74886
        - 10.03045
      - - 0.75568
        - 10.03072
      - - 0.7625
        - 10.03053
      - - 0.76932
        - 10.03072
      - - 0.77614
        - 10.03063
      - - 0.78295
        - 10.0303
      - - 0.78977
        - 10.03035
      - - 0.79659
        - 10.03044
      - - 0.80341
        - 10.03086
      - - 0.81023
        - 10.03036
      - - 0.81705
        - 10.03035
      - - 0.82386
        - 10.0311
      - - 0.83068
        - 10.03124
      - - 0.8375
        - 10.02923
      - - 0.84432
        - 10.02861
      - - 0.85114
        - 10.02882
      - - 0.85795
        - 10.02975
      - - 0.86477
        - 10.03061
      - - 0.87159
        - 10.03096
      - - 0.87841
        - 10.03063
      - - 0.88523
        - 10.03039
      - - 0.89205
        - 10.03024
      - - 0.89886
        - 10.03042
      - - 0.90568
        - 10.03089
      - - 0.9125
        - 10.03037
      - - 0.91932
        - 10.03015
      - - 0.92614
        - 10.03002
      - - 0.93295
        - 10.03023
      - - 0.93977
        - 10.03041
      - - 0.94659
        - 10.03059
      - - 0.95341
        - 10.03048
      - - 0.96023
        - 10.03062
      - - 0.96705
        - 10.03124
      - - 0.97386
        - 10.03139
      - - 0.98068
        - 10.03076
      - - 0.9875
        - 10.03051
      - - 0.99432
        - 10.0574
      - - 1.00114
        - 10.40896
      - - 1.00795
        - 10.03183
      - - 1.01477
        - 10.03121
      - - 1.02159
        - 10.03101
      - - 1.02841
        - 10.03071
      - - 1.03523
        - 10.03061
      - - 1.04205
        - 10.03033
      - - 1.04886
        - 10.03028
      - - 1.05568
        - 10.03047
      - - 1.0625
        - 10.03044
      - - 1.06932
        - 10.0304
      - - 1.07614
        - 10.03062
      - - 1.08295
        - 10.03066
      - - 1.08977
        - 10.0305
      - - 1.09659
        - 10.03048
      - - 1.10341
        - 10.03033
      - - 1.11023
        - 10.03037
      - - 1.11705
        - 10.03034
      - - 1.12386
        - 10.03041
      - - 1.13068
        - 10.03027
      - - 1.1375
        - 10.03057
      - - 1.14432
        - 10.03047
      - - 1.15114
        - 10.03071
      - - 1.15795
        - 10.03034
      - - 1.16477
        - 10.03064
      - - 1.17159
        - 10.03027
      - - 1.17841
        - 10.03022
      - - 1.18523
        - 10.03029
      - - 1.19205
        - 10.03061
      - - 1.19886
        - 10.03052
      - - 1.20568
        - 10.03044
      - - 1.2125
        - 10.03042
      - - 1.21932
        - 10.03032
      - - 1.22614
        - 10.03019
      - - 1.23295
        - 10.03091
      - - 1.23977
        - 10.03026
      - - 1.24659
        - 10.0306
---

## Summary and Evidence

Prior catalog credit: Gaia DR4 already published the double-lined spectroscopic orbit (`gaiadr4.nss_two_body_orbit`, P = 26.64442 +/- 0.00236 d, e = 0.5979) and an eclipsing-binary entry with an erroneous photometric period (`gaiadr4.vari_eclipsing_binary`, P = 75.516 d); this finding confirms the SB2 orbital period photometrically with TESS and corrects the Gaia DR4 eclipsing period.

TYC 1551-2162-1 (TIC 43733152, Gaia DR3 4548894459853316224; G = 10.366, BP - RP = 0.627, parallax = 1.939 mas, d ~ 516 pc, RUWE = 0.974, Teff = 6379 K) is a bright eccentric detached eclipsing binary observed across five TESS sectors (S26, S52, S53, S79, and S80; 20,811 combined normalized cadences spanning 4.1 years from 2020 to 2024).

- **Ephemeris and eclipse geometry:** Combining two periastron primary eclipses in Sectors 79 and 80 (depth 36.0% / 0.49 mag; BTJD 3467.2371 and 3493.8811) with three grazing apastron secondary eclipses in Sectors 26, 52, and 53 (depth 5.4% / 0.060 mag) yields P = 26.643040 +/- 0.000206 d, Min I = BJD_TDB 2460467.2374 +/- 0.0023 (HJD_UTC 2460467.2365), and secondary phase phi_II = 0.68364 +/- 0.00032 (linear fit chi2_r = 0.049, O - C residuals < 0.8 min).
- **Agreement with Gaia DR4 SB2 and correction of Gaia DR4 `vari_eclipsing_binary`:** Gaia DR4 `nss_two_body_orbit` reports a double-lined spectroscopic orbit (SB2; 72 good RVS transits per component, significance = 53.9, P = 26.64442 +/- 0.00236 d, e = 0.5979 +/- 0.0117, omega = 243.83 +/- 1.17 deg, K1 = 63.29 +/- 1.17 km/s, K2 = 63.52 +/- 0.94 km/s, q = 0.9963). The TESS photometric period agrees with the Gaia DR4 SB2 period to 0.58 sigma and supersedes the earlier Gaia DR3 SB2 period of 26.780 d. Gaia DR4 did not produce an `EclipsingSpectroSB2` solution, and `gaiadr4.vari_eclipsing_binary` instead lists an incorrect photometric period of P = 75.516 d (`frequency = 0.013242 d^-1`, `frequency_rv_consistency_flag = -2`, primary depth 0.074 mag, secondary 0.017 +/- 0.020 mag), consistent with sparse Gaia photometric sampling of the narrow periastron eclipse.
- **Contamination and localization:** A Gaia DR3 cone search within 25" (1.2 TESS pixels) finds 7 faint neighbors contributing 0.59% combined flux (brightest neighbor G = 16.09, dG = +5.72 at 21.3"), excluding a background blend origin for either eclipse. Aperture-radius checks in S26, S52-53, and S79-80 confirm that both eclipses are centered on TYC 1551-2162-1.

## Measured and Inferred Parameters

- **Orbital period (TESS 5-sector baseline):** P = 26.643040 +/- 0.000206 d (Gaia DR4 SB2: 26.64442 +/- 0.00236 d).
- **Reference epoch (Min I):** BJD_TDB 2460467.2374 +/- 0.0023 (HJD_UTC 2460467.2365).
- **Eclipse depths:** Primary 36.0% (0.49 mag, S79/S80); secondary 5.4% (0.060 mag, S26/S52/S53).
- **Secondary phase:** phi_II = 0.68364 +/- 0.00032 (Gaia DR4 SB2 e = 0.598, omega = 243.8 deg predicts phi_II ~ 0.696).
- **Minimum dynamical masses (from Gaia DR4 SB2):** M1 sin^3 i = 1.453 M_sun, M2 sin^3 i = 1.447 M_sun (q = 0.9963), projected semi-major axis a sin i = 53.53 R_sun.
- **Physical interpretation:** The pronounced depth contrast between equal-mass twin stars (36.0% vs. 5.4%) follows directly from the orbital eccentricity (e = 0.598): primary conjunction occurs near periastron at small projected separation, whereas secondary conjunction occurs near apastron at wide separation, producing a grazing eclipse.

## Comparison with Published Catalogs and Literature

Cross-checks performed on 2026-12-20:

| Catalog / Source | Result |
|---|---|
| `gaiadr4.nss_two_body_orbit` (SB2) | Present: P = 26.64442 +/- 0.00236 d, e = 0.5979, q = 0.9963 (0.58 sigma agreement with TESS) |
| `gaiadr4.vari_eclipsing_binary` | Present with erroneous period P = 75.516 d (`frequency_rv_consistency_flag = -2`), corrected here |
| IJspeert et al. (2024, `J/A+A/691/A242`) | Flagged as an unperiodized automated EB candidate (no ephemeris) |
| `gaiadr3.vari_eclipsing_binary` (`I/358/veb`) | Absent (0 matches) |
| Prsa et al. (2022) TESS EB catalog | Absent (0 matches) |
| AAVSO VSX (`B/vsx/vsx`, 15" cone) | Absent (0 matches) |
| ASAS-SN variable catalog (`II/366`) | Absent (0 matches) |
| NASA ADS / OpenAlex / arXiv | 0 published articles matching any identifier |
| `macrogrants/skydex` (`upstream/main`) | 0 matches within 60" across 1,804 findings |

## Limitations and Follow-Up

1. **No Joint Light-Curve + RV Fit Yet:** Absolute stellar radii, orbital inclination, and individual effective temperatures have not yet been fitted with a full eccentric binary code (e.g., PHOEBE or `ellc`).
2. **Small Eclipse Sample and Phase Residual:** Only two primary eclipses (S79-S80) and three secondary eclipses (S26, S52-S53) are covered by TESS so far, and the observed secondary phase (`0.68364 +/- 0.00032`) differs slightly from the ~0.696 value implied by the Gaia DR4 SB2 `(e, omega)`. A joint photometric-spectroscopic fit and future eclipse timings are needed to refine `(e, omega)` and test for apsidal motion.
3. **Ground-Based Spectroscopy:** High-resolution spectra would provide individual metallicities and projected rotational velocities to test pseudo-synchronization near periastron.

## Reproduce

1. Retrieve TESS-SPOC (S52, S53) and TESScut FFI photometry (S26, S79, S80) for TIC 43733152 from MAST.
2. Phase-fold on P = 26.643040 d and T0 = BJD_TDB 2460467.2374 to recover the 36.0% primary eclipse at phi = 0 and 5.4% secondary eclipse at phi = 0.6836.
3. Cross-check against ESA Gaia TAP `gaiadr4.nss_two_body_orbit` and `gaiadr4.vari_eclipsing_binary` for `source_id = 4548894459853316224`.
4. Machine-readable parameters are stored in `findings/code/tyc-1551-2162-1-eccentric-eclipsing-binary/summary.json`.
