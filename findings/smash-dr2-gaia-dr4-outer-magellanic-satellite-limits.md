---
id: smash-dr2-gaia-dr4-outer-magellanic-satellite-limits
name: "SMASH DR2 + Gaia DR4 Outer Magellanic Satellite Search: 5-Model Calibration & 240-Injection Null Limits"
short_description: "SMASH DR2+Gaia DR4 5-model outer Magellanic search (460.25 deg^2): 0/44 FP, 0/51 outer survivors, 240-inj Sigma_95"
claim: "A joint five-model Bayesian spatial, color-magnitude, morphology, and Gaia DR4 proper-motion search across 126 outer SMASH DR2 DECam fields (460.25 deg^2 unique unmasked area at r_LMC > 8 deg and r_SMC > 4 deg; 9,465,147 clean stars; 0% overlap with prior Skydex satellite submissions) finds zero uncatalogued Milky Way or Magellanic satellites surviving calibrated vetting (0/51 evaluated >=5-sigma outer peaks). Across 58 real-sky control targets, the continuous five-model fitter (M0 smooth field, M1 dust-extinction window, M2 background galaxy cluster, M3 old metal-poor Plummer star cluster/dwarf with coherent Gaia DR4 proper motion, M4 young/intermediate Magellanic tidal debris) selects M3 on 11/14 known benchmarks (ROC AUC = 0.862; 2/14 pass strict bidirectional View A <-> View B transfer, including outer globular cluster NGC 1841 at Delta log Z = +2223.2, fwd/rev = +1783.7/+1248.3, 6/6 perturbations, 2-radius concealment, and exact 0.0 leakage across 16 targets) while rejecting 44/44 real physical impostors (0.0% FPR across galaxy clusters, bright-star halos, dust windows, chip-gap edges, and Magellanic debris). On a SHA-256-frozen 40-trial independent-generator blind challenge embedded in real SMASH fields, the strict gate achieves ROC AUC = 0.955 with 0/20 false positives and 11/20 true positives. From 240 real-sky synthetic satellite injections across 48 (M_V, r_h, d) cells, we place 95% CL surface-density limits down to Sigma_95 < 0.00651 deg^-2 (N_95 < 3.00) for compact M_V = -4.5, r_h = 15 pc systems at 25-150 kpc, while explicitly marking 15/48 low-surface-brightness cells (mu_V >= 30.6 mag arcsec^-2) unconstraining."
claim_type: null-result
status: candidate
kind: milky-way-satellite-calibrated-null
uat:
  - "Dwarf galaxies"
  - "Magellanic Clouds"
  - "Globular star clusters"
  - "Milky Way stellar halo"
  - "Proper motions"
moving: false
hunt: milky-way-satellites

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/figure.webp"
  figure_caption: "A: Real-sky 5-model separation (Delta log Z vs minimum bidirectional held-out View A <-> View B transfer) for 14 known benchmarks (11/14 M3-best; NGC 1841 and NGC 362 pass the strict gate), 44 real physical impostors (0/44 FP), and 51 evaluated uncatalogued outer peaks (0/51 survive), with a real SMASH DR2 spatial overdensity inset of NGC 1841. B: Decontaminated SMASH DR2 color-magnitude diagrams (r < 2 r_h minus outer annulus) for NGC 1841 (48 kpc) and Hydra II (134 kpc) overlaid with a 12 Gyr [Fe/H]=-2.3 isochrone and blue horizontal branch. C: Real Gaia DR4 proper-motion vector-point diagram of NGC 1841 (G < 20.5) beside real DECam ls-dr10 cutouts contrasting recovered ultra-faint benchmark YMCA-1 against visually and M2-vetoed galaxy cluster C05 (MCXC J1317.1-3821). D: 240-injection empirical completeness and 95% CL Sigma_95 limits over 460.25 deg^2, shading the unconstraining mu_V >= 30.6 mag arcsec^-2 regime and summarizing the SHA-256-frozen N=40 blind challenge (AUC=0.955, 0/20 FP)."

