---
id: decam-six-rubin-tno-precoveries
name: "Six Rubin TNOs: Independent DECam Astrometry and Orbits (Five First Precovered by Cerati)"
batch_count: 6
short_description: "Independent DECam astrometry for six Rubin TNOs (7–12 yr orbits); Cerati precovered five first; NA191 not in his list"
claim: "Fifty-four Gaia-DR3-calibrated archival CTIO DECam (W84) observations from 2013–2018 independently measure six single-opposition Vera C. Rubin Observatory (X05) trans-Neptunian objects, extending their 24–96 day X05 arcs to 7.0–12.4 year two-observatory orbits (W84 2D RMS = 0.065″–0.152″, reduced chi2 = 0.47–1.23). Five of them (2026 EX122, 2025 NK190, 2026 KO6, 2026 DF69, 2025 MF350) were first identified as DECam precoveries by Cerati (arXiv:2611.38833; Skydex rubin-discoveries-decam-precoveries, entry dated 2026-11-28, on Skydex since 2026-12-18), whose positions already gave 2026 EX122 a ≈ 155.8 AU; 2025 NA191 is not in his list. Our 11 DECam z-band detections from March 2018 give 2026 EX122 a consistent extreme TNO orbit (barycentric MJD 60000.0 TDB: a = 155.48 ± 0.32 AU, e = 0.7788, q = 34.387 AU, i = 3.0804°, 8.08 yr). All 54 W84 observations were accepted for processing by the MPC (2026-12-18T18:20:17.884_0000CQia); MPC WAMO (2026-12-19) flags all 54 as near-duplicates and does not name the source."
claim_type: measurement
status: reported
kind: tno-precovery-batch
uat:
  - Trans-Neptunian objects
  - Kuiper belt
  - Orbit determination
  - Astrometry
moving: true
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-18"
viewer: solar-orbit
coords:
  ra_deg: 181.380896
  dec_deg: -0.313278
  epoch_mjd: 58188.292627
identifiers:
  - "2026 EX122"
  - "2025 NK190"
  - "2026 KO6"
  - "2026 DF69"
  - "2025 MF350"
  - "2025 NA191"
images:
  crosshair: false
  fov_arcsec: 12.0
  cutout_label: 'CTIO DECam (W84) single-exposure archival precoveries for all 6 Rubin TNOs · 12.0" FOV (N up, E left)'
  scale_label: '2" (~50,000–65,000 km at 34–46 AU)'
  cutouts:
    - src: "findings/assets/decam-six-rubin-tno-precoveries/2026_ex122_2018_sz.webp"
      label: "2026 EX122 · DECam z · 2018-03-11 · z=22.72 · SNR 10.7"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-six-rubin-tno-precoveries/2025_nk190_2013_si.webp"
      label: "2025 NK190 · DECam i · 2013-09-26 · i=22.35 · SNR 23.5"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-six-rubin-tno-precoveries/2026_ko6_2014_vr.webp"
      label: "2026 KO6 · DECam VR · 2014-04-24 · VR=22.87 · SNR 15.4"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-six-rubin-tno-precoveries/2026_df69_2017_si.webp"
      label: "2026 DF69 · DECam i · 2017-01-28 · i=22.39 · SNR 13.4"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-six-rubin-tno-precoveries/2025_mf350_2018_sr.webp"
      label: "2025 MF350 · DECam r · 2018-09-08 · r=22.45 · SNR 15.0"
      crosshair: [0.50, 0.50]
    - src: "findings/assets/decam-six-rubin-tno-precoveries/2025_na191_2018_sr.webp"
      label: "2025 NA191 · DECam r · 2018-08-09 · r=23.30 · SNR 9.5"
      crosshair: [0.50, 0.50]
