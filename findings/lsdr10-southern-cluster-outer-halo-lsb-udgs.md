---
id: lsdr10-southern-cluster-outer-halo-lsb-udgs
name: LS10-CL J103720.0-284306 + 5 Southern Cluster Outer-Halo LSB Dwarfs & UDGs
batch_count: 6
short_description: Six uncatalogued Southern cluster outer-halo LSB dwarfs and UDGs in Hydra I, NGC 5044, and Antlia (DECam griz + PS1)
claim: Five-hypothesis continuous 2D image modelling across untouched outer-infall halos (1.0-5.9 deg) of five nearby Southern clusters and groups in Blanco DECam Legacy Surveys DR10 (~120 deg^2 wide harvest plus 13.25 deg^2 direct Tractor-brick and 40-tile blind pixel scans; 8/10 real Southern UDG controls, 0/20 real cirrus/star-wing/cluster/sky negatives, 13/20 blinded non-Sersic King positives [11/13 mu_0,g<=26.0] vs 0/20 hard decoys) discovers six previously uncatalogued low-surface-brightness dwarfs and ultra-diffuse galaxies (4 bona fide UDGs at Re = 1.60-3.23 kpc plus 2 outer-halo LSB dwarfs at 1.11-1.19 kpc; mu_0,g,0 = 24.14-24.43) confirmed across DECam g,r,i,z (i = 10.5-31.6 sigma) and independent Pan-STARRS1 g,r,i (9.3-40.5 sigma on all four Dec > -30 deg systems), passing bidirectional g<->r and (g+r)<->z transfer, 2-radius core/halo concealment, 7/7 perturbation invariance with 0 bound hits, 0.0 bit-exact leakage, and the modeling-experiment/v1 audit (verdict pass, 0 vetoes).
claim_type: new discovery
status: candidate
kind: ultra-diffuse-and-lsb-dwarf-candidates
topic: extragalactic
moving: false
hunt: lsb-dwarf-galaxies
uat:
- Low surface brightness galaxies
- Dwarf galaxies
- Galaxy clusters
- Galaxy photometry
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/lsdr10-southern-cluster-outer-halo-lsb-udgs/figure.webp
  figure_caption: 'Top: native 0.262 arcsec/px Blanco DECam LS-DR10 RGB cutouts (53 arcsec FOV) with dashed green 1 r_eff Sersic ellipses for all six uncatalogued Southern cluster outer-halo LSB dwarfs and UDGs in Hydra I, NGC 5044, and Antlia. Middle: flat 2D g-band H1_sersic_lsb residuals (RMS 0.83-0.97 sigma inside 2 r_eff) with independent Pan-STARRS1 g/r/i (Dec > -30 deg) or 4th-band DECam i/z forced-transfer SNR badges. Bottom: competing-model bidirectional g<->r vs in-sample dBIC separation against 30 real controls (A), size-surface-brightness plane with 40-stamp blinded non-Sersic King recovery (B), and multi-band plus dual-telescope confirmation SNRs (C).'
coords:
  ra_deg: 159.333504
  dec_deg: -28.718318
identifiers:
- LS10-CL J103720.0-284306
- LS10-CL J104606.4-271508
- LS10-CL J132747.4-155117
- LS10-CL J103811.2-341440
- LS10-CL J103623.9-341009
- LS10-CL J130913.6-171234
summary_rows:
- label: novel systems
  value: 6 uncatalogued outer-halo LSBs/UDGs (4 UDGs 1.60-3.23 kpc in Hydra I, NGC 5044, Antlia + 2 LSB dwarfs)
- label: multi facility
  value: 4-band DECam LS-DR10 griz (i = 10.5-31.6s) + independent Pan-STARRS1 gri (9.3-40.5s, 4/4 Dec>-30)
- label: transfer and pert
  value: Bidirectional g<->r dchi2 89-1966, (g+r)<->z dchi2 43-1241, 7/7 perturbations, 0 bound hits
- label: blind benchmarks
  value: 8/10 real UDGs & 0/20 real neg (AUC 0.923); 40-stamp blind King 13/20 (11/13<=26), 0/20 FP (AUC 0.898)
