# muse_rcb RULES — frozen 2026-12-12, BEFORE any fade screen on real curves

Search: R Coronae Borealis (RCB)-like deep irregular fade candidates in the
PFAC deep field (program 1084), reusing the wave-3 deepvar multi-epoch light
curves read-only (2,649 searchable stars, 250 exposures, 12 nights
2026-10-01..2026-12-07, filters F087/F106/F129/F158/F184, MJD span 66.7 d).
RCB stars sit near maximum light most of the time and drop irregularly by
magnitudes when carbon dust condenses, recovering over weeks-months; the fades
are aperiodic. This search is distinct from deepvar (periodic sine/Lomb-Scargle,
PR 754, 0 passes), muse_pfaceclipse (periodic BLS eclipses, PR 849, 0 claim-ready)
and muse_microlens (single symmetric brightening bumps, PR 850, 0 claim-ready):
claim space here is ONLY an irregular deep fade — large drops below the
per-filter median on at least two distinct dates, with no periodicity required
or claimed. An object better explained as a periodic sine or a periodic eclipse
is reported as such and not claimed RCB-like.

Machine rules (task brief, wave 7): **max 1 computing worker**, start it only
while 1-minute load < 35 (re-checked before each launch), nothing launched at
load >= 40, keep 1 core on kurn free, `nice -n 19 ionice -c3`,
OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before numpy/scipy import, no process
above ~20 GB. Folders ONLY: code/muse_rcb/, work/muse_rcb/, skydex/muse_rcb/.
Reuse deepvar outputs read-only; never edit any muse_deepvar / muse_pfaceclipse /
muse_microlens folder. No git/PRs/submissions; nothing sent to VSX/SIMBAD/TNS/MPC.

## 1. Exact curve set reused (provenance, hashes recorded 2026-12-12)

Read-only inputs from work/muse_deepvar/results/ (sha256, verified 2026-12-12
before freezing; identical to the hashes in muse_pfaceclipse/muse_microlens):
- lightcurves.parquet 1eca35e29a93fa9b3483677be80c89cd42aad946d9919b74cb0a7d71de610a8d
  (328,365 points, 2,656 rids; columns rid,ra,dec,ie,exp,date,mjd,filt,epoch,
  det,x_psf,y_psf,flux,err,sn,aper02,aper02_err,image_flags,psf_flags,sep)
- sample.csv 7e5f1ebd33a44e3c4929ca8a9f739a560ecd3e41ce2eab7346433205736200f5
  (2,656 frozen-sample stars: AB 17-22 F158, point-like, isolated, coverage cuts;
  median per-filter fluxes f_f087..f_f184 for colours, sec.2)
- lc_coverage.csv b93d6734c834aed0dab70c3f5cb98f3fe502d88c8d3fcec149e83fcb449c9d71
  (2,649 searchable == True; 7 fail coverage — these 7 are unsearchable here)
- ensemble_offsets.csv 7456f6c1195192e928f47913499750099e665b92aadd9b429127c9436d6b11ce
- jitter.csv 8cbe20fcb6c8e4534214b6a20a860f4adc4ee5cae296aeb62a56a7b310d7b3c6
Verification in this search: point/rid/searchable counts are re-read and must
match 328,365 / 2,656 / 2,649; any mismatch stops the run.

Corrections applied EXACTLY as deepvar 02_search.py / pfaceclipse / microlens
(copied logic, not reinvented; inherited — not refit here):
- ensemble-offset correction: (date,filter) cells with |offset| >= 0.02 in
  ensemble_offsets.csv have flux and err divided by (1+offset) (5 cells, worst
  2026-12-06 F087 -5.7%); no cell >= 0.10, none excluded.
- per-(rid,filter) median of corrected flux (the quiescent level an RCB fade
  drops below); y = fluxc/med - 1, dy = errc/med; total error
  dyt = sqrt(dy^2 + jitter_filt^2) with jitter_filt from jitter.csv
  (f087 0.01660, f106 0.01632, f129 0.01466, f158 0.01465, f184 0.01259).
  Raw catalogue errors alone are unusable (deepvar median constant chi2/dof = 57).
