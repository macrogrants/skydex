# muse_streams — frozen rules, written 2026-12-12 before any linear-signal maxima were computed

Search: linear stellar-stream overdensities (chains of faint point sources) in the
Roman deep-field L3 sky-cell catalogues cached in `work/highz/cat/` (read-only reuse):
COSMOS program 1049, Euclid Deep Field South 1062, PFAC 1084.
Boundary (README published table / Skydex index checked 2026-12-12 via
`code/skydex/match.py` and `work/skydex_index/findings.csv`): the `pm` entries claim
moving stars, not streams; `dwarfgal` is one low-surface-brightness dwarf; no published
stellar-stream entry exists in the index. A stream candidate here is therefore not a
re-claim of those entries, but every candidate position is still checked against the
index (`match.py <ra> <dec> <radius>`) before any novelty wording.

## 1. Linked source list (built once, before cuts)

Per program, only family-L sky cells (see `code/highz/cellwcs.py`, reused read-only conceptually;
both families would double-count). Within each cell, detections in all visits/filters are
linked friends-of-friends at 3 px (0.165 arcsec) in cell pixel coordinates, seeds with
aper02 S/N >= 5, unique area only (100 px from cell edge excluded), exactly as in
`code/highz/04_master.py` except that this search also aggregates `sharpness` and keeps
per-filter combined aper02 flux/S/N, r50, fwhm, extended-fraction and detection counts.
Positions are the S/N^2-weighted mean ra/dec of seed detections. This builder is
`code/muse_streams/01_build.py`; it computes no line statistic.

## 2. Point-source sample (frozen cuts)

Reference filter per source: the first of f158, f106, f129, f184, f146 with combined
aper02 S/N >= 8. A source is point-like iff, in the reference filter:

- extended fraction < 0.5 (`is_extended` inverse-variance weighted mean);
- 0.03 <= r50 <= 0.30 arcsec (`fluxfrac_radius_50`, weighted mean; Roman PSF r50 ~0.07-0.13 arcsec);
- 0.08 <= fwhm <= 0.45 arcsec (weighted mean);
- 0.0 <= sharpness <= 1.2 (weighted mean; loose cut rejecting cosmics/spikes at sharpness << 0
  and blends/saturated artefacts at >> 1; sharpness is filter-dependent, so no tighter cut is frozen);
- combined aper02 S/N >= 8 and single-visit maximum S/N >= 8 in the reference filter;
- AB magnitude (aper02, 31.4 - 2.5log10 flux_nJy): 18.0 <= m_ref <= 26.5 (1062, 1084) or
  <= 25.5 (1049, shallower). The bright bound excludes saturated stars whose diffraction
  spikes/latents would otherwise seed false chains; spike contamination is still pixel-checked.

Two samples per field, both searched with the identical statistic (trial factor x2 samples, stated):
- **ALL**: every point-like source above.
- **COLOUR**: point-like sources with a halo turnoff / blue-horizontal-branch-like colour
  (exact colours frozen here):
  - 1049 and 1062: C = m_f062 - m_f158 (AB, combined aper02), both filters S/N >= 5,
    **-0.2 <= C <= 1.2**. This bracket contains BHB-like (hot, C ~ 0.0-0.4) through
    main-sequence-turnoff-like (C ~ 0.3-0.9) stars and excludes very blue artefacts and
    red dwarfs/most red galaxies at C > 1.2.
  - 1084 has no f062 coadds in the cached catalogue set, so C = m_f106 - m_f158,
    both filters S/N >= 5, **-0.2 <= C <= 0.8** (the same stellar locus in the
    f106-f158 colour; narrower because the f106-f158 baseline is shorter).
  COLOUR is a subset defined over whatever area has both filters; its effective area is
  smaller and is reported per field. No colour cut is applied to ALL.

## 3. Line statistic (frozen)

Tangent-plane coordinates per field in arcmin (x = (ra-ra0)cos dec0, y = dec-dec0),
ra0/dec0 = point-source centroid. For every configuration:

- segment length L = 6, 12, 24 arcmin;
- strip width W = 0.6, 1.2, 2.4 arcmin (full width);
- strip angle theta = 0, 15, ..., 165 deg (12 angles, in the (u along, v across) rotated frame);
- strip origins: v-starts stepped by W/2 (the two interleaved grids offset by W/2 both occur);
  u-starts stepped by 0.4 arcmin;
- points binned at 0.2 arcmin; counts N in the slab [u0,u0+L) x [v0,v0+W) by integral image;
- background mu from the two adjacent sideband slabs [v0-W,v0) and [v0+W,v0+2W) over the
  same u window, area-scaled by an occupancy mask (0.2-arcmin cells containing >= 1 linked
  source of any kind, per field): mu = N_side * A_main/A_side. Windows are accepted only if
  mask coverage >= 0.85 of nominal in the main slab and >= 0.70 in each sideband slab
  (this removes footprint-edge and detector-gap windows, where mu would be biased low);
