# RULES — muse_bulgetracks: cosmic-ray multi-pixel track morphology census, bulge program 1054

Frozen 2026-12-14T17:12Z (kurn clock) BEFORE any L2 SCI pixel was counted
for this task (only metadata / procedural sample lists and sibling result
summaries were seen: PR923 entry text, muse_bulgecosmic RULES/headline
summary (single-pixel observable), and muse_deepcosmictracks RULES/code —
the deep-fields multi-pixel sibling; no bulge track-morphology statistic
of any kind had been computed). Amendments after this file must be dated
with reason; pilot frames are excluded from all rates.

## Novelty / dedup (checked 2026-12-14 before freezing) — distinct observable
- PR923 (muse_cosmicrate, `roman-commissioning-cosmic-ray-sharp-pixel-rate`)
  is a SINGLE-PIXEL sharp-seed census in 1049/1084: local max, sig>=12,
  neighbour-max ratio<=0.35, sum3<=1.90, sum5<=2.40. It states every kept
  cluster is 1 px and planted equal pairs/triples recover 0/40 by
  construction.
- muse_bulgecosmic (`roman-bulge-1054-cosmic-ray-sharp-pixel-rate`) repeats
  that same single-pixel detector on program 1054 (279 det-exp, the sample
  reused here BY DESIGN, same frames, different observable); its headline
  is an apparent sharp-event rate, upper bound on any cosmic-like rate,
  because the crowded bulge field dominates it. It contains no 2-6 px
  morphology, elongation, orientation or TRACK class.
- muse_deepcosmictracks (wave 37, deep fields 1049/1062/1084) is the
  multi-pixel track sibling for OTHER programs; this task is program 1054
  only, following its frozen detector verbatim (below). No bulge track
  product exists in any sibling folder or Skydex entry (grep 2026-12-14:
  Skydex index hits for "track" in 1054 are moving-object tracklets
  roman-1054-*; cosmic folders contain no bulge elongation/orientation
  code). If such a product is found later, stop and report.
- No PR923 or bulgecosmic number is pooled into any headline here; those
  rates are quoted for reference only.

## Resource / load gate (brief, binding)
Cap 1 computing worker. Wait while 1-min load >= 40; never start a worker
at load >= 48 (gated launcher waits until load < 40). nice -n 19 ionice -c3.
OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in os.environ before numpy import
and in shell env. ALL compute on kurn only; no Mac compute (Mac only
transports text files and views figures). Own folders only:
code/muse_bulgetracks/, work/muse_bulgetracks/, skydex/muse_bulgetracks/.
No git/PRs. Other agents' files read-only. L2 arrays fetched by ASDF range
reads where possible (full-file fallback parsed then deleted); no
calibrated file retained. Retained per detector-exposure: cluster/seed/DQ
tables only (npz).

## Frozen multi-pixel detector (verbatim from muse_deepcosmictracks)
Arrays: roman/data (SCI), roman/err, roman/dq, 4088x4088. Valid pixel:
finite SCI and ERR, ERR>0, 2 px border excluded. No DQ-bit exclusion at
candidate stage (DQ read afterwards; saturation handled below).
Maps: bg128 = median of 128x128 block (as PR923); excB = SCI - bg128;
sigB = excB/ERR. Candidate pixels (per sign): real sigB>=8; inverted
control -sigB>=8 from the SAME maps (sign-flipped).
Clusters: 8-connected candidate pixels. Tallies recorded for npix=1
(SINGLE) and npix>6 (EXTENDED, excluded from headline classes) and for
2-6 px clusters with peak sigB<12 (low-peak tally, not headline).
HEADLINE POOL: npix 2-6 AND peak-pix sigB >= 12 (sign-specific).
Morphology per headline cluster (weights w_i = sign-specific excB>0):
weighted centroid and covariance of pixel (x,y); eigenvalues l1>=l2;
elongation = sqrt(l1/l2) (99.0 if l2<=1e-12); perp_rms = sqrt(l2);
position angle = 0.5*atan2(2Cxy, Cxx-Cyy) in degrees mapped to [0,180)
(for PAIR: angle of the separation vector, mod 180). Also recorded: npix,
peak sigB, second-pixel sigB, sum sigB, peak (y,x), DQ bits (sat any &2,
jump any &4, jump peak, DNU peak &1, persistence peak &32, outlier &128).
Classes (frozen):
- PAIR: npix=2.
- TRACK: npix 3-6, elongation >= 1.8 AND perp_rms <= 0.65 px.
- COMPACT: npix 3-6, not TRACK (star/galaxy-core control population).
Saturation veto (frozen): headline clusters with any pixel DQ&2 are
excluded from clean rates and tallied separately (vetoed counts).

