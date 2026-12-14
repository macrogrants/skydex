# RULES - muse_1026tracks: cosmic-ray multi-pixel track morphology census, program 1026 (single exposure)

Frozen 2026-12-14 BEFORE any program-1026 multi-pixel (2-6 px) cluster was
counted for this task. Seen before freezing: AGENTS_COMMON.md on kurn;
progress.md tail; progress-muse.md tail on kurn; PLAN_BACKGROUND.md on kurn;
work/muse_1026cosmic/RULES.md + HANDOFF.md (the single-pixel sharp-seed census
on this same single exposure, with its frozen DQ-only Tier A/Tier B static
exclusion); work/muse_deepcosmictracks/RULES.md + trackdetect.py (the frozen
multi-pixel morphology detector this task mirrors verbatim, on disjoint
programs 1049/1062/1084); work/muse_1061tracks/RULES.md + HANDOFF.md (the same
detector on program 1061). No 1026 multi-pixel track count, rate, elongation
or orientation statistic had been computed when these rules froze. Exposure
audit inherited, re-verified by 01_inventory.py before counting (keys.tsv +
visit index only, no pixel content): program 1026 has exactly ONE unique
exposure stem r0102601001001001001_0001 (F146, start 2026-10-23T04:04:00.853,
effective exposure time 101.19905 s in the visit index, verified from L2 meta
per detector-exposure in the census), 18 detector exposures wfi01..wfi18.
Amendments after this file must be dated with reason and what had already
been seen.

## Novelty / dedup (checked 2026-12-14 before freezing) - distinct observable
- muse_1026cosmic is a SINGLE-PIXEL sharp-seed census (PR923 verbatim: local
  max, sigN/sigB>=12, neigh_max_ratio<=0.35, sum3<=1.90, sum5<=2.40; planted
  pairs/triples 0/40 by construction) on this same single exposure, all 18
  detectors, Tier A pooled net +713 (real 1110 vs inverted 397). It is context
  for this task, not the observable: it rejects by construction exactly the
  multi-pixel clusters counted here, and no 1026cosmic number is pooled into
  any headline here.
- muse_deepcosmictracks (1049/1062/1084) and muse_1061tracks (1061) apply this
  multi-pixel detector to disjoint programs. PR923 and all sibling cosmic
  censuses are single-pixel detectors. Skydex index rebuilt 2026-12-14
  (1029 findings): no program-1026 multi-pixel track-morphology entry; final
  dedup is the offline validator at staging. If a 1026 track-morphology entry
  is found later, stop and report instead of proceeding.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >=40 before every compute
step/fetch; never start at >=48 (gated launcher waits until load <40).
nice -n 19 ionice -c3. OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy import and in shell env. ALL compute on kurn only; no Mac
compute (Mac transports text files and views figures only). Own folders
only: code/muse_1026tracks/, work/muse_1026tracks/,
skydex/muse_1026tracks/. No git/PRs (gate batches measurements). Other
agents files read-only. L2 arrays fetched by ASDF range reads (full-file
fallback parsed then deleted); no cal file retained. Retained per
detector-exposure: cluster/candidate/DQ tables only (npz chunks, rebuilt
by run_all.sh, not staged).

## Frozen multi-pixel detector (muse_deepcosmictracks verbatim)
trackdetect.py copied verbatim from muse_deepcosmictracks (the detector code
is byte-identical; only the module docstring folder name differs in sibling
copies). Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid
pixel: finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion
at candidate stage (DQ read afterwards; saturation handled below). Maps:
bg128 = median of 128x128 block; excB = SCI - bg128; sigB = excB/ERR.
Candidate pixels (per sign): real sigB>=8; inverted control -sigB>=8 from
the SAME maps. Clusters: 8-connected candidate pixels. Tallies recorded for
npix=1 (SINGLE) and npix>6 (EXTENDED, excluded from headline classes) and for
2-6 px clusters with peak sigB<12 (low-peak tally, not headline). HEADLINE
POOL: npix 2-6 AND peak-pix sigB >= 12 (sign-specific). Morphology per
headline cluster (weights w_i = sign-specific excB>0): weighted centroid
and covariance of pixel (x,y); eigenvalues l1>=l2; elongation =
sqrt(l1/l2) (99.0 if l2<=1e-12); perp_rms = sqrt(l2); position angle =
0.5*atan2(2Cxy, Cxx-Cyy) in degrees mapped to [0,180) (for PAIR: angle of
the separation vector, mod 180). Also recorded: npix, peak sigB, second
pixel sigB, sum sigB, peak (y,x), bbox pixels, DQ bits (sat any &2, jump
any &4, jump peak, DNU peak &1, persist peak &32, outlier peak &128).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline clusters with any pixel DQ&2
(SATURATION, bit 2) are excluded from clean rates in BOTH tiers and tallied
separately; this removes saturated-star bleed cores by construction.

