# muse_shellgal — frozen rules (stellar-shell galaxies, deep fields 1049/1062/1084)

Frozen: 2026-12-13 (wave 10), BEFORE any ranking for this search was computed
for this search and before any stamp for this search was rendered or viewed.
Step-zero work before freezing was limited to: reading AGENTS_COMMON.md,
progress.md SS2/3/7, progress-muse.md (arcs/mergers2/ringgalaxies/jellyfish/
bcglens sections), the RULES/HANDOFF of muse_arcs, muse_ringgalaxies,
muse_jellyfish, muse_mergers and muse_mergers2, the Skydex novelty gate
(below), and a schema/count check of the read-only parent parquet column
names. No ranked survivor, stamp or sheet for this search had been seen.
Amendments below are dated with what had already been seen.

Target class: **stellar-shell galaxies** — bright, smooth elliptical/lenticular
hosts surrounded by sharp-edged, concentric arc segments (remnants of an
accreted companion, inferred, not measured here) at radii well outside the
relaxed body, arcs centred on the host nucleus, typically at similar colour
to the host light, often two or more arcs/segments at different radii or on
different sides.

## Novelty gate (done before freezing, 2026-12-13)

- Skydex index via `code/skydex/match.py --program 1049|1062|1084` (no rebuild):
  no stellar-shell entry exists in these programs. Present and distinct:
  `roman-commissioning-gravitational-arc-search-limits` (lensed cluster arcs,
  muse_arcs PR 765), `roman-commissioning-ring-galaxy-search-limits`
  (muse_ringgal, all ring morphologies) and the collisional-ring follow-up
  (muse_ringgalaxies PR 1200), `roman-commissioning-jellyfish-search-limits`
  (PR 746), `roman-commissioning-merging-galaxy-candidates` (PR 741; its frozen
  `clear_merger` class mentions shells only as one possible merger sign, in a
  general disturbance ranking, not a shell search), muse_mergers2 (PR 1199,
  trail-masked re-ranking of the same merger disturbance score in 1084),
  muse_bcglens (shell considered only as an alternative explanation for one
  BCG strand, FA3128-1), and the LMC supernova-remnant shell limits (PR 747,
  program 1018, not these fields, not galaxies). Text search of
  `work/skydex_index/findings.csv` and `skydex/` for "stellar shell / shell
  galaxy": no match. On-disk muse_arcs / muse_ringgalaxies / muse_jellyfish
  RULES confirm the distinct morphologies in their Boundaries sections.
  Conclusion: stellar-shell morphology around ellipticals in 1049/1062/1084
  has NOT been searched. Proceed. Every candidate is nevertheless deduped
  (10 arcsec) against the inspected positions of arcs, mergers, mergers2,
  ringgal and ringgalaxies (§Dedupe).

## Boundaries (stated before inspection)

- **vs muse_arcs (lensed arcs):** a lens arc is a single (or counter-image
  pair) thin, usually blue, tangential streak around a lens/cluster centre,
  not centred as a family on one galaxy nucleus and not accompanied by
  concentric companions at other radii. Here arcs must be centred on the
  host nucleus, follow the host colour where a second filter exists, and a
  shell case needs the concentric/multi-segment pattern in §Visual classes.
  A lone thin blue tangential arc is class `lens`, never shell.
- **vs muse_ringgalaxies / muse_ringgal (collisional/resonance rings):**
  collisional rings are closed annuli in a face-on disk plane with the
  nucleus offset from the ring centre; resonance rings are closed, centred,
  bar/spiral-fed annuli in a disk. Shells are incomplete arc segments
  (azimuthal coverage well under 360 deg for any one arc), centred on an
  elliptical nucleus with no disk-plane ring, at radii outside the smooth
  body, with a sharp outer edge. A closed annulus in a disk is `disk_ring`,
  not shell.
- **vs muse_mergers / muse_mergers2 (PR 741/1199):** tidal bridges/tails
  connect two nuclei or trail away from a disturbed body; shells are detached
  concentric arcs around a smooth, centred, undisturbed elliptical core with
  no connecting bridge to a companion. Anything with a connecting bridge or
  second nucleus inside the arc radius is `tidal` or `merger`.
