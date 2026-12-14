# muse_1007pmroman - Roman-only proper motions in program 1007 pointings - FROZEN RULES

Date frozen: 2026-12-13 (kurn), BEFORE any proper-motion fit, survivor count
or candidate list for this footprint. Seen before freeze: epoch/program
inventory only (step-0 audit, below), AGENTS_COMMON.md, progress-muse.md,
PLAN_BACKGROUND.md, and the published designs/results of muse_keppmroman
(1087 tile Roman-only PMs, 25 d), pm (1087 PS1-Roman Kepler batch) and
diff1007 (1043 pixel differencing; 1007 NOT SEARCHED there). No source in the
1007 footprint has been fitted by this agent before this freeze.
Amendments may only remove objects, must be dated here with what had been seen.

## Machine / folders (frozen)
1 computing worker; start a worker only while 1-min load <40, never >=48
(rechecked per launch in run_all.sh); nice -n 19 ionice -c3; thread vars
OMP/OPENBLAS/MKL/NUMEXPR =1 set in os.environ before numpy in every script
and in the shell. Own folders ONLY: code/muse_1007pmroman/,
work/muse_1007pmroman/, skydex/muse_1007pmroman/. No git/PRs/submissions.
Read-only reuse of sibling caches (no edits to other agents files);
generic UA sky-1007pmroman/1.0, at most 1 concurrent external request.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".

## Dedup gate (done 2026-12-13 before freeze)
- pm (work/pm, PR875 Kepler batch): PS1(2012)->Roman(2026) long-baseline PMs
  in program 1087 F146; no 1007 exposures, no Roman-only slope. Overlap is
  recorded by position dedupe (sec. Gaia/known), never re-claimed.
- diff1007 (code/diff1007): pixel-difference transients in program 1043 only;
  its HANDOFF states 1007 NOT SEARCHED (single night, no >=1 d epoch pair).
  Constant-source PMs are a different observable. Not a duplicate.
- muse_keppmroman: Roman-only PMs in the whole 1087 tile, Oct vs Nov-03 2026
  F146 (25 d), headline null vs shuffles. This task is the 1007-pointing
  footprint subset with additional Roman epochs (1043 long stare Sep-Dec and
  the 1007 night itself as the late epoch) - a scoped remainder, deduped
  against its passer table by position.
- muse_1007varnative: 1007 within-night periodic variables; no multi-month
  PM slope. muse_1043pmroman (wave 18, 1043 pointings): footprint is that
  single stare pointing; ours is defined by 1007 detections (sec. sample).
Verdict: proceed, footprint = sources detected in program 1007 (below).

## Step-0 epoch audit (seen before freeze; no PM fit)
- 1007 alone: 544 exposures, 17-pointing mosaic, 8 filters x68, ONE night
  MJD 61358.51-61359.08 (span 0.568 d). Within-1007 displacement at
  250 mas/yr is 0.4 mas - no usable PM baseline inside 1007 alone.
- Other Roman programs cover the same footprint at other dates (F146):
  1087 Kepler tile (2026-10-09/10 and 2026-11-03 exposures overlap the
  mosaic) and 1043 single-pointing long stare at (294.32,+46.39)
  (88 F146 exposures, 17 dates 2026-09-20..2026-12-06, roll varying).
- Scoped-stop test: a Roman-only baseline EXISTS via those overlapping
  Roman programs (all epochs Roman; Gaia used only for verdicts/controls).
  Proceed with the frozen epoch groups below; the within-1007-only baseline
  is reported as unusable (above) and never fitted.

## Data (frozen, F146 only for astrometric homogeneity)
- 1007 F146 L4 det catalogues: 68 exposures x18 det = 1224 cats from the
  public bucket (keys.tsv list), fetched sequentially by 01_fetch.py,
  points extracted, cats deleted after use. MJD from each cat parquet
  schema metadata (start/end midpoint), as in muse_1007varnative 01.
- 1043 F146 L4 det catalogues: exposure MJDs from each exposure _wcs.asdf
  header (88 exposures); cats fetched/extracted (deleted after use) ONLY
  for exposures in EARLY or LATE groups below. MID-date 1043 cats are not
  fetched (stated); 1087 Nov-03 detections come from the cache below.
