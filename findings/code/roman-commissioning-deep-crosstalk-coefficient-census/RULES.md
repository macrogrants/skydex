# Deep-field (1049/1062/1084) detector-to-detector crosstalk coefficient census — frozen rules

Date frozen: 2026-12-14, before any deep-field victim-detector pixel flux,
crosstalk coefficient, or ghost-position measurement is computed for this
analysis. The only deep-field data examined before freezing are exposure
metadata (counts, filters, quality, dates from the read-only inventories
`data/index/exposures_1049.csv` (48 exposures), `exposures_1062.csv` (96),
`exposures_1084.csv` (445)) and the geometry precedents
`code/transients2/d1062_xtalk.py` (mirror positions 4087-x / 4087-y over the
other 17 detectors of the same exposure) and
`code/transients2/d1062_shape.py` (32-output readout geometry). No deep-field
victim flux from those scripts exists for this census; they vet two named
1062 candidates (D1062_017/018) and measure no coefficient.

## Novelty / dedup (checked 2026-12-14 before freezing; 00_audit.py on kurn)
- Own folders code/muse_commissioningcrosstalk/, work/muse_commissioningcrosstalk/,
  skydex/muse_commissioningcrosstalk/ were absent on kurn before this agent
  created them.
- Wave-30 per-field crosstalk siblings materializing on kurn
  (muse_1007crosstalk with frozen RULES for program 1007 only;
  muse_1061crosstalk, muse_bulgecrosstalk, muse_kepcrosstalk,
  muse_m13crosstalk folders) are scoped to their own programs/fields.
  Program 1061 crosstalk is a separate sibling scope. This census is the
  deep fields 1049/1062/1084 only, and estimates coefficients per detector
  pair by program and filter; no sibling measures those programs.
- `grep -ri crosstalk` precedent found only the program-1062 candidate
  vetting scripts above and unrelated crossmatch findings
  (roman-commissioning-gaia-dr4-crossmatch-nulls, roman-cross-survey-8band-sn-search-limits
  in skydex_repo/findings). No crosstalk coefficient table or deep-field
  crosstalk entry exists in the Skydex index files searched, and
  `code/skydex/match.py --program 1049|1062|1084` listings (audit.json)
  contain no crosstalk-coefficient entry. If a duplicate on-disk coefficient
  product is found later, this agent scoped-stops and reports instead.
- Persistence/latent measurements (same detector, later exposure) are a
  different mechanism and are not pooled or re-measured here; crosstalk is
  simultaneous electrical coupling between detectors in the same exposure.

## Question (frozen)
In a single Roman WFI exposure all 18 detectors are read out together. A
bright source on a source detector S may leave an electrical ghost at the
corresponding readout position on another detector V, with flux
approximately c(S->V) times the source flux. This census estimates
c(S->V) for all 18x17 = 306 ordered detector pairs in each of programs
1049, 1062 and 1084 (and pooled across the three deep programs as a
secondary grouping), from forced Level-2 pixel photometry at the four
candidate readout mappings (same, x-mirrored, y-mirrored, both-mirrored),
against shifted-pixel controls on the victim detector. It is a
measurement/limits entry: no new source is claimed under any outcome, and
no detector-pair correction is recommended unless it passes the frozen
gate below. Coefficients are reported per program and per filter
(descriptive splits) alongside the pooled program coefficients; pairs are
never pooled across programs into a headline coefficient without the
per-program table being reported alongside.

## Sample (frozen algorithm, from the read-only inventories only)
- Programs 1049, 1062, 1084; imaging filters only (1084 PRISM excluded);
  quality OK.
- Per (program, filter), exposures in chronological order; select k
  evenly spaced indices unique(round(linspace(0, n-1, k))) with frozen k:
  1049: F062 k=5, F158 k=5 (n=24 each);
  1062: F062/F087/F106/F129/F158/F184 k=2 each (n=16 each);
  1084: F087 k=2 (n=20), F106 k=3 (n=24), F129 k=3 (n=48), F158 k=7 (n=229),
  F184 k=5 (n=108).
  Expected total 10 + 12 + 20 = 42 exposures, all 18 detectors,
  756 detector-exposures. Deviations (missing files) are reported, not patched.

