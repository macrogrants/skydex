# muse_wdforced RULES — frozen 2026-12-12 20:34 UTC (BEFORE any forced measurement)

Follow-up to muse_wdvar (PR842 limits entry, read-only): forced pixel photometry
of the 7 Kepler K1 secondary-screen passers, to answer its stated open question
about the 3 pixel-ratio-passing but single-visit unresolved objects. This is NOT
a re-run of the catalogue screen as the main result; catalogue fluxes are used
only for positions, exposure lists, and the inherited jitter. Distinct from
wdvar: measurements here are made on L2 pixels at fixed catalogue positions in
both visit clusters, with formal pixel errors, three aperture radii, a planted
pixel-recovery test, and a frozen disc-dwarf control set measured identically.

Novelty (checked BEFORE writing these rules, 2026-12-12): Skydex index rebuilt
(code/skydex/build_index.py, commit bc40040bc20dd6038abe8e65b5ea01042d4f53dc,
2026-12-12T20:31:28Z, 657 findings); code/skydex/match.py at 5 arcsec for all
7 objects below returned 0 matches each. No existing forced-photometry entry
for these objects; this follow-up is distinct by method (forced pixels, not
catalogue fluxes) and scope (both visits, controls for false rate).

Inherited caveats (unchanged from wdvar RULES 17:35 UTC): Kepler pm list is
preliminary (91.7% of tile); Kepler WD classes are velocity-derived, so objects
are WD candidates only, never confirmed WDs; magnitude window blind above
~10,000 K. Nothing here re-claims WD nature.

Resource rule (prompt): cap 1 computing worker; launch only while 1-min load
< 27 (checked per launch; nothing >=32); nice -n 19 ionice -c3; OMP/OPENBLAS/
MKL/NUMEXPR threads = 1 set BEFORE numpy/scipy import; <20 GB/process; L2 cal
images by HTTP range reads only, nothing retained on disk (predecessor L4
catalogues downloaded, read, deleted). Own folders ONLY: code/muse_wdforced/,
work/muse_wdforced/, skydex/muse_wdforced/. Never edit muse_wdvar folders
(read-only inputs). No git/PRs/publishing/submissions.

## 1. Frozen sample (fixed before any forced flux is read)

- UNRESOLVED (primary interest, 3): kep_Roman J192059.92+511523.9,
  kep_Roman J192245.93+504553.4, kep_Roman J193346.32+411037.1 — pixel-ratio
  passes in wdvar (0.892, 0.521, 0.552) but single-visit/ensemble-blocked.
- NEGATIVE CONTROLS (4): the other wdvar K1 secondary passers, which failed
  the wdvar pixel ratio test (0.021-0.175): J185701.25+455614.0,
  J185834.14+460552.2, J192540.53+415105.1, J192734.48+411755.2.
- DISC CONTROLS (frozen set, false rate): deterministic algorithm applied to
  wdvar outputs only (work/muse_wdvar/results/{targets,lightcurves_corr}.parquet
  read-only), seeded RNG 20261212: pool = CTL_KEP targets with >=2 points in
  >=1 visit in the wdvar light curves AND median catalogue flux within a
  factor 2.5 of the range spanned by the 7 passers median fluxes; draw 24
  without replacement from the sorted pool. The drawn list is written to
  results/disc_controls_frozen.csv by the build step BEFORE the first L2 read
  and is never revised. (Expectation stated a priori: most disc controls are
  testable in only one visit cluster — wdvar counts show only ~10 of 249 have
  >=2 points in both visits — so the false rate is primarily a per-visit rate;
  both-visit control counts are reported as they fall, not fixed up.)

Positions: pm rra/rdec in wdvar targets.csv. Exposures: the exact wdvar
light-curve rows for each target (both visits), i.e. exposures where the
catalogue detection lies <1.0 arcsec from the target position. No new
exposures are added; no exposure is dropped except a failed/unmatched read
(counted, with reason).

## 2. Forced photometry method (frozen; mirrors wdvar sec.7, deviations stated)

- Read: L2 _cal.asdf by HTTP range requests via calio.py copied read-only
  into code/muse_wdforced/ (same method as wdvar 04_pixel.py: data, dq, err
  arrays; flux scale njy_per_pix from conversion_megajanskys x pixel_area).
  Deduplicated by (exp, detector, filter): one read serves every sample
  object in that stamp. Nothing retained.
