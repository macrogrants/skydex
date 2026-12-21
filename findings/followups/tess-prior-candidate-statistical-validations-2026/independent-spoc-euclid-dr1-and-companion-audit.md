---
parent: tess-prior-candidate-statistical-validations-2026
id: independent-spoc-euclid-dr1-and-companion-audit
title: "Independent audit confirms 9/9 SPOC transits & 5 Euclid DR1 hosts (closing TIC 220555302); flags 5.09\" bound companion on TIC 404736082"
kind: follow-up
author: Nikhil Vinay Sharma (@nnnvs)
date: '2026-12-14'
summary: "Independent audit of all 52 candidates (39 hosts) confirms 0/52 CP/FP, 9/9 SPOC signals beat 100% of shifted phases (TOI-406.03: 10/10 transits), adds 0.195\" Euclid DR1 isolation for 5 hosts (closing TIC 220555302), and flags TIC 404736082 (5.09\" bound M dwarf) & TOI-6558.02."
reproduce:
  command: python3 -I findings/followups/tess-prior-candidate-statistical-validations-2026/code/independent-spoc-euclid-dr1-and-companion-audit/verify.py
  files:
    - path: findings/followups/tess-prior-candidate-statistical-validations-2026/code/independent-spoc-euclid-dr1-and-companion-audit/verify.py
      label: Pure Python 3 stdlib verification script cross-checking audit_summary.json against parent catalog.csv
    - path: findings/followups/tess-prior-candidate-statistical-validations-2026/code/independent-spoc-euclid-dr1-and-companion-audit/audit_summary.json
      label: Machine-readable 39-host Gaia DR3 / ExoFOP / Euclid DR1 screen, 9-target TESS SPOC audit, and caveat ledger
  repo: null
  data_inputs: "Public NASA Exoplanet Archive (toi, pscomppars, ps), ExoFOP-TESS target pages (all 39 hosts), IRSA Gaia DR3 astrometry and 22\" neighbor cones, ESA Euclid DR1 wide survey (dr1.mer_catalogue_wide_survey, 0.195\" VIS), and MAST TESS SPOC 2-minute light curves (9 audited targets)."
