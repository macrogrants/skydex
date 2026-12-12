# muse_arcs — frozen rules (written BEFORE inspecting any cluster core in this search)

Date frozen: 2026-12-12 (this session; no muse_arcs L3 core stamp had been
rendered or viewed at freeze time). What had been done before freezing:
reading AGENTS_COMMON.md, progress.md SS2/3/7, progress-muse.md, the
wave-1 muse_clusters handover and the wave-2 muse_jellyfish RULES/HANDOFF
(including the frozen 19-cluster list in
work/muse_jellyfish/results/clusters_frozen.csv), catalogue column/count
checks on work/muse_clusters/cat/sample2_*.parquet, and SIMBAD Harvard TAP
centre/control queries (below). No cluster-core pixels of programs
1061/1049/1062/1084 had been viewed for this search. Any later change is a
dated amendment stating what had already been seen.

## Scope / distinctness
Wave-3 search for giant/gravitational arcs (cluster-scale lensing) around
KNOWN clusters already in Roman fields. Distinct from: wave-1
muse_clusters (finding clusters; here clusters are given), wave-2
muse_jellyfish (member-galaxy tidal tails pointing away from centre; here
the feature is a curved arc around the centre, not attached to a member),
muse_mergers (field mergers), and the single-galaxy strong lens
`roman-j173416p731800-lens-candidate` (PR 580, RA 263.570746, Dec 73.300260,
program 1084) — that object is NOT re-claimed and is excluded (below).

Resources (binding): max 2 computing workers; start a worker only while
1-min load < 26 (re-checked before each launch); keep 1 core on kurn free;
`nice -n 19 ionice -c3`; OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1 set in
os.environ before numpy import; no process >~20 GB; retained disk <30 GB
(L3 data fetched by HTTP range requests, released per cell, never retained
whole). Own folders only: code/muse_arcs/, work/muse_arcs/,
skydex/muse_arcs/. Read-only reuse of cached catalogues/cell lists outside
own folders. No git/PRs/submissions; outside queries read-only with a
generic User-Agent (`sky-research-client/1.0`, no personal details).

## Frozen cluster list (19 clusters), centres, annulus
Selection: (a) Abell 3128 primary (program 1061, wave-1 positive-control
field); plus (b) every distinct wave-1 matched cluster name (the jellyfish
frozen list: 14 COSMOS 1049 + 1 EDFS 1062 + 3 PFAC 1084), deduplicated.
Centres are machine-copied from
work/muse_jellyfish/results/clusters_frozen.csv (wave-1 v3 peaks; SIMBAD
nearest ClG per that file). No cluster is added or removed after freezing.

Inspection footprint: disc of radius R_insp about the frozen centre
(Abell 3128: 600"; all others: 180"). Candidate annulus (frozen):
10" <= r <= R_insp. Features at r < 10" are recorded as `central`
(BCG/galaxy-scale) and can never be cluster-arc candidates. Sub-zones:
`core zone` 10-60" (giant-arc plausible for a massive cluster) and
`outer zone` 60"-R_insp (arclet/group scale; a claim there needs the
extra checks in the candidate criteria and is reported separately).

