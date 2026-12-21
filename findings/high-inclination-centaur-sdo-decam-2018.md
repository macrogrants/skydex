---
id: high-inclination-centaur-sdo-decam-2018
name: "DECam J2321+2055 (NVSC182): An Uncatalogued High-Inclination Centaur / Scattered-Disk Object at 26.26 AU"
short_description: "Five-night Gaia DR3-anchored 2018 DECam detections uncover an uncatalogued high-inclination Centaur/SDO at 26.26 AU"
claim: "Six proper-motion-propagated Gaia DR3-calibrated CTIO/DECam (W84) archival detections spanning five nights in September 2018 (7.96 d arc; g/r/z) uncover DECam J2321+2055 (NVSC182), an uncatalogued high-inclination outer Solar System body at r_hel = 26.26 AU (1σ: 25.95–26.52 AU; 3σ: 25.45–26.97 AU), i = 25.66° (1σ: 25.36°–26.03°), Ω = 237.00°, with 10-body barycentric RMS_1D = 0.038″, 5/5 cold-start leave-one-night-out holdouts within 0.083″–0.174″ (0.060″–0.166″ on independent ESA Gaia DR3 WCS), exact Bowell IAU HG (G = 0.15) H_r = 7.60 and H_V = 7.91 (D = 78–174 km at p_V = 0.20–0.04), and main-belt, Trojan, and r ≤ 15 AU interlopers excluded at 2,459σ, 2,267σ, and 65.7σ."
claim_type: new discovery
kind: trans-neptunian-object
uat:
  - "Centaur group"
  - "Scattered disk objects"
  - "Trans-Neptunian objects"
  - "Orbit determination"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 350.491853
  dec_deg: 20.953481
  epoch_mjd: 58362.218281
identifiers:
  - "DECam J2321+2055"
  - "NVSC182"
images:
  crosshair: false
  fov_arcsec: 13.9
  scale_label: "13.9″ × 13.9″ North-up East-left (0.262″/px)"
  cutout_label: "Six Gaia DR3-anchored single-epoch CTIO/DECam (W84) Science, Blank Off-Epoch Reference, and Difference cutouts for DECam J2321+2055 (NVSC182), plus five-night sky track, cold-start LONO residuals, and 10-body heliocentric distance rejection curve"
  cutouts:
    - src: findings/assets/high-inclination-centaur-sdo-decam-2018/cutouts_6epoch.webp
      label: "DECam J2321+2055 (NVSC182) · Six single-epoch g/r/z DECam detections (SNR 15.6–26.9, FW_r 0.86–1.02) vs blank off-epoch sky and difference stamps"
    - src: findings/assets/high-inclination-centaur-sdo-decam-2018/orbit_and_posterior.webp
      label: "Five-night astrometric track, 5/5 cold-start LONO holdouts (0.083″–0.174″), and 10-body distance profile rejecting MBA/Trojan/r ≤ 15 AU at 2,459σ/2,267σ/65.7σ"
summary_rows:
  - label: "Distance & Plane"
    value: "r_hel = 26.26 AU · i = 25.66° · Ω = 237.00°"
    dim: "MC 1σ: r_hel [25.95, 26.52] AU, i [25.36°, 26.03°] · 3σ: [25.45, 26.97] AU"
  - label: "Arc & Orbit"
    value: "6 obs / 5 nights (7.96 d) · RMS 0.038″"
    dim: "5/5 cold LONOs 0.083″–0.174″ (0.060″–0.166″ indep. Gaia3) · bound (66.3%) med a = 64.1 AU, q = 24.4 AU"
  - label: "Rejections"
    value: "MBA 2,459σ · Trojan 2,267σ · r ≤ 15 AU 65.7σ"
    dim: "Bound r ≤ 15 AU rejected at 6,372σ · ≥ 4n survey nulls: REAL = 6 | REV = 0 | SHUF = 0"
  - label: "Photometry (IAU HG)"
    value: "H_r = 7.60 · H_V = 7.91 · D = 78–174 km"
    dim: "g = 22.64, r = 21.87, z = 21.62 (g−r = +0.77, r−z = +0.26) · α = 0.98°–1.14°, Δm_HG = 0.160 mag"
  - label: "ADES & Novelty"
    value: "4 split ADES 2022 PSVs · CLEAN_NOVEL"
    dim: "4/4 strict-public 0E/0W + MPC submit_psv_test HTTP 200 dry-run · 0 SkyBoT/MPC/ITF/GCT/SkyDex hits"
