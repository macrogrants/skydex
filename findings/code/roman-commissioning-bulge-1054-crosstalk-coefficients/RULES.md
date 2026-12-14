# muse_bulgecrosstalk — crosstalk coefficients, bulge program 1054 — FROZEN RULES

Frozen 2026-12-14T09:36Z (kurn clock), BEFORE any crosstalk victim-pixel
flux, coefficient, or control statistic was computed for this search.
What had been done at freeze time: read AGENTS_COMMON.md, PLAN_BACKGROUND.md
(kurn), progress.md and the progress-muse.md tail (kurn); dedup grep for
"crosstalk" (case-insensitive) over the local tree and targeted greps on
kurn; inventory ONLY of (i) data/index/exposures_1054.csv counts
(942 OK exposures; F146 dates 2026-09-15: 60, 2026-09-29: 154,
2026-09-30: 56), (ii) existence/listings of catalogue caches on kurn
(work/bulge/cat/f146 has 112 sparse detector files — not used; this
measurement downloads the L4 catalogues for its own frozen sample in
memory only), (iii) disk (44%) and load (~17) readings. No 1054 victim
pixel, aggressor peak, or coefficient has been measured or viewed.

## Novelty gate (checked first, 2026-12-14) — PASS, duplicate stop NOT triggered
- Whole-tree grep "crosstalk": only code/transients2/d1062_xtalk.py and
  d1062_shape.py — candidate-specific vetting for the program-1062
  difference candidates D1062_017/018 (WFI06, 2026-10-11): whether a
  saturated star elsewhere could explain those two candidates. No
  coefficient is measured there, and the program is 1062, not 1054.
- No code/muse_bulgecrosstalk folder existed on this host or on kurn
  before this task (verified by listing). Wave-30 siblings
  (lmccrosstalk, kepcrosstalk, m13crosstalk, eclipticcrosstalk,
  1061crosstalk, 1007crosstalk, 1043crosstalk, commissioningcrosstalk)
  are disjoint programs; this entry is program 1054 only and pools no
  number from any of them.
- Skydex findings listing grep for crosstalk/cross-talk: no hit other
  than unrelated crossmatch/cross-survey entries. No per-pair crosstalk
  coefficient measurement for program 1054 exists in the listing checked
  2026-12-14 (index not rebuilt; read-only grep of the existing listing).
- Neighbouring bulge measurements are different observables and are not
  re-measured: muse_bulgepersistence (latent/persistence in successor
  exposures), muse_bulgeskyflat (post-plane sky-flat pattern),
  muse_bulgehotpixels (static defects), muse_bulgebrightflux
  (saturated-flux loss). Crosstalk is a same-exposure electrical signal
  between readout channels; none of those measures it.

## Question (frozen)
In program 1054 (Galactic bulge, the most crowded field set in the
release), does the electrical signal of a bright star in one readout
output channel produce a measurable ghost at the simultaneously read
pixel of another output channel of the same detector in the same
exposure, and if so with what coefficient per ordered channel pair?
The headline is the per-pair coefficient table (with standard errors and
shifted-control coefficients), not any astrophysical source. No object
is claimed under any outcome; the UNKNOWN table is empty by design.
A non-detection per pair is reported as a coefficient limit at the
measured sensitivity, with the control spread as its floor.

## Frozen readout geometry (from the d1062 vetting code, stated before counting)
- Each detector is read through 32 output channels of 128 raw columns;
  raw column = science column + 4. For a pixel at science (x, y): raw
  R = x + 4, aggressor channel ca = R // 128, offset-in-channel o = R % 128.
  Neighbouring channels are read in opposite directions.
- Same-instant victim columns in channel cv != ca, same row y:
  "same" kind: raw_v = 128*cv + o; "mirror" kind: raw_v = 128*cv + 127 - o.
  Science victim column x_v = raw_v - 4 (valid 0..4087).
- Ordered pair = (ca -> cv, kind). There are 32*31*2 = 1984 pairs.
  Primary coefficients pool all 18 detectors, the frozen exposures, and
  F146 only (electronics-level quantity; pooling stated openly). Per-
  detector coefficients (pooled over channel pairs) and distance-binned
  coefficients (|cv-ca|) are secondary frozen summaries, not pooled into
  the headline numbers of any other program.
