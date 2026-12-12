---
id: roman-pfac-grism-prism-line-synthesis
name: Joint grism+prism line synthesis for PFAC emission-line candidates (PR 726 + PR 763)
batch_count: 25
short_description: 'Joint grism+prism verdicts, 32 PFAC line objects: 4 clean confirmations, 1 contradicted, 7 prism-only'
claim: 'Synthesis of PR 726 (18 PFAC grism emission-line candidates) and PR 763 (prism test: 7 confirmed, 1 refuted, 8 contaminated, 2 indeterminate, plus 7 new prism candidates), under joint rules written 2026-12-12 before combining (all parent verdicts disclosed as already seen). For the 18: 4 CONFIRMED-CLEAN (two-mode, two-epoch features with consistent flux), 3 CONFIRMED with prism/grism ratios 4.3-9.4x, 1 CONTRADICTED by prism, 2 INDETERMINATE, 4 CONTAMINATED in prism yet showing a strong on-trace line, and 4 CONTAMINATED with no prism line. The 7 prism-only candidates are assessed against wave-1 grism tables: 3 were stacked in grism but fail the frozen grism cuts (peaks offset 19-93 nm from the prism wavelength, or contaminated continuum), 4 have no cached grism stack at all. The 5 remaining wave-1 passers excluded in PR 726, the known X-ray source prism_021570, and the rejected artefact prism_052727 are closed out with the same joint labels. Only the joint verdicts and the identifications they strengthen are claimed here; PR 726/763 measurements are cited, not re-claimed.'
claim_type: confirmation
status: candidate
kind: emission-line-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-pfac-grism-prism-line-synthesis/cut_pfac_004661.webp
    label: 'pfac_004661 median 2-D prism cut (PR 763, reused): emission knot at the 1210 nm rows on the trace; the joint-clean lead object'
  cutout_label: Rectified prism cutout from PR 763 (rows = wavelength, columns = cross-dispersion offset; trace at column 20), reused read-only
  fov_arcsec: 4.5
  scale_label: Rows span about 180 nm; columns span 41 px (4.5 arcsec)
  figure: findings/assets/roman-pfac-grism-prism-line-synthesis/fig_joint.webp
  figure_caption: 'Joint verdicts for the 18 wave-1 grism candidates: prism/grism flux ratio (left, grey band = frozen clean range 0.25-4) and prism peak S/N (right) versus grism wavelength. pfac_035670 (negative prism ratio) and pfac_000014 (no prism coverage) are not plotted on the left.'
coords:
  ra_deg: 264.0876189112
  dec_deg: 73.1209788866
  epoch_mjd: 61330.5
identifiers:
- Roman J173621.0+730715.5
- Roman J173642.5+730239.3
- Roman J173734.5+732412.0
- Roman J173735.1+732349.8
- Roman J173637.9+725952.5
- Roman J173616.0+730215.5
- Roman J173701.0+732132.5
- Roman J173726.5+732413.7
- Roman J173721.0+732345.9
- Roman J173625.2+732007.8
- Roman J173633.2+731242.2
- Roman J173654.9+730427.9
- Roman J173643.6+731846.2
- Roman J173721.3+731928.4
- Roman J173620.9+731915.0
- Roman J173728.5+732411.6
- Roman J173707.3+731957.5
- Roman J173540.4+730416.0
- Roman J173805.7+732228.6
- Roman J173740.3+732203.9
- Roman J173536.9+730949.2
- Roman J173904.0+732503.5
- Roman J173603.9+731907.2
- Roman J173737.2+732706.8
- Roman J173418.8+731850.8
summary_rows:
- label: objects tabulated
  value: 32 (18 + 5 + 7 + 1 + 1)
  dim: 18 wave-1 new candidates, 5 other wave-1 passers excluded in PR 726, 7 new prism candidates from PR 763, prism_021570 (known X-ray), prism_052727 (artefact reject)
- label: joint verdicts on the 18
  value: 4 clean, 3 discrepant, 1 contradicted, 2 indeterminate, 4 contaminated-lined, 4 contaminated-no-line
  dim: frozen joint rules in attached RULES.md (written 2026-12-12 17:25 UTC before combining; prior exposure disclosed there)
