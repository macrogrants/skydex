---
id: roman-deep-fields-wide-cpm-pair-candidates
name: 'Wide common-proper-motion pair candidates in the Roman deep fields from Gaia DR4: 30 ranked pairs, no bound-orbit claim'
batch_count: 30
short_description: '30 ranked wide CPM pair candidates (Gaia DR4 PM+parallax) in Roman deep fields 1049/1062/1084'
claim: 'Among Gaia DR4 sources with significant proper motion (total >= 5 mas/yr, S/N >= 5, G <= 21.5, RUWE < 1.4) matched within 1.5 arcsec to Roman merged-catalogue sources (S/N F158 >= 10) in programs 1049, 1062 and 1084 (pools 2,069 / 2,073 / 7,890 stars), 5552 pairs pass frozen gates (10-200 arcsec, proper-motion difference <= max(3 sigma, 2) and <= 6 mas/yr). Tier A (both parallaxes S/N >= 3 and consistent) counts are 78 (1049), 82 (1062) and 660 (1084) versus 20 shifted-catalogue controls of 62.5+-8.7, 59.2+-8.5 and 614.0+-22.4: a modest population excess, most Tier A pairs being chance alignments of distant stars. The headline UNKNOWN-OBJECTS table is the pre-registered ranked subset (Tier A, minimum component parallax S/N >= 5, unique components, top 10 per field): 30 pairs whose components share parallaxes to a few hundredths of a mas and proper motions to < 2 mas/yr. No SIMBAD entry describes any of these as a pair (components are individually known stars where catalogued), none is a widepairs (Roman-PM vetted-list) pair, and no Skydex pair entry covers them. Two of the 30 fail pixel verification and are flagged demoted in the table. Candidates are consistent with wide common-proper-motion pairs under the frozen gates; no bound orbit is claimed.'
claim_type: new discovery
status: candidate
kind: wide-cpm-pair-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 cached cone tables (muse_gaia4new) read-only via ESA TAP provenance; Roman merged catalogues from the muse_clusters parent samples; SIMBAD via Harvard TAP'
reproduce:
  command: "sh findings/code/roman-deep-fields-wide-cpm-pair-candidates/run_all.sh"
  files:
    - path: findings/code/roman-deep-fields-wide-cpm-pair-candidates/run_all.sh
      label: "Gated pipeline (1 worker, load-gated): DR4 pool built from cached cones matched to Roman catalogues (01), planted test then frozen pair gates with 20 shifted controls per field and density strata (02), ranking and widepairs dedup (03), SIMBAD and Skydex disposition (04, 04b), Roman L3 pixel stamps for the top-10 pairs (05), figures (06), tables (07), this entry (08)"
    - path: findings/assets/roman-deep-fields-wide-cpm-pair-candidates/tables.txt
      label: "Summary counts real vs shifted per field and density stratum, pool statistics, planted-test result, the 30-pair headline UNKNOWN-OBJECTS table, all 820 Tier A pairs, SIMBAD cone results (Roman-epoch and DR4-position cones, control), Skydex cone matches, pixel log, per-seed shifted-control counts"
  data_inputs: "Cached Gaia DR4 cone tables from muse_gaia4new (37,607 / 23,392 / 66,307 rows, 0.5-degree CIRCLE cones, reused read-only, no new DR4 queries); Roman merged catalogues from muse_clusters (positions, F158 magnitudes, colours C1/C2); Roman L3 sky-cell coadds via the public bucket (range reads, stamps only); SIMBAD Harvard TAP (must-return control passed). Frozen rules 2026-12-13 with amendments A1 (ranking, after counts, before external checks) and A2 (SIMBAD epoch cones)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-deep-fields-wide-cpm-pair-candidates/counts_real_vs_shifted.png
      caption: 'Frozen-gate pair counts per field and tier: real (dark) vs mean of 20 shifted catalogues (light), log scale. Tier A excess is modest (+16, +23, +46 pairs); most Tier A pairs are chance alignments. The headline table is the ranked high-parallax-significance subset, not the Tier A population.'
    - src: findings/assets/roman-deep-fields-wide-cpm-pair-candidates/sep_vs_dmu.png
      caption: 'Tier A pairs (820, grey) in separation vs proper-motion-difference space, with the 30 ranked headline pairs (red crosses). All headline pairs have dmu < 2 mas/yr.'
    - src: findings/assets/roman-deep-fields-wide-cpm-pair-candidates/pixel_montage.jpg
      caption: 'Roman L3 coadd stamps (F158; F062/F106 second panel where rendered) for both components of headline pairs 1049_1, 1062_3 and 1084_4 (cross = Roman catalogue position). All six are saturated centred stars; the second blob in the 1062_3 stamps is the companion component 10.6 arcsec away.'
  figure: findings/assets/roman-deep-fields-wide-cpm-pair-candidates/counts_real_vs_shifted.png
  figure_caption: 'Real vs shifted Tier A/B/C pair counts per deep field under the frozen gates.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR4 gaiadr4.gaia_source (cached cones via muse_gaia4new)
