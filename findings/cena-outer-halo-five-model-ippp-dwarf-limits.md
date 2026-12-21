---
id: cena-outer-halo-five-model-ippp-dwarf-limits
name: "Five-Model IPPP & Diffuse-Light Dwarf Limits Across 87.3 deg² of Untouched Centaurus A Group Outer Halos"
short_description: "5-model IPPP+LSB dwarf bounds (<0.0343 deg^-2, 95% CL) across 87.3 deg^2 of untouched Cen A group outer halos"
claim: "A joint five-model Inhomogeneous Poisson Point Process plus raw-pixel diffuse low-surface-brightness (LSB) framework (M3 metal-poor Local Volume RGB+diffuse dwarf vs M0 tilted field null, M1 z=0.2-0.9 background cluster, M2 WSSA 12 um cirrus / bright-star halo / pure-diffuse rival, and M4 tidal-ridge or blue-knot rival) with leakage-free bidirectional g <-> (r,z) transfer (0.0 sentinel delta across 6 folds) audits 111.02 deg^2 gross (87.30 deg^2 clean g,r / 85.58 deg^2 clean g,r,i,z; 7 DESI Legacy Survey DR10.1 South sweeps; 18.82M total / 14.39M clean sources; 4.11M Gaia DR4 stars; 0.00 deg^2 overlap with prior Skydex submissions and inner r<3.5 deg Cen A / NGC 5253 zones) across the untouched outer halo of NGC 5128 (3.5-10.5 deg / 232-696 kpc) and the 30-250 kpc halos of NGC 5102 (3.66 Mpc) and ESO 383-087 (3.45 Mpc). Calibrated on 40 real sky controls (5/21 dwarfs win M3 at dBIC>6 with 0/19 negative FPs, dBIC ROC-AUC=0.8446; 20/21 real dwarfs detected in bidirectional diffuse LSB) and a SHA-256-frozen 32-case independent-generator blind challenge (ROC-AUC=0.9336, 10/16 blind TPR, 0/16 FPR across 5 impostor classes; +38.7 pp sim-to-real crowding/color gap), the blind scan recovers in-footprint KKs 53 (23.1 sigma, dBIC=+168.1), KKs 58 (18.2 sigma, dBIC=+148.1), and dw1258-37 (7.6 sigma) yet finds 0/30 uncatalogued survivors (max dBIC=-6.60 on CENA_OH_0032; 0/30 visual LSB dwarfs), setting 95% CL limits at D=3.8 Mpc (400-trial real-sky completeness) of <0.0343 deg^-2 (g,r) / <0.0350 deg^-2 (g,r,i,z) for M_V<=-9.0, r_eff<=250 pc (100% complete), and full-annulus N_95 <= 10.75 (NGC 5128), <= 4.98 (NGC 5102), and <= 6.95 (ESO 383-087)."
claim_type: null-result
kind: local-volume-resolved-dwarf-limits
moving: false
hunt: nearby-ultrafaint-resolved-galaxies

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

uat:
  - "Dwarf galaxies"
  - "Dwarf spheroidal galaxies"
  - "Low surface brightness galaxies"
  - "Red giant branch"
  - "Galaxy groups"

viewer: figure

images:
  figure: "findings/assets/cena-outer-halo-five-model-ippp-dwarf-limits/figure.webp"
  figure_caption: "Four-panel synthesis: (A) 5-model IPPP dBIC_M3 vs diffuse-LSB r-band SNR_sky separating real dwarfs (5/21 dBIC>6; 20/21 diffuse-LSB) from 19 negative impostors (0/19 FP) and 30 novel outer-halo peaks (0/30 pass, max -6.6); (B) SHA-256-frozen 32-case blind ROC (AUC=0.9336, 10/16 TPR, 0/16 FPR) vs real-control dBIC ROC (AUC=0.8446) showing the +38.7 pp sim-to-real gap; (C) 100.6 arcsec Legacy DR10 RGB cutouts contrasting 4 real controls against 4 top novel peaks; (D) 400-trial real-sky (M_V, r_eff) completeness heatmap at D=3.8 Mpc with 50%/90% curves and 95% CL limits."

coords:
  ra_deg: 200.491
  dec_deg: -36.630
  epoch_mjd: 60000.0

