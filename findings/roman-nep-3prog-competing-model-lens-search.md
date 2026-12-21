---
id: roman-nep-3prog-competing-model-lens-search
name: Calibrated 5-Model Bidirectional Strong-Lens Search in Virgin Roman PID 1012/1015/1042
short_description: '5-model bidirectional lens search across 857 red galaxies in Roman PID 1012/1015/1042: 0 strict lenses, 0/23 neg FPs.'
claim: A calibrated five-model bidirectional strong-lens search over 857 red galaxies in 0.0672 deg^2 of untouched three-program NASA Roman WFI imaging (PID 1012/1015/1042) finds zero strict lenses at 0/23 real-sky and 0/14 blinded hard-impostor FPs (EPL+shear ROC-AUC = 0.796; completeness 28.6% overall, 40.0% at 0.95-1.35 arcsec), setting a 95% CL upper bound of < 111.4 lenses deg^-2 (< 0.87% per deflector).
claim_type: null-result
kind: strong-lensing-search
moving: false
hunt: strong-lenses-roman
uat:
- Strong gravitational lensing
- Einstein rings
- Gravitational lensing shear
- Elliptical galaxies
- Ring galaxies
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/roman-nep-3prog-competing-model-lens-search/figure.webp
  figure_caption: Competing-model strong-lens search across three disjoint NASA Roman WFI NEP commissioning programs (PID 1012, 1015, 1042), showing positive-control recoveries from PID 1060/1061, blinded injection completeness, and the calibrated null limit.
summary_rows:
- label: Roman WFI footprint
  value: 3 NEP commissioning programs (PID 1012, 1015, 1042)
  dim: Competing-model 2D lens vs ring/spiral/clump search
- label: Verdict
  value: Calibrated null (0 new strong lenses)
  dim: Known Roman WFI strong lenses (PID 1060/1061) blindly recovered as positive controls
reproduce:
  command: python3 findings/code/roman-nep-3prog-competing-model-lens-search/reproduce.py
  files:
  - path: findings/code/roman-nep-3prog-competing-model-lens-search/reproduce.py
    label: Pure-stdlib offline verifier checking blinded EPL ROC, control FPR, leakage sentinel, and 95% CL bounds
  - path: findings/code/roman-nep-3prog-competing-model-lens-search/blinded_epl_challenge_28.csv
    label: Blinded N=28 independent-generator (EPL+shear vs hard impostors) challenge results on real Roman LRG noise
  - path: findings/code/roman-nep-3prog-competing-model-lens-search/real_sky_63_targets.csv
    label: All 63 GPU-fitted Roman WFI systems (4 positive controls, 23 real-sky negative controls, 36 top virgin LRGs)
  - path: findings/code/roman-nep-3prog-competing-model-lens-search/validation_and_stress.json
    label: Empirical PSF FWHMs, 7-variant perturbation stress suite, bitwise 0.0 leakage sentinel, and cross-program F158/F106 audits
  data_inputs: STScI Public Roman WFI L3 coadds (PID 1012 F106/F158/F184, PID 1015 F087/F129/F158, PID 1042 F062/F146/F184; benchmarks PID 1060/1061); lenscat; Euclid Q1 and DR1 ECLIPSE catalogs.
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope WFI (STScI/MAST public commissioning PID 1012, 1015, 1042; benchmark controls PID 1060, 1061)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: NASA Roman WFI Commissioning (PID 1012, 1015, 1042)
  release: STScI/MAST Public Roman L3 S3 Archive (Dec 2026)
  usage_rules: Public NASA/STScI archival data release
known_check:
  date: '2026-12-19'
  sources:
  - All 13 prior Skydex strong-lenses-roman submissions (nearest 8.73 deg away)
  - lenscat (32,838 known strong lenses, 30 arcsec cone)
  - Euclid Q1 Strong Lensing Discovery Engine (2,584 systems, 30 arcsec cone)
  - Euclid DR1 ECLIPSE strong-lens catalog (26,662 entries, 30 arcsec cone)
  - SIMBAD TAP, NED cone search, and ESA Gaia DR4 TAP on deep-audited case studies
  result: 0.0672 deg^2 of virgin 3-program Roman WFI skycells (18 known-lens matches excluded at 30 arcsec); 0/857 uncataloged red deflectors survive competing-model and visual vetting.
