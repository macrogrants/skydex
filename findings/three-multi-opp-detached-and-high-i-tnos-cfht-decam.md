---
id: three-multi-opp-detached-and-high-i-tnos-cfht-decam
name: "Multi-Opposition Archival CFHT and DECam Orbit Locks for Three Detached and High-Inclination TNOs (2023 FB55, 2014 HQ210, and 2019 GT205)"
batch_count: 3
short_description: "Five Gaia DR3-anchored 2015–2021 CFHT and DECam detections lock multi-opposition orbits for three bright TNOs"
claim: "Five proper-motion-propagated Gaia DR3-calibrated archival Canada-France-Hawaii Telescope (CFHT/MegaPrime, 568) and CTIO/DECam (W84) precovery detections from 2015–2021 lock multi-opposition barycentric orbits across 7.26–12.18 yr arcs for three unclaimed trans-Neptunian objects: cross-facility five-opposition high-perihelion classical/detached world 2023 FB55 (3→5 opps, 9.24 yr, CFHT 568 + DECam W84 + MPC, a = 44.225 ± 0.002 AU, q = 42.571 ± 0.003 AU, σ_q reduced 8.05×, H_V = 6.64, D = 140–312 km, new-pixel RMS = 0.018″), four-opposition detached world 2014 HQ210 (2→4 opps, 12.18 yr, a = 45.409 ± 0.002 AU, q = 40.498 ± 0.002 AU, σ_a reduced 18.30×, H_V = 6.63, D = 140–314 km, RMS_1D = 0.063″), and high-inclination three-opposition world 2019 GT205 (2→3 opps, 7.26 yr, a = 41.274 ± 0.002 AU, q = 38.485 ± 0.004 AU, i = 28.56°, H_V = 6.77, D = 132–295 km, O−C = 0.067″)."
claim_type: precovery
kind: trans-neptunian-precovery
uat:
  - "Trans-Neptunian objects"
  - "Detached objects"
  - "Classical Kuiper belt objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 162.329863
  dec_deg: 9.209186
  epoch_mjd: 58461.518883
identifiers:
  - "2023 FB55"
  - "K23F55B"
  - "2014 HQ210"
  - "K14HL0Q"
  - "2019 GT205"
  - "K19GK5T"
images:
  crosshair: false
  fov_arcsec: 13.9
  scale_label: "13.9″ × 13.9″ North-up East-left (0.262″/px)"
  cutout_label: "Five archival CFHT (568) and CTIO/DECam (W84) precovery detections paired with blank orthogonal Legacy Survey DR10 reference sky and difference images, plus three-object barycentric ecliptic orbits and dynamical (a, q) distribution"
  cutouts:
    - src: findings/assets/three-multi-opp-detached-and-high-i-tnos-cfht-decam/2023_fb55.webp
      label: "Cross-facility cutouts for 2023 FB55: CFHT 568 (2018-12-09 w, SNR 18.5, O−C 0.024″) and DECam W84 (2017-03-30 r, SNR 7.8, O−C 0.027″) vs blank DR10 sky"
    - src: findings/assets/three-multi-opp-detached-and-high-i-tnos-cfht-decam/2014_hq210_and_2019_gt205.webp
      label: "DECam W84 cutouts: 2014 HQ210 (2015-05-26 r O−C 0.181″; 2016-04-09 r SNR 10.6 O−C 0.066″) and 2019 GT205 (2021-04-04 i SNR 8.4 O−C 0.067″) vs blank DR10 sky"
    - src: findings/assets/three-multi-opp-detached-and-high-i-tnos-cfht-decam/orbits_overview.webp
      label: "Barycentric ecliptic orbits and dynamical (a, q) space for 2023 FB55, 2014 HQ210, and 2019 GT205"
