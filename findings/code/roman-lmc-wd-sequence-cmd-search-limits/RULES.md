# muse_lmcwdseq RULES — frozen 2026-12-13 15:59 UTC (BEFORE any WD-box survivor count)

Search: white-dwarf SEQUENCE candidates in the Roman LMC field (program 1018),
selected by CMD-locus position at the LMC distance modulus, with Gaia-subset
support where available. Distinct from muse_wdseq (blue-WD CMD box in
1049/1062/1084 deep fields, PR856 limits draft: no tier passed excess),
muse_m13wd (M13 cluster zone, DM~14.3), muse_wdbulge (bulge no-go, PR1086),
muse_wdcool/wdvar/wdpuls (other fields/methods). Membership, if any candidate
survives, is POSITIONAL ONLY (CMD position at assumed LMC DM); no age/metallicity
population claim is frozen here.

## Novelty gate (done first, 2026-12-13; STOP criterion honoured — PROCEED)
- Skydex index (`code/skydex/match.py --program 1018`, index commit
  718a119b 2026-12-13): 1018 findings include the LMC HB CMD census
  (M_F158 window 18.5-20.5), the LMC RGB/AGB CMD census (red box, F158 18-23),
  completeness-vs-crowding (PR898), short-brightening/variable/EB lists, and
  `roman-j052051-691151-pulsating-white-dwarf-candidate` — a FOREGROUND WD at
  267 pc (Gaia parallax 3.75 mas) seen against the LMC, selected by pulsation,
  explicitly not an LMC-distance sequence search. No LMC WD-sequence CMD entry.
- Disk agents read-only: muse_lmcvar/lmc (variability + the 1006 colours product
  reused below; no WD locus box), muse_lmchb (HB box brighter, disjoint),
  muse_lmcrgb (RGB box redder/brighter), muse_lmcbe (hot-star IR-excess proxy,
  bright tier F158<=23), muse_crowding (completeness vs crowding, PR898),
  muse_lmcclusters/muse_oldclusters (cluster density candidates; used only as
  dedupe lists), muse_gaiadr4lmcxp/lmcdr4new (Gaia DR4 LMC remainders).
Conclusion: no duplicate LMC WD-sequence search exists. If one is found,
STOP and hand off.