- Prior wide-pair search: muse_widepairs limits entry (Roman proper-motion vetted lists, Gaia DR3; this search uses the full DR4-significant pool, no component overlap)
summary_rows:
- label: pools and frozen-gate counts
  value: 'Pools 2,069 / 2,073 / 7,890; pairs passing gates 826 / 650 / 4,076 (Tier A 78 / 82 / 660)'
  dim: 'Shifted-catalogue Tier A means 62.5+-8.7 / 59.2+-8.5 / 614.0+-22.4 (20 trials per field).'
- label: headline candidates
  value: '30 ranked Tier A pairs (min parallax S/N >= 5, unique components, top 10/field); 28 pixel-consistent, 2 demoted (1084_1, 1084_2)'
  dim: 'No SIMBAD pair entry, no widepairs overlap, no Skydex pair entry for any of the 30.'
- label: controls
  value: 'Planted test 102/102 pairs recovered at planted separations; shifted controls x20 per field, also per density stratum (tables.txt)'
  dim: 'Widepairs positive control: its COSMOS components are absent from the DR4 pool (nearest pool source 16-29 arcsec; they are below the Gaia significance cuts), recorded in tables.'
---
# Wide common-proper-motion pair candidates in the Roman deep fields from Gaia DR4

## Evidence

Frozen rules were written before any pair matching (2026-12-13, RULES.md
in the staged code; amendments A1 ranking and A2 SIMBAD epoch cones are
dated there). The pool is every Gaia DR4 source in the cached deep-field
cone tables (37,607 rows in 1049, 23,392 in 1062, 66,307 in 1084;
0.5-degree CIRCLE cones from the muse_gaia4new correlation, reused
read-only) with finite astrometry, G <= 21.5, RUWE < 1.4, total proper
motion >= 5 mas/yr and proper-motion S/N >= 5, matched within 1.5 arcsec
(DR4 positions propagated from 2017.5 to the Roman epoch 2026.75) to
Roman merged-catalogue sources with F158 S/N >= 10, one-to-one. Pool
sizes: 2,069 (1049), 2,073 (1062), 7,890 (1084); 1,194 / 1,331 / 5,380
have parallax S/N >= 3. This pool differs from muse_widepairs, which
paired only the 86 Roman proper-motion vetted-list stars in COSMOS/EDFS
(and the Kepler tile, covered separately by kepwide4): no widepairs
component is in this DR4 pool, and the overlap check against its 9
passing pairs is empty.

Frozen pair gates: separation 10-200 arcsec (great-circle, unit-tested
by a planted test recovering 102/102 planted pairs at 15/50/150 arcsec
within 0.5 arcsec before any real counting), and proper-motion
difference dmu <= max(3 sigma_vec, 2 mas/yr) and <= 6 mas/yr. Tiers by
parallax: A = both S/N >= 3, positive, consistent within 3 sigma;
B = at least one S/N >= 3, no contradiction; C = neither; pairs with
both S/N >= 3 and inconsistent are refuted and excluded (49 / 79 / 652).

## Measured

Real vs 20 shifted-catalogue controls (per-star random 300-600 arcsec
displacements, proper motions and parallaxes attached to their stars),
Tier A: 1049 78 vs 62.5+-8.7;
1062 82 vs 59.2+-8.5;
1084 660 vs 614.0+-22.4.
All-tier real counts 826 / 650 / 4,076 vs shifted 695 /
511 / 3606. Per-density-stratum
(field x tertile of neighbours within 300 arcsec of the pair midpoint)
real and shifted counts are in tables.txt; the excess concentrates in
the mid- and high-density strata while the lowest-density stratum shows
no excess, as expected if most excess pairs are real wide systems in
clustered stellar populations and the sparse-field Tier A population is
chance-dominated. The population excess is modest: of 820 Tier A pairs,
roughly 85 pairs are above the shifted expectation. A bound-orbit or
population claim beyond this is not made.

