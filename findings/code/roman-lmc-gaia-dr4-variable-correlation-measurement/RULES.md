# muse_gaiadr4varlmc RULES — FROZEN 2026-12-13T05:14Z (kurn clock) BEFORE any DR4-to-Roman match count

Task: Gaia DR4 variable-star correlation with Roman LMC data (program 1018 footprint
+ program 1006 colours, via the read-only lmcrgb matched_all product). Measure
(a) DR4 RR Lyrae / Cepheid recovery in the prior Roman HB / instability-strip
selections, (b) DR4 variables in the footprint with no Roman counterpart or
outside the prior Roman boxes, dispositioned against on-disk OGLE/VMC/VSX and
SIMBAD, as candidate new objects only under the frozen gates below,
(c) false-match rates from shifted cones. NO new-variable claim without all
frozen gates + disposition. Saturation tiers explicit (1018 saturates brightward
of F158 ~17.5). Own folders ONLY: code/muse_gaiadr4varlmc/,
work/muse_gaiadr4varlmc/, skydex/muse_gaiadr4varlmc/. No git/PRs/publishing.
1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in shell
and os.environ before numpy. Start a worker only while 1-min load <27; never >=32.

## Novelty gate (done first; stop-if-duplicate checked)
- muse_gaiavars (PR979): Gaia DR3 vari recovery in PFAC 1084 deep field. DR3,
  different field, no LMC, no DR4. Not a duplicate.
- muse_lmcrrlyr (PR1037): Roman-native RR Lyrae PERIOD search (date-B light
  curves) in HB box F146 19.0-20.6, F062-F158 -0.90..0.30. No Gaia data at all.
- muse_lmcceph (PR1016): Roman LMC Cepheid instability-strip CMD census
  (1006 colours; OGLE Cepheid controls; strip box F106-F158 -0.45..0.10 AND
  F129-F158 -0.28..0.06; Tier P unsaturated F158 18-23, Tier S saturated-inclusive).
  No Gaia DR4 denominator, no per-source DR4 disposition.
- muse_lmcrgb (PR940): RGB/AGB CMD census (red box, disjoint). Its matched_all
  product is reused READ-ONLY here. muse_lmcmira/lmcpn: trend/PNe searches in
  same field, no DR4 vari correlation.
- muse_gaiadr4new (parallel sibling): DR4-vs-DR3 source correlation in deep
  fields 1049/1062/1084. Different fields/classes (source correlation, not
  LMC vari recovery). muse_gaia4var (wave-8 note in progress-muse.md): DR4
  variables in Roman footprints in general; this task is the LMC 1018/1006
  RR/Cepheid-recovery + OGLE-dispositioned candidate scope stated in the brief.
No duplicate DR4-vari x Roman-LMC correlation found in code/muse_* folders,
skydex/muse_* folder list, progress-muse.md or README.md. Proceed.

## Step-zero + TAP inventory seen BEFORE this freeze (no Roman matching yet)
- Roman matched_all (lmcrgb, read-only): 1,861,129 rows; common 815,526;
  common-valid (n1>=150, n2>=450) 745,251; parentS (valid + finite F106/F129/F158
  sn>=10 + sharpness 0.35-1.10) 684,535; parentP (parentS + sat1<=0.2 & sat2<=0.2
  + F158 18-23) 639,434. Footprint (valid rows): RA 79.519-80.986, Dec -69.970..-69.157;
  median centre (80.2826,-69.4822); convex-hull area 0.318 deg2 (decimated x10 hull,
  saved footprint_hull_proj.npy); radius from centre max 0.498 deg.
- Saturation (re-tabulated in 00_stepzero): both-epoch unsat fraction 0.000 at
  F158 13-17, 0.019 at 17-18, 0.962 at 18-19, >=0.93 at 19-23 (valid rows).
  Classical Cepheids (F158 ~15-17) are therefore in the saturated regime;
  RR Lyrae (F158 ~19.6) are unsaturated. Tiers below are mandatory.
