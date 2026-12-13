# muse_romanredorphan — frozen rules

Date frozen: 2026-12-13, AFTER 00_stepzero.py aggregates (colour percentiles
only; no Gaia matching, no orphan look) and BEFORE 01_lmc_gaia_query.py /
02_match_select.py. Thresholds below are the step-zero percentiles verbatim
(stepzero_aggregates.csv), formula fixed here: red gate = p99, blue gate = p1
of the primary colour in the faint parent of the same field.
Worker cap: 1 computing worker, load <27 to start / never >=32, re-checked
per launch; nice -n 19 ionice -c3; thread vars =1 before numpy.
Folders ONLY: code/muse_romanredorphan/, work/muse_romanredorphan/,
skydex/muse_romanredorphan/. No git/PRs/publishing.

## Novelty / remainder statement (checked on disk before freeze)
muse_gaiaorphans (PR825) = BRIGHT point-like F158<=20.0, deep fields only,
Gaia DR3 only. muse_gaia4new = same bright samples, DR4-new matches.
This search is the disjoint remainder: FAINT tier 20<F158<=23, extreme
colours, NO DR3 AND NO DR4 counterpart, deep fields + LMC 1006/1018 cone.
Bright (<=20) objects are excluded by the parent mag cut.

## Parent cuts (frozen; identical construction to step-zero parents)
- 1049/1062 (pm roman_master.parquet, read-only): ext<=0.5, sharp in
  [0.5,1.1], sn_f158>=10, 20.0<mag_f158<=23.0, nep>=2, finite position.
  Parents: 1049 n=5,144; 1062 n=3,413.
- 1084 (L3 sky-cell cats work/highz/cat/1084, read-only; 0.6arcsec FoF
  clusters on F158, flux pre-cut AB<=23.5): ext<=0.5, ell<=0.5, sharpness
  in [0.3,1.3], median sn_f158>=10, 20<mag_f158<=23, nvis>=2.
  Parent n=9,140. Filters present: f087/f106/f129/f158/f184 (no F062).
- LMC (muse_lmcbe 1006 pointing 01001001/047 8-filter matched sample,
  read-only reuse; 1018 is F146-only, colours are the 1006 epoch):
  in1018=True, sharp_f146 in [0.3,1.3], ext_f146<0.5, sn_f158>=10,
  sn_f146>=10, 20<mag_f158<=23. Parent n=734,368.
No rejection on image_flags (incl. OTHER_BAD_PIXEL).

## Colour gates (frozen from step-zero p99/p1 of primary colour)
Primary colour: 1049 F062-F158; 1062, 1084, LMC F106-F184.
- 1049: red >= 3.6684 (p99, n=4,607 measured), blue <= -0.1807 (p1)
- 1062: red >= 1.3268 (p99, n=3,409), blue <= -0.4754 (p1)
- 1084: red >= 1.0927 (p99, n=7,822), blue <= -0.5035 (p1)
- LMC:  red >= 0.6861 (p99, n=582,309), blue <= -1.0094 (p1)
Secondary colours (F062-F158, F106-F158, F158-F184) are recorded per object
but do not select. thresholds.json mirrors these numbers exactly.

## Gaia matching (frozen)
Releases: Gaia DR3 (ref_epoch 2016.0) AND Gaia DR4 (ref_epoch 2017.5),
gaiadr3.gaia_source / gaiadr4.gaia_source via ESA TAP.
- Deep fields: cached cone/box rows reused read-only (DR3:
  work/muse_gaiaorphans/gaia/; DR4: work/muse_gaia4new/gaia/gaia4_*.csv,
  whose must-return controls passed; provenance stated in entry).
- LMC: fresh CIRCLE-cone tiles queried in 01_lmc_gaia_query.py, with
  Sirius-field 0.1deg + 2arcsec round-trip canaries on BOTH tables before
  any tile is trusted; failures recorded, empties not trusted if canary fails.
