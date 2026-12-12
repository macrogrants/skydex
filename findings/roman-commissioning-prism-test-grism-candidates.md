---
id: roman-commissioning-prism-test-grism-candidates
name: Prism test of the 18 PFAC grism emission-line candidates, plus 7 new prism candidates
batch_count: 14
short_description: 'Prism test: 7 of 18 grism candidates confirmed, 1 refuted, 8 contaminated, 2 indeterminate; 7 new prism knots'
claim: 'Follow-up to PR 726 (roman-commissioning-grism-emission-line-candidates). Prism spectra (programs 1084+1088, detectors validated in this work) were extracted for the 18 grism candidates under frozen rules: by the frozen criteria 7 are CONFIRMED (4 with prism/grism flux ratios 0.6-1.5; 3 with discrepant ratios 4-9x), 1 REFUTED (pfac_026233: expected prism S/N 46, measured 0.5), 8 CONTAMINATED (cmag or continuum-ratio cut; 4 of these still show a strong on-trace line) and 2 INDETERMINATE (pfac_007237 marginal 4.9-sigma peak at 1/27 of the grism flux; pfac_000014 at 1900 nm beyond the prism range). A frozen prism search of 8,314 objects yields 1,358 statistic passers dominated by continuum features (controls: 15/36 pass), but wavelength-localisation vetting in 2-D cuts leaves 8 clean knots (controls 0/15): 7 new candidates plus 1 known X-ray source flagged, not claimed.'
claim_type: confirmation
status: candidate
kind: emission-line-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-commissioning-prism-test-grism-candidates/cut_pfac_004661.webp
    label: 'pfac_004661 median 2-D prism cut (11 exposures): emission knot at the 1210 nm rows on the trace'
  - src: findings/assets/roman-commissioning-prism-test-grism-candidates/cut_pfac_032485.webp
    label: 'pfac_032485 (new prism candidate) median 2-D prism cut (6 exposures): compact knot at 1698 nm on the trace'
  cutout_label: 'Rectified prism cutouts (rows = wavelength, columns = cross-dispersion offset; trace at column 20)'
  fov_arcsec: 4.5
  scale_label: 'Rows span about 180 nm; columns span 41 px (4.5 arcsec)'
  figure: findings/assets/roman-commissioning-prism-test-grism-candidates/spectra_confirmed.webp
  figure_caption: 'Continuum-subtracted prism line-sum spectra for the four clean-ratio confirmed candidates; red line = grism wavelength; grey band = blank-offset sigma. Prism resolution is 20-35 nm FWHM.'
coords:
  ra_deg: 264.0876189112
  dec_deg: 73.1209788866
  epoch_mjd: 61330.50
identifiers:
- Roman J173621.0+730700.3
- Roman J173642.5+730200.7
- Roman J173734.5+732400.2
- Roman J173735.1+732300.8
- Roman J173637.9+725900.9
- Roman J173616.0+730200.3
- Roman J173701.0+732100.5
- Roman J173726.5+732400.2
- Roman J173721.0+732300.8
- Roman J173625.2+732000.1
- Roman J173633.2+731200.7
- Roman J173654.9+730400.5
- Roman J173643.6+731800.8
- Roman J173721.3+731900.5
- Roman J173620.9+731900.3
- Roman J173728.5+732400.2
- Roman J173707.3+731900.10
- Roman J173540.4+730400.3
- Roman J173805.7+732200.5
- Roman J173740.3+732200.1
- Roman J173536.9+730900.8
- Roman J173903.10+732500.1
- Roman J173603.9+731900.1
- Roman J173737.2+732700.1
- Roman J173418.8+731800.8
summary_rows:
- label: prism-tested
  value: 18 of 18 candidates
  dim: '2-17 usable prism frames each (programs 1084+1088, detectors 1,2,4,7,8,10 of 1084 and 1,2,4,7,10 of 1088); latent test at prism epochs: 258 predecessor pairs, 0 hits'
- label: verdicts (frozen criteria)
  value: '7 confirmed, 1 refuted, 8 contaminated, 2 indeterminate'
  dim: 'confirmed includes 3 discrepant prism/grism flux ratios (4.3-9.4x); contaminated includes 4 objects with a strong on-trace prism line failing the cmag or continuum-ratio cut'
- label: injection recovery (prism)
  value: '76% at 1.6e-16 erg/s/cm2 (S/N>=5)'
  dim: 'pixel injections 2,4,8,16e-17: recovery 1.8%, 1.7%, 34%, 76%; recovered/injected median 0.96-0.98; blank sigma at candidate wavelengths 0.9-12e-17'
