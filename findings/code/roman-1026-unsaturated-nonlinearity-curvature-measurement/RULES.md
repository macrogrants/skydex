# RULES — muse_1026nonlin: unsaturated nonlinearity curvature, program 1026 only (single exposure)
Frozen 2026-12-14T15:09Z (kurn clock), BEFORE any Gaia-predicted residual, binned
residual median, or curvature statistic for this task was computed.
Seen before freezing: AGENTS_COMMON.md and PLAN_BACKGROUND.md (kurn copies);
progress.md tail; muse_nonlindeep RULES/HANDOFF (incl. Amendments A1 regressor-side
anchor, A2 truncation domain, A3 colour/anchor/exposure attribution, A4 linear
faint-end diagnostic); muse_kepnonlin RULES/HANDOFF (incl. A1 bins by predicted mag,
A5 faint measured-mag slice fit invalid, A6 clipped slope, A7 permuting the predicted
flux is mechanically invalid — permute the residual instead, A4 unit-size precedent);
muse_1043nonlin RULES (slope-fixed-at-1 calibration form, its A1b measurability form)
and muse_1007nonlin RULES (incl. A1: bright unsaturated cells may be almost absent, so
within-baseline curvature must be interpreted as such, never as bright-end
extrapolation); muse_1026brightflux RULES/HANDOFF/code (read-only prior: SAME single
1026 exposure, SATURATED flux-recovery regime — disjoint from here, see Dedup);
our own 00_audit.py output ONLY (schema/columns, row counts, catalogue measured-mag
bin counts, image_flags bit fractions by measured-mag bin, Gaia cone G-bin counts,
exposure inventory). No residual, no predicted mag, no fitted quantity (other than
counts) for this task was computed before this freeze. Any later change = dated
amendment stating what had been seen.

## Dedup (checked 2026-12-14 before freezing; stop-and-report if wrong)
- Yours is program 1026 ONLY, its single exposure (below). muse_nonlindeep = deep
  fields 1049/1062/1084; muse_kepnonlin = 1087 Kepler tile F146; muse_bulgenonlin =
  bulge 1054; muse_1007nonlin = 1007; muse_1043nonlin = 1043; muse_m13nonlin = M13;
  muse_eclipticnonlin = 1020/1083 ecliptic. None covers 1026.
- muse_1026brightflux (same exposure): SATURATED L2 aperture flux recovery / loss of
  G<13 and mid-band stars vs Gaia prediction (pixel level). This task = the
  UNSATURATED catalogue regime only: bit-2-clear catalogue psf_flux detections vs a
  Gaia prediction, as a flux/magnitude curve. Saturated tier is counted/tabled,
  never modelled here. Its catalogue and Gaia cone are reused read-only as INPUTS
  (provenance stated); its saturated results are NOT reused as results here.
- Other 1026 siblings (varnative, cosmic, hotpixels, persistence, skyflat,
  readnoise, bf, psfspatial, flare, nss, orphan, widebin, gaia-dr4-pm/var):
  none measures catalogue photometric residual vs Gaia as a function of flux.
  Proceeding; stop-if-duplicate NOT triggered.

## Resource / load gate (brief, binding)
kurn only, NO Mac compute (scripts authored in the synced tree, scp'd to kurn,
every execution on kurn; only figure viewing on the Mac). 1 computing worker.
Gates: wait while 1-min load >= 40; never start >= 48. nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR threads=1 in os.environ before numpy import and in the
shell. Own folders only: code/muse_1026nonlin/, work/muse_1026nonlin/,
skydex/muse_1026nonlin/. No git/PRs/publishing. Other agents' files are read-only
inputs, never edited. No new downloads, no external queries in the primary path
(on-disk catalogue + Gaia cone only).

## Exposure (frozen fact from audit / exposures index)
Program 1026 = exactly ONE exposure in data/index/exposures_1026.csv:
r0102601001001001001_0001, F146, exptime 101.19905 s, start
2026-10-23T04:04:00.853 UTC, 18 detectors. Consequences stated wherever relevant:
(a) epoch controls are NOT feasible (no second epoch) — this is stated in the
entry, not silently dropped; (b) the unit is a single detection (below);
(c) cross-sectional (per-star, within this one exposure) differential logR vs
predicted flux IS feasible and is the headline design.

## Inputs (frozen, read-only)
- Roman catalogue: work/muse_1026brightflux/results/catalogue_1026.parquet
  (160795 rows; columns ra_psf, dec_psf, x_psf, y_psf, psf_flux(+err),
  aper08_flux, aper16_flux, sharpness, image_flags, warning_flags, is_extended,
  det; NO psf_flags / nn_distance columns — see cuts). Built by that agent from
  the L4 catalogue of this exposure; provenance stated, no re-download.
