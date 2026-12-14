# muse_eclipticflatpix -- per-pixel flat-field gain measurement, ecliptic fields 1020/1083 -- FROZEN RULES

Frozen 2026-12-14T16:17Z (kurn clock), BEFORE any per-pixel flat
statistic was computed for this search. What had been done at freeze
time: read AGENTS_COMMON.md, PLAN_BACKGROUND.md and the progress-muse.md
tail on kurn (incl. the Wave-39 launch line for the flatpix family);
read muse_bulgeflatpix RULES.md/flatpix_lib.py/01_measure.py/02_analyze.py,
muse_lmcflatpix RULES.md (incl. Amendment H1) and 01_stack.py, and
muse_kepflatpix RULES.md on kurn (the wave39 flatpix methods adopted
here); read muse_eclipticskyflat RULES.md/HANDOFF.md and
muse_eclipticgain launch/completion lines (the ecliptic sample, grids
and texp classes adopted read-only below); metadata-only inventory of
work/muse_eclipticskyflat/{sample.csv,frames_new.csv} (64 exposures:
1020 T120 21 = 7 filt x 3 strip units, 1020 T307 28 = 7 filt x 4 epochs,
1083 T294 15 = 5 filt x 3 strip units; 1152 detector-exposures all
status OK with 1 BADQ frame: 1083 F213 P1083_T294 wfi07
r0108303005001001007_0001); Skydex program checks for 1020 and 1083 on
kurn (index commit 6811e07d, 1003 findings; entries listed are
mover/transient/variable/catalogue topics, none a per-pixel flat
measurement). No 1020/1083 pixel value has been averaged per pixel and
no per-pixel map, RMS, covariance or shuffle statistic has been
computed or viewed by this agent.

## Novelty gate (checked first, 2026-12-14) -- PASS, duplicate stop NOT triggered
- muse_eclipticskyflat (roman-commissioning-ecliptic-large-scale-sky-flat-
  residuals, batch-2 PR1543): post-plane residual PATTERNS at 128-px-block /
  arcminute scale per (prog,texp_class,filter,detector), 342 groups,
  188 measurable, 0 REPRODUCIBLE-PATTERN. Native per-pixel gains are
  averaged away by construction; no pixel-to-pixel statistic. Quoted
  here as the large-scale prior and as the source of the reused
  sample/grids/planes, NOT re-measured as a headline. The gated
  observable here is the H8 high-pass (8x8-px block mean removed,
  muse_lmcflatpix Amendment H1 adopted at freeze), so the block-scale
  term that search measured is removed by construction; raw all-scale
  covariances are recorded descriptively only and gate nothing.
- muse_eclipticgain (batch-6 PR1549): per-amplifier segment LEVEL STEPS
  across 31 channel boundaries from those block grids, 1020/1083.
  Segment scale, not per-pixel gains.
- muse_skyflat PR1428 (deep 1049/1062/1084), muse_starflat PR1076
  (deep-field catalogue coarse bins), muse_bulgeflatpix / muse_kepflatpix /
  muse_lmcflatpix (wave39, programs 1054 / 1087 / 1018+1006): the same
  flatpix observable in DISJOINT fields. This search is the ecliptic
  1020/1083 member only; no other program is measured or pooled here.
  Wave39 method source (bulge estimator/mechanics, lmc H8 gates) is
  credited, not re-measured.
- muse_ecliptichotpixels (static defect census), muse_eclipticreadnoise
  (noise sigma/lag bands), muse_eclipticcrosstalk (channel coupling),
  muse_eclipticnonlin / persistence / cosmic / brightflux: other
  observables; extreme defective pixels are clipped out of the present
  estimator (stated limit) exactly because they are that census.
- Skydex findings (1003): no per-pixel flat / pixel-gain entry for
  1020/1083 or elsewhere (program checks above; the eclipticskyflat
  block entry is the closest and is disjoint by scale). This is a
  non-positional instrument measurement, so no cone search applies;
  the index was NOT rebuilt (read-only sweep recorded here).
Minimal overlap with the siblings is the sample/grids/masking machinery
(adopted read-only, credited); the observable (native-pixel H8
split-half covariance per texp class, never pooled) is disjoint.
If the coordinator judges this duplicative, the STOP rule applies.

