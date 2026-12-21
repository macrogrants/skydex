---
id: lsdr10-ps1-five-southern-lsb-udgs
name: LS10-LSB J114728.1-284742 + 4 Dual-Facility Southern Group LSB Dwarfs & UDGs
batch_count: 5
short_description: Five uncatalogued Southern group LSB dwarfs and UDGs confirmed across DECam LS-DR10 (griz) and Pan-STARRS1 (gri)
claim: Five-hypothesis continuous 2D image modelling across untouched non-DR9, non-DES Legacy Surveys DR10 Southern footprints (144 blind tiles plus 14.8 deg^2 group-outskirt and isolated-field harvest; 8/8 real UDG controls, 0/16 real impostors, 0/16 blinded synthetic impostors) discovers five previously uncatalogued low-surface-brightness dwarfs and ultra-diffuse galaxies (Re = 7.34-14.03 arcsec, mu_0,g,0 = 24.04-25.22) confirmed independently in DECam g,r,i,z and Pan-STARRS1 g,r,i (4.8-24.9 sigma), passing bidirectional g<->r and 4/4 90-deg quadrant transfers, 5/5 perturbation invariance, and 0.0 bit-exact leakage checks, with 0 survivors in isolated Southern fields and 2 blind recoveries of Park+2019 NGC 3585 dwarfs excluded.
claim_type: new discovery
status: candidate
kind: ultra-diffuse-and-lsb-dwarf-candidates
topic: extragalactic
moving: false
hunt: lsb-dwarf-galaxies
uat:
- Low surface brightness galaxies
- Dwarf galaxies
- Dwarf spheroidal galaxies
- Galaxy photometry
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-18'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/lsdr10-ps1-five-southern-lsb-udgs/figure.webp
  figure_caption: 'Top: native 0.262 arcsec/px Blanco DECam LS-DR10 RGB cutouts (53 arcsec FOV) with dashed green 1 r_eff Sersic ellipses for all five uncatalogued Southern group LSB dwarfs and UDGs. Middle: flat 2D g-band H_LSB_UDG residuals (RMS 0.86-1.19 sigma inside 2 r_eff, 4/4 quadrant wins) with independent Pan-STARRS1 g/r/i forced-transfer SNR badges. Bottom: bidirectional band vs 90-deg spatial quadrant transfer separation across controls and blinded stamps (A), central surface brightness vs effective radius with non-Sersic King recovery (B), and dual-telescope Pan-STARRS1 + 4th-band DECam i confirmation SNRs (C).'
coords:
  ra_deg: 176.867
  dec_deg: -28.79495
identifiers:
- LS10-LSB J114728.1-284742
- LS10-LSB J114856.8-285413
- LS10-LSB J114802.4-285725
- LS10-LSB J131657.8-275044
- LS10-LSB J131114.7-194445
summary_rows:
- label: novel systems
  value: 5 uncatalogued Southern group LSB dwarfs/UDGs (4 UV-quiet quenched + 1 blind-pixel blue UDG)
- label: dual facility
  value: '7-band lock: Blanco DECam LS-DR10 griz (i = 15.1-76.7s) + Pan-STARRS1 gri (4.8-24.9s)'
- label: transfer and pert
  value: Bidirectional g<->r dchi2 64-3733, 4/4 90-deg quadrant wins, 5/5 perturbation-invariant
- label: blind benchmarks
  value: 8/8 real UDGs & 0/16 real impostors; blinded King challenge 7/10 (mu0<=26), 0/16 FP
- label: leakage check
  value: 0.0 bit-exact max parameter/prediction delta under +/-1e9 hidden-quadrant sentinels
reproduce:
  command: python3 findings/code/lsdr10-ps1-five-southern-lsb-udgs/reproduce.py
  files:
  - path: findings/code/lsdr10-ps1-five-southern-lsb-udgs/reproduce.py
    label: Pure-stdlib offline verification checking all Competing-Model gates, dual-telescope SNRs, perturbation stability, 0.0 leakage, physical predictions, and frozen blind-challenge SHA-256.
  - path: findings/code/lsdr10-ps1-five-southern-lsb-udgs/catalog.csv
    label: Complete 7-object catalog (5 novel dual-facility Southern LSB dwarfs/UDGs plus 2 unsolicited Park+2019 blind recoveries) with photometry, competing-model metrics, and KCWI/Rubin predictions.
  - path: findings/code/lsdr10-ps1-five-southern-lsb-udgs/benchmarks.json
    label: Search funnel, 24-object real-sky control benchmark, 32-stamp blinded independent-generator synthetic challenge results, archive calibration, and 4 visual vetoes.
  - path: findings/code/lsdr10-ps1-five-southern-lsb-udgs/blind_predictions_frozen.json
    label: Pre-unblinding frozen predictions for the 32-stamp independent-generator non-Sersic challenge (SHA-256 verified).
  data_inputs: Blanco DECam LS-DR10 g,r,i,z + invvar FITS cutouts, Pan-STARRS1 DR2 g,r,i stack cutouts, NOIRLab DataLab ls_dr10.tractor, SIMBAD, NED, and VizieR CfA catalogs.
