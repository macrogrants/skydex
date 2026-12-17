---
id: roman-1018-lmc-dsct
name: Fifty-Three Uncataloged Extragalactic δ Scuti Pulsators and the Dual-Sequence 1.46 μm Period–Luminosity Relation in the Large
short_description: 6-detector (475,236-star, 12.30 d) Roman F146 LMC Bar sweep at 49.59 kpc uncovering 53 uncataloged δ Scuti...
claim: First Discovery (53 Extragalactic Pulsators) & Empirical Roman F146 Dual-Sequence P–L Calibration
claim_type: new discovery
kind: extragalactic-scuti-pulsators-dual
uat:
- Delta Scuti variable stars
- Large Magellanic Cloud
- Pulsating variable stars
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1018-lmc-dsct/figure1.webp
  figure_caption: Multi-panel verification figure for R1018-DSCT01..53 (LMC Bar 1.46 μm P–L) (AAS85072).
  survey: auto
  cutout: findings/assets/roman-1018-lmc-dsct/cutout.webp
  cutout_label: R1018-DSCT01..53 (LMC Bar 1.46 μm P–L) cutout (N up, E left)
coords:
  ra_deg: 80.460993
  dec_deg: -69.487219
identifiers:
- R1018-DSCT01..53 (LMC Bar 1.46 μm P–L)
- AAS85072
summary_rows:
- label: RNAAS / Registry
  value: AAS85072
  dim: '2026-12-13'
- label: detectors scanned
  value: '6'
- label: stars screened
  value: '475236'
- label: new pulsators
  value: '53'
- label: ogle iv recovered
  value: '42'
- label: two epoch accuracy
  value: 0.0083% (36 OGLE-IV benchmarks)
reproduce:
  files:
  - path: findings/code/roman-1018-lmc-dsct/summary.json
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
  - OGLE-IV OCVS LMC (6 catalogs)
  - AAVSO VSX / Gaia DR3 Var / MACHO / SIMBAD
  - Raw Roman L2 Sub-Pixel Audit
  result: 0 / 53 new hits (42 known OGLE-IV DSCT blindly recovered & separated cleanly)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85072 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 53
---

## Plain-language summary
First Discovery (53 Extragalactic Pulsators) & Empirical Roman F146 Dual-Sequence P–L Calibration.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-13`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85072 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
An exposure-level 1.46 μm (F146, 0.93–2.00 μm) time-series search of 475,236 unflagged stars across six core Wide Field Instrument detectors targeting the crowded Large Magellanic Cloud (LMC) Bar (d = 49.59 ± 0.54 kpc) in NASA Roman Space Telescope commissioning program PID 1018 (CAR-166; 864 × 66.41 s exposures spanning 6.88 hr in Epoch 1 and 21.21 hr in Epoch 2 across a 12.30-day baseline; 0.0147–0.0180 mag faint-control RMS) discovered 53 previously uncataloged extragalactic δ Scuti pulsators (R1018-DSCT01 through R1018-DSCT53; P = 0.9242–2.4658 hr, F146 = 20.850–22.375 AB, median 0.54 mag fainter than ground-based OGLE-IV) alongside 42 blindly recovered OGLE-IV LMC δ Scuti benchmarks (median two-epoch period accuracy 0.0083%; breaking a 2.003 d⁻¹ diurnal alias on OGLE-LMC-DSCT-08847). All 53/53 new pulsators pass sub-pixel-registered raw Level-2 Max − Min difference-imaging verification (S/N = 8.9–48.3, median 23.1; centroid lock 3.3–55.9 mas, median 15.5 mas = 0.14 px) and show 0/53 variable matches across all six OGLE-IV OCVS LMC catalogs, AAVSO VSX, Gaia DR3 Variables, MACHO, and SIMBAD. Excluding one faint/reddened outlier (R1018-DSCT48), the 94-star sample resolves parallel Fundamental (N = 66, F146 = −3.87±0.15 log₁₀(P/0.070 d) + 21.568±0.014, σ = 0.112 mag, M_F146(0.070 d) = +3.021±0.036 AB) and First-Overtone (N = 28, ΔF146 = −0.463 mag, implied P₁O/P_F = 0.759, σ = 0.113 mag) sequences independently corroborated by non-parametric waveform symmetry (t_rise/P: 0.372 vs 0.295, Mann–Whitney p = 2.3×10⁻⁸), plus five alias-free extragalactic double-mode F/1O Petersen beat pulsators (3 brand-new: R1018-DSCT16, DSCT30, DSCT39 + 2 OGLE-IV stars upgraded from singlemode: OGLE-LMC-DSCT-08808 and 08872; P₁O/P_F = 0.7731–0.7801, ΔBIC = 105–307).

| Metric | Value |
| --- | --- |
| `detectors_scanned` | 6 |
| `stars_screened` | 475236 |
| `new_pulsators` | 53 |
| `ogle_iv_recovered` | 42 |
| `two_epoch_accuracy` | 0.0083% (36 OGLE-IV benchmarks) |
| `f_ridge_pl` | a = −3.87 ± 0.15, M_F146(0.07d) = +3.021 AB (N=66, σ=0.112m) |
| `o1_ridge_pl` | a = −3.49 ± 0.23, ΔF146 = −0.463 mag (N=28, P₁O/P_F=0.759) |
| `morphology_separation` | Mann–Whitney p = 2.3 × 10⁻⁸ (t_rise/P: 0.295 vs 0.372) |

## Prior-Art Audit & Caveats
- **OGLE-IV OCVS LMC (6 catalogs):** 0 / 53 new hits (42 known OGLE-IV DSCT blindly recovered & separated cleanly)
- **AAVSO VSX / Gaia DR3 Var / MACHO / SIMBAD:** 0 / 53 variable matches (1 static X-ray catalog source 2.2″ from DSCT02)
- **Raw Roman L2 Sub-Pixel Audit:** 53 / 53 confirmed (Max−Min S/N = 8.9–48.3, med 23.1; Δr = 3.3–55.9 mas, med 15.5 mas)

**Caveats:** Thirty-eight of the 53 new pulsators are phase-locked across both epochs (12.30 d); four of 36 two-epoch OGLE-IV benchmarks hop by one 0.081 d⁻¹ comb tooth (0.56%–0.71%, shifting log₁₀ P by ~0.003 dex), while 15 new stars fell outside the same-detector Epoch 1 footprint (10 in inter-chip gaps, 5 onto adjacent detectors) and have Ep2-only periods (empirical 6-star OGLE-IV Ep2-only median accuracy 0.156%, ≤ 0.004 mag on the P–L plane). Mode partitioning at ΔF146 < −0.24 mag introduces mild tail truncation (varying the cut over −0.20 to −0.28 mag shifts intercepts by ≤ 0.015 mag). Absolute M_F146 calibration adopts bandpass-integrated A_F146 = 0.07 ± 0.02 mag (T_eff ≈ 7300 K across 0.93–2.00 μm) from LMC Bar E(V−I) = 0.12 ± 0.04 mag; localized differential reddening contributes to the ~0.11 mag P–L scatter and likely explains the single faint outlier R1018-DSCT48 (+0.56 mag below F, 2P subharmonic 0.004 mag).
