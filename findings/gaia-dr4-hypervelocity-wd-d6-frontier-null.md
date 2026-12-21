---
id: gaia-dr4-hypervelocity-wd-d6-frontier-null
name: "Whole-Sky Gaia DR4 Hypervelocity White Dwarf (D6 / LP 40-365) Audit & 95% CL Frontier Limits"
short_description: "2.00B-star Gaia DR4 + 163k MWDD D6/LP 40-365 audit: 0 new unbound survivors (0/119 real FP), <0.23-0.43% SN Ia rate"
claim: "A zero-truncation whole-sky Gaia DR4 (2,000,033,276 stars; 1,337,782,895 clean 5-parameter solutions) and Montreal White Dwarf Database (163,279 WDs) search for uncatalogued hypervelocity white dwarfs (D6 and LP 40-365 thermonuclear supernova survivors) down to G <= 20.8, BP-RP <= 0.65, and pm >= 45 mas/yr recovers 15/15 known high-PM survivors, eliminates 56/79 (70.9%) of El-Badry et al. (2026) DR3 impostors from 1.56x tighter DR4 parallaxes alone, and vetoes all 23 brand-new Gaia DR4 entrants via continuous four-model joint astrometry, multi-band optical/NIR SED (PS1 DR2, LS-DR10, SDSS, VHS, GALEX), and multi-epoch PM modeling (0/119 real FP, AUC = 0.953, 25/25 vs 0/25 blinded mocks, 0.0 leakage). Forward-modelled 40,000-injection completeness bounds additional uncatalogued hot and cool D6 survivors below n_95 < 0.0085-0.0091 kpc^-3 (<0.23-0.24% of the Galactic SN Ia rate) and LP 40-365 analogs below <0.43%."
claim_type: null-result
kind: hypervelocity-wd-d6-null-limit
uat:
  - "Hypervelocity stars"
  - "White dwarf stars"
  - "Type Ia supernovae"
  - "Proper motions"
  - "Astrometry"
moving: false
hunt: semi-relativistic-hvs

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-hypervelocity-wd-d6-frontier-null/figure.webp"
  figure_caption: "Top-left: Attrition of all 79 El-Badry et al. (2026) DR3 impostors in Gaia DR4 (56/79 eliminated by DR4 astrometry alone; 23/23 remaining plus 23/23 new DR4 entrants vetoed by 4-model SED, external-PM, and SpuriousSignal checks). Top-right: 4-model Delta_BIC separation across 16 real D6/LP 40-365 controls (10/16 pass >=+4, 0/119 real negative FP), 23 new DR4 entrants (0/23 pass, max +2.11), and 50 blinded mocks (25/25 vs 0/25). Bottom-left: Gaia DR3-to-DR4 parallax refinement (1.56x tighter) for 11 confirmed survivors. Bottom-right: 40,000-injection 95% CL birthrate and density bounds across four evolutionary regimes."

identifiers:
  - "D6-1 (Gaia DR4 5805243926609660032)"
  - "D6-2 (Gaia DR4 1798008584396457088)"
  - "D6-3 (Gaia DR4 2156908318076164224)"
  - "J1949+0745 (Gaia DR4 4298029440184716160)"
  - "J1251-5059 (Gaia DR4 6078434976557457536)"

summary_rows:
  - label: Gaia DR4 scanned
    value: "2.000B"
    dim: "1.338B clean 5p + 163k MWDD WDs"
  - label: real controls
    value: "10/16 vs 0/119"
    dim: "AUC=0.953; 56/79 DR3 FPs collapse"
  - label: new DR4 survivors
    value: "0 / 23"
    dim: "max ΔBIC = +2.11 (< +4.0 gate)"
  - label: 95% CL D6 bound
    value: "< 0.23–0.24% SN Ia"
    dim: "n_95 < 0.0085–0.0091 kpc⁻³"

reproduce:
  command: "python3 findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/reproduce.py
      label: Pure-stdlib offline verification script
    - path: findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/summary.json
      label: Whole-sky denominators, 4-model calibration, and 95% CL bounds
    - path: findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/modeling_experiment.json
      label: Sealed Competing-Model experiment bundle
    - path: findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/real_controls_dr4.csv
      label: All 16 real D6/LP 40-365 positive controls in Gaia DR4
    - path: findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/new_dr4_entrants.csv
      label: All 23 vetted brand-new Gaia DR4 frontier entrants
  repo: null
  data_inputs: "ESA Gaia DR4 (GaiaSource, GaiaSourceWithRv, SpuriousSignal, ApHot, NSS, QsoCandidates), Montreal White Dwarf Database, Pan-STARRS1 DR2, DECam Legacy Surveys DR10, SDSS DR16, VHS DR5, GALEX AIS, and El-Badry et al. (2026) Table 4"

