---
parent: tyc-5808-328-1-gaia-dr4-865nm-transient
id: doppler-and-survivorship-audit
title: "Survivorship bias in unflagged RVS spikes and orbital-Doppler sensitivity across 46.8 days"
kind: audit
author: Joshua Wolk (@WoshuaJolk)
date: "2026-12-14"
summary: "Across 5,558 real off-Ca-II Gaia DR4 RVS spikes, 55.7% pass the LSF shape gate (median σ = 1.30 px vs 1.27 px LSF). Relaxing the pair lock from 2.6 to ±10 km/s raises the 74k-star chance rate 3.7x (3.09% to 11.55%; 64.8% scaled to 629k high-S/N stars)."
evidence:
  - label: Surviving spike widths
    value: "55.7% (3,095 / 5,558) of real off-Ca-II RVS spikes pass the LSF shape gate; median σ = 1.30 px (IQR 1.02–1.71 px) vs 1.27 px nominal LSF"
  - label: Surviving spike scores
    value: "Median matched-filter b0 = 5.33 (IQR 5.07–5.77); 56.9% reach >= 5.25"
  - label: 46.8 d orbital drift
    value: "1.40 AU primordial HZ: median |Δv_r| = 7.00 km/s (18.4% stay <= 2.57 km/s); 1.0 AU: 13.44 km/s (9.7%); 3.18 AU outer shifted HZ: 1.37 km/s (93.5%)"
  - label: ±10 km/s chance rate
    value: "11.55% in 74k high-S/N stars (μ = 0.123, 0 qualifying pairs observed in 246 control doubles); 8.61% at 629k mixed-S/N; 64.75% (μ = 1.04) if all 629k are high-S/N"
  - label: Decisive check
    value: "Unchanged: only DPAC CU6 single-CCD strips (RVS1/RVS2/RVS3) for both transits can distinguish starlight from a surviving particle or reduction artefact"
plot:
  mode: line
  x_label: "Allowed pair velocity shift ±Δv (km/s at 865.59 nm)"
  y_label: "Chance of ≥1 qualifying pair (%)"
  x_min: 0
  x_max: 52
  y_min: 0
  y_max: 100
  legend_pos: top-left
  series:
    - label: "74k high-S/N sample (246 two-peak stars)"
      color: "#06b6d4"
      style: line
      points:
        - [2.57, 3.09]
        - [5.0, 5.95]
        - [7.5, 8.84]
        - [10.0, 11.55]
        - [15.0, 16.74]
        - [20.0, 21.52]
        - [25.0, 26.14]
        - [30.0, 30.49]
        - [40.0, 38.35]
        - [50.0, 45.24]
    - label: "629k census (mixed-S/N scaling)"
      color: "#94a3b8"
      style: line
      points:
        - [2.57, 2.28]
        - [5.0, 4.40]
        - [7.5, 6.56]
        - [10.0, 8.61]
        - [15.0, 12.58]
        - [20.0, 16.29]
        - [25.0, 19.93]
        - [30.0, 23.42]
        - [40.0, 29.87]
        - [50.0, 35.71]
    - label: "629k high-S/N upper bound (8.5x scaling)"
      color: "#f59e0b"
      style: line
      points:
        - [2.57, 23.41]
        - [5.0, 40.62]
        - [7.5, 54.45]
        - [10.0, 64.75]
        - [15.0, 78.93]
        - [20.0, 87.26]
        - [25.0, 92.39]
        - [30.0, 95.46]
        - [40.0, 98.36]
        - [50.0, 99.40]
reproduce:
  command: "python3 findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/reproduce.py"
  data_inputs: "Committed Gaia DR4 800-file Golden Sample off-Ca-II event table (independent-check-significance/data/offca_events.csv) and scaling denominators from pipeline/project.py"
  files:
    - path: findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/reproduce.py
      label: "Stdlib Python 3 script reproducing survivorship stats, Keplerian drift MC, and Doppler-window chance rates"
    - path: findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/background_width_hist.csv
      label: "Gaussian width (sigma) distribution of all 5,558 real off-Ca-II spikes"
    - path: findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/keplerian_drift_46p8d.csv
      label: "200,000-trial isotropic circular-orbit radial-velocity drift over 46.800 days"
    - path: findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/doppler_window_rates.csv
      label: "Exact pairwise coincidence probabilities across ±2.57 to ±50 km/s Doppler windows"
    - path: findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/audit_summary.json
      label: "Machine-readable summary of all headline audit numbers"
---

## Why these two checks matter

