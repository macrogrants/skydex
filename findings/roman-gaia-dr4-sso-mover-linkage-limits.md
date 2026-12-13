---
id: roman-gaia-dr4-sso-mover-linkage-limits
name: 'Gaia DR4 SSO observations x Roman mover tracklets: linkage limits (41 tracklets, no same-epoch link)'
batch_count: 41
short_description: '0 of 41 Roman mover tracklets link to Gaia DR4 SSO observations; DR4 epochs end 2020'
claim: 'Linkage test of Gaia DR4 SSO observations (gaiadr4.sso_observation, 60,542,356 rows; epochs 2014-07-25 to 2020-01-20) against 41 Roman mover tracklets (28 work/movers final candidates in programs 1049/1020, the published WFI17 1049 mover, and 12 published 1083 movers). Frozen gates (RULES.md, 2026-12-13, before linkage cones): G1 same-epoch link requires |t_obs-t_tracklet|<=2 d and residual<=60 arcsec to the linear tracklet prediction; G2 is a spatial census only; Stage C orbit-propagates sso_source state vectors for sources with >=3 cone observations. Result: 0 G1 links (controls 0), 0 Stage C candidate-orbit passes in real cones vs 0 in shifted controls, planted test PASS. The DR4 table ends 2020-01-20 and the Roman tracklets are 2026-09 to 2026-12, so same-epoch linkage is empty by epoch coverage; every tracklet is dispositioned UNLINKED-WITH-LIMITS (or LINKED/CANDIDATE-ORBIT as tabulated) with its cone counts stated. No new SSO designation is claimed.'
claim_type: null-result
status: candidate
kind: asteroid-linkage-limits
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope WFI commissioning programs 1020, 1049, 1083 (public products) and ESA Gaia DR4 SSO tables (public TAP)'
reproduce:
  command: 'sh findings/code/roman-gaia-dr4-sso-mover-linkage-limits/run_all.sh'
  files:
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/run_all.sh
      label: 'Pipeline driver: inventory (00, 00b), universe (01), cones (02), linkage+planted (03), orbit stage real+control (04), figures (05), entry build (06)'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/00_inventory.py
      label: 'TAP_SCHEMA inventory, counts, epoch range, canary cone (caches written to work queries folder, rebuilt by this script)'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/00b_sso_source_schema.py
      label: 'sso_source schema rerun (first attempt false-failed on an ERROR-substring check; disclosed in HANDOFF)'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/01_universe.py
      label: 'Builds the frozen 41-tracklet universe from read-only movers/Skydex tables'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/02_cones.py
      label: '88 cached TAP cone queries (82 tracklet real/control + 6 footprint tiles) plus Roman-window tile counts; every ADQL+CSV pair is a query cache rebuilt by this script'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/03_linkage.py
      label: 'G1/G2/corridor linkage gates and the planted test (synthetic obs through the same analyse code path)'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/04_orbit.py
      label: 'Stage C: sso_source fetch and two-body Kepler propagation to Roman epochs, real and control'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/04b_sanity.py
      label: 'Stage C frame/order sanity check on one sso_source row (basis for RULES Amendment A2)'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/05_figures.py
      label: 'Sky maps and count/epoch figures'
    - path: findings/code/roman-gaia-dr4-sso-mover-linkage-limits/06_build_entry.py
      label: 'Builds this entry and tables bundle from the result tables'
    - path: findings/assets/roman-gaia-dr4-sso-mover-linkage-limits/tables_bundle.txt
      label: 'RULES, tracklet universe, per-tracklet linkage table, Stage C candidates and results (real+control), planted test, inventory and cone logs, tile Roman-window counts; cone CSV caches are rebuilt by 02_cones.py (manifest in cone_log.txt section)'
    - path: findings/assets/roman-gaia-dr4-sso-mover-linkage-limits/fig_skymap.png
      label: 'Sky maps: DR4 SSO observations in tracklet cones with Roman tracklet positions starred'
    - path: findings/assets/roman-gaia-dr4-sso-mover-linkage-limits/fig_counts_epochs.png
      label: 'Real vs control distinct-source counts per tracklet, and the DR4/Roman epoch gap'
  data_inputs: 'Gaia DR4 TAP gaiadr4.sso_observation and gaiadr4.sso_source (read-only, generic client, queries cached per 02_cones.py); read-only Roman mover tables work/movers/candidates/candidates_final.csv and published Skydex mover entries (roman-1049-wfi17-moving-source, roman-1083-12-unlisted-movers); footprint tile centres read from sibling work/muse_gaiadr4alert/cone_tiles.csv'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-gaia-dr4-sso-mover-linkage-limits/fig_skymap.png
  figure_caption: 'Gaia DR4 SSO observations (2014-2020, grey dots, subsampled) inside 0.5-deg cones at the 41 Roman mover tracklets (red stars, 2026). No same-epoch link is possible across the epoch gap; see the counts/epochs figure.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- 41 Roman tracklets listed in the body table (28 movers final + WFI17-1049 + 12 x OL-1083 movers)