- Inter-detector crosstalk (same readout position on another of the 18
  detectors) is NOT measured here: detectors have separate readout
  electronics, and the prior inter-detector positions were already vetted
  for the 1062 candidates (d1062_xtalk.py). Stated as NOT CHECKED in the
  entry, not silently assumed zero.

## Sample (frozen algorithm, from data/index/exposures_1054.csv only)
- Program 1054, filter F146 only, quality OK only.
- Dates 2026-09-29 and 2026-09-30 only. 2026-09-15 (and 09-16) excluded
  entirely: first exposures of some 1054 visits on those dates are trailed
  (AGENTS_COMMON.md); excluding the whole early epoch also removes any
  first-exposure anomaly from an electrical measurement.
- Per date: 3 exposures at equally spaced positions in start order
  (indices round(linspace(0, n-1, 3)), de-duplicated; all if fewer).
  Expected from pre-freeze counts: 2026-09-29 (154 exp) indices 0, 77, 153
  (round) and 2026-09-30 (56 exp) indices 0, 28, 55 (round) — the manifest
  script computes the exact picks deterministically and reports them;
  deviations are reported, not patched.
- All 18 detectors per exposure: expected 6 exposures x 18 = 108
  detector-exposures. A detector-exposure that fails to read is listed
  with its error and excluded from aggregates; no frame is excluded
  because of its victim values.

## Aggressor selection (frozen; crowded-field bright-star selection)
Per detector-exposure, from that exposure's L4 catalogue (read in memory
only, nothing retained):
- finite x_psf, y_psf in [60, 4028] px (so victim and row-shifted control
  positions stay on the detector);
