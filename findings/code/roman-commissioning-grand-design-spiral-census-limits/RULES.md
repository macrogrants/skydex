# muse_spiral - frozen rules

Frozen: 2026-12-12 (wave 9). Written BEFORE any galaxy was ranked for this
search and before any pixel stamp for this search was rendered or viewed.
At freeze time only the following had been seen: AGENTS_COMMON.md,
progress-muse.md (dustlane wave-5 and ringgal/barfrac wave-8 boundaries),
README.md, the skydex/ directory listing and grep for grand-design /
spiral-arm census terms, and the column schema of the muse_mergers
consolidated parent tables. No step-zero ranked row, stamp, or sheet for
this search had been seen. Amendments are dated below with what had
already been seen at that point.

Novelty check (done before freeze): no grand-design / two-arm spiral
census exists in README.md, progress-muse.md, or skydex/ (grep for
grand-design, spiral arm, two-arm, flocculent returns only a lens-search
rules file that grades distractor galaxies, not a census). Boundaries:
- muse_dustlane (PR 823): edge-on disks, ellipticity >= 0.60 - the
  opposite inclination; this parent requires ellipticity <= 0.40.
- muse_ringgal (wave 8, in progress): face-on annulus/ring detection;
  its spiral_or_disk class does not classify arm pattern (number,
  continuity, flocculence) and makes no arm fraction. A closed annulus
  is ringgal's claim class; here it is recorded only as a secondary flag.
- muse_barfrac (wave 8, in progress): bar detection by inner/outer
  moments; no arm classification or fraction. A visible bar is recorded
  here only as a secondary flag; barred spirals can be grand-design and
  are counted by their arms.
- muse_mergers (PR 741): disturbed/double-nucleus systems; its clear
  positions are deduped within 10 arcsec and reported as overlap, not new.
This is a fraction measurement + per-object verdicts on a frozen sample,
NOT a discovery claim for any known spiral. Known grand-design spirals
in the sample are positive recoveries, reported as such.

## Parent sample (per field, cached catalogues only, read-only reuse)

Input: the consolidated parent tables built by muse_mergers from the
cached L3-cell L4 catalogues in work/highz/cat/<prog>/
(work/muse_mergers/parent_<prog>.parquet, read-only here; medians over
f158 rows per consolidated source, nrows>=3 and >=2 visits already
imposed there). Fields: 1062 (EDFS/HLTDS), 1084 (PFAC), 1049 (COSMOS).
Columns used: m158 (kron/aper08 AB), sn08, extf, ellipticity,
semimajor, semiminor, r50, nn_distance, psf_flags, ra, dec, rep_cell.

A consolidated source enters iff ALL hold. Cut justifications are from
catalogue schema and Roman WFI scales (pixel 0.055 arcsec, F158 PSF
FWHM ~0.15-0.2 arcsec), not from any survivor distribution:
- magnitude: 18.0 <= m158 <= 23.0 (spiral arms must be bright enough in
  surface brightness to resolve; fainter limits are not claimed);
- signal-to-noise: sn08 >= 20;
- extended: extf > 0.5;
- face-on-ish: median ellipticity <= 0.40 (b/a >= 0.60; for a thin disk
  b/a ~ cos(i), so i <= ~53 deg. Above this, arm pattern is foreshortened
  and two-arm/multi-arm separation is not reliable. Completeness falls
  toward the ellipticity limit; fractions are reported split by
  ellipticity as an inclination caveat, and NO fraction is claimed for
  highly inclined disks, which are the dustlane domain);
- size: 0.80 <= semimajor <= 3.0 arcsec and r50 >= 0.35 arcsec (arms must
  extend over several PSF widths to be classifiable; the 3.0 arcsec cap
  excludes the merged segmentation trails that dominated the dustlane
  1084 ranking, per its Amendment A1);
- neighbour isolation: nn_distance >= 3.0 arcsec (a companion inside the
  disk footprint mimics an arm; stricter than dustlane/ringgal 2.0 arcsec
  because a companion arc is the principal grand-design mimic);
