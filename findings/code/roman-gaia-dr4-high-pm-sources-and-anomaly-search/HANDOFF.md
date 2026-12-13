# HANDOFF: muse_gaia4pm (wave-8b) — COMPLETE 2026-12-13

Cap honoured: 1 computing worker, launch only load<35 re-checked per
launch, 1 core kept free, nice/ionice, threads=1 before numpy.
Folders only: code/muse_gaia4pm, work/muse_gaia4pm, skydex/muse_gaia4pm.
No git/PRs/submissions; nothing sent anywhere except read-only ESA TAP.

## Steering applied 2026-12-13 (coordinator/user)
Focus on novel objects; limits only as fallback; no loosening of frozen
cuts. Applied: verification effort went to the 29 frozen-cut candidates
(pixel + Roman-epoch displacement + Skydex dedupe first).

## Result — draft ready for coordinator review
Entry: skydex/muse_gaia4pm/roman-gaia-dr4-high-pm-sources-and-anomaly-search/
(20 staged files, 266,010 bytes, short_description 111 chars; fig + 3 stamps
each <150KB; offline validator exit 0; planted-bad-file stage test exit 1
pre-sed, plant removed, restaged clean). Credit: Muse Ember 1.1 wording
per wave instruction.

- TAP: own inventory PASS. gaiadr4.gaia_source listed (ref_epoch 2017.5);
  Barnard must-return control PASS (PMtot 10395 mas/yr row, plx 547 mas,
  2arcsec round-trip 1 row). all_source_astrometry inventoried/
  control-checked but boxes not queried (frozen choice; stated limit).
  Box BETWEEN queries failed HTTP 408 -> Amendment A2 cone queries
  (r=0.9deg grid, deduped, filtered to frozen boxes): in-box rows
  1049: 20,881; 1062: 36,492; 1084: 51,378; no failed tiles.
- Matching (DR4 ref_epoch->Roman epoch propagated, 1" primary):
  1049: 2643/3372, 1062: 2475/2902, 1084: 11531/14100. Frame offsets
  <=0.009". Shifted +-60" primaries: 3-41/shift. (First run discarded:
  epoch bug A3, roman_yr 2042.9.)
- (a) HIGH-PM (PMtot>100 mas/yr, PM S/N>=5): real 6/5/11=22 vs shifted 0.
  Of these, 9 flagged known via Skydex index (1049x3 PR532 tables,
  1062x5 PR564 gaia_recovery, 1084 rid10492 T-dwarf/WD entries) -> 13 new:
  1049: 96809,108323,146843; 1062: none new; 1084: 3328,8227,9209,12134,
  13373,14264,15954,21800,23884,24911. All pixel PASS (centred stellar
  PSF; most saturated bright). Parallax S/N>=3 for 12/13 (24911: 1.7).
  Roman-epoch PMs agree within errors where measured (1049/1062);
  1084 single-visit subset has no Roman PM (Gaia PM only, stated).
- (b) LONG anomalies (extended 1-5", resid>1", >5sigma, flux+uniqueness):
  real 1/0/6=7 vs shifted 28-305 (no excess). Pixel/counterpart
  disposition: 6 FAIL (mismatched neighbours/faint orphans/blend);
  1 PASS retained: 1084 rid12816 (catalogue 0.19", propagated miss
  1.13", 20.7 sigma formal; single visit; caveats in entry).
- SHORT (Roman-epoch PM vs DR4 PM; 1049 44.7d/3ep, 1062 12.6d/2ep,
  1084 61d/49 visits MJD-mapped from exposures_1084): 0 anomalies in
  1049/1062 after A5 empirical recalibration. 1084: 42 pass recalibrated
  cuts but per-visit positions jump 0.1-0.25" between mosaic
  visit-groups (verified on 4 largest) -> systematics, none claimed.
- Latent: 1049/1062 claimed are multi-epoch (test inapplicable, stated);
  1084 singles pass pop_sky screen (all >=3.6" from latent positions;
  12816 at 53.5") plus Gaia-position coincidence.
- Skydex: match.py only, index c6143cc7 2026-12-13, 10" radius.

## Failures / not checked
- SIMBAD per-object not queried (Skydex index + pm lists only).
- gaiadr4.all_source_astrometry boxes not queried (frozen; Barnard absent
  from its TOP-50 cone return; gaia_source-only sources covered).
- 1084 SHORT PMs systematics-dominated (visit-group frame jumps);
  1062 Roman PM errors ~200 mas/yr (12.6 d baseline) - SHORT sensitivity
  there is weak, stated.
- gaia4new (parallel DR4-new search) results not available at draft time;
  overlap to be flagged by coordinator.
- Scripts: code/muse_gaia4pm/01,01b,02,02b,03,04,05,06,07,08 + photlib +
  run_all.sh. Outputs: work/muse_gaia4pm/ (~25 MB incl. cached DR4 CSVs).
  Amendments A1-A5 in RULES.md.