- Astrometry audit (on-disk DR3 gaia_vari 6,843 rows vs Roman common, epoch
  2016.0): raw within-1as matches 1,209, median sep 0.045 arcsec, 88.2% <=0.3as;
  PM-propagated to 2026.91: 1,211, median 0.037 arcsec, 87.9% <=0.3as, median
  offset (-0.012,+0.001) arcsec. Units verified. Primary radius 0.3 arcsec
  (as muse_gaiavars); 1.0 arcsec reported as diagnostic only.
- TAP_SCHEMA inventory (01_tap_inventory.py, cached in raw/): gaiadr4 schema has
  120 tables; vari tables present: vari_agn, vari_cepheid,
  vari_classifier_feature, vari_classifier_result, vari_compact_companion,
  vari_eclipsing_binary, vari_flaring_star, vari_gvd_classifier_feature,
  vari_long_period_variable, vari_microlensing, vari_planetary_transit,
  vari_pms_oscillator, vari_rad_vel_statistics, vari_rotation_modulation,
  vari_rrlyrae, vari_short_timescale, vari_summary, vari_unsupervised, vari_yso.
  gaia_source has ref_epoch, ra, dec, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe.
  Canary C (table-presence only): vari_rrlyrae joined to gaia_source in a
  0.1-deg cone at (80.35,-69.55) returned n=64. NO Roman matching had been run
  when this file was frozen; the only DR4 count seen is that canary.

## Gaia DR4 queries (frozen; ESA quota discipline)
Service: ESA Gaia TAP sync (gea.esac.esa.int), generic User-Agent, read-only.
Canaries (01) passed before any main query. Main cone: centre (80.2826,-69.4822),
radius 0.65 deg (covers the 0.498-deg-radius footprint with margin; hull decides
footprint membership, not the cone). Every query ADQL + CSV response cached in
work/muse_gaiadr4varlmc/raw/ with a dated query log; no re-query of cached tables.
Tables joined to gaiadr4.gaia_source on source_id (source_id, ra, dec, ref_epoch,
pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe) within the cone:
1. vari_summary (PRIMARY denominator): in_vari_* flags, range_mag_g_fov,
   trimmed_range_mag_g_fov, median_mag_g_fov, num_selected_g_fov.
2. vari_classifier_result: classifier_best_class_name, classifier_best_class_prob.
3. vari_rrlyrae: pf, p1_o, best_classification, peak_to_peak_g.
4. vari_cepheid: pf, p1_o, type_best_classification, mode_best_classification,
   peak_to_peak_g.
5. vari_eclipsing_binary: frequency. 6. vari_short_timescale: frequency.
7. vari_long_period_variable: score_lpv, model_phot_frequency.
8. vari_rotation_modulation: best_rotation_period.
Class definitions AS IN THE TABLES (no reclassification by this agent):
RR = row present in vari_rrlyrae; CEP = row present in vari_cepheid;
classifier class = classifier_best_class_name verbatim (missing kept separate).
Period (days, precedence first finite): rrlyrae pf else p1_o; cepheid pf else
p1_o; eclipsing 1/frequency; short_timescale 1/frequency; LPV
1/model_phot_frequency; rotation best_rotation_period. Rows in overlapping
tables keep all flags; class counts report overlaps, headline RR/CEP use
table membership (a source in both RR and CEP tables counted in both, stated).

