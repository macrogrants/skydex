# LMC WFI detector crosstalk coefficient measurement (programs 1006 and 1018) — frozen rules

Date frozen: 2026-12-14, before any LMC victim-position pixel flux is measured
for this analysis. The only data examined before freezing are: exposure
inventories (times, filters, exposure times, pointings) for programs 1006 and
1018; the program-1062 crosstalk-vetting code and its published-on-disk outputs
for two specific candidates (below); and the Skydex/code dedup search described
below. No victim-detector pixel in programs 1006/1018 has been measured, fitted,
or plotted before this file was written.

## Novelty / dedup (checked 2026-12-14 before freezing)

- Disk search for "crosstalk" (code, work/muse_*, skydex findings):
  - `code/transients2/d1062_xtalk.py` — inter-detector vetting of two named
    program-1062 difference candidates (D1062_017, D1062_018, WFI06,
    2026-10-11): for one exposure per filter it reads the other 17 detectors
    of the same exposure and prints, at the candidate's brightest pixel and
    its three mirror positions (4087-x,y), (x,4087-y), (4087-x,4087-y), the
    largest pixel value and the saturated-pixel count in a 7x7 box. Results
    on disk (`work/transients2/d1062_t/D1062_017/xtalk.txt`, `..._018/xtalk.txt`):
    68 boxes each, 0 with a saturated pixel, 0 above 5000 nJy/pix over the
    median (brightest 37 and 41 nJy/pix respectively). This is a two-pixel
    artefact veto, not a coefficient measurement: no aggressor flux, no
    denominator, no controls, no per-pair coefficient, no uncertainties.
  - `code/transients2/d1062_shape.py` — intra-detector channel-geometry test
    for the same two candidates (see geometry audit below).
  - Skydex findings on disk: no crosstalk entry (`grep -ril crosstalk
    skydex_repo/findings` returned only an unrelated DESI laser-line entry).
  - No `code/muse_*`, `work/muse_*`, or `skydex/muse_*` crosstalk agent exists.
- This work is distinct by design: a coefficient MEASUREMENT in the LMC fields
  (programs 1018/1006) over many bright saturated aggressors, all 18 detectors,
  with shifted-position controls, per-pair coefficients with bootstrap
  uncertainties, a frozen detection gate, and a planted-injection recovery
  test. It does not re-adjudicate D1062_017/018 and it does not pool any
  program-1062 number.

## Geometry audit (from docs/code on disk, read before freezing)

Two distinct crosstalk geometries are documented in on-disk code, and they
must not be conflated:

1. **Inter-detector (primary here).** `d1062_xtalk.py` states: "All 18
   detectors are read out together, so a strongly saturated star on another
   detector could leave an electrical image at the same readout position on
   WFI06", and tests the four axis-flip transforms of an aggressor pixel
   (x,y) on a victim detector: (x,y), (4087-x,y), (x,4087-y), (4087-x,4087-y),
   noting "the detectors are not all mounted the same way round". The file
   gives no derivation of which transform applies to which detector pair,
   and it does not consider transpose transforms (y,x) etc. that a 90-degree
   mounting rotation would produce. Conclusion frozen here: the per-pair
   transform is NOT known a priori from on-disk code. It must be identified
   empirically per pair, measuring all 8 dihedral transforms
   {(x,y),(4087-x,y),(x,4087-y),(4087-x,4087-y),(y,x),(4087-y,x),
   (y,4087-x),(4087-y,4087-x)} on the 4088x4088 science array. The 4 flips
   are the on-disk-documented set; the 4 transposes are measured as
   geometry controls / alternatives, with the same gate.
