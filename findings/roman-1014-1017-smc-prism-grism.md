---
id: roman-1014-1017-smc-prism-grism
name: 'Joint NASA Roman WFI P127 Prism and G150 Grism Slitless Spectroscopy Behind the Small Magellanic Cloud: Empirical 2D Calibration on'
short_description: First joint on-orbit Roman WFI P127 prism (0.75–1.80 μm, PID 1017) + G150 grism (1.00–1.93 μm, PID 1014)...
claim: First Joint On-Orbit Roman P127+G150 2D Calibration & Eight Uncataloged Background ELGs Behind the SMC
claim_type: new discovery
kind: emission-line-galaxies-joint-p127
uat:
- Emission line galaxies
- Active galactic nuclei
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1014-1017-smc-prism-grism/figure1.webp
  figure_caption: Multi-panel verification figure for R1017-ELG1..8 & SMP SMC 20 (Roman PID 1014+1017) (AAS85099).
  survey: auto
coords:
  ra_deg: 14.01686
  dec_deg: -70.35849
identifiers:
- R1017-ELG1..8 & SMP SMC 20 (Roman PID 1014+1017)
- AAS85099
summary_rows:
- label: RNAAS / Registry
  value: AAS85099
  dim: '2026-12-14'
- label: survey programs
  value: PID 1014 (CAR-146, G150 Grism) + PID 10...
- label: footprint screened
  value: WFI01–WFI09 (0.141 deg²; 1,977 clean ex...
- label: calibrator 2d rms
  value: 'SMP SMC 20 (5-pt WFI01): G150 0.19 px (...'
- label: p127 cauchy rms
  value: 37.7 Å across 10 WFI01/04/05 lines (0.8...
- label: tier1 multi line
  value: '4 ELGs: ELG1 (z=0.9825, Δλ=1.5 Å), ELG2...'
reproduce:
  files:
  - path: findings/code/roman-1014-1017-smc-prism-grism/summary.json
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
  - SIMBAD (10″ cone, simbad.cfa.harvard.edu)
  - NED (9″ cone, ned.ipac.caltech.edu)
  result: 0 prior spectroscopic redshifts across all 8 ELGs (LHA 115-N 54 / SMP SMC 20 calibrator at z=0.000330 confirmed)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-13, AAS85099 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 8
---

## Plain-language summary
First Joint On-Orbit Roman P127+G150 2D Calibration & Eight Uncataloged Background ELGs Behind the SMC.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-14`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-13, AAS85099 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A joint on-orbit calibration and blind slitless spectroscopic search combining NASA Roman Space Telescope Wide Field Instrument (WFI) commissioning G150 grism (1.00–1.93 μm, Program 1014 / CAR-146) and P127 prism (0.75–1.80 μm, Program 1017 / CAR-149) observations behind the northern Small Magellanic Cloud (SMC). Tracking the compact carbon-rich SMC planetary nebula LHA 115-N 54 (SMP SMC 20, z = 0.000330) across five WFI01 positions delivers its first joint 0.85–1.93 μm on-orbit spectrum and empirical 2D field-dependent dispersion planes with RMS = 0.19 px (G150; −60.93 px Y-shift across 4,088 px, 10.876 Å/px) and 0.05 px (P127; +29.00 px opposite-sign shift). Fitting a quadratic Cauchy law in 1/λ to SMP SMC 20's four P127 anchor lines achieves RMS = 37.7 Å (0.31% fractional RMS, 0.58 P127 px) across 10 independent galaxy lines on WFI01/04/05 (0.817–1.306 μm). Screening 1,977 clean extended galaxies (17.5 < F158 < 22.8) across WFI01–WFI09 (0.141 deg² geometric) with P127-first (zero 0th-order ghost) selection and coherent multi-pointing G150+P127 stacking (4–8 exposures per disperser) discovers eight uncataloged background emission-line galaxies (0/1,000 sky-row bootstrap null false positives; median G150 repeatability 20.7 Å; 0 prior SIMBAD/NED redshifts): four Tier-1 multi-line galaxies at z = 0.2452–0.9825—led by the 0.6″ merging pair R1017-ELG1 (z = 0.9825 ± 0.0003, G150 Hα 25.6σ with Δλ = 1.5 Å plus P127 blue-extension Hβ 6.9σ and [O III] 5008 5.8σ directly closing G150's z = 0.52–1.00 single-line gap), R1017-ELG2 (z = 0.3265, P127 Hα + G150/P127 [S III] 9533), R1017-ELG7 (z = 0.2452, P127 Hα + G150 [S III]), and R1017-ELG8 (z = 0.6104, Hα + G150 [S III] 9533)—plus four Tier-2 dual-disperser emitters (R1017-ELG3.6).

| Metric | Value |
| --- | --- |
| `survey_programs` | PID 1014 (CAR-146, G150 Grism) + PID 1017 (CAR-149, P127 Prism) |
| `footprint_screened` | WFI01–WFI09 (0.141 deg²; 1,977 clean extended galaxies) |
| `calibrator_2d_rms` | SMP SMC 20 (5-pt WFI01): G150 0.19 px (−60.9 px/det); P127 0.05 px (+29.0 px/det) |
| `p127_cauchy_rms` | 37.7 Å across 10 WFI01/04/05 lines (0.817–1.306 μm) |
| `tier1_multi_line` | 4 ELGs: ELG1 (z=0.9825, Δλ=1.5 Å), ELG2 (z=0.3265), ELG7 (z=0.2452), ELG8 (z=0.6104) |
| `tier2_dual_disp` | 4 ELGs: ELG3 (1.4688 μm), ELG4 (1.2712 μm), ELG5 (1.3058 μm), ELG6 (1.2765 μm) |
| `g150_repeatability` | Median Δλ = 20.7 Å across 2–3 shifted pointings |
| `null_test` | 0 / 1,000 simultaneous sky-row bootstrap false positives (p < 0.001) on 8/8 ELGs |

## Prior-Art Audit & Caveats
- **SIMBAD (10″ cone, simbad.cfa.harvard.edu):** 0 prior spectroscopic redshifts across all 8 ELGs (LHA 115-N 54 / SMP SMC 20 calibrator at z=0.000330 confirmed)
- **NED (9″ cone, ned.ipac.caltech.edu):** 0 prior spectroscopic redshifts across all 8 ELGs

**Caveats:** At G150 (R~460–860) and P127 (R~80–180) resolution, Hα blends with [N II] 6548, 6583; quoted Hα fluxes, luminosities (Planck 2018 cosmology), and dust-uncorrected SFRs (Kennicutt 1998 scaled to Chabrier 2003 IMF) represent Hα+[N II] totals and inherit ~15–30% band-edge throughput, extended-source aperture, and foreground SMC/Galactic reddening systematics. Tier-2 galaxies (R1017-ELG3.6) exhibit a single confirmed emission line detected across both dispersers and 2–3 pointings; both Hα (z = 0.937–1.238) and alternative [O III] 5008 (z = 1.538–1.933) solutions are reported explicitly. On WFI03 at y = 3558, transferring WFI01's P127 Y-field slope introduces a 7.1 px (708 Å) zero-point offset for R1017-ELG3 across y = 2473–3559 relative to G150 1.4688 μm.
