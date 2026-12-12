# RULES - muse_satstreak: PIXEL-level linear streak census in Roman L2 exposures
Frozen 2026-12-12 BEFORE any L2 pixel / candidate-streak inspection. Seen before
freezing: AGENTS_COMMON.md (incl. trailed first exposures of 1054 on 2026-09-15/16;
load gate <27 start / >=32 nothing; latent-image lesson; staging limits), progress-muse.md
(wave-6/8 boundary), README.md mover entries, code/satellite/ file listing + grep for
streak/aircraft (read-only: planet-moon/SSO search, no streak census), code/muse_streaks/
RULES+HANDOFF (read-only: wave-6 CATALOGUE-level elongated-source search in 1020/1084 L4
catalogues with static veto; positive-control recovery 0/231 for slow movers), muse_binaries
lessons (PSF elongation locus is detector/position dependent; pixel stage must separate
candidates from control singles; OTHER_BAD_PIXEL measured not assumed), exposure INVENTORY
only (counts/dates/filters/exptimes from data/index/exposures_<prog>.csv and keys.tsv;
no pixel values, no candidate statistics).
Any later change = dated amendment here stating what had been seen.

## Novelty / boundary (stop-if-duplicate check, done before freezing)
- code/satellite/ (read-only): companions/moons of planets and SSOs from Roman+DECam;
  grep 'streak|satellite trail|aircraft' over code/satellite/*.py = no hits. NOT this task.
- muse_streaks (wave 6): L4-catlogue shape cuts (ellipticity/semimajor vs locus) in
  1020/1084, static-sky veto, pixel verification of catalogue rows only. It can only find
  streaks the L4 pipeline segmented as one source, and its cuts target slow-mover trails
  (predicted 0.03-0.25 arcsec for published movers). THIS task is distinct: direct
  pixel-level line census of L2 _cal.asdf detector images (threshold components + line
  fits + Hough check), length scale >=13 arcsec, in different programs (1035/1062/1054),
  first-vs-later exposure design, rotated/flipped/inverted controls, planted-streak
  efficiency through the identical pixel filter. Catalogue products are used only AFTER
  pixel detection, for disposition (bright-star spikes, static sources, known movers).
- Movers (code/movers, README): multi-exposure catalogue tracklets of slow distant
  objects. A single-exposure pixel streak here is NOT claimed as an asteroid/mover
  without multi-exposure linkage; if linked, Roman's own position applies (l2lib).

## Frozen exposure subset (algorithm frozen here; exact list written by 01_inventory.py
## BEFORE any download, from data/index/exposures_<prog>.csv only)
Visit-block definition (operational): sort quality==OK exposures of a program by start;
a block FIRST is an exposure with no preceding OK exposure within 6 h (or the first OK
exposure of the program). Its paired LATER control is the exposure 3 positions later in
the same sorted list, required to have the same filter; if absent the block is skipped
(frozen selection rule, counted and reported).
- Program 1035 (F158, ~136 s): earliest 4 qualifying blocks.
- Program 1062 EDFS (306.8/408 s): both qualifying blocks (2; only 2 firsts exist).
- Program 1054 bulge (main, excluding trailed nights): earliest 2 qualifying blocks with
  start date >= 2026-09-20. The 2026-09-15/16 first exposures are EXCLUDED from main and
 used only as positive control (below).
Main set = 8 blocks x (first + later) = 16 exposures. ALL 18 detectors per exposure
(288 detector-frames). Exposure-hours = sum(exptime)/3600 over main set, exposure split
first/later reported separately. Frames = detector-frames unless stated.
Positive control (state): the first OK 1054 exposure starting on 2026-09-15 and the first
OK 1054 exposure starting on 2026-09-16 (known trailed first exposures of visits,
AGENTS_COMMON.md). Processed with the identical filter on detectors wfi01, wfi09, wfi17
(6 detector-frames). Expected class behaviour: WHOLE-FIELD trailing (many stars elongated
along a common PA, short trails), not isolated long streaks; the filter's response to this
class is reported (component PA/length distribution) and these frames are never counted
in main rates. If the >=120 pix length cut misses them, that null is reported as the
sensitivity statement for short whole-field trails, with a diagnostic count at a relaxed
length (>=8 pix) reported separately and labelled diagnostic-only.

## Frozen pixel filter (Stage A, per detector-frame, identical for main/control/positive)
Data: L2 _cal.asdf science array + dq array (downloaded one file at a time from
roman/public/<prog>/L2/ via code/s3util.py pattern, deleted after processing).
Pixel scale 0.11 arcsec/pix.
1. Background/noise: median and 1.4826*MAD of pixels subsampled every 8th in both axes
   (finite only). mask = data > bkg + 5*sigma (uint8). DQ recorded, not masked out,
   except saturated-pixel fraction per component is a disposition variable (below).
2. Components: cv2.connectedComponentsWithStats(mask, connectivity=8).
3. Component candidate cuts (ALL must pass; moments recomputed on mask pixels):
   - n_pix >= 150
   - major length L = sqrt(12*lambda_max) >= 120 pix (13.2 arcsec)
   - axis ratio sqrt(lambda_max/lambda_min) >= 4.0
   - minor width sqrt(lambda_min) <= 4.0 pix
   - peak (max data in component) >= bkg + 8*sigma
   - centroid >= 60 pix from detector edge (full line profile measurable)
4. Hough confirmation (on the component bbox expanded by 10 pix, binary mask):
   cv2.HoughLinesP(threshold=1, minLineLength=0.6*L_component, maxLineGap=5) must return
   >=1 segment whose angle differs from the PCA axis by <=10 deg. Record Hough length/PA.
   (Stage-A pass requires component cuts; Hough agreement is recorded and required for
   the 'satellite-like' disposition, not for entering the candidate table.)
Rates: candidates per detector-frame and per exposure-hour (exposure-hours summed over
the relevant class: first vs later vs all), Poisson errors sqrt(N) (Gehulfeldt intervals
for N<10 in summary table). First-vs-later comparison is a primary frozen comparison.

## Controls (same filter, frozen)
(a) Rotated frame: binary mask rotated 90 deg (np.rot90) -> identical Stage-A component
    code. Counts must match main counts exactly for a rotation-equivariant filter; any
    mismatch is a code bug and is reported. (Recovery/invariance control, not a null.)
(b) Flipped frame: mask flipped left-right -> same expectation as (a).
(c) Inverted frame (negative control): mask_neg = data < bkg - 5*sigma on the same
    frame, identical component cuts. Long 'streaks' here = noise/background artefacts;
    counts reported as the empirical false-line background.
(d) Detector-axis artefact class count: Stage-A candidates with PA within 3 deg of the
    detector x or y axis AND saturated pixels in/near the component are tallied
    separately (bleed columns/rows) and dispositioned artefact unless pixel profile
    shows a constant-width PSF-like trail crossing many columns.
(e) PA distribution: sky PA histogram (via _wcs.asdf gwcs pixel_to_world on the two
    endpoints) for main candidates; a whole-field trailing or spike population shows as
    PA clustering. Reported, not cut on.

## Pixel verification / disposition (every Stage-A candidate; decisive)
From the same in-memory frame (no re-download): sample along the PCA major axis every
2 pix between the 10-90% extent; cross-profiles at 5 stations (t = -0.4,-0.2,0,0.2,0.4 of
L/2) fit width (second moment perpendicular). Pass ('constant-width straight trail') iff:
   - >=70% of along-axis samples > bkg+3sigma
   - perpendicular sigma at the 5 stations within factor 0.5-2.0 of their median, and
     median perpendicular sigma <= 4 pix
   - straightness: RMS perpendicular offset of >3sigma pixels from the PCA line <= 3 pix
   - no saturated core: fraction of component pixels with dq SATURATED bit <= 0.05
Then catalogue cross-checks (L4 _cat.parquet for that exp-det, downloaded slim, deleted):
   - bright star AB<19 within 10 arcsec of any point on the segment -> spike/bleed suspect
   - catalogue source within 1 arcsec of segment midpoint with semimajor>=0.35 arcsec ->
     consistent with segmented trail (record)
   - known movers: work/movers/candidates/candidates_final.csv + survivors_final.csv
     (read-only) - a mover detection row lying on the segment (perpendicular <2 arcsec,
     along-segment within endpoints) in the same exposure -> 'known mover trail'
   - Skydex: code/skydex/match.py <ra_mid> <dec_mid> 10 on the EXISTING index (no rebuild)
Dispositions (one per candidate, in the per-streak table):
   known-mover-trail / satellite-like (passes pixel verification, no bright star on axis,
   not detector-axis bleed, no catalogue explanation) / artefact-spike /
   artefact-bleed / artefact-cosmic-cluster (width varies or fails straightness) /
   static-elongated (catalogue static source on segment) / unknown (passes pixel checks
   but a check unavailable - reason recorded).
Latent-image test: streaks are extended, not point sources; the AGENTS_COMMON latent
test is applied in adapted form - for any candidate, the same detector pixels in the
preceding exposure on that detector are checked in the L4 catalogue for a saturated/
AB<17 star within the segment bbox; outcome recorded (pass/fail/not-checked+reason).
No asteroid claim from any single streak. Linkage across exposures, if attempted for a
satellite-like candidate, uses Roman observer position and is labelled unlinked otherwise.

## Injections (efficiency through the identical filter)
Saved crops: central 1024x1024 crop of wfi09 for the first main exposure of each program,
saved BEFORE candidate inspection of that crop's streak content is examined... [crop saved
during run regardless of content; injections use added-signal minus original detection
difference]. Plant Gaussian-profile streaks (perpendicular sigma 1.0 and 2.0 pix;
lengths 150, 500, 1500 pix; PA 0/45/90/135 deg in crop coords; peak amplitudes
5, 10, 20 x sigma_bkg of the crop) at random fixed-seed positions fully inside crop.
Run Stage A+B-identical cuts on injected crop; efficiency = recovered/planted per cell
(12 cells x 4 PA x 3 seeds = 144 trials/cell-set). Report overall and vs length/amplitude.
Sensitivity statement: length >=120 pix (13.2 arcsec) AND peak >=8 sigma_bkg per pixel
along the trail (Stage-A cuts); SB limit quoted per program exptime from injections.

## Outputs / staging
Per-streak table (csv): prog, exp, filt, det, first/later class, exptime, centroid x/y,
RA/Dec endpoints + midpoint (WCS), length_arcsec, width_pix, PA_sky_deg, PA_pix_deg,
peak_snr, mean_snr_along, n_pix, hough_len/PA/agree, dq_sat_frac, bright_star_on_axis,
catalogue/mover/skydex matches, disposition, latent-test outcome.
Summary: counts by class/disposition, rates per frame and per exposure-hour with Poisson
errors, first-vs-later, rotated/flipped/inverted control counts, positive-control result,
injection efficiency. Skydex draft (limits/census) in skydex/muse_satstreak/ staged by a
script enforcing <=95 files, <4MB total, <=500KB/file, <=150KB/cutout, if-form
leftover-path test with planted-file proof, offline validator; credit Muse Ember 1.1 ONLY.
Retained disk <20GB target; every _cal.asdf and _cat.parquet deleted after use; du reported.
No git/PR/publishing. HANDOFF.md kept current in work/muse_satstreak/.
## Amendments
- (none at freeze)

## Amendment 2026-12-12 (before any search/injection run; nothing seen)
Injection lengths changed 150/500/1500 pix -> 150/400/800 pix: the saved injection
crops are 1024x1024 pix, so a fully-contained 1500 pix streak is geometrically
impossible in them. All other injection parameters and the recovery definition are
unchanged. Also recorded: program 1035 has L2 products only in the public bucket
(keys.tsv: 23688 L2 keys, 0 L4 _cat.parquet keys for 1035), so L4 catalogue checks
for 1035 candidates are 'not checked - no L4 product' by pre-registered necessity.

## Amendment 2026-12-12 (detector coverage; before any candidate/pixel statistics seen)
Seen so far: only download timing (~1.5 MB/s measured on the first 1035 wfi01 file;
~140 s per 207 MB _cal.asdf). At 294 detector-frames the download alone would take
~11 h. Scope is therefore reduced, before any pixel/candidate inspection, to
detectors wfi01, wfi09 and wfi17 for every main exposure (3 of 18 detectors;
48 main detector-frames instead of 288; focal-plane coverage fraction 1/6, stated
in all rates). Positive-control detectors are unchanged (already wfi01/09/17).
Primary rates are per searched detector-frame and per detector-frame-hour;
per-exposure-hour rates use the covered exposure-hours (full hours x 1/6).
No exposure, cut, or threshold changes. The first downloaded file was deleted
unprocessed (download interrupted; no pixel values were examined).

## Bugfix note 2026-12-12 (after search run; no cut/threshold changed)
Seen in outputs: pa_sky/ra/dec all NaN (wcs_convert used float(SkyCoord)) and no
injection crops saved (first_main dict keyed by int program ids but looked up by
str). Fixed in code (02_search.py patched for provenance; 02b_fix_wcs_crops.py
recomputes the 5 candidates' sky coordinates from their _wcs files and saves the
3 wfi09 crops by re-downloading those 3 detector files). No candidate selection,
cut, or threshold was altered by these fixes.