- label: prism search
  value: '8,314 searched; 7 new candidates'
  dim: '1,358 pass frozen statistic cuts (controls 15/36 pass - statistic is continuum-dominated in prism); localisation vetting in 2-D cuts: 9 pass, controls 0/15; 1 trace-end artefact and 1 known X-ray source removed/flagged'
- label: wavelength accuracy (prism)
  value: 'tolerances 17-56 nm by detector/wavelength'
  dim: 'leave-one-out MAD of t_ref 2.2-4.6 px on usable detectors; tolerance = D(lambda) x sqrt(MAD_t^2 + (2 sigma_px)^2), D = 2.5-10.7 nm/px'
viewer_data:
  export_pill: Prism confirmation of PFAC grism candidates + new prism candidates
  plot:
    mode: scatter
    x_label: 'Wavelength (micron)'
    y_label: 'Prism line flux (1e-17 erg/s/cm2)'
    legend_pos: top-left
    series: [{"label":"pfac_004661 prism flux at grism wavelength","style":"line","points":[[1.213,236.9]]},{"label":"pfac_026233 prism upper limit","style":"line","points":[[1.381,1.2]]}]
reproduce:
  command: sh findings/code/roman-commissioning-prism-test-grism-candidates/run_all.sh
  files:
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/run_all.sh
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/confirmation18.csv
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/new_prism_knots8.csv
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/hiermodel_summary.csv
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/injection_recovery.csv
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/minor_tables.txt
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/RULES.md
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/final_passers_table_wave1.csv
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/01_objects.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/02_confirm.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/02_coverage.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/03_search.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/04_pixel.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/05_injections.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/06_catalogue.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/07_latent_input.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/08_figs.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/08b_vet_search.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/10_latent.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/19_draft.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/30_stage.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/40_coverage.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/44_geom.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/46b_hiermodel.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/47b_extract.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/49_stack_prism.py
  - path: findings/code/roman-commissioning-prism-test-grism-candidates/speclib.py
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 CAR-917 PFAC Deep Field (PI Thomas Barclay) and 1088 CAR-919 Dithered Grism Opportunity CAR (PI James Rhoads), processed and served by the Roman Science Operations Center at STScI (MAST)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084 and 1088
  release: First public Roman commissioning release; bucket listing of 2026-12-12
  usage_rules: Public, non-proprietary data. Spectra and cutouts derived from the public Level-2 prism frames.
known_check:
  date: '2026-12-12'
  sources:
  - 'SIMBAD (Harvard TAP), 2026-12-12: 10 arcsec cones; control query NGC 6543 returned the Cat Eye PN. No match for the 18 grism candidates or for 7 of the 8 new prism knots; prism_021570 matches 1RXS J174235.2+731705 (X-ray source, about 7 arcsec) and is flagged as a known object, not claimed.'
  - 'DESI DR1 PFAC field list via the wave-1 control table (read-only): no match within 10 arcsec for the 18 or the new knots.'
  - 'Skydex position index on the existing snapshot (commit aa97817, 2026-12-12T09:35Z, no rebuild): 0 matches within 10 arcsec for the 18 and for the new knots; that snapshot does not yet contain the PR 726 positions, so this is a check against the snapshot as it stood, recorded plainly.'
  - 'NOT CHECKED: NED and VizieR cones; Euclid NISP grism catalogues. The live Skydex validator may return additional counterparts at publication (as it did for PR 726).'
  result: 'No SIMBAD/DESI/Skydex-snapshot match for the 18 or the 7 new candidates; prism_021570 is a known X-ray source and is excluded from the new list.'
reported_to: not yet
---

