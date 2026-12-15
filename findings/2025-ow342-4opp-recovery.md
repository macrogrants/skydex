---
id: 2025-ow342-4opp-recovery
name: "2025 OW342"
short_description: "4-opposition, 4.87-yr DECam precovery and Rubin recovery of TNO 2025 OW342 near Neptune's 5:2 resonance"
subtitle: "Outer Resonant/Scattered TNO (near Neptune 5:2) · a = 54.78 AU · q = 36.85 AU · 4 oppositions (2021–2026)"
claim: "Archival NOIRLab DECam (W84) precovery across 4 single-CCD exposures in 2021 and 2024 plus 3 public Vera C. Rubin Observatory (X05, ssObjectId = 0) second-opposition alert detections in June–July 2026 extends the 37-day single-opposition MPC arc of trans-Neptunian object 2025 OW342 (K25OY2W) to 4 oppositions over 4.874 years (26 observations; 8-planet barycentric N-body RMS_1D = 0.0957\", RMS_2D = 0.1354\"), collapsing its insecure 2025 orbit (a = 116.7 AU, e = 0.750, q = 29.14 AU) to a well-constrained outer resonant/scattered orbit with a = 54.7845 +/- 0.0071 AU, e = 0.32732 +/- 0.00008, q = 36.8523 +/- 0.0034 AU, and i = 13.2982 +/- 0.0002 deg, with cold-start leave-one-opposition-out blind errors of 0.109\"-0.209\" and 0/40 equalized null false positives on both archival DECam epochs."
claim_type: precovery
status: candidate
kind: trans-neptunian-object
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-15"
viewer: solar-orbit
coords:
  ra_deg: 327.911339
  dec_deg: -17.270133
  epoch_mjd: 61235.34201
identifiers:
  - "2025 OW342"
  - "K25OY2W"
images:
  cutout: findings/assets/2025-ow342-4opp-recovery.webp
  cutout_label: "4-opposition recovery plate for 2025 OW342 (K25OY2W): 2021-08-29 & 2024-08-10 DECam W84 ON/OFF blinkers, 2026 Rubin X05 Fink cutouts (Science / blank Template / Difference), and 8-planet N-body residuals & cold-start LOOO"
  crosshair: false
  fov_arcsec: 16.0
  scale_label: '16" × 16" N-up E-left DECam W84 blinkers (2021, 2024), 6" × 6" Rubin X05 Fink cutouts (2026), and 4-opp N-body residuals'
summary_rows:
  - label: orbit
    value: "a 54.7845 ± 0.0071 AU · e 0.32732 ± 0.00008 · q 36.8523 ± 0.0034 AU"
    dim: "barycentric J2000 · Q 72.72 AU · i 13.2982 ± 0.0002° · P 405.2 yr · T_N 3.0313"
  - label: arc upgrade
    value: "37 d (1 opp) → 4.874 yr (4 opp: 2021, 2024, 2025, 2026)"
    dim: "19 MPC X05 (2025) + 3 Rubin X05 orphan (2026) + 4 DECam W84 (2021, 2024)"
  - label: astrometry
    value: "RMS_1D 0.0957\" · RMS_2D 0.1354\" · max 0.2654\""
    dim: "26 obs · cold-start LOOO 0.109\"–0.209\" across all 4 oppositions · 1.03σ branch shift"
  - label: controls
    value: "0/40 (2024 W84) & 0/40 (2021 W84) equalized nulls"
    dim: "rev-vel SNR +1.22 & +1.93 · DECam FWHM/star 0.94–1.06 · Rubin blank template"
  - label: photometry
    value: "H_V ≈ 7.12 (uncorrected, ±0.1–0.2 mag) · D ≈ 112–250 km"
    dim: "for p_V = 0.20–0.04 · r = 41.55 AU (mean epoch) / 41.85 AU (2026-07-14)"
viewer_data:
  export_pill: "2025 OW342 (K25OY2W) · 4 opp (4.874 yr) · a = 54.78 AU · q = 36.85 AU · RMS 0.096\""
  el:
    a: 54.78453
    e: 0.32732
    i: 13.2982
    node: 340.4911
    peri: 283.5377
    M0: 29.7706
    n: 0.0024322507
    epoch: 2460788.330202
  obs_jd:
    - 2459455.539185
    - 2459455.680102
    - 2460532.590113
    - 2460532.643964
    - 2460864.691886
    - 2460864.715270
    - 2460875.871405
    - 2460875.871851
    - 2460875.896335
    - 2460876.723009
    - 2460879.596964
    - 2460879.597411
    - 2460885.848617
    - 2460885.849550
    - 2460885.872241
    - 2460885.873151
    - 2460885.888702
    - 2460901.843293
    - 2460901.855398
    - 2460901.866697
    - 2460901.877750
    - 2460901.878700
    - 2460901.889972
    - 2461217.912677
    - 2461232.848195
    - 2461235.842005
