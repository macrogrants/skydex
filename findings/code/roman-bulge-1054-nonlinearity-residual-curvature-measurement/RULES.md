# RULES - muse_bulgenonlin: Nonlinearity measurement, bulge program 1054
Frozen 2026-12-14 BEFORE any Gaia-predicted flux, residual, curvature coefficient, or
residual-vs-flux bin was computed for this task.

Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md on kurn; progress-muse.md
tail on kurn (Wave 32 launch line for kepbf/bulgebf/m13bf/lmcbf/eclipticbf/nondeep/
kepnonlin/bulgenonlin, gates wait>=40 never>=48); sibling muse_bulgebrightflux RULES.md
and code (read-only), in particular its Amendments A3/A6/A8 (bulge crowding tiers,
separation diagnostics, F146/F129 headline exclusions) and its 01_select.py matching
logic; catalogue-column inventories only: row/flag/tier/separation counts in
work/muse_bulgebrightflux/controls_calib.csv (45,255 rows; per-filter counts, psf_flags
and image_flags value counts, sharpness quantiles, sep<=0.5 and Tier-A counts by filter,
G and bp_rp ranges). No flux ratio, residual, or curvature was seen for this task.
No L2 pixel was examined for this task (catalogue-level measurement; see V1 below).

## Novelty / dedup gate (2026-12-14, before freezing)
- Wave-32 siblings (same launch, folders verified ABSENT on kurn at freeze time by ls):
  muse_nondeep / nonlindeep (deep fields 1049/1062/1084) and muse_kepnonlin (Kepler
  field 1087). This task is program 1054 ONLY. If either sibling later extends to 1054,
  stop as duplicate (predeclared).
- muse_bulgebrightflux (published measurement): SATURATED stars, Gaia G<13, Level-2
  stamp flux recovery vs Gaia-predicted flux. Disjoint by construction here: G>=13.0,
  unsaturated catalogue flags (below), Level-4 psf_flux (not stamps), and the quantity
  measured is flux-dependent residual CURVATURE per detector/subfield, not a recovery
  ratio for saturated cores. Its G>=13 calibration pool (controls_calib.csv) is reused
  read-only as the matched catalogue sample (see Sample); no bright row is used.
- Bulge siblings on other observables (muse_bulgepersistence latents of saturated stars,
  muse_bulgehotpixels static defects, muse_bulgecrosstalk, muse_bulgeskyflat,
  muse_bulgepsfspatial, muse_bulgeflare, muse_bulgeorphan, muse_bulgewidebin,
  muse_bulgepmroman, muse_bulgeebnative, muse_bulgecosmic, muse_bulgeapclass): none
  measures catalogue photometric residual vs Gaia prediction as a function of flux.
  Crowded-field hygiene is therefore done inside this task (below), not assumed away.