- label: prism-only 7 vs grism
  value: 0 joint confirmations
  dim: 3 with grism stacks failing wave-1 frozen cuts, 4 with no cached grism stack (0-1 coverage rows, none on usable detectors WFI01-03)
- label: latent (persistence)
  value: pass wherever run
  dim: 'grism epoch: 582 pairs 0 hits on the 18; prism epochs: 258 pairs 0 hits on the 18, 88 pairs 0 hits on the 8 knots; NOT-RUN rows flagged in the attached catalog (excluded/rejected objects, no claim)'
viewer_data:
  export_pill: Joint grism+prism verdicts for PFAC emission-line candidates
  plot:
    mode: scatter
    x_label: Grism wavelength (micron)
    y_label: Prism line flux (1e-17 erg/s/cm2)
    legend_pos: top-left
    series:
    - label: pfac_004661 prism flux at 1210 nm
      style: line
      points:
      - - 1.213
        - 153.5
    - label: pfac_019373 prism flux at 1361 nm
      style: line
      points:
      - - 1.353
        - 59.6
    - label: pfac_001786 prism flux at 1286 nm
      style: line
      points:
      - - 1.322
        - 332.8
    - label: pfac_032769 prism flux at 1671 nm
      style: line
      points:
      - - 1.673
        - 36.6
    - label: pfac_001507 prism flux at 1678 nm
      style: line
      points:
      - - 1.666
        - 194.2
    - label: pfac_012527 prism flux at 1059 nm
      style: line
      points:
      - - 1.077
        - 73.3
    - label: pfac_026848 prism flux at 1267 nm
      style: line
      points:
      - - 1.268
        - 21.1
    - label: pfac_005605 prism flux at 1228 nm
      style: line
      points:
      - - 1.25
        - 10.6
    - label: pfac_037719 prism flux at 1427 nm
      style: line
      points:
      - - 1.424
        - 18.3
    - label: pfac_001139 prism flux at 1240 nm
      style: line
      points:
      - - 1.222
        - 53.6
    - label: pfac_021166 prism flux at 1588 nm
      style: line
      points:
      - - 1.615
        - 83.6
reproduce:
  command: sh findings/code/roman-pfac-grism-prism-line-synthesis/run_all.sh
  files:
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/joint_catalog.csv
    label: 'Joint catalog: all 32 objects, parent verdicts/fluxes, joint verdicts, tentative identifications with evidence, latent and catalogue status'
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/RULES.md
    label: Frozen joint rules written 2026-12-12 before combining (prior exposure disclosed)
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/final_passers_table_wave1.csv
    label: Parent wave-1 grism table (PR 726, copied read-only)
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/confirmation18.csv
    label: Parent wave-2 prism confirmation table (PR 763, win12 primary, copied read-only)
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/grism_secondary_sn.csv
    label: Grism companion-line S/N at predicted wavelengths (existing wave-1 stacks, this synthesis)
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/minor_tables.txt
    label: 'Minor tables: joint summary counts, Skydex match summary, catalogue-gap check for prism_052727'
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/01_explore.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/02_explore2.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/03_merge.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/04_catalogue_gap.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/05_secondary.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/06_fig.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/19_draft.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/30_stage.py
    label: Pipeline step
  - path: findings/code/roman-pfac-grism-prism-line-synthesis/run_all.sh
    label: Pipeline step
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1088 CAR-919 (grism) and 1084 CAR-917 PFAC Deep Field (prism/imaging), processed by the Roman Science Operations Center at STScI (MAST)
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1088 and 1084
  release: First public Roman commissioning release; bucket listing of 2026-12-12
  usage_rules: Public, non-proprietary data. This synthesis reuses the parent waves' extracted tables; no new spectra were extracted.
