---
id: roman-lmc-gaia-dr4-variable-correlation-measurement
name: 'Roman LMC footprint Gaia DR4 variables: ranked unexplained objects, OGLE disposition and RR/Cepheid box recovery'
short_description: 'DR4 vars in Roman LMC footprint: 2382 unexplained, 53 pass SIMBAD gate; RR/Cepheid box recovery'
claim: 'Measurement and limits, no new variable claimed. Gaia DR4 variable tables were correlated with the Roman LMC program 1018 footprint plus 1006 colours (TAP queries 2026-12-13, canary-checked, cached). Of the DR4 variables in the footprint, 2382 pass the frozen unexplained-object gates N1-N3 (in hull, no on-disk OGLE/VMC/VSX/SIMBAD ext_all match within 2 arcsec and no DR3 vari source_id, and either no Roman counterpart within 0.3 arcsec or a counterpart outside both prior Roman boxes); 1000 also pass the catalogue-real gate N4 and 53 of the top-60 shortlist pass a fresh SIMBAD cone (N5). Those 53 are unconfirmed catalogue-level candidates only: shifted-cone controls produce 5057-5083 gate analogues, more than the real 2382, so the frozen gates do not isolate discoveries above chance in this crowded footprint, and no object is claimed as new. Supporting recovery statistics: DR4 RR Lyrae in the hull are matched to Roman at 522 of 669 and 288 reach the frozen HB box; DR4 Cepheids in the hull are matched at 89 of 125 and 81 reach the instability strip, but 0 reach the unsaturated TierP selection (all captures are saturated TierS), because classical Cepheids at F158 about 16 saturate program 1018. The ranked unknown-objects table (all 2382, with per-gate verdicts) is the headline deliverable in tables.txt.'
claim_type: measurement
status: candidate
kind: lmc-gaia-dr4-variable-correlation
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-lmc-gaia-dr4-variable-correlation-measurement/recovery_funnel.png
  figure_caption: 'Denominator funnels: RR Lyrae reaching the HB box, and Cepheids reaching the strip split by saturation tier (0 unsaturated TierP).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1018 LMC mosaic (2026-11-17 and 2026-11-29/30) joined to program 1006 colours via the read-only lmcrgb matched_all product
- Gaia DR4 vari_summary, classifier (per-table fix) and period tables (rrlyrae, cepheid, eclipsing_binary, short_timescale, long_period_variable, rotation_modulation) via ESA TAP, queried 2026-12-13
- On-disk ext_all (OGLE3/OGLE4/EROS2/MACHO/VSX/VMC/SIMBAD, 2026-12-11) and DR3 gaia_vari for prior-knowledge disposition
summary_rows:
- label: 'Unknowns passing frozen N1-N3 gates'
  value: '2382'
  dim: '1664 matched outside prior boxes, 718 with no Roman counterpart <0.3 arcsec; ranked table in tables.txt'
- label: 'Passing all gates N1-N5 (unconfirmed candidates)'
  value: '53 of top-60 SIMBAD-checked'
  dim: 'catalogue-level only, not pixel-checked; shifted controls give 5057-5083 analogues, so none is claimed new'
- label: 'DR4 RR Lyrae HB-box capture'
  value: '288 of 522 matched (55.2%)'
  dim: '669 RR in hull+PM; 522 matched; Wilson 95% 50.9-59.4% of matched'
- label: 'DR4 Cepheid strip capture by tier'
  value: '81 of 89 matched in strip; 0 TierP unsaturated'
  dim: '22 TierS-only + 59 not parentS; median Roman F158 15.96, both-unsat fraction 0.000'
- label: 'Cone denominator (union of queried DR4 tables)'
  value: '218747 sources, 65303 in hull with PM'
  dim: 'vari_summary cone rows 197636; specific-table membership defines classes (frozen)'
