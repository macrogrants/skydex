# muse_m13flare RULES - frozen 2026-12-13 before any screening of this scope (date read from clock at freeze)

## Novelty audit (before this file)
- PR636 roman-commissioning-stellar-flare-candidates (code/flare/, work/flare/):
  Davenport matched-filter search of M13 1055 F146 date0 2026-10-02 (720 exp,
  dithered) + date1 2026-11-04/05 (728 exp, staring), LMC 1018, 1092.
  Frozen cuts require n_run>=3 at >=2.5 sigma (cuts.json n_run_min=3) and
  drop1>=25. Maximal runs of exactly 1 or 2 exposures are excluded there by
  construction (single-point spikes also suppressed in its prefilter).
- muse_lmcflares: same exactly-2 slice but LMC 1018 only. muse_flare: PFAC 1084
  deepvar only. muse_1007flare/1043flare/1061flare: other fields, different
  cadence/sample. muse_m13deepvar: paired-date periodic/trend variables, not
  1-2 exposure brightenings. No M13 1-2 exposure flare census exists on disk.
- DISJOINT SCOPE: maximal runs of exactly 1 or exactly 2 consecutive valid
  exposures at >=2.5 sigma in the M13 1055 F146 staring/dithered series
  (720+728 exposures, 18 detectors x 2 dates = 36 sets), same matrices and
  PR636 detrending. Run>=3 events are out of scope and deduped vs PR636.

## Machine rules
Own folders ONLY code/muse_m13flare/, work/muse_m13flare/, skydex/muse_m13flare/.
1 computing worker. Start a worker only while 1-min load <40; never start at
>=48. nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1 set before
numpy import in every script. No git/PRs/submissions. Read-only reuse:
work/m13/lc matrices, code/flare/flib.py+pix.py, code/exoplanet/tlib.py,
code/m13/pixlib.py+common.py, work/muse_gaiadr4m13/raw Gaia DR4 M13 cones.

## 1. Sample (frozen)
36 sets: wfi01..wfi18 x dates 0,1; F146 exposures from each set inf table
(720 date0 + 728 date1). Detrending identical to PR636: flib.detrend_set
"m13" (median norm, per-exposure common mode 5 mag bins x 4x4 cells,
date0 dither-median decorrelation, date1 none), detrend_rows, robust
per-star sigma, per-exposure noise scale sexp (bad_exp: sexp>2 or
common mode<-1%, already NaN in z/r).
Star quality F0 (frozen, as PR636): >=50% finite raw points, >=90% valid
of non-rejected exposures, median AB>=16.0, saturated fraction<=0.1,
reference position >=20px and <=4067px from edges.

## 2. Event definition (frozen screen; identical for real/inv/scr)
Run at 2.5 sigma: maximal run of consecutive valid exposures with z>=2.5,
gaps <=2.5x median cadence inside the run, nearest valid neighbours
(within 2.5 cadences) have z<2.5. Only runs of length L=1 or L=2 qualify.
Strength:
- L=2: min(z)>=5.0, max(z)>=8.0, max(r)>=0.04, min(r)>=0.015.
- L=1: z>=10.0, r>=0.06 (singles are the cosmic-ray background; stricter).
Per-exposure systematics floors (frozen, all event exposures):
- sexp_j <=1.5 (stricter than the pipeline bad_exp cut at 2.0);
- floor_z = r_j / (sigma_floor_mag * sexp_j) >=4.0 for L=2 points and
  >=5.0 for L=1 point, where sigma_floor_mag = median sigma_star of
  quality stars in the same set within +-0.5 mag of the candidate.
  (Protects against stars with underestimated own-sigma; recorded for all.)
Simultaneity: <3 other screen events (any star) with peak index within
+-2 exposures in the same set/mode.
Stage B (catalogue second way): ap02 detrended identically.
- L=2: min(zap)>=2.5 and 0.35<=mean(rap)/mean(r)<=2.5.
- L=1: zap>=4.0 and 0.35<=rap/r<=2.5.
Dedupe within search: maximal-run construction prevents overlap; keep
recorded neighbour status (edge/invalid/ok).

## 3. Controls (frozen)
- inverted: z->-z, r->-r (sexp unchanged).
- scrambled: one seeded exposure permutation per set
  (crc32("m13"+tag)), z/r columns permuted identically for all stars,
  sexp permuted likewise for the floor test. Preserves simultaneity,
  destroys runs.
Same screen+floor+simultaneity+StageB code path. Counts at each stage
reported real vs inv vs scr. No threshold tuning on real counts.

## 4. Injections (frozen)
Davenport template (flib.tmpl, exposure-averaged) into RAW psf+ap02 fluxes
of seeded quality stars (crc32("muse_m13flare"+tag)), through same
detrend_rows + screen (simultaneity waived for injected rows, StageB
applied). Grid A in {0.05,0.15,0.5}, t_half in {0.5,1,2} cadences,
200/set-cell on wfi01,wfi02,wfi03,wfi10 x dates 0,1 (8 sets, 14400 total).
Recovery reported per cell for L=1 and L=2 slices separately; injections
becoming run>=3 counted as PR636-domain out-of-scope, not recovered.