## Question (frozen)
L2 _cal products are already pipeline flat-corrected with a reference
flat the public files do not carry as a separable array in this
measurement, so the absolute QE flat cannot be recovered here. What
CAN be measured, and is the frozen question: after masking sources in
L2 exposures of programs 1020/1083 and removing each
detector-exposure scalar level and plane (planes refitted from the
reused muse_eclipticskyflat 32x32 block grids, bulgeflatpix mechanics),
is there a reproducible PER-PIXEL (native 4088x4088 pixel, H8
high-pass) multiplicative gain-deviation pattern per
(prog, texp_class, filter, detector) in the DETECTOR frame -- i.e.
does the same pixel sit systematically high/low, fractionally, across
independent units (epochs for P1020_T307, strip positions for the
single-epoch T120/T294 classes)? Exposure-time classes are NEVER
pooled in any primary statistic: P1020_T120 (120.17387 s),
P1020_T307 (306.75962 s) and P1083_T294 (294.10974 s) are separate
populations throughout; a cross-texp correlation for 1020 (T307 vs
T120, same filter/detector) is descriptive only, labelled as such,
and gates nothing. Passing groups are residual per-pixel
gain-deviation MEASUREMENTS (candidate residual flat systematics in
the L2 cal products as traced by masked sky background); no
astrophysical source, diffuse-background claim, absolute-QE claim, or
cause is claimed under any outcome. No object is claimed; the
UNKNOWN-OBJECTS table is expected empty and the headline is the
per-group verdict table.

Stated discrimination limits (frozen text, carried into the entry):
(i) T120 and T294 are single-date strip classes (epoch count 1):
their reproducibility units are strip positions on one date, NOT
epochs, and are never described as cross-epoch. Only P1020_T307
(4 epochs, 2026-09-15..11-01) supports a cross-epoch statement.
(ii) Sparse-field catalogue bbox masking leaves PSF wings of bright
stars partially unmasked; wing leakage is bounded by the bright
variant (mag<19 bbox pad8) and per-frame clipping, and a pattern
driven by wings should shrink under dilation.
(iii) The estimator clips extreme per-frame outliers, so persistently
extreme defective pixels (the hotpixels census observable) are
excluded from the gain RMS; the measurement is the distribution of
ordinary pixels. Additive hot-pixel structure and multiplicative
gain structure are not separated by this estimator.
(iv) The 1083 stare segments (single pointing, excluded by
muse_eclipticskyflat by design) are not measured: at one pointing,
sky-fixed and detector-fixed structure are confounded.

