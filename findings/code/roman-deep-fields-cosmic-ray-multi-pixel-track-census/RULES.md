# RULES — muse_deepcosmictracks: cosmic-ray multi-pixel track/cluster morphology census, deep fields 1049/1062/1084

Frozen 2026-12-14 BEFORE any L2 SCI pixel was counted for this task (only
exposure metadata / procedural sample lists from sibling folders were seen:
PR923 sample ids for 1049/1084 and the muse_edfcosmic procedural selection
for 1062). Seen before freezing: AGENTS_COMMON.md on kurn, progress-muse.md
tail, PLAN_BACKGROUND.md on kurn, the published PR923 entry
`roman-commissioning-cosmic-ray-sharp-pixel-rate` (skydex/muse_cosmicrate)
and HANDOFFs of the sibling single-pixel cosmic censuses (muse_cosmicrate
PR923, muse_edfcosmic, muse_1043cosmic, muse_1061cosmic, muse_bulgecosmic,
muse_eclipticcosmic, muse_kepcosmic, muse_lmccosmic, muse_m13cosmic,
muse_1007cosmic, muse_1026cosmic). Amendments after this file must be dated
with reason; pilot frames are excluded from all rates.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable
- PR923 (muse_cosmicrate) is a SINGLE-PIXEL sharp-seed census: local max,
  sigN/sigB>=12, neigh_max_ratio<=0.35, sum3<=1.90, sum5<=2.40. It states
  itself: clusters 1-6 px "in practice every kept cluster is a single pixel",
  and planted equal-brightness pairs/triples recover 0/40 at every sig BY
  CONSTRUCTION. All sibling cosmic censuses (1007/1026/1043/1061/1087/1055/
  1018+1006/1054/1020+1083/1062-edfcosmic) repeat that same single-pixel
  seed detector on other programs; every one reports "all kept clusters
  1 px" and pair/triple recovery 0/40 by construction.
- THIS task is the complementary observable that detector rejects: MULTI-
  PIXEL (2-6 px) connected clusters above a lower per-pixel threshold,
  classified by size, elongation, perpendicular RMS and orientation, with
  per-program/filter rates by cluster size/elongation and planted
  multi-pixel (straight track / pair / L / PSF) recovery. No track/cluster-
  morphology product exists in any sibling folder or Skydex entry (grep
  2026-12-14: cosmic folders contain no elongation/orientation/second-moment
  code; PR923 entry contains no 2-6 px morphology distribution). If such a
  product is found later, stop and report instead of proceeding.
- Programs 1049 and 1084 det-exposures below overlap PR923's sample BY
  DESIGN (same frames, different observable); no PR923 number is pooled
  into a headline here, and PR923 rates are quoted for reference only.
  Program 1062 det-exposures overlap muse_edfcosmic's sample; same rule.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker
at load >= 48 (gated launcher waits until load < 40). nice -n 19 ionice -c3.
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy import and
in shell env. ALL compute on kurn only; no Mac compute (Mac only transports
text files and views figures). Own folders only: code/muse_deepcosmictracks/,
work/muse_deepcosmictracks/, skydex/muse_deepcosmictracks/. No git/PRs.
Other agents' files read-only. L2 arrays fetched by ASDF range reads where
possible (full-file fallback parsed then deleted); no calibrated file
retained. Retained per detector-exposure: cluster/seed/DQ tables only (npz).

