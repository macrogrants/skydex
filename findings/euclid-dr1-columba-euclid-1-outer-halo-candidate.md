---
id: euclid-dr1-columba-euclid-1-outer-halo-candidate
name: "Columba-Euclid-1 (Euclid J054202.9-412637): Candidate Compact Overdensity & Outer-Halo UFD in Euclid DR1"
short_description: "Compact overdensity of unresolved Euclid DR1 sources (TS=67.3, 4/4 DES matches): outer-halo UFD candidate"
subtitle: "Euclid DR1 VIS/Y/J/H + DES DR2 / DECam (10,472 eligible / 10,990 tiles) · Object A · E1 · [OBJ] · UFD Hypothesis S · E1 · [OBJ]"
claim: "Reports Columba-Euclid-1 (Euclid J054202.9-412637; ICRS RA = 85.512078 deg, Dec = -41.443763 deg, Tile 102028223), a candidate compact overdensity of predominantly unresolved Euclid VIS sources (circular Plummer MLE TS = 67.28, r_h = 7.97 arcsec, N_eff = 17.70/62; exact-normalization elliptical TS = 70.98, e = 0.513, PA = 79.6 deg N->E; 0/200 multi-start same-tile controls max TS = 18.84) with independent DES DR2 detections for all 4 brightest photometric sources (0.037-0.217 arcsec). No unequivocal prior identification of this grouping was found across 100% of macrogrants/skydex (through 2026-12-20 08:00:25 UTC), arXiv, Zenodo, Pace LVDB, VizieR, Gaia DR4, and NED (nearest WISEA J054203.84-412642.3 at 11.67 arcsec matches red background galaxy ID 34), while SIMBAD remains PENDING_SERVICE_OUTAGE. Empirical 1,000-aperture blank-sky NISP noise calibration (3.77-3.94x correlated noise factor) leaves distance open across regimes (2-band fiducial DM = 22.25 [257-302 kpc], 4-band flux-space DM = 24.05 [646 kpc], LOO without ID 10 DM = 25.10 [1.047 Mpc], nearby DM = 17.65 under H censoring) pending deep MSTO imaging (I_0 ~ 25.8-28.5, resolving central 0.52 arcsec blend ID 6/P01) and spectroscopy. Independent GPT-6.3 Astra (max) R1-R3 audits verified 43/43 authentic FITS files, 77/77 byte-exact cold replay, 270/270 flux/error pairs, 10,472 eligible / 10,990 audited Euclid DR1 tiles (reconciling 136 matched peaks to 69 canonical systems including Fornax 7 Z = 8.30, Eridanus V Z = 12.68, Eridanus VI Z = 7.21), and confirmed all three calibrated E1 grades (A · E1 · [OBJ], S · E1 · [OBJ], A · E1 · [INFRA])."
claim_type: discovery
status: candidate
kind: dwarf-galaxy
hunt: nearby-ultrafaint-resolved-galaxies
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/columba-euclid-1-outer-halo-candidate"
coords:
  ra_deg: 85.512078
  dec_deg: -41.443763
identifiers:
  - "Columba-Euclid-1"
  - "Euclid J054202.9-412637"
  - "Euclid DR1 Tile 102028223"
  - "DES J054202.63-412635.0"
  - "DES J054202.82-412639.3"
