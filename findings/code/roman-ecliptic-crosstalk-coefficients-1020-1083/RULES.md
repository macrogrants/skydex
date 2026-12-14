# Ecliptic crosstalk coefficients (programs 1020 and 1083) — frozen rules

Date frozen: 2026-12-14 (kurn clock date), BEFORE any crosstalk victim-pixel
flux, victim-minus-shifted difference, or crosstalk coefficient is measured
for programs 1020/1083. The only data examined before freezing are exposure
times, filters, pointings and segment structure from the public-bucket audit
already published for the ecliptic persistence measurement (programs
1020/1083 exposure-time strata 120.17 s, 306.76 s, 294.11 s), and the
readout-geometry notes in the program-1062 candidate vetting code
(`code/transients2/d1062_shape.py`, `d1062_xtalk.py`). No victim flux at any
crosstalk position in 1020/1083 has been computed.

## Novelty / dedup (checked 2026-12-14 before freezing)
- `grep -ri crosstalk` over the project tree (Mac checkout, 2026-12-14):
  hits only in `code/transients2/d1062_xtalk.py` and
  `code/transients2/d1062_shape.py` — a candidate-specific veto test for two
  program-1062 difference candidates (D1062_017/018), not a coefficient
  measurement, and not programs 1020/1083.
- No `code/muse_eclipticcrosstalk/`, `work/muse_eclipticcrosstalk/` or
  `skydex/muse_eclipticcrosstalk/` folder existed at freeze time; no other
  `muse_*crosstalk*` agent exists on disk. A kurn-side tree grep and Skydex
  index check are repeated by `01_inventory.py` output notes only as a
  record; the measurement below does not depend on their outcome beyond the
  stop rule: if a published 1020/1083 crosstalk-coefficient measurement is
  found there, stop and report instead of measuring.
- Published persistence/latent work (PR920 deep fields; ecliptic persistence
  at 120/294/307 s) measures a different effect (successive-exposure latent
  charge at the predecessor pixel) and is not re-measured or pooled here.
  This entry measures same-exposure electrical crosstalk only.

## Strata (never pooled across strata in any headline number)
- S120: program 1020, exposure time 120.174 s (within 1 s).
- S307: program 1020, exposure time 306.760 s (within 1 s).
- S294: program 1083, exposure time 294.110 s (within 1 s).
Headline coefficients, gates and figures are reported per stratum. A pooled
number across strata is never computed. Within a stratum, pooling across
pairs (detector/channel pairs) is reported only as a labelled sensitivity
summary, never as a per-pair coefficient.

## Exposure selection (01_inventory.py, deterministic)
Enumerate every on-disk Level-4 catalogue exposure of programs 1020 and
1083 from the public bucket; fetch wfi01 schema metadata (start, exposure
time, filter, pointing) by HTTP range reads. Segment = exposure id without
the final `_NNNN` suffix; segment size = exposures in that segment.
Selected exposures: per stratum and per filter in {f062, f106, f158} (the
filters common to all three strata), the earliest-start exposure whose
segment size is at most 4 (this excludes the 24/48-exposure 1083 stare
segments; crosstalk is within-exposure, but the strip/field segments give
independent pointings per filter). Expected: 9 exposures, 3 per stratum.
If a (stratum, filter) cell has no qualifying exposure it is recorded as
missing and the stratum proceeds with the remaining filters; no substitute
filter is added after seeing results.

## Source selection (02_select.py, from Level-4 catalogues of the 9 exposures)
Per selected exposure and detector (all 18): finite x_psf/y_psf; kron_flux
> 0; AB(kron) = 31.4 - 2.5*log10(kron_flux) < 19.0; 60 px from every
detector edge; no other catalogue source with kron_flux > 1% of the target
within 12 px (isolation, as in the ecliptic persistence selection). At most
the 20 brightest (largest kron_flux) per (exposure, detector). Recorded:
x_psf, y_psf, kron_flux, AB, image_flags (saturated = bit 2), ra, dec.
Expected sources per stratum: up to 3 exp x 18 det x 20 = 1080 before
measurement-level exclusions.

## Crosstalk geometries (frozen; readout geometry from the 1062 vetting code)
Detector science arrays are 4088 x 4088. A detector is read through 32
video channels of 128 raw columns; raw column = science column + 4;
neighbouring channels read in opposite directions. For a source at integer
pixel (sx, sy) (catalogue x_psf/y_psf rounded to nearest integer):