- Gaia DR4 cone: work/muse_1026brightflux/results/gaia_dr4_cone080.csv
  (39672 rows, G<20) joined to gaia_matched.csv same agent for propagated
  positions ra_p/dec_p (PM-propagated by that agent to the 2026 epoch),
  bp_rp, phot_variable_flag, nn1_sep (nearest other cone source). This task does
  its OWN catalogue<->Gaia matching (KD-tree, below); the sibling cat_* match
  columns are NOT used (they cover only its B/M/C subsample of 6464 sources).
- Exposures: data/index/exposures_1026.csv (1 row, above).

## Sample (frozen)
Own matching (build step, before any residual): propagated Gaia positions
(ra_p, dec_p) matched to catalogue (ra_psf, dec_psf) by nearest neighbour in a
local tangent plane; sep_arcsec recorded for the nearest catalogue row per Gaia
source, and the nearest Gaia source per catalogue row. If >1 catalogue row lies
within the cut for one Gaia source, the nearest is kept and duplicates counted.
Detection level (catalogue row), ALL of:
- psf_flux > 0 finite; psf_flux/psf_flux_err > 20; finite ra_psf/dec_psf
- is_extended == False; 0.4 <= sharpness <= 1.3; 20 <= x_psf,y_psf <= 4060
- nn_cat_arcsec > 1.0 (nearest other catalogue row, computed here per all rows)
- NO warning_flags cut and NO OTHER_BAD_PIXEL (bit 30) cut (AGENTS_COMMON
  lesson; fractions reported). psf_flags does not exist in this catalogue
  (stated; not invented).
Match level (Gaia hygiene): sep_arcsec <= 0.10 (primary); finite G, bp_rp;
-0.5 <= bp_rp <= 3.5; isolation: no other Gaia cone source (finite bp_rp pool)
within 2.5 arcsec of this Gaia propagated position (computed here; the sibling
nn1_sep/isolated columns cover a different pool and are not substituted);
headline additionally phot_variable_flag != "VARIABLE" (counted, kept in a
sensitivity count).
Unit (frozen): (source_id, det) single detection — exactly one catalogue row per
unit by the matching rule above (n_det = 1 by construction in a single exposure;
stated, not a >=2 rule as in multi-epoch siblings). mag_obs =
31.4 - 2.5*log10(psf_flux). mag_obs is NOT cut for the calibration (anchor is
regressor-side, below); headline fits are domain-restricted on mag_pred (below).
Saturation tiers: satbit = (image_flags & 2) != 0 (bit 1 = SATURATED per
t2lib DQ table; also reported verbatim as a flag fraction — the 1043 sibling
notes the naming is disputed in one prior, so no physical claim rests on the
name). nonlinbit = (image_flags & 65536) != 0 (audit fraction 0.000 in every
measured-mag bin; cut applied, effect reported). HEADLINE units require
satbit == 0 AND nonlinbit == 0; units failing are tier-counted per mag_pred bin
after calibration and per mag_obs bin before it, never modelled here.

## Gaia calibration (frozen; slope fixed at 1 — 1043 form)
Per filter (only F146 exists), fit on ANCHOR units only: G in [17.0, 20.0]
(regressor-side restriction; NO selection on mag_obs — nonlindeep A1 /
kepnonlin A5 lesson), satbit==0, nonlinbit==0, all detection/match cuts above,
bp_rp in [-0.5, 3.5]:
  (mag_obs - G) = a + b*bp_rp + c2*bp_rp^2
iterative 3.5-sigma clipping (sigma=1.4826*MAD), 4 iterations, equal weight per
unit. mag_pred = G + a + b*bp_rp + c2*bp_rp^2 for every unit.
Residual r = mag_obs - mag_pred (r>0 = observed fainter than prediction =
flux suppression). logR = log10(F_obs/F_pred) = -0.4*r.
Report: a,b,c2,n,clipped n, anchor RMS/MAD, bp_rp range; sanity comparison with
the published brightflux control coefficients (cross-check only, not a gate).
Anchor rationale (audit counts only): bit-2 fraction is 1.000 at measured mag
<18, 0.393 at [18,19), 0.026 at [19,20), so bit-2-clear units exist almost only
at the faint end of this G<20 cone; the anchor IS most of the headline sample.
Interpretation consequence frozen here (1007 A1 lesson): q below measures
departure from linearity of the Gaia-to-Roman relation WITHIN the clean
unsaturated baseline actually populated; bright-end (saturated-tier) curvature
is reported as a sensitivity limit from the tier counts, never extrapolated.