credit:
  observed_by: "ESA Gaia Mission (DR4), Pan-STARRS1, DECam Legacy Surveys, SDSS, ESO VISTA VHS, and GALEX"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and Competing-Model audit; not human peer-reviewed)"

data:
  survey: "ESA Gaia DR4 + MWDD + PS1/LS-DR10/SDSS/VHS/GALEX"
  release: "ESA Gaia DR4 whole-sky release and public archival imaging catalogs"
  usage_rules: "Public archival data; cite ESA Gaia DR4, MWDD, and external survey archives."

known_check:
  date: "2026-12-19"
  sources:
    - "El-Badry et al. (2026, arXiv:2606.11293)"
    - "El-Badry et al. (2023, OJAp 6, 28)"
    - "Shen et al. (2018); Raddi et al. (2019); Igoshev et al. (2023)"
    - "Montreal White Dwarf Database (MWDD) & offline SIMBAD/VSX"
    - "Prior Skydex gaia-dr4-allsky-semi-relativistic-hvs-null"
  result: "Disjoint from prior G <= 18.5 generic HVS null; extends El-Badry et al. (2026) to all 2.00B Gaia DR4 stars down to G <= 20.8 and BP-RP <= 0.65. All 15/15 known high-PM survivors are recovered as controls; 0 uncatalogued unbound survivors remain."

reported_to: "not yet"
---

## Evidence

- **Whole-sky Gaia DR4 + MWDD search (`2,000,033,276` stars; `41,252.96 deg^2`):** Scanning all `2,813` `GaiaSource` partitions (`1,337,782,895` clean 5-parameter solutions), `84.3M` `GaiaSourceWithRv` spectra (`0` clean sub-luminous hits), and `163,279` MWDD white dwarfs blindly recovers `15/15` known high-proper-motion supernova survivors (`D6-1/2/3`, `J0927-6335`, `J1235-3752`, `J0546+0836`, `J1332-3541`, `J1949+0745`, `J1251-5059`, `J0812-5943`, `LP 40-365`, `J1311-1846`, `J1109+0001`, `J1603-6613`, `J1637+3631`).
- **Gaia DR3-to-DR4 re-audit of El-Badry et al. (2026, `92` DR3 stars):** Upgrading all `92` candidates to Gaia DR4 cuts median parallax errors by **`1.56x`** and eliminates **`56/79` (`70.9%`)** spectroscopically refuted DR3 impostors (`11/11` blends, `32/45` WDs, `11/20` MS stars, `1/1` sdOB, `1/2` wide binaries) from astrometry alone. Confirmed `D6` parallaxes tighten sharply: `D6-3` shifts to `0.316 +/- 0.067 mas` (`v_tan = 3,180 km/s`), `J0927-6335` (`0.370 +/- 0.148 mas`) and `J0546+0836` (`0.465 +/- 0.222 mas`) move closer than DR3 estimates, `J1235-3752` turns positive (`+0.255 +/- 0.173 mas`), and `J1311-1846` reaches `6.05 sigma`.
- **Zero-truncation Gaia DR4 frontier (`G <= 20.8`, `BP-RP <= 0.65`, `pm >= 45 mas/yr`):** Outside El-Badry+2026 and `619` `unreliable_astrometry = true` Bulge artifacts, **`23` brand-new reliable sub-luminous entrants** emerge (`10` in the exact DR3 box, `9` extended, `4` high-IPD blends). External `PS1 DR2`, `LS-DR10`, `SDSS DR16`, `VHS DR5`, `GALEX`, and `SpuriousSignal` checks veto all `23/23`: low-S/N Gaia `BP`-bias red M dwarfs (`G - Ks = 3.7-6.2`), scan-angle/PM blends (`f2 = 5.4-159.5` or `dPM = 81-279 mas/yr`), retrograde bound halo WDs (`v_GC_min = 220-330 km/s`), and cooling-track hot halo WDs within `1.2-2.4 sigma` parallax scatter (top entrant `4701640917282015104` scores only `Delta_BIC = +2.11 < +4.0`, consistent with a bound cooling WD at `1.95 sigma`, `v_GC(d_WD) = 447 km/s`).

## Measured