- score S = (N - mu) / sqrt(max(mu,1)). Also recorded: N, mu, Poisson upper-tail probability
  of N given mu, coverage fractions, centre ra/dec, member source ids.

Peak list per (field, sample): all windows sorted by S descending, non-maximum suppression
rejecting a window if an already-accepted peak has angle within 20 deg, perpendicular centre
offset < max(W1,W2) and along-track centre offset < 0.5*min(L1,L2). The global maximum S and
the suppressed peak list are both retained.

Nominal trial count (stated honestly): 3 lengths x 3 widths x 12 angles x ~2 v-offsets x
~150 u-starts x ~100-300 v-starts x 2 samples x 3 fields is of order 10^7 correlated windows.
The nominal Poisson probability is therefore NOT the significance; significance is calibrated
by the control maxima distribution (Section 5), which uses the identical grid.

## 4. Frozen detection threshold

A real-data peak is a **candidate for pixel verification** iff all of:
S >= 6.5, N >= 20, N - mu >= 15, main-slab coverage >= 0.85 (already in the grid acceptance).
Candidates additionally require pixel verification (Section 7) and known-object checks
(Section 8) before any draft. Peaks below threshold are reported as maxima only.

## 5. Controls (identical code and grid; maxima recorded per realisation)

- **Block-rotated catalogues (primary null, 10 per field per sample):** field divided into
  4x4 arcmin blocks in tangent plane; one random rotation angle per block; each point rotated
  about its block centre; points rotating outside the field bounding box are dropped and
  the dropped fraction reported. This preserves within-block clustering/pair separations
  and the coarse (block-scale) density field, and destroys line coherence longer than a
  block. Note: a whole-field rotation is NOT used as a null because it maps a real line to
  a rotated line, which an all-angle search would still find.
- **Local position shuffle (secondary null, 5 per field per sample):** points permuted among
  themselves within 3x3 arcmin cells. Preserves density above 3 arcmin exactly; destroys
  thin-line coherence. The mask/background is recomputed from the shuffled positions'
  parent linked list area identically (mask from all linked sources, unchanged blocks).
- **Colour-shuffled (COLOUR sample only, 5 per field):** colours permuted among point-like
  sources with both colour filters detected; COLOUR cut reapplied; positions untouched.
  Tests whether a COLOUR-sample excess needs the actual colours.
- **Secondary grid:** the W/2-offset v-grids are part of the frozen search in real and
  control runs alike (not a separate control); per-offset maxima are also recorded so a
  peak existing in only one offset can be recognised.

Calibration statement (frozen): a real maximum is significant only relative to these control
maxima. If control maxima reach the real maxima, the result is a non-detection at the stated
sensitivity regardless of nominal S.

## 6. Injections (frozen plan)

Synthetic streams added to a block-rotated control catalogue (so no real line is present),
then run through the identical search code:
- lengths L = 12, 24 arcmin; cross-track Gaussian sigma = 0.15, 0.35, 0.8 arcmin
  (approx. full widths 0.6, 1.4, 3.2 arcmin at +-1 sigma extent, bracketing the W grid);
- injected member counts N_inj = 25, 50, 100, 200 (surface density = N_inj/(L * 4 sigma) per arcmin^2,
  reported both ways);
- random centre inside the field interior (coverage >= 0.9), random angle;
- magnitudes/colours irrelevant at catalogue level (positions only) — stated limitation.
Recovery: a suppressed real peak with S >= 6.5 within perpendicular offset < max(W,2 sigma)
of the true line, angle within 20 deg, and centre within L/2 along-track. Minimum 6 trials per
(N_inj, sigma) cell at L=12 in one deep field (1062) and L=24 in 1049; extended if runtime allows.
Reported as recovery fraction vs N_inj/sigma/length, in surface-density units.

## 7. Pixel verification (frozen criteria, L3 coadd cutouts)

Every real candidate above the Section-4 threshold (after suppression) gets an L3 coadd
cutout (f158 preferred, else f106; only the needed sky cells downloaded, deleted after
plotting). PASS requires ALL of:
- a visible chain of discrete point sources along the candidate line in the cutout
  (members overplotted), not a smooth/low-surface-brightness smear;
- members are present in the catalogue in >= 2 visits or >= 2 filters (from builder counts),
  i.e. not a single-visit/single-filter artefact (satellite trail, cosmic-ray shower,
  asteroid trail in one coadd);
- the line is not aligned with a detector/sky-cell artefact geometry: checked by (a) line
  angle vs sky-cell axes and cell-boundary/gap proximity of members, and (b) member sources'
  cell pixel coordinates — a chain at constant cell x or y, or hugging a cell edge/gap,
  FAILS; where a candidate survives (a)-(b) and members can be traced to L2 detector
  coordinates, constant detector column/row also FAILS (see amendment log if this proves
  necessary for any specific candidate);
- no single bright star whose diffraction spikes explain the chain (bright members' spikes
  inspected; saturated-star spike directions are at fixed detector angles);
