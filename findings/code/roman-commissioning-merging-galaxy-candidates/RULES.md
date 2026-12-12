# muse_mergers — frozen rules

Frozen: 2026-12-12 (wave 2). Written before any galaxy was ranked or any
cutout inspected for this search. Amendments are dated below with what had
already been seen.

**Amendment A1, 2026-12-12 (before any pixel inspection).** After the
first catalogue build for 1049 and 1062 (no cutout had been rendered or
viewed), every top-20 source turned out to be a consolidated group with
only 1-2 f158 rows: a single coadd segment (in several cases one row,
with semimajor up to 15 arcsec) is not a consolidated galaxy and its
"median" morphology is that one row. This is an implementation flaw in
the parent definition above, not a pixel result. The parent sample is
therefore additionally required to have nrows >= 3 f158 rows and
detections in at least 2 distinct visits. No other cut, weight or
component changes. The ranked parent for 1084 had not been built when
this amendment was made. All other frozen rules stand.

**Amendment A2, 2026-12-12 (rendering only, before any sheet was viewed).**
The first stamp run rendered 75 of 90 targets; the 15 failures were all
`find_cell` fallbacks where the family-L catalogue of that cell has no
row within 0.5 arcsec (the family-R build catalogues the source, the
family-L build segments it differently), so the visit-selection proxy
returned no visits. The L3 coadd footprint nevertheless covers the
position. Rendering fallback: if no catalogue-detection visit exists for
a cell, use that cell's f158 (then f106) visits with the largest exposure
times from the catalogue metadata, up to 3, and keep the stamp only if
at least half its pixels are finite. Ranking, top-20 and controls are
unchanged; no sheet had been viewed when this was made.

Idea: tidal / merging galaxy candidates in the Roman deep fields
1062 (Euclid Deep Field South / HLTDS), 1084 (PFAC deep field) and
1049 (COSMOS). Distinct from wave-1 clusters (overdensities), the published
lens candidates, the dwarf-galaxy search and the high-redshift dropout
search. Boundary check done before freezing: the Skydex index queried with
`code/skydex/match.py --program 1062|1084|1049` (no index rebuild). It
already contains, in these programs, lens entries
(`roman-j173416p731800-lens-candidate`, `roman-wfi-lens-candidates-hendrik`),
high-redshift dropout candidates (`roman-pfac-edfs-z7-dropout-candidates`),
the cluster search limits entry, transients, proper-motion and TDE entries.
Lens systems and known dropouts are therefore *known* if they appear here,
not new mergers; every clear case gets an individual Skydex cone check.

## Parent sample (per field, from cached catalogues only)

Input: the cached L3-cell L4 catalogues in `work/highz/cat/<prog>/`
(read-only here; built by `code/highz/01_fetch_l3cat.py`). Only `f158`
rows are used for the parent sample and the ranking. Repeat detections of
the same source (multiple visits, overlapping sky cells, and the two
sky-cell builds family L / family R in the cache) are consolidated by
position: sources are grouped on a 0.5 arcsec grid
(`round(ra*7200), round(dec*7200)`), and the per-source properties below
are medians over the group's f158 rows. One representative detection from
family L (cell, x, y, visit) is retained per group for pixel work, where
family L/R is decided from the cached catalogue metadata exactly as in
`code/highz/cellwcs.py` (x = x_ref - xi is family L). A greedy minimum
separation of 2 arcsec is applied when the ranked list is taken (below),
so a grid-boundary split of one galaxy cannot take two top-N slots.

A consolidated source enters the parent sample iff all of the following
hold (cuts chosen from the catalogue schema and Roman WFI scales —
pixel 0.055 arcsec, F158 PSF FWHM ~0.15-0.2 arcsec, aperture fluxes at
r = 0.1/0.2/0.4/0.8 arcsec for aper01/02/04/08 — not from any survivor
distribution):

- magnitude: 18.0 <= m158 <= 24.0, where the flux is the median
  `kron_flux` if positive, else the median `aper08_flux`, and
  m = 31.4 - 2.5 log10(flux/nJy);
- signal-to-noise: median `aper08_flux/aper08_flux_err` >= 8;
- extended: median `is_extended` (as a fraction) > 0.5;
- resolved: median `semimajor` >= 0.12 arcsec and median
  `fluxfrac_radius_50` >= 0.12 arcsec;
- not PSF-bad: median `psf_flags` == 0.
  (`image_flags`, including OTHER_BAD_PIXEL, is *not* used as a cut;
  see AGENTS_COMMON.md for the cost measured elsewhere.)

## Morphology ranking (catalogue statistic, frozen)

For every parent source, five catalogue quantities (medians over its f158
rows): `ellipticity`, `semimajor`, `segment_area`, `nn_distance`
(catalogue nearest-neighbour distance, arcsec), and the aperture growth
`aper08_flux/aper02_flux` (median of the per-row ratio, rows with
aper02_flux > 0). Aperture growth above the point-source value responds
to extended tidal light and to a companion inside the 0.8 arcsec aperture;
small `nn_distance` relative to the fields' source density responds to a
second nucleus / close companion, including inside the segmentation
footprint (`segment_area`).

The frozen ranking score is the sum, per field, of the five per-field
percentile ranks (0 to 1, ties averaged) of:

1. ellipticity,
2. log10(semimajor),
3. log10(segment_area),
4. log10(aper08_flux/aper02_flux), clipped to [-0.5, 1.5],
5. -log10(nn_distance).

Equal weights. No pixel information enters the ranking. Sources are
ranked descending per field; the ranked list is taken greedily with the
2 arcsec minimum separation above.

## Ranked subset for pixel inspection (committed size)

