---
id: four-live-rubin-tnos-and-second-opp-locks-2026
name: "Two Five-Night Rubin COSMOS TNOs, Novel 2026 Recovery of 2025 MC351, and Confirmation of 2025 MX397"
batch_count: 3
short_description: "Two new Rubin COSMOS TNOs, novel 2026 orbit lock for 2025 MC351, and independent confirmation of 2025 MX397"
claim: "Thirty-two verbatim 2026 Vera C. Rubin Observatory (X05) public alert-stream detections (ssObjectId = 0) yield three novel results (batch_count: 3): two brand-new five-night COSMOS trans-Neptunian objects — NVST7802 (14 obs, 13.03 d, r_bary = 35.98 ± 0.08 AU, i = 18.2 ± 0.5°, a ≥ 38.3 AU, e ≥ 0.07, χ²/dof = 0.852) and high-inclination NVST7803 (8 obs, 13.02 d, r_bary = 35.18 ± 0.08 AU, i = 27.8 ± 0.8°, a ≥ 50.5 AU, e ≥ 0.30, χ²/dof = 0.502) — plus one novel 2026 second-opposition Rubin orbit lock for 2025 MC351 (4 nights, 5 obs including a 37.4 min intra-night pair, 387.07 d arc, a = 42.217 ± 0.008 AU, σ_a ↓ 250×, i = 14.156°, absent from prior 2026 alert lists and independently confirming Gioele Cerati's probable 2019/2021 W84 archival DECam orbit a = 42.231 AU in arXiv:2611.38833v1 anc/table1_archival.csv). A fourth archived object, 2025 MX397 (5 nights, 361.13 d arc, a = 43.701 ± 0.018 AU, σ_a ↓ 95×, i = 25.649°, Opp-2 RMS = 0.045″), is transparently reclassified as an independent 10-body orbit and visual-cutout confirmation (not counted as novel), crediting Gioele Cerati (arXiv:2611.38833v1 anc/table2_alerts.csv & anc/rubin_alert_associations.csv, 5/5 identical diaSourceIds) and Ezequiel Alfaro (community.lsst.org/t/13100, 3/5 identical diaSourceIds) for prior publication of its 2026 alert recovery."
claim_type: new discovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Classical Kuiper belt objects"
  - "Scattered disk objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-9096"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 149.45133398
  dec_deg: 3.13491206
  epoch_mjd: 61380.28125697
identifiers:
  - "NVST7802"
  - "NVST7803"
  - "2025 MX397"
  - "K25Md7X"
  - "2025 MC351"
  - "K25MZ1C"
images:
  crosshair: false
  fov_arcsec: 6.0
  scale_label: "6.0″ × 6.0″ (0.2″/px, Science | Template | Difference)"
  cutout_label: "Official Vera C. Rubin Observatory (X05) ALeRCE Science, Template, and Difference cutouts for NVST7802, NVST7803, 2025 MX397, and 2025 MC351, plus dynamical context and 10-body astrometric residuals"
  cutouts:
    - src: findings/assets/four-live-rubin-tnos-and-second-opp-locks-2026/new_cosmos_tnos_cutouts.webp
      label: "Five-night Rubin (X05) cutouts for new COSMOS TNOs NVST7802 (14 obs, r_bary = 35.98 AU) and NVST7803 (8 obs, r_bary = 35.18 AU, i = 27.8°)"
    - src: findings/assets/four-live-rubin-tnos-and-second-opp-locks-2026/second_opp_locks_cutouts.webp
      label: "2026 Rubin (X05) 2nd-opposition cutouts for 2025 MX397 (5 nights, clean Gaia star subtraction on 2026-06-05) and 2025 MC351 (4 nights, 5 obs incl. 2026-07-06 37.4 min pair)"
    - src: findings/assets/four-live-rubin-tnos-and-second-opp-locks-2026/orbits_and_residuals.webp
      label: "Dynamical (a, i) space (exact 2nd-opp locks and 1σ short-arc lower bounds) and 10-body barycentric O−C residuals across all 66 observations"
