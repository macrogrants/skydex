---
id: roman-gaiadr4-bulge-astrometric-outliers-unknown-objects
name: 'Gaia DR4 astrometric outliers in the Roman bulge (1054): unknown-objects table from PM-propagated cone matching'
short_description: 'DR4 high-PM/high-RUWE outliers x Roman 1054 bulge tiles; unknown-objects table with shifted controls'
claim: 'Gaia DR4 (ESA TAP gaiadr4.gaia_source, cones cached 2026-12-13) astrometric outliers in the Roman bulge program 1054 footprint, PM-propagated to Roman epoch 2026.76 and matched (both-ways nearest, <=1 arcsec) to the bulge2 tile-master Roman catalogue (46957696 sources). Unknown-objects verdicts (headline subset per Amendment A6; frozen Tier 1 counts in brackets): (a) high-PM (PMtot>100 mas/yr, PM S/N>=5) nearby-foreground candidates [Tier 1 1305 of 10637 passers]: 46 headline rows in the entry table; (b) high-RUWE astrometric-outlier candidates with Roman counterparts [Tier 1 49693 of 158625 passers at RUWE>1.4, gated, no binary/acceleration claim]: 50 headline rows; (c) in-footprint DR4 sources with no Roman counterpart: 12703 (entry table capped at 50 brightest). Shifted-Roman controls (+/-60 arcsec, identical matching): Q1 real=10637; shifts RA+60=9238, RA-60=8750, Dec+60=8954, Dec-60=9040; Q2 real=152839; shifts RA+60=89509, RA-60=82412, Dec+60=84545, Dec-60=87425; Q3 real=10707; shifts RA+60=6296, RA-60=6369, Dec+60=6201, Dec-60=6324. Rules frozen 2026-12-13 before matching (RULES.md in code/). No distance or class claim beyond the frozen astrometric support.'
claim_type: measurement
status: candidate
kind: gaiadr4-bulge-pm-outliers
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
  figure: findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig1_sky.webp
  figure_caption: 'DR4 union sample in the 1054 footprint union (grey) with (a)/(b) Tier 1 positions.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 (Galactic bulge time-domain survey), bulge2 tile-master catalogue
- Gaia DR4 gaiadr4.gaia_source (ESA TAP, queried 2026-12-13, cones cached)
summary_rows:
- label: 'DR4 union sources (Q1 PM>100 / Q2 RUWE>2.0 / Q3 TOP2000-random cones, deduped)'
  value: '1335675 (181861 in footprint union)'
  dim: 'footprint union area approx 10.585661188476148 deg2'
- label: '(a) high-PM PRIMARY passers / frozen Tier 1 / headline'
  value: '10637 / 1305 / 46'
  dim: 'headline = A6 credibility gates, ranked cap 50 (see Amendment A6)'
- label: '(b) high-RUWE PRIMARY passers / frozen Tier 1 / headline'
  value: '158625 / 49693 / 50'
  dim: 'headline = RUWE>3, G<=18, multi-filter, ranked cap 50; no binary claim'
- label: '(c) in-footprint no Roman counterpart'
  value: '12703'
  dim: 'entry table capped at 50 brightest; full list in work products via tables.txt counts'
- label: 'controls (PRIMARY mutual <=1 arcsec)'
  value: 'Q1 shifts: 9238, 8750, 8954, 9040'
  dim: 'real Q1=10637; all shifts and subsets in tables.txt'
- label: 'rules frozen'
  value: '2026-12-13'
  dim: 'before any matching; amendments A1-A3 canary/Q2 mechanics only'
reproduce:
  command: sh findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/run_all.sh
  files:
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/01_canary.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/02_cones.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/03_roman_sample.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/04_match.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/05_verify.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/06_figs.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/07_entry.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/RULES.md
    label: 'Frozen dated rules incl. amendments A1-A3 (frozen before matching)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/query_cache_inventory.txt
    label: 'Inventory of ALL cached Gaia TAP cone/canary CSVs (names and sizes; caches rebuild via 02_cones.py)'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/run_all.sh
    label: 'Gated chain (load<27 start, never >=32): canary, cones, Roman sample, match+controls, verify, figs, entry'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/tables.txt
    label: 'Concatenated tables: match summary, candidate counts, Tier 1 with SIMBAD, all passers, (c) list, canary and cone logs, Skydex output'
  - path: findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/taplib.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig1_sky.webp
    label: 'Figure (see caption in entry)'
  - path: findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig2_support.webp
    label: 'Figure (see caption in entry)'
  - path: findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig3_controls.webp
    label: 'Figure (see caption in entry)'
data_inputs: Roman program 1054 public commissioning release (bulge2 tile-master products on disk, read only) and Gaia DR4 gaiadr4.gaia_source via ESA TAP sync (2026-12-13, cached cones); SIMBAD TAP for Tier 1 dispositions (2026-12-13)
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release), and ESA Gaia DR4'
reported_to: not yet
---

# Gaia DR4 astrometric outliers in the Roman bulge (1054)

## Unknown-objects verdict first

Scope note (novelty gate, checked on disk before counting): the parallel
agent muse_gaia4pm covers DR4 PM/acceleration anomalies in the deep fields
only (1049/1062/1084; its RULES.md and HANDOFF.md read 2026-12-13). This
entry is the 1054 cone remainder and does not duplicate it.

### (a) High-PM DR4 stars with Roman bulge counterparts — Tier 1 foreground candidates

