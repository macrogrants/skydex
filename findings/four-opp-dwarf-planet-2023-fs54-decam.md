---
id: four-opp-dwarf-planet-2023-fs54-decam
name: "Four-Opposition Orbit Lock for Dwarf-Planet Candidate 2023 FS54"
short_description: "Archival DECam images lock a 6.94-year, 4-opposition orbit for distant dwarf-planet candidate 2023 FS54"
claim: "Two Gaia DR3-anchored archival CTIO/DECam (W84) precovery detections from 2017 and 2018 upgrade trans-Neptunian dwarf-planet candidate 2023 FS54 from a 2-opposition, 353-day U=9 arc to a 4-opposition, 6.94-year orbit (barycentric a = 53.8662 ± 0.0082 AU, e = 0.29780 ± 0.00038, q = 37.8246 ± 0.0197 AU, Q = 69.91 AU, i = 3.9352 ± 0.0003°, r_bary = 64.55 AU at epoch; W84 PIX RMS = 0.0874″, joint RMS_1D = 0.1684″, χ²/dof = 1.789; HG-corrected H_r = 5.16 ± 0.09, H_V = 5.39–5.53, D = 233–560 km for p_V = 0.20–0.04)."
claim_type: precovery
kind: trans-neptunian-precovery
uat:
  - "Trans-Neptunian objects"
  - "Dwarf planets"
  - "Detached objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-19"
viewer: solar-orbit
coords:
  ra_deg: 156.656058
  dec_deg: 12.371525
  epoch_mjd: 58196.132492
identifiers:
  - "2023 FS54"
  - "K23F54S"
images:
  crosshair: false
  fov_arcsec: 15.7
  scale_label: "15.7″ × 15.7″ North-up East-left (0.262″/px)"
  cutout_label: "WCS-reprojected archival DECam (W84) detections, NOIRLab DQ mask, Legacy Survey DR10 blank sky, and 2-night 45.03″ blink-motion proof"
  cutouts:
    - src: findings/assets/four-opp-dwarf-planet-2023-fs54-decam/2017_03_29_w84_cr_clean.webp
      label: "2017-03-29 W84 S18 (92 s r, SNR 7.3) · NOIRLab CP DQ mask (CR 2.26″ NW flagged, core DQ=0) · DR10 r blank"
    - src: findings/assets/four-opp-dwarf-planet-2023-fs54-decam/2018_03_19_w84_vs_dr10.webp
      label: "2018-03-19 W84 S13 (46 s r, SNR 6.5, DQ=0) · DR10 same-band r blank (−1.13σ) · DR10 g blank (+0.11σ)"
    - src: findings/assets/four-opp-dwarf-planet-2023-fs54-decam/2018_03_18_to_19_motion_proof.webp
      label: "Direct 45.03″ blink-motion proof across 4 single-epoch DECam frames (2018-03-18 r/g/g ↔ 2018-03-19 r)"
summary_rows:
  - label: "Orbit (barycentric)"
    value: "a 53.8662 ± 0.0082 AU · q 37.825 AU"
    dim: "e 0.29780 · Q 69.91 AU · i 3.9352° · r 64.55 AU (epoch)"
  - label: "Arc upgrade"
    value: "2 → 4 oppositions (6.94 yr)"
    dim: "2017/2018 W84 + 2023/2024 MPC · σ_a 200× tighter"
  - label: "Astrometry"
    value: "W84 RMS 0.0874″ · Joint 0.1684″"
    dim: "χ²/dof 1.789 (1 G37 outlier 0.493″) · 2 ADES 2022 PSVs"
  - label: "Photometry & size"
    value: "H_r 5.16 ± 0.09 · D 233–560 km"
    dim: "H_V 5.39–5.53 (H_MPC 5.37) · 521–560 km at p_V = 0.04"
  - label: "Validation"
    value: "Branch shift 0.23σ · LOOOs 1.52–1.97σ"
    dim: "45.03″ blink motion · 0/30 shifted nulls · 0 SkyBoT/ITF hits"
