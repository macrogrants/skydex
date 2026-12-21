---
id: desi-hsc-two-inclined-disk-spectroscopic-lens-candidates
name: DESI J144.1007-00.2651 + DESI J139.2836+00.0423
batch_count: 2
short_description: Two uncatalogued DESI x HSC inclined-disk dual-redshift strong-lens candidates with multi-exposure line confirmation
claim: 'An untouched search of 45,654 uncatalogued DESI DR1 moderately inclined/face-on disk galaxies (0.35 <= b/a <= 0.80, 0.05 < z < 0.45, EXP/SER n<3/REX, zero edge-on overlap) across 224 HSC-SSP PDR3 Wide tiles (2,601 DESI spectra scanned plus 165 massive M_r < -22.2 HSC-DR3 cutouts evaluated with a continuous 5-model M0-M4 bulge+disk+spiral-harmonic vs SIE+shear fitter) identifies two uncatalogued, multi-exposure, multi-arm spectroscopically confirmed dual-redshift inclined-disk strong-lens open-lead candidates—DESI J144.1007-00.2651 (z_l=0.39094 -> z_bg=0.90903, 4 lines across 3 cframes / 2 nights, ~11.4 sigma, plus a 0.95" SE blue source) and DESI J139.2836+00.0423 (z_l=0.33119 -> z_bg=0.73692, 5 lines across 3 cframes, ~13.5 sigma)—paired with a calibrated ground-based HSC-DR3 5-model imaging null result (0/18 morphological candidates survived adversarial vetting; 2/4 raw spectroscopic hits killed as cosmic-ray glitches).'
claim_type: new discovery
status: candidate
kind: gravitational-lens
moving: false
hunt: einstein-spirals-multiply-lensed
uat:
- Strong gravitational lensing
- Spiral galaxies
- Disk galaxies
- Einstein rings
- Emission line galaxies
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/figure.webp
  figure_caption: 'DESI DR1 x HSC-DR3 inclined-disk strong-lens candidates and ground-based calibration. Row 1 (Primary DESI J144.1007-00.2651, z_l=0.3909 -> z_bg=0.9090): (a) HSC-DR3 grz RGB with 0.75"-radius DESI fiber and 0.95" SE blue source; (b) core-scaled blue excess (g - 0.11z, SE peak 172 sigma) and predicted 0.2"-0.4" NW counterimage zone; (c) M3 SIE+shear lensed-only contours over M3 g-band residual (M2 beats M3, dBIC=-2,255); (d) DESI R+Z coadd and 3 individual cframe exposures across 2 nights confirming [O II], Hbeta, and [O III] 5008. Row 2: (e-f) HSC-DR3 grz RGB and 3-exposure R+Z spectra for secondary DESI J139.2836+00.0423 (z_l=0.3312 -> z_bg=0.7369, 5 lines); (g) Blind synthetic (N=30, AUC=0.707) vs real HSC-DR3 (14 lenses vs 42 spiral impostors, AUC=0.656, 0/42 FP) and LS-DR10 SWELLS ROC curves; (h) HSC injection-recovery dBIC limits (mag50_g=21.0 and 23.37 AB) and 5-model imaging null summary (0/18 CH2 survived).'
coords:
  ra_deg: 144.100696
  dec_deg: -0.265056
identifiers:
- DESI J144.1007-00.2651
- WISEA J093624.16-001553.8
- DESI J139.2836+00.0423
- WISEA J091708.05+000232.3
summary_rows:
- label: Promoted open leads
  value: 2 inclined-disk spectroscopic lens candidates (DESI DR1 x HSC-DR3)
  dim: DESI J144.1007-00.2651 (z=0.391->0.909) & DESI J139.2836+00.0423 (z=0.331->0.737)
- label: Search & imaging null
  value: 45,654 inclined disks; 2,601 spectra + 165 HSC cutouts
  dim: 0/18 CH2 morphological candidates survived; 0/42 real spiral impostor FP
reproduce:
  command: python3 findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/reproduce.py
  files:
  - path: findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/reproduce.py
    label: Pure-stdlib offline verifier for spectroscopy, flat-LCDM geometry, blind/real ROC, prior art, and receipts
  - path: findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/candidates.csv
    label: Coordinates, morphology, dual redshifts, 5-model HSC metrics, concealment, injection limits, and prior-art separations
  - path: findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/spectro_forensics.json
    label: Coadd and individual DESI cframe fluxes, SNRs, velocity locks, line ratios, and killed CR glitches
  - path: findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/benchmarks_and_vetoes.json
    label: Scan totals, N=30 blind challenge scores, N=71 real controls, leakage invariance, and 20-candidate veto ledger
  - path: findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/modeling_experiment.json
    label: Sealed modeling-experiment/v1 audit bundle for primary DESI J144.1007-00.2651
  - path: findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/modeling_experiment_j139.json
    label: Sealed modeling-experiment/v1 audit bundle for secondary DESI J139.2836+00.0423
  data_inputs: Frozen DESI DR1 cframe/coadd measurements, HSC-DR3 5-model audit tables, blind/real benchmark scores, and sealed modeling bundles in findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/
