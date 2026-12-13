# muse_lmcbrightvar frozen rules — frozen 2026-12-13 (kurn), BEFORE any
# bright-variable-matched magE1/magE2/D21 was computed or inspected by this agent.
# Step-zero (00_stepzero.py) saw only: match counts, saturation/n tier counts,
# catalogue period distributions, T0-free predicted scale s=|sin(pi*dt/P)|,
# 1018 exposure times, and FIELD-star (all-rows, not matched-sample) D21 noise
# quantiles for unsaturated and saturated tiers. Read-only prior aggregates
# from lmcmira (02b_sat_diag2.log, ogle_recovery.csv) were read as context;
# they are prior work, not this agent's unblinding.

## Novelty / dedup (checked first, 2026-12-13)
- muse_cephvar18 (PR1064): KNOWN CEPHEIDS only in 1018 — OGLE ephemeris
  signed predictions, HEADLINE unsaturated n=2, SAT diagnostic n=46 slope
  0.354. This task is NON-Cepheid only; no Cepheid is in any sample here
  (EROS2 CEPH_* and OGLE4 cep subtypes explicitly excluded by group cuts).
- muse_lmcmira (PR933 queue): unsaturated bright-red long-trend search;
  frozen parent (both-unsat, mean<=18.5, red) = 55 stars, V1 0/55. Its
  Amendment A2 saturated diagnostic (02b_sat_diag2.log aggregates: matched
  OGLE LPV saturated |D21| tail fractions, psf/ap sign agreement 43-54%)
  used ALL matched rows (mostly partial, n1/n2 unfrozen) and made no
  period-scale test, no saturated-field common-valid control at matched
  magnitudes, and no outlier gate. THIS task is the systematic
  common-valid saturated-tier measurement for known OGLE/EROS/Gaia/VSX
  Mira/SRV/OSARG variables, vs T0-free period predictions where a period
  is on disk. Boundaries stated so the overlap is explicit, not hidden.
- muse_lmcebsat (sibling, wave 15): no folders existed on disk at freeze
  time (checked 2026-12-13). ECL/ELL eclipsing/ellipsoidal variables are
  OUT of scope here regardless, to avoid overlap with that brief; DSCT/HB
  likewise out (faint/short-period or heartbeat-shape, not the brief's
  Mira/SRV/LPV saturated tier).
- No prior lmcbrightvar work in code/skydex/work muse_* (grep at freeze).

## Step-zero aggregates seen before freezing (00_stepzero.py rc=0, run 2)
Correction disclosed: step-zero run 1 defined EROS2_LPV as ALL EROS2 rows
(EB/RRL/CEPH contaminating); caught from the printed vtype counts before
any matched D21 existed, corrected to vtype startswith "LPV", rerun.
No other run-1 number is used.
- 1018 exposures: 865 F146; epoch A n=217 span 0.287 d median MJD 61361.82019;
  epoch B n=648 span 0.884 d median 61374.41738; DT=12.59720 d.
- epochs_all: 1,861,129 rows; common-valid (n1>=150,n2>=450) 745,251;
  both-unsat 692,990; SAT tier 52,261.
- FIELD both-unsat common-valid D21 MAD-sigma 0.011 (18-20) to 0.027 (22-24),
  med offset +0.014..+0.019. FIELD SAT common-valid at mean1018 14-18:
  MAD-sigma 0.011-0.023, med +0.014..+0.018, frac|D21|>=0.25 = 0.000-0.0012,
  frac>=0.5 = 0.000-0.0009 (bins 14-15 n=709, 15-16 n=2173, 16-17 n=5040,
  17-18 n=10723). NOTE the contrast with lmcmira diag2 all-rows saturated
  tails (frac>=0.25 up to 0.089 at 13-15): those include partial-valid rows;
  the common-valid restriction is what makes the saturated noise floor small.
