# muse_qsohosts RULES - frozen 2026-12-12 (before any host measurement by this agent)
Wave-12 FOLLOW-UP to PR931 (muse_qsolocus). Own folders ONLY: code/muse_qsohosts/,
work/muse_qsohosts/, skydex/muse_qsohosts/. Never edit muse_qsolocus. No git/PRs/publishing.
Cap 1 computing worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell
and at script tops before numpy/scipy. Start a worker/download only while 1-min load <27;
nothing at >=32. Delete full frames after use (L3 range-reads only, small cutout stamps kept).
Draft credit (measurement house rule): Muse Ember 1.1 only, in the form used by PR931 drafts.

## 1. Novelty FIRST (done before this freeze)
Read AGENTS_COMMON.md and progress-muse.md. PR931 qsolocus (HANDOFF + RULES + entry +
code/muse_qsolocus/03_pixel.py, read-only): colour-locus selection, catalogue point-like
cuts (ext_f158<0.20), and L3 pixel checks P1-P5 (compact/centred, growth ratio vs one star,
annulus excess, neighbour/spike/edge). It did NOT fit a point+host decomposition, did NOT
report host flux fractions, host magnitudes, host sizes, or host detection limits for the
15 uncatalogued passers, and only mentions host-dominated AGN in prose for 1049 controls.
No other muse_qsohosts folder/entry existed at freeze. Not a duplicate: STOP condition
not met. Boundary: this work makes NO redshift claim and NO QSO-population claim; it
measures whether a faint extended (host-like) component is present in L3 stamps.

## 2. Frozen sample (algorithmic, from qsolocus outputs read-only)
Source file: work/muse_qsolocus/results/dispositioned_pixel_sample.csv (read-only).
- TARGETS (15 expected): rows whose disposition starts with "uncatalogued candidate".
  All expected 1084, m158 20.01-20.05 per PR931 entry.
- QSO_POS (1 expected): rows whose disposition starts with "known QSO"
  (1062_057m50x39y53_2, gaiaqso z=1.208 in PR931; z quoted only as that catalogue label).
- GAL_POS (2 expected): rows whose disposition starts with "known galaxy" (1049).
- STAR_POS (1 expected): rows whose disposition contains "star (SIMBAD" (1049).
Secondary matched controls (frozen algorithm, selection BEFORE pixel host fits):
from read-only highz master work/highz/master/1084_*.parquet, psf_flux_nJy -> m158
= 31.4-2.5log10(psf_f158); require finite psf_f158>0, ndet_f158>=2, 19.8<=m158<=20.4,
100<cell pixel x,y<4900 (x,y columns), and no other master row within 1.2 arcsec
(approx via same-cell pixel distance <=22 px, excluding self).
  STAR_M: ext_f158==0 and ext_f106==0; sort by (|m158-20.03|, ra, dec); take first 5.
  GAL_M:  ext_f158>=0.5;      sort by (|m158-20.03|, ra, dec); take first 5.
These are labelled master-derived secondary controls, NOT qsolocus dispositions.
No replacement after seeing host outcomes. Counts differing from expectations are
reported as-built in sample.csv; targets are never redefined by outcome.

## 3. Frozen measurement (L3 stamps, multi-filter)
Per object x filter: best-SN visit from muse_redcompact cat_links catalogue rows within
4.5 px of (x,y) in that filter (same recipe as qsolocus 03_pixel.py, adapted, own code);
L3 coadd array range-read via code/highz/l3io.py read-only; orientation (swap) per
program determined by brightest-source peak offset, exactly as qsolocus. Filters:
1084 targets/controls: F106 F129 F158 F184, plus F087 when a catalogue row exists;
1062 QSO_POS: F062 F106 F158 F184 (+F087/F129 if rows exist); 1049 controls: F062 F158.
Primary filter for classification = F158. Sky = median in 1.4-2.2 arcsec annulus.
Centre = flux-weighted centroid of positive pixels within 0.3 arcsec (fallback catalogue).
Fit stamp = radius 1.2 arcsec (22 px) around centre. Pixels within 0.3 arcsec of any
other catalogue source (this visit/filter, >4.5 px from target) are masked; if >30% of
fit pixels masked the fit is flagged UNRELIABLE (still reported, excluded from medians).
Empirical PSF: brightest catalogue source in same visit/filter >200 px from target
(same recipe as qsolocus star control); 41x41 px stamp at its catalogue centre,
sky-subtracted, clipped at >=0 outside 1.0 arcsec, normalised to unit sum in 1.5 arcsec.
Subpixel centring of PSF stamp is NOT modelled (stated limit, same for all objects).
2-component linear fit per trial host scale length h in
[0(point-only),0.08,0.12,0.18,0.27,0.40,0.60,0.90] arcsec:
  model = A_pt * PSF_emp + A_host * (Exp(h) convolved with PSF_emp) [+ no extra const;
  sky already subtracted]. Host template = exp(-r/h) on the stamp grid convolved with
  PSF_emp (FFT, normalised to unit sum within 1.5 arcsec; component templates likewise
  renormalised within the fit aperture footprint before fitting). Fit by scipy nnls
  (non-negative A_pt, A_host), uniform weights with sigma = MAD-based sky noise in the
  1.4-2.2 arcsec annulus (per stamp). Best h = minimum chi2. fh = A_host/(A_pt+A_host).
  sigma_fh from the linear covariance at best h, scaled by sqrt(chi2/dof) if >1.
  dchi2_pt = chi2(point-only) - chi2(best host).
