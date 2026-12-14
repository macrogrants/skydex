---
id: roman-1007-pointings-roman-only-proper-motion-candidates
name: "Roman-only proper motions in the 1007 pointings: 95 headline passers vs shuffle mean 62.8, 13 unknown candidates"
batch_count: 95
claim: "Roman-only proper motions in the program 1007 pointings (at least one program 1007 F146 detection, plus overlapping Roman programs 1043 and 1087 F146 epochs; median early-late baseline 41 days) were measured for 37905 fitted sources. 95 pass the frozen headline gates (S>=6, mu>=250 mas/yr, isolation and per-epoch counts), above the epoch-shuffle range 51-70 (mean 62.8). 13 Gaia-absent, dedupe-clean pixel-passed sources are listed as unresolved unknown-object candidates, not confirmed movers. Gaia DR4 verdicts for all passers: {'INCONSISTENT': 626, 'ABSENT': 337, 'AMBIGUOUS': 47, 'NOPM': 25}."
claim_type: candidate detection
status: candidate
kind: roman-only-proper-motion-search
moving: false
short_description: "Roman-only PMs in 1007 pointings: 95 headline passers vs shuffle mean 62.8; 13 Gaia-absent unknowns"
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1007 (17-pointing mosaic, 2026-11-14/15), 1043 (long stare, 2026-09-20 to 2026-12-06) and 1087 (Kepler tile, 2026-10-09/10 and 2026-11-03), public L4 F146 catalogues; Gaia DR4 and DR3 caches used only for cross-check verdicts, positive control and dedupe"
reproduce:
  command: "sh findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/run_all.sh"
  files:
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/run_all.sh
      label: "Gated pipeline driver (load gate, nice/ionice, single-threaded)"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/RULES.md
      label: "Frozen rules dated 2026-12-13 with amendments A1-A3"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/HANDOFF.md
      label: "Agent handover with status and final numbers"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/00_audit.py
      label: "Epoch/program audit: keys listing, 1043 wcs times, epoch groups"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/01_fetch.py
      label: "Extract F146 detections: 1087 pm cache, 1007 and 1043 bucket cats (deleted after use)"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/02_build.py
      label: "Clustering, Roman-only frame tie, exposure QC"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/03_pmfit.py
      label: "PM fit, repeat-scatter sigma model, frozen gates"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/04_controls.py
      label: "Epoch-shuffle controls and catalogue-level injections"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/05_gaia.py
      label: "Gaia DR4/DR3 verdicts, pm-list dedupe, positive control"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/06_checks.py
      label: "Skydex index cones and SIMBAD Harvard TAP dispositions"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/07_pixel.py
      label: "L2 F146 pixel stamps (range reads) for capped finalists"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/08_figs_entry.py
      label: "Figures, tables.txt and this entry generator"
    - path: findings/code/roman-1007-pointings-roman-only-proper-motion-candidates/calio.py
      label: "Range-read L2 cal reader (copied from muse_1007varnative, UA changed)"
    - path: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/tables.txt
      label: "All counts, sigma model, shuffle/injection summaries, every passer with verdicts, unknown-objects table, pixel log, SIMBAD dispositions"
    - path: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_pm_plane.png
      label: "PM plane and significance-motion diagram"
    - path: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_sigma.png
      label: "Repeat-scatter sigma versus magnitude"
    - path: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_epoch_coverage.png
      label: "Fit-use detections by program and epoch group"
  data_inputs: "Program 1007, 1043 and 1087 public L4 F146 catalogues (bucket and pm cache read-only); Gaia DR4 cone cache and DR3 merged cache read-only for verdicts; L2 F146 range-read stamps for pixel checks. Frozen RULES dated 2026-12-13 with amendments A1-A3 (A3 is a positive-control refinement, gates unchanged)."
discovered_date: "2026-12-13"
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_pm_plane.png
      caption: "Roman-only proper-motion plane and significance-motion diagram for all fitted sources (grey) and frozen-gate headline passers (red)."
    - src: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_sigma.png
      caption: "Repeat-scatter per-detection sigma versus F146 magnitude, with the within-1007-night pooled scatter as a dotted diagnostic."
    - src: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_epoch_coverage.png
      caption: "Fit-use F146 detections by program (1007, 1043, 1087) and epoch group (EARLY, MID, LATE)."
  figure: findings/assets/roman-1007-pointings-roman-only-proper-motion-candidates/fig_pm_plane.png
  figure_caption: "Roman-only PM plane (left) and S versus mu (right): headline passers against the fitted bulk, with frozen gate lines."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1007, 1043 and 1087 (F146)