## Propagation and matching (frozen)
Positions propagated per-row from gaia_source ref_epoch (fallback 2016.0 if null)
to 2026.91 (1018 date-B epoch, 2026-11-29/30) using pmra (already cos-dec
included) / pmdec: ra += pmra*dt/3.6e6/cos(dec), dec += pmdec*dt/3.6e6 (deg).
Rows lacking ra/dec/pmra/pmdec/ref_epoch are counted and excluded from primary
matching (kept in cone denominators). Nearest-neighbour match radius 0.3 arcsec
to Roman matched_all rows (read-only). Match sets reported nested: any-row,
common, common-valid, parentS, parentP. Many-to-one counted with duplicate flag;
headline fractions use unique DR4 source_ids matched. Separation distribution
reported as a-posteriori check, not a cut change.
Footprint membership: inside the projected convex hull of common-valid Roman
rows (decim10 hull from step-zero; matplotlib Path in projected coords).
Hull includes detector gaps approximately — stated limitation.

## Recovery definitions (a) — frozen
Roman boxes (prior agents, verbatim): HB box = mean1018 in [19.0,20.6] AND
F062-F158 in [-0.90,0.30] (lmcrrlyr). Cepheid strip box = F106-F158 in
[-0.45,0.10] AND F129-F158 in [-0.28,0.06] (lmcceph).
- RR recovery: fractions (i) of DR4 vari_rrlyrae rows in footprint hull with PM
  ("RR_footprint"), (ii) of those matched in parentS/parentP, (iii) of matched
  (>=0.3as, parentS) whose Roman counterpart is in the HB box. All three reported,
  by G magnitude [<18,18-19,19-20,>=20] and period [<0.3,0.3-0.45,0.45-0.6,0.6-0.9,>=0.9] d.
- CEP recovery: same denominators for vari_cepheid rows, counterpart in strip box,
  split TierP (in parentP) vs TierS-only (in parentS but not parentP: bright/
  saturated). Report median Roman F158 and both-unsat fraction of matched CEP.
  A saturated-tier capture is NEVER reported as an unsaturated recovery.
Wilson 95% intervals; n<10 shown as counts. No period search in Roman data is
done here (1018 cadence cannot support Cepheid/RR periods per lmcceph audit);
recovery is positional + CMD-box capture of catalogued DR4 variables.

## Candidate-new gates (b) — ALL required, frozen
A DR4 source is a "candidate (unconfirmed)" only if ALL hold:
N1 In footprint hull, with position+PM, and present in a specific vari_* table
   among the 8 queried (not vari_summary flag alone).
N2 No known-variable match: (i) source_id absent from on-disk DR3 gaia_vari.csv;
   (ii) no ext_all row (cats OGLE3, OGLE4, VSX, VMC, EROS2, MACHO, SIMBAD) within
   2.0 arcsec of the propagated position. (2 arcsec absorbs OGLE mean-epoch /
   Gaia PM differences for LMC systemic motion; stated.)
N3 Either no Roman matched_all row within 0.3 arcsec (unmatched subcase), OR a
   Roman counterpart that is outside BOTH the HB box and the Cepheid strip box.
N4 Catalogue-real check: if a Roman counterpart exists it must be a multi-epoch
   catalogue source (common-valid: n1>=150 & n2>=450) with sharpness 0.35-1.10
   and ext==False; multi-epoch medians over >=150+450 exposures make the latent
   (persistence) test not applicable (lmcceph precedent, stated). If no Roman
   counterpart: nearest common-valid Roman distance and in-hull status reported.
   L2 pixel cutouts are attempted only for <=5 top candidates if feasible with
   existing patterns; otherwise recorded plainly as not pixel-checked and the
   candidate wording stays "candidate (catalogue-level, not pixel-checked)".
N5 Fresh SIMBAD cone (2 arcsec) per candidate passing N1-N4, cached in raw/;
   a SIMBAD hit disqualifies, a failed query = not checked = cannot be claimed
   (kept listed as not-claimed with reason).
Candidates are listed row-by-row in tables with class, period, G, Roman mags/
colours or nearest-distance, OGLE/VMC/SIMBAD disposition. No candidate is
called confirmed/new-variable in the entry claim; wording is
"candidate new objects (unconfirmed)" per house style.