- not PSF-bad: median psf_flags == 0. image_flags (incl.
  OTHER_BAD_PIXEL) is NOT a cut, per AGENTS_COMMON.md.
- repeat detections inherited: nrows >= 3 f158 rows over >= 2 visits.

## Ranking proxy (catalogue statistic, frozen)

Detectability score per field (percentile ranks 0-1, ties averaged):
score = 0.35*pct(log10 semimajor) + 0.25*pct(-m158) + 0.25*pct(log10 sn08)
      + 0.15*pct(-ellipticity).
Rationale: a grand-design pattern is classifiable when the disk is large,
bright, high-S/N and face-on. The score contains NO arm information (no
such catalogue column exists in the parent schema: no PA, no colour, no
asymmetry), so ranked-vs-control rate differences are interpreted as
detectability effects, never as an arm-pattern selection. Ranked
descending per field, taken greedily with >= 3.0 arcsec minimum
separation between selected sources in a field.

## Inspection cap and controls (frozen numbers, no ad-hoc expansion)

- TOP 20 ranked per field (60 galaxies), ALL inspected.
- MATCHED CONTROLS: 15 per field (45), matched to the top-20 on
  magnitude and size: greedy nearest-neighbour matching in normalised
  (m158/0.3 mag, log10 semimajor/0.15) space, each top source matched once
  in rank order, drawn from the same parent sample excluding the top-20
  and anything within 3.0 arcsec of a top-20 source; ties broken by the
  seeded (20261212) shuffle. Controls are rendered and classified
  IDENTICALLY and blind. The grand-design rate among controls estimates
  the bulk/false-positive-like rate at matched magnitude/size but lower
  ranking proxy (ellipticity/S-N): a top-20 grand-design rate not
  exceeding the control rate is not evidence of a ranked excess.
  The true classifier false-positive rate is measured separately on
  blind smooth-disk injections (below).
- Total committed: 105 stamps, ALL classified. If a selected source
  cannot be rendered, the failure is recorded and counted in denominators
  as rendered-failed; NO replacement after ranking. No member is dropped
  after inspection. The cap is not expanded after seeing stamps.

## Colour (catalogue-only, computed before inspection for the 105 only)

The consolidated parent carries no colour. Colour for each inspected
source is computed at build time (before any stamp is viewed) from the
L4 rows in work/highz/cat/<prog>/<rep_cell>.parquet: median aper08_flux
over rows within 0.5 arcsec of the catalogue position, per filter
(f106 where present, else f062; 1049 expected f062 only), colour =
m_second - m158 with AB = 31.4 - 2.5 log10(aper08_flux), using the
representative-row position (rep_x/rep_y, fallback ra/dec sky-to-pixel).
Sources with no second-filter row within 0.5 arcsec get colour = NaN and
are excluded from colour-binned fractions only (count stated). Colour
bins in reports are tertiles of the inspected subset with valid colour
(descriptive diagnostic, rule frozen here; no physical threshold claimed).

## Stamps

181x181 px (9.96 arcsec) cutouts centred on the catalogue centroid from
family-L L3 sky-cell coadds, F158 primary, up to 3 visit coadds per
filter (catalogue detection within 0.5 arcsec in that cell/visit/filter,
largest exposure first; muse_mergers Amendment-A2 fallback if no
catalogue detection: the cell's largest-exposure visits, stamp kept only
if >=50% finite pixels), each cutout minus its median, inverse-variance
combined by robust pixel scatter. Second filter rendered the same way
where a covering coadd exists (expected F106 in 1062/1084, F062 in 1049,
per muse_dustlane). Coadds are read by HTTP range requests and are not
retained. Number of visit coadds per stamp is recorded.
Second-pass zooms (centre crop, bright + faint stretches, both filters):
for every galaxy classified grand_design_2arm, multi_arm, or marginal
grand-design at sheet stage; the zoom decision is the recorded one.