Frozen gate: PRIMARY both-ways match <=1 arcsec after PM propagation to
2026.76, PMtot>100 mas/yr, PM S/N>=5; Tier 1 additionally parallax S/N>=5,
flux-plausible (|G-F213-offset|<=2.5 mag), and Roman nearest neighbour
>=0.4 arcsec. Frozen Tier 1 count is 1305 of 10637
passers, dominated by faint-end spurious DR4 astrometry (median parallax
63 mas at G~20 — see Amendment A6); the table below is the A6 headline
subset (46 rows, ranked by PMtot desc, cap 50). Wording cap:
high-PM DR4 star with a Roman tile counterpart and >=5-sigma parallax — a
nearby-foreground CANDIDATE. Distance (1000/parallax pc) and any tangential
velocity are inferred only for these rows.

| Gaia source_id | RA_prop | Dec_prop | PMtot mas/yr | parallax mas (SNR) | G | BP-RP | Roman F213 | F184-F213 | F062-F213 | nn_d arcsec | SIMBAD (10 arcsec) | Skydex (10 arcsec) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4056393068365866112 | 267.980672 | -30.078287 | 510.0 | 10.125 (7.6) | 18.50 | - | 18.83 | -0.200 | - | 1.24 | Gaia DR3 4056393064032762240 [*] sep=4.3arcsec; Gaia DR3 4056393068305232256 [LP?] sep=6.1arcsec | no Skydex match within 10 arcsec |
| 4056393618208744320 | 268.027646 | -30.033211 | 339.1 | 14.024 (9.7) | 18.83 | - | 15.54 | - | 3.550 | 0.45 | OGLE BLG-RRLYR-5235 [RR*] sep=5.0arcsec; 2MASS J17520698-3002054 [LP?] sep=7.6arcsec | no Skydex match within 10 arcsec |
| 4056383993084688256 | 268.486624 | -29.970511 | 261.4 | 35.733 (12.2) | 18.88 | - | 18.67 | -0.201 | 1.629 | 1.07 | OGLE BLG-LPV-106224 [LP*] sep=8.0arcsec | no Skydex match within 10 arcsec |
| 4056589125049493888 | 268.558029 | -29.096363 | 225.8 | 20.751 (5.0) | 18.92 | - | 17.52 | -0.196 | 1.747 | 1.52 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4062654168808571648 | 269.198259 | -28.309772 | 223.9 | 45.736 (10.4) | 18.60 | - | 18.53 | -0.138 | 1.951 | 0.63 | OGLE BLG-LPV-134217 [LP*] sep=4.7arcsec; Gaia DR3 4062654168634240128 [LP?] sep=9.1arcsec | no Skydex match within 10 arcsec |
| 4060059424182135936 | 264.870713 | -29.169339 | 212.9 | 3.555 (13.5) | 18.57 | 2.89 | 16.69 | -0.117 | 2.118 | 0.62 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4057652387063914624 | 267.562027 | -27.941679 | 202.6 | 1.952 (16.1) | 18.36 | 1.93 | 17.18 | -0.172 | 1.169 | 1.72 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056503981650679168 | 268.637767 | -29.552689 | 198.7 | 13.700 (34.3) | 18.36 | 3.15 | 16.00 | -0.067 | 3.011 | 1.14 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056014247871725824 | 266.881543 | -30.491735 | 191.7 | 8.498 (81.0) | 18.04 | 3.35 | 16.03 | -0.085 | 2.425 | 0.97 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4060593885598663552 | 266.198314 | -28.210752 | 165.4 | 2.703 (31.6) | 17.72 | 2.40 | 16.18 | -0.160 | 1.627 | 1.23 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056964122835899264 | 265.469291 | -29.813864 | 165.3 | 4.593 (41.5) | 18.06 | 3.16 | 15.95 | -0.120 | 2.544 | 1.97 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4060201398655013760 | 265.547511 | -28.412728 | 158.6 | 3.741 (18.9) | 18.96 | 3.43 | 16.94 | -0.107 | 2.284 | 0.52 | [BKH2014] C32 00315 [*] sep=2.6arcsec | no Skydex match within 10 arcsec |
| 4056378907868188288 | 268.215471 | -30.095448 | 158.3 | 44.106 (7.6) | 17.58 | - | 16.89 | -0.179 | 2.140 | 0.70 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056769169974133888 | 266.726603 | -30.410469 | 155.6 | 7.965 (48.3) | 18.73 | 3.46 | 16.60 | -0.084 | 2.678 | 1.45 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056894033267377024 | 266.589462 | -29.451071 | 150.1 | 6.591 (62.3) | 17.98 | 3.04 | 16.08 | -0.108 | 2.200 | 1.37 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056506627412606848 | 268.635707 | -29.483119 | 146.5 | 30.434 (7.3) | 18.38 | - | 17.96 | -0.206 | 1.746 | 1.48 | Gaia DR3 4056506730300644480 [EB*] sep=4.3arcsec; OGLE BLG-LPV-112903 [LP*] sep=6.4arcsec; OGLE BLG-LPV-112985 [LP*] sep=7.3arcsec | no Skydex match within 10 arcsec |
| 4056404441443462144 | 268.222110 | -29.774300 | 146.2 | 2.497 (14.6) | 17.86 | 2.21 | 16.72 | -0.218 | 1.084 | 1.03 | OGLE BLG-ECL-154481 [EB*] sep=9.1arcsec | no Skydex match within 10 arcsec |
| 4056395130039028096 | 267.976876 | -29.953493 | 140.5 | 3.986 (12.6) | 18.95 | 2.60 | 17.58 | -0.161 | 1.442 | 0.88 | OGLE BLG-LPV-79653 [LP*] sep=4.3arcsec | no Skydex match within 10 arcsec |
| 4057220897472115328 | 267.508117 | -29.456693 | 140.1 | 2.243 (22.1) | 17.94 | 2.06 | 16.71 | -0.197 | 1.231 | 1.69 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4062559782530423680 | 269.249488 | -28.807700 | 132.8 | 13.399 (8.8) | 18.73 | 2.62 | 18.45 | -0.135 | 3.017 | 0.49 | OGLE BLG-ECL-203604 [EB*] sep=9.3arcsec | no Skydex match within 10 arcsec |
| 4056352558221601024 | 268.051868 | -30.254134 | 131.7 | 1.347 (5.4) | 18.58 | 2.19 | 17.24 | -0.152 | 1.346 | 0.97 | 2MASS J17521268-3015135 [LP?] sep=3.5arcsec | no Skydex match within 10 arcsec |
| 4057206157128964352 | 267.016432 | -29.560223 | 131.0 | 5.418 (66.6) | 17.58 | 2.19 | 16.14 | -0.136 | 1.549 | 1.69 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056399837327423360 | 268.368585 | -29.867700 | 130.2 | 33.434 (5.1) | 18.54 | - | 18.82 | - | 1.554 | 0.99 | OGLE BLG-ECL-161577 [EB*] sep=0.4arcsec; 2MASS J17532873-2952118 [LP?] sep=8.9arcsec | no Skydex match within 10 arcsec |
| 4056828161352528640 | 266.864065 | -29.692056 | 129.7 | 3.426 (19.1) | 18.87 | 2.76 | 17.23 | -0.125 | 1.834 | 1.81 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056004871982962048 | 266.781118 | -30.678572 | 129.5 | 13.394 (81.4) | 18.99 | 0.96 | 18.94 | -0.144 | -0.012 | 0.82 | Gaia DR3 4056004871982962048 [WD*] sep=3.5arcsec | roman-white-dwarf-infrared-excess-search sep=1.39arcsec |
| 4056028167909217920 | 267.387035 | -30.488911 | 125.1 | 2.865 (29.5) | 17.92 | 2.23 | 16.81 | -0.174 | 1.092 | 0.77 | Gaia DR3 4056028167892247040 [LP?] sep=9.2arcsec; OGLE BLG-RRLYR-3538 [RR*] sep=9.8arcsec | no Skydex match within 10 arcsec |
| 4056503328874820608 | 268.586294 | -29.611246 | 122.2 | 50.259 (6.9) | 18.70 | - | 18.31 | - | 1.273 | 1.20 | Gaia DR3 4056503328751833984 [LP?] sep=6.5arcsec | no Skydex match within 10 arcsec |
| 4062588850898706816 | 269.447986 | -28.564910 | 119.9 | 8.288 (48.7) | 18.48 | 3.48 | 16.07 | -0.074 | 2.909 | 0.94 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4057148570205807232 | 265.843599 | -29.146369 | 118.7 | 6.697 (58.1) | 18.17 | 3.05 | 16.10 | -0.104 | 2.459 | 0.67 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056871321479984896 | 266.522895 | -29.712510 | 118.7 | 5.769 (39.9) | 18.58 | 3.21 | 16.61 | -0.113 | 2.364 | 1.48 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4062604243846814592 | 268.821863 | -28.826460 | 117.7 | 7.182 (28.4) | 18.18 | - | 16.02 | -0.061 | 2.489 | 1.16 | 2MASS J17551718-2849328 [LP?] sep=2.5arcsec; 2MASS J17551691-2849347 [LP?] sep=4.5arcsec | no Skydex match within 10 arcsec |
| 4057078162805363712 | 266.181613 | -29.496350 | 115.3 | 1.808 (10.1) | 18.85 | 2.12 | 17.59 | -0.161 | 1.275 | 0.70 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056511334700077056 | 268.582732 | -29.381972 | 112.3 | 59.833 (9.9) | 18.43 | 2.55 | 17.96 | -0.212 | 1.026 | 1.18 | OGLE BLG-ECL-172123 [EB*] sep=5.7arcsec | no Skydex match within 10 arcsec |
| 4056349946957877504 | 268.011610 | -30.335460 | 111.5 | 8.918 (8.5) | 18.35 | 3.25 | 17.66 | -0.182 | - | 0.91 | Gaia DR3 4056350015529818368 [LP?] sep=8.0arcsec | no Skydex match within 10 arcsec |
| 4056359185287010048 | 267.598189 | -30.342995 | 110.8 | 4.288 (63.0) | 17.22 | 2.44 | 15.69 | - | 1.648 | 0.84 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4057331535934295424 | 268.077270 | -29.034888 | 110.3 | 29.321 (6.6) | 18.40 | - | 16.18 | -0.140 | - | 0.57 | OGLE BLG-LPV-85180 [LP*] sep=7.6arcsec; OGLE BLG-ECL-147741 [EB*] sep=8.3arcsec; 2MASS J17521929-2902042 [LP?] sep=9.8arcsec | no Skydex match within 10 arcsec |
| 4060580489593441536 | 265.507763 | -28.309468 | 110.3 | 1.457 (11.5) | 17.97 | 2.44 | 16.58 | -0.180 | 1.361 | 1.73 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4062631388285642880 | 268.874170 | -28.403427 | 108.4 | 5.080 (10.8) | 18.88 | - | 17.31 | -0.195 | 1.371 | 0.85 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056453575880500864 | 268.122831 | -29.669769 | 106.9 | 99.379 (6.7) | 18.56 | - | 16.79 | -0.212 | 2.855 | 0.51 | [JTH2014] CXB249 [X] sep=1.9arcsec; 2MASS J17522984-2940188 [LP?] sep=8.7arcsec | no Skydex match within 10 arcsec |
| 4057349780957205248 | 267.996531 | -28.852303 | 106.9 | 3.240 (30.5) | 17.86 | 2.54 | 16.35 | -0.164 | 1.666 | 1.27 | 2MASS J17515887-2851136 [LP?] sep=6.3arcsec; OGLE BLG-RRLYR-30985 [RR*] sep=9.5arcsec | no Skydex match within 10 arcsec |
| 4062562806189284864 | 269.237506 | -28.709349 | 105.9 | 17.197 (9.9) | 18.91 | - | 17.41 | -0.207 | 1.157 | 0.72 | OGLE BLG-LPV-135646 [LP*] sep=5.8arcsec; OGLE BLG-LPV-135719 [LP*] sep=9.9arcsec | no Skydex match within 10 arcsec |
| 4055982362061067264 | 267.532513 | -30.446844 | 105.6 | 1.076 (15.3) | 17.39 | 1.47 | 16.76 | -0.223 | 0.553 | 1.31 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4060800151409384192 | 266.057749 | -27.145465 | 104.1 | 7.980 (80.8) | 18.00 | 3.14 | 16.00 | -0.104 | 2.388 | 1.03 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056437014570871424 | 267.620664 | -29.754163 | 103.5 | 5.701 (28.3) | 18.44 | 3.26 | 16.28 | -0.106 | 2.581 | 1.08 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4060010564622589184 | 264.552104 | -29.627029 | 101.8 | 1.486 (13.4) | 17.88 | 2.05 | 16.43 | -0.178 | - | 1.11 | ISOGAL-P J173812.9-293736 [NIR] sep=4.3arcsec | no Skydex match within 10 arcsec |
| 4057631290171509632 | 267.304633 | -28.163333 | 100.9 | 10.726 (73.6) | 18.67 | 4.11 | 15.96 | -0.055 | 3.362 | 0.88 | Gaia DR3 4057631290171509632 [PM*] sep=2.7arcsec; SPICY 66145 [Y*?] sep=9.9arcsec | no Skydex match within 10 arcsec |

