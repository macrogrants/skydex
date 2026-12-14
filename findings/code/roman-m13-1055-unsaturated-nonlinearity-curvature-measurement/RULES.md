# RULES — muse_m13nonlin: unsaturated nonlinearity curvature, M13 stare (program 1055)

Frozen 2026-12-14 (kurn clock), BEFORE any Gaia-predicted flux, logR,
residual, or curvature statistic for this task was computed.

Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md (kurn copies);
progress-muse.md tail on kurn (Wave 32 launch: nonlindeep/kepnonlin/
bulgenonlin; completions: nonlindeep published null bright-end, kepnonlin
published measurement with colour-split attribution caveat, bulgenonlin
local pooled null gamma=-0.0032+-0.0044); in full the muse_nonlindeep
RULES/HANDOFF (faint-anchor truncation A1, fit-domain A2, colour/exptime
attribution A3-A4), muse_kepnonlin RULES/HANDOFF (predicted-mag binning A1,
planted increment A2, invalid faint-magObs-slice fit A5, invalid F_pred-
shuffle C2 replaced by logR permutation A7, colour split C3), and
muse_bulgenonlin RULES/HANDOFF (separation hygiene removes the bright end
in a crowded field; reference subset ~= whole sample caveat).
Own counts-only audit before freezing (00_audit.py, 00b_counts.py,
work/muse_m13nonlin/audit.txt + counts.txt): startable schema/counts by
date/detector/magnitude, saturation-flag counts by mag bin (sat_frac==0 is
rare below m_f146=18), nearest-neighbour distances (median nn=1.19 arcsec:
crowded), DR4 cone size, and counts at the candidate hygiene cuts below
including headline-candidate counts per date/detector (date0 1563, date1
2392 units; core r<5 arcmin essentially absent under strict isolation),
plus agreement of my own DR4 match with the sibling muse_gaiadr4m13 match
on date1 (same DR4 id for 99.96% of common sep<=0.10 arcsec matches).
No flux ratio, residual, or curvature was seen. Any later change = dated
amendment stating what had been seen when made.

## Dedup (checked 2026-12-14 before freezing)
- Wave-32 siblings: muse_nonlindeep (deep fields 1049/1062/1084, published),
  muse_kepnonlin (Kepler 1087 F146, published), muse_bulgenonlin (bulge
  1054, local). None covers program 1055 / M13. This task is 1055 only,
  F146 stare only.
- muse_m13brightflux (published): SATURATED stars (G<=17 parent,
  sat_frac-dominated), stamp/catalogue flux recovery vs radius. Disjoint
  by construction here: headline requires sat_frac==0 (unsaturated),
  catalogue-level aggregated flux, and the quantity is residual curvature
  vs predicted magnitude per detector/date. Its published control-pool
  transform (m_f146 = 1.699148 + 0.968372*G - 1.016573*bp_rp, fit on
  G 17-20, r>=8 arcmin, sat_frac==0 controls) is reused read-only as a
  labelled SENSITIVITY prediction only (below), never as the headline fit.
- muse_m13bf (brighter-fatter, 1055): PSF shape vs flux, no Gaia
  prediction, no photometric gain. Distinct observable.
- Skydex index grep for 1055/nonlinear: no unsaturated-nonlinearity
  measurement for 1055 exists. Novelty PASS; stop-if-duplicate (a sibling
  extending nonlindeep/kepnonlin to 1055) not met at freeze time.

## Machine / gates (brief, binding)
kurn only, NO Mac compute (scripts authored locally, scp'd, every execution
on kurn; only figure viewing on the Mac). 1 computing worker. Wait while
1-min load >= 40 before any compute step; never start >= 48; >=1 core free.
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ
before numpy import in every script and in the gated launcher. Own folders
only: code/muse_m13nonlin/, work/muse_m13nonlin/, skydex/muse_m13nonlin/.
No git/PRs/publishing. Other agents' files read-only inputs, never edited.

## Sample (frozen)
Unit = one startable row = one source on one detector on one date
(aggregated over that date's F146 stare exposures, exptime 66.41188 s for
all 1448 stare exposures). Inputs read-only:
- work/m13/results/startable.parquet (560,789 rows: date0 2026-10-02
  305,780; date1 2026-11-04/05 255,009) — sid, ra/dec, x/y, m_f146 (coadd
  F146 AB mag), e_f146, med_psf/med_ap02/med_ap04, nn (arcsec to nearest
  other Roman source), sat_frac (fraction of exposures with the saturated
  image flag), qual, is_ext, sharp, det, date, r_arcmin.
