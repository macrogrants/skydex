# muse_sizeoutliers — extreme galaxy size outliers (both tails): FROZEN RULES

Written 2026-12-12 17:25 UTC, BEFORE any size-magnitude locus was built and before
any outlier, candidate, colour, or cutout was looked at. Seen at writing time:
AGENTS_COMMON.md; progress.md §§2,3,7; progress-muse.md (wave-4 entry #5);
work/muse_compactgal/HANDOFF.md and RULES.md (boundary, §1 below); work/dwarfgal
HANDOFF.md boundary lines (that search is LSB diffuse dwarfs);
code/highz/04_master.py and code/highz/l3io.py (definitions and L3 range-read code);
master SCHEMAS only (column names) of the three parent samples; aggregate counts
already published in earlier agents' handover/rules (no new source-level look).
Resource caps: max 2 computing workers, launch only while 1-min load < 26
(1 core free on kurn), nice -n 19 ionice -c3, thread vars =1 set before numpy,
<=~20 GB/process. Own folders only: code/muse_sizeoutliers/,
work/muse_sizeoutliers/, skydex/muse_sizeoutliers/. No git/PRs/submissions.

## 1. Science target, scope, and boundaries (frozen)

Target: galaxies whose apparent size is EXTREME for their apparent magnitude in
Roman deep fields — both tails of the residuals from the field's own
size–magnitude locus:
- LARGE tail ("UDG-extreme" candidates): far larger than typical galaxies of the
  same magnitude (ultra-diffuse-galaxy-like apparent sizes, r50 ≳ 1 arcsec).
- COMPACT tail ("compact-extreme" candidates): far smaller than typical galaxies
  of the same magnitude, yet still resolved (not stars).
No distances/redshifts are available for field sources, so NO physical size (pc),
surface-brightness class, or UCD/UDG membership can be claimed. Classes are
tentative pixel-morphology labels on APPARENT size only. "Candidate" means:
passes the frozen catalogue cuts (§5), the frozen pixel criteria (§8), and has no
known/Skydex match (§7).

Boundaries — how this differs from the overlapping earlier searches:
- vs muse_compactgal (wave 2, published as a limits entry PR 745): compactgal
  searched RED, resolved-but-compact sources (r50 ≤ 0.30 arcsec, q ≤ 2.45,
  ext ≥ 0.50, red colour cuts) and its claiming branch required association with
  a known cluster with a NED redshift plus conditional physical sizes. This
  search has NO colour cut and NO environment requirement; the compact tail is
  defined by RESIDUALS from the galaxy size–magnitude locus (r50 < 0.5 × the
  locus median at the same magnitude, ≥5 MAD-sigma), which is a different,
  colour-blind population that includes blue compact sources compactgal missed.
  The LARGE tail has no counterpart in compactgal at all.
  Dedupe rule (§7): any passer within 2 arcsec of a compactgal A3-pass
  position (work/muse_compactgal/results/candidates_A3.csv, A3_pass=True) is
  flagged "overlap with muse_compactgal A3" and is NOT re-claimed as new; it is
  reported as an overlap. Overlaps with the larger compactgal v2 field
  population (candidates_v2.csv) are also flagged for information.
- vs dwarfgal (wave 1/2, PR 619 candidate Roman J034248.2-473222; PR 658 Roman
  J033137.9-522330): dwarfgal is surface-brightness-selected LSB diffuse dwarfs
  in specific target fields around nearby galaxies. Here large-tail selection
  is size-residual-selected across whole deep fields with no host proximity
  requirement. Any positional match to the two published dwarfgal candidates
  (via Skydex index, §7) is flagged known/not-new, never re-claimed.
- vs muse_mergers / muse_clusters / highz: those select on morphology pairs,
  overdensities, or colours/dropout, not single-source size residuals.

## 2. Parent samples (frozen; cached catalogues read-only)

Per-visit L3 sky-cell L4 catalogues linked per cell by code/highz/04_master.py
(seeds aper02 S/N ≥ 5, 3 px linking; per-filter inverse-variance f2/f4;
r50/fwhm/ext are inverse-variance-weighted means of the per-detection catalogue
columns over visit coadds). Reused read-only:
- 1062 (EDFS): work/highz/master/1062_0.parquet, 1062_1.parquet.
- 1084 (PFAC): work/highz/master/1084_0.parquet … 1084_3.parquet.
- 1049 (COSMOS): work/muse_compactgal/master/1049_0.parquet (built by that agent
  with the same recipe, family-L cells, F062+F158 only).
De-duplicate within 1.5 arcsec across cells per field, brightest F158 first
(same as muse_clusters/muse_compactgal; overlapping cells otherwise double-count).
Fields/filters present in the masters: 1062: F062 F087 F106 F129 F158 F184;
1084: F087 F106 F129 F158 F184 (+F062 columns all-NaN/absent in some parts —
used only if populated); 1049: F062 F158. PRIMARY filter for everything below
is F158 (present in all three fields).

## 3. Size definition (frozen, justified from schema)

- PRIMARY size: r50_f158 = the master column built in 04_master.py line 66–77 as
  the inverse-variance weighted mean of the per-detection L4 column
  `fluxfrac_radius_50` over all visit coadds in which the source was detected.
  It is a circular half-light (flux-fraction-50) radius in arcsec — a direct,
  aperture-like size, comparable across visits because the master averages the
  same catalogue quantity. The L3 sky cells are 0.055 arcsec/px; F158 PSF FWHM
  ~0.15–0.2 arcsec, so point sources sit at r50 ~0.07–0.13 arcsec (measured
  star locus in §6, not assumed).
- DIAGNOSTIC size (recorded for every passer, used at pixel stage §8):
  q_f158 = f4_f158/f2_f158, the aper04/aper02 flux ratio (r = 0.4/0.2 arcsec
  apertures). q ~1.3 for point sources (compactgal star locus); larger q means
  more light outside 0.2 arcsec, i.e. more extended. q is a concentration
  diagnostic independent of the fluxfrac radius measurement.
- Rejected as primary: catalogue `fwhm` (master fwhm_f158) — a moment-based
  width that muse_compactgal RULES A1 measured to be strongly magnitude-
  dependent for stars (median 0.53 → 0.24 arcsec from m18–19 to m24–25 in 1049),
  so size cuts on it confound magnitude with size. No semimajor-axis column
  exists in the master schema (columns listed in §2 files: no
  fluxfrac_radius_semimajor equivalent is carried), so it cannot be used
  without rebuilding masters from raw L4 — out of scope; stated as a limit.

## 4. Magnitudes (frozen)

m158_ap = 31.4 − 2.5 log10(f2_f158) (aper02 flux, nJy → AB), UNCORRECTED for
aperture encircled energy, exactly as muse_compactgal §4. Colours are not used
in selection (size search); second-filter magnitudes are recorded for the
multi-filter consistency check (§8). S/N_f158 = f2_f158/e2_f158.

## 5. Frozen selection (applied identically per field; both tails separately)

Parent quality Q (all required):
- Q1: f2_f158 > 0 finite, r50_f158 > 0 finite, S/N_f158 ≥ 8.
- Q2: magnitude 19.0 ≤ m158_ap ≤ 24.5 (bright end avoids saturated/very-bright
  stars whose sizes are corrupted; faint end avoids the regime where the star
  locus itself becomes unstable, per compactgal A1 evidence).
- Q3: repeated detection: nsn5_f158 ≥ 2 OR (ndet_f158 ≥ 2 AND
  t1_f158 − t0_f158 > 1 day). (Multi-visit coadd sources; latent relevance §8.)
- Q4: edge: master seeds already require 100 px (5.5 arcsec) from cell edge;
  additionally require 200 ≤ x ≤ 4800, 200 ≤ y ≤ 4800 (cell pixel coords).

Galaxy locus (§6) is built from Q-passing sources with ext_f158 ≥ 0.50.
Outlier definition (frozen; per source, using its own 0.5-mag bin):
- logres = log10(r50_f158 / locus_median_r50(bin));
  z_log = logres / locus_sigma_log(bin), sigma = 1.4826 × MAD of log10(r50)
  in the bin.
- LARGE tail ("large-extreme"): logres ≥ +0.30 dex (r50 ≥ 2× locus median)
  AND z_log ≥ +5 AND r50_f158 ≥ 1.00 arcsec AND ext_f158 ≥ 0.50.
- COMPACT tail ("compact-extreme"): logres ≤ −0.30 dex (r50 ≤ 0.5× locus
  median) AND z_log ≤ −5 AND r50_f158 ≤ 0.30 arcsec AND ext_f158 ≥ 0.50
  AND r50_f158 > star_median_r50(bin) + 3·star_sigma_r50(bin) (resolved vs the
  star locus, §6 — a compact EXTREME GALAXY, not a star).
Both tails are separate samples with separate controls, counts, and pixel
verdicts; the compact tail is never reported without the large tail.

Catalogue artefact exclusions (applied after the above, counts recorded per
reason; excluded sources are tabulated, not silently dropped):
- A-blend: nearest other Q-passing master source in the same cell within
  1.0 arcsec with f2_f158 ≥ 0.1 × candidate f2_f158 → excluded "blend-risk".
  (Distances from cell pixel coords × 0.055 arcsec/px, same grid per cell.)
- A-bright: a source with m158_ap < 17.5 within 5 arcsec → excluded
  "bright-star proximity" (saturation/spike halo zone).
- A-flag is recorded (flag_f158 ≠ 0 fraction) but NOT used as a cut (the
  OTHER_BAD_PIXEL lesson in AGENTS_COMMON.md: ~13% of good S/N>10 rows carry
  it).

Ranked pixel subset (frozen in advance): if a field×tail sample exceeds 40,
pixel-check the top 40 ranked by |z_log| (ties: larger |logres|, then brighter
m158_ap); every passer above the cut is pixel-checked and the truncation
(N above cut, N checked) is stated in all outputs. If ≤40, ALL are checked.

## 6. Loci and controls (frozen)

Locus construction (per field, F158, Q-passing ext_f158 ≥ 0.50 sources):
0.5-mag bins over m158_ap 19.0–24.5 (11 bins). Per bin: n, median r50,
median log10(r50), MAD-sigma of log10(r50). Bins with n < 100 are merged with
the adjacent lower-magnitude bin(s) until n ≥ 100 (recorded); the top bin may
merge downward. The locus is also recorded per bin for the STAR sample
(ext_f158 < 0.10, S/N ≥ 8): median/sigma of r50 (used in §5 compact tail).
Locus plots (r50 vs m158_ap with medians ± sigma per bin, both tails marked)
are saved per field.
Controls (same thresholds, same Q, counts per field × tail; 3 permutations
each, seed 20261212, report mean):
- K1 magnitude-shuffled: permute m158_ap among Q-passing ext≥0.5 sources
  within the field, recompute each source's bin/logres/z from its shuffled
  magnitude (r50 unchanged), re-apply tail cuts (absolute r50 bounds unchanged).
  Expected count if size and magnitude are unrelated.
- K2 size-shuffled: permute r50_f158 among Q-passing ext≥0.5 sources within
  1-mag bins, recompute logres/z against the true locus, re-apply tail cuts.
- K3 star reservoir: count ext_f158 < 0.10 Q-passing sources that would pass
  the compact-tail residual cuts if the ext≥0.5 requirement were dropped
  (i.e. the point-source population in the same residual box) — contamination
  context for the compact tail. (No star analogue is meaningful for the large
  tail; stated.)
Positive controls: known objects (§7) fed through the same cuts where present
in the fields (known UDGs/compact galaxies from SIMBAD cones) — recovery or
blindness reported, never hidden.

## 7. Known-object and overlap checks (frozen)

Order: (1) Skydex index — build/refresh via code/skydex/build_index.py if stale,
then code/skydex/match.py per passer (2 arcsec) and --program per field.
(2) Dedupe vs muse_compactgal positions (candidates_A3.csv A3_pass=True, and
candidates_v2.csv for information) within 2 arcsec — flagged per §1, never
re-claimed. (3) SIMBAD TAP via the Harvard mirror
(https://simbad.harvard.edu/simbad/sim-tap/sync) and NED TAP, read-only,
generic User-Agent, cones 5 arcsec (same object; 30 arcsec recorded for large
tail hosts/neighbours), dates recorded. Object types of interest: G/Galaxy,
UDG/LSB/dwarf keywords in otype/long name, GlobCl/UCD/cE, `*` star.
Must-return controls on EVERY query path before any empty result is trusted:
SIMBAD cone on Abell 3128 centre (52.725, −52.39) and NED cone on NGC 1316
(≈ 54.407, −37.225) must each return rows; a path failing its control is
recorded NOT CHECKED with the reason. Known UDGs/compact galaxies matching a
passer are flagged "known — not claimed as new".

## 8. Pixel verification (frozen; L3 cutouts, range-read, deleted/never retained whole)

For each catalogue passer in the ranked subset (§5): range-read the F158 L3
per-visit coadd of its cell via code/highz/l3io.py (read-only import; no whole
files retained), plus the second filter available for the field (1049: F062;
1062: F106; 1084: F106) where a multi-filter check is needed. Cell pixel grid
0.055 arcsec/px; master x,y are cell pixel coordinates.
Measurements (F158, sky from 4–6 arcsec annulus median): aperture fluxes at
r = 0.2, 0.4, 1.0, 2.0 arcsec; growth g = f(0.4)/f(0.2); extent e = f(1.0)/f(0.4);
second moments in a ±1.65 arcsec box (s_maj, s_min, PA). Same measurements for
≥5 same-cell bright stars (ext_f158 < 0.10, S/N ≥ 20, 19 ≤ m158_ap ≤ 24) give
the per-cell star medians/scatters.
Classification (frozen labels):
- LARGE tail pass ("UDG-extreme candidate"): single centred smooth profile;
  e exceeds star median + 3σ AND s_maj exceeds star median + 3σ; no second
  catalogue source within 1.0 arcsec contributing (stamp check); elongation PA
  not aligned (within 20°) toward a brighter source within 30 arcsec whose
  spike could cross it; profile visually smooth/uniform, not a merger double,
  not a bright-star spike, not an edge/coverage artefact; second-filter
  catalogue r50 within a factor 2.5 of F158 r50 (or second-filter pixel growth
  also > star median + 3σ).
- COMPACT tail pass ("compact-extreme candidate"): growth g exceeds star
  median + 3σ (resolved) AND s_maj ≤ ~0.55 arcsec equivalent (profile falls to
  sky by r ≈ 1 arcsec; e not large-tail-like); single centred profile; no
  neighbour < 1.0 arcsec; no spike alignment as above; second-filter growth
  also resolved or second-filter r50 within factor 2 of F158.
- Otherwise: "blend", "star (unresolved at pixel level)", "normal galaxy"
  (large tail but visibly structured/merger — still recorded),
  or "artefact" (spike/edge/single-pixel), with the failing criterion named.
All quantitative passers are additionally inspected visually on stamps
(contact sheets per field×tail); a visual failure overrides a quantitative
pass and is recorded. Quantitative-only failures are classified by the named
criterion; a random 10% of quantitative failures per field×tail are also
visually spot-checked and any override recorded.
Latent-image applicability (state per candidate): passers rest on per-visit L3
coadds combined in the master with Q3 requiring ≥2 visit detections spanning
>1 day — i.e. multi-visit coadd sources, not single-exposure sources, so the
AGENTS_COMMON predecessor-exposure latent test is NOT applicable as a
single-date test; the number of detection dates/visits is recorded per passer.
If any passer turns out to rest on a single date, the latent test
(code/transients2/21_latent_check.py method) is run on it before any claim.
(Note: a latent in ONE visit coadd could still dilute into the master average;
this is stated as a caveat, and the ≥2-visit requirement is the mitigation.)

## 9. Deliverable rule (frozen)

If ≥1 passer passes ALL of §5 + §8 with no known/Skydex/compactgal-A3 match:
draft a Skydex entry (or batch entry) in skydex/muse_sizeoutliers/ with default
three-name credit, staging script with the `if grep ...; then exit 1; fi`
leftover-path test proven by a planted bad file in a scratch dry run, offline
validator run, staged limits ≤95 files and <4 MB (script fails if exceeded).
No distances/redshifts claimed; apparent sizes only; classes tentative;
multi-visit-coadd latent statement per §8 included.
If none pass: prepare a scoped limits/search entry for the coordinator to
decide (agent prepares numbers, figures, and the staged draft per instructions;
coordinator decides publication). Either way HANDOFF.md stays current.

## 10. Injections / sensitivity (frozen design)

Catalogue-level only, stated plainly: pixel-level injection through L4
extraction (needs L2 reprocessing) was NOT done. Sensitivity is reported as
the selection function in measured space: per field × magnitude bin, the
fraction of Q-passing ext≥0.5 sources passing each tail as a function of
measured logres, plus the star-locus sigma_r50(mag) (resolved-size sensitivity
limit for the compact tail) and the locus sigma_log(mag) (large-tail
sensitivity). This bounds what "extreme" can mean at each magnitude honestly.

## Amendments
### A1 — 2026-12-12 17:28 UTC (AFTER seeing 1049 aggregate locus statistics and tail COUNTS only; no individual compact candidate existed or was examined — the v1 compact count is 0; v1 outputs kept as *_v1)
Seen: 1049 galaxy-locus sigma_log ≈ 0.17–0.21 dex per bin and star-locus
r50 ≈ 0.127 arcsec. The frozen compact cut (logres ≤ −0.30 dex AND z_log ≤ −5)
then requires r50 ≲ 0.11 × locus median ≈ 0.04 arcsec, BELOW the star locus,
so it is unreachable for a resolved source by construction (1049 v1 compact
count 0, controls 0 — uninformative, not a search result). The large tail is
unaffected (19 passers in 1049; the absolute r50 ≥ 1.0 arcsec bound does the
work there) and is NOT changed.
Fix (compact tail only, applied to all fields including a 1049 rerun):
- COMPACT tail v2: logres ≤ −0.30 dex (r50 ≤ 0.5 × locus median) AND
  z_log ≤ −1.5 (≈ the −0.30 dex bound at the measured σ_log ≈ 0.2 dex; both
  bounds must hold) AND r50_f158 ≤ 0.30 arcsec AND ext_f158 ≥ 0.50 AND
  r50_f158 > star_median_r50(bin) + 3·star_sigma_r50(bin).
The ranked-subset cap (top 40 per field×tail by |z_log|) already frozen in §5
bounds the pixel load if the v2 compact sample is large; truncation is stated.
v1 counts (1049: large 19, compact 0) are reported in the final report as the
failed first compact definition.

## Amendment A2 — 2026-12-12 continuation (implementation correction, no cut change)
The first 02_pixels.py moments() used a +-110 px box and NaN-propagating weights,
whereas RULES section 8 froze second moments in a +-1.65 arcsec box (+-30 px at
0.055 arcsec/px). In the first run smaj was NaN for 16/59 (1049), 43/43 (1062)
and 16/80 (1084) ranked targets and star medians in the 110 px box were
~40-60 px, so the smaj criteria could not be evaluated as frozen. Fix: moments
half=30 px, non-finite pixels weight 0; stamps keep +-110 px visual context.
No selection cut, tail definition, ranked subset, or pass label is changed.
First-run pixel csvs preserved as pixel_<prog>_box110bug.csv; the rerun
overwrites pixel_<prog>.csv. This amendment is written before any rerun
verdict is used.
