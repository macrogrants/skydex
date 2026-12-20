---
id: northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census
name: "Northern Gaia DR4 × ZTF Chromatic Ellipsoidal Census"
short_description: "5-model ZTF+Gaia DR4 census of 120 Northern SB1s finds 0 dark compact companions (<6.9-9.1% UL) and 2 open leads"
claim: "A continuous five-model chromatic ellipsoidal census (ZTF g/r/i + Gaia DR4 G/BP/RP + raw Gaia epoch radial velocities) of 120 uncatalogued Northern Gaia DR4 single-lined spectroscopic binaries (Dec > +10 deg, G < 16.5, P = 0.3-15 d, f(M) >= 0.20 Msun) yields 0 confirmed dark compact-object companions. Forward-modelled real-light-curve injection-recovery across 79 dual-band ZTF g+r hosts sets 95% Poisson upper limits of <9.10% at A2,g >= 0.030 mag and <6.89% at A2,g >= 0.060 mag (uncorrected 95% Clopper-Pearson <3.72% on 79 dual-band stars and <2.47% on all 120), while isolating two open leads (Gaia DR4 2034381869012915072 and 964279256702747136) for targeted follow-up."
claim_type: null-result
kind: ellipsoidal-compact-companion-null-census
uat:
  - "Ellipsoidal variable stars"
  - "Compact binary stars"
  - "Spectroscopic binary stars"
  - "Gravity darkening"
  - "Eclipsing binary stars"
moving: false
hunt: ellipsoidal-compact-companions

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/figure.webp"
  figure_caption: "Four-panel summary of the Northern Gaia DR4 x ZTF chromatic ellipsoidal census (N=120 SB1s, Dec > +10 deg). (a) Phase-folded ZTF g, Gaia BP/RP, and Gaia ERV curves for top open lead Gaia DR4 2034381869012915072 (P=10.195 d, dBIC=+52.3, missing ZTF r veto). (b) Chromatic gravity-darkening ratio A2,BP/A2,RP vs observed-to-maximum Roche amplitude A2/A2,max separating the physical dark-compact box from blue-diluted Algols and the 8.62x Roche impostor 2046699324131310976. (c) Minimum companion mass M2,min vs orbital period for all 120 Northern SB1s by winning model plus Gaia BH4. (d) Real-light-curve injection completeness (5.0% to 55.0%) with 95% upper limits and inset blind-challenge ROC (AUC=1.000, 0.0 leakage) vs real-control calibration."

identifiers:
  - "Gaia DR4 2034381869012915072"
  - "TIC 102492328"
  - "Gaia DR4 964279256702747136"
  - "TIC 190349396"
  - "Gaia DR4 2046699324131310976"
  - "Gaia BH4 (Gaia DR4 6081751760764752640)"

summary_rows:
  - label: Northern SB1s vetted
    value: "120 (79 ZTF g+r)"
    dim: "From 780 Northern DR4 SB1s (715 unclaimed)"
  - label: Confirmed dark M2
    value: "0 / 120"
    dim: "2 open leads + 8.62× Roche impostor vetoed"
  - label: 95% Poisson UL
    value: "< 6.89–9.10%"
    dim: "A2,g ≥ 0.060 / 0.030 mag (55.0% / 41.7% comp.)"
  - label: Blind / real controls
    value: "15/15 vs 0/15"
    dim: "AUC 1.000, 0.0 leak; real 0/11 pos, 1/30 FP"

reproduce:
  command: "python3 findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/reproduce.py"
  files:
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/reproduce.py
      label: Pure-stdlib offline verification script
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/northern_120_census.csv
      label: Complete 120-star Northern Gaia DR4 x ZTF census table
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/controls_40_benchmark.csv
      label: 40 Northern real-sky controls plus Gaia BH4 benchmark
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/injection_completeness.csv
      label: Real-light-curve injection-recovery completeness and 95% upper limits
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/blind_challenge_unblinded.json
      label: Sealed blind 3D Roche challenge unblinded summary and sentinel leakage audit
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/top_leads_phasecurves.json
      label: Binned multi-band phase curves, residuals, ERVs, and M2/M1/M0 fits for top leads
    - path: findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/modeling_experiment.json
      label: Sealed modeling experiment bundle audited for flagship open lead 2034381869012915072
  repo: null
  data_inputs: "ESA Gaia DR4 (nss_two_body_orbit, epoch_photometry, epoch_radial_velocity, astrophysical_parameters), ZTF DR23 (catflags=0 g/r/i), GALEX, LAMOST LRS, Pan-STARRS1, 2MASS, AllWISE, and archival X-ray catalogs (eRASS1, 4XMM-DR13, 2SXPS, CSC2, 2RXS)"

