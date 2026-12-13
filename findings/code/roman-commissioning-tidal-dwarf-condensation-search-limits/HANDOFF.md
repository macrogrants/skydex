# muse_tidaldwarfs handoff (2026-12-12)

Status: COMPLETE pending coordinator review. Scoped limits draft
staged in a scratch checkout and offline-validated (see summary
below); no git/PR/publishing by this agent. Parents PR741/PR911/
PR950 files read-only throughout.

## Novelty (checked first)
PR741 mergers: 3 clear mergers + disturbed counts, no tail
condensation search. PR911 tidalstage: parent stage fractions
S0-S3, no TDG search. PR950 satellitehosts: radial extended-galaxy
census around 4 nearby hosts, no tail axis. This search: dwarf-like
condensations along frozen tail-axis strips of late-stage systems.
No Skydex tidal-dwarf entry found (match.py + text grep).

## Rules
RULES.md frozen 2026-12-12 BEFORE any zone candidate listed/counted/
pixel-inspected and before 401px rendering. Amendment A1 dated in
file (after sheet+cone inspection, before disposition tally):
Skydex table-origin rows are not primary matches; TDG_like needs a
positive visual on-tail class (SIMBAD/NED absence at m22-24 in
1062/1084 is inconclusive). No cut/zone/cap changed.

## Search
Parents 15: PR741 clears MM-1062-08/13, MM-1084-19 + tidalstage
highlighted 12 (1049x8, 1062x6, 1084x1). Tail axis per parent =
second-moment major axis within 2.5 arcsec on its PR741 F158 stamp.
REAL strip: |u| 2.5-10, |v|<=1.5 arcsec. Controls: rot90 strips and
along-offset strips (12.5-20). Pool = PR741 parents, cuts: m158 >=
parent+0.5 and <=24, semimajor 0.12-1.00, r50 0.12-0.80, ell<=0.70,
segment_area<=8, nn>=0.8, >=2.5 arcsec from all parents.
Counts: REAL 6, rot90 4, along-offset 3. All 6 REAL pixel-inspected
(cap 80) on new 401px (22.06 arcsec) parent stamps, 15/15 rendered
OK, 2-3 F158 visits each (F106 where covering).

## Dispositions (6/6 inspected, visual sheets viewed)
- TD-01 TS-1049-25 (150.465591,+2.274477,m23.28): background_galaxy.
  peak 39sig, saddle -0.05; SIMBAD COSMOS2015 641868 z0.1972 at
  0.09arcsec, NED z0.157 at 0.06arcsec; nn1.39.
- TD-02 TS-1049-35 (150.344850,+2.560268,m21.27): background_galaxy.
  SIMBAD/NED z~1.15-1.20 at <0.04arcsec.
- TD-03 TS-1049-35 (150.344505,+2.560586,m22.30): background_galaxy.
  SIMBAD/NED z~1.08-1.13 at <0.1arcsec.
- TD-04 TS-1062-34 (58.354353,-49.549003,m23.16,u-5.19): ambiguous.
  peak 140sig, saddle ~0, ridge <0.06, nn2.53; SIMBAD none<10arcsec,
  NED nearest WISEA 3.8arcsec no z; detached compact, no tail light
  visible on sheet => fails A1 visual on-tail requirement.
- TD-05 TS-1062-34 (58.353806,-49.549956,m22.11,u-8.85):
  background_galaxy (visual separated elongated galaxy; no tail).
- TD-06 MM-1084-19 (263.621980,+73.133308,m23.70,u+4.87): ambiguous.
  peak 330sig, saddle ~0, nn2.22; SIMBAD none<10, NED WISEA 5.9arcsec
  no z; detached compact, no tail visible => fails A1 visual req.
Skydex: 12 matches all table-origin parent-table rows (4.2-8.9arcsec),
0 primary. SIMBAD/NED controls passed (ULAS z>6.3), queried
2026-12-12/13 UTC (checks_log.txt). Zero TDG_like_provisional;
no TDG claimed (would need pixel+catalogue+isolation+visual).
REAL no excess over controls (6 vs 4+3) => scoped limits only.

## Planted (pixel stage only)
600 Gaussian sigma0.25arcsec injections (first 600 seeded-order:
first 10 parents x20 positions x mag22/23/24 pooled in that order):
detection recovery mag22 200/200, mag23 195/200, mag24 156/200 at
section-4 8sigma peak+aperture thresholds. Catalogue stage not
tested by pixel injections (stated).

## Draft / staging / validation
skydex/muse_tidaldwarfs/roman-commissioning-tidal-dwarf-condensation-search-limits/
entry + 3 webp cutouts (6-9KB) + tables.txt; house credit
discoverer three names, found/measured with Muse Ember 1.1 as AI.
Staging via skydex/muse_tidaldwarfs/stage_muse_tidaldwarfs.sh
(<=95 files, <4MB, <=500KB/file, <=150KB/cutout, short_desc 103ch):
planted-bad-file dry run and clean restage + offline validator
results in validator_offline.txt / staging log in final report.

## Failures / not checked
- No redshifts for parents/candidates: projections not excluded.
- TD-04/TD-06 remain ambiguous (catalogue absence inconclusive at
  depth; no tail light at sheet stretch) - not TDGs, not proven
  background.
- Latent predecessor test: N/A as pass, all parents >=2-visit F158
  by construction (stated in entry).
- Zones follow second-moment axis of the central 2.5arcsec only;
  bent/curved tails outside strips not searched (scoped limit).
- Planted cap covers first 10 parents only (seeded order).

Paths: code/muse_tidaldwarfs/ (01-06, photlib, run_all.sh),
work/muse_tidaldwarfs/ (RULES.md, parents.csv, candidates_all.csv,
inspected.csv, stamps401/, sheets/, pixel_measurements.csv,
catalogue_matches.csv, skydex_matches.csv, visual.csv,
dispositions.csv, planted.csv, summary.txt, HANDOFF.md),
skydex/muse_tidaldwarfs/.

Staging final (2026-12-12): planted-bad-file dry run exit 1 (grep
test works); clean restage exit 0, 15 files, 138,792 bytes,
short_description 103 chars, cutouts 6-9 KB. Offline validator
(scratch, external SKIPPED) exit 0: internal dedup CLEAR, viewer
sky-cutout CLEAR, code CLEAR (validator_offline.txt). One earlier
validator run failed on viewer:image; fixed to sky-cutout in
06_disposition_entry.py and restaged - the clean log above is the
current one. Scratch checkout removed after validation.
