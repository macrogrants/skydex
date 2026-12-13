# muse_cephvar18 frozen rules — frozen 2026-12-13 (kurn clock 05:10-05:15 UTC),
# BEFORE any observed Cepheid-matched magE1/magE2/D21 was computed or inspected.
# Step-zero (00_stepzero.py) saw only: match counts, saturation/n tier counts,
# catalogue P/A_I/Tmax distributions, OGLE-ephemeris PREDICTED phase terms,
# 1018 exposure times, and FIELD-star (not Cepheid-matched) D21 noise quantiles.

## Novelty (checked first, 2026-12-13; stop-if-duplicate honoured)
No duplicate found. Closest distinct work, with boundaries:
- muse_lmcceph PR1016 (code/muse_lmcceph): LMC Cepheid instability-strip CMD
  census in 1006 colours; explicitly NO periods, NO variability amplitudes,
  NO phase test ("periods withheld from selection", "no period search is done").
  Its step-zero saturation/OGLE-match aggregates are read-only inputs here.
- muse_lmcmira PR933 queue: cross-epoch long trends for bright RED LPV/Mira
  parents in 1018; young/old periods >> baseline, no Cepheid phase test.
  Its epochs_all positional join and epoch MJDs are read-only inputs here.
- muse_lmcrrlyr: RR Lyrae PERIOD search in an HB box on date-B light curves;
  here RR Lyrae are a negative/smearing control sample only, no period search.
- muse_bulgeceph (program 1054 bulge): Cepheid period feasibility in a different
  field/cadence; no 1018 two-epoch OGLE-phase amplitude measurement.
- code/lmcvar PR540: GLS periodic search P<=8.5 h in 1018; no published-period
  phase-folded two-epoch Cepheid amplitude test.
- Background grep over code/muse_*, skydex/muse_*, work/muse_* for
  cephvar / Cepheid two-epoch / OGLE phase 1018 patterns: no prior cephvar18 work.
This task measures KNOWN (OGLE/VMC catalogue) Cepheids only. NO new Cepheid
candidates are claimed, searched for, or listed as candidates.

## Step-zero aggregates seen before freezing (00_stepzero.py, rc=0)
- 1018: 865 F146 exposures. Epoch A 2026-11-17 (216 exp, median MJD 61361.81953,
  span 6.88 h); epoch B 2026-11-29/30 (648 exp, median MJD 61374.41738, span 21.21 h);
  median A->B separation 12.59785 d (lmcmira audit, read-only).
- Epoch product: work/muse_lmcmira/epochs_all.parquet, 1,861,129 date-B rows,
  positionally joined per detector (mutual NN <=0.5 arcsec, lmcmira A1);
  magE1/magE2 = median PSF-flux mags per epoch, magE1ap/magE2ap = ap02 medians,
  sat1/sat2 = per-epoch saturated-exposure fractions, n1/n2 valid counts.
  1006 colours (c106_158 etc.) are a THIRD epoch (2026-11-09/10) in the same
  footprint: colour is descriptive only; no epoch-A/B colour change exists on disk.
- OGLE catalogues on disk (work/lmcvar/ext/ogle4/, downloaded 2026-12-11):
  columns ID, Imean, Vmean, P, Perr, Tmax (HJD-2450000), A_I (max-min), R21, phi21,
  R31, phi31 (cep_README). Groups used: CEP_F (2439), CEP_1O (1780), T2CEP (291),
  ACEP_F (102), ACEP_1O (46); RRab (29150), RRc (10198) negative control.
  Double-mode files are NOT on disk (not used; stated limit).
- Matching (1 arcsec, per-catalogue median offset from bright m_f158<19 raw
  matches <10 stars -> offset 0; lmcceph method): CEP_F raw 58 / corr 57,
  CEP_1O 41/41, T2CEP 10/10, ACEP_F 2/2, ACEP_1O 0; CEPALL_PLUS (F+1O+T2+ACEP)
  ext 4658, corr matched 110, median sep 0.059 arcsec, max 0.402 arcsec.
  Among CEPALL_PLUS matched: common-valid (n1>=150 & n2>=450) 48;
  HEADLINE both-unsaturated (sat1<=0.2 & sat2<=0.2) = 2 (one CEP_1O P=0.319 d;
  one T2CEP P=1.209 d); saturated common-valid tier = 46.
  RR control: RRab headline-eligible 273, RRc 94 (unsaturated, short P).
- Predicted terms (OGLE ephemeris, median-MJD sinusoid, ALL matched CEPALL_PLUS):
  |predD_I| med 0.098, q95 0.381, max 0.415 mag; dphi med 0.51 (near-uniform).
  Field-star both-unsat common-valid D21 noise: median +0.014..+0.019 mag
  (epoch offset), MAD-sigma 0.011 (18.5-20) to 0.027 (22-24) by mean1018 bin.
- VMC Cepheid file on disk (work/lmcvar/ext/vmc_cep_ripepi2022.tsv, VizieR
  comments): columns include RAJ2000/DEJ2000, Mode, Per, AmpYmag/AmpKsmag;
  Tmax presence to be confirmed in 01 (if absent: T0-free |sin(pi*dphi)| test only).

## Frozen measurement (01_measure.py; no cut changes after this freeze)
### Samples and tiers (per catalogue group and CEPALL_PLUS union)
- Match: 1 arcsec offset-corrected as step-zero (offsets recomputed identically),
  to epochs_all rows. Duplicate matches to same row: keep nearest; count stated.