- Matched (1as offset-corr, dedup) / common-valid / HEADLINE / SAT:
  OGLE3_Mira 53/4/0/4; OGLE3_SRV 321/16/0/16; OGLE3_OSARG_AGB 1347/377/0/377;
  OGLE3_OSARG_RGB 1437/479/0/479; OGLE3_LPVall 3162/876/0/876 (sat1=sat2=1.000
  for essentially all); EROS2_LPV 942/123/8/115 (period all finite, SAT P med
  114 d, sfac med 0.34); EROS2_Mira SAT n=1; EROS2_SRV SAT n=12;
  Gaia_LPV 1052/157/3/154 (period finite 0/157 common-valid — ext_all Gaia
  pf is ~empty for LPV); VSX_M_SR 317/19/1/18 (SAT P med 235 d, sfac med 0.17);
  OGLE4_RRlyr control 780/393/382/11.
- Period availability (ext_all, read-only): OGLE3 lpv period NaN for all;
  Gaia LPV ~NaN; EROS2 LPV period finite for all rows; VSX M/SR finite.
  VSX Epoch column semantics are NOT documented in any on-disk file, so no
  signed VSX prediction will be used (stated limit, frozen here).

## Frozen measurement (01_measure.py; no cut changes after this freeze)
### Samples (ext_all read-only; per-catalogue, overlaps NOT merged — same star
### may appear in several catalogue groups; counts say so)
- OGLE3_Mira, OGLE3_SRV, OGLE3_OSARG_AGB, OGLE3_OSARG_RGB, OGLE3_LPVall:
  cat==OGLE3 & vtype contains lpv / Mira / SRV / OSARG AGB / OSARG RGB.
- EROS2_LPV (vtype startswith LPV), EROS2_Mira, EROS2_SRV subgroups.
- Gaia_LPV: cat==GaiaDR3var & vtype==LPV.
- VSX_M_SR: cat==VSX & vtype startswith M or SR (M, SR, SR|M, SRA in ext_all).
- RR control: cat==OGLE4 & vtype contains rrlyr (ext_all periods).
- Match 1 arcsec offset-corrected per group (offset from bright
  mean1018<19 raw matches, >=10 else 0; identical method to cephvar18),
  dedup same Roman row keep nearest, count stated.
- Tiers: HEADLINE = common-valid & sat1<=0.2 & sat2<=0.2 & finite mags.
  SAT (PRIMARY subject) = common-valid & finite & sat fail in either epoch.
  PARTIAL = matched, not common-valid: counts only.
- Observed D21 = magE2-magE1 (PSF); D21ap ap02 analogue. Correction: subtract
  FIELD both-unsat common-valid median D21 per mean1018 bin
  [13,16,17,18,18.5,20,22,24] (fallback global median if bin n<50), same
  bins/method as cephvar18; ap02 with its own field medians. dD21, dD21ap.
### Predictions (frozen; T0-free only — no signed prediction exists on disk
### for these groups: OGLE3/Gaia no period, EROS2 period-only, VSX epoch
### semantics unverified above)
- sfac = |sin(pi*DT/P)|, DT=12.59720 d, P from ext_all period.
  For a sinusoid of semi-amplitude a, |D21(true)| = 2a*|sin(pi*DT/P)|*
  |cos(phase term)| <= 2a*sfac, so sfac is the frozen scale proxy.
  No per-star amplitude A exists in ext_all for these groups; none invented.
### Statistics (frozen; per group x tier with n>=10 compute, else list stars)
- med|dD21|, RMS(dD21), frac|dD21|>=0.25, frac>=0.50; same for dD21ap.
- psf/ap sign agreement: all finite; and among |dD21|>=0.25.
- If period finite n>=10: Spearman(|dD21|,sfac) (+p), Pearson descriptive;
  binned med|dD21|/RMS by sfac bins [0,0.1,0.25,0.5,0.75,1.01] and by period
  bins [10,50),[50,150),[150,400),[400,inf). EROS2_LPV SAT is the primary
  predicted test; VSX_M_SR SAT (n=18 step-zero) secondary.
- Colour c106_158/c129_158 descriptive quantiles per SAT group only.
### Controls (frozen)
- C1 permutation: shuffle sfac among EROS2_LPV SAT stars (1000, seed 999);
  report Spearman percentile of the real value.