## Controls (c) — frozen
Shifted-cone false-match rates: propagated DR4 positions shifted +10 arcsec in
RA and +10 arcsec in Dec separately (after propagation), matched identically
(0.3 arcsec, any-row and parentS/HB/strip captures). Real vs shifted counts at
every denominator level. Shifted candidates passing N1-N4 analogues counted too
(expected ~0 passing the full gate; reported either way).

## Stratification and deliverables
Counts per DR4 table (8 queried + vari_summary flags for the other vari tables
present in TAP_SCHEMA but not queried as denominators — listed as not queried),
per classifier class, per G bin, RR/CEP period bins, Roman F158 bins with
saturation fraction. Figures (PNG, viewed): (1) footprint + DR4 RR/CEP positions
with matched/unmatched and box status; (2) recovery denominators/fractions with
Wilson intervals split TierP/TierS for CEP; (3) CMD planes (F062-F158 vs mean1018
HB box; F106-F158 vs F158 strip box) with DR4 RR/CEP counterparts marked.
Draft entry in skydex/muse_gaiadr4varlmc/ with EXACT credit:
discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by
Muse Ember 1.1 (AI agent) on the public products".
claim:/reproduce: files naming ALL staged files incl. query caches (raw ADQL+CSV
bundled as a concatenated text table file if needed to stay within limits; bulky
per-query CSVs rebuildable by the TAP script and so stated — every staged file
must be named in reproduce:). Stage limits <=95 files, <4 MB total, <=150 KB/image,
<=500 KB/file; staging script fails on limits and on leftover paths (if-grep
pre-sed test), planted-bad-file proof in scratch dry run; offline validator run
and logged (coordinator runs live validator). HANDOFF.md kept current.

## Not checked unless logs say otherwise
SIMBAD/VSX beyond ext_all + per-candidate cones; OGLE alert streams; Gaia epoch
photometry; vari tables beyond the 8 queried denominators (agn, compact_companion,
flaring_star, microlensing, planetary_transit, pms_oscillator, rad_vel_statistics,
unsupervised, yso, classifier_feature, gvd_classifier_feature); Roman periods/
amplitudes; L2 pixel verification (see N4); completeness corrections.

## Amendments
(none at freeze; any later change appended dated with reason and what was seen)

## Amendment A1 (2026-12-13T05:20Z, after cone queries, BEFORE any Roman matching)
Seen: dr4_vari_summary cone n=197,636 rows (DR4 summary is far denser than DR3
vari in this field; specific-table counts are the class denominators, not the
summary row count). dr4_classifier full-cone query hit MAXREC=500000 and was
TRUNCATED (n=500000, 53,515 duplicate source_ids): that cache file is deleted
and must not be used. Fix (no threshold/class change): classifier is re-queried
per specific vari table (join vari_classifier_result to each of the 6 specific
tables within the same cone; script 02b), merged, and per source the row with
the highest classifier_best_class_prob is kept (multiple classifier rows per
source exist in DR4). Classifier coverage is therefore the union of the 6
specific tables, stated wherever classifier counts appear; sources only in
vari_summary keep classifier=missing. Matching (03) had not run when this
amendment was written; no Roman match count had been seen.