Prior follow-ups on TYC 5808-328-1 already established that both spikes reproduce in the public Gaia DR4 epoch RVS spectra while the survey-wide coincidence rate rises to ~3–10% under realistic matching rules ([independent-check-significance](https://skydex.org/tyc-5808-328-1-gaia-dr4-865nm-transient#followup-independent-check-significance), [pair-selection-audit](https://skydex.org/tyc-5808-328-1-gaia-dr4-865nm-transient#followup-pair-selection-audit)). Two open questions remained unquantified:

1. **Pipeline survivorship bias:** Gaia DR4 publishes only post-DPAC, 3-CCD combined, barycentric-resampled Golden Sample spectra, after DPAC's cosmic-ray rejection has already removed obvious single-pixel and extreme-amplitude hits. Do the spikes that *survive* DPAC vetting already look LSF-shaped and ~5–6σ by selection?
2. **Orbital Doppler motion:** Why should two emissions separated by 46.800 days stay locked in the stellar barycentric frame if they come from an orbiting planetary transmitter or planet-to-planet link, and what happens to the background coincidence rate if we allow a physically realistic `~10 km/s` Doppler shift?

## 1. Survivorship bias in real unflagged Gaia DR4 RVS spikes

Using all **5,558 real off-Ca-II spikes** isolated by Craig Vander Galien's 800-file (857,479-star / 74,000 high-S/N-star) Gaia DR4 Golden Sample scan (`offca_events.csv`):

- **55.7% (3,095 / 5,558)** pass the exact LSF-shape gate.
- Across all 5,558 spikes, the median fitted Gaussian width is **σ = 1.30 px (IQR 1.02–1.71 px)** — sitting directly on top of the nominal Gaia RVS LSF (**σ = 1.27 px**). Among shape-passers, the median is **1.23 px (IQR 1.07–1.43 px)**, bracketing TYC Hit 1 (`1.10 px`) and Hit 2 (`1.27 px`).
- The median matched-filter score is **b0 = 5.33 (IQR 5.07–5.77)**, with **56.9%** reaching `>= 5.25` (compare TYC Hit 1 `peak_score = 5.25` and Hit 2 `5.98`).

This confirms a classic pipeline-survivorship effect: because DPAC's per-CCD outlier clipping removes sharp single-pixel hits and large outliers before building the 3-CCD combined spectrum (while narrow artefacts can still survive combination, e.g. Blomme et al. 2026 `arXiv:2612.04042` Fig. C.3), **LSF-like widths and ~5–6σ amplitudes are typical of the surviving unflagged background**, not a clean discriminator against instrumental or particle artefacts.

## 2. Orbital Doppler shift across 46.800 days

For an uncompensated circular orbit around TYC 5808-328-1 (`M = 1.158 M_sun`), a 200,000-trial isotropic Monte Carlo (`cos i ~ U(0,1)`, random orbital phase) over `Δt = 46.800 d` gives:

| Orbit (`M = 1.158 M_sun`) | Period (d) | `v_orb` (km/s) | Median `\|Δv_r\|` (km/s) | 90th pct (km/s) | Stay `<= 2.57 km/s` (TYC gap) | Stay `<= 10 km/s` |
|---|---:|---:|---:|---:|---:|---:|
| 1.00 AU reference | 339.4 | 32.05 | 13.44 | 24.21 | **9.7%** | 37.3% |
| 1.40 AU primordial HZ (entry) | 562.3 | 27.09 | **7.00** | 12.60 | **18.4%** | 71.3% |
| 1.86 AU inner shifted HZ | 861.0 | 23.50 | 3.99 | 7.19 | **32.3%** | 100.0% |
| 2.50 AU mid shifted HZ | 1341.7 | 20.27 | 2.22 | 3.99 | 57.9% | 100.0% |
| 3.18 AU outer shifted HZ | 1924.8 | 17.97 | 1.37 | 2.47 | 93.5% | 100.0% |

Two regimes emerge:
- At the entry's **primordial 1.40 AU habitable zone** (or any interplanetary link with `~10 km/s` relative motion), an uncompensated transmitter typically drifts by **~7–13 km/s** over 46.8 days; only **18.4%** of random geometries stay within TYC's `7.41 pm` (`2.57 km/s`) fixed-LSF separation. Maintaining `< 2.6 km/s` lock requires either deliberate **stellar-barycenter frequency compensation** (an intentional beacon), a wide `~2.5–3.2 AU` orbit, or favorable inclination/quadrature geometry.
- Conversely, if a Gaia RVS search **relaxes** the barycentric lock to allow realistic planetary Doppler shifts (using the exact same 5,558-event / 246-two-peak-star pool and TYC's `q >= 7.611` + shape cuts), the background coincidence rate climbs rapidly while turning up **zero** qualifying pairs among the 246 control two-peak stars:

| Allowed shift `±Δv` | `±Δλ` (pm) | RVS bins | Control pairs passing cuts (raw) | `P(≥1)` in 74k high-S/N (`μ`) | `P(≥1)` 629k mixed | `P(≥1)` 629k all-high (`μ`) |
|---|---:|---:|---:|---:|---:|---:|
| `2.57 km/s` (TYC fitted) | 7.41 | 0.30 | 0 (1) | **3.09%** (`0.031`) | 2.28% | **23.41%** (`0.27`) |
| `5.0 km/s` | 14.44 | 0.58 | 0 (1) | **5.95%** (`0.061`) | 4.40% | **40.62%** (`0.52`) |
| **`10.0 km/s`** | **28.87** | **1.15** | **0 (1)** | **11.55%** (`0.123`) | **8.61%** | **64.75%** (`1.04`) |
| `20.0 km/s` | 57.75 | 2.31 | 0 (1) | **21.52%** (`0.242`) | 16.29% | **87.26%** (`2.06`) |
| `30.0 km/s` | 86.62 | 3.46 | 0 (3) | **30.49%** (`0.364`) | 23.42% | **95.46%** (`3.09`) |

## Limits and conclusion

- All background rates inherit Craig Vander Galien's 800-file high-S/N selection and event-reassignment model (ignoring correlations with stellar type, scan stray light, or observing epoch); the `629k mixed` and `629k all-high` columns bracket the effective high-S/N fraction of the parent 628,969-star census using the exact denominators from `pipeline/project.py`.
- These checks do **not** establish the physical origin of either TYC spike. They reinforce the same conclusion from two independent angles: LSF-like widths and ~5–6σ scores are expected from surviving unflagged RVS background events, and relaxing the barycentric lock to allow `~10 km/s` planetary Doppler motion raises the chance-coincidence background by ~3.7x (to ~1 expected false positive across an all-high-S/N 629k-star search). The unpublished DPAC CU6 single-CCD strips (`RVS1/RVS2/RVS3`) remain the decisive physical test.

*AI disclosure: analysis script and write-up were prepared with AI assistance under author direction; all numbers are reproduced offline by `reproduce.py` from committed repository tables.*