## Frozen multi-pixel detector (this task; distinct from PR923 seed)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion at
candidate stage (DQ read afterwards; saturation handled below).
Maps: bg128 = median of 128x128 block (as PR923); excB = SCI - bg128;
sigB = excB/ERR. Candidate pixels (per sign): real sigB>=8; inverted
control -sigB>=8 from the SAME maps (sign-flipped control, mirrors PR923
validated inverted arm but at the lower multi-pixel threshold).
Clusters: 8-connected candidate pixels. Tallies recorded for npix=1
(SINGLE) and npix>6 (EXTENDED, excluded from headline classes) and for
2-6 px clusters with peak sigB<12 (low-peak tally, not headline).
HEADLINE POOL: npix 2-6 AND peak-pix sigB >= 12 (sign-specific).
Morphology per headline cluster (weights w_i = sign-specific excB>0):
weighted centroid and covariance of pixel (x,y); eigenvalues l1>=l2;
elongation = sqrt(l1/l2) (99.0 if l2<=1e-12); perp_rms = sqrt(l2)
(weighted RMS perpendicular to major axis); position angle =
0.5*atan2(2Cxy, Cxx-Cyy) in degrees mapped to [0,180) (for PAIR: angle of
the separation vector, mod 180). Also recorded: npix, peak sigB, second
pixel sigB, sum sigB, peak (y,x), bbox, fill, DQ bits (sat any &2, jump
any &4, jump peak, DNU peak &1).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (the star/galaxy-core control population).
Saturation veto (frozen): headline-clean clusters with any pixel DQ&2
(SATURATION, bit 2 as used by muse_bulgecosmic) are excluded from clean
rates and tallied separately; this removes saturated-star bleed cores,
the expected elongated false-track source, by construction not by tuning.

## Exposure selection (frozen; procedural, no pixel values seen)
- 1084 (F158, 294.11 s): PR923 deep sample — 2026-10-14
  r0108408002001001001_0001 dets1-9, _0002 dets10-18; 2026-10-29
  r0108409001001001001_0001 dets10-18, _0002 dets1-9. 36 det-exp.
- 1049 (F158, 60.09 s): PR923 high-cadence sample, 2026-12-08 —
  r0104903003001002001_0001 dets1-6, _0002 dets7-12, _0003 dets13-18,
  _0004 dets1-6; r0104903003001002002_0001 dets7-12, _0002 dets13-18.
  36 det-exp.
- 1062 (EDF-S, six imaging filters F062/F087/F106/F129/F158/F184, exptime
  306.76 s except F184 407.96 s): the muse_edfcosmic frozen procedural
  selection — per (filter,date) the second of four repeat pairs by
  exposure-id prefix, both exposures, all 18 detectors: 12 groups x 2 exp
  x 18 det = 432 det-exp (ids listed verbatim in 01_inventory.py, verified
  against data/index/keys.tsv before counting).
Total 504 detector-exposures. Pilot frames (excluded from rates):
1084 r0108408002001001001_0001 wfi01 F158; 1062 r0106201001001001001_0001
wfi01 F062. No census decision depends on pilot outcomes except dated
mechanics amendments recorded here before the census starts.

## Static-seed / searched-area exclusion (frozen, sibling-adapted)
Per program and detector, over that detector's det-exposures in the sample:
(a) HOT/WARM: DQ bits 2048|4096 in ANY det-exp (shared both signs);
(b) static-DNU: DQ&1 in >=3 det-exp if the detector has >=3 det-exp in the
    program (1062: >=3/24), else in ALL its det-exp (1049/1084: >=2/2)
    (shared both signs);
(c) candidate-pixel persistence, sign-specific (real seeds for real
    clusters, inverted seeds for inverted clusters), threshold sigB>=8:
    (c1) 1062: per (filter,date,detector) seed in BOTH pair exposures;
         1049/1084: seed in BOTH of the detector's 2 det-exp;
    (c2) 1062 only: pooled per detector seed in >=3/24 det-exp.
