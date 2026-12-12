---
id: nsc-dr2-mba-candidate-nscm001
name: "NSCM001 — outer main-belt asteroid candidate (DECam 2014, NSC DR2)"
short_description: "Uncatalogued V 22.2 (H 18.7) outer main-belt asteroid linked over 7 nights of 2014 DECam data"
claim: "A moving source not matched to any catalogued asteroid at any of its 7 nights (2014 Mar 1–9, DECam, 38 NOIRLab Source Catalog DR2 detections; 5 nights found by a blind linker, 2 added by an ephemeris-guided precovery search) fits one orbit (a = 3.171 au, e = 0.150, i = 10.92°) with RMS 0.14\" and max residual 0.50\"."
claim_type: new discovery
status: candidate
kind: main belt asteroid candidate
moving: true

discoverer: "Tim Lantin (@timlantin)"
discovered_date: "2026-12-11"

viewer: solar-orbit

images:
  cutout: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56719-g-289646.webp"
  cutout_label: "DECam g 160 s · 2014-03-04 04:38 UTC · exp 289646 S12 (Legacy Surveys DR10 exposure panel, N up, E left)"
  cutouts:
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56716-g-288973.webp"
      label: "Precovery · 2014-03-01 03:22 UTC · g 174 s · exp 288973 CCD 25 · V 22.06 (DR10 exposure panel, CCD frame as served, 12.6\" wide)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56717-g-289234.webp"
      label: "2014-03-02 04:52 UTC · g 160 s · exp 289234 S13 · V 21.97"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56718-g-289400.webp"
      label: "Precovery · 2014-03-03 02:27 UTC · g 160 s · exp 289400 CCD 24 · V 22.17 (DR10 exposure panel, CCD frame as served, 12.6\" wide)"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56719-g-289646.webp"
      label: "2014-03-04 04:38 UTC · g 160 s · exp 289646 S12 · V 21.79"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56720-g-289819.webp"
      label: "2014-03-05 02:39 UTC · g 160 s · exp 289819 S11 · V 22.16"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56723-g-290506.webp"
      label: "2014-03-08 01:42 UTC · g 300 s · exp 290506 S25 · V 21.80"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-56724-g-290802.webp"
      label: "2014-03-09 04:17 UTC · g 300 s · exp 290802 S25 · V 22.07"
      crosshair: [0.5, 0.5]
    - src: "findings/assets/nsc-dr2-mba-candidate-nscm001/g193-dr10-coadd.webp"
      label: "Legacy Surveys DR10 coadd (stationary sky) at the 2014-03-02 position: nothing at the crosshair"
      crosshair: [0.5, 0.5]
  fov_arcsec: 25.2
  survey: legacy
  blink_surveys: []
  scale_label: '25.2" (96 px × 0.262"), N up, E left'
  figure: null
  figure_caption: null

coords:
  ra_deg: 153.092974
  dec_deg: -1.908250
  epoch_mjd: 56718.108603

identifiers:
  - "NSCM001 (draft ADES trkSub; not submitted)"
  - "NSC DR2 measids listed in findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_astrometry.csv"

summary_rows:
  - label: orbit (two-body)
    value: "a 3.171 au · e 0.150 · i 10.92°"
    dim: "38-detection n-body refit, heliocentric ecliptic J2000, epoch 2014-03-04 · q 2.694 au · formal 1σ: a 0.0006, e 0.0005, i 0.02° (optimistic for an 8-day arc)"
  - label: arc
    value: "7 nights · 8.22 d · 38 detections"
    dim: "2014-03-01 → 2014-03-09, DECam g/r/i, W84 · Mar 1 and Mar 3 added by precovery (2026-12-12)"
  - label: astrometry
    value: "RMS 0.137\" · max 0.50\""
    dim: "38-detection refit; the 6 precovery detections RMS 0.074\", max 0.14\"; Find_Orb mean residual 0.10\" with matching elements"
  - label: brightness
    value: "V ≈ 22.17 ± 0.23 · H ≈ 18.6"
    dim: "r 2.75 au, Δ 1.78 au, phase 4.7–7.1°; ~0.65–1.1 km for p_V 0.15–0.05"
  - label: known-object checks
    value: "0 catalogued objects within 60\" at all 7 nights"
    dim: "MPChecker, SkyBoT, JPL SBIdent each with an in-query positive control; MPC ITF 0 within 30\""

