# muse_1061ebls RULES - frozen 2026-12-13, BEFORE any BLS/box statistic for this sample
(audit before freeze: cadence/exposure schema and master-schema only; no BLS
grid, depth, duration, or survivor computed when frozen. The three
muse_1061varnative Lomb-Scargle PASS positions from its HANDOFF were known
and are used only as a dedup cross-check in sec.6, never as a gate input.)

Task: Roman eclipsing-binary BLS/box search in program 1061 (Abell 3128
field): frozen box-least-squares search over Roman per-exposure L4 light
curves in all five imaging filters, frozen depth/duration gates, scrambled
FAP controls, aliasing stated plainly (periods are alias families),
capped pixel vetting with in/out-of-eclipse stamps, Gaia DR4 eclipsing +
SIMBAD dispositions, planted-box injection quantification. Headline =
UNKNOWN table (objects passing every frozen gate, not a Gaia DR4 vari
match within 2 arcsec, not in Skydex within 5 arcsec, SIMBAD disposition
recorded). No eclipsing-binary claim beyond the gates: rows are
"box-eclipse candidates, disposition UNKNOWN".

Dedup: muse_1061varnative (sine Lomb-Scargle, 3 filters F062/F158/F213,
span 0.243 d, PR1373) searched sinusoidal variability with A_obs/dchi2
gates on the same seeds family. This search is distinct: box/BLS template,
depth-in-eclipse gates, all five imaging filters (span 0.282 d), duration
fractions, >=2-cycle and >=2-filter in-eclipse requirements. Overlap with
the three varnative PASS positions is flagged per row (sec.6), not hidden.
Varnative's sine sensitivity results are not reused as BLS sensitivity.

Machine: /usr/bin/ssh kurn, project the project root, folders
code/muse_1061ebls/, work/muse_1061ebls/, skydex/muse_1061ebls/.
1 computing worker; start only while 1-min load <40, NEVER >=48 (rechecked
before every launch in run_all.sh); nice -n 19 ionice -c3; thread vars=1 in
os.environ before numpy AND shell. No git/PRs/submissions. Generic UA
sky-1061ebls/1.0, 1 concurrent external query per host. L2 pixel reads:
range reads, nchunk=1, nothing retained beyond stamps. Raw L4 cats deleted
after extraction (per file).

House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"

## 1. Cadence (audit before freeze, from exposures_1061.csv)
Imaging visits are sequential blocks, one per filter:
F213 18 exps 61339.877-61339.922, F062 36 exps 61339.925-61340.026,
F106 18 exps 61340.029-61340.073, F158 18 exps 61340.076-61340.120,
F146 18 exps 61340.123-61340.159 (MJD). Imaging span 0.282 d.
GRISM exposures excluded. CONSEQUENCE: filters do not overlap in time, so
an eclipse seen in only one filter block is degenerate with that block's
level; hence the >=2-filter in-eclipse gate (sec.3). Only sub-day periods
are accessible; no P > 0.29 d is claimed. Periods are alias families
(sec.4), never unqualified values.

## 2. Sample and light curves (frozen)
- Seeds: muse_compactgal master work/muse_compactgal/master/1061_0.parquet
  rows with ext_f158==False, fwhm_f158<=0.6 arcsec, stacked S/N f2/e2 >=15
  in EACH of F062/F106/F146/F158/F213, mag158=31.4-2.5log10(f2_f158) in
  [18,25]. Same anchor filter as varnative; selection differs (5 filters).
- Points: per-exposure L4 cat rows matched within 0.5 arcsec to a seed
  (ra_psf/dec_psf). Good point: psf_flux>0, finite, S/N>=5, sharpness in
  [0.3,1.3] if present. OTHER_BAD_PIXEL/image_flags NOT used as a cut.
- Correction: per-exposure ensemble offset = median over seeds of
  (mag_point - mag_stacked_same_filter); mag_corr = mag - offset_exp.
  Per-point sigma = sqrt((1.0857/snr)^2 + 0.03^2) mag (empirical floor).
- Searched: n>=20 total and n>=3 in each of the five filters after cuts.
  t in days from first F213 exposure mid.

## 3. Frozen BLS/box search and gates
Grid search (binned BLS on per-filter weighted-mean-subtracted mag_corr):
- Frequencies f = 3.5 to 80.0 /d, step 0.07 /d (phase drift 0.07*span =
  0.020 cycles = one phase bin over the full span). Identical grid for
  real, scramble, control, and injection data.
- Phase bins NB=50. Duration fractions q in {0.02, 0.06, 0.12}
  (1, 3, 6 consecutive bins). Eclipse = faintward (positive mag residual):
  only positive-depth windows are scored.
- Statistic SR = s^2 / (r (1 - r/W)) for in-window weighted residual sum
  s and weight r (standard BLS signal residue on demeaned data).
Exact re-measurement at the grid best (f,q,phase-start): weighted fit of
per-filter means plus one common faintward depth D (mag); dchi2 = chi2
per-filter-means-only minus chi2 with depth; sigma_D from the same fit.
n_in, distinct filters with in-eclipse points, and distinct cycles
(floor(t*f - phase_start) among in-eclipse points) are recorded.
- PRE-SCREEN (all required): dchi2>=40; D>=0.15 mag; D/sigma_D>=5;
  n_in>=3; in-eclipse points in >=2 distinct filters; >=2 distinct cycles.
  Objects passing every pre-screen item except the >=2-cycle item are
  labelled SINGLE_EPOCH near-misses, never PASS.