- Skydex index: grep of work/skydex_index/*.csv and skydex_repo/findings titles for
  "nonlinear" at freeze returned no Roman nonlinearity measurement entry (hits are
  unrelated Gaia/stellar entries). Program-1054 index check re-run at entry build.
Proceed; stop-if-duplicate condition not met.

## Task in one line
For unsaturated, isolated, cleanly matched Gaia DR4 stars (G>=13) in Roman bulge
program 1054, form the residual of Level-4 psf_flux against a Gaia prediction whose
transformation is fitted ONLY on the faint end (reference subset), and measure the
flux-dependent residual curvature (quadratic term in predicted AB magnitude) pooled,
per filter, per detector (wfi01..18), per pointing subfield (0-5), and per
detector-quadrant subfield (2x2 per SCA), with frozen controls and a planted
catalogue-level curvature injection recovered through the identical fit code.

## Machine / gates (brief figures, overriding AGENTS_COMMON defaults where stricter)
1 computing worker. Wait while 1-min load >=40 before any compute step; never start
at >=48; keep >=1 core free. nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR
threads=1 set in os.environ before numpy import in every script and in the gated
launcher. Compute ONLY on kurn (project root there); no Mac compute. Own folders
ONLY: code/muse_bulgenonlin/, work/muse_bulgenonlin/, skydex/muse_bulgenonlin/.
No git/PRs/publishing/submissions. Other agents' files read-only inputs. This host
is kurn for all execution; the entry must never contain a local path (staging test).

## Sample (frozen)
Matched catalogue rows: work/muse_bulgebrightflux/controls_calib.csv READ-ONLY
(45,255 rows; sibling 01_select.py: Gaia DR4 excerpt propagated to each of 23 frozen
1054 exposures, 1.5 arcsec match; rows already require psf_flux>0, psf S/N>20,
is_extended==False, image_flags bit2 clear, finite bp_rp, 210<=x,y<=3878,
G in [13,17.5)). The 23 exposures are the sibling frozen set (18 core-field
F146/F087/F213 exposures on 2026-09-29/30 + earliest exposure in each of
F062/F106/F129/F158/F184); reused for comparability, stated wherever counts appear.
Columns used: exp, filt, subfield, source_id, G, bp_rp, sep_arcsec, sep2_arcsec,
ambiguous, tier, nn_sig_px, x_psf, y_psf, det, psf_flux, psf_flux_err, kron_flux,
aper01/02/04/08_flux, image_flags, psf_flags, sharpness, is_extended, nn_distance.
The sample definition is NOT widened post hoc here; V1 (below) is the independent
rematch check on a 2-exposure subset with its own matching code.

### Headline cuts (frozen, applied before any residual)
A row is HEADLINE iff ALL hold:
  13.0 <= G < 17.5 (inherited; disjoint from saturated G<13 pool);
  sep_arcsec <= 0.5 (separation hygiene: clean Gaia-Roman match);
  ambiguous == False (no second Roman row within 1.5 arcsec at >=25% of matched flux);
  tier == "A" (isolation hygiene: nn_sig_px >= 10, nearest other catalogue source
    with >=1% of the target psf_flux at >=10 px);
  psf_flags == 0 (unsaturated/point-source catalogue quality);
  (image_flags & 2) == 0 (inherited, verified 100% in the pool);
  0.4 <= sharpness <= 1.3;
  finite bp_rp, G, psf_flux, psf_flux_err; psf_flux/psf_flux_err > 20 (inherited).
Filters enter the HEADLINE curvature law only if their frozen faint-reference subset
(below) has n_ref >= 200 rows (counts-based rule, decided at fit time from counts
only). Filters failing this are tabulated as secondary with reason. (Pre-freeze counts
suggest f106/f158 reference subsets will be small and f129/f146 have essentially no
clean matches; the rule, not the outcome, is what is frozen here.)
Tier B (nn_sig_px in [5,10), all other headline cuts) is the frozen SECONDARY
isolation sample. All other rows are counted and tabulated, never pooled into headline.
Unsaturated statement: G>=13 plus psf_flags==0 plus the inherited unsaturated-control
cuts define the sample; no saturated-core star (G<13) enters any fit. Rows with
predicted AB < 13.0 (below) are excluded from curvature fits and counted.

## Gaia prediction (frozen; faint-end reference fit per filter)
Per filter, fit on the REFERENCE subset only = headline rows with G >= 15.0:
  log10(psf_flux) = a + b*G + c*bp_rp + d*bp_rp^2
least squares, 3 iterations of 4-sigma clipping (residual sigma = 1.4826*MAD each
iteration), coefficients and RMS reported per filter. The same coefficients predict
every headline row in that filter (bright rows are an extrapolation of the faint-end
transform along G and colour; stated wherever used).
Colour-overlap guard (frozen): headline fits use only rows whose bp_rp lies within
[1st, 99th] percentile of that filter's REFERENCE-subset bp_rp distribution.
Residual: m_obs = 31.4 - 2.5*log10(psf_flux_nJy); m_pred likewise from predicted flux;
Delta = m_obs - m_pred (mag). Brightness variable x = m_pred - 18.0 (pivot AB 18).
Positive Delta at the bright end means Roman catalogue flux is fainter than the
faint-end Gaia prediction (flux suppressed); negative means brighter.

## Curvature measurement (frozen)
Per group, fit Delta = alpha + beta*x + gamma*x^2 by least squares with the same
3x4-sigma clipping, on rows with 13.0 <= m_pred <= 22.0. Report n, n_unique sources,
alpha, beta, gamma, clipped count, RMS, and:
- binned medians of Delta in m_pred bins [13,14.5,15.5,16.5,17.5,18.5,19.5,20.5,22]
  (median, MAD, n per bin) for pooled, per filter, per detector, per subfield (0-5),
  and per detector-quadrant (x<2044/y<2044 quadrants 0..3 within each SCA).
- gamma uncertainty: cluster bootstrap over source_id (200 resamples, seed 20261214)
  for pooled, per-filter, and per-detector (pooled-filter) fits; analytic LS standard
  error (residual-variance scaled) for subfield/quadrant fits, labelled as such.
- a group enters the curvature law only if n >= 100 (pooled/filter/detector) and the
  m_pred span of its rows is >= 3 mag; quadrant/subfield cells need n >= 100 as well,
  else flagged SMALL and shown with n only. No post hoc pooling changes.
Detection language (frozen): a group is "curvature detected" iff |gamma| > 3*SE AND
|gamma| >= 0.005 mag/mag^2. Otherwise the group is "no detected curvature at the
stated sensitivity" with its gamma +- SE quoted. Material terms only; no source is
claimed as new from any residual (variables/binaries/mismatches populate outliers).

## Controls (frozen; all reported with real-vs-control numbers)
C1 Colour/G shuffle: within each filter, permute the (G, bp_rp) pairs among headline
   rows (seed 20261214), recompute m_pred with the SAME reference coefficients, refit
   pooled gamma. Frozen pass: RMS_shuffle >= 3 * RMS_real AND |gamma_shuffle| <
   |gamma_real|. (Destroys the Gaia prediction; curvature must collapse.)
C2 Detector-label shuffle: permute det labels among headline rows (20 seeds),
   recompute the across-detector dispersion (std of per-detector gammas, detectors
   meeting the n>=100 rule). Real dispersion is compared with the shuffle distribution
   (median and range printed); no pass threshold beyond reporting both.
C3 Tier-B isolation control: pooled and per-filter gamma on the Tier-B sample with
   identical prediction/fit code. Divergence from Tier-A gamma quantifies crowding
   sensitivity; Tier B never enters headline numbers.
C4 Split-half exposures: gamma pooled on odd-index vs even-index exposures (index
   order = sorted exp string). Both halves reported.
C5 Reference self-check: gamma fitted inside the reference subset only (G>=15) per
   filter; by construction near zero - reported as the honesty bound on transform
   leakage into the headline gamma.
C6 Kron-flux second estimator: repeat pooled/per-filter/detector gamma using
   kron_flux in place of psf_flux (same reference-fit procedure on kron_flux).
   Agreement/disagreement with psf gamma reported per group.
C7 Colour-slice control: pooled gamma within bp_rp terciles of the headline sample
   (tercile edges from headline rows pooled over filters). Curvature that is purely a
   colour-extrapolation artefact should not persist identically within narrow colour
   slices; the three gammas are reported either way.

## Planted validation (frozen; catalogue-level injection through the full fit path)
P1: from headline rows, create planted fluxes F' = F_obs * 10^(-0.4 * g_inj * x^2)
   with g_inj = +0.020 and (separately) -0.020 mag/mag^2, x from the UNPLANTED
   m_pred (frozen). Recompute m_obs' and Delta' and run the identical pooled and
   per-filter gamma fits. Pass (frozen): for both signs, | (gamma_planted -
   gamma_real) - g_inj | <= max(0.005, 0.25*|g_inj|) mag/mag^2.
P2 (zero plant): g_inj = 0 must return gamma_planted == gamma_real exactly through
   the same code path (arithmetic control).
Planted rows are written to a separate table; no planted row enters any real fit.

## V1 independent rematch verification (frozen, capped)
Own matching code (bbox-prefiltered Gaia excerpt + L2? no - L4 range reads only) for
exactly TWO exposures: the first core F087 exposure and the first core F213 exposure
in the frozen 23-exposure table (sorted by start). Apply the identical headline cuts
and reference-fit/gamma code restricted to those exposures; compare the two
exposure-restricted gammas with the gamma from controls_calib.csv rows of the same
exposures. Agreement is reported numerically; V1 never replaces the headline sample.

## Figures (frozen list) - viewed before reporting, <=150KB each
fig_residual.png (Delta vs m_pred binned medians pooled + per filter, with gamma fits),
fig_detector.png (per-detector gamma +- SE forest, pooled filters, with n),
fig_subfield.png (per-pointing-subfield and per-quadrant gamma summary, n labelled),
fig_controls.png (real vs C1 shuffle scatter/gamma, Tier-B, split-half, kron gammas).
Viewing is by the agent on kurn-produced PNGs via the image reader where available;
any figure not actually viewed is stated as not viewed in HANDOFF.md.

## Entry, credit, staging (frozen)
Entry: skydex/muse_bulgenonlin/roman-bulge-1054-nonlinearity-residual-curvature-measurement/
claim_type measurement, complete claim:/reproduce: blocks naming ALL staged files,
images.figure set (viewer figure). House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Stage <=95 files, <4MB total, <500KB/file, images <=150KB; staging script must FAIL
if a limit is exceeded; leftover-path test as if-grep-then-exit (never bang-grep
under set -e), proved by a planted bad file in a scratch dry run. Offline validator
(scripts/check_finding.py --offline on the scratch stage) exit 0 recorded.
No git/PR by this agent; coordinator local check only.

## Amendments
None at freeze. Any later change = dated amendment appended here stating what had
been seen when made (counts and diagnostics seen so far are listed above).

## Amendment A1 (2026-12-14, AFTER the frozen 01_measure run; stated plainly)
What had been seen when made: the frozen run's per-filter spans and reference counts,
pooled gamma, and catalogue diagnostics on the pool (no individual outlier was selected
on its residual). Findings: (i) the frozen faint-reference subset (G>=15) is in fact
essentially the whole Tier-A clean sample (f087 980/980, f184 1044/1044, f213
13820/13821, f062 2184/2185), so the frozen "faint-end extrapolation" framing does not
hold for this pool; (ii) clean G<15 rows are almost absent (8 headline rows pooled),
because only 8 of 123 pool rows with G<15 pass sep<=0.5 arcsec (6.5 percent, vs 81-98
percent in fainter bins) - the mandatory separation hygiene removes the bright end in
this crowded field; (iii) per-filter predicted-magnitude spans are 0.71 (f087), 1.18
(f184), 2.26 (f213) and 2.34 mag (f062), all below the frozen 3-mag span rule, so every
per-filter frozen fit is flagged SMALL and carries no frozen-law verdict.
Frozen results stand unchanged as the primary outcome (including pooled
gamma=-0.0032+-0.0044 mag/mag^2, no detected curvature under the frozen rule, and the
planted P1/P2 pass). This amendment authorises a clearly labelled SECONDARY
within-baseline analysis (01b_amended.py), never pooled into the frozen headline:
- per-filter pivot x0_f = median m_pred of headline rows in that filter; xc=m_pred-x0_f;
- per-filter gamma law requires n>=100 and span>=1.0 mag (counts/span rule; f087 at
  0.71 mag therefore stays excluded, stated here after spans were seen);
- stacked common-gamma model Delta = alpha_f + beta_f*xc + gamma*xc^2 with per-filter
  alpha/beta nuisance terms, robust-clipped LS, source-cluster bootstrap SE (200);
- per-detector and per-subfield gamma from the same stacked model fitted within each
  group (per-filter alpha/beta nuisance + one gamma per group), bootstrap SE for
  detectors, analytic SE for subfields/quadrants, n>=100 rule unchanged;
- Tier-B stacked gamma as the isolation control for the amended model;
- planted P3: inject delta' = delta + g_inj*xc^2 (g_inj=+-0.020) and recover through
  the stacked fit, same frozen tolerance as P1.
Interpretation change (stated wherever amended numbers appear): amended gamma measures
departure from linearity of the log-flux vs Gaia-magnitude relation WITHIN the clean
G~15-17.5 baseline, relative to the per-filter transform fitted on that same baseline.
Bright-end (G<15) curvature is unmeasurable in the clean sample and is reported as a
sensitivity limit, not extrapolated.
