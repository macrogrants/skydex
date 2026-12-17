---
id: roman-1088-quasars
name: Spectroscopic Confirmation and Virial Black Hole Masses of Six Uncataloged Active Galactic Nuclei and Quasars in NASA Roman
short_description: Dual-disperser NASA Roman WFI spectroscopy (PID 1088 G150 grism + P127 prism) combined with 5-band 0.055″/px...
claim: First Multi-Line Roman G150+P127 Spectroscopic Confirmation & Virial SMBH Masses of Six Uncataloged AGN/Quasars in PFAC Deep Field
claim_type: new discovery
kind: broad-line-agn-quasars-virial-smbhs
uat:
- Quasars
- Supermassive black holes
- Active galactic nuclei
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1088-quasars/figure1.webp
  figure_caption: Multi-panel verification figure for R1088-Q1..Q6 (Roman PID 1088 AGN & Quasars) (AAS85173).
  survey: auto
  cutout: findings/assets/roman-1088-quasars/cutout.webp
  cutout_label: R1088-Q1..Q6 (Roman PID 1088 AGN & Quasars) cutout (N up, E left)
coords:
  ra_deg: 264.84355
  dec_deg: 73.1128
identifiers:
- R1088-Q1..Q6 (Roman PID 1088 AGN & Quasars)
- AAS85173
summary_rows:
- label: RNAAS / Registry
  value: AAS85173
  dim: '2026-12-14'
- label: survey programs
  value: NASA Roman PID 1088 (G150 3×3 + P127 2×...
- label: confirmed sample
  value: 6 broad-line AGN/quasars (R1088-Q1..Q6)...
- label: virial smbh masses
  value: log(M_BH/M☉) = 7.63–9.33 (4.3×10⁷–2.1×1...
- label: eddington ratios
  value: λ_Edd = 0.041–0.130 (log L_bol = 44.43–...
- label: calibration precision
  value: Gaia DR3 trace rms = 0.48–0.94 px; SMP ...
reproduce:
  files:
  - path: findings/code/roman-1088-quasars/summary.json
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
  date: '2026-12-14'
  sources:
  - SIMBAD, NED, Milliquas v8 & SDSS DR16Q
  - Quaia (Storey-Fisher et al. 2024)
  result: 0 prior spectroscopic redshifts across all 6 confirmed AGN/quasars (R1088-Q1..Q6)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-14, AAS85173 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 6
---

## Plain-language summary
First Multi-Line Roman G150+P127 Spectroscopic Confirmation & Virial SMBH Masses of Six Uncataloged AGN/Quasars in PFAC Deep Field.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-14`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-14, AAS85173 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
Using public NASA Roman Space Telescope Wide Field Instrument (WFI) commissioning programs PID 1088 (3×3 G150 grism mosaic and 2×2 P127 prism mosaic) and PID 1084 (5-band 0.055″/px drizzled F087–F184 imaging) in the PFAC Deep Field (α ≈ 264.8°, δ ≈ +73.1°, b = +31.3°), I register Level-2 slitless traces directly against 11–27 isolated Gaia DR3 stars per tile (rms = 0.48–0.94 px) and measure a 7.3% focal-plane G150 dispersion gradient (10.153–10.938 Å/px across WFI01, WFI04, WFI05, WFI06, WFI08) from on-orbit PID 1014 SMP SMC 20 tilted-trace calibrations. Cross-aligning independent mosaic tiles in both 1D and 2D confirms six broad-line AGN and quasars (R1088-Q1 through R1088-Q6; z = 0.332–1.539) with zero prior spectroscopic redshifts in SIMBAD, NED, Milliquas v8, or SDSS DR16Q (plus independent Gaia-edge-calibrated P127 Hα confirmation for z < 0.7). Combining 2D PSF+Sérsic host decomposition (Landt et al. 2013; Kim et al. 2010) and broad Hα virial estimators (Greene & Ho 2005; Reines et al. 2013) reveals supermassive black holes spanning 4.3×10⁷ to 2.1×10⁹ M☉ along the canonical λ_Edd = 0.041–0.130 SDSS DR7 Type 1 locus.

| Metric | Value |
| --- | --- |
| `survey_programs` | NASA Roman PID 1088 (G150 3×3 + P127 2×2) + PID 1084 (5-band 0.055″/px L3) |
| `confirmed_sample` | 6 broad-line AGN/quasars (R1088-Q1.Q6), z = 0.332–1.539, multi-tile confirmed |
| `virial_smbh_masses` | log(M_BH/M☉) = 7.63–9.33 (4.3×10⁷–2.1×10⁹ M☉; 1.7 dex span) |
| `eddington_ratios` | λ_Edd = 0.041–0.130 (log L_bol = 44.43–46.35; matches SDSS DR7 locus) |
| `calibration_precision` | Gaia DR3 trace rms = 0.48–0.94 px; SMP SMC 20 5-chip G150 gradient 7.3% (10.153–10.938 Å/px) |
| `radio_loud_quasar` | R1088-Q4: 90.4 mJy NVSS / 34.5 mJy VLASS (α = −1.26, R = 940, log P_1.4 = 26.27) |
| `host_decomposition` | PSF-convolved 2D PSF+Sérsic F129/F184: Q1 f_AGN=0.79 (comp 2.18″), Q2 f_AGN=0.23 (comp 3.65″, 2.8 mJy RI) |
| `independent_p127` | Gaia-edge-calibrated P127 Hα confirms Q1–Q4 (2.5–8.6 px residuals, zero circular shifts) |

## Prior-Art Audit & Caveats
- **SIMBAD, NED, Milliquas v8 & SDSS DR16Q:** 0 prior spectroscopic redshifts across all 6 confirmed AGN/quasars (R1088-Q1.Q6)
- **Quaia (Storey-Fisher et al. 2024):** Non-spectroscopic spectrophotometric z_Quaia for Q3 (0.62±0.11), Q4 (0.64±0.07), Q6 (1.56±0.09); Q1, Q2, Q5 uncataloged

**Caveats:** Single-epoch virial SMBH masses carry ~0.3–0.4 dex systematic uncertainty beyond formal statistical errors. For host-resolved Seyfert 1 galaxies Q1 and Q2, PSF-convolved 2D PSF+Sérsic F129/F184 decomposition corrects the rest 1 μm continuum for bulge starlight (f_AGN = 0.79 and 0.23; host-free Kim et al. 2010 Paβ gives log M_BH = 7.92 for Q1, and two-component broad+narrow He I gives log M_BH = 8.01 for Q2). Three targets (Q3, Q4, Q6) have prior non-spectroscopic Quaia spectrophotometric redshift estimates (0.62±0.11, 0.64±0.07, 1.56±0.09) that agree closely with our multi-line Roman spectroscopic redshifts. Minor Milky Way extinction at b = +31.3° is neglected (few-percent effect on rest-4400 Å radio loudness).