## Sample (frozen; reuse read-only, no new selection)
- The muse_eclipticskyflat frozen sample exactly:
  work/muse_eclipticskyflat/sample.csv (64 exposures) and
  frames_new.csv (1152 detector-exposures, all status OK, 1 BADQ)
  plus grids/*.npz (G, Gb 32x32 block grids used ONLY to refit each
  frame plane with the bulgeflatpix plane_from_grid mechanics).
  Read-only; nothing under work/muse_eclipticskyflat is written here.
- Groups: (prog, texp_class, filt, det) for all 18 detectors:
  T120 7x18=126, T307 7x18=126, T294 5x18=90; total 342 groups.
  Units per group: T307 = 4 epochs (chronological); T120 = 3 strip
  positions (strip order); T294 = 3 strip positions (strip order).
- New L2 _cal.asdf range reads (data, dq, dq2) and L4 _cat.parquet
  fetches per detector-exposure, in memory only, nothing retained.
- Split halves (frozen): T307 early = epochs 1-2, late = epochs 3-4;
  T120/T294 early = first 2 strip units, late = last 1 strip unit
  (2-vs-1; stated sensitivity asymmetry). A half-mean pixel is valid
  iff usable in ALL ok frames of that half (count == n_half_ok).
  Full mean = total sum / total count over usable frames, valid iff
  valid in both halves (equivalently count==n_total_ok).
- Frame quality (mechanical): a frame is BADQ and excluded from its
  half accumulators if its frames_new.csv row is BADQ/status!=OK, the
  grid file/frame row is missing, the refitted plane intercept a is
  non-finite or <=0, the re-read usable fraction (pre-clip, primary
  mask) is < 0.10, or a read fails. No frame is excluded because of
  its residual values. A group with any BADQ selected frame is
  UNMEASURABLE (its half counts are still accumulated and reported;
  this affects exactly the 1083 F213 T294 wfi07 group unless a read
  fails elsewhere).

## Per-frame estimator (frozen; bulgeflatpix mechanics verbatim)
- Pixel value V = data * SB, SB = 1e15/206264.806^2 (muse_skyflat M1
  convention; per-frame scalar cancels in the fractional residual).
- Plane per frame: OLS plane a + bx*u + by*v refitted from the stored
  32x32 block grid G (and from Gb for the bright variant),
  plane_from_grid verbatim (block-centre u,v in [-1,1]). Per-pixel
  fractional residual f = (V - (a + bx*u_xy + by*v_xy)) / a, with
  primary plane for the primary variant and bright (Gb) plane for
  the bright variant. u_xy = (x - 2043.5)/2043.5 per column, v_xy
  likewise per row.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask. PRIMARY mask: UNION of all L4 source bboxes expanded by 2 px.
  BRIGHT variant: primary UNION bboxes of mag<19 sources (mag from
  psf_flux, AB = 31.4 - 2.5log10(flux)) expanded by 8 px/side.
  Mask stamping via 2D difference array (bulgeflatpix _diff_mask);
  equivalence with the rectangle-stamp union is a frozen pilot gate
  (00_pilot.py must reproduce the stamp-union usable count exactly on
  its pilot frame, and the refitted plane must match frames_new.csv
  stored coefficients, before the main run starts).
- Clipping (frozen): on primary-usable pixels, TWO symmetric 5-sigma
  robust passes on the primary f (median +/- 5*1.4826*MAD, recomputed
  per pass; med/MAD from the deterministic every-7th usable pixel in
  raster order, threshold applied to every pixel). The resulting
  clip applies to both variants (bright = primary-usable AND clip AND
  outside bright mask). Bright f values are computed with the bright
  plane but the primary clip mask is applied to them unchanged
  (bulgeflatpix frame_f semantics).
- Coverage counts retained per frame (usable fractions primary/bright,
  clipped counts) and reported in aggregate.

## High-pass operator and stacking statistics (frozen; lmcflatpix H1)
- H8: for a mean-f map M with validity mask V, divide the detector
  into aligned 8x8-px blocks (4088 = 8*511 exactly); block mean = mean
  of M over V-pixels in the block (block valid iff >=32 of 64 pixels
  valid); H8(M) = M - blockmean, defined on V-pixels in valid blocks.
  Subtracting the 64-pixel local mean attenuates an independent
  per-pixel gain variance by the known factor (1 - 1/64) in
  expectation; no correction is applied (conservative, stated).
- Per group and variant (primary/bright): half-mean maps A (early),
  B (late), full map F; H8 maps Ah, Bh, Fh. Common-valid set
  C_h = Ah-valid AND Bh-valid. cov_h = covariance(Ah, Bh) over C_h;
  r_h = Pearson; var_e/var_l = variances of Ah/Bh over C_h;
  sigma_cov = sqrt(var_e*var_l/|C_h|); covRMS_h = sqrt(max(cov_h,0))
  -- the headline per-pixel gain amplitude (fractional; x1e3
  reported). Raw (all-scale) cov/r/RMS on the un-high-passed maps
  are recorded as *_raw descriptive fields and gate nothing.
  A_pix_h = RMS of Fh about its median over primary-valid_h pixels
  (primary-valid_h = Fh-valid AND Ah/Bh-valid).
- Shift/shuffle nulls C1 (frozen): 3 circular shifts of Bh by
  (+13,+29), (-41,+17), (+101,-53) px (rows,cols), covariance with Ah
  recomputed identically over C_h AND rolled-Bh-valid pixels; and
  2 seeded permutations of Bh values over C_h (seed 20261214 +
  1000*group_index + realisation). cov_null_med = median(|cov_i|)
  over the 3 shifts; shmax_amp = sqrt(max positive null cov) over
  all 5 controls. A_pix shuffle floor is NOT computed (post-hoc
  nulls; stated difference from lmcflatpix roll stacks).
- Bright variant: identical H8 treatment, giving covRMS_b_h,
  r_b_h on its own common set, and r_brightcorr_h = Pearson(Fh,
  Fh_bright) over pixels valid in both full maps, stride-2.
- Bands (frozen): 16 tiles of 1022 px (edges 0,1022,2044,3066,4088
  both axes). Per tile: N_h, cov_band_h, r_band_h, A_repro_band_h
  over the tile C_h pixels. Row/col RMS profiles of the stride-4
  full H8 map are descriptive only.
- Cross-detector C2 / cross-filter C3: from stride-4 subsampled full
  PRIMARY H8 maps saved per group during measurement (in-memory npz
  intermediates, deleted after analysis except the retained summary
  maps needed by 02_analyze while it runs): r_xdet = median Pearson
  vs the other 17 detectors of the same (prog,texp_class,filter);
  r_xfilt = median Pearson vs the same detector in the other filters
  of the same (prog,texp_class). NEVER across texp classes.
  Descriptive (flags below), not gated. Cross-texp descriptive D-XT
  (1020 only): Pearson between T307 and T120 stride-4 full H8 maps
  for same (filter,detector), reported separately, gates nothing.
- Rotation control D-rot: r_rot_h = Pearson(Fh, 180-deg-rotated Fh)
  over pixels valid in both, stride-2. Descriptive flag only.

## Controls and planted tests (frozen, all computed and reported)
- C1 shift/shuffle nulls (above), per group; false-positive rate of
  gates 1+3 applied to the 5x342 control realisations reported in
  aggregate (a control cov_i with its implied r_i = cov_i/(stdA*stdB)
  passes the cov/r gate form if cov_i > 10*max(cov_null_med,
  sigma_cov) is replaced by cov_i exceeding the real gate-1 floor
  and cov_i > 0 with r_i > 5/sqrt(N_h) and covRMS_i >= 1e-3; the
  exact form is fixed in 02_analyze.py docstring before it runs).
- C2 bright dilation variant (gate 4 below; no separate pass count).
- C5 median-stack pixel verification: for each group passing all
  gates (cap 20 in sorted (prog,texp_class,filt,det) order; excess
  reported unverified), fresh range reads of its frames, per-pixel
  MEDIAN of f over usable frames (valid iff >=2 of 3 units or >=3 of
  4 epochs usable, i.e. count >= ceil(2*n/3)), H8-transformed, PASS
  iff corr vs the frozen full-primary H8 map >= 0.5 over
  common-valid stride-2 pixels. Groups failing are reported FAIL
  and excluded from the verified headline count. (Halves are already
  independent units; this is a second robust-estimator check.)
- Planted recovery (frozen): per-pixel gain pattern P ~ Normal(0,
  0.01) per pixel (rng seed 20261214, centred to zero mean over the
  full detector, clipped to +/-0.05), added to f of ALL frames of
  the target group (identical masks/clipping path: plant is added
  after masking, before accumulation, in a dedicated rerun of that
  group only). Target = first measurable group in sorted
  (prog,texp_class,filt,det) order. Differential D = planted full
  primary mean map - real full primary mean map; evaluated on H8
  maps (D_h vs H8(P) over the target common-valid_h set).
  PASS iff corr(D_h, H8(P)) >= 0.9 AND RMS(D_h)/RMS(H8(P) over the
  set) in [0.5, 2.0]. Null plant P=0 reported (differential
  identically 0 by construction; operative null is C1). Planted
  failure voids any reproducible-pattern claim.
- Latent/persistence: no single-exposure feature is claimed (the
  quantity is a multi-unit 2-half covariance); sparse latents are
  bounded by the f-clip and the bright variant. A direct
  preceding-exposure pairing is NOT run (NOT CHECKED, reason:
  aggregate covariance measurement; muse_eclipticpersistence PR1417
  measures that term separately on these programs).
- Satellite trails not explicitly masked (stated limitation); trail
  pixels move between units and are expected in neither half
  consistently.
- Known-object/archive checks: not applicable (no objects/positions
  claimed); stated in the entry.

## Decision rules (frozen thresholds)
A group is MEASURABLE iff all selected frames are non-BADQ AND
|C_h| >= 1,000,000 pixels AND the bright variant |C_h_bright| >=
1,000,000. A measurable group is REPRODUCIBLE-PIXEL-GAIN iff ALL:
  1. Covariance gate: cov_h > 10 * max(cov_null_med, sigma_cov)
     AND covRMS_h >= 1e-3 (0.1% materiality floor; smaller shared
     variance is reported as a limit at the stated sensitivity).
  2. Band breadth: >= 12 of 16 tiles have cov_band_h > 0 AND median
     tile A_repro_band_h > 0.
  3. Correlation gate: r_h > 5/sqrt(|C_h|) (independence null scale;
     r_perm p95 from C1 permutations reported alongside).
  4. Bright gate: covRMS_b_h >= 0.5 * covRMS_h AND
     r_brightcorr_h >= 0.5 (bright variant itself measurable).
Classification flags (descriptive): COMMON-GEOMETRY if r_xdet >= 0.5;
FILTER-COMMON if r_xfilt >= 0.5; SYMMETRIC if r_rot_h >= 0.5.
Ensemble statement (descriptive, not gated): per (prog,texp_class,
filter), the count of REPRODUCIBLE-PIXEL-GAIN groups among 18
detectors is reported; a >=5/18 pattern in >=2 filters of a class is
described as a majority pattern, never pooled across texp classes.
Everything else is reported as a measured amplitude/limit:
A_repro_h (or its floor sqrt(max(cov_null_med, sigma_cov)) when
cov_h <= 0) per group, with per-texp-class medians stated separately
(never pooled). Sensitivity floors quoted: per-group
sqrt(max(cov_null_med, sigma_cov)) and the planted recovery at 1% RMS.

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts written as text, scp-ed or written
over ssh, every execution on kurn; only viewing of kurn-produced
figures off-host). 1 computing worker. Gates: wait while 1-min load
>= 40 before each compute step, NEVER start at load >= 48 (the
launcher refuses >= 40). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/
NUMEXPR = 1 in shell AND at top of every script before numpy import.
No frame/catalogue retained on disk; retained footprint in
work/muse_eclipticflatpix/ <= 2 GB (stride-4 intermediates deleted
after analysis). Own folders only: code/muse_eclipticflatpix/,
work/muse_eclipticflatpix/, skydex/muse_eclipticflatpix/. No git/PR.

## Deliverables (frozen)
Scripts in code/muse_eclipticflatpix/ (00_pilot, 01_measure,
02_analyze, 03_planted, 04_pixelcheck, 05_figs, 06_make_entry,
flatpix_lib.py, l3io.py copy, run_all.sh, run_gated.sh, RULES.md);
outputs in work/muse_eclipticflatpix/; PNG figures <=150 KB each
(sizes checked; figures viewed by the agent after scp from kurn);
HANDOFF.md in work/muse_eclipticflatpix/ updated per stage; draft
entry in skydex/muse_eclipticflatpix/<slug>/ with claim:, reproduce:
naming EVERY staged file, images.figure (viewer figure); staging
<=95 files, <4 MB total, <=500 KB/file, <=150 KB/image enforced by
the stage script with if-grep-then-exit leftover-path test, proved
with a planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy, exit 0;
tables concatenated with ### headers. Credit exactly:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". Progress line appended to
progress-muse.md at major stages (own line only). No git/PR by agent.

## Amendment log
- Entry-text/figure mechanics amendment (2026-12-14T21:50Z, AFTER results; no gate, threshold, sample or statistic changed): fig_map display downsampled x3 for the 150 KB image limit (was 568 KB); 03_planted unused `valid` crop field cast fixed (vFh validity instead of Fh values; planted corr/ratio unaffected, field unused by figs/entry); entry text now also reports the already-computed descriptive medians r_xdet/r_xfilt/r_xt/r_rot per class and states that a single texp-independent flat map is not claimed (cross-texp r_xt median 0.011 vs within-class pattern) and that additive-vs-multiplicative components are not separated. Gates and verdicts are exactly as frozen above.
