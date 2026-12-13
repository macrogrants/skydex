# muse_1061varnative RULES - frozen 2026-12-13, BEFORE any Lomb-Scargle/variability run
(after cadence/exposure audit and master-schema audit only; no LS survivor, period,
range, or chi2 statistic for this sample had been computed when frozen)

Task: Roman-native periodic-variable search in program 1061 (Abell 3128 field):
frozen weighted multi-band Lomb-Scargle/FAP search over Roman per-exposure
L4 light curves in F062+F158+F213, scrambled controls, explicit alias handling,
Gaia DR4 vari + SIMBAD dispositions, capped pixel vetting, injection-quantified
sensitivity. Headline = UNKNOWN-OBJECTS table (objects passing every frozen
gate, not a Gaia DR4 vari match within 2 arcsec, not in Skydex within 5 arcsec,
SIMBAD disposition recorded) with periods as alias families (sec.4).
If none pass, table empty and near-misses listed separately, never promoted.

Dedup: muse_roman213excess 1061 pivot is a static F213 colour census (single-
visit stacked colours, no time series, no periods) - disjoint. muse_kepvarnative
is Kepler tile 1087 F146, two-epoch clusters - different field/cadence/method
(multi-band here). No 1061 native variable search found on disk 2026-12-13
(grep muse_* HANDOFF/RULES for 1061 + variable/LS). Skydex program check in
04_disposition (match.py) is applied to every PASS/near-miss anyway.

Machine: ONLY via /usr/bin/ssh kurn, project the project root, folders
code/muse_1061varnative/, work/muse_1061varnative/, skydex/muse_1061varnative/.
1 computing worker; start only while 1-min load <40, NEVER >=48 (rechecked
before every launch in run_all.sh); nice -n 19 ionice -c3; thread vars=1 in
os.environ before numpy AND shell. No git/PRs/submissions. Generic UA
sky-1061varnative/1.0, 1 concurrent external query per host. L2 pixel reads:
range reads, nchunk=1, nothing retained. Raw L4 cats deleted after extraction.

House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"

## 1. Cadence (audit before freeze, from exposures_1061.csv + keys.tsv)
- One visit per filter. F213: 18 exps 2026-10-26T21:01-22:06 (192.9 s each,
  9 mosaic pointings x2); F062: 36 exps 22:10-00:35 (224.5 s, 9x4);
  F158: 18 exps 01:48-02:51 (192.9 s, 9x2). Filters sequential, total span
  ~0.243 d. L4 cat files: F213 324, F062 648, F158 324 (18 detectors).
- CONSEQUENCE: only sub-day periods are accessible; filters do not overlap
  in time, so colour offsets are degenerate with slow trends between blocks.
  Periods reported as best-fit plus alias family (sec.4), never unqualified.
  No P > 0.34 d claimed. Sine model only; eclipsing/box sensitivity NOT claimed.

## 2. Sample and light curves (frozen)
- Seeds: muse_compactgal master work/muse_compactgal/master/1061_0.parquet rows
  with ext_f158==False, fwhm_f158<=0.6 arcsec, stacked S/N f2/e2 >=15 in EACH
  of F062/F158/F213, mag158=31.4-2.5log10(f2_f158) in [18,25].
- Points: per-exposure L4 cat rows matched within 0.5 arcsec to a seed
  (ra_psf/dec_psf). Good point: psf_flux>0, finite, S/N>=5 (flux/err column
  discovered in step-0 schema dump and recorded), sharpness in [0.3,1.3] if
  present. OTHER_BAD_PIXEL/image_flags NOT used as a cut (cost stated).
- Correction: per-exposure ensemble offset = median over seeds of
  (mag_point - mag_stacked_same_filter); mag_corr = mag - offset_exp.
  Per-point sigma = sqrt((1.0857/snr)^2 + 0.03^2) mag (empirical floor).
- Searched: n>=12 total, n_F062>=4, n_F158>=3, n_F213>=3 after cuts.
  Counted but not searched otherwise. t in days from first F213 exp mid.

## 3. Frozen multi-band LS (weighted, per-filter means + common sinusoid)
Model mag = c_filter + a*cos(2pi f t) + b*sin(2pi f t), same a,b all filters
(mag amplitudes; stated approximation). Implemented by weighted within-filter
demeaning of y and basis, then 2x2 solve per frequency.
- Grid: f = 3.0 to 80.0 /d step 0.41 /d (1/(10*span) oversampling), 188 freqs,
  identical for real/scramble/injection.