- Gaia DR4 cone work/muse_gaiadr4m13/results/dr4_cone_classified.csv
  (73,466 sources within 0.75 deg of M13 centre; source_id, ra, dec,
  pmra/pmdec, phot_g_mean_mag G, bp_rp, ref_epoch 2017.5) — positions
  propagated to the Roman epoch per date (date0: 2026.75, date1: 2026.85,
  dt from 2017.5), tangent-plane KD-tree nearest match (self-check:
  1 arcsec in RA/Dec returns 1.000 arcsec, asserted in code).
HEADLINE iff ALL hold (counts seen in audit):
  finite m_f146; finite G and bp_rp; -0.5 <= bp_rp <= 3.5;
  Gaia separation (propagated) <= 0.10 arcsec (separation hygiene);
  second-nearest Gaia source >= 2.5 arcsec from the matched Gaia position
  (Gaia isolation);
  Roman nn >= 2.5 arcsec (Roman isolation; crowded-core hygiene);
  sat_frac == 0 (unsaturated; saturated regime is brightflux scope);
  qual == True; 0.3 <= sharp <= 1.3.
SECONDARY tiers (never pooled into headline): T2 nn in [1.5,2.5) arcsec
(all other headline cuts); T3 sep<=0.05 arcsec (stricter separation);
T4 loose sep in (0.10,0.50] arcsec (contamination-prone diagnostic);
T5 headline without the Gaia-isolation requirement. Tier definitions are
applied in 01_build.py before any transform fit.
Expected consequence stated at freeze: the strict headline is an
outer-field isolated-star sample (core r<5 arcmin essentially excluded);
core curvature is a stated sensitivity limit, measured only via tiers.

## Gaia prediction (frozen; regressor-side faint anchor, pooled dates)
Primary prediction fit ONLY on headline ANCHOR units with G >= 19.5
(selection on the regressor G, never on mag_obs — the dependent-variable
truncation that invalidated nonlindeep A1 / kepnonlin A5 fits), pooled
over dates/detectors:
  m_pred = a + b*(G-19.5) + c*(bp_rp-1) + d*(bp_rp-1)^2
least squares, 3 iterations of 3-sigma clipping (sigma=1.4826*MAD each
iteration). Colour guard: measurement units require bp_rp within the
[1st,99th] percentile range of anchor bp_rp (units outside counted,
excluded from headline fits). F_pred = 10^((31.4-m_pred)/2.5) nJy.
F_Roman from m_f146 likewise. logR = log10(F_Roman/F_pred);
dm = m_f146 - m_pred = -2.5*logR.
Sensitivities (labelled, never headline): S-A published brightflux linear
coefficients above applied unchanged; S-B own wide fit (same form as
primary) on T2-quality rows with G in [17,20] and m_f146 in [18,21];
S-C cubic-colour anchor refit (add (bp_rp-1)^3). Anchor coefficients,
n, clipped n, RMS/MAD reported for each.

## Headline measurement (frozen; differential logR per detector/date)
Fit domain: 17.0 <= m_pred < 21.5 (the m_pred>=21.5 zone is truncation-
prone, displayed only in labelled diagnostic bins).
Bins by PREDICTED mag, edges [17,18,19,20,21,22] (last bin diagnostic).
Reference bin per (detector,date): [20,21).
Per (detector,date) group and per date pooled and overall pooled:
  n, median logR per bin, MAD-based sigma_median = 1.4826*MAD/sqrt(n);
  dlogR(bin) = median logR(bin) - median logR([20,21) same group).
Flux-slope coefficient (kepnonlin form): x = F_pred/F_ref, F_ref =
predicted flux at m_pred=20.5; model logR = alpha - k*x fitted per group
by iterative 3-sigma-clipped OLS on fit-domain headline units. k>0 =
bright-end logR depressed = flux suppression vs faint anchor. Report k,
analytic OLS SE, n. Pooled fits include per-(detector,date) intercepts
(alpha per group, common k) for date-pooled and overall-pooled k.
Secondary quadratic (nonlindeep form): dm = alpha + beta*(m_pred-20) +
q*(m_pred-20)^2, clipped OLS, per measurable group; q reported with
analytic SE. k and binned dlogR are primary; q is a summary cross-check.
Measurable group (frozen): n>=100 headline fit-domain units AND >=3
predicted-mag bins with n>=10 AND (p90-p10 of m_pred) >= 1.5 mag. Groups
below are tabulated as insufficient, no k/q claim. No post hoc pooling.