identifiers:
  - "NGC 5128"
  - "NGC 5102"
  - "ESO 383-087"
  - "KKs 53"
  - "KKs 58"

summary_rows:
  - label: untouched area
    value: "87.30 deg² g,r (85.58 g,r,i,z)"
    dim: "7 LS-DR10.1 sweeps · 18.82M sources · 0.00 overlap"
  - label: real controls
    value: "5/21 M3 · 0/19 neg FP"
    dim: "dBIC AUC 0.8446 · 20/21 diffuse-LSB · 0.0 leakage"
  - label: blind challenge
    value: "ROC AUC 0.9336"
    dim: "N=32 Sersic/King · 10/16 TPR · 0/16 FP · +38.7 pp gap"
  - label: 3.8 Mpc 95% UL
    value: "< 0.0343 deg⁻² (g,r)"
    dim: "< 0.0350 g,r,i,z (M_V ≤ −9.0, r_eff ≤ 250 pc, 100% comp.)"
  - label: host halo N_95
    value: "≤ 10.75 / 4.98 / 6.95"
    dim: "NGC 5128 (232–696 kpc) · NGC 5102 · ESO 383-087 (30–250 kpc)"

reproduce:
  command: "python3 findings/code/cena-outer-halo-five-model-ippp-dwarf-limits/reproduce.py"
  files:
    - path: "findings/code/cena-outer-halo-five-model-ippp-dwarf-limits/results_summary.json"
      label: "Frozen audit bundle: 7-sweep footprint, blind-recovered dwarfs, 40 real controls, 32 blind cases, 30 vetted novel peaks, stress tests, and 400-trial completeness grid"
    - path: "findings/code/cena-outer-halo-five-model-ippp-dwarf-limits/modeling_experiment.json"
      label: "SHA-256-sealed modeling-experiment/v1 bundle audited for null-result integrity and unconstraining regimes"
    - path: "findings/code/cena-outer-halo-five-model-ippp-dwarf-limits/reproduce.py"
      label: "Pure-stdlib offline verification script checking digests, area sums, control/blind AUCs, leakage, and exact 95% CL bounds"
  data_inputs: "DESI Legacy Imaging Surveys DR10.1 South Tractor + 10.1-photo-z sweeps (7 untouched Centaurus A outer-halo sweeps) and raw DECam g,r,i,z coadd cutouts, unWISE / WSSA 12 um dust maps, ESA Gaia DR4 (4.11M stars), SIMBAD (25.9k objects), NED, and LVDB/ELVES/PISCeS dwarf catalogs."

credit:
  observed_by: "DESI Legacy Imaging Surveys (DECam LS-DR10), WISE/WSSA (12 um), and ESA Gaia (DR4)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"

data:
  survey: "DESI Legacy Imaging Surveys DR10.1 South (DECam g,r,i,z), WSSA 12 um & ESA Gaia DR4"
  release: "Public LS-DR10.1 South, 10.1-photo-z, WSSA 12 um & Gaia DR4 archives (Dec 2026)"
  usage_rules: "NOIRLab / NERSC DESI Legacy Surveys, IRSA WISE/WSSA, and ESA Gaia open data policies"

known_check:
  date: "2026-12-19"
  sources:
    - "All prior Skydex nearby-ultrafaint-resolved-galaxies submissions (0.00 deg^2 overlap; NGC 5128 r<3.5 deg, NGC 5253 r<3.5 deg, Dec -32.7 to -31.2, Sculptor, and M81 strictly excluded)"
    - "Merged LVDB / PISCeS / ELVES / Mueller+2017 dwarf exclusion table (184 unique Local Volume dwarfs), SIMBAD (25,933 objects), and live NED 2 arcmin cone queries on top candidates"
    - "ESA Gaia DR4 astrometry (4,110,693 stars; 9,147 G<11.5 masked) and full-resolution DECam LS-DR10 RGB + WSSA 12 um visual cutouts"
  result: "0 surviving uncatalogued dwarfs across 87.30 deg^2 clean g,r / 85.58 deg^2 g,r,i,z (30 top outer-halo peaks 5-model fitted and visually inspected; max dBIC=-6.60 on CENA_OH_0032); in-footprint KKs 53 (23.1 sigma), KKs 58 (18.2 sigma), and dw1258-37 (7.6 sigma) recovered blindly prior to masking."

