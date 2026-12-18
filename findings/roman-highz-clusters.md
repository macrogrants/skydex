---
id: roman-highz-clusters
name: Seven Uncataloged High-Redshift (z = 1.20–1.52) Massive Red-Sequence Galaxy Clusters Across 2.26 deg² of Roman WFI (PID 1020)
short_description: 7 new clusters (6.7–11.8σ) + 3 benchmarks · 1.18 Mpc binary pair RCL1A+1B · 29× Voronoi NFW core (Δχ²=83)
claim: First blind seven-band NASA Roman WFI discovery of seven uncataloged z = 1.20–1.52 massive red-sequence galaxy clusters (including a 1.18 Mpc equal-redshift binary pair) with gap-free 0.11" WCS-mosaicked core portraits and Voronoi-deblended NFW halo profile
claim_type: new discovery
kind: high-redshift-galaxy-clusters-binary
uat:
- High-redshift galaxy clusters
- Galaxy clusters
- Brightest cluster galaxies
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-17'
viewer: figure
images:
  figure: findings/assets/roman-highz-clusters/figure1.webp
  figure_caption: Multi-panel verification figure for RCL1A–RCL6 (Roman PID 1020 High-z Clusters) (AAS85406).
  survey: auto
  cutout: findings/assets/roman-highz-clusters/cutout.webp
  cutout_label: RCL1A–RCL6 (Roman PID 1020 High-z Clusters) cutout (N up, E left)
coords:
  ra_deg: 228.5666
  dec_deg: 39.3774
identifiers:
- RCL1A–RCL6 (Roman PID 1020 High-z Clusters)
- AAS85406
summary_rows:
- label: RNAAS / Registry
  value: AAS85406
  dim: '2026-12-17'
- label: survey area deg2
  value: '2.257'
- label: clean galaxies
  value: '237199'
- label: new clusters
  value: '7'
- label: blind benchmarks
  value: '3'
- label: redshift range
  value: 1.20–1.52
reproduce:
  files:
  - path: findings/code/roman-highz-clusters/summary.json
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
  date: '2026-12-17'
  sources:
  - Gonzalez et al. (2019, MaDCoWS, ApJS 240, 33)
  - Wen & Han (2024, ApJS 272, 39)
  - Zou+2021/2022 / WHL15 / redMaPPer / ACT-DR5 / Planck PSZ2 / eRASS1 / Abell / NED
  - Tinker et al. (2008) & Planck (2020)
  result: MOO J1026+0951 blindly recovered at 3.2" (13.5σ, Roman z = 1.20 vs 1.28); 0 MaDCoWS counterparts for RCL1A–RCL6.
reported_to: "Submitted to New Astronomy (Elsevier, 2026-12-18); Zenodo DOI 10.5281/zenodo.25378623; prior RNAAS submission AAS85406 (2026-12-17) administratively withdrawn 2026-12-17 under 1-at-a-time policy"
batch_count: 7
---

## Plain-language summary
First blind seven-band NASA Roman WFI discovery of seven uncataloged z = 1.20–1.52 massive red-sequence galaxy clusters (including a 1.18 Mpc equal-redshift binary pair) with gap-free 0.11" WCS-mosaicked core portraits and Voronoi-deblended NFW halo profile.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-17`
- **Formal submission record:** Submitted to New Astronomy (Elsevier, 2026-12-18); Zenodo DOI 10.5281/zenodo.25378623; prior RNAAS submission AAS85406 (2026-12-17) administratively withdrawn 2026-12-17 under 1-at-a-time policy
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).
- Context note: Submitted to RNAAS on 2026-12-17 (AAS85406). Complements `roman-commissioning-galaxy-cluster-search-limits` (which searched PIDs 1049/1062/1084 with 0 surviving clusters) by scanning six seven-band PID 1020 fields (2.26 deg^2) and uncovering 7 uncataloged z=1.20-1.52 clusters plus 3 blindly recovered high-z benchmarks.

