# muse_m13213excess frozen rules - F213-excess sources in M13 field (program 1055)

Frozen 2026-12-13, BEFORE any F213-excess gate/box was counted on field
sources (01_census.py). Seen before freezing: step-zero aggregates only
(00_stepzero.py -> stepzero_aggregates.json / stepzero_audit.txt /
stepzero_locus.csv: inventory, locus percentiles by magnitude and radial
stratum, saturation fractions; no survivor row printed or listed).
House gates: 1 computing worker, wait while 1-min load >=40, never start
at load >=48, nice -n 19 ionice -c3, thread vars=1 before numpy.
Folders ONLY: code/muse_m13213excess/, work/muse_m13213excess/,
skydex/muse_m13213excess/. No git/PRs/publishing by this agent.

## Step-zero audit summary (F213 availability - scoped-stop check PASSED)
- exposures_1055.csv (1600 rows): F213 28 (16 on 2026-10-02 visit 1 +
  12 on 2026-11-04 visit 2), F158 28, F087 28, F146 1468,
  F062/F106/F129/F184 12 each (visit 2). F213 is PRESENT in 1055 at
  every level: keys.tsv counts L2 2016 / L3 1836 / L4 1926 keys
  (963 L4 _cat.parquet). No scoped stop: the search proceeds.
- Parent on disk (read-only reuse): work/m13/results/startable.parquet
  (560789 rows), visit-2 (date==1) coadd magnitudes m_f062..m_f213 with
  errors, matched 0.12 arcsec to the F146 reference stars upstream
  (code/m13/05_startable.py). date1 qual = 183539 rows; finite
  m_f158/m_f213 among them = 148722.
- Crowding lesson retained from muse_m13wd audit-1: any wider
  (1 arcsec catalogue-to-catalogue) join in this field gives nonsense
  colours; this search therefore uses ONLY the startable 0.12-arcsec
  matched colours, never a fresh wide join.

## Novelty / dedup (checked on disk before counting)
- muse_m13orphan (parallel wave 16, RULES on disk): both-dates persistent
  Roman sources with NO Gaia DR3/DR4 counterpart, r>=2 arcmin. Selection
  is Gaia-absence, not colour; it applies no F158-F213/F184-F213 gate.
  Overlap (a passer here that is also an orphan there) is flagged at
  disposition, never re-claimed either way.
- muse_m13wd: BLUE white-dwarf CMD box (F062-F213/F106-F213 negative
  colours) - the opposite colour tail from this extreme-red gate.
- muse_m13deepvar / muse_m13pmroman / muse_m13brightflux: variability,
  proper-motion and bright-flux selections on the F146 series; no
  F213 colour gate, no pixel-vet of F213-excess passers.
- muse_gaiadr4m13: Gaia-DR4-selected membership/variables x 1055; no
  Roman F213-excess selection.
- muse_lmc213excess / muse_bulge213excess / muse_roman213excess:
  same method family in programs 1006/1054/1061 (different fields);
  the 1062/1084 no-F213 stop in roman213excess does not apply here
  (1055 F213 present, above).
- Skydex index: match.py run on finalists at disposition (no rebuild);
  any <2 arcsec Skydex match is flagged known, never re-claimed.
Verdict: DISTINCT, proceed. If a duplicate 1055 F213-excess search is
found later, stop and hand off.

## Data, parent tiers (frozen)
Source: startable date==1 AND qual==True rows (visit-2 colours).
Colours: y = F158-F213, y2 = F158-F184, x = F106-F158 (magnitudes are
the startable coadd AB mags; errors e_* are sigma_mag).
- TierP (primary, only claimable tier): finite m_f158/m_f213/m_f106/
  m_f184; e_f158,e_f213,e_f106,e_f184 all < 0.15 mag;
  18.0 <= m_f213 <= 25.0; sat_frac == 0 (F146-series saturation flag).
  Basis: step-zero parent (errors<0.15) magnitudes: sat_frac==0
  fraction is 0.79 at m213 18-20, 0.91 at 20-22, 0.89 at 22-24,
  0.67 at 24-26, and only 0.016 at 15-18 - hence the bright cut at 18.
  No is_ext cut (muse_m13wd Amendment A1: is_ext marks most bright
  point sources here; recorded per row instead). No image_flags cut
  (OTHER_BAD_PIXEL lesson; startable carries no colour-image flag).
- TierS (diagnostic only): TierP without the sat_frac==0 requirement.
  Counted with matched-catalogue aggregates only; never pixel-promoted.
