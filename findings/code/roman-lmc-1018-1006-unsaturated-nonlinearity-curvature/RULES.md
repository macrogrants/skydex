# muse_lmcnonlin RULES — frozen 2026-12-14 (before any flux-ratio residual)

Task: Unsaturated nonlinearity curvature in the LMC fields (Roman programs
1018 and 1006): differential logR = log10(F_Roman / F_Gaia-pred) per detector,
per program/filter, per epoch, relative to each unit's own faint reference
bin. Measurement entry; no celestial object is claimed.

Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md on kurn;
progress-muse.md tail on kurn (wave-32 nonlindeep/kepnonlin/bulgenonlin and
their published/local outcomes); sibling methods muse_nonlindeep (deep fields
1049/1062/1084), muse_kepnonlin (program 1087 F146, incl. Amendments A5/A7:
wide-transform fit because faint-slice fits truncate the dependent variable;
logR-permutation control because predicted-flux shuffles cannot null by
construction) and muse_bulgenonlin (program 1054), read read-only; catalogue
inventories only for this task: row counts and schemas of
work/muse_lmcdr4new/roman_parentS.parquet (684,535 rows) and match_real.parquet,
the lmcbf frozen 40-exposure subset listing, slim-cache file counts, and the
Gaia DR4 LMC cache header. No logR, residual, or curvature statistic for
programs 1018/1006 has been computed by this task before this freeze.

## Novelty / dedup (checked before freeze, on disk)
- muse_nonlindeep: deep fields 1049/1062/1084 only. muse_kepnonlin: program
  1087 only. muse_bulgenonlin: program 1054 only. muse_lmcbf: brighter-fatter
  (PSF shape vs flux), a different observable, same fields. None measures
  catalogue flux-ratio curvature vs a Gaia prediction in 1018/1006.
- Published saturated-regime LMC bright-star work (brightflux family) measures
  saturated cores; this task excludes saturated-flagged units by construction.
- Verdict: LMC 1018/1006 unsaturated curvature is NOT covered. Proceed with
  1018/1006 ONLY. If a sibling later extends here, stop as duplicate.

## Machine / gates
kurn only; no Mac compute (Mac authors files, views figures). Own folders
only: code/muse_lmcnonlin/, work/muse_lmcnonlin/, skydex/muse_lmcnonlin/.
1 computing worker; start a worker only while 1-min load < 40, NEVER at
>= 48 (rechecked before every launch via gated_run.py); nice -n 19
ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set in os.environ before
numpy import in every script and in the shell. No git/PRs/submissions.
Read-only reuse of other agents' caches/code (copied, never edited).

## Exposure subset (frozen; identical rule to the published lmcbf subset)
From data/index/keys.tsv L4 direct catalogues:
- 1018 F146: epoch E1 = exposures r0101801003* (216), epoch E2 =
  r0101802001* (648); 4 evenly spaced exposures each (indices 0, 72, 143,
  215 and 0, 216, 431, 647).
- 1006: per imaging filter (F062 F087 F106 F129 F146 F158 F184 F213) and
  segment (seg1 r0100601001*, seg2 r0100601002*): first and last exposure.
Total 40 exposures, 720 detector catalogue files. Epoch for 1006 = segment.
Groups (18): 1018-F146-E1, 1018-F146-E2, and 1006-{filter}-{seg1,seg2}.

## Slim fetch (frozen; 02_fetch_slim.py)
HTTP-range column reads (sequential, generic User-Agent) of the 720 files,
columns ra_psf dec_psf x_psf y_psf psf_flux psf_flux_err sharpness
aper08_flux image_flags psf_flags; keep psf_flux > 0 finite, finite ra/dec,
catalogue mag in [12, 24] (wide: the sibling slim caches truncate at mag 17
and carry no ra/dec, so they are not used for the headline). Nothing retained
but the slim columns. Resumable (skip existing).

## Sources (frozen; 01_build.py)
Roman parentS positions (work/muse_lmcdr4new/roman_parentS.parquet, itself
from muse_lmcrgb matched_all: common-valid n1>=150 n2>=450, S/N>=10 in
F106/F129/F158, sharpness in [0.35,1.10]) joined to match_real.parquet on
(det, sid) for the Gaia DR4 propagated separation (lmcdr4new propagation to
epoch 2026.91, reuse stated), and to the cached Gaia DR4 LMC cone
(work/muse_romanredorphan/gaia/gaia_DR4_LMC.csv, read-only) on dr4_id for
G = phot_g_mean_mag and bp_rp = phot_bp_mean_mag - phot_rp_mean_mag.
Eligible iff dr4_matched1 AND dr4_sep <= 0.3 arcsec AND finite G, bp_rp AND
nn >= 0.6 arcsec (Amendment A1 below; frozen text said >= 3.0, which the
cut-flow showed yields zero sources — see A1. 01_build logs nn quantiles.). Cut-flow reported.

