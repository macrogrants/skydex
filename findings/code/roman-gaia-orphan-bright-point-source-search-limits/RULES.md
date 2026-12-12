# muse_gaiaorphans — frozen rules

Date frozen: 2026-12-12 17:36 UTC, BEFORE any Gaia matching or orphan look.
Worker cap for this agent: **1 computing worker**, load<26 gate before each
launch, `nice -n 19 ionice -c3`, thread vars =1 before numpy, <=~20 GB.
Folders ONLY: `code/muse_gaiaorphans/`, `work/muse_gaiaorphans/`,
`skydex/muse_gaiaorphans/`. No git/PRs/submissions.

## Question
Bright Roman point sources in deep fields 1049 (COSMOS), 1062 (EDFS),
1084 (PFAC) with no Gaia DR3 counterpart within tolerance, triaged as
high-proper-motion / transient-like / artefact / faint-star-below-Gaia-limit.

## Novelty pre-check (2026-12-12, before unblinding)
Skydex index VERSION = 901c0603, 2026-12-12T17:29:27Z, 600 findings.
grep "gaia orphan|no gaia|orphan" in findings.csv: no hit shown at freeze.
pm searches own: PR 532 (COSMOS fast WD J100000-023101), PR 533 (COSMOS faint
PM batch, HST epoch), PR 564 (EDFS PM batch vs Euclid). Their mover lists are
READ-ONLY inputs (`work/pm/cosmos/roman_orphans.parquet`,
`work/pm/cosmos/products/cosmos_candidates_final.csv`,
`work/pm/edfs1062/products/edfs_candidates.csv`, plus any `pm_all` rows with
high measured Roman-vs-first-epoch motion). **Do not re-claim 532/533/564
movers; flag position matches to them.**

## Samples (frozen; cached catalogues, read-only reuse)
- 1049, 1062: `work/pm/{cosmos,edfs1062}/roman_master.parquet` (per-exposure
  L4 aggregated by pm agent; columns `mag_f158` (median psf AB), `sharp`,
  `ext`, `fwhm`, `ell`, `nexp`, `nep`, per-filter mag/n, `ra`, `dec`, `mjd`).
- 1084: built here from cached L3 sky-cell catalogues in
  `work/highz/cat/1084/` (read-only): rows with F158 psf AB <= 20.5
  (pre-cut slightly deeper than sample cut to avoid edge loss), clustered
  friends-of-friends 0.6 arcsec; per-cluster median psf mag per filter,
  median sharpness/ellipticity/fwhm, mean is_extended, n detections,
  n distinct `visit` values, median position. (Distinct source construction
  is forced: no pm master exists for 1084. Stated, not hidden.)

### Bright threshold (frozen)
**F158 AB <= 20.0** (median psf_flux AB; for 1084 median psf_flux of cluster).
Justification (qualitative, stated): Gaia DR3 is essentially complete for
ordinary point sources to G ~ 20-21 outside crowded fields; completeness
falls beyond ~21. A normal star/coloured source at F158<=20 will usually
have G <= ~21 unless extremely red (large G-F158). Such very red sources are
classed faint-below-Gaia in triage (colour test below), not claimed novel.
Borderline stratum 20.0<F158<=20.5 is tallied for context only; no candidate
is claimed from it.

### Point-like cuts (frozen)
- 1049/1062 (pm definition, their amendment A1): `ext <= 0.5` (mean
  is_extended fraction) AND `0.5 <= sharp <= 1.1` (median sharpness).
- 1084: `mean(is_extended) <= 0.5` AND median ellipticity <= 0.5 AND
  median sharpness in [0.3, 1.3] (L3 sharpness scale differs from L4;
  wider window frozen here, before matching). If the 1084 bright-sample
  sharpness distribution shows this window is empty/one-sided, a dated
  amendment BEFORE Gaia matching may replace it with the median-based
  window of the bright sample itself (calibration on all bright sources,
  not on orphans).
- No rejection on `image_flags` incl. OTHER_BAD_PIXEL (project lesson);
  psf_flags not used as a sample cut (recorded only).
- Also require F158 S/N >= 10 (median sn / flux over err where available:
  1049/1062 `sn_f158>=10`; 1084 median psf_flux/err >=10) and finite position.