### (b) High-RUWE DR4 sources with Roman counterparts — gated astrometric-outlier candidates

Frozen gate: PRIMARY match with RUWE>1.4 in the union sample (Q2 queried
RUWE>2.0; 1.4–2.0 objects enter via Q1/Q3 only, amendment A3); Tier 1 =
RUWE>2.0, flux-plausible, uncrowded, PM S/N>=5 if PM present.
Frozen Tier 1 count is 49693 of 158625 passers;
the table below is the A6 headline subset (50 rows: RUWE>3,
G<=18, multi-filter Roman presence, ranked by RUWE desc, cap 50).

| Gaia source_id | RA_prop | Dec_prop | RUWE | PMtot mas/yr | G | Roman F213 | nn_d arcsec | SIMBAD (10 arcsec) | Skydex (10 arcsec) |
|---|---|---|---|---|---|---|---|---|---|
| 4057192447624668160 | 267.415192 | -29.681540 | 257.25 | 48.5 | 17.53 | 16.46 | 0.57 | OGLE BLG-ECL-123115 [EB*] sep=7.9arcsec | no Skydex match within 10 arcsec |
| 4056501816921099648 | 268.470490 | -29.556324 | 130.95 | 144.5 | 17.86 | 17.04 | 1.79 | 2MASS J17535306-2933183 [LP?] sep=5.0arcsec; OGLE BLG-LPV-105640 [LP*] sep=6.0arcsec; OGLE BLG-LPV-105485 [LP*] sep=8.3arcsec; Gaia DR3 4056501812631693440 [LP?] sep=8.8arcsec | no Skydex match within 10 arcsec |
| 4056393824221357056 | 268.032385 | -29.995406 | 116.67 | 23.8 | 17.71 | 16.88 | 0.74 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056502366612442880 | 268.378627 | -29.550894 | 114.34 | 27.5 | 17.95 | 15.78 | 0.63 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056379187109447680 | 268.198886 | -30.079169 | 92.05 | 280.5 | 17.61 | 17.76 | 1.57 | OGLE BLG-LPV-91633 [LP*] sep=9.9arcsec | no Skydex match within 10 arcsec |
| 4056380247896557440 | 268.400319 | -30.117270 | 84.63 | 62.8 | 17.88 | 17.46 | 0.59 | OGLE BLG-LPV-102370 [Mi*] sep=7.9arcsec | no Skydex match within 10 arcsec |
| 4056405197449205760 | 268.204776 | -29.757598 | 74.46 | 107.4 | 17.95 | 16.50 | 1.44 | Gaia DR3 4056405261770128128 [EB*] sep=5.8arcsec; OGLE BLG-ECL-153911 [EB*] sep=8.9arcsec | no Skydex match within 10 arcsec |
| 4056516694824735616 | 268.844623 | -29.514783 | 72.85 | 240.8 | 17.48 | 17.89 | 0.65 | OGLE BLG-ECL-184208 [EB*] sep=2.2arcsec; OGLE BLG-RRLYR-7414 [RR*] sep=4.7arcsec | no Skydex match within 10 arcsec |
| 4062622763987789440 | 268.676242 | -28.580629 | 71.09 | 106.8 | 17.87 | 17.31 | 0.60 | 2MASS J17544188-2834524 [LP?] sep=6.0arcsec | no Skydex match within 10 arcsec |
| 4056496010059280768 | 268.438113 | -29.704927 | 67.96 | 25.8 | 17.12 | 16.27 | 0.41 | OGLE BLG-LPV-104040 [LP*] sep=3.7arcsec | no Skydex match within 10 arcsec |
| 4056499514753663616 | 268.336080 | -29.652330 | 67.41 | 23.9 | 17.71 | 15.44 | 0.50 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056398428575343616 | 268.282891 | -29.905553 | 66.43 | 270.8 | 17.43 | 17.58 | 2.08 | OGLE BLG-LPV-96241 [LP*] sep=3.6arcsec; OGLE BLG-LPV-96206 [LP*] sep=8.8arcsec | no Skydex match within 10 arcsec |
| 4056590770084955008 | 268.557786 | -29.018443 | 65.50 | 129.8 | 17.03 | 14.68 | 0.45 | Gaia DR3 4056590774317368320 [LP?] sep=9.7arcsec | no Skydex match within 10 arcsec |
| 4056391483471640832 | 268.182336 | -30.026861 | 61.45 | 73.7 | 17.54 | 16.66 | 0.67 | 2MASS J17524366-3001425 [LP?] sep=6.1arcsec | no Skydex match within 10 arcsec |
| 4056395404829281920 | 268.086483 | -29.968693 | 58.49 | 87.2 | 17.98 | 16.39 | 0.43 | 2MASS J17522059-2958115 [LP?] sep=4.9arcsec | no Skydex match within 10 arcsec |
| 4057328031240615680 | 267.863777 | -29.088086 | 57.88 | 111.3 | 17.19 | 17.06 | 0.66 | 2MASS J17512713-2905148 [LP?] sep=3.2arcsec; 2MASS J17512742-2905236 [LP?] sep=6.7arcsec; 2MASS J17512714-2905263 [LP?] sep=9.7arcsec | no Skydex match within 10 arcsec |
| 4062550024355806464 | 269.230196 | -28.918669 | 57.02 | 118.9 | 17.68 | 16.98 | 0.94 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056484293446877056 | 268.640618 | -29.709431 | 56.06 | 27.2 | 17.92 | 16.31 | 0.94 | 2MASS J17543379-2942331 [LP?] sep=1.2arcsec; OGLE BLG-ECL-174649 [EB*] sep=9.3arcsec | no Skydex match within 10 arcsec |
| 4056389529253193856 | 268.099603 | -30.093484 | 54.38 | 26.1 | 17.42 | 17.35 | 0.47 | Gaia DR3 4056389524980287616 [EB*] sep=8.6arcsec; OGLE BLG-ELL-9103 [El*] sep=9.8arcsec | no Skydex match within 10 arcsec |
| 4056540025107370112 | 268.983702 | -29.187094 | 54.21 | 107.2 | 17.69 | 15.73 | 0.83 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056381317415646208 | 268.338969 | -30.078008 | 54.05 | 58.2 | 17.33 | 15.99 | 1.09 | OGLE BLG-ECL-160034 [EB*] sep=9.3arcsec | no Skydex match within 10 arcsec |
| 4056491612193727872 | 268.701551 | -29.628854 | 53.92 | 14.6 | 17.95 | 15.81 | 0.69 | 2MASS J17544830-2937428 [LP?] sep=1.0arcsec; Gaia DR3 4056491612156620032 [LP?] sep=7.5arcsec | no Skydex match within 10 arcsec |
| 4062601838891690112 | 269.054545 | -28.800204 | 47.79 | 68.6 | 17.75 | 16.03 | 0.76 | OGLE BLG-ECL-194196 [EB*] sep=9.4arcsec | no Skydex match within 10 arcsec |
| 4056184092451560832 | 268.321383 | -30.274430 | 47.58 | 10.8 | 17.57 | 16.32 | 0.85 | Gaia DR3 4056184092451560832 [*] sep=0.1arcsec; 2MASS J17531718-3016274 [**] sep=0.9arcsec; Gaia DR3 4056184088063902080 [*] sep=1.0arcsec; 2MASS J17531687-3016334 [LP?] sep=6.4arcsec | no Skydex match within 10 arcsec |
| 4056504050429668096 | 268.625522 | -29.544822 | 47.46 | 11.2 | 17.97 | 17.36 | 0.55 | OGLE BLG-LPV-112450 [LP*] sep=6.6arcsec; Gaia DR3 4056504050308370304 [RR*] sep=8.1arcsec | no Skydex match within 10 arcsec |
| 4056498621587178240 | 268.328946 | -29.725016 | 46.54 | 23.5 | 17.90 | 16.04 | 0.49 | OGLE BLG-LPV-98759 [LP*] sep=6.1arcsec; OGLE BLG-LPV-98769 [LP*] sep=7.2arcsec; OGLE BLG-ECL-159585 [EB*] sep=7.5arcsec; OGLE BLG-LPV-98729 [LP*] sep=9.6arcsec | no Skydex match within 10 arcsec |
| 4062640562341908608 | 269.286869 | -28.430840 | 46.51 | 42.5 | 17.75 | 16.66 | 1.52 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4062602216849113600 | 268.996687 | -28.807134 | 46.22 | 37.2 | 17.89 | 16.18 | 1.15 | OGLE BLG-ELL-12122 [El*] sep=7.7arcsec | no Skydex match within 10 arcsec |
| 4057240963560395392 | 267.343660 | -29.229899 | 46.12 | 9.7 | 17.94 | 16.89 | 0.53 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056485289994844416 | 268.592878 | -29.682942 | 45.99 | 62.9 | 17.64 | 18.04 | 0.77 | OGLE BLG-ECL-172685 [EB*] sep=4.3arcsec; OGLE BLG-ECL-172619 [EB*] sep=5.2arcsec | no Skydex match within 10 arcsec |
| 4056388189368132352 | 268.412987 | -29.894540 | 45.23 | 28.6 | 17.68 | 15.76 | 1.01 | 2MASS J17533890-2953436 [LP?] sep=4.3arcsec | no Skydex match within 10 arcsec |
| 4056403342022161024 | 268.088957 | -29.812467 | 44.94 | 69.7 | 17.75 | 17.10 | 1.16 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056351905463876736 | 268.099745 | -30.279319 | 44.45 | 53.5 | 16.55 | 16.28 | 0.44 | 2MASS J17522414-3016436 [LP?] sep=3.2arcsec; 2MASS J17522339-3016400 [LP?] sep=9.0arcsec | no Skydex match within 10 arcsec |
| 4056480445267428608 | 268.643188 | -29.793135 | 44.15 | 29.3 | 17.94 | 16.72 | 0.70 | GIBS 1288 [*] sep=6.0arcsec | no Skydex match within 10 arcsec |
| 4056379977356450944 | 268.421370 | -30.136632 | 42.15 | 126.5 | 17.38 | 17.59 | 1.15 | 2MASS J17534139-3008152 [LP?] sep=4.9arcsec; OGLE BUL-SC3 480386 [*] sep=5.4arcsec; Gaia DR3 4056379972926229376 [EB*] sep=7.8arcsec | no Skydex match within 10 arcsec |
| 4056384066111702656 | 268.476017 | -29.951976 | 42.10 | 150.5 | 17.82 | 17.83 | 0.93 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056368879180699136 | 267.890666 | -30.154350 | 40.85 | 29.5 | 17.60 | 15.72 | 0.60 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056389666838793728 | 268.127321 | -30.068904 | 39.94 | 99.4 | 17.36 | 17.65 | 0.55 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056457458531489280 | 268.094331 | -29.594207 | 39.47 | 25.5 | 17.68 | 15.41 | 0.47 | GES J17522254-2935370 [*] sep=2.5arcsec | no Skydex match within 10 arcsec |
| 4056540128186444032 | 268.918174 | -29.191956 | 38.41 | 49.5 | 17.95 | 18.29 | 0.76 | OGLE BLG-ECL-187891 [EB*] sep=9.7arcsec | no Skydex match within 10 arcsec |
| 4056806381581336320 | 267.110780 | -29.945842 | 37.86 | 35.8 | 17.13 | 15.89 | 0.43 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056478246241713024 | 268.548812 | -29.888769 | 37.62 | 13.3 | 17.83 | 17.25 | 0.59 | OGLE BLG-LPV-109187 [LP*] sep=6.8arcsec | no Skydex match within 10 arcsec |
| 4062600361421727744 | 268.937862 | -28.875748 | 36.63 | 28.7 | 17.86 | 15.92 | 0.89 | OGLE BLG-ECL-188584 [EB*] sep=8.7arcsec | no Skydex match within 10 arcsec |
| 4056494738933336832 | 268.420835 | -29.754230 | 36.12 | 44.6 | 17.89 | 17.19 | 0.98 | Gaia DR3 4056494734534994560 [LP?] sep=7.0arcsec | no Skydex match within 10 arcsec |
| 4056400455801396736 | 268.394959 | -29.816622 | 36.05 | 83.2 | 17.85 | 17.11 | 0.97 | OGLE BLG-ECL-162874 [EB*] sep=9.4arcsec | no Skydex match within 10 arcsec |
| 4056588300566286976 | 268.500791 | -29.118476 | 34.13 | 136.0 | 17.60 | 17.45 | 0.55 | OGLE BLG-LPV-106933 [LP*] sep=4.4arcsec; Gaia DR3 4056588296190800768 [LP?] sep=5.5arcsec; Gaia DR3 4056588330550505856 [EB*] sep=9.5arcsec | no Skydex match within 10 arcsec |
| 4056481372981543552 | 268.478439 | -29.873574 | 34.07 | 113.0 | 17.68 | 17.92 | 1.24 | OGLE BLG-LPV-105859 [LP*] sep=5.6arcsec; OGLE BLG-LPV-105827 [LP*] sep=9.5arcsec | no Skydex match within 10 arcsec |
| 4056399596807313024 | 268.231712 | -29.842601 | 33.83 | 23.9 | 17.94 | 17.83 | 0.52 | OGLE BLG-DSCT-03677 [dS*] sep=5.5arcsec | no Skydex match within 10 arcsec |
| 4056481029378722560 | 268.505398 | -29.912754 | 32.70 | 22.6 | 17.96 | 15.85 | 1.41 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |
| 4056499995977913344 | 268.264969 | -29.669006 | 32.43 | 30.2 | 17.28 | 17.12 | 0.47 | no SIMBAD object within 10 arcsec | no Skydex match within 10 arcsec |