## Source targets (from the L4 catalogue of the source detector-exposure)
Per sampled detector-exposure, from catalogue columns x_psf, y_psf,
kron_flux, psf_flux, aper02_flux, aper04_flux, image_flags, ra_psf, dec_psf:
- bright (primary): finite x_psf/y_psf in [80, 4008] px, kron_flux > 0,
  AB_kron = 31.4 - 2.5*log10(kron_flux) < 17.0; no other catalogue source
  with kron_flux > 1% of the target within 12 px on the source detector;
  at most 6 per (exposure, detector), the 6 brightest by kron_flux.
  (AB < 17 rather than < 16 because the deep fields are sparse at AB < 16;
  AB bins <15, 15-16, 16-17 are reported as descriptive splits, so any
  threshold dependence is visible, not hidden.)
- mid control: AB_kron in [18, 19], same geometry/isolation; at most 2 per
  (exposure, detector), seeded shuffle seed 20261214.
- faint control: AB_kron in [19, 20], same geometry/isolation; at most 2
  per (exposure, detector), seeded shuffle seed 20261214.
Saturation flag: catalogue image_flags bit 2 (saturated), plus a
pixel-level flag from DQ bit 2 inside the source aperture.

## Measurement (forced L2 pixel photometry, per target)
L2 *_cal.asdf data+dq read by HTTP range requests (own calio.py copy of
code/transients2/calio.py; nothing written to disk for images).
data * njy_per_pix = nJy per pixel.
Aperture flux: pixel-centre aperture sums at r = 1.818 px (primary,
aper02-equivalent) and r = 3.636 px (secondary), sky per pixel =
iteratively 3-sigma-clipped MEAN of the 10-16 px annulus excluding pixels
within 3 px of any victim-detector catalogue source centre; error from
the clipped-annulus MAD propagated through the aperture.
Measured at every target:
- source aperture fluxes and peak pixel (3x3 maximum minus sky) on S;
- for each victim V != S and each mapping m in {same (x,y),
  xmirror (4087-x,y), ymirror (x,4087-y), both (4087-x,4087-y)}: victim
  aperture fluxes and peak at the mapped position, provided the mapped
  centre is in [64,4024] px and both shifted controls (+37,-29) px and
  (-29,+41) px relative to the mapped centre are in [24,4064] px (else
  the row is recorded as out of bounds and excluded from fits);
- victim catalogue contamination covariates: nearest victim-catalogue
  source distance and aper04_flux at the centre and at each shifted
  control, and DQ counts in each aperture.
A row is clean for the primary fit iff: no DQ flag (dq != 0) inside the
r = 1.818 px aperture at centre, shiftA, or shiftB on the victim, and the
victim centre is not contaminated (no victim-catalogue source within
2.5 px of the centre with aper04_flux > 0.005 * source kron_flux and
aper04_flux > 10 * its error). A row is symmetric-clean iff additionally
no victim-catalogue source lies within 3 px of centre, shiftA, or shiftB.

## Estimator and frozen gate (per detector pair and mapping)
Primary excess per row: E = victim_flux02 - mean(shiftA02, shiftB02);
ratio R = E / source_flux02 (rows with source_flux02 > 0 only).
Coefficient definition (operational, stated in the entry): R is the
ratio of the measured victim aperture signal to the measured source
aperture signal in the same exposure and aperture. For a saturated source
the source aperture sum is truncated by saturation in the same way the
electrical readout signal is, so R is the aperture crosstalk coefficient
of the readout signal; the unsaturated-source split gives the
linear-regime coefficient and is reported alongside.
Per (program, source, victim, mapping) group over the pooled bright
sample (filters pooled within a program; per-filter splits descriptive):
- n_clean, diff-of-medians DOM = median(victim02) - median(shift-mean02),
  paired-diff median = median(E), coeff = median(R), each with a seeded
  bootstrap standard error (400 resamples, seed 20261214) over targets;
  the symmetric-clean DOM is also computed.