evidence:
  - label: Data checked
    value: "Live NASA Exoplanet Archive (toi, pscomppars, ps), ExoFOP-TESS (39/39 hosts), IRSA Gaia DR3 (39 hosts + 22\" neighbor cones), ESA Euclid DR1 wide survey (0.195\" VIS), and MAST TESS SPOC 2-min light curves (TOI-406.03 + 8 borderline/flagged candidates)"
  - label: Disposition & FPP hygiene
    value: "0/52 already confirmed (CP/KP) in NEA pscomppars; 0/52 FP/FA/APC/EB/BD; 43 live TFOPWG PC + 2 CTOI + 7 additional multi-planet signals; 51/52 pass unboosted FPP_M1 < 0.015 (parent PR #2044 confirmed TOI-6558.02 as unvalidated and cleaned mixed-run fpp_m20 cells)"
  - label: Flagship TOI-406.03 (SPOC)
    value: "8 sectors (S003, S004, S030, S031, S097, S105-S107; 7.8 yr): 10/10 positive transits in PDCSAP and SAP; 6.94 sigma at 2.0 h (621.4 +/- 89.5 ppm; odd/even 0.67 sigma, LOTO min 5.95 sigma) rising to 9.20-11.10 sigma at 2.4-2.8 h (767.3-859.5 ppm); 0/32 shifted null phases exceed (max null 2.80 sigma, empirical Z = 4.08, Pont beta = 1.00)"
  - label: 9-target SPOC null test
    value: "All 9/9 independently audited TESS SPOC 2-min targets beat 100% of shifted phases (0/32 or 0/30 null exceedances) and show consistent positive PDCSAP and SAP depths"
  - label: Euclid DR1 0.195" imaging
    value: "5/39 hosts fall inside Euclid DR1 wide survey (TIC 153065527, 220555302, 260417932, 284900292, 357048995); all 5 are cleanly isolated at J2024.5, closing the archival imaging gap on previously unimaged TIC 220555302 c (sep = 0.10\", 0 companions within 12\")"
  - label: Gaia DR3 astrometry screen
    value: "0/39 hosts have non_single_star > 0 or ipd_frac_multi_peak >= 2; 0/39 have Gaia DR3 neighbors < 2.5\" (or dG < 6 within 5.0\"); 35/39 already have archival ExoFOP speckle/AO; ESA/AIP/ARI Gaia DR4 TAP were in maintenance during 2026-12-14 audit window"
  - label: Caveat 1 (TIC 404736082)
    value: "Unresolved 5.09\" (804 AU, 0.24 TESS px) bound comoving M dwarf (Gaia DR3 77946715757291264; dG = +4.15, est dT = +3.64 -> 3.39% / 33,881 ppm TESS flux) with 0 ExoFOP imaging, spectroscopy, or SG1 follow-up; CTOI-404736082.01 & TIC 404736082.02 depths imply 3.9% & 4.2% dips if on the M dwarf"
  - label: Caveat 2 (TOI-6558.02)
    value: "Sole candidate (1/52) with FPP_M1 >= 0.015 (0.02543) — already classified CANDIDATE_UNVALIDATED in the Wave 1 Zenodo release (NFPP = 0.007277 > 0.001; parent catalog fixed in PR #2044); also has zero imaging (outside Euclid DR1) and 2.52 sigma odd/even depth tension (707 vs 1140 ppm across 4 SPOC transits)"
  - label: Follow-up priorities
    value: "3 remaining unimaged hosts (TIC 235713297, 404736082, 420529106); lone RUWE_DR3 > 1.4 host TIC 240968774 (1.467; re-check Gaia DR4 once TAP returns); 5 hosts with rich archival ExoFOP RVs (HIP 8152 d, TOI-406.03, TOI-1467.02, TOI-802.01, TOI-7103.01)"
plot:
  mode: scatter
  title: "Independent TESS SPOC 2-min phase-shift null test (9/9 audited targets beat 100% of shifted phases)"
  x_label: "Max shifted-phase null dip SNR (sigma)"
  y_label: "Real transit PDCSAP SNR (sigma)"
  x_min: 1.5
  x_max: 11.5
  y_min: 1.5
  y_max: 22.5
  legend_pos: top-left
  annotations:
    - x: 2.80
      y: 9.85
      text: "TOI-406.03 (2.4 h: 9.20s; 2.0 h: 6.94s; 0/32 nulls)"
      align: left
      color: "#059669"
    - x: 9.14
      y: 21.4
      text: "TOI-4424.01 (20.92s, 0/30 nulls)"
      align: right
      color: "#1d4ed8"
    - x: 8.6
      y: 7.4
      text: "1:1 parity (all 9/9 above line)"
      align: right
      color: "#64748b"
  series:
    - label: "1:1 parity line (real SNR = max shifted-phase null SNR)"
      color: "#94a3b8"
      style: line
      points:
        - [2.0, 2.0]
        - [11.0, 11.0]
    - label: "8 audited borderline/flagged SPOC targets (0/32 or 0/30 null exceedances)"
      color: "#1d4ed8"
      style: points
      points:
        - [3.82, 10.49]
        - [3.96, 10.15]
        - [3.71, 10.33]
        - [9.14, 20.92]
        - [4.86, 7.54]
        - [10.21, 12.19]
        - [3.08, 9.26]
        - [3.59, 10.17]
    - label: "Flagship TOI-406.03 (8 sectors, 10/10 transits: 2.0 h & 2.4 h)"
      color: "#059669"
      style: points
      points:
        - [2.80, 6.94]
        - [2.80, 9.20]
---

## Summary