known_check:
  date: '2026-12-12'
  sources:
  - 'Skydex index (code/skydex/match.py, commit c523f901a2761a5a6be10b9abcfbeda3eb9ff22e, 2026-12-12): 10 arcsec cones at all 32 objects give 76 matches in 3 findings - the parents PR 726 and PR 763 at 0.00 arcsec for every object except prism_052727 (no match; it was rejected in PR 763 and never published), plus pfac_036296 at 3.43 arcsec in the T-dwarf table (already noted in PR 726; that object is a wave-1 pixel reject here). Parent matches are expected for a synthesis and are recorded plainly.'
  - 'SIMBAD Harvard TAP: all 18 (wave 2, control NGC 6543 returned) and the 8 prism knots (wave 2) have 10 arcsec cones with no match except prism_021570 = 1RXS J174235.2+731705 (X-ray). The 5 excluded wave-1 passers were cone-checked in wave 1 (one match: pfac_003398, Gaia DR3 AGN). prism_052727 lacked a check in both waves; it was queried for this synthesis on 2026-12-12 (control NGC 6543 returned): no match within 10 arcsec. It remains rejected as an artefact on its cut, not on catalogue grounds.'
  - 'DESI PFAC field list (wave-1 table, local position match): no match within 10 arcsec for any of the 32 (computed for this synthesis for the rows waves 1-2 had not covered).'
  - 'NOT CHECKED: NED and VizieR cones and Euclid NISP grism catalogues (inherited from the parents; the PR 726 live validator NED note for the lead object is a parent record, not a new query here).'
  result: No new catalogue counterpart for any object; the only known-object rows are prism_021570 (X-ray, flagged) and pfac_003398 (Gaia AGN, excluded in wave 1).
reported_to: not yet
---

## Evidence
- **Parents.** PR 726 (roman-commissioning-grism-emission-line-candidates) published 18 PFAC grism emission-line candidates (23 frozen-cut passers minus 2 pixel rejects, 1 SIMBAD-known AGN and 2 control-sample objects) from program 1088 grism stacks of 2026-10-17 (wavelength accuracy ~2-4 nm; identification tolerance +-10 nm). PR 763 (roman-commissioning-prism-test-grism-candidates) then tested the 18 in prism (programs 1084+1088; tolerances 17-56 nm): 7 confirmed, 1 refuted, 8 contaminated, 2 indeterminate, and found 7 new prism-only candidates by a frozen search plus localisation vetting. This entry combines those two vetted tables under joint rules frozen in the attached RULES.md (2026-12-12, before any combining code ran; the file discloses that all parent verdicts had already been seen - this is a synthesis, not a blind search). No new spectra were extracted: every flux below is copied from the parent tables (md5s in the attached minor tables), except grism companion-line S/N values recomputed from the existing wave-1 stack files and grism S/N at the prism wavelengths for the 3 prism-new objects that have wave-1 stacks.
- **Cross-match verification.** The 18 share cid and position across waves (max separation 0.0000 arcsec in the merge). A known-separation sanity pair (pfac_004661-pfac_001139) gives 788.3 arcsec, matching the component separations. The four prism_-prefixed new candidates and prism_021570/prism_052727 carry different catalogue ids in wave 1 (pfac_006764, pfac_016935, pfac_027382, pfac_034233, pfac_006131, pfac_021153 respectively) at 0.00 arcsec by position.
- **Latent-image (persistence) test, inherited.** Grism epoch: wave 1 ran all 18 candidates (582 predecessor pairs, 0 hits). Prism epochs: wave 2 ran all 18 (258 pairs, 0 hits) and the 8 localisation knots (88 pairs, 0 hits). The joint catalog flags NOT-RUN where a parent table has no row (the 5 excluded passers in both modes; prism_052727 in prism; grism mode for all prism-new objects) - no joint claim rests on a NOT-RUN row.
- **What changed vs single-mode verdicts.** Of PR 726's 18 "new candidates", only 4 survive as clean two-mode confirmations. 3 drop to confirmed-with-discrepant-flux (feature present in both modes, prism flux 4.3-9.4x grism), 1 is contradicted outright, 2 are indeterminate (one marginal prism peak at 1/27 of the grism flux; one line beyond the prism range), 4 are contaminated in prism by the frozen cmag/continuum cuts while still showing a strong on-trace prism line (S/N 16-41), and 4 are contaminated with no prism line at the expected wavelength (prism S/N -2.1 to 4.4; fluxes at the expected wavelength and blank sigmas are in the attached catalog, e.g. pfac_030258 at 0.9+-3.5e-17 against a grism flux of 95.5e-17).