- nn (startable nearest-neighbour arcsec) recorded for every row;
  gate requires nn >= 1.0 arcsec (blend guard). Funnel counts before
  the nn cut are reported per radial stratum so the core cost is stated.

## Radial strata (frozen)
From startable r_arcmin (M13 centre 250.4218,+36.4599):
0-2, 2-5, 5-8, 8-15, 15+ arcmin. Step-zero (finite-colour qual rows):
0-2 n=11906 (median nn 0.79 arcsec, 71% nn<1); 2-5 n=63143 (median nn
0.80); 5-8 n=43990 (1.36); 8-15 n=28534 (2.15); 15+ n=1149 (3.07).
Core crowding therefore removes most core rows at the nn gate and
degrades colour reliability there; every count below is reported per
stratum AND total, scaled by the per-stratum TierP count. No core
extrapolation is made.

## Frozen excess gate (all required; numbers from step-zero aggregates)
Step-zero TierP-parent percentiles (errors<0.15 set, n=144940):
y: p50 -0.452, p95 -0.128, p99 +0.323, p99.5 +0.467, p99.9 +0.760;
y2: p50 -0.212, p95 +0.002, p99 +0.203, p99.5 +0.296, p99.9 +0.602.
Per-stratum locus (stepzero_locus.csv): median y at x in [-0.25,0.75]
is -0.54..-0.35 in every stratum.
GATE (per row):
  y  >= +0.60 AND (y-0.60)/sigma_y >= 3
  y2 >= +0.30 AND (y2-0.30)/sigma_y2 >= 3
  r  >= +0.30 AND r/sigma_r >= 5
  nn >= 1.0 arcsec, TierP
where sigma_y = hypot(e_f158,e_f213), sigma_y2 = hypot(e_f158,e_f184),
r = y - locus_stratum(x), locus_stratum = per-stratum median-y locus
in 0.25-mag x bins (bins n>=200 kept, np.interp over kept bin centres;
rows outside the kept centre range have undefined locus and fail r),
sigma_r = sigma_y (locus is an empirical median of >=200 rows per bin;
its error is negligible against per-row colour errors - stated).
sigmin (ranking) = min((y-0.60)/sigma_y, (y2-0.30)/sigma_y2, r/sigma_r).
BASIS: +0.60 sits between the parent p99.5 (+0.467) and p99.9 (+0.760)
of y; +0.30 sits at the parent p99.5 of y2 (+0.296); +0.30 residual is
above the locus scatter of the main sequence (locus p16-p84 width
~0.15-0.25 mag in stepzero_locus.csv). Same corner form as the frozen
muse_lmc213excess box (+0.60/+0.30), adapted here with the locus
residual and radial strata. No optical-blue cut is imposed.
DEGENERACY (required statement): dust-enshrouded AGB/Mira/carbon
stars, reddened cool photospheres, compact red background galaxies,
crowded-field catalogue mismatches/blends (severe in the M13 core),
and variable sources between the visit-1/visit-2 colour epochs can
all produce these colours. Colours alone never prove a class. NO
class, membership or redshift claim is made for any source.

## Controls (frozen, identical code path, reported per stratum + total)
1. Shifted boxes: y/y2/r thresholds all shifted by d in
   (-0.30,-0.15,+0.15,+0.30) mag (significance re-formed against the
   shifted thresholds), TierP, all other cuts unchanged.
2. Colour shuffle x20 (seed 20261213): permute (m_f184,m_f213) jointly
   within (detector x 1-mag m_f158 bin x radial stratum) cells of TierP;
   colours recomputed, locus fixed from real data, original errors/nn;
   gate re-applied. Report mean/sd per stratum.
3. Blue mirror: y <= -0.60 with 3sigma beyond -0.60, y2 <= -0.30 with
   3sigma beyond, r <= -0.30 with |r|/sigma_r >= 5, nn>=1.0, TierP.
4. TierS diagnostic counts through the same gate (aggregate only).
5. Visit-1 colour check (recorded per passer, diagnostic): finite
   m_f087_d0/m_f213_d0 gives y_d0 = m_f087_d0 - m_f213_d0; agreement
   within 0.5 mag of y is recorded, missing is recorded missing.
Population-excess claim rule (frozen): a stratum (or total) population
excess is called only if real gate count >= mean(shuffle) + 3sigma
(Poisson sigma=sqrt(mean_shuffle)) AND real > blue-mirror count AND
real > both adjacent shifted-box counts (-0.15,+0.15). Even then no
class claim: objects are listed in the UNKNOWN-OBJECTS table only.
If the rule fails, the entry is a limits/null entry with the table of
whatever pixel-pass unknowns exist (possibly empty), stated plainly.

