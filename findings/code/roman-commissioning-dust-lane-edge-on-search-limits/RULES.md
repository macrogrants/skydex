# muse_dustlane - frozen rules

Frozen: 2026-12-12 (wave 5). Written before any galaxy was ranked for this
search and before any pixel stamp for this search was rendered or viewed.
Amendments are dated below with what had already been seen at that point.

**Amendment A1, 2026-12-12 (before any pixel inspection).** The first
catalogue build (no stamp rendered or viewed) showed the 1084 top-20
dominated by semimajor 6-21 arcsec sources - merged segmentation trails
of the kind that took 19/20 of the mergers 1084 top-20 as artefacts -
far larger than the 9.96 arcsec stamp and than the 99.9th percentile
semimajor of the 1084 parent (11 arcsec; median 0.83). Parent
additionally requires semimajor <= 3.0 arcsec. This removes 713 of
28,974 in 1084 and 1 in 1049; ranking order of the remainder and all
other cuts are unchanged. No pixel had been viewed when this was made.

Idea: edge-on disk galaxies with a visible dust lane in the Roman deep
fields 1062 (EDFS/HLTDS), 1084 (PFAC) and 1049 (COSMOS), found by an
ellipticity-ranked pixel census. Distinct from muse_mergers (disturbed /
merging systems, PR 741): this search's parent population is the mergers
search's *undisturbed* / not-clear class - smooth, undisturbed edge-on
disks. Boundary: any position within 10 arcsec of a mergers draft/clear
position (work/muse_mergers/clear.csv: MM-1062-08, MM-1062-13,
MM-1084-19) is deduped and reported as overlapping, not new. Skydex index
checked via `code/skydex/match.py` only (no index rebuild; other agents
work in parallel).

## Parent sample (per field, cached catalogues only, read-only reuse)

Input: the consolidated parent tables built by muse_mergers from the
cached L3-cell L4 catalogues in `work/highz/cat/<prog>/`
(`work/muse_mergers/parent_<prog>.parquet`, read-only here; medians over
f158 rows per consolidated source, nrows>=3 and >=2 visits already
imposed there per its Amendment A1). Columns used: `m158`
(from kron/aper08 flux), `sn08`, `extf` (is_extended fraction),
`semimajor`, `semiminor`, `ellipticity`, `r50`
(fluxfrac_radius_50), `nn_distance`, `psf_flags`.

A consolidated source enters this search's parent sample iff ALL hold
(cuts from catalogue schema and Roman WFI scales - pixel 0.055 arcsec,
F158 PSF FWHM ~0.15-0.2 arcsec - not from any survivor distribution):

- magnitude: 18.0 <= m158 <= 23.5 (a dust lane must be bright enough in
  surface brightness to be resolvable; fainter than 23.5 is not claimed);
- signal-to-noise: sn08 >= 15;
- extended: extf > 0.5;
- ellipticity: median ellipticity >= 0.60 (b/a <= 0.40, i.e. close to
  edge-on for a thin disk);
- size: median semimajor >= 0.35 arcsec and median r50 >= 0.20 arcsec;
- neighbour isolation: median nn_distance >= 2.0 arcsec (a lane mimic by
  a close companion inside the segmentation footprint is excluded at
  catalogue level; pixel judgement still applies);
- not PSF-bad: median psf_flags == 0. `image_flags` (incl.
  OTHER_BAD_PIXEL) is NOT a cut, per AGENTS_COMMON.md.
- repeat detections inherited from the mergers parent: nrows >= 3 f158
  rows over >= 2 visits.

## Ranking (catalogue statistic, frozen)

Per field, percentile ranks (0-1, ties averaged) of three quantities,
fixed weights: score = 0.5*pct(ellipticity) + 0.3*pct(log10 semimajor)
+ 0.2*pct(-m158). No pixel information enters the ranking. Ranked
descending per field, taken greedily with >= 2.0 arcsec minimum
separation between selected sources in a field.

## Ranked subset commitment (frozen number)

**Top 20 per field (60 galaxies), ALL inspected.** Plus **10 random
controls per field (30 total)** drawn with seed 20261212 from this
search's parent sample excluding the top-20 and anything within
2 arcsec of a top-20 source, rendered and classified identically.
Controls estimate the bulk dust-lane rate among ellipticity-cut
parents. If a top-20 source cannot be rendered, the failure is recorded
and counted; replacement by the next ranked source is allowed only for
a render failure, is recorded, and the failed source stays in the
counts. No member is dropped after inspection. The full frozen top-20
in all three fields is inspected; the search does not stop at the
first clear case.

## Stamps

181x181 px (9.96 arcsec) cutouts centred on the catalogue centroid from
family-L L3 sky-cell coadds, F158 primary, up to 3 visit coadds per
filter (catalogue detection within 0.5 arcsec in that cell/visit/filter,
largest exposure first; mergers Amendment-A2 fallback if no catalogue
detection: the cell's largest-exposure visits, stamp kept only if >=50%
finite pixels), each cutout minus its median, inverse-variance combined
by robust pixel scatter. F106 rendered the same way where a covering
coadd exists (mergers found none in 1049); F062 is not a covering filter
in these L3 cells for this sample and is rendered only if a covering
coadd is already in the cell metadata at render time - otherwise its
absence is recorded, not fetched separately. Coadds are read by HTTP
range requests and are not retained. Number of visit coadds per stamp
is recorded.

Second-pass zooms: for every galaxy classified edge-on (any lane class)
a central zoom (bright and faint stretch) is rendered from the same
stamp arrays for the final lane/no-lane decision; the zoom decision is
the recorded one.

## Visual classification classes (frozen, blind sheets)

Sheets carry only a code (DL-<prog>-<NN>) and field; magnitudes, sizes
and scores are not printed; inspection order shuffled (seed 20261212).
Classes:

- `dustlane_clear`: an edge-on disk (bright, elongated, thin) split
  along its major axis by a dark linear lane that follows the major
  axis, is clearly darker than the disk light immediately above/below
  it, and extends over a substantial fraction of the disk length.
  Must be visible in F158 and, where a second filter (F106/F062)
  covering coadd exists, present and not contradicted there. Where only
  F158 exists (expected in 1049), a clear F158 lane counts as clear but
  is flagged `single_filter` in every table and in any draft.
  Not a companion gap, not a merger bridge, not a diffraction spike,
  not a coverage edge.
- `edgeon_nolane`: edge-on disk (elongated thin bright disk) with no
  such dark lane at either stretch, or only a marginal/ambiguous
  darkening that does not split the disk.
- `not_edgeon`: not an edge-on disk - round/face-on galaxy, irregular,
  clumpy, disturbed/merging morphology, or a pair/projection; includes
  undisturbed face-on disks.
- `artefact_blend`: diffraction spikes / saturated-star halo, cosmic
  ray or detector artefact, coadd coverage edge, or an unrelated
  superposition whose apparent elongation/lane is produced by the blend.

Only `dustlane_clear` counts as a candidate. For each clear case, PA
(position angle of the major axis/lane, deg E of N, estimated from the
stamp) and lane length (arcsec) are recorded from the image.

## Controls and sanity checks

- Bulk rate: dustlane_clear fraction among the 30 random controls
  (same parent cuts, unranked) vs among the top-20s. Small-N binomial
  uncertainty stated. A top-20 clear rate not exceeding the control
  rate is not evidence for an edge-on dust-lane population excess;
  individual clear cases are still reported as cases with that caveat.
- Mirrored stamps: pixel asymmetry A (180-deg rotation statistic as in
  muse_mergers) recomputed on every F158 stamp and on its left-right
  mirror; agreement required to <1e-6 relative (mirror max error
  reported). Mismatch = code fault, reported, stamps re-rendered.
- Lane-profile statistic (characterisation, not re-ranking): for every
  stamp, second moments within r<=2 arcsec give a major-axis PA; the
  profile perpendicular to that axis through the centre (summed along
  the inner major axis) gives a lane depth = dip at the axis relative
  to the brighter of the two side maxima within +-1.0 arcsec. Reported
  per object in tables; visual class remains the evidence.

## Injection plan

Feasible and committed: 12 synthetic stamps (6 with a lane, 6 without)
are built from a smooth edge-on disk model (exponential along the major
axis, sech^2 across, convolved with a ~0.18 arcsec Gaussian PSF,
noise matched to a typical stamp robust scatter), half at random PAs.
Lane cases have a dark Gaussian lane along the major axis suppressing
the mid-plane light by 40-70%. They are shuffled blind with codes in
the same sheet format and classified by the same eye/class definitions
before the truth key is opened. Recovery = fraction of lane synthetics
called dustlane_clear and fraction of no-lane synthetics NOT called
clear. This measures the visual classifier on this stamp format, not
completeness in the real fields (real lanes have clumpy dust, bulges
and varying inclination); stated as such wherever used.

## Known-object and novelty checks

For every dustlane_clear (and any edgeon_nolane near-miss considered):
SIMBAD cone (Harvard mirror TAP) at 10 arcsec with a must-return
control cone (known edge-on, e.g. NGC 4631) through the same code path
first - an empty/failed control makes results "not checked", recorded
plainly. Skydex cone via `code/skydex/match.py`. Dedupe vs mergers
clear positions within 10 arcsec. A clear case matching a known
edge-on galaxy in SIMBAD or a Skydex entry within 10 arcsec is known,
not new - reported as a known recovery (positive control), not a
candidate.

## Latent-image test

Candidates rest on multi-visit L3 coadds (visit counts recorded per
stamp). Coadds multi-visit: the latent/persistence test is therefore
stated as inapplicable to a morphology claim on a multi-visit coadd
(no single exposure rests the claim); if any reported candidate rests
on a single visit coadd, the test of `code/transients2/21_latent_check.py`
must be applied or its non-application stated instead of a pass.

## Draft rule

- If >=1 dustlane_clear passes the visual criteria, is not known, not
  a mergers overlap, and rests on multi-visit coadds (or passes the
  latent test), draft a candidates entry in `skydex/muse_dustlane/`.
- Else draft a scoped limits/non-detection entry (coordinator decides).
Staging limits: <=95 files, <4 MB total, <=500 KB per file, <=150 KB
per cutout, short_description <=120 chars, default three-name credit
unless a wave exception applies. Staging script carries the
`if grep ...; then exit 1; fi` leftover-path test, proven by a planted
bad file in a scratch dry run, followed by the offline validator.

**Amendment A2, 2026-12-12 (injection geometry only; no real stamp
reclassified by it, injection truth still unopened).** The v1 synthetic
disks (sech^2 half-width 2.2 px) are thinner than the injected lane
(sigma 1.6 px convolved), so the lane suppresses the whole disk width
rather than splitting it - not representable as a dust-lane split.
Before the v1 truth key was opened, v2 injections were built with a
thicker disk (sech^2 half-width 5 px, smaller bulge) shuffled blind
with a new seed; v1 is retained and reported as a failed design.

**Amendment A3, 2026-12-12 (injection v3; truths v1/v2 still unopened).**
v2 lane depths 0.45-0.70 on a 5 px half-width disk do not dip below the
off-plane disk light at +-5 px, so they also do not split the disk.
v3 (new seed, still blind) uses disk half-width 7 px, lane sigma
2.5 px, suppression depth 0.75-0.90 at the mid-plane - the regime of a
visually split lane. v1/v2 are retained and scored as failures.