## Measured
Fluxes in 1e-17 erg/s/cm2. Joint verdicts follow the frozen order in RULES.md (CONTRADICTED > INDETERMINATE > CONTAMINATED-LINED/NOLINE > CONFIRMED-DISCREPANT > CONFIRMED-CLEAN).

| cid | RA, Dec (deg) | grism nm / flux | prism nm / flux / S/N | offset vs tol | ratio p/g | joint verdict |
|---|---|---|---|---|---|---|
| pfac_004661 | 264.087619, +73.120979 | 1213 / 236.9 | 1210 / 153.5 / 43.1 | -3 vs 32 | 0.65 | CONFIRMED-CLEAN |
| pfac_018176 | 264.176909, +73.044260 | 1445 / 126.6 | 1417 / 7.4 / 1.8 | -28 vs 40 | 0.06 | CONTAMINATED-NOLINE |
| pfac_007237 | 264.393773, +73.403323 | 1586 / 235.1 | 1558 / 8.6 / 4.9 | -28 vs 43 | 0.04 | INDETERMINATE-MARGINAL |
| pfac_026233 | 264.396201, +73.397169 | 1381 / 201.6 | 1419 / 1.2 / 0.5 | 38 vs 38 | 0.01 | CONTRADICTED |
| pfac_010943 | 264.157887, +72.997928 | 1239 / 153.3 | 1219 / 25.8 / 4.4 | -20 vs 33 | 0.17 | CONTAMINATED-NOLINE |
| pfac_030258 | 264.066818, +73.037648 | 1040 / 95.5 | 1018 / 0.9 / 0.3 | -22 vs 23 | 0.01 | CONTAMINATED-NOLINE |
| pfac_019373 | 264.254230, +73.359038 | 1353 / 48.0 | 1361 / 59.6 / 40.8 | 8 vs 33 | 1.24 | CONTAMINATED-LINED |
| pfac_001786 | 264.360327, +73.403800 | 1322 / 41.6 | 1286 / 332.8 / 109.2 | -36 vs 36 | 8.00 | CONFIRMED-DISCREPANT |
| pfac_032769 | 264.337561, +73.396072 | 1673 / 32.8 | 1671 / 36.6 / 19.5 | -2 vs 43 | 1.12 | CONFIRMED-CLEAN |
| pfac_001507 | 264.104895, +73.335513 | 1666 / 20.7 | 1678 / 194.2 / 142.7 | 12 vs 39 | 9.37 | CONFIRMED-DISCREPANT |
| pfac_012527 | 264.138131, +73.211735 | 1077 / 60.3 | 1059 / 73.3 / 30.2 | -18 vs 28 | 1.22 | CONTAMINATED-LINED |
| pfac_035670 | 264.228804, +73.074420 | 1822 / 16.2 | 1799 / -12.7 / -2.1 | -23 vs 53 | -0.79 | CONTAMINATED-NOLINE |
| pfac_026848 | 264.181841, +73.312845 | 1268 / 22.7 | 1267 / 21.1 / 19.6 | -1 vs 30 | 0.93 | CONTAMINATED-LINED |
| pfac_005605 | 264.338555, +73.324550 | 1250 / 17.2 | 1228 / 10.6 / 7.6 | -22 vs 30 | 0.61 | CONFIRMED-CLEAN |
| pfac_037719 | 264.087050, +73.320836 | 1424 / 12.6 | 1427 / 18.3 / 9.6 | 3 vs 35 | 1.45 | CONFIRMED-CLEAN |
| pfac_000014 | 264.368870, +73.403214 | 1900 / 33.0 | nan / nan / nan | nan vs 53 | nan | INDETERMINATE-NO-COVERAGE |
| pfac_001139 | 264.280601, +73.332651 | 1222 / 12.5 | 1240 / 53.6 / 35.8 | 18 vs 28 | 4.27 | CONFIRMED-DISCREPANT |
| pfac_021166 | 263.918150, +73.071122 | 1615 / 118.7 | 1588 / 83.6 / 15.8 | -27 vs 41 | 0.70 | CONTAMINATED-LINED |

