# muse_knotclusters — frozen rules

Frozen: 2026-12-12 (wave 9). Written before any galaxy was ranked,
any cutout rendered or any stamp viewed for this search. Amendments
are dated below with what had already been seen.

## Novelty / boundaries (checked before freezing)
- Skydex index (`code/skydex/match.py --program 1049|1062|1084`, no
  rebuild) + README/progress-muse: no intra-galaxy knot/clumpy-galaxy
  census exists. Nearest neighbours, distinct by construction here:
  - **mergers PR741** (`roman-commissioning-merging-galaxy-candidates`,
    muse_mergers): double nuclei / common envelopes / tidal bridges
    in 1049/1062/1084. Here a comparable double nucleus in a common
    envelope is classed `merger_like`, NOT clumpy.
  - **satclumps** (`roman-commissioning-cosmos-edfs-resolved-clump-search-limits`,
    muse_satclumps): overdensities of *already-catalogued point
    sources between galaxies* (dwarf-satellite candidates), field-wide
    spatial clustering, no host galaxy. Here the signal is *unresolved/
    partially resolved knots inside one bright galaxy's envelope*;
    a clump of separate point sources with no central galaxy is out
    of scope (classed artefact/projection if seen).
  - Euclid DR1 ring-galaxy "NE knot" in the index: different survey/
    field, not a Roman deep-field census.
- If a highlighted clear-clumpy case matches a PR741 clear merger,
  a PR741 stamp, or a satclumps group within 10 arcsec, it is
  reported as known/overlap, not new.

## Idea
Bright star-forming knots/clumps within galaxies in deep fields
(clumpy high-redshift-galaxy analogues): multiple off-centre knots
inside a single galaxy envelope in Roman WFI coadds.

## Parent sample (per field, cached catalogues only, read-only)
Fields 1049 (COSMOS), 1062 (EDFS/HLTDS), 1084 (PFAC) — same cached
L3-cell L4 catalogues as muse_mergers (`work/highz/cat/<prog>/`,
read-only). F158 rows only for parent/rank. Repeat detections
consolidated on a 0.5-arcsec grid (`round(ra*7200), round(dec*7200)`);
per-source properties are medians over the group's F158 rows;
one representative family-L detection kept for pixel work (family
test as in muse_mergers/code/highz).

Parent iff ALL hold (cuts from schema + WFI scales, not survivors):
- 19.0 <= m158 <= 23.0, m = 31.4 - 2.5log10(flux), flux = median
  kron_flux if >0 else median aper08_flux;
- median aper08 S/N >= 15;
- median is_extended fraction > 0.5;
- median semimajor >= 0.35 arcsec AND median fluxfrac_radius_50
  >= 0.20 arcsec (extended enough to host resolvable off-centre knots;
  F158 PSF FWHM ~0.15-0.2 arcsec);
- median ellipticity <= 0.90 (trail/spike guard; edge-on results caveated);
- median psf_flags == 0;
- nrows >= 3 and nvis >= 2 (repeat-detection guard, as mergers A1);
- `image_flags` NOT used as a cut (AGENTS_COMMON cost note).

## Rank (frozen, catalogue only, no pixel input)
Catalogue schema (inspected before freezing) has no direct
substructure/clumpiness column. The frozen rank is therefore the
equal-weight sum, per field, of percentile ranks (0-1, ties averaged)
of four stated quantities:
1. brightness: -m158;
2. size: log10(semimajor);
3. segment fill: log10(segment_area / (pi*semimajor*semiminor)),
   clipped to [log10(0.3), log10(3.0)] — lobed/irregular segmentation
   responds to multiple knots inside one footprint;
4. intermediate growth: log10(median aper04/aper02 per-row ratio,
   rows with aper02>0), clipped to [-0.3, 1.0] — flux at 0.4 arcsec
   beyond the 0.2-arcsec core responds to off-centre knots near centre.
Ranked descending per field; greedy 2-arcsec minimum separation.
**Committed: top 20 per field (60 total), all inspected.** A render
failure is recorded and counted; replacement by next rank only for
render failure, recorded.

Controls: 10 parent galaxies per field drawn seed 20261212 from the
parent excluding top-20 and anything within 2 arcsec of a top-20.
Identical rendering + classification. 30 controls total.

## Colours / redshift-proxy (frozen definitions, caveated)
From the same cached catalogues, F062 and F106 rows consolidated on
the same 0.5-arcsec grid per field; m<filter> from median kron (else
aper08) flux of that filter's rows in the group.
- C_blue = m062 - m158 where F062 exists, else m106 - m158 (stated per row);
- C_mid = m106 - m158 where F106 exists, else missing.
Colour is a *redshift/age/dust proxy only*: no redshift is claimed
for any galaxy, and colour-bin trends are descriptive (dust-age-
redshift degeneracy; small N). Magnitude bins for reporting:
19.0-20.5, 20.5-22.0, 22.0-23.0. Colour bins: report median split
and tertile-style bins as realised; bins are not tuned on outcomes.