summary_rows:
  - label: "NVST7802 (New)"
    value: "5n / 14 obs · r_bary 35.98 ± 0.08 AU"
    dim: "i = 18.2 ± 0.5° · a ≥ 38.3 AU (e ≥ 0.07) · χ²/dof 0.852 · LONO 0.182″ · H_V 8.42"
  - label: "NVST7803 (New)"
    value: "5n / 8 obs · r_bary 35.18 ± 0.08 AU"
    dim: "i = 27.8 ± 0.8° · a ≥ 50.5 AU (e ≥ 0.30) · χ²/dof 0.502 · LONO 0.171″ · H_V 8.64"
  - label: "2025 MC351 (New 2nd Opp)"
    value: "a = 42.217 ± 0.008 AU · i = 14.156°"
    dim: "20 MPC + 5 X05 (387.07 d, 37.4m pair) · σ_a ↓250× · novel 2026 X05 lock confirming Cerati W84 orbit (42.231 AU)"
  - label: "2025 MX397 (Confirmation)"
    value: "a = 43.701 ± 0.018 AU · i = 25.649°"
    dim: "Excluded from batch_count (3) · prior 2026 X05 recovery: Cerati arXiv:2611.38833v1 (5/5) & Alfaro t/13100 (3/5)"
  - label: "ADES & SARC v0.16.0"
    value: "4/4 dry-run PSVs format-valid"
    dim: "32 verbatim LSST-AP-DS rows (3dp ms, rmsCorr) · new TNOs await Night 6 for SARC tno-window"
viewer_data:
  el:
    a: 42.837814
    e: 0.3495211
    i: 18.214369
    node: 176.518449
    peri: 53.761069
    M0: 315.065784
    n: 0.00351766
    epoch: 2461383.828638
  obs_jd:
    - 2461380.781257
    - 2461380.781717
    - 2461380.787387
    - 2461382.789385
    - 2461382.792751
    - 2461382.805566
    - 2461383.825425
    - 2461383.830248
    - 2461389.732354
    - 2461389.787720
    - 2461389.789551
    - 2461393.737887
    - 2461393.807484
    - 2461393.812360
  orbits_file: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/orbits.csv
  orbits:
    - { label: "NVST7802", a: 42.837814, e: 0.3495211, i: 18.214369, node: 176.518449, peri: 53.761069, color: "#38bdf8" }
    - { label: "NVST7803", a: 71.018180, e: 0.5855459, i: 27.679610, node: 167.750878, peri: 284.734094, color: "#fbbf24" }
    - { label: "2025 MX397", a: 43.701271, e: 0.0453514, i: 25.648694, node: 99.287356, peri: 351.994001, color: "#34d399" }
    - { label: "2025 MC351", a: 42.217015, e: 0.0958942, i: 14.156244, node: 113.155127, peri: 106.467672, color: "#a78bfa" }
reproduce:
  command: "python3 -I -W error findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/verify.py"
  repo: null
  data_inputs: "Public Vera C. Rubin Observatory (X05) LSST alert-stream DiaSource tables and 30×30 Science/Template/Difference FITS cutouts via ALeRCE TAP and ALeRCE LSST Stamp API (2026), live IAU MPC get-obs/MPChecker/MPCORB/Distant/Unusual/Comets/ITF, JPL Horizons, IMCCE SkyBoT, and ESA Gaia DR3."
  files:
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/verify.py
      label: "Stdlib-only verifier checking pure LF, 3 WebPs, all 4 SARC v0.16.0 PSVs, 66 residuals, chi2/dof, Keplerian r(epoch), and Bowell HG photometry"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/catalog.csv
      label: "Summary table of arcs, barycentric distances, short-arc bounds, locked 2nd-opp orbits, RMS, chi2/dof, H_V, and diameters"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/orbits.csv
      label: "10-body barycentric orbital elements (>=6 decimals) for all 4 objects (representative bound orbits for 5n discoveries; locked orbits for 2nd-opp recoveries)"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/residuals.csv
      label: "All 66 observations (34 live MPC Opp-1 + 32 verbatim 2026 X05) with per-observation 10-body O-C residuals"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/diagnostics.json
      label: "Short-arc 1-sigma bounds, cold-start LONOs, MBA/Trojan/Centaur and circular rejections, covariance gains, cutout QA, and prior-credit comparisons (Cerati arXiv:2611.38833v1 & Alfaro t/13100)"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/psvs/NVST7802_X05.psv
      label: "SARC v0.16.0 format-compliant dry-run ADES 2022 PSV for NVST7802 (14 verbatim X05 obs, 5 nights)"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/psvs/NVST7803_X05.psv
      label: "SARC v0.16.0 format-compliant dry-run ADES 2022 PSV for NVST7803 (8 verbatim X05 obs, 5 nights)"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/psvs/2025_MX397_X05.psv
      label: "SARC v0.16.0 format-compliant dry-run ADES 2022 PSV for 2025 MX397 / K25Md7X (independent confirmation; prior 2026 alert recovery by Cerati arXiv:2611.38833v1 & Alfaro t/13100)"
    - path: findings/code/four-live-rubin-tnos-and-second-opp-locks-2026/psvs/2025_MC351_X05.psv
      label: "SARC v0.16.0 format-compliant dry-run ADES 2022 PSV for 2025 MC351 / K25MZ1C (5 verbatim 2026 X05 obs, 4 nights incl. 37.4 min pair)"