reproduce:
  command: sh findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/run_all.sh
  files:
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/tables.txt
    label: 'Concatenated result tables: DR4 inventory, counts by table, recovery with Wilson intervals, saturation tiers, classifier and summary-flag counts, shifted controls, ranked unknown tiers, the 53 final candidates, top-30 unknowns, SIMBAD dispositions, step-zero log, query logs and the query-cache manifest'
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/query_caches.txt
    label: 'Bundled query caches: every Gaia DR4 TAP and SIMBAD TAP ADQL string issued plus the dated query logs (full CSV responses live in the work raw folder and are rebuilt by 01/02/02b/04 scripts)'
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/run_all.sh
    label: 'Gated sequential chain (1 worker, load<27 before each step): step-zero, TAP inventory, cone queries, classifier fix, matching, ranking+SIMBAD, figures/tables, this entry'
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/RULES.md
    label: Frozen dated rules (2026-12-13T05:14Z) with Amendments A1 (classifier MAXREC fix), A2 (unknown-objects ranking) and A3 (gaia4var dedup comparison)
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/00_stepzero.py
    label: Roman footprint/saturation aggregates and DR3 astrometry audit (read-only lmcrgb matched_all)
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/01_tap_inventory.py
    label: Gaia DR4 TAP_SCHEMA inventory and canaries (19 vari tables present)
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/02_tap_cone.py
    label: DR4 cone queries for vari_summary, classifier and six period tables (cached)
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/02b_classifier_fix.py
    label: Per-table classifier re-queries after the full-cone classifier query hit MAXREC (Amendment A1)
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/03_match.py
    label: PM propagation to 2026.91, footprint hull, 0.3 arcsec matching, HB/strip recovery, OGLE disposition, candidate gates N1-N4, shifted controls
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/04_rank_simbad.py
    label: Ranked unknown-objects table (tiers T1-T8) and fresh SIMBAD TAP cones for the top-60 shortlist (gate N5, canary-checked)
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/05_fig_tables.py
    label: Three figures and tables.txt / query_caches.txt bundles
  - path: findings/code/roman-lmc-gaia-dr4-variable-correlation-measurement/06_entry.py
    label: This entry generator
  data_inputs: Roman lmcrgb matched_all (read only, via lmcmira/lmcvar products), on-disk ext_all and DR3 gaia_vari (read only), Gaia DR4 and SIMBAD TAP queried 2026-12-13 with caches bundled in query_caches.txt
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, programs 1018 and 1006 (public commissioning release); ESA Gaia DR4 (public release 2026-12-02)'
reported_to: not yet
---

# Gaia DR4 variables correlated with the Roman LMC footprint: ranked unknowns and box recovery

## Headline result: the unknown-objects verdict
The deliverable asked for first is the list of DR4 variables in the Roman LMC footprint (program 1018 mosaic joined to program 1006 colours through the read-only lmcrgb matched_all product, 1,861,129 rows) that prior catalogues and prior Roman selections do not explain. Applying the frozen gates in order (dated RULES.md, frozen 2026-12-13T05:14Z before any DR4-to-Roman matching; Amendments A1-A3 change no threshold):

- N1 (in the footprint hull of common-valid Roman rows, with proper motion, and present in a specific queried vari table): the cone held 218,747 union DR4 sources (197,636 vari_summary rows), of which 65,303 are in the hull with proper motions.
- N2 (not explained by prior catalogues): no source_id in the on-disk DR3 gaia_vari list (6,843 rows) and no ext_all row (OGLE3, OGLE4, EROS2, MACHO, VSX, VMC, SIMBAD on disk) within 2.0 arcsec of the propagated (epoch 2026.91) position.
- N3 (not explained by prior Roman selections): either no Roman matched_all row within 0.3 arcsec, or the Roman counterpart lies outside both the lmcrrlyr HB box (mean1018 19.0-20.6, F062-F158 -0.90..0.30) and the lmcceph Cepheid strip box (F106-F158 -0.45..0.10, F129-F158 -0.28..0.06).

2382 sources pass N1-N3: 1664 matched to Roman but outside both boxes, and 718 with no Roman counterpart within 0.3 arcsec (nearest common-valid Roman distances: median 46 arcsec, 90th percentile 169 arcsec, so most sit in or near mosaic gaps rather than on top of a missed star). By DR4 table (overlaps kept): long_period_variable 1443, short_timescale 917, eclipsing_binary 21, rotation_modulation 17, rrlyrae 2, cepheid 0. Of these, 1000 pass N4 (a matched counterpart must be a multi-epoch common-valid point-like catalogue source; multi-epoch medians over at least 150+450 exposures make the latent test not applicable, following the lmcceph precedent). Fresh SIMBAD TAP cones (2 arcsec, canary-checked on a known ext_all SIMBAD object) were run for the top-60 N4 passers in the frozen ranking (Amendment A2): 53 return no SIMBAD hit and pass N5. Those 53 are the only sources passing every frozen gate, listed row by row in tables.txt (rank 1 is a vari_rrlyrae source, classifier RR probability 0.997, period 0.532 d, G 20.19, with no Roman counterpart within 0.3 arcsec; ranks 2-12 in the ranking are eclipsing-table sources, mostly outside the boxes or unmatched; note rank numbering in tables.txt is the global rank).

