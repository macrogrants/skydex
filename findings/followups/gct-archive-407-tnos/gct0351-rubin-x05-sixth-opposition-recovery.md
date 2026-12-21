---
parent: gct-archive-407-tnos
id: gct0351-rubin-x05-sixth-opposition-recovery
title: "6th-opposition Vera C. Rubin Observatory (X05) recovery of GCT0351 (6 nights, 70 detections, Dec 2026)"
kind: follow-up
author: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-9096"
date: "2026-12-20"
summary: "Independent 6th-opposition Vera C. Rubin Observatory (X05) recovery of Gioele Cerati's GCT0351 across 6 nights and 70 verbatim ALeRCE detections (2026-12-06..19, 13.05 d), extending its 5-year archival DECam arc (2020-02-05..2025-02-16) to 6 oppositions (6.87 yr)."
coords:
  ra_deg: 149.316969
  dec_deg: 2.379835
  epoch_mjd: 61393.329927
evidence:
  - label: Identity lock (4 proofs)
    value: "Orbital pole sep 0.012° (43.2″); r(2026-12-19) = 37.556 vs 37.564 AU (Δr = 0.008 AU), q = 36.993 vs 37.00 AU; fixed-5-element M0-only diff scatter 0.198″ across 70 obs (24× tighter than next-closest of 470 GCT rows at 4.700″); back-prop to 2020-02-05 hits DECam exp 930244 (217 s i, CCD N26)"
  - label: Rubin X05 arc & orbit
    value: "70 verbatim alerce_tap.lsst_detection rows across 6 nights (2026-12-06..19, 13.05 d); 10-body full-cov fit r_bary = 37.55 ± 0.04 AU, i = 20.25 ± 0.25°, χ²/dof = 0.820 (0.810 w/ SARC 0.01″ floor), cold LONO 0.116″; MBA/Trojan/Centaur rejected 9,758 / 4,454 / 983 σ"
  - label: Cutouts & catalog vetting
    value: "9/9 ALeRCE LSST Sci|Tmpl|Diff cutouts across all 6 nights visually verified (0 dipoles, 0 CRs; Dec 17 cleanly subtracts ~1.8″ E galaxy leaving 8.7σ PSF); 0 ssObjectId, 0 artifact flags, 0 Gaia DR3 < 5″, 0 SkyBoT/MPChecker matches"
  - label: Photometry (Bowell HG)
    value: "Red TNO (g − r = 0.893; 2 Lg, 27 Lr, 38 Li, 3 Lz): Lupton (2005) V(g,r) gives H_V = 8.18 (D = 69–154 km for p_V = 0.20–0.04); fixed band offsets give H_V = 7.93, consistent with parent H_V = 7.6"
  - label: SARC v0.16.0 dry-run PSV
    value: "GCT0351_X05.psv (70 rows, 6 nights < 30n, 70 >= 8 obs): passes fileformat (0 errors, 2 non-fatal rmsRA > 0.4″ warnings) and tno-window; archived dry-run only (not submitted to MPC or Rubin SARC)"
images:
  figure: findings/followups/gct-archive-407-tnos/assets/gct0351-rubin-x05-sixth-opposition-recovery/gct0351_rubin_cutouts.webp
  figure_caption: "Official ALeRCE LSST 6″×6″ (0.2″/px) Science | Template | Difference cutouts of GCT0351 across all 6 Rubin (X05) nights (2026-12-06..19). All 6 nights show a clean circular PSF dead center (0 dipoles, 0 CRs, 0 Gaia DR3 < 5″); Night 5 (2026-12-17, Lr = 23.30) cleanly subtracts a bright ~1.8″ E background galaxy leaving an ap3 = 8.7σ point source."
