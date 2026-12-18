---
id: roman-ecliptic-1020-1083-wide-cpm-pairs
name: 'Wide common-proper-motion pairs in the Roman ecliptic fields 1020/1083 from Gaia DR4: no dual-control stratum excess, 30 ranked pairs unresolved'
batch_count: 30
short_description: 'Gaia DR4 wide CPM pairs in Roman ecliptic 1020/1083: no density stratum beats both displaced and PM-scramble controls'
claim: 'Among Gaia DR4 sources in the cached ecliptic cones (21 subfields: 19 program-1020 stares plus 1083 Orion and the 1083 303 stare) with G <= 21.5, visibility_periods_used >= 8, total proper motion >= 5 mas/yr and PM S/N >= 5, matched within 1.0 arcsec to Roman ecliptic samples (pool 47415 stars), 38149 pairs pass frozen gates (10-200 arcsec, PM difference <= max(2.5 sigma, 1.5) and <= 3.0 mas/yr), of which Tier A (both parallaxes S/N >= 3 and consistent) is 1774 versus 1254.0+-22.7 for 20 per-star displaced catalogues and 3029.2+-55.2 for 20 within-subfield-and-stratum PM scrambles. No density stratum reaches z >= 3 against both controls for Tier A, so by the frozen U1 rule no pair is promoted: U1 = 0. Pixel stamps were not triggered. The headline UNKNOWN-OBJECTS table lists the ranked Tier A subset (minimum parallax S/N >= 5, unique components, 30 pairs). No bound-orbit claim is made for any pair.'
claim_type: null-result
status: candidate
kind: wide-cpm-pair-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 and 1083 (ecliptic stares), public products via STScI; Gaia DR4 cached cone tables (muse_gaiadr4ecliptic) read-only; Roman ecliptic samples from muse_gaiadr4ecliptic; SIMBAD via Harvard TAP'
reproduce:
  command: "sh findings/code/roman-ecliptic-1020-1083-wide-cpm-pairs/run_all.sh"
  files:
    - path: findings/code/roman-ecliptic-1020-1083-wide-cpm-pairs/run_all.sh
      label: "Gated pipeline (1 worker, wait load>=40, never >=48): cache check + Proxima canary (00), pool + density strata (01), planted test + frozen pair gates with C1 displaced and C2 PM-scramble controls per stratum (02), ranking (03), SIMBAD/Skydex and pixel-trigger decision (04), pixel stamps only if triggered (05, 05b), figures (06), this entry (07), tables bundle (08)"
    - path: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/tables.txt
      label: "Cache check, pool statistics, planted-test result, real vs C1/C2 counts per density stratum and tier with z-scores, per-seed control counts, the headline UNKNOWN-OBJECTS table (full columns), SIMBAD cone results with control, Skydex matches, pixel log or not-triggered statement"
    - path: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/counts_real_vs_controls.png
      label: "Tier A real vs C1/C2 control means per density stratum (D1 low to D5 high)"
    - path: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/footprint_headline.png
      label: "Pool footprint across all ecliptic subfields, with headline pair midpoints"
    - path: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/sep_vs_dmu.png
      label: "Tier A pairs and headline pairs in separation vs PM-difference space"
  data_inputs: "Cached Gaia DR4 cones work/muse_gaiadr4ecliptic/gaia/dr4_<subfield>.csv (21 subfields, read-only; per-subfield row counts verified against that agent summary in tables.txt; columns include source_id, PMs, parallaxes, G/BP/RP, RUWE, visibility_periods_used, ref_epoch); Roman ecliptic samples work/muse_gaiadr4ecliptic/roman/sample_<subfield>.parquet (read-only); SIMBAD Harvard TAP (must-return control, see tables.txt); Skydex local index via code/skydex/match.py; Roman L2 range-read stamps only if the frozen pixel trigger fired. Frozen rules 2026-12-14 before any pair matching."