summary_rows:
  - label: Prior work
    value: "5 of 6 first precovered by Cerati (arXiv:2611.38833)"
    dim: "Skydex rubin-discoveries-decam-precoveries (dated 2026-11-28, on Skydex since 2026-12-18) · his 2026 EX122 a ≈ 155.8 AU · 2025 NA191 not in his list"
  - label: Lead eTNO (2026 EX122)
    value: "a 155.48 ± 0.32 AU · q 34.387 AU · e 0.7788"
    dim: "24 d -> 8.08 yr (MJD 60000.0 · 11 W84 + 18 X05 · RMS 0.098″)"
  - label: Full sample (6 TNOs)
    value: "54 clean W84 obs (2013–2018) across 6 X05 TNOs"
    dim: "Arcs from 24–96 d (X05 alone) to 6.96–12.41 yr"
  - label: Fit quality
    value: "W84 2D RMS 0.065″–0.152″ · red. chi2 0.47–1.23"
    dim: "8-planet DOP853 joint W84 + X05 fits (zero W84 positions in published MPC records)"
  - label: MPC status
    value: "Flagged near-duplicate (54/54, MPC WAMO 2026-12-19)"
    dim: "Submission 2026-12-18T18:20:17.884_0000CQia (accepted for processing 2026-12-18; WAMO does not name the source)"
viewer_data:
  export_pill: "6 Rubin TNOs · independent DECam astrometry (5 first precovered by Cerati) · Lead 2026 EX122 (a = 155.48 AU) · 7.0–12.4 yr arcs"
  el:
    a: 155.479169
    e: 0.778832
    i: 3.080399
    node: 5.804180
    peri: 193.702347
    M0: 359.461588
    n: 0.00050873
    epoch: 2460000.5
  obs_jd:
    - 2458183.879350
    - 2458183.890749
    - 2458184.614079
    - 2458184.621692
    - 2458186.609815
    - 2458186.617419
    - 2458187.609968
    - 2458187.617592
    - 2458188.634523
    - 2458188.638328
    - 2458188.792627
  orbits_file: findings/code/decam-six-rubin-tno-precoveries/orbits.csv
  orbits:
    - { label: "2026 EX122", a: 155.47917, e: 0.778832, i: 3.08040, node: 5.80418, peri: 193.70235, color: "#f59e0b" }
    - { label: "2025 NK190", a: 47.52992, e: 0.180414, i: 14.49747, node: 159.29790, peri: 66.07660, color: "#38bdf8" }
    - { label: "2026 KO6", a: 39.29774, e: 0.157414, i: 8.41237, node: 138.88725, peri: 31.13844, color: "#a78bfa" }
    - { label: "2026 DF69", a: 42.26953, e: 0.156387, i: 4.09740, node: 105.01758, peri: 109.30921, color: "#34d399" }
    - { label: "2025 MF350", a: 46.20848, e: 0.095065, i: 5.49738, node: 256.37274, peri: 356.49976, color: "#fb7185" }
    - { label: "2025 NA191", a: 42.82428, e: 0.150576, i: 15.74829, node: 305.02273, peri: 76.00407, color: "#facc15" }
reproduce:
  command: "python3 -I -B findings/code/decam-six-rubin-tno-precoveries/verify.py"
  files:
    - path: findings/code/decam-six-rubin-tno-precoveries/verify.py
      label: Standard-library verifier checking all 54 ADES rows, 6 GM_SSB orbits, CSV match, RMS, and manifest
    - path: findings/code/decam-six-rubin-tno-precoveries/astrometry.psv
      label: Public IAU ADES 2022 PSV astrometry (54 Gaia-DR3-calibrated W84 precovery observations)
    - path: findings/code/decam-six-rubin-tno-precoveries/orbits.csv
      label: Fitted GM_SSB barycentric orbital elements (MJD 60000.0 TDB) for all 6 precovered TNOs
    - path: findings/code/decam-six-rubin-tno-precoveries/measurements.json
      label: Joint W84+X05 orbit solutions, per-observation O-C residuals, and photometry
    - path: findings/code/decam-six-rubin-tno-precoveries/searches.json
      label: MPC observation audit, ITF duplicate check, Skydex dedup, and outlier vetting log
    - path: findings/code/decam-six-rubin-tno-precoveries/archive.json
      label: Public NOIRLab DECam exposure inventory and MPC submission receipt metadata
    - path: findings/code/decam-six-rubin-tno-precoveries/manifest.json
      label: File byte sizes and integrity digests
  data_inputs: "Public NOIRLab Astro Data Archive CTIO DECam (W84) InstCal exposures (2013–2018), public IAU MPC Rubin Observatory (X05) astrometry, ESA Gaia DR3, and Pan-STARRS1 DR2."
