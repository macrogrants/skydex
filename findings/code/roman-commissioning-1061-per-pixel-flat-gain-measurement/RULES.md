# muse_1061flatpix — per-pixel flat-field gain measurement, program 1061 — FROZEN RULES

Frozen 2026-12-14T16:17Z (kurn clock, at pilot completion), BEFORE any
per-pixel gain statistic (stack, covariance, RMS map, correlation) was
computed for this search. What had been done at freeze time: read
AGENTS_COMMON.md, PLAN_BACKGROUND.md and the progress-muse.md tail on
kurn; read in full on kurn the wave-39 sibling methods
muse_lmcflatpix RULES.md (incl. Amendment H1) and 01_stack.py,
muse_bulgeflatpix RULES.md and flatpix_lib.py, muse_kepflatpix RULES.md
and pixlib.py, and the same-field predecessors muse_1061skyflat
RULES.md/HANDOFF.md and muse_1061gain RULES.md/HANDOFF.md. A
MECHANICS-ONLY pilot (00_pilot.py, 1 frame F146 wfi07 P01, no gain
statistic computed or viewed beyond the pilot's own log lines):
frame_f 9.0 s; difference-array primary and bright masks identical to
rectangle-stamp unions (0 differing pixels both); plane refit from the
stored muse_1061skyflat grid G identical to frames_new.csv coefficients
(da=0, dbx=7e-15); usable fractions primary 0.807 / bright 0.803,
per-pixel fractional scatter sigma_f = 0.071 (mechanics levels only,
used to set validity thresholds below). No 1061 per-pixel map, stack
or covariance existed before this freeze.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- muse_1061skyflat (same field/sample, published batch PR1543): LARGE-
  SCALE post-plane patterns at 128-px-block / arcminute scale per
  (filter,detector), 0/56 reproducible. Native per-pixel gains are
  averaged away inside each block median. Quoted here only as sample/
  plane/grid source; its A8/r values are NOT re-measured as a headline.
- muse_1061gain (same field/grids): per-amplifier SEGMENT level steps
  (32 channels x 128 columns), 0/82 STEP-PATTERN. Segment scale, not
  per-pixel gain.
- muse_skyflat PR1428 (deep fields 1049/1062/1084) and the wave-39
  flatpix siblings muse_lmcflatpix (LMC 1018/1006), muse_kepflatpix
  (Kepler 1087 F146), muse_bulgeflatpix (bulge 1054): the same
  per-pixel observable in DISJOINT fields. Their estimators/gates are
  adopted here (credited per section below); the 1061 product itself
  does not exist in any of them.
- muse_starflat PR1076 (catalogue-flux sensitivity, coarse bins, deep
  fields), muse_1061readnoise (noise scatter), muse_1061hotpixels
  (static defect census), muse_1061crosstalk (ghost coefficients):
  other observables, none a native-resolution per-pixel flat map from
  masked sky stacks in 1061. Skydex index/programme checks recorded by
  the 1061skyflat/1061gain predecessors (no 1061 flat entry) stand.
- Dedup statement (frozen): this entry's observable is the per-pixel
  (pixel-to-pixel, sub-8-px high-pass) flat residual in the detector
  frame for program 1061 only, on the muse_1061skyflat frozen sample.
  Raw all-scale covariances are reported descriptively only (they
  describe the block-scale term already measured by muse_1061skyflat).
  If the coordinator judges this duplicative of the wave-39 siblings
  beyond the frozen 1061-only scope, the STOP rule applies.
This is a non-positional instrument measurement; no cone search
applies. No object is claimed; UNKNOWN-OBJECTS is expected empty.

## Question (frozen)
L2 _cal products are already pipeline flat-corrected with a reference
flat the public files do not carry as a separable array here, so the
absolute QE flat cannot be recovered. What CAN be measured: after
masking sources in L2 exposures of program 1061 and removing each
detector-exposure's plane, stacking plane-normalised masked sky pixels
in the DETECTOR frame at native 4088x4088, is there a reproducible
PER-PIXEL flat-gain residual per (filter,detector) — the same detector
pixel sitting fractionally high/low across pointings — repeating
between pointing halves P01-P05 vs P06-P09 of the single 1061 night?
Passing groups are residual per-pixel flat MEASUREMENTS (candidate
residual sensitivity systematics in the L2 cal products as traced by
masked sky background); the estimator measures (sky x pixel
sensitivity + additive dark/defect terms, plane removed) and does not
separate multiplicative gain from additive structure — stated wherever
a passing amplitude is quoted. No astrophysical source, diffuse-
background claim, absolute-QE claim, or cause is claimed.

Stated discrimination limits (frozen text, carried into the entry):
(i) SINGLE NIGHT, SINGLE EPOCH: 1061 imaging is one night
(2026-10-26/27 UTC, roll span 0.182 deg). There is NO cross-epoch or
cross-night reproducibility test — epoch-split reproducibility is
impossible for this program in this release, and that limit is stated
verbatim wherever verdicts summarise. The split-half unit is the
POINTING (P01-P05 vs P06-P09, muse_1061skyflat Amendment A4);
reproducibility means across-pointing within one night at fixed roll.
A night-long detector-frame drift common to all pointings cannot be
separated from a static flat residual here.
(ii) Detector-vs-sky separation rests on the 205-arcsec pointing steps
(~1878 px, ~46% of a detector width): sky content on a given detector
pixel changes completely between pointings while a detector-pixel
gain stays fixed. A sky-fixed pattern with correlation length much
larger than the step could partially masquerade as detector-fixed,
bounded by per-frame plane removal, the 8-px high-pass (gated
observable), shift/permutation nulls and the bright variant.
(iii) Additive hot/defect pixels are bounded only by DQ masking,
per-frame 5-sigma clipping and the bright variant; a direct
preceding-exposure latent pairing is NOT RUN (NOT CHECKED, reason:
multi-pointing aggregate; no single-pointing feature claimed).
Satellite trails are not explicitly masked (stated limitation);
trail pixels are single-frame and dilute rather than create split
covariance. (iv) Crowding: bbox masking leaves faint PSF wings
partially unmasked by design (muse_bulgeflatpix/lmcflatpix C1 form);
wing leakage is bounded by the bright-dilation variant and clipping.

## Sample (frozen; reuse read-only, no new selection)
- The muse_1061skyflat frozen sample exactly: work/muse_1061skyflat/
  sample.csv (45 exposures = 5 filters F062/F106/F146/F158/F213 x 9
  pointings P01-P09, second exposure per pointing group, single night
  2026-10-26/27 UTC, all imaging, GRISM excluded) and frames_new.csv
  (810 detector-exposures, all status OK, 0 BADQ; plane coefficients
  a,bx,by in G=data*SB units). Read-only reuse; nothing under
  work/muse_1061skyflat is written by this search.
- Groups: (filter,detector) x 90 = 5 x 18, 9 frames each sorted by
  pointing P01..P09. Halves (frozen): early = P01-P05 (5 frames),
  late = P06-P09 (4 frames).
- Frame quality (mechanical): a detector-exposure is usable iff its
  frames_new row is OK/not BADQ, its re-read primary usable fraction
  is >= 0.10, and its plane intercept is finite and > 0; read failures
  after helper retries are recorded ERROR and excluded from that
  group. No frame is excluded because of its pixel values beyond the
  frozen clip. Pilot verified usable fractions ~0.80.

## Per-frame estimator (frozen; pilot-passed mechanics)
- L2 _cal.asdf range reads (data, dq, dq2) and L4 _cat.parquet in
  memory only (flatlib.py; l3io copy). Nothing retained except
  per-group summaries, stride-4 full-map intermediates, exemplar crops.
- Usable pixel: finite data, dq==0 and dq2==0, outside the catalogue
  mask. PRIMARY mask: UNION of all L4 source bboxes expanded by 2 px
  (muse_bulgeflatpix Amendment C1 / muse_lmcflatpix primary form,
  difference-array implementation, pilot-proved identical to stamping).
  BRIGHT variant: primary UNION bboxes of mag<19 sources (AB from
  psf_flux) expanded by 8 px/side, SAME plane and clip (muse_kepflatpix
  bright precedent). The bright variant deliberately does NOT require
  all-9-pointing intersection (the collapse that made
  muse_1061skyflat/muse_1061gain gate 4 unsatisfiable there): its
  validity uses the same per-half count rules as the primary.
- Normalisation: f = data*SB/P - 1, P = a + bx*u + by*v with the
  frame's frames_new plane (u = (x-2043.5)/2043.5 per column, v per
  row; SB = 1e15/206264.806^2). No new plane is fit (pilot: refit from
  stored grids is identical).