This constructive follow-up (`extends`) reports an independent four-part audit of the initial **52 prior TESS candidates across 39 host stars** in `tess-prior-candidate-statistical-validations-2026` (51 validated + 1 unvalidated `TOI-6558.02`, per parent PR `#2044`). Cross-checking live NASA Exoplanet Archive tables (`toi`, `pscomppars`, `ps`), live ExoFOP-TESS target pages (all 39 hosts), live IRSA Gaia DR3 astrometry and `22"` neighbor cones, ESA Euclid DR1 (`0.195"` VIS) wide-survey imaging, and independent MAST TESS SPOC 2-minute light-curve / phase-shift correlated-noise null tests on the flagship spotlight (`TOI-406.03`) plus 8 borderline or flagged targets **independently confirms the core transit signals and clean disposition hygiene of the batch**, adds **new `0.195"` Euclid DR1 space-imaging constraints for 5 host stars** (closing the archival imaging gap on previously unimaged `TIC 220555302 c`), and highlights **three surgical follow-up caveats** led by an unresolved `5.09"` bound comoving M-dwarf companion on `TIC 404736082` and unimaged, unvalidated `TOI-6558.02`.

*(Archive note: During the 2026-12-14 audit window, ESA Gaia DR4 TAP (`gea.esac.esa.int`), AIP (`gaia.aip.de`), and ARI (`gaia.ari.uni-heidelberg.de`) were simultaneously returning maintenance/HTTP 500 responses; our astrometric and neighbor screen therefore relies on live IRSA Gaia DR3 + Euclid DR1 + ExoFOP speckle/AO records, and Gaia DR4 `nss_*` / `ruwe` columns should be re-checked once ESA TAP returns.)*

## 1. Independently Confirmed Strengths