**No new variable is claimed.** The shifted-cone controls (positions shifted +10 arcsec in RA and separately in Dec after propagation, matched identically) produce 5083 and 5057 candidate analogues respectively, against 2382 real gate passers: random positions in this crowded footprint pass the unexplained gates at a higher rate than real DR4 variables (real variables are more often already in OGLE/VMC catalogues or in the prior boxes). The frozen gates therefore rank and disposition unknowns honestly, but they do not isolate discoveries above chance, and the 53 are reported as unconfirmed catalogue-level candidates (not pixel-checked at L2), exactly as frozen. The full ranked table with per-gate verdicts, Roman mags/colours/tier/saturation, and OGLE/VMC/SIMBAD dispositions for all 2382 is in tables.txt (tiers T1 RR/Cepheid 2, T2 eclipsing 11, T3 short_timescale 432, T4 rotation 11, T5 matched-outside 129, T6 unmatched-near 225, T7 LPV 191, T8 N4-fail/rest 1381).

## DR4 inventory (TAP_SCHEMA, verified before freezing)
The gaiadr4 schema on ESA TAP (120 tables) contains 19 vari tables: vari_agn, vari_cepheid, vari_classifier_feature, vari_classifier_result, vari_compact_companion, vari_eclipsing_binary, vari_flaring_star, vari_gvd_classifier_feature, vari_long_period_variable, vari_microlensing, vari_planetary_transit, vari_pms_oscillator, vari_rad_vel_statistics, vari_rotation_modulation, vari_rrlyrae, vari_short_timescale, vari_summary, vari_unsupervised, vari_yso. gaia_source carries ref_epoch (uniformly 2017.5 in the cone), ra, dec, pmra, pmdec. Canaries passed before the main cone (centre 80.2826, -69.4822, radius 0.65 deg, covering the 0.498-deg-radius footprint hull): TAP_SCHEMA listing, column listings for gaia_source and every vari table, and a 0.1-deg vari_rrlyrae cone count (64). Denominators queried as specific tables ("rrlyrae 2785 cone / 669 hull+PM / 522 matched"; "cepheid 455 cone / 125 hull+PM / 89 matched"; "eclipsing_binary 1134 cone / 272 hull+PM / 204 matched"; "short_timescale 4324 cone / 1521 hull+PM / 1127 matched"; "long_period_variable 17261 cone / 4992 hull+PM / 3029 matched"; "rotation_modulation 96 cone / 26 hull+PM / 14 matched") plus vari_summary (197,636 cone rows; its in_vari_* flags are much sparser than table membership and are reported separately in tables.txt, not substituted for membership). The full-cone vari_classifier_result query hit the 500,000-row TAP limit and was discarded under Amendment A1; the classifier was re-queried per specific table (25,099 unique sources, highest-probability row kept), so classifier coverage is exactly the union of the six specific tables. vari tables not queried as denominators (agn, compact_companion, flaring_star, microlensing, planetary_transit, pms_oscillator, rad_vel_statistics, unsupervised, yso, and the three feature tables) are recorded as not checked beyond their vari_summary flags; the agn and microlensing flags are zero in this cone.

## Why this is not the parallel gaia4var search (Amendment A3)
muse_gaia4var (wave 8, read on disk before further queries) covers the deep fields 1049/1062/1084, queries no OGLE/VMC/VSX/SIMBAD, states LMC ext tables are field-irrelevant there, and requires Roman-confirmed variability for any claim-ready candidate. This task is the complementary LMC remainder: program 1018/1006 footprint, per-object OGLE/VMC/SIMBAD disposition, saturation tiers, and DR4 variables that Roman selections do not explain. No Gaia TAP cone was re-queried for this comparison; the LMC cone caches from this task were reused.