Gate stated plainly: a Tier 1 (b) row is an astrometric-outlier candidate
with a Roman counterpart within 1 arcsec after 9.26 yr PM propagation;
this bounds the Gaia-to-Roman mean-PM anomaly to <~108 mas/yr. No binary,
acceleration or orbital claim is made; the cause (unresolved companion,
crowding, calibration) is undetermined here.

### (c) DR4 sources in the footprint with NO Roman counterpart (capped)

`12703` in-footprint union sources have no PRIMARY/EXTENDED/catalogue
match. Entry table capped at 50, brightest G first; full list is rebuilt by
05_verify.py (no_counterpart_full.csv in work products; counts in tables.txt).

| Gaia source_id | RA (catalogue) | Dec | G | PMtot mas/yr | RUWE | subsets | nearest Roman arcsec |
|---|---|---|---|---|---|---|---|
| 4057526080662857088 | 266.920491 | -28.467342 | 8.72 | 89.3 | 5.85 | Q2 | 1.06 |
| 4060614540146417280 | 266.007399 | -27.930043 | 9.43 | 2.5 | 3.87 | Q2 | 0.84 |
| 4057396780659181952 | 267.501920 | -28.786860 | 9.56 | 6.3 | 2.07 | Q2 | 0.69 |
| 4057520303919300096 | 266.553374 | -28.615279 | 9.59 | 1.6 | 17.11 | Q2 | 1.12 |
| 4057569236490414208 | 266.504067 | -28.487415 | 9.65 | 127.2 | 1.04 | Q1 | 1.08 |
| 4057313462643222272 | 267.145031 | -28.892220 | 9.87 | 3.5 | 2.44 | Q2 | 1.15 |
| 4060775343707934848 | 266.081813 | -27.404275 | 10.40 | 5.2 | 0.97 | Q3 | 1.04 |
| 4056751161175181056 | 265.794286 | -30.211047 | 10.94 | 1.7 | 2.51 | Q2 | 1.37 |
| 4056444092678711936 | 267.983322 | -29.853966 | 11.97 | 3.8 | 2.48 | Q2 | 0.32 |
| 4057211895254449152 | 267.156520 | -29.474451 | 12.02 | 10.8 | 5.73 | Q2 | 0.20 |
| 4057523602453910144 | 266.864412 | -28.577564 | 12.07 | 1.7 | 3.25 | Q2 | 1.27 |
| 4057307342261390720 | 267.109620 | -28.954124 | 12.10 | 1.1 | 2.75 | Q2 | 1.05 |
| 4056955945217837312 | 265.325571 | -29.938037 | 12.12 | 5.0 | 6.79 | Q2 | 137.27 |
| 4056340051350248064 | 267.978212 | -30.474843 | 12.40 | 2.6 | 6.24 | Q2 | 0.66 |
| 4057524053438283008 | 266.902259 | -28.549187 | 12.44 | 8.3 | 2.32 | Q2 | 0.12 |
| 4057249617900514048 | 267.509549 | -29.082303 | 12.53 | 3.4 | 0.98 | Q3 | 1.15 |
| 4057164994168214272 | 265.673940 | -29.036229 | 12.53 | 1.2 | 5.34 | Q2 | 1.10 |
| 4060178510720323072 | 265.449260 | -28.709103 | 12.60 | 6.0 | 2.69 | Q2 | 1.04 |
| 4057005388880740864 | 265.138473 | -29.888958 | 12.70 | 1.6 | 26.71 | Q2 | 40.25 |
| 4057603454485457792 | 267.208370 | -28.532161 | 12.89 | 4.6 | 2.81 | Q2 | 0.85 |
| 4060579699318658432 | 265.711258 | -28.244533 | 12.96 | 3.9 | 1.02 | Q3 | 1.14 |
| 4060705451668442880 | 266.478110 | -27.749821 | 13.01 | 10.4 | 2.64 | Q2 | 1.40 |
| 4062634824094396928 | 269.310996 | -28.532969 | 13.09 | 713.5 | 1.00 | Q1 | 1.53 |
| 4056516557255539584 | 268.834298 | -29.527816 | 13.17 | 8.7 | 23.36 | Q2 | 1.01 |
| 4056350290408040320 | 267.942442 | -30.356423 | 13.18 | 7.6 | 8.19 | Q2 | 0.34 |
| 4056008342338570624 | 266.659442 | -30.649499 | 13.26 | 1.7 | 1.03 | Q3 | 1.14 |
| 4055942715264804736 | 267.283712 | -30.887961 | 13.38 | 7.3 | 2.58 | Q2 | 5.56 |
| 4056413959184080256 | 267.491586 | -30.118304 | 13.41 | 2.1 | 2.69 | Q2 | 0.36 |
| 4056764806302913664 | 266.492801 | -30.485964 | 13.51 | 3.3 | 7.74 | Q2 | 50.76 |
| 4062640351616035072 | 269.210762 | -28.409797 | 13.64 | 2.0 | 21.55 | Q2 | 3.53 |
| 4060749225973566720 | 266.938970 | -27.213652 | 13.65 | 0.8 | 5.12 | Q2 | 8.78 |
| 4055944227064831744 | 267.257282 | -30.824086 | 13.73 | 7.5 | 3.47 | Q2 | 73.23 |
| 4062551158227857152 | 269.053949 | -28.984573 | 13.74 | 2.9 | 3.51 | Q2 | 1.03 |
| 4056389597972856192 | 268.081739 | -30.072663 | 13.76 | 1.8 | 2.10 | Q2 | 1.05 |
| 4060754001976704128 | 266.725679 | -27.329148 | 13.87 | 0.9 | 3.92 | Q2 | 1.10 |
| 4057539584040633600 | 266.154588 | -28.720147 | 13.87 | 130.2 | 178.78 | Q1,Q2 | 0.45 |
| 4056380527140244864 | 268.457682 | -30.098005 | 13.91 | 11.6 | 15.15 | Q2 | 8.65 |
| 4056384753392313600 | 268.313324 | -30.018872 | 13.91 | 10.3 | 4.23 | Q2 | 0.33 |
| 4056384542798413056 | 268.317815 | -30.054637 | 13.92 | 6.8 | 59.29 | Q2 | 0.82 |
| 4056401898912147072 | 268.160735 | -29.892571 | 13.93 | 4.1 | 4.73 | Q2 | 1.02 |
| 4055764491295739904 | 267.859811 | -31.000343 | 13.93 | 10.7 | 7.67 | Q2 | 2.70 |
| 4056496113323344896 | 268.449167 | -29.689313 | 13.97 | 3.6 | 5.19 | Q2 | 0.92 |
| 4062610188314981376 | 269.196851 | -28.650145 | 14.01 | 10.0 | 2.58 | Q2 | 0.25 |
| 4056490272162686592 | 268.694414 | -29.682376 | 14.05 | 2.0 | 13.62 | Q2 | 1.02 |
| 4056370592748219392 | 267.880293 | -30.054455 | 14.09 | 3.0 | 5.38 | Q2 | 1.05 |
| 4062587648306916992 | 269.378007 | -28.564551 | 14.13 | 4.6 | 5.15 | Q2 | 1.05 |
| 4060705799611658240 | 266.487849 | -27.722928 | 14.15 | 1.9 | 4.06 | Q2 | 1.00 |
| 4056737730824169472 | 265.823022 | -30.305142 | 14.19 | 1.8 | 5.98 | Q2 | 18.84 |
| 4056389495039643904 | 268.090317 | -30.103944 | 14.19 | 7.9 | 3.27 | Q2 | 0.27 |
| 4060012454480248832 | 264.526416 | -29.529304 | 14.21 | 54.7 | 175.57 | Q2 | 88.75 |

