# muse_blueforced: follow-up to PR845 muse_bluecompact not-checked items (a)-(c)

## Rules frozen BEFORE new pixel, forced-photometry, or BCD-catalogue measurements

Written 2026-12-12 (see HANDOFF.md for the UTC timestamp recorded at launch).
What had been seen when this was written: AGENTS_COMMON.md; progress-muse.md
PR845 summary (roman-commissioning-blue-compact-source-search-limits, merged
2026-12-12); work/muse_bluecompact/HANDOFF.md and RULES.md (read-only, parent
rules frozen 2026-12-12 17:26 UTC in the parent); the parent staged entry
"What was not checked" list; parent catalogue-level tables
work/muse_bluecompact/point_tier.csv (175 rows: 1062=2, 1084=99, 1049=74),
candidates.csv (27 rows: 1062=2, 1084=4, 1049=21), calib.json, and the parent
pixel code code/muse_bluecompact/04_pixel.py plus code/highz/l3io.py
(read-only reuse). Inventory counts computed from those parent tables before
writing these rules (catalogue metadata only, no new pixel/forced/BCD result):
point-tier rows group to 111 unique positions at 1-arcsec rounding
(1062=2, 1084=63, 1049=46; 1049 duplicates are overlapping COSMOS cells);
parent primary rows group to 23 unique positions (1062=2, 1084=4, 1049=17);
the tentative 1062 source (RA 58.988976, Dec -48.994842) has ndet=ncov=3 in
every filter in the parent table. No L3 pixel of a point-tier source, no
forced measurement, and no BCD-catalogue answer had been examined.

Machine caps for this follow-up (task brief, stricter than AGENTS_COMMON):
at most 1 computing worker at a time; nice -n 19 ionice -c3;
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1
set in the shell and at the top of every script before numpy import; threads=1;
retained disk <20 GB in own folders; start a worker/batch only while the
1-minute load is <27 (checked immediately before each launch; if >=27, do not
launch). Own folders ONLY: code/muse_blueforced/, work/muse_blueforced/,
skydex/muse_blueforced/. Never edit muse_bluecompact, highz cache, or any
other agent folders. No git/PRs/publishing/submissions. Outside queries
read-only, generic User-Agent, sequential (<=4 concurrent per host).

## Scope: exactly the parent not-checked items (a)-(c), as scoped

Parent entry "What was not checked" items closed here, and only here:
(a) individual pixel checks of the point-like tier (parent: counted 175 rows
    2/99/74 by frozen rule B2b, locus-checked, not pixel-checked individually);
(b) forced photometry (parent: not done; sources never catalogued in a
    required filter cannot enter) at the tentative 1062 suspect and at parent
    primary passers in filters/epochs (visits) lacking catalogue detections;
(c) a dedicated blue-compact-dwarf (BCD) catalogue check as a separate service
    (parent: SIMBAD/NED/DESI/Skydex done, dedicated BCD lists not queried).
Everything else in the parent (funnel, controls C1/C2, primary pixel P1-P5,
known SIMBAD/NED checks) is taken as published input, not redone.

Latent (persistence) test: NOT applicable to any claim here, stated in
advance and repeated per object: the tentative suspect and every parent
primary passer are multi-date catalogue sources in the parent
(epochs_summary.csv: 1062 tentative 2 dates/3 visits per filter; 1084 passers
6-9 dates; 1049 passers 2 dates), and items (a)-(c) rest on multi-visit L3
coadds / catalogue services, not on a single date or visit set. No
single-date claim is made, so no predecessor-exposure latent test is run.

## (a) Point-like tier pixel checks (frozen subset = ALL unique positions, cap stated)

- Universe: work/muse_bluecompact/point_tier.csv rows (175). Deduplicate by
  (program, RA/Dec rounded to nearest 1 arcsec), keeping the first row in
  file order per unique position. Recorded inventory: 111 unique positions
  (2/63/46). CAP: all 111 unique positions are attempted; no position beyond
  these is added, and no unique position is dropped for convenience. A source
  whose needed coadd cannot be fetched after the l3io retries is recorded
  INCONCLUSIVE/no-data for that filter, not silently passed. Processing is
  grouped by (program, cell, visit, filter) so each L3 coadd is range-read
  once (code/highz/l3io l3io.read_array, in memory only, nothing retained);
  this grouping and a per-group stellar control are the only deviations from
  the parent 04_pixel.py measure() code, which is otherwise reused (same
  0.2/0.4 arcsec apertures, 1.4-2.2 arcsec sky annulus, centroid, wedge).