summary_rows:
- label: tracklets tested
  value: '41'
  dim: '1049 x5 (incl. WFI17), 1020 x24, 1083 x12; no 1062/1084 tracklets exist in the mover tables'
- label: G1 same-epoch links
  value: '0 real / 0 control'
  dim: 'Gate: |dt|<=2 d and residual<=60 arcsec; DR4 epochs end 2020-01-20, Roman epochs are 2026'
- label: Stage C orbit passes
  value: '0 real / 0 control'
  dim: 'Kepler propagation of sso_source state vectors; see body for the null interpretation rule'
- label: planted test
  value: 'PASS'
  dim: '+30 arcsec synthetic links, +120 arcsec does not, through the same code path'
- label: latent test
  value: 'NOT-APPLICABLE'
  dim: 'No new Roman source claimed; tracklets are prior vetted/published products'
---

# Gaia DR4 SSO observations do not link to the 41 Roman mover tracklets at the same epoch — the tables are separated by 6.6 years. Every tracklet is dispositioned below with its search limits.

## Evidence

Frozen rules were written 2026-12-13 before any linkage cone (Amendment A1 the same day, before the linkage/orbit code was run: control Stage C and frame handling). Inventory first: gaiadr4.sso_observation has 60,542,356 rows and 53 columns including ra/dec/epoch_utc/transit_id; gaiadr4.sso_source has 436,551 rows with MPC denomination, number_mp and a heliocentric state vector. epoch_utc spans 1666.448032 to 3671.890718 days; under the stated zero point (days since 2010-01-01T00:00 UTC) that is 2014-07-25 to 2020-01-20, matching the Gaia mission span. Roman commissioning tracklets here are 2026-09-15 to 2026-12-08. A canary 0.1-deg cone at COSMOS returns SSO rows, exercising the TAP cone path before tracklet cones ran.

Per-tracklet linkage (G1 same-epoch gate; G2 spatial census; corridor pre-screen):

- G1 same-epoch (|dt|<=2 d, residual<=60 arcsec): real 0 linked tracklet-observations in 170543 cone observations over 41 tracklets; shifted controls 0 in 158885 observations.
- G2 spatial census (0.5-deg cones, any epoch): real 13085 distinct DR4 SSO source_ids (with repeats across overlapping cones); controls 12445.
- G2-corridor pre-screen hits: real 0 observations; controls 0. Corridor is not a linkage (see limits).
- Stage-C orbit test: 12780 real tracklet-source pairs tested, 0 CANDIDATE-ORBIT passes; control cones 12101 pairs, 0 passes.
- Planted test through the linkage code: +30 arcsec synthetic at +1 h -> LINKED (n_g1=1); +120 arcsec -> not linked (n_g1=0). PASS.
- Cones failed/missing for real tracklets: 0 (none)
- Roman-window tile counts (1049/1062/1084 tiles, epoch filter for 2026-09-01..2026-12-31): {'tilewin_1049_0.csv': '0', 'tilewin_1062_0.csv': '0', 'tilewin_1084_0.csv': '0', 'tilewin_1084_1.csv': '0', 'tilewin_1084_2.csv': '0', 'tilewin_1084_3.csv': '0'}.

## UNKNOWN-OBJECTS / disposition table (one row per tracklet)

