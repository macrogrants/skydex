# muse_ringgalaxies — frozen rules (collisional ring galaxies)

Frozen: 2026-12-12 (wave 7). Written before any ranking for this search was
taken and before any stamp for this search was rendered or viewed.
Step-zero aggregate catalogue counts/quantiles in the read-only
`work/muse_mergers/parent_<prog>.parquet` tables preceded this freeze
(counts of stated parent cuts only); no ranked survivor, stamp or sheet
for this search had been seen. Amendments below are dated with what had
already been seen.

Target class: **collisional (Cartwheel-like) ring galaxies** in Roman deep
fields 1062 (EDFS/HLTDS), 1084 (PFAC) and 1049 (COSMOS): a face-on annulus
in the disk plane around a nucleus displaced from the ring's geometric
centre, produced (inferred, not measured here) by a companion passage.

## Boundaries (stated before inspection)

- **vs muse_polarrings (wave-7 sibling):** polar rings are rings around a
  host at a large position-angle offset from the host disk (near-polar
  plane, typically seen around an S0/lenticular, ring major axis strongly
  misaligned with the host). This search is only for rings **in the disk
  plane of a face-on disk galaxy**: ring ellipticity low (face-on window
  below), ring and host share the disk plane, nucleus inside the ring but
  offset from its centre. A candidate whose ring is inclined relative to
  an edge-on/inclined host, or whose "ring" is a polar structure around a
  spindle-shaped host, belongs to polarrings, not here. At freeze time
  (2026-12-12) no `code|work|skydex/muse_polarrings` outputs existed;
  positions will be deduped against polarrings outputs if they appear
  before the draft is written (checked again at draft time, recorded in
  HANDOFF.md), and any overlap within 10 arcsec is reported as polarrings
  territory, not claimed here.
- **vs muse_ringgal (wave 8, already published as
  `roman-commissioning-ring-galaxy-search-limits`, Skydex index commit
  fc25b1f):** that census searched all ring morphologies (centred
  resonance rings included) in the same three fields with a size-residual
  ranking, top 15/field + equal controls, and found 1 ring_clear, 2
  resonance_ring and 0 collisional_candidate among its top 45, with a
  published candidate at 264.920845,+73.023035 (RG-1084-04). This search
  differs by requiring the collisional signature specifically (offset
  nucleus, §Visual classes), a brighter face-on parent, a different
  catalogue ranking (aperture-growth + segmentation anomalies, no
  neighbour-isolation cut), and top 20/field. Every candidate here is
  deduped within 10 arcsec against that entry's inspected positions
  (read-only `work/muse_ringgal/targets.csv`): an overlap position is
  reported as an overlap with the published census, not as a new object,
  whatever class either search assigned it.
- **vs muse_mergers (PR 741):** double nuclei / tidal bridges are
  mergers, not rings; its 3 clear positions are deduped within 10 arcsec.
- **vs muse_dustlane (PR 823):** edge-on disks (ellipticity >= ~0.6) are
  the opposite inclination window and are excluded by the face-on cut.

## Parent sample (per field, catalogue only, read-only reuse)

Input: muse_mergers consolidated parents
(`work/muse_mergers/parent_<prog>.parquet`: medians over f158 rows,
nrows>=3 over >=2 visits already imposed there; AB = 31.4-2.5log10(flux);
pixel 0.055 arcsec, F158 PSF FWHM ~0.15-0.2 arcsec). A source enters iff
ALL hold (cuts from schema/scales, not from survivors):

- magnitude: 18.0 <= m158 <= 22.5 (bright enough that an annulus, an
  interior gap and an offset nucleus are resolvable/classifiable);
- signal-to-noise: median sn08 >= 12;
- extended: median is_extended fraction > 0.5;
- **face-on subset: median ellipticity <= 0.40** (b/a >= 0.60; a
  collisional ring seen inclined collapses toward a lane and its radius/
  offset cannot be measured; this is the stated low-ellipticity window);
- size: 0.50 <= semimajor <= 3.5 arcsec and r50 >= 0.35 arcsec (ring
  radius must exceed several PSF widths; the upper bound caps the
  bright-star trail segments that dominate unbounded size sorts in 1084
  — see mergers HANDOFF: 19/20 artefacts in its 1084 top-20);
- not PSF-bad: median psf_flags == 0. image_flags NOT a cut
  (AGENTS_COMMON.md: OTHER_BAD_PIXEL cost measured elsewhere).
- No nn_distance cut: a passing intruder/spoke companion may be a
  catalogue neighbour inside the segment; isolation is assessed at
  pixel level instead (§Visual classes, artefact_blend).