reported_to: "not yet"
---

## Evidence

We audited **111.02 deg² gross (`87.30 deg²` clean `g,r`; `85.58 deg²` clean `g,r,i,z`; `18.82M` total / `14.39M` clean sources)** across seven untouched `5°×5°` DESI Legacy Survey DR10.1 South sweeps (`RA 190°–210°, Dec −45° to −35°`) covering the outer halo of **NGC 5128** (`3.5°–10.5°`, `232–696 kpc` at `3.8 Mpc`) and the `30–250 kpc` halos of **NGC 5102** (`3.66 Mpc`) and **ESO 383-087** (`3.45 Mpc`), with **`0.00 deg²` overlap** against prior Skydex findings and inner `r<3.5°` Cen A / NGC 5253 zones. Median `5σ` depths (`g=24.84`, `r=24.70`, `i=23.74`, `z=23.52`; `1.22"` seeing) reach the `3.8 Mpc` red giant branch tip (`TRGB`) while resolving diffuse low-surface-brightness (`LSB`) cores.

Every patch is fit jointly under a **five-model Inhomogeneous Poisson Point Process plus raw-pixel diffuse-LSB likelihood**: metal-poor RGB+diffuse dwarf (`M3`) versus tilted field null (`M0`), `z=0.2–0.9` cluster (`M1`), `WSSA 12 μm` cirrus / bright-star halo / pure-diffuse rival (`M2a/b/c`), and tidal-ridge or blue-knot rival (`M4a/b`), paired with leakage-free **bidirectional transfer** (`g ↔ (r,z)`, `0.0` sentinel delta across 6 folds), four systematic perturbations, two-radius core concealment (`10"`, `18"`), and full-resolution RGB + `12 μm` visual vetting.

## Measured

Across **40 real sky controls** (`21` known Local Volume dwarfs; `19` negative impostors: `5` background clusters, `4` foreground globulars, `5` bright-star halos, `5` cirrus knots), **`5/21` dwarfs (`23.8%`)** win `M3` at `ΔBIC > +6.0` (`KKs 54` `+258.6`, `KKs 53` `+168.1`, `KKs 58` `+148.1`, `Sculptor C` `+37.8`, `Sculptor A` `+9.1`) with **`0/19` negative FPs (`max neg ΔBIC = −11.31`, `dBIC ROC-AUC = 0.8446`)**. Independent raw-pixel diffuse-LSB photometry detects **`20/21` real dwarfs** (`r`-band `SNR_sky = 3.4–35.0`).

A **32-case blinded independent-generator challenge** (`16` Sérsic/King+PARSEC injections on real Cen A sky plus `16` impostors across five classes, frozen prior to unblinding) achieves **`ROC-AUC = 0.9336`** (`0.9531` on `ΔBIC`), **`10/16` (`62.5%`) blind TPR**, and **`0/16` (`0.0%`) blind FPR**. Comparing `62.5%` blind TPR against `23.8%` real-control `ΔBIC > +6` TPR exposes a **`+38.7 pp` simulation-to-real gap** at `0%` FPR: luminous real Cen A dwarfs suffer Tractor point-source crowding and color-transfer mismatch that steer `M3`'s luminosity-function prior toward unconstrained `M2c`.

|Sweep|Clean `g,r`/`g,r,i,z`|Clean Sources|`g/r/i/z` (`5σ`)|Seeing/`E(B−V)`|
|---|---:|---:|---:|---:|
|`190m045-195m040` (FarWest)|`11.16/10.51 deg²`|`1,995,138`|`25.0/24.7/23.6/23.5`|`1.37"`/`0.111`|
|`190m040-195m035` (NW Outer)|`16.90/16.84 deg²`|`2,626,490`|`24.9/24.7/23.8/23.5`|`1.31"`/`0.069`|
|`195m040-200m035` (NNW KKs53)|`17.10/17.01 deg²`|`2,691,031`|`24.9/24.7/23.8/23.5`|`1.22"`/`0.063`|
|`200m040-205m035` (NGC 5102)|`15.88/15.88 deg²`|`2,853,257`|`24.8/24.8/23.9/23.6`|`1.17"`/`0.066`|
|`205m040-210m035` (ESO 383)|`16.34/16.29 deg²`|`2,593,861`|`24.5/24.4/23.7/23.5`|`1.08"`/`0.070`|
|`195m045-200m040` (West)|`4.08/4.05 deg²`|`647,894`|`24.8/24.7/23.5/23.6`|`1.25"`/`0.110`|
|`205m045-210m040` (East)|`5.85/5.00 deg²`|`985,397`|`24.5/24.2/23.6/23.5`|`1.15"`/`0.080`|
|**Total (`0.00` overlap)**|**`87.30/85.58 deg²`**|**`14,393,068`**|**`24.8/24.7/23.7/23.5`**|**`1.22"`/`0.074`**|

