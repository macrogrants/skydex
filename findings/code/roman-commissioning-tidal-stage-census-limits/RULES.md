# muse_tidalstage - frozen rules

Frozen: 2026-12-12 (wave 9). Written before any tidalstage classification
was run and before any new control stamp was rendered. The novelty check
that precedes this file compared only the mergers class list and counts
(clear_merger / disturbed / undisturbed / artefact_blend in
work/muse_mergers/classifications.csv, summary.txt, HANDOFF.md and the
PR741 entry text): no pre-coalescence / coalescence / post-coalescence
stage census, and no stage fractions, exist there. The mergers disturbed
class mixes stages and the clear class mixes mainly the coalescence
stage, so a stage mapping is a new measurement, not a republication.
PR746 (jellyfish) boundary respected: a companion along a direction is
tidal/pair morphology here, not a ram-pressure claim; no jellyfish
candidate is claimed in this work.

## Purpose
Interaction-stage census (fractions, with classifier-agreement
statistics) on the mergers parent samples, reusing those parents
read-only. This is a measurement entry. No new individual candidate is
claimed unless it passes every check in section 6 and is not in the
PR741 list (section 6); highlighted systems are reported either way.

## Parents, ranked subset, controls (frozen)
- Parents (read-only, work/muse_mergers/parent_<prog>.parquet):
  1049: 64,073; 1062: 90,041; 1084: 217,586 consolidated F158 sources,
  exactly as built and frozen by muse_mergers (RULES.md there, incl.
  amendment A1). Counts are verified in script 01 and a mismatch stops
  the run. Nothing in muse_mergers is edited.
- Ranked subset: the frozen mergers top-20 per field (60 total,
  top20_<prog>.csv read-only), already rendered and visually classified
  by muse_mergers.
- Control subset, equal size (60 total, 20 per field):
  * legacy 10 per field drawn by muse_mergers with seed 20261212
    (controls_<prog>.csv), already rendered/classified there;
  * new 10 per field drawn here with seed 20261213 from the same parent
    parquet, excluding any source within 2.0 arcsec of a top-20 source,
    within 2.0 arcsec of a legacy control, or within 2.0 arcsec of an
    already-drawn new control of the same field (greedy in random order).
  New controls get F158 (and F106 where covering) stamps rendered by the
  same L3-coadd procedure as muse_mergers 02_stamps.py (181 px, up to
  3 visit coadds, A2 fallback), copied into this folder, 1 worker.
- Blind overlap (double-classification) subset: all 90 legacy objects
  (60 ranked + 30 legacy controls). Both classifiers C_pix and C_cat
  (below) are run on every one of the 120 inspected objects; agreement
  is reported pooled, per field, and on the 90-object overlap subset
  (identical set here, stated explicitly; the new 30 have no legacy
  visual class, which is the real difference).

## Stage definitions (visual meaning, frozen)
Pixel scale 0.055 arcsec, F158 PSF FWHM about 0.15-0.2 arcsec. A
"peak" is a nucleus-like local maximum (section below).
- S0 single/undisturbed: one dominant peak; no second peak at >=0.35
  arcsec with at least 20% of the primary peak flux; regular enough
  that the pixel asymmetry A (mergers definition, r <= 2 arcsec) < 1.0.
  An elongated smooth disc is S0 (ellipticity alone is not a stage).
- S1 pre-coalescence pair: two distinct peaks separated >=0.80 arcsec
  with a dark/faint gap: the saddle brightness on the smoothed,
  background-subtracted stamp along the inter-peak segment (middle
  30-70%) is <25% of the fainter peak. Projection is not excluded.
- S2 coalescence (late-stage double): two peaks separated >=0.35
  arcsec, with connecting light: saddle >=25% of the fainter peak, or
  separation <0.80 arcsec (a gap cannot be resolved as dark).
  Includes a peanut double nucleus / common envelope / bridge.
- S3 post-coalescence (final, single-nucleus remnant): one dominant
  peak (no qualifying second peak) but disturbed morphology,
  operationalised as A >= 1.0 (one-sided/tidal/lopsided remnant).
- X artefact: legacy muse_mergers visual class artefact_blend, or a
  stamp with <50% finite pixels within 2 arcsec, or (new objects only,
  catalogue trail signature) semimajor >=2.5 arcsec AND ellipticity
  >=0.75 AND growth >=10 AND segment_area >=10 (the bright-star-trail
  signature that dominated the 1084 top-20 in PR741).
- U ambiguous: C_pix and C_cat disagree and no legacy visual class
  exists to adjudicate (new controls only), or no peak is found.

## Classifier C_pix (pixel stamps only; blind to rank/kind/class)
Applied to the F158 stamp array only (legacy npz read-only in
work/muse_mergers/stamps/, new npz in work/muse_tidalstage/stamps/).
Background = median at 3.0-4.9 arcsec. Noise sigma = 1.4826*MAD at
3.0-4.9 arcsec. Smooth with a 3x3 boxcar. Peaks: local maxima of the
smoothed stamp within 2.5 arcsec of centre, value-background exceeding
8 sigma of the smoothed outer annulus, non-maximum suppression radius
6 px (0.33 arcsec, about 2x PSF FWHM). Primary = highest peak; second =
highest remaining peak at >=6 px with peak ratio >=0.20. A is recomputed
exactly as in muse_mergers (r <= 2 arcsec, 180-degree rotation).
Stage logic: second peak absent -> S3 if A >= 1.0 else S0; second
present -> S1 if separation >=0.80 arcsec and saddle ratio <0.25,
else S2. No peak -> U. Coverage <50% finite within 2 arcsec -> X.