| id | prog | ra deg | dec deg | real cone obs | distinct SSO sources | G1 links (real) | G1 links (ctrl) | disposition |
|---|---|---|---|---|---|---|---|---|
| MOV-1049-A | 1049 | 150.0968 | 2.3143 | 1791 | 150 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1049-B | 1049 | 150.2772 | 1.8567 | 1612 | 138 | 0 | 0 | UNLINKED-WITH-LIMITS |
| CT1-1208 | 1049 | 150.2214 | 2.3728 | 1838 | 162 | 0 | 0 | UNLINKED-WITH-LIMITS |
| CT1-1112 | 1049 | 150.1925 | 2.5563 | 1846 | 158 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1020-A | 1020 | 324.6153 | -34.0460 | 1424 | 59 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1020-B | 1020 | 326.0740 | -38.5165 | 754 | 31 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1020-C | 1020 | 326.1444 | -38.6164 | 866 | 34 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1020-D | 1020 | 327.0471 | -43.1694 | 396 | 11 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r316-000 | 1020 | 316.2586 | -7.2749 | 2841 | 214 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r316-001 | 1020 | 315.9954 | -7.2349 | 2551 | 190 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r318-005 | 1020 | 317.9602 | -11.7583 | 7498 | 425 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r319-002 | 1020 | 319.6969 | -16.0621 | 9068 | 600 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r319-004 | 1020 | 319.4814 | -16.1981 | 7925 | 545 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r319-005 | 1020 | 319.5325 | -16.1875 | 8099 | 562 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r321-003 | 1020 | 321.0188 | -20.3420 | 6011 | 434 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r321-004 | 1020 | 321.2302 | -20.6001 | 5618 | 409 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r321-005 | 1020 | 321.2724 | -20.7710 | 5242 | 387 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r322-004 | 1020 | 321.8841 | -25.0480 | 4757 | 204 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r324-001 | 1020 | 323.9174 | -29.7244 | 2531 | 111 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1020-E | 1020 | 239.7305 | 6.0078 | 209 | 15 | 0 | 0 | UNLINKED-WITH-LIMITS |
| MOV-1020-F | 1020 | 239.7401 | 6.1417 | 218 | 18 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r155-003 | 1020 | 155.3070 | 19.1935 | 4537 | 273 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r141-000-1024 | 1020 | 140.7052 | 26.9698 | 1902 | 168 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r141-000-1101 | 1020 | 140.7521 | 26.9698 | 1896 | 171 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r229-003 | 1020 | 229.5301 | -3.7333 | 1693 | 112 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r156-046 | 1020 | 156.7423 | 9.6523 | 7360 | 483 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r141-004 | 1020 | 141.0644 | 26.6401 | 1981 | 176 | 0 | 0 | UNLINKED-WITH-LIMITS |
| ADD-r141-020 | 1020 | 140.6738 | 26.6088 | 2081 | 175 | 0 | 0 | UNLINKED-WITH-LIMITS |
| WFI17-1049 | 1049 | 150.6135 | 2.1027 | 1800 | 157 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0083 | 1083 | 303.0418 | -19.8381 | 6233 | 542 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0180 | 1083 | 303.4301 | -19.7427 | 6204 | 557 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0494 | 1083 | 303.3963 | -19.9179 | 6412 | 560 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0537 | 1083 | 303.0256 | -19.8113 | 6114 | 535 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0540 | 1083 | 302.7644 | -19.6740 | 5861 | 515 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0550 | 1083 | 303.1929 | -19.8495 | 6190 | 550 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0574 | 1083 | 303.5419 | -19.8346 | 6365 | 549 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0596 | 1083 | 302.8778 | -19.7489 | 5969 | 518 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0659 | 1083 | 302.8925 | -19.7625 | 5905 | 516 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0681 | 1083 | 303.3938 | -20.1542 | 6595 | 570 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0690 | 1083 | 303.0727 | -19.7089 | 6036 | 541 | 0 | 0 | UNLINKED-WITH-LIMITS |
| OL-0721 | 1083 | 303.2226 | -19.6523 | 6314 | 560 | 0 | 0 | UNLINKED-WITH-LIMITS |

Limits, stated plainly: (1) Same-epoch linkage (G1) is empty by epoch coverage — the DR4 SSO table ends 2020-01-20 — so UNLINKED-WITH-LIMITS means 'no DR4 SSO observation exists at a Roman tracklet epoch within 60 arcsec of the predicted position, in a 0.5-deg cone searched to 10000 rows', not 'the object is not in DR4'. (2) Converse: DR4 SSO objects whose observations fall in Roman footprint sky areas during 2014-2020 are counted per tile/tracklet cone (G2); at Roman epochs (2026) the tile-window counts above are the measure, and they are zero if the table truly ends in 2020. (3) Stage C propagates sso_source heliocentric state vectors (two-body Kepler; equatorial ICRS as stored — validated by a sanity propagation agreeing to 632 arcsec with a cone observation, the Gaia-vs-Earth parallax scale, vs 9.1 deg if an ecliptic rotation is wrongly applied; see RULES Amendment A2) to each Roman epoch and compares geocentric position/rate with a 0.01 AU L2 allowance; it is run identically on shifted control cones, and a real pass count not exceeding the control count is stated as null. A Stage C pass is CANDIDATE-ORBIT, never LINKED, because the prediction is geocentric (Earth ephemeris), not Roman-observer. (4) Linear corridor extrapolation over 6-12 years ignores orbital curvature and parallax and is a pre-screen only. (5) Known-object state: all 28 primary tracklets already have no JPL sb_ident match within 600 arcsec and 0.5 arcsec/h from the movers work (positive control 523730 (2014 OH394) recovered at 0.00 arcsec there); a Stage C source whose denomination is such an excluded object would be flagged CONFLICT in the tables bundle. (6) Latent/persistence test: NOT-APPLICABLE(blocked by prior vetting) — no new Roman source is claimed from single-date data in this entry; tracklets are prior published/vetted products. (7) SkyBoT: not checked (no Roman observer mode, as documented in the movers work). Sibling scope: muse_gaiadr4alert covers DR4 science alerts in Roman footprints and explicitly excludes SSO/mover linkage; this entry does not duplicate its alert census.

## Figures

Sky map (above, images.figure) and per-tracklet real-vs-control counts with the epoch histogram are in the assets. The epoch figure shows the DR4 SSO observations in the cones ending in 2020 against the Roman tracklet window in 2026 — the gap that makes G1 empty.