## Planted test / recovery (frozen)
Catalogue-level injection through the gate code path: every 10th
TierP row sorted by ra; brighten F213 and F184 by delta in
{+0.5,+1.0} mag (m_f213 -= delta, m_f184 -= delta, errors unchanged;
so y and y2 both increase by delta) and a -0.5 mag sign control;
report gate-pass fraction per delta per stratum. Pixel completeness
is NOT included (stated limit).
Recovery (aggregates, matched <2 arcsec to TierP parent rows):
on-disk SIMBAD field file work/m13/ext/simbad_field_0p75deg.csv by
otype group (Mi*, SR*, C*, PN*, Y*O, WD*, other) and on-disk known
M13 variable lists; pass fractions reported, never tuned on. If the
field file is absent/degraded, record not checked + reason.

## Pixel verification (frozen)
Cap 40: top 40 TierP gate passers by sigmin descending (tie: brighter
m_f213); truncation stated. Fewer passers = all.
Method: visit-2 L2 cal cutouts in F158 and F213. For each filter the
first visit-2 exposure of that filter (in exposure order) whose L4
catalogue (remote column read: ra,dec,x_psf,y_psf; all 18 detectors)
contains a source within 1.0 arcsec of the passer supplies the pixel
position; calcut ranged read (pattern copied from code/m13 via
muse_m13wd/calcut.py + common.py, into own code dir). PASS requires:
 (i) peak S/N>=5 in central 7x7 px, peak offset<=3 px, catalogue
     nearest separation <1.0 arcsec, in BOTH filters;
 (ii) aperture colour (r=3 px, background annulus 10-15 px)
     F158-F213 >= 0.0 and within 0.40 mag of catalogue y;
 (iii) nn >= 1.0 arcsec (catalogue, from gate);
 (iv) latent2: aperture mag at the same detector pixel in the
     preceding exposure on that detector (any filter/target, reverse
     time order in exposures_1055.csv) is > 17.5 mag in both filter
     predecessor cutouts (AGENTS_COMMON latent section). The
     frozen-form predecessor-peak column is recorded diagnostic-only.
Montage of capped finalists viewed before finishing.

## Disposition and headline unknowns (frozen)
Every TierP gate passer is dispositioned:
 known_catalogued: SIMBAD on-disk field match <2 arcsec, or fresh
   SIMBAD TAP cone <2 arcsec (pixel sample), or Gaia DR3 match
   (startable gaia_source_id present and gaia_sep < 1.0 arcsec),
   or Skydex match.py <2 arcsec - ids/types recorded, precedence
   order in disposition.csv;
 artefact_pixel_fail: in pixel sample and pixel PASS false;
 unknown_pixel_pass: in pixel sample, pixel PASS true, and no known
   match in any catalogue above (HEADLINE UNKNOWN-OBJECTS TABLE);
 colour_only_beyond_pixel_cap: TierP passer beyond the cap;
 no_pixel_coverage: pixel member with no L2/L4 coverage found.
Fresh SIMBAD: Harvard-mirror TAP cones per pixel-sample finalist
(canary: cone on M13 centre 250.4218,+36.4599 r=10 arcsec must return
NGC 6205 rows first; failures recorded not checked + reason).
Gaia DR4: cached DR4 cone reuse if a clean on-disk cone from
muse_gaiadr4m13 is identifiable at disposition time (recorded either
way); otherwise DR4 status = not checked, stated - never inferred.
Overlap with muse_m13orphan / prior M13 lists flagged per row.
An unknown_pixel_pass source is reported as an unknown object with
extreme F158-F213 colours. No class/membership claim for any row.

## Draft, credit, staging (frozen)
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Local staging only (wave-12 rule: coordinator opens a PR only for a
confirmed new finding; this agent stages, never publishes).
Entry must have claim: and reproduce: naming every staged code file;
images.figure set. Staging limits: at most 95 files, under 4 MB total,
at most 500 KB per file, at most 150 KB per image; short_description
at most 120 chars; staging script fails on either limit and on
leftover local paths (if-grep form), with planted-bad-file proof in a
scratch dry run; offline validator exit 0 recorded. Every figure
viewed before finishing.

## Not-checked list (frozen expectations)
Spectroscopy; fresh Gaia DR4 TAP cone (cached reuse only, else stated);
latent beyond back-1 predecessor; pixel-level injection (catalogue
level only); per-passer all-otype SIMBAD beyond the field file +
fresh cones on the pixel sample; visit-1 gate (recorded diagnostic).

