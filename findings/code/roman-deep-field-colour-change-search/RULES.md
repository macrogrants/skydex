# muse_deepcolvar RULES -- frozen BEFORE any delta-colour selection

Date frozen: 2026-12-13 21:42 UTC (kurn clock, Sun Dec 13 21:42:54 UTC 2026).
Written after novelty check and schema/count/timing audit only
(code/muse_deepcolvar/00_audit.py -> work/muse_deepcolvar/audit.txt:
parquet schemas, row counts, exposure epoch x filter counts and MJD spans).
No per-source colour, delta-colour, or survivor statistic had been computed
at freeze time. Later changes only by dated amendment with reason; no
amendment may loosen a gate after seeing passers.

## Novelty gate (checked first, 2026-12-13) -- PASS, boundaries flagged
- No code/muse_deepcolvar, work/muse_deepcolvar, skydex/muse_deepcolvar
  existed at start. Grep of skydex_repo/findings + code/muse_* for
  colour-change/delta-colour terms: only a single-object bulge microlensing
  chromatic control and unrelated pair-search wording; no cross-epoch
  delta-colour census in the deep fields.
- muse_zpdrift (PR1046, within-visit zeropoint drift): per-detector/filter
  median offset SLOPES inside one visit, ensemble medians. Max measurable
  drift amplitude 0.0078 mag (1049), 0.0144 (1062), 0.0188 (1084); none
  >0.02 mag. It measures the systematics floor for this search; it does not
  select per-source colour changes between visits.
- muse_photrepeat (PR1017, catalogue photometric repeatability):
  consecutive same-star/filter/detector/visit repeat-pair scatter vs
  reported psf_flux_err, robust sigma_z = k by magnitude/filter/detector
  (1062/1084/1018; no 1049). It calibrates the error inflation used below;
  it does not form cross-epoch colours.
- muse_zpconsist (PR864): epoch-demeaned per-detector median colour and
  same-star median offsets across epochs, all <0.02 mag. Systematics floor
  only; no per-source delta-colour selection.
- Achromatic variability searches are boundaries, not duplicates:
  muse_activeast (PR857, published-mover coma/growth excess in 1020/1049,
  morphology not colour; 0 passers), muse_ucdvar (PR743 family, UCD
  candidate within/between-visit achromatic flux variability), muse_wdvar
  (PR842, WD-candidate within-visit variability, pooled achromatic chi2).
  All three select on brightness/growth, not on (mag_A-mag_B) changing
  between visits. A colour-changing source whose mean brightness is steady
  is invisible to them by construction; conversely this search does not
  claim achromatic variables.
- Gaia DR4 vari work (muse_gaia4var PR1105 and parallel wave): matches
  known DR4 variables to Roman sources and verifies their Roman
  variability; it does not select Roman sources by cross-epoch colour
  change. Here DR4 vari is used only for disposition of finalists.

## Question (frozen)
Which Roman point-like sources in the deep fields (1049 COSMOS, 1062 EDFS,
1084 PFAC) have a primary-filter colour that changes between visits/epochs
on disk by far more than the measured repeatability and zeropoint
systematics floors, survive a pixel-level check in both filters at both
extreme epochs, and are not already explained by a Gaia DR4 variable or a
SIMBAD counterpart? Headline is an UNKNOWN-OBJECTS table (measured
quantities only, no physical class claim).

## Samples (frozen, on-disk only, no bucket downloads for the catalogue stage)
- 1049 COSMOS: work/pm/cosmos/roman_det.parquet (2,292,643 rows) +
  exposures.csv (48 exp; epochs 0-2, 8 f062 + 8 f158 per epoch).
  Primary colour C = mag(f062) - mag(f158), epochs 0,1,2.
- 1062 EDFS: work/ucd/edfs1062/det.parquet (11,500,191 rows) +
  exposures.csv (96 exp; epochs 0-1, 8 per epoch in each of
  f062/f087/f106/f129/f158/f184). Primary colour C = mag(f062)-mag(f158),
  epochs 0,1. Other f158-relative colours are diagnostics only.
- 1084 PFAC: work/ucd/p1084_p00/det.parquet (31,020,714 rows) +
  exposures.csv (250 exp; epochs 0-10). Primary colour
  C = mag(f184)-mag(f158), epochs 0,3,4,6,7,9 (the epochs containing both
  filters, per audit.txt; epoch 1 has f129/f184 but no f158). Other
  f158-relative colours (f087/f106/f129 minus f158) are diagnostics only.
- Visit = epoch column (pm/ucd convention). Source id = lab (master id).

## Detection cuts (frozen, applied before any colour statistic)
Per detection row, all programs:
- psf_flux > 0 and finite (1062/1084) / mag finite (1049);
- sn >= 10; is_extended == False; psf_flags == 0; edge >= 20 px;
- NO image_flags cut (OTHER_BAD_PIXEL lesson); fraction of kept primary
  detections with image_flags != 0 is reported per program.
