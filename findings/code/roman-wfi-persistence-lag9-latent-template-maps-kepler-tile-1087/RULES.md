# Persistence lag-9 latent TEMPLATE map, Kepler tile program 1087 — frozen rules
Status: FROZEN 2026-12-14 on kurn, after 00_audit.py (headers/keys only) and
BEFORE any lag-9 successor-image pixel stamp is read or stacked. Audit
outcome filled in below from pair_audit_lag9.csv; 01_select onward run only
after this freeze.
Design inputs only up to freeze: the prior bracket catalogue table and quadruple
list (work/muse_keppersistence/targets.csv, quads.csv, read-only), the lag-1,
lag-2/lag-3, lag-4, lag-5, lag-6, lag-7 and lag-8 template-map tasks' frozen
geometry and quoted summary numbers (read-only on kurn), the skydex_repo
finding list, PLAN_BACKGROUND.md, and the header/keys-only geometry audit of
this task (code/muse_lag9mapskep/00_audit.py, output
work/muse_lag9mapskep/pair_audit_lag9.csv).
No lag-9 stamp statistic of any target in this task has been looked at at freeze.

## Novelty / dedup (done first on kurn, to be re-verified at freeze)
- muse_keppersistencemap (lag-1 Kepler maps): lag>=2 templates not checked.
- muse_lag2mapskep (lag-2/lag-3), muse_lag4mapskep (lag-4),
  muse_lag5mapskep (lag-5), muse_lag6mapskep (lag-6), muse_lag7mapskep
  (lag-7), muse_lag8mapskep (lag-8): each that lag only. Verified on kurn
  at freeze: muse_lag8mapskep's entry Left out states "any lag beyond 8"
  (its HANDOFF/RULES likewise lag-8-scoped, audit 14/16 with A4/A15
  failures); muse_lag7mapskep is complete on kurn (summary_lag7.json
  present, pooled primary mean A02 -17.6 +/- 30.3 nJy, median-stack
  4.1 nJy per its HANDOFF).
- muse_keppersistence (PR1408): aperture brackets at lags 1-3 for 1087; no 2D
  stacked template map at any lag, and no lag-9 bracket.
- Other-program lag-9 products (e.g. deep-fields lag4maps covering lags 4-9
  for 1049/1062/1084, if present): disjoint programs; not a 1087 Kepler-tile
  lag-9 map. Verify on kurn at freeze.
- First check on kurn: no code/muse_lag9*, work/muse_lag9* or
  skydex/muse_lag9* folders existed, and no lag-9 Kepler template-map product
  was found (entry id
  roman-wfi-persistence-lag9-latent-template-maps-kepler-tile-1087 absent).
  STOP-AND-REPORT if such a product is found at freeze.
- Own folders code/work/skydex muse_lag9mapskep: created for this task only.

## Lag-9 successor geometry (definition frozen before stamps)
Lag 9 means NINE exposures after the predecessor on the SAME detector:
succ9 = the exposure at E-index pred+9 in the sorted 1087 exposure sequence
(work/transients/followup/CT1_third_roman_visits.csv by mjd_mid). Since each
prior quadruple is four consecutive exposures (pred..pred+3), pred+4..pred+7
is the next consecutive quadruple block, pred+8..pred+11 the block after
that, and succ9 (pred+9) is the SECOND exposure of that third block.
Equivalently, succ9 is the sixth exposure after the predecessor quadruple
end (pred+3). Rows of quads.csv are sampled quadruples spaced ~64 exposures
apart; the pred+4..pred+11 consecutive blocks need not be listed quads.

Alternatives audited in 00_audit.py (headers/keys only, before freeze):
- (Used) E-index pred+9 on the same detector, as defined above.
- (REJECTED) The next quadruple IN quads.csv sharing the same six-detector
  block (quad index +3, because blocks rotate 1-6/7-12/13-18): 192-204
  exposures later, elapsed hours to days. That is not a lag-9 (nine-exposure)
  successor by any exposure-count definition, so it is NOT used. (Same
  rejected alternative as in the lag-4/5/6/7/8 audits.)