- A (program, pair, mapping) is a crosstalk DETECTION iff ALL hold:
  n_clean >= 20; DOM > 0; paired-diff median > 0; coeff > 0;
  DOM > 3 x bootstrap SE(DOM); coeff > 2 x bootstrap SE(coeff);
  symmetric-clean DOM > 0.
  Per program there are 306 pairs x 4 mappings = 1224 tests (3667 across
  the three programs, plus the pooled-all-deep grouping reported
  separately); the 3-sigma DOM arm gives an expected false-positive count
  below about 2 per 1224 under the null, and the observed count is
  reported against that expectation with no post-hoc threshold change.
  Everything failing any arm is a bracketed limit (coeff and DOM tabulated
  with errors), not a detection.
- Pooled-by-mapping (per program and all-deep), per-filter, per-sample
  (bright/mid/faint controls), and per-(saturation x AB-bin) coefficients
  use the identical estimator and are reported with the identical gate
  (n >= 20 arm included); per-filter and AB-bin splits are descriptive
  unless they pass it. No per-pair coefficient is headlined from a split
  whose clean and symmetric-clean DOMs disagree in sign without stating so.
- Secondary (tabulated only): r = 3.636 px coefficients by the same
  estimator per mapping pooled; peak-pixel ratio median per mapping pooled.

## Controls (frozen, reported before any headline use)
- Mirrored-vs-same geometry control: the four mappings are mutually
  controlling; the pooled per-mapping coefficients show which geometry,
  if any, carries signal. A mapping is not selected post hoc per pair:
  all four are tabulated for every pair.
- Shifted controls: shiftA/shiftB raw medians pooled (expected ~0 after
  sky subtraction); the excess is always centre minus shifted mean.
- Faint (AB 19-20) and mid (AB 18-19) source controls: DOM and coeff by
  the identical estimator. A linear crosstalk gives a brightness-
  independent coeff and DOM scaling with source flux; a DOM that does
  not scale, or a coeff present only in the faint control, is reported
  as evidence against a genuine electrical coefficient.
- Saturation split: saturated vs unsaturated bright sources separately.
- Planted recovery (standalone script, before headline use): real
  bright-star sky-subtracted stamps from a source image, scaled by known
  coefficients 0, 5e-5 and 2e-4, added at empty (catalogue-clear, DQ-clean)
  pixels of a victim image in the same exposure, recovered with the
  identical aperture/shift estimator. PASS iff the median recovered/expected
  ratio at 2e-4 lies in [0.7, 1.3] and the pooled-nonzero median lies in
  [0.5, 1.5] with medians increasing in planted coefficient. Planted
  failure voids any detection claim (limits only).
- Within-detector channel crosstalk (32 readout outputs of one detector,
  the d1062_shape.py geometry) is NOT measured here (stated limitation);
  latents/persistence are a same-detector, later-exposure effect and are
  separated by construction (simultaneous readout, different detector),
  so the predecessor-exposure latent test does not apply to a coefficient
  (no single-date faint source is claimed).

## Machine, deliverables, credit
kurn only, NO Mac compute (file writing/viewing on the Mac is not
compute; all execution via ssh on kurn). 1 computing worker. Gates:
wait while the 1-minute load is >= 40 before starting a compute step,
never start at >= 48; nice -n 19 ionice -c3 where available; thread env
vars = 1 set before numpy/scipy import in every script. Own folders only:
code/muse_commissioningcrosstalk/, work/muse_commissioningcrosstalk/,
skydex/muse_commissioningcrosstalk/. No git, no PR, no publication by the
agent. Retained footprint <= 2 GB; no cal images retained.
Draft entry credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made. None at
freeze time.