viewer_data:
  export_pill: "NSCM001 · outer main-belt candidate · a 3.17 au · i 10.9° · 7 nights (2014)"
  el:
    a: 3.171157
    e: 0.150482
    i: 10.916395
    node: 292.431494
    peri: 194.599749
    M0: 23.424650
    n: 0.174533
    epoch: 2456720.5
  obs_jd:
    - 2456717.535245
    - 2456717.640007
    - 2456719.598473
    - 2456719.601746
    - 2456719.790429
    - 2456719.793756
    - 2456718.608603
    - 2456718.610795
    - 2456718.700987
    - 2456718.703178
    - 2456718.794157
    - 2456718.796365
    - 2456720.601861
    - 2456720.693243
    - 2456720.785284
    - 2456720.787453
    - 2456721.598384
    - 2456721.608841
    - 2456721.611037
    - 2456721.707189
    - 2456724.520019
    - 2456724.529947
    - 2456724.539868
    - 2456724.571299
    - 2456724.651331
    - 2456724.682011
    - 2456724.688162
    - 2456724.725879
    - 2456724.726599
    - 2456724.795162
    - 2456725.557214
    - 2456725.634020
    - 2456725.678730
    - 2456725.694376
    - 2456725.695070
    - 2456725.695754
    - 2456725.739803
    - 2456725.755452

reproduce:
  command: "python3 findings/code/nsc-dr2-mba-candidate-nscm001/verify.py"
  files:
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/verify.py
      label: "Recomputes residual RMS/max and the elements from the fitted state vector (numpy/pandas)"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/kep.py
      label: "Two-body propagator, light-time ephemeris and element conversion used by the linker and fit"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_astrometry.csv
      label: "32 NSC DR2 detections (measid, exposure, mid-exposure UTC MJD, RA/Dec, errors, mag, V, observer vector)"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_residuals.csv
      label: "Per-detection O−C residuals of the two-body fit"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_summary.json
      label: "Fitted state vector, elements, formal 1σ, geometry, photometry"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001.obs
      label: "MPC 80-column version of the astrometry (for Find_Orb); NOT submitted"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_knowncheck_mpchecker_skybot.csv
      label: "MPChecker + SkyBoT per night, with the in-query positive control"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_knowncheck_jpl_sbident.csv
      label: "JPL SBIdent (sb-ns n and u) per night, with the in-query positive control"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_itf_check.csv
      label: "MPC Isolated Tracklet File proximity check (±3 d of each night, 30\")"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/verify_precovery.py
      label: "Recomputes the 38-detection refit RMS/max (all and precovery-only) and the elements from the refit state vector"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_precovery_astrometry.csv
      label: "The 6 precovery detections (2014-03-01, 2014-03-03), same columns as the discovery table plus residuals"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_refit38_residuals.csv
      label: "Per-detection residuals of the 38-detection n-body refit (Sun + 8 planets)"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_refit38_summary.json
      label: "Refit state vector, elements, formal 1σ, RMS"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_precovery_knowncheck.csv
      label: "MPChecker / SkyBoT / SBIdent for the two precovery nights, with in-query positive controls"
    - path: findings/code/nsc-dr2-mba-candidate-nscm001/NSCM001_precovery_knowncheck_jpl_0301.csv
      label: "SBIdent retry for 2014-03-01 (the first query failed), with its positive control"
  repo: null
  data_inputs: "NOIRLab Source Catalog DR2 (nsc_dr2.meas, nsc_dr2.exposure, nsc_dr2.object) via Astro Data Lab TAP, pilot box ecliptic longitude 148–168°, latitude −18° to −6°, 4,473 DECam exposures (depth95 ≥ 22.5, 2013–2019); Gaia DR3 for stationary-source masks; IMCCE SkyBoT; MPC MPCORB and ITF (downloaded 2026-12-11); Legacy Surveys DR10 viewer stamps."

credit:
  observed_by: "DECam on the CTIO Blanco 4 m (W84), archival public exposures of 2014 March (NOIRLab Astro Data Archive): programs 2014A-0608 (High cadence Transient Survey, PI F. Förster; observers L. Galbany, S. González-Gaitán) and 2014A-0313 (PI A. K. Vivas)"
  measured_by: "NOIRLab Source Catalog DR2 (Nidever et al. 2021, AJ 161, 192) via Astro Data Lab"
  found_by: "Tim Lantin (@timlantin), with AI assistance (Claude Code)"