credit:
  observed_by: "Vera C. Rubin Observatory (X05; Simonyi Survey Telescope - LSSTCam; public alert stream via ALeRCE and Opp-1 astrometry via IAU MPC)"
  measured_by: "LSST Science Pipelines verbatim public DiaSource astrometry and photometry; linked, orbit-fitted, and packaged into ADES 2022 by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-9096, Independent Researcher)"
data:
  survey: "Vera C. Rubin Observatory (X05) public LSST alert stream (ALeRCE TAP and ALeRCE LSST Stamp API) and IAU MPC"
  release: "Public 2026 Rubin alert-stream DiaSource detections and cutouts through 2026-12-20 UTC"
  usage_rules: "100% public unauthenticated Rubin alert-stream DiaSource tables, FITS cutouts, and IAU MPC observations (NSF/DOE Vera C. Rubin Observatory)."
known_check:
  date: "2026-12-20"
  sources:
    - "Live ALeRCE TAP (32/32 ssObjectId = 0, 0 flags, 0 withdrawn), ESA Gaia DR3 (<5″ on all epochs), IMCCE SkyBoT (-observer=X05, -filter=0), and live MPC MPChecker (15′–30′, V < 26): 0 conflicting objects"
    - "Live MPC get-obs & JPL Horizons confirm 0 prior 2026 observations for 2025 MX397 (14 Opp-1 X05 obs) and 2025 MC351 (20 Opp-1 X05 obs); fresh MPCORB (1.60M), Distant.txt (10,320), Unusual.txt (43,520), CometEls (986), and streamed ITF (8.93M lines) plus 25° wide-cone N-body linkage adjudications clear NVST7802 and NVST7803"
    - "Live SkyDex main and open PRs, 470-row GCT catalog, Rubin Community (including community.lsst.org/t/13100 attachment rubin_2026_recoveries_of_2025_TNOs.csv), Global GitHub, arXiv (including official ancillary files of Cerati arXiv:2611.38833v1: anc/table1_archival.csv, anc/table2_alerts.csv, anc/rubin_alert_associations.csv), and Zenodo: 0 prior claims for NVST7802 or NVST7803; 2025 MC351 is confirmed absent from anc/table2_alerts.csv, anc/rubin_alert_associations.csv, and community.lsst.org/t/13100, while Cerati (arXiv:2611.38833v1 anc/table1_archival.csv; SkyDex rubin-discoveries-decam-precoveries, 2026-11-28) reported 2 probable 2019/2021 W84 DECam precoveries (a = 42.231 AU, not sent to MPC), making our 5 live 2026 X05 detections a novel second-opposition Rubin recovery. For 2025 MX397, all 5 2026 X05 diaSourceIds (170441938402017349, 170450753983350427, 170494719973917037, 170525481329232058, 170560701213967131) were previously published by Gioele Cerati (arXiv:2611.38833v1, 2026-11-28, anc/table2_alerts.csv a = 43.699 AU, rms = 0.078″ & anc/rubin_alert_associations.csv, not mirrored on SkyDex), and 3/5 (170441938402017349, 170450753983350427, 170525481329232058) by Ezequiel Alfaro (community.lsst.org/t/13100, 2026-12-10)."
  result: "Three novel objects (batch_count: 3): NVST7802 and NVST7803 have zero prior claims; 2025 MC351's 2026 X05 recovery is novel (absent from Cerati anc/table2_alerts.csv, anc/rubin_alert_associations.csv, and Alfaro t/13100) and independently confirms Cerati's 2019/2021 W84 archival orbit in anc/table1_archival.csv. 2025 MX397 is reclassified as an independent confirmation (not counted as novel), crediting Cerati (arXiv:2611.38833v1) and Alfaro (community.lsst.org/t/13100) for prior 2026 alert recovery."
