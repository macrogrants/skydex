# muse_mergers2 — frozen rules (trail-masked merger re-ranking in PFAC 1084)

Frozen: 2026-12-13 (wave 7), BEFORE any new ranking was computed, any bright-star
mask statistic on the new survivors was looked at, or any new cutout was rendered
for this search. Amendments below are dated with what had already been seen.

Prior-exposure disclosure (binding for all claims in this search): wave 4
(`muse_mergers`, PR 741) inspected the PFAC 1084 frozen top-20 and found
19/20 artefact_blend (bright-star trails/spikes) and 1 undisturbed, 0 clear,
0 disturbed. Wave 4 also inspected 10 random 1084 controls, of which one was a
clear merger, MM-1084-19 (RA 263.624168, Dec +73.132090; parent rank 95682),
already published in PR 741. That object is NOT re-claimed here under any
circumstance; any new top-20 entry within 2 arcsec of it is de-duplicated
against it and reported as the wave-4 case. The mask geometry below was chosen
from (a) the wave-4 failure mode as already documented (diagonal/vertical
trails and spikes in the 1084 top-20 stamps, `work/muse_mergers/HANDOFF.md` and
`classifications.csv`, read-only), and (b) the read-only transients2 measurement
of the WFI spike pattern (`code/transients2/p1084x_spikes.py`: twelve spikes in
detector coordinates at 60k +/- 12 deg, and a measured reach of order 100 arcsec
for a G 8.2 star). It was NOT tuned by looking at the new masked ranking: the
mask is applied once, exactly as written here, and the result is reported
whether or not the artefact fraction falls.

## Parent sample (identical to wave 4, PFAC 1084 only)

Read-only reuse of the wave-4 parent file `work/muse_mergers/parent_1084.parquet`
(217,586 sources). No parent cut changes: that file already embodies the wave-4
frozen cuts including amendment A1 (F158, AB 18.0-24.0, median aper08 S/N >= 8,
median is_extended fraction > 0.5, semimajor and r50 >= 0.12 arcsec, median
psf_flags == 0, nrows >= 3, nvis >= 2; see `work/muse_mergers/RULES.md`).
Fields 1049 and 1062 are NOT re-ranked here; this search is PFAC 1084 only,
because the documented ranker failure is specific to 1084 (1049 top-20:
0 artefact trails of this kind dominating; 1062 top-20: 2 clear found).

## Bright-star trail/spike mask (NEW, applied BEFORE ranking)

### Bright-star catalogue

Consolidated from the same cached F158 L3-cell L4 catalogues as the wave-4
parent (`work/highz/cat/1084/`, read-only), grouped on the identical 0.5 arcsec
grid (`round(ra*7200), round(dec*7200)`), with per-group medians. A consolidated
source is a mask bright source iff ALL of:
- nrows >= 3 F158 rows and >= 2 distinct visits (same repeat requirement as A1);
- median aper08_flux/aper08_flux_err >= 8;
- m158 < 19.0, with flux = median kron_flux if positive else median aper08_flux,
  m = 31.4 - 2.5 log10(flux/nJy) (identical flux definition to the parent);
- median is_extended fraction <= 0.5 (point-like; this selects stars, not the
  extended trail segments themselves, which are in the parent sample).
No psf_flags cut is applied to bright sources (saturated stars are exactly the
ones that grow spikes, and may be flagged). Position = median ra/dec of the group.

### Geometric mask (per bright source, position angle east of north)

A parent candidate is MASKED if any bright source satisfies either:
1. **Core/halo circle:** separation <= R_core(m158), any position angle, with
   - m158 < 15.0:        R_core = 60 arcsec, R_spike = 180 arcsec
   - 15.0 <= m158 < 17:  R_core = 40 arcsec, R_spike = 120 arcsec
   - 17.0 <= m158 < 19:  R_core = 25 arcsec, R_spike =  75 arcsec
2. **Spike corridor:** R_core < separation <= R_spike(m158) AND the position
   angle from the bright source to the candidate, taken modulo 180 deg, lies
   within 10 deg of one of the six axes PA_axis in {0, 30, 60, 90, 120, 150} deg
   (i.e. twelve directed wedges, both sides of the star).

Rationale for the wedge set (stated before application): the measured detector
pattern has twelve spikes; PFAC L3 coadds combine up to three visits taken at
different roll angles, so in the sky frame the spike azimuths are smeared by the
roll spread. Six axes every 30 deg with a 10 deg half-width (covering 120 of
180 deg of azimuth, modulo 180) is a deliberately conservative superset of any
single-roll sky-frame spike pattern. The tiered radii scale the mask reach with
brightness, anchored on the measured ~105 arcsec reach for a G 8.2 star scaled
down to AB 17-19 stars. The cost — real mergers near bright stars are also
removed — is measured and reported (masked fraction of the parent).

