# muse_lmcceph frozen rules — frozen 2026-12-13, BEFORE any strip box was counted
# (freeze timestamp from kurn clock at writing; step-zero aggregates below were seen,
#  no CMD strip count had been run by this agent when this file was written)

## Novelty (checked first, 2026-12-13)
No duplicate Roman LMC Cepheid instability-strip CMD census was found in
skydex/muse entries or progress-muse.md. Closest distinct work, with boundaries:
- muse_lmcmira (PR 933 queue): cross-epoch long-trend search for bright-red stars
  in 1018 using 1006 colours; unsaturated bright-red parent collapses to 55 stars
  (F146 below 18 saturated); NO CMD census. Adopted here only for its measured
  saturation lesson and its positionally joined epoch product (via lmcrgb).
- muse_lmcrgb (PR 940): LMC RGB/AGB CMD census, red box F106-F158 0.15-0.70 and
  F129-F158 0.08-0.45, Tier P F158 18-23. Disjoint/redder than the Cepheid strip
  box frozen below; its matched_all product and saturation tables are reused
  READ-ONLY here. Its RGB box is a control here, not the selection.
- muse_lmcrrlyr (running): RR Lyrae PERIOD search (P 0.18-1.0 d) in an HB box
  (F146 19.0-20.6, F062-F158 -0.90..0.30) on date-B light curves. Period-based,
  different class; RR Lyrae enter this CMD strip only as a quantified contaminant
  (negative control + decomposition). No period search is done here.
- muse_bulgeceph: Cepheid period feasibility in the BULGE program 1054 (different
  field/distance/cadence; headline periods unrecoverable there too). Distinct.
- muse_lmcbe: blue hot-star colour box in the same 1006x1018 field (Be/IR-excess
  proxies); no Cepheid strip selection. muse_lmcclusters/oldclusters: single-band
  1018 density cluster searches, explicitly no colour. muse_crowding PR898:
  completeness vs crowding, read-only caveat here. code/lmcvar PR540: GLS periodic
  search P<=8.5 h; period-based, no frozen CMD strip census. External OGLE Cepheid
  catalogues are the positive-control sample, not a Roman CMD census.
If a duplicate Roman LMC Cepheid CMD-strip census is found later, stop and hand off.

## Step-zero audit (00_stepzero.py, aggregates only, seen before freezing)
- 1018: 865 exposures, ALL F146. Dates 2026-11-17 (217) and 2026-11-29/30 (648),
  median target (80.347,-69.555). 1018 alone gives NO colour.
- Cadence (lmcmira audit, read-only): date A 216 exp over 6.88 h (2026-11-17),
  date B 648 exp over 21.21 h (2026-11-29/30), median A->B separation 12.598 d,
  full span 13.182 d. 1006 colour epoch 2026-11-09/10 over hours (8-20 d before
  1018 dates), not simultaneous with 1018 and not simultaneous across filters.
  Cepheid periods span ~0.3-50 d: two short clusters 12.6 d apart cannot determine
  Cepheid periods (at most a phase fragment per cluster; aliasing dominates).
  => This task claims NO periods, does NO period search, and assigns NO Cepheid
  classification to individual CMD-box sources. CMD strip census only.
- Matched sample (read-only lmcrgb matched_all, itself lmcmira positional join to
  lmcvar 1006 colours on date-B sid; sid is a per-date row index, never joined
  across dates): 1861129 date-B rows; 815526 common; 745251 common-valid
  (n1>=150, n2>=450); parentS definition below 684535; Tier P 639434.
- Colour completeness (lmcrgb table, read-only): finite/sn>=10 F106/F129/F158 is
  >=0.997 for F158>=17.5 in common-valid; 0.87-0.94 at F158 13.5-15.0.
- Saturation (lmcrgb/lmcmira tables, read-only, re-tabulated in step-zero):
  both-epoch sat<=0.2 fraction in common_valid is 0.000 for mean F146<17.5,
  0.005 at 17.5-18.0, 0.804 at 18.0-18.5, 0.972-0.993 at 18.5-22.0. By F158:
  0.000 at F158<=17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5.
- OGLE Cepheid controls matched 1 arcsec (offset-corrected) to COMMON rows
  (positions only for matching; catalogue P/I used only for these aggregate
  quantiles and PL fits, disclosed; P is never used in strip selection):
  CEP-F ext 2439, matched 24: m158 med 15.86 (q05 15.14, q95 16.39),
    c106 med -0.183 (q05 -0.275, q95 -0.070), c129 med -0.083 (q05 -0.151, q95 -0.033),
    c062 med +0.063, both-unsat fraction 0.000. PL fit (n=22):
    m158 = -3.061*log10(P) + 17.481; Imag = -3.207*log10(P) + 17.025.
  CEP-1O ext 1780, matched 20: m158 med 16.08 (q95 17.93), c106 med -0.272
    (q05 -0.379, q95 -0.137), c129 med -0.127, both-unsat 0.050.
  CEP all-class matched 44: m158 med 15.94 (q05 15.13, q95 17.26),
    c106 q05 -0.340 q95 -0.067 (min -0.380, max +0.099),
    c129 q05 -0.173 q95 -0.032 (min -0.185, max +0.029), both-unsat 0.023.
  T2CEP matched 4: m158 med 16.83, c106 med -0.059, both-unsat 0.250 (n=4, stated).
  ACEP matched 1 (F-mode file): m158 17.93, c106 -0.225, both-unsat 0.000.
  ext_all CEP-labelled rows matched 170: m158 med 15.96, c106 med -0.221.
  => The catalogued Cepheid population in this footprint sits at m158 ~14.5-17.9
  where the both-unsaturated fraction is 0.000-0.05: classical Cepheids are
  bright and saturated in 1018 (66 s exposures), as lmcmira/lmcrgb found for
  Miras/giants. An unsaturated clean Cepheid census does not exist in these
  catalogues; see tiers below.
