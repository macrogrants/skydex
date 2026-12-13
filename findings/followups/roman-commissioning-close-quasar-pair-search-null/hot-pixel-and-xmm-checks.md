---
parent: roman-commissioning-close-quasar-pair-search-null
id: hot-pixel-and-xmm-checks
title: 'The F02_00308 companion is not a fixed hot pixel; no XMM-Newton data at F42_00075'
kind: follow-up
author: '@pmcao, Anna Cao, Alex Cao'
date: '2026-12-13'
summary: 'In six more unrelated wfi02 images the F02_00308 companion pixel stays below 1.6 sigma (control warm pixel: 6 of 9 images above 10 sigma), so it is not a hot pixel. No XMM-Newton pointing lies within 15 arcmin of F42_00075 and no 4XMM-DR13 source within 30 arcsec.'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, Wide Field Instrument, public commissioning programs (STScI public bucket); XMM-Newton tables through HEASARC and VizieR'
evidence:
- label: F02_00308 companion pixel, six new unrelated images
  value: 'wfi02 pixel (1335, 2697), F158 L2 images of programs 1009, 1012, 1013, 1014, 1015, 1016: brightest of the 3x3 pixels 1.57, 0.84, 1.45, 1.39, 1.41 and 0.78 sigma above a 15x15 local median, DQ 0 in all; none above 5 sigma'
- label: Verdict by the rule written before the images were read
  value: 'clean, single event: over nine unrelated images 1 is above 10 sigma (program 1006, 11.7 sigma, DQ 16 set in that image only), 0 of the 6 new ones above 5 sigma'
- label: Positive control F24_00425 (known warm pixel)
  value: 'wfi01 pixel (1282, 1603), same six programs: 1.84, 31.73, 24.86, 25.94, 2.07 and 30.30 sigma, DQ 2048 in all; 6 of 9 unrelated images above 10 sigma, so the same rule calls it a hot pixel'
- label: Open companions after this check
  value: 'all 34 companions of unknown nature now pass one of the three detector tests (same flux on two detectors 14, detections at pixel positions 3 or more pixels apart 15, clean pixel in unrelated pointings 5)'
- label: F42_00075, XMM-Newton
  value: 'no public observation pointed within 15 arcmin (HEASARC xmmmaster; control 3C 273: 51); no 4XMM-DR13 source within 30 arcsec of the primary or the companion (HEASARC xmmssc, control 2 sources; VizieR IX/69 on the CfA mirror, control 3 sources)'
reproduce:
  command: sh findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/code/run_all.sh
  files:
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/RULES_followup_2026-12-12.md
    label: Rules of the follow-up with every dated amendment; FA5 and the notes of 2026-12-12 21:15 UTC and 2026-12-13 01:57 UTC are new here
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/pixel_and_xmm_tables.txt
    label: Hot-pixel tables (first three and six new unrelated images, verdicts) and XMM query results with the request log (concatenated)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/code/run_all.sh
    label: Command sequence of the entry and the follow-ups (the steps of this follow-up are at the end)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/code/30_hotpixel.py
    label: The companion pixel in three unrelated pointings (rule FA4 part 3)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/code/33_hotpixel_more.py
    label: The same pixel in six more unrelated pointings, with the positive control (rule FA5 b)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/code/32_xmm_check.py
    label: XMM-Newton observations and 4XMM-DR13 sources through HEASARC and VizieR (rule FA5 a)
  - path: findings/followups/roman-commissioning-close-quasar-pair-search-null/code/hot-pixel-and-xmm-checks/code/34_xmm_vizier_mirror.py
    label: The VizieR 4XMM-DR13 query repeated on the CfA mirror
  data_inputs: Roman WFI L2 calibrated images of the commissioning programs 1009, 1012-1016 and 1060 (public STScI bucket, roman/public), read 2026-12-12; HEASARC TAP (xmmmaster, xmmssc) queried 2026-12-12 21:16 UTC; VizieR IX/69 on the CfA mirror queried 2026-12-13 01:57 UTC
---

This follow-up settles two items that the follow-up `warm-pixel-companion-variability` left open: the hot-pixel test of the F02_00308 companion, which was undecided, and XMM-Newton coverage at F42_00075, which was not checked because the archive was down. Both checks were written into the rules file as amendment FA5 (2026-12-12 21:15 UTC) before any of the images or answers below were read.