- Position per exposure: x_psf/y_psf of the nearest L4 catalogue detection
  within 1.0 arcsec of the pm catalogue position, from the local pm parquet
  work/pm/kepler1087/roman/<exp>_f146.parquet (read-only). Flux is never taken
  from the catalogue. If no detection within 1 arcsec, the exposure is
  recorded unmatched and skipped (no WCS prediction in this follow-up; stated
  deviation/limit — all sample catalogue rows exist by construction, so this
  is expected to affect 0 rows).
- Apertures (primary r=4 px, exactly as wdvar sec.7 for comparability):
  circular aperture, pixel centres within r of (x_psf,y_psf); background =
  median of the 3-px border frame of the centred 25x25 px box; flux =
  sum(pixels - bg) x njy_per_pix. Diagnostic radii r=2 px and r=6 px measured
  identically (same bg), reported, never used for verdicts.
  NaN-safe sums (nan pixels excluded from sum and counted; if any NaN inside
  the r=4 aperture or border frame, the point is flagged nan_in_box and its
  formal error is inflated by sqrt(N_expected/N_finite) — radii 2/6 likewise).
- Centroid: positive-part (pixels-bg clipped >=0) centroid inside the r=4
  box, as wdvar. Bright-vs-quiet centroid shift (max/min aperture exposures
  of the group) recorded.
- Formal error per aperture flux: err_ap = njy_per_pix x sqrt(sum(err^2 over
  aperture pixels) + (N_ap x sigma_bg_med)^2), where sigma_bg_med =
  1.2533 x (1.4826 x MAD of border pixels) / sqrt(N_border_finite).
  Total per-point error: dy_tot = sqrt(err_ap^2 + (jitter x F_ap)^2) with
  jitter = 0.0344, the Kepler F146 ensemble jitter from wdvar jitter.csv
  (inherited, frozen; not re-fit on forced fluxes).
- No zero-point/offset correction (wdvar measured no correctable Kepler
  offsets: 402/452 cells unmeasurable, 50 measurable all <2%). Detector-to-
  detector scale differences therefore remain in the control false rate by
  design. Deviation from a full bulge-style forced pipeline (comparison-star
  zero points, affine WCS prediction) is deliberate: this tests the wdvar
  pixel claim on its own terms plus both visits.

## 3. Statistic and frozen thresholds (mirroring wdvar secondary screen)

Per target x visit cluster (visits as in wdvar light curves; Kepler visit 0 =
2026-10-09/10, visit 1 = 2026-11-03), using r=4 fluxes and dy_tot:
- n, weighted mean, chi2_const (dof n-1) and its p-value;
- frac_range = (max-min)/(2 x median)  [wdvar definition];
- maxdev_sigma = largest |F_i - weighted_mean| / dy_tot_i;
- pair difference (n=2): signed (F_later - F_earlier)/mean(F) with error
  sqrt(dy1^2+dy2^2)/mean(F); for n>2 the max-min pair is also reported.
FORCED PASS (per visit group), all required — identical numbers to the wdvar
secondary screen (05 amendment 17:45 UTC): n>=2, chi2 p < 1e-5,
frac_range >= 0.15, maxdev_sigma > 4.
Also reported per group (diagnostic only): catalogue-flux pair diff for the
same exposures (from wdvar light curves), forced/catalogue ratio, r=2/r=6
frac_range, centroid shift.

## 4. Verdicts per object (frozen; no claim-ready upgrade on one visit)

- artefact: forced pass FAILS in the triggering visit 0 group (the wdvar
  visit), OR latent test FAILs (sec.5) on a surviving pair, OR bright-vs-quiet
  centroid shift >= 0.3 arcsec in a passing group (wdvar sec.7 criterion;
  0.3 arcsec = 2.7 px at 0.11 arcsec/px).
- variable-consistent: forced pass in BOTH visit clusters (each n>=2,
  thresholds of sec.3) AND latent PASS/negligible in both AND centroid
  shifts < 0.3 arcsec in both. Labelled "variable-consistent", explicitly
  NOT claim-ready: even this verdict is an upgrade from unresolved only in
  the sense of pixel+repeat support; a claim would still need the wdvar
  primary/ensemble rules, which the disc-control rate here may block.
- indeterminate: forced passes visit 0 only (or passes visit 0 and visit 1
  is untestable n<2 / all reads failed), or passes neither visit but visit 0
  is untestable at pixel level (no valid forced group), or mixed diagnostics
  that the frozen rules above do not resolve. Default stance: unresolved
  unless both visits show it.
Disc controls receive the same per-visit pass/fail and the same three labels
for counting only; no individual control is discussed as a candidate.
False-rate reporting: forced-pass fraction per testable visit group among
disc controls (visit 0, visit 1, pooled), and among the 4 negative controls.

