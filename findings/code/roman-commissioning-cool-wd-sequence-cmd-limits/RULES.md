# muse_wdcool RULES — frozen 2026-12-13 01:50 UTC (BEFORE any cool-box survivor count)

Search: cool/red white-dwarf SEQUENCE candidates selected by position in Roman
colour-magnitude diagrams (CMD locus), in programs 1062 (EDFS) and 1084 (PFAC) —
the same two fields, parents and tiers as muse_wdseq (PR856) for comparability.
This is a follow-up closing the wdseq stated blind spot only.

## Novelty check (done before freeze, 2026-12-13)
- muse_wdseq (PR856, work/muse_wdseq/RULES.md frozen 2026-12-12 20:16 UTC):
  blue-WD box only (1062 F062-F158 in [-2.0,+0.30]; 1084 F106-F158 in
  [-1.5,+0.10]). Its HANDOFF/entry state: cool/red WDs (Teff <~5000 K) are
  largely outside the box; pm comparison 0/3 cool-WD / halo-subdwarf rows in
  box. No cool-box count was run there.
- pm lists (read-only comparison, not a Roman CMD-box search): EDFS 1062 pm
  final list classifies 3 rows "halo subdwarf or cool white dwarf" by
  multi-epoch proper motion + external (DECam/VHS/Euclid) photometry, with
  F062-F158 1.16..1.66 (wdseq summary) — a motion-selected list, not a
  Roman-colour sequence search, and it does not cover 1084 with a Roman box.
- muse_carbonstars: very-red point sources f087-f158>=1.30, f106-f158>=0.70,
  mag<=24 (carbon-star / late-M/L colours) — different, much redder box.
- muse_redcompact / redextended / ucd / T-dwarf searches: red/compact or
  ultracool selections with different colour cuts (rising to F184, or
  motion-based); none is a cool-WD CMD locus box in 1062/1084.
- Skydex grep 2026-12-13 for cool-white-dwarf sequence entries in 1062/1084:
  only the wdseq limits entry, pm batches (incl. the 3 EDFS cool rows and a
  COSMOS fast cool WD in 1049), and the WD infrared-excess search (known-WD
  sample, programs incl. 1009, not a 1062/1084 sequence search) match.
  Conclusion: no cool/red WD CMD-sequence search in 1062/1084 exists yet.
  wdcool is that search. If a duplicate is found later, stop and report.

Boundary: selection here is by Roman CMD locus ONLY (plus Gaia subset check
for confirmation, sec.6). Not variability (muse_wdvar), not pm lists
(selection never from pm; pm rows used only as a labelled comparison).

## Honest distance statement (frozen wording for all outputs)
Roman-only colours give a locus position, NOT a distance. A cool WD
(Teff ~3500-5500 K, ~0.6 Msun) has M_F158 roughly 13.5-16.5 (cooling-model /
theory inference, NOT measured here); apparent m_F158 then implies a
photometric-parallax distance range only under that assumed absolute
magnitude, which is degenerate with mass/atmosphere and with every red
main-sequence star in the same colours. No distance, absolute magnitude, or
Teff is claimed for any Roman-only passer. The confirmation path is the
Gaia subset with parallax (sec.6): only passers with Gaia parallax support
(sec.6) may be called candidates, and then with the Gaia-measured M_G
stated. Roman-only passers in a tier that passes the excess rule (sec.7)
would be labelled "photometric candidates, no distance claim" — nothing
stronger.

## Calibration seen before freeze (aggregates only; no box survivor list)
Blackbody monochromatic AB colours vs F158 (01_calib.py, pivots approx,
no filter integration — stated approximation):
 T=5000K: F062 +0.20, F087 -0.18, F106 -0.21, F129 -0.15
 T=4500K: F062 +0.50, F087 -0.02, F106 -0.12
 T=4000K: F062 +0.89, F087 +0.18, F106 -0.01
 T=3500K: F062 +1.41, F087 +0.44, F106 +0.14
 T=3000K: F062 +2.11, F087 +0.80, F106 +0.36
Bright stellar locus (point-like, S/N>=10 all filters, no colour cut):
 1062 m158 18-22: F062-F158 median 1.77-1.78 (q25 ~1.0, q05 ~0.0);
 F106-F158 median 0.17-0.22. 1084 m158 18-22: F087-F158 median 0.61-0.63;
 F106-F158 median 0.17-0.26. (Full table: results/calib.out.)
