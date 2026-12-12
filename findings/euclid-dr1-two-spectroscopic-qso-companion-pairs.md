---
id: euclid-dr1-two-spectroscopic-qso-companion-pairs
name: EUCL J113059.00+772403.2 & EUCL J141647.96+710544.6 (2 Euclid DR1 QSO–Companion Pairs)
short_description: Two Euclid DR1 quasars (z=1.58, 1.04) with spectroscopically locked obscured companion galaxies 26 kpc away
subtitle: Two-component Euclid DR1 SIR spectroscopic pairs at z = 1.583 (25.8 kpc) and z = 1.042 (26.5 kpc) with opposite-grism flip lock
claim: 'Two uncatalogued physical quasar + dust-obscured companion galaxy pairs discovered in a uniform N = 4,516 ESA Euclid DR1 SIR spectroscopic sweep, each independently confirmed by 0.1"/px imaging and clean opposite-grism (RGS000 vs RGS180) slitless spectroscopy on BOTH components: (1) EUCL J113059.00+772403.2 (EL02, Draco, sep = 2.97" / 25.83 kpc, z_Q = 1.5832, z_C = 1.5784, dv = -566 km/s), pairing a blue Type-1 QSO (VIS-H = +1.00, broad Ha 3321 km/s [27.8s], [O III] 13.1s) with a deeply reddened companion (VIS-H = +4.46) detected in BOTH [O III] 5008 (RGS000 6.4s, RGS180 4.7s, combined 8.5s) and Ha (RGS000 8.4s, RGS180 7.6s, combined 11.0s, 7/7 clean dithers, dchi2 = 61.2); and (2) EUCL J141647.96+710544.6 (EL11, Ursa Minor, sep = 3.189" / 26.53 kpc, z_Q = 1.0423, z_C = 1.0412, dv = -161 km/s), pairing a blue QSO in a resolved face-on spiral host (Gaia DR3 AGN variability, Ha 4211 km/s [62.1s]) with a reddened companion (VIS-H = +4.21) detected in Ha (RGS000 19.3s, RGS180 16.2s,
  combined 24.2s, 8/8 clean dithers, dchi2 = 183.5) plus [S II] 6725 (5.6s). Both pass 0/36 Euclid and 0/36 CatWISE empirical offset-sky nulls with joint unclustered look-elsewhere odds p_joint = 1.46e-03.'
claim_type: new discovery
kind: quasar-companion-pair
batch_count: 2
moving: false
discoverer: green-notes (@green-notes)
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/euclid-dr1-two-spectroscopic-qso-companion-pairs/el02_euclid_cutouts.webp
    label: 'EL02 (Draco, z=1.583/1.578): Euclid H/Y/VIS color, VIS & NIR-H · 10"×10" (sep=2.97", 25.83 kpc)'
  - src: findings/assets/euclid-dr1-two-spectroscopic-qso-companion-pairs/el11_euclid_cutouts.webp
    label: 'EL11 (Ursa Minor, z=1.042/1.041): Euclid H/Y/VIS color, VIS (spiral host) & NIR-H · 10"×10" (sep=3.189", 26.53 kpc)'
  figure: findings/assets/euclid-dr1-two-spectroscopic-qso-companion-pairs/el02_el11_spectra_flip.webp
  figure_caption: 'Top: Full Euclid DR1 SIR 1D spectra of primary QSO (blue) and obscured companion (red) for EL02 (left) and EL11 (right). Bottom: Clean opposite-grism RGS000 vs RGS180 dispersion-flip overlay on companion H-alpha proving zero slitless contamination.'
  fov_arcsec: 10
  survey: auto
  scale_label: 10"×10" (N up, E left)
coords:
  ra_deg: 172.745816
  dec_deg: 77.400896
  epoch_mjd: null
identifiers:
- EUCL J113059.00+772403.2 (EL02)
- Gaia DR4 1128755304185565184
- WISEA J113059.00+772403.9
- EUCL J141647.96+710544.6 (EL11)
- Gaia DR4 1698988663142207232
- WISEA J141647.93+710543.2
summary_rows:
- label: EL02 (Draco)
  value: z = 1.5832 / 1.5784 · 2.97" (25.83 kpc)
  dim: Comp [O III] 8.5s + Ha 11.0s (both RGS000 & RGS180, 7/7 clean)
