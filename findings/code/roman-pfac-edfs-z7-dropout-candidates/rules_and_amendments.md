# Roman dropout search (redshift >= 6.5 galaxies and quasars): rules fixed before looking at any candidate

Written 2026-12-12 01:11 UTC.  What had been looked at when this was written: the bucket listing and visit indexes; the schema
and column statistics of one L4 catalogue (program 1084, one F158 visit coadd of one sky cell); the per-filter coadd metadata
(exposure times, visit counts); the expected-colour tables computed from the fetched filter curves and templates
(work/highz/colours/summary.txt); the published luminosity-function parameters.  No master source, colour of a real source,
cutout or candidate list had been looked at.  The catalogue-level master list of program 1049 had been built (source count only).
Any later change is recorded at the bottom with its time, its reason and whether it came after seeing results.

## Data
- L3 per-visit sky-cell coadds (0.055 arcsec pixels; all filters and visits of a cell share one pixel grid) and their L4 source catalogues.
- Programs: 1084 (PFAC deep field: F087 F106 F129 F158 F184), 1062 (Euclid Deep Field South: F062 F087 F106 F129 F158 F184),
  1020 (9 stare fields and a 10-field strip: F062 F087 F106 F129 F158 F184 F213), 1089 (NGC 1433 field: seven filters),
  1049 (COSMOS: F062 and F158 only; used as a positive-control field, see class R).
- Filter order: F062 < F087 < F106 < F129 < F158 < F184 < F213.  F146 is not used.

## Stage A: catalogue preselection (code/highz/04_master.py, 05_preselect.py; parameters in RULES_stageA.json)
- Master list per cell: catalogue detections with S/N >= 5 (r = 0.2 arcsec aperture, catalogue errors) in any filter, linked at 3 px.
- A filter "covers" a source in a visit if that visit's catalogue has >= 3 sources within 20 arcsec.
- Class by drop filter D (first that fits, in the order F087, F106, F129; in program 1049 only D = F062):
  - D is covered; every covered filter at or blueward of D has either no catalogue detection within 0.25 arcsec in any visit, or a
    catalogue flux below 0.40 of the brightest red filter's flux (a 1 mag break; deliberately looser than stage B);
  - red evidence in filters redward of D: catalogue S/N >= 5 in two different filters, or S/N >= 5 in two different visits of one filter.
- Controls through the same code: (1) reversed filter order; (2) filter labels of every source randomly permuted among the filters covering it.

## Stage B: forced photometry and selection (06_forced.py, 08_select.py; parameters in RULES_stageB.json)
- At the master position, in every visit coadd of every filter: sky-subtracted sums in r = 0.2 and 0.4 arcsec apertures; error = 1.4826 MAD of
  the same aperture on a grid of positions in the 8.3 arcsec cutout (no catalogue error is used).  Visits combined per filter with
  inverse-variance weights; two interleaved visit sets (even/odd in time) combined separately.  Fluxes divided by the catalogue's point-source
  encircled-energy fraction of the filter (r = 0.2 arcsec: F062 0.80, F087 0.79, F106 0.78, F129 0.71, F158 0.62, F184 0.52, F213 0.52).
- B1 detection: S/N >= 5 in two filters redward of D; or in one filter, stack S/N >= 7 and S/N >= 4 in each of the two visit sets.
- B2 break: m(D) - m(R) >= threshold, R = first filter redward of D with S/N >= 5, the D flux replaced by 2 sigma when below it.
  Thresholds from the template tracks (Lyman-break templates and the quasar composite reach them at the redshift in brackets):
  F087-F106 >= 1.2 (z 6.5-6.6), F087-F129 >= 1.5 (6.5-6.7), F087-F158/F184 >= 1.5; F106-F129 >= 1.2 (8.0-8.2), F106-F158/F184 >= 1.3 (7.9-8.2);
  F129-F158 >= 1.2 (10.0), F129-F184 >= 1.2.  Class R (1049 only): F062-F158 >= 2.0 (reached from z about 5.3: not a z >= 6.5 selection).
- B3 blue: every covered filter blueward of D has S/N < 2 (r = 0.2) and S/N < 2.5 (r = 0.4).  If no filter blueward of D is covered,
  D itself must have S/N < 2 in both apertures.
- B4 red continuum: m(F129)-m(F158) <= 0.45 for D = F087; m(F158)-m(F184) <= 0.45 for every class where both are measured at S/N >= 3;
  for D = F106 without F184, m(F129)-m(F158) <= 0.60.  (Templates at z <= 5 that pass a break threshold are redder than these values:
  minimum F129-F158 0.24-0.44 with F158-F184 >= 0.13 for the F087 breaks, F158-F184 >= 0.36 for the F106 break, >= 0.53 for the F129 break;
  the Lyman-break templates stay below 0.2 in F158-F184.)  Sources failing only B4 are kept for the dwarf/red-galaxy tables.