Gaia HRD controls (plx>3 mas, parallax S/N>5, G<21, PM-propagated
2016.0->2026.8, matched <2 arcsec to parent; results/calib.out):
 - Loose red sample BP-RP>=0.8, M_G>9.5: matched 1062 n=74, 1084 n=251, but
   median BP-RP ~2.7 and M_G ~11.2 — i.e. mostly the late-M main sequence,
   NOT white dwarfs. This loose sample is reported as a contamination
   gauge only and is NOT the WD positive control.
 - Strict HRD cool-WD control (frozen definition, sec.5): BP-RP in
   [0.8,2.2], M_G>13.0. Matched: 1062 n=2 (Roman F062-F158 -0.35,+0.21;
   F106-F158 -0.67,-0.19 — blue-edge, largely inside the wdseq domain),
   1084 n=10 (F087-F158 finite n=4: 0.59..0.72; F106-F158 n=7:
   -0.22..+0.49, median +0.17). Small-n stated everywhere.
 - Intermediate gauge M_G>11, BP-RP in [0.8,2.2]: 1062 n=4, 1084 n=12.

## 3. Parent, clean sample, tiers (mirrors wdseq sec.1/3 for comparability)
Parent (read-only): work/highz/master/<prog>_*.parquet via own rebuilt
calib_<prog>.parquet (01_calib.py; 1062 1,338,573 rows/174 cells,
1084 3,285,788 rows/482 cells — rebuilt identically, verified in calib.out).
AB = 31.4 - 2.5log10(psf_flux). Clean sample per field:
- finite psf_flux>0 in every required filter; S/N (aper02 f2/e2) >=10 in
  F158 and in the primary colour filter, >=8 in F106 (1062 secondary /
  1084 second colour where stated below);
- ext_f158<0.20 AND ext_primary<0.20;
- NO image_flags cut (flag fractions measured/reported, as wdseq).
Required filters: 1062 F062+F158+F106. 1084 F087+F158 primary; F106 used
as second colour where finite with S/N>=8 (1084 C2 not-available otherwise,
reported per source — coverage limitation as in wdseq).
Tiers (apparent m_F158, identical to wdseq): A 18.0-23.0, B 23.0-25.0,
C 25.0-26.5 (counts only unless sec.7 excess rule passes). m<18 excluded
from tiers (saturation), counted in cutflow.

## 4. Frozen cool/red CMD box
Theory anchor: Teff ~3200-5000 K blackbody track above, widened by
~0.3 mag for filter integration/atmospheres/errors, capped redward to
exclude the extreme-M/L/carbon tail (F062-F158>2.0, F087-F158>1.30,
F106-F158 above caps below).
- 1062: C1 = m_F062-m_F158 in [+0.30, +2.00];
        C2 = m_F106-m_F158 in [-0.60, +0.40].
- 1084: C1 = m_F087-m_F158 in [+0.30, +1.30] (F087 finite/S/N>=10 required);
        C2 = m_F106-m_F158 in [-0.60, +0.60] where F106 finite/S/N>=8,
        otherwise C2=not-available (stated per source).
Overlap with wdseq box: 1062 C1>=+0.30 is exactly redward of the wdseq
upper edge +0.30 (boundary-touching only); 1084 uses a different primary
colour (F087 vs F106), so overlap is checked post-hoc by coordinates and
reported, never used to tune the box.

## 5. Controls and positive control (frozen; reported with every count)
1. Colour-shifted boxes: C1 box shifted by +0.7 and -0.7 mag (same width,
   tiers, all other cuts) per field x tier; +1.4 shift also counted
   (red-side gauge). Labelled by box shift.
2. Scrambled colours: independent permutation of C1 within each tier
   (C2/magnitude stay with source), seed 20261213, 20 permutations.
3. Extended gauge: same box among ext_f158>=0.5 sources (S/N cuts only),
   per field x tier — galaxy contamination context, not subtracted.
4. Stellar-locus contamination per magnitude: box fraction of clean per
   tier, shifted-control ratios, and Gaia MS-refutation rate (sec.6)
   among matched passers per tier. The usable magnitude limit is DERIVED
   from these (sec.7), not asserted: tiers failing sec.7 contribute no
   Roman-only candidates.
5. Positive control: strict HRD cool-WD control above (plx>3, S/N>5,
   G<21, BP-RP [0.8,2.2], M_G>13.0; PM-propagated, <2 arcsec) that lies in
   the clean sample and in a tier: recovery fraction in the cool box per
   field. Also reported: the same control in the wdseq blue box (boundary
   statement), and the loose BP-RP>=0.8/M_G>9.5 red sample recovery
   labelled MS-contaminated gauge (not a WD rate).
6. L4 spot verification (independent way, as wdseq): for pixel-sample
   exposures, bucket L4 psf_flux at catalogue position vs parent within
   0.15 mag median tolerance; failures recorded, affected filter becomes
   catalogue-level only.

## 6. Gaia / SIMBAD / Skydex disposition (frozen)
Every Tier A/B passer matched (<2 arcsec, PM-propagated 2016.0->2026.8)
to read-only Gaia boxes work/muse_gaiaorphans/gaia/gaia_<prog>.csv.
- Gaia cool-WD SUPPORT: parallax>3 mas, parallax S/N>3, M_G>12.0,
  BP-RP in [0.8,2.5]. (M_G>12 with red colours is the WD-sequence side
  of the HRD; M_G 11-12 red sources are ambiguous subdwarf/late-M.)
