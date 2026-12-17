---
id: roman-1061-grism
name: 'Dual-Roll Slitless Grism Spectroscopy in NASA Roman Commissioning Program 1061: Eight Uncataloged Multi-Line Galaxies at'
short_description: First on-orbit empirical NASA Roman WFI G150 slitless grism calibration (−1.63% X, −1.84% Y plate-scale offset,...
claim: First On-Orbit Roman G150 Discovery (8 New ELGs, 1 Red Type 1 AGN & 19-Yr Quasar Revision)
claim_type: new discovery
kind: slitless-grism-elgs-broad-line-type
uat:
- Emission line galaxies
- Active galactic nuclei
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1061-grism/figure1.webp
  figure_caption: Multi-panel verification figure for R1061-ELG01..08, R1061-AGN1 & MMK J0331 (PID 1061 G150) (AAS85085).
  survey: auto
  cutout: findings/assets/roman-1061-grism/cutout.webp
  cutout_label: R1061-ELG01..08, R1061-AGN1 & MMK J0331 (PID 1061 G150) cutout (N up, E left)
coords:
  ra_deg: 52.755313
  dec_deg: -52.592649
identifiers:
- R1061-ELG01..08, R1061-AGN1 & MMK J0331 (PID 1061 G150)
- AAS85085
summary_rows:
- label: RNAAS / Registry
  value: AAS85085
  dim: '2026-12-13'
- label: program exposures
  value: PID 1061 (18 × 190.2 s = 3,424 s; PA 16...
- label: dual roll spectra
  value: '4937'
- label: detectors mined
  value: WFI10 (1,549), WFI01 (2,439), WFI04 (949)
- label: plate scale cal
  value: −1.63% X, −1.84% Y (2D RMS = 0.87 px; d...
- label: flux sensitivity
  value: S_158 = (1.053 ± 0.086)×10⁻¹⁷ erg s⁻¹ c...
reproduce:
  files:
  - path: findings/code/roman-1061-grism/summary.json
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
  date: '2026-12-13'
  sources:
  - SIMBAD / NED / Gaia DR4 / Milliquas
  - OzDES / WINGS / Martini+2007
  - Blind Cross-Detector Benchmarks
  result: 0 / 8 new ELGs & 0 / 1 new AGN (R1061-AGN1 also absent from 4XMM, CSC 2.1, eRASS1)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-13, AAS85085 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 12
---

## Plain-language summary
First On-Orbit Roman G150 Discovery (8 New ELGs, 1 Red Type 1 AGN & 19-Yr Quasar Revision).

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-13`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-13, AAS85085 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A blind dual-roll slitless spectroscopic search of NASA Roman Space Telescope Wide Field Instrument (WFI) commissioning G150 grism observations (Program 1061 / CAR 169.3, Abell 3128 / ACT-CL J0330.9−5228 field; 18 exposures of 190.2 s across PA = 164.31° and 174.35°, 3,424 s total) calibrated an on-orbit −1.63% (X) and −1.84% (Y) grism plate-scale offset relative to direct-imaging wcs_l2 (2D fit RMS = 0.87 px across six S/N ≥ 3.5 BOXGAP9 positions of [MMK2007] J033054.14−523723.4; dλ/dy = 10.846 ± 0.056 Å/px; S_158 = (1.053 ± 0.086)×10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹ (DN s⁻¹)⁻¹, 8.2% MAD) and mined 4,937 cosmic-ray-free dual-roll spectra (≥3 exposures per roll) across WFI10 (1,549), WFI01 (2,439), and WFI04 (949). Blind recovery of two cross-detector benchmarks confirms |Δz|/(1+z) ≤ 0.0026: MMK-J0330 (z_lit = 1.770 → z_Roman = 1.7684; Hβ, [O III] λλ4960,5008, broad Hα at 45.7σ) and strong-lensing arc DES J0330−5228 Arc A (z_lit = 1.4541 → z_Roman = 1.4479; delivering its first rest-frame optical [O III] λ5008 at 7.8σ and Hα+[N II] at 5.1σ). Cross-matching SIMBAD, NED, Gaia DR4, Milliquas, OzDES, WINGS, and Martini et al. (2007) confirms zero prior entries for eight uncataloged multi-line galaxies (R1061-ELG01–08, z = 0.8050–1.5071; including 4-way cross-chip lock ELG01 across WFI10/WFI01 and a physically associated z = 1.505 pair ELG03/ELG04 separated by 72″ = 625 kpc image-plane, Δv = 407 km/s) and one red broad-line Type 1 AGN (R1061-AGN1, z = 0.9178, 42.3σ broad Hα, FWHM_int = 3,543 km/s, log M_BH/M☉ = 7.85). Finally, a 61.7σ broad Hα detection at 1.3033 μm (with 0.0σ flat continuum at z = 2.60–2.65 Hβ/[O III]) revises the 19-year-old redshift of X-ray quasar MMK J033106.57−522926.1 (Gaia DR4 4735800437160161792) from z = 2.60 (Martini et al. 2007; Gaia DR3 z_QSOC = 2.65 ± 0.04) to z = 0.9853 (log M_BH/M☉ = 7.66), resolving the classic Mg II λ2799 ↔ C IV λ1549 optical alias at 5557 Å. Across all 12 verified objects, median |Δλ_R1−R2| = 5.9 Å (0.54 px), and 11/12 achieve 0/1000 false exceedances (p < 0.001) in a 1,000-trial shifted-roll null test.

| Metric | Value |
| --- | --- |
| `program_exposures` | PID 1061 (18 × 190.2 s = 3,424 s; PA 164.31° & 174.35°) |
| `dual_roll_spectra` | 4937 |
| `detectors_mined` | WFI10 (1,549), WFI01 (2,439), WFI04 (949) |
| `plate_scale_cal` | −1.63% X, −1.84% Y (2D RMS = 0.87 px; dλ/dy = 10.846 ± 0.056 Å/px) |
| `flux_sensitivity` | S_158 = (1.053 ± 0.086)×10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹ (DN s⁻¹)⁻¹ (8.2% MAD) |
| `blind_benchmarks` | 2/2 locked (|Δz|/(1+z) = 0.0006 MMK-J0330; 0.0025 DES-ArcA) |
| `new_elgs` | 8 uncataloged multi-line ELGs (z = 0.8050–1.5071; z=1.505 pair 72″) |
| `new_type1_agn` | R1061-AGN1 (z = 0.9178, 42.3σ Hα, FWHM = 3,543 km/s, log M_BH = 7.85) |

## Prior-Art Audit & Caveats
- **SIMBAD / NED / Gaia DR4 / Milliquas:** 0 / 8 new ELGs & 0 / 1 new AGN (R1061-AGN1 also absent from 4XMM, CSC 2.1, eRASS1)
- **OzDES / WINGS / Martini+2007:** 0 / 9 new discoveries; MMK J033106.57−522926.1 revised from z=2.60 (Martini+2007) / 2.65 (Gaia DR3) to z=0.9853
- **Blind Cross-Detector Benchmarks:** MMK-J0330 (z=1.770→1.7684, WFI10) & DES J0330−5228 Arc A (z=1.4541→1.4479, Nord+2016/Diehl+2017, WFI01)

**Caveats:** At Roman G150 resolving power (R ≈ 461 λ_μm, i.e., R ≈ 550–840 across 1.2–1.8 μm), Hα and [N II] λλ6548,6583 are blended; all reported Hα fluxes, luminosities, and dust- and magnification-uncorrected SFRs (SFR_Hα = 5.37×10⁻⁴² L(Hα) M☉/yr, Kennicutt & Evans 2012) therefore represent apparent Hα+[N II] totals under Planck 2020 cosmology. Applying a uniform −1.80% Y plate-scale correction leaves a ~1% dispersion-nonlinearity residual across 1.08–1.82 μm and ~15–20 Å inter-chip zero-point scatter. The 5-pixel scalar sensitivity S_158 neglects ~15–30% band-edge throughput variations and extended-source aperture losses. Single-epoch virial log(M_BH/M☉) values (Greene & Ho 2005) carry ±0.3–0.5 dex dust-extinction and narrow-line-blending systematics.