images:
  figure: findings/assets/euclid-dr1-columba-euclid-1-outer-halo-candidate/fig1_columba_imaging_residual.webp
  crosshair: false
  scale_label: "Euclid DR1 VIS/H + simultaneous PSF residual + CTIO DECam griz with true DES centroids + 12 arcsec core blend zoom (P01) vs Fornax 7, Eridanus V, and Eridanus VI"
  cutout_label: "Multi-Facility Imaging & PSF Residual, Empirical-Noise 4-Band CMD & Distance Sensitivity, Gaia8 PSF & Multi-Start Controls, and Audited Euclid DR1 Tile Census"
  cutouts:
    - src: findings/assets/euclid-dr1-columba-euclid-1-outer-halo-candidate/fig1_columba_imaging_residual.webp
      label: "Euclid VIS 28 arcsec field (MER IDs + uncatalogued P01), VIS+H color, simultaneous PSF-subtracted residual, CTIO DECam griz with true DES centroids, reference systems, and 12 arcsec core zoom"
    - src: findings/assets/euclid-dr1-columba-euclid-1-outer-halo-candidate/fig2_fourband_cmd_distance.webp
      label: "Empirical blank-aperture Euclid CMD (12 H detections + 6 individual 2-sigma limits), optical DES DR2 + forced Legacy griz CMD (18/18 inside frame), unnormalized 4-band vs 2-band Delta ln L, and distance-conditional r_h vs M_V with Eridanus VI at 37 pc"
    - src: findings/assets/euclid-dr1-columba-euclid-1-outer-halo-candidate/fig3_psf_controls_injections.webp
      label: "VIS elliptical FWHM CDF (full range to 1.00), Gaia8-PSF outer ring excess A (67/67 extended galaxies vs 408 attenuated PSF injections), radial counts with extended background errors, and 200 multi-start controls + 100 local catalog injections"
    - src: findings/assets/euclid-dr1-columba-euclid-1-outer-halo-candidate/fig4_dr1_census_vpos.webp
      label: "Audited Euclid DR1 tile centers (10,375 cached + 615 extra DEEP; 136 matched peaks -> 69 canonical systems) and distance-conditional galactocentric radius vs Pawlowski+2021 VPOS plane angle"
summary_rows:
  - label: structure & controls
    value: "TS = 67.28 (r_h = 7.97 arcsec, 0/200 ctrl)"
    dim: "N_eff = 17.7/62; strict dmu<-2.75 TS = 58.05; 4/4 brightest in DES DR2 (0.037-0.217 arcsec); max ctrl 18.84"
  - label: distance sensitivity
    value: "Open: 282 kpc (2b) / 646 kpc (4b) / 1.05 Mpc"
    dim: "Empirical NISP noise 3.77-3.94x; 2-band DM 22.25 [257-302 kpc], 4-band flux DM 24.05 [646 kpc], LOO no-ID10 25.10"
  - label: euclid dr1 census
    value: "10,472 eligible / 10,990 audited tiles"
    dim: "9,982 cached + 490 extra DEEP (>=200 rows, 0 extra peaks); 136 peaks -> 69 canonical systems incl. Fornax 7 Z=8.30"
  - label: calibrated grades & doi
    value: "Object A · E1 | UFD S · E1 | Sweep A · E1"
    dim: "Confirmed by GPT-6.3 Astra (max) R1-R3 (43/43 FITS, 77/77 byte-exact); Zenodo 10.5281/zenodo.25443515"
---
## Summary

We report **`Columba-Euclid-1`** (`Euclid J054202.9-412637`, ICRS `RA = 85.512078 deg`, `Dec = -41.443763 deg`, `l = 247.1809 deg`, `b = -30.0481 deg`, Euclid DR1 WIDE Tile `102028223`), a **candidate compact overdensity of predominantly unresolved Euclid VIS sources** relevant to both `/hunt: nearby-ultrafaint-resolved-galaxies` and `/hunt: milky-way-satellites`.