## Gaia DR3 matching (frozen)
Service: ESA Gaia TAP (`gaiadr3.gaia_source`) primary; CDS/VizieR TAP mirror
only if ESA unreachable after stated retries (record which). Generic
User-Agent, <=4 concurrent/host (we use 1). Queries in field boxes/cones in
chunks, results cached under `work/muse_gaiaorphans/gaia/`.
**Must-return control first, before trusting any empty result:** a cone on
a known bright Gaia star position (e.g. a Gaia source itself round-tripped,
plus a named bright star in/near each field from the first chunk) must
return rows; control outcome recorded in the log. If the control fails,
empties are not trusted.
Also: known-object positive control — the pm PR 532 object
Roman J100000-023101 / its working/pm gaia match must be recovered by our
pipeline path (it is a faint fast mover; recovered at pm-propagated/extended
tier counts as path-verified, recorded honestly).

### Epoch propagation rule (frozen — the pm lesson)
Gaia DR3 catalogue epoch is J2016.0. Roman epochs are ~2026.7-2026.9.
1. **PM-propagated tier (primary):** each Gaia source WITH pmra/pmdec is
   propagated to the Roman source epoch (per-source median `mjd`): 
   ra_2026 = ra + pmra*dt/(3.6e6*cos dec), dec_2026 = dec + pmdec*dt/3.6e6,
   dt in years from 2016.0. Match radius **1.0 arcsec** to the propagated
   position.
2. **Catalogue tier (2-parameter sources, no Gaia pm):** they cannot be
   propagated. Match at catalogue position within 1.0 arcsec = matched;
   a 2-param source at 1.0-5.0 arcsec from the Roman position is an
   *extended-tier possible match* (a fast mover's 2016 position can sit
   arcseconds from its 2026 Roman position), NOT a clean orphan.
3. **pm-list tier:** where a pm mover list gives a motion, also search at
   the pm-motion-propagated expected Gaia-epoch position
   (Roman_pos - pm*(t_Roman-2016.0)) within 1.0 arcsec, and at the Roman
   position propagated back to the first-epoch catalogue position. Both
   searches are recorded; a hit in either removes the source from
   "clean orphan" (classed known/pm mover).
A source is a **clean orphan** only if: no propagated-tier match <=1.0",
no catalogue-tier (2p) match <=5.0", and no pm-list positional match.
Sources with only a 5p catalogue-position (unpropagated) neighbour at
1-5" but no propagated match are reported separately (likely mismatched
neighbour, not orphan).

### Controls (frozen)
Shift every sample position by +-60 arcsec in RA and in Dec (4 shifts,
cos(dec) applied to RA shift), re-run the identical matching (propagated
Gaia catalogue reused). Report match rates real vs each shift, per field,
per tier. Chance orphan rate = shifted unmatched fraction.

## Triage classes (frozen, applied in this order to every clean orphan)
1. **known-pm-mover**: position/motion matches pm lists (532/533/564 or
   pm_all high-motion rows) within 2 arcsec (or pm-propagated track).
2. **likely-high-PM**: Roman multi-epoch motion measured from catalogues
   (per-epoch positions in roman_det / L3 visits: displacement between
   first and last epoch >= 0.3 arcsec and >=5 sigma of scatter, or a Gaia
   2p/extended-tier source lies on the extrapolated track), but NOT in pm
   lists. Motion measured and quoted.
3. **transient-like**: detected in only one visit/date group in Roman
   catalogues (1049/1062: `nep==1`; 1084: one distinct visit date) — then
   the **latent-predecessor test is mandatory** (adapted
   `code/transients2/21_latent_check.py`; predecessor 1-2 exposures, same
   detector, bright star AB<~18 at same pixel => latent-suspect).
   A latent fail => artefact-latent, not transient.
4. **artefact**: blend/spike/edge — pixel cutout judgement for the top
   subset and for any candidate: near bright-star spike, field/detector
   edge (edge in roman_det < ~20 px), saturated/blended neighbour
   (nn_distance small), or non-stellar pixel profile. edge_med from master
   recorded for all orphans.
5. **faint-below-Gaia**: predicted G from colour >= 21.5, where the
   colour->(G-F158) relation is calibrated on the MATCHED sample of the
   same field (binned medians, interpolated) — see Amendment A2. Quoted
   as inferred, not measured G.
