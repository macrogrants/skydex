# muse_ucdvar RULES — frozen 2026-12-12 11:37 UTC (before any variability measurement)

Search: multi-epoch variability of ultracool-dwarf (UCD) candidates taken from the
existing pm and ucd products (read-only reuse; never edited here). This search does
NOT re-claim the UCDs themselves. The ucd batch is paused/unpublished; its candidate
list (`work/ucd/final/candidates_b1.csv`, 147 rows = 146 unique objects incl. 1 known
T7 control) is treated only as a target list, with its caveats inherited: at the
post-pause state in progress.md section 4a, 146 objects were kept pre-latent, 112
passed the latent rule B8 and 35 in program 1062 were untested; on disk now the
resumed ucd run has completed that test (147 rows kept, 0 latent-rejected in
edfs1062; see work/ucd/HANDOFF.md section 0) — either way the list is unpublished
and unvalidated by this search. The pm Kepler list is likewise preliminary
(work/pm/HANDOFF.md: second pass complete for 91.7% of area; final run in progress
at pause; kepler1087/products used here is the final-run table present on disk).
Sample limits inherited: pm Kepler magnitude window is blind to white dwarfs
hotter than about 10,000 K (progress.md 4a / pm HANDOFF pitfall (a); not relevant
to UCD variability except that the Kepler control ensemble inherits the same
window); ucd fields are the 16 pixel-stage fields only.

Resource rule for this search (task prompt + amendment 2026-12-12 from coordinator):
maximum 2 computing workers (raised from 1 today, noted in HANDOFF.md), start a
worker only while 1-minute load < 26 (re-checked per launch), keep 1 core on kurn
free, `nice -n 19 ionice -c3`, thread vars =1 set before numpy, <= ~20 GB/process.
Outputs only in code/muse_ucdvar/, work/muse_ucdvar/, skydex/muse_ucdvar/.
No git/PRs/submissions; NOTHING to AAVSO VSX.

## 1. Target list (frozen; rows as in source files, before any flux is looked at)

Tier A — multi-date (primary):
- A1 UCD edfs1062: 35 rows of work/ucd/final/candidates_b1.csv with field=edfs1062
  (incl. known T7 WISEA J035231.80-491059.4, flagged known_control, excluded from
  any "new variable" claim count but used as a positive/negative reference).
- A2 UCD s1020_p04: 10 rows, field=s1020_p04.
- A3 UCD nep_p00 + nep_p01: 10 rows (one object appears in both fields; rows whose
  positions coincide within 1 arcsec are merged into one target in analysis and
  the merge is recorded — position-only dedup, done before fluxes are examined
  per target beyond matching).
- A4 PM Kepler ultracool: rows of work/pm/kepler1087/products/kepler_candidates.csv
  with class="ultracool dwarf candidate" (177 rows). Position = rra/rdec (Roman).
- A5 PM COSMOS UCD/T: rows of work/pm/cosmos/products/cosmos_candidates_final.csv
  with cls="UCD" or cls starting "T dwarf" (9 rows). Position = ra/dec (Roman).
- A6 PM EDFS supplementary: all 15 rows of work/pm/edfs1062/products/edfs_candidates.csv
  (same 1062 exposures as A1; reported separately, never merged into A1 counts).

Tier B — single-visit, within-filter repeats only (secondary):
- B1 UCD s1020 single-date fields p00,p01,p02,p03,p05,p06,p07,p08,p09,p10,p11,p12:
  92 rows of candidates_b1.csv. Within-visit variability only; no multi-date claim
  is possible for Tier B.

Excluded (frozen): UCD stage-A-only fields s1020_p13..p18, n1089_p00, p1084_p00
(no pixel stage, not in candidates_b1); Kepler non-UCD classes (used only as
control ensemble, section 4); COSMOS WD/M classes (control ensemble only).

Total frozen rows: 35+10+10+177+9+15+92 = 348.

## 2. Epoch inventory (from exposure indexes on disk, Roman only; HST/ACS not used)