summary_rows:
  - label: "Cross-Facility Lock"
    value: "2023 FB55 · 3→5 opps (9.24 yr)"
    dim: "CFHT 568 (18.5σ, 0.024″) + DECam W84 (7.8σ, 0.027″) · q = 42.571 AU · σ_q ↓8.05× · new RMS 0.018″"
  - label: "Detached & High-i"
    value: "2014 HQ210 (12.18 yr) · 2019 GT205 (i = 28.56°)"
    dim: "2014 HQ210 2→4 opps, q = 40.498 AU, σ_a ↓18.30× (13.98× indep) · 2019 GT205 2→3 opps, 7.26 yr, 0.067″"
  - label: "Astrometry"
    value: "5 pixels (568 + W84) · Indep Gaia3 WCS 2.0–26.8 mas"
    dim: "Joint RMS_1D 0.063″–0.098″ (χ²/dof 0.21–0.50) · pixel O−C 0.024″–0.181″ · timing ≤ 2.6 ms"
  - label: "Photometry (IAU HG)"
    value: "H_V 6.63 to 6.77 (G = 0.15)"
    dim: "Diameters D = 132–314 km across p_V = 0.20–0.04 (2023 FB55 140–312 km; 2014 HQ210 140–314 km)"
  - label: "Verification"
    value: "5 ADES 2022 PSVs · 3/3 CLEAN_NOVEL"
    dim: "0/72 shifted nulls · cold LOOOs ≤ 2.28σ · strict-public 0E/0W + MPC submit_psv_test HTTP 200 dry-run"
viewer_data:
  el:
    a: 44.224900
    e: 0.0374072
    i: 2.609879
    node: 16.148506
    peri: 53.809265
    M0: 93.580168
    n: 0.00335347
    epoch: 2461123.188159
  obs_jd:
    - 2457842.561984
    - 2458462.019684
    - 2460024.839821
    - 2460025.044001
    - 2460079.614971
    - 2460080.595861
    - 2460376.780821
    - 2460377.776171
    - 2461108.677172
    - 2461109.763235
    - 2461136.613083
    - 2461140.659697
    - 2461140.666309
    - 2461141.695701
    - 2461141.720602
    - 2461146.678510
    - 2461151.611111
    - 2461199.462324
    - 2461199.476067
    - 2461218.463394
  orbits_file: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/orbits.csv
  orbits:
    - { label: "2023 FB55", a: 44.224900, e: 0.0374072, i: 2.609879, node: 16.148506, peri: 53.809265, color: "#38bdf8" }
    - { label: "2014 HQ210", a: 45.408662, e: 0.1081472, i: 10.037280, node: 155.982029, peri: 216.520787, color: "#f59e0b" }
    - { label: "2019 GT205", a: 41.274231, e: 0.0675817, i: 28.559524, node: 40.289193, peri: 323.369518, color: "#a78bfa" }
reproduce:
  command: "python3 -I -W error findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/verify.py"
  repo: null
  data_inputs: "Public CFHT/MegaPrime (568; proposal 18BC11 via CADC) and CTIO/DECam (W84; proposals 2014B-0404, 2015A-0234, 2021A-0149 via Legacy Survey DR10) FITS frames, live IAU MPC astrometry (304, 568, W84, X05), ESA Gaia DR3, Legacy Survey DR10, and IMCCE SkyBoT."
  files:
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 3 WebPs, all 5 PSVs, 3 Keplerian r(epoch) identities, 156 residuals, Bowell HG photometry, viewer parity, and forensics"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/orbits.csv
      label: "10-body barycentric orbital elements (>=6 decimals) and formal uncertainties for all three TNOs"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/catalog.csv
      label: "Per-object summary of oppositions, arcs, RMS, chi2/dof, uncertainty reductions, LOOOs, Bowell HG photometry, and diameters"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/pixels.csv
      label: "All 5 Gaia DR3-anchored archival CFHT (568) and DECam (W84) precovery detections with independent WCS diffs, PSF, O-C, timing, and DR10 metadata"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/residuals.csv
      label: "All 156 per-observation O-C residuals (151 live MPC + 5 archival CFHT/DECam pixels) from 10-body barycentric fits"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/diagnostics.json
      label: "Cold-start LOOOs, 9x9 raw sigma-map PSF proofs, 2023 FB55 cubic WCS and observer metadata notes, 0/72 shifted nulls, and anti-scoop ledger"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/psvs/2023_FB55_568_2018_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2023 FB55 CFHT 568 2018-12-09 w (ccd18, EXP 2360365)"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/psvs/2023_FB55_W84_2017_g2_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2023 FB55 DECam W84 2017-03-30 r (S11, EXP 635151)"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/psvs/2014_HQ210_W84_2015_g2_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2014 HQ210 DECam W84 2015-05-26 r (N10, EXP 442163)"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/psvs/2014_HQ210_W84_2016_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2014 HQ210 DECam W84 2016-04-09 r (N22, EXP 535629)"
    - path: findings/code/three-multi-opp-detached-and-high-i-tnos-cfht-decam/psvs/2019_GT205_W84_2021_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2019 GT205 DECam W84 2021-04-04 i (N9, EXP 980880)"