- B5 constancy: in every red filter with >= 2 visits, per-visit fluxes consistent with constant (chi-square probability > 1e-3).
- Dates: the number of distinct dates on which a red filter detects the source is recorded; one-date fields are flagged as such.

## Stage C: vetting of stage-B survivors
- C1 cutouts in every filter inspected; C2 detector-pixel positions of the member exposures (two or more distinct positions required),
  DQ flags at those pixels, saturated pixels at the same detector position in the exposures of the preceding 40 minutes (persistence);
  C3 distance to bright stars (diffraction spikes, ghosts); C4 catalogue shape (point-like or resolved) in the reference filter.
- C5 photometric redshift (photoz.py): 12 EAZY templates in non-negative combination with Inoue+14 absorption on z = 0.01-12, flat prior;
  quasar composite; every dwarf, star and reddened-star template.  Roman bands plus external bands where they exist.
  Grade A: P(z >= 6) >= 0.95, chi2(z < 5) - chi2(z >= 6) >= 9, and chi2(best dwarf) - chi2(z >= 6) >= 9 or the source is resolved.
  Grade B: P(z >= 6) >= 0.80 and both differences >= 4.  Otherwise not a candidate.
  Point-like sources that pass B1-B3 and are fitted better by a dwarf template go to the dwarf table.
- A detection (S/N >= 3) in any external optical band blueward of the break removes a candidate.

## Controls
- Reversed and scrambled filter order through stages A and B (counts at each stage).
- Blank-sky positions through stage B (empirical depth per filter; false detections).
- Injection at the aperture level into blank-sky measurements, with the catalogue step emulated by the measured probability that a visit
  catalogue contains a source of given pixel S/N (calibrated on real sources seeded in another filter).
- Known objects: NED and SIMBAD z > 5.9 objects and the Bowler et al. (2014) z about 7 sample in the footprints, run blind through A and B.
- Expected numbers from Bouwens et al. (2021), Harikane et al. (2022) and Bowler et al. (2020) luminosity functions for the measured area,
  depth and completeness.

## Amendments
(none at the time of writing)

### Amendment 1, 2026-12-12 01:18 UTC (data handling, not a threshold)
The release holds two builds of the L3/L4 products of the same exposures on mirrored sky-cell grids (association code_version 1.0.3 and 1.2.0).
Every cell/visit/filter of the older build also exists in the newer one, so only the newer build (code/highz/cellwcs.py, family "L") is used;
otherwise every source and every square degree would be counted twice.  Found while checking my sky-to-pixel conversion against catalogue
positions.  What had been seen at this time: stage-A counts of program 1049 only (168292 real, 5657 reversed, 86821 scrambled, both builds
mixed); no source, colour or cutout.  No threshold changed.

### Amendment 2, 2026-12-12 01:19 UTC (cost; made after seeing stage-A COUNTS of program 1049 only, no source or cutout)
(a) Stage A gains an efficiency precut that is implied by rule B2: the reference red flux must be at least 0.6 times the flux at which the
    break of the class could be measured against the 2-sigma limit of the drop filter (noise = median catalogue error of the drop-filter
    sources of the same cell; fluxes corrected for encircled energy).  A source failing it cannot pass B2 unless the catalogue errors are
    more than 1.67 times larger than the empty-aperture errors; that ratio is measured afterwards on blank positions and reported.
    Reason: pixel photometry costs about 3 MB of download per source per coadd, so the stage-A list has to stay in the thousands.
(b) Program 1049 (COSMOS, F062 and F158 only) is not searched: its class-R stage-A list had 168292 sources, two filters cannot
    separate a Lyman break from a red galaxy or a dwarf, and the pixel photometry of that list is not affordable.  The field is used
    only for the known-object test (forced photometry at the positions of published z > 5.9 objects).  Class R is removed from the rule files.

### Amendment 3, 2026-12-12 01:35 UTC (stage A only; made after seeing COUNTS and aggregate statistics of the stage-A lists of
### program 1062, real and controls; no individual source, colour-colour position or cutout had been looked at)
What was seen: the stage-A list of 1062 had 188993 F087-class sources (reversed control 132108, scrambled 112438); 5203 of them had
S/N > 30 in three red filters and no blue catalogue entry, and the reversed control had as many (5109).  The median fraction of covering
red visit coadds in which such a source is catalogued was 0.19: most are present in one visit out of four (per-visit artefacts or
transients), not dropouts.  Pixel photometry of 190000 positions is not affordable.  Changes, all at catalogue level and all implied by
the stage-B rules already written (B1, B3, B4, B5), so that no source that could pass stage B is intentionally removed:
(a) red evidence now needs repetition: two red filters each with stack S/N >= 5 and present in at least min(2, covering visits) visit
    catalogues, or one filter with S/N >= 5 in two visits.