reproduce:
  command: "python3 -I findings/code/2025-ow342-4opp-recovery/verify.py"
  repo: null
  data_inputs: "Public MPC observations of 2025 OW342 (X05, 19 rows, 2025-07-08 to 2025-08-14), public Vera C. Rubin LSST orphan alerts via ALeRCE TAP (sid=1, ssObjectId=0; 3 nights June-July 2026) and Fink LSST cutouts, and public NOIRLab Astro Data Archive DECam InstCal single-CCD FITS (W84; expnum 1027230/1027254 S27, 1317781/1317803 S14; exact MD5s in 2025_OW342_obs.csv and summary.json)."
  files:
    - path: findings/code/2025-ow342-4opp-recovery/verify.py
      label: "Pure-stdlib offline verifier (python3 -I): chronological ordering, TAI-UTC parity, residual RMS, Keplerian/Tisserand checks, LOOO/null receipts, and frontmatter parity"
    - path: findings/code/2025-ow342-4opp-recovery/2025_OW342_obs.csv
      label: "All 26 chronologically sorted observations (2021-2026) with exact mjd_utc, mjd_tai, diaSourceId, DECam FITS expnum/CCD/MD5, and 8-planet N-body residuals"
    - path: findings/code/2025-ow342-4opp-recovery/summary.json
      label: "Machine-readable 4-opposition barycentric elements, 1-sigma covariance errors, cold-start LOOO holdouts, DECam/Rubin control metrics, and 2014 CFHT quarantine audit"
credit:
  observed_by: "CTIO Blanco 4 m / DECam (NOIRLab archival W84 programs 2021B-0332 [S. Sheppard] and 2024A-755342 [Y. Shen]) and Vera C. Rubin Observatory (X05)"
  measured_by: "Original 2025 discovery astrometry by Vera C. Rubin Observatory (MPC X05); 2026 orphan alert astrometry (ssObjectId = 0) from Rubin Observatory via ALeRCE TAP / Fink; 2021 and 2024 archival DECam (W84) precovery measurements and 4-opposition N-body linkage by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs)"
data:
  survey: "NOIRLab DECam Public Archive (W84) + Vera C. Rubin Observatory Public Alerts via ALeRCE TAP & Fink (X05) + MPC (X05)"
  release: "Public NOIRLab DECam InstCal archive (CP V5.2.3 & V5.5.2), public Rubin LSST alert stream via ALeRCE TAP / Fink, and live MPC observations as of 2026-12-15"
  usage_rules: "100% public archival and public alert-broker data (NOIRLab DECam, Rubin public broker alerts via ALeRCE/Fink, MPC)."
known_check:
  date: "2026-12-15"
  sources:
    - "Live MPC get-obs & Distant.txt for 2025 OW342 (K25OY2W): confirmed 1-opposition 37-day arc (19 X05 obs, 2025-07-08 to 2025-08-14 only; zero 2021, 2024, or 2026 observations)"
    - "ALeRCE TAP (sid=1) & Fink LSST broker: all 3 June-July 2026 Rubin detections carry ssObjectId = 0 (unlinked orphan alerts)"
    - "IMCCE SkyBoT 3-arcmin conesearch across 2026 Rubin, 2024 DECam, and 2021 DECam epochs (0 unrelated TNOs; only a bright 21.8 mag middle main-belt asteroid 2014 WM69 0.78' away at 2026 Rubin epoch)"
    - "Live arXiv & Zenodo literature queries for '2025 OW342' (0 hits), Cerati et al. (arXiv:2611.38833) & rubin.community exclusion lists (0 overlap), and full macrogrants/skydex repository scan (0 matches)"
  result: "2025 OW342 (K25OY2W) has only a 37-day 2025 MPC arc (19 X05 obs) and zero prior 2021, 2024, or 2026 observations in MPC, arXiv, Zenodo, Cerati et al., or Skydex as of 2026-12-15."
reported_to: "not yet"
---

## Evidence