- 1087 F146 L4 det catalogues: read-only pm cache
  work/pm/kepler1087/roman/*_f146.parquet (988 cats), subset by sky box;
  MJD from work/pm/kepler1087/footprint_det.csv (exp->mjd).
- Sky box for extraction (generous; scope is by 1007 detection, not box):
  RA 293.70-295.05, Dec +46.00-+46.75.
- Per-detection cuts (all programs): psf_flux>0, err>0, S/N>=10,
  AB(F146)=31.4-2.5log10(psf_flux)<=21.5, 0.3<=sharpness<=1.3,
  is_extended False, finite ra_psf/dec_psf. NO image_flags cut
  (AGENTS_COMMON OTHER_BAD_PIXEL lesson). x_psf/y_psf stored for pixel stage.

## Sample, clustering, frame tie (frozen)
- Epoch groups by MJD: EARLY = MJD < 61340.0 (1043 2026-09-20..10-08 +
  1087 2026-10-09/10); LATE = MJD >= 61358.0 (1007 2026-11-14/15 +
  1043 2026-11-15..12-06); MID = between (1087 2026-11-03 only in this
  build; recorded for a consistency diagnostic, NOT in the estimator).
- Clustering: tangent-plane (x=(ra-294.4)cos(46.39)*3600, y=(dec-46.39)*3600
  arcsec) grid cells 0.5 arcsec merged when cell centroids are <0.5 arcsec
  apart (union-find, deterministic order), as in the varnative/keppmroman
  pattern. Neighbour merges are mitigated by the isolation gate below.
- Frame correction (Roman-only, no Gaia): per (exposure,detector) median
  residual of detections vs cluster median, over reference clusters with
  >=6 detections and median mag<=20.0; >=20 residuals required per expdet
  (else per-exposure median if >=50, else 0). Two iterations (recompute
  cluster medians between). Corrections applied to ra/dec -> ra_c/dec_c.
- Exposure QC (frozen, from the keppmroman A3 lesson, BEFORE any fit):
  per-exposure MAD of corrected residuals (reference clusters) in each
  axis; exposures with either-axis MAD > 40 mas are dropped from all fits
  (counts recorded). Expdet groups with <20 reference residuals are also
  excluded from fits (recorded).
- Eligible (fitted) cluster: >=1 EARLY and >=1 LATE detection (after QC),
  >=1 detection tagged program 1007 (footprint definition), >=3 distinct
  exposures, median F146 <=21.0, >=4 detections total.
- Isolation: nearest other eligible-cluster centre >=2.0 arcsec = headline
  isolation tier; others flagged BLEND-NEIGHBOUR, fitted but never headline.

## PM estimator and repeat-scatter error model (frozen)
- Primary estimator per cluster: pm = (mean_LATE_c - mean_EARLY_c)/dt with
  dt = (mean MJD_LATE - mean MJD_EARLY)/365.25 yr, positions in mas in the
  tangent plane about the cluster median. (Template: muse_keppmroman.)
- Error model: residuals of corrected detections about their own epoch-group
  mean, pooled over eligible clusters with >=2 detections in the group, in
  0.5-mag median-F146 bins; sigma_pos(bin,axis)=1.4826*MAD (mas), bins with
  <200 residuals fall back to the global value; floor 2.0 mas, cap 60 mas.
  sigma_pm_axis = sqrt(sigma_pos^2/nE + sigma_pos^2/nL)/dt. S and mu from pm
  and sigma_pm as usual. Repeat scatter WITHIN the 1007 night (same-visit
  undithered repeats) is also reported as a diagnostic only.
- MID diagnostic (recorded, not a gate): MID mean position vs EARLY+pm*tMID
  prediction, in sigma units, for passers with >=1 MID detection.

## Frozen headline gates (ALL, applied after fit; no loosening later)
- eligible + isolation >=2.0 arcsec
- n_EARLY>=2 and n_LATE>=2
- S>=6.0 and mu>=250 mas/yr
- group scatter: each group (n>=2) MAD<=60 mas per axis (recorded as gate)
Passers failing isolation/n-counts are tabled separately as non-headline.

## Controls (frozen)
1. Epoch-shuffle: 20 permutations (seed 20261213) per eligible cluster,
   shuffling EARLY/LATE labels preserving nE/nL, same sigma model and gates;
   real vs shuffle passer counts (mean/range). Frame corrections are NOT
   recomputed under shuffles (label-independent medians; stated).
2. Injections (catalogue level): static parents = eligible clusters with
   real S<2 and nE,nL>=2; 300 draws per mu_inj in {150,300,600,1200,2400}
   mas/yr, random direction (seed 20261213), drift added to corrected
   positions, refit through estimator+gates; report recovery per mu.
3. Positive control: Gaia DR4 sources mu>=300 mas/yr, PM S/N>=5, propagated
   to the median Roman epoch (<1 arcsec match to eligible clusters in box):
   fraction passing headline gates + Roman-Gaia PM agreement scatter.
   Gaia is used ONLY as control/verdict, never in the Roman PM measurement.

## Gaia DR4/DR3 verdicts (frozen, per passer)
DR4 cache: work/muse_kepgaia4new/gaia/gaia4_1087.csv (read-only).
DR3 cache: work/pm/kepler1087/gaia_all.parquet (read-only, dedup source_id).
Propagate to median Roman epoch (DR4 ref_epoch else 2017.5; DR3 2016.0).
Match 1.0 arcsec primary (nearest distance recorded; 2 arcsec noted).
Verdicts (DR4 primary; DR3 recorded alongside): CONSISTENT if PM matches
within max(3 sigma_combined, 60 mas/yr) per axis; INCONSISTENT if a <1 arcsec
DR4 PM source exists outside that bound; NOPM if <1 arcsec has no finite PM;
ABSENT if no DR4 (and record DR3) source within 2.0 arcsec; AMBIGUOUS if
>=2 DR4 sources within 1.0 arcsec.

## Known-object dispositions (frozen)
- pm list: work/pm/kepler1087/products/kepler_candidates.csv (rra/rdec are
  Roman-epoch) within 2.0 arcsec, recorded per passer.
- muse_keppmroman passers: work/muse_keppmroman/passers_gaia.csv within
  2.0 arcsec, recorded per passer.
- Skydex index: code/skydex/match.py 10 arcsec cone per headline unknown.
- SIMBAD: Harvard TAP (simbad.harvard.edu/simbad/sim-tap/sync), generic UA
  sky-1007pmroman/1.0, sequential, 10 arcsec cone; a must-return
  control first (Sirius cone must return Sirius) else NOT CHECKED with
  reason. Per headline unknown + up to first 10 passers by S. Query date,
  nearest id/type/distance recorded. No personal details in requests.

## Pixel verification (frozen, limited meaning)
Cap 15 headline unknowns by S (Gaia verdict ABSENT or NOPM, not in pm list,
not in keppmroman passers). L2 F146 stamps (range-read via a calio-style
reader copied/adapted from sibling code, credited) at the best-SNR EARLY
and LATE (1007) detections: 12 arcsec stamp, centroid offset of the source
from stamp centre, neighbour check. PASS = offset<=2.0 px (0.094 arcsec at
0.047 arcsec/px) with a point source at centre in BOTH epochs. A stamp
cannot show <=0.1 arcsec motions: PASS means source-real, NOT motion-proven.
Latent test: every fitted source rests on >=2 dates in >=2 programs (by
construction: >=2 EARLY + >=2 LATE incl. >=1 1007), so a single-visit latent
cannot explain the positions; stated in the entry. Pixel stamps are still
inspected for broad latent footprints.

## Verdicts and headline table (frozen)
UNKNOWN-OBJECTS row iff: headline gates pass + Gaia DR4 verdict ABSENT
(DR3 absent >=2 arcsec recorded) + not in pm list (<2 arcsec) + not in
keppmroman passers (<2 arcsec) + Skydex no hit <10 arcsec + SIMBAD done
(checked; a SIMBAD hit <10 arcsec removes UNKNOWN -> KNOWN-SIMBAD) +
pixel PASS (or PIXEL_NOT_CHECKED recorded -> row stays with that flag,
never silently passed). Wording: "Roman-only gate passer, Gaia-absent,
unresolved candidate" - never "new moving object" unless shuffle controls
also show a real excess, which is assessed from the frozen control counts.
Other verdicts: CONSISTENT-KNOWN / INCONSISTENT-SYSTEMATIC / NOPM /
KNOWN-SIMBAD / KNOWN-PMLIST / BLEND-NEIGHBOUR / NOT-CHECKED-<reason> /
BELOW-HEADLINE-NCOUNT, each with counts.

## Deliverables (frozen)
- Scripts code/muse_1007pmroman/00..09 + run_all.sh (gated launches);
  outputs work/muse_1007pmroman/; draft skydex/muse_1007pmroman/<id>/ with
  claim:/reproduce: naming ALL staged files, images.figure, exact house
  credit (above), short_description <=120 chars.
- Figures (PNG <=150KB, every one viewed): (1) PM plane + S/mu diagram;
  (2) sigma_pos vs mag (repeat-scatter model); (3) epoch coverage by
  program/date with eligible counts. Or explicit empty-table statement.
- Staging: <=95 files, <4MB total, <=500KB/file, <=150KB/image; stage
  script fails on any limit; leftover-path test as pre-sed
  if grep ...; then exit 1; fi PROVEN by a planted bad file in a scratch
  dry run (rc!=0) vs clean rc=0; offline validator exit 0 logged.
  HANDOFF.md kept current. No git/PRs by agent.

## Not checked / limitations (to state)
1007-only baseline unusable (0.568 d); MID 1043 dates not fetched;
motions splitting 0.5-arcsec clusters over the full baseline are blind;
1+1-detection sources are fitted but never headline; frame corrections not
recomputed under shuffles; SIMBAD/NED: NED not checked; pixel stamps cannot
confirm sub-0.1-arcsec motion; Gaia DR4 cache coverage is the sibling cone
cache (reported); saturated bright end (F146<~15) scatter is larger and is
in the sigma model bins, not excluded.

## Amendments
(none at freeze, 2026-12-13)

## Amendment A1 (2026-12-13, mechanics only, before pixel stage and before any pixel result)
Pixel stamps are centred on the catalogue (x_psf,y_psf) pixel position in the
L2 _cal data array (111x111 px, about 12 arcsec across at 0.11 arcsec/px),
read by range requests (calio.py, copied from muse_1007varnative with UA
changed). PASS offset <=2.0 px (0.22 arcsec) in both epochs. The 2.0 px gate
value and the both-epochs requirement are unchanged; only the stamp geometry
wording is corrected (no WCS resampling). No gate value is loosened.

## Amendment A2 (2026-12-13, before pixel stage; stricter, no gate loosened)
Pixel-cap handling: headline unknowns beyond the cap of 15 by S are verdict
NOT-PIXEL-VETTED-CAP and are NOT in the UNKNOWN-OBJECTS table. A within-cap
source whose stamp fetch fails is PIXEL_NOT_CHECKED and stays in the table
with that flag (never silently passed). NOPM verdicts are listed as
NOPM-UNRESOLVED passers, not UNKNOWN-OBJECTS (UNKNOWN requires DR4 ABSENT).

## Amendment A3 (2026-12-13, control refinement only; headline gates unchanged)
After 05_gaia ran, the frozen positive-control threshold (Gaia DR4 mu>=300
mas/yr) matched 0 sources in the footprint box because the DR4 cone cache
contains no source at mu>=300 mas/yr in that box (maximum 290 mas/yr).
A supplementary control at mu>=150 mas/yr, PM S/N>=5 (19 sources in box,
1 matched to an eligible cluster within 1 arcsec) was evaluated and recorded
in positive_control150.csv and the HANDOFF. The matched source agrees
(Roman mu 179 vs Gaia 196 mas/yr; per-axis differences 17 and 9 mas/yr).
No headline gate was changed; the 05_summary 0/0 control line is superseded
by this note and remains visible in tables.txt. Figure mechanics: fig_pm_plane
axis limits widened to include extreme passers and fig_sigma plots only bins
with n>=200 residuals; 08 was rerun (same verdicts/counts) before staging.