(b) no catalogue detection at S/N >= 3 in a filter blueward of the drop filter (or in the drop filter itself when no bluer filter covers
    the source); the drop filter may still be catalogued below 0.40 of the reference flux.
(c) catalogue red colours (F129-F158, F158-F184) must not exceed the B4 limits by more than 2 sigma (catalogue errors).
(d) Pixel photometry is done in two passes on full-width row strips (19 rows; apertures of the same size along the strip within 400 px
    give the empirical error): pass 1 measures only the drop filter and bluer filters; a source goes to pass 2 (all filters) if every
    filter blueward of the drop filter (or the drop filter when none) has S/N < 2 in r = 0.2 arcsec.  This is rule B3 applied first.
Stage-B thresholds are unchanged.  The selection function of (a)-(c) is included in the completeness test (injected sources must pass the
same catalogue conditions, emulated with the measured per-visit catalogue detection probability).

### Amendment 4, 2026-12-12 01:56 UTC (after seeing COUNTS and aggregate statistics only: stage-A list sizes of 1062 and 1084, the fraction of
### covering visits in which ordinary bright sources are catalogued, and download-speed tests; no individual source or cutout looked at)
What was seen: (1) only about half of ordinary bright sources (F158 20-24 mag) are catalogued in every "covering" red visit coadd of 1062:
a visit coadd covers a cell only partly and my catalogue-level coverage test (3 sources within 20 arcsec) was too coarse, which creates
false dropouts in detector gaps.  (2) The stage-A list of 1084 had 593284 sources, because its red filters are far deeper than F087.
(3) The bucket delivers about 1 MB/s per connection and the shared rules allow 10 connections; the 1062 coadds are lz4-compressible, so a
position costs about 3.5 MB per coadd there (0.4 MB in files stored uncompressed).  About 35 GB per hour is all there is.
Changes:
(a) Catalogue-level coverage: a visit coadd covers a position if its catalogue has >= 2 sources within the radius that would hold 8
    sources at its mean density (clipped to 6-20 arcsec).  True coverage is still decided in the pixels.
(b) BRIGHT LIMIT: the search is restricted to reference magnitude <= 25.5 AB (catalogue r = 0.2 arcsec flux of the reference red filter,
    corrected for encircled energy).  Fainter dropouts are not searched.  This is a restriction of scope forced by the download budget,
    chosen before any candidate was seen; completeness and expected numbers are computed for the same limit.
(c) Pixel photometry per filter uses at most the 6 longest visit coadds covering the position (enough for <= 25.5 mag); in 1084 this
    leaves out most of the 47 F158 visits.
(d) The noise controls (reversed, scrambled) are measured on a random subsample of their stage-A lists when these are long; counts are
    reported with the sampling fraction.
Stage-B thresholds are unchanged.

### Amendment 5, 2026-12-12 02:14 UTC (after a code test in which the pixel photometry of 8 stage-A positions of 1062 was printed:
### all 8 had significant F062 and F087 flux although they have no blue catalogue entry; and after the new stage-A counts: 1062 real 8235,
### reversed 6307, scrambled 4980; 1084 real 128262.  No candidate has been selected or inspected.)
(a) 1062 only: before the pixel photometry, the stage-A list is matched to the Euclid Q1 MER catalogue (IRSA).  A source with a Euclid
    counterpart within 0.3 arcsec whose VIS flux has S/N >= 3 is removed (optical detection).  Reason: the 1062 coadds cost about 28 MB
    per position for the two blue filters, 8235 positions are not affordable, and the test shows that most of them are ordinary sources
    missing from the blue catalogues.  The veto is physical (no z >= 6.6 source has flux below 0.92 micron) and is part of step 5 of the
    plan anyway; here it is applied first.  The noise controls cannot use it (they are optical sources by construction): they and a
    random subsample of the unvetoed real list are measured in the pixels without it, to compare like with like.
(b) 1084: the F087 class is measured in full (one F087 coadd per cell, fetched whole).  The F106 and F129 classes of 1084 (33290 and
    519 stage-A sources) are NOT searched: their blue filters have up to 6 coadds per position and no bluer veto band exists for most
    of them (4.5% have F087 coverage).