- Clipping (frozen): TWO symmetric 5-sigma robust passes on f over
  primary-usable pixels (median +/- 5*1.4826*MAD, recomputed per pass;
  med/MAD from every-7th usable pixel in raster order, threshold
  applied to every pixel — muse_bulgeflatpix mechanics). The clip
  applies to both variants (bright = clipped-primary AND outside
  bright mask).

## Stacking, high-pass and per-group statistics (frozen)
- Per group, accumulate float32 sums + int16 counts over usable pixels
  separately for early, late, and bright-early/bright-late (same f,
  bright mask). Half-mean valid iff count >= 2 in that half;
  primary-valid iff count_total >= 6 of 9 AND split-valid (both halves
  valid). Bright validity: identical count rules on bright counts.
- High-pass H8 (muse_lmcflatpix Amendment H1, adopted verbatim):
  aligned 8x8-px blocks (4088 = 8*511); block mean over valid pixels
  (block valid iff >=32 of 64); H8(M) = M - blockmean. The GATED
  observable is pixel-to-pixel structure only: block-scale (128-px,
  muse_1061skyflat) covariance is removed by construction, which is
  also the dedup boundary. Attenuation of white per-pixel variance,
  (1 - 1/64), is stated and not corrected (conservative). Raw
  all-scale covariance/r/RMS recorded as *_raw descriptive fields.
