---
parent: roman-commissioning-icl-search-limits
id: kli2012-490-excess-assessment
title: "[KLI2012] 490 excess retested: systematic, not diffuse intracluster light (follow-up to PR 784)"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: "2026-12-12"
summary: "[KLI2012] 490 (COSMOS, z=0.6785) remeasured in all covering visits/filters under frozen mask/background/visit/colour/profile tests: verdict SYSTEMATIC. Baseline 6.04 sigma; colour F062-F158 -1.11+-0.26 mag; see tables."
coords:
  ra_deg: 149.9705
  dec_deg: 2.4658
evidence:
  - label: Verdict (frozen criteria)
    value: "SYSTEMATIC - fails the frozen confirmation criteria and meets the frozen SYSTEMATIC branch; it is not claimed as diffuse intracluster light and no ICL fraction is claimed."
  - label: Baseline reproduction (F158, <290 arcsec)
    value: "Fexc 1.69e+08 +- 2.8e+07 nJy = 6.04 sigma; Rvalid 290 arcsec; bg 1.045e+04 nJy/arcsec2"
  - label: Excess colour F062-F158
    value: "-1.11 +- 0.26 mag (base masks); -1.11 +- 0.297 mag (large masks); frozen old-stellar lower bound +0.7 mag, pass threshold +0.2 mag"
  - label: Profile shape
    value: "exp-vs-flat dBIC 0.424 (dChi2 2.62), best h 310 arcsec, inner/outer ratio 2.19"
  - label: Many-offset tail
    value: "2 of 25 valid far offsets reach the 490 Fexc (fraction 0.08); 2 reach 6 sigma_490"
  - label: Per-visit (F158 adequate visits)
    value: "1 adequate F158 visit mosaics; visit_ok=False, any adequate visit Fexc<=0: True"
images:
  figure: findings/followups/roman-commissioning-icl-search-limits/assets/kli2012-490-excess-assessment/kli2012-490-tests.png
  figure_caption: "(a) F158 and F062 excess profiles with ring-control errors, best exponential and flat mean. (b) F158 quadrant fluxes within 290 arcsec. (c) Tile-pixel (detector-coordinate) stack: per-tile median-subtracted surface brightness binned 5x5 over tile pixels, averaged over primary F158 tiles."
  fov_arcsec: 580
  scale_label: 290 arcsec radius
reproduce:
  command: "sh code/muse_490/run_all.sh"
  files:
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/01_inventory.py
      label: Tile/visit inventory for program 1049 around 490 (headers only for geometry)
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/02_build.py
      label: Range-fetched L3 superpixel builder (4 mask variants per tile, cached by key)
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/03_analyse.py
      label: Frozen tests T1-T9 and verdict evaluation
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/04_figs.py
      label: Figure builder
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/05_make_entry.py
      label: This entry and the tables bundle
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/a490_lib.py
      label: WCS, masking, pooled-mosaic and profile machinery (adapted from muse_icl)
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/l3io.py
      label: HTTP range reader for public L3 coadds
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/RULES.md
      label: Dated frozen rules written before any new pixel measurement, with disclosure of the wave-3 result
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/tables.txt
      label: Variant table, profiles, offsets, quadrants, per-tile, bright-source and detector tables plus summary.json
    - path: findings/followups/roman-commissioning-icl-search-limits/code/kli2012-490-excess-assessment/run_all.sh
      label: Command order to rebuild every table from the public bucket products
  data_inputs: "Public Roman bucket L3 coadds (program 1049, F062+F158, range-fetched, caches deleted after use); wave-1 merged/sample2 L4 catalogues (work/muse_clusters, read-only); SIMBAD Harvard mirror (name+cone, control Abell 3128); Skydex index aa978173"
---

## Parent and scope

This note follows up the single passing cluster in
`roman-commissioning-icl-search-limits` (PR 784): [KLI2012] 490 in COSMOS
(program 1049), RA 149.9705, Dec +2.4658, which passed all four wave-3
frozen criteria (6.06 sigma integrated, fraction 0.53 within 290 arcsec,
3/4 quadrants positive, F062 positive) but was not claimed because its
profile was flat, two quadrants carried most flux, and its excess colour
was blue (about -0.7 mag). The rules for this follow-up (tests T1-T9 and
the CONFIRMED / SYSTEMATIC / INDETERMINATE verdict criteria) were written
to a dated file before any new pixel was measured; the wave-3 numbers
above are disclosed there. This entry reports only the verdict those
frozen criteria select on the new measurements. No ICL fraction is
claimed unless the CONFIRMED branch is reached, and it is not reached in
the verdict below unless stated otherwise.