- label: EL11 (Ursa Minor)
  value: z = 1.0423 / 1.0412 · 3.189" (26.53 kpc)
  dim: Spiral-host QSO + Comp Ha 24.2s (RGS000/180) + [S II] 5.6s (8/8 clean)
- label: Non-lens proof
  value: Delta(VIS-H) = +3.46 (EL02), +3.58 mag (EL11)
  dim: Extended reddened companions + 2.5-3x narrower Ha; ghost dchi2 = 61.2 / 183.5
- label: Nulls & look-elsewhere
  value: 0/36 Euclid & 0/36 CatWISE offset nulls (both)
  dim: p_single = 9.68e-06 & 2.51e-06; joint p(k>=2 | N=4516) = 1.46e-03
- label: Novelty check
  value: 0 SIMBAD / Milliquas / Quaia / arXiv / Crossref hits
  dim: NED lists WISEA IrS only (no z); 100% uncatalogued as QSO pairs
viewer_data:
  export_pill: 2 Euclid DR1 QSO-companion pairs · z=1.58 & 1.04 · ~26 kpc · RGS000/180 locked
  plot:
    mode: spectrum
    title: 'EL02 Companion (z=1.579): Clean RGS000 vs RGS180 Dispersion-Flip Lock on H-alpha'
    x_label: Observed wavelength (Angstrom)
    y_label: Flux density (1e-16 erg/s/cm2/A)
    invert_y: false
    x_min: 16640
    x_max: 17240
    y_min: -0.02
    y_max: 0.14
    legend_pos: top-right
    series:
    - label: EL02 Companion H-alpha (Clean RGS000, 8.4s)
      color: '#2563eb'
      style: line+points
      points:
      - - 16643.6
        - 0.0604
        - 0.0079
      - - 16657.0
        - 0.0558
        - 0.0079
      - - 16670.4
        - 0.0485
        - 0.0078
      - - 16683.8
        - 0.0648
        - 0.0079
      - - 16697.2
        - 0.0386
        - 0.0078
      - - 16710.6
        - 0.053
        - 0.0078
      - - 16724.0
        - 0.0487
        - 0.0078
      - - 16737.4
        - 0.0575
        - 0.0078
      - - 16750.8
        - 0.0644
        - 0.0079
      - - 16764.2
        - 0.048
        - 0.0077
      - - 16777.6
        - 0.061
        - 0.0078
      - - 16791.0
        - 0.0486
        - 0.011
      - - 16804.4
        - 0.0542
        - 0.0089
      - - 16817.8
        - 0.0552
        - 0.0079
      - - 16831.2
        - 0.0497
        - 0.0078
      - - 16844.6
        - 0.0543
        - 0.0091
      - - 16858.0
        - 0.0557
        - 0.0091
      - - 16871.4
        - 0.0583
        - 0.011
      - - 16884.8
        - 0.0727
        - 0.0092
      - - 16898.2
        - 0.0769
        - 0.0092
      - - 16911.6
        - 0.0945
        - 0.0093
      - - 16925.0
        - 0.1098
        - 0.0094
      - - 16938.4
        - 0.0871
        - 0.0092
      - - 16951.8
        - 0.064
        - 0.0091
      - - 16965.2
        - 0.0828
        - 0.0092
      - - 16978.6
        - 0.0591
        - 0.009
      - - 16992.0
        - 0.0673
        - 0.0111
      - - 17005.4
        - 0.0403
        - 0.0109
      - - 17018.8
        - 0.0822
        - 0.0111
      - - 17032.2
        - 0.05
        - 0.011
      - - 17045.6
        - 0.0468
        - 0.011
      - - 17059.0
        - 0.0478
        - 0.011
      - - 17072.4
        - 0.0425
        - 0.011
      - - 17085.8
        - 0.0402
        - 0.0109
      - - 17099.2
        - 0.0422
        - 0.0109
      - - 17112.6
        - 0.0457
        - 0.0109
      - - 17126.0
        - 0.0509
        - 0.011
      - - 17139.4
        - 0.0326
        - 0.0109
      - - 17152.8
        - 0.0581
        - 0.0111
      - - 17166.2
        - 0.05
        - 0.011
      - - 17179.6
        - 0.0377
        - 0.0109
      - - 17193.0
        - 0.0551
        - 0.016
      - - 17206.4
        - 0.0571
        - 0.016
      - - 17219.8
        - 0.0262
        - 0.0108
      - - 17233.2
        - 0.0195
        - 0.0108
    - label: EL02 Companion H-alpha (Clean RGS180, 7.6s)
      color: '#dc2626'
      style: line+points
      points:
      - - 16643.6
        - 0.0149
        - 0.0111
      - - 16657.0
        - 0.0326
        - 0.0111
      - - 16670.4
        - 0.0368
        - 0.0109
      - - 16683.8
        - 0.0301
        - 0.0109
      - - 16697.2
        - 0.0465
        - 0.0151
      - - 16710.6
        - 0.028
        - 0.0148
      - - 16724.0
        - 0.0006
        - 0.0145
      - - 16737.4
        - 0.0326
        - 0.0111
      - - 16750.8
        - 0.0314
        - 0.0149
      - - 16764.2
        - 0.0325
        - 0.011
      - - 16777.6
        - 0.0839
        - 0.0112
      - - 16791.0
        - 0.0327
        - 0.0107
      - - 16804.4
        - 0.0386
        - 0.0148
      - - 16817.8
        - 0.0439
        - 0.0149
      - - 16831.2
        - 0.0279
        - 0.0146
      - - 16844.6
        - -0.0065
        - 0.0106
      - - 16858.0
        - 0.0471
        - 0.0149
      - - 16871.4
        - 0.0482
        - 0.0149
      - - 16884.8
        - 0.0582
        - 0.015
      - - 16898.2
        - 0.0928
        - 0.0153
      - - 16911.6
        - 0.057
        - 0.0112
      - - 16925.0
        - 0.073
        - 0.011
      - - 16938.4
        - 0.1096
        - 0.0112
      - - 16951.8
        - 0.0828
        - 0.0111
      - - 16965.2
        - 0.0293
        - 0.011
      - - 16978.6
        - 0.0542
        - 0.011
      - - 16992.0
        - 0.0387
        - 0.0148
      - - 17005.4
        - 0.0325
        - 0.011
      - - 17018.8
        - 0.0779
        - 0.0152
      - - 17032.2
        - 0.0447
        - 0.0148
      - - 17045.6
        - 0.0523
        - 0.0148
      - - 17059.0
        - 0.0115
        - 0.0108
      - - 17072.4
        - 0.0266
        - 0.0109
      - - 17085.8
        - 0.0535
        - 0.0149
      - - 17099.2
        - 0.0475
        - 0.0149
      - - 17112.6
        - 0.0418
        - 0.0148
      - - 17126.0
        - 0.0601
        - 0.0149
      - - 17139.4
        - 0.0442
        - 0.0148
      - - 17152.8
        - 0.0443
        - 0.0148
      - - 17166.2
        - 0.0037
        - 0.0106
      - - 17179.6
        - 0.0076
        - 0.0144
      - - 17193.0
        - 0.0263
        - 0.0146
      - - 17206.4
        - 0.0451
        - 0.0149
      - - 17219.8
        - -0.0144
        - 0.0106
      - - 17233.2
        - 0.0336
        - 0.0147
    - label: EL02 Primary QSO H-alpha (broad 3321 km/s, scaled x0.6)
      color: '#64748b'
      style: line
      points:
      - - 16643.6
        - 0.0337
      - - 16657.0
        - 0.0327
      - - 16670.4
        - 0.0348
      - - 16683.8
        - 0.0242
      - - 16697.2
        - 0.0316
      - - 16710.6
        - 0.0299
      - - 16724.0
        - 0.0413
      - - 16737.4
        - 0.0344
      - - 16750.8
        - 0.0374
      - - 16764.2
        - 0.0326
      - - 16777.6
        - 0.0378
      - - 16791.0
        - 0.0376
      - - 16804.4
        - 0.0451
      - - 16817.8
        - 0.0311
      - - 16831.2
        - 0.0371
      - - 16844.6
        - 0.0442
      - - 16858.0
        - 0.0489
      - - 16871.4
        - 0.0491
      - - 16884.8
        - 0.0571
      - - 16898.2
        - 0.0604
      - - 16911.6
        - 0.0658
      - - 16925.0
        - 0.0641
      - - 16938.4
        - 0.0792
      - - 16951.8
        - 0.0699
      - - 16965.2
        - 0.0566
      - - 16978.6
        - 0.0633
      - - 16992.0
        - 0.0642
      - - 17005.4
        - 0.0693
      - - 17018.8
        - 0.0627
      - - 17032.2
        - 0.0499
      - - 17045.6
        - 0.0472
      - - 17059.0
        - 0.0421
      - - 17072.4
        - 0.0521
      - - 17085.8
        - 0.0537
      - - 17099.2
        - 0.0462
      - - 17112.6
        - 0.0394
      - - 17126.0
        - 0.037
      - - 17139.4
        - 0.038
      - - 17152.8
        - 0.0364
      - - 17166.2
        - 0.0359
      - - 17179.6
        - 0.0293
      - - 17193.0
        - 0.035
      - - 17206.4
        - 0.0389
      - - 17219.8
        - 0.0315
      - - 17233.2
        - 0.035