credit:
  observed_by: "CFHT/MegaPrime (568; proposal 18BC11; J. Kavelaars), CTIO/DECam (W84; proposals 2014B-0404, 2015A-0234, 2021A-0149; A. Dey, A. Zenteno, D. J. James, R. Blum, R. Munoz), Vera C. Rubin Observatory (X05), and Las Campanas (304) via IAU MPC"
  measured_by: "Public MPC astrometry as archived at IAU MPC; Gaia DR3-registered 2015–2021 archival CFHT (568) and CTIO/DECam (W84) astrometry by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CFHT/MegaPrime (CADC), CTIO/DECam (Legacy Survey DR10), Vera C. Rubin Observatory (IAU MPC), ESA Gaia DR3, and IMCCE SkyBoT"
  release: "Public archival CFHT/MegaPrime and DECam InstCal exposures, live MPC astrometry, Distant.txt, Unusual.txt, ITF, Gaia DR3, DR10, and SkyBoT as of 2026-12-20"
  usage_rules: "100% public archival data (CADC/CFHT, Legacy Survey DR10 / NOIRLab, IAU MPC, ESA Gaia DR3, IMCCE SkyBoT)."
known_check:
  date: "2026-12-20"
  sources:
    - "Live MPC get-obs (ADES_DF + OBS80 across all 3 targets: 151 total obs; 0 of 5 claimed epochs in live MPC or RecentMPECs through 2026-Y80), exact OBS80 packed IDs verified verbatim (0 mismatches), fresh Distant.txt (10,320 orbits) with 0 duplicate-designation risks across 22 live-MPC-adjudicated 0°–25° candidates (min sep 1,504.9″), plus live MPC ITF stream (8,931,882 lines; 0 hits within 600″ and ±2 d)"
    - "Live SkyDex main (a7cdfec6) across 22,460 files and PRs through #2606 (0 genuine precovery hits), Cerati PR #2200, 470-row GCT PyERFA orbital-pole/M0 scan (min pole 0.320°–1.692°, min M0 RMS 372.8″–5,234.5″), arXiv, Zenodo, OpenAlex, Crossref, ADS, and Rubin Community: 0 prior precovery claims"
    - "Live IMCCE SkyBoT 600″ topocentric queries (default and -filter=0) at 568 and W84 across all 5 epochs: 0 non-self interlopers within 15″ (nearest 113.1″)"
  result: "All 3 objects and all 5 archival CFHT/DECam precovery pixels are novel and unclaimed."
reported_to: "not yet"
---

## Plain-language summary

Five archival 2015–2021 detections from the Canada-France-Hawaii Telescope and the Dark Energy Camera lock long-term orbits for three bright icy worlds beyond Neptune. Linking pre-discovery images extends their tracking arcs to 7–12 years, securing two high-perihelion worlds beyond 40 AU (2023 FB55 and 2014 HQ210) and one steeply tilted outer world (2019 GT205 at 28.6°).

## Introduction

Many bright trans-Neptunian objects (TNOs) recovered in 2026 by the Vera C. Rubin Observatory and ground-based follow-up still rest on short two- or three-opposition arcs. Mining public archival wide-field images from Canada-France-Hawaii Telescope MegaPrime (`568`) and CTIO Dark Energy Camera (`W84`) bridges multi-year gaps, sharpening semimajor-axis and perihelion uncertainties by an order of magnitude.

## Methods

We searched full-CCD public CFHT/MegaPrime (`568`, proposal `18BC11`) and CTIO/DECam (`W84`, proposals `2014B-0404`, `2015A-0234`, `2021A-0149`) FITS exposures from 2015–2021. Each of the five precovery detections was calibrated directly against proper-motion-propagated Gaia DR3 stars: four DECam CCDs used quadratic polynomial solutions (`85–108` stars, leave-one-out `0.0099″–0.0168″`), while the CFHT `ccd18` frame used a cubic (`deg = 3`) fit across `35` stars (`LOO = 0.0399″`). Independent live ESA Gaia DR3 refits agree within `2.0–26.8 mas` (`2.0 mas` on `2019 GT205`, `5.6–21.9 mas` on `2014 HQ210`, `6.0 mas` on `2023 FB55` `W84`, and `26.8 mas` on `2023 FB55` `568`) with mid-exposure timing agreement `≤ 2.60 ms` (`+0.53 s` shutter latency shifts positions by `≤ 0.40 mas`). Every pixel passed orthogonal Legacy Survey DR10 blank-sky checks, Gaia `< 3″` star vetoes (`min sep 16.8″`), equalized shifted-orbit nulls (`0/24` blank false positives per target; `0/72` total), and `600″` topocentric IMCCE SkyBoT queries (`0` non-self interlopers `< 15″`; nearest `113.1″`). Five split single-block ADES 2022 PSV files (pure LF) passed `archcheck --strict-public` (`0` errors, `0` warnings) and live MPC `submit_psv_test` HTTP 200 dry-run validation. Orbits were refit cold-start alongside 151 live MPC observations with a 10-body barycentric integrator and full leave-one-opposition-out (LOOO) holdouts.