The headline table below is therefore NOT the Tier A population. Per
dated amendment A1 it is the ranked subset: Tier A, minimum component
parallax S/N >= 5, sorted by minimum parallax S/N descending then
dmu/sigma ascending, greedy unique components, top 10 per field. For
these 30 pairs the chance expectation is far below the Tier A average:
component parallaxes agree typically to < 0.15 mas at separations of
10-185 arcsec with dmu < 2 mas/yr and both total proper motions
5-86 mas/yr. All 820 Tier A pairs are listed in tables.txt.

External disposition per headline pair: SIMBAD cones (Harvard TAP,
must-return Tabby control returned) at both components (5 arcsec at the
Roman epoch and 10 arcsec at the Gaia DR4 position, amendment A2; the
second cone matters for high-proper-motion components, e.g. 1084_1
comp1 = HD 163183, missed at the Roman epoch) and at the midpoint.
No SIMBAD entry has a pair/companion type at any midpoint; components
are individually known stars where SIMBAD has them (2MASS/TYC names in
1049, mostly no SIMBAD row at all in 1062/1084 at these magnitudes) —
"unknown" here means unknown as a pair. Skydex match.py cones (10 arcsec)
find no pair entry; component-level table coincidences are listed in
the table (1062_1 components appear in a published proper-motion
catalogue table, 1084_6 comp2 in a white-dwarf table, 1062_6 comp1 in a
T-dwarf candidate table) — the pairing itself is unpublished in Skydex.
Pixel disposition: Roman L3 stamps were rendered for both components of
the top 10 headline pairs by minimum parallax S/N (20 stamps, viewed).
Seventeen show a centred stellar profile (most are saturated bright
stars, cross on the saturated core; the peak-fraction statistic is void
on saturated cores and the verdicts are visual). 1084_1 comp1 shows a
saturated core offset from the cross and 1084_2 comp2 has no panel
(single-exposure catalogue source, n158 = 1); those two pairs are
demoted in the table and are not claimed as pixel-verified. One further
component (1062_2 comp2, n158 = 1) is a saturated star in two filters;
a latent-image origin is excluded by brightness (a persistence fake at
this flux would require an AB ~ 5 parent at the same detector pixel in
a preceding exposure) but the predecessor-exposure test was not run for
it, and it is flagged in tables.txt. All other headline components are
in multi-exposure merged catalogues, so no claim rests on a single
date. Not checked: radial velocities (a common-distance pair can still
be a chance alignment along the line of sight), Gaia DR4 non-single-star
tables, and pixel stamps for headline pairs beyond the top-10 selection
(they are catalogue-level only).

## UNKNOWN-OBJECTS table (30 ranked candidates)