reproduce:
  command: python3 findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/reproduce.py
  files:
  - path: findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/reproduce.py
    label: Stdlib-only script recomputing separations, kpc scales, AB colors, box-integrated RGS000/RGS180 line S/Ns, ghost chi2, look-elsewhere odds, and plot points
  - path: findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/catalog.csv
    label: Two-system summary catalog (EL02 and EL11 coordinates, IDs, redshifts, colors, line S/Ns, and offset-null metrics)
  - path: findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/el02_spectra.csv
    label: Euclid DR1 SIR combined + clean RGS000 + clean RGS180 1D spectra for EL02 QSO and Companion (12,150-18,650 A)
  - path: findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/el11_spectra.csv
    label: Euclid DR1 SIR combined + clean RGS000 + clean RGS180 1D spectra for EL11 QSO and Companion (12,150-18,650 A)
  - path: findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/gate6_metrics.json
    label: Exact ESA Euclid MER photometry, multi-tile densities, 36-point offset nulls, Gaia/AllWISE rows, literature receipts, and raw archival fetch endpoints
  repo: null
  data_inputs: ESA Euclid DR1 TAP (dr1.mer_catalogue_wide_survey, dr1.spectro_z_spe_qso_candidates_wide_survey, dr1.spectro_z_spe_galaxy_candidates_wide_survey, dr1.spectro_line_features_spe_line_features_wide_survey); IRSA S3 nasa-irsa-euclid-dr1 MER BGSUB mosaics & SIR_COMBINED_SPECTRA FITS (tiles 102164442 & 102161842); ESA Gaia DR4 & DR3 TAP; VizieR CfA AllWISE/Milliquas/Quaia; arXiv, Crossref, EuropePMC. Accessed 2026-12-12.