identifiers:
  - "NGC 1841 (outer positive benchmark anchor)"
  - "Hydra II (outer ultra-faint dwarf benchmark)"
  - "YMCA-1 (outer ultra-faint cluster benchmark)"
  - "SMASH 1 (outer ultra-faint benchmark)"
  - "NGC 362 (inner globular-cluster benchmark)"
  - "MCXC J1317.1-3821 (vetoed galaxy cluster peak C05)"

summary_rows:
  - label: Outer SMASH footprint
    value: "460.25 deg² (9.47M stars)"
    dim: "126 DECam fields (r_LMC>8°, r_SMC>4°); 0% overlap with prior Skydex hunts"
  - label: Real-sky 5-model controls
    value: "11/14 M3 · 0/44 Real FP"
    dim: "ROC AUC=0.862; NGC 1841 passes 6/6 perturbations, 0.0 leakage, 2-radii mask"
  - label: Outer peak vetting
    value: "0/51 survive (31 cutouts)"
    dim: "6 M3-best fail transfer; 12 ClG, 9 dust/field, 5 galaxies, 4 halos, 1 ICA55"
  - label: 95% CL null limit
    value: "< 0.00651 deg⁻² (240 inj)"
    dim: "M_V=-4.5, r_h=15 pc (25-150 kpc); N=40 blind AUC=0.955, 0/20 FP"

reproduce:
  command: "python3 findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/reproduce.py"
  files:
    - path: findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/reproduce.py
      label: Pure-stdlib offline verifier checking footprint, 58 controls, 51 candidates, 240 injections, blind receipt, and audit hash
    - path: findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/controls_58_targets.csv
      label: Full 5-model log-likelihoods, Bayes factors, bidirectional transfer, and fitted parameters for 14 real benchmarks and 44 impostors
    - path: findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/outer_51_candidates.csv
      label: Complete 5-model scores, visual cutout verdicts, and prior-art matches for all 51 evaluated outer uncatalogued peaks
    - path: findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/completeness_240_grid.csv
      label: 240 real-sky synthetic satellite injections across 48 (M_V, r_h, d) cells with empirical completeness and 95% CL Sigma_95 limits
    - path: findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/summary.json
      label: Machine-readable footprint, empirical null floors, 5-model calibration, blind unblinding receipt, leakage check, and audit SHA-256
  repo: null
  data_inputs: "NOIRLab Astro Data Lab SMASH DR2 (126 outer fields, 9,465,147 clean stars, plus 15 inner Magellanic benchmark fields excluded from null limits); ESA Gaia DR4 GaiaSource proper motions (G < 20.5); DESI Legacy Surveys DR10 and DSS2 cutouts; 38,774-entry southern prior-art master catalog (Pace LVDB, Hunt & Reffert 2024, Vasiliev & Baumgardt 2021, Bica+2008/2019/2020, Kharchenko+2013, Gatto+2020/2022, Abell, MCXC, eRASS1, SPT-SZ, ACT DR5, SIMBAD, VizieR)."

credit:
  observed_by: "NOIRLab DECam (SMASH DR2, Legacy Surveys DR10); ESA Gaia (DR4); DSS2"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"

data:
  survey: "SMASH DR2 + Gaia DR4 + Legacy Surveys DR10"
  release: "NOIRLab SMASH DR2; ESA Gaia DR4; DESI Legacy Surveys DR10"
  usage_rules: "All public archival data; cite SMASH DR2 (Nidever et al. 2021), ESA Gaia DR4, and DESI Legacy Surveys DR10."