## 5. Latent-predecessor check (required for any surviving pair)

As AGENTS_COMMON 2026-12-12 04:30 UTC and wdvar sec.7, adapted from
code/transients2/21_latent_check.py (read, copied method, not edited): for
every exposure in a forced-passing group, look in the same detector and
pixel (+-6 px of the candidate pixel) in the 1-2 preceding exposures on that
detector (any filter/program, from work/pm/kepler1087/footprint_det.csv
order) for the brightest catalogue source; estimated latent =
1.2e-4 x predecessor flux (back-1) + 0.19 x that again (back-2). FAIL only if
estimated latent >= 20% of the point deviation from the visit median forced
flux; otherwise record numbers and PASS/negligible. Predecessor L4 catalogues
by bucket download, read, deleted. Run for every forced-passing group of the
7 passers (and reported for passing disc controls as a group count).

## 6. Planted recovery test (frozen; pixel level, in-memory)

Before verdicts are computed: on the first successfully read stamp of the
first disc control, add to the in-memory data array a Gaussian (sigma=0.8 px,
centred on the control pixel position, total injected flux = 0.40 x measured
r=4 aperture flux, in pixel units) and re-measure with the identical aperture
code. Record injected vs recovered increment ratio. Pipeline is considered
verified only if the recovered increment is within 0.5-1.5x injected (wide,
a-priori bound allowing for the border-median background absorbing wings);
the measured ratio is reported either way and a failure here downgrades all
verdicts to indeterminate in the entry text. No stamp is written to disk.

## 7. Outputs and draft

results/: disc_controls_frozen.csv, forced_measurements.csv (one row per
target-exposure: radii, errors, centroid, dq/nan counts), forced_groups.csv
(per-visit stats + catalogue comparison), verdicts.csv, latent.csv,
planted.txt, skydex_match.txt, summary.txt; figs/: per-object forced vs
catalogue pair panels for the 7 passers + control pass-rate panel.
Draft: standalone limits/follow-up entry in skydex/muse_wdforced/ only,
default three-name credit with house credit "Muse Ember 1.1" per prompt
(measured_by/found_by wording adapted: "..., with the analysis carried out by
Muse Ember 1.1 (AI agent)..."), claiming no variables. Staging script must
enforce <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image,
short_description <=120 chars, with grep-before-sed leftover-path test proven
by a planted bad file in a scratch dry run; offline validator exit status
recorded. HANDOFF.md kept current. No git/PRs by this agent.

## Amendments
None. Any deviation forced by read failures is recorded here with date/reason
BEFORE verdicts are finalised, and labelled as such in the entry.

## Amendment 2026-12-12 20:37 UTC (BEFORE any forced measurement; point counts only)
The sec.1 unstratified 24-disc draw (seed 20261212, written by 01_build_sample
v1) is superseded before any L2 read: inspecting only the wdvar point counts
by visit showed the unstratified draw is testable almost only in visit 1
(only 2 visit-0 groups), whereas visit 0 is the triggering visit whose false
rate matters. Frozen replacement, same seed and same flux-range/testable
pool: stratum A = disc targets with n>=2 in visit 0, draw 12 without
replacement from the sorted pool; stratum B = disc targets with n<2 in
visit 0 and n>=2 in visit 1, draw 12 without replacement (same RNG stream).
Total remains 24 disc controls. No other rule changes. The v1 draw was never
measured and is replaced in results/disc_controls_frozen.csv by the v2 draw.

## Amendment 2026-12-12 21:04 UTC (before verdicts; implementation corrections only)
1. Centroid shift: sec.4/7 bright-vs-quiet centroid shift is the difference of
   the per-exposure centroid-minus-catalogue-position offsets (arcsec), NOT
   the difference of absolute pixel coordinates (exposures fall on different
   detectors, so absolute pixels are incomparable and the first group run
   gave meaningless 240-420 arcsec values for every group). Threshold 0.3
   arcsec unchanged; no threshold or verdict rule changes.
2. Edge row: one sample exposure (J192245.93+504553.4 visit 1,
   r0108702039001001003_0002 det16, x=4.2 px) failed only because the 25x25
   background box extends off-detector. The r=4 aperture itself lies fully
   on-detector. measure() is corrected to clip the background box to the
   image (same aperture, bg from the available frame pixels) and that single
   row is re-measured; all other rows are unchanged (resumable skip).
No pass thresholds, sample, or verdict definitions change.