- **vs muse_jellyfish (PR 746):** one-sided tails in cluster members pointing
  away from a cluster centre; shells are centred on the galaxy itself and
  appear on multiple sides/radii. A single one-sided tail is not a shell.

## Parent sample (per field, catalogue only, read-only reuse)

Input: muse_mergers consolidated parents `work/muse_mergers/parent_<prog>.parquet`
(medians over f158 rows; nrows>=3 over >=2 visits already imposed there;
AB = 31.4-2.5log10(flux); pixel 0.055 arcsec). A source enters iff ALL hold
(cuts from schema/scales, not from survivors):

- magnitude: 18.0 <= m158 <= 22.5 (bright enough for a low-surface-brightness
  arc to be resolvable/classifiable; fainter hosts not searched — stated limit);
- signal-to-noise: median sn08 >= 12;
- extended: median is_extended fraction > 0.5;
- not PSF-bad: median psf_flags == 0. image_flags NOT a cut (AGENTS_COMMON.md).
- size window for a resolved host body (not a star, not a segment fragment):
  0.50 <= semimajor <= 4.0 arcsec and r50 >= 0.35 arcsec;
- ellipticity <= 0.65 (ellipticals and moderately inclined lenticulars; the
  edge-on disk regime is dustlane territory and is excluded).

This is a *bright extended* parent, not a spectroscopically confirmed
elliptical sample (no morphological classifier flag exists in the catalogue);
elliptical character is judged at pixel level (§Visual classes). Stated limit.

## Ranking statistic (catalogue proxy, stated honestly)

**Shells have no catalogue flag.** The L4 catalogue contains no shell,
arc-segment or outer-edge quantity, so the ranking below is a *proxy only*
and is expected at best to enrich for large bright galaxies with anomalous
outer light — the population in which shells, when present and bright enough,
must sit. It is NOT a shell detector and no completeness follows from it.

Rationale: shell light at ~1-8 arcsec from the nucleus inflates the catalogue
segmentation footprint and the flux at larger apertures relative to a smooth
elliptical of the same central brightness. Score per field = sum of per-field
percentile ranks (0-1, ties averaged) of:

1. log10(growth), growth = aper08/aper02 clipped to [10^-0.5, 10^1.5]
   (flux outside the 0.2 arcsec aperture, inside 0.8 arcsec);
2. log10(r50);
3. log10(semimajor);
4. log10(segment_area);
5. ellipticity (incomplete one-sided arcs elongate the segmentation
   footprint; equal weight is a stated, weak assumption).

No pixel information in the ranking. Greedy >=2.0 arcsec separation within a
field when taking the ranked subset. Disclosed limitation: growth saturates
at 0.8 arcsec, so shells entirely beyond ~1 arcsec enter the ranking mainly
through r50/semimajor/segment_area; a shell on an otherwise normal-sized
bright elliptical can rank low and be missed. The limits draft must state
this plainly.

## Inspection commitment (frozen numbers)

**Top 20 per field (60 hosts) plus 10 random bulk controls per field (30),
90 stamps total, every one rendered and visually classified.** Controls:
seed 20261213, drawn from the same parent excluding the top-20 and anything
within 5 arcsec of a top-20 source. Sheets carry only a blind code
(SG-<prog>-NN) and field; kind/rank live only in targets.csv; inspection
order shuffled (same seed). Render failure: recorded and counted; replacement
by the next ranked source only for a render failure, recorded. No member
dropped after inspection; N not expanded after seeing stamps.

In addition, for every real stamp, two same-galaxy controls are computed
quantitatively (§Pixel statistic): the 180-degree rotated stamp and the
sign-inverted stamp. Stated honestly: rotation preserves radii, so a radial
shell statistic is rotation-invariant by construction (the rotated control
tests azimuthal-coverage/asymmetry measurers, not radial bumps); inversion
must return no positive bump (noise/oversubtraction check). These complement,
not replace, the 30 bulk controls.

## Stamps