- Notation: E, L = early/late primary mean-f maps; F = full mean;
  Eb, Lb, Fb bright analogues. Gated stats on H8 maps:
  cov_split = cov(H8(E), H8(L)) over split_hp pixels (valid both
  halves AND H8-valid in both); A_repro = sqrt(max(cov_split,0));
  r_split = Pearson; var_e/var_l; sigma_cov = sqrt(var_e*var_l/N);
  A_pix = RMS(H8(F) about median) over primary_hp pixels
  (primary-valid AND split_hp AND H8-valid in F). Bright analogues
  cov_b/A_repro_b/r_split_b on bright split_hp; r_brightcorr =
  Pearson(H8(F), H8(Fb)) over pixels primary_hp AND bright-primary_hp.
- Bands (frozen, muse_lmcflatpix form): 16 tiles of 1022 px
  (edges 0,1022,2044,3066,4088), 8 row bands + 8 col bands of 511 px.
  Per band: N, cov, r, A_repro, A_pix (H8), sigma_cov.
- Cross-detector/cross-filter (descriptive, from stride-4 subsampled
  H8(F) maps saved per group, deleted after analysis): r_xdet =
  median Pearson vs other 17 detectors same filter; r_xfilt = median
  vs same detector other 4 filters; over pixels finite in both.
  r_rot = Pearson(H8(F), 180-rotated H8(F)) stride-2 (descriptive).
- Exemplar crops (frozen, mechanical choices): central 1024x1024 px
  (1532:2556) of E/L/F and H8 maps + validity for exactly three groups
  — (F062,wfi01) first sorted, (F146,wfi07) planted target, (F213,wfi18)
  last sorted — one npz in work/. Figures draw from crops + tables.

## Controls and planted tests (frozen, all computed and reported)
- C1 shift nulls (muse_bulgeflatpix form, post-hoc on H8 maps):
  3 circular shifts of H8(L) by (+13,+29), (-41,+17), (+101,-53) px
  (validity rolled identically), cov_i vs H8(E) over the common set;
  A_sh_i = sqrt(max(cov_i,0)); cov_shift_med = median(|cov_i|).
  Operative amplitude floor max(A_sh_i) reported per group.
- C2 permutation null (muse_lmcflatpix form): on every-64th split_hp
  pixel in raster order, 20 seeded permutations of H8(L) values
  (rng 20261214 + 1000*group_index), r_perm p95/max recorded.
- C3 bright variant (gate 4 below); C4 rotation/cross-detector/
  cross-filter descriptive statistics above.
- False-positive calibration (frozen, in analyze): per group, count
  how many of the 3 shift realisations would pass gate 1's amplitude
  conditions with the group floor replaced by the other shifts;
  reported in aggregate over measurable groups (shift FP rate).
- Planted recovery (frozen): pattern P per pixel ~ N(0,1) clipped at
  +/-5 sigma, centred, scaled to RMS exactly 0.01 over all 4088x4088
  pixels (rng seed 20261214). Target group (F146,wfi07) if measurable,
  else first measurable in sorted order. Re-stack its 9 frames with
  data multiplied by (1+P) before masking/clipping/normalisation
  (identical path, same plane), D = planted full-mean f - real
  full-mean f. PASS iff corr(D, P) >= 0.9 AND RMS(D)/RMS(P) in
  [0.5,2.0] over primary-valid pixels (raw maps; H8 corr/ratio also
  recorded). Null plant P=0 identically zero by construction
  (operative nulls are C1/C2). Planted failure voids any
  REPRODUCIBLE claim.
- Median-stack pixel verification (threshold frozen HERE): for each
  group passing all gates (cap 20 in sorted order; excess reported
  unverified), re-read its 9 frames, per-pixel MEDIAN of f over frames
  where usable (same masks/clips/plane; valid iff usable in >=5 of 9),
  PASS iff corr(median map, frozen mean full map F) >= 0.5 over
  primary-valid pixels (raw; H8 corr also recorded). Failing maps are
  reported FAIL and excluded from the verified headline count.
- Latent/persistence: NOT RUN (NOT CHECKED, reason: multi-pointing
  aggregate, bounded by mask/clip and by the across-pointing split;
  latents fall on different detector pixels after 205-arcsec steps).
  Known-object/archive checks: not applicable (no objects claimed).