- label: leakage and audit
  value: 0.0 bit-exact leakage (+/-1e9 sentinel); modeling-experiment/v1 audit PASS (0 vetoes)
reproduce:
  command: python3 findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/reproduce.py
  files:
  - path: findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/reproduce.py
    label: Pure-stdlib offline verifier checking all 6 catalog entries, bidirectional g<->r and (g+r)<->z transfer, DECam i and PS1 SNRs, 7/7 perturbations, 0.0 leakage, and SHA-256 commitments.
  - path: findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/catalog.csv
    label: Complete 6-object catalog with 2D Sersic photometry, competing-model dBIC/dAIC/dlnL, bidirectional transfer, multi-facility SNRs, concealment, perturbations, and spectroscopic/GC predictions.
  - path: findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/benchmarks.json
    label: Search funnel, 30-object real-sky control calibration, 40-stamp blinded non-Sersic challenge and sim-real gap, Dragonfly 44 archive calibration, modeling audit receipt, and 6 visual vetoes.
  - path: findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/blind_predictions_frozen.json
    label: SHA-256 frozen pre-unblinding predictions for the 40-stamp independent-generator non-Sersic challenge.
  - path: findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/modeling_experiment.json
    label: SHA-256 sealed modeling-experiment/v1 bundle passing the official modeling audit gate with verdict pass and 0 vetoes.
  data_inputs: Blanco DECam LS-DR10 g,r,i,z + invvar FITS cutouts, Pan-STARRS1 DR2 g,r,i stack cutouts, LS-DR10 Tractor catalogs, unWISE W1/W3, SIMBAD CfA, NED, and VizieR CfA.