- No image_flags cut in the primary analysis (OTHER_BAD_PIXEL lesson).
Inherited wild-cell warning (deepvar vet diagnostics; pfaceclipse/microlens
passers): whole per-star (date,filter) cells can be shifted by tens of percent
for a single visit, up to -89%. No candidate may rest on a single date
(sec.3) or on the listed wild cells (sec.4).

## 2. Sample, colour and magnitude tiers (frozen; diagnostics, sec.5 gates)

Sample = the 2,649 deepvar-searchable stars (full frozen sample searched; no
brightest-subset truncation, no stopping at the deepest single points).
Per-star median colours from sample.csv median fluxes, AB = 31.4 - 2.5log10(f):
C1 = AB087 - AB158, C2 = AB129 - AB158, C3 = AB158 - AB184, AB158 from f_f158.
Tiers by C1 (disjoint, exhaustive):
- W warm (RCB-plausible quiescent locus; F-G supergiant blackbody C1 roughly
  -0.6..-0.1, widened to -1.0..+0.5 for line blanketing / mild dust reddening
  of the median): -1.0 <= C1 <= 0.50
- M mid-red (adjacent, reported but NOT claim-ready as RCB-like): 0.50 < C1 <= 1.00
- R red: C1 > 1.00
- B blue: C1 < -1.00
Magnitude tiers by AB158 (all inside the deepvar AB 17-22 sample):
Bright AB158 < 19.0; Mid 19.0 <= AB158 < 20.5; Faint 20.5 <= AB158 <= 22.0.
Tier counts for the full sample and for every screen passer/diagnostic are
reported. A claim-ready RCB-like candidate must be tier W (sec.5.2); M/R/B
passers (if any) are fade diagnostics only, never claimed RCB-like. This is a
stated scope limit: a heavily dust-reddened quiescent median in tier M/R would
be missed as a claim (it is still counted and listed).

## 3. Fade definition and frozen screen (all required for a screen pass)

A deep-fade POINT: y <= -0.50 (corrected flux at most 50% of the per-filter
median, i.e. a drop of >= 0.75 mag) AND y/dyt <= -8. Both conditions, using the
jitter-inclusive error, so a faint/noisy point cannot pass on depth alone.
A screen PASSER (primary, real data) iff ALL hold, evaluated AFTER removing
the listed wild-cell points of sec.4 (the removal is part of the frozen screen,
applied identically to real/control/injection curves where applicable):
F1. >= 2 distinct UTC dates contain >= 1 deep-fade point each.
F2. >= 3 deep-fade points in total.
F3. No single date contributes > 70% of the deep-fade points.
F4. >= 2 distinct filters contain >= 1 deep-fade point each.
Single-date class (diagnostic only, never a passer, however deep): stars with
>= 1 deep-fade point (pre- or post-wild-cell-removal, both recorded) failing
any of F1-F4. In particular a deep drop confined to one date — the signature of
the deepvar wild cells — is diagnostic only. Depths are also tiered in the
output tables: deepest-point drop 0.50-0.75 (y), 0.75-0.90, > 0.90.
Recorded per star: n deep points/dates/filters (raw and after sec.4 removal),
deepest y and its date/filter, per-date deep-point counts, per-filter deepest
y, baseline (non-deep points) median y and MAD scatter, colour/magnitude
tiers, and the sec.4 cell-contradiction flags. The screen is applied
identically to real, scrambled, inverted and injection curves.

## 4. Artefact rejection: listed wild cells and generic cell rule (frozen)

Listed wild (rid,date,filter) cells from deepvar vet_diagnostics.csv
(work/muse_deepvar/results/vet_diagnostics.csv, wild_cells column) — points in
these cells are EXCLUDED from the primary screen (counted raw, then removed):
- rid 61772: 2026-10-07/f158 (-0.89, n5); 2026-10-14/f087 (+1.03, n12);
  2026-12-06/f087 (-0.88, n3)