## Evidence
- **Parent result.** PR 726 (roman-commissioning-grism-emission-line-candidates) listed 18 PFAC grism emission-line candidates on single-date grism stacks (2026-10-17). This follow-up tests them in the second dispersed mode: prism spectra from programs 1084 and 1088 (different dates and pointings covering the same PFAC field). Rules were frozen in advance (attached RULES.md, dated 2026-12-12) with two dated amendments: (i) geometry scope extended from detectors 1/2/4 to also 3,7,8,10,12 after WCS coverage showed 7 candidates have no prism coverage on dets 1/2/4 (same pass criteria; dets 3 and 12 fail in both programs and 1088 det8 fails - excluded); (ii) the stack continuum window changed from +-40 to +-12 rows after prism controls showed the grism-copied window fails on the ~190-row prism trace (original-window verdicts preserved in the project tables; counts differ only for pfac_007237).
- **Geometry.** Per-exposure trace/wavelength fits on clean stars (wave-1 method, re-run here on all 224 frozen frames) plus a hierarchical model (global surface + per-exposure offset). Usable: 1084 dets 1,2,4,7,8,10 and 1088 dets 1,2,4,7,10. Leave-one-out MADs: trace column a 0.05-4.5 px; wavelength zero point t_ref 2.2-4.6 px. At prism dispersion (2.5 nm/px at 800 nm to 10.7 at 1800 nm) that is a wavelength tolerance of 17-56 nm depending on detector and wavelength (frozen formula in RULES P3). Failing detectors (3 and 12 in both programs, 1088 det8: t_ref MAD 14-46 px or too few stars) contribute nothing.
- **Extraction and statistic.** Wave-1 extraction (trace sum within ceil(2 sigma), sideband-median subtraction, 16 blank offsets, per-row contaminant magnitude cmag) applied to prism frames; line flux = box sum over +-h rows minus a running median (+-12 rows), converted through each detector's star calibration. Injections through the same pipeline (2,4,8,16e-17 erg/s/cm2 at 1100-1850 nm on 36 continuum-star controls): recovered/injected flux median 0.96-0.98 at all fluxes; recovery at S/N>=5: 1.8%, 1.7%, 34%, 76% respectively - the prism 50%-recovery flux is about 1.3e-16 erg/s/cm2. Blank-offset sigma at the candidates' wavelengths: 0.9-12.4e-17 erg/s/cm2 per candidate.
- **Controls caution (measured, not assumed away).** The prism statistic is systematics-dominated for bright continua: all 36 continuum-star controls reach max S/N>=6 somewhere in 800-1800 nm (median 29), 32% of control measurements at the 18 candidate wavelengths exceed 5 sigma, and anti-lines (min S/N<=-6) occur in 7,094 of 8,194 search objects. Blank sigma therefore understates the true continuum-feature noise for bright/extended sources; per-candidate spectra and 2-D cuts are attached so each verdict can be inspected. Injection recovery (sharp lines on real continua) is the cleaner sensitivity measure.
- **Pixel verification.** Median 2-D prism cuts for all 18 candidates: emission knots sit within 1 px cross-dispersion of the predicted trace for 17 (pfac_035670, no detected line, at -8 px). New-candidate knots (below) were verified the same way plus a wavelength-localisation test (centre rows vs sidebands, controls 0/15 pass at the same threshold).
- **Latent-image test.** At the prism epochs (different date/mode from the grism epoch, which passed wave-1 latent completion with 582 pairs, 0 hits): for every candidate and every contributing prism exposure, the two preceding exposures on the same detector were checked at the trace pixel (saturated DQ pixels within 3 px; catalogue sources AB<18 within 6 px where imaging catalogues exist). Candidates: 258 pairs, 0 hits. New knots: 88 pairs, 0 hits. All pass.
- **Catalogue checks.** SIMBAD Harvard TAP (control NGC 6543 returned, 2026-12-12), DESI field list, and the Skydex index snapshot (no rebuild) as detailed in known_check. One new knot (prism_021570) sits on the known X-ray source 1RXS J174235.2+731705 and is flagged, not claimed.

## Measured
Confirmation of the 18 (frozen criteria, +-12-row window primary). Fluxes in 1e-17 erg/s/cm2. Prism/grism ratio uses the peak flux within the frozen tolerance window.