- psf_flux > 0 and AB_psf = 31.4 - 2.5*log10(psf_flux) <= 17.0;
- isolation: no other catalogue source with psf_flux > 1% of the target's
  psf_flux within 12 px (catalogue KD-tree; crowded-field guard so the
  aggressor peak pixel is one star's signal);
- among those, the 40 brightest by psf_flux (deterministic).
Aggressor peak pixel: maximum finite data pixel in the 5x5 box around
(round(x_psf), round(y_psf)); peak position (xp, yp) and peak value are
measured in the L2 frame. The regressor x for every victim of that
aggressor is the background-subtracted peak pixel (annulus 9-13 px,
median of DQ-clean pixels >=3 px from any catalogue source; see below).
Saturated peak pixels (DQ bit 2 in the peak pixel) are KEPT and flagged
(sat_peak): they are the strongest electrical drivers, and the cal value
still records the signal read out. An unsaturated-only sensitivity
summary is a frozen secondary (pairs refitted on sat_peak == False rows).

## Victim measurement (frozen)
For each aggressor and each ordered pair (cv != ca, kind in {same, mirror}):
- victim pixel: single pixel at (x_v, yp) from the frozen geometry.
  Also recorded (secondary): 3x3 aperture sum around the victim minus
  9*bg_victim, and the aggressor 3x3 sum minus 9*bg_aggressor.
- background per point: median of pixels in the annulus 5-9 px from the
  point with DQ == 0 and >=3 px from any catalogue source centre
  (catalogue KD-tree). Need >=20 usable annulus pixels, else the point
  is excluded (reason counted).
- exclusion (crowded, mandatory): victim point excluded if any catalogue
  source centre lies within <3.0 px of the victim pixel, or DQ != 0 at
  the victim pixel, or x_v off the detector. Exclusion counts per cause
  are reported.
- shifted controls (mandatory, frozen): three control points per victim,
  each background-subtracted the same way and excluded by the same
  catalogue/DQ rules individually:
  C_row+ : (x_v, yp + 37); C_row- : (x_v, yp - 37) — same column, rows
  read at a different time, so no simultaneous crosstalk, but the same
  crowding/background distribution;
  C_off  : same row, offset-in-channel shifted by +16 (o' = (o+16) mod 128)
  in the victim channel with the same kind mapping — read 16 pixels later
  in the same channel, not simultaneous.
  Primary victim observable: d = victim_bgsub - mean(available clean
  controls' bgsub values). Control observable: c_ctrl = mean(available
  clean controls' bgsub values). If no control is clean, the row is
  excluded (reason counted). Raw victim_bgsub is also stored.

## Estimator and decision rules (frozen, before any coefficient)
Per ordered pair (ca -> cv, kind), pooled over detectors/exposures:
- iterative sigma-clipped least squares through the origin of d on x
  (3 iterations; clip |residual| > 4 * 1.4826*MAD(residuals of current
  fit); coefficient c, standard error SE = sqrt( sum(resid^2)/(n-1) /
  sum(x^2) ) over kept points; n and n_clipped reported).
- identical fit of c_ctrl on x (control coefficient, its own SE).
- a pair is DETECTED iff ALL hold: (1) n_kept >= 200; (2) |c| >= 5*SE;
  (3) |c - c_ctrl| > 5*sqrt(SE^2 + SE_ctrl^2); (4) |c| <= 0.01 (physical
  sanity bound for electrical crosstalk; a larger value would indicate
  estimator failure, reported as such, not as a detection).
- pairs failing any item are reported as measured coefficients with
  limits |c| + 2*SE (and the control floor), never as detections.
- Secondary frozen summaries with the identical estimator: by kind
  (same/mirror pooled over pairs), by channel distance |cv-ca| in bins
  [1, 2, 3-4, 5-8, 9-16, 17-31], by detector (pooled over pairs), and
  the unsaturated-aggressor-only refit of every pair (sensitivity).
- Split-half check for DETECTED pairs (frozen): refit on the first 3 and
  last 3 manifest exposures separately; both halves must have the same
  sign as the full fit to retain DETECTED status in the headline count
  (pairs failing are demoted to "detected-full, split-half FAIL" and
  listed).
- Pixel-level verification for DETECTED pairs (frozen threshold):
  identical clipped-origin fit using the 3x3 aperture observables
  (victim_ap3 on aggressor_ap3, minus the same shifted-control mean
  computed with aperture sums is NOT available, so the aperture fit uses
  raw bg-subtracted aperture sums and the primary single-pixel result is
  the comparator). PASS iff same sign AND aperture coefficient within a
  factor [0.3, 3.0] of the primary coefficient. Cap: at most 20 pairs by
  |c|/SE. Only pairs passing gates (1)-(4), split-half, and pixel
  verification are carried in the verified headline count.

## Planted recovery (frozen)
In-memory plant into a copy of one real sample frame (first manifest
detector-exposure that yields >=10 selected aggressors in one channel;
channel = first such channel in sorted order): for aggressors in that
channel, every pixel of the 11x11 stamp around the peak has
c_true * (pixel value) added at its simultaneously read victim pixel in
channel cv = ca+1 (or ca-1 if ca = 31), kind "same". Two cases:
c_true = +2e-4 and c_true = -1e-4, plus the c_true = 0 null.
The identical victim measurement (same aggressor list forced) and pair
fit are rerun on the planted copy. PASS (frozen) iff the +2e-4 case is
recovered with the correct sign and recovered/true in [0.5, 2.0].
Planted failure voids any DETECTED claim (headline becomes limits only);
the negative case is reported regardless. This is an estimator-level
plant on a real frame copy (the public archive cannot be modified);
stated openly in the entry.

## Limits and mandatory caveats (frozen statements)
- Crowding: even with catalogue exclusion (<3 px) and shifted controls,
  unmasked faint-star wings and sources below catalogue completeness can
  sit at victim pixels; the control coefficient per pair and the
  exclusion fractions quantify this, and any pair whose control
  coefficient is comparable to its real coefficient fails gate (3).
- Persistence/latents: a latent from a bright predecessor exposure could
  in principle sit at a victim pixel in the SAME exposure only if that
  pixel was bright in the previous exposure; the row-shifted controls
  (±37 rows) and the offset control share that exposure history
  statistically, and latents are not simultaneous-read signals, so they
  enter the control term, not the coefficient. No single-exposure
  successor-source claim is made, so the AGENTS_COMMON latent test for
  claimed sources does not trigger; stated in the entry.
- Saturation: saturated aggressor peaks are clipped signals; their
  effective electrical driver is the read-out (clipped) value, which is
  what the regressor measures. The unsaturated-only refit bounds any
  saturation-driven distortion.
- Pooling: headline pair coefficients pool 18 detectors and 6 F146
  exposures. A coefficient that varies by detector would be diluted, not
  invented, by pooling; the by-detector summary is reported so a reader
  can see heterogeneity. Other filters/programs are NOT CHECKED here.
- nJy/pix units cancel in the coefficient (same frame, same conversion);
  the conversion is recorded per frame for provenance.

## Machine discipline (frozen)
kurn only, NO Mac compute. 1 computing worker. Gates: start a worker
only while 1-min load < 40; NEVER start at load >= 48 (launcher refuses
>= 40). nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR = 1 in shell AND
at the top of every script before numpy import. No cal/cat file retained
on disk; retained footprint in work/muse_bulgecrosstalk/ <= 2 GB.
Own folders only: code/muse_bulgecrosstalk/, work/muse_bulgecrosstalk/,
skydex/muse_bulgecrosstalk/. No git/PR/publishing.

## Deliverables (frozen)
Scripts:
00_audit.py (metadata-only inventory written at freeze time is in
RULES.md; 00 script regenerates the manifest counts), 01_manifest.py,
xtalk_lib.py (measurement library: geometry, backgrounds, controls),
02_measure.py, 03_fit.py (per-pair coefficients + secondary summaries +
split-half), 04_planted.py, 05_pixelcheck.py, 06_figs.py, 07_entry.py,
calio.py + l3io.py (copied read-only from neighbouring agents),
run_all.sh, run_gated.sh. Outputs in
work/muse_bulgecrosstalk/; PNG figures <=150 KB each (coordinator views
figures); HANDOFF.md in work/muse_bulgecrosstalk/ updated at each stage;
draft entry in skydex/muse_bulgecrosstalk/<slug>/ with claim:, reproduce:
naming EVERY staged file, images.figure (viewer figure); staging <=95
files, <4 MB total, <=500 KB/file, <=150 KB/image enforced by the stage
script with an if-grep-then-exit leftover-path test, proved with a
planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline) in a scratch copy, exit 0; tables
concatenated with ### headers. Credit exactly:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and
Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao
and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent)
on the public products". Progress line appended to progress-muse.md at
major stages (own line only). No git/PR/publishing by this agent.

Slug (frozen): roman-commissioning-bulge-1054-crosstalk-coefficients

## Amendment P1 (dated 2026-12-14, BEFORE any coefficient fit; planted mechanics only)
Trigger: selection mechanics only — the frozen top-40 aggressors per
detector-exposure spread over 32 channels, so a single channel holding
>=10 selected aggressors (the original plant precondition) is not
expected in any frame; no victim flux or coefficient had been fitted
when this was recognised (02_measure was still running its first
exposure; 03_fit had not run). Amendment: the plant is applied to ALL
selected aggressors of the first OK sample frame, each into its own
ca+1 victim channel (same mapping; aggressors in channel 31 are not
planted), and recovery is fitted on the pooled adjacent-pair group
(cv - ca = 1, kind = same) with the identical clipped-origin estimator,
differential against the null (unplanted) frame. Planted amplitudes
(+2e-4, -1e-4, 0), the differential recovery observable, and the PASS
criterion (correct sign, ratio in [0.5, 2.0] for +2e-4) are unchanged.
No sample, gate, threshold, or primary-pair definition changes.

## Amendment M1 (dated 2026-12-14, AFTER 03_fit ran; code-robustness and entry-wording mechanics only)
What had been seen: 03_fit completed with 0 of 1984 pairs passing the
frozen gates (no pair reaches n>=200 kept points; median SE about 6e-4),
04_planted PASS, and pooled secondary summaries. No detection threshold,
gate, sample, or estimator was changed in response. Fixes applied:
(i) 05_pixelcheck/07_entry guard the empty split_half.csv written when no
pair is detected (read_csv crashed on the zero-byte file); (ii) 06_figs
case filter made NaN-safe; (iii) the entry's descriptive |c|/|c_ctrl| p99
spread is computed over all fitted pairs and labelled as descriptive —
the frozen n>=200 gate and all detection gates are reported unchanged,
with their pass count (0); (iv) the entry's pooled-coefficient and
unsaturated-refit sentences report the computed control coefficient and
the empty unsaturated row honestly (all valid aggressors have saturated
peaks, so the unsaturated refit has zero rows). The pooled
paired-difference coefficient is presented together with its
shifted-control coefficient as an estimator-bias limit, not as a
crosstalk detection.