The bright catalogue is point-like (extf <= 0.5) and the parent is extended
(extf > 0.5) on the same consolidated groups, so no parent source masks itself;
the nearest bright source (separation, PA, magnitude) is recorded for every
parent source regardless.

## Ranking score (unchanged from wave 4; masking only)

The wave-4 frozen score is reused EXACTLY as stored in the parent file:
score = sum of the five per-field percentile ranks (ellipticity, log10
semimajor, log10 segment_area, log10 aperture growth clipped to [-0.5, 1.5],
-log10 nn_distance), equal weights, percentiles computed over the FULL wave-4
parent as frozen then. No percentile is recomputed on the masked subset, no
component, weight, threshold or class changes — the ONLY change from wave 4 is
that masked sources are removed from the ordered list before the top-N is taken.

Selection: order the parent by the stored wave-4 score descending (ties as in
the wave-4 file order), drop masked sources, then apply the identical greedy
2 arcsec minimum-separation rule used in wave 4.

## Committed inspection set

**Top 20 of the new masked ranking (1084 only), all of them.** Every one is
rendered and visually classified; none is dropped after inspection. Overlap
with the wave-4 inspected 1084 set (its top-20 plus its 10 controls, 30
positions) is computed at 2 arcsec and reported. MM-1084-19
(263.624168, +73.132090) is de-duplicated: if it (or any source within 2 arcsec
of it) appears, it is reported as the already-published wave-4 control case and
never re-claimed.

## Stamps, zooms and pixel statistics (identical procedure to wave 4)

181 x 181 px (9.96 arcsec) stamps centred on the catalogue centroid from
family-L L3 sky-cell coadds, F158 primary and F106 where covering coadds exist,
up to 3 visit coadds per filter (catalogue detection within 0.5 arcsec in that
cell/visit/filter, highest exposure first; wave-4 amendment A2 fallback applies
unchanged: if no catalogue-detection visit exists for a cell, that cell's
largest-exposure f158 then f106 visits, stamp kept only if >= half its pixels
are finite). Each cutout median-subtracted, inverse-variance combined by robust
pixel scatter; coadds read by HTTP range requests and not retained.
Asymmetry A (r <= 2 arcsec, 180-deg rotation) and clumpiness S (r <= 1 arcsec,
5x5 boxcar) computed exactly as in wave 4, including the mirrored-stamp sanity
check, as characterisation only (not re-ranking). Number of visit coadds per
stamp is recorded; any candidate resting on a single visit gets the
latent-image test (`code/transients2/21_latent_check.py` logic) or is stated
not checked — multi-visit coadd candidates are exempt as in wave 4.

Zooms for every `disturbed` and `clear_merger` case: F158 and F106 (where
present) at bright and faint stretches, as in wave 4 (`04_zoom.py` procedure).
All 20 stamps are inspected on contact sheets before zooms; inspection does not
stop at the first clear case.

## Visual classification classes (identical to wave 4, frozen)

- `clear_merger`: unambiguous tidal tail, bridge, shell or common envelope
  connecting two nuclei/components, or two comparable nuclei inside one
  distorted common envelope; visible in F158 and, where F106 exists, not
  contradicted by F106. A mere close pair with a dark gap and two undistorted
  discs is NOT clear.
- `disturbed`: asymmetric, clumpy or lopsided light without an unambiguous
  tail/bridge/double nucleus connecting light.
- `undisturbed`: smooth, regular light consistent with a single relaxed galaxy
  (including a separated projection pair with a clear gap, noted in comments).
- `artefact_blend`: diffraction spikes / saturated-star halo or trail, cosmic-ray
  or detector artefact, coverage edge, or unrelated superposition with no
  connecting distorted light.

Only `clear_merger` counts as a merger candidate for a draft. `disturbed` is a
rate only.

## Known-object and novelty checks (per clear case, identical paths to wave 4)

For every NEW `clear_merger` (i.e. not within 2 arcsec of MM-1084-19 and not a
wave-4 published case): SIMBAD cone search via the Harvard mirror TAP
(`https://simbad.harvard.edu/simbad/sim-tap/sync`) at 10 and 60 arcsec, with the
must-return control cone run first through the identical code path (Antennae,
RA 180.47, Dec -18.88, radius 120 arcsec, as corrected in wave 4; an empty/failed
control invalidates empty answers and is reported as "not checked"); Skydex index
cone via `code/skydex/match.py` only (no index rebuild) at 10 arcsec. A clear
case matching a known interacting system in SIMBAD or a known Skydex entry
within 10 arcsec is reported as known, not new. Query dates recorded.