- Gaia DR4 and DR3 caches, cross-check only
- pm Kepler list and muse_keppmroman passers (dedupe)
summary_rows:
- label: headline result
  value: "95 headline passers; 13 unknown-object candidates (see table)"
  dim: "Epoch shuffles: 51-70 passers, mean 62.8. Gaia verdict counts in claim."
- label: samples
  value: "37905 fitted sources with at least one 1007 detection and both epoch groups; median baseline 40.7 days"
  dim: "Per-detection sigma from repeat scatter is in tables.txt (sigma_model); within-1007 alone (0.568 d) is unusable and is reported, not fitted."
- label: controls
  value: "Injections recover {150.0: (0, 300), 300.0: (299, 300), 600.0: (300, 300), 1200.0: (300, 300), 2400.0: (170, 300)}"
  dim: "Positive control and SIMBAD/Skydex/pixel dispositions per passer are in tables.txt."
---
# Roman-only proper motions in the 1007 pointings

## Evidence

Frozen rules (RULES.md, 2026-12-13; amendments A1-A2 mechanics recorded before the pixel stage, A3 a later positive-control refinement with gates unchanged) define the footprint by detection: a fitted source must have at least one program 1007 F146 detection, at least one EARLY detection (MJD < 61340: programs 1043 and 1087, September-October 2026) and at least one LATE detection (MJD >= 61358: program 1007 on 2026-11-14/15 plus program 1043 to 2026-12-06). Program 1007 alone spans 0.568 days, which gives no usable proper-motion baseline; that scoped fact is the starting audit result, and the measurement is Roman-only in the wider sense that every epoch is a Roman F146 catalogue (Gaia enters only as verdicts, positive control and dedupe). Detections are cut at S/N>=10, F146<=21.5, sharpness 0.3-1.3, not extended, with no image-flags cut. Sources are clustered at 0.5 arcsec, tied across exposures by per-detector median frame offsets computed from Roman detections alone, and exposures with residual MAD above 40 mas are dropped by the frozen QC. The estimator is (mean late position - mean early position)/dt; errors come from repeat scatter about own-epoch-group means in 0.5-mag bins (tables.txt, sigma_model). This is disjoint from the pm Kepler batch (PS1 2012 to Roman 2026 baseline) and from diff1007 (1043 pixel-difference transients; 1007 not searched there); overlaps with the pm list and with muse_keppmroman passers are recorded per passer.

## Measured

37905 fitted sources; 95 pass the frozen headline gates (S>=6, mu>=250 mas/yr, isolation at least 2 arcsec, at least 2 detections per epoch group, group scatter at most 60 mas). Epoch-label shuffles (20 per source, labels permuted preserving per-group counts, frame corrections not recomputed) give 51-70 passers, mean 62.8. Catalogue-level injections through the same estimator and gates: {150.0: (0, 300), 300.0: (299, 300), 600.0: (300, 300), 1200.0: (300, 300), 2400.0: (170, 300)}. The frozen Gaia DR4 positive control (mu>=300 mas/yr) matched no source because the cone cache contains none in this box (maximum 290 mas/yr); a supplementary mu>=150 mas/yr control (Amendment A3) matched one eligible source and agrees within 17 mas/yr per axis (positive_control150.csv in the work tables). Gaia DR4 verdicts for every passer, pm-list and keppmroman dedupe separations, SIMBAD dispositions (Harvard TAP, must-return canary in tables.txt; NOT CHECKED where a query failed) and L2 pixel stamps for capped finalists are per object in tables.txt. Pixel PASS means a real point source in both epochs; at these displacements a stamp cannot confirm motion, and that limitation is stated wherever a pixel result is quoted.

## Headline unknown-objects table

Gaia-absent (DR4, with DR3 distance recorded) headline passers outside the pm list and keppmroman passers, with SIMBAD and pixel dispositions. These are unresolved candidates, not discoveries, unless the shuffle counts above show a real excess.