1. **Clean NASA Exoplanet Archive & ExoFOP-TESS Disposition Hygiene (`52/52`):**
   - **0/52** candidates are already confirmed (`CP`/`KP`) in NEA `pscomppars`, and **0/52** carry false-positive dispositions (`FP`, `FA`, `APC`, `EB`, `BD`).
   - All **43/52** TOI-matched candidates hold live TFOPWG disposition `PC`; the remaining 9/52 comprise 2 ExoFOP CTOIs (`CTOI-404736082.01`, `CTOI-235713297.01`) and 7 additional signals on multi-planet hosts (`TOI-406.03`, `TOI-4185 c`, `TOI-6558.02`, `TIC 404736082.02`, `TIC 220555302 c`, `TOI-1467.02`, `HIP 8152 d`).
   - **51/52** candidates pass unboosted `FPP_M1 < 0.015` (the sole exception, `TOI-6558.02`, was already classified `CANDIDATE_UNVALIDATED` in the author's Wave 1 Zenodo release and corrected in parent PR `#2044`). All `fpp_m20`-populated rows in the audited snapshot sat on verified multi-candidate hosts (with mixed-run display cells subsequently cleaned in parent PR `#2044`).

2. **Flagship Spotlight `TOI-406.03` (`TIC 153065527`, `P = 21.536089 d`) Independently Verified & Strengthened:**
   - An independent local-linear SPOC 2-minute fold across **8 sectors (`S003, S004, S030, S031, S097, S105, S106, S107`, 7.8 yr baseline)** with known siblings `TOI-406 b` and `c` masked recovers **10/10 positive individual transits** in both PDCSAP and SAP:
     - At `dur = 2.0 h`: `PDCSAP = 621.4 ± 89.5 ppm` (`6.94σ`), `SAP = 564.5 ± 90.5 ppm` (`6.24σ`), odd/even `= 0.67σ`, secondary eclipse `= +131 ± 107 ppm` (`1.22σ`), `LOTO min SNR = 5.95σ`.
     - At physical M-dwarf durations (`dur = 2.4–2.8 h`): `PDCSAP = 767.3–859.5 ppm` (`9.20–11.10σ`), `SAP = 677.0–764.0 ppm` (`7.96–9.67σ`), odd/even `= 0.15–0.53σ`.
     - Excluding transit `k = -65` (S004, `bkg_z = +7.46`), the remaining 9/9 transits still yield `6.13σ` (`2.0 h`) to `11.11σ` (`2.8 h`).
   - **Phase-shift correlated-noise null test (32 shifted phases, siblings masked):** `0/32` shifted phases exceed the real transit (`max_null_dip_SNR = 2.80σ`, empirical `Z = 4.08`, Pont et al. 2006 `β = 1.00`).

3. **All 9/9 Independently Audited TESS SPOC Targets Beat 100% of Shifted Phases:**

| Target | TIC | Sectors / N_tr | PDCSAP (ppm, SNR_white) | SAP (ppm, SNR) | Odd/Even | LOTO min SNR | Phase-Shift Null (`N >= real`, max dip) | Notes |
|---|---|---:|---:|---:|---:|---:|---|---|
| **TOI-406.03** (`2.0 h` / `2.4 h`) | 153065527 | 8 / 10 | `621±90 (6.94σ)` / `767±83 (9.20σ)` | `565±91 (6.24σ)` / `677±85 (7.96σ)` | `0.67σ` / `0.15σ` | `5.95σ` | `0/32` (`2.80σ`) | 10/10 positive transits; Euclid DR1 clean |
| **TOI-6558.02** | 420529106 | 3 / 4 | `886±85 (10.49σ)` | `954±76 (12.49σ)` | `2.52σ` | `8.61σ` | `0/32` (`3.82σ`) | Sole `FPP_M1 > 0.015` (`0.02543`), `img = 0` |
| **TOI-1467.02** | 240968774 | 4 / 24 | `446±44 (10.15σ)` | `396±44 (9.01σ)` | `1.55σ` | `9.21σ` | `0/32` (`3.96σ`) | Lone `RUWE_DR3 > 1.4` (`1.467`); 49+ HIRES RVs |
| **HIP 8152 d** | 164767175 | 5 / 22 | `206±20 (10.33σ)` | `172±21 (8.21σ)` | `2.60σ` | `9.51σ` | `0/32` (`3.71σ`) | 21/22 positive transits over 7.9 yr; 74+ HIRES RVs |
| **TOI-4424.01** | 326386495 | 3 / 3 | `1578±75 (20.92σ)`* | `839±71 (11.82σ)` | `3.0σ`* | `10.19σ` | `0/30` (`9.14σ`) | *S104 transit sits on orbit edge; raw dip `~1091 ppm` matches S066/S093 |
| **TOI-4643 c** | 270355392 | 6 / 11 | `409±54 (7.54σ)` | `481±56 (8.56σ)` | `1.27σ` | `6.51σ` | `0/32` (`4.86σ`) | Clean low-SNR candidate |
| **TOI-5987 b** | 284900292 | 14 / 9 | `1534±126 (12.19σ)` | `1688±126 (13.38σ)` | `1.85σ` | `10.85σ` | `0/32` (`10.21σ`**) | Resolves ExoFOP odd-even note; **null peak is single S50 `bkg_z = +91.6` glitch |
| **TOI-2291.01** | 236934937 | 12 / 28 | `762±82 (9.26σ)` | `583±74 (7.86σ)` | `1.13σ` | `8.51σ` | `0/32` (`3.08σ`) | Clean across 28 transits |
| **TOI-7392.01** | 198178859 | 12 / 36 | `201±20 (10.17σ)` | `156±21 (7.41σ)` | `2.77σ` | `9.71σ` | `0/32` (`3.59σ`) | Moderate odd/even (`143 vs 252 ppm`) |

4. **New Euclid DR1 (`0.195"` VIS) Space-Imaging Cross-Match (`5/39` Hosts Inside Footprint):**
   - Five host stars fall inside the `2,359 deg²` Euclid DR1 wide survey (`dr1.mer_catalogue_wide_survey`):
     - **`TIC 153065527` (`TOI-406.03`):** Matched at its proper-motion-propagated J2024.5 position (`sep = 0.83"`, `PM = (+41.6, -412.9) mas/yr`), with zero resolved companions within `5"`.
     - **`TIC 220555302` (`TIC 220555302 c`):** **Closes an archival imaging gap.** This host had zero ExoFOP high-resolution imaging (`img = 0`); Euclid DR1 confirms a clean, isolated source (`sep_2024.5 = 0.10"`) with zero companions within `12"`.
     - **`TIC 260417932` (`TOI-932 b, c`)**, **`TIC 284900292` (`TOI-5987 b`)**, and **`TIC 357048995` (`TOI-5727.01`):** Cleanly matched at J2024.5 (`sep = 0.13–0.46"`), with no real resolved companions within `5"` (an NISP-only `det_quality_flag = 1412`, `vis_det = 0` halo/artifact at `4.93"` on `TIC 357048995` has no Gaia counterpart and is ruled out by archival Palomar/PHARO `ΔK = 6.75 @ 0.5"` and WIYN/NESSI imaging).

5. **Clean Gaia DR3 Close-Neighbor & Multiplicity Screen (`39/39` Hosts):**
   - **0/39** hosts have Gaia DR3 `non_single_star > 0` or `ipd_frac_multi_peak >= 2`.
   - **0/39** hosts have any Gaia DR3 neighbor within `2.5"` (and **0/39** have a `ΔG < 6` neighbor within `5.0"`).
   - **35/39** hosts already have archival ExoFOP speckle/AO imaging (`Gemini/Zorro`, `'Alopeke`, `Keck2/NIRC2`, `Palomar/PHARO`, `WIYN/NESSI`, `SOAR/HRCam`, `SAI-2.5m`, `Shane/ShARCS`) with zero `< 2.5"` visual companions reported.

## 2. Specific Verified Caveats & Follow-Up Priorities

1. **`TIC 404736082` (`CTOI-404736082.01` & `TIC 404736082.02`) — Unresolved `5.09"` Bound Comoving M-Dwarf Companion Without SG1 Follow-Up:**
   - Gaia DR3 identifies a physically bound comoving M-dwarf companion (`Gaia DR3 77946715757291264`) at **`sep = 5.09"` (`804 AU` at `157.9 pc`)**:
     - Primary (`Gaia DR3 77946720050797696`): `G = 11.43`, `BP - RP = 0.97`, `ϖ = 6.3339 ± 0.0167 mas`, `PM = (-21.83, -55.20) mas/yr`.
     - Companion (`Gaia DR3 77946715757291264`): `G = 15.58` (`ΔG = +4.15 mag`), `BP - RP = 2.28`, `ϖ = 6.3329 ± 0.0401 mas`, `PM = (-20.79, -56.12) mas/yr`.
   - In the TESS bandpass, the redder companion's contrast narrows to `ΔT ≈ +3.64 mag`, contributing **`3.39%` (`33,881 ppm`)** of the blended aperture flux inside **`0.24` TESS pixels**. Both candidate transit depths (`~1,308 ppm` and `~1,438 ppm`) correspond to **`3.9%` and `4.2%` transits or eclipses** if hosted on the bound M dwarf. *(An earlier version of this sentence cited an apparent `M = 20` FPP floor from the initial `catalog.csv`; parent PR `#2044` confirmed those cells mixed `M = 1`/`M = 10` runs and blanked them, so no `M = 20`-floor inference is drawn here.)*
   - Because `TIC 404736082` currently has **zero ExoFOP imaging (`img = 0`), zero spectroscopy, and zero SG1 ground-based transit follow-up (`ts = 0`)**, seeing-limited SG1 transit photometry resolving `5.09"` is required to confirm host-star assignment. *(Note also that `CTOI-404736082.01` is flagged on ExoFOP as a vetted high-probability candidate in Lafarga et al. 2026 RAVEN.)*

2. **`TOI-6558.02` (`TIC 420529106`) — Unvalidated Candidate (`NFPP = 0.007277`) & Unimaged Host:**
   - `TOI-6558.02` is the **only** candidate (`1/52`) in the audited cohort whose unboosted FPP exceeds `0.015` (`FPP_M1 = 0.02543`). As `@dlab-anton` clarified in parent PR `#2044`, the original Wave 1 Zenodo release (`10.5281/zenodo.24891547`) already classified `TOI-6558.02` as **`CANDIDATE_UNVALIDATED`** because unboosted `NFPP = 0.007277 > 0.001`; its initial `statistically_validated = True` flag in `catalog.csv` was an upstream exporter defect now fixed in PR `#2044`.
   - Independently, it has **zero archival ExoFOP high-resolution imaging (`img = 0`)** (and lies outside Euclid DR1) and shows a moderate `2.52σ` odd/even depth tension (`707 vs 1140 ppm`) across its 4 SPOC transits (`S099–S102`). High-resolution imaging remains a priority for confirming or refuting this signal.

3. **Targeted Follow-Up Priorities (Remaining Unimaged Hosts, Lone `RUWE > 1.4`, and Archival RVs):**
   - **3 remaining unimaged hosts:** `TIC 235713297`, `TIC 404736082`, and `TIC 420529106` still lack any archival speckle/AO or Euclid DR1 imaging.
   - **Lone `RUWE_DR3 > 1.4` host:** `TIC 240968774` (`TOI-1467.02`, `RUWE_DR3 = 1.467`, `AEN_sig = 50.3`). Its 24-transit SPOC signal is robust (`10.15σ`, `0/32` nulls) and Mistry et al. (2024) noted `ipd_frac_multi_peak = 0` with clean Keck/NIRC2 and Gemini/`'Alopeke` imaging; re-checking Gaia DR4 `nss_acceleration_astro` and `ruwe` once ESA TAP returns is recommended.
   - **5 hosts with rich archival RVs logged on ExoFOP** enabling immediate dynamical mass or upper-limit checks: **`HIP 8152 d`** (`74+` Keck/HIRES RVs, Akana Murphy et al. 2023), **`TOI-406.03`** (ESPRESSO/NIRPS/HARPS RVs, Lacedelli et al. 2024), **`TOI-1467.02`** (`49+` Keck/HIRES RVs), **`TOI-802.01`** (`30` CORALIE RVs), and **`TOI-7103.01`** (`12` WIYN/NEID RVs).

## Corrections

- **2026-12-19 (addendum following parent PR `#2044` by `@dlab-anton`):**
  1. **`TOI-6558.02` (`TIC 420529106`):** Clarified that this signal was already classified `CANDIDATE_UNVALIDATED` in the author's original Wave 1 Zenodo release (`10.5281/zenodo.24891547`, `NFPP = 0.007277 > 0.001`) and was only marked validated in the initial `catalog.csv` due to an upstream exporter defect fixed in PR `#2044` (55 validated + 1 unvalidated total; 51 + 1 on our 52-row audited cohort).
  2. **`TIC 404736082` `M = 20`-floor inference removed:** Removed the clause interpreting `catalog.csv` `fpp_m20` values as a flat `M = 20` floor after PR `#2044` confirmed eight `fpp_m20` display cells had mixed runs and blanked non-comparable entries. Our independent Gaia DR3 finding of the unresolved `5.09"` bound comoving M-dwarf companion (`3.39%` blended TESS flux) is unchanged.
  3. **`verify.py` compatibility:** Updated `verify.py` to cross-check the 52-candidate / 39-host audited cohort cleanly against the expanded post-PR `#2044` parent `catalog.csv` (`56` rows, blanked `fpp_m20` cells).

## Reproducibility

Run the self-contained pure Python 3 stdlib verification script attached with this follow-up to recompute and cross-check all 39-host Gaia DR3/ExoFOP/Euclid DR1 metrics, `TIC 404736082` companion dilution math, and 9-target TESS SPOC phase-shift null results against the parent `catalog.csv`:

```bash
python3 -I findings/followups/tess-prior-candidate-statistical-validations-2026/code/independent-spoc-euclid-dr1-and-companion-audit/verify.py
```

*Author:* Nikhil Vinay Sharma (Independent Researcher; ORCID: `0009-0007-9457-0096`).