- HEADLINE tier: common-valid (n1>=150, n2>=450) AND sat1<=0.2 AND sat2<=0.2
  AND finite magE1/magE2. This is the ONLY tier used for headline conclusions.
- SAT tier (diagnostic): common-valid, finite mags, sat fail in either epoch.
  Reported separately with PSF and ap02 deltas; never headline.
- PARTIAL tier: matched but not common-valid: counts only (epoch coverage
  incomplete per star); no obs-vs-pred statistics.
- Observed delta: D21 = magE2-magE1 (PSF); D21ap = magE2ap-magE1ap (ap02 check).
  Offset correction: subtract FIELD both-unsat common-valid median D21 in the
  star's mean1018 bin ([13,16,17,18,18.5,20,22,24] edges; bins with <50 field
  stars fall back to global field median), computed from field stars only.
  Corrected delta denoted dD21 (same for ap02 using its own field medians).
### Phase prediction provenance (frozen)
- Sinusoid from published OGLE parameters only: m(t)=Imean-(A_I/2)cos(2pi*phi),
  phi=((JD(t)-Tmax_JD)/P) mod 1, Tmax_JD = Tmax_file+2450000, JD = MJD+2400000.5.
  Heliocentric-vs-geocentric offset (<=8 min) ignored; stated limit.
- PRIMARY prediction pred_exp: median-flux epoch mags averaged over the actual
  1018 exposure mjd_mid lists (epoch A: mjd_mid<61368; epoch B: >=61368;
  counts stated), converted flux->mag, Dpred_I = mB-med - mA-med (I-band scale).
  This folds in within-epoch phase smearing (epoch spans 0.287/0.884 d).
- SECONDARY prediction pred_med: same sinusoid at epoch median MJDs only.
- T0-free factor: s = |sin(pi*dphi)|, dphi = frac(dt_median/P); expected
  |D21| scale proportional to s * A_I (secondary, binned test).
- VMC secondary (only if no Tmax on disk): dphi from Per and dt_median;
  |pred| proxy = AmpKsmag * s (segregated table, never merged with OGLE pred).
### Statistics (frozen, per tier and per group with n>=3; n<3 listed star-by-star)
- Primary: slope k through origin, dD21 = k*pred_exp (least squares);
  Pearson r(dD21,pred_exp), Spearman rho; sign agreement among |pred_exp|>0.10;
  RMS residual; bootstrap SE of k (2000 resamples, seed 12345) when n>=10.
  Also OLS with intercept (descriptive) and same stats for pred_med and D21ap.
- Binned: |pred_exp| bins [0,0.05,0.15,0.30,0.50,inf): n, med|dD21|, RMS dD21.
  Period bins [<1,1-3,3-10,>=10 d): n, med|dD21|, med|pred_exp|, slope if n>=3.
- Colour (descriptive): quantiles of c106_158/c129_158 per tier (1006 epoch);
  Pearson r(residual, c106_158) in SAT tier if n>=10. No dColour (not on disk).
### Controls (frozen, same tiers/cuts)
- C1 random-phase permutation: shuffle pred_exp among tier stars (1000 perms,
  seed 999); report median/95% range of k and r, and percentile of real values.
  (Shuffled-epoch pairing is this control: obs deltas paired to wrong preds.)
- C2 RR Lyrae negative/smearing control (RRab+RRc headline-eligible): same
  stats for pred_exp and pred_med. Frozen expectation: pred_exp RMS << pred_med
  RMS (within-epoch averaging over P<0.9 d cycles kills the signal), and
  |dD21| consistent with field noise; a pred_med slope ~0 confirms smearing.
- C3 field ensemble: per-mag-bin field MAD-sigma (step-zero values recomputed
  in 01 from field stars only) as the noise floor for every tier RMS.
### Interpretation limits stated a priori
- HEADLINE n=2 (step-zero count): no population slope claimed; measurement =
  per-star obs-vs-pred for the 2 stars + the tier-collapse limit (2/48
  common-valid Cepheids unsaturated). SAT tier tests catalogue behaviour under
  saturation only (lmcmira A2 precedent: psf/ap02 sign agreement ~43-54% for
  saturated LPVs). Sinusoid ignores Fourier harmonics R21/phi21/R31/phi31
  (shape error up to ~0.1-0.2 mag for F-mode); F146 amplitude ratio k<1 expected
  (IR amplitudes smaller than I). Blending/crowding not pixel-vetted (catalogue
  level; no individual claims, no latent test applicable: epoch medians over
  216/648 exposures, no single-date faint-source claim).

## Deliverable and staging (frozen)
Measurement/limits entry, no new Cepheid candidates. House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
claim:/reproduce:/images complete in entry. Staging <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, short_description <=120 chars; staging script
fails on either limit and on leftover local paths, with planted-bad-file proof
in a scratch dry run; offline validator recorded (0 expected). No git/PRs.
Figures viewed before reporting (non-blank check + visual).

## Amendments
None at freeze. Any later change appended dated, with what had been seen.

## Amendment A1, 2026-12-13 (implementation bug fix only; no frozen cut changed)
First 01_measure run crashed at the permutation-control line (variable-name
error, after tier stats were printed) and its catalogue loader was found to
drop OGLE rows whose Fourier columns contain "-" placeholders (CEP_1O parsed
1196/1780 rows). Fix: Fourier fields parse as NaN when non-numeric; required
fields are Imean/P/Perr/Tmax/A_I only (lmcceph loader completeness). The
first run's SAT-tier aggregates (computed on the incomplete-loader subset,
n=37) are superseded by the full-sample rerun and are not used. No tier,
matching, prediction, control, or binning rule changed.