2. **Intra-detector channel crosstalk (secondary here).**
   `d1062_shape.py` documents a different, precisely specified geometry on
   one detector: "the detector is read through 32 outputs of 128 columns
   (raw column = science column + 4), neighbouring outputs read in opposite
   directions. For the candidate's brightest pixel the columns read at the
   same instant through every other output are 128c+o (same direction) and
   128c+127-o (opposite direction)" at the same row. This is measured here
   as a secondary sample on the same images (no extra reads): for each
   aggressor, its channel c0=(xp+4)//128 and offset o=(xp+4)%128, victim
   columns 128c+o-4 (same-direction) and 128c+127-o-4 (mirror-direction) for
   all other 31 channels at the aggressor row. Coefficients are reported
   pooled per detector and per (same|mirror) kind, not per channel pair
   (31x2 positions per aggressor are the sample).

No other crosstalk geometry was found on disk. In particular, no on-disk
document states a per-pair inter-detector transform table, a nominal
crosstalk coefficient, or a correction applied in the L2 pipeline. If the
empirical transforms are not identifiable, the honest outcome is per-pair
limits for all 8 transforms plus the audit above — frozen as an acceptable
result, not a failure to be repaired by post-hoc geometry choices.

## Sample (frozen; inventory only examined before freezing)

- Program 1006 exposures: the earliest two exposures per filter (8 filters:
  f062, f087, f106, f129, f146, f158, f184, f213) by mjd_mid from
  `work/transients/followup/CT1_third_roman_visits.csv` (16 exposures,
  2026-11-09, 66.41 s except f146 60.09 s). Deterministic, no quality cut
  beyond the visit index itself; any exposure whose catalogue or image read
  fails is recorded as failed, not replaced.
- Program 1018 exposures: date-A segment exposures at sorted indices 10 and
  110 of the 216-exposure `r0101801003` segment (f146, 66.41 s, same pointing;
  the stray RA~138 exposure is not in the segment). Reported as a separate
  program group; pooled headline coefficients include both programs with the
  per-program split always tabulated alongside.
- All 18 detectors of each exposure (324 detector-exposures).

## Aggressors (frozen; from the L4 catalogue of the same exposure/detector)

Per detector-exposure, candidates must satisfy ALL: finite x_psf/y_psf and
kron_flux>0; AB_kron = 31.4-2.5log10(kron_flux) < 18.5; image_flags bit 2
(saturated, the PR920 convention) set; 30 px from every detector edge;
isolated — no other catalogue source with kron > 1% of the target's kron
within 12 px. At most 4 per detector-exposure, the 4 highest kron_flux after
isolation. Recorded: x_psf, y_psf, kron_flux, psf_flux, aper02/04 catalogue
fluxes, image_flags, ra, dec. The aggressor flux denominator for coefficients
is the L2 aperture flux measured in 03_measure.py at the aggressor centre in
the aggressor detector image of the same exposure (same aperture/sky
estimator as the victim), NOT the catalogue kron (which for saturated cores
is an extrapolation). Catalogue kron is recorded and used only for selection.

## Measurement (frozen; forced L2 pixel photometry, same exposure)

- L2 data+dq are read by HTTP range requests (own copy of the range reader in
  calio.py, copied from the published LMC persistence measurement; nothing
  written to disk for images). data * njy_per_pix = nJy/pixel.
- Aperture: pixels within r<=1.818 px of the integer centre pixel (aper02
  equivalent). Sky per pixel: median of the 10-16 px annulus (same integer
  centre). Error: 1.4826*MAD(annulus) * sqrt(N_ap + N_ap^2/N_ann).
  The median-sky estimator is biased in dense fields in absolute terms
  (see the published LMC persistence entry); it is used identically at
  centre and shifted positions, and every headline flux is a paired
  centre-minus-shift difference, so a constant sky bias cancels to first
  order. Raw centre fluxes are retained in the working table.