## Draft rule

- If at least one NEW clear merger (beyond the wave-4 PR 741 set) passes the
  visual criteria and the known-object checks, draft a candidates entry for the
  new cases only in `skydex/muse_mergers2/`.
- Otherwise draft a scoped limits entry in `skydex/muse_mergers2/` that
  references the published wave-4 entry PR 741
  (`roman-commissioning-merging-galaxy-candidates`) as the parent result and
  states what the trail-masked re-ranking did and did not find in 1084.
Staging (either case): at most 95 files and < 4 MB total, <= 500 KB per file,
<= 150 KB per cutout, short_description <= 120 characters. The staging script
carries the leftover-path test written as `if grep ...; then exit 1; fi` BEFORE
any sed, proven by a planted bad file in a scratch dry run, followed by the
offline validator (`scripts/check_finding.py --offline` in a scratch Skydex
checkout). Credit wording for this wave: discoverer
`@pmcao, Anna Cao, Alex Cao`; found_by/measured_by with Muse Ember 1.1 (AI
agent) wording as in the wave-7 entries.

## Machine rules for this search

Max 1 computing worker; start a worker only while the 1-minute load is < 35
(re-read before each launch, keep 1 core free); everything under
`nice -n 19 ionice -c3` with OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before
numpy import. Folders only `code/muse_mergers2`, `work/muse_mergers2`,
`skydex/muse_mergers2`. No git, no PRs, no submissions. Parent and catalogue
caches of earlier searches are read-only inputs.

## Amendments

**Amendment A1, 2026-12-13 (mask geometry corrected; before any pixel inspection
of the new sample).** The frozen v1 mask geometry above was applied exactly as
written. It masks 217,097 of 217,586 parent sources (99.8%; core 161,901,
wedge-only 55,196; only 489 unmasked), because PFAC contains 4,476 bright
AB<19 point-like sources in ~2 deg2 (median distance from a parent source to
its nearest AB<19 point-like source is ~21 arcsec), so 25-60 arcsec cores plus
+/-10 deg wedges to 75-180 arcsec cover the field. The v1 catalogue top-20
(ranks 4,730-46,497 in the wave-4 order) was generated and its catalogue-level
list seen; NO stamp of any new candidate had been rendered or viewed when this
amendment was made. A mask that removes 99.8% of the parent destroys the
search sensitivity it was meant to protect — an implementation flaw in the
mask geometry, not a pixel result (the same class of flaw as wave-4 A1).
The corridor geometry is therefore corrected as follows, calibrated ONLY on
(a) the already-inspected wave-4 labelled 1084 positions (19 artefact top-20,
1 undisturbed top-20, 10 controls incl. clear MM-1084-19) and (b) the masked
fraction of the parent catalogue. No new survivor was used to choose parameters.

Correction (bright catalogue definition unchanged — AB<19 point-like):
- Core circles: m158 < 15: 20 arcsec; 15 <= m158 < 17: 12 arcsec;
  17 <= m158 < 19: 8 arcsec (any PA).
- Spike corridors replace angular wedges: a candidate is masked if its
  transverse distance to the nearest axis line through the bright source
  (axes PA in {0, 30, 60, 90, 120, 150} deg modulo 180, both directions)
  is <= 2.0 arcsec AND its separation is <= R_spike(m158), with
  R_spike = 180 arcsec (m < 15), 120 arcsec (15 <= m < 17), and no corridor
  beyond the 8 arcsec core for 17 <= m < 19.
Calibration on the wave-4 labelled set (all bright stars checked, not only the
nearest): AB<17 corridors at transverse <= 2 arcsec mask 14/19 wave-4 top-20
artefacts; adding 17-19 corridors masks no additional wave-4 artefact while
raising parent coverage from ~60% to ~81% (consistent with spike surface
brightness scaling down with flux: AB 17-19 spikes are not catalogue-detectable
trails at tens of arcsec). MM-1084-19 is not masked under A1 (nearest relevant
bright source 45 arcsec at AB 17.06, outside its tier corridor) — stated as a
calibration outcome, not used as a selection criterion. Expected parent
coverage ~60% (measured exactly in the A1 run and reported). Everything else
in these rules (parent, score reuse, greedy 2 arcsec selection, committed
top-20, classes, checks, draft rule) is unchanged. The v1 outputs are kept in
`work/muse_mergers2/` with suffix `v1superseded` and reported as superseded.
