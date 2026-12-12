# muse_redcompact: extremely red compact point sources in Roman deep fields
## Rules frozen BEFORE looking at red-source counts

Written 2026-12-12 11:36 UTC (before any red colour, candidate count, or cutout
of a red source was examined). What had been looked at when this was written:
AGENTS_COMMON.md; progress.md sections 2, 3, 7; progress-muse.md (wave-2
amendment: this agent capped at 1 worker, raised to 2 on 2026-12-12 by
coordinator amendment, load<26 gate per launch unchanged);
work/highz/HANDOFF.md and work/highz/RULES_2026-12-12.md (boundary, below);
the schema/column list and cached-catalogue metadata of programs 1062, 1084,
1049 (data/index/keys.tsv and work/highz/cat/<prog>/meta_*.csv); and, for
*calibration of the point-source definition only* (no colour selection), the
r50/FWHM/sharpness percentiles of bright (aper02 S/N > 30) sources in one
mid-list cached cell per program, split by is_extended. No red-source count,
colour-colour position, or candidate cutout had been looked at.
Amendments below are dated; changes after unblinding say so.

## Boundary with the paused high-redshift search (work/highz/HANDOFF.md)

- Highz (paused, HANDOFF.md sections 1-2): bright z >= 6.5 *dropouts* --
  sources *absent* in blue filters (F087/F106/F129 classes) and detected redward
  of a Lyman break, ultimately mostly *extended/resolved* galaxy candidates
  (published PR 627, roman-pfac-edfs-z7-dropout-candidates, 10 candidates).
  Its selection requires blue non-detection and caps red colours
  (rule B4: F158-F184 <= 0.45), i.e. it actively *rejects* extremely red
  continua. Its outstanding work is grism/prism tests of those dropouts.
- This search: sources *detected* in the red filters (F158, F184 where present)
  whose flux *rises steeply to the red* (large positive F158-F184 and
  F106/F129-F158), and *compact/point-like* by L4 shape measures. No blue
  non-detection is required (a "V-shaped" little-red-dot analogue may have
  blue flux); no redshift is claimed; classes are tentative from colours only.
- Overlap handling: any source that is also a published highz candidate is
  flagged as such (it would have to fail highz rule B4 to enter here, so
  overlap is expected to be nil, but it is checked). Cached catalogues in
  work/highz/cat/ are read-only inputs copied/referenced, never edited.

## Data and filters available per program (from schema/keys.tsv and cached meta)

L3 per-visit sky-cell coadds and their L4 catalogues, cached read-only in
work/highz/cat/<prog>/<cell>.parquet (all visits/filters of a cell concatenated;
columns include ra, dec, x_centroid, y_centroid, semimajor/minor, fwhm,
ellipticity, nn_distance, sharpness, fluxfrac_radius_50, aper01/02/04/08 fluxes
and errors, psf_flux/err, kron_flux, psf_gof, is_extended, warning/image/psf
flags, visit, filt). Fluxes in nJy; AB mag = 31.4 - 2.5 log10(flux_nJy).
These cached cells cover only the newer build (family L) used by highz; that
is the sample definition here too (no rebuild, no re-download of catalogues).

- 1062 (EDFS): 351 cells; filters f062 f087 f106 f129 f158 f184 (NO f213);
  8 visits per filter in meta; exposure ~613 s (f184 ~816 s).
- 1084 (PFAC): 940 cells; filters f087 f106 f129 f158 f184 (NO f062, NO f213);
  visits in meta: f087 1, f106 15, f129 7, f158 49, f184 12; exposure ~294 s
  (f087 ~1260 s).
- 1049 (COSMOS): 398 cells; filters f062 f158 ONLY (no f106/f129/f184/f213);
  4 visits per filter in meta; exposure ~106 s. Red leverage is limited to the
  single colour F062-F158: 1049 results are a weaker, single-colour test and
  are reported separately, never pooled with the three-colour fields.