viewer_data:
  el:
    a: 153.580716
    e: 0.8612059
    i: 25.655098
    node: 236.998974
    peri: 65.957321
    M0: 2.349818
    n: 0.00051819
    epoch: 2458362.719082
  obs_jd:
    - 2458362.719082
    - 2458363.664919
    - 2458363.719616
    - 2458368.718077
    - 2458369.684325
    - 2458370.683472
  orbits_file: findings/code/high-inclination-centaur-sdo-decam-2018/orbits.csv
  orbits:
    - { label: "DECam J2321+2055", a: 153.580716, e: 0.8612059, i: 25.655098, node: 236.998974, peri: 65.957321, color: "#38bdf8" }
    - { label: "DECam J2321+2055 (Weighted)", a: 90.678408, e: 0.7496143, i: 25.694687, node: 236.835994, peri: 72.969347, color: "#f59e0b" }
    - { label: "DECam J2321+2055 (Indep. Gaia3)", a: 56.554022, e: 0.5706049, i: 25.893932, node: 236.085236, peri: 80.857280, color: "#34d399" }
reproduce:
  command: "python3 -I -W error findings/code/high-inclination-centaur-sdo-decam-2018/verify.py"
  repo: null
  data_inputs: "Public NOIRLab Source Catalog DR2 (NSC DR2), CTIO/DECam (W84) single-epoch InstCal FITS cutouts via Legacy Survey DR9/DR10 (PROPID 2014B-0404, DECaLS), ESA Gaia DR3, live IAU MPC catalogs (MPCORB, Distant, Unusual, Comets, ITF, MPChecker), and IMCCE SkyBoT."
  files:
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, WebP sizes, 4/4 split ADES PSV parity, Bowell HG photometry, 6-row residuals/chi2, Keplerian r(epoch), viewer parity, and jargon hygiene"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/observations.csv
      label: "All six Gaia DR3-anchored DECam observations with 0.01s-rounded UTC, PSF metrics, ESA Gaia DR3 WCS diffs, 10-body O-C residuals, and Bowell HG photometry"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/orbits.csv
      label: "Representative 10-body barycentric Keplerian solutions illustrating tightly pinned (r_hel, i, node) and honest single-opposition (a, e) degeneracy"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/diagnostics.json
      label: "Cold-start 5/5 LONO holdouts, MBA/Trojan/Centaur rejection profile, N=300 MC posterior bounds, Ep4 background galaxy audit, survey context, and anti-scoop ledger"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/psvs/NVSC182_W84_20180901_g1_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2018-09-01 z (Ep1, E. Schlafly & Z. Slepian; strict-public 0E/0W, MPC dry-run HTTP 200)"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/psvs/NVSC182_W84_20180902_g2_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2018-09-02 g/z (Ep2–3, A. Meisner & Z. Slepian; strict-public 0E/0W, MPC dry-run HTTP 200)"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/psvs/NVSC182_W84_20180907_g3_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2018-09-07..08 r/g (Ep4–5, Z. Slepian; strict-public 0E/0W, MPC dry-run HTTP 200)"
    - path: findings/code/high-inclination-centaur-sdo-decam-2018/psvs/NVSC182_W84_20180909_g4_ades2022.psv
      label: "Single-block ADES 2022 PSV: 2018-09-09 r (Ep6, Z. Slepian & B. Ansarinejad; strict-public 0E/0W, MPC dry-run HTTP 200)"
credit:
  observed_by: "CTIO/DECam (W84; NOIRLab PROPID 2014B-0404, DECaLS; PI D. Schlegel; observers E. Schlafly, A. Meisner, Z. Slepian, B. Ansarinejad)"
  measured_by: "Gaia DR3-anchored archival DECam InstCal astrometry and NSC DR2 PS1_DR1-calibrated photometry by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "CTIO/DECam (NOIRLab Source Catalog DR2 and Legacy Survey DR9/DR10), ESA Gaia DR3, IAU MPC, and IMCCE SkyBoT"
  release: "Public archival 2018 DECam exposures, NSC DR2, ESA Gaia DR3, and live MPC/ITF/SkyBoT catalogs as of 2026-12-20"
  usage_rules: "100% public archival data (NOIRLab / Legacy Survey, ESA Gaia DR3, IAU MPC, IMCCE SkyBoT)."