6. **unexplained**: passes none of the above; only these (with pixel
   verification) can become novel candidates. Pixel cutouts for the top
   subset (newest/brightest unexplained first; needed only, deleted after
   rendering except small PNGs kept in work/), 1 worker.

## Skydex drafting (frozen)
Draft in `skydex/muse_gaiaorphans/` ONLY for objects passing triage as
genuine novel candidates (e.g. confirmed fast movers not in pm lists with
motion measured from Roman epochs, latent-passed if single-visit).
Otherwise a scoped limits/matching-statistics entry (coordinator decides).
Staging proven: grep-before-sed planted test, scratch dry-run, offline
validator, <=95 files / <4 MB / 500 KB per file / 150 KB per cutout,
default three-name credit (or Muse-Ember-1.1 wave credit per
progress-muse.md instruction if coordinator directs — record which used).

## Amendments
### A1 — 2026-12-12 ~17:55 UTC (AFTER first matching pass; box-truncation fix only)
Seen: 1084 clean orphans cluster at RA 266.5-267.0 with nearest-Gaia
distances of hundreds of arcsec — the initial Gaia box for 1084 stopped at
RA=266.5 while the sample extends to RA=267.05. This is a query-box
truncation, not a source property. Amendment: query the missing strip
RA 266.5-267.5, dec 71.5-74.5 via the same ESA TAP path (controls already
passed), merge, and re-run matching for 1084 before any triage. No cut,
radius or class definition changes. 1049/1062 boxes fully contain their
samples (checked extents), unchanged.
### A2 — 2026-12-12 ~18:10 UTC (after matching counts, BEFORE triage classification; calibration from matched sample only)
Seen: orphan colour distributions (median F062-F158 ~2.3 in 1049/1062,
F106-F158 ~0.28 in 1084). The frozen fixed colour thresholds (2.5 / 2.0)
are on incompatible scales for the two colour indices (F106-F158 ~2.0
essentially never occurs). Amendment: faint-below-Gaia if predicted
G >= 21.5, predicted via the matched-sample colour->(G-F158) relation
(binned medians per field, interpolated; matched sources only). No other
class changes.
### A3 — 2026-12-12 ~18:10 UTC (before triage classification)
1084 "single visit" = exactly one distinct L3 `visit` value among its
F158 detections (8353/14100 sample sources; a visit segment is one mosaic
pointing set). The predecessor-exposure latent test is mandatory for any
single-visit source that could be claimed and for the top (brightest
unexplained) subset; the bulk single-visit orphan population is
additionally screened against the documented 1084 latent sky-position
lists (`work/transients2/p1084_x/pop_sky.csv`, read-only) as a
catalogue-level latent screen. Bulk latent-by-S3-fetch for >1000 sources
is not attempted; this limitation is stated in every output. For
1049/1062, nep==1 (single epoch group) defines single-visit.
### A4 — 2026-12-12 ~18:25 UTC (after first triage pass; calibration extrapolation fix only)
Seen: matched-sample colour bins end at F062-F158~2.65 while many orphans
reach 3.6-4.5; plain interpolation caps their predicted G at the edge bin
(offset ~2.18) and understates G. Amendment: linearly extrapolate the
matched colour->(G-F158) relation beyond the last bin using the slope of
the top three bins; sources with no colour measurement get pred_G = NaN
(not faint-classed). No class order/threshold changes (21.5 kept).
Also fixed in the same rerun: pm xi/eta are already in arcsec (the first
triage draft multiplied by 3600; displacements recomputed correctly,
verified against master xstd for two rids).
### A5 — 2026-12-12 ~18:40 UTC (after triage counts, BEFORE pixel inspection; artefact-spike subclass)
Seen: in 1049, 180/219 single-visit orphans have nexp=1 (one exposure)
with fwhm far below the matched median (brightest orphans F158 16.0-17.4,
fwhm 0.26-0.37 vs matched median 0.435) — the classic single-exposure
spike/cosmic profile at catalogue level. Amendment: within
transient-like-single-visit, relabel `artefact-spike-single-exposure` if
nexp<=2 AND fwhm < matched-sample q10 fwhm of the same field. Pixel
cutouts of the brightest such sources must confirm a non-stellar narrow
profile; if they instead look stellar, the relabel is withdrawn in the
report. No other class changes.