viewer_data:
  el:
    a: 53.866182
    e: 0.2978039
    i: 3.935214
    node: 116.543158
    peri: 257.313233
    M0: 119.040411
    n: 0.0024947151
    epoch: 2460056.610801
  obs_jd:
    - 2457841.560076
    - 2458196.633292
    - 2460024.799871
    - 2460024.997501
    - 2460056.612471
    - 2460079.572011
    - 2460080.473691
    - 2460375.725701
    - 2460375.749341
    - 2460376.745161
    - 2460377.684441
  orbits_file: findings/code/four-opp-dwarf-planet-2023-fs54-decam/orbits.csv
reproduce:
  command: "python3 -I -W error findings/code/four-opp-dwarf-planet-2023-fs54-decam/verify.py"
  repo: null
  data_inputs: "Public CTIO/DECam (W84) InstCal FITS and CP DQ masks via NOIRLab Astro Data Lab (proposal 2014B-0404), live IAU MPC astrometry (568, 304, G37), ESA Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/verify.py
      label: "Zero-dependency stdlib verifier checking split ADES PSVs, Keplerian r(epoch), residuals, HG photometry, and viewer parity"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/orbits.csv
      label: "10-body barycentric orbital elements (>=6 decimals) and formal uncertainties for 2023 FS54"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/catalog.csv
      label: "Summary metrics: oppositions, arc, RMS, chi2/dof, branch shift, LOOO range, HG photometry, and diameters"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/pixels.csv
      label: "Gaia DR3-anchored 2017 and 2018 DECam (W84) precovery detections with WCS, PSF, DQ, and DR10 metadata"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/residuals.csv
      label: "All 11 per-observation O-C residuals (9 live MPC + 2 archival W84) from the 10-body barycentric fit"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/diagnostics.json
      label: "Seed/full fits, cold-start LOOOs, 9-obs HG (G=0.15) photometry, CR/motion/quarantine forensics, and ADES dry-run receipts"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/psvs/2023_FS54_W84_2017_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2023 FS54 W84 2017-03-29 r (S18, EXPNUM 634772)"
    - path: findings/code/four-opp-dwarf-planet-2023-fs54-decam/psvs/2023_FS54_W84_2018_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2023 FS54 W84 2018-03-19 r (S13, EXPNUM 731826)"
credit:
  observed_by: "CTIO/DECam (W84; NOIRLab proposal 2014B-0404, observers R. Blum, C. J. Duckworth, A. K. Vivas, and A. Prakash) and discovery observatories Mauna Kea (568), Las Campanas (304), and Lowell Discovery Telescope (G37) via IAU MPC"
  measured_by: "Discovery 2023–2024 astrometry as archived at IAU MPC (MPS 2157311); Gaia DR3-registered 2017 and 2018 archival DECam W84 astrometry by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CTIO/DECam (NOIRLab Astro Data Lab), IAU MPC (568, 304, G37), ESA Gaia DR3, and Legacy Survey DR10"
  release: "Public archival DECam InstCal exposures, live MPC astrometry, Distant.txt, ITF, Gaia DR3, DR10, and SkyBoT as of 2026-12-19"
  usage_rules: "100% public archival data (NOIRLab, IAU MPC, ESA Gaia DR3, Legacy Survey DR10)."
known_check:
  date: "2026-12-19"
  sources:
    - "Live MPC get-obs (9 obs, 2023–2024 only, MPS 2157311), MPEC 2024-G26, Distant.txt (10,320 objects; 0 other objects within 300″), and ITF (8.93M lines; 0 hits within 600″ and ±5 d)"
    - "Live SkyDex main and open PRs (designation and coordinate scans), arXiv, Zenodo, ADS, and Rubin Community: 0 prior precovery claims for 2023 FS54 or K23F54S"
    - "Live IMCCE SkyBoT 600″ topocentric queries at both W84 epochs: 0 interlopers within 60″ (nearest 105.7″ and 204.7″)"
  result: "Both 2017 and 2018 DECam precovery detections and the 4-opposition orbit lock for 2023 FS54 are novel and unclaimed."