## Detection / attribution language (frozen)
A pooled or per-group flux-dependent residual CURVATURE SIGNAL is claimed
iff ALL hold: |k| > 3*(permutation SD) AND |k| > 99th percentile of
|k_perm| (C1, 200 reps) AND date0/date1 pooled k have the same sign (for
pooled claims) AND both colour halves (C2) have the same sign as pooled k.
Attribution to DETECTOR counts nonlinearity additionally requires the C2
colour halves to be consistent (difference < 2x combined SE) and the C3
anchor self-null to be small vs the headline k; otherwise the result is
reported as a flux-dependent catalogue-vs-Gaia residual of unattributed
origin (transform/SED relation, pipeline estimator, or detector), exactly
as kepnonlin/nonlindeep reported theirs. No pure attribution beyond the
controls. If the rule fails: "no detected curvature at the stated
sensitivity" with k/q/A quoted as limits. No source/object is claimed.

## Controls (frozen; all reported beside real)
C1 Permutation: permute logR itself within (detector,date x colour-
   tertile) strata (rng 20261214, 200 reps), x/m_pred fixed — never
   permute F_pred (kepnonlin A7: that control cannot null by
   construction). Distributions of pooled k, date k, max|k_group|.
C2 Colour split: k and dlogR bins for bp_rp below/above the headline
   median; difference with combined SE.
C3 Anchor self-null + transform sensitivity: k/q refit inside anchor
   units only (G>=19.5; expected ~0 by construction, honesty bound);
   k/q under S-A/S-B/S-C predictions.
C4 Date consistency + detector-label control: k per date; dispersion
   (std) of per-(detector,date) k vs 200 detector-label permutations
   within date (permuting group labels of units), reported numerically.
C5 Isolation/separation tiers: k and dlogR under T2 (nn>=1.5), T3
   (sep<=0.05), T4 (loose sep), T5 (no Gaia isolation), same fit code
   (transform coefficients frozen from the headline anchor fit for tiers;
   T4 uses its own units but the headline coefficients). A signal present
   only in T4 is a mismatch artefact, stated plainly.
C6 Radial crowding strata: pooled k in r_arcmin [<5, 5-15, >=15] under
   headline and T2 (core diagnostics; headline core n~0 stated).
C7 Aperture diagnostic: median med_ap02/med_psf by predicted-mag bin,
   pooled and per date (catalogue second-estimator diagnostic, not a gate).
C8 Split-half stars: k on gid-parity halves of headline units (same sign
   check), seed-free deterministic split by (gid mod 2).

## Planted validation (frozen; through the identical k fit)
P1: logR' = logR - k_inj*x on headline fit-domain units, k_inj=+0.005
   (dex at x=1). PASS iff recovered increment (k_planted - k_real) is
   within 30% of k_inj via the identical clipped-OLS code (pooled fit).
P2 (null): k_inj=0 run through the same code returns the real k exactly
   and, judged as an increment, |increment| < 3*SE_increment where
   SE_increment is the analytic SE of the planted fit. Judged on the
   increment (kepnonlin A2), because real units already carry any real
   curvature. Planted rows never enter real fits.

## Pixel second way (frozen subset; L2 range reads)
Seeded rng(20261214): up to 2 headline units per (detector,date) group
from its brightest populated predicted-mag bin (prefer m_pred<19),
sat_frac==0 already. For each: find its detection in the m13bf slim
catalogue (work/muse_m13bf/cat_slim1055) for the first slim exposure of
that date on that detector (nearest within 1 arcsec), then an L2 _cal
range-read stamp (reader copied from muse_m13brightflux fetch_multi/
calcut logic, provenance stated) centred on the slim x_psf/y_psf.
Record: peak (sky-subtracted, nJy/pix) in 5x5, any saturated DQ bit
(value 2) in 5x5, any nonlinear DQ bit (value 65536) in 5x5, R=8 aperture
flux (sky = median of 10<=r<15 px annulus) vs that detection's slim
psf_flux. PASS-pixel iff finite peak, no saturated DQ in 5x5, and
0.7 <= aper8/psf_flux <= 1.4. Pass fraction and ratio-vs-mag reported;
the pixel subset validates the catalogue scale at the bright end of the
headline domain only. L2 files are range-read, nothing retained.