## Amendment A1 - 2026-12-13 (BEFORE any gate count; locus binning fallback only)
Seen before this amendment: step-zero locus aggregates only
(stepzero_locus.csv: 39 stratum bins at n>=100; the 15+ stratum is
small, n=1149 finite-colour rows). To guarantee a defined locus in
every stratum without touching any threshold, the locus fitter tries
(width,min_n) = (0.25,200), then (0.5,100), then (1.0,50), taking the
first setting yielding >=3 populated bin centres per stratum (the
pre-declared fallback form of muse_bulge213excess Amendment A2).
Gate (+0.60/+0.30/+0.30, 3sigma/3sigma/5sigma), TierP, nn>=1.0 and all
controls are UNCHANGED. Bins used per stratum are recorded in
locus_used.csv. Also confirmed on disk before counting: SIMBAD field
file work/m13/ext/simbad_field_0p75deg.csv (columns main_id,ra,dec,
otype,sp_type) exists for the frozen recovery aggregates.

## Amendment A2 - 2026-12-13 (after first census run crash in recovery only; no gate change)
Seen before this amendment: first 01_census.py run completed funnel/
shifted/shuffle/injection/verdict counts, then crashed in the SIMBAD
recovery assignment (pandas label-indexing bug) before passers were
saved. No threshold was changed. Fix: vectorised gate assignment in
recovery(); full census rerun from the same seed reproduces the
pre-crash counts (recorded in 01_census.log). Also recorded: the 15+
stratum locus reached only 2 populated bin centres even at the
(1.0,50) fallback (locus_used.csv); its locus is the 2-centre interp
and rows outside it fail the residual gate - stated as a small-stratum
limit, thresholds unchanged.

## Amendment A3 - 2026-12-13 (pixel estimator calibration; BEFORE disposition, after v1 pixel metrics)
Seen: v1 pixel run (02_pixel.py, pixel_checks.csv preserved verbatim):
peak present 14/15, ap_pass 4/15, latent2_pass 3/15, pixel_pass 0/15.
Two estimator faults diagnosed from the v1 metrics themselves (each
finalist still centred and detected at peak S/N 5.5-115 in both filters):
1. Aperture-colour bias: an uncorrected r=3px aperture captures a
   smaller encircled-energy fraction at F213 than at F158
   (work/highz/ee_fractions.json: EE at the listed radii is lower for
   f213 than f158 at every radius, e.g. 0.520 vs 0.618 at the second
   radius), so ap_y is biased blue by several tenths of a mag and the
   frozen within-0.40-mag aperture test rejects real centred sources.
   Diagnostic (same 15 sources, same exposures): the single-exposure
   L4 PSF-fit colour y_psf (psf_flux in the _0001 catalogues) agrees
   with the coadd catalogue y within 0.35 mag for 8/15, while the
   other 7 have normal single-exposure colours (-0.45..+0.11) against
   coadd y +0.94..+1.70 - i.e. coadd mismatches/blends in the crowded
   field, which MUST fail. Fix (02b_pixel_v2.py): the colour test uses
   the like-for-like PSF-fit estimator: y_psf_L4 >= 0.0 AND
   |y_psf_L4 - catalogue y| <= 0.40 (tolerance UNCHANGED from frozen).
   The v1 uncorrected aperture colour is retained as a diagnostic
   column only. Peak/centring/nn criteria unchanged.
2. Latent2 NaN handling: predapmag is NaN when the predecessor
   aperture flux is <=0 (empty sky at that pixel; zero predecessor
   FAIL lines in 02_pixel.log), which the v1 code flunked. Fix:
   latent2_v2 passes when predapmag is NaN (no predecessor flux) or
   predapmag > 17.5, per filter; fetch exceptions still fail.
PIXEL_PASS (v2, primary from here on) = peak_pass AND psfcolour_pass
AND nn_pass AND latent2_v2_pass. v1 counts are reported alongside.
No gate, parent, cap or disposition threshold is changed by A3.

## Amendment A4 - 2026-12-13 (disposition canaries; BEFORE any disposition verdict used)
Seen: first 03_disposition.py run crashed before any verdict row was
written (DR4 propagated positions contain NaN for rows without PM;
KDTree rejected them - fixed by finite filter, no match definition
changed). The frozen identifier canary (main_id=NGC 6205) returned
200 with zero rows (the cluster itself is not a basic main_id row at
that exact string); replaced BEFORE any target cone was run by the
cone canary actually used here: CIRCLE on the M13 centre
(250.4218,+36.4599, r=0.01deg) must return rows containing 6205/M13
(it returns [KWR2014] M13 stars and NGC 6205 starred rows). Target
cone radius (5 arcsec search, <2 arcsec match) unchanged.
