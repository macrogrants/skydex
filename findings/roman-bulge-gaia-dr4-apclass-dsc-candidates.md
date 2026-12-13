---
id: roman-bulge-gaia-dr4-apclass-dsc-candidates
name: 'Gaia DR4 ap_class DSC probabilities for Roman bulge (1054) sources: tier census and limits'
short_description: 'DR4 ap_class DSC tiers for Roman bulge 1054; 9 unknown-object rows pass all frozen gates'
claim: 'A dated frozen rule (2026-12-13, before any ap_class tier count for program 1054) defined DSC tiers on gaiadr4.ap_class combmod probabilities (HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright Roman 1054 sample (ref_F213 15-19, nn_d>=2 arcsec; 743979 rows) matched to Gaia DR4 by proper-motion propagation to epoch 2026.76 (real match reused read-only from muse_bulgegaia4xp; headline uses its stored sep<1 arcsec subset; 179221 unique matched at sep<1, of which ap_class present for the tier denominators in the tables). Unique HIGH tiers at sep<1: HIGH-QSO 10 and HIGH-GALAXY 71 real, against shifted-control means 2.5 and 12.0 (+60 arcsec RA / -60 arcsec Dec, same matching and ap_class cache, reported per density stratum and per subfield in the tables). Verdicts over the 81 HIGH sep<1 catalogue candidates: NOT-PIXEL-VETTED-CAP 56, KNOWN-SIMBAD 9, UNKNOWN-OBJECTS 9, PIXEL-FAIL 7. UNKNOWN-OBJECTS rows (9) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. DSC probabilities in the crowded extincted bulge are catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor.'
claim_type: measurement
status: candidate
kind: bulge-gaia-dr4-apclass-dsc
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-gaia-dr4-apclass-dsc-candidates/tiers_stratum.png
  figure_caption: 'Left: HIGH-QSO counts. Right: HIGH-GALAXY counts. Real (dark) vs shifted-control mean (light), per Roman nearest-neighbour density stratum, sep<1 arcsec, unique Gaia sources.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
- Gaia DR4 gaiadr4.gaia_source plus gaiadr4.ap_class via ESA TAP queried 2026-12-13
summary_rows:
- label: 'DSC tiers real vs shifted (sep<1 arcsec)'
  value: 'HIGH-QSO 10 vs 2.5; HIGH-GALAXY 71 vs 12.0'
  dim: 'Unique matched Gaia sources; shifted controls +60 arcsec RA and -60 arcsec Dec, per density stratum and subfield in tables'
- label: 'UNKNOWN-OBJECTS verdict'
  value: '9 UNKNOWN-OBJECTS rows'
  dim: 'HIGH tier plus sep<1 plus outside prior selections plus pixel PASS plus fresh SIMBAD/Skydex gates; no AGN claim beyond DR4 class and gates'
- label: 'Provenance'
  value: 'Real DR4 match and ap_class cache reused read-only from muse_bulgegaia4xp'
  dim: 'That search used ap_class only as a <=0.5 veto inside XP classes and took no DSC tier counts; this entry is the DSC product'
reproduce:
  command: sh findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/run_all.sh
  files:
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/tables.txt
    label: Tier tables per subfield and density stratum real vs shifted, dedupe notes, pixel verdicts, cone disposition, verdicts
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/run_all.sh
    label: Sequential chain canary join controls dedupe pixel cones figs entry
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/RULES.md
    label: Frozen dated rules 2026-12-13 before any DSC tier count
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/taplib.py
    label: Sequential ESA TAP client generic UA
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/aplib.py
    label: Subfield stratum and frozen tier definitions
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/00_canary.py
    label: TAP must-return canaries before any join
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/01_join.py
    label: Real DSC join on reused read-only DR4 match
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/02_controls.py
    label: Shifted-position controls re-match with same propagation
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/03_dedupe.py
    label: Prior-selection dedupe at 2 arcsec
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/04_pixel.py
    label: L2 F213 pixel vetting of ranked capped finalists
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/05_cones.py
    label: Fresh SIMBAD and Skydex cones for pixel pass finalists
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/06_figs_entry.py
    label: Figures verdicts and tables bundle
  - path: findings/code/roman-bulge-gaia-dr4-apclass-dsc-candidates/07_entry.py
    label: This entry generator
  data_inputs: Roman 1054 tile-master sample read only via muse_bulgegaia4xp caches; Gaia DR4 via ESA TAP and cached cone-tile survey queried 2026-12-13; Roman L2 F213 public bucket
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1054 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 ap_class DSC probabilities for Roman bulge (1054) sources