- Positions per aggressor (integer pixel xp=round(x_psf), yp=round(y_psf)):
  - Inter-detector: for each victim detector != aggressor detector, the 8
    dihedral transforms above. Centre position = transform(xp,yp).
  - Intra-detector (secondary): the 62 channel positions defined in the
    audit (31 channels x same/mirror), same row yp.
  - Shifted controls for EVERY centre position: (+37,-29) px and
    (-29,+41) px, clipped to the detector; a control outside
    20..4067 in either axis is invalid (recorded, that position uses the
    single remaining control; if both invalid the row is dropped from fits).
- Per row recorded: centre flux/error, shift1 flux, shift2 flux, paired
  difference F_corr = centre - mean(valid shifts), aggressor L2 aperture
  flux, catalogue distance (nearest L4 source on the victim detector of that
  exposure) to centre and to each shift, DQ state of each aperture
  (any dq!=0 pixel), saturated-pixel count (dq bit 2) in each aperture.
- Symmetric-clean row (frozen): centre and both valid shifts all have
  catalogue distance > 5 px, no dq!=0 pixel in any aperture, and zero
  saturated pixels in any aperture. Headline fits use symmetric-clean rows
  only; all-row fits are tabulated as a diagnostic.

## Coefficients and detection gate (frozen)

Per group G = (kind=inter, aggressor_det, victim_det, transform) — 18x17x8 =
2448 groups — and per secondary group (kind=intra, detector, same|mirror),
with per-target coefficient c_i = F_corr_i / F_agg_i (F_agg = L2 aggressor
aperture flux, same exposure):

- n_clean, median c_i, diff-of-medians coefficient
  DOM_c = (median centre flux - median shift-mean flux) / median F_agg,
  each with a seeded bootstrap standard error over targets (400 resamples,
  seed 20261214).
- A group is a **crosstalk detection** iff ALL hold (symmetric-clean rows):
  n_clean >= 15; median c_i > 0; DOM_c > 0; median c_i > 3 x its bootstrap
  SE; DOM_c > 2 x its bootstrap SE. (2448 inter groups are tested; at a
  3-sigma median gate the expected false-positive count under the null is
  of order a few, and every detection is reported with its group count so
  the trials factor is explicit. No post-hoc threshold change is allowed.)
- **Geometry identification** for an inter pair: among the 8 transforms of
  that (aggressor,victim) pair, the detection's transform must also have the
  largest DOM_c. If detections occur at >1 transform for a pair, or the
  largest-DOM_c transform is not a detection, the pair geometry is reported
  as ambiguous/unidentified in the entry, with all 8 coefficients tabled.
- If no group passes, the result is per-pair upper limits: the 95% one-sided
  limit on c is reported as median c_i + 1.64 x bootstrap SE (and likewise
  for DOM_c), per group, plus pooled limits per victim detector, per
  aggressor detector, and per transform. Limits are a frozen acceptable
  headline.
- Pooled summaries (always reported, never claimed as detections unless the
  per-group gate passes): median c_i per victim detector (over aggressors),
  per aggressor detector, per transform, per program, per filter.

## Planted injection recovery (frozen)

Standalone test (03b_planted.py), run with the same aperture code path as
03_measure.py: take a bright saturated aggressor stamp (21x21 px,
sky-subtracted) from a real 1006 aggressor-detector image; plant scaled
copies at known coefficients c in {5e-5, 2e-4, 1e-3} at catalogue-clean
positions (nearest catalogue source >12 px) in victim-detector images of the
same exposure; measure paired-difference aperture flux at each plant and its
two frozen shifts; recovered c = F_corr / F_agg(L2). Report per-plant
recovered/planted ratio (median and range, n>=9 plants). The measurement is
only claimed sensitive to coefficients at/below the smallest planted c whose
median recovery ratio lies in [0.5, 2.0]; sensitivity below that floor is
stated as untested, not assumed.

## Controls summary (frozen)

Shifted-position controls (above) are the primary control. The 7 non-detected
transforms per pair, the intra-detector sample, the per-program split, and
the all-row vs symmetric-clean comparison are the secondary controls. A
signal that appears equally in shifted controls or at all 8 transforms is
reported as a control-level systematics floor, not crosstalk.

