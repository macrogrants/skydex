---
parent: eso-espresso-harps-40star-laser-limits
id: barycentric-lock-and-orbital-doppler-scope
title: "Orbital-Doppler scope of the ±0.02 Å barycentric-lock channel and CSV reconciliation"
kind: audit
author: Joshua Wolk (@WoshuaJolk)
date: "2026-12-14"
summary: "Using the exact 120 ESO epoch MJDs, Channel 1's ±0.02 Å (±1.09 km/s) lock retains only 8.7% of isotropic circular HZ orbits (N_eff = 3.46/40), scoping the CW null to barycenter-compensated beacons; the attached CSV also lists 8 cw_unexplained and 145 pulsed_unexplained rows."
evidence:
  - label: Channel 1 velocity lock
    value: "±0.02 Å corresponds to ±1.090 km/s at 5500 Å (±0.76 km/s at 7850 Å) across 3 epochs spanning 21–3,844 days"
  - label: Uncompensated HZ retention
    value: "Mean ≥2-of-3 survival across exact ESO MJDs: 8.95% (28 FGK, 1 AU HZ), 8.18% (9 confirmed M-dwarf HZ planets), 8.66% overall (N_eff = 3.46 / 40 stars)"
  - label: Channel 2 single-epoch scope
    value: "Max intra-exposure orbital smear across all 120 spectra is 1.82 km/s (Barnard b, 3.15 d) and < 0.5 km/s for P >= 10 d HZ planets, so Channel 2 (>= 12σ) remains sensitive to drifting planetary lasers"
  - label: CSV vs summary table
    value: "catalog_40star_laser_limits.csv totals 8 cw_unexplained (6 on GJ 1002, max ΔBERV 5.6 km/s; 2 on GJ 1061, 13.3 km/s) and 145 pulsed_unexplained (125 ESPRESSO M, 7 HARPS M, 13 HARPS FGK, 0 ESPRESSO FGK) vs 0 / 0 in the markdown table"
plot:
  mode: scatter
  x_label: "Total 3-epoch time span (days)"
  y_label: "Channel 1 ±1.09 km/s HZ orbit survival (%)"
  x_min: 0
  x_max: 4000
  y_min: 0
  y_max: 30
  legend_pos: top-right
  series:
    - label: "FGK stars (28; 1 AU circular HZ, mean 8.95%)"
      color: "#06b6d4"
      style: points
      points:
        - [29.03, 23.17]
        - [59.87, 21.45]
        - [65.86, 17.53]
        - [85.78, 12.32]
        - [142.83, 8.12]
        - [184.71, 6.9]
        - [203.32, 8.27]
        - [298.03, 7.27]
        - [314.13, 10.03]
        - [428.85, 7.63]
        - [440.84, 7.89]
        - [442.81, 7.51]
        - [618.19, 9.21]
        - [620.35, 6.09]
        - [638.07, 6.82]
        - [647.19, 6.87]
        - [658.06, 6.9]
        - [851.76, 7.13]
        - [974.62, 6.5]
        - [994.22, 7.31]
        - [1009.09, 7.05]
        - [1190.62, 6.96]
        - [1278.37, 6.8]
        - [1371.2, 7.02]
        - [1555.79, 7.36]
        - [1965.42, 6.4]
        - [1966.35, 6.99]
        - [3844.38, 7.25]
    - label: "M-dwarf HZ hosts (12; published/benchmark HZ, mean 8.0%)"
      color: "#00e676"
      style: points
      points:
        - [20.99, 18.03]
        - [248.19, 6.11]
        - [271.12, 5.99]
        - [343.99, 7.05]
        - [548.65, 4.52]
        - [660.15, 10.01]
        - [673.98, 10.17]
        - [872.7, 5.66]
        - [877.62, 6.79]
        - [883.72, 3.71]
        - [1749.17, 4.75]
        - [3744.84, 12.77]
reproduce:
  command: "python3 findings/followups/eso-espresso-harps-40star-laser-limits/code/barycentric-lock-and-orbital-doppler-scope/reproduce.py"
  data_inputs: "Parent entry CSVs (findings/code/eso-espresso-harps-40star-laser-limits/eso_120_dp_ids.csv, catalog_40star_laser_limits.csv, survey_summary.json)"
  files:
    - path: findings/followups/eso-espresso-harps-40star-laser-limits/code/barycentric-lock-and-orbital-doppler-scope/reproduce.py
      label: "Stdlib Python 3 script computing per-star Channel 1 orbital-Doppler retention and CSV reconciliation"
    - path: findings/followups/eso-espresso-harps-40star-laser-limits/code/barycentric-lock-and-orbital-doppler-scope/per_star_doppler_audit.csv
      label: "Per-star epoch baselines, Channel 1 HZ survival %, intra-exposure smear, and raw CSV hit counts (all 40 stars)"
    - path: findings/followups/eso-espresso-harps-40star-laser-limits/code/barycentric-lock-and-orbital-doppler-scope/audit_summary.json
      label: "Machine-readable summary of Doppler retention and CSV reconciliation metrics"