discovered_date: '2026-12-14'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/counts_real_vs_controls.png
      caption: 'Tier A pair counts per density stratum (N300 quintiles, edges 3/58/94/121/167/339): real (dark) vs 20 displaced catalogues C1 and 20 PM scrambles C2 (means, 1 sd bars). U1 requires z >= 3 on both controls.'
    - src: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/footprint_headline.png
      caption: 'The 47415-star pool across the 21 ecliptic subfields (1020 stares, 1083 Orion, 1083 303; gaps are unobserved sky) with headline midpoints in red.'
    - src: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/sep_vs_dmu.png
      caption: 'All Tier A pairs (grey) and the ranked headline pairs (red crosses) in separation vs proper-motion-difference space under the frozen gates.'
  figure: findings/assets/roman-ecliptic-1020-1083-wide-cpm-pairs/counts_real_vs_controls.png
  figure_caption: 'Real vs displaced and PM-scrambled Tier A counts per ecliptic density stratum D1-D5; no stratum is promoted unless z >= 3 on both controls.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1020 and 1083 (ecliptic stares)
- Gaia DR4 gaiadr4.gaia_source (cached cones via muse_gaiadr4ecliptic)
- Prior wide-pair searches: muse_deepwidebin PR1350 (1049/1062/1084), muse_bulgewidebin (1054), muse_1061widebin (1061), muse_1007widebin (1007), muse_1026widebin (1026, local), muse_lmcwidebin (1018), muse_kepwide4 (1087); disjoint by footprint
summary_rows:
- label: pool and frozen-gate counts
  value: 'Pool 47415 stars in 21 subfields; pairs passing gates 38149 (Tier A 1774, Tier B 14902, Tier C 21473, refuted 1165)'
  dim: 'Tier A vs C1 displaced 1254.0+-22.7 (z=12.36) and C2 PM-scramble 3029.2+-55.2 (z=-16.10).'
- label: headline candidates
  value: '30 ranked Tier A pairs (min parallax S/N >= 5, unique components); U1 = 0, rest U2'
  dim: 'U1 requires a stratum with z >= 3 on both controls plus SIMBAD/Skydex clean and pixel PASS; see per-stratum counts in the body.'
- label: controls and pixel trigger
  value: 'Planted test: unit test dec100=100.000 ra100=100.000 arcsec (tol 0.5); planted 102 pairs at 15/50/150 arcsec across subfields [s1020_p04, s1020_p06, 1083_orion, 1083_303, s1020_p18, s1020_p00]; recovered 102; sep within 0.5arcsec 102'
  dim: 'Pixel trigger: NOT_TRIGGERED U1_provisional=0.'
---
# Wide common-proper-motion pairs in the Roman ecliptic fields (1020/1083) from Gaia DR4

## Evidence