A cluster is clean iff NO cluster pixel is in its sign-specific union
(a|b|c) AND it passes the saturation veto. Searched area per group/sign =
valid_count summed minus |union| per det-exp (sign-specific union; the
rates use each sign's own pixel-seconds, errors propagated accordingly).
Limit stated: sky-fixed star cores that move in detector coords between
non-co-pointed exposures are not caught by (c); they are bounded by the
COMPACT class, the inverted control, the saturation veto, the planted PSF
arm and the pilot catalogue-star control (next section).

## Rates, pooling rule, distributions (frozen)
Rate per 10^6 pixel-seconds per sign = N / (searched_pix * exptime) summed
over the group. Net = real - inverted; Poisson error from both counts and
areas. Headline groups: per (program,filter) for PAIR/TRACK/COMPACT, with
the frozen pooling rule applied PER (class,filter): for 1062 the two dates
are compared by net-rate z; if |z|>=3 the headline for that class/filter
is per-date, else per-filter pooled. For 1084 the two dates likewise;
1049 is a single date. Also reported (reference): per (program,filter,
date,detector) cells, per detector pooled, raw (non-net) rates, SINGLE and
EXTENDED tallies, low-peak tallies. Contamination rule: any headline cell
with net<=0 is reported as an UPPER BOUND on that class, no post-hoc cut.
Distributions (real, inverted, net): npix 1..6 and >6 tallies per program;
for npix3-6: elongation bins [<1.5,1.5-1.8,1.8-2.5,>=2.5] x npix, per
program (and per filter for 1062); TRACK orientation in 30-deg bins over
[0,180) per program; PAIR orientation likewise. cm^2/s only if labelled
nominal 10 um pitch; pixel-seconds primary.

## Planted recovery (frozen; pilot frames only, excluded from rates)
On each pilot frame copy: shapes (offsets in px) single; pair_h; pair_diag;
line3_h; line3_diag; line4_h; line4_diag; line6_h; line6_vert; L3; plus a
Moffat PSF arm (FWHM 1.7 px, peak sig 20/40). Amplitudes: equal per-pixel
sig 12/20/40 x ERR for the shapes (PSF arm 20/40 only). 40 positions per
(shape,sig) cell, quiet (finite, sigB<4, not HOT/WARM, 7x7 finite, centres
>18 px apart, seed 20261214). Recovery = a headline-pool (2-6 px,
peak>=12, sat-clean, not HOT/WARM) cluster with a pixel within 1 px of the
planted peak pixel; class recorded (PAIR/TRACK/COMPACT/EXTENDED/missed).
Expected: straight lines -> TRACK, pairs -> PAIR, PSF -> NOT TRACK.
Report per cell and per pilot frame; NOT folded into rates. The L3 class
is reported as measured (second moments of an L triomino can pass the
elongation cut; no threshold may be changed after seeing census data).

## Pilot catalogue-star control (frozen; pilot frames only)
On the unplanted pilot frames: L4 rows with psf_flux>2e4 nJy; rounded
(x_psf,y_psf); a row matches a headline-pool cluster if any cluster pixel
lies within 2 px (Chebyshev) of the row centre. Report, per pilot frame,
the class mix of matched clusters (TRACK fraction among 3-6 px matches)
and the fraction of bright rows with any headline-pool match. This bounds
star-core -> TRACK leakage in sparse deep fields; it does not remove
census clusters.

## DQ recovery (frozen, PR923 definitions)
On clean real headline clusters: any-pixel JUMP (DQ&4) fraction, peak-pixel
JUMP, peak-pixel DNU (&1), PERSISTENCE (32) and OUTLIER (128) fractions;
same for inverted. Saturation (2) is the veto above (reported as vetoed
counts). Latent-image test: not applicable (no sky source claimed; events
are detector clusters, static exclusion applied at pixel level).

## Amendment R1 (2026-12-14, post-census, reporting only — no threshold/sample/estimator change)
After the census and first analysis (which completed with 1084/1062 nets
at/below zero and a positive 1049 net), a diagnostic script (07_diag.py,
read-only over the census chunks) was added to report, per program, the
pool/saturation-veto/union-hit/clean counts per class and the candidate-
pixel overlap between a detector's exposures. Measured: 1062 pair exposures
overlap 93% in detector coordinates, 1084's two exposures of a detector
84%, 1049's two exposures of a detector 23% (mosaic steps shift the sky).
Consequence reported in the entry: detector-coordinate persistence removes
sky clusters where the sky repeats (1084/1062, nets are upper bounds); in
1049 step-shifted star clusters escape it, so the positive 1049 nets
(COMPACT net rate far above TRACK) are contamination upper bounds, not a
track detection. The first analyze pass died silently after the census
(no output; rerun of 04_analyze.py alone completed identically numbered
outputs) — mechanics only, recorded here. No cut was changed.

## Known-object / Skydex checks
No sky coordinates are claimed (detector-pixel census); position matching
is not applicable. Novelty = Skydex index/offline-validator dedup at
staging plus the grep audit above. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