- rid 72628: 2026-10-10/f158 (-0.27, n2); 2026-10-14/f184 (-0.74, n1);
  2026-10-29/f184 (-0.88, n1)
- rid 99675: 2026-10-14/f184 (-0.38, n4); 2026-10-29/f184 (-0.39, n4);
  2026-11-06/f184 (-0.38, n4)
- rid 134116: 2026-10-07/f158 (-0.42, n4); 2026-10-10/f158 (-0.35, n5)
Generic cell rule (candidate vetting, sec.5): a deep date is CELL-CONTRADICTED
if on that date at least one filter has a deep point (y <= -0.5) while another
filter present that date has median y > -0.15 (normal light in a simultaneous
filter) AND the deep points that date lie in a single filter whose
(date,filter) median y <= -0.5. A fade epoch corroborated only by
cell-contradicted dates cannot support a claim; the date is reported as a
suspect cell. (A real dust fade dims all filters taken that night; a one-filter
cell shift does not. The within-night filter sequence is near-simultaneous in
these visits, inherited from microlens/pfaceclipse practice.)

## 5. Claim-ready rules (all required, post-screen vetting)

1. Screen pass (sec.3, after sec.4 removal).
2. Colour tier W (sec.2).
3. No cell-contradicted date among the deep dates (sec.4 generic rule); at
   least 2 deep dates are uncontradicted.
4. Baseline stability: median y of non-deep points within +-0.10 and robust
   (MAD-based) scatter of non-deep y < 0.10 — an RCB at maximum between fades,
   not a continuously varying / badly measured star. Reported either way;
   failure = diagnostic.
5. Leave-one-date-out: removing the date with the most deep points still
   leaves >= 2 deep points on >= 1 other date (implied by F2+F3 unless the
   distribution is extreme; computed and recorded).
6. Per-star scramble test: 50 within-filter time scrambles of that star
   (seed 20261212) through the identical sec.3 screen; none may pass
   (p < 0.02 by the predecessors' convention (1+npass)/51).
7. Uncorrected-flux sensitivity: the sec.3 screen also passes on raw
   (no ensemble-offset correction) per-filter-median-normalised fluxes —
   the fade is not created by the 5 corrected cells. (Fade points in a
   corrected cell are listed; correction is <= 5.7% so it cannot create a
   50% drop, but the rerun is recorded.)
8. Pixel vetting (sec.6) passes: whole-PSF dimming in dip exposures.
9. Latent-predecessor test (sec.6) run on the claimed fade points: no fail
   point by the predecessors' numeric rule (recorded numerically; see the
   sec.6 caveat on direction).
10. Catalogue checks (sec.7): Skydex match recorded; a match to a known
    variable/transient flags the object known, never claimed new.
Objects failing any rule are reported as diagnostics with the failing rule
named. Hard dedupe (never claimed by this search under any rule, reported as
the documented artefact/suspect class if they pass): rid 61772 (deepvar wild
cells; pfaceclipse pixel FAIL; microlens Class-B artefact), rid 78397
(pfaceclipse passer, pixel FAIL 0.053 vs depth 0.219), rid 819559
(pfaceclipse passer, pixel pass but own-scramble FAIL p=0.118, alternating
suspect), rid 202038 (microlens passer, pixel FAIL -0.91 vs +0.10 expected).
The deepvar diagnostics rids (18560, 29749, 67268, 84162, 126949, 924680,
72628, 99675, 134116) are not hard-excluded as objects, but any pass resting
on their sec.4 listed cells is excluded by the removal itself.

## 6. Pixel and latent triggers (frozen)

