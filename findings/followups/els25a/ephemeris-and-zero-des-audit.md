---
parent: els25a
id: ephemeris-and-zero-des-audit
title: "ELS25A audit: zero-DES holdout confirms 2014-2018 arc; present 1:-1 libration traced to astropy builtin Neptune error"
kind: audit
author: Joshua Wolk (@WoshuaJolk)
date: 2026-12-11
summary: "Zero-DES holdout (2025-26 + 2017 VST) blindly hits all 7 DES 2014-18 positions (0.43\" RMS, p < 1e-14). Present 1:-1 libration is an astropy builtin (plan94) artifact shifting Neptune by -0.1075 AU (11.75 m/s); under JPL DE441, 0/65 clones librate today (P_circ = 26.4 kyr)."
reproduce:
  command: python3 findings/followups/els25a/code/ephemeris-and-zero-des-audit/verify_ephemeris_audit.py
  files:
    - path: findings/followups/els25a/code/ephemeris-and-zero-des-audit/verify_ephemeris_audit.py
      label: Live JPL DE441 vs astropy builtin ephemeris test, 65-clone Yoshida-4 integrations, and zero-DES holdout
    - path: findings/followups/els25a/code/ephemeris-and-zero-des-audit/yoshida4.c
      label: Independent C 4th-order Yoshida symplectic N-body integrator (dt = 9.13 d)
    - path: findings/followups/els25a/code/ephemeris-and-zero-des-audit/audit_results.json
      label: Derived ephemeris comparison, 65-clone resonance metrics, and blind DES/Sep-2026 residuals
  data_inputs: "Public ADES astrometry in findings/code/els25a and vst-omegacam-2017; live JPL Horizons DE441 barycentric vectors; astropy builtin (ERFA plan94) ephemeris; Legacy Surveys DR10 cutouts"
images:
  figure: findings/followups/els25a/assets/ephemeris-and-zero-des-audit/els25a_ephemeris_audit.svg
  figure_caption: "Left: unwrapped 1:-1 resonant angle phi* from identical Yoshida-4 integrations initialized with astropy builtin (fake 66-kyr libration) vs JPL DE441 (monotonic 26.4-kyr circulation). Right: zero-DES holdout blind residuals on all 7 held-out 2014-2018 DES positions and both Sep 2026 W84 positions."
plot:
  mode: timeseries
  x_label: Time from J2024.99 (kyr)
  y_label: Unwrapped phi* (deg)
  x_min: -150
  x_max: 150
  y_min: -1900
  y_max: 2300
  y_ref: 222
  series:
    - label: "astropy builtin / ERFA plan94 (a_N = 29.962 AU, fake 66-kyr libration)"
      color: "#d97706"
      style: line
      points:
        - [-150.0, 407.9]
        - [-145.0, 404.6]
        - [-140.0, 396.9]
        - [-135.0, 381.7]
        - [-130.0, 351.5]
        - [-125.0, 311.9]
        - [-120.0, 276.3]
        - [-115.0, 259.8]
        - [-110.0, 264.6]
        - [-105.0, 290.1]
        - [-100.0, 330.4]
        - [-95.0, 366.6]
        - [-90.0, 383.2]
        - [-85.0, 376.3]
        - [-80.0, 343.1]
        - [-75.0, 307.5]
        - [-70.0, 280.2]
        - [-65.0, 266.2]
        - [-60.0, 251.3]
        - [-55.0, 257.8]
        - [-50.0, 306.4]
        - [-45.0, 354.0]
        - [-40.0, 391.7]
        - [-35.0, 407.8]
        - [-30.0, 400.2]
        - [-25.0, 365.1]
        - [-20.0, 310.9]
        - [-15.0, 266.8]
        - [-10.0, 238.0]
        - [-5.0, 224.5]
        - [0.0, 222.1]
        - [5.0, 231.0]
        - [10.0, 253.9]
        - [15.0, 295.1]
        - [20.0, 349.5]
        - [25.0, 390.5]
        - [30.0, 406.8]
        - [35.0, 402.4]
        - [40.0, 373.0]
        - [45.0, 322.4]
        - [50.0, 269.1]
        - [55.0, 235.3]
        - [60.0, 215.1]
        - [65.0, 204.0]
        - [70.0, 194.4]
        - [75.0, 183.8]
        - [80.0, 170.9]
        - [85.0, 153.5]
        - [90.0, 130.7]
        - [95.0, 108.0]
        - [100.0, 85.1]
        - [105.0, 65.9]
        - [110.0, 48.5]
        - [115.0, 23.6]
        - [120.0, -14.0]
        - [125.0, -72.5]
        - [130.0, -114.1]
        - [135.0, -134.5]
        - [140.0, -147.4]
        - [145.0, -152.3]
        - [150.0, -149.6]
    - label: "JPL DE441 true Solar System (a_N = 30.069 AU, 26.4-kyr circulation)"
      color: "#1d4ed8"
      style: line
      points:
        - [-150.0, -1686.2]
        - [-145.0, -1608.1]
        - [-140.0, -1530.4]
        - [-135.0, -1442.0]
        - [-130.0, -1373.1]
        - [-125.0, -1320.9]
        - [-120.0, -1257.2]
        - [-115.0, -1198.6]
        - [-110.0, -1129.0]
        - [-105.0, -1050.8]
        - [-100.0, -996.9]
        - [-95.0, -948.6]
        - [-90.0, -880.7]
        - [-85.0, -810.2]
        - [-80.0, -729.1]
        - [-75.0, -663.3]
        - [-70.0, -617.4]
        - [-65.0, -565.4]
        - [-60.0, -519.8]
        - [-55.0, -474.0]
        - [-50.0, -405.4]
        - [-45.0, -334.2]
        - [-40.0, -281.5]
        - [-35.0, -232.3]
        - [-30.0, -176.6]
        - [-25.0, -118.8]
        - [-20.0, -42.2]
        - [-15.0, 39.5]
        - [-10.0, 100.6]
        - [-5.0, 161.7]
        - [0.0, 222.0]
        - [5.0, 292.9]
        - [10.0, 373.2]
        - [15.0, 437.3]
        - [20.0, 493.0]
        - [25.0, 548.0]
        - [30.0, 604.2]
        - [35.0, 675.2]
        - [40.0, 750.2]
        - [45.0, 806.6]
        - [50.0, 859.3]
        - [55.0, 907.9]
        - [60.0, 958.6]
        - [65.0, 1024.2]
        - [70.0, 1099.6]
        - [75.0, 1159.9]
        - [80.0, 1215.9]
        - [85.0, 1266.1]
        - [90.0, 1316.6]
        - [95.0, 1381.4]
        - [100.0, 1455.4]
        - [105.0, 1514.3]
        - [110.0, 1568.0]
        - [115.0, 1616.5]
        - [120.0, 1667.5]
        - [125.0, 1730.7]
        - [130.0, 1811.1]
        - [135.0, 1886.1]
        - [140.0, 1960.8]
        - [145.0, 2030.1]
        - [150.0, 2114.3]