## Identity, redshift, index

SIMBAD (Harvard mirror, 2026-12-12, generic client; name path validated
by the Abell 3128 control, which returns ACO 3128 at z=0.0594): [KLI2012]
490 is a galaxy cluster (ClG) at ICRS 09 59 55.8 +02 28 00 with
z = 0.6785 (2012ApJ...753..121K). At that redshift F062 probes rest
~0.37 um and F158 rest ~0.94 um, so an old population should be red
between them (frozen expectation +1.0 to +2.2 mag, conservative lower
bound +0.7 mag; pass threshold +0.2 mag). NED was not checked (the TAP
endpoint tried returned HTTP 404 on 2026-12-12; recorded as not checked,
no NED fact used). Skydex index aa978173: match.py at this centre within
120 arcsec returns only unrelated table rows (lens-candidate and
quasar-pair tables); no prior entry at this centre other than PR 784.
Program 1049 L3 contains only F062 and F158 coadds (no F106), in four
visit tokens per filter; all covering visits were inventoried from
headers and rebuilt (153 unique tiles built, caches deleted after use).

## Variant table (integrated excess within 290 arcsec unless Rvalid differs)

- f158_primary_base: integrated excess 1.69e+08 nJy (6.04 sigma, sigma=2.8e+07), Rvalid 290 arcsec, bg 10446 nJy/arcsec2
- f158_mask_small0.6: integrated excess 1.318e+08 nJy (5.78 sigma, sigma=2.28e+07), Rvalid 290 arcsec, bg 10456 nJy/arcsec2
- f158_mask_large1.5: integrated excess 2.584e+08 nJy (5.08 sigma, sigma=5.08e+07), Rvalid 290 arcsec, bg 10440 nJy/arcsec2
- f158_mask_bright2x: integrated excess 2.344e+08 nJy (5.34 sigma, sigma=4.39e+07), Rvalid 230 arcsec, bg 10445 nJy/arcsec2
- f158_bright_excl60: integrated excess 1.435e+08 nJy (0.99 sigma, sigma=1.45e+08), Rvalid 290 arcsec, bg 10434 nJy/arcsec2
- f158_bg320-600: integrated excess 1.696e+08 nJy (5.44 sigma, sigma=3.12e+07), Rvalid 290 arcsec, bg 10444 nJy/arcsec2
- f158_bg400-600: integrated excess 1.706e+08 nJy (4.94 sigma, sigma=3.45e+07), Rvalid 290 arcsec, bg 10442 nJy/arcsec2
- f158_bg450-650: integrated excess 1.65e+08 nJy (4.77 sigma, sigma=3.46e+07), Rvalid 290 arcsec, bg 10456 nJy/arcsec2
- f062_primary_base: integrated excess 4.695e+08 nJy (5.79 sigma, sigma=8.11e+07), Rvalid 290 arcsec, bg 14010 nJy/arcsec2
- f062_mask_large1.5: integrated excess 7.177e+08 nJy (5.25 sigma, sigma=1.37e+08), Rvalid 290 arcsec, bg 13979 nJy/arcsec2

The bright_excl60 row is the all-bin (0-290 arcsec) integral defined in
RULES amendment A1 (the contiguous-valid-bin integral truncates at
15 arcsec under this exclusion because per-bin coverage falls below 0.6;
per-bin excesses and coverages are in the attached profiles table).
Per-visit profiles are likewise in the attached profiles table.

Per-visit mosaics (each visit token separately, base mask/background):

