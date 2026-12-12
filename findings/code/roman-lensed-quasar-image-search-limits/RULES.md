# muse_lensedqso — multiply-imaged quasar candidates in Roman deep fields: rules frozen before searching survivors

Written 2026-12-12 11:37 UTC, before any candidate/pair statistic was computed for this search.
Resource amendment noted at writing: cap raised from 1 to a maximum of 2 computing workers
(coordinator message 2026-12-12); load gate <26 re-checked per launch, 1 core kept free on kurn,
nice -n 19 ionice -c3, single-threaded libs set before numpy, <=~20 GB/process, own folders only.

## Boundary (stated and respected)
- This search looks for **multiple images of one quasar** around a galaxy-scale deflector:
  two (or more) blue point sources at lens-plausible positions around a red extended galaxy.
- It does **not** claim wave-1/paused qsopair work (PR 618, `work/qsopair/HANDOFF.md`):
  physical close quasar PAIRS (two distinct quasars, no required intervening galaxy).
  Read-only check of `work/qsopair/HANDOFF.md` and `work/qsopair/sel/` done before freezing:
  PR 618 is a null pair search (corrected follow-up PR 647); its known-systems list includes
  the known lensed quasar COSMOS5921+0638 (149.84071, +2.11063), which is a known-object
  control here, never a new claim.
- It does **not** claim lens-work galaxy-scale arc candidates (PR 580,
  `roman-j173416p731800-lens-candidate`, RA 263.570746 Dec +73.300260: a thin tangential
  ARC at 1.60" and a curved counter-image at 0.98" around a red galaxy; see
  `work/lens/RULES_2026-12-11.md` and `skydex/lens/j1734p7318/`). Read-only check done.
  Any system with centre within 10" of the PR 580 position is excluded from new claims
  and flagged as PR 580 overlap. Systems within 5" (either image or centre) of a PR 618
  published pair component are flagged overlap and not re-claimed.
- What had been looked at before freezing: AGENTS_COMMON.md, progress.md §§2,3,7,
  progress-muse.md, README (PR 580/PR 618 rows), qsopair HANDOFF, lens RULES and outputs,
  and *aggregate* morphology percentiles of bright catalogue sources (r50/fwhm/ext by filter
  in work/highz/master) to set point-vs-extended thresholds. No pair/multiplet statistic,
  no survivor list, and no per-candidate image had been examined for this search.

## Fields and data (cached catalogues only for the search stage)
- Program 1062 (EDFS/HLTDS demo), 1084 (PFAC deep), 1049 (COSMOS). All three frozen fields
  are searched; the search does not stop after one field.
- Catalogue source: `work/highz/cat/<prog>/*.parquet` (L3/L4 per-visit coadd catalogues),
  linked per sky cell exactly as in `code/highz/04_master.py` (seeds aper02 S/N>=5 in any
  filter, 3 px friends-of-friends, inverse-variance aper02/aper04 means per filter,
  r50/fwhm/ext/psf weighted means, unique part of cell only). For 1062/1084 the existing
  `work/highz/master/<prog>_*.parquet` products of that code are read read-only. For 1049
  (no master product exists) the same linking is re-run by code copied into
  `code/muse_lensedqso/` writing only to `work/muse_lensedqso/`.