Family INTRA (within the source detector, same exposure, same row):
channel of source c0 = (sx+4)//128, offset o = (sx+4)%128. For every other
channel c != c0 (31 channels):
- kind "same": victim science column vx = 128*c + o - 4, vy = sy
  (read at the same instant through a same-direction channel);
- kind "mirror": vx = 128*c + (127 - o) - 4, vy = sy
  (read at the same instant through an opposite-direction channel).
Pair id: `ch{c0:02d}->ch{c:02d}_{kind}` (32 x 31 x 2 = 1984 nominal pairs).

Family INTER (source detector -> other detectors, same exposure):
all 17 other detectors, at the four readout-position transforms tested in
the 1062 detector-to-detector veto (detectors are not all mounted the same
way round): same (sx, sy); flipx (4087-sx, sy); flipy (sx, 4087-sy);
flipboth (4087-sx, 4087-sy).
Pair id: `wfi{sd:02d}->wfi{vd:02d}_{transform}` (18 x 17 x 4 = 1224 nominal
pairs). The INTER family is exploratory by transform: the four transforms
are tested symmetrically and no transform is singled out post hoc.

## Victim eligibility and shifted controls (frozen)
A victim position is measured only if ALL hold:
- victim centre (integer) is at least 40 px from every edge of the victim
  detector (so the 33x33 stamp fits);
- no Level-4 catalogue source in the victim detector/exposure within 18 px
  of the victim centre (any flux; real sky light excluded);
- at least one shifted control is eligible: positions victim+(37,-29) and
  victim+(-29,+41) px, each requiring the same 40 px edge rule and the same
  18 px catalogue-empty rule in the victim detector.
Corrected victim flux per source-victim measurement:
F_corr = F_victim - mean(F_shiftA, F_shiftB over eligible shifts), errors
in quadrature. The per-source control coefficient (for the gate below) is
the same quantity computed with the victim replaced by the shift mean,
i.e. control_i = mean(F_shifts)/F_source is NOT used; the paired control
coefficient is defined in the fit section. Shifted positions are
controls only; they are never reported as victims.

## Measurement (03_measure.py, forced Level-2 aperture photometry)
Level-2 *_cal.asdf data+dq read once per (exposure, detector) by HTTP range
requests (own copy of the range reader in calio.py; nothing written to
disk). data * njy_per_pix (file meta) = nJy/pixel. Integer-centre aperture
photometry identical in form to the ecliptic persistence measurement
except for integer centres: aperture r <= 1.818 px (aper02 equivalent);
sky per pixel = median of the 10-16 px annulus using only pixels with
dq == 0 (at least 100 such pixels required, else the measurement is
invalid); error = annulus MAD sigma propagated as
sigma*sqrt(npix + npix^2/nann). Measured: source aperture flux02 and peak
pixel (centre pixel minus sky) in the source image; victim and shifted
flux02/err02 and aperture DQ counts (ndq = pixels with dq != 0 in the
aperture) in each victim image. Source flux must be finite and > 0, else
the source contributes no measurements. Coefficient per measurement:
R_i = F_corr_i / F_source,02. Resumable per-exposure chunks in
work/muse_eclipticcrosstalk/chunks/.

## Planted recovery (03b_planted.py, standalone, frozen)
Take the brightest selected source stamp (21x21, median-subtracted) in the
first S120 exposure. For 12 trials at catalogue-empty fake source positions
(seed 20261214): plant stamp x coeff_injected at the computed victim
position (4 INTRA-same, 4 INTRA-mirror with the stamp flipped left-right,
4 INTER-flipx into another detector), coeff_injected cycling through
{+1.0e-3, +4.0e-4, -6.0e-4}. Measure with the identical aperture code on
the planted image copy; recovered = F_corr / F_source_meas (source flux
measured on the unplanted source image). Gate: at least 10 trials
recovered and median(recovered/injected) within [0.7, 1.4]. The planted
result is reported whatever it is; a failed planted gate voids any
detection claim (numbers become limits).

## Fits and frozen detection gates (04_fit.py)
Clean rows: victim ndq == 0, every used shifted control ndq == 0, finite
fluxes/errors, F_source > 0. Per (stratum, family, pair) and per
(stratum, family, pair, saturated-subset) where saturated-subset means the
catalogue image_flags bit 2 of the source:
- n_clean; median R with R_i = (F_victim,i - mean(F_shifts,i))/F_source,i;
  bootstrap SE of median R (400 resamples of sources, seed 20261214);