## Counts and controls

- Gaia union (deduped cones): 1335675 sources; 181861 inside the footprint_grid union (approx 10.585661188476148 deg2). Per-subset denominators and in-footprint counts: tables.txt (match_summary.json).
- Roman sample: 46957696 bulge2 tile-master sources (1162 tiles, F213-defined; saturated tiles_sat set is not the primary sample — stated limitation).
- PRIMARY mutual matches (<=1 arcsec): ALL=169297; Q1=10637; Q2=152839; Q3=10707.
- Shifted-Roman controls (identical mutual matching, Roman shifted +-60 arcsec in RA/Dec): Q1 [real=10637; shifts RA+60=9238, RA-60=8750, Dec+60=8954, Dec-60=9040]; Q2 [real=152839; shifts RA+60=89509, RA-60=82412, Dec+60=84545, Dec-60=87425]; Q3 [real=10707; shifts RA+60=6296, RA-60=6369, Dec+60=6201, Dec-60=6324]. Bulge crowding makes false matches the dominant risk; the shifted counts are the headline false-match estimate and every Tier 1 row additionally passes the nn_d>=0.4 arcsec and flux-plausibility flags.
- Flux offset: median G - ref_F213 over PRIMARY matches = 2.051 mag (figure 2).
- Context (PRIMARY, PM S/N>=5): PMtot>50: 20876; >100: 10637; >200: 2355 (candidate_counts.json in tables.txt).