- Checked filters per program (parent P2 set): 1062: F062, F158, F184;
  1084: F087, F158, F184; 1049: F062, F158. Visit per (source, filter) =
  the visit of the highest catalogue aper02 S/N row within 4.5 px of the
  catalogue position in the cached L4 parquet (parent rule).
- Per (source, filter) measurements: f02, f04 (sky-subtracted aperture sums),
  growth = f04/f02, growth_star = growth of the brightest aper02 S/N>=30
  catalogue source in the same coadd at least 200 px from every target in
  the group (search top 20 by S/N; if none qualifies, the brightest
  qualifying source is searched in the full visit list), centroid offset
  from catalogue position (positive-pixel centroid within 0.30 arcsec),
  presence S/N = f02 / (annulus pixel std x sqrt(Npix in r=0.2 arcsec
  aperture)) with the annulus std from the same 1.4-2.2 arcsec annulus,
  spike wedge test toward the brightest catalogue neighbour within
  15 arcsec brighter than 50x the candidate (parent P3/P4 thresholds),
  close-bright-neighbour flag (parent P4: catalogue row within 1.2 arcsec
  and flux > candidate/6.3, excluding self), edge flag (parent P5).
- Frozen per-filter flags: present = presence S/N >= 5; centred =
  centroid offset <= 0.30 arcsec; R = growth/growth_star;
  spike_fail = wedge toward > 3x opposite wedge and toward > 0 (parent P3);
  neighbour_fail = any P4 neighbour.
- Frozen per-source classification (precedence top to bottom):
  1. ARTEFACT_OR_MISMATCH: absent (presence S/N < 5) in any checked filter,
     OR centroid offset > 0.30 arcsec in >=2 checked filters or > 0.60 arcsec
     in any one, OR spike_fail in any checked filter, OR neighbour_fail in
     F158. Individual failing flags are reported, so a neighbour-only flag
     is not hidden by the class name.
  2. EXTENDED_ANOMALY: present and centred in every checked filter, no
     spike_fail, no F158 neighbour_fail, and median R over checked filters
     >= 1.15 with R >= 1.15 in at least two checked filters (1049: both).
     These contradict their catalogue point-like tier in pixels; they are
     flagged for follow-up and are NOT promoted to galaxy/BCD candidates
     in this entry (no promotion rule is frozen here).
  3. POINTLIKE_CONFIRMED: present and centred in every checked filter, no
     spike_fail, no F158 neighbour_fail, and median R in [0.80, 1.15).
  4. INCONCLUSIVE: everything else (including median R < 0.80, a missing
     coadd/visit, or growth_star unavailable).
  Real-versus-control framing: the point-like tier is expected to be mostly
  POINTLIKE_CONFIRMED hot-star-locus sources; the extended-anomaly and
  artefact counts are reported per program. No source changes tier in the
  parent entry on the basis of this follow-up alone.

## (b) Forced photometry (frozen target/combo list and verdict ladder)

Forced photometry here means fixed-position aperture photometry on L3
per-visit/per-filter sky-cell coadds (range-read in memory, not retained),
at the catalogue RA/Dec, whether or not the L4 catalogue has a row there.
It is NOT L2 per-exposure photometry (stated limit).

- Covering combos: from work/highz/cat/<prog>/meta_*.csv, every
  (visit, filter) listed for the target cell. A combo is "catalogued" if
  the cached cell parquet has a row within 0.30 arcsec of the target in
  that visit/filter; otherwise it is "missing".
- Targets measured (frozen):
  * TENTATIVE_1062: RA 58.988976, Dec -48.994842, cell 057m50x58y65,
    program 1062 -- ALL covering combos (all filters/visits), because the
    parent table shows no missing combo and the cross-filter/epoch
    consistency of this suspect is the point of the test.
  * Other parent primary passers: the 22 other unique positions from
    candidates.csv (first row per 1-arcsec unique position) -- ONLY their
    missing combos. Catalogued combos for these are not re-measured.
  Per-object tables list every measured combo with catalogued/missing flag.
- Method per coadd (data + err arrays via l3io): sky = median of the
  1.4-2.2 arcsec annulus; f02 (r=0.2 arcsec) and f04 (r=0.4 arcsec)
  sky-subtracted sums; growth = f04/f02; centroid offset as in (a);
  flux error from the err array, sqrt(sum(err^2)) over aperture pixels,
  plus the sky-annulus error in quadrature, scaled by the same per-coadd
  calibration factor as the flux. Per-coadd calibration: robust median of
  catalogue aper02_flux / raw f02 for up to 20 bright (aper02 S/N>=30),
  isolated (>2 arcsec from target and from each other) catalogue sources
  in that visit/filter, measured with the identical aperture code; forced
  fluxes are then in catalogue aper02 nJy units, and EE-corrected colours
  use the parent EE fractions (F062 0.80, F087 0.79, F106 0.78, F129 0.71,
  F158 0.62, F184 0.52). S/N = f02 / sigma_f02. Stellar growth control per
  coadd as in (a) (brightest S/N>=30 source >=200 px from targets).