| cid | RA, Dec (deg) | grism nm | grism flux | prism nm | prism flux | prism S/N | verdict |
|---|---|---|---|---|---|---|---|
| pfac_004661 | 264.087619, +73.120979 | 1213 | 236.9 | 1210 | 153.5 | 43.1 | CONFIRMED |
| pfac_018176 | 264.176909, +73.044260 | 1445 | 126.6 | 1417 | 7.4 | 1.8 | CONTAMINATED |
| pfac_007237 | 264.393773, +73.403323 | 1586 | 235.1 | 1558 | 8.6 | 4.9 | INDETERMINATE |
| pfac_026233 | 264.396201, +73.397169 | 1381 | 201.6 | 1419 | 1.2 | 0.5 | REFUTED |
| pfac_010943 | 264.157887, +72.997928 | 1239 | 153.3 | 1219 | 25.8 | 4.4 | CONTAMINATED |
| pfac_030258 | 264.066818, +73.037648 | 1040 | 95.5 | 1018 | 0.9 | 0.3 | CONTAMINATED |
| pfac_019373 | 264.254230, +73.359038 | 1353 | 48.0 | 1361 | 59.6 | 40.8 | CONTAMINATED |
| pfac_001786 | 264.360327, +73.403800 | 1322 | 41.6 | 1286 | 332.8 | 109.2 | CONFIRMED |
| pfac_032769 | 264.337561, +73.396072 | 1673 | 32.8 | 1671 | 36.6 | 19.5 | CONFIRMED |
| pfac_001507 | 264.104895, +73.335513 | 1666 | 20.7 | 1678 | 194.2 | 142.7 | CONFIRMED |
| pfac_012527 | 264.138131, +73.211735 | 1077 | 60.3 | 1059 | 73.3 | 30.2 | CONTAMINATED |
| pfac_035670 | 264.228804, +73.074420 | 1822 | 16.2 | 1799 | -12.7 | -2.1 | CONTAMINATED |
| pfac_026848 | 264.181841, +73.312845 | 1268 | 22.7 | 1267 | 21.1 | 19.6 | CONTAMINATED |
| pfac_005605 | 264.338555, +73.324550 | 1250 | 17.2 | 1228 | 10.6 | 7.6 | CONFIRMED |
| pfac_037719 | 264.087050, +73.320836 | 1424 | 12.6 | 1427 | 18.3 | 9.6 | CONFIRMED |
| pfac_000014 | 264.368870, +73.403214 | 1900 | 33.0 | — | nan | nan | INDETERMINATE |
| pfac_001139 | 264.280601, +73.332651 | 1222 | 12.5 | 1240 | 53.6 | 35.8 | CONFIRMED |
| pfac_021166 | 263.918150, +73.071122 | 1615 | 118.7 | 1588 | 83.6 | 15.8 | CONTAMINATED |

- **CONFIRMED (7).** pfac_004661 (ratio 0.65), pfac_032769 (1.11), pfac_005605 (0.61) and pfac_037719 (1.45) have consistent fluxes. pfac_001786 (8.0x), pfac_001507 (9.4x) and pfac_001139 (4.3x) are confirmed in position/S/N but with discrepant prism fluxes well above the grism values; their prism peaks sit 12-36 nm from the grism wavelength and the spectra show broad humps, so the prism feature may blend the line with a continuum feature. They are counted confirmed by the frozen rule and flagged discrepant here.
- **REFUTED (1).** pfac_026233: grism flux 202e-17 would be a 46-sigma prism detection (sigma 4.3e-17); prism peak within tolerance is 0.5 sigma (1.2e-17). Under the original +-40-row window pfac_007237 also refutes; under the primary window it is indeterminate (below).
- **INDETERMINATE (2).** pfac_007237: expected prism S/N 133; best peak in window 4.9 sigma at 1558 nm with flux 8.6e-17 (1/27 of grism) - no line at the grism flux is present, but the frozen refuted rule (peak <3 sigma) is not met. pfac_000014: grism line at 1900 nm lies beyond the prism extraction range (<=1830 nm); no prism measurement exists.
- **CONTAMINATED (8).** Frozen cmag/continuum-ratio failures at the expected wavelength. For transparency: pfac_019373 (40.8 sigma, ratio 1.24, continuum ratio 1.77 - just over the 1.7 cut), pfac_012527 (30.2 sigma, cmag 20.7, continuum ratio 8.9), pfac_026848 (19.6 sigma, ratio 0.93, continuum ratio 2.25) and pfac_021166 (15.8 sigma, ratio 0.70, continuum ratio 7.1) do show strong on-trace prism lines; the label records the frozen cut failure (bright/extended continuum in the prism aperture), not an absence of a line. pfac_018176 (1.8 sigma), pfac_010943 (4.4 sigma at 0.17x grism flux), pfac_030258 (0.3 sigma) and pfac_035670 (-2.1 sigma) show no significant prism line at the expected wavelength.

New prism candidates (frozen search + localisation vetting; flux in 1e-17 erg/s/cm2):

| cid | RA, Dec (deg) | F158 | lam (nm) | line flux | S/N | localisation | frames |
|---|---|---|---|---|---|---|---|
| prism_022898 | 264.766570, +73.417628 | 19.88 | 1433 | 406.4 | 99.0 | 0.58 | 6 |
| prism_043865 | 264.016219, +73.318659 | 21.18 | 1389 | 126.9 | 80.0 | 0.58 | 4 |
| pfac_032485 | 264.418119, +73.367753 | 22.20 | 1698 | 94.2 | 66.2 | 0.69 | 6 |
| prism_065465 | 264.404935, +73.451886 | 21.96 | 1275 | 141.3 | 55.8 | 0.61 | 6 |
| pfac_033626 | 263.903808, +73.163673 | 22.25 | 1769 | 55.2 | 46.8 | 0.53 | 6 |
| prism_079687 | 263.578269, +73.314110 | 22.28 | 1388 | 59.1 | 23.6 | 0.55 | 4 |
| pfac_030798 | 264.523677, +73.374606 | 22.11 | 1685 | 41.1 | 21.0 | 0.51 | 6 |