evidence:
  - label: Ephemeris root cause
    value: "At JD 2460671.29034, astropy builtin (ERFA plan94) has |dv| = 11.75 m/s on Neptune (a_bary = 29.96194 vs DE441 30.06945 AU, da = -0.10751 AU) and |dv| = 25.63 m/s on Uranus (da = -0.12671 AU)"
  - label: 1:-1 resonance (DE441 vs builtin)
    value: "Identical 65-clone Yoshida-4 (dt = 9.13 d, |dE/E| <= 1e-9): 65/65 fake present libration under astropy builtin vs 0/65 under JPL DE441 (phi* circulates at P_circ = 26.41 kyr, range 26.16-26.48 kyr; 19/65 capture temporarily elsewhere in +-300 kyr)"
  - label: Zero-DES holdout (63 obs)
    value: "Fit to 47 X05 + 14 W84 2025-26 + 2 VST 2017 (zero DES 2014-18, zero Sep 2026) blindly hits all 7 DES 2014-18 positions to 0.434\" 2D RMS (max 0.647\"; ADES-weighted 0.819\", max 1.22\") and both Sep 2026 positions to 0.165\" (p < 1e-14)"
  - label: Direct transient & photometry
    value: "2018-11-26 (i = 23.97) appears at 4.86 sigma in LS-DR10 i-band (0.42 sigma in g, 0.25 sigma in z); Rubin H_r = 9.81 predicts r = 24.13 in Nov 2017 (VST measured 24.15 +/- 0.13) with ~0.6 mag peak-to-peak scatter"
---

## Summary
An independent audit resolves both open disagreements across the three prior ELS25A follow-ups cleanly:

1. **The 2014-2018 DES precoveries and Sep 2026 astrometry are real** (confirming Louissi and Guillochon; refuting the noise-peak concern in `els25a-independent-check`).
2. **Present-day `1:-1` Neptune co-orbital libration is an ephemeris artifact** (confirming Shapley; both Louissi and Guillochon initialized the planets with `astropy`'s `builtin` / ERFA `plan94` ephemeris, which shifts Neptune inward by `-0.1075 AU` right onto ELS25A).

## 1. Root cause of the 1:-1 libration vs. circulation disagreement
Both the original dynamical analysis (`symplectic-100myr-dynamics`, `data_inputs`: *"Astropy planetary ephemerides"*) and `vst-omegacam-2017` (`orbit.py`: *"astropy's built-in ephemeris"*) initialized Sun+inner+JSUN from `astropy`'s `builtin` ephemeris (`ERFA plan94`), whereas `els25a-independent-check` (`dyn.py`) used JPL `DE440s`.

Comparing `astropy builtin` directly against live **JPL Horizons `DE441`** at the fit epoch `JD 2460671.29034` (`2024-12-26 18:58:05 TDB`):

| Planet | `|dr|` (`builtin` vs `DE441`) | `|dv|` (`builtin` vs `DE441`) | `a_bary` (`builtin`) | `a_bary` (`DE441`) | `da` (`builtin - DE441`) |
|---|---:|---:|---:|---:|---:|
| Jupiter | `0.000126 AU` | `2.70 m/s` | `5.17866 AU` | `5.17672 AU` | `+0.00194 AU` |
| Saturn | `0.001225 AU` | `13.29 m/s` | `9.50451 AU` | `9.52949 AU` | `-0.02499 AU` |
| Uranus | `0.001284 AU` | `25.63 m/s` | `19.05890 AU` | `19.18561 AU` | `-0.12671 AU` |
| **Neptune** | `0.000721 AU` | **`11.75 m/s`** | **`29.96194 AU`** | **`30.06945 AU`** | **`-0.10751 AU`** |

Because `plan94` positions are accurate to `~0.0007 AU`, it is harmless for short-arc astrometry. However, via vis-viva (`da/a = 2 dv/v`), its `11.75 m/s` velocity error shifts Neptune's semi-major axis by `-0.10751 AU` (`P = 164.00` vs `164.89 yr`)—accidentally placing Neptune (`29.962 AU`) almost directly on top of ELS25A (`a_bary = 29.947 AU`, `P = 163.88 yr`).

Running the **exact same** 65-clone 4th-order Yoshida symplectic integrator (`yoshida4.c`, `dt = 9.13 d`, `[-300, +300] kyr`, `|dE/E| <= 1.06e-9`) with **only** the initial planet states swapped reproduces both camps identically:
- **Under `astropy builtin`:** `65/65` clones execute spurious present-day `1:-1` libration (`P_lib ~ 66 kyr`, half-cycle from `-0.25` to `+30.75 kyr`, amplitude `93 deg` about `315 deg`, followed by a slip—matching Louissi and Guillochon to `< 1 deg` and `0.3 kyr`, and independently cross-checked with SciPy `DOP853`).
- **Under JPL `DE441`:** **`0/65` clones librate at `t = 0`**. `phi* = M - omega + Omega - lambda_N` circulates monotonically straight through the present at `+272.7 deg / 20 kyr`, giving **`P_circ = 26.41 kyr`** (`26.16-26.48 kyr` across all 65 clones), matching Shapley's `DE440s` result (`0/64` librating, `~27 kyr` circulation).
- **Long-term proximity remains real:** Under `DE441`, ELS25A still sits just `0.122 AU` inside Neptune's orbit, and **`19/65` (`29%`)** clones enter temporary `1:-1` capture elsewhere inside `[-300, +300] kyr` (consistent with Shapley's `~21%` duty cycle over `+-2 Myr`).

## 2. Zero-DES holdout confirms the 2014-2018 DES precoveries and Sep 2026 positions
Fitting **only** the `63` non-DES observations (`47 Rubin X05 + 14 DECam 2025-26 + 2 Guillochon 2017 ESO VST`, holding out all `7` DES 2014-2018 detections and both Sep 2026 W84 detections) yields `a_bary = 29.94652 AU`, `e = 0.336451`, `i = 136.31965 deg` (`train 2D RMS = 0.194"`):
- **Blind DES 2014-2018 (`N = 7`):** `2D RMS = 0.434"`, `max = 0.647"` (`0.507"`, `0.647"`, `0.021"`, `0.404"`, `0.431"`, `0.537"`, `0.068"`; ADES-weighted fit: `2D RMS = 0.819"`, `max = 1.22"`) inside the `+-15"` to `+-54"` 2025-26-only uncertainty box (`p < 1e-14` by chance).
- **Blind Sep 2026 W84 (`N = 2`):** `2D RMS = 0.165"` (`0.162"` and `0.169"`; ADES-weighted `0.282"`).
- **Direct transient check & reconciliation of Shapley's `S = 2.4` on 19 unused DES frames:** `2018-11-26` (`i = 23.97`) is visible in Legacy Surveys DR10 `i`-band at `4.86 sigma` (`0.00", -0.25"`) while `g = 0.42 sigma` and `z = 0.25 sigma` (transient, not a static background source). Rubin `H_r = 9.81` predicts `r = 24.13` in Nov 2017—matching Guillochon's VST measurement (`r = 24.15 +/- 0.13`) to `0.02 mag`—while Rubin and 2025-26 DECam show `~0.5-0.7 mag` peak-to-peak lightcurve scatter. Partitioning 26 marginal single-exposure DES frames into the 7 brightest single-frame detections (`S = 6.1` measured vs `5.2` injected) versus the unselected complement of 19 frames introduces selection-split (Eddington) bias plus rotational troughs, naturally depressing the unused-frame stack relative to unconditional injections.

## Conclusion
ELS25A is a genuine, uncatalogued, 11.7-year-arc high-perihelion retrograde outer Solar System body (`a_bary = 29.947 AU`, `q = 19.871 AU`, `i = 136.320 deg`, `H_r ~ 9.8`)—the 12th known `i > 90 deg, q >= 15 AU` object in JPL SBDB and the innermost of that class (`5.7 AU` inside `(471325) Taowu`). However, it is **currently circulating** just inside Neptune's `1:-1` resonance (`P_circ = 26.4 kyr`) rather than actively librating today; future dynamical integrations for outer-Solar-System resonances should initialize planets from JPL `DE440/DE441` rather than `astropy`'s `builtin` (`ERFA plan94`) ephemeris.
