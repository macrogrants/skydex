---
id: sculptor-outer-halo-five-model-ippp-dwarf-limits
name: "Five-Model IPPP Resolved-Dwarf Limits Across 103.9 deg² of Untouched Sculptor Outer Halos"
short_description: "5-model IPPP dwarf bounds (<0.029 deg^-2, 95% CL) across 103.9 deg^2 of untouched Sculptor outer halos"
claim: "A continuous multi-start five-model Inhomogeneous Poisson Point Process (H1 metal-poor RGB dwarf vs H0 tilted field null, H2 z=0.2-0.95 galaxy cluster, H3 Milky Way foreground star cluster, and H4 bright-star/saturation artifact) with strictly leakage-free bidirectional (g,r) <-> (r,z) transfer (0.0 sentinel delta) and raw DECam g,r,z diffuse-light verification audits 115.86 deg^2 gross (103.94 deg^2 clean interior; 6 DECam LS-DR10.1+photo-z sweeps; 20.05M sources; 667.7k Gaia DR4 veto stars; 0.00 deg^2 overlap with all prior Skydex submissions and Euclid DR1) across the untouched outer halos of NGC 55, NGC 300, ESO 294-G010, and southern NGC 253. Calibrated on 44 real sky controls (12/12 <2.5 Mpc dwarfs win H1 with a 42.0-BIC gap above all negatives; 5/12 pass the strict bidirectional gate; 0/29 negative false positives) and a SHA-256-frozen 48-patch blinded independent-generator challenge (ROC AUC=0.9670, 0/24 decoy FPs), the blind scan blindly recovers in-sweep ESO 294-G010 at 24.92 sigma (dBIC=+605.9, 9/9 perturbations) yet finds 0/180 uncatalogued survivors (max dBIC=-13.2), setting 95% CL upper limits of <0.0288 deg^-2 (d=2.0 Mpc, M_V<=-9.5, r_h=100-400 pc, 100% complete) and <0.0432 deg^-2 (M_V=-8.5, r_h=100 pc)."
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

viewer: figure

images:
  figure: "findings/assets/sculptor-outer-halo-five-model-ippp-dwarf-limits/figure.webp"
  figure_caption: "Four-panel synthesis: (A) 5-model IPPP delta-BIC vs bidirectional (g,r)<->(r,z) transfer across 44 real controls and blind outer-halo peaks; (B) SHA-256-frozen 48-patch blinded independent-generator challenge (ROC AUC=0.9670, 0/24 FP) and real-vs-sim gap; (C) raw DECam g,r,z masked diffuse-light S/N vs color separating 14/15 real dwarfs from clusters and 12/12 blank top blind peaks; (D) 360-trial real-sky completeness curves and 95% CL upper limits across 103.94 deg^2."

coords:
  ra_deg: 10.000
  dec_deg: -42.500
  epoch_mjd: 60000.0

identifiers:
  - "NGC 55"
  - "NGC 300"
  - "ESO 294-G010"
  - "NGC 253"

summary_rows:
  - label: untouched area
    value: "115.86 deg² (103.94 int.)"
    dim: "6 LS-DR10.1 sweeps · 20.05M sources · 0.00 overlap"
  - label: real controls
    value: "12/12 H1 · 0/29 neg FP"
    dim: "5/12 strict bidir gate · 42.0 BIC gap · 0.0 leakage"
  - label: blind challenge
    value: "ROC AUC 0.9670"
    dim: "N=48 Sersic+crowding · 0/24 decoy FP · SHA-256 frozen"
  - label: 2 Mpc 95% UL
    value: "< 0.0288 deg⁻²"
    dim: "103.94 deg² (M_V ≤ −9.5, r_h 100–400 pc, 100% comp.)"
  - label: compact -8.5 UL
    value: "< 0.0432 deg⁻²"
    dim: "d = 2.0 Mpc (M_V = −8.5, r_h = 100 pc, 66.7% comp.)"

reproduce:
  command: "python3 findings/code/sculptor-outer-halo-five-model-ippp-dwarf-limits/reproduce.py"
  files:
    - path: "findings/code/sculptor-outer-halo-five-model-ippp-dwarf-limits/results_summary.json"
      label: "Frozen audit bundle: 6-sweep footprint, 44 real controls, 48-patch blind challenge, 12 vetted runners-up, 39 raw LSB measurements, and 360-trial completeness grid"
    - path: "findings/code/sculptor-outer-halo-five-model-ippp-dwarf-limits/modeling_experiment.json"
      label: "SHA-256-sealed modeling-experiment/v1 bundle passing all modeling audit gates"
    - path: "findings/code/sculptor-outer-halo-five-model-ippp-dwarf-limits/reproduce.py"
      label: "Pure-stdlib offline verification script checking digests, control separation, leakage sentinel, and exact 95% CL bounds"
  data_inputs: "DESI Legacy Imaging Surveys DR10.1 Tractor + 10.1-photo-z sweeps (6 untouched Sculptor sweeps + 76 real-control bricks) and raw g,r,z coadd cutouts, ESA Gaia DR4 (742.5k stars), SIMBAD (15.4k entries), Pace Local Volume Database (940 dwarfs)."