## Amendment A1 (2026-12-14, mechanics only, before any target measurement)
Object keys use the lowercase filter component (`_f158_cal.asdf`,
`_f158_cat.parquet`, per `data/index/keys.tsv`); the exposure inventories
list `F158`. The first 02_select attempt used the uppercase component,
every L4 HEAD returned 404 without a Content-Length header, zero targets
were selected and no victim flux was measured; the chain was stopped.
Fix: lowercase the filter component in L2/L4 keys in 02_select.py,
03_measure.py and 05_planted.py. Grouping labels keep the inventory
uppercase form. No threshold, sample, mapping, shift or gate changed.
What had been measured at amendment time: exposure metadata only, plus
the failed HEAD attempts (run_all_attempt1.log).

## Amendment A2 (2026-12-14, mechanics only, after selection, before measurement)
`DataFrame.sample` is a pandas method, so `T.sample`/`M.sample` attribute
access collided with the `sample` column and 02_select.py crashed in its
summary lines AFTER targets.csv and cats.csv.gz were written complete
(7,503 targets, 42/42 exposures). Fix: use `T["sample"]`/`M["sample"]`
column access in 02_select.py, 04_fit.py, 05_planted.py, 07_entry.py
(namedtuple `t.sample` in 03_measure.py is unaffected). The selection
itself is not rerun; select_summary.txt is regenerated from the written
targets.csv by the patched summary step. No victim flux had been measured
at amendment time.

## Amendment A3 (2026-12-14, mechanics only, before measurement)
03_measure.py pre-groups cats.csv.gz once by (exp, det) instead of
filtering the full frame 18 times per exposure. Identical trees/rows;
no measurement definition changed. No victim flux had been measured.

## Amendment A4 (2026-12-14, mechanics only, before any completed measurement)
dq_counts stamped the uint32 DQ image through the float NaN-padding stamp
helper, so bitwise-and on the padded float stamp raised TypeError at the
first source measurement (no exposure completed, no partial written).
Fix: nan_to_num(nan=1) and cast to uint32 inside dq_counts (padded
off-detector pixels count as flagged, the conservative direction).
Identical counts for in-detector stamps. No other change.

## Amendment A5 (2026-12-14, mechanics only, after measurement, before planted/fit)
03_measure completed all 42 exposures (510,204 rows) using
prog=str(er.prog) for keys. On read-back pandas infers the prog column as
int, so string comparisons in 05_planted/04_fit/06_fig/07_entry matched
nothing (planted crashed on an empty slice before reading any image).
Fix: astype(str) on prog after every read_csv of exposures_sample /
measurements / pairs / groups, and string comparison in 05_planted.
No row, coefficient or gate definition changed; the measurement table is
not regenerated.

## Amendment A6 (2026-12-14, mechanics only, after fit; planted rerun)
The first planted run found only 1 of 36 intended positions: it required
an entirely DQ-zero 41x41 box, which essentially never occurs (sparse DQ
flags everywhere), so PASS=False carried no estimator information. The
frozen RULES define DQ-clean at the aperture level (the primary-fit
clean definition: no DQ inside the aperture at centre/shift positions).
Fix: position finder requires DQ-zero 7x7 boxes at centre and both
shifted positions (plus the unchanged >=30 px catalogue-clear rule).
Planted coefficients, positions intent (12 per program), estimator and
PASS bounds are unchanged; only 05_planted.py is rerun. The fit is
rerun only for Amendment A7 and must reproduce identical coefficients
(fixed seed); any difference will be reported, not hidden.

## Amendment A7 (2026-12-14, mechanics only)
summary.json's by_mapping_prog dict was keyed by mapping alone, so later
programs overwrote earlier ones (tables.txt itself was correct).
Fix: key by (prog, mapping) in 04_fit.py. Summary only; no coefficient,
gate or table row changes.
