# RULES — muse_1061tracks: cosmic-ray multi-pixel track morphology census, program 1061 only

Frozen 2026-12-14 BEFORE any program-1061 multi-pixel (2-6 px) cluster was
counted for this task. Seen before freezing: AGENTS_COMMON.md; progress.md
tail; PLAN_BACKGROUND.md on kurn; progress-muse.md tail on kurn;
work/muse_1061cosmic/RULES.md + HANDOFF.md (the single-pixel sharp-seed
census on this program, whose headline finding is that the inverted
control dominates: all five per-filter net rates negative, quoted there
as upper bounds on the clean REAL counts); and the sibling
muse_deepcosmictracks RULES.md + trackdetect.py + planted_summary.txt on
kurn (the frozen multi-pixel morphology detector this task mirrors
verbatim on a disjoint program). No 1061 multi-pixel track count, rate,
elongation or orientation statistic had been computed when these rules
froze. Amendments after this file must be dated with reason; the pilot
frame is excluded from all rates.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable
- muse_1061cosmic is a SINGLE-PIXEL sharp-seed census (local max,
  sigN/sigB>=12, neigh_max_ratio<=0.35, sum3<=1.90, sum5<=2.40; all kept
  clusters 1 px; planted equal-brightness pairs/triples 0/40 by
  construction) on the SAME frozen 10-exposure subsample used here. Its
  inverted-dominated result is context for this task, not the observable:
  a sharp negative-excess population can dominate the single-pixel
  detector while the multi-pixel pool (different pixels, lower per-pixel
  threshold, no sharpness ratios) behaves differently, or identically.
  Measuring that is the point; no 1061cosmic number is pooled into any
  headline here.
- muse_deepcosmictracks applies this same multi-pixel detector to
  programs 1049/1062/1084 (disjoint from 1061). PR923 and all sibling
  cosmic censuses (1007/1026/1043/1061/1087/1055/1018+1006/1054/
  1020+1083/1062-edfcosmic) are single-pixel detectors. No 1061
  multi-pixel track/cluster morphology product exists in any sibling
  folder. Skydex program-1061 dedup is re-checked at staging (offline
  validator + index match); if a 1061 track-morphology entry is found,
  stop and report instead of proceeding.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker
at load >= 48 (gated launcher waits until load < 40). nice -n 19
ionice -c3. OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before
numpy import and in shell env. ALL compute on kurn only; no Mac compute
(Mac only transports text files and views figures). Own folders only:
code/muse_1061tracks/, work/muse_1061tracks/, skydex/muse_1061tracks/.
No git/PRs. Other agents' files read-only. L2 arrays fetched by ASDF
range reads where possible (full-file fallback parsed then deleted); no
calibrated file retained. Retained per detector-exposure:
cluster/candidate/DQ tables only (npz chunks).

## Frozen multi-pixel detector (muse_deepcosmictracks verbatim)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion at
candidate stage (DQ read afterwards; saturation handled below). Maps:
bg128 = median of 128x128 block; excB = SCI - bg128; sigB = excB/ERR.
Candidate pixels (per sign): real sigB>=8; inverted control -sigB>=8
from the SAME maps. Clusters: 8-connected candidate pixels. Tallies
recorded for npix=1 (SINGLE) and npix>6 (EXTENDED, excluded from
headline classes) and for 2-6 px clusters with peak sigB<12 (low-peak
tally, not headline). HEADLINE POOL: npix 2-6 AND peak-pix sigB >= 12
(sign-specific). Morphology per headline cluster (weights w_i =
sign-specific excB>0): weighted centroid and covariance of pixel (x,y);
eigenvalues l1>=l2; elongation = sqrt(l1/l2) (99.0 if l2<=1e-12);
perp_rms = sqrt(l2); position angle = 0.5*atan2(2Cxy, Cxx-Cyy) in
degrees mapped to [0,180) (for PAIR: angle of the separation vector,
mod 180). Also recorded: npix, peak sigB, second pixel sigB, sum sigB,
peak (y,x), DQ bits (sat any &2, jump any &4, jump peak, DNU peak &1,
persist peak &32, outlier peak &128).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline-clean clusters with any pixel DQ&2
are excluded from clean rates and tallied separately.

## Exposure selection (frozen; identical subsample to muse_1061cosmic)
Per imaging filter (F062/F106/F146/F158/F213; any other token, e.g.
grism, excluded), the mid-block consecutive repeat pair already frozen
by muse_1061cosmic: sorted exposure indices n//2-1, n//2 (F062 n=36:
indices 17,18; others n=18: indices 8,9), all 18 detectors.
10 exposures x 18 detectors = 180 detector-exposures:
- f062 r0106101001001004001_0018, _0019 (224.53539 s, 2026-10-26)
- f106 r0106101001001005001_0009, _0010 (192.91069 s, 2026-10-27)
- f146 r0106101001001007001_0009, _0010 (151.79858 s, 2026-10-27)
- f158 r0106101001001006001_0009, _0010 (192.91069 s, 2026-10-27)
- f213 r0106101001001003001_0009, _0010 (192.91069 s, 2026-10-26)
Single visit 2026-10-26/27 at (52.7463,-52.6001), Abell 3128. Pilot
(excluded from rates): f213 r0106101001001003001_0001 wfi01 (the
muse_1061cosmic pilot). 01_inventory.py verifies every key against
data/index/keys.tsv before counting.

## Static exclusion / searched area (frozen; 1061cosmic windows, sign-specific candidates)
Per detector over its 10 det-exposures in the sample:
(a) HOT/WARM: DQ bits 2048|4096 in ANY det-exp (shared both signs);
(b) static-DNU: DQ&1 in >=3 of 10 det-exp (shared both signs);
(c) candidate-pixel persistence at sigB>=8, sign-specific (real
    candidates for real clusters, inverted candidates for inverted):
    (c1) per (filter, detector): candidate in BOTH pair exposures;
    (c2) per detector pooled: candidate in >=3 of 10 det-exp.