credit:
  observed_by: "CTIO Blanco 4 m / DECam (MPC W84) via NOIRLab Archive; Vera C. Rubin Observatory (MPC X05) via IAU MPC"
  measured_by: "Josh Ludan, with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini); DECam precoveries of 2026 EX122, 2025 NK190, 2026 KO6, 2026 DF69 and 2025 MF350 first identified by Gioele Cerati (arXiv:2611.38833)"
data:
  survey: "CTIO DECam (NOIRLab Astro Data Archive) + IAU MPC (X05)"
  release: "Public NOIRLab InstCal FITS + Public MPC Observations + ESA Gaia DR3 + Pan-STARRS1 DR2"
  usage_rules: "100% public archival DECam (W84) images and published MPC astrometry; zero proprietary data used."
known_check:
  date: "2026-12-18"
  sources: "IAU MPC observations database, MPC MPCORB, MPC ITF, Skydex"
  result: |
    All six TNOs had 100% X05-only single-opposition arcs (24–96 d) with zero published W84 archival
    observations in the MPC database or ITF, and zero matches in Skydex (1,585 findings, 635 follow-ups,
    14 open PRs). All 54 W84 precovery observations were accepted for processing by the MPC with unique observation IDs
    (2026-12-18T18:20:17.884_0000CQia). See findings/code/decam-six-rubin-tno-precoveries/searches.json.
    Recheck 2026-12-19: the Skydex check above did not find Gioele Cerati's rubin-discoveries-decam-precoveries
    (arXiv:2611.38833; entry dated 2026-11-28, on Skydex since 2026-12-18 08:24 UTC, about 11 h before this
    entry), which lists DECam precoveries of 2026 EX122, 2025 NK190, 2026 KO6, 2026 DF69 and 2025 MF350 as
    secure and marks them not sent to the MPC; 2025 NA191 is not in it. MPC WAMO (2026-12-19) flags all 54
    of our observations, including the 4 of 2025 NA191, as near-duplicates and does not name the source.
reported_to: "IAU Minor Planet Center, 2026-12-18, Submission ID 2026-12-18T18:20:17.884_0000CQia (54/54 W84 obs accepted for processing; Helpdesk archival verification ticket MPCHLP-7560 filed; orbit updates pending). MPC WAMO 2026-12-19: all 54 flagged near-duplicate (source not named)."
---

## Plain-language summary

Fifty-four archival Dark Energy Camera images from `2013–2018`, up to twelve years before discovery, give independent orbits for six faint icy worlds found by the Vera C. Rubin Observatory. Cerati (arXiv:2611.38833) first identified DECam precoveries of five; his positions had already turned `2026 EX122`'s `24`-day tracklet into an extreme trans-Neptunian orbit (`a ≈ 155.8 AU`). Ours agrees, reaching `277 AU`.

## Introduction

Single-opposition Rubin (`X05`) TNOs with `24–96`-day arcs carry large semi-major axis errors (`U = 8–9`), leaving extreme orbits virtually unbound (`2026 EX122` had `a = 284 ± 969 AU` from `X05` alone).

## Methods