## Estimators (frozen)
Bins by PREDICTED mag (kepnonlin A1), edges [13,14),[14,15),[15,16),[16,17),
[17,18),[18,19),[19,20),[20,21); reference bin [19,20).
Fit domain (frozen, audit-motivated): 18.0 <= mag_pred < 21.0.
- Binned medians of r and of logR per bin pooled and per (det): median,
  MAD-based SE=1.4826*MAD/sqrt(n), n. DIFFERENTIAL headline (cross-sectional,
  feasible in one exposure): dlogR(det,bin) = median logR(det,bin) -
  median logR(det,[19,20)); pooled likewise. d_med in mag units = -2.5*dlogR.
- Quadratic OLS with det intercepts (pooled): r = alpha_det + beta*x + q*x^2,
  x = mag_pred - 19.5. Per (det): own alpha,beta,q. q>0 with r rising
  brightward = suppression. Also pooled slope form from kepnonlin reported as
  secondary: logR = alpha_det - k*xF, xF = F_pred/F_pred(mag_pred=19.5).
- Amplitude A = median r[18,19) - median r[19,20) (both in domain).
- Saturation tiers: per mag_pred bin, counts of all sep<=0.10 units by
  satbit==0 vs >0, before the headline cut.
- A4-style diagnostic (labelled diagnostic, no new claim): LINEAR r(mag_pred)
  fit (det intercepts) on faint units mag_pred in [19,21); excess = median
  observed-minus-predicted r in mag_pred[18,19); SE from 200 bootstrap
  resamples refitting the faint line and resampling the bright cells.
Measurable cell (frozen): (det) n_units>=100 AND >=2 domain bins with n>=10 AND
(p90-p10 of mag_pred)>=1.0 mag (1043 A1b form). Pooled: n>=200 AND >=2 bins n>=10.

## Detection rule (frozen; a cell shows an unsaturated curvature SIGNAL iff ALL)
- |q| > 3*(scramble SD) and |q| > 99th pct of |q_scramble| (C1: 200
  permutations of r within the group; pooled: within det strata, seeds
  1026000..1026199);
- split-half by (source_id>>7)&1: q same sign both halves;
- cubic-colour refit (add (bp_rp)^3 to anchor calibration): q same sign and
  within factor 0.5-2.0 of primary q.
INTERPRETATION GUARD (pre-stated; kepnonlin C3 / nonlindeep A3 / 1007):
attributed to DETECTOR nonlinearity only if additionally (i) colour-tercile q
(C3b) all share the pooled sign, and (ii) anchor-only q (C8) is < 0.5*|q_pooled|.
Otherwise reported as residual-relation (Gaia-to-Roman SED/transform) curvature,
NOT detector nonlinearity. If no cell passes, entry reports q/A/dlogR as a
limits measurement with scramble sensitivities. No per-star claims.

## Controls (frozen, all reported beside real)
- C1 Permutation (binding null): permute r within group (pooled: within det),
  200 reps; q and pooled-k distributions. (Permuting r itself — the valid form;
  shuffling F_pred is mechanically invalid, kepnonlin A7, not used.)
- C2 Split-half stars by (source_id>>7)&1: q per half.
- C3 Colour: (a) cubic-colour anchor refit, q recomputed; (b) q per bp_rp
  tercile (pooled, det intercepts) — THE colour-split caveat: a transform/SED
  origin predicts different curvature by colour, counts-nonlinearity the same.
- C4 Anchor sensitivity: anchor G in [18.0,20.0] refit; q and A recomputed.
- C5 Separation hygiene: primary sep<=0.10; sensitivity sep<=0.05 (anchor
  refit); loose sample sep in (0.10,0.50] q reported (signal only there =
  mismatch artefact). Median sep by mag_pred bin reported.
- C6 Isolation sensitivity: drop the 2.5 arcsec Gaia isolation; q recomputed.
- C7 Planted validation (through the identical fit path): add
  Delta r = +0.08*((19.5-mag_pred)/1.5)^2 for mag_pred<19.5 (0 otherwise) to
  every headline unit r in domain; rerun pooled q. q_plant_fit = q fitted to
  Delta alone on the same mag_pred distribution/design. PASS iff
  |(q_planted-q_real)-q_plant_fit| <= 0.25*|q_plant_fit|. Also Delta=0 refit
  must return q_real exactly (arithmetic control), and negative-sign plant
  reported likewise.