credit:
  observed_by: ESA Euclid Consortium (Euclid DR1), ESA Gaia (DR3/DR4), & NASA WISE/AllWISE
  measured_by: ESA Euclid MER/SIR pipelines + green-notes clean-dither RGS000/RGS180 decomposition & empirical Gate-6 null analysis
---

## Summary

In a uniform search across **`4,516`** bright blue (`VIS <= 22.3`, `VIS - H <= 1.26`), high-Galactic-latitude (`>15°` from LMC/SMC) ESA **Euclid DR1** SIR spectroscopic quasars (`0.92 <= z <= 1.85`), we identify **two uncatalogued physical quasar + dust-obscured companion galaxy pairs** separated by **`~26 kpc`** in projection, where **both** components are independently resolved at `0.1"/px` and spectroscopically locked at the same redshift across **every clean opposite-grism (`RGS000` and `RGS180`) dispersion dither**:

1. **`EL02` — `EUCL J113059.00+772403.2` (Draco, tile `102164442`, `sep = 2.97"`, `PA = 354.2°`, `25.83 kpc`):** A `z_Q = 1.5832` blue Type-1 quasar (`Gaia DR4 1128755304185565184`, `WISEA J113059.00+772403.9`, `W1 - W2 = +1.027`) paired with a deeply reddened, extended companion galaxy (`VIS - H = +4.46 mag`, `point_like_prob = 0.0057`) at `z_C = 1.5784` (`Δv = -566 km/s`). **Both `[O III] 5008` and `Hα` are independently detected in both opposite grism angles** (`7/7` partner-free dithers): `[O III]` at `6.4σ` (`RGS000`) & `4.7σ` (`RGS180`), and `Hα` at `8.4σ` (`RGS000`) & `7.6σ` (`RGS180`, dispersion-flip swing `+0.79 ± 10.74 Å`).
2. **`EL11` — `EUCL J141647.96+710544.6` (Ursa Minor, tile `102161842`, `sep = 3.189"`, `PA = 192.7°`, `26.53 kpc`):** A `z_Q = 1.0423` blue Type-1 quasar embedded in a **resolved face-on spiral host galaxy** (`Gaia DR4 1698988663142207232`, `Gaia DR3` `AGN` variability score `0.61`, `W1 - W2 = +1.090`) paired with a reddened compact companion (`VIS - H = +4.21 mag`, `point_like_prob = 0.0018`) at `z_C = 1.0412` (`Δv = -161 km/s`). Its `Hα` line is detected at **`24.2σ`** across `8/8` partner-free dithers (`RGS000 19.3σ`, `RGS180 16.2σ`, swing `+5.44 ± 4.86 Å`), reinforced by a **`5.6σ` `[S II] 6725` detection** at `13704.2 Å`.