## Findings
- **F02_00308 (primary 50.67215, -37.18804, a Chandra CSC 2.1 source without redshift; companion 50.67345, -37.18811, 3.75 arcsec at position angle 94 degrees, flux ratio 0.30 in F158).** All detections of this companion fall on one pixel of detector wfi02, (1335, 2697), so a fixed hot pixel had to be excluded in other ways. The test of rule FA4 part 3 read that pixel in three F158 images of the same detector at unrelated pointings (programs 1006, 1007, 1008): 11.7, 1.3 and 0.6 sigma for the brightest of the 3x3 pixels, with data-quality flag 16 set only in the bright image. By the written rule that is "undecided". Rule FA5 (b) fixed, before reading more images, six more: the first F158 cal image on wfi02 of each of the next six programs in key order (1009, 1012, 1013, 1014, 1015, 1016; programs 1010 and 1011 have no F158 cal image). "Hot pixel" if 3 or more of the 9 are above 10 sigma; "clean, single event" if none of the 6 new is above 5 sigma. Result: 0.78 to 1.57 sigma, DQ 0 in all six. Verdict: clean, single event. The companion is not a fixed hot pixel; the 11.7-sigma value in program 1006 is recorded as one event in that image.
- **Positive control.** The companion of F24_00425, shown in the earlier follow-up to be a warm pixel on wfi01, was run the same way in the same six programs: four of the six are 24.9 to 31.7 sigma high (DQ 2048 in all six), six of nine above 10 sigma over all images. The rule finds the known warm pixel.
- **Counts.** With F02_00308 cleared, all 34 open companions pass one of the three detector tests of rule FA4. No count of the entry or of the corrections changes: F02_00308 stays a companion of unknown nature. This test decides only whether the companion is a detector pixel; it is not evidence that the companion is a second active nucleus.
- **F42_00075 (primary 322.21387, -25.02848; companion 322.21353, -25.02863).** No public XMM-Newton observation is pointed within 15 arcmin (HEASARC `xmmmaster`), so XMM-Newton has no data at this position in that table. No 4XMM-DR13 source lies within 30 arcsec of either component, by HEASARC `xmmssc` and by the VizieR copy (IX/69) queried on the CfA mirror after the CDS host returned "page unavailable". Each query form returned sources at the control position, 3C 273 (51 observations; 2 and 3 catalogue sources, nearest 0.3 and 0.05 arcsec). The X-ray status of F42_00075 is therefore as in the earlier follow-up: no X-ray source in Chandra CSC or the HEASARC tables, now including XMM-Newton.

## Statements this replaces
- Follow-up `warm-pixel-companion-variability`, evidence row "The other 34 open companions" and its limit "F02_00308 stays undecided by the written hot-pixel rule": F02_00308 is clean by rule FA5 (b); all 34 open companions pass the detector tests.
- Same follow-up, row "F42_00075, second facility", "XMM-Newton not checked (archive down)": no XMM-Newton observation within 15 arcmin and no 4XMM-DR13 source within 30 arcsec. The ESA XMM-Newton Science Archive itself was still not reached (its downtime page was returned three times) and is not checked.
- Not changed: every count, limit and control expectation of the entry and of the two corrections.

## Limits and what was not checked
- Timing of the earlier rule: the output of the FA4 part 3 test (`hotpixel.csv`) has a file time of 15:28 UTC, two minutes before the 15:30 UTC stamp of that amendment. The amendment may have been written after the first run. FA5, which decides the verdict here, was written at 21:15 UTC, before the six new images were read; the rule file records both facts.
- The test reads one fixed detector pixel and its eight neighbours in F158 images only. A pixel that is hot only at some times or temperatures, or a defect that is not in F158 images, is not excluded. In the detection exposure itself the brightest of the 3x3 pixels is 1.3 sigma above the local median: the companion is faint and spread over the point-spread function, and the test is about the pixel, not the source.
- F02_00308 was seen on one date (2026-11-10). The latent-image test of the earlier follow-up applies unchanged: in the 6 preceding exposures on that detector there is no source at the companion pixel brighter than AB 19.3 within 6 pixels, so no saturated star that could leave a latent image.
- Nothing here bears on whether either companion is a quasar. Without spectra of both components no pair is confirmed.
- The three star-classed companions (F25_00356, F28_00313, F30_00171), the new fields and the inactive-galaxy control remain not done.