Step-zero counts for the bright face-on subset
(m158<=22.5, ellipticity<=0.40, semimajor>=0.35, before the sn/size
window above): 1049: 7,733 of 64,073; 1062: 14,975 of 90,041;
1084: 27,334 of 217,586. All fields feasible; no field dropped.

## Ranking (catalogue statistic, frozen before inspection)

Ring-like catalogue anomalies (equal weights). A collisional ring puts
much of the flux at radii of ~0.5-3 arcsec rather than in the centre, so,
relative to a smooth face-on disk of the same catalogue size, it should
show: large aperture growth aper08/aper02 (flux outside the 0.2 arcsec
aperture), large segmentation area, large half-light radius r50, large
semimajor, and low ellipticity. Score per field = sum of per-field
percentile ranks (0-1, ties averaged) of:

1. log10(growth), growth clipped to [10^-0.5, 10^1.5];
2. log10(segment_area);
3. log10(r50);
4. log10(semimajor);
5. -ellipticity.

No pixel information in the ranking. Greedy >=2.0 arcsec separation
within a field when taking the ranked subset.

## Inspection commitment (frozen numbers)

**Top 20 per field (60) plus 10 random controls per field (30), 90
stamps total, every one rendered and visually classified.** Controls:
seed 20261212, drawn from the same parent excluding the top-20 and
anything within 5 arcsec of a top-20 source. Sheets carry only a blind
code (CR-<prog>-NN) and field; kind/rank live only in targets.csv;
inspection order shuffled (same seed). Render failure: recorded and
counted; replacement by the next ranked source only for a render
failure, recorded. No member dropped after inspection; N not expanded
after seeing stamps. If the top-20 minus controls clear-collisional
rate does not exceed the control rate, no population claim is made
(individual clear cases still reported, labelled).

## Stamps

181x181 px (9.96 arcsec) family-L L3 sky-cell coadds (copied photlib
range-request logic in this folder; coadds not retained, deleted after
use by construction). F158 primary; second filter where covering:
F106 (1062/1084) and F062 (1049) rendered the same way. Up to 3 visit
coadds per filter (catalogue detection within 0.5 arcsec, largest
exposure first; mergers Amendment-A2 fallback: cell's largest-exposure
visits if no catalogue detection exists, kept only if >=50% finite,
recorded). Each cutout median-subtracted, inverse-variance combined by
robust scatter. Visit counts recorded per stamp. Second-pass zooms
(bright+faint stretch) for every preliminary clear/probable collisional
case; the zoom decision is the recorded one.

## Visual classes (frozen, blind)

Ring radius R is the mean radius of the annulus crest measured on the
stamp (§Measurements). "Offset nucleus" means the distinct central
nucleus peak is displaced from the ring's geometric centre by
>= 0.15*R and >= 0.20 arcsec, but remains inside the ring (< 0.6*R).

- `clear_collisional`: a closed or near-closed annulus (azimuthal
  coverage >= 270 degrees at a roughly constant radius, crest radius
  variation with azimuth <= ~40% of R) around an **offset nucleus** as
  defined above, face-on presentation (ring ellipticity <= ~0.4),
  interior surface brightness below the ring crest over most of the
  enclosed area, R resolvable (0.5-3.5 arcsec), present in F158 and not
  contradicted in a covering second filter, resting on multi-visit
  coadds (or passing the latent test if single-visit). Spokes (faint
  radial bridges nucleus-to-ring) support, but are not required for,
  this class. An intruder companion outside the ring near the ring
  plane also supports it but is not required.
- `probable_collisional`: annulus coverage 180-270 degrees at roughly
  constant radius with an offset nucleus, or a closed annulus whose
  nucleus offset is present but < 0.15*R / ambiguous at sheet stretch.
  Reported separately; counts as a candidate only if the zoom confirms
  the clear criteria — the zoom decision and reason are recorded.
- `resonance_or_spiral_ring`: closed/near-closed annulus but with a
  **centred** nucleus and/or a bar or two-arm spiral pattern feeding it
  (resonance ring), or an annulus whose crest radius winds steadily
  with azimuth (spiral arm arc masquerading as a ring). NOT collisional;
  reported separately, never counted clear here. This is the class the
  published ringgal census mostly found.
- `faceon_disk_spiral`: smooth face-on disk, open spiral arms,
  irregular/clumpy galaxy, merger/disturbed system with no annulus at
  roughly constant radius, or a centred ring too faint/small to meet
  the criteria above. Includes undisturbed disks.