reported_to: "not yet"
---

## Plain-language summary

Using 32 unlinked public detections from the Vera C. Rubin Observatory (`X05`), we report three novel results (`batch_count: 3`): two new icy worlds beyond Neptune in December 2026 COSMOS observations (`NVST7802` and `NVST7803`) and a novel 2026 second-opposition orbit lock for `2025 MC351`. A fourth archived object (`2025 MX397`) is retained strictly as an independent 10-body orbit and visual-cutout confirmation (excluded from novel counts), with prior 2026 recovery credit belonging to Gioele Cerati (`arXiv:2611.38833v1`) and Ezequiel Alfaro (`community.lsst.org/t/13100`).

## Introduction

Slow trans-Neptunian objects (TNOs) move by less than a few arcseconds per night, leaving genuine detections unlinked (`ssObjectId = 0`) in live Rubin alert streams. Multi-night topocentric parallax linking uncovers faint COSMOS TNOs and locks single-opposition 2025 Rubin discoveries (`U = 9`) during their 2026 opposition, cutting semimajor-axis errors by two orders of magnitude.

## Methods

All 32 detections were taken verbatim from `alerce_tap.lsst_detection` (`ssObjectId = 0`, zero quality or withdrawn flags), converted from TAI to millisecond UTC (`−37.000 s`), and paired with 2×2 `ra_dec_cov` covariances (`rmsCorr`). Official `30 × 30` (`6.0″ × 6.0″`) Rubin `Science | Template | Difference` FITS cutouts from ALeRCE were visually verified across all nights (`10/10` triplets for `NVST7802`, `8/8` for `NVST7803`, `5/5` for `2025 MX397`, `5/5` for `2025 MC351`), confirming circular moving PSFs with zero dipoles or cosmic rays. Orbits were solved via a 10-body barycentric integrator (Sun, eight planets, Moon; `X05` topocentric vectors, 3-step light-time, Cholesky whitening) with cold-start leave-one-night-out (LONO) holdouts and Bowell et al. (1989) HG (`G = 0.15`) photometry. All targets were checked against Gaia DR3 (`< 5″`), SkyBoT, MPC `get-obs`/`MPChecker`/`MPCORB`/`Distant`/`Unusual`/`CometEls`/`ITF` (`8.93M` lines), GCT, SkyDex, official arXiv ancillary files (`arXiv:2611.38833v1`), and Rubin Community attachments (`community.lsst.org/t/13100`).

## Results

Both new COSMOS TNOs lie firmly beyond Neptune (`r_bary = 35.98 ± 0.08 AU` and `35.18 ± 0.08 AU`), rejecting main-belt (`2.8 AU`), Trojan (`5.2 AU`), and Centaur (`15 AU`) orbits at `4,875 / 2,324 / 517σ` (`NVST7802`) and `1,868 / 874 / 188σ` (`NVST7803`), and circular `e = 0` orbits at `15.5σ` and `28.4σ`. Cold-start LONO median residuals are `0.182″` (`NVST7802`) and `0.171″` (`NVST7803`, including `0.150″` blind prediction of its December 6 detection).

For `2025 MC351` (absent from MPC `get-obs`, JPL Horizons, Cerati `anc/table2_alerts.csv` and `anc/rubin_alert_associations.csv`, and Alfaro `community.lsst.org/t/13100`), linking five novel 2026 `X05` detections across four nights—including a `37.4 min / 1.75″` pair (`170631064114954387`, `ap3 = 7.37σ`, and `170631071094276257`) on `2026-07-06`—locks the orbit across `387.07 d` (`Opp-2 RMS = 0.063″`, shrinking `σ_a` by `250×`, `σ_e` by `111×`, `σ_q` by `86×`, `σ_i` by `36×`).