A cluster is clean iff NO cluster pixel is in its sign-specific union
(a|b|c) AND it passes the saturation veto (DQ&2 tally separate).
Searched area per (filter, sign) = sum over det-exp of
(valid_count - |union_sign|) x effective_exposure_time (L2 meta).
Limit stated: sky-fixed cores that move in detector coords between the
pair exposures are not caught by (c1); bounded by COMPACT class,
inverted control, saturation veto, PSF planted arm and the pilot
catalogue-star control.

## Rates, pooling, inverted-dominance check (frozen)
Rate per 10^6 pixel-seconds per sign = N / pixel-seconds over the group.
Net = real - inverted; Poisson error from both counts and areas.
Headline groups: per (filter, class) — 15 cells (5 filters x
PAIR/TRACK/COMPACT). NO pooling across filters (exposure times and
blocks differ); a pooled-over-filters number, if shown, is reference
only and labelled. Also reported (reference): per (filter, detector)
and per detector pooled cells, raw (non-net) rates, SINGLE/EXTENDED/
low-peak tallies. INVERTED-DOMINANCE CHECK (frozen, from the
1061cosmic context): per filter and overall, clean real vs clean
inverted headline-pool counts are compared explicitly; any headline
cell with net<=0 is reported as an UPPER BOUND on that class (raw real
rate quoted), with the inverted excess stated as the contamination
caveat in claim and Limits — no post-hoc cut. Distributions (real,
inverted, net): npix 2..6 by class; elongation bins [<1.5,1.5-1.8,
1.8-2.5,>=2.5] x npix per filter; TRACK and PAIR orientation in 30-deg
bins over [0,180) pooled over filters (detector PA) and per filter in
tables. cm^2/s only if labelled nominal 10 um pitch; pixel-seconds
primary.

## Planted recovery (frozen; pilot frame only, excluded from rates)
On the pilot frame copy: shapes (offsets in px) single; pair_h;
pair_diag; line3_h; line3_diag; line4_h; line4_diag; line6_h;
line6_vert; L3; plus Moffat PSF arm (FWHM 1.7 px, peak sig 20/40).
Amplitudes: equal per-pixel sig 12/20/40 x ERR for shapes (PSF 20/40
only). 40 positions per (shape,sig) cell, quiet (finite, sigB<4 in
7x7 max<6, not HOT/WARM, centres >18 px Manhattan apart, seed
20261214). Recovery = a sat-clean headline-pool cluster with a pixel
within 1 px (Chebyshev) of the planted peak pixel; class recorded
(PAIR/TRACK/COMPACT/MISS; SINGLE plants are outside the headline pool
by construction and are reported as such). Expected: straight lines ->
TRACK, pairs -> PAIR, PSF -> NOT TRACK, L3 as measured. NOT folded
into rates.

## Pilot catalogue-star control (frozen; pilot frame only)
On the unplanted pilot det-exp: L4 rows with psf_flux>2e4 nJy; rounded
(x_psf,y_psf); a row matches a headline-pool cluster if any cluster
pixel lies within 2 px (Chebyshev). Report bright-row count, matched
rows, and matched class mix (TRACK fraction among 3-6 px matches).
Bounds star-core -> TRACK leakage in this crowded cluster field; does
not remove census clusters.

## DQ recovery (frozen)
On clean real headline clusters: any-pixel JUMP (DQ&4) fraction,
peak-pixel JUMP, peak-pixel DNU (&1), PERSISTENCE (32), OUTLIER (128);
same for inverted. Saturation (2) is the veto above. Latent-image
test: not applicable (no sky source claimed).

## Deliverables (measurement entry with contamination caveats)
- work/muse_1061tracks/: RULES.md, inventory.txt, sample.csv,
  load_log.txt, planted.csv, planted_summary.txt, rates_headline.csv,
  rates_perdetector.csv, rates_perfilterdetector.csv,
  size_distribution.csv, elong_distribution.csv,
  orientation_distribution.csv, dq_summary.csv, tallies.csv,
  summary_numbers.txt, summary.json, figs/ (3 PNG <=150 KB, VIEWED),
  HANDOFF.md. npz chunks rebuilt by run_all.sh, not staged.
- Skydex draft skydex/muse_1061tracks/roman-1061-cosmic-ray-multi-pixel-track-census/,
  claim_type measurement, viewer figure, images.figure set,
  reproduce.files naming EVERY staged file, batch_count 180
  (detector-exposures), short_description <=120 chars. House credit
  EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
  Staging enforces <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image
  with the if-form leftover-path grep (proven by planted bad file in a
  scratch dry run); offline validator exit 0. No git/PR.
- code/muse_1061tracks/run_all.sh lists every step (gated).

## Limits / not checked (stated in entry)
Not incident cosmic-ray flux or hit charge (pipeline jump step removes
most charge before L2). If the inverted control dominates here as it
did for the single-pixel detector, net rates are upper bounds only and
the cause of the sharp negative-excess population is not identified
here — stated, not cut away. Crowded Abell 3128 field: star/galaxy
cores are the expected COMPACT population and a possible TRACK
contaminant; bounded as above, not removed per-cluster. Single visit
(0.282 d), 10 of 108 imaging exposures: no full-release or
visit-to-visit claim. Clusters >6 px and low-peak (<12) multi-pixel
clusters are tallied, not headline classes. Latent-image and
known-object position checks n/a (detector census, no sky coordinates).
No pooled headline with muse_1061cosmic or muse_deepcosmictracks.

## Amendments
(none at freeze)