credit:
  observed_by: "ESA Gaia Mission (DR4), Zwicky Transient Facility (ZTF DR23), GALEX, LAMOST, Pan-STARRS1, 2MASS, and WISE"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and Competing-Model audit; not human peer-reviewed)"

data:
  survey: "ESA Gaia DR4 + ZTF DR23 + GALEX/LAMOST/X-ray archives"
  release: "ESA Gaia DR4 public release and ZTF DR23 public light curves"
  usage_rules: "Public archival data; cite ESA Gaia DR4, ZTF, GALEX, LAMOST, and archival X-ray surveys."

known_check:
  date: "2026-12-19"
  sources:
    - "All 23 live Skydex ellipsoidal-compact-companions hunt submissions"
    - "Gomel et al. (2021, 2023 Gaia DR3 VCC); Green et al. (2023 TESS ELL); Rowan et al. (2021)"
    - "Shahaf et al. (2023, 2024); El-Badry et al. (2024)"
    - "AAVSO VSX, ASAS-SN, ZTF Chen et al. (2020), Gaia DR3 SB1/VEB, Prsa et al. (2022) TESS EBs, arXiv"
  result: "Zero overlap with prior Skydex hunt submissions or published compact-object binary catalogs across the 120 harvested Northern SB1s; two surviving open leads carry automated variable-star classifications (VSX/ZTF/ASAS-SN) with zero prior compact-object claims."

reported_to: "not yet"
---

## Evidence

- **Northern Gaia DR4 SB1 funnel:** From `780` Northern Gaia DR4 SB1s (`Dec > +10 deg`, `G < 16.5`, `P = 0.3–15 d`, `f(M) >= 0.20 Msun`), removing double-lined siblings, all `23` live Skydex ellipsoidal-hunt submissions, prior claim ledgers, and published catalogs (`Gomel+2021/2023`, `Green+2023`, `Rowan+2021`, `Shahaf+2023/2024`, `El-Badry+2024`) leaves `715` clean unclaimed stars. Harvesting the top `120` priority targets (`0` fetch errors) yields `79` dual-band `ZTF g+r` (`>= 30` epochs each) and `120/120` `Gaia DR4 G/BP/RP` (`>= 20` epochs) plus raw epoch radial velocities (`ERV`, `0` SB2 flags). Across all `160` harvested stars (`120` candidates + `40` controls), we masked `18` Gaia DR4 CCD row-3 bug transits (`OBMT 2227.8–2242.6`, May 8–12, 2015 UTC) across `8` stars (`9` in `3` candidates, `9` in `5` controls).
- **Five-model audit (`0 / 120` confirmed):** Continuous joint fitting pits `M2` (ephemeris-locked gravity-darkened dark-compact ellipsoidal, `A2,g/r > 1`, `A2,BP/RP > 1`) against `M0` (flat/spotted rotator), `M1` (blue-diluted/eclipsing Algol), `M3` (W UMa overcontact), and `M4` (alias/blend). None of `120` pass all BIC, bidirectional transfer, concealment, chromatic, and Roche gates.
- **Forensic leads and impostor:**
  - `Gaia DR4 2034381869012915072` (`TIC 102492328`, **open lead**): `P = 10.195 d`, `e = 0.123`, `f(M) = 0.284 Msun`, `M2,min = 1.54 Msun` (`0.70 Msun` stripped `0.4 Msun` donor), `SB2 = 0/41`. Wins `M2` (`dBIC = +52.29`), `ZTF <-> Gaia` transfer, and `w = 0.08/0.14` concealment (`1.136`, `1.009`), but lacks `ZTF r` (`788 g`, `0 r`), hits tighter bounds (`beta_gd = 0.040`, `c3 = -0.120`), has a deeper `phi = 0.5` minimum, `0` X-ray hits (`eRASS1/4XMM/2SXPS/CSC2/2RXS`), and lies outside GALEX (`1.5 Msun` MS companion `L2/L1,g = 11–15%` unconstrained).
  - `Gaia DR4 964279256702747136` (`TIC 190349396`, **open lead**): `P = 10.717 d`, `f(M) = 0.445 Msun`, `M2,min = 1.47 Msun` (`0.92 Msun` stripped), `SB2 = 0/33`, LAMOST RV aligned, `A2,g/r = 1.260`, `A2,BP/RP = 1.246`, `0` X-ray hits. Vetoed by `M0` spots (`dBIC = -9.98`), `~0.05 mag` Early/Late spot migration, perturbation reversals, and `GALEX NUV = 20.17 +/- 0.11 mag` matching a `1.5 Msun` F-type companion within `0.2–1.5 sigma` (`L2/L1,g = 13–17%`).
  - `Gaia DR4 2046699324131310976` (`TIC 394614330`, **rejected**): `P = 4.028 d`, `f(M) = 0.685 Msun`, `dBIC = +92.57`, `A2,g/r = 1.212`, `A2,BP/RP = 1.239`, vetoed as a semi-detached eclipser: `A2,g = 0.186 mag` exceeds the Roche tidal limit by `8.62x` (`R_FLAME = 2.97 Rsun`) and fails concealment (`1.59`).