## Visual classification classes (frozen, blind sheets)

Sheets carry only a code (SP-<prog>-NN) and field; magnitudes, sizes,
scores and colours are not printed; top+control order shuffled (seed
20261212); kind/rank live only in targets.csv. Classes:
- grand_design_2arm: exactly two dominant, continuous spiral arms,
  roughly opposite each other, coherent spiral curvature, extending over
  a substantial fraction of the disk (>= ~1 r50), visible in F158 and,
  where a second filter exists, present and not contradicted there.
  Not a companion arc, not a ring segment, not a diffraction spike pair,
  not a coverage edge. A secondary confidence flag is recorded:
  clear (both arms traceable over >=180 deg of azimuth each) or marginal
  (two-arm pattern probable but one arm fragmented/faint). Only clear
  counts in the headline grand-design fraction numerator; marginal is
  reported separately and included in a stated sensitivity count.
- multi_arm: three or more continuous spiral arms, or one dominant arm
  plus clearly continuous branch arms, with coherent spiral curvature.
- flocculent: patchy, clumpy, fragmented arc segments with no dominant
  continuous arm pattern (many short segments at unrelated azimuths).
- smooth: no resolvable arm pattern at either stretch - smooth disk,
  S0-like, or elliptical; includes face-on disks whose arms, if any, are
  below the stamp surface-brightness sensitivity. Recorded as measured.
- artefact_blend: diffraction spikes / saturated-star halo or trail,
  cosmic ray, coadd coverage edge, or an unrelated superposition/pair
  whose apparent arm pattern is produced by the blend.
Secondary flags (recorded per object, NOT classes): bar_apparent
(central elongated bar visible), ring_apparent (closed annulus visible),
single_filter (no covering second filter). These exist only to state
the ringgal/barfrac boundaries on overlaps.

## Pixel characterisation (not re-ranking, not evidence)

On each combined F158 stamp: background-subtracted (annulus median
3.0-4.9 arcsec) clipped stamp; asymmetry A (180-deg rotation, r<=2 arcsec)
with left-right mirrored-stamp sanity (agreement <1e-6 relative required,
max error reported; mismatch = code fault, stamps re-rendered);
clumpiness S (r<=1.0 arcsec, 5x5 boxcar residual, as in muse_dustlane);
m=2 azimuthal power fraction in the annulus 1.0-2.5 x r50 (clipped to
0.35-2.5 arcsec), reported per object. Visual class remains the evidence;
the m=2 statistic is characterisation only (a centred bar or an
edge-on-ish disk also produces m=2 power).

## Reported fractions (frozen structure)

Grand-design (clear) fraction = grand_design_2arm-clear / classified
denominator, reported for: top-20 pooled, controls pooled, all inspected
pooled; per field; vs m158 bins (<=20.5, 20.5-21.5, >21.5); vs colour
tertiles (valid-colour subset); vs ellipticity bins (<=0.20, 0.20-0.40)
as the inclination caveat diagnostic. Wilson 95% intervals for every
headline rate. The inspected subset is ranking-selected: fractions apply
to the inspected subset (top and matched controls separately), NOT
extrapolated to the full parent population, and the top-vs-control
contrast is a detectability contrast, not a population excess claim.
Per-class counts for all five classes in every breakdown.

## Injections (blind, committed)

18 synthetic stamps in the same format/sheet style, shuffled blind with
synthetic codes, classified by the same eye/class definitions BEFORE the
truth key is opened: 6 smooth exponential disks (no arms), 6 grand-design
two-arm logarithmic spirals (pitch ~15-25 deg, arm modulation extending
0.3-2.0 x r50), 3 multi-arm (m=3) spirals, 3 flocculent (random short arc
segments, no continuous pattern). All convolved with a ~0.18 arcsec
Gaussian PSF, noise matched to a typical stamp robust scatter, sizes/
brightnesses spanning the inspected range. Recovery = fraction of two-arm
synthetics called grand_design_2arm (clear or marginal, stated);
false-positive rate = fraction of smooth synthetics called
grand-design (the control-rate FP measure for smooth disks), plus
multi-arm/flocculent cross-class confusion matrix. This measures the
visual classifier on this stamp format, not field completeness; stated
as such wherever used.