reproduce:
  repo: null
  command: python3 -I -W error findings/followups/gct-archive-407-tnos/code/gct0351-rubin-x05-sixth-opposition-recovery/verify.py
  data_inputs: "Parent catalog.csv (GCT0351 row); live ALeRCE TAP alerce_tap.lsst_detection / detection and LSST Stamp API cutouts (70 Rubin X05 detections, 2026-12-06..19); ESA Gaia DR3 TAP; IMCCE SkyBoT; MPC MPChecker; NOIRLab/Legacy Survey DR10 exposure archive (DECam exp 930244)."
  files:
    - path: findings/followups/gct-archive-407-tnos/code/gct0351-rubin-x05-sixth-opposition-recovery/verify.py
      label: "Zero-dependency stdlib verifier checking SARC v0.16.0 PSV compliance, parent catalog parity, pole separation, Bowell HG photometry, cutout QA, and pure-LF hygiene"
    - path: findings/followups/gct-archive-407-tnos/code/gct0351-rubin-x05-sixth-opposition-recovery/GCT0351_X05.psv
      label: "Archived dry-run Rubin SARC v0.16.0 ADES 2022 PSV with all 70 verbatim X05 detections (not submitted to MPC or SARC)"
    - path: findings/followups/gct-archive-407-tnos/code/gct0351-rubin-x05-sixth-opposition-recovery/summary.json
      label: "Audited 4-proof identity lock, 10-body orbit and LONO diagnostics, Bowell HG photometry, and 9-triplet cutout QA"
---

## Findings

An independent search of public Vera C. Rubin Observatory (`X05`) alert-stream detections (`alerce_tap.lsst_detection`) recovered **70 detections across 6 nights (`2026-12-06` to `2026-12-19`, `13.05 d`)** of **`GCT0351`**, originally discovered by Gioele Cerati (`@gioelecerati`) in `gct-archive-407-tnos` from 5-year archival DECam observations (`2020-02-05` to `2025-02-16`, `15` nights, `16` obs; provisional 2:1 resonant TNO with `a = 47.788 AU, e = 0.2257, i = 20.565°, Ω = 175.295°, ω = 355.675°, H_V = 7.6`, submitted to the MPC and awaiting designation). This live Rubin recovery extends `GCT0351` to **6 oppositions (`6.87 yr`)**.

### Four-Proof Identity Lock with `GCT0351`