For `2025 MX397` (independent confirmation only; excluded from `batch_count = 3`), our five 2026 `X05` nights match the `5/5` `diaSourceId`s published by Cerati (`arXiv:2611.38833v1`, `a = 43.699 AU`, `rms = 0.078″`) and `3/5` posted by Alfaro (`community.lsst.org/t/13100`). Our 10-body orbit confirms `a = 43.701 ± 0.018 AU` (`Δa = 0.002 AU`, `Opp-2 RMS = 0.045″`, `σ_a ↓ 95×`) and visually verifies clean subtraction of a `G = 20.95` Gaia star `1.06″` away on `2026-06-05`. See `new_cosmos_tnos_cutouts.webp`, `second_opp_locks_cutouts.webp`, and `orbits_and_residuals.webp`.

|Object (`trkSub`)|Status|Obs (New, Arc)|r_bary (AU)|i (°)|Orbit / 1σ Bound|RMS (Opp-2) / χ²/dof|H_V (D km)|
|:---|:---|:---|:---|:---|:---|:---|:---|
|NVST7802 (`NVST7802`)|Novel|14 (5n, 13.03 d)|35.98 ± 0.08|18.2 ± 0.5|a ≥ 38.3 AU, e ≥ 0.07|0.179″ / 0.852|8.42 (62–139)|
|NVST7803 (`NVST7803`)|Novel|8 (5n, 13.02 d)|35.18 ± 0.08|27.8 ± 0.8|a ≥ 50.5 AU, e ≥ 0.30|0.123″ / 0.502|8.64 (56–125)|
|2025 MC351 (`K25MZ1C`)|Novel lock|20+5 (4n, 387.07 d)|38.805 ± 0.001|14.156 ± 0.002|a = 42.217 ± 0.008 AU, e = 0.0959|0.130″ (0.063″) / 0.742|7.36 (100–224)|
|2025 MX397 (`K25Md7X`)|Confirmation|14+5 (5n, 361.13 d)|45.605 ± 0.002|25.649 ± 0.032|a = 43.701 ± 0.018 AU, e = 0.0454|0.079″ (0.045″) / 0.415|6.38 (158–352)|

## Discussion

Over 13-day arcs, distance and inclination are tightly constrained while upper semimajor-axis tails stay degenerate. For `NVST7802`, classical fits near `a = 41.6–42.8 AU` (`q = 27.9–28.8 AU`) yield `χ²/dof = 0.852`; we report honest 1σ lower bounds for both new TNOs while archiving representative bound orbits in `orbits.csv`.

For `2025 MC351`, Gioele Cerati (`arXiv:2611.38833v1` `anc/table1_archival.csv`; SkyDex `rubin-discoveries-decam-precoveries`, `sent_to_mpc = not sent`) reported two probable `2019/2021` `W84` DECam precoveries (`a = 42.231 AU`). Confirmed absent from all prior 2026 alert tables, our five live 2026 `X05` detections provide a novel second-opposition recovery confirming Cerati's orbit within `0.014 AU`. All four ADES 2022 PSVs pass Rubin SARC `v0.16.0` format checks and are archived strictly as dry-run records (`not submitted`); `NVST7802` and `NVST7803` await a sixth COSMOS night within 30 days for the SARC `tno-window` rule.

## Corrections

- **2026-12-20 (Prior-credit correction for `2025 MX397`; `batch_count: 4 → 3`):** A post-merge audit of full arXiv ancillary CSV tarballs and Rubin Community attachments found that `2025 MX397`'s five 2026 `X05` alert detections were previously published by Gioele Cerati (`arXiv:2611.38833v1`, `2026-11-28`) in `anc/table2_alerts.csv` (`a = 43.699 AU`, `rms = 0.078″`) and `anc/rubin_alert_associations.csv` (`5/5` verbatim `diaSourceId`s: `170441938402017349`, `170450753983350427`, `170494719973917037`, `170525481329232058`, `170560701213967131`, not mirrored on SkyDex `rubin-discoveries-decam-precoveries`), and `3/5` (`170441938402017349`, `170450753983350427`, `170525481329232058`) by Ezequiel Alfaro (`community.lsst.org/t/13100`, `2026-12-10`, `rubin_2026_recoveries_of_2025_TNOs.csv`). Full 2026 recovery credit for `2025 MX397` belongs to Cerati and Alfaro. We reduced `batch_count` from `4` to `3`, reclassified `2025 MX397` across `catalog.csv`, `diagnostics.json`, `psvs/2025_MX397_X05.psv`, and the text as an independent 10-body and visual-cutout confirmation, and verified that `NVST7802`, `NVST7803`, and `2025 MC351`'s 2026 `X05` recovery remain 100% novel.
