# muse_tidaldwarfs - frozen rules

Frozen: 2026-12-12 (wave 13). Written BEFORE any tail-zone candidate was
listed, counted, or pixel-inspected for this search, and before any
401px stamp was rendered. Parent lists below are read-only inputs named
in the task brief; tail axes are derived by the frozen algorithm in
section 2 from the already-rendered PR741 parent stamps (parent
geometry only, no zone candidate had been looked at).

## 0. Novelty first (checked 2026-12-12, before freezing)
- muse_mergers PR741: 3 clear mergers (MM-1062-08, MM-1062-13,
  MM-1084-19) + disturbed/undisturbed/artefact counts on 90 stamps.
  No search for dwarf-like condensations along tidal tails.
- muse_tidalstage PR911: stage fractions (S0/S1/S2/S3) of merger
  parents from two classifiers; highlighted late-stage list only.
  No tail-condensation catalogue, no TDG search. THIS search is the
  condensations along the tails of late-stage systems, not the
  parent stage census.
- muse_satellitehosts PR950: extended catalogue galaxies in radial
  apertures around 4 nearby hosts (NGC1433/3213/7145/PGC028923),
  no merger-tail zones, no tail axis. Distinct.
- muse_tidalhosts (PR852 boundary): diffuse tidal features around
  the same 4 nearby hosts, not discrete condensations in deep-field
  merger tails. muse_mergers2: masked reranking of PFAC parents.
- Skydex index (match.py, no rebuild) and skydex/muse_*/ text grep
  2026-12-12: no tidal-dwarf / TDG entry found. Proceed; folders
  ONLY code/muse_tidaldwarfs/, work/muse_tidaldwarfs/,
  skydex/muse_tidaldwarfs/. No git/PR/publishing/external reports.

## 1. Parent systems (frozen, read-only)
Union of (a) PR741 clear mergers (work/muse_mergers/clear.csv, 3) and
(b) muse_tidalstage highlighted late-stage list
(work/muse_tidalstage/highlighted.csv: final S2/S3, nvis158>=2, not
within 5 arcsec of a PR741 clear, 12 systems). Total 15 unique
systems: 1049 x8, 1062 x6, 1084 x1. The one remaining S2 system in
tidalstage stages.csv (TS-1049-39, nvis158=1) is excluded by the
highlighted multi-visit definition. Parents themselves are never
candidates. PR741/tidalstage files are read-only here.

## 2. Tail-axis search zones (frozen per-system geometry)
Tail axis per parent: from its existing legacy F158 stamp
(work/muse_mergers/stamps/<legacy_code>.npz, s_f158, 181px).
Background = median at 3.0-4.9 arcsec; clip at >=0 after bg
subtraction; pixels within r<=2.5 arcsec of stamp centre (90,90);
flux-weighted second central moments about the centre in sky
coordinates (E,N) = (-(x-90)*0.055, (y-90)*0.055) arcsec (family-L
x decreases E, y increases N). Tail axis = major-axis eigenvector
(unit vector, sign arbitrary). Catalogue offsets use
(E,N)=((ra-ra_p)cos(dec_p), dec-dec_p) in arcsec;
u = dot(offset, axis), v = dot(offset, perp(axis)).
- REAL zone: 2.5 <= |u| <= 10.0 arcsec AND |v| <= 1.5 arcsec
  (two opposing tail strips, same strip both sides of parent).
- CONTROL rot90: 2.5 <= |v| <= 10.0 AND |u| <= 1.5 (identical
  strips rotated 90 deg about the parent centre).
- CONTROL along-offset: 12.5 <= |u| <= 20.0 AND |v| <= 1.5
  (identical strips shifted 10 arcsec outward along the tails).
Strip areas are identical by construction. Axes are printed in
parents.csv by script 01 before any candidate table is produced;
no axis is adjusted after seeing candidates. Amendments, if any,
must be dated, state what had been seen, and leave counts under
both definitions reported.

## 3. Candidate pool and TDG-candidate cuts (frozen)
Pool: PR741 consolidated parent catalogues read-only
(work/muse_mergers/parent_<prog>.parquet; F158, mag 18-24,
SNR08>=8, extended, resolved, nrows>=3 over >=2 visits per
PR741 RULES incl. A1). A pool source is a zone candidate iff ALL:
- inside the REAL zone of a parent of the same program;
- not within 2.5 arcsec of any of the 15 parents;
- m158 >= parent m158 + 0.5 and m158 <= 24.0 (dwarf-like: fainter
  than the merger system, at the catalogue limit);
- 0.12 <= semimajor <= 1.00 arcsec; 0.12 <= r50 <= 0.80 arcsec;
- ellipticity <= 0.70; segment_area <= 8.0; nn_distance >= 0.8 arcsec.
Same cuts applied unchanged in both control zones (counts are the
false-condensation control; controls are catalogue-level, real
candidates get pixel inspection under section 4).
Pixel-inspection cap (frozen): all REAL candidates if <=80;
else rank by |v| ascending then m158 ascending, greedy minimum
separation 1.0 arcsec between inspected candidates of the same
parent, take 80. Every pre-cap candidate is tabulated regardless.

## 4. Pixel inspection (frozen)
Render parent-centred 401x401px (22.06 arcsec) F158 stamps for the
15 parents by the PR741 L3 coadd procedure (copied photlib logic,
up to 3 visit coadds, range requests, frames not retained beyond
the small npz stamps in work/muse_tidaldwarfs/stamps401/); F106
where covering. Candidate sky position is projected into the
parent stamp (0.055 arcsec/px, centre = parent catalogue centre).
Per inspected candidate, on bg-subtracted (annulus 8-11 arcsec
median of parent stamp) F158 stamp:
- peak: max of 3x3-boxcar-smoothed stamp within 0.30 arcsec of
  catalogue position; sigma from MAD at 8-11 arcsec (smoothed
  sigma = sigma/3, stated approximation as in tidalstage);