## Classifier C_cat (catalogue only; blind to pixels/peaks)
Features are the mergers parent medians (nn_distance, growth =
aper08/aper02, semimajor, ellipticity, segment_area). Trail signature
above -> X. Else: if nn_distance <= 2.0 arcsec (<= the 0.8 arcsec
aperture scale times 2.5; a catalogue neighbour inside the stamp):
S2 if growth >= 8 or segment_area >= 8 (merged segment / common
envelope), else S1 (separate neighbour). Else if ellipticity >=0.60
and semimajor >=0.80 arcsec and growth >=6 (single extended envelope):
S3. Else S0. Thresholds come from the aperture and stamp scales
above, fixed here before C_cat is run on any object.

## Final stage adjudication (frozen)
- If C_pix == C_cat: that stage, except legacy artefact_blend -> X.
- If they disagree and a legacy visual class exists: artefact_blend
  -> X; clear_merger -> S2; undisturbed -> S0; disturbed -> S3 if
  either classifier says S3, else C_pix (pixel connecting light is the
  more direct stage evidence), with a disturbed visual never mapped
  to S0.
- If they disagree and no legacy visual class exists: U.
Stage fractions are reported for the ranked 60 and the control 60
separately (pooled and per field), over all inspected objects, and
secondarily over non-X/non-U objects. The control fraction scaled by
the parent size gives the parent-sample stage estimate; the ranked
fraction is explicitly not a parent fraction. Wilson 95% intervals
for every fraction. Agreement: percent agreement and Cohen kappa
(pooled, and S0/S1/S2/S3 only), plus the full confusion matrix.

## Highlighted late-stage systems and checks (frozen)
Highlighted = final S2 or S3, not X/U, nvis158 >= 2 visit coadds, and
not within 5 arcsec of any PR741 clear case (MM-1062-08
58.549290,-49.542638; MM-1062-13 58.113466,-49.358079; MM-1084-19
263.624168,+73.132090; dedupe is by coordinate join in script 04 and
the PR741 systems are listed separately, never re-claimed).
Checks, in order, for every highlighted system: (1) SIMBAD Harvard TAP
cone 10 arcsec, query path validated first on the Antennae cone
(180.47,-18.88, 120 arcsec; must return rows incl. Arp 244, else
"not checked"); (2) Skydex index via code/skydex/match.py only (no
rebuild), 10 arcsec. A system "passes all checks" iff it is
highlighted as above, SIMBAD returns 0 rows at 10 arcsec (or only a
generic counterpart with no interacting/merger identification, which
is reported verbatim), and Skydex returns 0 matches at 10 arcsec.
Latent-image test: highlighted systems rest on >=2-visit F158 coadds
by construction, so the single-date latent test does not apply; this
is stated, not passed silently. No system is called a new candidate
in the entry claim; passers are listed as highlighted late-stage
systems passing the stated checks (coordinator decides any claim).

## Planted tests (frozen forms)
(a) Synthetic stamps, seed 20261213, 20 each: S1 = two Gaussians
(FWHM 0.18 arcsec, separation 1.2 arcsec, flux ratio 0.6, no bridge)
on noise matched to the median legacy-stamp outer sigma; S2 = same
pair plus a connecting elongated Gaussian (40% of fainter peak,
FWHM along the pair axis 0.6 arcsec); S3 = single Gaussian plus a
one-sided exponential tail (30% of total flux, 0.8 arcsec scale,
one direction). Run through C_pix; recovery per planted stage.
(b) Rotated-copy disturbance of legacy final-S0 stamps (mergers
form): stamp + 0.35x its 180-degree rotation shifted 14 px; fraction
leaving S0 measures response. Both are sensitivity checks on the
classifier, not completeness for real mergers.

## Draft, staging, credit
Measurement (null-result claim_type) entry, house three-name credit:
discoverer "@pmcao, Anna Cao, Alex Cao", found_by/measured_by as in
AGENTS_COMMON.md. Staging limits: <=95 files, <4 MB total, <=500 KB
per file, <=150 KB per cutout; staging script fails on either limit,
carries the "if grep ...; then exit 1; fi" leftover-path test after
its sed step, proved with a planted bad file, then the offline
validator (check_finding.py --offline in a scratch checkout).
No git, PR, publishing, or edits outside code/muse_tidalstage/,
work/muse_tidalstage/, skydex/muse_tidalstage/. One worker,
nice -n 19 ionice -c3, thread vars =1, load gate <27 to start a
worker, >=32 start nothing.

**Amendment A1, 2026-12-12 (after 05_checks.py first run; classification unchanged).**
The Skydex matches for highlighted systems are all table-origin rows
of the PR741 entry (its bundled classifications table lists all 90
inspected galaxies), plus one dust-lane table row, not primary
positions of other findings. Pass criteria are unchanged and, because
every highlighted system is already a row of the PR741 inspected
sample, no highlighted system is claimed as a new candidate in the
entry. A supplementary nearest-SIMBAD-separation column (script
05b_nearest.py) is added for reporting; it does not change any stage,
fraction, or pass/fail outcome.