| # | prog | cluster | centre RA, Dec (deg) | R_insp / annulus | adopted z for scale (SIMBAD, below) | approx kpc/arcsec | annulus in kpc (approx) |
|---|---|---|---|---|---|---|---|
| 1 | 1061 | Abell 3128 (ACT-CL J0330.9-5228) | 52.7347, -52.4720 | 600" / 10-600" | 0.0612 (median rvz of 12 AMA2011 a3128 members in the 600" control cone; the ACT-CL entry itself lists rvz 0.44 — discrepancy recorded, member median adopted) | 1.18 | 12-708 |
| 2 | 1049 | [KLI2012] 1340 | 150.470928, 2.399176 | 180" / 10-180" | 0.8169 (nearest ClG rvz) | 7.56 | 76-1361 |
| 3 | 1049 | [KLI2012] 490 | 149.970531, 2.465842 | 180" / 10-180" | not adopted (cone hit TOP-500 cap before any ClG row — recorded as not obtained, not as absent) | — | arcsec only |
| 4 | 1049 | [KLI2012] 9 | 150.329149, 2.607509 | 180" / 10-180" | not adopted (TOP-500 cap, as above) | — | arcsec only |
| 5 | 1049 | XMMXCS J100012.3+021246.7 | 150.070610, 2.215842 | 180" / 10-180" | not adopted (TOP-500 cap) | — | arcsec only |
| 6 | 1049 | AK3 J095940.32+023112 | 149.912151, 2.507509 | 180" / 10-180" | not adopted (TOP-500 cap) | — | arcsec only |
| 7 | 1049 | [KLI2012] 935 | 150.354169, 2.007509 | 180" / 10-180" | not adopted (TOP-500 cap) | — | arcsec only |
| 8 | 1049 | [KLI2012] 681 | 150.095630, 2.415842 | 180" / 10-180" | 0.22 (nearest ClG [FGH2007] 82 rvz; a different nearby ClG than the wave-1 match) | 3.55 | 36-639 |
| 9 | 1049 | [KLI2012] 123 | 150.120650, 2.274176 | 180" / 10-180" | not adopted (nearest ClG in TOP-500 is [KLI2012] 1216 at 168", rvz 0.6866 — a different cluster; not adopted for this centre) | — | arcsec only |
| 10 | 1049 | HIROCS J100103.2+024546 | 150.270769, 2.774176 | 180" / 10-180" | 0.6952 (nearest ClG [KLI2012] 1228 rvz) | 7.13 | 71-1283 |
| 11 | 1049 | [FGH2007] 84 | 150.087290, 2.199176 | 180" / 10-180" | not adopted (TOP-500 cap) | — | arcsec only |
| 12 | 1049 | [KLI2012] 631 | 150.287449, 2.849176 | 180" / 10-180" | 0.188 (nearest ClG rvz, 153" away) | 3.14 | 31-565 |
| 13 | 1049 | [KLI2012] 1216 | 150.162350, 2.315842 | 180" / 10-180" | not adopted (TOP-500 cap at this centre) | — | arcsec only |
| 14 | 1049 | [KLI2012] 112 | 150.112310, 2.499176 | 180" / 10-180" | 0.7326 (nearest ClG [KLI2012] 515 rvz, 90" away) | 7.28 | 73-1310 |
| 15 | 1049 | [KLI2012] 176 | 150.162350, 2.115842 | 180" / 10-180" | not adopted (TOP-500 cap) | — | arcsec only |
| 16 | 1062 | NAME RRB2014 RM J035250.8-492809.2 | 58.209221, -49.450038 | 180" / 10-180" | none (nearest ClG has no rvz in SIMBAD) | — | arcsec only |
| 17 | 1084 | [SPD2011] 11001 | 262.041977, 72.786560 | 180" / 10-180" | 0.4927 (nearest ClG rvz, 157" away) | 6.06 | 61-1091 |
| 18 | 1084 | NSC J173609+723758 | 263.963693, 72.636560 | 180" / 10-180" | 0.1804 (nearest ClG rvz, 82" away) | 3.04 | 30-547 |
| 19 | 1084 | NSC J174442+734146 | 266.172232, 73.694893 | 180" / 10-180" | 0.1706 (nearest ClG rvz, 8" away) | 2.91 | 29-524 |

kpc/arcsec from FlatLambdaCDM(H0=70, Om0=0.3) at the adopted z; the frozen
quantity is the arcsec annulus — kpc values are reporting aids only and do
not change any cut. Abell 3128 centre ambiguity (alias ClG 0329.0-5242 at
~413" from the frozen centre, jellyfish RULES) stands: the frozen centre
above is used for all radii/PAs; a second-centre sensitivity note is
reported if any candidate's classification depends on it.

SIMBAD control (must-return, run before freezing): Harvard TAP POST
doQuery, cone 600" at (52.7347,-52.4720) returned 348 rows including
ACT-CL J0330.9-5228 (ClG) — query path confirmed. Results table:
work/muse_arcs/results/simbad_clusters_180.csv. The COSMOS TOP-500
truncation above is a recorded limitation of that query, not evidence of
absence.

PR 580 exclusion (frozen): no candidate may lie within 30" of
(263.570746, 73.300260) (roman-j173416p731800-lens-candidate). Features
there, if any appear in a frozen annulus (none of the 1084 frozen centres
is within ~2000" of it), are classed `excluded-PR580`.

## Rendering and inspection commitment (frozen)
ALL 19 frozen clusters are inspected; no ranked subset, no stopping after
Abell 3128. Per cluster:
- Stage A (overview): L3 F158 coadd(s) covering the inspection disc,
  downsampled x4 (0.22"/pix), arcsinh stretch
  disp = asinh((x - med)/scale), scale = max(4*MAD, (p99.5-med)/4) of the
  crop (jellyfish 03_render_inspect.py convention), frozen centre cross +
  circles at 10", 60", R_insp. Split by sky cell where the disc spans
  cells (Abell 3128 always). Cell/visit choice: the jellyfish per-cell
  F158 key (largest-nsrc visit) in work/muse_jellyfish/results/
  cells_<prog>.csv; data fetched by range requests (l3io copied into
  code/muse_arcs/), released per cell. Every Stage-A panel is viewed by
  the agent.
- Stage B (core zone): the inner 90" radius (180" diameter — covers the
  10-60" core zone plus margin) at downsample x2 (0.11"/pix), same stretch
  convention, as a 4-quadrant sheet per cluster. Every sheet is viewed.
- Stage C (zoom): every arc-like feature flagged in Stage A/B gets a
  native-resolution (0.055"/pix) zoom in F158 AND in a second filter
  covering the feature (priority F062 for 1049/1062/1061, F106 then F129
  for 1084; same cell, visit chosen from data/index/keys.tsv if the F158
  visit has no second-filter coadd). Every zoom is viewed. Features whose
  second filter does not exist are recorded as colour-unmeasured (below).
Known sensitivity limit (stated now): faint arcs below the Stage-A/B
stretch at ds4/ds2 could be missed; Stage C only zooms flagged features.
No completeness claim beyond "giant arcs at the stated stretch/scale in
the frozen discs".

## Feature recording and candidate criteria (frozen)
Every elongated feature noticed in Stage A/B inside the inspection disc
is recorded (feature table) with: cluster, prog, cell, feature centroid
RA/Dec (from the zoom or Stage-B WCS), r_centre and PA from the frozen
centre, approx length/width, major-axis PA, tau (angle between major axis
and the tangential direction at the feature, 0=tangential, 90=radial),
curvature sense (concave toward centre or not), nearest catalogue sources
(sample2) and their colours, companion check (below), and class.

A feature is an ARC CANDIDATE only if ALL hold at Stage-C zoom:
1. Elongated: length >= 5" and length/width >= 3 (measured on the zoom
   by thresholded moments / end-to-end extent; method recorded per feature).
2. Curved: visibly concave toward the cluster centre (centre of curvature
   within ~30 deg of the direction to the frozen centre); a straight
   streak fails.
3. Tangential: tau <= 30 deg.
4. Distance: 10" <= r_centre <= R_insp (core-zone features reported as
   giant-arc candidates; outer-zone features additionally need criteria
   5-8 plus a second, independent arc-like feature or a plausible
   counter-image at a consistent radius — otherwise class `arc-like` only).
5. Blue-ish (colour): with C1 = m_short - m158 (sample2; short filter =
   F062 for 1049/1062/1061, F106 for 1084 where present), either a
   catalogue source within 2" of the feature centroid has
   C1 <= (median C1 of sample2 sources with 19<=m158<=21 inside the same
   cluster annulus, snshort>=3) - 0.30 mag, OR the Stage-C pixel aperture
   colour (same aperture, both filters) satisfies the same inequality
   against the annulus median. No second-filter data => colour unmeasured
   => cannot pass (class `arc-like, colour unmeasured` at best).
6. Not tidal/merger: no pixel-connected companion galaxy (a distinct
   nucleus within ~3" of either feature end, or continuous light joining
   the feature to a galaxy) and not the arm/edge of a disk galaxy whose
   centre lies within one feature-length of the feature. Catalogue
   companion flag recorded: any sample2 source within 5" of the feature
   centroid with m158 <= m_feature + 1.0 (m_feature from the matched
   catalogue source or the pixel aperture; if neither, flag = unknown and
   the pixel check decides). A flagged companion that visibly connects
   => class `tidal/merger`.
7. Not artefact: not a diffraction spike/saturation bleed (straight,
   radial from a bright star), not a coverage edge, not a single-pixel /
   cosmic-ray chain (must be extended in both filters at the same sky
   position).
8. Seen at native resolution in F158 and at the same position in the
   second filter (Stage C).

Classes: `candidate`, `arc-like-rejected` (failed criterion named),
`tidal/merger`, `artefact`, `central` (r<10"), `excluded-PR580`,
`none` (no feature). Only `candidate` after all checks may be drafted as
a candidate (claiming the feature only — no lens model, no redshift).

## Orientation test and field controls (frozen)
Primary control is orientation. For every recorded elongated feature with
a measured tau (candidates and rejected arc-like/tidal features alike,
excluding straight spikes/artefacts whose major axis is an instrument
axis), tau is folded to [0,90]. Null (random PA): tau uniform on [0,90],
so P(tau<=30) = 1/3. Report: count tangential (tau<=30) vs radial
(tau>=60) vs intermediate, overall and split Abell 3128 / others and
core/outer zone; binomial test of the tangential fraction against p=1/3
(two-sided), and a KS test against Uniform(0,90). Lensing predicts a
tangential excess; tidal/merger arms do not preferentially align
tangentially to the cluster centre.

Field controls (frozen): 2 field discs per program (8 total; radius 180"
for 1049/1062/1084 and 180" for the 1061 control too — stated deviation
from the Abell 600" scale, controls are for the orientation/null rate),
centres > R_insp+300" from every frozen centre (Abell control >900"),
seed 20261212, chosen from the same cells/catalogue footprint before
control pixels are viewed. Rendered and inspected identically (Stage A/B
spec with a marked fake centre); elongated features recorded with tau
relative to the fake centre. Control outcome reported as the comparison
tangential fraction and feature rate per disc. Control stamps are
inspected with knowledge that they are controls (not blinded) — stated
limitation; tau is measured from the pixels, not guessed.

## Catalogue, known-object, index, latent checks (frozen plan)
Per candidate (and per arc-like-rejected feature, for the known-match
rate):
- SIMBAD Harvard TAP (POST doQuery, generic UA): must-return control =
  the Abell 3128 cone above (348 rows). Cone 60" at the feature; record
  nearest galaxy-like (otypes containing G) name/distance/otype and any
  name/otype indicating a known gravitational arc/lens or cluster.
  Failures recorded as "not checked" with reason and date (2026-12-12).
  SIMBAD check per candidate also at the nearest-cluster-centre scale is
  not needed (clusters are frozen/known by construction).
- Skydex index: rebuild if no concurrent build is running, else use the
  existing version and record it; `code/skydex/match.py <ra> <dec> 30` per
  candidate. The PR 580 exclusion is applied before any novelty claim.
- Latent (persistence) images: claims rest on L3 sky-cell coadds stacking
  many exposures, not a single exposure/visit, so the AGENTS_COMMON
  single-date predecessor-exposure test does not directly apply; stated
  explicitly in any draft. Multi-visit coadds: a latent would have to
  survive stacking at the same sky position in two filters — for any
  candidate resting on a coadd, the number of visits/exposures in the
  coadd (from the L3 header/meta) is recorded, and if a candidate rests
  on effectively one visit this is stated as a limitation (no
  predecessor test is claimed unless actually run).
- NED/VizieR lens catalogues (COWLS/lenscat etc.): NOT planned; recorded
  as not checked if no candidate passes SIMBAD+Skydex (a pass would need
  them before drafting — coordinator decision).

## Reporting / draft rule (frozen)
Final report: clusters/area inspected (disc areas + cells), features by
class, orientation test (real vs Uniform(0,90) vs field controls),
candidates or none with per-feature evidence, known matches, failures/
not-checked, paths. If >=1 candidate passes all frozen criteria and
checks: draft a candidates-only entry in skydex/muse_arcs/ (no lens
model/redshift claimed) with staging script (<=95 files, <4 MB total,
<=500 KB/file, <=150 KB/cutout, short_description <=120 chars, default
three-name credit per AGENTS_COMMON 2026-12-11 section, planted-bad-file
proof in a scratch dry-run, offline validator exit recorded). If none:
draft a scoped search/limits entry in skydex/muse_arcs/ in the same
format (coordinator decides publication). Either way the feature table
and orientation counts are in work/muse_arcs/results/.

## Amendments
- A2 — 2026-12-12 (after viewing the empty CTRL1049_1/2 panels; no control
  disc pixels of those two controls had been inspected because coverage was
  0.16/0.02 and 0.0005/0.0 in Stage A/B): the two 1049 control centres are
  replaced by exact sky-cell centres (ra_c/dec_c from cells_1049.csv)
  satisfying the same frozen distance constraints (>R+300" from every frozen
  centre, >500" from each other), rendered identically. The original empty
  discs are reported as failed controls (inspected area ~0), not as
  zero-feature controls. Reason: the seeded ±100" offsets landed in
  inter-visit footprint gaps; no feature information was seen or used.
  CTRL1061_1 (coverage 0.49/0.48) is retained as a partial control and
  reported with its coverage.
- A3 — 2026-12-12 (after A2 replacements also failed: coverage 0.135/0.006 and
  0.037/0.0; single-cell fetches show the two hint cells' chosen visits cover
  only 8% and 2% of the cell, centres uncovered): replacement 1049 controls
  are selected in seeded order (seed 20261213 over cells_1049.csv) subject to
  the same frozen distance constraints AND central finite-pixel fraction
  >0.90 (central 1000x1000 px of the chosen-visit F158 coadd). Selection uses
  coverage counts only; no pixel image is viewed before centres are frozen
  in results/controls_1049_fix2.csv. Original and A2 discs remain reported
  as failed controls.
- A1 — 2026-12-12 (after viewing only the two 1062-cluster panels, before any
  other cluster/control panel): recording-set clarification for the
  orientation test. `Elongated feature` in the orientation test = an
  arc-like curved feature, a tidal/merger arm, or an elongated feature that
  could plausibly be mistaken for an arc at Stage A/B. Ordinary centred
  edge-on disk galaxies (nucleus centred in the elongated light, no
  curvature away from their own centre) are not recorded as features;
  spikes/artefacts are excluded as frozen. No candidate criterion changes.
  Reason: centred edge-on disks are field galaxies present everywhere and
  would swamp the arc/tidal orientation statistic the test is designed for.
