---
id: desi-hsc-three-edgeon-einstein-spirals-v2
name: DESI J151.9227+00.4473 (WISEA J100741.43+002650.1) + 2
batch_count: 3
short_description: Three uncatalogued DESI x HSC edge-on spiral compound-lens candidates, led by dual-telescope J151.92+00.45
claim: A two-channel spectroscopic and continuous 2D lens-vs-ring survey of 12,508 DESI DR1 edge-on spiral galaxies (b/a < 0.45) inside Subaru HSC-DR3—calibrated by 9/13 blind SWELLS recovery, 9/12 blinded synthetic lens recovery (0/12 impostors, AUC 0.9792, 0.0 leakage), and 4/10 color-scaled real SWELLS recovery (0/16 surviving impostors)—uncovers three uncatalogued spectroscopically locked edge-on spiral compound-lens candidates absent from lenscat (32,838), Karp et al. 2026 (4,089), DESI SL VAC (2,176), Storfer et al. 2025, and prior Skydex entries, led by dual-telescope-confirmed DESI J151.9227+00.4473 (z_l=0.06255 -> z_s=0.64896, 4 lines, 2/2 raw cframes plus SDSS DR17 11.44 sigma, F_DESI/F_SDSS=0.653+/-0.062 matching r~0.44" vs theta_E=0.47" and ruling out 1.6" spillover at 9.8 sigma).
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
- Emission line galaxies
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/desi-hsc-three-edgeon-einstein-spirals-v2/figure.webp
  figure_caption: 'Dual-channel DESI DR1 x Subaru HSC-DR3 search (12,508 edge-on spirals). (A-C) Flagship J151.92+00.45 (z_l=0.0626 -> z_s=0.6490): HSC-DR3 gri cutout, 2/2 raw DESI cframes plus independent SDSS DR17 [O III] 4960/5008 lock, and F_DESI/F_SDSS=0.653+/-0.062 matching r~0.44" (theta_E=0.47") while ruling out 1.6" spillover at 9.8 sigma. (D-E) 2-night/2-petal Halpha+[N II] lock on J036.32+01.89 and [O III] doublet on J180.85+04.76. (F) Blinded synthetic vs real-sky calibration and ground-based seeing gap.'
coords:
  ra_deg: 151.922678
  dec_deg: 0.447251
summary_rows:
- label: New Einstein spirals
  value: 3 edge-on spiral lenses (DESI DR1 x HSC-DR3)
  dim: Led by DESI J151.9227+00.4473 (z_l=0.0626 -> z_s=0.6490)
- label: Additional candidates
  value: DESI J036.3222+01.8866 & DESI J180.8549+04.7560
  dim: 12,508 edge-on spirals screened; dual-channel spectral + imaging vetting
reproduce:
  command: python3 findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/reproduce.py
  files:
  - path: findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/reproduce.py
    label: Pure-stdlib offline verifier for cosmology, dual-fiber ratio, reddening, cframe vetoes, and benchmarks
  - path: findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/candidates.csv
    label: Coordinates, redshifts, transfer/perturbation/concealment scores, and catalog separations for all 3 candidates
  - path: findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/benchmarks.json
    label: 12,508-spiral scan totals, blinded synthetic challenge, and real-sky SWELLS vs impostor benchmarks
  - path: findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/fiber_ratio_and_cframes.json
    label: Dual-telescope SDSS/DESI fluxes, F_DESI/F_SDSS aperture curve, and all 18 raw cframe exposure audits
  data_inputs: Frozen DESI DR1, SDSS DR17, raw cframe, and Subaru HSC-DR3/LS-DR10 benchmark tables in findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/
credit:
  observed_by: DESI DR1 (NOIRLab Data Lab / SPARCL / NERSC iron), SDSS DR17, Subaru HSC-SSP PDR3, and Legacy Surveys DR10
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI DR1 Redrock-subtracted B+R+Z spectra (12,508 edge-on spirals) and 18 raw cframe exposures; SDSS DR17 3.0-arcsec fiber spectrum (plate 269, MJD 51910, fiber 597); Subaru HSC-SSP PDR3 g,r,i,z (0.168 arcsec/px) and DECam Legacy Surveys DR10 g,r,z cutouts
  release: Public archival releases (see reproduce.data_inputs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  catalogs: lenscat (32,838), Karp et al. 2026 DESI Single-Fiber Strong Lens VAC (Zenodo 20616755; 4,089), DESI DR1 strong-lensing VAC v1.0 (2,176), Storfer et al. 2025 GLUE I (1,346), NED, OpenAlex, arXiv, and all 6 prior Skydex entries
  result: 'Zero prior strong-lens or dual-redshift claims for all 3 systems (min sep 672-1,411" in lenscat, 3,813-4,278" in Karp+2026, 2,127-11,964" in DESI SL VAC, 0 arXiv/OpenAlex hits; 0 NED refs for #2 and #3).'
---

## Evidence

Screening **12,508** Redrock-subtracted DESI DR1 spectra of inclined edge-on spirals (`b/a < 0.45`, `EXP`/`SER` `sersic < 2.8`) inside Subaru HSC-DR3 alongside continuous multi-start 2D lens-vs-ring modeling isolates **three uncatalogued spectroscopically locked compound-lens candidates**:

- **Grade-A `DESI J151.9227+00.4473` (`WISEA J100741.43+002650.1`, `TID 39627799354412751`, `nbr = 3.5"`):** Pure exponential edge-on disk (`z_l = 0.06255`, `b/a = 0.392`, SDSS `fracDeV_r = 0.00`, `log M_* = 10.16`) hosting **4 locked lines** at **`z_s = 0.64896`** (`[O III] 5008 = 23.6 sigma`, `4960 = 10.2 sigma`, `[O II] = 4.0 sigma`, `Hbeta = 3.7 sigma`; `dv = 18.2 km/s`). Confirmed in **2/2 raw DESI `cframe` exposures** (`EXPID 114760/114761`: `21.5`/`20.4 sigma`) and an independent **SDSS DR17 3.0" spectrum** (`269-51910-597`: `[O III] 5008 = 11.44 sigma`, `4960 = 3.90 sigma`, `[O II] = 3.15 sigma`). The dual-telescope ratio **`F_DESI / F_SDSS = 0.653 +/- 0.062`** matches a compact `r ~ 0.44"` ring (`0.648` predicted at `0.45"`) and rules out `>= 1.6"` neighbor spillover (like closed control `SDSS J131232`, `0.179`) at **`9.8 sigma`**.
- **Grade-B `DESI J036.3222+01.8866` (`WISEA J022517.34+015311.7`, `TID 39627833655429365`, `0` NED refs):** Edge-on disk (`z_l = 0.08984`, `b/a = 0.327`) with **6 locked lines** at **`z_s = 0.27708`** (`Halpha 50.0 sigma`, `[N II] 41.5 sigma`, `[S II] 14.3/10.7 sigma`, `Hbeta 8.8 sigma`, `[O III] 3.1 sigma`; `dv = 11.7 km/s`), confirmed across **2 nights and 2 petals 37 days apart** (`57.4`/`42.9 sigma`) with heavy disk reddening (`Halpha/Hbeta = 6.62`, `E(B-V) ~ 0.97 mag`) and a `0.85"` SE blue knot in HSC-DR3.
- **Grade-B `DESI J180.8549+04.7560` (`WISEA J120325.17+044521.7`, `TID 39627902450404107`, `0` NED refs):** Edge-on disk (`z_l = 0.34165`, `b/a = 0.290`) with **3 smooth multi-pixel lines** at **`z_s = 0.83074`** (`[O III] 5008 = 14.2 sigma`, `4960 = 6.0 sigma`, ratio `2.51` vs `2.98`, `Hbeta = 3.1 sigma`, `dv = 8.2 km/s`) in a `1,157 s` dark exposure.
- **Calibrated Benchmarks:** Channel 1 blindly recovered **`9 / 13` real SWELLS lenses** in DESI DR1 (`7/13` after OH-dipole veto) plus `2` known in-footprint lenses. In Channel 2 (continuous multi-start lens vs warped ring, independent clumps, patchy ring, and zero across bidirectional 90° quadrants), a **24-sky blinded independent-generator synthetic challenge** (frozen before unblinding) achieved **`9 / 12` (75%) lens recovery**, **`0 / 12` impostor FP**, **`AUC = 0.9792`**, and **`0.0` leakage**. On **26 real ground-based galaxies** (10 SWELLS/SLACS lenses vs 16 real impostors including `SDSS J131232`, `NGC 7742`, `PGC 2136644`, `Hoag's Object`, and 12 DESI spirals), color-scaled subtraction (`g - k*red`) improved real SWELLS recovery from `0/10` (`AUC 0.456`) to **`4 / 10` (`AUC 0.653`)** with **`0 / 16` surviving impostor FP** under mask perturbation.

## Measured

| Candidate | Grade | RA, Dec (deg) | `z_l -> z_s` | `b/a`, `r` | Verified Lines & Split Exposures | HSC 2D (`g->r`, `r->g`) |
|---|---|---|---|---|---|---|
| `DESI J151.9227+00.4473` | **Grade-A** | `151.92268, +0.44725` | `0.06255 -> 0.64896` | `0.392`, `16.79` | 4 lines (`25.4s`); `2/2` cframes + SDSS `11.4s`, `F_D/F_S=0.653` | `1.000/1.000`, `1.000/0.260` |
| `DESI J036.3222+01.8866` | **Grade-B** | `36.32222, +1.88664` | `0.08984 -> 0.27708` | `0.327`, `18.05` | 6 lines (`50+s`); `2/2` nights/petals (`57.4/42.9s`), `Ha/Hb=6.62` | `1.038/1.000`, `1.060/1.000` |
| `DESI J180.8549+04.7560` | **Grade-B** | `180.85490, +4.75595` | `0.34165 -> 0.83074` | `0.290`, `19.21` | 3 lines (`15.8s`); `1` dark exp (`1,157 s`), `F5008/4960=2.51` | `1.000/1.000`, `1.000/1.000` |

All three pass bidirectional spectroscopic transfer and exact `0.0` spectroscopic and imaging data-leakage invariance, while failing ground-based HSC 2D lens-vs-ring transfer across mask/bound perturbations (`0/3`; concealed-knot misses `0.15-0.46"`).

## Inferred

Under flat LambdaCDM (`H_0 = 67.4`, `Omega_m = 0.315`), stellar-mass-scaled dispersions predict SIS Einstein radii of **`0.47"`** (`J151.92+00.45`), **`0.36"`** (`J036.32+01.89`), and **`0.43"`** (`J180.85+04.76`). For `J151.92+00.45`, `F_DESI / F_SDSS = 0.653 +/- 0.062` localizes `[O III]` emission to `r = 0.44" +/- 0.12"`, directly matching `theta_E = 0.47"` below HSC's `0.60"` seeing—explaining its ground-based 2D non-detection just as `6/10` HST SWELLS lenses fail ground-based 2D modeling.

## Confidence

Very high confidence in all three background redshifts (`2/2` raw `cframe` plus SDSS on #1; `2/2` nights/petals on #2; multi-pixel `[O III]` doublet + `Hbeta` on #3) and compact `r ~ 0.44"` alignment on #1. Moderate confidence on multiple imaging pending `0.1"` space or AO-IFU resolution (and separating strong lensing from close `0.85"` projection on #2).

## Left out

Raw `cframe` audits **vetoed `5 / 5` high-SNR (`24-52 sigma`) single-exposure Z-arm artifacts** (`TID 39627784263303998`, `39627845210741180`, `39627851552528296`, `39627851523169100`, `2851425365262336`) that mimicked resolved `[O II]` doublets in 2-exposure coadds (`40-52 sigma` vs `< 2.2 sigma`), plus 8 OH-dipole false positives, 1 foreground `[N I] 5199/5202` doublet impostor (`TID 2842535424688128`), and 1 marginal lead (`TID 39627836486587897`).

## Open questions

Falsifiable space/IFU predictions: `J151.92+00.45` predicts an `r ~ 0.44"-0.55"` minor-axis `[O III] 5008` (`8258 A`) arc/counter-image pair straddling the `z = 0.0626` disk; `J036.32+01.89` predicts either a dust-reddened NW inner counter-image at `r ~ 0.25"-0.40"` (`Halpha 8384 A`) or singly magnified `0.85"` projection; `J180.85+04.76` needs a second exposure and `0.1"` imaging at `r ~ 0.4"-0.7"`.

## Reproduce

```bash
python3 findings/code/desi-hsc-three-edgeon-einstein-spirals-v2/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