## Static exclusion (frozen; DQ-only tiers, single exposure - the 1026cosmic tiers)
Program 1026 has one exposure, so repeats allow no empirical-static
(persistent-seed), no >=3-of-N static-DNU, and no sign-specific
candidate-persistence exclusion of the deepcosmictracks/1061tracks type.
The static part is therefore replaced, before counting, by DQ-only tiers
read from the same single exposure, frozen identically in muse_1026cosmic
and reported together, both signs sharing the same DQ union per detector:
- Tier A (PRIMARY): per detector, a cluster (real or inverted) is excluded
  if ANY of its pixels carries DQ HOT(2048)|WARM(4096)|DO_NOT_USE(1) in
  this exposure. Searched area per detector-exposure =
  valid_count - |HOT/WARM/DNU union| (union counted on finite SCI/ERR
  pixels; overlap with invalid/border pixels neglected, stated). Known
  cost (stated as the Tier-A limit, as in 1026cosmic): per-exposure
  DO_NOT_USE acquired by genuine jump/cosmic pixels is also excluded,
  biasing Tier-A rates low, and Tier-A peak-DNU fractions are 0 by
  construction (reported as such, not as a recovery measurement).
- Tier B (SENSITIVITY): exclude only DQ HOT|WARM pixels, area =
  valid_count - |HOT/WARM|. Tier-B net rates are labelled upper bounds
  wherever shown, because Tier B is known from PR923 A1 / 1026cosmic to
  leave static-bad-pixel dips in the inverted control (1026cosmic Tier B:
  every detector net negative, inverted 132327 vs real 1597 at
  single-pixel level).
A cluster is Tier-clean iff NO cluster pixel is in that tier union AND it
passes the saturation veto. No other exclusion tier, cut, or post-hoc
rescue is applied. Contamination rule (frozen, as in 1026cosmic): any
headline cell with net<=0 is reported as an UPPER BOUND on that class
(raw real rate quoted), no post-hoc cut.

## Exposure selection (frozen; the whole program)
- The single program-1026 exposure r0102601001001001001_0001, F146, ALL 18
  detectors wfi01..wfi18: 18 detector-exposures, 18 (detector) cells
  (batch_count 18). No subsample, no second filter, no repeat.
- 01_inventory.py verifies before counting: exactly 18 _cal keys and 18
  per-detector _cat keys for the stem in data/index/keys.tsv, and that the
  stem is the only 1026 L2 stem in the index. If the audit disagrees,
  counting stops for a dated amendment.
- Pilot frame (planted substrate + star control): wfi01 of the single
  exposure. The UNPLANTED wfi01 census count enters the census once (the
  census covers all 18 detectors including wfi01); planted copies enter no
  rate. This differs from deepcosmictracks/1061tracks, whose pilots were
  extra frames outside their samples - here there is no extra exposure.

## Rates, pooling, distributions (frozen)
Rate per 10^6 pixel-seconds per sign = N / (searched_pix * effective
exposure time) summed over the group; searched pixel-seconds are
tier-specific (each tier/sign uses its own tier area; the DQ union is
sign-shared so real/inverted areas within a tier are equal). Net = real -
inverted; Poisson error sqrt(N_real/pixsec_r^2 + N_inv/pixsec_i^2) x 1e6.
Headline groups (Tier A primary; Tier B alongside, labelled upper bound):
per (class) pooled over the 18 detectors (the single F146 rate) and per
(detector, class) - 18 cells per class. A pooled-over-detectors number is
the single-filter pooled rate, labelled a reference average over searched
cells only. Also reported: raw (non-net) rates, per-detector rates,
SINGLE/EXTENDED/low-peak tallies (raw pool, both signs), and a
heterogeneity diagnostic: chi2 of per-detector Tier-A net rates vs the
pooled rate (Poisson errors, 17 dof) per class, reported not smoothed,
as in 1026cosmic. Distributions (Tier A clean; real, inverted, net):
npix 2..6 by class; elongation bins [<1.5,1.5-1.8,1.8-2.5,>=2.5] x npix
(3-6); TRACK and PAIR orientation in 30-deg bins over [0,180), pooled.
cm^2/s only if labelled nominal 10 um pitch; pixel-seconds primary.

## Planted recovery (frozen; pilot wfi01 copy only, excluded from rates)
On the pilot frame copy (in memory; unplanted counts unaffected): shapes
(offsets in px) single; pair_h; pair_diag; line3_h; line3_diag; line4_h;
line4_diag; line6_h; line6_vert; L3; plus a Moffat PSF arm (FWHM 1.7 px,
peak sig 20/40). Amplitudes: equal per-pixel sig 12/20/40 x ERR for the
shapes (PSF arm 20/40 only). 40 positions per (shape,sig) cell, quiet
(finite, sigB<6 in an 11x11 box, no HOT|WARM|DO_NOT_USE pixel in that box,
centres >18 px apart, seed 20261214 - the Tier-A box requirement is the
dated mechanics adaptation to the Tier-A recovery definition, frozen
here before the pilot ran). Recovery = a headline-pool (2-6 px,
peak>=12) cluster with any pixel within 1 px (Chebyshev) of the planted
peak pixel, sat-clean AND Tier-A-clean (no HOT|WARM|DNU pixel); class
recorded (PAIR/TRACK/COMPACT/MISS; SINGLE plants are outside the headline
pool by construction and are reported as such). Expected: straight lines
-> TRACK, pairs -> PAIR, PSF -> NOT TRACK, L3 as measured. NOT folded
into rates.