Magnitude: AB = 31.4 - 2.5*log10(psf_flux_nJy) (1062/1084);
mag_err = 1.0857 * psf_flux_err/psf_flux. For 1049, mag column as given
and mag_err = 1.0857/sn.
Source-level (over kept detections in the two primary filters):
- overall median mag in EACH primary filter within [18.0, 26.5]
  (below 18 is the saturation/high-k regime of photrepeat; excluded);
- median nn_distance >= 1.5 arcsec (deblend guard at catalogue stage);
- >= 2 usable epochs: an epoch is usable iff each primary filter has
  >= 2 kept detections of the source in that epoch.

## Epoch colour and error model (frozen; floors from zpdrift/photrepeat/zpconsist)
Epoch-filter median magnitude = median of kept detection mags in that
(epoch, filter). Its error:
  sigma_stat = 1.2533 * median(k(mag_i) * mag_err_i) / sqrt(n)
where k(mag) is the photrepeat robust scatter inflation, frozen as the
maximum over 1062/1084 finer bins, floored at 1.0:
  mag<17: excluded; 17-18: 8.18; 18-20: 3.33; 20-22: 1.61; 22-24: 1.29;
  24-26: 1.09; 26-28: 1.00 (floor; thin bin in photrepeat).
  (1049 was not in photrepeat; the 1062/1084 maxima are applied to it too,
  stated as a conservative transfer.)
  sigma_ef = sqrt(sigma_stat^2 + 0.025^2)   [per epoch-filter systematics]
The 0.025 mag floor per epoch-filter exceeds zpdrift max measurable
within-visit drift (0.0188 mag, 1084) and zpconsist same-star/detector
colour offsets (<0.02 mag); it is not tuned on this data.
Epoch colour C_e = mag_A,e - mag_B,e; sigma_C,e = sqrt(sigma_A,e^2+sigma_B,e^2).
Delta-colour range: D = max_e C_e - min_e C_e over usable epochs, with
sigma_D for the achieving (min,max) epoch pair =
sqrt(sigma_C,min^2 + sigma_C,max^2). Significance S = D / sigma_D.

## Frozen catalogue screen (ALL required for a screen passer)
1. >= 2 usable epochs (primary colour in each);
2. every usable epoch sigma_C,e <= 0.12 mag;
3. D >= 0.35 mag  (about 18x the 0.0188-mag zpdrift floor and >12x the
   0.028-mag two-filter epoch-colour systematics floor sqrt(2)*0.02);
4. S >= 6;
5. source-level cuts above (mag window, nn_distance, point-like).
Record for every passer: per-epoch colours and sigmas, per-epoch-filter
median mags and n, D, S, epochs of min/max, median nn, image_flags!=0
fraction, and diagnostic secondary colours where available.
Nothing below this screen is promoted by loosening; near-misses are
reported only as sensitivity context, never as candidates.

## Controls and injections (frozen; computed and reported regardless of outcome)
1. Mag-bin scramble: within each (program, 0.5-mag bin of overall median
   mag in filter A), permute the per-epoch colour vectors among sources
   with >= 2 usable epochs (seed 20261213, 5 realisations; sigma_D carried
   with the source, epochs permuted as a vector so D is preserved under
   epoch relabelling and only the source identity/sigma pairing breaks).
   Report screen passers per realisation vs real.
2. Split-half replication (diagnostic frozen here, applied at vetting):
   for passers with >= 4 detections in each extreme epoch-filter, split
   detections by ie parity, recompute D in each half; replication =
   same sign (trivially range) and each half D >= 0.5 * full D.
   Untestable halves are recorded as untestable, not as passes.
3. Catalogue-level injections: 2000 trials per program (seed 20261213):
   draw a random source with >= 2 usable epochs, add Delta_inj to mag_A in
   the FIRST usable epoch only (Delta_inj in {0.30, 0.50, 0.80} mag),
   recompute its D and S with its own sigmas; recovery = fraction passing
   the frozen screen (rules 1-4), reported per program x Delta_inj.
   This measures screen efficiency for a one-epoch colour jump; it is not
   a pixel injection.
4. Planted staging proof: a scratch staged tree with a planted local-path
   string and a planted oversize file must make the staging script exit
   non-zero (see staging section).

## Pixel vetting (frozen; capped)
Finalists = screen passers ranked by S descending, capped at 24 total
(every passer if <= 24; cap recorded with the counts). For each finalist:
extreme epochs e_lo (min C) and e_hi (max C); in each extreme epoch and
each primary filter take the representative exposure = kept detection
with highest sn (record exp/ie/det/x_psf/y_psf/mjd from exposures.csv).
Fetch that detector L2 *_cal.asdf by ranged reads only (calio method
copied from muse_wdvar, read-only source; nothing retained on disk).
Aperture photometry: r = 4 px aperture, background = median of the border
of a 25x25 px stamp around (x_psf,y_psf); also r = 2 px recorded.
Pixel colour per epoch from aperture fluxes (AB mags, same r both filters).
Pixel PASS iff ALL hold:
  a. aperture flux > 0 in all 4 (epoch x filter) representatives;
  b. sign(C_hi - C_lo)_pix == sign of catalogue Delta (hi-lo by colour);
  c. |Delta C_pix| >= 0.50 * |Delta C_cat| AND >= 0.15 mag;
  d. centroid (positive-part first moment in the r=4 box) offset between
     e_lo and e_hi < 0.33 arcsec in each filter (3 px);
  e. neighbour guard: no other kept catalogue detection within 1.5 arcsec
     in any representative exposure (the nn_distance >= 1.5 source cut is
     the median form; this is the per-exposure form) -- recorded, and a
     violation is a FAIL (deblend artefacts are the expected main FP).
