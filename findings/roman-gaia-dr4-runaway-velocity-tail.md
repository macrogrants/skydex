---
id: roman-gaia-dr4-runaway-velocity-tail
name: 'Gaia DR4 parallax-supported transverse-velocity tail in Roman deep fields 1049, 1062 and 1084: runaway-speed candidates'
batch_count: 47
short_description: 'DR4 Tier-A vtan>=250 km/s: 63 matched, 62 pixel-pass, 47 claimed (44 new + 3 gaia4pm updates); shifted controls 0'
claim: 'Of 20,374 bright point-like Roman sources in programs 1049/1062/1084, 16,080 have both-ways-nearest Gaia DR4 matches at PM-propagated 2026 positions with a DR4 proper motion; 7,070 of these are distance-supported (Tier A: parallax S/N>=5). 63 Tier A sources have heliocentric transverse velocities vtan = 4.74047*mu*d (d = 1000/parallax) at or above 250 km/s and 6 at or above 400 km/s; none appears in the shifted (+-60 arcsec) controls. After the frozen RUWE gate (62 survive), pixel checks (all 62 PASS) and Skydex-table dedupe (15 flagged), 47 remain: 44 claimed-new runaway-speed candidates (13 of them robust, vtan-2sigma>=250; 4 hypervelocity-leaning >=400 km/s) plus 3 objects already listed by the gaia4pm high-PM search whose velocity tier is new here. Most velocity comes from distance: the tail is dominated by 1-12 kpc halo stars with small proper motions (median Tier A vtan 45-55 km/s), white-dwarf and subdwarf class ambiguities are not excluded by parallax alone, and PM scrambles exceed the real counts (the mu-distance anticorrelation of a parallax-selected sample), so this is a distance-supported heliocentric velocity tail, not an excess over an independence null and not a Galactocentric runaway proof (no radial velocities).'
claim_type: measurement
status: candidate
kind: gaia-dr4-velocity-tail
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI MAST; Gaia DR4 (gaiadr4.gaia_source, ESA TAP, cached cones); pm mover lists PR 532/533/564 read-only for flagging'
reproduce:
  command: "sh findings/code/roman-gaia-dr4-runaway-velocity-tail/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-runaway-velocity-tail/run_all.sh
      label: "Gated pipeline: canary+matching+shifted+scrambles (01), dedupe+traceback (02), pixel stamps (03), final table+figure (04), entry bundle (05)"
    - path: findings/assets/roman-gaia-dr4-runaway-velocity-tail/tables.txt
      label: "All tables: tail counts real vs shifted, scramble summary, 62 headline candidates with errors/flags/pixels, Tier B >=250 list, Tier A 200-250 margin, tracebacks, Skydex matches, canary, frozen rules with amendments"
  data_inputs: "Cached Roman bright point-like samples (work/muse_gaiaorphans sample_{1049,1062,1084}: F158<=20; 3372/2902/14100) read-only; Gaia DR4 gaiadr4.gaia_source cached cone CSVs from the gaia4pm search (md5 in tables.txt) with its Barnard must-return canary re-verified locally; Roman L3 coadds via the public bucket for pixel stamps of the 62 pre-pixel headline objects only. Rules frozen 2026-12-13 before any vtan was computed (tables.txt)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-gaia-dr4-runaway-velocity-tail/stamp-1084-5379.png
      caption: '1084 rid 5379 (vtan 509 km/s, hypervelocity-leaning): centred stellar PSF at the catalogue cross in F158 and F106 L3 coadds.'
    - src: findings/assets/roman-gaia-dr4-runaway-velocity-tail/stamp-1084-2587.png
      caption: '1084 rid 2587 (vtan 428 km/s): centred stellar PSF at the cross in F158/F106.'
    - src: findings/assets/roman-gaia-dr4-runaway-velocity-tail/stamp-1049-104752.png
      caption: '1049 rid 104752 (vtan 346 km/s, robust): centred PSF at the cross in F158.'
  figure: findings/assets/roman-gaia-dr4-runaway-velocity-tail/fig_vtan_tiers.png
  figure_caption: 'Heliocentric vtan distributions of Tier A (parallax S/N>=5, blue) and Tier B weak (S/N 3-5, orange) primary matches per field, log counts. Dashed/dotted lines at 250 and 400 km/s. Tier C (S/N<3) objects carry no velocity and are not plotted.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC); Gaia DR4 gaiadr4.gaia_source ref_epoch 2017.5