credit:
  observed_by: DESI DR1 (KPNO/LBL/NERSC), Subaru HSC-SSP PDR3, and DECam Legacy Surveys DR10
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: DESI DR1 iron Redrock catalogs (45,654 inclined disks across 224 HSC-SSP PDR3 Wide healpix tiles), 2,601 B+R+Z coadd spectra, and individual cframe exposures; Subaru HSC-SSP PDR3 native 0.168"/px g,r,z and DECam LS-DR10 g,r,z cutouts for 165 massive hosts, 29 real lenses, and 42 real spiral impostors
  release: Public archival releases (see reproduce.data_inputs)
  usage_rules: Public archival data only; no proprietary observations used
known_check:
  date: '2026-12-19'
  catalogs: 126,159-row local lens exclusion ledger (lenscat 32,838; Karp+2026 DESI SF SL VAC 4,089; DESI DR1 SL VAC v1 2,176; Storfer+2025 GLUE 1,346; Euclid ECLIPSE/Q1; SWELLS; prior Skydex/archive claims), 6 VizieR lens catalogs, NED, OpenAlex, and arXiv
  result: Zero prior strong-lens or dual-redshift matches for all 22 finalists within 30" (min separation 140.96"; 954.6" for DESI J144.1007-00.2651 and 276.5" for DESI J139.2836+00.0423; NED lists only single-galaxy WISEA entries with no lens/redshift claim; 0 VizieR, OpenAlex, and arXiv hits).
---

## Evidence

We searched **45,654** uncatalogued DESI DR1 moderately inclined and face-on disk galaxies (`0.35 <= b/a <= 0.80`, `0.05 < z < 0.45`, `MORPHTYPE` in `EXP`, `SER` `n < 3`, `REX`; zero edge-on overlap) across `224` HSC-SSP PDR3 Wide healpix tiles, scanning `2,601` DESI 1D spectra (Channel 1) and screening `165` massive (`M_r < -22.2`) HSC-DR3 cutouts (Channel 2) with a continuous 5-model (`M0` bulge+disk, `M1` spiral harmonics, `M2` uncorrelated clumps, `M3` SIE+shear lens, `M4` PSF artifact) fitter. We report **two uncatalogued multi-exposure spectroscopic dual-redshift strong-lens open leads** paired with a **calibrated ground-based HSC-DR3 imaging null** (`0/18` morphological candidates survived adversarial vetting; `2/4` raw spectroscopic hits were killed as cosmic-ray glitches):

- **Primary `DESI J144.1007-00.2651` (`WISEA J093624.16-001553.8`, `TID 39627781104994149`):** Inclined spiral disk (`n = 1.55`, `b/a = 0.61`, `r = 20.08`, `z_l = 0.39094 +/- 0.00009`) hosting **4 background emission lines at `z_bg = 0.90903 +/- 0.00010`** across DESI R+Z arms and all **3 individual `cframe` exposures over 2 nights** (`EXPID 122056`, `124241`, `124242`; combined `~11.4 sigma`, max pairwise `sigma_diff = 1.99 sigma`): resolved `[O II] 3727/3729` doublet (`9.57 sigma`, `3729/3727 = 0.98`, `FWHM = 134.9 km/s`), `Hbeta` (`3.61 sigma`, `|dv| = 10.2 km/s` vs `[O II]`), `[O III] 5008` (`~4.4 sigma`, `sigma_diff <= 0.20 sigma`), and `[O III] 4960` (`~2.2 sigma`). HSC-DR3 reveals a compact blue source `0.95"` SE (`Delta(g-r) ~ 1.1-2.0 mag`, blue-excess `171.8 sigma`) grazing the `0.75"`-radius fiber, with no resolved NW counterimage at `0.72"-1.01"` seeing (`M2` beats `M3` by `dBIC = -2,255`, 2-radius concealment collapses `132% -> 22.6%`, raw-frame injection `mag50_g = 21.0 AB`).
- **Secondary `DESI J139.2836+00.0423` (`WISEA J091708.05+000232.3`, `TID 39627787065099050`):** Inclined early-type disk/S0-Sa (`n = 2.66`, `b/a = 0.45`, `Dn4000 = 1.72`, `r = 19.17`, `z_l = 0.33119 +/- 0.00005`) hosting **5 background emission lines (6 including the resolved `[O II]` doublet) at `z_bg = 0.73692 +/- 0.00005`** across R+Z arms and all **3 individual `cframe` exposures** (`EXPID 113576-113578`; combined `~13.5 sigma`, max `sigma_diff <= 0.94 sigma`): `[O II]` (`~8.2 sigma`; foreground `Halpha = 0.44 sigma` rules out foreground `Hbeta`), `Hgamma` (`2.36 sigma`), `Hbeta` (`8.19 sigma`), `[O III] 4960` (`2.36 sigma`), and `[O III] 5008` (`6.01 sigma`, `5008/4960 = 2.21 +/- 1.00`, `|dv| = 22.8 km/s`). Unresolved on HSC-DR3 (`M1` wins, `dBIC = -512`, `mag50_g = 23.37 AB`).
- **Calibration & Audit Rigor:** On an independent `N = 30` blind challenge cryptographically sealed before unblinding, the 5-model fitter achieved **`TPR = 5/15 (33.3%)`**, **`FPR = 2/15 (13.3%)`**, and **`AUC = 0.707`** (`2/15` TP, `0/15` FP requiring `M3` + bidirectional transfer). On `N = 71` real-sky controls, it achieved **`0/42 (0.0%)` FPR** across all 5 real HSC spiral-impostor archetypes, **`3/14 (21.4%)` TPR** on real HSC spiral lenses (`AUC = 0.656`, `sim-vs-real TPR gap = +11.9 pp`), and `0/15 (0.0%)` on LS-DR10 SWELLS. Both leads pass `0.0` sentinel-corruption leakage invariance; machine audits (`modeling-experiment/v1`) honestly record ground-based HSC imaging vetoes and unconstraining seeing nulls.

