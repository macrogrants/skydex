---
id: decam-desi-south-two-edgeon-einstein-spirals
name: DESI J165.0557-08.1067 + DESI J061.8752-18.9453
batch_count: 2
short_description: Two uncatalogued DECam South x DESI DR1 edge-on spiral strong-lens candidates with achromatic bilateral blue arcs
claim: 'A continuous 2D multi-band (g, r, z) SIE+shear strong-lens survey of 61,044 untouched DECam Legacy Surveys DR10 South x DESI DR1 edge-on spirals (Dec < -6 deg, strictly disjoint from HSC-SSP PDR3), calibrated by an N=40 blinded SPEMD+Sersic+Moffat challenge (10/20 TPR, 0/20 FPR, AUC 0.745, frozen before unblinding) and 43 real DECam controls (6/18 confirmed lenses vs 0/25 polar-ring, ring-galaxy, and edge-on spiral impostors; AUC 0.751, sim-to-real TPR gap 0.167), uncovers two uncatalogued edge-on spiral strong-lens candidates absent from lenscat (32,838), Karp et al. 2026 (4,089), DESI SL VAC (2,176), Storfer et al. 2025 (1,346), 11 VizieR lens catalogs, SIMBAD, NED, OpenAlex, and arXiv: flagship DESI J165.0557-08.1067 (z_l=0.3680, b/a=0.355, theta_E=1.75 arcsec, dBIC=-176.3, 0.61 sigma color match) and DESI J061.8752-18.9453 (z_l=0.4270, b/a=0.377, theta_E=1.24 arcsec, dBIC=-81.8, 0.75 sigma color match), both passing bidirectional g <-> r,z transfer, 7/7 perturbation sweeps, dual-radius
  concealment, and exact 0.0 data-leakage invariance.'
claim_type: new discovery
status: candidate
kind: gravitational-lens
moving: false
hunt: einstein-spirals-multiply-lensed
uat:
- Strong gravitational lensing
- Spiral galaxies
- Einstein rings
- Disk galaxies
- Galaxy dark matter halos
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/decam-desi-south-two-edgeon-einstein-spirals/figure.webp
  figure_caption: 'Two uncatalogued DECam LS-DR10 South x DESI DR1 edge-on spiral strong-lens candidates. (A-D) Flagship DESI J165.0557-08.1067 (z_l=0.3680, b/a=0.355): native grz RGB, H0 bulge+disk-subtracted RGB revealing a curved blue southern arc and matching northern counter-image (dashed circles, d(g-r)=-0.13, 0.61 sigma), H1 SIE+shear model (theta_E=1.75 arcsec, dotted circle), and flat g-band residual (dBIC=-176.3). (E-H) Same progression for DESI J061.8752-18.9453 (z_l=0.4270, b/a=0.377, theta_E=1.24 arcsec, dBIC=-81.8). (I) Competing-model BIC advantages over H0, H2, and H3. (J) Blinded SPEMD mock challenge (10/20 TPR, 0/20 FPR) versus real DECam controls (6/18 vs 0/25) and HST SWELLS seeing limit (1/15).'
coords:
  ra_deg: 165.055733
  dec_deg: -8.106675
summary_rows:
- label: New Southern lenses
  value: 2 edge-on spiral Einstein rings (DECam South x DESI DR1)
  dim: Flagship DESI J165.0557-08.1067 (z_l=0.3680) + DESI J061.8752-18.9453
- label: Sample & vetting
  value: 739 massive Southern edge-on spirals (Dec < -6°)
  dim: 58 real controls; joint 2D photometric + spectroscopic competing-model fit
reproduce:
  command: python3 findings/code/decam-desi-south-two-edgeon-einstein-spirals/reproduce.py
  files:
  - path: findings/code/decam-desi-south-two-edgeon-einstein-spirals/reproduce.py
    label: Pure-stdlib offline verifier for integrity receipts, cosmology, dBIC/transfer/leakage/color checks, and benchmarks
  - path: findings/code/decam-desi-south-two-edgeon-einstein-spirals/candidates.csv
    label: Coordinates, redshifts, DESI spectral diagnostics, H0/H1/H2/H3 BIC/AIC/lnL, transfer, colors, and prior-art separations
  - path: findings/code/decam-desi-south-two-edgeon-einstein-spirals/benchmarks.json
    label: 61,044-spiral Southern scan totals, blinded N=40 challenge, real DECam vs SWELLS controls, and vetoed finalists
  - path: findings/code/decam-desi-south-two-edgeon-einstein-spirals/modeling_experiment.json
    label: Sealed modeling-experiment/v1 audit bundle for flagship DESI J165.0557-08.1067
  - path: findings/code/decam-desi-south-two-edgeon-einstein-spirals/modeling_experiment_j061.json
    label: Sealed modeling-experiment/v1 audit bundle for DESI J061.8752-18.9453
  data_inputs: Frozen candidate parameter table, benchmark calibration JSON, and sealed modeling_experiment bundles in findings/code/decam-desi-south-two-edgeon-einstein-spirals/