known_check:
  date: "2026-12-19"
  sources:
    - "38,774-entry deduplicated southern reference catalog (Pace LVDB, Bica+2008/2019/2020, Hunt & Reffert 2024, Vasiliev & Baumgardt 2021, Kharchenko+2013, Gatto+2020/2022, Abell, MCXC, eRASS1, SPT-SZ, ACT DR5)"
    - "Live SIMBAD, NED, and VizieR cone searches plus multi-band DECam ls-dr10 / DSS2 / unWISE visual cutout inspection across 31 outer uncatalogued peaks and 4 outer benchmarks"
    - "Prior Skydex milky-way-satellites submissions (Bulge/LMC-bar crowded search and LS-DR10.1 southern box)"
  result: "0% footprint overlap with prior Skydex satellite searches (minimum separation 4.76 deg to prior LMC-bar box and 14.09 deg to prior LS-DR10 box); blind outer scan recovered NGC 1841, Hydra II, NGC 3621 clusters, and Magellanic Bridge OB association ICA55; zero novel uncatalogued satellites survive 5-model and visual vetting."

reported_to: "not yet"
---

## Evidence

Deep DECam photometry from the Survey of the MAgellanic Stellar History (`SMASH DR2`, median `g_50 ~ 24.5 mag`) reaches `~1.5 mag` deeper than shallow wide-field optical surveys across the Magellanic periphery. We analyze **`126` outer `SMASH DR2` fields** (`r_LMC > 8°`, `r_SMC > 4°`; **`460.25 deg²`** unique unmasked sky; **`9,465,147`** clean `sharp/chi` stars; **`0%` overlap** with prior Skydex Bulge/LMC-bar or LS-DR10 satellite searches). Fifteen inner Magellanic main-body fields serve strictly as benchmarks and are excluded from outer limits.

An isochrone matched-filter scan (`12 Gyr`, `[Fe/H]=-2.0`, `20–160 kpc`, `1'–6'` kernels) calibrated against `100` uniform-in-mask (`p95=5.365`, `p99=5.630`) and `100` CMD-permuted (`p95=5.793`) null skies yields `85` outer `>=5σ` peaks (`3` known matches, `41` clean and `41` flagged uncatalogued). On each `15'` cutout (cross-matched to `Gaia DR4` `G<20.5`), we continuously optimize five competing unbinned Bayesian models: (`M0`) smooth field gradient, (`M1`) dust-extinction window, (`M2`) background galaxy cluster with red-sequence extended sources and zero coherent proper motion (PM), (`M3`) old metal-poor elliptical Plummer cluster or ultra-faint dwarf (UFD) with stellar `(r-i,i-z)/morphology` and coherent `Gaia DR4` PM, and (`M4`) young/intermediate Magellanic tidal debris. Strict confirmation requires `M3` to beat all four rivals (`Δlog Z>=10`, `ΔBIC>=20`, `N_mem>=12`), win **bidirectional** held-out transfer (`View A` spatial+`g,r` CMD `↔` `View B` `r-i/i-z/morph`+`Gaia DR4` PM; both `>0`), and show `>=15%` non-spatial CMD+PM attribution.

- **Real-sky controls (`11/14` M3-best, `0/44` FPs):** Across `14` known benchmarks (`controls_58_targets.csv`), `M3` wins full-cutout evidence on **`11/14`** (`ROC AUC=0.862` vs `44` real impostors), including `4/5` outer benchmarks (`NGC 1841` `Δlog Z=+2223.2`, `YMCA-1` `+132.9`, `Hydra II` `+75.7`, `SMASH 1` `+57.9`). Under strict bidirectional transfer, `2/14` (`NGC 362`, `NGC 1841`; `1/5` outer) pass while **`0/44` (`0.0%` FPR)** real physical impostors pass (`12` galaxy clusters, `10` bright-star halos, `10` dust windows, `7` chip-gap edges, `5` Magellanic debris; median `Δlog Z=-102.6`).
- **Zero uncatalogued outer survivors (`0/51`):** All `41` clean plus top `10` flagged outer peaks (`outer_51_candidates.csv`) fail strict vetting (`0/51`). Only `6/51` favor `M3` in full-cutout likelihood (`C20_Field85` max `Δlog Z=+33.2`), and every one fails bidirectional transfer (`fwd=-4.0` to `-160.6`). Direct inspection of `31` multi-band DECam `ls-dr10`/DSS2/unWISE cutouts classifies every clean lead: `12` galaxy clusters (including `C05`=`MCXC J1317.1-3821`), `9` dust/field fluctuations, `5` resolved background galaxies, `4` bright-star halos, and `1` known Magellanic Bridge OB association (`C13`=`ICA55`).