## Machine, deliverables, credit

1 computing worker at a time; load gates for this task: wait while the
1-minute load is >= 40 before starting a compute step, never start at
>= 48 (read via uptime//proc/loadavg in run_gated.sh); nice -n 19 ionice -c3;
thread env vars = 1 set before numpy/scipy import in every script. Own
folders only: code/muse_lmccrosstalk/, work/muse_lmccrosstalk/,
skydex/muse_lmccrosstalk/. No git, no PR, no publication by the agent.
Draft entry credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made. No
threshold, sample, transform, or gate may be changed after victim fluxes are
measured except by dated amendment stating what was seen.

Amendment 2026-12-14 (dedup clarification only, made while 03_measure.py was
running on its first exposures; no LMC victim flux had been examined and no
threshold, sample, transform, or gate changes): a parallel wave of
field-specific crosstalk agents materialised on kurn after the freeze above
(muse_1007crosstalk, muse_1043crosstalk, muse_1061crosstalk,
muse_bulgecrosstalk, muse_commissioningcrosstalk, muse_eclipticcrosstalk,
muse_kepcrosstalk, muse_m13crosstalk). Their frozen RULES headers scope them
to programs 1007, 1043, 1061, 1054, 1049/1062/1084, 1020/1083, Kepler and
1055 respectively. None claims the LMC programs 1006/1018, so this
measurement remains the unique LMC-field crosstalk coefficient measurement
and is not a duplicate of any of them. The earlier statement that no muse_*
crosstalk agent existed was true at the dedup search time, before that wave
materialised.

Amendment 2026-12-14 (mechanics bugfix, after the first 03_measure.py run
completed with 0 rows and before any fit, selection, or threshold decision):
pandas inferred the prog column of aggressors.csv as int64, so the string
comparison AG.prog==prog matched nothing; every exposure printed "rows 0"
and no victim flux was ever measured or examined (the run read and discarded
324 detector images). Fix: read prog/exp/filt as str in 03_measure.py and
03b_planted.py, and raise if an exposure matches zero aggressors. Also raise
the calio range-read parallelism from 4 to 6 chunks in 03_measure.py
(mechanics only; identical bytes). No sample, target, aperture, transform,
control, or gate changes. The measurement is rerun in full under this fix.

Amendment 2026-12-14 (mechanics bugfixes, after the first 04_fit.py run and
before any usable fit, figure, or entry existed; that fit is discarded in
full): (1) pandas attribute shadowing — `.transform` on a DataFrame resolves
to the DataFrame.transform method, not the transform column, which crashed
05_fig.py (KeyError: False) and corrupted printed transform labels in
04_fit.py; all accesses are now bracket accesses. No threshold used the
shadowed attribute in a valid computation (the fit it fed produced NaN
medians, see (2), and was discarded). (2) Non-finite aggressor denominators:
344 of 1296 aggressor instances (the brightest sample members; median
catalogue kron about twice that of the finite sample) have non-finite L2
aperture flux from the 03_measure.py sky-annulus requirement, so their
victim rows (68,112 of 256,608) form no coefficient. The first fit let these
propagate through np.median and returned NaN medians for every group, which
is why it is discarded. Fix: coefficient fits use rows with finite positive
fagg_L2 (counted as n_used alongside n_clean); the detection gate now
requires n_clean>=15 AND n_used>=15 (strictly stronger than frozen). Pooled
medians likewise use finite rows only. No sample, aperture, transform,
control, or significance threshold changes; 03_measure.py and
03b_planted.py are unchanged by this amendment. The planted test result is
retained exactly as frozen-run, including its failure at 5e-5 and 2e-4
(median ratios -6.4 and -0.9; at 1e-3 median ratio 0.62 with wide scatter);
sensitivity wording in the entry follows the frozen planted rule and states
the scatter plainly.