The 7 PR 763 prism candidates assessed against wave-1 grism tables (grism S/N at the prism wavelength is recomputed here from the existing wave-1 stack files where they exist):

| cid | RA, Dec (deg) | prism nm / flux / S/N | wave-1 grism status | joint verdict |
|---|---|---|---|---|
| pfac_030798 | 264.523677, +73.374606 | 1685 / 41.1 / 21.0 | grism stack exists (n=5, max_sn=4.4 at 1739nm, cmag=22.52888870239257, fnu=0.80, h1=1.6 h2=4.8); grism SN at prism lam +-10nm=0.70 (peak 1695nm), +-tol max=2.0@1648nm; lam offset grismpeak-prism=+54nm (tol 43nm) | SINGLE-MODE-PRISM/GRISM-BELOW-CUTS |
| pfac_032485 | 264.418119, +73.367753 | 1698 / 94.2 / 66.2 | grism stack exists (n=17, max_sn=24.4 at 1605nm, cmag=17.90041732788086, fnu=79.52, h1=2.6 h2=16.6); grism SN at prism lam +-10nm=-0.58 (peak 1693nm), +-tol max=16.1@1738nm; lam offset grismpeak-prism=-93nm (tol 43nm) | SINGLE-MODE-PRISM/GRISM-BELOW-CUTS |
| pfac_033626 | 263.903808, +73.163673 | 1769 / 55.2 / 46.8 | grism stack exists (n=6, max_sn=9.7 at 1750nm, cmag=23.513050079345703, fnu=-0.93, h1=23.9 h2=5.3); grism SN at prism lam +-10nm=3.03 (peak 1776nm), +-tol max=9.7@1750nm; lam offset grismpeak-prism=-19nm (tol 39nm) | SINGLE-MODE-PRISM/GRISM-BELOW-CUTS |
| prism_022898 | 264.766570, +73.417628 | 1433 / 406.4 / 99.0 | no wave-1 grism stack (pfac-id pfac_006764 by position sep=0.00arcsec; not in >=8-frame sample/coverage_cand_all rows=0, usable-det rows=0); no cached-frame grism measurement exists in tables | SINGLE-MODE-PRISM/GRISM-UNTESTED |
| prism_043865 | 264.016219, +73.318659 | 1389 / 126.9 / 80.0 | no wave-1 grism stack (pfac-id pfac_016935 by position sep=0.00arcsec; not in >=8-frame sample/coverage_cand_all rows=0, usable-det rows=0); no cached-frame grism measurement exists in tables | SINGLE-MODE-PRISM/GRISM-UNTESTED |
| prism_065465 | 264.404935, +73.451886 | 1275 / 141.3 / 55.8 | no wave-1 grism stack (pfac-id pfac_027382 by position sep=0.00arcsec; not in >=8-frame sample/coverage_cand_all rows=0, usable-det rows=0); no cached-frame grism measurement exists in tables | SINGLE-MODE-PRISM/GRISM-UNTESTED |
| prism_079687 | 263.578269, +73.314110 | 1388 / 59.1 / 23.6 | no wave-1 grism stack (pfac-id pfac_034233 by position sep=0.00arcsec; not in >=8-frame sample/coverage_cand_all rows=1, usable-det rows=0); no cached-frame grism measurement exists in tables | SINGLE-MODE-PRISM/GRISM-UNTESTED |

Closed-out rows (no new claim; full measurements in the attached joint catalog):