- Distinct from PR698 (DR3-era photometric velocity tail of pm lists, Kepler-weighted, zero Gaia confirmations, DR4 explicitly left open) and from the gaia4pm DR4 high-PM/anomaly listing (PM>100 mas/yr in mu-space; no vtan, no distance tiers). This entry is the vtan tail with distance tiers: gaia4pm-listed objects are flagged and only their velocity classification is new.
- Skydex index 732db32d (2026-12-13) matched at 10 arcsec for every headline and Tier B object
summary_rows:
- label: headline result
  value: '63 Tier A >=250 km/s; 47 claimed after pixels+dedupe (44 new, 3 gaia4pm velocity updates)'
  dim: '13 claimed-new are robust (vtan-2sigma>=250); 4 claimed-new >=400 km/s. Shifted controls: 0. Scrambles exceed real (independence null not the right baseline; see Inferred).'
- label: samples and tiers
  value: '20,374 parent; 16,080 primary PM matches; Tier A 7,070 / B 2,034 / C 6,976'
  dim: 'Per field Tier A: 918 (1049), 1,107 (1062), 5,045 (1084). Tier B >=250: 53 objects reported weak, never headline.'
- label: controls
  value: 'Shifted +-60 arcsec: 0 Tier A >=250 in all 12 shifts; PM scrambles (200/field): 61+-6 / 74+-6 / 263+-12 at >=250'
  dim: 'Scrambles permute (pmra,pmdec) among Tier A primaries per field - the real tail is BELOW the independence expectation because mu and distance anticorrelate in a parallax-selected bright sample.'
---

# Gaia DR4 parallax-supported transverse velocities in Roman 1049, 1062 and 1084: the runaway-speed tail

## Evidence

Parent sample: the 20,374 bright point-like Roman sources (F158<=20) of the
gaiaorphans search (1049: 3,372; 1062: 2,902; 1084: 14,100), matched to
`gaiadr4.gaia_source` (ref_epoch 2017.5) after linear propagation to the
field-median Roman epoch (2026.87/2026.76/2026.78), primary radius 1.0 arcsec
AND both-ways nearest: 2,543 + 2,388 + 11,149 = 16,080 primary PM matches
(frame offsets <=0.008 arcsec), plus 565 catalogue-only (2-parameter) matches
excluded from all velocity work. The DR4 cones are the gaia4pm search's cached
ESA TAP cones (20,881 / 36,492 / 51,378 in-box rows; its Barnard must-return
canary - PMtot 10,395 mas/yr row, parallax 547 mas - was re-verified locally
from the cached file before matching; see tables.txt). Distance tiers are
frozen: Tier A parallax S/N>=5 (vtan quoted with propagated error), Tier B
S/N 3-5 (quoted weak, never headline), Tier C S/N<3 or missing (NO velocity;
PM-only statement with d-needed-for-250/400 limits in the tables). Cuts were
frozen 2026-12-13 before any vtan was computed; amendments (an error-units
fix and the pixel-metric operationalisation) are dated in the rules.

## Measured

- Tier A counts: 918 (1049), 1,107 (1062), 5,045 (1084); median vtan
  53 / 55 / 45 km/s, p90 113 / 126 / 101 km/s. Tier A >=250 km/s:
  17 / 18 / 28 = 63; >=400: 1 / 1 / 4 = 6; margin 200-250: 43 further objects.
  Tier B >=250: 53 objects (10 / 20 / 23), listed in tables.txt as weak.
- Shifted controls (+-60 arcsec RA/Dec, identical pipeline): primary PM
  matches fall to 3-33 per shift and Tier A >=250 counts are 0 in all
  12 shifts. The tail objects are real matched counterparts, not chance
  alignments.
- PM scrambles (permute DR4 PM vectors among Tier A primaries within field,
  200 realisations): >=250 counts 61+-6 (1049), 74+-6 (1062), 263+-12 (1084)
  - larger than real. Scrambling destroys the physical mu-distance
  anticorrelation (nearby stars move visibly; distant ones do not), so the
  independence null over-produces the tail; the real tail is the smooth
  halo tail of the distributions in the figure, with no outlier population
  beyond it. This is stated plainly: distance support was gained over PR698
  (which had zero parallax confirmations), but no new population is claimed.