## Claim
A dated frozen rule (2026-12-13, before any ap_class tier count for program 1054) defined DSC tiers on gaiadr4.ap_class combmod probabilities (HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright Roman 1054 sample (ref_F213 15-19, nn_d>=2 arcsec; 743979 rows) matched to Gaia DR4 by proper-motion propagation to epoch 2026.76 (real match reused read-only from muse_bulgegaia4xp; headline uses its stored sep<1 arcsec subset; 179221 unique matched at sep<1, of which ap_class present for the tier denominators in the tables). Unique HIGH tiers at sep<1: HIGH-QSO 10 and HIGH-GALAXY 71 real, against shifted-control means 2.5 and 12.0 (+60 arcsec RA / -60 arcsec Dec, same matching and ap_class cache, reported per density stratum and per subfield in the tables). Verdicts over the 81 HIGH sep<1 catalogue candidates: NOT-PIXEL-VETTED-CAP 56, KNOWN-SIMBAD 9, UNKNOWN-OBJECTS 9, PIXEL-FAIL 7. UNKNOWN-OBJECTS rows (9) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. DSC probabilities in the crowded extincted bulge are catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor.

## Method
Frozen rules in RULES.md (dated 2026-12-13, before any DSC tier count).
Roman parent: 743979 rows ref_F213 15-19, nn_d>=2 arcsec from bulge2 tile
masters (read-only cache via muse_bulgegaia4xp). Real Gaia DR4 match
reused read-only (proper motion propagated ref_epoch 2017.5 to Roman
epoch 2026.76, stored separations; headline subset sep<1 arcsec).
ap_class combmod probabilities joined from the sibling read-only cache
(497172 rows fetched by muse_bulgegaia4xp for its real+shifted union);
own TAP canary PASS before the join (ap_class by-id row plus bulge cone).
Crowding is severe in 1054: all tier counts are reported per Roman
nearest-neighbour density stratum (nn 2-3, 3-5, 5+ arcsec) and per
subfield (the six 1054 pointings), real against two shifted controls
(+60 arcsec RA, -60 arcsec Dec) re-matched and re-joined identically.
Prior-selection dedupe at 2 arcsec against the muse_bulgegaia4xp XP
claimed/overlap lists, bulge2 known variables, and muse_gaiadr4bulgepm
tier-1 lists (bulgenew tables had no ra/dec table on disk: recorded
NOT_CHECKED-STRUCTURE). Pixel vetting (cap 15 per HIGH tier, ranked as
frozen) on L2 F213 stamps: growth, centroid offset, bright-star growth
reference, neighbour/wedge tests. Fresh SIMBAD TAP cones (30 arcsec
query, 10 arcsec identity radius, Harvard mirror, 3C 273 canary in the
same run) and Skydex match.py cones (2 arcsec) for pixel-pass finalists.
NED not checked. No AGN claim beyond the DR4 DSC class plus the frozen
gates is made anywhere in this entry.

## UNKNOWN-OBJECTS table
- 4060692536740713344 ra=265.84848 dec=-27.47918 HIGH-GALAXY pq=0.000 pg=1.000 ps=0.000 sep=0.03as G=20.71 F213=17.78 subfield F1 nn2-3 pixel growth=1.45 (star 1.65) offset=0.04as SIMBAD nearest 13.9as
- 4055970649678205312 ra=267.42384 dec=-30.65332 HIGH-GALAXY pq=0.000 pg=1.000 ps=0.000 sep=0.01as G=20.72 F213=17.07 subfield F2 nn2-3 pixel growth=1.64 (star 1.63) offset=0.03as SIMBAD nearest 22.4as
- 4056419113056866048 ra=267.81106 dec=-29.94940 HIGH-QSO pq=1.000 pg=0.000 ps=0.000 sep=0.01as G=20.56 F213=17.17 subfield F3 nn2-3 pixel growth=2.05 (star 1.84) offset=0.02as SIMBAD nearest 12.6as
- 4057350124536917760 ra=267.96211 dec=-28.82288 HIGH-GALAXY pq=0.000 pg=1.000 ps=0.000 sep=0.01as G=20.54 F213=18.53 subfield F5 nn2-3 pixel growth=1.54 (star 2.50) offset=0.03as SIMBAD nearest 18.2as
- 4057453134997537280 ra=267.91033 dec=-28.26810 HIGH-GALAXY pq=0.000 pg=1.000 ps=0.000 sep=0.01as G=20.61 F213=18.26 subfield F6 nn2-3 pixel growth=1.48 (star 1.66) offset=0.01as SIMBAD nearest 13.1as
- 4056150931058790912 ra=268.05107 dec=-30.56118 HIGH-GALAXY pq=0.000 pg=1.000 ps=0.000 sep=0.01as G=20.73 F213=18.61 subfield F2 nn2-3 pixel growth=1.75 (star 1.58) offset=0.03as SIMBAD nearest 11.0as
- 4057369228545484032 ra=268.47206 dec=-28.58245 HIGH-QSO pq=1.000 pg=0.000 ps=0.000 sep=0.04as G=20.13 F213=16.82 subfield F6 nn2-3 pixel growth=1.60 (star 1.94) offset=0.01as SIMBAD nearest 14.1as
- 4060060283240498176 ra=264.74066 dec=-29.13566 HIGH-QSO pq=0.996 pg=0.000 ps=0.004 sep=0.05as G=21.13 F213=16.15 subfield F1 nn2-3 pixel growth=1.62 (star 1.66) offset=0.04as SIMBAD nearest 14.6as
- 4062628673643039232 ra=268.96523 dec=-28.47889 HIGH-QSO pq=1.000 pg=0.000 ps=0.000 sep=0.06as G=20.71 F213=18.05 subfield F6 nn2-3 pixel growth=1.59 (star 1.59) offset=0.02as SIMBAD nearest 10.3as

## What was not checked
qso_candidates and galaxy_candidates DR4 tables were not used (ap_class
product only). Per-source Roman sharpness/extendedness is unavailable in
the tile master (nn_d proxy). Pixel cap 30 as frozen; remaining eligible
sources are catalogue-level verdicts. DSC combmod classes in the crowded
extincted bulge are expected to misclassify stars and blends; the shifted
controls measure the chance floor and validate no single class.