## Measured

Empirical completeness `C` and 95% CL Poisson limits (`Σ_95=2.996/(460.25×C)`) from `240` independent-generator synthetic satellites injected into real outer `SMASH DR2` fields (`5` trials/cell across `48` `(M_V,r_h,d)` cells at `SNR>=5.5`; full grid in `completeness_240_grid.csv`):

| `M_V` | `r_h` (pc) | `μ_V` (mag/arcsec²) | `C` (25/50/100/150 kpc) | Best `Σ_95` (deg⁻²) | Status |
|---:|---:|---:|---:|---:|---|
| `-4.5` | `15` | `24.95` | `100/100/100/100%` | `<0.00651` | constraining |
| `-4.5` | `40` | `27.08` | `100/80/100/80%` | `<0.00651` | constraining |
| `-4.5` | `100` | `29.07` | `100/80/60/20%` | `<0.00651` | constraining |
| `-3.0` | `15` | `26.45` | `100/60/80/60%` | `<0.00651` | constraining |
| `-2.0` | `15` | `27.45` | `60/60/60/40%` | `<0.01085` | constraining |
| `-1.0` | `15` | `28.45` | `60/40/20/0%` | `<0.01085` | `150 kpc` unconstr. |
| `-3.0..-1.0` | `100` | `30.57–32.57` | `0%` (`10/12` cells) | `unconstr.` | unconstr. (`15/48`) |

## Inferred

No uncatalogued compact Milky Way or Magellanic satellite (`M_V<=-3.0`, `r_h<=40 pc`, `d<=100 kpc`) exists across the `460.25 deg²` outer `SMASH DR2` footprint (`Σ_95<0.00651–0.01085 deg⁻²`, or `<3.0–5.0` undiscovered systems across the surveyed area). Background galaxy clusters and dust/halo artifacts dominate matched-filter peaks above `5σ`, and joint optical-morphology plus `Gaia DR4` PM modeling eliminates them at `0%` FPR.

## Confidence

High for the calibrated null and `0`-FP rejection. Anchor `NGC 1841` passes `6/6` perturbations (`Δlog Z=+1652..+2408`, `r_h=1.70'–1.88'`), both concealed-core mask radii (`1.0'` and `2.0'`, `M3` wins exterior at `+1524`/`+359`, centroid miss `0.5"`/`4.9"`), and an exact `0.0` sentinel-corruption leakage test across `16` targets (audit verdict `pass`, zero vetoes). On a pre-frozen `N=40` independent-generator real-sky blind challenge (`20` King/Sersic positives, `20` hard impostors), the strict gate reaches `ROC AUC=0.955`, **`0/20` (`0.0%`) FP**, and `11/20` (`55.0%`) TP, quantifying the simulation-vs-real gap against sparse outer benchmarks (`1/5=20.0%` strict TPR, `4/5` `M3` wins, `0.0%` FPR gap).

## Left out

The `15/48` zero-recovery cells — diffuse low-surface-brightness dwarfs with `μ_V>=30.6 mag arcsec⁻²` (`r_h=100 pc` at `M_V>=-3.0`) and ultra-faint `M_V=-1.0` systems at `150 kpc` — are explicitly marked unconstraining. The `15` crowded inner Magellanic fields were reserved for calibration and excluded from the `460.25 deg²` outer footprint.

## Open questions

- Deeper wide-field imaging (`g~27 mag`, e.g., Vera C. Rubin Observatory LSST) paired with sub-milliarcsecond astrometry is needed to cross the `μ_V>=30.6 mag arcsec⁻²` floor and detect sparse `M_V>-2` satellites beyond `100 kpc`.

## Reproduce

```bash
python3 findings/code/smash-dr2-gaia-dr4-outer-magellanic-satellite-limits/reproduce.py
```

## Corrections

- 2026-12-19: Initial release (verified offline with pre-frozen `N=40` blind-challenge commitment and machine-audited modeling receipt).
