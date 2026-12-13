---
id: roman-gaia-dr4-high-pm-sources-and-anomaly-search
name: 'Gaia DR4 high-proper-motion Roman sources in COSMOS, EDFS and PFAC, and a long-baseline PM-anomaly search'
batch_count: 14
short_description: 'DR4 high-PM Roman sources: 22 matched >100 mas/yr (13 new to pm lists), 1 long-baseline anomaly survives pixels'
claim: 'Of 20,374 bright point-like Roman sources (F158 AB <= 20) in programs 1049, 1062 and 1084, Gaia DR4 (gaiadr4.gaia_source, ref_epoch 2017.5) matches 16,649 within 1 arcsec at PM-propagated 2026 positions (frame offsets <0.01 arcsec). 22 carry DR4 proper motions >100 mas/yr at S/N>=5 (real vs 0 in all shifted controls): 9 are already listed in Skydex entries PR 532/564 or PFAC candidate tables and are flagged, leaving 13 high-PM Roman sources not in any Roman pm list, all pixel-verified as centred stellar PSFs with parallax S/N>=3 except one. Seven further sources pass frozen long-baseline PM-anomaly cuts (Roman position 1-5 arcsec from the DR4 PM-propagated position at >5 sigma with flux and uniqueness cuts); pixel inspection confirms six are mismatched neighbours or faint orphans with no counterpart at the Roman position, leaving one candidate (1084 rid 12816: catalogue match 0.19 arcsec, propagated miss 1.13 arcsec) whose cause - spurious faint-source DR4 PM, changed motion, or mismatch - is undetermined. Roman-epoch (short-baseline) PM anomalies: none in 1049/1062; in 1084 the per-visit positions show 0.1-0.25 arcsec visit-group frame jumps that dominate any real motion, so no short-baseline anomaly is claimed there. Halo of claims: the 13 high-PM objects are Gaia-known movers; novelty is their first listing as Roman sources with DR4 PMs outside the pm-search lists, not discovery of their motion.'
claim_type: measurement
status: candidate
kind: gaia-dr4-proper-motion
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 read-only via ESA TAP (gaiadr4.gaia_source); pm mover lists PR 532, 533, 564 and the preliminary Kepler list read-only for flagging'
reproduce:
  command: "sh findings/code/roman-gaia-dr4-high-pm-sources-and-anomaly-search/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-high-pm-sources-and-anomaly-search/run_all.sh
      label: "Gated pipeline: TAP inventory with Barnard high-PM must-return control (01, 01b), DR4 cone queries (02b), propagated matching with +-60 arcsec controls (03), Roman-epoch PMs (04), pixel stamps (05), summary/verdicts/entry (06-08)"
    - path: findings/assets/roman-gaia-dr4-high-pm-sources-and-anomaly-search/tables.txt
      label: "Match statistics real vs shifted, DR4 rows per box, TAP control log excerpt, all 29 frozen-cut candidates with pixel verdicts, Skydex dedupe flags, latent screen, SHORT-baseline disposition, frozen rules with amendments A1-A5"
  data_inputs: "Cached Roman catalogues read-only: gaiaorphans bright point-like samples (F158<=20; 1049/1062 pm roman_master epoch means, 1084 L3 per-visit means with MJD mapped from exposures_1084); Gaia DR4 from ESA TAP (gea.esac.esa.int), generic client name sky-gaia4pm/1.0, sequential queries. Rules frozen 2026-12-13 before matching (RULES.md in code bundle), with dated amendments for box-query timeouts (cones), an epoch-conversion bug fix (first run discarded), and empirical SHORT recalibration after canary failure."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-gaia-dr4-high-pm-sources-and-anomaly-search/stamp-1049-108323.png
      caption: 'COSMOS rid 108323 (F158 13.76, saturated) in F158 L3 coadds of two visits. Saturated core centred on the catalogue cross (red). DR4 PM 111 mas/yr, parallax 11.22 mas (S/N 328).'
    - src: findings/assets/roman-gaia-dr4-high-pm-sources-and-anomaly-search/stamp-1084-8227.png
      caption: 'PFAC rid 8227 (F158 14.24, single visit) in its F158 visit coadd: centred saturated stellar PSF. DR4 PM 187 mas/yr, parallax 16.29 mas (S/N 496). The source is 28.9 arcsec from the nearest known latent-image sky position.'
    - src: findings/assets/roman-gaia-dr4-high-pm-sources-and-anomaly-search/stamp-1084-12816.png
      caption: 'PFAC rid 12816, the surviving long-baseline anomaly candidate (F158 19.59), in its single F158 visit coadd: clean stellar PSF at the cross. Its Gaia DR4 catalogue position is 0.19 arcsec away but the PM-propagated position misses by 1.13 arcsec.'
  figure: findings/assets/roman-gaia-dr4-high-pm-sources-and-anomaly-search/fig_counts.png
  figure_caption: 'Real (blue) vs mean shifted-control (orange) counts per field for (a) high-PM matches and (b) long-baseline anomaly passers under the frozen cuts. High-PM is a clean real excess (22 vs 0); long-baseline passers show no excess (7 real vs ~35-290 shifted, the shifted pool being dominated by chance neighbours) - hence per-object pixel disposition below.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR4 gaia_source (ESA TAP), ref_epoch 2017.5