- Gaia REFUTATION (main sequence): parallax S/N>3 and M_G<=11.0
  (with BP-RP>=0.8), or the wdseq refutation loci. Refuted passers are
  never candidates.
- No Gaia match = inconclusive (expected faintward), never support.
SIMBAD (Harvard TAP, must-return canary, as wdseq 08_simbad.py pattern):
pixel-sample + all Gaia-supported passers, 5 arcsec cone; failures =
"not checked" + reason. Disposition per passer in pixel sample:
known WD (SIMBAD WD/WD? type) vs uncatalogued candidate (Gaia support
but no SIMBAD WD type) vs refuted/inconclusive.
Skydex: code/skydex/match.py cones on Tier-A passers (2 arcsec); existing
entry within 2 arcsec blocks a new-candidate claim for that source
(reported as already-catalogued).

## 7. Pixel verification, latent test, claim rule (frozen)
Pixel sample (cap 40 total across fields; remainder stated unvetted):
(a) every unique Gaia-supported Tier A/B passer, brightest (m_F158 asc)
    first, up to 30;
(b) 5 brightest Tier-A passers per field without support/refutation
    (contamination demo, labelled, never claimed from pixels alone).
Method as wdseq 07_pixel (det tables work/pm/edfs1062, work/ucd/p1084_p00;
L2 calio ranged read; aperture growth r6/r2 vs >=5 same-exposure stars;
centroid; second peak; L4 spot verify; latent predecessors from full
exposure index, 1.2e-4 scaling, PASS if latent <20% of aperture flux).
A source is a CLAIMED cool-WD candidate only if ALL hold:
 1. in frozen cool box, clean, Tier A or B;
 2. its field x tier passes excess: real > mean(+0.7,-0.7 controls)
    by >=3 sigma Poisson (sigma=sqrt(real+mean_control)) AND
    real/mean_control>=1.5 — OR it has Gaia SUPPORT (sec.6), in which
    case it is a Gaia-supported candidate (tier excess not required,
    stated per source);
 3. C2 satisfied (or C2 not-available in 1084, stated);
 4. pixel check passed incl. latent test (unvetted = not claimed);
 5. Gaia does not refute; SIMBAD does not already type it WD (then it is
    "known WD recovery", not a new candidate); Skydex no entry <2 arcsec;
 6. nn>=1.0 arcsec in parent (no blend neighbour).
Otherwise: scoped limits/census draft (box vs controls per field x tier,
Gaia recovery, pixel subsample, explicit sensitivity: which Teff/magnitude
range the red box could/could not probe given controls).
Draft staging: skydex/muse_wdcool/ only; <=95 files, <4 MB, <=500 KB/file,
<=150 KB/image, short_description<=120 chars; staging script fails if
limits exceeded; planted-bad-file proof in scratch dry run (grep test
written so set -e cannot skip it); offline validator exit recorded.
Credit: Muse Ember 1.1 ONLY in any draft (per task brief), house format
in entry header as in wdseq entry. No git/PRs/publishing by this agent.

Resource rule: cap 1 computing worker; launch only while 1-min load <27,
nothing at >=32; nice -n 19 ionice -c3; thread vars=1 in shell AND script
tops before numpy; <20 GB/process. Folders ONLY: code/muse_wdcool/,
work/muse_wdcool/, skydex/muse_wdcool/. Never edit muse_wdseq or others.

## Amendments
- (none at freeze)

## Amendment A1 — 2026-12-13 (after 02_select counts, BEFORE any Gaia passer matching or pixel read)
Reason recorded plainly: the frozen sec.7(2) shift-only excess test is
invalid for a box centred on the stellar-locus peak. In 1084 the cool box
(F087-F158 in [0.30,1.30]) contains the locus median (~0.62): Tier A real
4,833 of 5,890 clean (82%), shifted controls 274 (+0.7) / 2,901 (-0.7),
mean-control ratio 3.04 — a naive pass caused by the peak, not a WD
sequence. The already-frozen scramble control (sec.5.2, independent C1
permutation) gives the correct null there: 1084 Tier A scramble mean
4,801.6, Tier B 2,622.1 vs real 2,756. Amendment: a tier may support
Roman-only photometric candidates only if in ADDITION to sec.7(2) it
exceeds the scramble mean by >=3 sigma Poisson (sigma=sqrt(real+scramble))
AND real/scramble_mean>=1.5. Original shift-only numbers are still
reported verbatim in all outputs (including the 1084 naive pass, labelled
as locus-peak artefact). No box edge, tier, or other cut is changed.
Gaia-supported candidates (sec.6 support + sec.7 items 3-6) are unaffected.
1062 counts for context: Tier A real 3,052 vs shifted mean 2,881 (ratio
1.06) and scramble 2,985.2; Tier B 5,863 vs 4,617.5 and scramble 4,758.9 —
1062 fails even the original test, so no field/tier yields Roman-only
candidates under the amended rule.