- (REJECTED) Counting within the predecessor quadruple vocabulary (e.g.
  pred, succ1, succ2, succ3 are only lags 1-3; a "lag 9" inside one
  quadruple does not exist). Lag 9 necessarily crosses into the later
  consecutive quadruple blocks, which is exactly pred+9 above.
- (REJECTED, as in the lag-5/6/7/8 audits) Re-zeroing the lag count at the
  quadruple end (pred+3): the ninth exposure after the quadruple end would
  be pred+12 (lag 12 in the pred ladder). Recorded in the audit
  (alt_rezero_*), not used.
- (REJECTED, as in the lag-5/6/7/8 audits) Inclusive counting with pred as
  the first exposure: "lag 9" inclusive would be pred+8, which is exactly
  the lag-8 product's succ8. Recorded in the audit (alt_inclusive_*), not used.

## Geometry audit first (frozen outcome, headers/keys only)
Audit: 00_audit.py run on kurn before this freeze, on the 1087 exposure
sequence (988 exposures) and data/index/keys.tsv. Pass rule (identical in
form to lag-4/5/6/7/8 audits): same filter F146, exptime within 2% of
predecessor, every step gap pred->succ1->...->succ9 in (0,15) min,
cumulative pred->succ9 pointing shift >60 arcsec, L2 present for every
detector in the sampled block.
Result (00_audit.py on kurn, log work/muse_lag9mapskep/00_audit.log):
14/16 quadruples PASS (A0,A1,A2,A3,A5,A6,A7,A8,A9,A10,A11,A12,A13,A14);
dt9 range 13.09-31.82 min; cumulative shift range 2857-22799 arcsec;
all-18-detector L2 presence 18/18 in all 14 passing succ9 exposures,
sampled-block presence 6/6. Alternatives recorded: same-block quadruple
E-index diff 192-204 (elapsed 5.03-586.10 h); rezero pred+12 elapsed
17.84-48.41 min, all-steps-<15 true for 14 of the 15 rows where pred+12
exists, false for A4; inclusive pred+8 is the lag-8 succ8.
Amendment (audit-driven, before any lag-9 stamp): quadruple A4 fails
because its succ7->succ8 step gap is 24.60 min (>=15 min; its total dt9
would be 41.25 min), and quadruple A15 fails because its predecessor is
at E-index 982 of 988 and no pred+9 exists (the same structural horizon
gap as at lags 6, 7 and 8, one rung further); only passing quadruples
enter, so the headline sample is the identical target selection
restricted to passing quadruples, stated in the entry with counts. No
relaxation of the frozen <15 min step rule is made for A4; admitting it
would change the elapsed-time definition relative to lags 1-8 and is
explicitly not done. Valid lag-9 pairs DO exist (14 quads), so no
scoped-stop is triggered.

## Pairs (frozen)
- LAG 9 pairs: pred -> succ9 (ninth following exposure on the same detector,
  E index +9), for all audited quadruples above. Step gaps <15 min each;
  cumulative separated pointing >60 arcsec.
- Detector blocks rotate in sixes by quad (wfi01-06, wfi07-12, wfi13-18) as
  in the lag-1..8 map tasks; all 18 detectors incl. wfi06 sampled, each in
  4-5 passing quads (A4 removal reduces the wfi07-12 block by one quad, as
  at lag 8). F146 only. Lags 1-8 NOT re-measured here (quoted).
- Successor detector-images = 6 x (audit-passing quadruples) (84 if 14/16 pass).

## Targets (frozen; identical sample to the lag-1..8 map tasks)
- Rows of work/muse_keppersistence/targets.csv (read-only) with
  contam1 == False, exactly as muse_keppersistencemap/01_select.py:
  PRIMARY saturated (image_flags bit 2) 15 <= AB_kron < 17 (1416);
  BRIGHT slice saturated AB_kron < 15 (465, secondary, never pooled);
  NULLPOP not saturated 19 <= AB_kron < 21 capped 30/detector by seeded
  shuffle (seed 20261214, detector order; 540). Total 2421 target rows
  before the audit restriction; rows in audit-failing quadruples are
  excluded by 01_select.py before any stamp, giving the frozen headline
  sample stated in the entry (succ_exp = succ9_exp from the audit; pred
  pixel, kron, AB, sat, det identical). No target enters because of its
  lag-9 successor pixels.