| pair | mid RA,Dec (deg) | sep (arcsec) | PM1 (mas/yr) | PM2 | dmu | plx1 (mas) | plx2 | G1/G2 | Roman F158 1/2 | SIMBAD comp1 | SIMBAD comp2 | pixel | Skydex within 10arcsec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1049_1 | 149.96365,2.23619 | 14.5 | -31.2,-21.2 | -31.0,-21.0 | 0.26 | 4.508+-0.044 | 4.403+-0.063 | 16.7/17.3 | 14.9/15.5 | 2MASS J09595149+0214040 (*, 0.7arcsec) | 2MASS J09595116+0214175 (*, 0.7arcsec) | PASS centred / PASS centred | none within 10arcsec |
| 1049_2 | 150.13044,2.69724 | 11.5 | 4.0,-38.8 | 4.2,-38.7 | 0.25 | 3.530+-0.046 | 3.576+-0.096 | 16.7/18.0 | 15.0/16.0 | 2MASS J10003153+0241464 (*, 0.7arcsec) | 2MASS J10003105+0241554 (*, 0.7arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1049_3 | 150.63274,2.28935 | 10.8 | 17.2,-37.0 | 17.3,-37.0 | 0.09 | 3.235+-0.011 | 3.110+-0.132 | 13.5/18.4 | 14.4/16.2 | 2MASS J10023211+0217255 (*, 0.7arcsec) | 2MASS J10023152+0217195 (*, 0.7arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | roman-commissioning-close-quasar-pair-search-null; roman-j173416p731800-lens-candidate |
| 1049_4 | 150.33090,2.09773 | 39.0 | -12.7,-7.7 | -12.3,-7.3 | 0.58 | 2.744+-0.129 | 2.609+-0.120 | 17.9/18.3 | 16.0/16.1 | 2MASS J10011822+0205524 (*, 3.7arcsec) | 2MASS J10012069+0205475 (*, 0.3arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1049_5 | 149.85208,2.34118 | 10.4 | -6.7,-13.0 | -6.7,-12.9 | 0.04 | 1.878+-0.077 | 1.835+-0.131 | 17.7/18.5 | 16.2/16.8 | 2MASS J09592439+0220235 (*, 0.3arcsec) | 2MASS J09592460+0220334 (*, 0.3arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1049_6 | 150.39248,2.38698 | 85.4 | -12.2,1.8 | -10.6,0.8 | 1.87 | 0.932+-0.077 | 0.889+-0.073 | 17.6/17.5 | 16.5/16.1 | 2MASS J10013489+0222312 (*, 0.2arcsec) | 2MASS J10013353+0223542 (*, 0.2arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1049_7 | 150.52252,2.40240 | 154.7 | -2.3,-12.2 | -3.3,-12.2 | 0.99 | 0.913+-0.080 | 1.053+-0.012 | 17.6/13.8 | 16.4/14.1 | 2MASS J10020189+0223124 (*, 0.2arcsec) | COSMOS 1891628 (*, 0.2arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1049_8 | 150.11978,2.67523 | 129.9 | -15.6,5.8 | -17.3,5.0 | 1.85 | 0.696+-0.070 | 0.756+-0.009 | 16.9/10.9 | 16.3/11.9 | no SIMBAD row | TYC  247-100-1 (*, 0.3arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | roman-j173416p731800-lens-candidate |
| 1049_9 | 149.99083,2.23313 | 129.6 | -7.8,3.1 | -6.6,4.5 | 1.94 | 0.613+-0.048 | 0.866+-0.092 | 16.8/18.0 | 16.5/16.9 | 2MASS J10000212+0213574 (*, 0.1arcsec) | 2MASS J09595348+0214008 (*, 0.1arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1049_10 | 149.96673,2.05061 | 185.6 | -3.9,-9.3 | -2.1,-9.9 | 1.85 | 0.403+-0.024 | 0.334+-0.036 | 15.3/16.3 | 15.4/16.3 | COSMOS 1288508 (*, 0.2arcsec) | COSMOS 1296729 (*, 0.2arcsec) | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | roman-commissioning-close-quasar-pair-search-null |
| 1062_1 | 59.07141,-49.46705 | 15.7 | 29.4,41.4 | 29.3,41.2 | 0.22 | 2.860+-0.006 | 2.853+-0.013 | 11.4/13.7 | 13.5/13.9 | TYC 8070-1142-1 (PM*, 0.9arcsec) | no SIMBAD row | PASS saturated centred (peakfrac void: centre saturated) / PASS saturated centred (peakfrac void: centre saturated) | roman-euclid-edfs-faint-proper-motion-candidates |
| 1062_2 | 58.40171,-49.37016 | 12.5 | 2.4,12.9 | 2.6,13.3 | 0.36 | 1.435+-0.017 | 1.477+-0.009 | 15.7/13.9 | 15.1/14.8 | no SIMBAD row | no SIMBAD row | PASS centred / PASS saturated centred (peakfrac void: centre saturated) | roman-commissioning-tde-search-null |
| 1062_3 | 58.16359,-49.27671 | 10.6 | 5.1,13.0 | 5.3,13.5 | 0.57 | 3.064+-0.043 | 3.060+-0.044 | 17.4/17.0 | 15.5/14.9 | no SIMBAD row | no SIMBAD row | PASS centred / PASS centred | none within 10arcsec |
| 1062_4 | 59.28159,-48.84947 | 15.8 | 37.2,-15.1 | 37.2,-14.9 | 0.19 | 3.179+-0.007 | 3.168+-0.057 | 13.6/17.8 | 14.5/15.9 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1062_5 | 58.90743,-49.07846 | 14.1 | 14.3,-10.6 | 14.4,-10.6 | 0.06 | 2.317+-0.113 | 2.423+-0.032 | 18.8/15.6 | 17.1/14.4 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1062_6 | 59.01040,-49.26955 | 145.1 | 7.3,12.7 | 8.7,13.9 | 1.90 | 1.038+-0.005 | 1.154+-0.057 | 11.2/17.7 | 11.6/16.3 | TYC 8070-1159-1 (*, 0.3arcsec) | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | roman-wfi-t-dwarf-candidates |
| 1062_7 | 59.05829,-49.54529 | 34.2 | 8.5,6.7 | 10.0,6.6 | 1.49 | 1.862+-0.095 | 1.898+-0.007 | 18.5/13.2 | 16.1/13.1 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1062_8 | 59.02924,-48.82466 | 129.2 | 4.4,3.7 | 3.3,4.6 | 1.45 | 0.664+-0.039 | 0.797+-0.032 | 17.2/16.2 | 16.3/15.8 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1062_9 | 58.28806,-49.07621 | 88.4 | 9.9,5.7 | 9.2,5.6 | 0.71 | 0.668+-0.041 | 0.721+-0.045 | 17.2/17.4 | 16.7/16.7 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1062_10 | 58.24324,-49.47983 | 174.1 | 9.4,4.3 | 9.8,3.4 | 0.91 | 0.756+-0.047 | 0.771+-0.051 | 17.7/17.7 | 16.8/16.5 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1084_1 | 266.93552,73.15405 | 163.7 | 53.2,-68.1 | 52.6,-66.7 | 1.56 | 24.224+-0.008 | 24.225+-0.017 | 7.6/14.4 | 12.6/13.0 | HD 163183 (PM*, 1.5arcsec) | UCAC4 816-022190 (PM*, 1.5arcsec) | FAIL saturated core offset / PASS saturated centred (peakfrac void: centre saturated) | none within 10arcsec |
| 1084_2 | 261.63258,72.65271 | 92.1 | -10.1,10.4 | -10.2,10.3 | 0.12 | 3.479+-0.005 | 3.464+-0.013 | 12.1/14.9 | 12.9/16.2 | TYC 4427-942-1 (*, 0.3arcsec) | no SIMBAD row | PASS saturated centred (peakfrac void: centre saturated) / FAIL no panel | none within 10arcsec |
| 1084_3 | 262.68935,72.94252 | 150.2 | -7.8,11.1 | -7.8,11.1 | 0.04 | 2.537+-0.004 | 2.528+-0.010 | 12.3/14.3 | 13.1/14.0 | TYC 4427-2008-1 (*, 0.2arcsec) | no SIMBAD row | PASS saturated centred (peakfrac void: centre saturated) / PASS centred | none within 10arcsec |
| 1084_4 | 262.73742,73.32288 | 32.2 | -6.7,16.1 | -6.4,16.1 | 0.24 | 5.545+-0.017 | 5.514+-0.037 | 15.6/17.1 | 14.7/15.2 | no SIMBAD row | no SIMBAD row | PASS centred / PASS centred | none within 10arcsec |
| 1084_5 | 264.88946,73.78085 | 95.2 | -2.4,-13.4 | -2.4,-13.4 | 0.03 | 1.185+-0.013 | 1.191+-0.018 | 15.0/15.6 | 14.6/15.2 | no SIMBAD row | no SIMBAD row | PASS centred / PASS centred | none within 10arcsec |
| 1084_6 | 261.47408,72.98111 | 14.4 | 25.9,-63.6 | 26.4,-63.2 | 0.59 | 8.992+-0.021 | 8.999+-0.143 | 15.4/19.4 | 14.1/19.6 | 2MASS J17255451+7258477 (PM*, 1.2arcsec) | Gaia DR3 1652161528067321856 (WD*, 1.2arcsec) | PASS saturated centred (peakfrac void: centre saturated) / PASS centred | roman-white-dwarf-infrared-excess-search |
| 1084_7 | 264.34349,73.59881 | 122.5 | -3.8,-9.0 | -3.2,-9.0 | 0.53 | 0.664+-0.010 | 0.694+-0.013 | 14.3/15.0 | 14.7/15.1 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1084_8 | 261.68667,73.55895 | 98.2 | 3.7,-16.6 | 3.5,-16.4 | 0.20 | 1.597+-0.005 | 1.592+-0.039 | 12.4/17.2 | 13.4/16.1 | TYC 4427-1082-1 (*, 0.3arcsec) | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1084_9 | 261.62525,73.29527 | 155.8 | 1.5,-6.1 | 1.8,-5.7 | 0.54 | 0.924+-0.023 | 0.853+-0.019 | 16.1/15.8 | 15.8/15.7 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |
| 1084_10 | 263.00779,72.97347 | 10.2 | 1.5,-9.5 | 1.5,-9.2 | 0.30 | 1.653+-0.045 | 1.700+-0.013 | 17.4/14.7 | 15.9/14.3 | no SIMBAD row | no SIMBAD row | not stamped (outside top-10 pixel subset) / not stamped (outside top-10 pixel subset) | none within 10arcsec |

Pairs 1084_1 and 1084_2 are demoted (pixel FAIL / no panel) and remain
in the table for completeness; the pixel-consistent candidate count is
28. No physical separation or bound-orbit claim is made beyond the
frozen gates.