- not the elongated projection of a galaxy cluster / large galaxy: cutout inspected for a
  dominant extended galaxy/cluster at the line centre whose isophotes follow the line.
FAIL on any criterion removes the candidate (recorded per object). Latent-image test:
a stream rests on L3 coadds of multiple exposures/visits, so the single-visit latent test
(`code/transients2/21_latent_check.py`) is applied to any candidate whose members are
dominated by one visit (criterion 2 above); outcome stated per candidate.

## 8. Known-object checks (frozen)

Per candidate passing Section 7 (and listed for all above-threshold peaks regardless):
- Skydex index: `code/skydex/match.py <ra> <dec> 60` (index rebuilt first if stale);
- SIMBAD cone (Harvard mirror `https://simbad.harvard.edu/simbad/sim-tap/sync`, generic
  User-Agent, read-only): cone radius = max(L/2, 2 arcmin) around centre, plus cones at
  both endpoints; a control cone that must return a result
  (e.g. a known compact cluster/stream position) is run first, and empty results are
  trusted only if the control returns. Known stellar streams / dwarf-galaxy tidal debris
  named in SIMBAD within the segment are flagged "known", not new.
Queries record date and outcome; failures recorded as "not checked" with reason.

## 9. Draft rule (frozen)

Draft in `skydex/muse_streams/` only for candidates passing Sections 4+7+8 (staging proven
test, scratch dry-run, offline validator, staged <= 95 files and < 4 MB, default three-name
credit). Otherwise a scoped limits entry is drafted stating: searched area/samples, statistic
and threshold, real vs control maxima, injection sensitivity (surface density vs length/width),
and per-field coverage caveats. Either way latent-test applicability is stated.

## Amendments

- **2026-12-12 (before any real-data line maxima; after a synthetic unit test only):**
  occupancy-mask cell changed from 0.2 to 0.4 arcmin (2x2 search bins marked occupied if the
  0.4-arcmin parent cell contains >= 1 linked source). Reason: in the shallowest field (1049,
  353,742 linked sources over ~73x73 arcmin) typical 0.2-arcmin cells hold only ~2-3 linked
  sources, so Poisson-empty cells made the frozen >=0.85 coverage acceptance reject interior
  windows; the mask's purpose is footprint/gaps, not source density. Coverage thresholds
  (0.85 main, 0.70 sidebands) and everything else unchanged. No real catalogue had been
  searched when this amendment was made.

- **2026-12-12 (after the first 1049 ALL run, whose real maxima had been seen; amendment
  affects controls only, real peaks/samples/threshold unchanged):** the local-shuffle control
  as first coded permuted positions among points within each 3x3 arcmin cell, which leaves
  the unlabelled point set exactly unchanged (all five "localshuffle" runs reproduced the real
  maximum exactly). Corrected implementation: each point is jittered uniformly by
  +/-1.5 arcmin per axis within its cell (clipped to the field bbox). This destroys thin-line
  coherence while preserving density/clustering above ~3 arcmin, as intended. The 1049 ALL
  search was rerun with the corrected control; block-rotated and colour-shuffled controls
  were unaffected by the bug.
- **2026-12-12 (same occasion): candidate grouping for pixel verification.** The frozen
  S >= 6.5 threshold passes many overlapping peaks (175 suppressed peaks in 1049 ALL, most
  sharing a handful of locations at different lengths/angles — consistent with compact
  galaxy-cluster cores in the point-like sample). For Section 7, above-threshold peaks are
  grouped into distinct lines (centres within 2 arcmin and angles within 20 deg, chained);
  the highest-S peak of each group is pixel-checked as the group representative, and every
  group is listed. Along-track member uniformity (fraction in the middle third, largest
  along-track gap) is recorded per group as a blob-vs-chain diagnostic; it does not alter
  the frozen threshold.

- **2026-12-12 (after all six frozen searches completed and all maxima seen; before any pixel
  work): pixel-verification scope.** The nominal S >= 6.5 threshold passes 175/112 (1049
  all/colour), 250/167 (1062) and 468/346 (1084) suppressed peaks — 125/84, 218/166, 423/339
  groups after the grouping amendment — because the clustered point-like background produces
  maxima of S ~ 20-120 in controls as well as in real data (Section 5 calibration). Pixel
  verification is therefore applied as follows, and the limitation is stated in the report:
  (i) catalogue-level pixel/geometry diagnostics (along-track uniformity, largest gap,
  multi-visit/multi-filter fractions, per-cell pixel-coordinate spreads, brightest member)
  are computed for EVERY group; (ii) L3 coadd visual panels are rendered and inspected for
  the top 3 groups per (field, sample) by S (18 groups), which include every group whose S
  exceeds all of its control maxima (only 1049 colour peak 0 does). No group is claimed on
  the basis of (i) alone. This amendment does not change any sample, statistic, threshold,
  or control.

(none further; any change after this file is dated here with what had already been seen)
