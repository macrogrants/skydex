---
id: roman-1083-kbos
name: Discovery, 13.8-Hour Rotational Lightcurves, and Near-Infrared Colors of Twelve Trans-Neptunian Objects in NASA Roman Program 1083
short_description: All-18-detector (14.13M-detection, 0.281 deg²) Roman ecliptic stare discovery of twelve 3-band Kuiper Belt...
claim: First Discovery, Curvature Proof & 13.8 hr NIR Rotational Characterization
claim_type: new discovery
kind: trans-neptunian-cold-classical
uat:
- Kuiper belt
- Trans-Neptunian objects
- Light curves
moving: true
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-1083-kbos/figure1.webp
  figure_caption: Multi-panel verification figure for ROMAN-1083-KBO01..KBO12 (AAS85025).
  survey: auto
coords:
  ra_deg: 303.431282
  dec_deg: -19.993767
  epoch_mjd: 61313.5
identifiers:
- ROMAN-1083-KBO01..KBO12
- AAS85025
summary_rows:
- label: RNAAS / Registry
  value: AAS85025
  dim: '2026-12-12'
- label: detectors scanned
  value: '18'
- label: exposures per chip
  value: '120'
- label: total detections
  value: '14132709'
- label: survey area deg2
  value: 0.281 deg² (β = −0.03°)
- label: baseline hr
  value: '13.77'
reproduce:
  files:
  - path: findings/code/roman-1083-kbos/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-12'
  sources:
  - IMCCE SkyBoT (1.6° cone, L2-shifted)
  - NASA JPL sb_ident (1.1°×1.1°, 8,334 bodies)
  - Raw Roman L2 Single-Frame Pixels
  result: 0 / 12 (43 known MPC MBAs recovered at 0.59″; nearest KBO 2020 KY53 is 40.0′ away)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85025 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 12
---

## Plain-language summary
First Discovery, Curvature Proof & 13.8 hr NIR Rotational Characterization.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-12`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85025 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).
- Cross-link note: Submitted to RNAAS on 2026-12-12 (AAS85025). Independent rotational lightcurve (13.8 hr) and NIR color study in Roman PID 1083, complementing earlier PID 1083 TNO tracklet reports on Skydex (`roman-1083-tnos-mpc-2026-12-10`, `roman-1083-13-ultrafaint-tnos`).

## Methods & Results
An 18-detector moving-object sweep (14,132,709 detections across 2,160 Level-4 catalogs; 120 × 294.1 s exposures in F146, F106, and F158 over 13.77 hr on 2026 Sep 30–Oct 1; 0.281 deg²) of NASA Roman Space Telescope commissioning Program 1083 dead on the ecliptic plane (β = −0.03°, solar elongation 113.7°) uncovered twelve uncataloged trans-Neptunian objects (ROMAN-1083-KBO01 through KBO12; F146 = 23.74–25.56 AB, H_F146 = 7.35–9.54, D ≈ 36–100 km for p = 0.14). Using Roman's definitive ICRS/BCRS Sun–Earth L2 ephemeris (1,407,950 km from Earth), 3D Earth-to-L2 parallax transformation blindly recovers 43 unique known MPC main-belt asteroids (59 tracklets, 0.59″ median residual) while confirming zero prior counterparts for all 12 KBOs in IMCCE SkyBoT and NASA JPL sb_ident. All 12 are confirmed in raw single-frame Level-2 cutouts (7.5σ–79.8σ), walk 88–120 px across fixed stars, share Cold Classical Kuiper Belt kinematics (a_circ = 36.0–46.0 AU, 11/12 in 42.0–46.0 AU), and yield a 32.8σ ensemble detection of Earth's centripetal curvature (+2.20 ± 0.07 mas/hr², χ²_ν = 1.28 across nine unblended KBOs). Six exhibit strong single-band-verified rotational lightcurves, including four large-amplitude (Δm = 0.40–0.59 mag, P_rot ≈ 12.5–13.9 hr) elongated/contact-binary candidates (KBO04, KBO02, KBO11, KBO05).

| Metric | Value |
| --- | --- |
| `detectors_scanned` | 18 |
| `exposures_per_chip` | 120 |
| `total_detections` | 14132709 |
| `survey_area_deg2` | 0.281 deg² (β = −0.03°) |
| `baseline_hr` | 13.77 |
| `l2_parallax_controls` | 43 MPC MBAs (0.59″ med resid) |
| `new_kbos_count` | 12 |
| `helio_dist_range_au` | 36.0 – 46.0 AU (11/12 in 42–46 AU) |

## Prior-Art Audit & Caveats
- **IMCCE SkyBoT (1.6° cone, L2-shifted):** 0 / 12 (43 known MPC MBAs recovered at 0.59″; nearest KBO 2020 KY53 is 40.0′ away)
- **NASA JPL sb_ident (1.1°×1.1°, 8,334 bodies):** 0 / 12 (lost 2020 KO54 has 21° unc., V=26.35, expected curvature +3.5 mas/hr²)
- **Raw Roman L2 Single-Frame Pixels:** 12 / 12 confirmed across all 3 bands (7.5σ–79.8σ; 88–120 px walk vs 0.13 px star stability)

**Caveats:** Because 12.2–13.8 hr single-night arcs cannot separate orbital eccentricity from semi-major axis, a_circ carries ~10–20% uncertainty pending multi-night recovery. Odd–even minimum differences are unconstrained across the 1.9 hr filter-change gaps, so single-peaked (P_rot/2 ≈ 6.2–7.0 hr) aliases remain formally possible though Δm ≥ 0.4 mag favors double-peaked triaxial/contact-binary modulation. KBO10's F106 track crossed an m = 22.25 AB background galaxy (excluding its F106−F158 color), and KBO06's color is partially degenerate with its slow >14 hr rotation. Provisional Level-4 zero-points carry ~5% per-band commissioning uncertainty, mitigated via 36 reddening-corrected Gaia DR3 G2V field stars ((F106−F158)_Sun_AB = −0.161 ± 0.026).