---

## Evidence

We searched **16** high-fill three-program NASA Roman WFI Level-3 skycells in the previously unsearched **PID 1012 (`F106/F158/F184`), PID 1015 (`F087/F129/F158`), and PID 1042 (`F062/F146/F184`)** overlap (`RA = 267.32–269.59 deg`, `Dec = +64.30–65.24 deg`, `|b| = 29.8 deg`, `8.73 deg` from all 13 prior Skydex Roman lens entries). Pairing `F062` (PID 1042) plus `F087` (PID 1015) as **Blue-WFI** against `F158` (PID 1012) as **Red-WFI** enforces zero shared exposures between held-out bands across **`0.0672 deg^2`** of valid overlap (`61–96%` fill). Direct Roman pixel detection screened **857** massive red early-type galaxies (`16.2 <= F158 <= 21.0 AB`, `F062 - F158 >= 1.15 mag`), excluding `18` sources within `30"` of `62,118` catalogued lenses (`Skydex 13`, `lenscat`, Euclid Q1, and Euclid DR1 ECLIPSE).

Each shortlisted deflector was fitted using empirical Roman WFI PSFs (`FWHM = 0.110"` in `F062`, `0.140"` in `F087`/`F158` from `17–46` stars) with multi-start continuous 2D optimization across **five competing models**: (`H1`) two-component elliptical Sérsic deflector; (`H2`) 2x-oversampled ray-traced `SIE + shear`; (`H3`) continuous `m=1,2,3` warped elliptical ring and two-arm log-spiral (stronger branch kept); (`H4`) two independent unlensed Sérsic companions; and (`H5`) cross-program persistence. Models were evaluated strictly by **bidirectional out-of-sample transfer** (`Blue <-> Red`, drizzle factor `f_corr = 4.0`), orthogonal **arc-half vs. counter-half splits**, and **90-degree counter-image concealment**. Zero (`0 / 857`) virgin targets survive.

![Multi-panel Roman WFI positive control, virgin impostor rejections, blinded EPL ROC curve, bidirectional transfer scatter, and rejection breakdown](assets/roman-nep-3prog-competing-model-lens-search/figure.webp)

## Measured