- Distinct from PR 825 (DR3 orphans, no counterpart), PR 906 (DR3 anomaly-rate census, 1049/1062), and the parallel DR4-vs-DR3 new-match search; pm lists PR 532/533/564 used only for flagging
- Skydex index c6143cc7 (2026-12-13) checked for every candidate at 10 arcsec via match.py
summary_rows:
- label: headline result
  value: '13 new-to-pm-lists high-PM Roman sources (DR4 PM>100 mas/yr) + 1 long-baseline anomaly candidate, all pixel-verified'
  dim: '22 high-PM matches total; 9 already in PR 532/564/PFAC Skydex tables and flagged known. No orbital/binary claim.'
- label: samples and matches
  value: '20,374 sources; 16,649 DR4 primary matches (1049: 2643, 1062: 2475, 1084: 11531)'
  dim: 'Per-field frame offsets -0.000/+0.001, +0.001/-0.001, +0.002/-0.009 arcsec.'
- label: controls
  value: 'Shifted +-60 arcsec: primary matches 3-41 per shift vs 2475-11531 real; high-PM (>100 mas/yr) 0 per shift vs 22 real'
  dim: 'LONG-anomaly shifted passers exceed real counts (chance neighbours), so LONG candidates are claimed only per-object after pixels.'
---

# Gaia DR4 high-proper-motion Roman sources in COSMOS, EDFS and PFAC: 13 not in the pm lists, plus one long-baseline anomaly candidate

## Evidence

Gaia DR4 was inventoried first via ESA TAP (TAP_SCHEMA): `gaiadr4.gaia_source` and `gaiadr4.all_source_astrometry` are listed; the barnard-star high-PM must-return control (0.02-deg cone, PMtot>1000 mas/yr row) passes on gaiadr4.gaia_source (Barnard row: PMtot 10395 mas/yr, parallax 547 mas, ref_epoch 2017.5) with a 2-arcsec round-trip returning 1 row, before any box query. DR4 rows cached in the three frozen field boxes by overlapping 0.9-deg cones (box BETWEEN queries time out at ESA): 1049: 20,881; 1062: 36,492; 1084: 51,378 in-box rows, no failed tiles. Matching replicates the gaiaorphans PR 825 recipe at DR4: propagate per-source ref_epoch (2017.5) to the field-median Roman epoch (2026.87/2026.76/2026.78), primary radius 1.0 arcsec, extended pool 1-5 arcsec, +-60 arcsec shifted controls (full recipe, cuts and amendments A1-A5 in tables.txt). An epoch-conversion bug in the first matching run (roman year 2042.9) was caught from its high-PM=0 artefact signature, discarded, and rerun (Amendment A3).

Per-object list of the 14 claimed objects (13 high-PM not in pm lists/Skydex tables + 1 LONG anomaly):