- Contamination flags carried/computed per row BEFORE stamps, from Level-4
  catalogues only (prior flux test: aper04 > 0.005*pred_kron AND
  aper04 > 10*aper04_err): contam_mid1 and contam_mid2 from the design
  table (source within 3 px of the pred pixel in succ1/succ2: intermediate
  illumination that can refresh a lag-9 latent); contam_mid3 (succ3
  catalogue, 3 px); contam_mid4 (succ4 catalogue, 3 px, from audit
  succ4_exp); contam_mid5 (succ5, 3 px); contam_mid6 (succ6, 3 px);
  contam_mid7 (succ7, 3 px); contam_mid8 (succ8, 3 px, from audit
  succ8_exp); contam9_direct (succ9 catalogue, 2.5 px: direct sky source
  at the pred pixel in the lag-9 image).
- CLEAN diagnostic subset (predeclared, pooled primary only, in addition to
  the headline identical-sample groups): primary rows with
  contam_mid1 == contam_mid2 == contam_mid3 == contam_mid4 == contam_mid5 ==
  contam_mid6 == contam_mid7 == contam_mid8 == contam9_direct == False.
  Headline groups always use the identical full sample so lags 1..9 are
  directly comparable.

## Stamp measurement (frozen, identical to muse_keppersistencemap)
L2 *_cal.asdf data+dq read by HTTP range requests via calio; nJy/pixel =
conversion * pixel_area. Nothing written to disk. For each target and for two
shifted controls at (+37,-29) and (-29,+41) px in the SAME successor image:
- stamp = 41x41 px centred at (floor(x+0.5), floor(y+0.5)) in detector
  coordinates (integer centre; sub-pixel rounding disclosed);
- sky = median of stamp pixels with 16 <= r < 20.5 px, excluding dq!=0 and
  non-finite pixels; stamp -= sky; units nJy/pixel;
- dq!=0 pixels are set NaN;
- a stamp is INVALID if it crosses the image edge, if fewer than 100
  sky-ring pixels are usable, if any pixel within r<=3 px of centre is
  NaN/non-finite, or if >20% of stamp pixels are NaN. Centre and each
  control judged independently.
stamps_lib.py copied unchanged (HALF=20, RING, AP02 r<=1.818, AP04 r<=3.636).
Raw stamps retained in work/ (not staged).

## Stacking and amplitudes (frozen, identical to lag-1..8 map tasks)
For lag 9, for each group (overall per sample; per detector per sample; AB
sub-slices pooled; clean_pooled primary):
- signal_mean = nanmean(centre stamps) - nanmean(all valid control stamps)
  [HEADLINE estimator]
- signal_median = nanmedian(centre) - nanmedian(control) (diagnostic)
- A02 = sum of signal over pixels with centre distance <=1.818 px;
  A04 = r<=3.636 px; peak = max within r<=2 px; radial means in
  [0,1),[1,2),[2,3),[3,5),[5,8),[8,12),[12,20) px.
- Errors: bootstrap over targets (seed 20261214+group size as in the lag-1
  code, 200 resamples; a resampled target carries its valid control stamps),
  1-sigma on A02/A04 raw and kron-normalised.
- A group is MEASURED only if n_valid_centre>=15; otherwise listed as
  insufficient in the coverage table (counts, not amplitudes).
- Frozen detection rule: DETECTED iff A02 > 3*sigma_boot AND the
  control-only A02 is within 3*sigma_boot of zero (mean stack). Otherwise
  reported as a limit (A02 +/- sigma_boot).
- Headline per-detector amplitude = normalised A02 of the PRIMARY sample
  per detector; raw nJy A02 alongside.