## Pilot star control + census-wide catalogue-row test (frozen)
Pilot (deepcosmictracks/1061tracks verbatim): on the unplanted pilot
frame (wfi01), L4 rows with psf_flux>2e4 nJy; rounded (x_psf,y_psf); a row
matches a headline-pool cluster if any cluster pixel lies within 2 px
(Chebyshev). Report bright-row count, matched rows, matched class mix.
Census-wide (1026cosmic definitions adapted to the Tier-A clean
headline pool): L4 catalogues of the single exposure for all 18 detectors
(range/full reads of x_psf/y_psf/psf_flux only, deleted after read):
fraction of ALL rows with a Tier-A clean headline cluster (any pixel)
within 2 px and within 5 px of (x_psf,y_psf); shifted (+50,+50 px)
control at the same radii. With one exposure no repeat-based removal of
sky-fixed star cores exists; this test bounds their association, it does
not remove census clusters.

## DQ recovery (frozen)
On Tier-A clean real headline clusters: any-pixel JUMP (DQ&4) fraction
(conditional on non-DNU pixels, labelled as such), peak-pixel JUMP,
peak-pixel DNU (&1; 0 by construction in Tier A, reported as such),
PERSISTENCE (32) and OUTLIER (128) fractions; same for inverted, and the
same table for Tier B (where peak-DNU is measurable). Saturation (2) is
the veto above (reported as vetoed counts). Latent-image test: not
applicable (no sky source claimed; events are detector clusters).

## Deliverables (measurement entry; single-exposure limits prominent)
work/muse_1026tracks/: RULES.md, inventory.txt, sample.csv, load_log.txt,
planted.csv, planted_summary.txt, catrows.csv, rates_headline.csv
(Tier A primary + Tier B pooled, per class), rates_perdetector.csv (both
tiers), size_distribution.csv, elong_distribution.csv,
orientation_distribution.csv, dq_summary.csv, tallies.csv,
summary_numbers.txt, summary.json, figs/ (3 PNG <=150 KB, VIEWED),
HANDOFF.md. npz chunks rebuilt by run_all.sh, not staged.
Skydex draft skydex/muse_1026tracks/roman-1026-cosmic-ray-multi-pixel-track-census/,
claim_type measurement, viewer figure, images.figure set,
reproduce.files naming EVERY staged file, batch_count 18,
short_description <=120 chars. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Staging enforces <=95 files, <4MB, <=500KB/file, <=150KB/image, if-form
leftover-path grep proven by planted bad file in scratch dry run;
offline validator exit 0. No git/PR.

## Limits / not checked (stated in entry, prominently)
SINGLE EXPOSURE is the main limit: no repeat-based empirical-static,
static-DNU or candidate-persistence exclusion exists; Tier-A DQ-only
exclusion substitutes for them and biases rates low by also removing
DO_NOT_USE-accompanied genuine jump pixels (Tier B shows the opposite,
contamination-dominated, bound). Sky-fixed faint star/galaxy cores cannot
be removed by detector-coordinate repetition here; the inverted control
does not bound real-only star-core contamination, so rates are read with
the catalogue-row test and the COMPACT control class beside them. Not the
incident cosmic-ray flux or hit charge (pipeline jump step removes most
charge before L2; counts surviving 2-6 px sig>=8/peak>=12 clusters in
this one frozen configuration only). Only F146, one date (2026-10-23),
one 101.2 s exposure: no exposure-time constancy test, no cross-filter
or full-release extrapolation. Clusters >6 px and low-peak (<12)
multi-pixel clusters are tallied, not headline classes. Latent-image
test n/a (no sky source claimed). Known-object/Skydex position checks
n/a (no sky coordinates; novelty = index/validator dedup). No pooled
headline with 1026cosmic, deepcosmictracks or 1061tracks.

## Amendments
- (none at freeze)
- Amendment A1, 2026-12-14 (after census counts and the row-centric
  catalogue test were seen; diagnostic only, no cut, threshold or headline
  change): add 05b_catclusters.py, a cluster-centric version of the frozen
  catalogue-row test. Per Tier-A clean real class, the fraction of clusters
  (8-connected components of the clean pixel list, per detector/class)
  with an L4 row within 2 px (Chebyshev) of any cluster pixel, plus the
  shifted (+50,+50) control. Reason: the Tier-A pool proved COMPACT-
  dominated with 7.19% of all catalogue rows within 2 px of a clean
  cluster pixel, so the row-centric fraction alone does not bound
  per-class sky-core association of TRACK/PAIR clusters. This diagnostic
  is reported alongside the frozen rates and removes no cluster.
