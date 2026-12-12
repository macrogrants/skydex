# muse_expdisk — frozen rules

Frozen: 2026-12-12 (wave 9). Written before any bulge-proxy ranking, any
survivor list, and any pixel inspection for this task. Only the catalogue
schema (column names in work/highz/cat/<prog>/*.parquet) and the per-field
filter lists in the cached meta files were inspected before freezing.

Novelty check (done before freezing): grep of README.md, progress-muse.md
and AGENTS_COMMON.md for expdisk/bulgeless/pure-disk found nothing (the
"bulge" hits are Galactic-bulge variable searches in program 1054).
work/skydex_index/findings.csv (existing index, no rebuild) contains no
bulgeless / pure-disk / expdisk entry; its bulge entries are the 1054
Galactic-centre variable searches. No duplicate found; task proceeds.
Boundary with neighbours: muse_mergers (disturbed/tidal morphology),
muse_dustlane (edge-on dust lanes), muse_sizeoutliers (size extremes)
and muse_compactgal are different questions; this task asks specifically
whether a central bulge excess is present on top of an extended disc.

## Schema finding that drives the ranking

The cached L3-cell L4 catalogues have NO Sersic index, NO bulge/disc
decomposition and NO disc scale length. Available concentration/size
quantities per row: aper01/02/04/08_flux (r ~ 0.1/0.2/0.4/0.8 arcsec),
psf_flux, kron_flux, kron_radius, fluxfrac_radius_50, semimajor,
semiminor, ellipticity, segment_area. The bulge proxy is therefore built
from aperture concentration ratios plus a size (disc-scale) term, all
f158, medians over consolidated repeat detections.

## Parent sample (per field)

Input: cached L3-cell L4 catalogues in work/highz/cat/<prog>/ (read-only),
consolidated on a 0.5 arcsec grid (round(ra*7200), round(dec*7200)) exactly
as in muse_mergers, which also keeps one representative family-L detection
per group for pixel work. Frozen parent cuts (f158 medians):
- 19.0 <= m158 <= 24.5, flux = median kron_flux if >0 else median aper08_flux,
  m = 31.4 - 2.5 log10(flux/nJy);
- median aper08_flux/aper08_flux_err >= 10;
- median is_extended fraction > 0.5;
- median semimajor >= 0.20 arcsec and median fluxfrac_radius_50 >= 0.15 arcsec
  (a disc must be resolved enough for a central excess to be separable from
  the PSF at all; smaller sources are excluded, not classified);
- median psf_flags == 0;
- >=3 f158 rows over >=2 distinct visits (repeat-detection requirement,
  same rationale as muse_mergers amendment A1).
image_flags (incl. OTHER_BAD_PIXEL) is NOT a cut (AGENTS_COMMON.md lesson).

Colour (per group, median kron_flux per filter, positive only):
1049: m062 - m158; 1062 and 1084: m106 - m158. The colour baseline differs
between 1049 and the other two fields and fractions vs colour are reported
per field, not pooled across baselines. Missing colour stays NaN.

## Frozen bulge-proxy ranking

Per-row ratios (rows with aper08_flux > 0): C01 = aper01/aper08,
C02 = aper02/aper08, CPSF = psf_flux/aper08_flux. Group values are medians
of the per-row ratios. High C = centrally concentrated (bulge-like or
unresolved); low C = diffuse, disc-like profile.
Bulgeless score (equal weights, per-field percentile ranks, ties averaged):
  score = pct(-C01) + pct(-C02) + pct(-CPSF clipped to [-1, 2])
        + pct(log10(semimajor)) + pct(log10(fluxfrac_radius_50))
Higher score = more bulgeless-proxy-like (low concentration AND large
disc scale). No pixel information enters the ranking.
Also recorded per source: concentration tier = per-field quartile of the
concentration-only sub-score pct(-C01)+pct(-C02)+pct(-CPSF) (Q1 = most
concentrated quartile). The catalogue "low-concentration fraction" in a
mag/colour/ellipticity bin is the fraction of that bin in the lowest-
concentration quartile of its field; 25% overall by construction, so only
the variation between bins is information, and it is reported as a proxy
fraction, never as a true bulgeless fraction.

## Pixel-inspected subsets (committed sizes, frozen)

Per field:
- Ranked subset: top 12 by bulgeless score, greedy >=2 arcsec separation.
- Matched control subset: 12 sources, one matched to each ranked source,
  drawn from parent sources with concentration sub-score in its field's
  top (most concentrated) half, >2 arcsec from every selected source,
  chosen greedily in ranked order to minimise
  ((m158-m158_cand)/0.5)^2 + ((log10 semimajor - log10 semimajor_cand)/0.15)^2,
  each control used once. Matching is on magnitude and size only.
Total: 72 pixel targets (36 ranked + 36 control), all rendered; render
failures are counted and reported, replacements only for render failure
(recorded), per muse_mergers precedent.

## Pixel stamps and pixel statistics

Stamps: 181x181 px (9.96 arcsec) from family-L L3 coadds, F158 primary
plus second filter (1049: F062, else F106) where covering coadds exist,
up to 3 visit coadds (catalogue detection within 0.5 arcsec per cell/
visit/filter, highest exptime first; cell-visit fallback as in
muse_mergers A2 only if that yields nothing), each minus its stamp median,
inverse-variance weighted. Coadds read by HTTP range request; not retained.
Pixel statistics on the combined F158 stamp (background = median at
3.0-4.9 arcsec, subtracted, negatives clipped for sums):
- central concentration from the stamp itself: flux within r<=0.16 arcsec
  divided by flux within r<=0.8 arcsec (Cpix), and within r<=0.4 / r<=0.8;
- asymmetry A (180-deg rotation, r<=2 arcsec) as in muse_mergers, with the
  left-right mirror sanity check (must match to <1e-6 relative);
- synthetic-disc injection response: for each control stamp, the stamp-s
  own flux is replaced in turn by (a) a pure exponential disc and
  (b) an exponential disc + compact central excess, both scaled to the
  stamp flux at the stamp ellipticity/PA, and Cpix recomputed; the
  separation of the two injected populations vs the real ranked/control
  Cpix distributions is the sensitivity check. Injection details in 07.
Stamps are viewed blind: codes EX-<prog>-<NN> in shuffled order (seed
20261212), no magnitudes/scores/kind on sheets.

## Visual classes (frozen)

- `bulgeless_disk`: smooth extended light falling away from centre with no
  compact central excess standing above the disc profile; no second
  nucleus; not contradicted by second filter where present.
- `bulge_present`: a bright compact central core clearly in excess of the
  surrounding disc profile (central ~0.2 arcsec much brighter than an
  extrapolation of the outer profile), with or without a visible disc.
- `disc_ambiguous`: extended galaxy but too faint/small/noisy, too
  edge-on/dust-affected, or too blended to separate bulge from disc.
- `artefact_blend`: spike/halo/cosmic/coverage-edge artefact, or super-
  position/blend with no single-galaxy profile to classify.
- `disturbed_merger`: double nucleus / distorted common envelope /
  tidal light dominates; bulge question not separable.
Only `bulgeless_disk` counts as pixel-verified bulgeless. The pixel purity
of the ranking is ranked-subset bulgeless_disk fraction minus the control
bulgeless_disk fraction (controls are concentrated by construction, so a
nonzero control bulgeless rate measures classifier/ranking leakage).

## Fraction reporting (frozen)

Deliver: per field, catalogue low-concentration-quartile fraction vs
m158 bins (19-21, 21-22, 22-23, 23-24.5), vs colour terciles of sources
with colour, and vs ellipticity terciles; pixel-verified bulgeless
fraction in the ranked subset (and control) per field with binomial
(Wilson) intervals; a completeness caveat: injection separation and the
parent size/magnitude cuts mean the pixel fraction applies only to
resolved (semimajor>=0.2, r50>=0.15) AB<=24.5 discs, and inclination
(edge-on discs hide bulges behind dust lanes; face-on small bulges fall
below the PSF) biases both. No correction factor is invented; the
caveats are stated numerically (inject recovery vs ellipticity/size).

## Known-object / catalogue checks

For every pixel `bulgeless_disk` highlighted in the draft: SIMBAD cone
(Harvard mirror TAP path used elsewhere in this project) at 10 arcsec
with a must-return control cone through the same code path first; Skydex
index cone via code/skydex/match.py (no index rebuild, other agents work).
Any failure = "not checked" with reason and date. A highlighted system
matching a known galaxy/Skydex entry within 10 arcsec is reported as
known, not new. No new-object claims of any kind without passing all
checks; this is a census, so the expected product is fractions, with
per-object verdicts for highlighted systems.

## Draft rule

Catalogue fractions + pixel-verified subset results + injections go into
a scoped limits/census draft in skydex/muse_expdisk/ staged at <=95 files,
<4 MB total, <=500 KB per file, <=150 KB per cutout, with the if-grep
leftover-path test proven by a planted bad file, then the offline
validator. Credit per task brief: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by/measured_by those names plus Muse Ember 1.1 AI agent.
Short description <=120 characters. No git/PRs/publishing by this agent.

Amendment A1, 2026-12-12 (code fix only, after first fractions run).
The first 04_fractions.py run had an off-by-one in the np.digitize bin
index, so magnitude/size bin labels were shifted by one bin (the bin
totals did not sum to the parent counts, which exposed it). Fixed to the
frozen bins above and rerun; no cut, bin edge or rule changed. A summary
script class-column display bug was likewise fixed.