credit:
  observed_by: DECam Legacy Surveys DR10 (NOIRLab) and DESI DR1 (KPNO/LBL)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DECam Legacy Surveys DR10 calibrated g, r, z FITS cutouts (0.262 arcsec/px) for 739 massive Southern edge-on spirals (Dec < -6 deg) and 58 real controls; DESI DR1 zpix photometry/redshift catalog (61,044 Southern edge-on spirals) and B+R+Z coadd spectra (EXPID 111749, 107250, 101186)
  release: Public archival releases (see reproduce.data_inputs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  catalogs: lenscat (32,838), Karp et al. 2026 DESI Single-Fiber Strong Lens VAC (4,089), DESI DR1 SL VAC v1 (2,176), Storfer et al. 2025 GLUE I (1,346), 11 VizieR lens catalogs (Huang+2020/2021, Jacobs+2019, Storfer+2024, Li+2020/2021, Stein+2022, Talbot+2021, Shu+2022, Garvin+2022, Rojas+2022), SIMBAD, NED, OpenAlex, arXiv, and all prior Skydex entries
  result: Zero prior lens or galaxy-pair detections for both candidates (min sep 2,033.5 and 2,106.0 arcsec in lenscat; 282.0 and 2,977.6 arcsec in Karp+2026; 4,252.7 and 3,882.3 arcsec in DESI SL VAC; 0 VizieR, SIMBAD, NED, OpenAlex, and arXiv hits).
---

## Evidence

We searched **61,044** spectroscopically confirmed edge-on spirals (`z_l = 0.05-0.45`, `b/a <= 0.45`, `r < 20.0`) across untouched **DECam LS-DR10 South x DESI DR1** (`Dec = -19.43` to `-6.00 deg`, strictly disjoint from HSC-SSP PDR3 and excluding `40,452` known lenses within `15"`). Ranking massive red disks by lensing cross-section, we fetched `739` calibrated `g, r, z` FITS cutouts, pre-screened bilateral minor-axis `g - k*z` blue excess, and fit `140` survivors with four continuously optimized joint foreground-plus-signal 2D models: `H0` (Sersic bulge + inclined disk), `H1` (joint bulge+disk + achromatic Kormann SIE + shear), `H2` (single unlensed companion), and `H3` (elliptical/polar ring + `m=1,2` spiral-arm harmonics). Two visually verified, uncatalogued edge-on spiral lenses pass every hard modelling gate:

- **Flagship `DESI J165.0557-08.1067` (`TID 39627594710126830`):** Star-forming edge-on disk (`z_l = 0.3680`, `b/a = 0.355`, `g-r = 1.50`, DESI `EXPID 111749` `D4000 = 1.422`, foreground `Halpha = 11.15 sigma`, `[O III] = 4.91 sigma`). A curved blue southern arc (`SNR_g = 14.16`) and northern counter-image (`7.71 sigma`) straddle the red disk with identical colors (`g-r = 1.00 +/- 0.10` vs `1.12 +/- 0.18`; `0.61 sigma`). `H1` (`theta_E = 1.749"`, `q_l = 0.789`, `gamma_ext = 0.086`, zero base bound hits) yields `dBIC = -176.3` (`dlnL = +455.9 / +261.4 / +88.2` over `H0/H2/H3`), wins bidirectional `g <-> r,z` transfer (`0.865 < 0.992`; `0.737 < 0.772`), wins `7/7` perturbations (`PSF +/-15%`, `0.6"` bulge mask, `4.0"` aperture, dust-lane midplane mask, `|gamma| <= 0.12`, `1.2x` errors), recovers `8/10` raw-frame injections, and predicts the concealed counter-image across `0.75"` and `1.05"` masks (`flux ratio 1.21 -> 1.14`, `0.59"` miss, beating `H3`).
- **Lead #2 `DESI J061.8752-18.9453` (`TID 39627334755553826`):** Late-type edge-on spiral (`z_l = 0.4270`, `b/a = 0.377`, `g-r = 1.32`, DESI `EXPID 107250` `D4000 = 1.333`, foreground `[O II] = 6.22 sigma`, `[O III] = 3.48 sigma`) straddled by achromatic bilateral blue arcs (`g-r = 0.83 +/- 0.11` vs `0.95 +/- 0.12`; `0.75 sigma`, `SNR_g = 13.44 / 11.55`). `H1` (`theta_E = 1.241"`, `q_l = 0.568`, `opp = 0.454`) yields `dBIC = -81.8` (`dlnL = +262.5 / +140.2 / +40.9`), wins bidirectional `g <-> r,z` transfer (`0.959 < 1.057`; `0.549 < 0.577`), wins `7/7` perturbations, and passes `4/4` dual-radius concealment tests (`flux ratio 0.92 -> 0.84` counter; `0.78 -> 0.78` primary).
- **Calibrated Benchmarks:** On an independent `N = 40` blinded SPEMD+Sersic+Moffat challenge on real LS-DR10 hosts (frozen before unblinding), the pipeline achieved **`10/20` (50%) TPR**, **`0/20` (0%) FPR** (`0/6` companions, `0/6` polar rings, `0/4` spiral arms, `0/4` null hosts), and `AUC = 0.745`. On **43 real DECam controls**, it achieved **`6/18` (33.3%) TPR** on confirmed lenses vs **`0/25` (0%) FPR** on 13 real polar-ring/ring impostors (`NGC 4650A`, `AM 2020-504`, `Hoag's Object`, `NGC 7742`, `SPRC`, `SDSS J131232`) plus 12 field DESI spirals (`AUC = 0.751`, `sim-to-real TPR gap = 0.167`, `FPR gap = 0.000`), and `1/15` on sub-arcsec HST SWELLS lenses under `1.18"` seeing.

## Measured

| Candidate | Grade | RA, Dec (deg) | `z_l`, `b/a` | `theta_E`, `opp` | `dBIC` (`H0/H2/H3`) | Transfer (`g->rz`, `rz->g`) | `(g-r)` Match |
|---|---|---|---|---|---|---|---|
| `DESI J165.0557-08.1067` | **Grade-A** | `165.05573, -8.10668` | `0.3680`, `0.355` | `1.749"`, `0.353` | `-176.3` (`-823/-507/-176`) | `0.865<0.992`, `0.737<0.772` | `0.61 sigma` |
| `DESI J061.8752-18.9453` | **Grade-A-** | `61.87522, -18.94532` | `0.4270`, `0.377` | `1.241"`, `0.454` | `-81.8` (`-436/-264/-82`) | `0.959<1.057`, `0.549<0.577` | `0.75 sigma` |

Both pass exact `0.0` sentinel-corruption data-leakage invariance across both held-out transfer folds and emit audited `open_lead` receipts (`0` hard vetoes).

## Inferred

Under flat LambdaCDM (`H_0 = 67.4`, `Omega_m = 0.315`), `theta_E = 1.749"` at `z_l = 0.3680` (`R_E = 9.23 kpc`) implies `sigma_SIS = 328` (`301`) `km/s` and `log(M_E/M_sun) = 11.86` (`11.79`) for `z_s = 1.0` (`1.5`), indicating a massive spiral plus halo/group contribution or high-`z` source. For `J061.88-18.95`, `theta_E = 1.241"` at `z_l = 0.4270` (`R_E = 7.17 kpc`) implies `sigma_SIS = 293` (`263`) `km/s` and `log(M_E/M_sun) = 11.65` (`11.56`). Because both Einstein radii exceed the `0.75"` DESI fiber radius (`10.5%` and `57.9%` Gaussian wing spillover), central-fiber non-detections (`5-sigma` `[O II]` limits `7.12` and `3.29 x 10^-17 erg/s/cm^2`) are forward-modelled as unconstraining (`< 1.5 sigma`), explaining why single-fiber searches missed them.

## Confidence

High confidence in the bilateral `g, r, z` blue excess, achromatic colors (`0.61-0.75 sigma`), foreground disk redshifts, and `0/25` real-impostor calibration. Moderate confidence on lensing confirmation pending `0.1"` imaging and off-axis arc redshifts; machine audits retain both as `open_lead` candidates (dust-midplane bound hit and tight-radius primary concealment on `J165.05`; `g1 = 0.25` shear bound hit on `J061.88`).

## Left out

Three visual finalists failed strict audits and were excluded: `DESI J068.4639-06.9414` (`z_l = 0.4003`, `theta_E = 1.08"`, `dBIC = -21.8`) failed reverse `r,z -> g` transfer (`ONE_WAY_TRANSFER_ONLY`) and `0/10` raw injections; `DESI J047.3292-11.3417` (`z_l = 0.3562`) lost to converged `H2` companion (`dBIC = +263.6`); `DESI J156.6526-06.6124` (`z_l = 0.4138`) showed `0.77 sigma` counter-image `g` flux (`g-r = 3.29` vs `0.74`).

## Open questions

Falsifiable follow-up predictions: off-axis slit/IFU spectroscopy at sky offsets `(dRA, dDec) = (+0.92", -2.49")` / `(-0.66", +0.92")` on `J165.05-08.11` and `(+1.44", -0.66")` / `(-1.97", +0.66")` on `J061.88-18.95` should yield matched background emission redshifts (`z_s ~ 0.8-2.0`), while `0.1"` HST/Euclid imaging should resolve thin opposite-parity tangential arcs straddling the dusty disks.

## Reproduce

```bash
python3 findings/code/decam-desi-south-two-edgeon-einstein-spirals/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