## 5. Pixel verification - PSF-growth vetting (frozen; CAPPED)
Cap: at most 24 real StageB passers pixel-vetted, ranked by max(z) desc
(tie: det,date,sid). Truncation reported; unknowns come only from vetted set.
Needed L2 cal exposures only, via code/flare/pix.py (range reads,
nthreads=1), deleted after use (nothing kept but stamps/tables).
For each event exposure vs nearest quiet baseline (|z|<1 within 20 exp,
same set, pixel-shifted excess image): PASS iff ALL, for every event exp:
 P1 pixel aperture r=3px fractional excess has catalogue sign, ratio to
    catalogue r_t in [0.5,2.0];
 P2 cosmic-ray / PSF-growth: on the positive excess image within r<=2.5px,
    brightest-pixel share <0.70 AND growth E(r<=3)/E(r<=1) >=1.20
    (single-pixel CR has growth ~1 and share ~1; a PSF spreads);
 P3 excess centroid (positive excess, r<=2.5) within 0.5px of catalogue
    star pixel position in that exposure;
 P4 baseline exposure shows no comparable excess (reference; recorded);
 P5 no other star >=8px away (within 14px) brightens by >=50% of the
    candidate pixel fractional excess in any event exposure.
DQ core counts (jump/sat/do-not-use) recorded, not gated.
Latent predecessor check (mandatory): same detector/pixel in the 1 and 2
preceding set exposures (L4 cats via code/m13/common ranged reads):
brightest psf_flux within 6px of the candidate pixel position in that
predecessor; est = 1.2e-4*F1 + 1.2e-4*0.19*F2 nJy vs peak catalogue excess
med*max(r). FAIL if est>=20% of excess. If a predecessor index is outside
the set (<0), latent = NOT_CHECKED and the event cannot be UNKNOWN.
No flare claim without pixel PASS + latent PASS.

## 6. Catalogue disposition (frozen; pixel-vetted finalists + StageB passers listed)
- Gaia DR4: read-only cone caches work/muse_gaiadr4m13/raw/gaia_source_m13.csv
  (source, PM-propagated to 2026.8 using ref_epoch) and vari_summary_m13.csv.
  Match <=2arcsec: DR4_VARI if any in_vari_* flag true (list them, incl.
  in_vari_flaring_star), else NO_DR4_VARI; no match NO_DR4_COUNTERPART.
  Cache missing for a position -> NOT_CHECKED with reason (cache covers
  r<=0.75deg of M13 centre; record distance from centre).
- SIMBAD TAP cone 5arcsec (canary: Vega 30arcsec must return rows, else
  NOT_CHECKED). HIT records main_id/otype, else NO_HIT.
- Skydex index match.py 5arcsec and 2arcsec.
- PR636 dedupe: flare_catalogue.csv (work/flare/results_v2/) position <2arcsec
  AND peak time within +-0.05d -> PR636 overlap, excluded from new claims
  (by construction run>=3, so expected zero; still recorded).
UNKNOWN-OBJECTS headline requires: screen+floor+StageB+pixel PASS+
latent PASS, Gaia NO_DR4_VARI or NO_DR4_COUNTERPART, SIMBAD NO_HIT,
Skydex no match <5arcsec, not PR636-deduped.

## 7. Draft rule (frozen)
Entry iff >=1 UNKNOWN (candidate entry) else scoped limits entry
(1- and 2-exposure brightening rates per star-hour, 95% Poisson upper
limits divided by per-cell injection efficiency where plateau>0).
Staging: <=95 files, <4MB total, <=500KB/file, <=150KB/image; planted
bad-path file must trip the leftover-path test; offline validator exit 0;
reproduce block names every staged file; claim: present; images.figure.
Credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
HANDOFF.md in work/muse_m13flare/ kept current. Agents make no git/PRs.

## Amendments
(none yet; dated amendments only for mechanics, never thresholds after
seeing survivors)

## Amendment 2026-12-13 (mechanics, after first summary run crashed)
05_summary.py globbed *_summary.json and picked up pixel_summary.json
(no nstar key), crashing before writing aggregate.json. Fixed to glob
wfi*_d*_summary.json only. No threshold, scope, or cap change; screen,
injection, pixel and catalogue products unaffected.

## Amendment 2026-12-13 #2 (mechanics, after viewing v1 stamps)
V1 pixel vetting used PIX.positions, which adds each star median catalogue
offset (dx,dy) to the affine prediction for every exposure. Viewing the v1
stamps showed dipole/ring residuals in several excess images from this
per-exposure misalignment on the dithered date. Fix (no threshold, cap, or
scope change): positions now use the per-exposure catalogue dx,dy for the
candidate row (affine plus dx[row,exp] instead of the median). Baseline DQ
core counts are now also recorded (diagnostic only, still not gated).
V1 products preserved as *_v1meddx.csv and figs_v1meddx/. Pixel, catalogue
and summary stages rerun; the corrected run is primary in the entry and any
verdict change is reported in HANDOFF.

## Amendment 2026-12-13 #3 (mechanics bug fix in catalogue stage)
04_catalogues gaia_match propagated Gaia positions with pmra/pmdec before
nan_to_num, but 5672 of 73466 cache rows have NaN pmra/pmdec, giving NaN
separations and NaN gaia_sep for every candidate (argmin returned a NaN
row). Fixed to propagate with NaN PM treated as zero and separations
nan_to_num to 1e9 before argmin. No match radius or disposition rule
changed. Catalogue stage rerun; corrected gaia_sep values reported in
dispositions.csv and HANDOFF.

## Amendment 2026-12-13 #4 (mechanics, revert of #2 alignment change)
Viewing the v2 (per-exposure dx,dy) stamps showed that per-exposure
catalogue centroids of these faint (AB 23-25.5) stars carry large
centroid jitter, producing dipole excesses that pass the positive-excess
metrics spuriously for 4 additional events. The median-offset positions
of code/flare/pix.py positions() are the PR636/lmcflares project standard
and were the implementation under which the frozen rules were first run.
Reverted to median-offset positions (baseline DQ recording retained);
thresholds unchanged. V2 products preserved as *_v2perexp.csv and
figs_v2perexp/ (11 pixel PASS) as a sensitivity note in HANDOFF; the
median-offset run (7 pixel PASS, rerun with the fixed Gaia stage) is
primary for the entry.