Trigger: every sec.3 screen passer on real data that is not hard-deduped
(hard-deduped passers get catalogue-level vetting only and are never claimed;
their predecessors' pixel verdicts are cited, not rerun).
Pixel: up to 4 needed L2 exposures (2 dip exposures: deepest point on each of
2 distinct deep dates, distinct filters preferred; 2 baseline exposures:
non-deep points, y > -0.10, same filter as a dip point preferred), ranged
reads via the pfaceclipse/microlens calio pattern copied into this search,
deleted/not retained after measurement (nothing touches disk except scratch
deleted in-run). Aperture r = 4 px, border-median background. Pass iff
median baseline/dip aperture ratio gives a pixel drop fraction
1 - dip/base with the catalogue sign, within 50% of the catalogue drop at the
chosen dip points (1 - (1+y_dip) median), the source is a single point source
at the catalogue position in both dip and baseline stamps, and the
dip-vs-baseline centroid offset (per-exposure centroid vs catalogue position,
the microlens 02b lesson: absolute pixels are meaningless across dithers) is
< 0.3 arcsec — whole-PSF dimming, not a one-pixel event or a neighbour.
Latent (adapted predecessor check, code/transients2/21_latent_check.py pattern
as in deepvar sec.6): for up to 8 deepest fade points of each pixel-triggered
passer, same detector/pixel in the 1-2 preceding program-1084 exposures (full
445-exposure index data/index/exposures_1084.csv, whatever filter/target),
brightest catalogue source within 6 px; estimated latent = 1.2e-4 x back-1
flux + 0.19x that again for back-2; FAIL only if estimated latent >= 20% of
the point's deviation from its per-filter median flux. Direction caveat stated
in every output: a latent ADDS flux, so it cannot manufacture a fade; the test
is run as required for any claimed fade epoch and a fail means the epoch's
catalogue fluxes are predecessor-contaminated (e.g. a latent-brightened
baseline inflating the apparent drop) and the claim is withheld. Predecessor
catalogues downloaded per point and deleted after use; failures recorded
NOT CHECKED with the reason. Sample stars are AB >= 17 by construction, so
self-latents are negligible; neighbour latents are what this catches.

## 7. Catalogue checks (frozen)

- Skydex index via code/skydex/match.py for every passer/diagnostic reported
  per-object (rebuild index first if stale; record date and offsets).
- VSX/SIMBAD: wave-3/5/6 attempts on this field failed (deepvar: on-disk VSX
  bycatch tables do not cover PFAC and the VizieR cone control failed; SIMBAD
  Harvard TAP HTTP 400, CDS 404; pfaceclipse/microlens same). This search
  repeats the same checks: on-disk VSX tables with a PFAC-box coverage count
  first, then a TAP cone attempt per passer WITH a control position that must
  return rows. If the control fails, record "not checked" with reason and
  date; never report queried-empty. Nothing submitted anywhere.

## 8. Controls and injections (frozen)

Controls (full 2,649-star sample, identical sec.3 screen incl. sec.4 removal
of the listed cells by their (rid,date,filter) — note scrambles/inversions move
values across dates, so a listed-cell point scrambled elsewhere is NOT removed;
removal follows the curve position (rid,date,filter) of the point slot, stated
in code):
- Scrambled: y permuted within filter over the star's own times, once per star
  (seed 20261212). Report passers (expect ~0 if fades are real date-clustered
  events; wild points scattered across dates can still pass F1-F4 — that rate
  IS the false-alarm measurement).
- Inverted: y -> -y, once per star (brightenings become fades). Report passers;
  a real RCB-fade population must not appear here, and inverted passers measure
  the bright-wild-cell false-fade rate (e.g. rid 61772's +1.03 cell).
- Constant-ensemble context: the real sample itself (most stars constant);
  real pass rate reported as the ensemble rate.
Injections (headline sensitivity; cheap counting screen, no refit):
- Constant-star subset: replicate the deepvar/pfaceclipse/microlens selection
  (jitter-error chi2/dof < 2 pool over searchable stars, seeded rng 20261212,
  choice 400 then 150); verify the 150 rids against the deepvar
  injections_eclipse.csv rid set; if they differ, use the deepvar rid set and
  state it (predecessors' convention).
- Recipe: into the star's real y at its real times/filters, for points on the
  chosen fade date(s): y_inj = (1+y)*(1-depth) - 1 (depth = fractional drop);
  other points unchanged. Fade dates chosen from the star's own observed dates.
  Configs: (a) two-date fades (the claimable shape): depth {0.50, 0.75, 0.90}
  x {2 dates drawn at random} — recovery = fraction passing sec.3 screen
  (F1-F4 need >= 3 points and >= 2 filters among the injected points, so this
  measures cadence/filter coverage honestly); (b) one-date fades at depth
  {0.75, 0.90} — expected screen recovery 0 by F1 (diagnostic-class check);
  (c) two-date fades with only the deepest-exposure point per date retained
  deep is NOT a separate config (recipe (a) already dims all points that
  date). 150 stars x configs, seed 20261212 for date draws (rng advancing in
  config order, recorded).
- If 0 claim-ready: 95% upper limit per two-date depth config =
  1 - 0.05^(1/(2649 x eff)) with eff the sec.3-screen injection recovery
  (conventional ~3/(N x eff)); eff = 0 gives no finite limit, stated. Limits
  are fractions of searched stars showing a >=2-date fade of that depth with
  points in >= 2 filters and >= 3 deep points, inside the 250-exposure set.
  Claim-tier (W) limits use N_W (tier-W sample size) if a tier-W limit is
  quoted; both stated.

## 9. Outputs and draft rule (frozen)

Tables in work/muse_rcb/results/ (curve verification, per-star fade screen
real/scrambled/inverted, diagnostics incl. single-date class, injections +
recovery, vetting incl. per-date/per-filter evidence, pixel, latent, catalogue
checks, summary); figures in work/muse_rcb/figs/ (screen plane: deepest drop
vs n deep dates real vs controls; injection recovery; light curves for every
passer/diagnostic reported per-object). HANDOFF.md kept current.
Draft in skydex/muse_rcb/:
- if >= 1 claim-ready candidate (sec.5 all pass): a candidate entry for the
  RCB-like candidates passing the frozen cuts;
- else: a scoped limits entry (coordinator decides publication either way).
Staging proven before handoff: grep-before-sed leftover-path test in
`if grep ...; then exit 1; fi` form, proven by a planted bad file in a scratch
dry-run; scratch dry-run into a copy of skydex_repo; offline validator exit 0;
limits <= 95 files, < 4 MB total, <= 500 KB per file, <= 150 KB per image,
short_description <= 120 chars; staging script fails if any limit exceeded.
Credit (Muse wave instruction): discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products". No fade is claimed on a
single date or a single listed cell. No git/PRs by this search.

## Amendments
- 2026-12-12 (post-screen diagnostic interpretation, after sec.5 vetting of
  the 3 passers; NO cut, threshold or claim rule changed — both non-deduped
  passers already fail sec.5.6 scramble50 before this pattern was examined):
  the 3 deep points of rid 72424 and of rid 140568 are each the ONLY deep
  point in their (date,filter) cell (cells of n=12/12/12 and 12/3/6 points
  with normal medians; other filters the same night at median y ~ 0.00), and
  all six points lie in the same three exposures
  (r0108403001001001001_0001 2026-10-03 f129,
  r0108406001001001001_0001 2026-10-10 f106,
  r0108408001001001001_0001 2026-10-14 f087). Recorded as a single-exposure
  dip artefact pattern (whole-PSF aperture dimming in those exposures is
  real in-image, pixels pass), not as an RCB fade epoch — an RCB dust fade
  lasts far longer than the within-night filter sequence and cannot be
  normal in the other filters taken that night. This interpretation is
  reported alongside, not instead of, the frozen scramble50 failure.
- 2026-12-12 (injection-miss diagnosis, after the injection run; no cut
  changed): of 244 two-date injection misses, 232 fail F3 (top date > 70 per
  cent of deep points, because the two randomly chosen nights have very
  unequal point counts), 18 fail F1, 5 fail F2 and 24 fail F4 (overlapping
  counts). The sec.8 parenthetical predicted filter/point-count misses; the
  measured dominant miss is top-date balance. Reported as measured; the
  frozen screen and efficiencies are unchanged.