We matched moving tracklets discovered independently in archival DECam (`W84`) catalogs against fresh `MPCORB` orbits, vetted every stamp in single-exposure cutouts, and re-measured Gaia-DR3 centroids (`0.012″–0.015″` plate RMS) and `PS1_DR2`/`Gaia3` magnitudes. Joint `W84 + X05` orbits were fitted with an 8-planet `DOP853` integrator (`GM_SSB` barycentric elements at `MJD 60000.0 TDB`) after auditing MPC and ITF records, which held zero published `W84` data.

## Results

All six TNOs link across two observatories (`W84` + `X05`), extending arcs from `24–96` days to `6.96–12.41` years (`W84` 2D RMS `0.065″–0.152″`, reduced `χ² = 0.47–1.23`). Eleven `2018 March` `z`-band detections cut the semi-major axis uncertainty of `2026 EX122` by `~3,000×` relative to the `X05`-only orbit, to `a = 155.48 ± 0.32 AU` (`e = 0.7788`, `q = 34.387 AU`, `i = 3.080°`, `Q = 276.6 AU`, `P = 1937 yr`, `H_V ≈ 7.55`), consistent with Cerati's `a ≈ 155.8 AU`, just past its `2026.0` perihelion.

| Object | `W84` (`Yr`) | Arc Upgrade | `a` (AU, `MJD 60000`) | `e` / `q` (AU) / `i` | `W84` RMS (`χ²/dof`) |
|---|---|---|---|---|---|
| **`2026 EX122`** | `11` (`2018`) | `24d→8.08yr` | `155.48±0.32` | `0.779`/`34.39`/`3.08°` | `0.098″` (`24.2/52`) |
| **`2025 NK190`** | `13` (`2013`) | `74d→12.41yr` | `47.530±0.002` | `0.180`/`38.95`/`14.50°` | `0.100″` (`93.6/76`) |
| **`2026 KO6`** | `15` (`2014`) | `48d→12.21yr` | `39.298±0.004` | `0.157`/`33.11`/`8.41°` | `0.069″` (`41.4/48`) |
| **`2026 DF69`** | `5` (`2017`) | `96d→9.34yr` | `42.270±0.002` | `0.156`/`35.66`/`4.10°` | `0.065″` (`22.9/30`) |
| **`2025 MF350`** | `6` (`2018`) | `68d→6.98yr` | `46.208±0.002` | `0.095`/`41.82`/`5.50°` | `0.152″` (`48.4/44`) |
| **`2025 NA191`** (not in Cerati's list) | `4` (`2018`) | `33d→6.96yr` | `42.824±0.007` | `0.151`/`36.38`/`15.75°` | `0.124″` (`37.6/38`) |

## Discussion

This sample includes one low-inclination extreme TNO (`2026 EX122`), a candidate `3:2` Plutino (`2026 KO6`), and four excited Kuiper belt objects (`2025 NK190`, `2026 DF69`, `2025 MF350`, `2025 NA191`). Four contaminated `W84` frames were excluded during vetting (two on `2026 EX122` for a `1.88″` static neighbor and a `3.9σ` outlier; two on `2026 KO6` for blending and elongation), and all six orbits currently connect two oppositions. Routine `2027` Rubin (`X05`) observations — e.g. `2026 EX122` near `2027-03-15` (`RA = 200.964°`, `Dec = -9.781°`, `1σ = ±2.3″`, `r ≈ 22.7`) — will verify every `7–12`-year linkage and tighten `2026 EX122` below `0.1 AU`.

## Corrections

- **2026-12-19 (Reframed):** Five of the six objects (all but `2025 NA191`, which is not in his list) were first identified as DECam precoveries by Gioele Cerati (arXiv:2611.38833; Skydex `rubin-discoveries-decam-precoveries`, entry dated `2026-11-28`, on Skydex since `2026-12-18`). This entry is now an independent measurement. MPC WAMO flags all `54` of our observations as near-duplicates and does not name the source.