## Pixel stamps (characterisation + decisive classification)
Copied/adapted stamp machinery from muse_mergers (own photlib copy):
181x181 px (9.96 arcsec at 0.055 arcsec/px — L3 coadd scale used by
muse_mergers) F158 cutouts centred on catalogue centroid, up to 3
visit coadds (catalogue detection within 0.5 arcsec in that
cell/visit/filter, highest exposure first; muse_mergers A2 fallback
if no such visit: cell's largest-exposure-time visits, >=half finite
pixels), stamp-median subtracted, inverse-variance weighted. F106
same where covering coadds exist. Coadds fetched by range request,
not retained (stamp PNGs retained).
Pixel statistics on combined F158 stamp (background = median at
3.0-4.9 arcsec, subtracted, negatives clipped for sums):
- A asymmetry r<=2.0 arcsec (180-deg rotation);
- S clumpiness r<=1.0 arcsec (5x5 boxcar residual).
Mirrored-stamp check: A on left-right flip must match <1e-6 relative.

## Visual classes (frozen; sheets blind to rank/mag/colour, shuffled seed 20261212, code KC-<prog>-<seq>)
- `clumpy`: >=2 distinct knots/clumps off-centre (centroid offset
  >= ~0.3 arcsec each, mutual separation >= ~0.25 arcsec) inside one
  galaxy envelope, visible in F158 and not contradicted by F106
  where present; no comparable double nucleus in a common envelope.
- `ambiguous_knot`: exactly one clear off-centre knot, or irregular/
  lumpy light with <2 separable knots.
- `smooth`: single smooth regular profile, no off-centre knot.
- `merger_like`: two comparable nuclei/components in a common
  envelope, tidal tail/bridge (PR741 morphology) — not counted clumpy.
- `artefact`: spikes/trails/saturated halo, cosmic/detector artefact,
  coadd coverage edge, or unrelated superposition/projection with no
  single envelope; latent-suspect noted.
Only `clumpy` counts in the headline clumpy fraction; ambiguous
reported as a sensitivity variant. Pixel decisive: catalogue/A/S
alone never promotes a stamp.

## Controls, false rate, injections
- False-rate: clumpy fraction in the 30 controls (identical
  inspection) is the false/field rate; a top-20 rate not exceeding
  controls is not evidence for a knot population. Wilson 95% CIs.
- Pixel-statistic response: synthetic knots (2 Gaussian blobs,
  FWHM ~0.18 arcsec, peak 0.35x stamp peak, offsets +0.6/-0.5 arcsec)
  injected into each of the 30 control F158 stamps; A/S recomputed;
  fraction crossing control 90th percentiles reported as sensitivity
  of the statistic (not completeness).
- Placed-blob visual check: injected versions of the 30 control
  stamps rendered as a shuffled sheet and classified blind; recovery
  of `clumpy`/`ambiguous_knot` reported (what the eye can see).
- Mirrored A sanity as above.

## Catalogue checks for highlighted (frozen)
Every `clumpy`: SIMBAD Harvard TAP cone 10 arcsec (must-return
Antennae control through same path first; empty control =>
"not checked"), Skydex match.py cone 10 arcsec (no rebuild), and
PR741/satclumps overlap check (10 arcsec vs their classifications/
tables where available). Known matches reported as known.

## Latent test
Stamps combine up to 3 visit coadds; nvis recorded per stamp. Any
highlighted case resting on a single visit gets the
predecessor-exposure latent test (code/transients2/21_latent_check.py
method) or is explicitly downgraded/not claimed; outcome stated.

## Draft rule
Draft in `skydex/muse_knotclusters/` (Muse Ember 1.1-only house
credit: found_by/measured_by "..., with Muse Ember 1.1 (AI agent)").
If >=1 clumpy passes + not known + multi-visit (or latent pass):
candidates/limits entry as coordinator decides; else scoped limits
entry. Staging: <=95 files, <4 MB, <=500 KB/file, <=150 KB/cutout,
short_description <=120 chars, staging script fails over limits,
leftover-path test as `if grep ...; then exit 1; fi` proven by a
planted bad file in a scratch dry run, then offline validator.

Amendments: dated, appended below with what had been seen.

## Amendment A1, 2026-12-12 (before any pixel inspection; catalogue only)
First catalogue builds for 1049/1062 (no stamp rendered or viewed) showed
99.7-99.8% of parent fill=segment_area/(pi*semimajor*semiminor) values exceed
the frozen clip upper bound 3.0 (medians 6.9/8.3), so the fill percentile term
was saturated/tied for essentially the whole parent — an implementation flaw
in the clip bound, not a pixel result. Clip widened to [0.3, 30.0] in log10
fill; parent cuts, other rank terms, weights, top-20 cap and controls unchanged.
Superseded v1 build logs kept as build_1049_v1.log/build_1062_v1.log; the 1084
v1 build was stopped before completion and before any stamp stage.