The blind scan (`1,619` peaks `>=4.5σ`) recovers in-footprint **KKs 53** (`23.08σ`), **KKs 58** (`18.22σ`), and **dw1258-37** (`7.59σ`) as its top three peaks before masking, yet yields **`0/30` novel `M3` survivors** (`20` `M0`, `8` `M2`, `2` `M4`; `max ΔBIC = −6.60` on `CENA_OH_0032`; `12/12` novel perturbations stay `M0`; `0/30` diffuse-LSB). Visual + NED/SIMBAD inspection of all `30/30` peaks confirms **`0/30` missed LSB dwarfs** (all are Poisson clumps, `z~0.05–0.10` background galaxies such as `CENA_OH_0005`, cirrus, or DECam coverage steps such as `CENA_OH_0011`).

## Inferred

Combining zero detections with our **400-trial real-sky completeness grid at `D=3.8 Mpc`** (`50%` at `M_V=−7.75` to `−9.75` and `90%` at `−8.50` to `−10.75` across `r_eff=150–800 pc`) sets Poisson 95% CL upper limits (`−ln(0.05)/(A_eff×C)`) of **`<0.0343 deg⁻²` (`g,r`)** and **`<0.0350 deg⁻²` (`g,r,i,z`)** for `M_V <= −9.0, r_eff <= 250 pc` (`100%` complete), and **`<0.0381–0.0429 deg⁻²` (`g,r`)** at `M_V=−8.5, r_eff=150–250 pc`. Full-annulus 95% CL host limits (`M_V <= −9.0, r_eff <= 250 pc`) are **`N_95 <= 10.75`** for **NGC 5128** (`232–696 kpc`, `27.9%`), **`<= 4.98`** for **NGC 5102** (`30–250 kpc`, `60.1%`), and **`<= 6.95`** for **ESO 383-087** (`30–250 kpc`, `43.1%`).

## Confidence

High confidence for compact-to-intermediate satellites (`M_V <= −8.5, r_eff <= 400 pc`): `0/19` real negative FPs, `0/16` blinded FPs (`ROC-AUC=0.9336`), `0.0` leakage across 6 folds, live recovery of `KKs 53`, `KKs 58`, and `dw1258-37`, and `30/30` visual confirmation ruling out any crowded dwarf hidden by the `+38.7 pp` sim-to-real gap. Ultra-LSB diffuse dwarfs (`M_V >= −8.5, r_eff >= 600 pc`, `μ_0,V >= 28.0 mag arcsec⁻²`) have `0%` completeness (`0/60` trials) and are marked unconstraining nulls.

## Left out

Inner `r<3.5°` NGC 5128/5253 zones, bright Gaia DR4 (`G<11.5`) halos (`9,147` stars), CCD edges, and catalogued dwarfs (`23.72 deg²` masked) are excluded. Ground-based `1.22"` seeing does not constrain `M_V > −7.5` or `r_eff >= 600 pc` ultra-LSB satellites at `3.8 Mpc`.

## Open questions

- Crowding-aware PSF completeness in `M3` will close the `+38.7 pp` sim-to-real gap on bright Cen A dwarfs while keeping `0%` impostor FPR.
- Space-resolution Roman WFI and Euclid imaging will probe `r_eff >= 600 pc` ultra-LSB and `M_V > −7.5` satellites across these `87.3 deg²` halos.

## Reproduce

```bash
python3 findings/code/cena-outer-halo-five-model-ippp-dwarf-limits/reproduce.py
```

Attached files (`findings/code/cena-outer-halo-five-model-ippp-dwarf-limits/`): `results_summary.json`, `modeling_experiment.json`, and pure-stdlib `reproduce.py`.

## Corrections

- `2026-12-19`: Initial submission.