- C8 Anchor self-null: q fit on anchor units only (G in [17,20], domain).
- C9 Epoch stability: NOT FEASIBLE — single exposure (stated in entry and
  HANDOFF; no epoch claim made). Replacement replication (labelled as such,
  not an epoch control): C9b detector-parity split (even/odd det pooled q sign).
- C10 Aperture second estimator: repeat calibration+q using aper08_flux in
  place of psf_flux (same anchor procedure). Agreement reported.
- C11 Exposure-time sanity (descriptive): the single exptime 101.19905 s listed
  beside q; no pooling across exptimes exists to claim.

## Deliverables (measurement entry, no candidate claims)
- work/muse_1026nonlin/: RULES.md, HANDOFF.md, audit.txt, build_log.txt,
  units.parquet (primary headline units), calibration.csv, bins_pooled.csv,
  bins_perdet.csv, tiers.csv, curvature_pooled.csv, curvature_perdet.csv,
  controls.csv, planted.csv, bright_excess_diag.csv, summary_numbers.txt,
  figures (<=150 KB each).
- Skydex draft skydex/muse_1026nonlin/<id>/ (id:
  roman-1026-unsaturated-nonlinearity-curvature-measurement), claim_type
  measurement, viewer figure, images.figure set, claim: and reproduce:
  (files naming EVERY staged file) complete, batch_count = number of
  measurable (det) cells (>=2), short_description <=120 chars.
  House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao";
  found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
  measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
  by Muse Ember 1.1 (AI agent) on the public products".
  Staging script enforces <=95 files, <4 MB total, <=500 KB/file, <=150 KB/
  image, with the if-grep-then-exit leftover-path test proven by a planted bad
  file in a scratch dry run; offline validator exit 0. No git/PR.
  Figures viewed by the agent before finalising.

## Limits / not checked (stated in entry)
Single exposure, single filter F146, single exptime 101.19905 s: epoch-stability
and exptime-scaling controls NOT feasible (stated, with detector-parity split as
labelled replacement, not a substitute). Gaia cone G<20 only (no fainter anchor;
anchor G>=17 is the faintest available clean baseline). Bit-2-clear population
exists almost only at measured mag >~18.5 (audit), so the measurable curvature
is within-baseline, differential to the [19,20) reference; bright-end curvature
below mag_pred~18 is saturation-tier territory (brightflux entry covers the
saturated loss at L2; here it is tier counts only, never extrapolated).
Catalogue has no psf_flags/nn_distance columns (own NN computed; stated).
Gaia mean-flux variability scatter between Gaia and Roman epochs (VARIABLE flag
excluded from headline, counted); bp_rp polynomial is an empirical SED proxy
(C3 guards, colour-split caveat carried into attribution); catalogue psf_flux
is the L4 pipeline product (pipeline estimator bias vs brightness
indistinguishable from detector gain here — stated plainly); pixel level not
used (catalogue measurement only, stated); no latent test (no source claimed);
no external queries.

## Amendments
### Amendment A-mech1 — 2026-12-14 (mechanics only, before any residual)
01_build.py crashed building a KD-tree over all catalogue rows because some
rows have non-finite ra_psf/dec_psf (ValueError, no output written, no residual
seen). Fix: the neighbour tree is built over finite-position rows only (count
logged), a finite-position cut (already in the frozen detection cuts) is applied
in the cut chain, and matched indices are mapped back through the finite subset.
No definition, threshold or estimator changed.

### Amendment A-mech2 — 2026-12-14 (mechanics fix after first measure run; rerun required)
What was seen: 01_build.py's duplicate-keeping mask also kept sep>0.5 rows in
units_all.parquet (build log "matched units 39626" despite only 5035 Gaia rows
having a catalogue row within 0.5 arcsec). Every downstream use (headline,
tiers, loose sample, C6) filters sep<=0.10 or sep in (0.10,0.50], so the
headline sample is unaffected in construction, but the retained pool and log
were misleading. Fix: keep only sep<=0.5 rows, one per catalogue row; rerun
01->04 and require the headline numbers to reproduce before staging. Also
recorded from that first run (no threshold changed): all 1312 headline units
have G in [18.11,20.00] and sep<=0.021 arcsec, so the C4 anchor-G[18,20]
sensitivity and the C5 sep<=0.05 sensitivity are degenerate (identical sets);
the entry/tables must say so rather than presenting them as independent checks.