Frozen rules (RULES.md, 2026-12-14, before any pair matching in these fields)
reuse the cached Gaia DR4 cone tiles of muse_gaiadr4ecliptic read-only
(0.5-deg tiles, sequential TAP with timeout/retry discipline, canaries passed
by that agent; this agent re-verified per-subfield row counts (21/21 exact)
and ran its own Proxima must-return canary, both recorded in tables.txt.
Its own Proxima must-return canary returned the ESA endpoint temporarily-unavailable page on every attempt during this run and is recorded as UNAVAILABLE in tables.txt; no new Gaia query is depended on (cached cones only), the cache counts re-verified 21/21, and the sibling canaries C1-C4 passed on this same cache. The pool is DR4
sources with G <= 21.5, visibility_periods_used >= 8, total PM >= 5 mas/yr
and PM S/N >= 5, propagated from each row ref_epoch to its subfield Roman
epoch and matched within 1.0 arcsec, one-to-one, to the sibling Roman
ecliptic samples (snmax >= 10; nn >= 0.5 arcsec where nn is finite).
Pool: 47415 stars. Density strata D1-D5 are quintiles of N300
(neighbours within 300 arcsec, same subfield; edges 3, 58,
94, 121, 167, 339), frozen before pairing.
Pair gates: separation 10-200 arcsec and PM difference
<= max(2.5 sigma_vec, 1.5 mas/yr) and <= 3.0 mas/yr (the strict bulgewidebin
cap, adopted because several ecliptic subfields sit on concentrated galactic
PM distributions). Parallax tiers: A both S/N >= 3 and consistent; B at least
one S/N >= 3 without contradiction; C neither; REFUTED both S/N >= 3 and
inconsistent beyond 3 sigma (excluded from candidates, counted).
Controls at identical gates, per stratum: C1 twenty per-star displaced
catalogues (300-600 arcsec) and C2 twenty PM scrambles within
subfield-by-stratum cells. z = (real - mean) / sqrt(var + mean).
U1 requires z >= 3 on BOTH controls for Tier A in the pair stratum, plus
SIMBAD/Skydex clean at the midpoint and pixel PASS; pixel stamps run only
when that trigger fires (here: NOT_TRIGGERED U1_provisional=0).

Tier A D1: real 203 vs C1 displaced 246.7+-20.0 (z=-1.71) vs C2 PM-scramble 253.7+-16.7 (z=-2.20).
Tier A D2: real 242 vs C1 displaced 212.7+-14.7 (z=1.42) vs C2 PM-scramble 374.1+-15.3 (z=-5.35).
Tier A D3: real 288 vs C1 displaced 221.8+-16.4 (z=2.99) vs C2 PM-scramble 474.1+-26.8 (z=-5.39).
Tier A D4: real 357 vs C1 displaced 235.2+-20.5 (z=4.75) vs C2 PM-scramble 681.0+-36.2 (z=-7.26).
Tier A D5: real 684 vs C1 displaced 337.6+-21.1 (z=12.37) vs C2 PM-scramble 1246.5+-42.9 (z=-10.12).

Totals: Tier A real 1774 vs C1 1254.0+-22.7
(z=12.36) and C2 3029.2+-55.2 (z=-16.10).
Planted test (before real counting): unit test dec100=100.000 ra100=100.000 arcsec (tol 0.5); planted 102 pairs at 15/50/150 arcsec across subfields [s1020_p04, s1020_p06, 1083_orion, 1083_303, s1020_p18, s1020_p00]; recovered 102; sep within 0.5arcsec 102

## Headline UNKNOWN-OBJECTS table (ranked Tier A, min parallax S/N >= 5, unique components)

| rank | subfields | stratum | U | sep arcsec | dmu mas/yr | PM c1/c2 mas/yr | parallax c1/c2 mas | min SNR | G c1/c2 | Roman AB c1/c2 (filt) | match arcsec c1/c2 | pixel | SIMBAD midpoint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s1020_p05/s1020_p05 | D2 | U2 | 94.5 | 0.065 | 34.65,17.35 / 34.67,17.29 | 3.754+-0.005 / 3.755+-0.007 | 557.2 | 12.4/13.3 | 12.6/13.3 (f184/f213) | 0.04/0.02 | not triggered | "TYC 3045-767-1","*",228.40538649786,39.46542997883001 |
| 2 | s1020_p03/s1020_p03 | D1 | U2 | 79.7 | 0.087 | -37.61,-21.19 / -37.53,-21.14 | 2.624+-0.008 / 2.595+-0.010 | 266.5 | 12.2/13.1 | 16.3/13.0 (f106/f213) | 0.10/0.01 | not triggered | "2MASS J10230289+1907160","*",155.76202455148,19.12108235338 |
| 3 | s1020_p17/s1020_p17 | D2 | U2 | 31.4 | 0.136 | -12.15,-8.31 / -12.17,-8.45 | 3.021+-0.011 / 3.021+-0.013 | 227.4 | 13.9/14.2 | 13.8/13.9 (f213/f213) | 0.01/0.01 | not triggered | no rows within 16arcsec |
| 4 | s1020_p06/s1020_p06 | D5 | U2 | 31.3 | 0.098 | -7.27,-15.28 / -7.18,-15.25 | 1.834+-0.009 / 1.831+-0.007 | 203.7 | 13.3/12.4 | 13.4/12.9 (f184/f213) | 0.00/0.01 | not triggered | no rows within 16arcsec |
| 5 | s1020_p00/s1020_p00 | D4 | U2 | 12.5 | 0.051 | -1.45,-18.73 / -1.40,-18.74 | 2.056+-0.014 / 2.040+-0.011 | 149.8 | 14.3/13.9 | 14.3/15.4 (f213/f213) | 0.02/0.03 | not triggered | no rows within 6arcsec |
| 6 | s1020_p06/s1020_p06 | D5 | U2 | 34.0 | 0.137 | 40.19,-57.99 / 40.25,-57.87 | 5.915+-0.049 / 5.950+-0.007 | 121.5 | 17.0/12.1 | 15.0/15.8 (f184/f184) | 0.01/0.42 | not triggered | no rows within 17arcsec |
| 7 | s1020_p15/s1020_p15 | D3 | U2 | 18.4 | 0.011 | 27.90,-7.07 / 27.88,-7.07 | 4.904+-0.040 / 4.917+-0.008 | 121.1 | 16.5/10.5 | 14.8/15.6 (f213/f158) | 0.01/0.51 | not triggered | "CD-34 15183","*",325.25170802067,-34.3524091005 |
| 8 | s1020_p04/s1020_p04 | D1 | U2 | 12.7 | 0.050 | -11.73,1.99 / -11.78,1.98 | 1.136+-0.013 / 1.161+-0.011 | 87.7 | 13.9/13.5 | 14.3/14.2 (f184/f213) | 0.01/0.00 | not triggered | no rows within 6arcsec |
| 9 | s1020_p08/s1020_p08 | D2 | U2 | 11.9 | 0.098 | -129.46,5.36 / -129.52,5.43 | 2.074+-0.010 / 2.099+-0.026 | 81.8 | 14.3/16.3 | 14.4/15.7 (f184/f213) | 0.00/0.00 | not triggered | no rows within 6arcsec |
| 10 | 1083_orion/1083_orion | D2 | U2 | 43.7 | 0.199 | -3.20,-28.16 / -3.39,-28.20 | 5.803+-0.089 / 5.737+-0.040 | 65.5 | 18.0/16.3 | 16.0/14.6 (f213/f213) | 0.01/0.01 | not triggered | no rows within 22arcsec |
| 11 | s1020_p14/s1020_p14 | D3 | U2 | 14.4 | 0.240 | 7.38,-52.49 / 7.32,-52.73 | 5.223+-0.092 / 5.318+-0.017 | 56.9 | 18.0/14.9 | 16.2/13.7 (f213/f213) | 0.00/0.00 | not triggered | no rows within 7arcsec |
| 12 | s1020_p11/s1020_p11 | D4 | U2 | 10.3 | 0.263 | 7.08,-5.06 / 7.26,-4.86 | 0.964+-0.015 / 0.979+-0.018 | 55.3 | 14.5/14.8 | 14.8/15.1 (f213/f213) | 0.00/0.00 | not triggered | no rows within 5arcsec |
| 13 | s1020_p05/s1020_p05 | D1 | U2 | 11.2 | 0.999 | 25.83,36.42 / 25.26,35.60 | 7.262+-0.136 / 7.142+-0.006 | 53.3 | 19.0/10.5 | 19.1/16.1 (f062/f184) | 0.01/0.86 | not triggered | "TYC 3045-1513-1","*",229.14960175546997,39.68519566555 |
| 14 | s1020_p04/s1020_p04 | D1 | U2 | 21.5 | 0.150 | -36.72,-59.97 / -36.64,-59.84 | 3.605+-0.084 / 3.576+-0.080 | 43.1 | 17.8/17.6 | 16.2/16.0 (f213/f213) | 0.00/0.00 | not triggered | no rows within 11arcsec |
| 15 | s1020_p04/s1020_p04 | D1 | U2 | 26.4 | 0.070 | -9.55,-3.91 / -9.48,-3.91 | 2.079+-0.008 / 2.000+-0.048 | 42.1 | 12.6/16.8 | 13.3/15.5 (f213/f184) | 0.04/0.01 | not triggered | "Gaia DR3 694093382487159040","*",140.86821463830915,26.889775759800834 |
| 16 | s1020_p00/s1020_p00 | D3 | U2 | 41.0 | 0.121 | -4.34,-32.04 / -4.42,-31.95 | 3.147+-0.045 / 3.123+-0.075 | 41.6 | 16.6/17.6 | 19.3/15.9 (f184/f184) | 0.04/0.05 | not triggered | no rows within 20arcsec |
| 17 | s1020_p13/s1020_p13 | D2 | U2 | 56.1 | 0.061 | 17.09,-4.41 / 17.15,-4.42 | 1.202+-0.024 / 1.189+-0.029 | 40.8 | 15.5/15.8 | 14.8/15.3 (f184/f184) | 0.01/0.01 | not triggered | no rows within 28arcsec |
| 18 | s1020_p16/s1020_p16 | D3 | U2 | 18.5 | 0.276 | -6.08,-70.08 / -5.91,-69.86 | 8.258+-0.225 / 7.903+-0.073 | 36.6 | 19.3/17.5 | 19.4/15.4 (f062/f213) | 0.01/0.01 | not triggered | "GALEX J214303.7-383917","WD*",325.76609103851,-38.65506655743 |
| 19 | s1020_p07/s1020_p07 | D2 | U2 | 12.0 | 0.029 | -5.28,-16.97 / -5.31,-16.97 | 1.000+-0.028 / 1.002+-0.013 | 35.4 | 15.7/13.6 | 15.6/14.1 (f184/f213) | 0.00/0.01 | not triggered | no rows within 6arcsec |
| 20 | s1020_p08/s1020_p08 | D2 | U2 | 178.2 | 0.949 | -1.49,-6.43 / -2.35,-6.84 | 1.001+-0.023 / 1.011+-0.031 | 32.4 | 14.9/16.9 | 14.8/16.3 (f213/f213) | 0.01/0.01 | not triggered | no rows within 60arcsec |
| 21 | s1020_p12/s1020_p12 | D2 | U2 | 164.7 | 1.400 | 1.17,-16.72 / 0.16,-15.75 | 1.588+-0.049 / 1.761+-0.030 | 32.2 | 16.8/16.0 | 15.6/15.3 (f184/f213) | 0.01/0.01 | not triggered | no rows within 60arcsec |
| 22 | s1020_p07/s1020_p07 | D2 | U2 | 104.0 | 1.060 | -1.32,-13.80 / -0.49,-14.46 | 2.140+-0.008 / 2.242+-0.078 | 28.7 | 11.8/17.6 | 12.4/16.0 (f106/f213) | 0.05/0.00 | not triggered | no rows within 52arcsec |
| 23 | s1020_p07/s1020_p07 | D2 | U2 | 16.2 | 0.211 | 31.97,-42.93 / 32.18,-42.91 | 3.224+-0.113 / 3.179+-0.007 | 28.5 | 18.3/12.5 | 16.4/12.6 (f184/f184) | 0.00/0.04 | not triggered | no rows within 8arcsec |
| 24 | 1083_303/1083_303 | D5 | U2 | 185.9 | 0.500 | 3.48,-3.70 / 3.52,-4.20 | 1.078+-0.038 / 1.006+-0.010 | 28.4 | 16.3/13.5 | 15.5/13.0 (f158/f158) | 0.01/0.04 | not triggered | no rows within 60arcsec |
| 25 | 1083_orion/1083_orion | D1 | U2 | 181.7 | 1.345 | -1.65,-6.35 / -1.03,-7.54 | 0.921+-0.024 / 1.039+-0.037 | 28.2 | 15.7/16.4 | 14.2/15.2 (f213/f213) | 0.01/0.00 | not triggered | "2MASS J05332332-0521531","*",83.34719216111,-5.364720604409999 ; "2MASS J05332233-0521357","*",83.34307965304 |
| 26 | s1020_p02/s1020_p02 | D1 | U2 | 11.6 | 0.259 | -25.98,4.73 / -26.10,4.96 | 1.908+-0.069 / 1.867+-0.013 | 27.8 | 17.4/14.0 | 16.3/14.3 (f213/f213) | 0.00/0.00 | not triggered | no rows within 6arcsec |
| 27 | 1083_orion/1083_orion | D2 | U2 | 177.3 | 1.136 | -0.45,-6.18 / -1.38,-5.54 | 0.957+-0.035 / 0.861+-0.023 | 27.4 | 16.3/15.4 | 15.6/14.7 (f213/f213) | 0.00/0.00 | not triggered | no rows within 60arcsec |
| 28 | s1020_p06/s1020_p06 | D5 | U2 | 11.4 | 0.112 | -6.56,1.63 / -6.66,1.69 | 1.543+-0.058 / 1.445+-0.028 | 26.7 | 17.1/15.7 | 16.1/15.4 (f213/f213) | 0.00/0.00 | not triggered | no rows within 6arcsec |
| 29 | s1020_p08/s1020_p08 | D2 | U2 | 41.9 | 0.024 | -5.06,0.62 / -5.05,0.65 | 0.715+-0.016 / 0.708+-0.027 | 26.6 | 15.6/16.7 | 15.9/16.3 (f213/f184) | 0.00/0.00 | not triggered | no rows within 21arcsec |
| 30 | s1020_p15/s1020_p15 | D1 | U2 | 154.4 | 1.072 | 29.05,-9.34 / 28.02,-9.62 | 1.415+-0.054 / 1.313+-0.015 | 26.2 | 17.1/14.4 | 15.9/14.4 (f158/f213) | 0.00/0.01 | not triggered | no rows within 60arcsec |

U1 below means the frozen dual-control population rule fired for that stratum
and the pair passed SIMBAD/Skydex/pixel checks; U2 means chance-consistent or
unresolved at the frozen controls. U1/U2 is a control label, never a bound
claim: no pair here is claimed bound or physical beyond these gates.

## Checks and limitations

- SIMBAD (Harvard TAP, must-return control in tables.txt): component cones at
  Roman (5 arcsec) and Gaia catalogue (10 arcsec) positions and a midpoint cone
  (radius max(5, sep/2), capped 60 arcsec) for every headline pair; per-cone
  results and failures are in tables.txt (failures are NOT CHECKED, never
  treated as absent).
- Skydex: existing local index via code/skydex/match.py at midpoints and
  components (10 arcsec); matches recorded in tables.txt.
- Pixel stamps: NOT TRIGGERED by the frozen rule (U1 provisional count 0), so no stamp was made; the table pixel column states this per pair.
  The predecessor-exposure latent test is not applicable: every source rests
  on Gaia multi-year astrometry plus multi-epoch Roman catalogue matches, not
  a single Roman date (Roman ndet per component is in tables.txt).
- Not checked: radial velocities; Gaia DR4 NSS membership for components;
  pairs with G > 21.5, PM < 5 mas/yr, PM S/N < 5 or visibility_periods_used < 8;
  subfields whose cached cone failed the count re-verification (none, see
  tables.txt); SIMBAD/Skydex for non-headline pairs.
- Dedup: disjoint by footprint from the deep (PR1350), bulge, 1061, 1007,
  1026, LMC and Kepler wide-pair searches listed in identifiers; the
  dual-control U1 rule and the strict 3 mas/yr cap are adopted from those
  siblings by design, stated in RULES.md.