- Magnitudes AB = 31.4 - 2.5 log10(flux_nJy). Colours and point-source fluxes use aper02
  (`f2_*`/`e2_*`, r=0.2") unless stated; lens-galaxy magnitude uses aper04 (`f4_*`) in F158.
- Primary "blue-minus-F158" colour C and primary blue filter B, per field:
  - 1062: B=F062, C = F062-F158 (f2).
  - 1049: B=F062, C = F062-F158 (f2). (1049 cached catalogues carry F062+F158.)
  - 1084: B=F106, C = F106-F158 (f2); where F106 S/N<5 for a source, B=F129,
    C = F129-F158, with the F129 tolerances below.
- Colour error sigma_C from e2 propagation (flux errors only).

## Lens-galaxy sample (red extended sources)
A source is a lens-galaxy candidate iff ALL hold:
- F158 aper04 magnitude m4_f158 in [17.0, 21.0].
- F158 f2 S/N >= 20 and primary-blue f2 S/N >= 5 (so its colour is measured).
- Red colour: C >= 1.5 (1062, 1049 F062-F158) or C >= 0.8 (1084 F106-F158) or
  C >= 0.4 (1084 F129 fallback).
- Extended: r50_f158 >= 0.22 arcsec. (Point sources cluster at r50~0.11-0.16 in the
  aggregate calibration; >=0.22 excludes them with margin.)
- Covered in F158 and B (ncov>=1 in each master filter block where present).

Blue-galaxy control sample: same magnitude, S/N and r50 cuts, colour at least 0.8 mag
(F062 fields) / 0.5 mag (1084) *below* the red cut above (i.e. C <= 0.7 / C <= 0.3).

## Blue point-source (image-candidate) sample
A source is an image candidate iff ALL hold:
- Point-like: r50_f158 <= 0.20 arcsec; r50 in B <= 0.22 arcsec where B is detected
  (f2 S/N>=3); ext_f158 <= 0.5 where ext_f158 is finite.
- f2 S/N >= 8 in F158 and >= 5 in B.
- F158 f2 magnitude in [19.0, 26.0].
- Blue: C <= 1.00 (1062/1049 F062-F158), C <= 0.45 (1084 F106-F158), C <= 0.30
  (1084 F129-F158); AND bluer than its lens galaxy by >= 0.8 mag (F062 fields) /
  >= 0.5 mag (1084 F106) / >= 0.4 mag (1084 F129). The lens-relative test is applied
  per lens in the pair search (the absolute test defines the pool).
- Not itself in the lens-galaxy sample (the samples are disjoint by r50/colour).

## Pair / multiplet definition and frozen scoring (pass = candidate for pixel verification)
For each lens galaxy, consider image candidates with centre-to-image radius
rho in [0.5, 3.0] arcsec. A system PASSES iff it contains at least one image pair (i,j) with:
- Geometry: angle at the lens between the two image vectors >= 140 deg (roughly opposite);
  image-image separation in [0.8, 5.5] arcsec.
- Lens between images: perpendicular distance from lens centre to the i-j line <= 0.40 arcsec,
  and the lens projection fraction along the segment in [0.15, 0.85].
- Radii: rho_i/rho_j (outer/inner) <= 3.5.
- Colour identity: |C_i - C_j| <= max(tol0, 2.5 * sigma_diff), with tol0 = 0.35 mag
  (F062 fields), 0.25 mag (1084 F106), 0.20 mag (1084 F129 fallback).
- Flux ratio (f2 F158, brighter/fainter) <= 10.
- Both images satisfy the blue-vs-lens contrast for this lens.
Score for ranking (pass/fail is the cuts above): score = min(S/N_f158_i, S/N_f158_j),
higher first. Every passer is pixel-verified (no cap is applied silently; if passers
exceed what can be pixel-checked, that truncation is reported and any claim is limited
to the checked subset).
Triples/quads: counted when a third image candidate also lies in the annulus; the pass
is still defined by the best pair. No separate quad criterion is frozen.

## Controls (same statistic, reported next to real counts at the same threshold)
1. Offset/shifted lens positions: each real lens position shifted by (+60", +60") and
   separately by (-60", -30") in (RA, Dec) (cos-Dec corrected); pair search repeated
   around the shifted points against the same image pool and the same lens colour cut
   (original lens colour used for the blue-contrast test). Two shifts, reported separately.
2. Blue galaxies: controls sample above in place of red lens galaxies (same annulus,
   geometry, colour-identity and flux-ratio cuts; blue-contrast test replaced by
   "image colour within 0.4 mag bluer than or equal to the galaxy colour", i.e. no
   red-lens contrast advantage).
3. Colour-shuffled images: colours C (and their errors) of image candidates permuted
   among image candidates within the same field (3 fixed seeds 1,2,3); positions,
   fluxes, radii unchanged; pair search repeated. This tests colour-identity chance.
A null population claim requires real passers to exceed controls; individual pixel-verified
candidates are reported regardless, labelled with control counts.

## Catalogue-level injection (pipeline-logic test, stated limits)
Synthetic SIS doubles are injected at catalogue level only (not into pixels): for a random
sample of real lens galaxies, plant two point-source rows at radii (r_out, r_in) opposite
each other (angle 160-180 deg), F158 magnitudes 22-25.5, colours drawn from the real image
pool, flux ratio = r_out/r_in x lognormal scatter 0.2 dex. Recovery = fraction passing the
frozen pair cuts. This tests the finder logic and colour/radius tolerance, NOT pixel
detectability against the galaxy light; pixel completeness is not claimed from it.

## Pixel verification (every passer, L3 cutouts, needed only, deleted after use)
- Fetch L3 sky-cell coadds (public bucket, read-only) for the cell(s) containing each
  passer, in two filters where available (B and F158 preferred; F129 for 1084 if needed).
  Delete downloaded data after measurement; keep only small PNG cutouts and measurements.
- PASS pixel criteria (all required):
  (a) both images are point-like peaks at the catalogue positions (within ~0.3") in at
      least two filters (or F158 + B), not extended knots of the galaxy or a spiral arm;
  (b) image colours from pixel/aperture photometry consistent within stated tolerances;
  (c) lens galaxy is extended/red and centred between or near the images
      (perpendicular offset <=0.4" as in catalogue stage);
  (d) no star/galaxy-pair explanation visible: neither image is the core of a separate
      extended galaxy, a diffraction spike of a bright star, or part of a chain/arm;
  (e) separation/radii remain in the frozen ranges (image sep 0.5-5.5", each rho 0.5-3.0").
- Simple lens plausibility (no lens model claimed): images roughly opposite about the
  centre (angle >=140 deg), lens between them, colours agree, flux ratio <=10.
  A system failing (a)-(e) is rejected and recorded with reason.
- Latent (persistence) test: catalogue sources here rest on L3 coadds of multiple visits/
  exposures, not a single date/visit, so the single-date latent test is inapplicable to the
  catalogue detection itself; this is stated here and in any draft. If any passer were to
  rest on a single visit, the predecessor-exposure test (AGENTS_COMMON 2026-12-12 04:30)
  would be run before claiming. (Check per passer: ndet/ncov in F158 and B.)

## Known-object / overlap checks (per candidate, read-only, with must-return controls)
- Skydex index: `code/skydex/match.py` cone at lens centre and at each image (10").
  Also explicit exclusion cones: PR 580 at (263.570746, +73.300260) r=10";
  PR 618 pair components (from work/qsopair/sel tables / entry text) r=5" per component.
- SIMBAD and NED cones (Harvard SIMBAD TAP mirror; NED TAP) at lens centre (10"),
  with a positive control query that must return a known object before trusting empties.
  Known lenses/quasars (cross-match names incl. lenscat/COWLS in COSMOS from
  work/lens/known/) flagged KNOWN, not new.
- Milliquas-style check: SIMBAD/NED object-type and any quasar/lens classification at the
  image positions; if a catalogue service/query fails, record "not checked" with reason.
- Positive control for the whole finder: COSMOS5921+0638 (known lens, 149.84071,+2.11063):
  is it in the lens sample, are its images in the image pool, does the pair pass?
  Report recovery honestly either way (its images may be blended in catalogue photometry).

## Draft rule
Draft in skydex/muse_lensedqso/ only for systems passing frozen cuts AND pixel checks,
claiming candidates only (no lens model, no redshift, no Einstein radius claimed without
evidence). Otherwise (no pixel-verified candidate) draft a scoped limits/search entry
stating samples, cuts, real vs control counts, catalogue-level injection recovery, and
the pixel/catalogue limits — coordinator decides publication. Staging: proven planted
test, scratch dry-run, offline validator, file/size limits, default three-name credit:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with
Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried
out by Muse Ember 1.1 (AI agent) on the public products".

## Amendments
- (none at freezing, 2026-12-12 11:37 UTC). Any later change will be appended here dated,
  with what had already been seen and why.