361x361 px (19.9 arcsec square) family-L L3 sky-cell coadds (copied photlib
range-request logic in this folder, CHAIN_DIR pointed at this search; coadds
not retained). F158 primary; second filter where covering: F106 (1084/1062)
and F062 (1049), rendered the same way, plus zooms (§Visual) for every
preliminary shell case. Up to 3 visit coadds per filter (catalogue detection
within 0.5 arcsec, largest exposure first; mergers Amendment-A2 fallback:
cell's largest-exposure visits if no catalogue detection exists, kept only
if >=50% finite, recorded). Each cutout median-subtracted, inverse-variance
combined by robust scatter. Visit counts recorded per stamp. Stamps (.npz)
are kept during classification then deleted; sheets/zooms PNGs retained.

## Pixel statistic (characterisation + measurer check, not re-ranking)

On the combined F158 stamp (background = median at 8-9.9 arcsec subtracted):
azimuthally averaged radial profile in 0.15 arcsec bins (0-9 arcsec) and, per
bin, azimuthal coverage = fraction of 24 azimuth sectors whose sector mean
exceeds the profile value at half that radius. A shell bump = a local profile
excess at r >= 1.0 arcsec (profile rises, or falls by less than the smooth
decline fitted inside 1 arcsec, creating a shoulder/secondary maximum) —
recorded as bump radius/height for every stamp, real, rot180 and inverted.
Measurer check: synthetic concentric arc segments (two arcs, radii 2.5 and
4.0 arcsec, 120 deg coverage each, sharp outer edge, flux 3% and 1.5% of
host stamp flux) added to the 30 bulk-control copies; bump recovery reported.
Checks the measurer only, not field completeness.

## Visual classes (frozen, blind)

- `shell_candidate`: ALL of (1) centred, smooth, symmetric elliptical/
  lenticular core (no second nucleus, no bar/disk/spiral pattern dominating
  the body); (2) at least TWO arc features, or one arc plus a concentric
  shoulder in the radial profile at a second radius, each arc: sharp outer
  edge (brightness drops outward within ~0.3 arcsec to near the local
  background between arcs), roughly constant radius about the nucleus
  (±~25%), concave toward the nucleus, centred on the nucleus (arc curvature
  centre within ~0.5 arcsec of the nucleus), detached from the core (dark or
  much fainter gap between core edge and arc, or clear shoulder), radius
  1.0-9 arcsec; (3) not connected by a bridge/tail to any companion galaxy;
  (4) present in F158 and not contradicted in a covering second filter
  (same-radius arcs at host-like colour — a strongly blue arc alone fails
  to `lens`); (5) resting on multi-visit coadds (or passing the latent test
  if single-visit, §Checks).
- `tidal`: one-sided tail/stream or bridging light to a companion, plume
  attached to the body, arcs that wind (spiral) rather than holding radius.
- `merger`: double nucleus / two comparable bodies in a common distorted
  envelope, or arcs plus a connecting bridge to a companion.
- `lens`: single thin tangential arc (often blue, colour unlike host),
  counter-image geometry, or arc centred on a cluster/BCG rather than this
  nucleus; no concentric companion arcs.
- `disk_ring`: closed annulus in a disk plane (collisional/resonance ring),
  centred or offset nucleus in a face-on disk — ringgal/ringgalaxies territory.
- `artefact`: diffraction spike/halo of a bright star, ghost, cosmic ray,
  coverage/tile edge, or superposition of unrelated galaxies mimicking arcs.
- `smooth_no_shell`: smooth elliptical/lenticular (or undisturbed disk) with
  no arc/shoulder meeting the above — the expected bulk-control outcome.

Only `shell_candidate` counts as a candidate. Preliminary shell cases get
native-resolution zooms in F158 and the second filter (bright+faint stretch);
the zoom decision is the recorded one.

## Measurements (characterisation of shell-like cases, not re-ranking)

For every shell_candidate and every case with a radial bump (real stamps):
nucleus position (brightest smoothed pixel within 1 arcsec of catalogue
centre), bump radii/heights and azimuthal coverage at each bump, arc radius
per feature from azimuth-sector crest radii, host m158/ellipticity/semimajor/
r50 from the catalogue row, second-filter presence at the same radius.
Visual class remains the evidence; numbers characterise it.