credit:
  observed_by: DESI Legacy Imaging Surveys DR10 (Blanco DECam), Pan-STARRS1 DR2 (PS1 1.8m), GALEX AIS, AllWISE, ESA Gaia DR3; DESI Legacy Surveys Collaboration, Pan-STARRS1 Science Consortium
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI Legacy Surveys DR10 (g
  release: DESI Legacy Surveys DR10 (g,r,i,z + invvar), Pan-STARRS1 DR2 stacks (g,r,i), SIMBAD, NED, VizieR (29 catalogs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-18'
  sources: SIMBAD CfA TAP (+ linked bibcodes), NED cone + Ref_id search (Dragonfly 44 positive control hit at 0.18 arcsec, 45 refs), 29 VizieR catalogs (SMUDGes V/III, Tanoglidis+21 DES, Greco+18 HSC, MATLAS Poulain+21, ELVES Carlsten+22, Paudel+23, Park+19 KSP, Muller+15/17/18, Bilek+16, HyperLEDA, SGA-2020, GLADE+, HECATE, ESO, 6dFGS, SAGA DR3, FDS, WALLABY, HIPASS, GALEX, AllWISE, Gaia DR3), OpenAlex, and all 5 prior Skydex lsb-dwarf-galaxies submissions
  result: 0 overlap with all prior Skydex LSB footprints (0% LS-DR9, 0% DES Y3, 0% HSC/Euclid/Roman). All five discoveries have 0 galaxy/dwarf matches in SIMBAD, NED, and all 29 VizieR catalogs (nearest NED objects on the four quiescent systems are 8.6-11.4 arcsec offset 0-ref WISEA/GALEX background sources; J131114.7-194445 has only a 0-ref WISEA/GALEX UV detection at 1.9 arcsec). Two unsolicited blind recoveries of Park+2019 NGC 3585 dwarfs (KSP-DW 060 and WISEA J111524-264515) were excluded and moved to blind controls.
---

## Evidence

Deep Southern DECam Legacy Surveys DR10 sky (`Dec = -36` to `-19 deg`, `RA = 167-206 deg`) had `0%` LS-DR9 (SMUDGes V) and `0%` DES Y3 (Tanoglidis+2021) coverage. Across six untouched low-dust (`E(B-V) = 0.049-0.094`) footprints—outer halos of `NGC 3923` (`> 0.35 deg`, outside prior `50' x 50'` MegaCam frames), `NGC 5101/5061`, `NGC 5018`, `NGC 3585`, and isolated fields `IsoSouth2/3`—we paired a `144`-tile (`0.601 deg^2`) blind narrow-high-pass pixel scan (`243` positive triggers vs `23` sign-inverted nulls; `4/4` real UDG detector controls) with a `14.8 deg^2` `ls_dr10.tractor` extended-LSB harvest (`493` maskbit-clean rows).

We modelled `70` shortlisted cutouts under five continuously optimized competing 2D image models (`H_LSB_UDG`, `H_cirrus_filament`, `H_PSF_wing_ghost`, `H_shredded_bg_clump`, `H_sky_null`) using empirical correlated-sky noise scaling and strictly single-region masking. Frozen rules require `dBIC >= 15` in both `g` and `r`, bidirectional band transfer (`g->r`, `r->g` `dchi2 >= 8`, `g->z >= 3s`), and zero-free-parameter 4-fold `90 deg` quadrant concealment (`dchi2 >= 8`). Real-sky controls yield `8/8` confirmed UDGs (`DF2/DF4`, `DF44`, `MATLAS-2019`, four `SMUDGes V` systems down to `mu_0,g,0 = 26.31`) and `0/16` real impostors (`0/6` cirrus, `0/5` PSF wings, `0/5` `z ~ 0.3-0.6` clusters). On a `32`-stamp blinded non-Sersic challenge (cored-King + clumps + `m=1` asymmetry + Moffat PSF on real backgrounds, frozen before unblinding), we recover `7/10` (`70%`) for `mu_0,g,0 <= 26.0` (`8/16` across `24.6-26.8`, bias `dRe = -0.84"`, `dmu_0 = -0.08 mag`) with `0/16` false positives. Sentinel corruption (`+/-1e9` on withheld quadrants) yields `0.0` bit-exact delta across all finalists.

## Measured

All five uncatalogued systems pass `5/5` perturbation tests (dilated mask, tight box, wide/tight bounds; zero bound hits), `4/4` `90 deg` quadrants, 4th-band DECam `i` (`15.1-76.7 sigma`), and independent Pan-STARRS1 `g,r,i` confirmation (`4.8-24.9 sigma`):

| Discovery | RA, Dec | Host (`D`) | `Re` (`"`, kpc / `D_1.5`) | `mu_0,g,0` / `n` / `q` | `(g-r)_0`, `(r-z)_0` | `dBIC_g` / `OOS(g->r,r->g)` / `Quad_g` | DECam `i` / PS1 `(g,r,i)` | `log M*` / `sig_free` / `N_GC` |
|---|---|---|---:|---|---|---|---:|---|
| **`LS10-LSB J114728.1-284742`** | `176.8670, -28.7950` | `NGC 3923` (`21.3`) | `12.10"` (`1.25` / `25.6`) | `24.48` / `0.92` / `0.70` | `0.61`, `0.41` | `1268` / `(3733,1321)` / `2827` | `70.0s` / `(6.9,14.2,24.9)s` | `7.62` / `6.9` / `1-2 (7)` |
| **`LS10-LSB J114856.8-285413`** | `177.2367, -28.9037` | `NGC 3923` (`21.3`) | `10.14"` (`1.05` / `30.5`) | `24.04` / `0.97` / `0.54` | `0.55`, `0.33` | `995` / `(963,782)` / `2176` | `51.2s` / `(17.1,15.3,14.7)s` | `7.39` / `5.8` / `1-2 (5)` |
| **`LS10-LSB J114802.4-285725`** | `177.0102, -28.9570` | `NGC 3923` (`21.3`) | `7.70"` (`0.79` / `40.2`) | `25.22` / `0.51` / `0.74` | `0.54`, `0.40` | `140` / `(260,249)` / `658` | `34.9s` / `(7.4,12.1,16.5)s` | `7.08` / `4.7` / `1-2 (5)` |
| **`LS10-LSB J131657.8-275044`** | `199.2410, -27.8456` | `NGC 5101` (`27.5`) | `7.34"` (`0.98` / `42.2`) | `24.60` / `0.73` / `0.53` | `0.35`, `0.38` | `65` / `(119,64)` / `330` | `15.1s` / `(8.4,4.8,7.8)s` | `6.89` / `3.4` / `1-2 (5)` |
| **`LS10-LSB J131114.7-194445`** | `197.8114, -19.7459` | `NGC 5018` (`38.0`) | `14.03"` (`2.58` / `22.1`) | `24.12` / `0.62` / `0.67` | `0.29`, `0.33` | `860` / `(1079,853)` / `1106` | `76.7s` / `(12.5,17.0,14.5)s` | `8.00` / `7.5` / `4-10 (50)` |

Core concealment (`r < 0.7 Re`) extrapolates central brightness within `-0.10` to `+0.13 mag` on four targets (`-0.46 mag` on `J114802.4`); perturbation `Re` drift is `0.09-0.43 arcsec`.

## Inferred

Three UV-quiet (`GALEX = 0`) smooth quiescent dwarfs extend `NGC 3923`'s outer halo to `0.47-0.78 deg` (`174-291 kpc`); `J114728.1` exceeds `Re = 1.50 kpc` at any `D >= 25.6 Mpc`. `J131657.8` is a UV-quiet LSB dwarf in `NGC 5101/5061`, while blind-pixel discovery `J131114.7` (`GALEX FUV = 19.20`, `2.58 kpc` at `38 Mpc`) is a giant star-forming UDG. Isolated fields `IsoSouth2/3` yielded `0` survivors.

## Confidence

High confidence in astrophysical reality, smooth 2D morphology, and catalog novelty: all five are confirmed across seven optical bands on two telescopes (Blanco DECam + Pan-STARRS1), beat all four rivals on withheld bands and `4/4` quadrants, and stay `5/5` perturbation-invariant with `0.0` leakage. Host membership remains candidate-level pending redshifts or SBF distances.

## Left out

- **Blind recoveries excluded:** Park+2019 `NGC 3585` dwarfs `KSP-DW 060` (`Re = 11.55"`, `mu_0,g,0 = 24.58`) and `WISEA J111524-264515` (`Re = 8.87"`, `mu_0,g,0 = 23.90`).
- **Visual vetoes (`4/11`):** `C2_NGC5018_out_090442` (bright elliptical halo), `C1_NGC3923_out_01` (masked compact core), `C2_NGC5018_out_037796` (blue merger), `C1_NGC5018_out_03` (S0, `mu_0 = 23.21`).
- **Real-vs-sim gap:** Blinded recovery drops from `7/10` (`mu_0 <= 26.0`) to `1/6` (`mu_0 > 26.0`) via shallower `z`-band depth and real-sky crowding.

## Open questions

- **VLT/MUSE or Keck/KCWI spectroscopy** can measure distances and test dark-matter-free (`sigma_* = 3.4-7.5 km/s`) versus NFW (`14-30 km/s`) kinematics.
- **Rubin/Euclid GC counts** (`g < 26.5`) distinguish normal (`N_GC = 1-10`) from GC-rich (`5-50`) halos; **WALLABY/MeerKAT HI** tests gas content on `J131114.7` and quenching on the four UV-quiet dwarfs.

## Reproduce

```bash
python3 findings/code/lsdr10-ps1-five-southern-lsb-udgs/reproduce.py
```

## Corrections

- `2026-12-18`: Initial submission.