## Amendment A2 (2026-12-13, coordinator priority update; ORDERING ONLY, no gate/threshold change)
Headline deliverable is now the ranked unknown-objects table: every DR4 source
passing the frozen N1-N3 gates (2,382 rows seen in aggregate in 03_match output;
composition by table seen in aggregate only), ranked, with columns: source_id,
DR4 table(s)/classifier class+prob, coords (propagated), period, G, Roman
counterpart status (matched mags/colours/tier/saturation or nearest-valid
distance), OGLE/VMC/VSX/SIMBAD ext_all disposition (nearest cat/vtype/sep),
DR3-vari flag, and per-gate verdicts N1-N5 with reason. Recovery fractions and
shifted controls are supporting statistics. Ranking tiers (priority order,
deterministic; within tier: classifier_best_class_prob descending (missing
last), then phot_g_mean_mag ascending, then source_id ascending):
T1 in vari_rrlyrae or vari_cepheid; T2 in vari_eclipsing_binary & N4 pass;
T3 in vari_short_timescale & N4 pass & period finite; T4 in
vari_rotation_modulation & N4 pass; T5 matched-outside-boxes & N4 pass
(remaining); T6 no-Roman-counterpart & nearest common-valid <=60 arcsec & N4
pass (remaining); T7 in vari_long_period_variable & N4 pass (remaining);
T8 N4 fail (all remaining). Fresh SIMBAD TAP cones (2 arcsec, table basic via
simbad.cfa.harvard.edu TAP, canary on an ext_all SIMBAD object first) are run
for the top 60 N4-passing ranked unknowns only; all other unknowns keep
SIMBAD verdict = not freshly checked (ext_all SIMBAD on-disk disposition from
2026-12-11 already applied at N2). A source is a claimed "candidate
(unconfirmed)" in the entry only if it passes N1-N4 AND its fresh SIMBAD cone
returns no hit; SIMBAD failures are not checked and cannot be claimed. No
frozen gate, radius, box or tier is changed by this amendment.

## Amendment A3 (2026-12-13, dedup vs muse_gaia4var + SIMBAD query-form fix)
Coordinator flagged possible overlap with muse_gaia4var (wave 8). Read on disk
before any further query: its RULES.md (frozen 2026-12-13T05:23Z), HANDOFF.md,
code/00_inventory.py + 01_gaia_query.py. Precise comparison:
- Footprints: gaia4var = 1049 COSMOS, 1062 EDFS, 1084 PFAC only (master-match
  decides "in footprint"). It states LMC/M13/bulge ext tables are
  "field-irrelevant ... not used as dedupe for these fields". No 1018/1006,
  no LMC cone anywhere in its RULES/code/HANDOFF.
- Vari tables: overlapping choice (vari_summary denominator + classifier +
  rrlyrae/cepheid/eclipsing/long_period/short_timescale/rotation periods,
  2017.5 ref_epoch) but on disjoint sky; gaia4var additionally presence-only
  flaring/yso/agn/pms_oscillator, which this task does not query.
- OGLE disposition: gaia4var queries NO OGLE/VMC/VSX/SIMBAD (dedupe = on-disk
  DR3 lists for PFAC/1062 + Skydex index; "VSX/SIMBAD are NOT queried").
  This task disposition is per-object vs on-disk OGLE3/OGLE4/EROS2/MACHO/VSX/
  VMC/SIMBAD ext_all (2 arcsec) + fresh SIMBAD TAP cones for the top-60
  shortlist — a remainder gaia4var does not cover at all.
- Unknown-objects deliverable: gaia4var claim-ready requires Roman-CONFIRMED
  variability (Tier A light curves / Tier B visit test) + pixel/latent in
  deep fields; unmatched/outside-box DR4 sources cannot be claim-ready there.
  This task headline is the inverse: DR4 variables in the 1018 footprint NOT
  explained by prior catalogues/boxes, with 1018 saturation tiers (TierP/TierS)
  and HB/strip box recovery as supporting statistics.
Verdict: NOT a duplicate. Continue ONLY this LMC remainder (unchanged frozen
gates). No new Gaia TAP queries are made under this amendment (cone caches
from 02/02b reused; the gaia4var agent is not duplicated on the LMC cone).
SIMBAD fix (no gate change): first SIMBAD attempt (TOP-5 cone form) returned
HTTP 400 on the canary and all 60 (logged in raw/simbad_query_log.txt);
query form is replaced verbatim by the working pattern in
code/lmcvar/24_zz_known.py simbad() (DISTANCE sep, ORDER BY sep, no TOP).
If the canary then fails, the whole SIMBAD stage is recorded NOT_CHECKED.