- **Structural Concentration & Multi-Facility Components (`A · E1 · [OBJ]`):** Unbinned circular Plummer MLE (`R <= 120"`, `N = 62`) yields **`TS = 67.28`** (`sqrt(TS) = 8.20` local), `r_h = 7.97"`, and `N_eff = 17.70` (`strict mumax_minus_mag < -2.75`: `TS = 58.05`, `r_h = 8.23"`; exact polar-integrated elliptical Plummer: `TS = 70.98`, `e = 0.513`, astronomical `PA = 79.58 deg` `N -> E`, `Delta TS = +3.70` does not establish tidal elongation). Across `200` multi-start same-tile controls (`1,273` `cos dec` / `1,275` spherical overlapping pairs), **`0/200`** reach `TS_obs` (`max = 18.84`, illustrative independent 95% UL `1.49%`). All **`4/4`** brightest sources in the `18`-source photometric sample are independently detected in **DES DR2** (`II/371/des_dr2`) within `0.037"-0.217"` (`ID 10, 4, 24, 22`).
- **Gaia-Matched PSF, Blends (`P01`), & Red Background Neighbors:** Using `8` isolated Gaia-matched point references (excluding target `ID 10`; leave-out-`G1` changes median VIS FWHM only from `0.2034"` to `0.2073"` and max `0.7"` aperture correction by `0.0017 mag`), `Core17` (`R <= 10"`) gives `FWHM = 0.1986"`, outer-ring residual `A = -0.0296` vs `67` extended field galaxies (`FWHM = 0.4241"`, `A = +0.5903`, descriptive KS `D = 0.970`, `p = 1.34e-15`; unfiltered bright core `25` vs `134` field: `p = 1.81e-6`), and tracks `408` magnitude-matched attenuated PSF injections (`med = 0.2128"`). Simultaneous PSF fitting over all `34` MER sources within `12"` plus uncatalogued bright VIS peak **`P01`** (`+0.171", -2.515"`, `0.517"` from confused `ID 6`, `S = 39.81`, `I/Y/J/H = 25.09/25.16/25.61/25.17`) reveals strong DECam ground blending (`ID 6 / P01` correlation `-0.78` to `-0.60` in `griz` vs `-0.018` in VIS) and five red resolved background galaxy candidates (`ID 3, 11, 23, 27, 34` with ESA `dr1.phz_photo_z_wide` `z_phot = 1.71, 0.93, 0.64, 0.65, 0.93`; `ID 34` matches `WISEA J054203.84-412642.3` at `11.67"`).
- **Diffuse Light Withdrawn:** Replacing overlapping controls with a disjoint `step = 21"` grid (`2.5 sigma` threshold, `54-60` controls) gives `z = +1.303` (`6/59` controls at `dil = 8`) and `z = -0.162` (`26/60`) under `0.8"` circular MER+`P01` masks, with smooth-profile recovery `49.4-65.8%`. No independent diffuse VIS detection is claimed, nor is a faint host galaxy excluded.

## Distance Open Pending Deep MSTO & Spectroscopy (`S · E1 · [OBJ]` Conditional UFD Hypothesis)

Calibrating aperture noise on `1,000` blank-sky apertures reveals **`3.77-3.94x`** correlated pixel noise in resampled Euclid NISP (`Y/J/H`; `1.48x` in VIS), leaving `12/18` core sources at `>= 2 sigma` in `H` and `9/18` across all 4 Euclid bands (with zero pixels masked in `ID 16 Y` and `ID 27 J`). Consequently, inferred distance depends strongly on noise and detection assumptions:

| Model Family (`PARSEC v1.2S 12.5 Gyr`, `[M/H] = -1.80`) | Best `DM` | Distance | `r_h` (pc) | Aperture-Norm `M_V` (`R<=10.5"`) | `Sum M_init` (`f_ap=1` / illust. `0.6345`) | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Nearby H-censored 2-band sensitivity (`OAT #3`) | `17.65-18.75` | `34-56 kpc` | `2.17` (`56 kpc`) | `+2.33 [+1.63,+2.94]` | `33.3 / 52.6 Msun` | Logistic non-detection for `H < 2 sigma` |
| 2-band `(I, I-H)` fiducial (`[22.05-22.40]`) | **`22.25`** | **`282 [257-302] kpc`** | **`10.89`** | **`-1.17 [-1.85,-0.72]`** | **`564.1 / 896.6 Msun`** | Conditional outer-halo UFD hypothesis (`S · E1`; VPOS plane angle `13.41 deg`, `23.2%` belt) |
| 4-band flux-space `I/Y/J/H` (`+ DES4` / `+ forced griz`) | **`24.05`** | **`646 kpc`** | **`24.95`** | **`-3.53 [-3.88,-3.16]`** | **`4,035 / 6,356 Msun`** | Across `[M/H] = -2.19..-1.00`: `DM = 24.30..23.40`; `1-4 Mpc` penalty `Delta ln L = 1.72` (`0.30` at `1.3"`) |
| 4-band flux-space LOO omitting brightest star `ID 10` | `25.10` | `1.047 Mpc` | `40.4` | - | - | `17/18` individual omissions stay at `24.05` |