No F213 exists in any of the three programs (keys.tsv / meta). F184 is the
reddest available lever in 1062/1084. Pivot wavelengths used for colour
justification: F062 0.62, F087 0.87, F106 1.06, F129 1.29, F158 1.58,
F184 1.84, F213 2.13 um.

Aperture colours use aper02 (r=0.2 arcsec) fluxes divided by the point-source
encircled-energy fractions already measured for this release
(work/highz/ee_fractions.json, r=0.2 arcsec values reused read-only:
F062 0.80, F087 0.79, F106 0.78, F129 0.71, F158 0.62, F184 0.52). Colour
errors propagate the catalogue aper02 errors (EE correction is a per-filter
constant, error scales likewise).

## Merged multi-filter point-source sample (built identically for real + controls)

Per sky cell, detections in all filters/visits are linked friends-of-friends
at 3 px in the shared cell pixel grid (0.055 arcsec/px), seeds aper02 S/N >= 5,
exactly as in highz 04_master.py logic (re-implemented in
code/muse_redcompact/01_build.py, reading copies of the cached parquets; the
highz files are not edited). Only sources >=100 px from the cell edge are kept
(detector/cell-edge exclusion). Per filter and source: inverse-variance stacked
aper02 flux/error over visits with a detection within 4.5 px, number of covering
visits (catalogue-density proxy), number of detections, number with S/N>=5,
first/last covering-visit dates (from meta t_mean), median sharpness, median
fluxfrac_radius_50 (r50), median fwhm, is_extended fraction, image/psf flags,
and nearest-neighbour distance computed from the stacked source positions in
the same cell/filter stack.

Stacking is over catalogue detections only (no forced photometry); a source
must be catalogued in the red filters (below), so non-detections in blue
filters enter only through the colour cuts that require them.

## Frozen selection (candidate threshold)

All of the following, per source, using stacked aper02 (EE-corrected) fluxes.
Magnitudes AB from nJy as above.

R0 Coverage/detection: stacked S/N >= 8 in F158 AND (for 1062/1084) stacked
   S/N >= 8 in F184. For 1049: stacked S/N >= 8 in F158.
R1 Magnitude range: 19.0 <= m(F158) <= 26.0 (bright end excludes saturated /
   bright-star artefacts; faint end is where S/N>=8 stacked cuts bite).
R2 Point-like (reference filter F158, medians over its detections):
   - sharpness median in [0.30, 1.30] (the stellar window used by the pm
     search, code/pm/03_roman_master.py:80);
   - is_extended median fraction < 0.5 in F158;
   - r50 AND fwhm each within [0.5, 1.6] x the per-(program,filter) median of
     bright (S/N>30) is_extended==0 detections (calibration constants computed
     by the pipeline from all bright sources before any colour cut; the
     factor window rejects both single-pixel spikes, which are too sharp,
     and resolved galaxies, which are too broad);
   - psf_flags median in {0,1} for F158 detections (recorded; image_flags
     including OTHER_BAD_PIXEL are NOT used as a rejection, per the lesson
     in AGENTS_COMMON.md that it cost 4 of 5 known transients).
R3 Repeatability: detections (any S/N catalogue row within 4.5 px) in >=2
   distinct visits in F158, or >=2 distinct visits in F184 (1062/1084);
   for 1049 >=2 distinct visits in F158. Distinct visit *dates* (MJD from
   meta) are recorded per candidate; single-date sources get the latent
   test (below) regardless.
R4 Artefact catalogue cuts:
   - >=100 px from cell edge (sample definition above);
   - nearest stacked neighbour in the same cell (F158 stack) >= 1.2 arcsec
     away (blend exclusion at catalogue level; pixel check re-examines);
   - > 5 arcsec from any stacked source with m(F158) <= 18.5 in the same cell
     (bright-star diffraction-spike/ghost zone, catalogue level; pixel check
     re-examines spike alignment).
