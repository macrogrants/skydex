# muse_jellyfish — frozen rules (written BEFORE inspecting member-galaxy morphologies)

Date frozen: 2026-12-12 11:35 UTC. No L3 pixel stamp of any frozen member or
control galaxy has been viewed or measured at freeze time. Design checks done
before freezing were limited to: catalogue counts (sample2 row counts by
magnitude/radius, no morphology), L3 header shape/scale for one 1061 cell
(5000x5000, 0.055 arcsec/pix), the wave-1 cluster matched list, and SIMBAD
Harvard TAP centre/control queries for Abell 3128 (below). Any later change =
dated amendment stating what had already been seen.

## Scope / distinctness
Wave-2 search for ram-pressure-stripped (jellyfish) galaxy candidates: member
galaxies of KNOWN clusters inside Roman footprints, looking for a one-sided
tail pointing AWAY from the cluster centre. Distinct from wave-1
muse_clusters (that search found cluster candidates; here clusters are given
and member morphology is examined) and from muse_mergers (field mergers, no
cluster-direction requirement).

Resources (binding): max 2 computing workers; start a worker only while
1-min load < 26 (re-checked before each launch); keep 1 core on kurn free;
`nice -n 19 ionice -c3`; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in
os.environ before numpy import; no process >~20 GB. Own folders only:
code/muse_jellyfish/, work/muse_jellyfish/, skydex/muse_jellyfish/.
Read-only reuse of cached catalogues outside own folders is allowed
(work/muse_clusters/cat/sample2_*.parquet, itself built from work/highz/cat
for 1049/1062/1084 and work/muse_clusters/catraw/1061 for 1061; meta files in
the same caches). No git/PRs/submissions; outside queries read-only with a
generic User-Agent.

## Frozen cluster list (19 clusters) and selection
Selection rule (stated before member selection): (a) Abell 3128 primary
(program 1061, the wave-1 positive-control field); plus (b) every DISTINCT
nearest-SIMBAD-ClG name among wave-1 muse_clusters real v3 candidates with
nearest ClG <=180 arcsec (work/muse_clusters/results/nearest_clg_all.csv),
deduplicated by (program, SIMBAD name), keeping the first (highest-S in file
order) wave-1 peak for duplicate names. No other clusters are added after
unblinding. Centre provenance per cluster:

| # | prog | cluster (SIMBAD nearest / name) | centre RA, Dec used (deg) | centre source | R_search ("), inner cut (") |
|---|---|---|---|---|---|
| 1 | 1061 | Abell 3128 = ACT-CL J0330.9-5228 (ClG) | 52.7347, -52.4720 | SIMBAD Harvard TAP cone 600" at (52.725,-52.39) on 2026-12-12 (control: 300 rows returned); ACT-CL entry. Alias ClG 0329.0-5242 at (52.6000,-52.5333) lies ~413" away — centre ambiguity noted; this frozen centre is used for all PAs | 600, 60 |
| 2-15 | 1049 | [KLI2012] 1340; 490; 9; XMMXCS J100012.3+021246.7; AK3 J095940.32+023112; [KLI2012] 935; 681; 123; HIROCS J100103.2+024546 (dup name, first peak kept); [FGH2007] 84; [KLI2012] 631; 1216; 112; 176 | wave-1 v3 peak positions (150.4709,2.3992), (149.9705,2.4658), (150.3291,2.6075), (150.0706,2.2158), (149.9122,2.5075), (150.3542,2.0075), (150.0956,2.4158), (150.1206,2.2742), (150.2708,2.7742), (150.0873,2.1992), (150.2874,2.8492), (150.1623,2.3158), (150.1123,2.4992), (150.1623,2.1158) | wave-1 peaks; SIMBAD nearest ClG 21-153" (nearest_clg_all.csv) | 180, 30 |
| 16 | 1062 | NAME RRB2014 RM J035250.8-492809.2 | 58.2092, -49.4500 | wave-1 peak; SIMBAD nearest 69" | 180, 30 |
| 17-19 | 1084 | [SPD2011] 11001; NSC J173609+723758; NSC J174442+734146 | (262.0420,72.7866); (263.9637,72.6366); (266.1722,73.6949) | wave-1 peaks (first per distinct name); SIMBAD nearest 157", 82", 8" | 180, 30 |

