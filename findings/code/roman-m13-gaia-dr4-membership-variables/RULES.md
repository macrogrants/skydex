# muse_gaiadr4m13 RULES — FROZEN 2026-12-13T06:27Z (kurn clock) BEFORE any Gaia DR4-to-Roman match count
# Amendments must be dated, with reason, and never move a threshold after seeing the count it changes.

Task: Gaia DR4 x Roman M13 (program 1055 footprint). (1) DR4 proper-motion/parallax
membership for Roman M13 sources (bulk cluster motion estimated from the cone itself,
frozen procedure below, computed before outlier gates); (2) DR4 variable tables in the
M13 cone matched to Roman sources — recovery in known M13 variable selections + DR4
variables outside prior Roman selections; (3) DR4-only sources (no DR3 counterpart)
matched to Roman M13 detections. Headline: UNKNOWN-OBJECTS table with per-object
verdicts (member / outlier / new-variable candidate), dispositioned vs SIMBAD/Gaia/
Skydex M13 lists on disk + fresh cones for finalists. Saturation/crowding in the core
stated plainly, quantified via cone counts vs radius.
Folders ONLY: code/muse_gaiadr4m13/, work/muse_gaiadr4m13/, skydex/muse_gaiadr4m13/.
No git/PRs/publishing. 1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR
threads=1 in shell and os.environ before numpy. Start a worker only while 1-min load
<27; never start at >=32. Generic ESA TAP User-Agent sky-gaiadr4m13/1.0, sequential.

## Novelty gate (done first, 2026-12-13, on disk)
- muse_m13wd (PR1033): Roman 1055 WD CMD-locus box search (F062-F213/F106-F213 tiers),
  Gaia DR3 PM membership only as a column. No DR4, no PM-membership census, no DR4 variables.
- work/m13 (PR607 periodic variables, PR652 latent follow-up, PR653 minor planets,
  candidates_final 53 rows) + skydex/m13var objects.csv (27 rows): Roman-native sine/
  period search on F146 time series. No Gaia DR4 tables, no DR4-only class, no PM membership.
- muse_eclipse (PR903): BLS eclipses on M13+bulge light curves. No DR4.
- Parallel gaia4* wave (read on disk 2026-12-13): muse_gaia4new (DR4-vs-DR3 new matches,
  fields 1049/1062/1084), muse_gaia4var (DR4 variables, 1049/1062/1084), muse_gaia4pm
  (DR4 PM high-motion/anomaly, 1049/1062/1084), muse_gaia4xp, muse_gaia4spec,
  muse_gaia4nss (all deep fields). NONE covers program 1055 / M13 cone (verified in their
  RULES.md field boxes: 1049/1062/1084 only) or M13 bulk-motion membership.
- muse_gaiadr4varlmc (LMC DR4 vari), muse_gaiadr4new (STOPPED-DUPLICATE vs gaia4new,
  deep fields), muse_gaiadr4bulgepm/lmcpm (bulge/LMC PM): different footprints.
Verdict: NOVEL as scoped (1055 x DR4 membership + DR4 variables + DR4-only). Proceed.

## Step-zero audit seen before freeze (aggregates only, 00_audit.py)
work/m13/results/startable.parquet: 560,789 rows (date0 305,780; date1 255,009;
qual 389,182). RA 249.840-251.236, Dec 36.127-36.899; r_arcmin from centre
(250.4218,+36.4599) quantiles [.5,.9,.95,.99,1] = 6.3,21.1,26.8,34.2,39.9 arcmin.
F146 mag quantiles [.01,.5,.99] = 16.8,22.2,25.3. DR3-era columns on disk:
gaia_dr3_field.csv 65,545 rows (box beyond footprint), DR3 vari tables in
work/m13/ext/ (rrlyrae 18, eclipsing 42, cepheid 3, lpv 8, short_timescale 4,
ms_oscillator 4, summary 262, classifier 259 rows in the M13 field files),
known_all.csv 693, known_simbad 191, known_vsx 159, known_clement 75,
simbad_field_0p75deg.csv 3,542 rows. Prior Roman selections: periodic_catalogue.csv
53, candidates_final.csv 53, new_variable_candidates.csv 31, skydex/m13var objects.csv 27.
No DR4 match/outlier/variable-survivor count was computed before this freeze.

