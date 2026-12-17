---
id: roman-fornax-a
name: 'NASA Roman 0.62–2.13 μm Imaging of the NGC 1316 (Fornax A) Merger System: Outer-Halo Extended Star Clusters, the SH2 Cluster Ring,'
short_description: First space 2.13 μm census of 106 Fornax A star clusters, four resolved outer-halo extended clusters/UCDs, 192...
claim: First space-based 2.13 μm (F213) census of 106 velocity-confirmed NGC 1316 (Fornax A) star clusters (93 at r ≥ 15 kpc), neighbor-masked 2D empirical-PSF Plummer resolution of four isolated outer-halo extended clusters/UCDs (r_eff = 6.6–14.9 pc vs 0.20 pc...
claim_type: new discovery
kind: extragalactic-merger-halo-ucds
uat:
- Elliptical galaxies
- Globular star clusters
- Dwarf galaxies
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-15'
viewer: figure
images:
  figure: findings/assets/roman-fornax-a/figure1.webp
  figure_caption: Multi-panel verification figure for NGC 1316 (Fornax A) Merger Cluster Halo, SH2 & FDSLSB173 (Project Wren / AAS85265).
  survey: auto
  cutout: findings/assets/roman-fornax-a/cutout.webp
  cutout_label: NGC 1316 (Fornax A) Merger Cluster Halo, SH2 & FDSLSB173 cutout (N up, E left)
coords:
  ra_deg: 50.6741
  dec_deg: -37.2082
identifiers:
- NGC 1316 (Fornax A) Merger Cluster Halo, SH2 & FDSLSB173
- AAS85265
summary_rows:
- label: RNAAS / Registry
  value: AAS85265
  dim: '2026-12-15'
- label: Confirmed Clusters (2.13 μm)
  value: 106 clean (93 outer halo r ≥ 15 kpc)
- label: C−R vs. F062−F213
  value: Spearman ρ = +0.416 (p = 1.70×10⁻⁵)
- label: Blue vs. Red F062−F213
  value: +0.484 vs. +0.934 mag (p = 3.57×10⁻⁴)
- label: Outer-Halo Resolved UCDs
  value: 4 clusters (6.6–14.9 pc; 3 zero-HST)
- label: 74-Star LOO Gaia Control
  value: med 0.20 pc, max 0.20 pc (unresolved)
reproduce:
  files:
  - path: findings/code/roman-fornax-a/summary.json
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
  date: '2026-12-15'
  sources:
  - Richtler et al. (2012a, 2014)
  - Richtler et al. (2012b, 2017)
  - MAST HST/JWST Footprints
  - Venhola et al. (2022)
  result: 193 confirmed NGC 1316 clusters (Washington C−R); 0 space 2.13 μm
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-15, AAS85265 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
---

## Plain-language summary
First space-based 2.13 μm (F213) census of 106 velocity-confirmed NGC 1316 (Fornax A) star clusters (93 at r ≥ 15 kpc), neighbor-masked 2D empirical-PSF Plummer resolution of four isolated outer-halo extended clusters/UCDs (r_eff = 6.6–14.9 pc vs 0.20 pc....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-15`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-15, AAS85265 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
Analyzing public NASA Roman Space Telescope Wide Field Instrument commissioning imaging (PID 1060; F062, F158, and F213) of the giant elliptical merger remnant NGC 1316 (Fornax A; d = 20.0 Mpc), I present the first space-based 2.13 μm census of 106 velocity-confirmed star clusters (93 in the outer halo at r ≥ 15 kpc). Roman F062 − F213 correlates tightly with Washington C − R (Spearman ρ = 0.416, p = 1.70×10⁻⁵), cleanly separating metal-poor blue halo globular clusters (+0.484 mag) from metal-rich/intermediate-age merger clusters (+0.934 mag; Mann–Whitney p = 3.57×10⁻⁴), while flat F158 − F213 colors (−0.308 vs. −0.264 mag, p = 0.21) disfavor a < 1 Gyr TP-AGB burst. On nine drizzled 0.055"/pix Level-3 coadds, neighbor-masked 2D empirical-PSF-convolved Plummer fits resolve four isolated outer-halo clusters at 32.6–54.5 kpc (r_eff = 6.6–14.9 pc, Δχ² = 627–4,515; vs. 0.20 pc for all 74 leave-one-out Gaia DR3 control stars), including three ([RBD2012] 3579, 4308, and 1752) with zero prior HST or JWST science observations. At 36.8 kpc, first space-based 2.13 μm imaging of the merger cluster ring SH2 resolves 192 knots around an evacuated r ≤ 1.0" near-infrared core (1.67× peak-ring/core contrast in both F158 and F213), contrasting starkly with the smooth centrally peaked exponential profile (h = 1.70"–1.98", 165–192 pc; F062 = 20.88) of the previously unimaged 56.5 kpc diffuse dwarf [VPS2022] FDSLSB173 and directly confirming Richtler et al. (2017)'s merger-gas-cloud origin for SH2.

| Metric | Value |
| --- | --- |
| `Confirmed Clusters (2.13 μm)` | 106 clean (93 outer halo r ≥ 15 kpc) |
| `C−R vs. F062−F213` | Spearman ρ = +0.416 (p = 1.70×10⁻⁵) |
| `Blue vs. Red F062−F213` | +0.484 vs. +0.934 mag (p = 3.57×10⁻⁴) |
| `Outer-Halo Resolved UCDs` | 4 clusters (6.6–14.9 pc; 3 zero-HST) |
| `74-Star LOO Gaia Control` | med 0.20 pc, max 0.20 pc (unresolved) |
| `SH2 Resolved Knots` | 195 F062 / 192 F213 (med −0.151 mag) |
| `SH2 Ring/Core Contrast` | 1.67× peak median (1.52× mean, F158 & F213) |
| `FDSLSB173 Exp. Profile` | h = 1.70"–1.98" (165–192 pc, zero HST) |

## Prior-Art Audit & Caveats
- **Richtler et al. (2012a, 2014):** 193 confirmed NGC 1316 clusters (Washington C−R); 0 space 2.13 μm
- **Richtler et al. (2012b, 2017):** SH2 cluster ring (VLT/VIMOS near-solar gas); HST ended at WFC3 F160W
- **MAST HST/JWST Footprints:** 0 prior HST/JWST science obs for RBD 3579, 4308, 1752 & FDSLSB173
- **Venhola et al. (2022):** FDSLSB173 ground r'=20.9±0.2, R_e=2.8"±0.6" — first space imaging here

**Caveats:** Circular 2D Plummer models provide effective projected radii without fitting free Sérsic indices; for [RBD2012] 4308, masking a 63σ companion at 0.72" east and checking r ≤ 0.50" confirms its extended nature (8.5–10.1 pc) while avoiding neighbor inflation. Optical-only WFPC2 cluster [RHK2014] n1316 gc20439 contains a newly resolved ultra-red neighbor 0.5"–0.6" north (36σ in F158) that drives its apparent elongation. Nine of 115 Level-4 catalog matches are excluded due to one F062 non-detection, one central host-contaminated Kron aperture ([SDC96] 4), and seven extreme-color outliers.