Exact centre coordinates are machine-copied from the wave-1 CSVs by the
sample script (not retyped); the table above is rounded for reading.
R_search/inner: filled below in samples/ after the script runs (script
prints the exact table it used; RULES radii are the frozen 600/60 and 180/30).

## Member sample (frozen)
Source catalogue: work/muse_clusters/cat/sample2_<prog>.parquet read-only
(v3 quality sample of wave-1: F158 S/N>=5, colour-partner S/N>=3,
17<=m158<=26.5, median psf_flags==0, median fluxes; built from L4 parquets
in work/highz/cat/<prog>/ for 1049/1062/1084 and 1061 fetched by
code/muse_clusters/07_fetch_l3cat.py patterns). No colour/red-sequence
membership cut (jellyfish are typically blue/infalling; radius+magnitude
define the sample and field controls quantify projection contamination —
stated sensitivity limit).

Member cuts (all frozen):
- 19.0 <= m158 <= 23.0 (AB, F158; bright enough for a tail at usable
  surface brightness in F158; fainter galaxies are NOT searched).
- Cluster-centric separation r in [inner, R_search] as tabled above.
- If a galaxy lies within R_search of >1 frozen cluster, assign it to the
  nearest centre; if it lies inside another cluster's inner cut, drop it
  as ambiguous (counted).
- No catalogue morphology (size/sharpness/extended) cut: stars are included
  at this stage (they are symmetric and fail the tail statistic; extendedness
  is judged at pixel inspection). Sample counts are therefore upper bounds
  on true galaxy members.