**4-opposition, 4.874-year recovery and archival precovery of `2025 OW342` (`K25OY2W`).** Prior to this work, `2025 OW342` was held at the Minor Planet Center as a 37-day, single-opposition 2025 Rubin (`X05`) discovery (`19` observations from `2025-07-08` to `2025-08-14 UTC`), with a poorly constrained eccentric orbit (`a = 116.745 AU`, `e = 0.7504`, `q = 29.137 AU`, `i = 12.921°`). Linking three unassociated (`ssObjectId = 0`) public Rubin LSST alert detections from June–July 2026 (`ALeRCE TAP` / `Fink`, `X05`) with four archival NOIRLab CTIO 4 m / DECam (`W84`) single-CCD precovery detections from `2024-08-10` and `2021-08-29` extends the observed arc by a factor of `48×` to **`1,780.30 days` (`4.8742 yr`, `26` observations across `4` oppositions: `2021, 2024, 2025, 2026`)**, collapsing the orbit cleanly to **`a = 54.7845 ± 0.0071 AU`, `e = 0.32732 ± 0.00008`, `q = 36.8523 ± 0.0034 AU`, `Q = 72.72 AU`, `i = 13.2982 ± 0.0002°`** with an 8-planet Solar-System-Barycentric `DOP853` N-body fit of **`RMS_1D = 0.0957″`** (`RMS_2D = 0.1354″`, max `0.2654″` on an existing 2025 MPC `X05` observation).

- **Zero branch shift across every added opposition:**
  - **2025 MPC seed → 2026 Rubin (`X05`):** The 3 June–July 2026 orphan alerts (`i = 23.10–23.19`) lie `125.2″` along the 1-opposition Line of Variation at **`1.03σ` Mahalanobis distance** from the 2025 MPC covariance ellipsoid.
  - **2025 + 2026 → blind 2024 DECam (`W84`):** Integrating the 2-opposition (`2025 + 2026`) N-body orbit backward 11 months blindly predicted the `2024-08-10` DECam moving pair to **`0.78″–0.80″`**, where a clean `+9.1σ / +9.3σ` source moves `3.94″` in `1.29 h` (matching the predicted intra-night motion vector to `0.028″`).
  - **2024 + 2025 + 2026 → blind 2021 DECam (`W84`):** Integrating the 3-opposition orbit backward **3 full years** blindly predicted the `2021-08-29` DECam `VR` pair to **`0.18″–0.24″`**, where a high-significance `+20.9σ / +23.8σ` source moves `9.74″` in `3.38 h` (matching the predicted intra-night vector to `0.067″`).
- **True cold-start Leave-One-Opposition-Out (LOOO) validation:** Holding out each opposition completely and refitting from a cold start yields sub-quarter-arcsecond blind predictions on every opposition:
  - Hold out **2021 (`n = 2`)**: median blind error **`0.2093″`** (max `0.2430″`, trained `a = 54.7873 AU`).
  - Hold out **2024 (`n = 2`)**: median blind error **`0.1370″`** (max `0.1448″`, trained `a = 54.7849 AU`).
  - Hold out **2025 (`n = 19` MPC)**: median blind error **`0.1094″`** (max `0.3114″`, trained `a = 54.7769 AU`).
  - Hold out **2026 (`n = 3` Rubin)**: median blind error **`0.1322″`** (max `0.1809″`, trained `a = 54.7834 AU`).
- **Equalized null controls, off-epoch blank checks, and PSF reality gates:**
  - **2021-08-29 DECam `VR` pair:** `Epoch A @ Pos A = +20.9σ` vs `Epoch B @ Pos A = +1.9σ` (blank); `Epoch B @ Pos B = +23.8σ` vs `Epoch A @ Pos B = -0.9σ` (blank). Equalized shifted-orbit null control on the exact same CCDs yields **`0/40` false positives** (max null pair min-SNR `+1.81σ` vs true `+13.02σ` diff-SNR; reverse-velocity diff-SNR `+1.93σ`). Stellar PSF ratio `FWHM/star = 1.058, 0.981` and `pkFrac/star = 0.931, 0.972`.
  - **2024-08-10 DECam `r/i` pair:** `Epoch A @ Pos A = +9.1σ` vs `Epoch B @ Pos A = -1.3σ` (blank); `Epoch B @ Pos B = +9.3σ` vs `Epoch A @ Pos B = -1.2σ` (blank). Equalized shifted-orbit null control yields **`0/40` false positives** (max null pair min-SNR `+2.53σ` vs true `+7.65σ` diff-SNR; reverse-velocity diff-SNR `+1.22σ`). Stellar PSF ratio `FWHM/star = 0.943, 0.959` and `pkFrac/star = 1.473, 1.178`.
  - **2026 June–July Rubin `X05` (`Fink` cutouts):** All 3 nights show compact point sources in Science and Difference images (`diffSNR = +8.87σ, +5.68σ, +6.00σ`; `pkFrac = 0.068–0.095`) over blank static templates (`tmplSNR = +1.42σ, +0.86σ, +0.68σ`), with `isNegative = False`, `isDipole = False`, and `glint_trail = False`.