- **pfac_036296** (JOINT-EXCLUDED-PIXEL-REJECT; wave1_excluded5): grism 1200 nm / 23e-17 (parent: REJECT pixel: peak at cross offset -20 px (neighbour trace)); prism: prism search row (fails frozen P5 cuts, not in vetted passers): lam=851 max_sn=619.7 cmag_at=16.38687515258789 fnu=295.0. SIMBAD: checked wave1 SIMBAD cone (passers_novelty.csv) no match. Latent grism [NOT-RUN (not in wave-1 18)], prism [NOT-RUN (not in wave-2 18/new8); no claim rests on it] (no claim rests on these rows).
- **pfac_004970** (JOINT-EXCLUDED-PIXEL-REJECT; wave1_excluded5): grism 1330 nm / 16e-17 (parent: REJECT pixel: peak at cross offset -17 px (neighbour trace)); prism: prism search row: lam=1299nm max_sn=100.3 loc=0.08 knot=0px cmag_at=22.39481735229492 fnu=1.12. SIMBAD: checked wave1 SIMBAD cone (passers_novelty.csv) no match. Latent grism [NOT-RUN (not in wave-1 18)], prism [NOT-RUN (not in wave-2 18/new8); no claim rests on it] (no claim rests on these rows).
- **pfac_003398** (JOINT-EXCLUDED-KNOWN-SIMBAD; wave1_excluded5): grism 1135 nm / 29e-17 (parent: KNOWN in SIMBAD (Gaia DR3 1652344631113670656(AGN)) - control, not new); prism: prism search row: lam=1137nm max_sn=129.6 loc=0.10 knot=0px cmag_at=24.15257453918457 fnu=0.97. SIMBAD: checked wave1 SIMBAD cone (passers_novelty.csv) Gaia DR3 1652344631113670656(AGN). Latent grism [NOT-RUN (not in wave-1 18)], prism [NOT-RUN (not in wave-2 18/new8); no claim rests on it] (no claim rests on these rows).
- **pfac_011820** (JOINT-EXCLUDED-CONTROL-SAMPLE; wave1_excluded5): grism 1341 nm / 13e-17 (parent: control-sample object gal_033351 (not new)); prism: prism search row: lam=1647nm max_sn=8.6 loc=0.01 knot=0px cmag_at=24.2556381225586 fnu=1.59. SIMBAD: checked wave1 SIMBAD cone (passers_novelty.csv) no match. Latent grism [NOT-RUN (not in wave-1 18)], prism [NOT-RUN (not in wave-2 18/new8); no claim rests on it] (no claim rests on these rows).
- **pfac_011833** (JOINT-EXCLUDED-CONTROL-SAMPLE; wave1_excluded5): grism 1487 nm / 14e-17 (parent: control-sample object vstar_033379 (not new)); prism: prism search row: lam=1655nm max_sn=15.8 loc=-0.00 knot=0px cmag_at=24.363563537597656 fnu=1.02. SIMBAD: checked wave1 SIMBAD cone (passers_novelty.csv) no match. Latent grism [NOT-RUN (not in wave-1 18)], prism [NOT-RUN (not in wave-2 18/new8); no claim rests on it] (no claim rests on these rows).
- **prism_021570** (KNOWN-FLAGGED; prism_flagged_rejected): no grism stack (parent: not stacked in wave 1); prism: loc=0.53 knot=0px; SIMBAD X-ray 1RXS J174235.2+731705. SIMBAD: checked 1RXS J174235.2+731705 (X) ra=265.64667083333336 dec=73.2848611111111. Latent grism [NOT-RUN (no grism claim)], prism [run 12 pairs 0 hits PASS] (no claim rests on these rows).
- **prism_052727** (JOINT-REJECTED-ARTEFACT; prism_flagged_rejected): no grism stack (parent: not stacked in wave 1); prism: loc=0.89 knot=-1px; wave-2: bright neighbouring trace ends at peak rows (cut inspection); cmag_knot=14.9. SIMBAD: checked, no match within 10 arcsec no match. Latent grism [NOT-RUN (no grism claim)], prism [NOT-RUN (rejected before latent stage; no claim rests on it)] (no claim rests on these rows).

