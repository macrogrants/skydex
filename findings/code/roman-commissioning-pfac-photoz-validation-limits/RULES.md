# muse_photoz frozen rules — written 2026-12-12, BEFORE any colour estimator was fit

## Boundary against neighbouring searches (read before unblinding)
- Distinct from the paused highz dropout search (PR 627, z=7-8 candidates in PFAC/EDFS;
  `work/highz/HANDOFF.md`): this product makes **no z>5 claim and does not re-claim any
  PR 627 object**. PR 627 objects are used only as a positional cross-check flag for
  outliers (read-only).
- Distinct from wave-1 muse_grism (PR 726, dispersed-light spectroscopy): this search uses
  **direct-image colours only**, no grism/prism spectra.
- Following `work/highz/HANDOFF.md` section 2: the DESI PFAC field list there (155
  non-stellar zwarn=0 objects, 139 at 0.05<z<0.48, one at z=1.6798) is the validation
  source. Its on-disk file is `work/highz/spec/field_redshifts_desi.csv` (206 rows incl.
  STAR/QSO; provenance log `work/highz/spec/field_redshifts_log.txt`, built by
  `code/highz/41_field_redshifts.py` from a NOIRLab Data Lab box query, cone cut locally).
  No outside query is needed or used for validation.

## What had been seen before this file was frozen
- AGENTS_COMMON.md, progress.md sections 2/3/7, progress-muse.md (wave-1 grism control
  facts), `work/highz/HANDOFF.md`, `work/muse_grism/HANDOFF.md` and `RULES.md`.
- Inventory counts only (no estimator fit, no colour distances, no outliers looked at):
  the four master parts `work/highz/master/1084_{0..3}.parquet` hold 823632/819067/
  837748/805341 rows; finite f2_f087 rows per part ~94-96k; the wave-1 DESI control list
  `work/muse_grism/spec/objects_desi.csv` has 131 rows (z 0.061-0.495, m_f158
  18.37-22.66, single-visit sources.parquet photometry). A positional inventory match of
  DESI GALAXY zwarn=0 (152 objects) to the master gave 151 within 2 arcsec, all with
  ext_f158 = 1.0 where finite, and S/N>=5 in F106/F129/F158/F184 for 146/139/146/149
  but in F087 for only 62 — i.e. F087 completeness is the limiting factor.
  **Consequence stated up front: DESI training covers z~0.05-0.5 only (one galaxy at
  z=1.68 before the wave-1 deltachi2>100 cut). Any "z<3" application is extrapolation
  beyond the training range and will be labelled as such; the honest deliverable may be a
  validated-with-limits low-z table plus colour outliers, not a z~3 photo-z catalogue.**

## Data (read-only, cached)
- Master linked sources: `work/highz/master/1084_{0,1,2,3}.parquet` (built by
  `code/highz/04_master.py` from L3/L4 per-visit coadd catalogues in
  `work/highz/cat/1084/`, family-L sky cells only; aper02 fluxes `f2_<filt>` nJy and
  errors `e2_<filt>`, coverage counts `ncov_<filt>`, `ext_<filt>`, `r50_<filt>`).
  Filters used: f087, f106, f129, f158, f184. Magnitudes are aperture magnitudes
  m = 31.4 - 2.5 log10(f2) (no aperture correction — colours only are used).
- Combined source list (for context only): `work/muse_grism/spec/sources_pfac.parquet`
  (single F158-base catalogue, 357513 rows, F106/F129/F158/F184 only, no errors) is
  **not** used for photometry here; it is the provenance of the wave-1 131-object DESI
  list. Validation photometry is taken from the master so errors and F087 exist.

## Sample S (application sample) — frozen cuts
Applied in order to the concatenated master (3,285,788 rows):
1. finite ra/dec; cell pixel x,y in [100, 4900) (unique cell area).
2. m_f158 (aper02) in [17.0, 24.0] and S/N_f158 = f2/e2 >= 8.
3. At least 4 of the 5 filters (f087,f106,f129,f158,f184) have f2>0 finite and S/N>=5.
4. Extended galaxy: ext_f158 >= 0.5.
5. Colours c=(m087-m106, m106-m129, m129-m158, m158-m184); a colour is present iff both
   its filters pass cut 3's per-filter test. Require >=2 colours present (ncol>=2).
Record at each cut the counts (cutflow). Per object also record ncov_f158, t0/t1_f158
span, ncol, and a single-visit flag (ncov_f158 < 2).

## Validation set V (frozen)
- Source: `work/highz/spec/field_redshifts_desi.csv`.
- Cuts as in wave-1 grism `code/muse_grism/02_setup.py`: zwarn==0, spectype==GALAXY,
  0.05 < z < 0.5, deltachi2 > 100.
- Match to concatenated master: nearest source within 2.0 arcsec (separation computed
  with cos(dec) scaling on ra differences — checked against the known grism pair
  separations in objects_desi.csv, all <0.6 arcsec for the same fibre positions);
  unique nearest only; duplicates by master position dropped (keep smallest separation).
- V = matched DESI objects that also pass sample cuts 2-5 above (same photometry rules).
  Attrition at every cut is reported.
- **Split (frozen, before fitting): sort V by targetid ascending; even index (0-based)
  = train, odd index = test.** Scales, the outlier threshold, and all estimator
  parameters come from train only. The test half is never used for fitting or tuning.
  The DESI objects failing the wave-1 cuts (z>=0.5 or deltachi2<=100, QSO, STAR) are
  counted and listed, not used in metrics.