Growth curve (descriptive, frozen radii): aperture flux fractions at r =
2,3,5,8,13,20 px (0.11-1.10 arcsec) normalised at 20 px, for object and empirical PSF.
Flux scale (per visit/filter): scale = aper02_flux(cat PSF star) / (L3 aperture sum
within aper02-equivalent radius as in qsolocus measure f02/f04 recipe is NOT assumed;
instead scale = catalogue aper02_flux / L3 sum radii<=20px for the PSF star).
Host flux_nJy = A_host * scale (template normalisations as above); m_host = 31.4 -
2.5log10(host_flux) when host_flux>0 else NaN. m_tot_fit likewise from A_pt+A_host.
If scale is non-finite/<=0, fluxes are NaN and only fh is reported (flagged).

## 4. Frozen classification (per object, primary F158 + multi-filter check)
HOST-DETECTED: fh_F158>=0.15 AND dchi2_pt_F158>=25 AND fh_F158/sigma_fh_F158>=3,
  AND at least one other usable filter with fh>=0.10 AND dchi2_pt>=9.
POINT-ONLY (with limit): not HOST-DETECTED, fh_F158<0.15, AND fh95_F158<0.25,
  where fh95 = fh + 1.645*sigma_fh (clipped at >=0).
EXTENDED-AMBIGUOUS: everything else usable (incl. single-filter excess, 0.15<=fh<...,
  or fh95>=0.25). UNRELIABLE if F158 fit masked>30% or no F158 stamp.
Host magnitude limit for POINT-ONLY: m_host > m_tot_cat - 2.5log10(fh95), with
m_tot_cat = catalogue psf mag in F158 (NaN if fh95<=0 -> report fh95 only).
Size statement: best-fit h per object/filter; for POINT-ONLY objects the size limit is
the planted-grid statement (Section 5), not a per-object h upper limit claim.

## 5. Frozen planted controls (through the identical fit)
Using cached target/control stamps+ empirical PSFs from Section 3 runs: inject at
offsets (+35,-35) px and (-35,+35) px from stamp centre in F158 stamps (only where no
catalogue source within 1.5 arcsec of injection centre; else that injection dropped,
counted). Grid: fh_true in {0,0.10,0.25,0.50} x h_true in {0.12,0.27,0.60} arcsec at
total flux = median target F158 total fit flux (per program group 1084 only for planted;
1062/1049 planted not done, stated). Host template convolved with empirical PSF as in
Section 3; noise is the real stamp noise (no added noise). Recover with identical fit
(centre = injection centre). Report per cell: n, median fh_meas, fraction classified
HOST-DETECTED by the Section-4 F158-only analogue (fh>=0.15,dchi2>=25,fh/sigma>=3;
multi-filter check not applicable to single-filter planted), median |fh_meas-fh_true|.
Detection limit quoted = smallest fh_true at each h with >=50% HOST-DETECTED analogue
(or "not reached in grid" if none). Seedless/deterministic (no RNG except none).

## 6. Population comparison (frozen)
Groups: TARGETS(15), QSO_POS(1), GAL_POS(2), STAR_POS(1), STAR_M(5), GAL_M(5).
Report per group in F158: n usable, median fh, fh range, counts by Section-4 class,
median best h (among fh>=0.10 fits). Answer question as: fraction of 15 POINT-ONLY /
HOST-DETECTED / AMBIGUOUS vs star and galaxy control fractions. No p-value claim for
n=1 groups; Mann-Whitney only descriptively if both n>=5 (STAR_M vs GAL_M vs TARGETS),
labelled descriptive. Real-vs-control recovery stated plainly (e.g. if GAL controls are
not HOST-DETECTED, a TARGETS point-only verdict is weak - stated, not tuned).