## Known-object / novelty / dedupe checks

For every shell_candidate: Skydex `code/skydex/match.py <ra> <dec> 10` (no
index rebuild); SIMBAD cone (Harvard mirror TAP) must-return control first
through the identical code path (NGC 3923, a known shell galaxy, RA 11:51:01.6
Dec -28:48:25 — must return NGC 3923); 60 arcsec cone at the candidate;
a SIMBAD object indicating a known shell galaxy / interacting system within
10 arcsec is flagged known, not new. Query dates recorded; failures recorded
as "not checked" with reason.
Dedupe (10 arcsec, read-only lists): muse_arcs feature/inspection tables,
muse_mergers + muse_mergers2 classified positions, muse_ringgal targets,
muse_ringgalaxies targets/classifications. An overlap is reported as an
overlap with that search, not a new object here, whatever either class was.

## Latent-image test

Claims rest on multi-visit L3 coadds (visit counts tabulated per stamp);
stated inapplicable to multi-visit-coadd morphology. If any candidate rests
on a single visit, the `code/transients2/21_latent_check.py` test is applied
or its non-application stated instead of a pass.

## Draft rule

- If >=1 `shell_candidate` passes visual criteria, zoom, second-filter
  non-contradiction, known-object checks and dedupe: draft a candidates
  entry first in `skydex/muse_shellgal/` with per-object stamps.
- Else draft a scoped search/limits entry in `skydex/muse_shellgal/` stating
  the catalogue-proxy limitation plainly (no shell flag; growth saturates at
  0.8 arcsec; bright-host parent only), ranked-vs-control counts, per-class
  counts, measurer/injection results.
Either way: staging proven with planted bad file in a scratch dry run
(`if grep ...; then exit 1; fi` leftover-path test BEFORE any sed), offline
validator exit recorded, <=95 files, <4 MB total, <=500 KB/file, <=150 KB/
cutout, short_description <=120 chars. Credit (wave-10 wording):
discoverer `@pmcao, Anna Cao, Alex Cao`; found_by `@pmcao, Anna Cao and
Alex Cao, with Muse Ember 1.1 (AI agent)`; measured_by `@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent)
on the public products`. No git/PRs/submissions.

## Machine rules

Max 1 computing worker; start a worker only while 1-min load < 35
(re-read before each launch, keep 1 core free); `nice -n 19 ionice -c3`;
OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in os.environ before numpy import;
no process >~20 GB; retained disk <=~20 GB (coadds range-read and released;
stamps deleted after classification). Folders only `code/muse_shellgal`,
`work/muse_shellgal`, `skydex/muse_shellgal`. Outside queries read-only,
generic User-Agent, no personal details.

## Amendments

- A1 — 2026-12-13 (rendering only; after the 1049 stamp run, before any
  1049 sheet was viewed): 28/30 1049 stamps rendered OK; SG-1049-14 (top,
  rank 8, no rep_cell) NO_CELL and SG-1049-25 (top, rank 20, rep pixel at
  the cell corner x=4982,y=4890) NO_STAMP. Fix: (a) find_cell edge margin
  200 -> 190 px (a full 361-px stamp needs >=180); (b) if the rep pixel is
  within HALF+10 px of a cell edge, try find_cell over all family-L cells
  first and use an interior covering cell where one exists (how recorded).
  Ranking, targets, codes unchanged. Only specs that still fail after this
  are replaced by the next ranked source per the frozen rule above.
- A2 — 2026-12-13 (rendering only; after 1062 run rendered 24/30 with 6
  NO_CELL, all top targets without a rep_cell; before any 1062/1084 sheet
  was viewed; 1049 sheets had been viewed): find_cell now tests the 25
  nearest family-L cell centres (was 6) against the same >=190 px interior
  margin. Rationale: sources near cell corners can have their covering
  cell outside the 6 nearest centres in overlap regions. Targets, ranking,
  codes unchanged; replacements per A1/frozen rule only for targets that
  still fail after A2.