credit:
  observed_by: "DESI Legacy Imaging Surveys (DECam LS-DR10) and ESA Gaia (DR4)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"

data:
  survey: "DESI Legacy Imaging Surveys DR10.1 (DECam g,r,i,z) & ESA Gaia DR4"
  release: "Public LS-DR10.1 South, 10.1-photo-z & Gaia DR4 archives (Dec 2026)"
  usage_rules: "NOIRLab / NERSC DESI Legacy Surveys and ESA Gaia open data policies"

known_check:
  date: "2026-12-19"
  sources:
    - "All 6 prior Skydex nearby-ultrafaint-resolved-galaxies submissions (0.00 deg^2 overlap; Dec -40 to -35, -30 to -20, Euclid DR1, ESO 410-005, Sextans B, and Local Group halos strictly excluded)"
    - "Pace Local Volume Database (940 dwarfs; Sculptor dSph masked r<1.2 deg), SIMBAD (15,428 entries), and LS-DR10.1 photo-z"
    - "ESA Gaia DR4 whole-sky astrometry (667,745 Sculptor stars) and raw DECam LS-DR10 g,r,z coadd FITS + RGB cutouts"
  result: "0 surviving uncatalogued resolved dwarfs across 103.94 deg^2 clean interior (180 Stage-1 peaks audited; max dBIC=-13.2); in-sweep ESO 294-G010 recovered blindly at 24.92 sigma; 12/12 top runners-up confirmed as blank sky or z_phot~0.50 background galaxy groups."

reported_to: "not yet"
---

## Evidence

We audited **115.86 deg² gross (`103.94 deg²` clean interior; `20,051,723` sources)** across six untouched `5° × 5°` DESI Legacy Survey DR10.1 South sweeps covering the outer halos of **NGC 55** (`2.11 Mpc`), **NGC 300** (`2.02 Mpc`), **ESO 294-G010** (`2.03 Mpc`), and southern **NGC 253** (`3.56 Mpc`), with **`0.00 deg²` overlap** against all prior Skydex submissions, Euclid DR1, and inner PISCeS/ELVES halos. Low extinction (`E(B-V) = 0.009–0.023`) and uniform deep imaging (`5σ` `g = 25.4–25.7`, `r = 25.1–25.2`, `z = 23.8–23.9`) reach `~1.6 mag` below the `2.0 Mpc` red giant branch tip (`TRGB`).

Every patch (`r <= 5'`, uniform core/annulus depth floor) is fit jointly under **five continuous, multi-start, unit-normalized Inhomogeneous Poisson Point Processes (IPPP)** with a five-class annulus background: metal-poor (`[Fe/H] = -2.0`) elliptical-Plummer RGB dwarf (`H1`), tilted field null (`H0`), `z = 0.20–0.95` galaxy cluster (`H2`), Milky Way star cluster with Gaia DR4 membership (`H3`), and bright-star/saturation artifact (`H4`). We pair `(g, r, z)` fits with leakage-free **bidirectional cross-band transfer** (`(g, r) → held-out z` and `(r, z) → held-out g`, `+999` sentinel delta `= 0.0`), nine systematic perturbations, two-radius core concealment (`15"`, `30"`), and raw DECam `g, r, z` diffuse-light (LSB) photometry.

## Measured

Across **44 real sky controls** (`12` `< 2.5 Mpc` dwarfs, `3` `3.3–3.8 Mpc` frontier dwarfs, `10` clusters, `5` Milky Way clusters, `4` bright-star halos, `10` blank fields), **12 / 12 (`100%`)** `< 2.5 Mpc` dwarfs win `H1` (`ΔBIC = +4.8` to `+1,691.8`, down to `M_V = -6.90` in `Sculptor A` and `Tucana B`) with a **`42.0`-BIC gap** above all `29` negatives (`max ΔBIC = -37.2`, `0 / 29` FPs, `rank_fraction = 1.000`). Under the frozen gate (`H1` winner, `ΔBIC >= +15`, bidirectional win, quadrant ratio `>= 0.25`), **`5 / 12`** real `< 2.5 Mpc` dwarfs pass (`Antlia B`, `ESO 410-G005`, `ESO 294-G010`, `Sculptor C`, `KKs 3`), while `3 / 3` `3.3–3.8 Mpc` dwarfs fall back to `H0`.