1. **Orbital-pole & state agreement:** Comparing Cerati's published 5-year `GCT0351` elements (`i = 20.565°, Ω = 175.295°`) against the standalone 13-day Rubin orbit (`i = 20.576°, Ω = 175.308°`) gives an orbital-pole separation of **`0.012°` (`43.2″`)**, heliocentric distance `r(2026-12-19) = 37.556 AU` vs `37.564 AU` (`Δr = 0.008 AU`), and perihelion `q = 36.993 AU` vs `37.00 AU` (`Δq = 0.007 AU`), with minimum free-`M0` separation `0.0081°` (`29.2″`).
2. **Zero-free-element (`M0`-only) differential scatter:** Holding all five published `GCT0351` elements `(a, e, i, Ω, ω)` fixed verbatim and fitting only mean anomaly (`M0 = 345.533°`) across all 70 Rubin detections over `13.05 d` yields a **2D differential scatter of `0.198″`** (`σ_RA = 0.143″`, `σ_Dec = 0.137″`)—**`24×` tighter** than the next-closest of all 470 parent catalog rows (`GCT0099` at `4.700″`).
3. **Archival DECam `first_obs` smoking gun (`2020-02-05`):** Propagating `GCT0351` backward from its Dec 2026 phase to its exact catalog `first_obs = 2020-02-05` predicts `(RA = 136.4430°, Dec = +2.8774°)`, landing directly on deep `217 s` DECam (`W84`) `i`-band exposure **`930244`** (`c4d_200205_032224_ooi_i_v1.fits.fz`, `CCD N26`, `x = 1295, y = 2389`, taken `2020-02-05T03:22:24Z`).
4. **Independent 10-body Rubin orbit, cutouts & vetting:** All `70 / 70` `obsSubID` rows match live `alerce_tap.lsst_detection` verbatim (`0` nonzero `ssObjectId`, `0` `lsst_ss_detection` hits, `0` dipole/CR/bad/saturated/streak/edge/withdrawn flags, `0` ESA Gaia DR3 stars within `5″` on all 6 nights, `0` SkyBoT/MPChecker hits). An independent 10-body barycentric full-covariance fit (`dof = 134`) yields `r_bary = 37.55 ± 0.04 AU`, `i = 20.25 ± 0.25°`, `RMS_2D = 0.1749″` (`RMS_1D = 0.1237″`), **`χ²/dof = 0.820`** (`0.810` with SARC's `0.01″` error floor), cold-start 6-night leave-one-night-out median **`0.1164″`**, circular `e = 0` rejected at `73.4σ`, and MBA / Trojan / Centaur orbits rejected at `9,758 / 4,454 / 983 σ`. Nine official ALeRCE `Science | Template | Difference` cutout triplets spanning all 6 nights were visually verified (`0` dipoles, `0` CRs), including clean subtraction of a bright `~1.8″` E background galaxy on `2026-12-17` leaving an `ap3 = 8.7σ` circular point source dead center.

| Parameter | Parent `GCT0351` (DECam `W84`, 2020–2025) | Rubin `X05` Recovery (Dec 2026) | Combined / Comparison |
| :--- | :--- | :--- | :--- |
| Arc / Oppositions | `2020-02-05..2025-02-16` (`5.03 yr`, 5 opp) | `2026-12-06..19` (`13.05 d`, 6th opp) | **`6.87 yr` (`6` oppositions)** |
| Nights / Observations | `15` nights / `16` obs | `6` nights / `70` obs (`2 Lg, 27 Lr, 38 Li, 3 Lz`) | `21` nights / `86` obs total |
| Distance / Orbit | `a = 47.788 AU, e = 0.2257, q = 37.00 AU` | `r_bary = 37.55 ± 0.04 AU` (`a >= 48.2 AU` 1σ) | `r(Dec 19) = 37.556` vs `37.564 AU` |
| Orientation | `i = 20.565°, Ω = 175.295°, ω = 355.675°` | `i = 20.25 ± 0.25°` (13d fit `20.576°, 175.308°`) | Pole sep **`0.012°` (`43.2″`)** |
| Fit Quality / LONO | Archival DECam (`submitted_to_mpc = yes`) | `χ²/dof = 0.820` (`0.810` SARC); LONO `0.116″` | Fixed-5-elem `M0` diff **`0.198″`** |
| Photometry (`G = 0.15`) | `H_V = 7.6` (`D = 106–183 km`) | `g − r = 0.893`; `H_V = 8.18` (Lupton) / `7.93` (fixed) | `D = 69–154 km` (`p_V = 0.20–0.04`) |

### Photometry, Dry-Run ADES PSV & Scope

- **Red TNO color & Bowell HG (`G = 0.15`):** Nightly band medians (`g = 24.608, r = 23.715, i = 23.257, z = 22.960`) show a red surface color **`g − r = 0.893`**. At `r = 37.519 AU, Δ = 37.139 AU, α = 1.394°`, Lupton (2005) `V(g,r)` gives **`H_V = 8.18`** (`D = 69–154 km` for `p_V = 0.20–0.04`), whereas fixed band offsets give `H_V = 7.93` (`77–172 km`), both consistent with Cerati's `H_V = 7.6` within typical photometric/rotational and phase-curve scatter.
- **Rubin SARC `v0.16.0` dry-run PSV (`GCT0351_X05.psv`):** Attached with all `70` verbatim `alerce_tap.lsst_detection` rows (`trkSub = GCT0351`, `obsSubID = LSST-AP-DS-<diaSourceId>`, 3dp ms `obsTime`, verbatim `rmsRA`/`rmsDec`/`rmsCorr`, `astCat = Gaia3`, `photCat = LSST2502`, exact SARC `v0.16.0` headers). It passes `fileformat.py` (`0` format errors; `2` non-fatal `rmsRA > 0.4″` warnings on verbatim rows `171343537133060140` [`0.4204″`] and `171361149454909550` [`0.4199″`]) and `tno-window` (`6` nights `< 30n`, `70 >= 8` obs, `χ²/dof = 0.810 <= 2.0`).
- **Scope & Credit:** Discovery credit belongs solely to Gioele Cerati (`@gioelecerati`). `GCT0351_X05.psv` is provided strictly as an **archived dry-run (`not submitted` to the MPC or Rubin SARC)** because all 70 rows come from the Rubin alert stream (`LSST-AP-DS-*`) and `GCT0351` is awaiting MPC designation, enabling the discoverer to unite these 70 Rubin measurements with his archival DECam astrometry once designated or in DP2.