- Gates: 62 of the 63 pass PM S/N>=5 and RUWE<=1.4 (one 1084 object at
  251 km/s has no RUWE and is excluded to the tables). All 62 pass the pixel
  test (centred stellar PSF at the Roman cross in F158 and a second filter
  where a cell exists; peak within 3 px - saturated cores wander; 3 verdicts
  reused from gaia4pm's identical stamps). No object is within 2 arcsec of
  any PR698 candidate (0/62) or pm-list position; 6 are gaia4pm-listed;
  15 match Skydex tables within 2 arcsec (PR532 wide-pair table, PR564
  gaia_recovery, PFAC T-dwarf table, TDE leads) and are flagged known.
- Straight-line tracebacks (approximate, no potential, no radial velocity):
  no headline track passes within 2 degrees of the Galactic centre direction
  in 0-100 Myr; most 10-Myr back-projections exceed 10 degrees (the
  tangent-linear track wraps), so no birth-site or GC-origin claim is made.

## Extreme claimed objects (claimed-new, by vtan; full 62-object table in tables.txt)

- 1084 rid 5379 (264.13850, +72.67711), F158 17.11, Gaia DR4 1651517970167669248: PM (-9.0, 82.8) = 83.3 mas/yr, parallax 0.776+-0.069 mas [1289 pc, S/N 11.2], vtan 509+-45 km/s ROBUST(v-2sig>=250) HYPER>=400, G 18.18, RUWE 1.00, pixel PASS (peak off 0.0 px).
- 1084 rid 2587 (265.03655, +73.09201), F158 17.01, Gaia DR4 1652301960614570368: PM (-7.1, 38.8) = 39.4 mas/yr, parallax 0.437+-0.029 mas [2287 pc, S/N 14.9], vtan 428+-29 km/s ROBUST(v-2sig>=250) HYPER>=400, G 16.75, RUWE 1.01, pixel PASS (peak off 1.0 px).
- 1084 rid 23581 (266.10503, +73.28756), F158 17.42, Gaia DR4 1652404421354731392: PM (-19.1, 15.0) = 24.3 mas/yr, parallax 0.277+-0.036 mas [3605 pc, S/N 7.7], vtan 415+-54 km/s ROBUST(v-2sig>=250) HYPER>=400, G 17.14, RUWE 1.03, pixel PASS (peak off 1.0 px).
- 1084 rid 15389 (261.79354, +72.85941), F158 17.38, Gaia DR4 1651968636792088576: PM (-18.5, 43.2) = 47.0 mas/yr, parallax 0.547+-0.043 mas [1827 pc, S/N 12.9], vtan 407+-32 km/s ROBUST(v-2sig>=250) HYPER>=400, G 17.39, RUWE 1.01, pixel PASS (peak off 1.0 px).
- 1084 rid 20364 (266.95700, +72.81489), F158 17.46, Gaia DR4 1651576248580427136: PM (-12.2, 12.9) = 17.7 mas/yr, parallax 0.241+-0.032 mas [4151 pc, S/N 7.6], vtan 348+-46 km/s ROBUST(v-2sig>=250), G 16.91, RUWE 0.97, pixel PASS (peak off 2.2 px).
- 1049 rid 104752 (150.39132, +2.37671), F158 16.04, Gaia DR4 3836269088049910912: PM (-28.1, -51.4) = 58.6 mas/yr, parallax 0.802+-0.034 mas [1247 pc, S/N 23.6], vtan 346+-15 km/s ROBUST(v-2sig>=250), G 16.16, RUWE 1.04, pixel PASS (peak off 0.0 px).
- 1084 rid 8061 (263.74560, +73.39960), F158 17.49, Gaia DR4 1652362738695969792: PM (-12.3, 47.1) = 48.7 mas/yr, parallax 0.678+-0.070 mas [1474 pc, S/N 9.7], vtan 340+-35 km/s ROBUST(v-2sig>=250), G 18.02, RUWE 1.00, pixel PASS (peak off 0.0 px).
- 1084 rid 8302 (263.76878, +73.68263), F158 17.92, Gaia DR4 1652569034564628352: PM (-24.3, 31.4) = 39.7 mas/yr, parallax 0.585+-0.084 mas [1710 pc, S/N 7.0], vtan 322+-46 km/s, G 18.59, RUWE 1.04, pixel PASS (peak off 0.0 px).
- 1084 rid 12745 (262.51942, +73.56646), F158 17.56, Gaia DR4 1652564945755681280: PM (-3.7, 12.6) = 13.1 mas/yr, parallax 0.194+-0.036 mas [5164 pc, S/N 5.3], vtan 321+-60 km/s, G 17.10, RUWE 1.05, pixel PASS (peak off 0.0 px).
- 1084 rid 15414 (261.79967, +72.92164), F158 17.96, Gaia DR4 1651971209477344384: PM (-16.0, -28.3) = 32.5 mas/yr, parallax 0.491+-0.082 mas [2037 pc, S/N 6.0], vtan 313+-53 km/s, G 18.43, RUWE 1.00, pixel PASS (peak off 0.0 px).
- 1084 rid 23704 (266.17545, +73.45254), F158 18.49, Gaia DR4 1652421047171718528: PM (-14.2, 54.9) = 56.7 mas/yr, parallax 0.859+-0.164 mas [1164 pc, S/N 5.2], vtan 313+-60 km/s, G 19.55, RUWE 1.02, pixel PASS (peak off 0.0 px).
- 1084 rid 11944 (262.50744, +72.51427), F158 18.24, Gaia DR4 1652262614417383168: PM (-24.3, 47.2) = 53.1 mas/yr, parallax 0.809+-0.128 mas [1236 pc, S/N 6.3], vtan 311+-49 km/s, G 19.28, RUWE 1.01, pixel PASS (peak off 1.4 px).
- 1049 rid 486236 (150.43836, +2.56857), F158 17.02, Gaia DR4 3836370140040452864: PM (8.5, -20.2) = 22.0 mas/yr, parallax 0.335+-0.046 mas [2985 pc, S/N 7.3], vtan 311+-43 km/s, G 16.68, RUWE 0.98, pixel PASS (peak off 0.0 px).
- 1084 rid 3713 (264.84209, +73.12696), F158 17.12, Gaia DR4 1652314364480117632: PM (-10.6, 19.3) = 22.0 mas/yr, parallax 0.339+-0.027 mas [2947 pc, S/N 12.4], vtan 308+-25 km/s ROBUST(v-2sig>=250), G 16.73, RUWE 1.02, pixel PASS (peak off 0.0 px).

## Velocity-tier updates of gaia4pm-listed objects (not re-claimed as new objects)

- 1049 rid 146843 (150.30903, +2.75576), F158 17.46, Gaia DR4 3836388208967847424: PM (-32.9, -109.5) = 114.3 mas/yr, parallax 0.864+-0.117 mas [1158 pc, S/N 7.4], vtan 627+-85 km/s ROBUST(v-2sig>=250) HYPER>=400, G 18.34, RUWE 0.96, pixel PASS_reused_gaia4pm (peak off 1.0 px). [gaia4pm-listed]
- 1084 rid 3328 (264.80225, +72.72402), F158 14.57, Gaia DR4 1651540136495930880: PM (-147.7, 130.0) = 196.8 mas/yr, parallax 3.359+-0.018 mas [298 pc, S/N 182.0], vtan 278+-2 km/s ROBUST(v-2sig>=250), G 15.50, RUWE 1.01, pixel PASS_reused_gaia4pm (peak off 1.2 px). [gaia4pm-listed]
- 1084 rid 12134 (262.58528, +72.71768), F158 16.60, Gaia DR4 1652280275322859904: PM (-116.0, 192.8) = 225.0 mas/yr, parallax 3.964+-0.063 mas [252 pc, S/N 63.1], vtan 269+-4 km/s ROBUST(v-2sig>=250), G 18.04, RUWE 1.07, pixel PASS_reused_gaia4pm (peak off 0.0 px). [gaia4pm-listed]

## Flagged known (Skydex table match within 2 arcsec; listed, not claimed)

- 1062 rid 12452 (58.32509, -49.52260), F158 14.75, Gaia DR4 4829973268777277184: PM (8.0, 1.9) = 8.2 mas/yr, parallax 0.087+-0.013 mas [11477 pc, S/N 6.8], vtan 446+-65 km/s ROBUST(v-2sig>=250) HYPER>=400, G 15.03, RUWE 1.00, pixel PASS (peak off 1.0 px). [Skydex-table match 1.31 arcsec]
- 1062 rid 201402 (59.56092, -49.49817), F158 16.65, Gaia DR4 4829753675689137152: PM (-3.6, -40.3) = 40.4 mas/yr, parallax 0.521+-0.029 mas [1921 pc, S/N 17.9], vtan 368+-21 km/s ROBUST(v-2sig>=250), G 16.55, RUWE 1.02, pixel PASS (peak off 1.0 px). [Skydex-table match 0.43 arcsec]
- 1084 rid 9761 (263.32848, +73.19248), F158 17.37, Gaia DR4 1652355321288204800: PM (-26.2, 16.5) = 31.0 mas/yr, parallax 0.423+-0.064 mas [2364 pc, S/N 6.6], vtan 347+-53 km/s, G 17.77, RUWE 1.17, pixel PASS (peak off 1.0 px). [Skydex-table match 0.01 arcsec]
- 1049 rid 26749 (150.28945, +1.91219), F158 17.30, Gaia DR4 3836028810399121152: PM (-40.9, -244.3) = 247.7 mas/yr, parallax 3.518+-0.162 mas [284 pc, S/N 21.7], vtan 334+-15 km/s ROBUST(v-2sig>=250), G 18.85, RUWE 0.96, pixel PASS (peak off 1.4 px). [gaia4pm-listed; Skydex-table match 0.00 arcsec]
- 1062 rid 55 (58.68964, -49.39666), F158 18.05, Gaia DR4 4829792772775816064: PM (120.6, -19.1) = 122.1 mas/yr, parallax 1.740+-0.150 mas [575 pc, S/N 11.6], vtan 333+-29 km/s ROBUST(v-2sig>=250), G 19.37, RUWE 0.98, pixel PASS (peak off 0.0 px). [gaia4pm-listed; Skydex-table match 1.32 arcsec]
- 1049 rid 26 (150.08308, +2.17516), F158 18.11, Gaia DR4 3836259188150338816: PM (10.2, -62.0) = 62.8 mas/yr, parallax 0.899+-0.163 mas [1113 pc, S/N 5.5], vtan 331+-60 km/s, G 18.99, RUWE 0.97, pixel PASS (peak off 0.0 px). [Skydex-table match 0.00 arcsec]
- 1062 rid 510927 (59.19068, -49.61281), F158 16.83, Gaia DR4 4829794593841745408: PM (32.7, -179.4) = 182.3 mas/yr, parallax 2.664+-0.074 mas [375 pc, S/N 36.1], vtan 324+-9 km/s ROBUST(v-2sig>=250), G 18.19, RUWE 0.98, pixel PASS (peak off 0.0 px). [gaia4pm-listed; Skydex-table match 1.96 arcsec]
- 1049 rid 21985 (150.15130, +1.97036), F158 16.99, Gaia DR4 3836044508505047168: PM (41.6, -53.8) = 68.0 mas/yr, parallax 1.020+-0.090 mas [980 pc, S/N 11.4], vtan 316+-28 km/s ROBUST(v-2sig>=250), G 17.85, RUWE 1.01, pixel PASS (peak off 1.0 px). [Skydex-table match 0.00 arcsec]
- 1062 rid 169920 (59.11943, -49.26787), F158 17.53, Gaia DR4 4829809093651624192: PM (14.2, -42.3) = 44.6 mas/yr, parallax 0.736+-0.099 mas [1359 pc, S/N 7.4], vtan 288+-39 km/s, G 18.65, RUWE 1.02, pixel PASS (peak off 1.0 px). [Skydex-table match 0.48 arcsec]
- 1062 rid 127725 (58.80694, -49.20586), F158 17.67, Gaia DR4 4829819023616037760: PM (53.8, -56.4) = 77.9 mas/yr, parallax 1.291+-0.110 mas [775 pc, S/N 11.7], vtan 286+-24 km/s, G 18.80, RUWE 0.99, pixel PASS (peak off 1.0 px). [Skydex-table match 0.84 arcsec]
- 1084 rid 9721 (263.28210, +73.13181), F158 18.22, Gaia DR4 1652343188004613888: PM (13.7, -20.0) = 24.2 mas/yr, parallax 0.406+-0.075 mas [2464 pc, S/N 5.4], vtan 283+-52 km/s, G 18.36, RUWE 1.01, pixel PASS (peak off 1.0 px). [Skydex-table match 0.02 arcsec]
- 1049 rid 111561 (150.43424, +2.19027), F158 16.34, Gaia DR4 3836074470196966272: PM (-18.1, -48.8) = 52.0 mas/yr, parallax 0.887+-0.054 mas [1127 pc, S/N 16.3], vtan 278+-17 km/s, G 16.84, RUWE 1.00, pixel PASS (peak off 1.0 px). [Skydex-table match 0.00 arcsec]
- 1062 rid 33379 (58.52769, -49.07497), F158 15.64, Gaia DR4 4830011923482921600: PM (12.3, 5.1) = 13.3 mas/yr, parallax 0.238+-0.020 mas [4202 pc, S/N 11.9], vtan 265+-22 km/s, G 15.82, RUWE 1.01, pixel PASS (peak off 1.4 px). [Skydex-table match 1.36 arcsec]
- 1062 rid 115855 (59.15061, -49.05551), F158 15.68, Gaia DR4 4831324877805269632: PM (43.2, 21.0) = 48.0 mas/yr, parallax 0.866+-0.018 mas [1155 pc, S/N 47.5], vtan 263+-6 km/s ROBUST(v-2sig>=250), G 15.75, RUWE 0.98, pixel PASS (peak off 0.0 px). [Skydex-table match 0.52 arcsec]
- 1062 rid 78721 (58.55734, -49.73636), F158 15.34, Gaia DR4 4829778414700821120: PM (57.7, -46.3) = 74.0 mas/yr, parallax 1.336+-0.018 mas [748 pc, S/N 73.8], vtan 263+-4 km/s ROBUST(v-2sig>=250), G 15.91, RUWE 0.97, pixel PASS (peak off 1.0 px). [Skydex-table match 0.79 arcsec]

## Inferred

The DR4 update of PR698 is this: where PR698's 55 candidates rested on
photometric distances with zero parallax confirmations in fields 1049/1062/
1087, the deep-field bright sample now has 7,070 parallax-supported (Tier A)
velocities, and the >=250 km/s tail is a measured halo tail (median ~50 km/s)
populated mainly by distant (1-12 kpc) halo stars whose modest proper
motions multiply into runaway-range heliocentric velocities. 13 of the 44
claimed-new objects remain >=250 km/s at v-2sigma; the hypervelocity-
leaning four (1084 rids 5379, 2587, 23581, 15389) are 400-509 km/s at
Tier A distances of 1.3-3.6 kpc. Heliocentric transverse velocity alone
does not establish a runaway or hypervelocity origin: the solar reflex
motion (~200 km/s scale) is inside these numbers, radial velocities do not
exist for these faint stars, and white-dwarf/subdwarf class ambiguity can
move individual distances. They are candidates for spectroscopic follow-up,
worded exactly that way.

## Confidence

- High: the matches, tiers and shifted-control zeros (primary match rate
  collapses from ~16,000 to <35 per shift).
- High on the 24 robust (v-2sigma>=250 over all 62) parallax-supported
  velocities as vtan measurements within the stated errors.
- Moderate on runaway interpretation: class (WD/subdwarf/MS) is not measured
  here, parallax inversion at S/N 5-15 carries Lutz-Kelker-type bias at the
  few-10% level for the farthest objects, and no radial velocity exists.

## Left out

- Tier B (53 objects >=250 km/s at parallax S/N 3-5) and Tier C (6,976
  primary matches, incl. the one PM>100 mas/yr object at S/N<3): no velocity
  claim; Tier C carries d-needed limits in the work tables (scripts rebuild).
- Sources present only in gaiadr4.all_source_astrometry (boxes never
  queried by the cone search this reuses): stated limitation.
- Bow-shock imaging (PR698 measured its own targets; not repeated here),
  radial velocities, Galactic-potential traceback, SIMBAD per-object
  checks (Skydex index + pm lists used; SIMBAD not queried).
- Latent-image test: 1049/1062 claimed objects rest on multi-epoch catalogue
  positions (>=14 exposures) so the single-visit test is inapplicable;
  single-visit 1084 claimed objects are >=2.3 arcsec from every program-1084
  latent sky position (pop_sky screen) and coincide with DR4 propagated
  positions to <0.05 arcsec - a detector-fixed latent would not do that.

## Open questions

- Spectroscopy (class, metallicity, radial velocity) for the 13 robust
  claimed-new objects: which survive as Galactocentric runaways?
- Deeper Gaia astrometry for the 53 Tier B objects - do they stay >=250?
- Bow-shock follow-up on the robust subset with the distance now known.

## Reproduce

`run_all.sh` (1 worker, nice/ionice, single-threaded) runs canary + matching
with +-60 arcsec shifted controls and 200 PM scrambles per field (01),
dedupe vs PR698/gaia4pm/pm lists + tracebacks + Skydex match (02), pixel
stamps for the 62 pre-pixel headline objects only (03), final table and
figure (04), and this entry bundle (05). Frozen rules with dated amendments
are in tables.txt.