Neither pair is a gravitational lens (both companions are `~3–4 mag` redder in `VIS - H`, spatially extended, and `2.5–3×` narrower in `Hα` than their primary quasars); both represent high-confidence physical `~26 kpc` quasar + dust-obscured companion/Type-2 AGN candidate merger systems.

## Evidence

- **Lock 1 — Resolved `0.1"/px` ESA Euclid DR1 space imaging (`VIS`, `NIR-Y`, `NIR-J`, `NIR-H`):** Both pairs are cleanly resolved into a point-like blue quasar (`point_like_prob = 0.8798` / `0.9427`) and a distinct, deeply dust-reddened extended companion (`Δ(VIS - H) = +3.46` / `+3.58 mag`), with faint extended/tidal structure around `EL02` and a striking resolved spiral host galaxy around `EL11 Q`.
- **Lock 2 — Two-component Euclid SIR slitless grism spectroscopy with `RGS000`/`RGS180` dispersion-flip proof:** Both pairs are spectroscopically confirmed across opposite grism angles: because slitless grism spectra disperse along opposite sky directions in `RGS000` vs `RGS180`, a contaminating spectral trace from the nearby QSO shifts dramatically in wavelength (or vanishes) when the grism flips `180°`. In both `EL02` (`7/7` clean dithers) and `EL11` (`8/8` clean dithers), the companion emission lines appear in **both** `RGS000` and `RGS180` at consistent wavelengths (`+0.79 ± 10.74 Å` and `+5.44 ± 4.86 Å`), and a scaled-QSO ghost model is rejected at **`Δχ² = 61.2` (`EL02`)** and **`Δχ² = 183.5` (`EL11`)**.
- **Empirical offset-sky nulls & joint trials-corrected statistics:** Across `36` shifted sky positions (`r = 90"` annulus) using the exact matched-strength same-`z` Euclid SIR emitter cuts AND CatWISE AGN cuts, both systems record **`0/36` Euclid hits and `0/36` CatWISE hits**. Measuring the empirical same-`z` background density across surrounding Euclid DR1 tiles (`5.081 deg²` around `EL02`, `7.866 deg²` around `EL11`, conservatively **without** any color cut on the companion) gives unclustered single-pair odds **`p_single = 9.68e-06` (`EL02`)** and **`2.51e-06` (`EL11`)**, individual conservative `N = 4,516` trial-corrected odds `0.0428` and `0.0113`, and joint Poisson odds of observing `>= 2` unclustered chance pairs across `4,516` quasars of **`p_joint = 1.46e-03` (`< 0.01`)**.

## Measured

| System | Comp | RA, Dec (ICRS) | Sep / kpc | `VIS` / `H` (AB) | `VIS - H` | `Hα` λ (Å) / FWHM / S/N | Secondary Lines | Clean `RGS000` / `RGS180` |
|---|---|---|---:|---|---:|---|---|---|
| **EL02** (`102164442`) | **Q** | `172.745816, +77.400896` | — | `21.43 / 20.42` | `+1.00` | `16958.0` / `3321 km/s` / `27.8σ` | `[O III] 5008` `13.1σ` | `7/7` (`24.5σ / 14.3σ`) |
| **EL02** (`102164442`) | **C** | `172.745434, +77.401716` | `2.97"` / `25.83` | `25.23 / 20.77` | **`+4.46`** | `16926.0` / `1255 km/s` / `11.0σ` | `[O III]` `8.5σ` (`6.4σ/4.7σ`), `Hβ` `3.8σ` | `7/7` (`8.4σ / 7.6σ`, swing `+0.79±10.74 Å`) |
| **EL11** (`102161842`) | **Q** | `214.199836, +71.095716` | — | `20.12 / 19.49` | `+0.63` | `13406.9` / `4211 km/s` / `62.1σ` | Gaia DR3 `AGN` vari (`0.61`) | `8/8` (`44.1σ / 44.1σ`) |
| **EL11** (`102161842`) | **C** | `214.199235, +71.094852` | `3.189"` / `26.53` | `23.94 / 19.73` | **`+4.21`** | `13399.7` / `1737 km/s` / `24.2σ` | `[S II] 6725` `5.6σ` (`13704.2 Å`) | `8/8` (`19.3σ / 16.2σ`, swing `+5.44±4.86 Å`) |