credit:
  observed_by: DESI Legacy Imaging Surveys DR10 (Blanco DECam), Pan-STARRS1 DR2 (PS1 1.8m), unWISE NEO7, AllWISE, ESA Gaia DR3; DESI Legacy Surveys Collaboration, Pan-STARRS1 Science Consortium
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI Legacy Surveys DR10 (g
  release: DESI Legacy Surveys DR10 (g,r,i,z + invvar), Pan-STARRS1 DR2 (g,r,i), SIMBAD CfA, NED, VizieR (23 catalogs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  sources: SIMBAD CfA TAP (45 arcsec), NED Near Position Search (45 arcsec; Dragonfly 44 positive control hit at 0.18 arcsec, 45 refs, SIMBAD 0.36 arcsec), 23 VizieR CfA catalogs (SMUDGes V, DES Y3 Tanoglidis+21 tabled1, FDS Venhola+18/22, Hydra I La Marca+22 hcdc & Misgeld+08, Antlia Calderon+15/20 & Smith Castelli+08, MATLAS, ELVES, Paudel+23, Greco+18, HyperLEDA, SGA-2020, GLADE+, HECATE, ESO-Uppsala, 6dFGS, HIPASS, GALEX, AllWISE, Gaia DR3), and all prior Skydex lsb-dwarf-galaxies & hi-dark-galaxies submissions
  result: 0 overlap with all prior Skydex LSB footprints and inner cluster dwarf surveys (strictly 1.2-3.0 deg outer infall; 0% DES Y3 on all six; 0% LS-DR9 on both Antlia discoveries). All six have 0 SIMBAD entries within 45 arcsec, 0 NED galaxy matches or literature references, and 0 on-target hits across all 23 VizieR galaxy catalogs. Offset 0-ref WISEA/GALEX detections (0.3-16.9 arcsec) and two distinct neighbor galaxies in GLADE+ (10.4 arcsec NE of J104606.4 and 14.9 arcsec W of J130913.6, both masked during fitting) are explicitly documented.
---

## Evidence

Deep Southern cluster dwarf surveys (FDS, VEGAS, CTIO MOSAIC) stop near one virial radius, leaving outer-infall halos (`1.0-5.9 deg`) largely unsearched outside DES Y3 and LS-DR9. Across five low-dust (`E(B-V) <= 0.10`) Southern outer-infall zones (`Hydra I`, `NGC 5044`, `Antlia`, `Dorado`, `Fornax > 3.2 deg`), we combined a `~120 deg^2` LS-DR10 Tractor sweep, a `13.25 deg^2` (`212`-brick, `1.94M`-row) brick harvest, and a `40`-tile blind pixel scan (`169` positive vs `1` sign-inverted null). Deduplication against `15` VizieR galaxy catalogs left `100` uncatalogued targets; `101` entered 2D competing-model screening (`20` deep-audited, `6` visual vetoes, `8` catalog exclusions, `6` promoted).

On native masked `g, r, i, z` cutouts with correlated-sky noise scaling (`kappa`), we pit `H1_sersic_lsb` (`n in [0.30, 2.50]`, plus optional `H1_nuc`) against four continuous rivals (`H0_quad_sky`, `H2_cirrus_filament`, `H2_psf_wing`, `H3_bg_clumps`). Across `30` real LS-DR10 controls, frozen rules recover `8/10` (`80%`) confirmed `SMUDGes V / FDS / DF2 / DF4` UDGs (to `mu_0,g = 26.19`) with `0/20` real false positives (`0/6` cirrus, `0/5` star/cD wings, `0/4` `z ~ 0.35-0.40` clusters, `0/5` empty sky; `AUC = 0.923`). On a `40`-stamp blinded non-Sersic challenge (cored-King + `m=1` asymmetry + clumps + Moffat PSF on real outskirts, sealed before unblinding), recovery is `13/20` (`11/13 = 84.6%` at `mu_0,g <= 26.0`, `2/7` fainter) with `0/20` hard-decoy FPs (`AUC = 0.898`; sim-vs-real `TPR` gap `-0.150`, `FPR` gap `0.000`). Sentinel corruption (`+/-1e9`) yields `0.0` bit-exact delta across all six finalists.

## Measured

All six systems pass `7/7` perturbation stress tests (`1.5x` mask, sky-annulus shift, `+/-15%` PSF, fixed `n=1`, cropped box, `1.2x` noise) with `0` bound hits, reject `H1_nuc` (`dBIC_nuc = -9.0` to `-10.1`), and confirm in 4th-band DECam `i` (`10.5-31.6s`) plus Pan-STARRS1 `g,r,i` (`9.3-40.5s`) on all four `Dec > -30 deg` targets:

| Discovery | RA, Dec | Halo (`D`, `r`) | `Re` (`"`, kpc / `D_1.5`) | `mu_0,g,0` / `n` / `q` | `(g-r)_0`, `(r-z)_0` | `dBIC_g` / `OOS(g<->r, gr->z)` | DECam `i` / PS1 `(g,r,i)` | `log M*` / `sig_free` / `N_GC` |
|---|---|---|---:|---|---|---|---:|---|
| **`LS10-CL J103720.0-284306`** | `159.3335, -28.7183` | `Hydra I` (`47.5`, `1.20°`) | `7.62"` (`1.76` / `40.6`) | `24.43` / `0.70` / `0.64` | `0.56`, `0.27` | `1106` / `(514,1966; 91)` | `18.3s` / `(18.8,11.6,9.3)s` | `7.95` / `8.5` / `1-3 (17)` |
| **`LS10-CL J104606.4-271508`** | `161.5268, -27.2521` | `Hydra I` (`47.5`, `2.10°`) | `6.95"` (`1.60` / `44.5`) | `24.40` / `0.50` / `0.88` | `0.43`, `0.34` | `624` / `(628,764; 274)` | `26.8s` / `(24.2,13.8,25.7)s` | `7.91` / `8.5` / `2-5 (24)` |
| **`LS10-CL J132747.4-155117`** | `201.9474, -15.8546` | `NGC 5044` (`31.2`, `3.02°`) | `11.48"` (`1.74` / `26.9`) | `24.36` / `0.83` / `0.85` | `0.46`, `0.15` | `434` / `(468,478; 230)` | `31.6s` / `(10.5,10.0,11.7)s` | `7.84` / `7.6` / `1-4 (19)` |
| **`LS10-CL J103811.2-341440`** | `159.5467, -34.2445` | `Antlia` (`35.1`, `1.98°`) | `18.98"` (`3.23` / `16.3`) | `24.36` / `1.40` / `0.63` | `0.32`, `-0.04` | `62` / `(89,96; 43)` | `10.5s` / `Dec<-30°` | `7.59` / `4.2` / `1-4 (18)` |
| **`LS10-CL J103623.9-341009`** | `159.0996, -34.1692` | `Antlia` (`35.1`, `1.75°`) | `7.02"` (`1.19` / `44.1`) | `24.14` / `0.72` / `0.54` | `0.61`, `0.33` | `129` / `(171,150; 89)` | `17.9s` / `Dec<-30°` | `7.73` / `8.0` / `1-2 (9)` |
| **`LS10-CL J130913.6-171234`** | `197.3065, -17.2096` | `NGC 5044` (`31.2`, `1.69°`) | `7.31"` (`1.11` / `42.3`) | `24.37` / `0.35` / `0.67` | `0.27`, `0.32` | `220` / `(312,369; 126)` | `26.5s` / `(25.7,22.9,40.5)s` | `7.26` / `4.9` / `1-2 (10)` |

Two-radius core concealment (`0.50` & `0.75 r_eff`) on lead quenched UDG `J103720.0-284306` predicts core flux at ratios `1.030` (`-0.03 mag`, miss `0.11"`) and `0.871` (`+0.15 mag`, miss `0.27"`), beating all four rivals (`modeling_experiment.json` audit `pass`, `0` vetoes).

## Inferred

Four bona fide UDGs (`1.60-3.23 kpc`) and two extreme LSB dwarfs (`1.11-1.19 kpc`) populate the `0.92-1.74 Mpc` infall zones of `Hydra I`, `NGC 5044`, and `Antlia`, including quenched red systems (`J103720.0`, `(g-r)_0 = 0.56`; `J103623.9`, `0.61`) and giant diffuse `Antlia` UDG `J103811.2-341440` (`Re = 19.0"`, `3.23 kpc`, exceeding `1.5 kpc` at any `D >= 16.3 Mpc`) in `0%` DES / `0%` LS-DR9 sky. Five of six show positive unWISE `W1` light (`2.8-24.1s`).

## Confidence

High confidence in astrophysical reality, smooth non-nucleated 2D morphology (`res_rms = 0.83-0.97s`), and catalog novelty: all six beat all four rivals in-sample (`dBIC = 62-1106`), bidirectionally in `g <-> r` (`89-1966`) and `(g+r) <-> z` (`43-1241`), and in `7/7` perturbations (`0` bound hits, `0.0` leakage), with Pan-STARRS1 confirmation on all four `Dec > -30 deg` targets. Cluster membership remains candidate-level pending radial velocities or SBF distances.

## Left out

- **Visual vetoes (`6`):** Two saturated blind-pixel star halos (`Hydra I`), two cirrus/tidal streaks (`Dorado`, `Fornax`), one masked `HyperLEDA` elliptical (`Fornax`), and one edge-on spiral blend (`Hydra I`).
- **Sim-real gap:** Blinded King recovery drops from `11/13` (`mu_0,g <= 26.0`) to `2/7` (`> 26.0`), matching the real-control rolloff at `SMDG 0308177-364115` (`26.53`); tidal truncation biases fitted `r_eff` by `-2.23"` (`dmu_0 = -0.11 mag`).

## Open questions

- **VLT/MUSE or Keck/KCWI spectroscopy** will test cluster membership and separate dark-matter-free (`sigma_* = 4.2-8.5 km/s`) from NFW (`14-34 km/s`) halos.
- **Rubin/Euclid GC counts** (`g < 26.5`) and **WALLABY/MeerKAT 21-cm HI** will test GC richness (`N_GC = 1-5` vs `9-24`) and ram-pressure stripping across `1-2 R_vir`.

## Reproduce

```bash
python3 findings/code/lsdr10-southern-cluster-outer-halo-lsb-udgs/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
