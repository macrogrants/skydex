# muse_ringgal - frozen rules

Frozen: 2026-12-12. Written BEFORE any ranked list was taken for this
search and before any pixel stamp for this search was rendered or viewed.
Step-zero counts only (00_counts.py, catalogue counts/quantiles in
work/muse_mergers/parent_<prog>.parquet) preceded this freeze; no stamp,
sheet or ranked survivor had been seen. Amendments below are dated with
what had already been seen.

Novelty (checked before freezing): README.md, progress-muse.md and the
skydex/ directory contain no ring-galaxy search. The only "ring" entry is
the LMC shell/SNR limits search (PR 747, bright-rings-only sensitivity in
program 1018), a different object class/field. Distinct from
muse_dustlane (PR 823, edge-on ellipticity>=0.60 disks: the opposite
inclination), muse_mergers (PR 741, disturbed/double nuclei; its clear
positions are deduped within 10 arcsec and reported as known/overlap, not
new), and muse_sizeoutliers (size-locus extremes of both tails, no
ellipticity window). Ring galaxies are a known-object class: only a
genuinely uncatalogued clear ring passing SIMBAD+NED+Skydex checks may be
claimed as a candidate; known rings are positive controls, reported as such.

## Parent sample (per field, catalogue only, read-only reuse)

Input: muse_mergers consolidated parents (work/muse_mergers/parent_<prog>.parquet;
medians over f158 rows, nrows>=3 and >=2 visits already imposed there), fields
1062 (EDFS/HLTDS), 1084 (PFAC), 1049 (COSMOS). A source enters iff ALL hold.
Cut justifications are from catalogue schema and Roman WFI scales (pixel
0.055 arcsec, F158 PSF FWHM ~0.15-0.2 arcsec), not from pixel survivors:

- magnitude: 18.0 <= m158 <= 23.0 (ring/interior gap must be bright enough in
  surface brightness to resolve; counts step-zero: extending to 23.5 adds
  <=0.3% at semimajor>=0.7 in any field);
- signal-to-noise: sn08 >= 15;
- extended: extf > 0.5;
- face-on window: median ellipticity <= 0.35 (b/a >= 0.65; a ring seen edge-on
  collapses to a lane/bar, so low inclination is required - the inverse of
  muse_dustlane);
- size: 0.70 <= semimajor <= 3.0 arcsec and r50 >= 0.35 arcsec (ring radius
  must exceed several PSF widths to be classifiable; >3.0 arcsec removed the
  trail-segment domination documented in muse_dustlane Amendment A1);
- neighbour isolation: nn_distance >= 2.0 arcsec;
- not PSF-bad: median psf_flags == 0. image_flags NOT a cut (AGENTS_COMMON.md).

Step-zero counts for exactly this pre-cut (00_counts.py): 1049: 407 of 64,073;
1062: 1,558 of 90,041; 1084: 3,677 of 217,586. All fields feasible; no field dropped.

## Ranking (catalogue statistic, frozen before inspection)

Size-for-magnitude residual: log10(semimajor) minus the median log10(semimajor)
of parent sources in the same 0.5-mag m158 bin (per field). A ring host must be
resolved and large for its brightness (a central deficit plus annulus inflates
the segmentation size), while pure brightness/size alone selects large smooth
disks. Score per field = 0.5*pct(size_resid) + 0.3*pct(-ellipticity) +
0.2*pct(-m158); percentile ranks 0-1, ties averaged. No pixel information.
Greedy >=2.0 arcsec separation within a field when taking the ranked subset.
Control draw also enforces >=2.0 arcsec from every ranked source.

## Inspection commitment (frozen numbers, no ad-hoc expansion)

Top 15 ranked per field (45) PLUS an equal-size random control subset:
15 per field (45) drawn with seed 20261212 from the same parent sample
excluding the top-15 and anything within 2.0 arcsec of a top-15 source.
Total 90 stamps, ALL classified. Controls are inspected identically and blind
(sheets carry only code RG-<prog>-NN and field; order shuffled seed 20261212;
kind/rank only in targets.csv). Control clear-ring rate estimates the
false-positive/bulk rate; a ranked excess not exceeding the control rate is
not a population claim (individual clear cases still reported with caveat).
Render failure: recorded and counted; replacement by next ranked source only
for render failure, recorded. No member dropped after inspection. N is not
expanded after seeing stamps.

## Stamps

181x181 px (9.96 arcsec) family-L L3 sky-cell coadds, F158 primary, up to 3
visit coadds per filter (catalogue detection within 0.5 arcsec, largest
exposure first; muse_mergers Amendment-A2 fallback if no detection: largest-
exposure visits of the cell, kept only if >=50% finite), median-subtracted per
cutout, inverse-variance combined by robust scatter. Second filter rendered
the same way where a covering coadd exists (expected F106 in 1062/1084, F062 in
1049, per muse_dustlane). Coadds read by HTTP range, not retained. Visit counts
recorded per stamp. Second-pass zooms (bright+faint stretch, centre) for every
preliminary ring/resonance/collisional case; zoom decision is the recorded one.