- f158_visit_01001001002001: Fexc nan nJy (nan sigma), Rvalid 0 arcsec, valid-disk area 0, adequate=False, tiles 2
- f158_visit_01001001002002: Fexc nan nJy (nan sigma), Rvalid 0 arcsec, valid-disk area 0, adequate=False, tiles 1
- f158_visit_02002001002001: Fexc nan nJy (nan sigma), Rvalid 0 arcsec, valid-disk area 0, adequate=False, tiles 16
- f158_visit_02002001002002: Fexc -2.821e+07 nJy (-0.31 sigma), Rvalid 290 arcsec, valid-disk area 1, adequate=True, tiles 35
- f062_visit_01001001001001: Fexc 4.719e+08 nJy (4.7 sigma), Rvalid 290 arcsec, valid-disk area 1, adequate=True, tiles 20
- f062_visit_01001001001002: Fexc nan nJy (nan sigma), Rvalid 0 arcsec, valid-disk area 0, adequate=False, tiles 17
- f062_visit_02002001001001: Fexc 1.474e+08 nJy (3.7 sigma), Rvalid 290 arcsec, valid-disk area 1, adequate=True, tiles 20
- f062_visit_02002001001002: Fexc nan nJy (nan sigma), Rvalid 0 arcsec, valid-disk area 0, adequate=False, tiles 16

Epoch-pooled means (mean of token integrated excesses within each epoch prefix):

- f158 epoch 0200200: mean of 1 token Fexc = -2.821e+07 nJy (tokens: -2.821e+07)
- f062 epoch 0100100: mean of 1 token Fexc = 4.719e+08 nJy (tokens: 4.719e+08)
- f062 epoch 0200200: mean of 1 token Fexc = 1.474e+08 nJy (tokens: 1.474e+08)

## Frozen tests

### T1 Many-offset null tail
48 far offset centres (rings at 650 and 800 arcsec every 30 degrees, plus
720 arcsec every 15 degrees; 8 ring controls at 360 arcsec reported in
the tables) were measured with the identical estimator in the primary
F158 mosaic. Valid far offsets (disk coverage >=0.6): 25
of 48. Offsets reaching the 490 integrated excess:
2 (fraction 0.08); reaching
6 x sigma_490: 2; reaching 3 x sigma_490: 3.
Offset distribution median -1.207e+06 nJy, 95th percentile
3.896e+08 nJy, maximum 8.07e+08 nJy, against the
490 value 1.69e+08 nJy. Full per-centre values are in the
attached offsets table.

### T2 Quadrants and sectors, and T9 bright stars
- quadrant 0 (NE): flux 1.04e+08 nJy, valid area fraction 1, share of positive flux 0.54
- quadrant 1 (SE): flux 7.6e+06 nJy, valid area fraction 1, share of positive flux 0.04
- quadrant 2 (SW): flux -3.46e+06 nJy, valid area fraction 1, share of positive flux -0.018
- quadrant 3 (NW): flux 7.91e+07 nJy, valid area fraction 1, share of positive flux 0.42

The nearest merged-catalogue m158<17 source to 490 is 64.1 arcsec
away (recomputed; wave-3 value 64.2 arcsec). All m158<19 sources within
600 arcsec, with distances and position angles, are in the attached
bright-source table; compare their position angles with the dominant
quadrant/sector above and with the bright_excl60 variant in the table
(excluding 60 arcsec around every m<17 source). Diffraction spikes are
not modelled beyond these mask/exclusion variants (stated limitation).

### T5 Per-tile decomposition
Per-tile inner-vs-annulus surface brightnesses for every primary tile
contributing within 290 arcsec (filter, visit token, counts, medians and
means) are in the attached per-tile table. A detector/tile background
offset would appear as the excess carried by one or two tiles; a sky
signal should appear in the tiles of every covering visit (see the
per-visit table above). Tile pedestal levels are the diagnostic here:
the F158 primary tiles contributing >1000 inner superpixels have median
inner surface brightnesses spanning 9187 to
1.163e+04 nJy/arcsec2, while their own inner-minus-annulus
excesses (each tile against its own 320-450 arcsec portion) span only
-149 to 229 nJy/arcsec2; the F062
contributing tiles span 1.343e+04 to 1.6e+04 in median
level with internal excesses -72.2 to
193 nJy/arcsec2. A mosaic-wide annulus background
therefore compares inner-disk superpixels drawn disproportionately from
high-pedestal tiles against an annulus drawn from the full pedestal
mixture, producing a flat apparent excess present in neither tile
individually. The single adequate F158 visit mosaic
(02002001002002) shows the same structure internally: inner bins
positive and falling to negative at 180-290 arcsec, integrated
-2.82e+07 nJy, because its centre tiles are its
high-pedestal tiles.

