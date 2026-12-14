# muse_1026crosstalk RULES - FROZEN 2026-12-14 before victim counting
Amendments after this file must be dated with reason and state what had
already been seen. No git/PRs by this agent. Compute on kurn only,
1 worker. Gates (task brief): wait while 1-min load >=40 before each
compute unit (exit 3, rerun resumes); NEVER start a unit at >=48
(exit 4). nice -n 19 ionice -c3. OMP/OPENBLAS/MKL/NUMEXPR threads =1
set before numpy import in every script and in run_all.sh. Disk:
fetch each _cal.asdf by HTTP range reads (remote/full fallbacks
deleted after parsing); retain only chunk tables, never images.

## Topic and dedup (checked 2026-12-14)
Crosstalk ghost COEFFICIENT measurement, program 1026, single
exposure. Dedup: this agent covers program 1026 ONLY. Sibling
crosstalk measurements exist for other programs (1087 kepcrosstalk
PR1476 method, 1020+1083 ecliptic, 1043, 1007, LMC, bulge,
commissioning) and are NOT re-measured or pooled here; their frozen
readout geometry is reused. Program-1062 transient vetting
(d1062_xtalk.py) measured no coefficient. grep -ri crosstalk over
code/, work/, skydex/ shows no muse_1026crosstalk folder and no
1026 crosstalk entry/ measurement before this run. This entry
measures coefficients/limits; it claims no sky source.

## Sample (frozen)
ONE exposure x 18 detectors = 18 detector-exposures, F146,
101.19905 s:
- r0102601001001001001_0001 (2026-10-23, MJD mid 61336.170,
  target RA 282.25 Dec +38.333, index exposures_1026.csv).
This is the sole exposure in the read-only 1026 exposure index
(1 data row). Epoch controls are NOT feasible: there is no second
1026 exposure/epoch in the index, so no exposure-split or
epoch-split consistency test can be formed and none is claimed.
00_inventory.py re-lists the public 1026 L2 bucket, confirms this
exposure ID exists with 18 F146 cal files, fetches only its wfi01
_wcs.asdf header (time, exptime, filter, pointing), and reports
no victim-position flux. Aggressor-side scale (saturated counts,
median ERR, median recorded excess) is recorded per detector by
11_passA_intra.py chunks.

## Readout geometry (frozen, from kepcrosstalk / d1062_shape.py)
Science image 4088x4088. Read through 32 outputs of 128 columns;
raw column = x + 4; output c = (x+4)//128; offset o = (x+4) % 128.
Neighbouring outputs expected to read in opposite directions.
Intra families (same detector, same row, every other output ch):
ALT-A off=o if (ch-c) even else 127-o; ALT-B flipped; SAME off=o;
MIRR off=127-o. Inter families (other 17 detectors, same exposure):
SAMEPOS (x,y); XMIRR (4087-x,y); YMIRR (x,4087-y); XYMIRR both.
306 ordered detector pairs x 4 families. All frozen, none selected
after seeing victims.

## Aggressor gate (frozen, aggressor side only)
DQ SATURATED bit (2); SCI/ERR finite, ERR>0; recorded excess
a = SCI - blockmed128(SCI) > 0; interior 20..4067 both axes.
a is RECORDED saturated excess (clipped at saturation): every
coefficient is per unit recorded excess, with
C_recorded = C_true * a_true/a_recorded exceeding C_true in
magnitude. No victim information enters selection.

## Victim gate (frozen, identical for real and controls)
In bounds, finite SCI, finite ERR>0, DQ==0, no saturated pixel
within Chebyshev distance 3 in victim detector (3-iteration 3x3
dilation), not the aggressor itself. v = SCI - blockmed128,
sigma = ERR, same data units.

## Controls (frozen, every family)
INTRA row shifts dy in {+37,-37,+101,-101} through same column
mapping. INTER shifted aggressor coords (+37,+101) and (-101,+37)
before family transform. Identical gates. Mirrored families
(SAMEPOS/XMIRR/YMIRR/XYMIRR; ALT-A/ALT-B, SAME/MIRR) are reported
beside each other as internal null comparisons.

## Estimator and detection rule (frozen)
Weighted least squares through origin v = C a, no outlier
rejection. sigma_cons = max(sigma_formal, RMS matched shifted-
control coefficients, |C_flipped|/2 for intra).
Detection iff ALL: |C| >= 4 sigma_cons AND |C| >= 4 sigma_formal
AND cluster-parity split consistency (connected saturated
component id mod 2; both parity halves same sign as pooled and
each |C_par| >= 2 sigma_cons_par, with sigma_cons_par built the
same way per parity). Parity replacement for the unavailable
exposure split is stated in every table/claim; single-exposure
cross-sectional aggressor/victim measurement is feasible, epoch
controls are NOT feasible and are not claimed.
Otherwise LIMIT |C| < 2 sigma_cons. Pooled per family and
per-pair tables (992 intra output pairs/family; 306 ordered
detector pairs/family) are the primary product.

## Planted recovery (frozen; same code path)
Real wfi01/wfi02 frames of the single exposure in memory. 240
quiet positions, distinct rows, planted excess 2000 x median ERR.
INTRA ALT-A C in {0,1e-4,3e-4,1e-3,3e-3}; INTER SAMEPOS
wfi01->wfi02 C in {0,1e-3}. Pass: |C_rec-C_true| <=
max(0.35 C_true, 3 sigma) for C>=3e-4 intra, C=1e-3 inter.

## Two-pass mechanics (frozen)
Pass A per detector (18 units): aggressors + INTRA aggregates
keyed (det,c,ch,family,control,cluster-parity). Pass B per victim
detector (18 units): INTER aggregates keyed
(Da,Dv,family,control,cluster-parity of aggressor) using Pass-A
aggressor lists. Each unit gates, resumable (existing chunk =
skip), prints load. Aggregates retained, not images.

## Limitations pre-stated
Single exposure (18 det-exp), F146, 101.19905 s only; no epoch,
filter, or time dependence; coefficients per recorded (clipped)
excess; saturated aggressors cluster in star cores (parity split,
shifted controls, flipped families are safeguards; sigma_formal
alone never headline); persistence/latents are a different
mechanism not measured here; latent test for sky sources N/A
(no sky source claimed).

## Amendment 2026-12-14 (after first planted run; text/generator only)
Planted intra recovery on the wfi01 substrate has slope 1.000 with a
constant +1.009e-04 coefficient offset shared by every family and
row-shift control at zero planting (a substrate victim-flux offset at
the planted amplitude), while inter SAMEPOS zero is consistent with
zero. The frozen pass criterion and all detection thresholds are
UNCHANGED; the offset is reported in the entry and not subtracted
from any measured coefficient. No real-data victim result was
recomputed under this amendment; only 16_make_entry.py text was
extended with this diagnostic and a per-family detection count.