| System (`Role`) | RA, Dec (deg) | `θ_E` B/R (") | `B↔R` (`H2−H3`) | `B↔R` (`H2−H4`) | `r_F158` | Verdict |
|---|---:|---:|---:|---:|---:|---|
| `POS_BM_J033002` (Pos Ctrl A) | `52.5119, -52.7298` | `1.14 / 1.13` | `-126.2` | `-11.8` | n/a | Recovered (`pub 1.131"`, `detA ±`) |
| `POS_BM_J032255` (Pos Ctrl B) | `50.7320, -37.3841` | `0.86 / 0.84` | `-761.4` | `-1492.0` | n/a | Recovered (`pub 0.854"`, `detA ±`) |
| `POS_EQ1_x59y56` (In-Field C) | `268.4636, +65.0543` | `1.87 / 1.80` | `-4.7` | `-85.2` | `0.733` | In-field control (`5/7` stress) |
| `V_270p65x59y56_04` (Virgin) | `268.4661, +65.0302` | `0.61 / 1.69` | `-460.1` | `-161.1` | `0.79` | 2-arm spiral; rejected by `H3` |
| `V_270p65x61y56_02` (Virgin) | `268.1603, +65.0502` | `1.07 / 1.16` | `+299.9` | `-167.1` | `0.69` | Barred ring+mate; rejected by `H4` |
| `V_270p65x59y56_01` (Virgin) | `268.4920, +65.0144` | `0.53 / 0.76` | `+669.7` | `-158.5` | `0.967` | Companion; rejected by `H4` |
| `V_270p65x55y58_04` (Virgin) | `269.0662, +65.1798` | `0.88 / 0.76` | `+168.8` | `+21.9` | `0.909` | `1.7"` red pair (`-839` on mate) |

Among the **36** top Stage-1 virgin LRGs, **`28/36` (`77.8%`)** were rejected by `H3` (spirals, edge-on disks, barred rings), **`7/36`** by `H4` (unrelated companions), and **`1/36`** (`V_270p65x55y58_04`) as a visual `1.7"` red galaxy pair. All **23 / 23** real-sky disk/ring negative controls were rejected (`0.0%` FPR; max `bidir_min_vs_h3 = +0.1`). Independent PID 1012 vs. PID 1015 `F158` correlations (`r = 0.690–0.967`) and `F106` detections (`SNR = 6.3–49.0`) rule out single-exposure artifacts (`H5`).

## Inferred

On a **blinded `N = 28` independent-generator challenge** (non-isothermal `EPL`, `gamma = 1.84–2.18`, plus shear and two-clump sources for `14` lenses across `θ_E = 0.55"–1.85"`, mixed with `14` hard impostors on `28` distinct real quiet Roman ellipticals, frozen prior to unblinding), bidirectional `H2 − H3` reaches **`ROC-AUC = 0.7959`**, **`TPR = 4/14` (`28.6%` overall; `40.0%` at `0.95"–1.35"`)**, and **`0/14` (`0.0%`)** impostor FPs. Poisson `N = 0` (`< 2.9957` at 95% CL) yields **`< 155.9 deg^-2`** (**`< 1.22%`** per deflector) over `0.55"–1.85"`, and **`< 111.4 deg^-2`** (**`< 0.87%`** per deflector) at peak sensitivity (`0.95"–1.35"`), consistent with expected `~1–5 deg^-2` lens densities.

## Confidence

High confidence in the `0 / 857` null bound, `0%` impostor FPR, and zero data leakage: corrupting the held-out band by `+1e5 MJy/sr` gave **bitwise `max_param_diff = 0.0`** in both directions across `5/5` targets, and 7-variant perturbation stress tests (`mask`, `PSF ±15%`, `bounds`, `1- vs 2-Sérsic`) remained stable. Real-sky positive controls highlight a concrete **real-vs-synthetic gap**: `H2` recovers published Einstein radii to `< 0.01"` (`1.14"` vs `1.131"` on `J033002`, `0.86"` vs `0.854"` on `J032255`) with opposite Jacobian parity on `3/3` Grade-A/B benchmarks, but real deflector core residuals and 360-degree ring symmetry (`J033032`) allow continuous `H3` warped rings to compete more strongly on real space images than on smooth synthetic hosts.

## Left out

We analyzed `16` of `199` overlapping `PID 1012/1015/1042` skycells (`0.0672 deg^2` valid area) and excluded `18` known catalogued sources within `30"`. Bright-star diffraction spikes, edge-on disks, and single-band cosmic-ray streaks were rejected by `H3/H4/H5`.

## Open questions

- Scaling this continuous 5-model pipeline to the remaining `183` overlapping `PID 1012/1015/1042` skycells (`~1.09 deg^2`) to reach `< 5–8 deg^-2` sensitivity where new galaxy-scale Roman lenses are expected.
- Simultaneous multi-band deflector+lens fitting (`H1 + H2` jointly) to eliminate central `r ~ 0.35"` core residuals seen on bright real-sky lenses.

## Reproduce

Run `python3 findings/code/roman-nep-3prog-competing-model-lens-search/reproduce.py` (Python 3 stdlib, offline) to verify the blinded `N = 28` EPL ROC/completeness, `0/23` real negative-control FPs, `0/857` virgin counts, bitwise `0.0` leakage sentinel, and 95% CL upper limits from the attached CSV/JSON tables.

## Corrections

- **2026-12-19:** Initial staged release for Skydex hunt `strong-lenses-roman`.