known_check:
  date: "2026-12-20"
  sources:
    - "Live IMCCE SkyBoT (-observer=W84, 1800″, default and -filter=0 across all 6 epochs) and live MPC MPChecker (W84, 30′, V < 25): 0 matches within 60″ and 0 slow movers (< 10″/hr) within 30′"
    - "Fresh live MPC catalogs (MPCORB 1,602,263 objects, Distant.txt 10,320, Unusual.txt 43,520, CometEls.txt 986) via narrow and 5°–25° wide-cone / 1-parameter orbital-locus PyERFA propagation, plus fresh live MPC ITF stream (8,932,081 lines): 0 same-lunation matches within 30′ (0 W84 within 3°), 0 ±180 d corridor links"
    - "Live 470-row GCT catalog + all 45 PSVs, live SkyDex main (59ced43a) and open/merged PRs through #2595, arXiv, Zenodo (including 25157200), Crossref, and OpenAlex: 0 prior claims"
  result: "DECam J2321+2055 (NVSC182) is novel, uncatalogued, unlinked in the MPC ITF, and unclaimed."
reported_to: "not yet"
---

## Plain-language summary

Searching 3,717.67 deg² of archival Dark Energy Camera images outside the Dark Energy Survey footprint uncovered an uncatalogued icy world, DECam J2321+2055 (NVSC182), moving across five nights in September 2018. Orbiting 26.26 AU from the Sun on a steep 25.66° tilt, this ~78–174 km Centaur or scattered-disk body is cleanly confirmed in six raw telescope frames against blank reference sky and passes every catalog and anti-scoop check.

## Introduction

High-inclination Centaurs and scattered-disk objects (SDOs) trace giant-planet scattering and dynamical delivery from the trans-Neptunian belt into the outer planetary region, yet wide-field surveys concentrated near the ecliptic systematically under-sample steep orbital inclinations. Systematic archival parallax linking of multi-night NOIRLab Source Catalog DR2 (NSC DR2) detections outside the Dark Energy Survey (DES) footprint recovers uncatalogued high-ecliptic-latitude worlds from existing public DECam imaging.

## Methods

Across a six-campaign, 3,717.67 deg² outside-DES DECam archival search (`3,048.08 deg²` with ≥ 4 nights; northern/equatorial footprint `1,003.51 deg²` ≥ 3n and `926.84 deg²` ≥ 4n), our topocentric parallax linker yielded `REAL = 6 | REV = 0 | SHUF = 0` at ≥ 4 nights (100% purity: five known KBOs plus DECam J2321+2055) alongside 13 total blind known-KBO recoveries including `(120347) Salacia` and `(202421) 2005 UQ513`. All six raw single-epoch DECam InstCal (`_ooi_`) cutouts (`PROPID 2014B-0404`, DECaLS) were verified against blank off-epoch references and cross-checked with independent proper-motion-propagated ESA Gaia DR3 WCS (`N_G3 = 6, 2, 2, 1, 3, 4`, including a south-shifted `512 × 512` cutout on Ep1 solving `N_G3 = 6` to `4.3 / 3.4 mas` RMS and `(-9.4, +1.4) mas` agreement). Mid-exposure timestamps use `DATE-OBS + EXPTIME/2 + 0.53 s` shutter latency rounded to `0.01 s` (`+0.53 s` = `0.62 mas` along-track; standard timing changes `RMS_1D` by `0.0000″`). Orbits were fit cold-start with a 10-body barycentric integrator (`0.0000 mas` difference vs an independent Sun + 8 planets + Moon `DOP853` cross-check). Astrometry is packaged into four single-block ADES 2022 PSVs (`trkSub = NVSC182`, split by verbatim FITS `OBSERVER`), each passing `archcheck --strict-public` (`0E/0W`, pure LF) and live MPC `submit_psv_test` HTTP 200 dry-run validation.

## Results