reported_to: "not yet"
---

## Plain-language summary

Two archival 2017 and 2018 Dark Energy Camera sightings of distant dwarf-planet candidate 2023 FS54 extend its arc from 353 days to 6.94 years across four oppositions, tightening its semimajor axis uncertainty 200× and locking an outer orbit reaching 70 AU.

## Introduction

2023 FS54 (MPEC 2024-G26; H_MPC = 5.37) lies near 64.6 AU with nine 2023–2024 observations (353-day arc, U = 9, seed σ_a = ±1.63 AU). Archival precoveries lock its orbit for dynamical classification and occultations.

## Methods

We searched public CTIO/DECam (W84, proposal 2014B-0404) frames and measured r-band precoveries on 2017-03-29 (92 s, S18, EXP 634772) and 2018-03-19 (46 s, S13, EXP 731826). Quadratic Gaia DR3 WCS solutions (91–97 stars, LOO 0.014″–0.018″) were vetted against NOIRLab DQ masks, DR10 stacks, 30 shifted-orbit nulls (0 false positives), and IMCCE SkyBoT (0 interlopers < 60″). Astrometry was split into two single-block ADES 2022 PSVs (strict-public clean; MPC dry-run HTTP 200) and fit cold-start with nine live MPC observations using a 10-body barycentric integrator.

## Results

The 11-observation, 4-opposition (2017–2024) 6.94-year fit yields barycentric a = 53.8662 ± 0.0082 AU (200× tighter than ±1.633 AU), e = 0.29780 ± 0.00038, q = 37.8246 ± 0.0197 AU, Q = 69.91 AU, i = 3.9352 ± 0.0003°, and r_bary = 64.55 AU (JD 2460056.61 TDB). Joint RMS_1D is 0.1684″ (χ²/dof = 1.789; branch shift 0.23σ): W84 points fit to 0.0874″ (7.9% of χ²), while legacy MPC data carry 0.1816″ RMS driven by one Lowell G37 point (0.493″, 38% of χ²). All four cold-start LOOOs fall within 1.52σ–1.97σ.

|Epoch (UTC)|CCD / Exp|r (mag)|SNR|WCS LOO|O−C (Δα″, Δδ″)|DR10 r|
|:---|:---|:---|:---|:---|:---|:---|
|2017-03-29 01:25:21|S18 / 92 s|23.27 ± 0.15|7.3|0.014″|−0.027″, +0.147″|+0.37σ|
|2018-03-19 03:10:47|S13 / 46 s|23.34 ± 0.17|6.5|0.018″|+0.031″, −0.085″|−1.13σ|

## Discussion

On 2017-03-29, an 81.6σ cosmic-ray streak passes 2.26″ NW, fully DQ-flagged with zero cosmic-ray pixels inside 1.84″, target core DQ = 0, and 0.0000″ centroid shift. On 2018-03-19, DR10 r (−1.13σ, lim 24.61) rules out a static source (>16σ), and three DECam exposures 23.5 h earlier (2018-03-18 r/g/g) show blank sky there while recovering 2023 FS54 shifted 45.03″ ESE on the blind orbit. A quarantined 5.98σ detection on 2018-12-15 (N8, 49 s r, O−C = 0.804″, ~1.5σ) is excluded from the PSVs. IAU HG (G = 0.15) r photometry (9 obs) gives H_r = 5.21 (W84) and 5.16 ± 0.09 (combined), yielding H_V = 5.39–5.53 (matching H_MPC = 5.37) and D = 233–560 km for p_V = 0.20–0.04 (521–560 km at p_V = 0.04; 300–396 km at p_V = 0.08–0.12), confirming a 500 km-class dwarf-planet candidate.