## Figures (frozen list; viewed before reporting, <=150 KB each)
fig_pooled_bins.png (dlogR vs predicted-mag bin, per date + pooled,
reference bin at 0, n annotated); fig_perdet.png (dlogR heatmap/text
table per detector x date x bin or k forest per detector/date with
errors and permutation band); fig_colour.png (colour-split k and bin
medians); fig_controls.png (permutation distributions, tier k values,
anchor self-null, planted increment). Viewing on the Mac of kurn-produced
PNGs; any figure not actually viewed is stated as not viewed.

## Limits pre-stated
Single program (1055), single filter (F146), single exptime (66.41 s),
two dates. Headline domain m_pred 17-21.5 only; saturated regime
(m_obs<~18, sat_frac>0) excluded by construction (brightflux scope).
m_f146 is the startable coadd/aggregated catalogue mag (pipeline
linearity-corrected L4 product): residual pipeline-estimator bias vs
brightness is indistinguishable from detector gain here except via the
controls. Gaia mean fluxes average over variability and a different
epoch; variables scatter logR (C8 splits guard stability, not
variability-vs-brightness correlation). Faint anchor (G>=19.5) assumed
to sit on the linear part of the SED relation; dlogR/k are differential
to the [20,21) predicted bin, so nonlinearity already present at the
anchor would make all values lower bounds. Strict isolation removes the
cluster core (r<5 arcmin headline n~0): no core claim. Latent test:
inapplicable (no source claimed), stated in entry. No external queries.

## Entry / staging (frozen)
Entry skydex/muse_m13nonlin/roman-m13-1055-unsaturated-nonlinearity-
curvature-measurement/, claim_type measurement, viewer figure with
images.figure = fig_pooled_bins.png, claim:/reproduce: complete naming
ALL staged files, batch_count = number of measurable (detector,date)
groups (>=2; if <2 measurable, omit batch_count per validator rules and
state counts in text — decided by counts only at entry build).
House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Staging limits <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image;
stage script must FAIL if exceeded; leftover-path test in if-grep-then-
exit form (never bang-grep under set -e), proved by a planted bad file in
a scratch dry run. Offline validator (scripts/check_finding.py --offline
on the scratch stage) exit 0 recorded. No git/PR by this agent.

## Amendments
None at freeze. Amendments appended here with date, reason, and what had
been seen.

### Amendment A1 — 2026-12-14 (sign-convention mechanics fix; first 03_measure run discarded)
What was seen: the first 03_measure run completed (pooled slope-of-logR-vs-x
+0.008887, permutation exceedance 0, colour halves both positive slopes,
sensitivities S-A/S-B near zero, planted increment -0.005000 judged FAIL).
Diagnosis: 03_measure's k_fit returned the OLS coefficient of +x, while the
frozen definition is logR = alpha - k*x, so the returned quantity is -k.
The planted injection (logR -= 0.005*x) therefore moved the returned
quantity by -0.005, exactly the expected magnitude with the wrong label.
Fix (mechanics only; no threshold, sample, transform, or fit change): k_fit
and k_fit_simple now return k = -(OLS slope), so planted increment is
+0.005 as frozen. All |k| detection comparisons are unchanged; signs of
k/q-colour-split values flip to the frozen convention (k>0 = bright-end
suppression). First-run outputs are retained as
summary_v1_discarded.txt/.json and are NOT used in the entry. Calibration
S-A row in calibration.csv stores the raw published coefficients
(const, G, bp_rp) from this amendment onward (prediction code already used
the raw form).

### Amendment A2 — 2026-12-14 (pixel subset mechanics fix; first pixel run discarded)
What was seen: the first 04_pixels run gave 24/57 PASS but with identical
peak/ratio values for both targets in most groups and slim_sep=NaN on the
failing rows (date0 pass 2/23 vs date1 22/34). Diagnosis: the slim
catalogues contain rows with non-finite ra_psf/dec_psf; np.argmin over a
distance array containing NaN returns a NaN row, and NaN > 1.0 is False, so
both targets in a group fell through to the same spurious slim row and the
same stamp. Fix (mechanics only; subset selection, exposures, PASS rule
unchanged): filter slim rows to finite ra/dec/x/y/psf_flux before the
nearest search and require a finite distance <= 1 arcsec. First pixel run
retained as pixel_v1_discarded.csv, NOT used in the entry.