- edfs1062 (prog 1062): work/ucd/edfs1062/exposures.csv, 96 exposures.
  Epoch 0 = 2026-09-29, epoch 1 = 2026-10-11. Filters F062,F087,F106,F129,F158,F184,
  16 exposures/filter (8/epoch).
- s1020_p04 (prog 1020): 56 exposures. Epoch 0 = 2026-10-24, epoch 1 = 2026-11-01.
  7 filters F062,F087,F106,F129,F158,F184,F213, 8/filter (4/epoch).
- nep_p00, nep_p01 (progs 1012+1015): 12 exposures each. Epoch 0 = 2026-10-25,
  epoch 1 = 2026-10-30. F087,F106,F129,F184: 2 each; F158: 4.
- s1020 single-date fields: p00 2026-09-15, p01 2026-09-15, p02/p03/p05 2026-10-24,
  p06/p07/p08 2026-10-25 (28 exposures, 4/filter, 7 filters);
  p09..p12 2026-11-29 (14 exposures, 2/filter).
- COSMOS (prog 1049): work/pm/cosmos/exposures.csv = data/index/exposures_1049.csv,
  48 exposures, 3 epochs: 2026-10-24, 2026-11-12, 2026-12-08. F062+F158 only,
  8/filter/epoch across the mosaic pointings/dithers. (Two nights existed in the
  pm field description; the index on disk shows three dates — the index wins.)
- EDFS pm (A6): same 1062 exposure set as A1.
- Kepler (prog 1087): 988 F146 exposure parquets in work/pm/kepler1087/roman/;
  exposure MJDs from work/pm/kepler1087/footprint_det.csv. Epochs = MJD clusters
  separated by >2 days (expected 2026-10-09/10 and 2026-11-03 per pm HANDOFF;
  the script inventories the actual clusters and records them before testing).
  A target is testable only in exposures whose detector footprint contains it.

## 3. Photometry (frozen)

