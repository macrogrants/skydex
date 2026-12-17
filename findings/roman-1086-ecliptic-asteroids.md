---
id: roman-1086-ecliptic-asteroids
name: Eight Raw-Pixel-Verified Sub-Kilometer to Kilometer-Scale Asteroids and Direct Sun–Earth L2 Parallax Recovery in NASA Roman Program
short_description: 8 L2-verified multi-chip asteroids (F106 = 23.6–24.5 AB, H_V ≈ 18.7–20.9, D ≈ 200–1,100 m) + 0.35% Roman-L2...
claim: Eight raw-L2-pixel-verified uncataloged sub-km to km-scale Solar System asteroids (two 71-min arcs, six 17-min arcs, velocity-aligned trails) plus direct 0.35% recovery of NASA Roman's Sun–Earth L2 baseline (B_⊥ = 881,219 km vs Horizons 884,328 km) across...
claim_type: new discovery
kind: main-belt-asteroids-sub-km-to-km
uat:
- Main belt asteroids
- Asteroids
- Parallax
moving: true
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-10'
viewer: figure
images:
  figure: findings/assets/roman-1086-ecliptic-asteroids/figure1.webp
  figure_caption: Multi-panel verification figure for Roman PID 1086 Asteroids (R1086-01 to R1086-08) (Project Wren / AAS84922 (ms_id=162135)).
  survey: auto
coords:
  ra_deg: 313.217765
  dec_deg: -18.861554
  epoch_mjd: 61322.27
identifiers:
- Roman PID 1086 Asteroids (R1086-01 to R1086-08)
- AAS84922 (ms_id=162135)
summary_rows:
- label: RNAAS / Registry
  value: AAS84922 (ms_id=162135)
  dim: '2026-12-10'
- label: Program
  value: NASA Roman PID 1086 (F106)
- label: Epoch
  value: 2026-10-09 05:44–07:10 UTC
- label: Ecliptic Coords
  value: λ = 310.16°, β = −1.72°, ε = 114.2°
- label: Total Tracklets
  value: 53 prograde (null mean 1.20)
- label: L2 Baseline Fit
  value: 881,219 km (0.35% vs Horizons)
reproduce:
  files:
  - path: findings/code/roman-1086-ecliptic-asteroids/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung (Project Wren)
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-10'
  sources:
  - status
  - summary
  result: uncataloged_candidates_jpl_20261210
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-10, AAS84922 (ms_id=162135) — Under review at RNAAS (intake acknowledged 2026-12-14; CC BY 4.0 license signed 2026-12-15)
batch_count: 8
---

## Plain-language summary
Eight raw-L2-pixel-verified uncataloged sub-km to km-scale Solar System asteroids (two 71-min arcs, six 17-min arcs, velocity-aligned trails) plus direct 0.35% recovery of NASA Roman's Sun–Earth L2 baseline (B_⊥ = 881,219 km vs Horizons 884,328 km) across....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-10`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-10, AAS84922 (ms_id=162135) — Under review at RNAAS (intake acknowledged 2026-12-14; CC BY 4.0 license signed 2026-12-15)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
A blind constant-velocity moving-object search across all 432 public Level-4 F106 catalogs (1.68 million detections; 2026 October 9, 05:44–07:10 UTC) of NASA Nancy Grace Roman Space Telescope commissioning Program 1086 near the ecliptic (λ = 310.16°, β = −1.72°, ε = 114.2°) recovers 53 prograde Solar System tracklets against a 10-trial time-scrambled null mean of 1.20. Twenty-two tracklets are confirmed known JPL asteroids displaced along Roman's Sun–Earth L2 parallax ray (PA = 262.9°); fitting 21 well-constrained orbits recovers Roman's exact projected baseline B_⊥ = 1,215.0″·AU (8.81×10⁵ km), matching JPL Horizons -211 (8.84×10⁵ km) to 0.35% (RMS = 5.2″) with 11–39 mas external astrometric accuracy. From 30 uncataloged faint candidates (F106 = 23.4–24.7 AB), we verify eight multi-detector asteroids (R1086-01 through R1086-08; H_V ≈ 18.7–20.9, D ≈ 200–1,100 m) directly in raw calibrated Level-2 (_cal.asdf) pixels, confirming blank-sky blinks, 2–3 independent WFI detector transitions, and velocity-aligned intra-exposure trailing.

| Metric | Value |
| --- | --- |
| `Program` | NASA Roman PID 1086 (F106) |
| `Epoch` | 2026-10-09 05:44–07:10 UTC |
| `Ecliptic Coords` | λ = 310.16°, β = −1.72°, ε = 114.2° |
| `Total Tracklets` | 53 prograde (null mean 1.20) |
| `L2 Baseline Fit` | 881,219 km (0.35% vs Horizons) |
| `External Astrometry` | 11–39 mas (Horizons 500@-211) |
| `L2-Verified New` | 8 asteroids (2×71m, 6×17m arcs) |
| `F106 Magnitude` | 23.61 – 24.49 AB |

## Prior-Art Audit & Caveats
- **status:** uncataloged_candidates_jpl_20261210
- **summary:** Zero matches in JPL sb_ident.api (V <= 26, snapshot 2026-12-10, 4,614 bodies) along the exact L2 parallax ray and zero JPL Horizons 500@-211 matches within 60″ for nearest-rate known bodies. Unlinked MPC ITF tracklets and high-uncertainty 1-opposition orbits cannot be strictly excluded on 17–71 min arcs.

**Caveats:** Single-visit 17–71 min arcs (3 points) are not independently linkable without multi-night follow-up and cannot strictly exclude poorly constrained single-opposition known orbits or unlinked MPC Isolated Tracklet File (ITF) entries. R1086-05 (v_β = +7.1″/hr) and R1086-07 (v_β = +7.2″/hr) show high ecliptic-latitude rates indicating inclined or non-circular orbits where circular r_circ estimates are illustrative only. Color (V − F106 ≈ +0.55 ± 0.25) and eccentricity (10.5% RMS on 21 controls) further widen individual diameter ranges.
