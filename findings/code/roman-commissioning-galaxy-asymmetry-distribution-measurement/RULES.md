# muse_galasym - frozen rules

Frozen: 2026-12-13 04:01 UTC, BEFORE any asymmetry A was computed on the
real sample. Catalogue counts/strata used to size the sample were seen;
no real pixel A, A distribution, or A-vs-threshold result was seen.
Any later change is a dated amendment here with what had been seen.

## Novelty gate (done first, before freezing)
- Skydex repo findings searched for asymmetry/CAS/merging/tidal/jellyfish/ring.
- roman-commissioning-merging-galaxy-candidates (PR741): visual top-20+controls
  (90 stamps); A used only as characterisation there ("not the evidence"),
  median A quoted, no A distribution, no threshold fraction census.
- roman-commissioning-tidal-stage-census-limits (PR911): categorical stages
  S0-S3 on the same 120 stamps; A>=1.0 only separates S3 from S0 in two cases.
- roman-commissioning-jellyfish-search-limits: directional wedge asymmetry
  for ram-pressure tails in clusters, not a field-galaxy A distribution.
- roman-commissioning-ring-galaxy-search-limits: categorical ring search.
- No entry reports a quantitative CAS-type A distribution vs magnitude/size
  on a systematic (not top-ranked) bright extended sample, nor a disturbed
  fraction at a frozen A threshold with synthetic recovery. Proceed.
  Stop rule would have applied if such a census existed.

## Question
Quantitative CAS-type asymmetry distribution in commissioning deep fields
1049/1062/1084: A vs magnitude and size, and disturbed fraction at a frozen
A threshold (with sensitivity vs threshold), per field. This is a
distribution measurement, not a candidate search; no new candidate is claimed.

## Parent and sample (frozen)
Parent read-only: work/muse_mergers/parent_<prog>.parquet (PR741 parent:
F158 18-24, SNR8>=8, extended>0.5, semimajor>=0.12, r50>=0.12, psf_flags==0,
nrows>=3, nvis>=2; verified counts 64073/90041/217586 in script 01).
Additional frozen cuts for THIS sample:
- 18.0 <= m158 <= 23.0
- semimajor >= 0.20 arcsec and r50 >= 0.20 arcsec (resolved for a 0.055 arcsec pixel)
- nn_distance >= 3.0 arcsec (nearest catalogue neighbour centre outside the
  maximum A aperture radius 2.0 arcsec plus margin; close-pair systems are
  therefore excluded by design and the fraction is for this eligible sample)
Stratified random draw, seed 20261215: per field, per magnitude stratum
[18-20, 20-21, 21-22, 22-23], draw 12 sources = 48/field, 144 total.
Equal per-stratum counts by design (not population-weighted); population
fractions for the eligible sample are also reported with stratum weights
from the eligible parent counts. Pixel cap: 144 stamps maximum.

## Stamps (frozen)
181x181 px (9.96 arcsec) F158 L3 sky-cell coadds, up to 3 visit coadds,
same range-request photlib logic as muse_mergers (copied into
code/muse_galasym/photlib.py, chain dir redirected), family-L cells,
representative detection if present else find_cell/fallback visits as in
muse_mergers 02_stamps.py, per-cutout median subtracted, inverse-variance
combined. F106 not used. nvis recorded per stamp. Nothing bulky retained
except the 144 stamp npz files in the work folder (not staged).

## A definition (frozen)
Pixel scale 0.055 arcsec. Stamp centre pixel (90,90) is the catalogue
position (representative pixel, rounded).
- Background bg = median of stamp pixels with 3.0 <= r <= 4.9 arcsec from
  stamp centre (finite pixels). I = stamp - bg; non-finite = masked.
  Iclip = clip(I, 0, None).
- Aperture radius r_A = clip(3.0 * r50_catalogue, 0.75, 2.0) arcsec.
  (Size-adaptive, CAS-like; reported per object.)
- Centroid/rotation minimisation: rotation centre (cx,cy) searched over
  integer offsets dx,dy in [-3,3] px from (90,90); I180[y,x] =
  Iclip[2cy-y, 2cx-x] (0 / masked where out of bounds). Choose the centre
  minimising A_raw; ties broken by smallest dx^2+dy^2, then dx, then dy.
- A_raw = sum over aperture pixels (r <= r_A about chosen centre, both
  pixel and its 180 partner finite) of |Iclip - I180| / sum of Iclip over
  the same pixels. Denominator <=0 or aperture coverage <0.80 => unmeasurable.