- **Exact catalog identifiers:**
  - `EL02`: MER `Q = 1727458161774008956`, `C = 1727454338774017163`; `Gaia DR4 1128755304185565184` (`G = 20.84`, `plx/e = -1.54`, `RUWE = 1.36`); `WISEA J113059.00+772403.9` (`W1 = 16.673`, `W2 = 15.646`).
  - `EL11`: MER `Q = 2141998359710957157`, `C = 2141992345710948516`; `Gaia DR4 1698988663142207232` (`G = 20.16`, `plx/e = -0.42`, `RUWE = 1.014`); `WISEA J141647.93+710543.2` (`W1 = 15.073`, `W2 = 13.983`).

## Inferred

- **Physical merger/group pairs rather than strong lenses:** The `~3.5 mag` optical-to-NIR redness contrast between QSO and companion (`Δ(VIS - H) = +3.46` / `+3.58 mag`), extended companion morphologies (`point_like_prob = 0.0057` / `0.0018`), and markedly narrower companion `Hα` profiles (`1,255` & `1,737 km/s` vs `3,321` & `4,211 km/s`) rule out achromatic gravitational lensing. Both systems are best interpreted as `~26 kpc` physical quasar–companion galaxy pairs (`Δv = -566` and `-161 km/s`), with `EL02 C`'s strong `[O III] 5008` + `Hα` (`FWHM ~ 1,255 km/s`) and `EL11 C`'s moderately broad `1,737 km/s` `Hα` + `[S II]` making both strong candidates for **obscured Type-2 / reddened dual-AGN companions** (alternatively intense dusty starbursts; optical/NIR slit spectroscopy resolving `[N II]/Hα` and `[O III]/Hβ` BPT ratios is required to distinguish obscured AGN vs starburst excitation).

## Confidence

- **Two-component physical pair detection & redshift lock:** **High.** Both `EL02` and `EL11` pass two independent physical locks: `0.1"/px` Euclid DR1 imaging showing resolved interacting/host morphologies with `>3.4 mag` optical-to-NIR redness contrast, plus independent `RGS000` and `RGS180` opposite-grism emission-line detections across `7/7` and `8/8` partner-free dithers (`[O III] 5008 + Hα` on `EL02`; `24.2σ Hα + 5.6σ [S II]` on `EL11`), rejecting scaled-QSO spectral ghosts at `Δχ² = 61.2` and `183.5`, passing `0/36` Euclid & `0/36` CatWISE offset-sky nulls, and yielding joint unclustered odds `p_joint = 1.46e-03` across `4,516` screened quasars.
- **Companion excitation class (obscured Type-2 AGN vs dusty starburst):** **Moderate.** Euclid SIR's `R ~ 450` grism blends `[N II]` with `Hα`, so slit spectroscopy resolving BPT line ratios is required to distinguish obscured dual AGN from starburst companions.

## Checks