Propagation: Gaia sources with pmra/pmdec propagated from ref_epoch to the
field-median Roman epoch (1049/1062 per-source mjd median; 1084 fallback
MJD 61340; LMC 2026.86). Two-parameter sources at catalogue position.
- Primary match: propagated (or catalogue, 2-param) within 1.0 arcsec.
- Extended tier: catalogue neighbour 1.0-5.0 arcsec in either release.
- CLEAN ORPHAN: no primary match in EITHER release AND no catalogue
  neighbour <=5 arcsec in EITHER release.
Controls (frozen): all parents shifted +-60 arcsec (E/W/N/S), identical
matching; clean-orphan fractions real vs shifted per field x mag bin
(20-21/21-22/22-23) x colour stratum (red/blue/none).

## Predicted G (frozen)
Per field, DR4-matched (primary tier) faint parents calibrate
(G - F158) vs primary colour (20 quantile bins, >=20/bin medians,
interpolated/extrapolated linearly). pred_G = F158 + offset(colour).
EXPECTED-BELOW-GAIA threshold: pred_G >= 21.5 (gaiaorphans A2 precedent).

## Finalist cap (frozen)
Clean orphans with extreme primary colour; ranked brightest mag_f158 first
(ties by ra,dec); top 5 per (field-group x red/blue): 1049/1062/1084/LMC x
2 = at most 40 finalists. Pixel-vet ALL finalists. No other object is
given a per-object verdict; bulk counts/controls are reported as counts.

## Pixel vetting (frozen)
- Deep: L3 coadd stamps, F158 + blue filter (F062 1049/1062, F106 1084),
  up to 2 visits/filter, range reads. PASS (deep metrics): >=2 panels,
  median centred-peak fraction >=0.5, median peak offset <=2 px. Montages
  viewed; metrics + viewing agree or the stricter (FAIL) outcome stands.
- LMC: program-1006 L2 cal cutouts F062/F158/F184/F213; PASS = every
  filter peak S/N>=5 in central 7x7px, peak <=3px from centre, catalogue
  match <1arcsec (muse_lmcbe criteria).
- Latent: deep parents require >=2 epochs; any finalist resting on a
  single visit/date would need the predecessor-pixel test -- none by
  construction in deep parents (nep/nvis>=2). LMC adapted test: catalogued
  S/N>=5 in the earliest filter exposure on its detector (1006 sequence);
  outcome recorded per finalist. Full predecessor-pixel test NOT run;
  stated as not checked in the entry.

## Catalogue disposition (frozen)
Fresh 2arcsec cones per finalist: SIMBAD (Harvard TAP mirror first,
cfa fallback; ESA SIMBAD TAP canary attempted and recorded honestly),
NED TAP, VizieR TAP II/246/out (2MASS). Canaries: SIMBAD Abell 3128
600arcsec cone; NED NGC 1316 cone; VizieR Sirius-field cone. A failed
canary => NOT_CHECKED for that service, never inferred from empties.
Skydex: code/skydex/match.py --csv at 10arcsec on the existing index
(version recorded); <2arcsec hit = known-skydex disposition.

## Verdict hierarchy (frozen, applied in order)
1 KNOWN-SIMBAD (SIMBAD <2as hit)
2 KNOWN-SKYDEX (Skydex <2as hit)
3 ARTEFACT-PIXEL-FAIL (pixel FAIL)
4 UNKNOWN-PIXEL-NOT-VERIFIED (pixel NO_PANEL/NO_CELL/not rendered)
5 EXPECTED-BELOW-GAIA (pixel PASS and pred_G>=21.5)
6 KNOWN-CROSSID (pixel PASS, pred_G<21.5, NED or VizieR <2as hit)
7 UNKNOWN-PIXEL-PASS (all above pass: pixel PASS, pred_G<21.5, no
   SIMBAD hit, NED/VizieR no hit, no Skydex <2as hit)
NOT_CHECKED cone strings do not block UNKNOWN-PIXEL-PASS only if the
service canary itself passed and the failure was per-object recorded;
they are quoted verbatim in the table either way. No class, distance or
redshift is claimed for ANY verdict.