## Inferred
- **Identifications.** Prism agreement confirms a feature, not a line id: prism resolution (20-35 nm FWHM) cannot split the [OIII] doublet or [NII]/H-alpha, and the frozen rule therefore keeps identifications at their wave-1 evidence level. Only pfac_032769 carries a stated tentative id with second-line evidence: H-alpha at z~1.55 with the [OIII]5007 companion at the same redshift in the grism stack (S/N 9.2 at 1273 nm, predicted 1277 nm). It is also joint CONFIRMED-CLEAN, so its feature is now two-mode/two-epoch while the id rests on the grism companion. pfac_026233's tentative [OIII] doublet id (grism companion peak at 1364 nm, S/N 24, predicted 1368 nm) is withdrawn because the feature itself is contradicted in prism; pfac_030258's doublet suggestion is not retained (separation ~10 nm, unresolved, and no prism line). The three CONFIRMED-DISCREPANT objects (pfac_001507 ratio 9.4, pfac_001786 ratio 8.0, pfac_001139 ratio 4.3) keep undetermined ids: their prism peaks may blend line plus continuum feature. Every other object is "emission-line candidate, class undetermined" with the single-line H-alpha/[OIII] redshift possibilities listed per object in the attached catalog. No redshift is claimed as measured anywhere in this synthesis.
- **The prism-only 7** remain single-mode candidates exactly as published in PR 763; this synthesis adds only their grism sub-status. None is promoted: pfac_033626 is the closest (grism peak 1750 nm, 19 nm from the prism 1769 nm - inside the 39 nm prism tolerance but outside the +-10 nm grism tolerance, and its grism row fails the frozen cuts on frame count and continuum ratio), pfac_030798 shows no grism feature at the prism wavelength (S/N 0.7 within +-10 nm), pfac_032485's grism stack is bright-neighbour contaminated (cmag 17.9, continuum ratio 79.5) with its peak 93 nm away, and the other four have no cached grism measurement at all.
- **Batch count.** batch_count=25 counts the 18 joint verdicts on wave-1 candidates plus the 7 grism assessments of prism candidates - the objects whose joint status is the new claim here. The 5 excluded passers, prism_021570 and prism_052727 are tabulated for completeness and are not counted or claimed.

## Confidence
Measured (inherited from the parents, cross-checked here): parent fluxes, wavelengths, S/N values, tolerances, latent pair counts and catalogue answers, plus the grism companion-line S/N recomputation attached. Inferred: the joint labels themselves and the statement that CONFIRMED-CLEAN features are the same physical lines in both modes (wavelength offsets -22 to +3 nm against tolerances of 29-43 nm for those four). The CONTAMINATED-LINED label is a frozen-cut outcome: those four lines are present in both modes, and a recalibrated prism continuum cut might confirm them - that recalibration would be post-hoc and is flagged as an open question, not applied.

## Left out
- Objects outside the two parent universes (32 rows): prism search passers failing localisation (1,349 of 1,358 in PR 763) and sources below the parents' magnitude/frame cuts are not re-tabulated.
- Grism detectors outside WFI01-03 and prism detectors outside the validated sets (parent scope, unchanged). A future grism extraction for the 4 GRISM-UNTESTED prism candidates would need frames beyond the wave-1 cache (they have 0-1 cached-frame coverage rows, none usable); it was not attempted here - they are recorded as untested, not as grism non-detections.
- NED/VizieR/Euclid checks (see known_check).

## Open questions
- Do the 4 CONTAMINATED-LINED objects confirm under a continuum-ratio cut recalibrated for extended prism apertures? Their prism line S/N (16-41) and ratios (0.70-1.24) suggest the lines are real; the frozen cut failure is the only barrier.
- Are the 3 discrepant-ratio confirmations blends, detector flux-scale issues, or variable sources? A higher-resolution spectrum would settle fluxes and ids.
- Is pfac_026233 (contradicted) a wave-1 artefact/contaminant that passed vetting, or a strongly variable source? The prism data cannot distinguish these.
- A second grism epoch would test the 7 prism-only candidates directly; in the current release they are grism-untested or below-cuts as tabulated.

## Reproduce
Code and tables are attached; run_all.sh lists the commands in order (explore -> catalogue-gap check -> secondary-line S/N -> merge -> Skydex match -> figure -> this entry -> staging). Inputs are the parent waves' published tables and stack files in the project repository (md5s recorded in minor_tables.txt); no new frame extraction is involved.

## Corrections
None to the measurements of PR 726 or PR 763, which this entry cites as parents. The joint verdicts above supersede the single-mode candidate status of the 18 objects for the purposes of this catalog (in particular pfac_026233 is contradicted and should not be carried forward as a candidate); whether this synthesis is published as a follow-up to PR 726/PR 763 or as a standalone entry is the coordinator's decision.