## Results

All three TNOs lock cleanly onto three- to five-opposition barycentric orbits spanning `7.26–12.18 yr` (`RMS_1D = 0.063″–0.098″`, `χ²/dof = 0.21–0.50`, seed branch shifts `≤ 0.89σ`, and all cold-start LOOO holdouts `≤ 2.28σ`, with new-pixel holdouts `≤ 1.20σ`). Linking the 2017 DECam and 2018 CFHT detections upgrades `2023 FB55` to a five-opposition cross-facility lock (`new-pixel RMS = 0.018″`), reducing `σ_q` by `8.05×` (`7.96×` under independent raw-ADES weights). Bridging `2014 HQ210` across 2015 and 2016 DECam frames cuts `σ_a` by `18.30×` (`13.98×` independent) and `σ_q` by `2.84×` (`2.46×` independent). Exact Bowell et al. (1989) IAU HG (`G = 0.15`) phase corrections yield `H_V = 6.63–6.77` (`D = 132–314 km` for `p_V = 0.20–0.04`).

|Object (Packed)|Opps (Arc)|Bary. a (AU)|q / Q (AU)|i (°)|New RMS / χ²/dof|H_MPC / H_V (D km)|
|:---|:---|:---|:---|:---|:---|:---|
|2023 FB55 (`K23F55B`)|3→5 (9.24 yr)|44.225 ± 0.002|42.571 / 45.88|2.61|0.018″ / 0.50|6.46 / 6.64 (140–312)|
|2014 HQ210 (`K14HL0Q`)|2→4 (12.18 yr)|45.409 ± 0.002|40.498 / 50.32|10.04|0.096″ / 0.21|6.35 / 6.63 (140–314)|
|2019 GT205 (`K19GK5T`)|2→3 (7.26 yr)|41.274 ± 0.002|38.485 / 44.06|28.56|0.047″ / 0.33|6.36 / 6.77 (132–295)|

## Discussion

Two ADES header details on `2023 FB55` are documented explicitly for full archival traceability. First, the CFHT/MegaPrime exposure (`2018-12-09`, `EXP 2360365`, `ccd18`, proposal `18BC11`, `SNR = 18.5`, `O−C = 0.024″`) required a cubic (`deg = 3`) Gaia DR3 WCS solution to reach sub-40 mas leave-one-out accuracy (`0.0399″`), reflected directly in the PSV `! astrometry Custom cubic Gaia DR3 WCS pipeline` header; its generic queue placeholder `OBSERVER='QSO Team'` was resolved to the verbatim principal investigator keyword `DTPI='JJ Kavelaars'` (`J. Kavelaars`). Second, the DECam exposure (`2017-03-30`, `EXP 635151`, `S11`, proposal `2014B-0404`, `SNR = 7.8`, `O−C = 0.027″`) carries raw FITS `OBSERVER='Blum, Duckworth'` (PI D. Schlegel) with no first initial recorded for co-observer Duckworth; to avoid inventing an unverified initial in strict ADES format, `# observers` lists `R. Blum` verbatim while recording the raw FITS string in `diagnostics.json`. For `2014 HQ210` (`2016-04-09`, `EXP 535629`, `N22`, `2014B-0404`), raw FITS `OBSERVER='Arjun Dey, David James'` is credited as `A. Dey, D. J. James` matching the DECaLS observer record, and the faint background galaxy `5″` north of the `2015-05-26` detection subtracts cleanly with zero contamination. All five split single-block ADES 2022 PSVs pass `archcheck --strict-public` (`0E/0W`) and MPC `submit_psv_test` HTTP 200 dry-run validation and are held here as an archival SkyDex release pending MPC review queue submission.