## Method in brief (full frozen text in code/RULES.md)

Cones: radius 0.9 deg on a 1.2-deg grid over RA 264.3–269.6, Dec -31.6 to
-26.8 (+margin), sequential ESA TAP sync, cached CSVs (inventory in
code/query_cache_inventory.txt), timeouts after 3 attempts marked missing.
Canary PASS: bulge 0.1-deg cone rows returned, Q1 count 20 in cone, and the
named Proxima control on gaiadr4.gaia_source returned PMtot>1000
(pmra -3781.9, pmdec +769.6 mas/yr) at its propagated position. TAP failures
and missing cones, if any, are listed in the cone-log excerpt in tables.txt
and in query_cache_inventory.txt (.FAILED markers named there).

Propagation: per-source ref_epoch (fallback 2017.5, counted in
match_summary.json) to Roman epoch 2026.76 (tile-master epoch mix stated
+-0.06 yr; absorbed by the frozen per-source search radius for the
EXTENDED tier only — Tier 1 always uses <=1.0 arcsec).

Verification per Tier 1 row: SIMBAD 10 arcsec disposition on the propagated
position (table above; "NOT CHECKED" where the SIMBAD control failed) and
Skydex index match at 10 arcsec via code/skydex/match.py (output in
tables.txt). Multi-filter Roman presence (>=2 of F213/F184/F062/F146/F087)
is recorded per passer in tables.txt. Pixel stamps: NOT CHECKED — no claim
rests on pixels; bulge L3 coadd pixel verification was not performed for
this catalogue-level table (stated, not implied). Latent/persistence test:
inapplicable to Tier 1 as defined (tile masters pool many exposures and
filters; no Tier 1 object rests on a single exposure or visit).