Save 25x25 stamps (npz) and a montage PNG per finalist (2 epochs x
2 filters) and VIEW every montage before any verdict is finalised;
montage anomalies (double/blended/extended morphology at the position)
override an automated PASS to FAIL with the reason recorded.
Latent/persistence test (AGENTS_COMMON 2026-12-12): for each representative
exposure, take the same detector in the 2 preceding exposures of the SAME
program (mjd order, any filter, from that program exposures.csv; det rows
in the on-disk det.parquet). Brightest source within 6 px of the candidate
pixel in each predecessor: est_latent = 1.2e-4*F_back1 + 0.19*1.2e-4*F_back2
(in flux units of that predecessor catalogue). FAIL iff est_latent >= 20%
of the aperture-flux deviation of that filter between its extreme epochs.
Cross-program predecessors are NOT checked (stated limitation); epochs are
days apart so a latent explanation would also have to survive the
epoch-median catalogue screen.

## Disposition (frozen)
For every pixel PASS (and, for completeness, every finalist):
1. Skydex index: code/skydex/match.py cone (existing index, no rebuild by
   this agent) at 5 arcsec; hits recorded verbatim.
2. Gaia DR4 vari cones: fresh ESA TAP queries (gaiadr4.vari_summary
   joined to gaiadr4.gaia_source), 5-arcsec cone on the Roman position,
   sequential, generic client. Must-return controls first: Sirius-field
   gaia_source cone (101.287,-16.716, 0.1 deg) must return rows, and an
   M13-field vari_summary cone (250.42,36.46, 0.1 deg) must return rows;
   failure of either control = DR4 disposition NOT CHECKED with reason.
   Matches propagated with DR4 pmra/pmdec from ref_epoch to the Roman
   median epoch MJD of the source; report catalogue and propagated
   separations, any in_vari_* flags, range_mag_g_fov, and phot_g_mean_mag.
   A propagated match < 1 arcsec to a vari_summary row = DR4-variable
   disposition (known variable, not unknown). Also cross-check the cached
   muse_gaia4var assembled DR4 boxes (read-only) and record agreement.
3. SIMBAD cones: Harvard SIMBAD TAP, 60-arcsec cone (TOP 50), Sirius
   must-return control first (must include a * alf CMa row); failure =
   NOT CHECKED. Nearest hit and otype recorded; a hit < 2 arcsec is a
   counterpart disposition, wider hits are field neighbours (stated).
UNKNOWN = pixel PASS + no Skydex hit < 5 arcsec + no DR4 vari propagated
match < 1 arcsec + no SIMBAD counterpart < 2 arcsec. UNKNOWN-OBJECTS
table lists exactly those, with measured quantities only. No physical
class (variable star / AGN / transient / etc.) is claimed for any object.

## Draft, staging, credit (frozen)
Draft entry only for UNKNOWN objects (a confirmed new finding), else a
scoped limits/measurement entry if the coordinator wants one; either way
local staging only, no git/PR/publishing by this agent.
House credit EXACTLY:
  discoverer "@pmcao, Anna Cao, Alex Cao"
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
Staging: <= 95 files, < 4 MB total, <= 500 KB per file, <= 150 KB per
image; staging script fails if any limit is exceeded; leftover-path test
written as an if-grep-then-exit-1 (never "! grep" under set -e) and proven
with a planted bad file in a scratch dry run; offline validator
(check_finding.py --offline on the scratch repo) exit 0. claim:/
reproduce:/images complete in the entry. HANDOFF.md kept current in
work/muse_deepcolvar/.

## Resource rule (frozen)
1 computing worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads = 1 set in the shell AND at the top of every script before numpy;
launch a worker only while 1-min load < 27 (nothing at >= 32); own folders
only (code/muse_deepcolvar/, work/muse_deepcolvar/, skydex/muse_deepcolvar/);
read-only public queries only; nothing submitted anywhere; no git.

## Amendments
(none at freeze time)

## Amendment A1 (2026-12-13 21:44 UTC, before any colour statistic)
Control 1 above only breaks the (vector, sigma) pairing. Add control 1b
(wrong-star, frozen): within each (program, 0.5-mag bin), replace each
source filter-B epoch median mags with those of a seeded random other
source in the same bin (same epoch set where available), recompute
colours/D/S with the original sigmas, 5 realisations. This destroys source
identity between filters while preserving the marginal mag/colour
distributions; pass counts vs real are the false-alarm context. No gate
is changed by this amendment.
