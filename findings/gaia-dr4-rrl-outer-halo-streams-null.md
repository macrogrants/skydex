---
id: gaia-dr4-rrl-outer-halo-streams-null
name: "Whole-Sky Gaia DR4 RR Lyrae Outer-Halo (20–85 kpc) Competing-Model Stream Search & 95% CL Limits"
short_description: "245,812 Gaia DR4 RR Lyrae (20-85 kpc) recover 13/17 streams, veto 6/6 dwarfs, and bound N_95 < 11.2-14.8 all-sky"
claim: "A whole-sky 5D competing-model search across 245,812 ESA Gaia DR4 RR Lyrae stars (68,493 clean outer-halo stars at 20-85 kpc, |b| > 20 deg; 6,194 unmasked ex-known stars; cross-matched with 4,035 DESI DR1 MWS RVs and 117,562 GaiaSourceWithRv outer giants) pits a continuous multi-start EM cold-stream ridge model against three footprint-normalized physical rivals (smooth gradient halo + Sgr/LMC drift, localized dwarf/GC clump, and wide diffuse wake). On real controls, the pipeline recovers 13/17 (76.5%) known outer-halo stream segments across 23-70 kpc (including blind recovery of the 44-56 kpc Orphan-Chenab Far-North arm with 14 RRL and 19 DESI stars at RV = +77 to +81 km/s), rejects 6/6 unmasked compact dwarf/GC impostors (Sculptor Delta-BIC = -3,016; Draco = -1,556) with 2/27 (7.4%) single-fit and 0/27 (0.0%) bidirectional real FPR, and matches a 50-case independent 3D Milky Way potential orbit-integrated blinded challenge (19/25 = 76.0% TPR, 1/25 = 4.0% FPR, ROC-AUC = 0.752; sim-to-real TPR gap = -0.47 pp, leakage sentinel = 0.0). Outside known systems, zero uncatalogued cold outer-halo streams pass bidirectional transfer (top sub-threshold one-way lead GDR4-RRL J1124+81 at 35.2 kpc fails both interleaved stripes and 10-deg gap concealment). Across 640 real-sky synthetic injections (25-70 kpc, N_RRL = 8-36, sigma_w = 0.5-1.2 deg), undiscovered outer-halo RR Lyrae streams with N_RRL >= 24-36 (M_V <= -8.7 to -9.3) are bounded at 95% CL below N_95 = 11.2-14.9 all-sky at 50 kpc (< 3.0-4.0 in our 11,080 deg^2 unmasked footprint) and N_95 = 12.7-14.8 all-sky at 70 kpc."
claim_type: null-result
kind: outer-halo-rrl-stream-null-limit
uat:
  - "Stellar streams"
  - "RR Lyrae variable stars"
  - "Milky Way stellar halo"
  - "Milky Way dynamics"
moving: false
hunt: new-stellar-streams

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-rrl-outer-halo-streams-null/figure.webp"
  figure_caption: "(a) 4-model Delta-BIC_best calibration across 17 real outer-halo streams (13/17 = 76.5% recovered), 27 novel peaks (0 passing bidirectional transfer), 20 PM-flipped halo controls, and 7 unmasked dwarfs/GCs/Virgo Overdensity (6/6 compact dwarfs/GCs rejected; 0/27 bidirectional FPR), with sim-to-real gap (-0.47 pp TPR). (b) 9-sweep stress suite contrasting real benchmark Orphan-Chenab North (9/9 pass, 0.0 leakage) against one-way lead J1124+81. (c) 640-injection completeness across 25-70 kpc and N_RRL = 8-36. (d) Calibrated 95% CL all-sky limits N_95 reaching 11.2-14.8 streams at 50-70 kpc."

identifiers:
  - "Gaia DR4 VariRrlyrae Outer-Halo Sample (N=68,493, 20-85 kpc)"
  - "Orphan-Chenab Far-North Extension (44-56 kpc blind recovery)"
  - "GDR4-RRL J1124+81 (35.2 kpc one-way fragment lead)"

summary_rows:
  - label: outer-halo RRL
    value: "68,493 (6,194 novel)"
    dim: "245,812 DR4 RRL | 20–85 kpc, |b|>20°, 4,035 DESI RVs"
  - label: real vs blind ctrl
    value: "76.5% vs 76.0% TPR"
    dim: "13/17 real (23–70 kpc), 19/25 blind 3D (gap −0.47 pp), 0/6 dSph FPs"
  - label: novel search
    value: "0 confirmed streams"
    dim: "0 bidir. survivors; J1124+81 (+20.7) fails stripes & 10° gap"
  - label: 95% CL limit
    value: "N_95 < 11.2–14.8"
    dim: "50–70 kpc all-sky (N_RRL≥24–36, <3.0–4.0 in footprint; 640 inj)"