- `artefact_blend`: bright-star trail/spike/saturation halo (1084 is
  trail-rich; a linear feature crossing the stamp, or spikes from a
  bright star in/near the stamp, is this class however ring-like the
  intersection), cosmic ray, coverage/tile edge, diffraction-spike
  arcs, or an unrelated superposition/pair whose apparent annulus is a
  blend of two or more undistorted galaxies with a dark gap.

**Spiral-arm vs ring distinction (stated criterion):** a ring crest
stays at roughly constant radius (±~40% of R) through >= 270 degrees
(clear) — a spiral arm's radius grows monotonically with azimuth and
the feature is open (it leaves the annulus radius and connects to the
disk/bar pattern). If the bright feature winds by more than ~40% in
radius over its bright arc, or terminates by winding into the centre
or out of the stamp, it is spiral, not a ring, however round the
brightest segment looks. A resonance ring is closed but centred and
bar-fed; a collisional ring is closed (or near-closed) with the
nucleus measurably off the geometric centre.

## Measurements (characterisation of ring-like cases, not re-ranking)

For every clear/probable case (and resonance cases, for the record):
on the combined F158 stamp, (i) nucleus peak = brightest smoothed
pixel within 1.0 arcsec of the catalogue centre; (ii) ring centre and
radius R from the azimuthal surface-brightness profile about the
nucleus: crest radius of the radial profile (0.5-3.5 arcsec search)
refined by the centroid of crest pixels; (iii) nucleus offset = distance
nucleus-peak to fitted ring centre, in arcsec and as a fraction of R;
(iv) azimuthal coverage = fraction of 24 azimuth sectors in which the
annulus annulus-band mean at R exceeds the interior (r < 0.5R) mean.
Asymmetry A (180-deg, r<=2 arcsec) with mirrored-stamp sanity
(<1e-6 relative) on every stamp. Visual class remains the evidence;
these numbers characterise it. Measurement-method check: synthetic
annulus stamps (known R = 0.8/1.2/1.8 arcsec, known offsets 0 and
0.3*R, noise matched to stamp scatter) run through the same measurer;
recovered-vs-true radius/offset reported. This checks the measurer,
not field completeness.

## Known-object / novelty checks (controlled)

For every clear/probable case: SIMBAD cone (Harvard mirror TAP, the
path that answered in this project) at 10 arcsec through a validated
path — must-return controls first through the identical code path:
Cartwheel Galaxy (RA 9.420, Dec -33.716, known collisional ring) and
Hoag's Object (RA 214.475, Dec +21.578, known ring), 60 arcsec cones;
an empty/failed control invalidates empty answers and is reported as
"not checked". Known ring galaxies matching within 10 arcsec are
flagged as known recoveries (positive controls), not new candidates.
Skydex via `code/skydex/match.py` only (no index rebuild), plus the
10-arcsec dedupes vs muse_ringgal inspected positions, muse_mergers
clear positions and muse_polarrings outputs if present (§Boundaries).
Query dates recorded.

## Latent-image test

Claims rest on multi-visit L3 coadds (visit counts tabulated per
stamp). Stated as inapplicable to morphology on multi-visit coadds;
if any candidate rests on a single visit coadd, the test of
`code/transients2/21_latent_check.py` is applied or its
non-application stated instead of a pass.

## Draft rule

- If >= 1 `clear_collisional` passes the visual criteria, the zoom,
  second-filter non-contradiction, and the known-object checks (not a
  known ring galaxy, not a 10-arcsec overlap with the ringgal census,
  mergers clears or polarrings), draft a candidates entry in
  `skydex/muse_ringgalaxies/`.
- Else draft a scoped limits entry (coordinator decides publication):
  ranked-vs-control clear/probable counts, per-class counts per field,
  the 1084 trail failure mode if present, measurer check results, and
  the sensitivity scope (bright, face-on, resolvable-radius parents
  only; faint/small/low-surface-brightness collisional rings and
  rings outside the frozen parent/ranking are not excluded).
Staging proven: leftover-path test written `if grep ...; then exit 1;
fi`, planted bad file in a scratch dry run must make it exit 1, clean
restage exit 0, offline validator exit 0. Limits: <=95 files, <4 MB
total, <=500 KB per file, <=150 KB per cutout, short_description
<=120 chars. Credit: three-name default in AGENTS_COMMON.md, updated
for this wave to Muse Ember 1.1 wording per progress-muse.md
("Muse Ember 1.1 only" for entries of this coordinator; entry credit
lines state the analysis was carried out by Muse Ember 1.1 (AI agent)
on the public products — see AGENTS_COMMON.md credit block as amended
by the wave instructions in HANDOFF at draft time). No git/PRs.

Amendments: (none yet)