- **Positive-Control 4-Band Transfers:** Applying the 4-band flux likelihood at `10.5"` (`12"`) to `Fornax 7` (`20.86`), `Eridanus V` (`21.10`), and `Eridanus VI` (`21.63`) recovers `20.60 / 20.60 / 21.60` (`20.60 / 20.70 / 21.75`, RMS `0.284 mag`).
- **Decisive Follow-Up Predictions:** Fiducial phase-1 MSTO (`M_I = 3.540`, `+0.34 mag` at bluest turnoff) falls at **`I_0 = 22.29` (`56 kpc`), `25.79` (`282 kpc`), `27.59` (`646 kpc`), and `28.54-31.55` (`1-4 Mpc`)**. High-resolution deep imaging (`HST/JWST`, resolving `0.52"` blend `ID 6/P01`) plus spectroscopy of `ID 10, 4, 22, 24` and red neighbors `ID 3, 11` will determine the distance and separate a dark-matter-dominated UFD, remote globular cluster, or unmodeled extragalactic H II/group rival.

## Audited Euclid DR1 Survey Census (`A · E1 · [INFRA]`) & Precedence

- **Audited Tile Inventory (`10,472` Eligible / `10,990` Unique Indices):** Cached archive (`10,375` tiles: `9,547` WIDE + `828` DEEP; `93,436,933` rows; `9,982` eligible `>= 200` rows, `393` skipped `< 200` rows incl. `210` empty; `355` centers in geographic veto strips) plus `615` extra ESA `dr1.mosaic_product` DEEP tiles (`1,193,763` rows; `490` eligible, `125` skipped incl. `103` empty; `194` veto centers; `0` additional peaks in external `step17b` run). Effective `VMPZ` sky area and real-survey empirical `p_global` remain uncalibrated pending end-to-end sky mocks (ideal uniform `p_local = 8.84e-17`, `p_global ~ 1.13e-8` over `1.27e8` equivalent disks).
- **Peak Reconciliation & Four Isolated Survivors:** `232` sweep peaks yield `136` catalog matches (`< 180"`), reconciling to `87` raw names and **`69` unified canonical systems** (including reference recoveries **`Fornax 7 Z = 8.30`** at `2.9"`, **`Eridanus V Z = 12.68`** at `3.5"`, and **`Eridanus VI Z = 7.21`** at `0.6"`; orientative shifted-catalog rate `2.25/136 = 1.65%` across `+-0.25 deg / +-0.18 deg` shifts). All four post-cut isolated survivors are homogeneously tabulated (`102038001` `r_h=41.7"` near `PGC 16904`, `102028223` `Columba` `r_h=7.97"`, `102028200` `r_h=21.4"` near `PGC 15757 z=0.033360` & `WISEA J043955.90-411449.9 z=0.034507`, `102009182` `r_h=50.0"` bound near `PGC 3095684`).
- **Precedence & Transparent R3 Errata:** Zero unequivocal prior system identifications across `100%` of `macrogrants/skydex` through `2026-12-20 08:00:25 UTC`, `48` full arXiv tarballs, `468` Zenodo records/ZIPs, `Pace LVDB`, `VizieR`, `Gaia DR4`, and `NED` (`WISEA J054203.84-412642.3` at `11.67"` matches `ID 34`); live **SIMBAD** CDS/CfA queries remained `PENDING_SERVICE_OUTAGE`. In sealed `bundle_p2_v3/outputs/summary_results.json` (`L17`), `cached_tiles_lt_200_rows` erroneously printed `10375` because the portable coordinate CSV omits `n_stars`; exact `REPORT.md` & Astra R3 direct NPZ recounts confirm **`393` skipped (`210` empty) and `9,982` eligible cached tiles** (`10,472` eligible total), documented transparently alongside the three complete referee reports (`R1-R3`).

## Reproducibility & Archive Links
- **GitHub Release (`v1.0.0`, full 75-file offline bundle + 43 FITS + Astra R1-R3 audits):** [https://github.com/Belzedar94/columba-euclid-1-outer-halo-candidate/releases/tag/v1.0.0](https://github.com/Belzedar94/columba-euclid-1-outer-halo-candidate/releases/tag/v1.0.0)
- **Permanent Zenodo Archive (DOI):** [10.5281/zenodo.25443515](https://doi.org/10.5281/zenodo.25443515)