reproduce:
  command: "python3 findings/code/gaia-dr4-rrl-outer-halo-streams-null/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-rrl-outer-halo-streams-null/reproduce.py
      label: Pure-stdlib offline verification script
    - path: findings/code/gaia-dr4-rrl-outer-halo-streams-null/completeness_grid.csv
      label: 640-injection outer-halo completeness and 95% CL N_95 table
    - path: findings/code/gaia-dr4-rrl-outer-halo-streams-null/controls_and_candidates.csv
      label: 17 real positive controls, 27 real negative controls, and novel candidates
    - path: findings/code/gaia-dr4-rrl-outer-halo-streams-null/modeling_experiment.json
      label: Sealed modeling experiment bundle (0 vetoes, 0.0 leakage)
    - path: findings/code/gaia-dr4-rrl-outer-halo-streams-null/blind_frozen_scores.json
      label: Frozen 50-case blinded 3D-orbit challenge scores
    - path: findings/code/gaia-dr4-rrl-outer-halo-streams-null/blind_truth_key.json
      label: Independent 3D MW-potential blinded challenge truth key
  repo: null
  data_inputs: "ESA Gaia DR4 VariRrlyrae, GaiaSource, TotalGalacticExtinctionMap (HEALPix level 8), GaiaSourceWithRv, ApChem; DESI DR1 MWS halo RVs; galstreams (Mateu 2023); LVDB Milky Way satellites/GCs"

credit:
  observed_by: "ESA Gaia Mission (Data Release 4); DESI Collaboration (DR1 MWS)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and sealed modeling-audit verification; not human peer-reviewed)"

data:
  survey: "Gaia DR4 + DESI DR1"
  release: "ESA Gaia DR4 whole-sky VariRrlyrae, 5D astrometry, extinction map, RVS, and DESI DR1 MWS"
  usage_rules: "Public archival data; cite ESA Gaia DR4, DESI DR1, Mateu (2023) galstreams, and Pace (2024) LVDB."

known_check:
  date: "2026-12-19"
  sources:
    - "galstreams (Mateu 2023, 196 tracks)"
    - "Local Volume Database (372 MW dwarfs and globular clusters)"
    - "Prior Skydex Serpens-24, CorBor-Serpens, and 10-30 kpc RGB outer-halo null"
  result: "0% overlap with prior RGB 10-30 kpc search; 13/17 known outer-halo streams recovered (including blind 44-56 kpc Orphan-Chenab Far-North); 0 novel bidirectional outer-halo RRL streams."

reported_to: "not yet"
---

## Evidence

- **Dataset (`20–85 kpc`):** Joining all `245,812` ESA Gaia DR4 `VariRrlyrae` stars with `GaiaSource` astrometry, HEALPix level-8 `TotalGalacticExtinctionMap` (`99.8%` coverage), and `4,035` DESI DR1 MWS radial velocities yields `68,493` clean outer-halo RR Lyrae (`|b| > 20 deg`, `20 <= d <= 85 kpc`, `RUWE < 1.4`, `M_G = 0.32 [Fe/H] + 1.11`). Masking `372` LVDB dwarfs/GCs (`25 deg` LMC, `14 deg` SMC, `12 deg` Sgr core), Sagittarius (`|Beta_Sgr| < 15 deg`), and `131` distance-aware outer `galstreams` + prior tracks leaves `6,194` unmasked outer-halo RRL (`f_sky,eff = 0.228–0.270`, up to `11,140 deg^2`).
- **Four footprint-normalized EM models:** Unnormalized fits produced `Delta-BIC = +28 to +54` mask-edge artifacts along `|b| = 20 deg` and `|Beta_Sgr| = 15 deg`. Normalizing all four continuous multi-start EM models—cold stream (`H1`), gradient halo + drifting PMs (`H0`), localized dwarf/GC clump (`H2`), and wide wake (`H3`, `sigma_w >= 2.3 deg`)—over the exact 2D unmasked footprint eliminates mask-edge bias (`max` global null `Delta-BIC_best = +2.7`).
- **Real controls & 50-case blinded 3D-orbit challenge:** Across `17` real outer-halo stream segments (`23–70 kpc`), `H1` wins `13/17` (`76.5%`)—including `Orphan-Chenab` (`23–44 kpc`), `Sagittarius` (`24–70 kpc`), `Elqui` (`47 kpc`), `Cetus-Palca` (`31 kpc`), `Turranburra` (`25 kpc`), `Tri-Pis` (`25 kpc`), and `LMS-1` (`33 kpc`)—and blindly rediscovers the `44–56 kpc` Orphan-Chenab Far-North extension (`14` RRL, `Delta-BIC_best = +24.2`, stripes `+5.3/+6.3`, `3` RRL RVs `+77.2` to `+81.3 km/s`, `19` DESI stars vs `5.5` expected). All `6/6` compact dwarfs/GCs fail against `H2` (`Sculptor -3,016`, `Draco -1,556`), leaving `2/27` (`7.4%`) single-fit (`Virgo Overdensity +12.5` and `1/20` halo patch `+11.1`) and `0/27` (`0.0%`) bidirectional FPs. On `50` frozen independent 3D Milky Way potential orbit simulations (`25` streams + `25` decoys), unblinding gives `19/25` (`76.0%`) TPR, `1/25` (`4.0%`) FPR, and `ROC-AUC = 0.752` (sim-to-real gap: `-0.47 pp` TPR, `+3.41 pp` FPR).
- **Stress tests & null result:** On `Orphan-Chenab North` (`Delta-BIC_best = +218.9`), `H1` passes interleaved `3 deg` stripes (`+58.6/+54.7`), `RRab <-> RRc` (`+24.1/+63.1`), `DESI -> RRL` (`+21.3`), `9/9` perturbations (`E(B-V) +/-20%`, `M_G +/-0.10`, distance shift, `1.2x` PM errors, tighter/wider bounds, jackknife min `+193.7`, `0` bound hits), `8 deg`/`12 deg` gap concealments (`+37.0/+46.9`), and `0.0` leakage across `4` folds. Scanning `3,600` poles across `6,194` unmasked outer-halo RRL yields `0` novel bidirectional streams.