## Draft / staging (frozen)
Entry id roman-faint-red-gaia-orphan-unknown-objects. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and
Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent)
on the public products". Staging: planted-bad-file proof of the
grep-before-sed leftover test, scratch dry run, offline validator exit 0,
<=95 files / <4MB / <=500KB per file / <=150KB per image,
short_description <=120 chars. reproduce: files list names ALL staged
files incl. query-cache manifest (tables.txt) and figures.

## Amendments
(none yet; any later change dated here with reason before use.)

### A1 — 2026-12-13 (after first LMC tile test, BEFORE any matching; query geometry only)
Seen: 0.30deg CIRCLE tiles against DR3 in the LMC return exactly 50,000 rows
(twice) = TAP row-cap truncation, not the full cone. Truncated tiles would
manufacture false orphans. Amendment: LMC tiles use radius 0.15deg on a
0.20deg angular grid (same expanded footprint, same columns, same canaries,
dedupe by source_id, in-box filter). No parent, colour, radius or verdict
changes. The truncated run is discarded (log retained in gaia_lmc_query_log.txt).

### A2 — 2026-12-13 (after A1 test, BEFORE any matching; query mechanics only)
Seen: at MAXREC default, r=0.15deg LMC cones still return exactly 50,000 rows;
a MAXREC=200000 test cone (r=0.05deg at LMC centre = 23,506 DR4 rows in 7s;
r=0.15deg centre exceeds 200,000) shows the cap, not sparsity, is binding
(Gaia density toward the LMC bar is ~3e6/deg2). Amendment: query with POST
sync, MAXREC=500000 (house mechanics of muse_gaiadr4lmcpm 02_tap_cone.py,
tiles up to 394k rows there), r=0.15deg tiles on the A1 0.20deg grid, guard
assert rows<490,000 per tile (abort if cap suspected). Same canaries,
columns, footprint. No selection changes.

### A3 — 2026-12-13 (first 02 run crashed before any counts/selection; calibration mechanics only)
Seen: (i) MJD->year offset in 02 was 2016+ giving medyr 2042.9 for MJD 61360;
correct offset is 2000+ (51544.5 = 2000.0), medyr 2026.87. This implements
the frozen "propagate to the Roman epoch" literally; matched counts at
<=1arcsec differ by <1% (322 vs 324 in 1049 test). (ii) DR4-matched faint
samples are small (1049 test n=324), so 20 bins x >=20/bin is empty.
Amendment: calibration uses nbins=max(5,min(20,len(matched)//30)) quantile
bins, >=10/bin; if <3 bins survive pred_G stays NaN for that field.
No parent, colour gate, match radius, cap or verdict changes. No orphan
was selected or counted before this fix (crash was in calibration setup).

### A4 — 2026-12-13 (after 02 selection run, BEFORE cones/pixels/verdicts; calibration-validity only)
Seen: DR4-matched calibration colour ranges are far narrower than the
extreme gates (02 log: 1049 [-0.225,0.78], 1062 [-0.488,0.135],
1084 [-0.795,0.214], LMC [-0.987,0.237] in primary colour). Several
finalists lie well outside, where pred_G is a linear extrapolation of the
last bins and can be unphysical (e.g. 1084 red finalists pred_G 16.9-19.7
for F158 20.1-20.8). Amendment: strict UNKNOWN-PIXEL-PASS additionally
requires the primary colour to lie INSIDE the field calibration range.
Pixel-pass finalists with pred_G<21.5 but extrapolated colour get verdict
UNKNOWN-PIXEL-PASS-EXTRAPOLATED (listed, not counted as strict unknowns).
pred_G>=21.5 still maps to EXPECTED-BELOW-GAIA (conservative direction).
No selection, cap, pixel or cone change. LMC note (from 02 counts, stated
in entry): only 17/734,368 LMC parents are clean orphans and 0 extreme-
colour ones, because in the LMC Gaia catalogue density almost every
position has a <=5arcsec catalogue neighbour (shifted controls 15-48);
this is a property of the frozen extended-tier definition in a crowded
field, not evidence of absence of unknown LMC sources.
