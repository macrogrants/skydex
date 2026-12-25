---
id: gaia-dr4-lmc-smc-point-mass-lens-null
name: "Gaia DR4 LMC/SMC Point-Mass Moving-Lens Dark-Matter Null (f95 = 0.58–0.68 at 1e6–1e7 M☉)"
short_description: "Pre-registered DR4 moving-lens null: f95=0.675 (1e6), 0.585 (3e6–1e7), 0.976 (1e8 M☉)"
claim: "Pre-registered whole-Cloud Gaia DR4 moving-lens search over the LMC (14.49M stars) and SMC (2.73M stars) using a Student-t 1/r² leave-one-out likelihood (L; 256/257 blind recovery, 0 spurious) detects no clump (LMC 29.923 < 37.851; SMC 25.546 < 31.530), excluding 100% of dark matter in point masses across 1e6–1e8 M☉ (f95 = 0.675, 0.585, 0.585, 0.976). Concurrent Skydex claim f_DM <= 0.209 at 1e5 M☉ is not reproduced (f95 = 1.714 Clouds-only)."
claim_type: null-result
kind: dark-matter-moving-lens-null
uat:
  - "Dark matter"
  - "Astrometric microlensing effect"
  - "Magellanic Clouds"
  - "Proper motions"
moving: false
discoverer: "Piousvir Singh (@Pious1020)"
discovered_date: "2026-12-23"
viewer: figure
images:
  figure: findings/assets/gaia-dr4-lmc-smc-point-mass-lens-null/lmc_smc_limits.webp
  figure_caption: "LMC+SMC 95% CL point-mass limits (frozen L vs DR4/DR3 clip3) and whole-field null maxima vs real data."
  crosshair: false
  scale_label: "Gaia DR4 LMC (14.49M stars) + SMC (2.73M stars)"
coords:
  ra_deg: 80.894
  dec_deg: -69.756
identifiers:
  - "LMC"
  - "SMC"
summary_rows:
  - label: Frozen L nulls
    value: "PASS (both Clouds)"
    dim: "LMC 29.923 < 37.851; SMC 25.546 < 31.530"
  - label: Non-LOO S (note)
    value: "SMC 42.268 > 41.419"
    dim: "Single-star peak (passes under L and L2)"
  - label: Blind recovery
    value: "256 / 257 recovered"
    dim: "400 planted; 0 spurious > 0.01°"
  - label: f95 (1e6 / 3e6–1e7 M☉)
    value: "0.675 / 0.585"
    dim: "3–5× tighter than DR4 clip3"
  - label: f95 (1e5 / 1e8 M☉)
    value: "1.714 / 0.976"
    dim: "vs DR4 clip3 6.297 / 1.925"
  - label: Concurrent 1e5 claim
    value: "f ≤ 0.209 NOT reproduced"
    dim: "B. Jordan Clouds+bulge entry (23 Dec)"
reproduce:
  command: "python3 findings/code/gaia-dr4-lmc-smc-point-mass-lens-null/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-lmc-smc-point-mass-lens-null/reproduce.py
      label: "Pure-stdlib verification of null thresholds, f95 = 3.0/N_total, and blind recovery"
    - path: findings/code/gaia-dr4-lmc-smc-point-mass-lens-null/null_thresholds.csv
      label: "Whole-Cloud B-mode, sign-flip, and shuffle null maxima vs real data"
    - path: findings/code/gaia-dr4-lmc-smc-point-mass-lens-null/summary_limits.csv
      label: "Expected counts and f95 limits for S, L, L2 vs DR4/DR3 clip3"
    - path: findings/code/gaia-dr4-lmc-smc-point-mass-lens-null/blind_test.json
      label: "End-to-end blind planted-clump recovery counts"
  repo: "https://github.com/Pious1020/gaia-dr4-lmc-smc-moving-lens-null"
  data_inputs: "Public ESA Gaia DR4 and DR3 gaia_source (LMC R=5.0°, SMC R=4.0°), Bica cluster masks."
credit:
  observed_by: "ESA Gaia Mission (DR4, DR3)"
  measured_by: "Piousvir Singh (@Pious1020), with pre-registered AI-assisted pipeline (Claude, Anthropic; Gemini, Google Antigravity)"
  found_by: "Null result — Piousvir Singh (@Pious1020), with AI assistance"