### T6 Colour
F062 integrated excess 4.695e+08 nJy (5.8 sigma) and
F158 1.69e+08 nJy (6 sigma), giving
F062-F158 = -1.11 +- 0.26 mag (base masks) and
-1.11 +- 0.297 mag (large masks).
Frozen pass threshold: colour >= +0.2 mag (no more than 0.5 mag bluer
than the conservative +0.7 mag old-population lower bound at z=0.6785).
Colour pass = False, fail = True.

### T7 Profile shape
Exponential-vs-flat fits to the nine baseline F158 excess bins (errors
from the eight ring controls): flat chi2 3.29, best
exponential chi2 0.669 with scale length
h = 310 arcsec; dChi2 2.62,
dBIC 0.424 (positive favours the exponential). Mean excess
0-50 arcsec 825 vs 180-290 arcsec 377
nJy/arcsec2, ratio 2.19. Frozen concentrated-profile
pass requires dBIC > 6, h < 150 arcsec and ratio > 2; flat-preferred fail
is dBIC < -6, h >= 250 arcsec or ratio < 1.5. Profile pass =
False, fail = True.

### T8 Detector-coordinate stacking
Per-tile median-subtracted surface brightness stacked in tile-pixel
coordinates (5x5 bins, primary F158): stacked bin range
-45.6 to 67.6 nJy/arcsec2
(contrast 113). For superpixels within
290 arcsec of 490, the five detector bins carrying the most
(SB - background) flux hold a fraction 0.298
of the summed inner flux over an area fraction
0.225 of inner superpixels (uniform would
be equal), and the correlation across the 25 bins between the stack and
the inner means is 0.754. A flat/scattered
signal anchored to tile/detector coordinates would show as a large stack
contrast with the inner flux concentrated in the high stack bins; the
numbers above are the frozen quantitative test (the full 5x5 tables are
attached). Wave-3 latent note: these are L3 coadds over multiple visits
per tile, not single exposures; no point source is claimed, so the
predecessor-exposure latent test does not apply (same scope as PR 784).

## Verdict

Frozen criteria (RULES.md): CONFIRMED requires baseline >3 sigma, every
mask/background variant >2.5 sigma and positive, every adequate F158
visit >2 sigma and positive (at least two adequate), <2.5% of far offsets
reaching the 490 value, colour pass, profile pass, and >=3/4 quadrants
positive. SYSTEMATIC requires any major variant <=0, or >=2 variants
below 2.5 sigma, or an adequate visit <=0, or colour fail, or
profile-flat fail, or >=10% of far offsets reaching the 490 value.
Measured against those criteria: major variants <=0: 0,
below 2.5 sigma: 1; adequate F158 visits:
1, visit_ok=False, adequate-visit-zero=True;
far-offset fraction 0.08; colour pass/fail =
False/True; profile pass/fail =
False/True; positive quadrants 3/4.
**Verdict: SYSTEMATIC.** fails the frozen confirmation criteria and meets the frozen SYSTEMATIC branch; it is not claimed as diffuse intracluster light and no ICL fraction is claimed.

## What was not checked

- NED (endpoint 404 on the path tried; recorded not checked above).
- F106: program 1049 has no F106 L3 coadds (inventory from the bucket key
  index), so no F106 colour test exists for this target.
- Diffraction-spike geometry beyond the bright2x and 60-arcsec exclusion
  variants; faint-galaxy halo leakage beyond the large-mask variant is
  bounded only by the offset controls.
- Native-pixel injections were not redone here (the wave-3 superpixel
  injection recovery, median ~1.5, is referenced in PR 784); sensitivity
  here is the measured offset/ring-control scatter.
- The two small-epoch visit tokens in F158 (01001001002001/2) cover 490
  with only 1-3 tiles within 800 arcsec and are inadequate mosaics; they
  are reported with coverage, not dropped silently.

## Reproduce

`run_all.sh` in the attached code bundle lists the commands in order:
inventory (headers only), tile building (range-fetched L3 data blocks,
superpixel caches deleted after analysis), frozen tests T1-T9, figure,
and this entry. Retained footprint in the working folder is the tables
bundle and logs only (caches removed).

Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products". Observed_by: Nancy Grace Roman Space Telescope WFI, commissioning program 1049 (COSMOS); data processed and served by the Roman Science Operations Center at STScI (MAST); cluster identity/redshift from SIMBAD via the Harvard mirror.