## Units (frozen; 03_scan.py)
Scan the 720 slim files; a detection belongs to a source iff within 1.0 arcsec
(projected coords about (80.28, -69.48), nearest neighbour only). Unit =
(source, program, filter, epoch, detector): n_det, mag_unit = median catalogue
mag, sat_frac = fraction (image_flags & 2), nonlin_frac = fraction
(image_flags & 65536), median sharpness, median aper08/psf, best detection
(max psf_flux/err; exp, x_psf, y_psf, mag) for the pixel subset. Unit
threshold n_det >= 1 (1006 pointings cover a source in one exposure per
filter-segment by construction); an n_det >= 2 sensitivity tier is reported
for 1018 where available.

## Transform (frozen form; 04_fit.py) — wide fit, per (program, filter)
Per (program, filter) [9 combos]: fit on units with sat_frac == 0,
mag_unit in [14, 22], G in [13, 21], finite bp_rp:
  magRoman = a + b*(G-17) + c*(bp_rp-1) + d*(bp_rp-1)^2
least squares with 3 iterations of 3-sigma clipping (sigma = 1.4826*MAD).
Colour range = [1st, 99th] percentile of bp_rp among clipped inliers.
Rationale (kepnonlin Amendment A5, adopted pre-emptively): a faint-slice-only
fit truncates the dependent variable and cannot predict the bright end; the
wide unsaturated fit has no G^2 term, so flux curvature remains in the
residuals, at the stated cost that a linear flux-scale error is absorbed
into b. Headline units: sat_frac == 0, bp_rp inside the colour range,
mag_pred in [15, 22). logR = log10(F_Roman/F_pred) from mag_unit/mag_pred.

## Headline statistics (frozen; 05_analyze.py)
Bins by PREDICTED mag (1-mag edges [15,16)...[21,22)); reference bin [19,20).
Per (group, detector) and pooled per (program, filter) and global-with-
stratum-intercepts: n, median logR, sigma_median = 1.4826*MAD/sqrt(n);
dlogR = median(bin) - median(reference) within the same grouping.
Flux slope: x = F_pred / F_pred(mag 19.5); logR = alpha - k*x by iterative
3-sigma-clipped OLS (3 iterations); k per (program, filter), per group, per
(group, detector) with n >= 100, and global with per-(program,filter)
intercepts. Bin medians are primary; k is a summary. A nonzero k is DETECTOR
nonlinearity only if it survives C2b/C3 below; otherwise reported as a
flux-dependent catalogue-vs-Gaia residual of unattributed origin.

## Controls (frozen)
- C1 faint offsets: per-(group,detector) median logR in [19,20) with errors;
  scatter vs errors (chi2) per (program, filter). Null floor for dlogR.
- C2b permutation (kepnonlin Amendment A7 design; predicted-flux shuffling
  is NOT used): permute logR within (group x detector x colour-tertile)
  strata, x fixed, seed 20261214, 200 reps, on a seeded 60,000-unit subsample
  of headline units (real k on the identical subsample for comparison; the
  subsample is stated wherever C2b numbers appear). Exceedance fractions for
  pooled (program,filter) k and for max |k| per (group,detector).
- C3 colour split (caveat control): k for bp_rp below/above the calibration
  median per (program, filter). Pre-stated attribution rule: if the blue/red
  k difference exceeds 3x its combined analytic error in a stratum, the
  pooled curvature in that stratum is NOT attributed to detector
  nonlinearity (colour/SED transform curvature is then a live alternative,
  as in nonlindeep/kepnonlin); both values are reported either way.
- C4 epoch split: group-level k and bin medians per epoch (1018 E1 vs E2;
  1006 seg1 vs seg2 per filter); differences reported with errors.
- C5 planted validation (06_planted.py): on the C2b subsample, add
  logR_add = -k_inj*x, k_inj = 0.005, and a null k_inj = 0; refit the global
  clipped-OLS slope through the identical code path. PASS iff the recovered
  increment (injected fit minus base fit, kepnonlin Amendment A2) lies in
  [0.0035, 0.0065] and the null increment is < 3 sigma of the fit error.
  Reported before the real global k is interpreted.
- C6 diagnostics (no gate): median sharpness and median aper08/psf by
  predicted-mag bin, pooled per (program, filter).