L4 catalogue `psf_flux` / `psf_flux_err` (nJy) at the catalogue position, matched
per exposure-detector: nearest catalogue detection within 1.0 arcsec of the target
position (UCD ra/dec; Kepler rra/rdec; COSMOS ra/dec; EDFS-pm ra_roman/dec_roman).
Sources used read-only: work/ucd/<field>/det.parquet (aggregated L4 detections,
xi/eta tangent-plane arcsec about the field centre in work/ucd/final/fields.csv),
work/pm/cosmos/roman_det.parquet and work/pm/edfs1062/roman_det.parquet (mag/sn;
flux err derived as flux/snr — recorded where used), work/pm/kepler1087/roman/*.parquet
(per-exposure L4). No new downloads are planned; if a needed catalogue is absent,
that target/epoch is recorded unmatched, not fetched silently.

Match verification (before variability statistics): (a) separation function
checked on a known pair (T7 control row position vs WISEA J035231.80-491059.4
catalogued position; the catalogued epoch differs by ~10 yr at ~131 mas/yr, so
an offset up to 5 arcsec is expected and allowed for this check only; units
arcsec, not degrees) — amendment 2026-12-12 11:40 UTC, after position arithmetic
on the inventory only, before any flux/variability measurement; the 1.0 arcsec
match radius to the Roman-epoch catalogue position is unchanged;
(b) median matched separation per tier reported; (c) for the T7 control, matched
fluxes in F129 must be consistent with candidates_b1 m_f129 within 0.3 mag.
Unmatched epochs (no detection within 1 arcsec, or exposure not covering the
target) are recorded per target and never treated as zero flux or non-detections
in the variability test; they count in the coverage table only.

Quality cuts (measured, frozen): a light-curve point is used iff flux and err are
finite, err>0, matched separation <1.0 arcsec, and sn = flux/err >= 3.
NO image_flags cut in the primary analysis (OTHER_BAD_PIXEL lesson: bit 30 of
image_flags is carried by ~13% of S/N>10 rows in the transient search and must
not be rejected blindly). The fraction of matched points (and of S/N>10 points)
carrying image_flags bit 30 (1<<30) and bit 0 (DO_NOT_USE) is measured and
reported per tier. For any screen-passing candidate, a sensitivity rerun
excluding bit-30/bit-0 points must not remove the signal (section 5).

## 4. Variability statistic and frozen cuts

Per target and per filter group (all exposures in that filter; Kepler: F146 only):
points as in section 3, grouped by epoch (section 2). Require n>=3 points and
>=2 epochs for Tier A filter tests (Tier B: n>=3 within the single visit).

Statistics per filter group:
- chi2_all: weighted chi-square of all points about their weighted mean, dof n-1.
- chi2_epoch: chi-square of the per-epoch weighted means (with their errors)
  about the overall weighted mean, dof (n_epoch-1). This is the primary
  multi-date statistic (it is epoch-label sensitive in the scramble control).
- amp_frac: (max epoch weighted mean - min epoch weighted mean) / median flux
  (Tier A); for Tier B, (max-min point flux)/(2*median flux).
- n_dev: number of points >3.5 sigma from the weighted mean (same sign).

Screen pass (per filter group), frozen:
- Tier A: chi2_epoch p < 1e-4 AND amp_frac >= 0.15 AND n>=3 in >=2 epochs.
- Tier B: chi2_all p < 1e-4 AND amp_frac >= 0.20 AND >=2 points deviating
  >3.5 sigma in the same direction.

Claim-ready variable (frozen), all required:
1. Screen pass in >1 filter group with a consistent epoch pattern (same epoch
   brightest/faintest ordering sign), OR (single-filter tiers: Kepler F146,
   COSMOS if only one filter passes) screen pass plus an odd/even exposure
   split-half replication: epoch-mean difference same sign and >3 sigma in
   both halves.
2. Epoch-scramble control: shuffle epoch labels among the target's points
   within the filter (500 scrambles, seed 20261212); empirical p_scramble for
   chi2_epoch < 0.01. (Note: scrambling does not change chi2_all; only the
   epoch-grouped statistic is scrambled.)
3. Sensitivity: signal survives excluding image_flags bit30/bit0 points.
4. Pixel spot-check passed (section 5) and latent-predecessor test passed or
   shown not applicable with reason stated (section 5).
5. Constant-star ensemble false-alarm: the identical screen applied to the
   control ensemble (section 6) gives a pass rate < 1% per tier/filter set;
   if the ensemble pass rate is >=1%, no claim is made for that tier (limits
   entry instead), regardless of individual p-values.

## 5. Candidate vetting (frozen, only for screen passers)

- Pixel spot-checks: L2 cutouts for the needed exposures only (downloaded via
  code/s3util.py pattern, deleted after use), checking the target is a single
  point source at the catalogue position in the bright and faint epochs, no
  blend/neighbour within 1 arcsec accounting for the change, no catalogue
  mismatch (centroid offset in bright vs faint epoch <0.3 arcsec).
- Latent-image awareness: for any candidate whose signal rests on one visit
  set or starts at a visit's first exposures, run the predecessor-exposure
  test per code/transients2/21_latent_check.py (read, copy logic into own
  code; state outcome per candidate). Multi-date Tier A candidates whose
  bright epoch is a whole later date are not single-visit claims, but the
  predecessor check is still run on the bright-epoch exposures and reported.
- Catalogue checks (read-only, bycatch tables only, no live VSX query):
  SIMBAD/known flags from work/ucd/final/novelty_b1.csv (UCD rows),
  work/pm/kepler1087/list_known.csv / known_cache (Kepler), pm cosmos known
  columns; Skydex index via code/skydex/match.py for every claim-ready
  candidate (and offsets recorded). VSX: only if a bycatch/VSX-list table is
  already on disk; otherwise recorded "VSX not checked". Failures recorded
  as not checked, never as queried.

## 6. Controls and injections (frozen)

- Epoch-scrambled light curves (section 4, item 2) for every screen passer.
- Constant-star ensembles through identical code:
  Kepler: disc-dwarf class rows of the same kepler_candidates.csv (262 rows),
  matched identically in F146.
  COSMOS: pm cosmos WD+M rows (67 rows), matched identically.
  UCD fields: per field, master-catalogue objects (work/ucd/<field>/master.parquet)
  with median F129 (or best filter) magnitude within 0.75 mag of each target's
  median and n detections >= the target's, capped at 200/field, linked to their
  det.parquet rows (lab<->rid linkage verified by count check); identical screen.
  EDFS pm (A6): controlled by the 1062 UCD-field ensemble.
- Injections: into non-variable (ensemble) light curves and into target light
  curves flattened to their weighted mean + original errors: (a) sinusoids with
  fractional semi-amplitudes 0.05/0.10/0.20/0.40 at periods 0.5 d, 5 d, 30 d,
  random phases (seed 20261212); (b) box step: epochs after the first multiplied
  by (1+delta), delta = 0.10/0.20/-0.20. Recovery = fraction passing the frozen
  screen, reported per tier and amplitude. Within-visit Tier B injections use
  the Tier B screen on the single-visit sampling.

## 7. Outputs and draft rule (frozen)

- Tables in work/muse_ucdvar/results/: targets, epoch inventory, light curves
  (long form), per-filter statistics, screen passers, ensemble and injection
  results, vetting outcomes.
- Skydex draft in skydex/muse_ucdvar/ only if >=1 claim-ready variable passes
  sections 4-5; framed as variability follow-up of the named pm/ucd candidate
  lists (never as new UCD discoveries), default three-name credit, staging
  proven (scratch dry-run, planted bad file, offline validator, file/size
  limits 95 files / 4 MB / 500 KB per file / 150 KB per image) with a staging
  script that fails if limits are exceeded. If no claim-ready variable:
  scoped limits entry with per-tier fractional amplitude limits (from ensemble
  + injections) if the coordinator agrees — otherwise no draft, limits in
  HANDOFF/report only. Coordinator decides; this search does not publish.
- HANDOFF.md in work/muse_ucdvar/ kept current.

## Amendments
- 2026-12-12 (resource, from coordinator): computing-worker cap raised 1 -> 2 for
  this search; load<26 gate, nice/ionice, single-threaded libs unchanged. Recorded
  here and in HANDOFF.md. No science rule changed.
- 2026-12-12 11:40 UTC (pre-measurement): T7 known-pair verification tolerance
  set to <5 arcsec (epoch difference at 131 mas/yr); 1.0 arcsec match radius to
  the Roman-epoch position unchanged. See section 3.
- 2026-12-12 (implementation fixes, no science change; recorded after the runs
  that exposed them, before any claim decision): (i) UCD det.parquet tangent
  centre is master ra0/dec0, not fields.csv ra/dec (centre-check median went
  472 arcsec -> 0.000 arcsec); (ii) Kepler per-exposure parquets contain NaN
  position rows that poisoned argmin matches (0 rows -> 995 rows after dropping
  non-finite rows); (iii) control tiers CTL_* use their field's Tier-A screen;
  (iv) UCD ensemble magnitude-match requires n_f129>=2 (was 4, impossible in the
  2-exposure/filter fields nep and s1020_p09-p12); (v) vetting program number is
  int(exp[1:6]) (was zero-padded, causing bucket 404s). None of these changed a
  frozen threshold, target, epoch set, or claim rule.
- 2026-12-12 (finding during vetting, no rule change): Kepler program 1087
  Level-4 psf_flux scales differ between the two visit clusters (field-neighbour
  ratios 2 to 6; local parquet verified identical to bucket for one exposure),
  and EDFS F062 epoch 1 is offset by a median +16 per cent field-wide. Both are
  handled by the frozen ensemble rule (section 4 item 5), which blocks claims
  in those tiers. No threshold was loosened after seeing passers.