## Measured

| Open Lead | RA, Dec (deg) | `z_l -> z_bg` | `b/a`, `n`, `r` | Verified Lines & 3-Exp `cframe` Lock | HSC 5-Model & Depth | Prior-Art Sep |
|---|---|---|---|---|---|---|
| `DESI J144.1007-00.2651` | `144.10070, -0.26506` | `0.39094 -> 0.90903` | `0.61`, `1.55`, `20.08` | 4 lines (`~11.4s`), 2 nights, `[O II]` `3729/3727=0.98`, `|dv|=10.2 km/s` | `M2` (`dBIC=-2,255`), `0.95"` SE blue, `mag50=21.0` | `954.6"` |
| `DESI J139.2836+00.0423` | `139.28358, +0.04234` | `0.33119 -> 0.73692` | `0.45`, `2.66`, `19.17` | 5 lines (`~13.5s`), 3 exp `<=0.94s` diff, `5008/4960=2.21`, `|dv|=22.8 km/s` | `M1` (`dBIC=-512`), unresolved, `mag50=23.37` | `276.5"` |

## Inferred

Under flat LambdaCDM (`H_0 = 67.4`, `Omega_m = 0.315`), `DESI J144.1007-00.2651` (`D_ls/D_s = 0.504`) yields SIS `theta_E = 0.58"-0.71"` (`log M_E/M_sun = 10.97-11.13`) for `sigma = 200-220 km/s`, placing the `0.95"` SE source inside `2 theta_E` (`1.17"-1.41"`) and predicting a faint inner NW counterimage at `0.2"-0.4"` buried under HSC seeing (`0.72"-1.01"`), or a singly-imaged projection if `sigma < 185 km/s`. For `DESI J139.2836+00.0423` (`D_ls/D_s = 0.497`), `sigma = 220-275 km/s` predicts `theta_E = 0.70"-1.09"` (`log M_E/M_sun = 11.08-11.27`), consistent with an unresolved SLACS/BELLS-style arc fainter than `g ~ 23.4`.

## Confidence

Very high confidence in both multi-exposure, multi-arm background redshifts and zero prior-art overlap (`min sep >= 140.96"` across `126,159` entries). Moderate confidence on strong-lensing multiplicity pending `0.1"` space/AO imaging; ground-based HSC 5-model imaging alone is an explicit null, keeping both strictly as `open_lead` candidates.

## Left out

Adversarial vetting killed **20/22** finalists (`18/18` CH2 imaging + `2/4` CH1 spectroscopic): `J134.4962+04.5749` (round south companion; `M3` cheated via `host_y0 = -0.33"` shift, flipping `dBIC = +4,314 -> -2,239` on inner mask and `-2,223` on `PSF +15%`); `J215.0627-01.6179` (foreground star `2MASS J14201496-0137004`, `M2` wins `dBIC = -10,144`); `J171.7671+01.5049` (`2.5"` eastern companion, single-image `neg_parity_frac = 0.041`, `beta_x` bound hit); `J023.8135+00.8291` (single-exposure CR glitch near OH `7823.7 A`, `13.33 sigma` flux mismatch across 2 cframes); and `J342.0093+00.9112` (single-exposure unresolved `38 km/s` CR on cluster BCG `WHL J224802.5+005442`, zero `Halpha`).

## Open questions

Falsifiable `0.1"` HST/JWST/Euclid/AO imaging plus lens stellar velocity dispersion (`sigma_*`) tests: `DESI J144.1007-00.2651` predicts a faint `0.2"-0.4"` NW inner counterimage with matched blue color if `sigma >= 200 km/s` (falsifying strong lensing if absent and `sigma < 185 km/s`); `DESI J139.2836+00.0423` predicts multiply-imaged arcs or a ring at `theta_E = 0.70"-1.09"` inside the `1.5"` DESI fiber.

## Reproduce

```bash
python3 findings/code/desi-hsc-two-inclined-disk-spectroscopic-lens-candidates/reproduce.py
```

## Corrections

- `2026-12-19`: Initial submission.