- Lag ladder: the lag-9 pooled amplitudes are compared with the quoted
  lag-1 map numbers (mean A02 7.5+/-21.5 nJy, median-stack 23.5 nJy,
  primary), the quoted lag-2/lag-3 map numbers (mean -3.6+/-11.7 and
  20.5+/-14.7 nJy; median-stack 7.0 and 2.1 nJy), the quoted lag-4 map
  numbers (mean 28.7+/-15.5 nJy, median-stack 1.9 nJy), and the lag-5/6/7/8
  map numbers read at entry generation time from those tasks on kurn
  (read-only; lag-6 quoted fallback mean 42.2+/-44.6 nJy, median-stack
  1.4 nJy), and the quoted bracket DOMs. No lag-1..8 stamp is re-read here.

## Planted latent recovery (frozen, identical to lag-1..8 map tasks)
On the first 3 successor detector-images (sorted keys) of lag 9: empirical
stamps from the brightest isolated catalogue source in that successor image
itself (catxy cache built in 01_select for succ9 images, outer-ring sky
subtracted via extract(), DQ/non-finite filled 0 only inside the source
stamp before scaling; expected A02 from that filled stamp), scaled to
expected A02 of 10/20/40 nJy, planted at pixels with no catalogue source
within 30 px, DQ clean within r<=5 px, >30 px from edges, plants >=60 px
apart. Recovered with the same stamp code.
- FROZEN VERDICT: PASS iff median recovered/expected in [0.80,1.25] AND
  stack ratio recorded (both reported as run).
- Supplementary bright set (0.001/0.003/0.01/0.03 of source A02, 4 per
  image) reported separately.

## Controls (frozen)
- Two shifted controls per target in the same successor image (above);
  control-only stack A02 tabulated per group and used in the detection rule.
  Null population (unsaturated AB19-21) measured identically. Clean_pooled
  diagnostic (above) guards intermediate/direct catalogue contamination. No
  new target selection on successor pixels.

## Figures (frozen plan)
Fig1 maps (lag-9 row): pooled primary mean (headline), pooled primary
median (diagnostic), pooled null median, pooled bright median; common
scale set by the pooled primary median map (mean panel saturates under
single-stamp outliers, captioned). Fig2: per-detector lag-9 primary A02
(raw, mean stack with bootstrap errors and median-stack markers) and
normalised primary A02. Fig3: pooled radial profiles (primary/bright/null
median-stack profiles, primary mean profile) with the quoted lag-1..8
primary median profiles as reference curves read from those tasks' median
map files, each included only if present on kurn at figure time (otherwise
omitted and stated).

## Scope limits stated in advance
1087 F146 28.46223 s only; lag 9 only (lags 1-8 quoted); separated pointing
only (cumulative shift >60 arcsec); detector-block sampling rotation
confounds per-detector groups with quad/date (4-5 passing quads per
detector); integer-centre rounding blurs template by
<0.5 px; predecessor peak fluence not measured (saturation flag + kron AB);
elapsed-time versus exposure-count separation is weak in the lag ladder;
intermediate-exposure refresh is flagged only above the prior catalogue
flux cut within 3 px; the +3-quadruple same-block successor (192-204
exposures later) is explicitly NOT the lag-9 successor measured here;
quadruples A4 (step-8 gap 24.60 min) and A15 (no pred+9 in the
988-exposure sequence) are excluded by the frozen audit pass rule.

## Machine / deliverables
1 worker, gate: wait while 1-min load >=40 before each compute step, never
start at >=48; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads =1
set before numpy import (in every script and the launcher). Own folders
only on kurn: code/muse_lag9mapskep, work/muse_lag9mapskep,
skydex/muse_lag9mapskep. NO Mac compute (Mac used only to transfer text
scripts/figures and view figures). No git/PR.
House credit EXACT: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by
"@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
Entry: claim:/reproduce:/images complete (every staged file named);
staging limits <=95 files, <4 MB total, <=500 KB per file, <=150 KB per
image; planted-bad-file staging test must trip; offline validator exit 0.
Amendments, if any, dated below with reasons.