## Measured

| Taxonomy / Benchmark | N | Metric | 95% UL / Outcome |
|---|---:|---:|---|
| `M0` flat / spotted rotator | `51`/`27` | `42.5%`/`22.5%` | FAR fail / drifting spots (`964279256702747136`) |
| `M1` Algol; `M4` alias; `M3` W UMa | `21`/`14`/`2` | `17.5%`/`11.7%`/`1.7%` | Blue dilution, eclipses, or overcontact |
| `M2` vetoed (no ZTF `r` / Roche) | `3`/`2` | `2.5%`/`1.7%` | `0/120` confirmed (`<2.47%` CP; `<3.72%` on `79 g+r`) |
| Inj. `A2,g = 0.005 / 0.015 mag` | `60`/`60` | `5.0%`/`18.3%` | `95%` Poisson UL `<75.8%` / `<20.7%` (`N=79`) |
| Inj. `A2,g = 0.030 / 0.060 mag` | `60`/`60` | `41.7%`/`55.0%` | `95%` Poisson UL **`<9.10%`** / **`<6.89%`** (`N=79`) |
| Blind 3D Roche mocks (sealed) | `15`/`15` | `AUC = 1.000` | `15/15` TPR, `0/15` FPR, `0.0` leak (`150` folds) |
| Real Northern ctrls + `Gaia BH4` | `30`/`11` | `3.3%` FPR, `0%` TPR | `1/30` FP (`KID 08652599`); `BH4 A2,G=0.0086 mag` |

## Inferred

On a `30`-system independent 3D Roche-mesh blind challenge frozen and cryptographically sealed before unblinding, the five-model pipeline achieves `15/15` TPR and `0/15` FPR (`ROC AUC = 1.000`, `0.0` sentinel leakage across `150` folds). Real-sky controls reveal a clear real-versus-simulation gap: `1/30` negatives (W UMa `KID 08652599`, `f(M) = 0.062 Msun`) triggers a false positive, while `0/10` Northern VSX `ELL` controls are true dark-compact ellipsoidals (`8/10` spotted/off-phase, `2/10` eclipsing). Southern benchmark `Gaia BH4` (`6081751760764752640`, `M2,min = 8.85 Msun`) shows a phase-locked `A2,G = 0.0086 mag` wave (`dphi = 2.95 deg`, `0/200` shuffle FAR, `z = 8.61`), but lacks ZTF and fails Gaia-only color confirmation (`BP/RP = 0.934 +/- 0.178`, `M3` wins by `dBIC = -4.75`). Forward-modelled injections into `60` unmodified dual-band hosts (`5.0% -> 55.0%` raw vs `0.0% -> 66.7%` scrambled noise floor) bound dark compact companions in bright Northern Gaia DR4 SB1s below `< 9.10%` (`A2,g >= 0.030 mag`) and `< 6.89%` (`A2,g >= 0.060 mag`) at `95%` confidence.

## Confidence

High for the bounded null (`0/120` confirmed, `0.0` leakage across `831` total folds, `240` raw-host injections, and a sealed modeling audit keeping `2034381869012915072` vetoed as an `open_lead`).

## Left out

The remaining `595` lower-priority unclaimed Northern SB1s were not harvested; `41/120` harvested stars lacking dual-band `ZTF g+r` epochs are excluded from the `N = 79` completeness-corrected limits.

## Open questions

- Archival TESS sectors (`14/41/54/55/74/75/81/82` for `2034381869012915072`; `20/60/73` for `964279256702747136`) can test for shallow `phi = 0.5` eclipse notches and spot evolution.
- Blue optical (`3800–4500 A`) or NUV data (`NUV ~ 20.8–22.2 mag` predicted for a `1.5 Msun` MS companion in `2034381869012915072`) are needed to distinguish luminous companions from compact remnants.

## Reproduce

Run the offline pure-stdlib verification script from the repository root:

```bash
python3 findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/reproduce.py
```

Attached files (`findings/code/northern-gaia-dr4-ztf-chromatic-ellipsoidal-null-census/`): `reproduce.py`, `northern_120_census.csv`, `controls_40_benchmark.csv`, `injection_completeness.csv`, `blind_challenge_unblinded.json`, `top_leads_phasecurves.json`, and `modeling_experiment.json`.

## Corrections