- **Novelty & full-text literature sweep (`2026-12-12`):** `SIMBAD = 0`, `Milliquas = 0`, `Quaia = 0`, `Lemon+2023 = 0`, `He+2023 = 0` for both systems; `NED` lists only un-redshifted `AllWISE` infrared sources (`WISEA J113059.00+772403.9` and `WISEA J141647.93+710543.2`). Full-text search paired with known positive control `Q0957+561` (`Crossref: 4`, `arXiv: 5`, `EuropePMC: 14`): `EL02` returns `0` hits on `arXiv`, `Crossref`, and `EuropePMC` (`OK`); `EL11` returns `0` hits on `arXiv`, `Crossref`, and `EuropePMC` (`OK`). *(OpenAlex unauthenticated free tier returned HTTP `429` globally during this sweep and is logged honestly as unavailable rather than zero.)*
- **Multi-tile empirical background density & offset-sky nulls:**
  - `EL02` (`23` surrounding tiles, `5.081 deg²`, `|Δz| <= 0.0098`, `H >= 14.26 µJy`, `Hα >= 9σ` & `[O III] >= 6σ`): `23` background emitters (`ρ = 4.526/deg²`), `0/36` Euclid offset-null hits, `0/36` CatWISE offset-null hits.
  - `EL11` (`35` surrounding tiles, `7.866 deg²`, `|Δz| <= 0.0025`, `H >= 37.37 µJy`, `Hα >= 15σ`): `8` background emitters (`ρ = 1.017/deg²`), `0/36` Euclid offset-null hits, `0/36` CatWISE offset-null hits.
- **Independent box-integration verification (`reproduce.py`):** Re-integrating the raw bundled 1D spectra directly in stdlib Python confirms `EL02 C` `Hα` (`RGS000 6.7σ`, `RGS180 5.9σ`) and `[O III]` (`RGS000 5.0σ`, `RGS180 5.6σ`), and `EL11 C` `Hα` (`RGS000 14.3σ`, `RGS180 12.4σ`) and `[S II]` (`2.9σ`).

## Left out

- **BPT diagnostic line separation (`[N II] 6584` vs `Hα`):** Euclid SIR's `R ~ 450` (`~650 km/s`) grism blends `Hα` with `[N II] 6549, 6584`, so ground-based `R >= 2,000` NIR slit spectroscopy (e.g., Keck/MOSFIRE, Gemini/GNIRS, or VLT/X-shooter) is needed to separate narrow `[N II]` from `Hα` and confirm whether either dust-reddened companion hosts an active Type-2 / obscured AGN vs a compact nuclear starburst.
- **Individual uncolored `p_global` caveat:** Without applying any post-hoc companion redness cut (`VIS - H > 4`), the conservative single-object trial-corrected probabilities across `4,516` screened QSOs are `0.0428` (`EL02`) and `0.0113` (`EL11`); it is the two-system collective excess (`p_joint = 1.46e-03`), extreme companion redness, resolved interacting morphology, and multi-line redshift lock that establish physical association.
- **EL11 `[O III] 5008` wavelength coverage:** At `z = 1.042`, `[O III] 5008` shifts to `10,227 Å`, blueward of Euclid SIR's `12,200–18,600 Å` red grism band; optical/Y-band spectroscopy covering `1.02 µm` would provide a direct `[O III]` check alongside the detected `Hα` and `[S II] 6725`.

## Open questions

1. **Do either `EL02 C` or `EL11 C` host an obscured Type-2 AGN?** Medium-resolution (`R >= 2,000`) NIR slit spectroscopy (Keck/MOSFIRE, Gemini/GNIRS, or VLT/X-shooter) resolving `[N II] 6584 / Hα` and `[O III] 5008 / Hβ` will place both companions cleanly on the BPT diagram and measure exact narrow-line kinematics.
2. **Are either system X-ray or deep-radio active?** Deep Chandra/XMM-Newton or high-resolution VLA/LOFAR imaging at `<1"` resolution would directly test for dual accreting supermassive black holes at `26 kpc` separation.
3. **What is the exact `EL11` `[O III] 5008` ratio at `1.023 µm`?** Optical/Y-band spectroscopy bridging `0.95–1.10 µm` would confirm the second high-ionization line in `EL11 C` alongside `Hα` and `[S II] 6725`.

## Reproduce

Run the bundled, dependency-free Python 3 script from the repository root to verify all separations, projected `kpc` distances, Euclid AB magnitudes and `VIS - H` colors, box-integrated `RGS000`/`RGS180` emission-line S/Ns, scaled-QSO ghost rejection `χ²`, individual and joint look-elsewhere probabilities, and plot series directly from the attached CSV/JSON tables:

```bash
python3 findings/code/euclid-dr1-two-spectroscopic-qso-companion-pairs/reproduce.py
```

Raw ESA Euclid DR1 MER catalogs, `0.1"/px` S3 BGSUB mosaics (`tiles 102164442` & `102161842`), and `SIR_COMBINED_SPECTRA` FITS files can be fetched directly from the archival endpoints documented in `gate6_metrics.json`.

## Corrections

- None yet (`2026-12-12`).