## Recovery of DR4 RR Lyrae and Cepheids in prior Roman boxes (supporting statistics)
Positions were propagated per-row from ref_epoch 2017.5 to 2026.91 and matched nearest-neighbour at 0.3 arcsec (radius justified by the step-zero DR3 audit: propagated median separation 0.037 arcsec to Roman common rows, 88% within 0.3 arcsec). RR Lyrae: 669 in hull+PM, 522 matched (78.0%), 288 in the HB box = 55.2% of matched (Wilson 95% 50.9-59.4%) and 43.0% of hull RR (290 of the matched have finite 1018 F146 and F062-F158 colours, of which 288 are in the box, so colour-missing matched rows are the main reason the matched fraction is not higher; median Roman F158 of matched RR is 19.60). Cepheids: 125 in hull+PM, 89 matched (71.2%), 81 in the strip box = 91.0% of matched (Wilson 83.3-95.4%), split by mandatory saturation tier as 0 in TierP (unsaturated parentP), 22 TierS-only (parentS but not parentP) and 59 not in parentS at all, with median Roman F158 15.96 and both-epoch-unsaturated fraction 0.000. This is the saturation lesson made per-object: classical Cepheids sit brightward of the F158 about 17.5-18 saturation wall in program 1018 (step-zero: both-unsat fraction 0.000 at F158 13-17, 0.019 at 17-18, 0.962 at 18-19 in common-valid rows), so strip capture for Cepheids is a saturated-tier diagnostic, never an unsaturated recovery. No Roman period search is done here (the 1018 cadence cannot support RR/Cepheid periods, per the lmcceph audit); recovery is positional plus CMD-box capture of catalogued DR4 variables. Stratification by G magnitude and DR4 period is in tables.txt (recovery_strata).

## Controls
Shifted positions (+10 arcsec RA, +10 arcsec Dec, after propagation): 8703 and 8645 any-row matches at 0.3 arcsec over the cone proper-motion rows, against 49346 real hull matches, and 5083 / 5057 full-gate candidate analogues against 2382 real passers. The real matched count far exceeds shifted (real counterparts exist), while the real unexplained-gate count is below shifted (real variables are preferentially already catalogued or boxed). Both directions are stated because they bound opposite errors: matching is not chance, and novelty gating at these radii in this field is not selective. No injection was run: the measurement is a catalogue cross-correlation with positional controls, and Roman variability injections for this field/cadence already exist in the lmcvar/lmcrrlyr products (reused as context in RULES.md, not rerun).

## What failed or was not checked
L2 pixel verification was not run (the frozen trigger allowed at most 5 top candidates; the 53 gate passers are catalogue-level and are labelled as such everywhere). SIMBAD fresh cones cover only the top-60 shortlist; the remaining 940 N4 passers and all N4 failures keep the on-disk ext_all SIMBAD disposition from 2026-12-11 (query log in tables.txt) and are not freshly SIMBAD-checked, so they cannot be claimed. The first SIMBAD query form (TOP-5 cone) failed with HTTP 400 on the canary and all 60 shortlist queries; it was replaced under Amendment A3 by the working lmcvar query pattern, the canary then passed, and the failed-form log is retained in query_caches.txt. The hull is a convex hull of decimated common-valid points and includes detector gaps approximately, so some unmatched DR4 sources may sit in gaps where Roman has no coverage (nearest-valid distances are reported per source). The classifier full-cone query truncation (Amendment A1) limits classifier coverage to specific-table sources. OGLE/VMC ext_all positions are mean-epoch catalogue positions matched at 2.0 arcsec to Gaia-propagated positions; high-proper-motion foreground objects could in principle evade that gate, and none is claimed on that basis. Gaia epoch photometry, Roman periods/amplitudes, and the unqueried vari tables listed above were not checked. Query dates: ESA Gaia TAP and SIMBAD TAP 2026-12-13 (dated logs in query_caches.txt); on-disk ext_all catalogues as logged 2026-12-11.

## Figures
findings/assets/roman-lmc-gaia-dr4-variable-correlation-measurement/footprint_map.png: Roman common-valid footprint hull with DR4 RR Lyrae and Cepheids in hull, matched (filled) and unmatched (open). findings/assets/roman-lmc-gaia-dr4-variable-correlation-measurement/recovery_funnel.png: RR Lyrae and Cepheid denominator funnels, Cepheid strip captures split into TierP / TierS-only / not-parentS. findings/assets/roman-lmc-gaia-dr4-variable-correlation-measurement/cmd_planes.png: matched RR Lyrae counterparts against the frozen HB box, and matched Cepheid counterparts against the strip box (all strip captures orange TierS/notP, none green TierP).