## Frozen samples / geometry
- Centre C = (250.4218, +36.4599). Cone radius R_cone = 0.75 deg (covers startable
  max r 39.9 arcmin + margin). Gaia queries: 4 sub-cones radius 0.50 deg centred at
  C + (±0.25/cos(dec), ±0.25) deg, deduped by source_id, then cut to r<=0.75 deg of C
  (tangent-plane separation). If a sub-cone fails after 3 tries it is NOT CHECKED for
  that tile and coverage loss is stated by tile (never treated as empty).
- Roman parent: startable date==1 rows (epoch 2026.85 approx, 2026-11-04), one row per
  entry as stored; columns ra/dec/mag(F146)/r_arcmin/nn/is_ext/sat_frac/both_dates/
  gaia_source_id(DR3)/pm_member(DR3-era)/colours m_f*. No image-flag cut.
  Roman epoch for propagation = 2026.85. DR4 ref_epoch per row (expect 2017.5).
- DR3 comparison (read-only, on disk): work/m13/ext/gaia_dr3_field.csv positions+PMs;
  DR3 absence = no DR3 row matched to the Roman source at the DR3 tiers below AND no
  DR3 row within 0.3 arcsec of the DR4 source propagated catalogue-to-catalogue
  (DR4 2017.5 -> DR3 2016.0). Both tests recorded; headline DR4-only requires both.

## TAP inventory + controls (before field matching; own queries, cached)
ESA TAP sync https://gea.esac.esa.int/tap-server/tap/sync, MAXREC safeguard stated per
query, 3 tries, timeout 120 s. Inventory: TAP_SCHEMA tables/columns for gaiadr4;
confirm gaia_source and vari tables (vari_summary, vari_rrlyrae, vari_cepheid,
vari_eclipsing_binary, vari_long_period_variable, vari_short_timescale,
vari_rotation_modulation, vari_classifier_result) and exact column names.
Must-return controls: (C1) Barnard-field 0.1deg cone in gaiadr4.gaia_source returns a
row with |PM|>1000 mas/yr; (C2) Sirius-field 0.1deg cone >=1 row; (C3) M13-centre
0.05deg cone in vari_rrlyrae >=1 row; (C4) 2-arcsec round-trip on a returned row.
A searched table failing its control/query after retries = NOT CHECKED for that table.
Excluded stated: vari_agn, compact_companion, flaring_star, microlensing,
planetary_transit, pms_oscillator, rad_vel_statistics, unsupervised, yso,
classifier_feature tables (presence captured only via vari_summary flags if queried).

## Matching (frozen)
Propagate DR4 positions ref_epoch->2026.85 with pmra/pmdec (pmra is pmra* convention;
ra += pmra*dt/3.6e6/cos(dec), dec += pmdec*dt/3.6e6). Sources without PM: catalogue
position, flagged unpropagated, secondary tier only.
- Primary tier: nearest neighbour, radius 0.3 arcsec, DR4-propagated to Roman date1.
  Secondary diagnostic tier: 0.3-1.0 arcsec (reported, never in headline counts).
  Ambiguity (2nd neighbour within radius) flagged, nearest kept, count stated.
- Same tiers for DR3 (epoch 2016.0 -> 2026.85) on cached DR3 field rows.
Units verified with a known pair (a periodic_catalogue object with a DR3 id) before counts.

## Bulk motion + membership (procedure frozen; value from the cone itself)
B1. Bulk sample: DR4 sources in cone with finite pmra/pmdec+errors, phot_g_mean_mag<=20.5,
    r<=15 arcmin of C. Bulk = (median pmra, median pmdec) of that sample. NO outlier
    rejection before B1 (median is the estimator; rejection would bias it).