## Decision rules (frozen thresholds)
MEASURABLE iff >=2 OK frames in each half AND N_split_hp >= 1,000,000
AND N_primary_hp >= 1,000,000 AND N_bright_split_hp >= 1,000,000.
REPRODUCIBLE-PERPIXEL-FLAT iff ALL:
  1. cov_split > 10 * max(cov_shift_med, sigma_cov) (muse_lmcflatpix
     covariance gate) AND A_repro >= 2 * max_i(A_sh_i) (muse_bulgeflatpix
     amplitude gate) AND A_repro >= 1e-3 (materiality floor);
  2. >=12 of 16 tiles have cov_band > 0 AND median tile A_repro > 0;
  3. r_split > 5/sqrt(N_split_hp);
  4. A_repro_b >= 0.5 * A_repro AND r_brightcorr >= 0.5.
Classification flags (descriptive, passing groups): COMMON-GEOMETRY
if r_xdet >= 0.5; FILTER-COMMON if r_xfilt >= 0.5; SYMMETRIC if
r_rot >= 0.5. Everything else is a measured amplitude/limit:
A_pix with shift floors, A_repro (or floor sqrt(max(cov_shift_med,
sigma_cov)) when cov <= 0) as per-group sensitivity. Gate counts at
each gate reported. Sensitivity statement template: "the per-pixel
reproducibility floor per group is sqrt(max(cov_shift_med,
sigma_cov)) (quoted per group); the smallest reproducible per-pixel
RMS this sample can pass is max(1e-3, 2*max A_sh_i); the planted
0.01-RMS pattern recovery corr/ratio is quoted as the estimator
sensitivity check. Single night: pointing-split reproducibility only;
no epoch test exists for program 1061."

## Machine discipline (frozen)
kurn only, NO Mac compute (scripts authored in the synced tree and
copied to kurn; every execution — including pilots, figures and the
validator — runs on kurn; only reading/viewing of copied-back figures
and tables on the Mac). 1 computing worker. Gates: start a worker
only while 1-min load < 40; NEVER start at load >= 48 (launcher
refuses >= 40). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1 in
shell AND at top of every script before numpy import. No process
above ~100% CPU per core; no process above ~20 GB. Range reads only;
no frame/catalogue retained. Retained footprint in
work/muse_1061flatpix/ <= 2 GB (stride-4 intermediates deleted after
analysis; crops/tables only retained long-term). Own folders only:
code/muse_1061flatpix/, work/muse_1061flatpix/,
skydex/muse_1061flatpix/. No git/PR/publishing by this agent.

## Deliverables (frozen)
Scripts in code/muse_1061flatpix/ (00_pilot, flatlib, l3io copy,
01_manifest, 02_measure, 03_analyze, 04_planted, 05_pixelcheck,
06_figs, 07_make_entry, run_all.sh, run_gated.sh); outputs in
work/muse_1061flatpix/; PNG figures <=150 KB each, VIEWED by this
agent via copies read on the Mac before finishing (viewing is not
compute); HANDOFF.md in work/muse_1061flatpix/ updated per stage.
Draft Skydex entry in skydex/muse_1061flatpix/<slug>/ with claim:,
reproduce: naming EVERY staged file, images.figure (viewer figure);
staging <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image, enforced by the stage script with an if-grep-then-exit
leftover-path test (never `! grep` under set -e), proved with a
planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy on kurn,
exit 0; tables concatenated with ### headers. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao
and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao,
Anna Cao and Alex Cao, with the analysis carried out by Muse Ember
1.1 (AI agent) on the public products". Progress line(s) appended to
progress-muse.md on kurn at major stages (own lines only). Claim
wording: the word null never appears in a title; measurement/limits
draft. No git/PR by this agent.

## Amendment log
None at freeze. Later amendments will be dated here with reason and a
statement of what had been seen, before any gate value changes.

### Amendment P1 (2026-12-14T19:02Z, mechanics fix to 04_planted.py only; NO gate/sample/value change)
Seen: first planted run printed corr_raw=0.0001 with RMS ratio 1.007
(PLANTED_FAIL by the script's own unpacking). Diagnosis by static
reading (no new compute): FL.cov_stats returns (cov, r, var_e, var_l,
n); 04_planted.py unpacked corr_raw/corr_H8 from the FIRST return
(covariance, ~1e-4 at these amplitudes) instead of the second
(correlation). The differential RMS ratio 1.007 already indicated the
plant entered identically; implied corr ~= cov/(rmsD*rmsP) ~= 0.99.
Fix: unpack r correctly in 04_planted.py (2 lines) and rerun that
script only. 02_measure/03_analyze/05_pixelcheck unpack cov_stats
correctly (verified by reading) and are unaffected. No frozen
threshold, sample, mask, stack or verdict value changes; the rerun
planted result supersedes the mis-unpacked printout, and both are
recorded in HANDOFF.md.