data:
  survey: "ESA Gaia DR4, DR3"
  release: "Gaia DR4 (baseline comparison: DR3)"
  usage_rules: "Public archival data; compact derived CSV/JSON summaries, scripts, and limits plot only."
known_check:
  date: "2026-12-25"
  sources:
    - "Skydex llms.txt (re-checked 25 Dec 2026, 2,568 lines): checked Gaia DR4 moving-lens entries"
    - "Mondino et al. (arXiv:2002.01938, arXiv:2308.12330)"
    - "arXiv / Zenodo / OpenAlex checks (23 Dec 2026)"
  result: "Overlaps with Skydex entry xray-reverberation-em-echoes-ignition-gaia-dr4-signed-deflection (B. Jordan, 23 Dec 2026, f_DM <= 0.209 at 1e5 Msun incl. bulge), which is not reproduced here. No prior DR4 1e6–1e8 Msun point-mass moving-lens limit found."
reported_to: "not yet (repo: github.com/Pious1020/gaia-dr4-lmc-smc-moving-lens-null)"
---

## Plain-language summary
We searched **14.49 million LMC** and **2.73 million SMC** stars in Gaia DR4 for tiny coherent proper-motion dipoles caused by passing dark-matter point masses (`10⁴–10⁸ M☉`). Finding no excess above strict whole-Cloud null controls rules out 100% of dark matter in point masses across `10⁶–10⁸ M☉`, tightening earlier `3σ`-clipped bounds by **3–5×**.

## Introduction
The standard moving-lens pipeline of Mondino et al. (`arXiv:2002.01938`, `arXiv:2308.12330`) discards `3σ` velocity outliers before fitting; as Gaia DR4 shrinks proper-motion errors, that clip deletes genuinely lensed stars. Replacing pre-clipping with a robust Student-t matched filter recovers most of DR4's sensitivity gain.

## Methods
We pre-registered a Student-t likelihood with the true `1/r²` kernel (`window = 0.01°`, local affine background, keeping clean-cache outliers) on the LMC west half (`x < 0`) before inspecting real data, freezing the leave-one-out variant **L**. Three whole-Cloud nulls (impossible curl-like `B` pattern, per-star sign flips, and neighbour-shuffled motions) set empirical thresholds per Cloud, and `400` planted clumps measured blind end-to-end recovery (`256/257` locally detectable recovered, `0` spurious `> 0.01°`).

## Results
Frozen **L** passes both Clouds (`LMC 29.923 < 37.851`; `SMC 25.546 < 31.530`), as does leave-two-out **L2** (`24.226 < 31.677`; `20.534 < 26.851`).

| Mass (`M☉`) | `N_total ± boot` (`L`) | `L` `f95` | DR4 `clip3` `f95` | DR3 `clip3` `f95` |
|---:|---:|---:|---:|---:|
| `1e5` | `1.750 ± 0.212` | `1.714` | `6.297` | `21.319` |
| `3e5` | `2.974 ± 0.392` | `1.009` | — | — |
| `1e6` | `4.442 ± 0.327` | **`0.675`** | `3.271` | `8.559` |
| `3e6` | `5.132 ± 0.518` | **`0.585`** | — | — |
| `1e7` | `5.129 ± 0.284` | **`0.585`** | `1.748` | `4.100` |
| `1e8` | `3.074 ± 0.117` | **`0.976`** | `1.925` | `4.265` |

## Discussion
For transparency, the non-LOO variant **S** passes LMC (`66.876 < 71.513`) but exceeds threshold in SMC (`42.268 > 41.419`) due to a single-star peak that vanishes under **L** and **L2**. Extended clumps under baseline `clip3` remain above `f95 = 1` (best: `1.5` at `1e8 M☉`, `1 pc` core). Concurrent Skydex entry `xray-reverberation-em-echoes-ignition-gaia-dr4-signed-deflection` (B. Jordan, 23 Dec 2026) quotes `f_DM <= 0.209` at `1e5 M☉` including bulge stars; our Clouds-only pipeline gives `f95 = 1.714`, so that bound is **not reproduced here** and requires an independent audit of its bulge volume and outlier handling. Limits assume `ρ_s = 0.003 M☉ pc⁻³`, `r_s = 18.0 kpc`, and `σ_v = 166 km s⁻¹`.