## Known-object and novelty checks

For every grand_design_2arm (clear or marginal) and multi_arm case:
SIMBAD cone (Harvard mirror TAP) at 10 arcsec with a must-return control
cone (known grand-design, M51/NGC 5194, RA 202.4699 Dec +47.1953, 60 arcsec)
through the same code path first - an empty/failed control makes results
"not checked", recorded plainly. Skydex cone via code/skydex/match.py
(no index rebuild; other agents work in parallel). Dedupe vs mergers
clear positions within 10 arcsec; overlaps with ringgal/barfrac target
lists within 10 arcsec reported as boundary overlaps. A case matching a
known spiral in SIMBAD or a Skydex entry within 10 arcsec is a known
recovery (positive control), not a candidate. Query dates recorded.
NED/VizieR: attempted only if SIMBAD path works; otherwise recorded as
not checked with the reason.

## Latent-image test

Claims rest on multi-visit L3 coadds (visit counts recorded per stamp).
A morphology verdict on a multi-visit coadd does not rest on a single
exposure, so the latent/persistence test for single-visit sources is
stated as inapplicable to a morphology claim on multi-visit coadds; if
any reported grand-design case rests on a single visit coadd, the test
of code/transients2/21_latent_check.py must be applied or its
non-application stated instead of a pass.

## Draft rule

Census-style entry only (fraction measurement + per-object verdicts; no
discovery claim for known spirals). House credit: three-name discoverer
with Muse Ember 1.1 (AI agent) measured_by/found_by, per the wave house
rule. Staging limits: <=95 files, <4 MB total, <=500 KB per file,
<=150 KB per cutout, short_description <=120 chars. The staging script
carries the `if grep ...; then exit 1; fi` leftover-path test, proven by
a planted bad file in a scratch dry run, followed by the offline
validator. Coordinator decides publication; no git/PR by agent.

**Amendment A1, 2026-12-12 (before ranking was acted on for inspection;
no pixel stamp rendered or viewed).** Three corrections from the
catalogue-only step-zero/build stage, which had seen only aggregate
counts (00_counts.py) and the uninspected build tables:
1. Code bug: the first build matched 20 controls per field (one per
   top-20 source). The frozen commitment is 15 per field, matched to the
   first 15 ranked tops. Rebuilt before any stamp existed.
2. Colour bug: the first build stored the second-filter absolute
   magnitude. Colour is now the aperture-consistent catalogue colour
   m_second - m158 from median aper08_flux within 0.5 arcsec in the SAME
   cell/filter rows (f158 rows of the same cell parquet), stored as
   colour_mag. Rebuilt before any stamp existed.
3. Magnitude-bin reporting: step-zero counts showed the frozen parent
   plus ranking concentrates the inspected subset at m158 18.0-18.6
   (parent medians 18.6/18.9/19.3; top-20 maxima 18.35/18.30/18.58), so
   the originally frozen fixed bins (20.5, 21.5) would be empty.
   Magnitude reporting bins are amended to tertiles of m158 over the
   pooled inspected subset (top+controls, edges recorded in
   build_summary.json), exactly as already specified for colour. This is
   a narrow bright lever arm (about 18.0-18.6 mag) and is stated as such;
   no fraction vs magnitude beyond that range is claimed.

**Amendment A2, 2026-12-12 (before any stamp rendered).** Colour filter
differs by field (f106 in 1062/1084, f062 in 1049), so colour tertiles are
computed WITHIN each field/filter and pooled colour-binned fractions use
within-field tertile membership. Tertile edges are recorded in the
summary tables. No pixel had been viewed.