data:
  survey: "NOIRLab Source Catalog DR2 (DECam)"
  release: "NSC DR2 (Astro Data Lab), Legacy Surveys DR10 viewer"
  usage_rules: "Public NOIRLab / Astro Data Lab catalogue data and Legacy Surveys public images, used with attribution."

known_check:
  date: "2026-12-11"
  sources:
    - "MPC MPChecker web form (all 5 nights; same-query positive control returned at 0.7–3.6\")"
    - "IMCCE SkyBoT conesearch, observer W84 (all 5 nights; control returned at 0.1–0.2\")"
    - "JPL SBIdent sb-ns=n and u, W84 (all 5 nights; control returned at 0.0–3.6\")"
    - "MPC Isolated Tracklet File, 8.88M rows (±3 d of each night, 30\")"
    - "MPCORB element-space neighbours; MPC observations of the single-opposition neighbours 2014 EZ140 and 2014 EQ323 compared with this orbit"
    - "MPChecker 30' field on every night, searched for a catalogued object keeping a constant offset (stale-orbit test)"
    - "Skydex main branch and PRs"
    - "2026-12-12 precovery nights (2014-03-01, 2014-03-03): MPChecker, SkyBoT and SBIdent with in-query positive controls; MPC ITF within 90\" of the orbit's 4σ variant cloud across 2014"
  result: "No catalogued object within 60\" of the candidate on any of the 5 nights in MPChecker, SkyBoT or SBIdent, each query returning its positive control (SBIdent for 2014-03-02 needed one retry after a timeout). Nearest ITF observation 236\" away. Single-opposition element neighbours with 2014 observations (2014 EZ140, 2014 EQ323) are 22,900\" and 2,800\" off this orbit; no catalogued object keeps a constant offset in a 30' field. Precovery nights: no catalogued object within 60\" on 2014-03-03; on 2014-03-01 the only one is (442731) 2012 VU91 at 47–48\", which NSC detects separately as its own g = 21.0 source, so it is not this object. Controls returned on both nights; no ITF observation within 90\" of the orbit anywhere in 2014."

reported_to: "not yet"
---

## Evidence

- **Blind linker, validated.** HelioLinC-style linking (Holman et al. 2018; Heinze et al. 2022) of 4.31 M cleaned transient NSC DR2 detections from 4,473 DECam exposures in the pilot box. Two-body acceptance: ≥ 3 nights, ≥ 6 detections, RMS ≤ 0.30", max residual ≤ 1.0" (criteria fixed before candidates were inspected).
- **Known-object recovery:** 1,534 of 3,380 linkable SkyBoT-identified asteroids recovered (45%; 51% at V 21–22, 44% at V 22–22.5).
- **False-link control:** three night-permuted copies of the data gave **0, 0 and 2** accepted linkages against **2,003** in the real data.
- **This object:** found directly by the linker as one 5-night linkage (32 detections: 6 + 4 + 4 + 10 + 8). RMS 0.146", per-night mean residual 0.08–0.14".
- **Independent orbit fit:** Find_Orb gives q 2.6960 au, e 0.1498, i 10.916°, Ω 292.427°, RMS 0.10", matching the own fit.
- **Precovery (2026-12-12).** The 5-night orbit was propagated as a 2,000-variant cloud (σ×4) and checked against every NSC DR2 exposure in 2014. Six detections on two further nights fit: 2014-03-01 (2) and 2014-03-03 (4), with residuals 0.074" RMS, max 0.14", and g 22.17–22.56 against a predicted 22.35–22.38. They had passed the linker's own cleaning but were not attributed by it. These two nights were added after the original claim, by ephemeris guidance rather than blind linking; they extend the arc from 7.15 to 8.22 d but barely move the orbit (a changes by 0.0001 au). Two further 2014-03-03 detections that also fit were left out because they are 0.6–1.1 mag too bright beside a bright galaxy (likely blended).
- **Pixels:** a point source sits at the predicted position in the Legacy Surveys DR10 exposure panels for 31 of 32 detections (the i-band panel of exposure tu2214217 was not served), and the DR10 coadd is empty at every detection position.