## Exposure selection (frozen; the muse_bulgecosmic 279 det-exp sample verbatim)
Procedural rule as in muse_bulgecosmic RULES (data/index/exposures_1054.csv;
subfield sf = 5 - ((last3(stem)-1) mod 6); dates 2026-09-15/16 excluded,
trailed first exposures; A = F146 2026-09-29 one exp per sf0..5 all dets;
B = _0003 aligned mates of A; C = per filter F062/F087/F106/F129/F158/
F184/F213 the start>=2026-09-29 id closest in target to sf2
(267.747,-29.709), odd detectors 1,3,...,17; C has no aligned mate,
Amendment A1a there). Exposure ids (verified against data/index/keys.tsv
in 01_inventory.py before counting):
- A F146 (66.41188 s): r0105402002001002006_0001 sf0, _005_0001 sf1,
  _004_0001 sf2, _003_0001 sf3, _002_0001 sf4, _001_0001 sf5
  (full stems r0105402002001002_00N_0001), all 18 dets = 108 det-exp.
- B F146 mates (_0003 of each A id), all 18 dets = 108 det-exp.
- C: F062 r0105403003001001004_0003 (2026-10-07), F087
  r0105402002001005004_0001 (2026-09-30), F106 r0105404005001001005_0003
  (2026-10-12), F129 r0105404006001001005_0003 (2026-10-12), F158
  r0105404007001001005_0003 (2026-10-12), F184 r0105403008001001004_0003
  (2026-10-07), F213 r0105402002001007004_0001 (2026-09-30);
  60.08694 s except F087/F213 66.41188 s; odd dets = 63 det-exp.
Total 279 det-exp. Actual exptime read from each file.
Pilot frames (excluded from rates; muse_bulgecosmic pilots):
P1 r0105402002001003003_0001 wfi09 F146; P2 r0105402002001002003_0002
wfi09 F146. Planted/star tests use P1+P2 only.

## Static-seed / searched-area exclusion (frozen)
Per detector, over ALL that detector's det-exp in the sample (even dets
12 = A+B; odd dets 19 = A+B+C), sign-specific where stated:
(a) HOT/WARM: DQ bits 2048|4096 in ANY det-exp (shared both signs);
(b) static-DNU: DQ&1 in >=3 det-exp (shared both signs);
(c) pooled candidate persistence, sign-specific, sigB>=8: candidate pixel
    in >=3 det-exp of that detector;
(d) aligned-pair persistence (A/B cells only, sign-specific): candidate
    pixel in BOTH the _0001 and _0003 members of that subfield pair for
    that detector (sky-fixed cores at aligned pointings land on the same
    detector pixel in both).
A cluster is clean iff NO cluster pixel is in its sign-specific union
(a|b|c, plus (d) for A/B cells) AND it has no saturated pixel. Searched
area per det-exp/sign = valid_count - |union for that cell/sign|; rates
use each sign's own pixel-seconds.
Limit stated plainly: in this crowded field most candidate pixels are
star light / fluctuation pixels, not detector defects. Exclusions (a)-(d)
remove detector-fixed and aligned-repeat pixels only; sky-fixed cores
seen at different detector pixels in non-aligned (C) exposures, and
per-exposure fluctuations on the dense faint-source background, are NOT
removed. They are bounded by the COMPACT class, the inverted control
(which cannot remove positive-only star light), the saturation veto, the
planted PSF arm and the pilot catalogue-star control.

## Rates, pooling, distributions, upper-bound rule (frozen)
Rate per 10^6 pixel-seconds per sign = N / (searched_pix * exptime) summed
over the group. Net = real_rate - inverted_rate; Poisson error from both
counts and per-sign areas. Headline groups, never pooled across filters
or exposure times: per filter (F146 from A+B all dets; each C filter
odd dets) x class (PAIR/TRACK/COMPACT). Reference groups: F146 per
subfield (sf0..5, A+B), F146 per detector, per exposure id, raw
(non-net) rates, SINGLE/EXTENDED/low-peak tallies.
UPPER-BOUND RULE (frozen now, after the bulgecosmic pilot lesson, before
any track count): because residual positive star-core contamination is
>=0 and the inverted control cannot subtract it, EVERY TRACK and PAIR
headline rate is quoted as an apparent net rate AND as an upper bound on
the cosmic-ray track/pair rate. Cells with net<=0 are upper bounds a
fortiori. No post-hoc cut may promote an apparent rate to a detection;
COMPACT is the contamination control and its rate is reported beside
TRACK in every headline table.
Distributions (real, inverted, net): npix 1..6 and >6 tallies (clean pool
for 2-6; raw tallies for 1/>6); for npix3-6 elongation bins
[<1.5,1.5-1.8,1.8-2.5,>=2.5] x npix, for F146 A+B and per C filter;
TRACK and PAIR orientation in 30-deg bins over [0,180), F146 A+B pooled
(labelled apparent) and per C filter. cm^2/s only if labelled nominal
10 um pitch; pixel-seconds primary.