- C2 saturated-field control: epochs_all rows common-valid, SAT tier,
  mean1018 bins [14,15,16,17,18] (step-zero bins), EXCLUDING any row matched
  (1as corr, any primary group above) — positional exclusion only, no D21
  selection. Same stats per bin; this is the noise floor a SAT delta must
  beat. (Unsaturated field floor also recomputed, cephvar bins.)
- C3 RR Lyrae control: same stats, HEADLINE tier (expect sfac test smeared:
  P<<epoch spans) and SAT subset counts.
- C4 psf vs ap02 agreement (above) — saturated catalogue fluxes are only
  trusted where PSF and ap02 agree in sign at the outlier gate.
### Outlier gate (frozen) — tabled as UNKNOWN only
PASS-GATE iff in SAT tier AND |dD21|>=0.50 AND sign(dD21ap)==sign(dD21) AND
|dD21ap|>=0.5*|dD21|. Passers are tabled per star labelled UNKNOWN
(known catalogue variable whose saturated-tier delta is far in the tail of
the common-valid saturated-field distribution; no new nature, period, or
anomaly claimed). Report gate-passer rate per group AND for C2 saturated
field at the same gate (|D21field|>=0.50 & ap sign & >=0.5*|.|, per bin):
real-vs-control counts are the interpretation; if a group's rate does not
exceed its field bins' rate, say so plainly.
### Injection (frozen, epoch-mean level)
Sinusoid semi-amplitudes a in {0.25,0.50,1.00} mag x P in {50,100,200,400} d,
uniform phase, 2000 trials/cell seed 4242; true delta at epoch median MJDs
(within-epoch smearing negligible at P>=50 d vs 0.287/0.884 d spans — stated);
add to bootstrap resamples of C2 saturated-field dD21 (mean1018 14-18 pool,
field-offset removed); report per cell: frac|Dobs|>=0.25, frac>=0.50 (gate
amplitude part), and median Spearman(|Dobs|,sfac) over 200 drawn samples of
n=115 (the EROS2_LPV SAT step-zero n; if warped n differs, use actual SAT n
from measurement and state it — the draw size is set in code from the
measured table, recorded in output). This tests the statistic, not pixels.
## Interpretation limits stated a priori
SAT-tier sat1/sat2 are ~1.000 for OGLE3 LPV (step-zero): catalogue PSF fluxes
of saturated cores are compressed/biased; a SAT delta is a lower-limit-scale
diagnostic, never a measured amplitude. No signed prediction anywhere in
this task. EROS2 periods are B-band era values; aliasing possible. Blending/
crowding not pixel-vetted (nn recorded descriptively). No latent test: epoch
medians over 216/648 exposures, no single-date faint-source claim. No new
variables claimed; every star is a published catalogue object by construction.
## Deliverable and staging (frozen)
Measurement/limits entry. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
claim:/reproduce:/images complete. Staging <=95 files, <4 MB, <=500 KB/file,
<=150 KB/image, short_description <=120 chars; staging script fails on either
limit and on leftover local paths, with planted-bad-file proof in a scratch
dry run; offline validator exit 0 recorded. No git/PRs. Figures viewed.
Gates for this brief: 1 worker, nice -n 19 ionice -c3, threads=1 env set
before numpy in every script; start a worker only while 1-min load <40,
never at >=48 (checked before each segment; short steps exempt per common
brief but gate still applied and logged).
## Amendments
None at freeze. Step-zero run-1 EROS group correction is disclosed above
(pre-freeze, aggregate-only, no matched D21 seen). Later changes appended.

## Amendment A1, 2026-12-13 (pre-measurement clarifications; no cut changed)
Appended after freezing, BEFORE 01_measure.py was run:
- Injection sample-level Spearman: within a fixed (P,a) cell sfac is constant,
  so the frozen "200 drawn samples" draw each star's P from the empirical
  EROS2_LPV SAT period distribution (phase uniform, a at the cell value).
  Per-trial gate recovery stays on the frozen (P,a) grid. Draw size = actual
  measured EROS2_LPV SAT n.
- C2 saturated-field exclusion set = union of matched Roman rows over ALL
  matched groups incl. the RR control (conservative: removes true variables
  from the field pool). Positional only, no D21 selection, as frozen.