- aperture sums r=0.30 and 0.60 arcsec at catalogue position,
  local bg from annulus 1.5-2.5 arcsec around candidate;
- saddle_ratio: minimum smoothed brightness along the
  candidate-parent segment (middle 30-70%) / candidate peak;
- ridge test: smoothed brightness at candidate +/-1.5 arcsec
  perpendicular to the tail axis (same u) / candidate peak.
Montage sheets (parent stamps with zone strips and candidate
circles) are made for every parent with an inspected candidate
and visually checked; visual class recorded per candidate.

## 5. Disposition classes (frozen)
- TDG_like_provisional: ALL of: pixel peak >=8 sigma; r=0.60
  aperture >=8 sigma; saddle_ratio <0.50 (detached from parent
  light); both ridge ratios <0.50 (not on a continuous ridge);
  catalogue isolation nn_distance >=1.5 arcsec; SIMBAD and NED
  return no galaxy within 2 arcsec (controls must pass, else
  NOT CHECKED and TDG_like is unavailable) and Skydex match.py
  returns no primary-position match within 10 arcsec
  (table-origin rows of PR741/tidalstage noted, not counted as
  primary); rests on >=2-visit F158 coadds (true by parent
  construction, stated); visual sheet class not artefact.
  "Provisional" always: no redshift, so a background galaxy at
  another redshift cannot be excluded from Roman data alone.
- tail_knot: pixel-detected (>=5 sigma peak) but saddle_ratio
  >=0.50 or a ridge ratio >=0.50 (condensation on continuous
  tidal light), regardless of catalogue.
- background_galaxy: pixel-detected discrete source failing
  TDG_like for a catalogue reason (named galaxy <2 arcsec in
  SIMBAD/NED, or Skydex primary match <10 arcsec), or visual
  class = separated undistorted galaxy off the tail ridge.
- artefact_or_nondetection: peak <5 sigma, or trail/spike
  signature (catalogue semimajor>=2.5 and ellipticity>=0.75 and
  growth>=10) - the latter cannot pass section 3, kept for sheets.
- ambiguous: detected but criteria split and visual class unclear.
No candidate is called a TDG (no "tidal dwarf galaxy" claim)
without pixel + catalogue + isolation all passing above.

## 6. Catalogue checks (frozen)
SIMBAD Harvard TAP and NED TAP cones, 10 arcsec, must-return
controls through the same code path first (Antennae cone for
SIMBAD; ULAS-region z>6.3 cone for both, satellitehosts lineage);
control failure = NOT CHECKED with reason, never a pass.
Skydex: code/skydex/match.py only (no rebuild), 10 arcsec.
Query date recorded. Checks run on every pixel-inspected REAL
candidate (cap section 3).

## 7. Planted test (frozen form)
Inject synthetic extended condensations (2-D Gaussian,
sigma=0.25 arcsec, total fluxes for m158=22,23,24 via
AB=31.4-2.5log10(flux_nJy)) into the 15 parent 401px F158 stamps
at seeded (20261212) random REAL-zone positions, 20 per mag per
... pooled 20 positions x 3 mags x 15 parents capped at the
first 600 injections in seeded order; run the section-4 peak/
aperture detection thresholds at the injection position;
report recovery per mag. This tests the pixel stage only (the
catalogue stage cannot see pixel injections; stated).

## 8. Draft, staging, credit, machine
Limits entry unless >=1 TDG_like_provisional passes section 5
(coordinator decides). House credit: discoverer
"@pmcao, Anna Cao, Alex Cao"; found_by/measured_by house lines
with Muse Ember 1.1 as AI (AGENTS_COMMON.md). Staging <=95 files,
<4 MB, <=500 KB/file, <=150 KB/cutout, short_description <=120;
staging script fails on limits and carries the
"if grep ...; then exit 1; fi" leftover-path test, proved by a
planted bad file, then offline validator in a scratch checkout.
Cap 1 worker, nice -n 19 ionice -c3, thread vars =1 set before
numpy import; launch a worker only while 1-min load <27
(>=27 start nothing for this wave-13 brief).

Amendments: none at freeze time.

Amendment A1, 2026-12-12 (after visual sheet inspection and catalogue
cones, BEFORE any disposition tally was run; automated thresholds in
sections 3-5 unchanged). What had been seen: the 4 montage sheets and
the SIMBAD/NED/Skydex cone results for the 6 inspected candidates.
Clarifications, both stated in the entry: (1) Skydex matches with
origin=table (PR741/tidalstage bundled-table rows of the parent
systems, 4.2-8.9 arcsec away) are not primary-position matches and
do not block TDG_like, per section 5 wording. (2) TDG_like additionally
requires a POSITIVE visual class detached_condensation_on_tail (a
condensation visibly associated with tail light on the sheet);
visual background_galaxy or ambiguous_detached_compact_no_tail
blocks it. Reason: SIMBAD/NED are incomplete for m22-24 galaxies in
1062/1084 (three inspected candidates have no <2 arcsec catalogue
galaxy yet look like separated compact galaxies with no tail light),
so catalogue absence alone is not positive TDG evidence. No cut,
zone, cap or threshold changed; the 6 candidates and all counts
above are unchanged, and candidates failing only this visual
requirement are reported as ambiguous/background with reasons.