B2. Scatter model: residuals of bulk sample; s = 1.4826*median(|resid|) pooled over the
    two components, floored at 0.30 mas/yr (floor frozen here; M13 internal dispersion
    plus field leakage makes sub-0.3 implausible as a total 1-D scatter). Per-source
    variance = err^2 + s^2 per component. chi2_pm = sum over components (resid^2/var), 2 dof.
    Parallax reference: median parallax of bulk sample rows passing chi2_pm<=9 (computed
    after B1/B2, stated as derived, used only as a per-object flag with its own sigma).
B3. Verdicts per Roman-matched DR4 source with PM: MEMBER if chi2_pm<=9; OUTLIER if
    chi2_pm>25 AND |pm-bulk| >= 5 mas/yr; GREY otherwise (9<chi2<=25 or chi2>25 with
    small offset). MEMBER/OUTLIER are measured classifications under this frozen model,
    stated as such; GREY never promoted.
B4. Radius-dependent field contamination: in annuli [0-2,2-5,5-8,8-15,15-30,30-45] arcmin
    report N_DR4_PM, N_member, N_outlier, N_grey, matched-to-Roman fraction, and the
    outlier surface density; compare with the offset cone (centre C+(0,+1.0deg), same
    tile pattern, gaia_source only) outlier density. Core completeness: DR4 rows per
    annulus vs Roman startable rows per annulus and matched fraction vs F146 mag bin —
    stated plainly (Gaia is incomplete/confused in the core; no core number is extrapolated).

## Variables (frozen)
V1. vari_summary in cone = variable denominator (deduped source_id). Period tables joined
    by source_id: rrlyrae pf (else p1_o), cepheid pf (else p1_o), eclipsing 1/frequency,
    lpv 1/model_phot_frequency if present else 1/frequency, short_timescale 1/frequency,
    rotation best_rotation_period if present. Classifier best_class_name/prob recorded.
V2. Recovery: DR4 variable matched (primary tier) to a Roman source within 2 arcsec of
    any row of periodic_catalogue.csv / candidates_final.csv / new_variable_candidates.csv /
    objects.csv (prior Roman selections) = RECOVERED-IN-PRIOR. Counts by DR4 table.
V3. New-variable candidate (headline gate, ALL required): DR4 variable (summary flag or
    period-table row) with primary Roman match, NOT within 2 arcsec of any prior Roman
    selection row, NOT within 2 arcsec of known_all.csv / simbad_field rows, no DR3 vari
    table row within 0.3 arcsec propagated (DR3 ext tables), Roman counterpart finite
    F146 mag, and not flagged ambiguous/blended in the match (nn recorded; nn<1 arcsec
    downgrades to candidate-with-blend-flag, stated). Shifted controls (±10 arcsec RA/Dec
    applied to DR4 positions, identical gates) reported beside every real count.
    A V3 passer is called "new-variable candidate", never a confirmed new variable,
    unless pixel verification (below) also passes.

## DR4-only (frozen)
D1. DR4-only Roman match: primary-tier DR4 match to Roman date1, DR3-absent by BOTH tests
    in Frozen samples, finite Roman F146. Reported with G, BP-RP, PM verdict (B3), parallax.
    Cross-flagged vs V3/member/outlier classes (a source can appear in several classes;
    headline table lists each object once with all class flags).

## Unknown-objects headline table (frozen construction)
Union of V3 candidates + D1 DR4-only matches + OUTLIERs that are Roman-matched and pass
disposition (below), one row per Roman source, verdict column = strongest class:
new-variable-candidate > DR4-only-outlier > DR4-only-member > outlier. GREY/member
DR4-only rows are listed as context rows with verdict DR4-only-member (not claimed novel
unless disposition+pixel pass). Every row: ra/dec, Roman F146/r_arcmin/nn/both_dates,
DR4 id/G/BP-RP/PM/parallax/chi2_pm/verdict-B3, DR4 tables present, period if any,
DR3 disposition, known-list disposition (nearest known_all/SIMBAD-field/DR3-vari row +
sep), Skydex match (match.py, index stated), fresh SIMBAD cone result for finalists.
Finalists for fresh SIMBAD cones + pixel: V3 passers ranked by (classifier prob desc,
period-table presence, G asc) capped at 30; pixel subset capped at 12 ranked the same,
plus the top 3 DR4-only outliers. Pixel/latent state stated per finalist (latent
predecessor test required only for single-date/single-visit claims; both_dates recorded).