## Visual classes (frozen, blind)

- ring_clear: a closed or near-closed annulus of light around a distinct
  central component or central deficit, face-on presentation, ring radius
  resolvable (>~0.3 arcsec), present in F158 and not contradicted in a covering
  second filter. Not a pair, spiral arm arc, diffraction spike, or
  segmentation/coverage artefact.
- resonance_ring: ring-like annulus judged tied to a bar/spiral resonance
  (inner/outer ring with a bar or two-arm spiral feeding it, or a partial arc
  completing a resonance pattern) - reported separately, NOT counted clear.
- collisional_candidate: offset nucleus inside an off-centre or spoke-bearing
  ring (Cartwheel-like) - reported separately, NOT counted clear.
- spiral_or_disk: smooth face-on disk, spiral arms, or irregular/clumpy galaxy
  with no closed annulus (includes undisturbed disks and mergers/disturbed
  systems with no annulus).
- artefact_blend: bright-star trail/spike/saturation halo, cosmic ray,
  coverage edge, or unrelated superposition/pair whose apparent annulus is a blend.

A separate known flag is set only after catalogue checks (below); a known
ring in any class is reported as a known recovery, not a candidate.

## Pixel characterisation (not re-ranking)

On each combined F158 stamp: background-subtracted radial profile, ringiness
statistic = mean surface brightness in an annulus at the profile peak outside
0.35 arcsec divided by mean inside 0.2 arcsec, and the radius of that peak;
asymmetry A (180-deg, r<=2 arcsec) with mirrored-stamp sanity (<1e-6 relative).
Visual class remains the evidence; statistics are characterisation only.

## Injections (blind, committed)

12 synthetic stamps in the same format/sheet style: 6 ring models (central
component + Gaussian annulus at radii 0.6-1.1 arcsec, widths 0.15-0.3 arcsec,
convolved ~0.18 arcsec Gaussian PSF, noise matched to typical stamp scatter)
and 6 smooth face-on exponential disks at matched size/brightness. Shuffled
blind with synthetic codes, classified by the same eye/classes BEFORE the truth
key is opened. Recovery = ring synthetics called ring_clear; false-positive
rate = smooth disks called ring_clear. Measures classifier on this stamp
format, not field completeness; stated as such.

## Known-object / novelty checks (controlled)

For every ring_clear/resonance/collisional case (and the largest spiral_or_disk
near-misses if any are considered): SIMBAD cone (Harvard mirror TAP) 10 arcsec
with must-return control cone (a known ring, NGC 4314, RA 186.383, Dec +29.919,
60 arcsec) through the same code path first - empty/failed control makes
results "not checked". NED cone via IRSA/TAP where feasible through the same
controlled path (control cone first; failure = not checked, reason recorded).
Skydex via code/skydex/match.py (no index rebuild; other agents in parallel).
Dedupe vs muse_mergers clear positions within 10 arcsec. Query dates recorded.

## Latent-image test

Claims rest on multi-visit L3 coadds (visit counts tabulated). Test stated as
inapplicable to a morphology claim on multi-visit coadds; if any candidate
rests on a single visit coadd, apply code/transients2/21_latent_check.py or
state non-application instead of a pass.

## Draft rule

Census-style entry only. Claim only genuinely uncatalogued ring_clear cases
passing all checks; otherwise a scoped limits entry reporting ranked-vs-control
clear counts, per-class counts, injection recovery/false-positive rate, the
1084 or other field failure modes if any, and the sensitivity scope (bright,
large, face-on parents only; shallow/low-surface-brightness rings not excluded).
House credit: Muse Ember 1.1 only. Staging: <=95 files, <4 MB total, <=500 KB
per file, <=150 KB per cutout, short_description <=120 chars; staging script
carries the `if grep ...; then exit 1; fi` leftover-path test proven by a planted
bad file in a scratch dry run, followed by the offline validator.

**Amendment A2, 2026-12-12 (injection v2; v1 scored as failed design, v2 truth unopened).** Injection v1 (ring radii 0.6-1.1 arcsec, linear sheet stretch) saturated ring and smooth models alike to filled blobs: blind calls 0/6 rings recovered, 0/6 false positives (inject_scored.csv). This is a failed design, retained, not a sensitivity measurement. V2 uses larger ring radii (1.2-1.8 arcsec), weaker centres, and asinh display matching the zoom stretch; new blind codes SYN2-*, truth sealed until calls are recorded.