## Pixel second way (frozen; 07_pixels.py)
Seeded (rng 20261214) subset: up to 2 headline units per detector from
1018 F146 E2 with mag_unit < 19.0 per Amendment A3 (frozen text said < 17.5;
see A3) (sat_frac == 0 in headline by construction).
L2 _cal range reads (data+dq only, copied reader calio.py) of each unit's
best exposure; centre round(x_psf), round(y_psf); peak = max in 5x5 of
(data - sky) * njy_per_pix (sky = median of every-4th-pixel finite values);
sat_dq_5x5 / nonlin_dq_5x5 from dq bits 2 / 65536; R=8 aperture flux vs the
catalogue psf_flux of that detection. PASS-pixel iff finite peak, no saturated
DQ in 5x5, and 0.7 <= aper8/psf <= 1.4. Fetch failures are recorded per unit,
never silently dropped; if the subset cannot be read at all, the entry states
pixel = NOT CHECKED with the error.

## Figures (frozen list; 08_figs.py, each <= 150 KB, viewed before reporting)
F1 pooled dlogR vs predicted-mag bin per (program, filter), reference at 0.
F2 per-(group,detector) k table-heatmap (n annotated).
F3 colour-split k per (program, filter) with errors.
F4 epoch-split pooled bin medians (1018 E1/E2; 1006 seg differences).
F5 transform residuals vs G and vs bp_rp for two example filters.
F6 pixel-subset peak vs mag_unit coloured by DQ flags.

## Entry / staging (frozen)
Measurement entry, claim_type measurement, viewer figure with
images.figure = F1. Identifier:
roman-lmc-1018-1006-unsaturated-nonlinearity-curvature. claim: and
reproduce: (files list naming every staged file) complete. House credit
EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on
the public products". Staging limits <= 95 files, < 4 MB total, <= 500 KB/file,
<= 150 KB/image, enforced by the stage script; leftover-path test in
if-grep-then-exit form, proven with a planted bad file in a scratch dry run;
offline validator (scripts/check_finding.py --offline) exit 0. Figures viewed
by the agent; the coordinator views independently. UNKNOWN-OBJECTS headline
= 0 (measurement). Null/near-zero k with stated sensitivity is a valid headline.
Entry generated from result JSONs by 09_entry.py (no hand-typed result numbers).

## Amendments
None at freeze. Any later change = dated amendment appended here stating what
had been seen when made. Thresholds are not moved after seeing outliers.

Amendment A1 (2026-12-14, after the first 01_build cut-flow; BEFORE any
residual — the chain's source list was empty, so no unit, transform, or logR
existed when this was made): the frozen isolation cut nn >= 3.0 arcsec yields
ZERO eligible sources. Seen at amendment time (counts/quantiles only):
parentS nn quantiles [1,25,50,75,99]% = [0.352, 0.582, 0.746, 0.961, 1.618]
arcsec in this dense field, and the cut-flow dr4_matched1 405,542 ->
sep<=0.3" 261,081 -> finite G/bp_rp 107,838 -> nn>=3.0: 0. The isolation
threshold is therefore changed to nn >= 0.6 arcsec (the clean-star isolation
used by the sibling LMC light-curve code, code/lmc fu_pix/fu_sed nn>0.6 cuts).
All other frozen definitions are unchanged. The discarded zero-source run is
kept in run_all.log; the slim fetch (source-independent) was not restarted.

Amendment A2 (2026-12-14, after attempt-1 diagnostics; attempt-1 units, fits,
bins, slopes and controls are DISCARDED and archived, none is quoted):
diagnostics on attempt 1 (no headline was interpreted) showed the frozen
1.0-arcsec nearest-source detection matching is contaminated in this dense
field: 1018 E1 units had n_det up to 12 from only 4 exposures (neighbouring
stars' detections whose nearest eligible source is the unit source), mag_unit
vs the aggregated matched_all magE1 correlation was only 0.56 (median offset
+0.84 mag), and the wide-transform residual MAD was 0.9-1.2 mag. Matching is
therefore changed (mechanics of association only): per slim file, keep only
MUTUAL nearest neighbours (detection's nearest eligible source AND source's
nearest detection) within 0.5 arcsec, at most one detection per source per
file (closest). This mirrors the tight-match hygiene of the lmcdr4new sibling
in the same field. All downstream frozen definitions (units, transform, bins,
controls, thresholds) are unchanged and are rerun from scratch on the rematched
detections.

Amendment A3 (2026-12-14, counts only, before any pixel read):
the frozen pixel-subset threshold mag_unit < 17.5 yields ZERO headline units
in 1018 F146 E2 because the brightest unsaturated units sit at mag_unit
~17.6 (the saturation boundary for these exposures; counts from units_fit
mag_unit distribution only, no pixel data seen). The pixel subset threshold
is raised to mag_unit < 19.0 (brightest unsaturated units, still
sat_frac == 0 by the headline rule). No other definition changes.