## Controls / injections (frozen)
- Shifted matching: DR4 positions shifted +10, -10 arcsec RA and +10, -10 arcsec Dec;
  every headline count reported real vs shifted (mean/range).
- Offset cone (C+(0,+1deg)): gaia_source only, same tiles; B1-B3 procedure NOT refit there
  (bulk from real cone applied) to measure field outlier density at fixed model.
- Catalogue-level injection through the match/classify code: 300 synthetic DR4 sources
  (100 member PMs drawn B1/B2, 100 outliers offset 10-30 mas/yr, 100 no-PM) placed at
  random Roman positions in cone; recovery = fraction classified as injected class.
  Stated as catalogue-level (no pixel stage).
- Positive control: known M13 variables (known_all type RR*/SX* etc.) recovery fraction
  in DR4 vari_summary, reported before any new-variable claim.

## Disposition / checks (frozen)
On-disk: known_all, simbad_field_0p75deg, DR3 vari tables, prior Roman selections (above).
Fresh: SIMBAD TAP cones (2 arcsec) for finalists with an Algol canary on the same path;
failure = not checked with reason. Skydex: code/skydex/match.py --csv on headline table
(index as found on disk, commit/date stated; no index rebuild). TNS: not applicable
(stellar/variable scope) — stated. VSX fresh query only if SIMBAD path is live and time
permits; otherwise recorded not checked (on-disk viz_vsx.csv used).

## Draft / staging (frozen)
Own skydex/muse_gaiadr4m13/roman-m13-gaia-dr4-membership-variables/ entry. Credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with
Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis
carried out by Muse Ember 1.1 (AI agent) on the public products".
claim:/reproduce: files naming ALL staged files incl. query caches. Stage limits
<=95 files, <4 MB total, <=150 KB per image (staging script fails if exceeded);
planted-bad-file test in a scratch dry run; offline validator exit 0 required.
Figures viewed (not just generated) before drafting claims from them.

## Amendment A1 2026-12-13T06:29Z (control fix, before any matching)
C1 Barnard control v1 used TOP 20 unordered in a 0.1deg cone and found max|PM|=9.3 mas/yr
(the Barnard row was not in the first 20 arbitrary rows). Fix: same cone + ADQL filter
ABS(pmdec)>5000 mas/yr, still must return a row with |PM|>1000. No threshold/sample change.

## Amendment A2 2026-12-13T06:33Z (column-name fix, before any matching)
gaia_source tile queries failed HTTP 400 (column astrometric_params_solved does not exist; TAP_SCHEMA lists astrometric_params). Column corrected and tiles rerun; first query_log retained in raw/. No threshold/sample change, no matching count computed.

## Amendment A3 2026-12-13T06:55Z (finalist construction; no threshold changed)
Headline unknown-objects table in the draft = ranked finalists (cap 30 for fresh SIMBAD cones) selected in this frozen order: (A) V3 with a specific period-table row (rrlyrae/cepheid/eclipsing/long_period/rotation), (B) DR4-only PM outliers ranked by parallax S/N then G, (C) V3 short_timescale ranked by classifier prob then G, (D) remaining V3 ranked by classifier prob then G (the RULES ranking), (E) bright DR4-only members/outliers by G. Full-class counts are always reported beside finalists. V3 rows whose only DR4 evidence is vari_summary/classifier presence (no period-table row) are dispositioned unknowns, NOT claimed variables; the draft states the V3 total and its classifier-only fraction plainly. Pixel subset = first 12 finalists in this order plus any period-table V3 rows not already included, cap 12 total taken in order.

## Amendment A4 2026-12-13T06:52Z (SIMBAD canary fix)
Algol canary coordinates in v1 of 04_dispose.py were wrong (46.196 deg RA; Algol is at RA ~47.04 deg) and returned 0 rows, so no finalist cone was attempted. Canary replaced by an exact position from the on-disk simbad_field_0p75deg.csv (path self-test); finalist cones rerun. No selection threshold changed.