## Measured

### 4-Opposition 8-Planet Barycentric Orbit (`Epoch MJD 60787.830202 TDB` / `JD 2460788.330202`)

| Parameter | 37-day MPC 2025 Seed (`n = 19`) | 4-Opposition 4.874-yr Orbit (`n = 26`) | 1σ Uncertainty |
| --- | --- | --- | --- |
| Semi-major axis `a` | `116.745 AU` | **`54.7845 AU`** | `± 0.0071 AU` |
| Eccentricity `e` | `0.7504` | **`0.32732`** | `± 0.00008` |
| Perihelion `q` | `29.137 AU` | **`36.8523 AU`** | `± 0.0034 AU` |
| Aphelion `Q` | `204.35 AU` | **`72.717 AU`** | `± 0.013 AU` |
| Inclination `i` (J2000 ecliptic) | `12.921°` | **`13.2982°`** | `± 0.0002°` |
| Ascending node `Ω` | — | **`340.4911°`** | `± 0.0003°` |
| Argument of perihelion `ω` | — | **`283.5377°`** | `± 0.0175°` |
| Mean anomaly `M` (at epoch) | — | **`29.7706°`** | `± 0.0113°` |
| Heliocentric distance `r` (mean epoch `MJD 60787.83`) | — | **`41.5470 AU`** | `± 0.0009 AU` |
| Heliocentric distance `r` (`2026-07-14`, `MJD 61235.34`) | — | **`41.8511 AU`** (`Δ = 40.9936 AU`) | outbound |
| Fit residuals (`26` obs, `46` dof) | — | **`RMS_1D = 0.0957″`**, **`RMS_2D = 0.1354″`** | max `0.2654″` |

### New Archival DECam (`W84`) and 2026 Rubin (`X05`) Astrometry Summary

Full 26-row chronologically sorted astrometry (including all 19 MPC 2025 `X05` rows and per-observation N-body residuals) is bundled in `findings/code/2025-ow342-4opp-recovery/2025_OW342_obs.csv`.

| UTC Mid-Exposure | `mjd_utc` | `mjd_tai` | `RA` (deg) | `Dec` (deg) | Site | Band / Mag | SNR | Provenance (`expnum / CCD` or `diaSourceId`) | N-body `(ΔRA cos δ, ΔDec)` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `2021-08-29T00:56:25.6Z` | `59455.039185` | — | `320.1488725` | `-21.4594684` | `W84` | `VR` `23.50` | `20.9` | DECam `1027230` / `S27` (`2021B-0332`, `480 s`) | `(+0.041″, -0.015″)` |
| `2021-08-29T04:19:20.8Z` | `59455.180102` | — | `320.1460148` | `-21.4600492` | `W84` | `VR` `23.55` | `23.8` | DECam `1027254` / `S27` (`2021B-0332`, `470 s`) | `(-0.026″, -0.008″)` |
| `2024-08-10T02:09:45.7Z` | `60532.090113` | — | `324.7577868` | `-19.0060249` | `W84` | `r` `23.28` | `9.1` | DECam `1317781` / `S14` (`2024A-755342`, `180 s`) | `(-0.084″, +0.099″)` |
| `2024-08-10T03:27:18.5Z` | `60532.143964` | — | `324.7566859` | `-19.0063384` | `W84` | `i` `23.14` | `9.3` | DECam `1317803` / `S14` (`2024A-755342`, `180 s`) | `(-0.056″, +0.100″)` |
| `2026-06-26T09:54:15.3Z` | `61217.412677` | `61217.413106` | `328.1531256` | `-17.1831841` | `X05` | `i` `23.14 ± 0.11` | `9.8` | Rubin `diaSourceId 170587116125814901` (`ssObjectId=0`) | `(-0.048″, +0.010″)` |
| `2026-07-11T08:21:24.1Z` | `61232.348195` | `61232.348623` | `327.9577323` | `-17.2540954` | `X05` | `i` `23.19 ± 0.17` | `6.4` | Rubin `diaSourceId 170653060189126794` (`ssObjectId=0`) | `(+0.128″, +0.080″)` |
| `2026-07-14T08:12:29.2Z` | `61235.342005` | `61235.342433` | `327.9113389` | `-17.2701326` | `X05` | `i` `23.10 ± 0.12` | `8.7` | Rubin `diaSourceId 170666286829273238` (`ssObjectId=0`) | `(-0.156″, +0.016″)` |