## Measured

Selected `640`-injection real-sky completeness cells (`40` cells, `16` trials/cell, empirical DR4 `sigma_pm = 0.039–0.150 mas/yr`, averaged over `sigma_w = 0.5–1.2 deg`):

| `d` (`kpc`) | `f_sky,eff` | `N_RRL` (`M_V`) | 4-Model Comp. (`N_95`) | Bidir. Comp. (`N_95`) |
|---:|---:|---:|---:|---:|
| `25` | `0.2285` | `24` (`-8.7`) / `36` (`-9.3`) | `71.9%` (`18.2`) / `75.0%` (`17.5`) | `59.4%` (`22.1`) / `68.8%` (`19.1`) |
| `35` | `0.2578` | `24` (`-8.7`) / `36` (`-9.3`) | `87.5%` (`13.3`) / `81.2%` (`14.3`) | **`81.2%` (`14.3`)** / **`81.2%` (`14.3`)** |
| `50` | `0.2686` | `24` (`-8.7`) / `36` (`-9.3`) | **`90.6%` (`12.3`)** / **`96.9%` (`11.5`)** | `68.8%` (`16.2`) / **`84.4%` (`13.2`)** |
| `70` | `0.2701` | `24` (`-8.7`) / `36` (`-9.3`) | `84.4%` (`13.1`) / `84.4%` (`13.1`) | `59.4%` (`18.7`) / **`78.1%` (`14.2`)** |

## Inferred

Because smooth halo RRL density drops steeply (`r^-4`) while DR4 proper motions stay precise (`0.081 mas/yr` at `50 kpc`), stream contrast peaks at `35–70 kpc`. At `95%` CL, undiscovered cold streams with `N_RRL >= 24–36` (`M_V <= -8.7 to -9.3`) are bounded below `N_95 = 11.2–14.9` all-sky at `50 kpc` (`< 3.0–4.0` in our unmasked footprint) and `12.7–14.8` at `70 kpc`.

## Confidence

High: `13/17` real stream recoveries (`23–70 kpc`), `0/6` compact dwarf/GC FPs, `-0.47 pp` sim-to-real TPR gap, `0.0` leakage, and `0` modeling-audit vetoes.

## Left out

Top novel peak **`GDR4-RRL J1124+81`** (`RA = 171.0 deg, Dec = +81.5 deg, d = 35.2 kpc`, `Delta-BIC_best = +20.7`, hitting `sigma_w = 1.90 deg`) is excluded because it fails interleaved stripes (`-15.9/+1.2`), `RRab <-> RRc` (`+0.6/-13.8`), and `10 deg` gap concealment (`-13.94`).

## Open questions

- Rubin LSST, Roman, and DESI-II/WEAVE spectroscopy are needed to probe globular-cluster streams (`N_RRL < 12`, `M_V > -7.7`) and test whether `GDR4-RRL J1124+81` holds coherent RV members.

## Reproduce

Run offline pure-stdlib verification from the repository root:

```bash
python3 findings/code/gaia-dr4-rrl-outer-halo-streams-null/reproduce.py
```

All tables, blind challenge files, and the sealed experiment bundle are attached in `findings/code/gaia-dr4-rrl-outer-halo-streams-null/`.

## Corrections

None.