- control statistic: raw shifted coefficient S_i = mean(F_shifts,i) /
  F_source,i (expected ~0), summarised by its median over the same clean
  sources, with the same bootstrap. The headline coefficient R_i is
  already the paired victim-minus-shifted difference.
Detection gate for a pair (ALL must hold):
- n_clean >= 25;
- |median R| > 3 x bootstrap SE(median R);
- |median S| < |median R| / 2 (shifted controls sit below half the victim
  signal, so the correction is not driving the result);
- median of the raw victim coefficients V_i = F_victim,i / F_source,i has
  the same sign as median R (the uncorrected victim signal agrees).
Pairs passing all four are "detected pairs" for that stratum/subset.
Negative coefficients are allowed (known H4RG behaviour); the gate is
two-sided. Also reported per stratum (never across strata): family
summary over pairs (n pairs tested with n>=25, n detected, distribution of
median R), INTER summaries by transform, INTRA summaries by channel
separation |c-c0| in bins {1, 2, 3-4, 5-8, 9-31} x kind, and the
saturated-subset analogue of the pair table. Weighted means are
supplementary diagnostics only, never headline coefficients.

## Figures (05_fig.py)
Main figure: per stratum x family, pair median R versus pair grouping
(INTRA: channel separation, same/mirror distinguished; INTER: transform),
with detected pairs highlighted. Stamp figure: for the pair with the
largest |median R|/SE per (stratum, family) among n>=25 pairs, one actual
measured source closest to the pair median R: source stamp, victim stamp,
shift-A stamp (labelled detected or not per the frozen gate). Planted
recovered-vs-injected points are included in the main figure or tables.

## Machine, deliverables, credit
kurn only, NO Mac compute (scripts authored in the synced tree and scp'd;
every execution runs on kurn). 1 computing worker at a time. Gates: wait
while the 1-minute load is >= 40 before starting a compute step, never
start at >= 48. nice -n 19 ionice -c3; thread env vars = 1 set before
numpy/scipy import in every script. Own folders only:
code/muse_eclipticcrosstalk/, work/muse_eclipticcrosstalk/,
skydex/muse_eclipticcrosstalk/. No git, no PR, no publication by the agent.
Draft entry credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Amendments, if any, will be dated below this line with reasons, and will
state what had already been measured when the amendment was made.

## Amendment A1 — 2026-12-14 (measured-source QA; planted stamp source)
Made after 03_measure.py finished all 9 exposures (242,018 victim rows) and
after the first 03b_planted.py run, before any refit. What had been seen at
that point: chunk-level QA of the *source* measurements only (source_flux02,
source_peak, source_kron per unique source), plus one diagnostic image read
(code/muse_eclipticcrosstalk/diag_det18.py, not in run_all.sh). Findings:
about 18% of the 2,493 measured sources have no star at their catalogue
position in the Level-2 image (median source_peak about 191 nJy/pix for
sources with flux02/kron < 0.01, versus about 3.5e5 nJy/pix for ratio >=
0.1; e.g. the largest-kron source of the first S120 exposure, wfi18,
measures flux02 = -252 nJy). These are catalogue fragment entries (clusters
of high-kron entries around bright saturated cores with no corresponding
PSF at the listed position in the image); the diagnostic showed image
bright peaks elsewhere align with catalogue xy to ~0.1 px, so the frame is
correct and the entries themselves are spurious as point-source positions.
The first planted run used the largest-kron source as its stamp and
therefore planted a sky stamp (median recovered/injected -56, gate fail) —
a stamp-choice bug, not an aperture-code result.
Changes (mechanics/QA only; no gate threshold, geometry, or selection rule
is altered):
1. Clean rows in 04_fit additionally require the measured-source QA:
   source_peak >= 5000 nJy/pix, source_flux02 >= 20000 nJy, and
   source_flux02/source_kron >= 0.02. Applied from the existing chunks; no
   victim re-measurement. This keeps 1,752 of 2,493 sources.
2. 03b_planted.py stamp source is now the source with the largest measured
   source_flux02 in the chunks for the first S120 exposure (its detector
   and position from the chunk row), instead of the largest kron_flux.
3. 05_fig.py stamp candidates are restricted to QA-clean rows.
Steps 03b, 04, 05, 06 are rerun under this amendment; 01-03 outputs are
reused unchanged. The first-pass fit (3 detected pairs, all sources) is
superseded and not reported in the entry.