## Estimator E (frozen; simple kNN in colour space, no fitted package)
- Colour scales: scale_c = 1.4826 * MAD of train colour c (train objects with c
  present); floor scale_c at 0.02 mag.
- Distance between query q and train object j: over colours present in both
  (ncommon>=2 required, else no estimate), d = sqrt( sum_c ((q_c-j_c)/scale_c)^2 /
  ncommon ). This is an RMS standardised colour distance.
- Neighbours: the k=10 smallest d (fewer if train is smaller). Weights
  w = 1/(d^2 + 0.1^2). z_phot = sum(w*z_j)/sum(w).
- Width proxy: weighted standard deviation of neighbour z values, plus the neighbour
  z 16-84 percentile range. Also record d1 (nearest-neighbour distance), d10, ncol.
- No other parameters may be tuned after seeing test results. Any change is a dated
  amendment below stating what had been seen.

## Validation metrics (frozen definitions, held-out test half is the headline)
- dz = z_phot - z_spec. Bias = median(dz). Scatter = NMAD = 1.4826*median(|dz-bias|).
  Also std and RMSE. Catastrophic outlier: |dz|/(1+z_spec) > 0.15.
- Report overall and in frozen bins: z_spec <0.25 vs >=0.25; m_f158 <=21 vs >21.
  Bins with n<8 are flagged low-n.
- Controls: (a) train-apparent metrics (same formulas on train, labelled apparent —
  measures overfit optimism); (b) permuted-z control: shuffle test z_spec with numpy
  RandomState(42) permutation and recompute bias/NMAD/catastrophic fraction;
  (c) the fraction of test DESI objects exceeding the outlier threshold D_out below
  (false-outlier rate for normal low-z galaxies).

## Outlier definition O (frozen formula; threshold from train only)
- Compute leave-one-out d1 for every train object (nearest other train object).
- **D_out = 3 * median(train LOO d1).** No floor or cap.
- A full-sample (S) object is a SED-colour outlier iff d1 > D_out **and** ncol >= 3.
  (The ncol>=3 guard prevents 2-colour objects — mostly missing F087 — from being
  flagged on sparse evidence alone; such objects keep d1 and may be listed separately
  as "far but sparse".)
- Outliers are **colour outliers relative to the z<0.5 DESI training locus**, which
  includes normal higher-z galaxies. They are candidates for pixel/catalogue checks,
  not discoveries. Every outlier table row states this.

## Pixel verification (frozen criteria)
- Subset: the 20 largest-d1 outliers (by d1 descending) for which an L3 F158 coadd key
  exists in `data/index/keys.tsv` for the object's cell (family L). Fetch per-cell once
  via read-only HTTP range reads (`code/highz/l3io.py` read-only reuse), cut 61x61 px
  stamps at catalogue x,y in F158 (add F129/F184 stamps for the same cells if fetched).
  Downloaded arrays are deleted after stamps are written; only small PNG stamps remain.
- Verdicts (recorded per object): PASS-CREDIBLE = source centred within 3 px in F158,
  aperture (r=5 px) S/N>=5 on the stamp, and visual class compact-or-extended galaxy,
  not a spike/edge/blend/artefact; FAIL-ARTEFACT = peak offset >3 px, no centred source,
  diffraction spike, cell edge, or obvious blend; AMBIGUOUS = anything else. The
  quantitative stamp measures (peak offset, aperture S/N, brightest neighbour distance
  in stamp) are written by script; the visual class is recorded after viewing the
  montage and stated as such.
- Latent-image test: sample sources are multi-visit linked catalogue sources. For any
  outlier whose claim would rest on a single visit (single-visit flag ncov_f158<2),
  the test is recorded as NOT_APPLICABLE/NOT_CHECKED with that flag stated per claim;
  for multi-visit sources it is inapplicable because the catalogue flux stacks visits
  (stated per claim in the draft). No outlier is claimed from a single exposure.

## Known-object checks (only for pixel PASS-CREDIBLE outliers)
- SIMBAD cone 10 arcsec via Harvard TAP (control query first: a known object must
  return rows; generic UA, read-only, ≤4 concurrent).
- Skydex index: `.venv/bin/python code/skydex/match.py <ra> <dec> 10` (existing index).
- Positional flags (read-only local tables, 5 arcsec): PR 627
  `work/highz/sel/candidates_final.csv`; PR 745 `work/muse_redcompact/candidates.csv`.
  A positional hit is stated as a flag, never as a re-claim.

## Draft limits (frozen)
Skydex draft in `skydex/muse_photoz/`: staging must fail if >95 files or >=4 MB
total, any file >500 KB, any image >150 KB, short_description >120 chars, or any
leftover local path/account string (test written as `if grep ...; then exit 1; fi`,
proven with a planted bad file in a scratch dry-run; offline validator run in the
scratch copy). Bundle only reduced tables (validation metrics, test/train rows,
top outliers, small sample excerpt); entry states scripts rebuild full catalogues.
Default credit lines per AGENTS_COMMON.md. No git/PRs/submissions by this agent.

## Amendments
- 2026-12-12 (after pixel verdicts, before catalogue checks): SIMBAD/Skydex/PR627/PR745
  positional checks are run for **all 20 pixel-checked outliers**, not only PASS-CREDIBLE
  ones. Reason: what had been seen — all 20 stamps are centred on saturated bright stars
  (visual verdicts in pixel_verdicts.csv), so identifying those stars in SIMBAD is a
  useful confirmation that the extreme-d1 tail is bright-star catalogue artefacts. This
  changes no cut, threshold, or estimator parameter; no object is claimed on the basis
  of these checks.