- 1049 rid 96809 (150.18770, +2.51715), F158 14.86, Gaia DR4 3836286714595353472: PM (104.7, -51.0) = 116.5 mas/yr (S/N 4017), parallax 6.61+-0.05 mas [151 pc (plx S/N 145)], G 16.65, matched at 0.005 arcsec. Pixel PASS. Roman-epoch PM (114+-58, -43+-58) mas/yr
- 1049 rid 108323 (150.20943, +2.26460), F158 13.76, Gaia DR4 3836261597626954880: PM (-107.4, 28.0) = 111.0 mas/yr (S/N 5036), parallax 11.22+-0.03 mas [89 pc (plx S/N 328)], G 16.08, matched at 0.012 arcsec. Pixel PASS. Roman-epoch PM (-280+-175, 364+-187) mas/yr
- 1049 rid 146843 (150.30903, +2.75576), F158 17.46, Gaia DR4 3836388208967847424: PM (-32.9, -109.5) = 114.3 mas/yr (S/N 1879), parallax 0.86+-0.12 mas [1158 pc (plx S/N 7)], G 18.34, matched at 0.005 arcsec. Pixel PASS. Roman-epoch PM (-46+-58, -119+-58) mas/yr
- 1084 rid 3328 (264.80225, +72.72402), F158 14.57, Gaia DR4 1651540136495930880: PM (-147.7, 130.0) = 196.8 mas/yr (S/N 15897), parallax 3.36+-0.02 mas [298 pc (plx S/N 182)], G 15.50, matched at 0.019 arcsec. Pixel PASS. Roman-epoch PM (-11+-128, 97+-128) mas/yr
- 1084 rid 8227 (263.85202, +73.58470), F158 14.24, Gaia DR4 1652555741641630976: PM (-83.4, -167.9) = 187.4 mas/yr (S/N 8460), parallax 16.29+-0.03 mas [61 pc (plx S/N 496)], G 16.79, matched at 0.036 arcsec. Pixel PASS.
- 1084 rid 9209 (263.68137, +73.70911), F158 14.91, Gaia DR4 1652570104012269056: PM (7.9, 101.8) = 102.2 mas/yr (S/N 6131), parallax 6.98+-0.02 mas [143 pc (plx S/N 286)], G 16.35, matched at 0.012 arcsec. Pixel PASS.
- 1084 rid 12134 (262.58528, +72.71768), F158 16.60, Gaia DR4 1652280275322859904: PM (-116.0, 192.8) = 225.0 mas/yr (S/N 5391), parallax 3.96+-0.06 mas [252 pc (plx S/N 63)], G 18.04, matched at 0.012 arcsec. Pixel PASS.
- 1084 rid 12816 (262.60012, +73.59108), F158 19.59, Gaia DR4 1652565083194648704: catalogue match 0.19 arcsec but PM-propagated miss 1.13 arcsec (20.7 sigma formal; DR4 PMtot 102.6 mas/yr at S/N 18, parallax 24.50+-8.28 mas, S/N 3.0, G 20.98). Pixel PASS (clean stellar PSF at cross). LONG anomaly candidate: either the DR4 PM (faint-source astrometry, parallax error 8.3 mas) is spurious, or the source's motion changed / counterpart is mismatched. Single Roman visit; no Roman-epoch PM measurable. Not claimed as acceleration or binary.
- 1084 rid 13373 (262.37019, +73.10485), F158 16.10, Gaia DR4 1652350918945732864: PM (-21.7, 98.8) = 101.2 mas/yr (S/N 2287), parallax 4.92+-0.07 mas [203 pc (plx S/N 73)], G 17.87, matched at 0.021 arcsec. Pixel PASS. Roman-epoch PM (-116+-128, 129+-128) mas/yr
- 1084 rid 14264 (262.09237, +72.82792), F158 16.14, Gaia DR4 1651957469877125120: PM (-37.4, 100.1) = 106.9 mas/yr (S/N 2771), parallax 6.14+-0.06 mas [163 pc (plx S/N 109)], G 17.77, matched at 0.010 arcsec. Pixel PASS.
- 1084 rid 15954 (261.79663, +73.60657), F158 18.11, Gaia DR4 1652239254090709888: PM (-34.6, 94.5) = 100.6 mas/yr (S/N 544), parallax 2.05+-0.30 mas [488 pc (plx S/N 7)], G 20.21, matched at 0.014 arcsec. Pixel PASS.
- 1084 rid 21800 (266.64594, +73.45006), F158 14.39, Gaia DR4 1652418852444868224: PM (-43.8, 104.0) = 112.8 mas/yr (S/N 7459), parallax 6.15+-0.02 mas [163 pc (plx S/N 274)], G 16.20, matched at 0.011 arcsec. Pixel PASS.
- 1084 rid 23884 (265.97620, +73.61984), F158 14.81, Gaia DR4 1652473896745717120: PM (-83.6, -55.8) = 100.5 mas/yr (S/N 7281), parallax 7.73+-0.02 mas [129 pc (plx S/N 375)], G 15.91, matched at 0.052 arcsec. Pixel PASS.
- 1084 rid 24911 (265.89230, +73.65170), F158 18.68, Gaia DR4 1652381125451869056: PM (14.6, 102.2) = 103.2 mas/yr (S/N 136), parallax 2.07+-1.24 mas [plx S/N<3 or missing], G 20.92, matched at 0.012 arcsec. Pixel PASS.