- Controls (frozen, reported as rates): in every forced coadd, (i) 20
  random positions (seed 20261212; uniform in the cell interior >=100 px
  from edges, >2 arcsec from every catalogue source in that visit/filter
  and >2 arcsec from the target), and (ii) 4 cardinal offsets at +-3 arcsec
  from the target (flagged contaminated if a catalogue source lies within
  1.5 arcsec of the offset position). False-detection rate = fraction of
  random controls with S/N >= 5 (also reported at >=3) in f02; offset
  controls are reported separately (they probe neighbour wings, not pure
  noise, and are expected to be worse).
- Frozen verdict for TENTATIVE_1062 (ladder, conservative default):
  * FORCED_CONSISTENT: in each of the six filters, at least one covering
    visit with S/N >= 5, median S/N >= 3 over visits, at least 50% of
    visits with S/N >= 3, AND the median forced EE-corrected colour for
    each required pair (F062-F158, F106-F158, F158-F184) within 0.30 mag
    of the parent catalogue colour. Morphology note: median R (growth
    ratio to the per-coadd star) over all measured visits/filters is
    reported; R >= 1.15 is "broader than stellar", R < 1.15 "point-like".
  * FORCED_INCONSISTENT: any filter fails the detection part, or any
    required-pair median forced colour differs from catalogue by >0.30 mag.
  * FINAL VERDICT (frozen now, per brief): FORCED_CONSISTENT plus
    broader-than-stellar morphology plus no BCD-catalogue match (item c)
    = still "tentative suspect" only. This follow-up does NOT claim a
    blue-compact dwarf, a galaxy class, or a redshift for this source
    under any outcome, because there is no spectroscopy and the parent
    visual core is point-like; a hot star blended with a neighbour is not
    excluded by forced photometry. FORCED_INCONSISTENT (or absence in
    >=2 filters median) downgrades it to "unconfirmed". A BCD-catalogue
    match within 10 arcsec (item c) would make it "known BCD-catalogue
    object", reported as such, still not a new claim.
- For other parent passers, forced results are reported per missing combo
  (S/N, flux, growth) with no re-ranking of the parent verdicts.

## (c) Dedicated BCD catalogue check (frozen discovery + canary method)

Goal: find at least one accessible dedicated blue-compact-dwarf / blue
compact galaxy catalogue as a separate service, or record with attempts
that none was accessible. Two read-only paths, generic User-Agent,
sequential, query date recorded:

- Path S (SIMBAD TAP, https://simbad.harvard.edu/simbad/sim-tap/sync):
  canary first -- cone on the known BCD I Zw 18 (RA 143.543, Dec +55.862,
  approximate; the canary is the object-type/identity returned, and a
  0.1-degree cone is used so a small ephemeris-type offset cannot void it)
  must return I Zw 18 (or a name containing "I Zw 18"/"IZw 18") before any
  empty SIMBAD answer is trusted. Then: (S1) object-type census query for
  BCD-type objects (otype/otype_txt containing the SIMBAD blue-compact
  type codes as returned by the canary row; the exact type strings are
  taken from the canary/README columns, not guessed in advance of the
  query) with a count; (S2) cone searches at 10 arcsec radius for every
  target in the frozen target list below, restricted to BCD-type rows
  where the type column allows it, nearest match reported.
- Path V (VizieR TAP, https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync):
  canary first -- TAP_SCHEMA discovery queries for tables whose name or
  description matches BCD / blue-compact / compact-dwarf patterns (exact
  LIKE patterns and every table tried are logged), plus a sanity query
  (count of rows in TAP_SCHEMA.tables). A candidate VizieR catalogue table
  is trusted only if a canary cone/box query around I Zw 18 (same
  coordinates as Path S) through that table returns a row at that position
  (within 10 arcsec) identified as I Zw 18 / a BCD. If a table passes,
  query it by bounding boxes covering the three program fields
  (1062: RA 57-61, Dec -51..-47; 1084: RA 262-268, Dec 71-75;
  1049: RA 148-153, Dec 0..4) and cross-match locally at 10 arcsec.
  If no table passes the canary, Path V is recorded NOT ACCESSIBLE with
  the attempts logged; no empty result from Path V is then trusted.
- Frozen target list for (c): TENTATIVE_1062; the 22 other unique parent
  primary positions; and every (a) EXTENDED_ANOMALY point-tier position.
  (POINTLIKE_CONFIRMED point-tier positions are not BCD targets: a BCD
  match for a pixel-confirmed point source would be a catalogue
  coincidence to report only if found by the field-box cross-match, which
  is reported for all point-tier unique positions when Path V succeeds.)
  Match radius 10 arcsec (parent radius); nearest match <=2 arcsec flagged
  as counterpart. "No match" means no match in the actually-canaried
  BCD service(s) within 10 arcsec, never "certified new".
- Also run (cheap, already-proven path): Skydex match.py (no rebuild) on
  TENTATIVE_1062 and on any EXTENDED_ANOMALY positions, radius 10 arcsec,
  as a novelty-first check that these positions are not already in another
  entry. Parent already ran this for primary passers; the new positions
  here are only the (a) anomalies.

## Drafting and staging (frozen)

Standalone limits-style entry in skydex/muse_blueforced/ (own folder),
claim_type null-result unless the frozen verdict ladder produces a
tentative-suspect statement (still null-result framing: no new population
claimed). Credit: Muse Ember 1.1 only (discoverer/found_by/measured_by as
in the audited parent entry), per the brief for this wave ("house Muse
Ember 1.1 credit") -- this supersedes the three-name wording in
AGENTS_COMMON.md for this draft, as the coordinator did for PR845.
Staging script with the if-grep-then-exit-1 leftover-path test proven by a
planted bad file in a scratch dry run; offline validator
scripts/check_finding.py --offline in a scratch copy of skydex_repo;
<=95 files, <4 MB total, <=500 KB per file, <=150 KB per cutout/figure,
short_description <=120 chars. Per-object tables for the point-tier
unique positions and for all forced targets are deliverables in
work/muse_blueforced/ whether or not every row fits in the staged entry.
HANDOFF.md in work/muse_blueforced/ kept current, including every failure
and not-checked item with reasons and query dates.

## Amendments
Amendment 1 below. Any amendment after this freeze is dated, states what had been
seen, and does not change a threshold above to suit an outcome.

## Amendment 1, 2026-12-12 (after the 1062 forced diagnostic; no threshold change)
What had been seen: the first 1062 forced run (02_forced.py, program 1062 only)
showed six tentative combos (visit 02001001001002 in every filter) and all six
missing combos of the other 1062 passer with f02_raw exactly 0, e02 NaN, and an
all-NaN sky annulus: those L3 coadds exist for the cell but do not cover the
target pixel (stamp all-NaN). A six-coadd diagnostic (02b_diag.py) confirmed
the per-coadd calibration (bright-star catalogue/pixel ratios 0.97-1.00 at the
geometric factor ~71) and that at per-filter catalogue centroids pixel aperture
sums reproduce catalogue aper02 fluxes, while at the fixed stacked position
the red-filter sums are up to ~2x the catalogue-placement sums.
Amendment (clarification only): a forced combo whose aperture stamp has a
non-finite sky (all-NaN annulus) is recorded coverage_none=True and excluded
from per-filter visit fractions, medians, and the morphology median; a filter
with only coverage_none combos has no forced measurement. No detection,
colour (0.30 mag), or morphology (1.15) threshold is changed. The 1062 forced
batch was rerun with this flag before any 1084/1049 forced batch was launched.

## Amendment 2, 2026-12-12 (BCD canary coordinate fix; before any target BCD query)
What had been seen: run 1 of 03_bcd.py used I Zw 18 at (143.543, +55.862); its
0.1-degree SIMBAD cone returned 9 rows with no I Zw 18 name (nearest a QSO at
64.7 arcsec), so the canary was invalid and no BCD-type target cone was run.
The correct I Zw 18 position is RA 143.510, Dec +55.241 (Mrk 116 complex); a
cone there returns I Zw 18 sub-objects ([CWS2005] I Zw 18 NW-A/B/C,
NAME Zwicky Flare) with main-object SIMBAD type EmG for Mrk 116B. Amendment:
the canary centre is corrected to (143.510, +55.241) and the canary passes
only if a returned name contains I Zw 18. No target BCD answer had been seen
when this was fixed, and no radius or verdict rule changes. VizieR attempts
were additionally extended to the classic mirror interface
(vizier.cfa.harvard.edu, vizier.idia.ac.za) after tapvizier.cds.unistra.fr
timed out from kurn on both https and http, with and without -4; a Gaia
I/355 control query failed on the mirrors with the same backend error as the
BCD source query, which is recorded in the BCD log.