R5 Redness (frozen candidate threshold):
   - 1062/1084 primary: m(F158)-m(F184) >= 0.80 mag, AND
     [m(F129)-m(F158) >= 0.50 if F129 stacked S/N >= 5, else
      m(F106)-m(F158) >= 0.80 if F106 stacked S/N >= 5].
     Colour significance: each required colour >= 3 sigma from its error.
   - 1049 (single-colour field): m(F062)-m(F158) >= 2.0 mag, >= 3 sigma,
     with F062 stacked S/N >= 3 OR a catalogue non-detection treated only as
     "no F062 catalogue row within 4.5 px in any covering visit" (the colour
     then uses the stacked F062 flux if a row exists; sources with no F062
     row at all are NOT promoted -- 1049 candidates require an actual F062
     stacked flux measurement, however faint, so the colour is measured,
     not a limit).
Physical justification (fixed before counts): a normal stellar/galaxy SED has
F158-F184 within about -0.3..+0.3 mag (hot stars negative in AB; even
2500 K blackbodies and typical z~2 dusty galaxies stay below ~0.5); late-M/L
dwarfs reach F106-F158 ~1 but F158-F184 only ~0.3-0.6. Reaching
F158-F184 >= 0.80 *together with* F129-F158 >= 0.50 (a factor >=2.1 and >=1.6
flux rise across adjacent bands, sustained over 1.29->1.84 um) requires a
steeply rising red continuum (heavy obscuration and/or a red optical AGN
continuum, the little-red-dot colour signature translated to Roman bands) or
an extreme cool dwarf; reddening alone cannot do it for field stars
(E(F158-F184) ~ 0.04 x Av for a standard R_V=3.1 law scaled to these pivots,
so Av ~ 20 would be needed). Thresholds are deliberately at the extreme tail:
near-miss counts at looser colours (F158-F184 >= 0.60) are reported for
sensitivity but do NOT create candidates.

## Controls (frozen; reported alongside real counts at every cut)

C1 Colour-shuffled: within each (program, cell), the vector of non-F158 stacked
   fluxes (F106, F129, F184, F062 where present, with their errors) is permuted
   as a block among sources that have F158 and all required colours measured;
   all cuts R0-R5 re-applied. 20 realisations, seed 20261212. This destroys the
   association between a source's F158 flux/pointness and its red colours while
   preserving the colour distribution and selection machinery.
C2 Blue mirror: signs reversed (m(F184)-m(F158) >= 0.80 and the mirror of the
   second colour), all other cuts identical, on the real sample.
C3 Reddened-star locus (simple stated Galactic model): blackbody AB colours at
   Roman pivot wavelengths for T = 2000, 2500, 3000, 4000, 6000, 10000 K
   (Planck f_nu at pivots, no atmosphere), plus the same reddened by Av = 1, 3
   with A_lambda = Av (lambda/0.55um)^-1.7 normalised shapes. Reported as
   locus points in colour-colour space; sources on/near the 2000-3000 K locus
   are flagged "cool-dwarf locus" (tentative class), not removed silently.
No injection-recovery is promised beyond C1/C2/C3: the selection is a
catalogue-level colour+shape cut on already-catalogued sources; completeness
is *not* claimed (stated as a limit, with near-miss counts).

## Pixel verification (ALL sources passing R0-R5; needed L3 cells only, deleted after)

For every frozen-cut passer, fetch the L3 coadd(s) of its cell in F158 and
F184 (and F106/F129 where the colour used them; F062+F158 for 1049) from the
public bucket (Roman <=10 concurrent), make cutouts, measure, then delete the
downloaded cells after the measurements/figures are saved.
Pass requires ALL of:
 P1 compact and centred: cutout peak within 0.15 arcsec of the catalogue
    position and the source profile consistent with the PSF (no extended
    plateau/halo at >3 sigma in an annulus 0.4-1.0 arcsec);
 P2 present at the same sky position (within 0.2 arcsec) in both red filters
    (F158 and F184; F062 and F158 for 1049);
 P3 no diffraction-spike alignment: no bright (m <= 18.5) source within
    15 arcsec whose spike position angle (from the cutout geometry) passes
    within 0.2 arcsec of the candidate, and no linear spike-like feature
    through the candidate in the cutout;
 P4 no contaminating neighbour within 1.2 arcsec in the cutout brighter than
    2 mag below the candidate (catalogue cut R4 re-checked in pixels);
 P5 not on a detector/cell edge, gap, or flagged bad region in the cutout.