The eighth localisation survivor, prism_052727, is rejected on its 2-D cut: a bright neighbouring trace ends at the peak rows (extracted continuum at the peak is about 60x the catalogue flux), not an emission knot of the target. prism_021570 (890 nm knot, localisation 0.53) coincides with the known X-ray source 1RXS J174235.2+731705 and is listed in the project tables, not claimed as new.

## Inferred
- At least the four clean-ratio confirmations (pfac_004661, pfac_032769, pfac_005605, pfac_037719) establish that those grism lines are real persistent spectral features seen in two modes at two epochs; their wavelengths agree within prism tolerances (offsets -3,-2,-22,+3 nm). The three discrepant-ratio confirmations establish a feature at the expected position but not a clean flux measurement.
- pfac_026233 (and effectively pfac_007237 at its grism flux) do not persist in prism: either the grism feature was a single-epoch artefact/contaminant that passed wave-1 vetting, or it is strongly variable. The prism data cannot distinguish those; no new claim is made for either object beyond the refuted/indeterminate measurements above.
- The 7 new prism knots are compact on-trace emission-like features with no catalogue counterpart in the checks above. Their wavelengths (890-1770 nm) lap the 1640-1710 nm continuum-feature cluster only partly (two of seven at 1685/1769 nm), which is why the control localisation test (0/15) matters. Single-mode, single-program (1084) detections: latent tests pass, but a second mode/epoch confirmation (grism at the same wavelength) is not available for most of them (three were in the wave-1 grism sample below its cuts).
- Search sensitivity: with the frozen statistic alone the prism search is not clean (17% pass rate vs 42% in bright-star controls); credible candidates emerge only after localisation vetting. The injection-calibrated line sensitivity (50% at about 1.3e-16 erg/s/cm2, S/N>=5) applies to sharp lines on continua like the controls, not to the continuum-feature false positives that dominate the raw statistic.

## Confidence
Measured: prism spectra, fluxes, S/N, verdicts under the frozen rules, injection recovery, control rates, latent pairs, catalogue answers - all attached or summarised above. Inferred: that clean-ratio confirmations are the same physical lines as in grism (wavelength agreement within the stated tolerances); that localisation survivors are emission knots rather than continuum features (supported by 0/15 controls and on-trace compact cuts, not proven for the weakest). The contaminated label for four objects with strong prism lines is a frozen-cut outcome, reported with their measurements so the coordinator/readers can apply judgement. Redshifts and line identifications are not claimed for any prism object (prism resolution 20-35 nm FWHM; single-feature identifications only).

## Left out
- Prism detectors 3 and 12 (both programs) and 1088 det8: geometry fails the frozen criteria, excluded. All other prism detectors were out of the frozen scope (dets 1,2,4 plus the coverage-driven extension 3,7,8,10,12).
- Objects fainter than F158 22.5 or brighter than 18.0; search objects with <3 usable prism frames (19,654 of 39,154 mag-range sources); the 608 search passers with max S/N<30 and F158>20 that fail localisation - retained in project tables, not claimed.
- pfac_000014 (1900 nm, beyond prism range) cannot be tested in prism at all.
- NED/VizieR/Euclid checks not done (see known_check).

## Open questions
- Do the four contaminated-but-lined objects (pfac_019373, pfac_012527, pfac_026848, pfac_021166) confirm under a continuum-ratio cut recalibrated for extended prism apertures? Their on-trace knot S/N (16-41) suggests yes, but that recalibration would be post-hoc here.
- Are the discrepant-ratio confirmations blends (line + continuum feature) or prism flux-scale issues on specific detectors?
- A grism re-observation or higher-resolution spectrum would settle fluxes, widths and identifications for the confirmed and new objects.

## Reproduce
Code and tables are attached; run_all.sh lists the commands in order. Inputs: Roman Level-2 prism frames of programs 1084/1088 (STScI public bucket); PFAC master catalogue (project copy from muse_grism); wave-1 grism table (attached).

## Corrections
None. This entry is a follow-up to roman-commissioning-grism-emission-line-candidates (PR 726); it does not amend that entry's measurements.