DECam J2321+2055 is detected across five nights (`2018-09-01` to `2018-09-09`, `7.96 d`) in `g`, `r`, and `z` with crisp stellar PSFs (`SNR = 15.6–26.9`, `FW_r = 0.86–1.02`, `q = 0.82–0.94`) and blank off-epoch sky (`Ref SNR = +0.17` to `+1.86`). The 10-body fit achieves `RMS_1D = 0.038″` (`χ² = 4.29` unweighted / `3.42` weighted, `dof = 6`; `0.031″` median / `0.030″` linear on independent ESA Gaia DR3 WCS) and pins `r_hel = 26.26 AU` (`N = 300` MC `1σ: [25.95, 26.52] AU`, `3σ: [25.45, 26.97] AU`), `i = 25.66°` (`1σ: [25.36°, 26.03°]`, `3σ: [24.95°, 26.50°]`), and `Ω = 237.00°`. All `5/5` cold-start leave-one-night-out (LONO) holdouts match blind within `0.083″–0.174″` (`0.060″–0.166″` on independent ESA Gaia DR3 WCS). Interloper hypotheses are decisively ruled out: bound main-belt asteroids (`a ≤ 4.5 AU`) at `2,459σ`, Jupiter Trojans (`a ≤ 5.5 AU`) at `2,267σ`, and inner Centaurs (`r ≤ 15 AU`) at `65.7σ` unconstrained (`6,372σ` bound). Mean colors `g = 22.64`, `r = 21.87`, `z = 21.62` (`g − r = +0.77`, `r − z = +0.26`) with exact Bowell et al. (1989) IAU HG (`G = 0.15`) phase correction (`α = 0.980°–1.137°`, mean `1.060°`, `Δm_HG = 0.152–0.167 mag`, mean `0.160 mag`) yield `H_r = 7.60`, `H_V = 7.91`, and diameter `D = 78–174 km` (`p_V = 0.20–0.04`; `110 km` at `p_V = 0.10`).

|Ep|UTC Mid-Exposure|Exposure / CCD|Band (Mag)|SNR / `FW_r`|ESA `N_G3`|`O − C` (`″`)|Cold LONO (`″`)|
|:---|:---|:---|:---|:---|:---|:---|:---|
|1|`2018-09-01T05:14:19.51Z`|`00767575-S24`|`z` (21.65)|21.5 / 0.97|6|`(+0.036, +0.015)`|0.102|
|2|`2018-09-02T03:56:19.81Z`|`00767903-N23`|`g` (22.63)|18.1 / 0.90|2|`(-0.011, -0.056)`|0.095|
|3|`2018-09-02T05:15:05.61Z`|`00767932-N23`|`z` (21.58)|15.6 / 0.92|2|`(-0.039, +0.036)`|0.088|
|4|`2018-09-07T05:12:52.70Z`|`00770067-N22`|`r` (21.83)|21.2 / 1.02|1|`(+0.068, +0.010)`|0.174|
|5|`2018-09-08T04:24:16.48Z`|`00770632-S24`|`g` (22.64)|26.9 / 0.92|3|`(-0.067, +0.005)`|0.102|
|6|`2018-09-09T04:23:02.79Z`|`00771079-S23`|`r` (21.91)|19.2 / 0.86|4|`(+0.014, -0.010)`|0.083|

## Discussion

Over a 7.96-day single-opposition arc, heliocentric distance (`26.26 AU`) and orbital plane (`i = 25.66°`, `Ω = 237.00°`) are tightly pinned, while semimajor axis and eccentricity remain degenerate across Centaur and scattered-disk orbits: `66.3%` of `N = 300` Monte Carlo clones are bound (`e < 1`) with median `a = 64.1 AU` (`1σ: [48.9, 153.3] AU`, `q = 24.4 AU`), spanning both Centaur-like and elongated SDO trajectories (`orbits.csv`). Epoch 4 (`00770067-N22`) sits `0.55″` NW of a faint red exponential background galaxy (`LS DR10 10995588263842473`, `r = 23.84`, `2.0 mag` fainter), directly explaining its `Ref SNR = +1.75` and `+0.068″` eastward residual (omitting Ep4 collapses the remaining five-epoch ESA Gaia DR3 RMS to `8.5 mas`). Candidate archival extensions on `2018-11-12` (a `z = 20.48` stationary star shifted on an edge-clipped `S31` cutout, with four faint orphans yielding hyperbolic `e = 1.58–2.35` fits) and `2017-11-13` (`0.68° × 0.27°` 3σ corridor) were explicitly rejected. Because `D = 78–174 km` is cleanly sub-500 km, this discovery leaves our combined `3,717.67 deg²` `D ≥ 500 km` dwarf-planet upper limit intact (`Σ_95 ≤ 0.00112 deg⁻²` at ≥ 3n). All four split ADES 2022 PSVs pass `archcheck --strict-public` (`0E/0W`) and MPC `submit_psv_test` HTTP 200 dry-run validation and are held here as an archival SkyDex release pending multi-opposition recovery or MPC review.