| cluster | RA | Dec | F146 | pmE | pmN | mu | S | nE/nL | pm-list sep as (DR4, DR3 dist as) | SIMBAD | pixel |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 56787 | 294.227820 | 46.571000 | 19.89 | 2050 | -1757 | 2700 | 421.8 | 28/29 | 1854.6 (DR4 3.9, DR3 4.0) | UCAC4 683-072536 * sep 26.1as | PASS |
| 55842 | 294.479302 | 46.648526 | 20.63 | 1898 | 940 | 2118 | 193.5 | 10/13 | 2134.2 (DR4 7.3, DR3 7.3) | 2MASS J19375682+4638385 * sep 24.5as | PASS |
| 53618 | 294.506332 | 46.592515 | 20.63 | 513 | 648 | 826 | 164.6 | 42/74 | 1947.6 (DR4 3.5, DR3 3.5) | 2MASS J19380004+4635317 * sep 15.1as | PASS |
| 56793 | 294.539900 | 46.336597 | 20.89 | 1651 | 1141 | 2007 | 148.8 | 9/9 | 1095.6 (DR4 11.6, DR3 11.6) | 2MASS J19381007+4620015 * sep 11.6as | PASS |
| 55709 | 294.305224 | 46.365854 | 20.73 | -1105 | 2388 | 2631 | 134.7 | 5/43 | 1096.9 (DR4 4.3, DR3 4.3) | 2MASS J19371444+4622143 * sep 21.3as | PASS |
| 7164 | 294.697741 | 46.372458 | 19.70 | 326 | 359 | 485 | 75.0 | 28/44 | 1414.6 (DR4 17.4, DR3 17.4) | no object within 30as | PASS |
| 67974 | 293.957334 | 46.611322 | 19.87 | -362 | -541 | 651 | 72.9 | 21/11 | 2201.6 (DR4 14.0, DR3 14.0) | 2MASS J19355229+4636413 * sep 26.5as | PASS |
| 56511 | 294.418698 | 46.379663 | 19.50 | 1356 | -915 | 1636 | 71.8 | 3/41 | 1154.7 (DR4 4.6, DR3 4.6) | no object within 30as | PASS |
| 45784 | 293.702882 | 46.487358 | 20.25 | -311 | 228 | 386 | 62.0 | 20/56 | 2217.7 (DR4 13.8, DR3 13.8) | no object within 30as | PASS |
| 13636 | 294.398417 | 46.463121 | 20.81 | 770 | 1110 | 1351 | 59.8 | 3/17 | 1447.1 (DR4 10.2, DR3 10.2) | 2MASS J19373521+4627565 * sep 10.5as | PASS |
| 56296 | 293.833148 | 46.476516 | 20.64 | 1215 | -54 | 1216 | 53.9 | 3/12 | 1965.9 (DR4 4.6, DR3 4.6) | no object within 30as | PASS |
| 54172 | 293.949860 | 46.559691 | 19.60 | 201 | 264 | 331 | 51.2 | 26/59 | 2045.6 (DR4 13.4, DR3 13.4) | Gaia DR3 2128174162234754304 * sep 13.4as | PASS |
| 56050 | 294.260998 | 46.600102 | 20.93 | 114 | 605 | 615 | 42.3 | 10/56 | 1947.1 (DR4 10.2, DR3 10.1) | no object within 30as | PASS |

## What was checked and what was not

Checked: epoch shuffles (20), injections, Gaia DR4 and DR3 verdicts for every gate passer (propagated matches), positive control, pm-list and keppmroman dedupe, Skydex index cones and SIMBAD cones for the capped finalist set (per-object outcomes in tables.txt), and L2 F146 pixel stamps for capped finalists. Not checked or limited: program 1007 alone has no usable baseline (0.568 days, measured and reported); MID-date program 1043 catalogues were not fetched and no MID detections survive in the fitted footprint (no program 1087 November-03 detections fall inside it after cuts), so the recorded MID diagnostic is empty; motions large enough to split 0.5-arcsec clusters over the full baseline are blind by construction; 1+1-detection sources are fitted but never headline; frame corrections are not recomputed under shuffles; NED was not checked; SIMBAD queries that failed are recorded NOT CHECKED, never as absence. The latent (persistence) predecessor test is not applicable as a single-visit test here because every fitted source has detections on at least two dates in at least two programs by construction; stamps were inspected for broad latent footprints instead. Full per-object tables are in the attached tables file.