## 7. Checks, limits, deliverable
Latent test: NOT re-run; inherits PR931 disposition (9 multi-date, 6 single-date latent
PASS est flux 0). This is a measurement on already-vetted passers, stamps are L3 coadds.
Skydex match.py was run by qsolocus on the sample; not rebuilt here (stated).
Not checked: forced photometry in other visits, subpixel PSF centring, elliptical hosts,
neighbour-host deblending beyond masking, 1062/1049 planted grid, spectroscopy/redshift.
Draft entry in skydex/muse_qsohosts/ with staging script: <=95 files, <4MB total,
<=500KB/file, <=150KB cutout image; leftover-path test as if-grep-then-exit, proven with
planted bad file in scratch dry run; offline validator on staged scratch copy.
Amendments: dated lines below with what had been seen. No outcome-based cut changes.

## Amendment 1, 2026-12-13 (before sample build and any host fit; load was 60.7, no worker run)
What was seen: only the frozen text above and PR931 tables/schema. Clarifications, no
outcome-based change: (a) STAR_M/GAL_M selection excludes any master row within 2 arcsec
of a TARGET (same-cell pixel distance <=36 px used as the approx in Section 2, checked
against target cells); (b) cached stamps in 01_measure are 141x141 px (R=70) so the frozen
planted offsets (+35,-35) px with a 22 px fit radius stay inside the stamp; the target
fit itself still uses only r<=22 px. (c) STAR_POS identification: disposition exactly
starting with "star (".

## Amendment 2, 2026-12-13 (gate-script bug; before any L3 download or host fit)
What was seen: the first run_all.sh launch transferred with a broken load test
(cut delimiter lost), so 00_sample (deterministic frozen algorithm, no host
outcome) ran at load about 70 and 01_measure started its catalogue/task stage;
01_measure internal per-download load gate held it before any L3 array fetch.
No host measurement had been downloaded or fitted. Action: killed the chain,
fixed run_all.sh to use awk on /proc/loadavg, and restarted the whole gated
chain from 00. Sample, cuts, thresholds and planted grid unchanged.

## Amendment 3, 2026-12-13 (01 crash on transfer-mangled quotes; no measurement saved)
What was seen: gated chain ran 00 (sample as frozen: 15 TARGET, 1 QSO_POS,
2 GAL_POS, 1 STAR_POS, 5 STAR_M, 5 GAL_M) then 01 crashed at its progress
print (NameError from single quotes stripped inside f-string subscripts
during ssh heredoc transfer) after the first task fit; measurements.csv was
not written and the stamps folder was empty. Fix: 01_measure.py rewritten
byte-exact via file transfer (scp), the two affected lines simplified to
avoid nested quotes, py_compile OK, other scripts grepped for the same
pattern (none found). Chain restarted from 00. No cut, threshold, sample
or planted-grid change; no host outcome had been seen.

## Amendment 4, 2026-12-13 (fit systematics fix; seen after v1 classification counts)
What was seen: v1 F158 classification was physically inverted (STAR_M median
fh 1.0, all HOST-DETECTED; GAL_POS point-only; raw dchi2 up to 1e8 with
sigma_sky about 0.005-0.01 against peak counts about 28). Diagnosis: (a)
integer-only template centres leave up to 1 px misregistration, which a
broader host template absorbs for bright stars; (b) PSF stars chosen as
brightest overall can be extended/saturated and far away (PSF varies across
the field); (c) 1062 orientation from a single brightest source disagreed
with PR931 (offsets 10.4 vs 10.0 px, neither near zero); (d) per-pixel sigma
from the drizzled-coadd sky annulus excludes correlated-pixel and template
mismatch noise, inflating raw dchi2 by orders of magnitude.
Fixes, sample and numeric thresholds unchanged: (1) PSF template shifted by
the fractional centroid offset difference (target flux centroid minus PSF
star catalogue centroid, cubic ndimage shift); (2) PSF built as the median
stack of up to 3 nearest point-like (is_extended false when available)
stars 30-400 px away, each first shifted by minus its fractional offset,
with the old brightest-star rule only as fallback; (3) orientation per
program from the median peak offset over the 15 brightest sources;
(4) classification and planted analogue now use dchi2_scaled = dchi2 /
max(1, chi2_best/dof) with the same numeric thresholds (25 primary, 9
secondary). Convolution alignment was verified by a delta/asymmetric-kernel
test (fftconvolve with the unflipped PSF matches direct superposition).
Old stamps and measurement outputs deleted; full chain rerun from 00.