- Period-luminosity scale stated for the strip (DM=18.48 adopted, as lmcvar):
  F-mode fit above gives m158 = 19.0 at P=0.3 d, 17.48 at P=1 d, 16.02 at P=3 d,
  14.42 at P=10 d, 12.8 at P=50 d (extrapolated). So the PL sequence crosses the
  unsaturated window (m158>=18) only at P<~0.7 d (first-overtone tail) - i.e.
  Tier P can contain at most the faintest short-period Cepheid tail, while the
  classical strip proper (P 1-50 d) lies in the saturated Tier S regime.
  Type II Cepheids are ~1.5-2 mag fainter than classical at fixed P (their 4
  matched controls here: m158 15.8-18.8) and anomalous Cepheids intermediate;
  both still mostly brightward of 18 in this footprint.
- Planck colours (lmcrgb model table, read-only): 5000K c106 -0.213..-0.079,
  c129 -0.146..-0.090 (Av 0-1); 6000K c106 -0.342..-0.208, c129 -0.203..-0.147;
  4500K c106 -0.123..+0.011; 4000K c106 -0.007..+0.127. Cepheid strip temperatures
  (~4500-7000K through the cycle) therefore map to c106 roughly -0.35..+0.05,
  consistent with the matched OGLE quantiles above.
- Negative controls (step-zero): RR Lyrae matched 397, m158 med 19.58,
  c106 med -0.296 (q05 -0.498, q95 +0.043), both-unsat 0.962 - RR colours overlap
  the strip box and RR magnitudes sit inside Tier P; contamination is expected
  and decomposed post-hoc. OSARG RGB/AGB: c106 med +0.44/+0.45, both-unsat 0.000.
- No CMD strip box was counted before this freeze.

## Frozen scope and tiers (derived from the audit, before box counting)
- TIER P (primary, unsaturated): common-valid + finite F106/F129/F158 sn>=10 +
  sharpness 0.35-1.10 + sat1<=0.2 AND sat2<=0.2 per star + 18.0<=m158<=23.0.
  CMD slice only: at these magnitudes the strip box is dominated by field stars
  (main sequence / HB) by construction; known-Cepheid content is measured
  post-hoc by decomposition, never assumed pure.
- TIER S (saturated-inclusive diagnostic): same parent WITHOUT the per-star sat
  cut and WITHOUT the m158>=18 boundary, per mag bin with saturated fraction.
  Captures the bright classical Cepheid locus with unreliable fluxes. No Tier S
  star is claimed as a measured Cepheid.
No completeness correction applied. PR898 (read-only): 1018 F146 catalogue
recovery 0.906-0.960 at mag 20.25-23.75 — caveat scale only, different sample.

## Frozen CMD selection (primary plane F106-F158 vs m_f158)
Strip box (frozen; matched OGLE Cepheid q05-q95 widened for cycle temperature
width/reddening plus Planck 4500-6000K colours, NOT tuned on field counts):
  -0.45 to +0.10 in F106-F158 AND -0.28 to +0.06 in F129-F158
Tier P_strip = Tier P parent AND box. Tier S_strip = Tier S parent AND box.
Counts per 0.5-mag m158 bin (13.0-24.0) and per c106 colour bin (full parent,
no colour cut) for both tiers. F062-F158 descriptive only.
Note the strip is a box in this census (brief: frozen strip box); a slanted
PL-following strip is not fitted, stated as a limitation.

## Controls (frozen, same parent/tiers)
- Shifted boxes +-0.30 mag in both F106 bounds (F129 unchanged), per tier/mag.
- RGB box (lmcrgb G: 0.15-0.70, 0.08-0.45) counts per tier/mag; blue mirror box.
- Positive controls OGLE CEP-F, CEP-1O, CEP-all, T2CEP, ACEP-F/1O/all (positions
  only; periods withheld from selection): fraction colour-finite in strip box,
  fraction in strip+TierP, fraction in strip+TierS — on BOTH common-matched and
  parentS-matched denominators. Post-hoc recovery by catalogue-period bins
  (P<1, 1-3, 3-10, 10+ d) reported descriptively; period never used in selection.
- Negative controls OGLE4 RR Lyrae, OGLE3 OSARG RGB/AGB: fraction in strip box.
- Field decomposition: Tier P/S strip sources matched raw at 1 arcsec to each
  known group above (union = any-group); unmatched = CMD-box sources only,
  explicitly NOT new Cepheid claims.
- Annuli about (80.347,-69.555): frozen <0.4, 0.4-0.8, 0.8-1.2, >1.2 deg plus
  descriptive finer bins; approximate grid-hull densities labelled approximate.
  Per-detector table too.
- No pixel verification (catalogue-level census, no individual claims).
  Latent test not applicable (multi-epoch medians, >=150+450 exposures; no
  single-date faint-source claim).

## Deliverable and staging (frozen)
Measurement/null-result entry, no new-object claims, no periods. House credit
Muse Ember 1.1 format: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by and
measured_by with Muse Ember 1.1 (AI agent). Staging <=95 files, <4 MB total,
<=500 KB/file, <=150 KB/image, short_description <=120 chars; staging script
fails on either limit and on leftover local paths, with planted-bad-file proof
in a scratch dry run; offline validator recorded. No git/PRs/publishing.

## Amendments
None at freeze. Any later change appended dated, with what had been seen.