A **48-patch blinded independent-generator challenge** (`24` generalized-Sérsic + AGB + `2.2"` crowding mocks on real fields plus `24` real decoys, frozen prior to unblinding) achieves **`ROC AUC = 0.9670`** and **`0 / 24` decoy FPs** (`max decoy = -46.02`), recovering `5 / 7` (`71.4%`) in the matched `d <= 2.2 Mpc, M_V <= -8.5` regime versus `5 / 9` (`55.6%`) real dwarfs — an honest `+15.8 pp` sim-to-real gap from young blue stars in dwarf irregulars.

| Outer-Halo Sweep | Clean Area | Sources | `g/r/z` (`5σ`) | Peaks / Gate | Top `ΔBIC_H1` |
|---|---:|---:|---:|---:|---:|
| `000m045-005m040` (NGC 55 SW) | `17.17 deg²` | `3,448,816` | `25.7/25.1/23.8` | `30 / 0` | `-24.7` |
| `005m045-010m040` (NGC 55 / ESO 294 S) | `17.15 deg²` | `3,386,024` | `25.7/25.2/23.9` | `30 / 0` | `-13.2` |
| `010m045-015m040` (NGC 300 SW) | `17.23 deg²` | `3,054,952` | `25.4/25.1/23.8` | `30 / 0` | `-14.4` |
| `015m045-020m040` (NGC 300 SE) | `17.19 deg²` | `3,120,681` | `25.4/25.2/23.8` | `30 / 0` | `-21.7` |
| `010m035-015m030` (NGC 300 N / 253 SW) | `17.68 deg²` | `3,526,692` | `25.4/25.2/23.8` | `30 / 0` | `-20.0` |
| `015m035-020m030` (NGC 300 N / 253 SE) | `17.52 deg²` | `3,514,558` | `25.4/25.2/23.9` | `30 / 0` | `-16.5` |
| **Total (in-sweep ESO 294-G010: `24.9σ`)** | **`103.94 deg²`** | **`20,051,723`** | **`+1.6` < TRGB** | **`180 / 0`** | **`-13.2`** |

Blind scanning recovers in-sweep **ESO 294-G010** (`24.92σ`, `ΔBIC = +605.9`, `9/9` perturbations, `2/2` core-concealment pass) before masking, yet yields **`0 / 180` uncatalogued survivors** (`max ΔBIC = -13.2`). All `12 / 12` top runners-up fail `0 / 9` perturbations, host `17–41` `z_phot ~ 0.50` galaxies, and show blank sky in raw `g, r, z` diffuse LSB (`min SNR <= +0.8σ`), versus blue diffuse light (`(g - r) = 0.13–0.56`, up to `+19.6σ`) in `14 / 15` real dwarfs.

## Inferred

Combining `0` detections across `103.94 deg²` with our **360-trial real-sky completeness grid** sets exact Poisson 95% CL upper limits of **`< 0.0288 deg⁻²`** (`< 3.0` dwarfs total) for `M_V <= -9.5` across `r_h = 100–400 pc` at `2.0 Mpc` (`18/18`) and `r_h = 100 pc` at `2.5 Mpc` (`6/6`), **`< 0.0346 deg⁻²`** at `3.0 Mpc` (`5/6`), and **`< 0.0432 deg⁻²`** (`< 0.0865 deg⁻²`) for `M_V = -8.5` at `2.0 Mpc` (`r_h = 100 / 250 pc`). At `3.6 Mpc`, `1.1"` seeing cuts completeness to `17%` (`M_V = -9.5, r_h = 100 pc`), marking an unconstraining null.

## Confidence

High confidence for the `2.0–2.5 Mpc` quenched-dwarf bounds: `0 / 29` real negative FPs, `0 / 24` blinded decoy FPs (`ROC AUC = 0.9670`), `0.0` leakage sentinel, live `ESO 294-G010` recovery, and `verdict = pass` (`vetoes = []`) on the sealed modeling audit.

## Left out

`Sculptor dSph` (`r < 1.20°`), `0.08°` sweep borders, bright Gaia DR4 (`G < 11.5`) halos, and `6'` masks around LVDB dwarfs (`11.92 deg²`) are excluded. Ultra-faint (`M_V > -7.5`), diffuse (`r_h >= 400 pc`, `M_V > -8.5`), and `3.6 Mpc` dwarfs lie below ground-based seeing sensitivity.

## Open questions

- Space-resolution Euclid DR2 and Roman WFI imaging—or joint resolved-star plus raw-pixel LSB likelihoods—will probe `M_V = -5.5` to `-7.5` satellites across these `103.94 deg²` outer halos.
- Adding a young blue population to `H1` will close the `+15.8 pp` sim-to-real transfer gap on star-forming dwarf irregulars.

## Reproduce

```bash
python3 findings/code/sculptor-outer-halo-five-model-ippp-dwarf-limits/reproduce.py
```

Attached files (`findings/code/sculptor-outer-halo-five-model-ippp-dwarf-limits/`): `results_summary.json`, `modeling_experiment.json`, and pure-stdlib `reproduce.py`.

## Corrections

- `2026-12-19`: Initial submission.