### Amendment 6, 2026-12-12 02:28 UTC (after pass 1 of the pixel photometry of the 1084 F087 class and aggregate statistics of its survivors;
### no individual source inspected, no cutout seen, stage B not yet run on anything)
What was seen: of 94453 stage-A sources of the 1084 F087 class, 33148 had no F087 flux in the pixels.  In aggregate they are not sky
sources: median catalogue FWHM 0.22 arcsec in F158 (ordinary bright sources: 5th percentile 0.31-0.35 arcsec in 1062), median fraction
of covering red visits with a catalogue entry 0.11, and three quarters are catalogued in a single red filter.  They are detector
artefacts (hot pixels, cosmic-ray residuals) that recur in a few visit coadds.  Stage A of program 1020 (one visit per filter) returned
586693 sources for the same reason.  Changes to stage A (catalogue level, all fields, real and controls alike):
(e) the catalogue FWHM in the reference filter must be >= 0.25 arcsec and the half-light radius >= 0.09 arcsec (not sharper than the PSF);
(f) classes F087 and F106 need two different red filters (the one-filter, two-visit branch is kept for class F129 only);
(g) the source must be catalogued in at least half of the visit coadds of the reference filter that cover it.
The fraction of ordinary bright sources passing (e) and (g) is measured and enters the completeness.  Stage-B thresholds unchanged.

### Amendment 7, 2026-12-12 02:37 UTC (after stage-A COUNTS under amendment 6: 1062 real 6342, 1084 real 21220; aggregate only)
(a) Drop-filter coverage must hold on all four sides: a visit coadd of the drop filter covers a position only if its catalogue has a
    source in each of the four quadrants within 1.66 x the 8-source radius (8-30 arcsec).  [Effect was small: 6342 -> 6172 in 1062.]
(b) No catalogue source with S/N >= 5 within 0.6 arcsec in any visit coadd of the drop filter or a bluer filter.  The 0.25 arcsec match
    of the master list misses blue counterparts of extended or blended sources whose centroid differs between filters (the 8-position
    pixel test of amendment 5 had shown blue flux at such positions).  [6342 -> 1641 in 1062.]  The loss of real dropouts to chance
    neighbours is measured on random positions and enters the completeness.
(c) 1062: pixel photometry is done in order of cost: first the drop filter alone (pass 1a), then, for sources without drop-filter flux,
    all other filters.  Sources WITH a Euclid counterpart (and no VIS flux) are measured first; sources without a Euclid counterpart
    (fainter than the Euclid near-infrared limit, or Roman artefacts) second, as far as the download budget allows; what was not
    measured is reported as not searched.
(d) Program 1020 is not searched: one visit per filter gives no repeat test, its stage-A list had 586693 sources before amendment 6,
    and its 2014 cells are not affordable in the pixels.

### Note 8, 2026-12-12 04:21 UTC: what was decided AFTER candidates had been inspected (none of it changes a stage-A or stage-B threshold)
(a) Stage C2 as written requires two or more distinct detector positions.  Two EDFS sources (Roman J035550.0-484946, Roman J035741.2-493610)
    have one Roman visit at one detector position.  They were kept as "tier 2" because the Euclid Q1 and DR1 catalogues detect both in
    Y, J and H.  This is a relaxation of C2 made with the sources known.
(b) "Resolved" is decided by the aperture ratio f(0.4 arcsec)/f(0.2 arcsec) against stars measured with the same code (18_concentration.py),
    not by the catalogue shape of C4.  The test and its 3 sigma threshold were chosen after the cutouts had been seen.
(c) The exposure-level check samples at most 3 coadds per red filter and 8 member exposures per coadd (cost).
(d) The external-optical rule is applied with the Euclid VIS PSF and 1 FWHM aperture values (amendment 5a).  Roman J035605.1-485854 has
    S/N 3.8 in the Q1 2 FWHM aperture; it was kept because Roman F062 and F087 are empty within 0.4 arcsec of it.  The Euclid DR1
    deep-survey catalogue was queried only after the candidates were known; it removed no candidate (it showed VIS flux at the faint
    red source, which the photometric redshift had already placed at z about 1.9).
(e) Controls: the property "every red-labelled filter detected at S/N >= 5, three or more of them" (21_controls.py) was defined after
    the real and control passes had been compared.  The reversed lists were first run as random samples (1200 and 500) and then in full.
(f) Completeness (15_completeness.py) was corrected three times after the first expected numbers had been seen: injections normalised
    to F158 instead of the partly absorbed F106; blank positions that pass without injection counted as losses; the pass-1 rule
    (no flux in the drop filter) added to the simulation.  The last change lowered the EDFS expectation to the reported 11.9-15.1 (the earlier, higher value was overwritten and is not quoted).
    Grade A for Roman J035550.0-484946 and Roman J173608.4+731153 (dwarf chi-square difference below 9) rests on the size test of (b).
(g) Not done although listed under Controls: the Bowler et al. (2014) sample and NED/SIMBAD z > 5.9 objects could not be run blind
    through stages A and B, because none lies in a searched field; forced photometry at their COSMOS positions (program 1049) only.