- EMPIRICAL (frozen): 200 scrambles per pre-screen passer, mag_corr
  permuted WITHIN each filter block (preserves colours/means), fixed
  t/sigma/filter; full BLS grid re-run per scramble;
  p_emp = (1 + #SR_scr>=SR_real)/201 <= 0.01 required.
- LEAVE-ONE-OUT: deleting any single point, exact re-measure at the fixed
  best (f,q,phase) gives dchi2>=25 and D>=0.10 mag.
- GLOBAL CONTROL: deterministic 2000-object subsample of the searched
  sample (every k-th by seed order), one within-filter scramble each,
  full BLS + exact pre-screen; pass rate reported beside real at each cut.
- Diagnostics printed for every pre-screen passer (not gated): odd/even
  cycle depths at P_best, per-filter in-eclipse counts and depths.

## 4. Period/alias reporting (stated plainly)
P_best=1/f_best is a grid best fit only. Top-5 BLS peaks (>=2 /d apart in
f, by per-frequency best SR). Alias family per row: periods at
f_best + k/span (k=-3..3, span = object's own t range) and at
f_best + k/DTblock (k=-3..3, DTblock = median spacing of the five
filter-block median times), clipped to the grid, plus explicit flags for
P_best/2 and 2*P_best. Flag ALIAS_FAMILY for every row: with a 0.282 d
baseline of five sequential blocks a unique period is in general not
measurable. PARTIALLY_RESOLVED only if the object's within-filter spans
cover >=0.25*P_best in at least one filter.

## 5. Injections - planted boxes (frozen)
Quiet hosts: searched objects failing pre-screen with chi2(const per-filter
means)/dof < 2, deterministic first 300 by seed order. Planted box:
add +D mag (fainter) to points whose phase (at true P, phase offset 0.13)
lies in a window of fraction q. Grid: D in {0.15, 0.30, 0.60} mag x
P in {0.03, 0.08, 0.20} d x q in {0.05, 0.12} = 18 per host, into mag_corr.
Recovery: full pipeline (grid BLS + exact pre-screen) passes AND f_rec
within 0.5 /d of f_true + k/span for some integer k in [-12,12]
(alias-family recovery). Scramble gate not applied to injections
(stated). Report by (D,P,q) and n. One planted example (largest D,P,q
case on host 1) is plotted folded/unfolded in the entry figures.

## 6. Dispositions
- Gaia DR4 vari: TAP cone r=0.9 deg at (52.80,-52.55) gaiadr4.vari_summary
  JOIN gaiadr4.gaia_source (Sirius canary, kepvarnative pattern), cached
  in this work folder; match PASS + top-100 near-miss (by exact dchi2,
  ranked before the DR4 look) within 2 arcsec (PM-propagated to 2026.81
  if pmra/pmdec present, else catalogue pos; separation recorded; all
  in_vari_* flags listed, in_vari_eclipsing_binary highlighted).
  Labels DR4_VARI_MATCH / NO_DR4_VARI / GAIA_NOT_CHECKED.
- Skydex: match.py 5 arcsec for PASS + top-100 near-miss.
- SIMBAD: Harvard TAP cone 5 arcsec, PASS only, after Vega canary
  (10 arcsec cone must return "* alf Lyr"; else NOT_CHECKED with reason).
- Varnative dedup flag: within 2 arcsec of a varnative PASS position
  (52.60853,-53.00795), (52.92399,-52.78624), (52.24388,-52.50145) ->
  VARNATIVE_PASS_OVERLAP printed per row (not a gate).
- UNKNOWN = PASS (all sec.3) AND NO_DR4_VARI AND no Skydex <5 arcsec.
  SIMBAD hit printed per row; wording stays "box-eclipse candidate
  (SIMBAD name ...)", never an EB claim.
- Pixel vet (cap 6 frozen): UNKNOWN first by dchi2, else top PASS/
  near-miss, labelled diagnostic. In/out stamps: filter with most
  in-eclipse points (tie-break F062,F158,F106,F146,F213); faintest
  in-eclipse point vs brightest out-of-eclipse point in that filter.
  L2 cal range-read (calio copied from muse_1061varnative, provenance in
  file); aperture r=4px minus annulus 9-13px; stamp montage (in, out,
  difference) saved per vetted object. PASS iff pixel difference
  (in - out, nJy) has the catalogue sign (in fainter), ratio 0.3-3,
  centroid offset <1.5px at both points, no catalogue neighbour <9px at
  either point. Latent: catalogue-level predecessor check (ie-1, ie-2
  in the same filter sequence, same detector/pixel seed rows) printed
  per vetted object; passes labelled PIXEL_PASS_CATALOGUE_LEVEL_LATENT_ONLY
  unless the L2 predecessor pixel itself was read (it is not read here).

## 7. Outputs/draft/staging
Tables: coverage counts, offsets, BLS results, pre-screen, scrambles,
global control, injections, dispositions, UNKNOWN. Figures viewed: folded
light curves at P_best for top objects (in/out windows marked), BLS
per-frequency power, injection recovery, counts, pixel stamp montages.
Draft skydex/muse_1061ebls/roman-1061-eclipsing-box-search/ (title avoids
"null" wording if headline rows exist). claim:/reproduce: naming every
staged file, images.figure set. Staging script: if-grep-then-exit
leftover-path test proven by a planted bad file in a scratch dry run;
limits enforced (<=95 files, <4MB total, <=500KB/file, <=150KB/image,
short_description<=120). Offline validator (check_finding.py --offline)
exit 0 recorded. No git/PR.

## Amendments
(none at freeze)