## Methods & Results
A uniform seven-band (F062–F213, 0.62–2.13 μm) matched-filter search across 2.257 deg² (237,199 clean galaxies) in six NASA Roman Space Telescope commissioning fields (PID 1020) uses a unified 2–3 Gyr FSPS passive template (0.45·FSPS_003 + 0.55·FSPS_004, D4000 = 1.64) and 20,000 uniform-footprint background probes to return 11 peaks at ≥6.7σ (post-recentering N40 ≥ 11 and core passive BCG < 21.0 within 25"). Cross-matching ten VizieR cluster catalogs plus live NED cone searches within 100" classifies three blindly recovered known high-z benchmarks—MOO J1026+0951 (3.2", 13.5σ, Roman z = 1.20 vs 1.28), WH-J151746.6−033043 (32.6", 14.5σ, z = 1.44 vs optical 1.21), and WH-J155818.9+061350 (52.1", 6.7σ, z = 1.12 vs 1.17)—one excluded neighbor (93.9" from WH-J102239.8+190637), and seven uncataloged high-redshift clusters (RCL1A–RCL6, 6.7σ–11.8σ, z = 1.20–1.52). RCL1A and RCL1B in 228p38 form an equal-redshift binary pair separated by 137.2" (1.18 Mpc at z = 1.24, Δz = 0.00 ± 0.04, combined M₅₀₀ ~ 1.7×10¹⁴ M☉). Each core hosts a massive elliptical BCG (log M_*/M☉ = 11.21–11.61 via forward-modeled K_{H→F158}), and the Voronoi-deblended stacked radial profile peaks at 29× background, fitting a projected NFW halo (r_s = 89 ± 37 kpc, χ² = 10.35/3 vs flat null Δχ² = 83.2).

| Metric | Value |
| --- | --- |
| `survey_area_deg2` | 2.257 |
| `clean_galaxies` | 237199 |
| `new_clusters` | 7 |
| `blind_benchmarks` | 3 |
| `redshift_range` | 1.20–1.52 |
| `peak_overdensity_sigma` | 11.8 |
| `binary_pair_sep_mpc` | 1.18 |
| `bcg_log_mstar_range` | 11.21–11.61 |

## Prior-Art Audit & Caveats
- **Gonzalez et al. (2019, MaDCoWS, ApJS 240, 33):** MOO J1026+0951 blindly recovered at 3.2" (13.5σ, Roman z = 1.20 vs 1.28); 0 MaDCoWS counterparts for RCL1A–RCL6.
- **Wen & Han (2024, ApJS 272, 39):** WH-J151746.6−033043 (32.6", 14.5σ) & WH-J155818.9+061350 (52.1", 6.7σ) recovered as benchmarks; one 156p18 peak excluded at 93.9" from WH-J102239.8+190637; 0 high-z matches for RCL1A–RCL6 (RCL3 sits 73.1" from foreground z = 0.57 group).
- **Zou+2021/2022 / WHL15 / redMaPPer / ACT-DR5 / Planck PSZ2 / eRASS1 / Abell / NED:** 0 counterparts within 100" of any of RCL1A–RCL6.
- **Tinker et al. (2008) & Planck (2020):** 3–4 systems near M₅₀₀ >= 0.9×10¹⁴ M☉ (benchmarks + RCL1A/RCL2) across 2.26 deg² at z = 1.2–1.5 match ΛCDM predictions (~2–3 clusters).

**Caveats:** The three blindly recovered benchmarks confirm ~0.05–0.10 passive-template age systematic uncertainty beyond the ±0.03 statistical errors (with optical WH24 photo-z saturating at 1.21 vs Roman NIR 1.44 on WH-J151746.6−033043), motivating spectroscopic confirmation. BCG half-light radii R_e are observed (un-deconvolved) fluxfrac_radius_50 measurements, and empirical M₅₀₀ values carry factor-of-two richness-mass scatter. RCL3 lies 73.1" from an unrelated foreground z = 0.57 group.