| Sample / Evolutionary Regime | Count / Inj. | Pass `Delta_BIC >= 4` | Completeness / Metric | Key Outcome |
|---|---:|---:|---:|---|
| Real Positives (`D6` + `LP 40-365`) | `16` | `10` (`62.5%`) | `AUC = 0.9533` | `15/16` `Delta_BIC > 0`; `5` RV-dominated + bound `J1825` `< 4` |
| Real Negatives (EB26 + WDs/Art.) | `119` | `0` (`0.0%`) | `FPR = 0.0000` | `0/79` EB26 FPs + `0/20` halo WDs + `0/20` artifacts |
| Blinded Synthetic Challenge | `25 / 25` | `25 / 0` | `AUC = 1.000` | Sim-to-real TPR gap `0.375`, FPR gap `0.000` |
| Brand-New Gaia DR4 Entrants | `23` | `0` (`0.0%`) | `max = +2.11` | `0` uncatalogued unbound survivors |
| Hot `D6` (`M_G=7.2, 1700 km/s`) | `10,000` | — | `C = 67.5%`, `353 kpc^3` | `n_95 < 0.00848 kpc^-3` (`< 0.24%` SN Ia rate) |
| Cool `D6` (`M_G=6.5, 1500 km/s`) | `10,000` | — | `C = 63.3%`, `331 kpc^3` | `n_95 < 0.00905 kpc^-3` (`< 0.23%` SN Ia rate) |
| `LP 40-365` (`M_G=6.8, 800 km/s`) | `10,000` | — | `C = 53.0%`, `95 kpc^3` | `n_95 < 0.03150 kpc^-3` (`< 0.43%` SN Ia rate) |
| Shocked `D6` (`M_G=8.8, 1300 km/s`) | `10,000` | — | `C = 34.8%`, `39 kpc^3` | `n_95 < 0.07616 kpc^-3` (`< 1.68%` SN Ia rate) |

## Inferred

Continuous four-model joint fitting (`H1` Unbound `D6`/`LP 40-365` vs `H2` Bound Cooling-Track WD/sdOB, `H3` Bound MS + Faint-`BP` Bias, `H4` Spurious Astrometry/Blend) wins bidirectional held-out transfer (`SED -> Parallax`: `3.03` vs `5.70-17.96`; `Astrometry -> SED/Ext-PM`: `3.48` vs `7.10-14.82`), passes `7/7` perturbation sweeps (`v_esc`, `ZP +/- 30 uas`, `1.25x` error inflation, `E(B-V) +25%`, wider WD prior, `5 mas/yr` PM tolerance) with `0/23` new DR4 false hits, passes 2-width `g - r` concealment (`flux_ratio = 0.946-0.949`), and yields `0.000e+00` drift across `12` sentinel-corrupted leakage folds. Real-control calibration also uncovered a key Gaia DR4 pitfall: genuine variable `D6`/`LP 40-365` survivors exhibit `phot_g_scanangle_f2 = 8-134` while keeping clean `astro_scanangle_f2 < 2.1`, so astrometric vetting must use `astro_scanangle_f2` alone. With `N_obs = 0` additional uncatalogued survivors, any missed luminous `D6` population is bounded below `< 0.23-0.24%` of the Galactic SN Ia rate (`5e-3 yr^-1`).

## Confidence

High: `15/15` blind positive-control recovery, `0/119` real negative FPR, `0.0` leakage sentinel, `7/7` perturbation stability, and a passing Competing-Model audit receipt (`verdict: pass`, `0` vetoes).

## Left out

`619` `unreliable_astrometry = true` Bulge artifacts, bright `G < 16.5` halo MS stars (`M_G < 4.5`), and the `13` published El-Badry+2026 survivors were excluded from the uncatalogued count and retained strictly as controls.

## Open questions

- Near-radial runaways (`pm < 45 mas/yr`) and faint shocked donors (`M_G > 9.5`, `G > 20.8`) require Rubin LSST proper motions and blind DESI/4MOST/SDSS-V spectroscopy.
- Borderline entrant `Gaia DR4 4701640917282015104` (`G = 20.48`, `g - r = -0.35`, `Delta_BIC = +2.11`) merits one low-resolution spectrum to rule out a high-RV runaway.

## Reproduce

Run the pure-stdlib offline verification script from the repository root:

```bash
python3 findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/reproduce.py
```

Attached files (`findings/code/gaia-dr4-hypervelocity-wd-d6-frontier-null/`): `reproduce.py`, `summary.json`, `modeling_experiment.json`, `real_controls_dr4.csv`, and `new_dr4_entrants.csv`.

## Corrections