## Planted recovery (frozen; pilot frames P1/P2 only, excluded from rates)
Shapes (offsets px) single; pair_h; pair_diag; line3_h; line3_diag;
line4_h; line4_diag; line6_h; line6_vert; L3; plus Moffat PSF arm
(FWHM 1.7 px, beta 2.5, peak sig 20/40). Amplitudes: equal per-pixel sig
12/20/40 x ERR for shapes. 40 positions per (shape,sig) cell sought,
quiet (finite, centre sigB<4, 7x7 finite, max|sigB| in 7x7 <6, not
HOT/WARM, centres >18 px apart, seed 20261214); if fewer quiet positions
exist in the bulge the found number is the denominator (no relaxation).
Two arms, both frozen now (bulgecosmic Amendments A1(4)/A2 lesson):
Arm1 SCI-add (deep-fields recipe): sci2 = sci + sig*ERR at shape pixels
(PSF: sig*ERR*profile on 9x9 patch).
Arm2 bg-adjusted: shape pixels set absolutely to bg128 + sig*ERR
(PSF patch set to bg128_patch + sig*ERR_patch*profile); this measures
detector logic alone, labelled as such, never folded into rates.
Recovery = a headline-pool (2-6 px, peak>=12, sat-clean, not HOT/WARM)
cluster with a pixel within 1 px (Chebyshev) of the planted peak pixel;
class recorded (PAIR/TRACK/COMPACT/missed). Expected: lines->TRACK,
pairs->PAIR, PSF->NOT TRACK, L3 reported as measured. Same quiet
positions for both arms on a fresh copy each arm.

## Pilot catalogue-star control (frozen; P1/P2 only)
L4 rows psf_flux>2e4 nJy; rounded (x_psf,y_psf); a row matches a
headline-pool cluster (real sign, before static exclusion, as in the
deep sibling) if any cluster pixel lies within 2 px (Chebyshev) of the
row centre. Report per pilot: bright rows, rows with any match, matched
cluster class mix, TRACK fraction among matched 3-6 px clusters. This
bounds star-core -> TRACK leakage in the bulge; it does not remove
census clusters and no census cluster is vetoed by catalogue proximity.

## DQ recovery (frozen)
On clean real (and inverted) headline clusters: any-pixel JUMP (DQ&4)
fraction, peak-pixel JUMP, peak DNU (&1), PERSISTENCE (&32) and OUTLIER
(&128) fractions, per class. Saturation (2) is the veto above (vetoed
counts reported). Latent-image test: not applicable (no sky source
claimed; events are detector clusters, static/pair exclusions applied
at pixel level).

## Known-object / Skydex checks
No sky coordinates are claimed (detector-pixel census); position matching
is not applicable. Novelty = Skydex index/offline-validator dedup at
staging plus the grep audit above. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## Amendment A1 — 2026-12-14T17:20Z (mechanics, inventory only, before any pixel counting)
First inventory run failed 108 missing keys: B mate ids were built as
exp[:-4]+"_0003" leaving a double underscore. Fixed to
exp.rsplit("_",1)[0]+"_0003" (the bulgecosmic recipe, ids in RULES above).
No sample, threshold or detector change; no L2 pixel had been read.

## Amendment A2 — 2026-12-14T17:21Z (planted positions only, pilot P1 evidence, before census)
First pilot run (chain then stopped by the agent before any census frame;
P1 only seen): arm1 quiet search found 34/1280 positions in 1.5M tries on
wfi09 F146, and sequential PLAN-order assignment would have given positions
only to the first shapes. Also P1 star control: 25067 bright L4 rows,
0 with a headline-pool match (bright cores are extended/saturated, not in
the 2-6 px pool) — reported as measured, no change.
Frozen now, before the census starts:
(1) Arm1 (SCI-add) keeps the quiet definition; found positions are assigned
    round-robin across (shape,sig) cells; found count per cell is the
    denominator (expected ~1 per cell; reported plainly, not padded).
(2) Arm2 (bg-adjusted, pixels set absolutely to bg128+sig*ERR) uses its own
    positions: finite SCI/ERR, not HOT/WARM, centres >18 px apart, seed
    20261214, no sigB quiet cut; 40/cell sought in full. This measures
    detector logic alone (as bulgecosmic Amendment A2) and is labelled so.
No detector threshold, sample, exclusion or rate rule changes.

## Amendment A3 — 2026-12-14 (analyzer mechanics only, after census, before any rate computed)
The chained 04_analyze died silently after CENSUS_COMPLETE (all 279 chunks
present; chain log ends at CENSUS_COMPLETE; no rate/table had been produced
or seen). Cause not directly observable (consistent with memory pressure
from loading all 279 chunk dicts at once). Fix: load chunks per-detector
and free them per detector. No detector, exclusion, grouping or rate rule
changes; analyzer rerun gated, 1 worker.