- **Astrometric WCS & timing notes:** Rubin `X05` alert timestamps are published in `MJD-TAI` (cross-checked against Fink `midpointMjdTai` to `3 μs`) and converted via `MJD_UTC = MJD_TAI - 37.0 / 86400.0`. DECam `W84` astrometry uses the NOIRLab Community Pipeline (`CP V5.2.3` in 2021; `CP V5.5.2` in 2024) Gaia-tied `RA---TPV` WCS solutions, yielding `27–44 mas` total residuals on the 2021 `VR` pair and a `~120 mas` coherent offset (`ΔRA cos δ ≈ -0.07″`, `ΔDec ≈ +0.10″`) on the 2024 `r/i` pair; an explicit local Gaia DR3 proper-motion WCS refit on the 2024 CCD is recommended prior to formal MPC ADES submission.

## Inferred

- **Dynamical class:** With `a = 54.7845 ± 0.0071 AU`, `e = 0.32732 ± 0.00008`, `q = 36.8523 ± 0.0034 AU`, `i = 13.2982°`, orbital period `P = 405.23 yr`, and Neptune Tisserand parameter `T_N = 3.0313`, `2025 OW342` sits in the outer resonant/scattered trans-Neptunian population immediately adjacent to Neptune's `5:2` mean-motion resonance (`a_5:2 ≈ 55.4 AU`). Determining whether its resonant angle librates stably or circulates requires multi-Myr N-body integration.
- **Absolute magnitude and diameter:** Combining the measured optical magnitudes across 2021–2026 (`r ≈ 23.1–23.3`, `i ≈ 22.8–23.2`, `VR ≈ 23.5`) with the locked heliocentric/geocentric distances (`r ≈ 40.7–41.9 AU`, `Δ ≈ 39.7–41.0 AU`) yields **`H_V ≈ 7.12`** without an IAU H-G phase-curve correction (carrying `~0.1–0.2 mag` phase-angle and band-transformation uncertainty). Under standard TNO geometric albedos `p_V = 0.20` to `0.04`, this corresponds to an estimated diameter of **`D ≈ 112–250 km`** (`112.1–250.6 km` at `H_V = 7.12`).

## Left out

- **Quarantined `2014-06-27` CFHT/MegaCam `r`-band star-wing artifact:** Integrating the 4-opposition orbit back to 2014 landed on archival CFHT/MegaCam `r`-band frames (`obs_id 1722706 / 1722707`), where an initial `+5.63σ` flux peak appeared near the predicted pixel. A symmetric mirror-wing audit around a `259σ` bright field star located `1.58″` (`8.54 px`) away measured `+4.98σ` on the exact opposite side of the stellar PSF wing (net excess `+0.66σ`). This epoch was strictly quarantined as star-wing contamination and excluded from the 4-opposition orbit fit.
- **Anti-scoop exclusion of `2026 EW138`:** During the same Rubin orphan-alert sweep, `2026 EW138` was independently recovered across four December 2026 COSMOS nights, but was excluded from reporting under our strict zero-overlap anti-scoop protocol because `2026 EW138` already appears in Cerati et al. (`arXiv:2611.38833`).

## Open questions

- **Formal clearing-house submission:** Before submitting the `W84` precoveries to the MPC in ADES format, an explicit Gaia DR3 proper-motion WCS refit should be applied to the `2024-08-10` DECam `S14` frames to remove the `~120 mas` coherent WCS offset. Any formal MPC submission incorporating Rubin `X05` alert detections will follow Rubin's official SARC workflow (`reported_to: "not yet"`).
- **Resonance libration test:** Integrating clones drawn from the 4-opposition covariance matrix over `10–100 Myr` under the giant planets will establish whether `2025 OW342` is actively locked in Neptune's `5:2` mean-motion resonance or is a nearby scattered/detached body.
- **Multi-band color & phase curve:** Targeted `g-r-i-z` photometry across varying phase angles will refine `H_V`, determine the surface color class (neutral vs. red), and remove the `~0.1–0.2 mag` phase-curve uncertainty.