Field controls (frozen): same catalogue/magnitude cuts, in the same
downloaded L3 cells, with separation > R_search+180" from EVERY frozen
centre (Abell: >780"), and >180" from any other frozen centre it might
otherwise be near. Their "anti-cluster direction" is defined away from the
nearest frozen centre (geometry-matched), even though no physical tail is
expected. No cap on control count (all qualifying galaxies in downloaded
cells are measured).

## Pixel tail statistic (frozen; F158 L3 coadds)
Per galaxy: locate the F158 L3 sky cell by nearest cell centre in the cached
meta (highz meta ra_c/dec_c for 1049/1062/1084; for 1061, cell centres are
per-cell medians of F158 catalogue ra/dec from catraw, and the exact cell is
verified by WCS containment at measurement). One visit per cell: F158 meta
row with largest nsrc (deterministic). The data block is fetched by HTTP
range requests (l3io pattern copied into code/muse_jellyfish/), not the
whole ASDF; arrays are released after the cell is measured; no L3 file is
retained.

Stamp/geometry: 0.055"/pix. Stamp half-size 10.0" around the sample2
position (world_to_pixel). Pixel offsets are converted to sky offsets
(dRA*cosDec, dDec) arcsec with the local 2x2 WCS Jacobian evaluated at the
stamp centre, so wedge PAs are true sky PAs (PA east of north).
PA_anti = PA of the unit vector from cluster centre to galaxy.
Background = median of stamp pixels with 8"<=r<10". Sigma_pix =
1.4826*MAD of those pixels. Finite fraction in r<7" disc = coverage.

Measurements (background-subtracted, finite pixels only):
- F_in = sum in r<=2.0".
- 8 wedges (45 deg, centres at PA_anti + k*45deg), annulus 2.5"<=r<=7.0":
  wedge mean SB A_k, wedge flux F_k, Npix_k. sigma_wedge =
  sigma_pix/sqrt(Npix_k/4) (factor 4 for 2x-oversampled correlated pixels).
- A_anti (k=0), A_opp (k=4), A_side = mean(k=2,k=6), A_other_max = max(k!=0).
- S_tail = (A_anti - A_other_max) / (sqrt(2)*sigma_wedge_mean).
- tail_frac = F_anti / F_in.
- Centroid shift: flux-weighted centroid (positive bg-sub pixels) in
  r<=5" minus centroid in r<=2", projected on the anti unit vector =
  shift_anti (arcsec; positive = shifted outward).
- Outer anti SB: A_anti_outer = mean SB in anti wedge, 4"<=r<=7".

## Frozen candidate criteria (statistic pass)
A galaxy is a STATISTIC PASSER iff ALL hold:
1. coverage >=0.95 in r<7" and stamp fully inside the cell array;
2. F_in > 0;
3. S_tail >= 6.0;
4. A_anti >= 6 * sigma_wedge_mean_anti (absolute anti excess);
5. A_anti_outer >= 4 * sigma_outer (sigma from annulus MAD with same
   Npix/4 factor) — tail extends to >=4";
6. tail_frac >= 0.08 (anti-wedge 2.5-7" flux at least 8% of inner flux);
7. shift_anti >= 0.30 arcsec;
8. anti wedge is the maximum of the 8 wedges (best sector within 45 deg of
   anti-centre direction by construction: the anti wedge centre is at
   PA_anti; a passer whose max wedge is a side wedge fails).
Companion flag (catalogue, frozen; see amendment A2): any OTHER sample2
source (same prog, any magnitude in the full sample2) within 3.5" of the
target with m158 < m_target + 1.5 (flux >25% of target). Statistic passers
with companion flag True are still inspected but can at most be classified
"tidal", never "clear". The broader 6"/+2.5mag neighbour flag is also
recorded (companion_broad) for reporting, and pixel inspection can still
classify a passer tidal if a 3.5-6" neighbour visibly connects to the tail.

## Controls (frozen, reported at the same criteria)
(a) Rotated 180deg: identical statistic with PA_anti+180deg (anti<->toward
swapped, shift sign flipped) on the SAME member stamps. Must fail for a
genuine away-tail; pass counts reported for members.
(b) Mirrored stamps: stamp reflected across the axis perpendicular to
PA_anti through the galaxy centre (anti wedge maps to toward wedge);
statistic recomputed from the reflected pixel array for all members.
For the wedge/shift statistics this is near-equivalent to (a) by
construction and is reported as such; mirrored panels are also rendered
for inspected passers.
(c) Field controls: same criteria/directions on field sample above; report
pass rate per galaxy and the expected number in the member sample if the
member sample were pure field (rate x N_members), per program.
(d) Injections: synthetic tails added to copies of field-galaxy stamps
inside downloaded cells: exponential tail, flux = 0.15*F_in, scale length
2.0", direction random uniform (seed 20261212), 200 trials on field
galaxies with 19<=m158<=21 (bright, measurable F_in); recovery = frozen
criteria with injected PA as anti direction. Also record recovery vs
injected direction error. Null (no injection) is control (c).

## Inspection set and classification (frozen)
Inspect ALL real-direction statistic passers (companion-flagged included),
in F158 cutouts +-15" with anti-direction arrow and cluster-centre arrow,
rendered as montage sheets; every passer gets a row in the classifications
table. Classes: `clear` (one-sided tail visibly pointing away from centre,
no close companion, no artefact), `tidal` (companion present that can
explain the tail), `undisturbed` (no visible one-sided tail; statistic
driven by noise/shape), `artefact` (bright star/diffraction spike, coverage
edge, or blend with a neighbour in the pixels).
Clear candidates then get: second-filter cutout if the same cell has
another filter in meta (priority F062, F106, F129, F087, F184, F213 — first
available, one extra filter), mirrored panel, nearest-bright-star check
(sample2 m158<17 within 30"), SIMBAD + Skydex checks (below), and the
latent-image statement (below). Only `clear` class after all checks may be
drafted as candidates; the coordinator decides publication.

## Known-object, index, latent checks (frozen plan)
- SIMBAD Harvard TAP (POST doQuery, generic UA): must-return control =
  Abell 3128 cone above (300 rows). For each clear candidate: cone 60"
  (omltype-filtered in python to galaxy-like otypes containing G/LEDA/ClG),
  record nearest galaxy-like name/distance; names/otypes indicating a known
  jellyfish/ram-pressure object or LEDA galaxy are flagged `known`.
  Query path failures are recorded as "not checked" with reason+date.
- Skydex index: `.venv/bin/python code/skydex/match.py <ra> <dec> 30` per
  clear candidate (and --csv for the table); index version recorded. No
  rebuild if concurrent agents are building (note version file).
- Latent (persistence) test: claims rest on L3 coadds stacking multiple
  exposures, not a single exposure/visit, so the single-date latent test of
  AGENTS_COMMON.md does not directly apply; stated explicitly in any draft.
  Mitigation actually applied: bright-star proximity recorded per candidate
  and artefact classification at pixel inspection (saturated-star latents
  would appear as a compact fake source, not a 4-7" tail connected to the
  galaxy, in multiple filters at the same sky position). If a candidate
  rests on a single-filter single-cell coadd only, this is stated as a
  limitation; no predecessor-exposure test is claimed unless actually run.

## Reporting / draft rule (frozen)
Report real vs rotated vs mirrored vs field pass counts per cluster/program
and overall. If >=1 clear candidate passes all checks: draft in
skydex/muse_jellyfish/ with staging script (<=95 files, <4MB total, <=500KB
per file, <=150KB per cutout, short_description <=120 chars, default
three-name credit, planted-bad-file self-test proven in a scratch dry-run,
offline validator exit code recorded). If none: scoped limits/search entry
draft only if the coordinator asks via the final report recommendation —
otherwise just this report + tables. Either way: per-candidate evidence
table (coords, mag, cluster, r_centre, PA_anti, shift_anti, S_tail,
tail_frac, companion flag, SIMBAD/Skydex result, class).

## Amendments
### A1 — 2026-12-12 11:40 UTC (clarification, before any measurement; no pixel
data seen yet)
- Mirror control: implemented at sector level (wedge array cyclically
  remapped so the toward-cluster wedge becomes the anti wedge, shift
  projection sign-flipped), which is the exact equivalent of the stated
  reflection for the wedge/shift statistics; pixel-level mirrored panels
  are rendered for inspected passers as stated. The RULES wording
  "recomputed from the reflected pixel array for all members" is thus
  narrowed to this sector-level equivalent plus passer panels.
- Injection model specified: SB(u,v) = F_tail * exp(-u/2.0" - v^2/(2*1.0"^2))
  / (2.0" * sqrt(2pi) * 1.0") for along-tail coordinate u>=0 (0 else),
  F_tail = 0.15*F_in of the target stamp, 50 targets per program from the
  field pool (19<=m158<=21, seed 20261212 permutation). Recovery uses the
  frozen criteria with the injected PA as anti direction.
### A2 — 2026-12-12 11:48 UTC (companion definition; AFTER catalogue counts
only, before any pixel measurement)
Seen: with the original 6.0"/+2.5mag definition, 87% of the 25,504 member
sample is companion-flagged (dense deep fields: a >10%-flux catalogue source
within 6" is the norm, unrelated to any tail). That definition would empty
the `clear` class by construction. Amended (above): companion = within
3.5" and mag < m+1.5, which is the scale at which a neighbour can be blended
into the 2.5-7" tail wedge/be the interacting partner; the broad flag is
retained as a reported column and tidal classification at pixel inspection
is unchanged. No tail statistic or pixel had been computed/seen.
### A3 — 2026-12-12 12:05 UTC (injection target selection; after 1062 run)
Seen: 1062 measurement completed (700 measured, 34 real-direction passes,
47 rotated passes — aggregate counts only). Injection targets flagged in
the full field pool (50/prog from ~90k) essentially never fall inside the
few member cells, so 0 injections were measured for 1062. Fix (criteria
unchanged): injection targets are re-selected by seeded permutation
(seed 20261212) over FIELD galaxies with 19<=m158<=21 that lie in member
cells for that program (the measured field set; selection independent of
their statistic values), up to 50/prog. 1062 is rerun with this selection.
Overall pass rates are high (~5%): the inspection stage, not the statistic
alone, decides candidates (as frozen).
### A4 — 2026-12-12 12:20 UTC (centre-validity guard; after debugging one
1062 passer stamp)
Seen: one extreme 1062 passer (tail_frac ~1030) has a blank stamp centre
(background only within r<2") and a saturated star ~6" away in the wedge;
its catalogue source is absent from the chosen per-cell visit (visit
footprint mismatch: sample2 pools all visits). Direct/swap/flip WCS
hypotheses were tested on 25 bright sources in the cell: direct convention
correct. Fix (validity cut only, tail thresholds unchanged): a stamp is
measurable only if the peak background-subtracted pixel within r<=1" is
>=8*sigma_pix (centre_peak_sig). Stamps failing this are recorded
measured=False, centre_fail=True, and excluded from passers/inspection;
their count is reported as a sensitivity loss (source not present in the
chosen visit). All programs rerun under A4 (1062 was the only one run).
- Cell visit choice stands (largest-nsrc F158 meta row per cell); full-cell
  ASDF download+delete per cell (wave-1 pattern) is used if that is what
  the chosen cells require, rather than range-only data blocks, because
  the GWCS object is needed — provenance recorded per cell either way.