## Measured

| UTC night | detections | first RA, Dec (°) | V (median) | bands | mean / max residual |
|---|---|---|---|---|---|
| 2014-03-01 (precovery) | 2 | 153.31541, −1.94907 | 22.18 | g | 0.04" / 0.04" |
| 2014-03-02 | 6 | 153.09297, −1.90825 | 22.12 | g | 0.11" / 0.22" |
| 2014-03-03 (precovery) | 4 | 152.89036, −1.86912 | 22.06 | g | 0.07" / 0.14" |
| 2014-03-04 | 4 | 152.68710, −1.82810 | 22.13 | g | 0.08" / 0.13" |
| 2014-03-05 | 4 | 152.48778, −1.78616 | 22.22 | g | 0.09" / 0.12" |
| 2014-03-08 | 10 | 151.92005, −1.65675 | 22.26 | g, r | 0.14" / 0.50" |
| 2014-03-09 | 8 | 151.72485, −1.60896 | 22.23 | g, r, i | 0.08" / 0.30" |

Sky motion ≈ 32"/h (retrograde near opposition). Full tables with NSC measids in `NSCM001_astrometry.csv` and `NSCM001_precovery_astrometry.csv`. Residuals in this table for the original nights are from the 32-detection fit.

## Inferred

- Heliocentric ecliptic J2000 elements at 2014-03-04.0 from the 38-detection n-body refit: a = 3.1712 au, e = 0.1505, i = 10.916°, Ω = 292.43°, ω = 194.6°, M = 23.4° (formal 1σ 0.0006 au, 0.0005, 0.02°, 0.07°, 0.8°, 0.6°; formal errors from an 8-day arc are optimistic). The original 32-detection two-body fit gave a = 3.1711, e = 0.1503, i = 10.915°.
- Outer main belt. H ≈ 18.6 (median V − 5 log rΔ = 18.74, minus about 0.15 mag for the 5–7° phase angle), roughly 1 km across (0.65–1.1 km for p_V 0.15–0.05; dark albedos are typical in the outer belt).

## Confidence

The link is secure (5 nights, two fitters, near-zero false-link rate, clean pixels). That it is uncatalogued is a computed result from three services with positive controls on every night, the ITF, and identity tests against the nearest single-opposition element neighbours that have 2014 observations. The main risk is a catalogued object whose 2014 ephemeris is badly wrong and which has no 2014 observations; the 30' constant-offset search found none.

## Left out

- One i-band detection had no Legacy Surveys exposure panel; it is kept in the fit.
- No second opposition. The 2026-12-12 precovery search covered every NSC DR2 exposure (DECam, Mosaic3, 90Prime) from 2012 to 2019. 2015 was too faint (V 24.1–24.2); in 2017 at most 42% of the uncertainty cloud fell on nights deep enough (recovery chance about 0.2); the bright 2012-11 and 2018-12 oppositions were never imaged by NSC DR2. Two unconfirmable 2-detection tracklets on 2017-09-17 (each ≲5% likely) were not used.

## Open questions

- Recovery at another opposition would secure the orbit. The 2018-12 opposition (V ≈ 22.1, Dec ≈ +30°) is outside NSC DR2 but may be in Pan-STARRS, DES or ZTF; the uncertainty there is a few degrees, so a wide search is needed.

## Reproduce

`python3 findings/code/nsc-dr2-mba-candidate-nscm001/verify.py` recomputes the residual statistics and elements from the attached files. Method credits: NSC DR2 (Nidever et al. 2021); HelioLinC (Holman et al. 2018; Heinze et al. 2022); the Skydex Solar System work of Barbaste (NSC/DECam anchored precovery), Cerati (OrbitSift, arXiv:2611.14330) and Wilson (DEEP MBAs), whose vetting conventions this follows. Found with AI assistance (Claude Code); all numbers above were produced by the attached code.

## Corrections

- 2026-12-11: first staged.
- 2026-12-12: size corrected to ~1 km.
- 2026-12-12: precovery added two nights (2014-03-01, 2014-03-03; 6 detections). Arc now 7 nights, 8.22 d, 38 detections; elements, RMS, known-object checks and image credits (observing programs and observers) updated.