**Top 20 per field (60 galaxies total), all of them.** Every one will be
rendered in L3 F158 (and F106 where a covering coadd exists) and visually
classified. No member will be dropped after inspection. If a top-20
source cannot be rendered (no covering coadd), that failure is recorded
and counted, not silently replaced... replacement by the next ranked
source to keep 20 rendered per field is allowed only for a render
failure, is recorded, and still leaves the failed source in the counts.

## Pixel stamps and pixel statistics (characterisation, not re-ranking)

Stamps: 181 x 181 px (9.96 arcsec) cutouts centred on the catalogue
centroid from family-L L3 sky-cell coadds, F158 primary, combining up to
3 visit coadds covering the source (catalogue detection within 0.5 arcsec
in that cell/visit/filter; highest exposure time first), each minus its
stamp median, inverse-variance weighted by the robust pixel scatter.
F106 is rendered the same way where covering coadds exist. Coadds are
read by HTTP range requests (copied `photlib` logic in this folder) and
are not retained.

Pixel statistics computed on the combined F158 stamp (background =
median of pixels at 3.0-4.9 arcsec from centre, subtracted; negatives
clipped to 0 for the sums):

- asymmetry A: sum|I - I180| / sum|I| over r <= 2.0 arcsec, I180 = the
  stamp rotated 180 deg about the centre pixel;
- clumpiness S: sum|I - I_smooth| / sum|I| over r <= 1.0 arcsec, with
  I_smooth a 5x5 px boxcar mean.
A and S are rotation-invariant by construction; the mirrored-stamp sanity
check (flip left-right, recompute) must leave A unchanged to numerical
precision and is reported.

## Controls and false/disturbed rate

- **Bulk field-galaxy control:** 10 parent galaxies per field drawn with
  seed 20261212 from the parent sample excluding the top-20 and anything
  within 2 arcsec of a top-20 source. They are rendered and classified
  with exactly the same stamp procedure and visual classes. The bulk
  disturbed fraction is (disturbed + clear_merger) / 30 controls, and
  the A/S distributions of the controls vs the top-20 give the
  catalogue-rank-independent comparison. Small-N uncertainty is stated
  (binomial), not hidden.
- **Mirrored stamps:** A recomputed on left-right flipped F158 stamps
  must match to <1e-6 relative; mismatch = code fault, reported.
- **Synthetic disturbed stamps:** for each of the 30 control stamps, a
  synthetic companion is injected (the stamp's own positive flux rotated
  180 deg, scaled by 0.35, shifted by +14 px in x) and A/S recomputed.
  The fraction whose A crosses the control 90th percentile measures the
  pixel-statistic response to a known disturbance; reported as such
  (a sensitivity check on the statistic, not a completeness number for
  real mergers).
- A visual disturbed/clear rate among the top-20 that does not exceed
  the rate in the 30 controls is not evidence for a merger population.

## Visual classification classes (frozen)

Each top-20 and control stamp is classified blind to its rank details
beyond position: sheets carry only a code (MM-<prog>-<seq>) and the
field; magnitudes, sizes and scores are not printed on the sheets and
the inspection order is shuffled (seed 20261212). Classes:

- `clear_merger`: an unambiguous tidal tail, bridge, shell or common
  envelope connecting two nuclei/components, or two comparable nuclei
  inside one distorted common envelope; visible in F158 and, where F106
  exists, not contradicted by F106. A mere close pair with a dark gap and
  two undistorted discs is *not* clear.
- `disturbed`: asymmetric, clumpy or lopsided light (off-centre nucleus,
  one-sided extension, irregular isophotes) without an unambiguous
  tail/bridge/double nucleus connecting light.
- `undisturbed`: smooth, regular light consistent with a single relaxed
  galaxy (including a separated projection pair of two undistorted
  galaxies with a clear gap — noted in the comment column).
- `artefact_blend`: diffraction spikes / saturated-star halo, cosmic-ray
  or detector artefact, coverage edge of the coadd, or an unrelated
  superposition with no connecting distorted light.

Only `clear_merger` counts as a merger candidate for a draft entry.
`disturbed` is reported as a rate only.

## Known-object and novelty checks

For every `clear_merger` (and any `disturbed` case considered further):
SIMBAD cone search (Harvard mirror TAP, the path that answered during
this project) at 10 arcsec, reporting the nearest returned object and
its type; a must-return control cone (a known interacting system, e.g.
Arp 220 at RA 232.9248, Dec +23.4967) run through the same code path
first — an empty control invalidates empty answers and is reported as
"not checked". Skydex index cone via `code/skydex/match.py` only (no
index rebuild while other agents work). A clear case matching a known
interacting system (Arp/LEDA/etc. in SIMBAD) or a known Skydex entry
within 10 arcsec is reported as known, not new.

## Latent-image test

Candidates rest on multi-visit L3 coadds. The number of visit coadds
combined per stamp is recorded. If any reported candidate rests on a
single visit, the latent-image test of `code/transients2/21_latent_check.py`
(extended to these fields) is applied and its outcome stated; if it
cannot be applied, that is stated instead of a pass.

## Draft rule

- If at least one `clear_merger` passes the visual criteria, is not a
  known system/lens, and rests on multi-visit coadds (or passes the
  latent test), draft a candidates entry in `skydex/muse_mergers/`.
- If the top-20 in all fields are undisturbed/artefact/disturbed only,
  draft a scoped limits entry instead (coordinator decides publication).
Staging: at most 95 files, <4 MB total, <=500 KB per file, <=150 KB per
cutout, short_description <=120 characters, default three-name credit.
The staging script carries the `if grep ...; then exit 1; fi`
leftover-path test, proven by a planted bad file in a scratch dry run,
followed by the offline validator.