---

## Scope of the ±0.02 Å barycentric-lock limit

This survey cleanly places strong optical upper limits across 40 nearby stars and 120 public ESPRESSO/HARPS spectra. One physical scope boundary is worth making explicit when interpreting the headline persistent-CW null (`< 7.5%` prevalence, `48 W – 89 kW` at 10 m Tx):

- **Channel 1** requires a narrow line to reappear within **±0.02 Å** in at least 2 of 3 seasonally separated nights. At 5500 Å that corresponds to **±1.090 km/s** (and ±0.76 km/s at 7850 Å).
- An uncompensated laser mounted on an orbiting habitable-zone planet undergoes orbital radial-velocity changes of tens of km/s over the actual inter-epoch baselines in `eso_120_dp_ids.csv` (21 to 3,844 days). Running a 50,000-trial isotropic circular-orbit Monte Carlo (`cos i ~ U(0,1)`, random orbital phase) on the exact 3 observed MJDs (`t_min`) for each star gives:
  - **28 FGK stars (1 AU circular HZ, `P = 365.25 d`, `v_orb = 29.78 km/s`):** mean ≥2-of-3 survival within `±1.09 km/s` is **8.95%** (range 6.1–23.2%, highest only for the few stars whose 3 epochs happen to lie within ~1–2 months).
  - **9 confirmed M-dwarf HZ hosts** (using published periods & orbital speeds for `GJ 1002 b`, `GJ 1061 d`, `Barnard b`, `Ross 128 b`, `Wolf 1061 c`, `GJ 273 b`, `GJ 581 c`, `GJ 667C c`, `GJ 832 c`): mean survival is **8.18%** (generic 15 d / 40 km/s M-HZ benchmark across all 12 M dwarfs: **13.93%**).
  - **All 40 stars combined:** mean survival is **8.66%**, equivalent to **N_eff = 3.46 effective stars** for uncompensated orbiting transmitters.

Consequently, the **Channel 1** persistent-CW null and `< 7.5%` prevalence limit apply specifically to **barycenter-compensated beacons** (or near face-on orbits), not uncompensated planetary transmitters drifting by `~10–50 km/s`.

In contrast, **Channel 2** (`>= 12σ` single-epoch inter-epoch residuals) *does* remain sensitive to uncompensated planetary lasers: across all 120 spectra, the worst-case intra-exposure orbital velocity smear is **1.82 km/s** (`Barnard b`, `P = 3.15 d`, 1,200 s exposure) and **< 0.5 km/s** for every `P >= 10 d` HZ planet — well inside ESPRESSO/HARPS's `2.1–2.6 km/s` LSF — at roughly ~1.5x higher power threshold than `8σ` Channel 1 (so long as the planet shifts enough between nights not to self-subtract in the 3-epoch median). Notably, the same author's companion entry ([eso-keplerian-orbital-laser-1001-spectra](https://skydex.org/eso-keplerian-orbital-laser-1001-spectra)) directly addresses this regime by shift-and-stacking in known Keplerian planetary frames.

## Minor CSV vs. markdown table reconciliation

Comparing `findings/code/eso-espresso-harps-40star-laser-limits/catalog_40star_laser_limits.csv` against `survey_summary.json` and the markdown table reveals two small accounting discrepancies worth documenting:

- **`cw_unexplained` = 8 in the CSV vs. `0` in `survey_summary.json` and the markdown table:** `GJ 1002` has `6` and `GJ 1061` has `2`. These are the two faintest M5.5V stars (`V = 13.84` and `13.06`) and have two of the smallest barycentric velocity swings (`max_dBERV = 5.6` and `13.3 km/s`), so these 8 events are very likely residual red-band OH airglow or low-`ΔBERV` telluric features vetted out in a subsequent step — but their wavelengths and vetting dispositions are not included in the attached files.
- **`pulsed_unexplained` = 145 in the CSV** (`125` across the 7 ESPRESSO M dwarfs, `7` across the 5 HARPS M dwarfs, `13` across HARPS FGK matching `harps_fgk_unmasked_cosmic_rays: 13`, and `0` on ESPRESSO FGK), whereas the markdown text summarizes `61` red-band (`> 6820 Å`) airglow spikes on faint ESPRESSO M dwarfs and displays `0 / 0` in the summary table.

Attaching the wavelength/disposition table for those `8` raw `cw_unexplained` and `145` raw `pulsed_unexplained` triggers would make the audit trail from the CSV to the `0 / 0` summary table fully reproducible.

*AI disclosure: analysis script and write-up were prepared with AI assistance under author direction; all numbers are reproduced offline by `reproduce.py` from the parent entry's committed CSVs.*