## Limits and not checked

- Roman tile master is F213-defined and excludes the saturated-star tile set: bright DR4 objects may lack a tile counterpart for saturation/sample reasons, which (c) cannot distinguish from faintness. Bright (c) rows are therefore control-sample entries, not discoveries.
- No Roman proper motion is measured here (tile epoch positions are not used in this entry), so (b) is a RUWE/outlier gate only; the long-baseline bound (<~108 mas/yr) is the stated sensitivity.
- Q2 was queried at RUWE>2.0 (amendment A3, after canary counts); RUWE 1.4–2.0 sources appear only through Q1/Q3 membership.
- Cone tiles that failed after retries (if any) are holes in the union sample; they are named in code/query_cache_inventory.txt, not silently interpolated.
- SIMBAD dispositions are cone-search results at the propagated position only; a SIMBAD match does not by itself confirm or refute foreground status.
- Figures: fig1_sky.webp (sky positions), fig2_support.webp (PM/parallax and G-F213 support planes), fig3_controls.webp (real vs shifted counts).

## Artefacts in this folder

- findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig1_sky.webp
- findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig2_support.webp
- findings/assets/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/fig3_controls.webp
- findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/tables.txt (all result tables concatenated)
- findings/code/roman-gaiadr4-bulge-astrometric-outliers-unknown-objects/query_cache_inventory.txt (all cached TAP cone/canary files)