Fail on any of P1-P5 => artefact/contaminant, reported with reason.
Multi-epoch: per-visit stacked fluxes from the catalogue build give the
visit-to-visit scatter; variability (chi2 vs constant) is computed and
reported (variability would support an AGN interpretation; constancy does
not exclude one). Epochs used = the distinct visit dates in the meta for the
candidate's cell/filters, stated per candidate.

## Latent-image test

Any candidate resting on a single date (all its red-filter detections on one
MJD day) or a single visit set must pass the predecessor-exposure test:
reference implementation code/transients2/21_latent_check.py (read-only reuse;
same detector+pixel in the preceding 1-2 exposures on that detector, looking
for a saturated/very bright star). Applied/adapted per candidate; outcome
stated in the entry and here. Candidates with >=2 distinct dates in red
filters are stated as multi-date (test not applicable, epochs listed).

## Known-object checks

- Skydex index via code/skydex/match.py only (no rebuild): cone per candidate.
- SIMBAD via Harvard TAP (https://simbad.harvard.edu/simbad/sim-tap/sync) and
  NED TAP, read-only, generic User-Agent, <=4 concurrent per host. Each path
  first confirmed with a must-return control (a known object at a known
  position: SIMBAD cone on 3C 273 must return it; NED cone likewise).
  Failures recorded as "not checked" with reason and query date.
- Milliquas-style lists: only if queryable read-only in one TAP cone query;
  otherwise recorded as not checked. No multi-host scraping.
Matches within 2 arcsec to a known red AGN / dust-obscured galaxy / cool dwarf
are flagged "known" and not claimed as new.

## Drafting

If >=1 candidate passes R0-R5 + P1-P5 + latent (where applicable) and is not
known, draft in skydex/muse_redcompact/ (staging script with the
`if grep ...; then exit 1; fi` leftover-path test proven by a planted bad file
in a scratch dry run; offline validator; <=95 files, <4 MB total, <=500 KB per
file, <=150 KB per cutout, short_description <= 120 chars; default three-name
credit per AGENTS_COMMON.md). If none passes pixel verification, draft a
scoped limits-style entry only if the coordinator's usual format fits; otherwise
report none and let the coordinator decide. No redshift is claimed for any
candidate: colours only, classes tentative. No second line/continuum evidence
is asserted.

## Amendments

### Amendment 2, 2026-12-12 (AFTER seeing partial-run counts for 1062+1049; scope of pixel checks in 1049 only)
What was seen (partial run of the frozen code on finished samples 1062+1049,
before 1084 was built): 1062 real final = 1, colour-shuffle mean 1.75 +- 1.59,
blue mirror = 1. 1049 real final = 3418, colour-shuffle mean 7437.8 +- 38.6,
blue mirror = 1. The 1049 single-colour cut therefore does not isolate a
distinct population (real < shuffle), and pixel-checking all 3418 passers in
L3 (two coadds each) is not feasible within this search's budget. Amendment:
1062 and 1084 passers are pixel-checked ALL, as frozen. For 1049, pixel checks
are run on a stated exploratory subset -- the 24 passers with the largest
F062-F158 colour significance (colour/error) among those with stacked
F158 S/N >= 20 -- and the truncation is reported as such (precedent: the
binaries search's ranked pixel subset). No 1049 source is promoted on the
population evidence alone (real < shuffle); any subset passer is reported as
exploratory, for the coordinator to judge. Frozen thresholds are unchanged.

### Amendment 1, 2026-12-12 (before any selection run; implementation detail, no threshold change)
The R2 calibration constants (per-(program,filter) median r50/fwhm of bright
point-like sources) are computed at stacked-source level: sources with stacked
aper02 S/N >= 30 and median is_extended < 0.5 in that filter, median of their
per-source median r50/fwhm. This is the same bright point-like population as
the detection-level wording above, computed from the built sample. No red
count had been seen when this was recorded.