- power = dchi2/chi2_const_filtermeans; dchi2 = chi2_const - chi2_model.
- A_obs = (max-min model sinusoid at observed times)/2 (stable; see kepvarnative A1 lesson).
- Analytic FAP = 1-(1-exp(-dchi2/2))^100 (Meff=100 conservative), reported beside empirical, never alone.
- PRE-SCREEN (all): power>=0.75; dchi2>=40; A_obs>=0.10 mag; coverage sec.2.
- EMPIRICAL (frozen): 200 scrambles per pre-screen passer, mags permuted
  WITHIN each filter block (preserves colours/means), fixed t/sigma/filter;
  p_emp=(1+#dchi2_scr>=dchi2_real)/201 <= 0.01 required.
- LEAVE-ONE-OUT: deleting any single point, refit at f_best gives dchi2>=25
  and A_obs>=0.07.
- GLOBAL CONTROL: deterministic 2000-object subsample of searched sample
  (every k-th by seed order), one within-filter scramble each, full pre-screen;
  pass rate beside real at every cut.

## 4. Period/alias reporting
P_best=1/f_best; top-5 peaks (>=2 /d apart in f, by power); alias family:
f_best + k/span (k=-3..3, span=object t range) and f_best + k/DTblock
(k=-3..3, DTblock=median spacing of per-filter median times), clipped to grid,
listed as periods. Flag ALIAS_FAMILY for all (span<P candidates cannot be
uniquely resolved); PARTIALLY_RESOLVED only if within-filter span >=0.25*P_best.

## 5. Injections (sine only, frozen)
Quiet hosts: searched objects failing pre-screen with chi2_const/dof<2,
deterministic first 400 by seed order. Inject A in {0.05,0.10,0.20,0.40} x
P in {0.02,0.05,0.10,0.20} d x phase {0.0,0.37} = 32/host into mag_corr.
Recovery: pre-screen passes AND f_rec within 0.6 /d of f_true + k/span or
f_true + k/DTblock for some integer k (alias-family recovery). Scramble gate
not applied to injections (stated). Report by (A,P) and n.

## 6. Dispositions
- Gaia DR4 vari: TAP cone r=0.9 deg at (52.80,-52.55) gaiadr4.vari_summary JOIN
  gaiadr4.gaia_source (canary Sirius K1 pattern from muse_kepvar4), cached;
  match PASS+top100 near-miss (by dchi2, ranked before DR4 look) within 2 arcsec
  (PM-propagated if pmra/pmdec present, else catalogue pos; sep recorded).
  Labels DR4_VARI_MATCH (any in_vari_* flag true, flags listed) / NO_DR4_VARI.
  No DR4 period used (vari_summary has none); agreement not applicable.
- Skydex: match.py 5 arcsec for PASS+top100.
- SIMBAD: Harvard TAP cone 5 arcsec PASS only, after canary (must return rows;
  else NOT_CHECKED with reason). Nearest main_id/otype or NOT_CHECKED.
- UNKNOWN = PASS(all sec.3) AND NO_DR4_VARI AND no Skydex <5as. SIMBAD hit
  printed per row, wording downgraded to candidate (SIMBAD name ...).
- Pixel vet (cap 8 frozen): UNKNOWN first by dchi2, else top PASS/near-miss
  diagnostic labelled. Method adapted from muse_kepvarnative 05_pixel
  (calio copied, provenance in file): L2 cal range-read at brightest and
  faintest mag_corr points (within same filter preferred if extremes are in
  different filters, use brightest/faintest in F062 - largest n - and state);
  aperture r=4px minus annulus; PASS iff pixel diff sign matches catalogue,
  ratio 0.3-3, centroid offset <1.5px both, no neighbour within 9px.
  Latent: catalogue-level predecessor same-detector/pixel check (ie-1, ie-2
  within same filter sequence; cross-filter predecessor stated) for vetted
  objects; result printed, PIXEL_PASS_WITHOUT_LATENT labelled if not run.
  Single-visit-per-filter caveat stated for every claim.

## 7. Outputs/draft/staging
Tables: coverage counts, offsets, LS results, pre-screen, scrambles, controls,
injections, dispositions, UNKNOWN. Figures viewed: top light curves (points by
filter, model), power spectra, injection recovery, counts. Draft
skydex/muse_1061varnative/roman-1061-native-variable-search/ (limits or
candidates wording per outcome, title avoids null wording if candidates).
claim:/reproduce: naming every staged file, images.figure set. Staging script:
if-grep-then-exit leftover-path test proven planted in scratch dry run;
limits enforced (<=95 files, <4MB, <=500KB/file, <=150KB/image,
short_description<=120). Offline validator exit 0 recorded. No git/PR.

## Amendments
(none at freeze)