## Resource rule
Cap 1 computing worker (task brief; newest AGENTS_COMMON ceiling also honoured:
start only while 1-min load <27, nothing >=32 — stricter than the brief's <35),
nice -n 19 ionice -c3, thread vars=1 in shell AND script tops before numpy,
<20 GB/process. Folders ONLY: code/muse_lmcwdseq/, work/muse_lmcwdseq/,
skydex/muse_lmcwdseq/. No git/PRs/submissions. Read-only reuse of other agents'
products as cited. Credit in draft: Muse Ember 1.1 ONLY (per brief).

## 1. Step-zero inventory (aggregates only, completed before this freeze)
Script code/muse_lmcwdseq/00_inventory.py -> work/muse_lmcwdseq/results/inventory.txt
(+ theory_wd_mags.csv). No WD box was counted.
- 1018: 865 exposures, ALL F146 (217 on 2026-11-17, 648 on 2026-11-29/30),
  centre (80.347,-69.555). 1018 ALONE IS SINGLE-FILTER: it provides no colour.
  The CMD here is therefore honest about its construction: positions, 1018
  epoch means and saturation fractions from 1018 (via the lmcrgb matched_all
  product), colours/magnitudes from the cached program-1006 eight-filter
  catalogue (lmcvar colours, visit 01001001 idx 047) joined on date-B sid/det.
  A pure-1018 single-band check (mean1018 in the theoretical mag range) is also
  frozen below so the single-filter limitation is quantified, not hidden.
- Parent (read-only): work/muse_lmcrgb/matched_all.parquet, 1,861,129 rows
  (date-B sid rows common to both 1018 dates and/or valid epochs; columns incl.
  ra,dec,nn,sharp,ext,sat1,sat2,n1,n2,m_f062..f213,sn_*,c062_158 etc.).
  common=815,526; common_valid (n1>=150 and n2>=450)=745,251.
- Depth (measured): finite m_f158 S/N>=10 with finite F062/F106: counts per
  0.5 mag fall from 212,421 (22.5-23.0) to 30,189 (23.0-23.5), 429 (23.5-24.0),
  3 (24.0-24.5), 0 at >=24.5. Finite (any S/N) m_f158 >=24 is only ~90 rows of
  1.84M. mean1018 (F146) finite rows end at 24-25 (28 rows). Crowding context
  (read-only, muse_crowding/PR898): catalogue recovery 0.906-0.960 at true
  F146 20.25-23.75; nn median 0.73 arcsec in this field — crowding is severe
  and any faint passer needs nn>=1 arcsec (claim rule below).
- Locus aggregates (valid sample): med c106_158 ~ -0.24..-0.32, q05 ~ -0.41..
  -0.67 at m158 20-24; med c062 q05 ~ -0.35..-1.17. The faint locus is blue in
  these NIR colours (turnoff/subgiant dominated), so colour alone at reachable
  mags does not isolate WDs (wdseq lesson, PR856).

## 2. Theory at the LMC distance (frozen)
Stated assumption: LMC distance modulus DM = 18.49 (literature 18.48-18.49;
sensitivity: +/-0.05 mag in DM shifts every magnitude edge by +/-0.05 mag,
negligible against the >=3.7-mag depth gap in sec.4). Monochromatic blackbody
AB mags at filter pivots (00_inventory.py; Sun check M_F158=4.84 at T=5778,R=1
sanity-passes), R=0.008-0.02 Rsun (0.4-1.0 Msun WD radii, inflated young values
included), DM=18.49:
  T=6000K:  m158 31.8-33.7, c062-158 -0.25, c106-158 -0.34, c129-158 -0.21
  T=10000K: m158 30.8-32.8, c062-158 -1.07, c106-158 -0.58, c129-158 -0.31
  T=20000K: m158 29.8-31.8, c062-158 -1.60, c106-158 -0.73, c129-158 -0.38
  T=50000K: m158 28.6-30.6, c062-158 -1.87, c106-158 -0.82, c129-158 -0.42
  T=100000K,R=0.02 (extreme bound): m158 27.8, c106-158 -0.84
Cool 4000-5000K WDs: m158 32.2-34.7, c106 >= -0.21 (outside primary colours by
design, stated blindness; they are 8+ mag beyond reach anyway).
Reddening (LMC/bar A_V ~0.3-1, stated as a bound): makes m158 fainter and
colours redder (c106 shift ~+0.07..+0.2 per A_V from muse_lmcrgb model_colours),
moving a true WD out of the frozen colour box and further below the limit.
It cannot create a reachable LMC WD.

## 3. Frozen samples and boxes
Clean sample (all required; mirrors lmchb TierP cuts, widened only in filters):
common_valid (n1>=150, n2>=450); finite m_f062,m_f106,m_f129,m_f158 with
S/N>=10 in each; sharp in [0.35,1.10]; ext<0.5; sat1<=0.2 and sat2<=0.2.
No image_flags cut (none exists in matched_all; OTHER_BAD_PIXEL lesson noted).
nn recorded per source (median 0.73 arcsec field-wide).

Box T (PRIMARY, theoretical LMC WD locus; DM=18.49):
  m_f158 in [27.5, 34.0]
  C106 = m_f106-m_f158 in [-0.95,-0.20]
  C062 = m_f062-m_f158 in [-2.10,+0.30]
  C129 = m_f129-m_f158 in [-0.55,-0.05]
(all required, finite). Edges widen the sec.2 theory ranges by ~0.1-0.3 mag.
Single-band 1018 version (reported alongside): mean1018 in [27.5,34.0] among
finite mean1018 rows (no colour) — the pure-1018 statement.

Box O (DIAGNOSTIC observable window; explicitly NOT an LMC-distance WD locus):
  m_f158 in [23.0,24.0] (the faintest S/N>=10 tier; M_F158 4.51-5.51 at DM18.49,
  i.e. >=5 mag too luminous for any WD radius in sec.2 — at LMC distance these
  can only be HB/MS/foreground stars), same three colours as Box T.
Box O is counted ONLY to (a) show what the reachable catalogue contains at the
WD colours, (b) provide magnitude-shifted controls for Box T, and (c) give the
Gaia/dedupe subset a defined reachable sample. NO candidate is claimed from
Box O as an LMC WD, whatever its excess (claim rule sec.6).

## 4. Controls (frozen; reported with every real count)
1. Colour-shifted: C106 shifted by +0.3,-0.3,+0.7,-0.7 (C062/C129/mag unchanged),
   for Box T and Box O at the same clean cuts.
2. Magnitude-shifted boxes (same colours): mag windows [21,23],[23,24](=Box O),
   [24,26],[26,27.5],[27.5,34](=Box T).
3. Red mirror (same widths, mirrored about zero): C106 [0.20,0.95],
   C062 [-0.30,2.10], C129 [0.05,0.55], in Box T and Box O mag windows.
4. Independent C106 scramble within mag tier (seed 20261213, 20 permutations)
   for Box O; Box T scramble is reported if the tier is non-empty.
5. Extended gauge: Box O colours/mags among clean-except-ext>=0.5 rows.
Raw (non-clean) counts in Box T mag range are reported in the cutflow so an
empty clean count is not mistaken for an empty catalogue bin.

## 5. Gaia subset (frozen; canary-gated, capped)
Gaia completeness (stated): Gaia DR3 is essentially complete to G~20-21 in
sparse fields and markedly incomplete/blended in the LMC bar at G>~20.5.
A true LMC WD has G~28-33 (M_G~10-14 + DM18.49) — NEVER in Gaia. Therefore:
a Gaia match to a Box T passer would REFUTE LMC membership (foreground object);
absence of a match is inconclusive, never support. Gaia can only adjudicate
the reachable Box O sample (foreground test).
Procedure if Box T or Box O passers exist: ESA Gaia DR3 TAP cones (<2 arcsec,
PM-propagated using returned pmra/pmdec where parallax exists), preceded by a
must-return canary cone at the foreground pulsating WD (80.213913,-69.197687)
which must return Gaia DR3 4658274112845803520; canary failure = all Gaia
checks recorded "not checked" with reason. Cap: brightest 200 Box O passers
(plus all Box T passers if any), sequential queries, cached to disk. No other
live queries. SIMBAD: not checked (no claim rests on it; recorded plainly).

## 6. Claim rule, pixel rule, dedupe (frozen)
Claimed LMC WD-sequence candidate requires ALL: in Box T clean sample;
nn>=1.0 arcsec; pixel check passed (single peak, centroid <0.3 arcsec, point-
like growth vs same-exposure stars, latent-predecessor fraction <20% per
AGENTS_COMMON 2026-12-12); Gaia does not refute (sec.5); no Skydex entry
within 2 arcsec (match.py); no dedupe hit (below). Pixel checks are run ONLY
for sources meeting all catalogue-level parts of this rule ("needed only",
per brief); if Box T clean is empty, the pixel subset is empty by rule and
that is stated, not silently skipped. Latent test is not applicable to any
Box O/catalogue count (multi-epoch medians, no single-date claim).
Dedupe (<2 arcsec, read-only lists): work/muse_lmcclusters/candidates_merged.csv,
work/muse_oldclusters/candidates_merged.csv, work/lmc/results/candidates_final.csv
(lmc/lmcvar short-event/variable lists), work/lmcvar/sel/cand_periodic.parquet
positions if ra/dec present. Skydex: match.py --csv on Box T (all) and Box O
passers (local index, no network).
If Box T clean = 0 (expected from sec.1-2), the deliverable is a scoped
limits draft: measured depth vs theoretical locus, real-vs-control counts for
Box T/Box O/mag-shifts/mirror, the single-band 1018 statement, Gaia-subset
outcome for Box O, dedupe outcome, and an explicit sensitivity bound
(brightest possible LMC WD vs measured limiting mag, in mag and flux factor).
Draft staging: <=95 files, <4 MB, <=500 KB/file, <=150 KB/image,
short_description <=120 chars; staging fails if limits exceeded; planted-bad-
file proof in scratch; offline validator exit recorded. No publishing.

## Amendments
- (none at freeze)

## Amendment A1 — 2026-12-13 (after selection counts; BEFORE any Gaia query or result)
Gaia delivery method only: the capped subset (brightest 200 Box O passers) is
matched from ONE sequential ESA Gaia DR3 TAP box query (circle r=0.45 deg on
(80.347,-69.555), G<=21.5) preceded by the sec.5 canary, instead of 200
individual cones. Subset definition, canary, radius (2 arcsec), support/refute
meaning and cap are unchanged. Reason: quota/politeness; wdseq 1049 precedent.
If canary or box fails, Gaia = "not checked" for all.