- Masked-noise (background) term A_bkg: the same r_A aperture is placed at
  8 offset centres (+-3.2,0),(0,+-3.2),(+-2.3,+-2.3) arcsec from stamp
  centre; for each, sum|Bclip - Bclip180| over its aperture divided by the
  galaxy denominator above; A_bkg = median over offsets with coverage>=0.80
  (0 if none, flagged). This is the standard CAS background correction
  adapted to masked stamps.
- A = A_raw - A_bkg (primary statistic; A_raw also reported).
- PRIMARY disturbed threshold, frozen: A >= 0.50.
  Sensitivity thresholds also frozen and reported: 0.35, 0.75, 1.0.
  Fractions vs threshold are reported as a curve, so no conclusion rests
  on the primary value alone. A is a morphology statistic, not proof of
  a merger; "disturbed (A>=0.50)" wording only.

## Controls (frozen, run on the same code path)
- Rotated stamps: each real stamp rotated 180 deg must give the same A
  (reported A and A_raw) by construction: the statistic is a 180-deg
  rotation comparison and the centroid search and offset-aperture set are
  symmetric. Report max |delta A|; expected <1e-6 (tie-breaks may give
  a larger but still tiny value, reported if so). This is a code sanity
  check, NOT a false-positive control.
- Mirrored stamps (left-right flip): same invariance sanity, reported.
- Symmetric synthetics (null): pure elliptical Gaussian models (no
  companion/tail), assigned r50 in {0.25,0.40,0.60} arcsec cycling,
  ellipticity cycling {0.0,0.3,0.5}, PA cycling {0,45,90} deg, total flux
  at m=20.5 and m=22.0 levels, Gaussian noise sigma = median real-stamp
  annulus sigma (read from the stamp table; design otherwise frozen here),
  30 per flux level (60 total). Report A distribution and false-disturbed
  rate at each frozen threshold.
- Asymmetric synthetics (recovery): identical models plus a second
  Gaussian component of flux ratio 0.30 and separately 0.60 relative to
  the primary, separation 0.9 arcsec at PA cycling {0,90,180,270} deg,
  same r50 (companion sigma = 0.6*primary sigma), 30 per flux level per
  ratio (120 total). Recovery = fraction with A>=0.50 (and vs thresholds).
  Synthetic recovery measures this A code on these models only, not
  completeness for real mergers.

## Reporting (frozen)
Per field and pooled: A percentiles (10/25/50/75/90), A_raw percentiles,
disturbed fraction at 0.35/0.50/0.75/1.0 with Wilson 95% intervals,
A vs magnitude (strata + Spearman), A vs size (r50 bins <0.35, 0.35-0.60,
>=0.60 arcsec + Spearman), eligible-population weighted fraction at 0.50.
Highest-A examples are listed for illustration and checked against the
Skydex index (match.py) and the PR741 clear-merger positions; no new
candidate is claimed from A alone. Latent/persistence: distribution rests
on multi-visit coadds where available; nvis per stamp is reported and
no single-visit object is singled out as a candidate, so the latent test
for claimed faint sources does not apply (state in entry).
Known-object checks for the sample as a whole: not applicable (no new
candidate); Skydex overlap of the top-A example stamps is checked.

## Staging
Entry in skydex/muse_galasym/, id roman-commissioning-galaxy-asymmetry-
distribution-measurement (or coordinator-shortened equivalent recorded in
HANDOFF). Limits: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
short_description <=120 chars. Staging script must fail on limit excess
and carry the if-grep leftover-path test proven by a planted bad file.
House credit EXACTLY:
- discoverer: "@pmcao, Anna Cao, Alex Cao"
- found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
- measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
claim:/reproduce: fields complete; images.figure as needed.

## Amendment A1, 2026-12-13 (reporting only, after summary seen)
A definition, aperture, thresholds and sample are unchanged. After the
summary and synthetic breakdowns were seen, the entry adds three factual
reporting notes computed from the tables: (1) A_bkg tail in crowded fields
(A_bkg>0.5 counts and the most negative A values, with A_raw percentiles
tabulated alongside); (2) the measurable nvis distribution (83x3, 59x2, 1x1)
and that the single-visit stamp GA-1062-01 is an illustration only, not a
candidate, so no latent candidate test applies; (3) synthetic recovery vs
assigned r50 (the 0.9 arcsec companion falls mostly outside r_A=0.75 arcsec
for r50=0.25 arcsec models, so recovery there is near zero by construction
of the frozen aperture rule). No threshold or cut was changed.