Known high-PM matches flagged and NOT re-claimed (9): 1049 rid 26749 (PR532 roman-j100000-023101 table (cosmos_wide_pairs, sep 0.00)); 1049 rid 138454 (PR532 roman-j100000-023101 table (cosmos_wide_pairs, sep 0.00)); 1049 rid 160135 (PR532 roman-j100000-023101 table (cosmos_wide_pairs, sep 0.00)); 1062 rid 55 (PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.32)); 1062 rid 33405 (PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.15)); 1062 rid 159302 (PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.76)); 1062 rid 489282 (PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.12)); 1062 rid 510927 (PR564 EDFS entry gaia_recovery table (label=Gaia source_id, sep 1.96)); 1084 rid 10492 (PFAC T-dwarf candidates entry (sep 0.00) + WD IR-excess entry (1.96)) (plus LONG rid 6919 in the grism entry, dispositioned below as a mismatch). All five 1062 high-PM matches are in the PR 564 gaia_recovery table under their Gaia source_ids.

Long-baseline (LONG) anomaly passers that fail pixel/counterpart disposition (6 of 7):

- 1049 rid 15237: clean isolated star at cross in both visits; Gaia nearest 4.49 arcsec away - Roman star has no DR4 counterpart at its own position (faint orphan / mismatch, not PM anomaly)
- 1084 rid 1018: faint irregular blob at cross with adjacent bad pixel; Gaia source 3.23 arcsec away - mismatch, no anomaly claim
- 1084 rid 5318: close companion SW of main source within ~1 arcsec (blend); Gaia propagated 1.09 arcsec from Roman - blend/mismatch
- 1084 rid 6919: Roman star at cross but a saturated bright star ~2.5 arcsec SW is the plausible Gaia counterpart (d_cat 2.64 arcsec) - mismatched neighbour pair
- 1084 rid 20782: star at cross; Gaia source 4.83 arcsec away is a different star outside panel - no counterpart, not anomaly
- 1084 rid 23717: star at cross; Gaia source 4.34 arcsec away is a different star - no counterpart, not anomaly

Roman-epoch short-baseline PMs were measured from the actual catalogue epochs (1049: 3 epochs over 44.7 d; 1062: 2 epochs over 12.6 d; 1084: per-visit positions mapped to MJD via exposures_1084 prefixes, 49 visits over 61 d) and compared with DR4 PMs under formal plus empirically recalibrated (median/MAD over primary matches) significance (Amendment A5, after canary failure showed visit-frame systematics). Result: 0 SHORT anomalies in 1049 and 1062. In 1084, 42 sources pass the recalibrated cuts, but their per-visit positions jump 0.1-0.25 arcsec between mosaic visit-groups while stable within a group (verified directly on the four largest cases), i.e. the L3 per-visit frame offsets, not stellar motion, drive them; 24% of all measured 1084 sources show diffs >500 mas/yr. No short-baseline anomaly is claimed in 1084, and no acceleration is claimed anywhere.

Latent-image statement: the 1049/1062 claimed sources rest on >=14 exposures in >=2 epochs, so the single-visit latent test is inapplicable. The 1084 claimed sources with a single visit (9 of 11) are >=3.6 arcsec from every position in the program-1084 latent sky catalogue (pop_sky screen, adapted from the transients2 predecessor test at catalogue level) and coincide with DR4 propagated positions to <0.05 arcsec (high-PM subset) or a 0.19 arcsec catalogue position (rid 12816); a detector-fixed latent would not satisfy the Gaia coincidence. Pixel stamps for all 29 frozen-cut candidates were inspected (tables.txt); the three attached are representative.

## What is not claimed
The DR4 proper motions of the 13 high-PM objects are Gaia's published measurements; the novelty is confined to their identification as Roman sources absent from the Roman pm-search lists and Skydex tables. Parallax distances are 1000/parallax arithmetic for S/N>=3 rows (Lutz-Kelker caveat applies). Rid 12816 is listed as a long-baseline inconsistency candidate only: spurious faint-source DR4 astrometry is at least as plausible as changed motion, and only a second Roman epoch or epoch astrometry can separate them. Sources present only in gaiadr4.all_source_astrometry (not queried for boxes; Barnard is absent from its top-50 cone return) are not covered. Not checked: SIMBAD per-object (Skydex index + pm lists used), gaia4new parallel DR4-vs-DR3 results (in progress; overlap to be flagged by the coordinator).
