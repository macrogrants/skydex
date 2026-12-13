---
id: roman-gaia-dr4-ecliptic-stare-search
name: 'Gaia DR4 x Roman ecliptic-stare fields 1020/1083: DR4-only, variable and high-PM sources matched to Roman'
batch_count: 1458
short_description: 'DR4 x Roman 1020/1083: 85869 primary matches vs ctrl<=1185; 16 unknown candidates survive all gates'
claim: 'Gaia DR4 (ESA TAP gaiadr4.gaia_source and vari tables, queried 2026-12-13 with must-return canaries passed) cross-matched to Roman ecliptic-stare fields on disk: program 1020 (19 ucd master fields) and program 1083 (Orion mosaic master plus a frozen 12-exposure subset sample for the 303-deg stare). Frozen rules were written 2026-12-13 before any Gaia cone (RULES.md in the tables bundle). DR4 sources in the footprint boxes total 247572; primary proper-motion-propagated matches to the Roman quality sample within 1 arcsec number 85869 (per-field real vs 60-arcsec shifted controls in the body). Category A (DR4-only, no DR3 counterpart at source or Roman level) has 2862 matches; category C (PM>100 mas/yr, PM S/N>=5) has 143; category B (DR4 vari_summary, 0.3-arcsec match) has 14817 rows characterized with Roman epoch data, of which the Roman-suggestive subset is tabulated. SSO/moving objects are excluded by tracklet propagation and Roman det-table motion/scatter cuts (sibling gaiadr4sso scope). Headline unknown-object verdicts are in the first body table: 16 object(s) pass every frozen gate (tier match, DR3/Skydex/SIMBAD disposition, motion exclusion, pixel pass where triggered); all other shortlist objects are dispositioned known / artefact-suspect / mover-suspect / unconfirmed / not-claimed with reasons. Classifications quoted are Gaia DR4''s, inherited and stated as such. No external report is made by this search.'
claim_type: measurement
status: candidate
kind: gaia-dr4-ecliptic-stare-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope WFI commissioning programs 1020 and 1083 (public products) and ESA Gaia DR4/DR3 TAP (public)'
  reported_to: not yet
reproduce:
  command: 'sh findings/code/roman-gaia-dr4-ecliptic-stare-search/run_all.sh'
  files:
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/run_all.sh
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/00_audit.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/01_inventory.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/02_cones.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/03_build303.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/04_roman_samples.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/05_match.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/06_vari.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/07_assemble.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/07b_pixels.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/08_disposition.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/09_figs.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/10_entry.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/common.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/code/roman-gaia-dr4-ecliptic-stare-search/pixlib.py
    label: 'Pipeline script (see run_all.sh order); query caches under work gaia/ and vari/ are rebuilt by 02_cones.py and 06_vari.py and are named in the tables-bundle manifest'
  - path: findings/assets/roman-gaia-dr4-ecliptic-stare-search/tables_bundle1.txt
    label: 'Tables bundle part (RULES, stats, planted test, candidates, dispositioned shortlist, pixel results, footprint audit, TAP log tail, query-cache manifest; split at 300KB line boundaries)'
  - path: findings/assets/roman-gaia-dr4-ecliptic-stare-search/tables_bundle2.txt
    label: 'Tables bundle part (RULES, stats, planted test, candidates, dispositioned shortlist, pixel results, footprint audit, TAP log tail, query-cache manifest; split at 300KB line boundaries)'
  - path: findings/assets/roman-gaia-dr4-ecliptic-stare-search/tables_bundle3.txt
    label: 'Tables bundle part (RULES, stats, planted test, candidates, dispositioned shortlist, pixel results, footprint audit, TAP log tail, query-cache manifest; split at 300KB line boundaries)'
  - path: findings/assets/roman-gaia-dr4-ecliptic-stare-search/fig_A_C_scatter.png
    label: 'Figure'
  - path: findings/assets/roman-gaia-dr4-ecliptic-stare-search/fig_footprints_counts.png
    label: 'Figure'
  - path: findings/assets/roman-gaia-dr4-ecliptic-stare-search/fig_pixel_stamps.png
    label: 'Figure'
  data_inputs: 'ESA Gaia DR4 gaiadr4.gaia_source and vari tables plus gaiadr3.gaia_source via TAP (generic client, cached cone/by-id CSVs rebuilt by 02_cones.py and 06_vari.py, manifest in tables_bundle1/2.txt); Roman public L4 catalogues via on-disk ucd/irvar masters and the frozen 1083-303 subset (03_build303.py), L2 stamps via ranged reads (pixlib.py)'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-gaia-dr4-ecliptic-stare-search/fig_footprints_counts.png
  figure_caption: 'Left: Roman 1020/1083 footprints with dispositioned shortlist positions. Right: DR4 primary matches per field vs the maximum 60-arcsec shifted control.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1020 (19 fields) and 1083 (Orion mosaic + 303-deg stare)
- Gaia DR4 gaia_source/vari tables and DR3 gaia_source via ESA TAP, queried 2026-12-13
summary_rows:
- label: 'DR4 primary matches (1 arcsec, PM-propagated)'
  value: '85869'
  dim: 'total DR4 in boxes 247572; shifted-60as control max per field in body table'
- label: 'A: DR4-only Roman matches'
  value: '2862'
  dim: 'no DR3 at source level (2020.0, 1as) and no DR3 at Roman level (1as)'
- label: 'C: high-PM DR4 (PM>100 mas/yr, S/N>=5)'
  value: '143'
  dim: 'Gaia-known by construction unless Skydex/SIMBAD say otherwise; dispositioned per object'
- label: 'B: DR4 vari 0.3-arcsec matches'
  value: '14817'
  dim: 'Roman characterization in vari table; suggestive subset flagged'
- label: 'Unknown candidates passing all gates'
  value: '16'
  dim: 'see first body table; pixel/motion/SIMBAD/Skydex per object'
- label: 'Planted test'
  value: 'PASS'
  dim: '20 synthetic PM rows per field through the matching path'
- label: 'Cuts frozen'
  value: '2026-12-13'
  dim: 'before Gaia cones; amendments dated in RULES'
---

# Gaia DR4 x Roman ecliptic stare (1020/1083): unknown-object verdicts first, then counts and controls

## UNKNOWN-OBJECTS verdict table (headline)

| category | field | gaia_source_id | roman_ra | roman_dec | phot_g | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| A_dr4only | s1020_p07 | 2621418037685581440 | 337 | -8.496 | 20.92 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p07 | 2621233147933111808 | 337.4 | -8.492 | 20.89 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p18 | 6560964867112718080 | 329.1 | -47.95 | 21.1 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p00 | 4413912502548458112 | 229.6 | -3.41 | 20.88 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p07 | 2621388002980561664 | 337.1 | -8.713 | 20.92 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p02 | 3876179878375028736 | 156.5 | 9.87 | 21.02 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p01 | 4426669861088006528 | 240 | 5.904 | 21.13 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p07 | 2621411470680002176 | 336.8 | -8.413 | 20.78 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p07 | 2621414666137694976 | 337.3 | -8.542 | 21.03 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p00 | 4413898140177349376 | 229.4 | -3.625 | 21.07 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p08 | 1703038374921551232 | 247.3 | 74.85 | 21.05 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p07 | 2621223213674399744 | 337.3 | -8.695 | 20.76 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p00 | 6335438470862641792 | 229.2 | -3.616 | 20.99 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p07 | 2621441363654358912 | 337.2 | -8.262 | 21.05 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p02 | 3876149195128620800 | 156.4 | 9.669 | 20.7 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |
| A_dr4only | s1020_p02 | 3876344461521501952 | 156.4 | 9.885 | 20.85 | UNKNOWN-candidate (DR4-only, Roman pixel-verified) |

Verdict counts over the dispositioned shortlist (1458 objects, A/B/C triggers in RULES): {'candidate-not-claimed (DR4 vari Roman-suggestive, pixel not passed)': 768, 'candidate-not-claimed (pixel not checked)': 84, 'UNKNOWN-candidate (DR4-only, Roman pixel-verified)': 16, 'Gaia-known high-PM star, Roman listing (not a new-object claim)': 13, 'artefact/blend-suspect': 7, 'DR4-vari Roman-unconfirmed at stated sensitivity': 3, 'known-match SIMBAD V* V2303 Ori': 2, 'known-match SIMBAD 2MASS J05351086-0435305': 2, 'known-match SIMBAD [DRS2009] 1395': 2, 'known-match SIMBAD 2MASS J05350046-0446447': 2, 'known-match SIMBAD Gaia DR3 6854422385966349184': 2, 'known-match SIMBAD V* V2264 Ori': 2, 'known-match SIMBAD V* V2297 Ori': 1, 'known-match SIMBAD 2MASS J05351754-0525427': 1, 'known-match SIMBAD JW  540': 1, 'known-match SIMBAD MLLA  167A': 1, 'known-match SIMBAD 2MASS J05352433-0526003': 1, 'known-match SIMBAD [H97b] 9285': 1, 'known-match SIMBAD COUP   665': 1, 'known-match SIMBAD 2MASS J05343569-0529520': 1, 'known-match SIMBAD V* V2359 Ori': 1, 'known-match SIMBAD V* V2292 Ori': 1, 'known-match SIMBAD 2MASS J05345590-0521084': 1, 'known-match SIMBAD V* V2145 Ori': 1, 'known-match SIMBAD V* V1494 Ori': 1, 'known-match SIMBAD 2MASS J05353901-0521017': 1, 'known-match SIMBAD NAME V2376 Ori b': 1, 'known-match SIMBAD COUP   782': 1, 'known-match SIMBAD 2MASS J05352812-0518572': 1, 'known-match SIMBAD V* V2326 Ori': 1, 'known-match SIMBAD [H97b] 10623': 1, 'known-match SIMBAD 2MASS J05353437-0526596': 1, 'known-match SIMBAD 2MASS J05352323-0525544': 1, 'known-match SIMBAD JW  570': 1, 'known-match SIMBAD COUP   796': 1, 'known-match SIMBAD COUP   888': 1, 'known-match SIMBAD V* V2395 Ori': 1, 'known-match SIMBAD COUP   980': 1, 'known-match SIMBAD MLLA  157': 1, 'known-match SIMBAD 2MASS J05350904-0520172': 1, 'known-match SIMBAD 2MASS J05345031-0521193': 1, 'known-match SIMBAD V* V2591 Ori': 1, 'known-match SIMBAD V* V2456 Ori B': 1, 'known-match SIMBAD V* V2285 Ori': 1, 'known-match SIMBAD V* V2183 Ori': 1, 'known-match SIMBAD COUP  1348': 1, 'known-match SIMBAD V* V1521 Ori': 1, 'known-match SIMBAD 2MASS J05350116-0529551': 1, 'known-match SIMBAD 2MASS J05353573-0525256': 1, 'known-match SIMBAD TKK   945': 1, 'known-match SIMBAD 2MASS J05350979-0525500': 1, 'known-match SIMBAD V* V2619 Ori': 1, 'known-match SIMBAD V* V2436 Ori': 1, 'known-match SIMBAD COUP  1317': 1, 'known-match SIMBAD COUP   526': 1, 'known-match SIMBAD COUP   954': 1, 'known-match SIMBAD [RRS2008] 049-143': 1, 'known-match SIMBAD V* V2374 Ori': 1, 'known-match SIMBAD 2MASS J05351689-0517029': 1, 'known-match SIMBAD 2MASS J05380923-0540599': 1, 'known-match SIMBAD 2MASS J05352090-0525343': 1, 'known-match SIMBAD 2MASS J05350678-0520190': 1, 'known-match SIMBAD [AD95] 1330': 1, 'known-match SIMBAD 2MASS J05351700-0515443': 1, 'known-match SIMBAD V* V2176 Ori': 1, 'known-match SIMBAD [DRS2009] 2215': 1, 'known-match SIMBAD 2MASS J05354198-0531555': 1, 'known-match SIMBAD 2MASS J05351894-0522187': 1, 'known-match SIMBAD 2MASS J05351163-0522515': 1, 'known-match SIMBAD JW  882': 1, 'known-match SIMBAD 2MASS J05352948-0525372': 1, 'known-match SIMBAD MLLA   55': 1, 'known-match SIMBAD 2MASS J05351820-0524302': 1, 'known-match SIMBAD V* V2456 Ori A': 1, 'known-match SIMBAD 2MASS J05350344-0523327': 1, 'known-match SIMBAD COUP   903': 1, 'known-match SIMBAD 2MASS J05350642-0523153': 1, 'known-match SIMBAD [MRD2012] 1057': 1, 'known-match SIMBAD V* V2570 Ori': 1, 'known-match SIMBAD 2MASS J05352072-0526157': 1, 'known-match SIMBAD TKK   872': 1, 'known-match SIMBAD 2MASS J05351521-0527378': 1, 'known-match SIMBAD 2MASS J05353296-0516401': 1, 'known-match SIMBAD 2MASS J05355408-0528327': 1, 'known-match SIMBAD [MRD2012] 3233': 1, 'known-match SIMBAD COUP   442': 1, 'known-match SIMBAD V* V1545 Ori': 1, 'known-match SIMBAD 2MASS J05351029-0519563': 1, 'known-match SIMBAD 2MASS J05351527-0515481': 1, 'known-match SIMBAD 2MASS J05354605-0517496': 1, 'known-match SIMBAD 2MASS J05353984-0515493': 1, 'known-match SIMBAD 2MASS J05353480-0515312': 1, 'known-match SIMBAD [SEM2016] 726': 1, 'known-match SIMBAD 2MASS J05352321-0528339': 1, 'known-match SIMBAD 2MASS J05351026-0523163': 1, 'known-match SIMBAD 2MASS J05352412-0529149': 1, 'known-match SIMBAD 2MASS J05352398-0525098': 1, 'known-match SIMBAD V* V2430 Ori': 1, 'known-match SIMBAD 2MASS J05351836-0524267': 1, 'known-match SIMBAD 2MASS J05353316-0524050': 1, 'known-match SIMBAD V* V2181 Ori': 1, 'known-match SIMBAD 2MASS J05353712-0524578': 1, 'known-match SIMBAD COUP   913': 1, 'known-match SIMBAD V* V2495 Ori': 1, 'known-match SIMBAD COUP  1201': 1, 'known-match SIMBAD COUP  1106': 1, 'known-match SIMBAD 2MASS J05351527-0520290': 1, 'known-match SIMBAD V* V1281 Ori': 1, 'known-match SIMBAD 2MASS J05360738-0530274': 1, 'known-match SIMBAD 2MASS J05354360-0527246': 1, 'known-match SIMBAD 2MASS J05352502-0524383': 1, 'known-match SIMBAD 2MASS J05352482-0521574': 1, 'known-match SIMBAD 2MASS J05345694-0521219': 1, 'known-match SIMBAD 2MASS J05342535-0543187': 1, 'known-match SIMBAD 2MASS J05352973-0525251': 1, 'known-match SIMBAD V* V2425 Ori': 1, 'known-match SIMBAD V* V1400 Ori': 1, 'known-match SIMBAD V* V428 Ori B': 1, 'known-match SIMBAD 2MASS J05353096-0524020': 1, 'known-match SIMBAD [H97b] 20282': 1, 'known-match SIMBAD V* V2266 Ori': 1, 'known-match SIMBAD 2MASS J05353415-0527271': 1, 'known-match SIMBAD 2MASS J05353157-0527021': 1, 'known-match SIMBAD V* V2383 Ori': 1, 'known-match SIMBAD [DRS2009] 2126': 1, 'known-match SIMBAD COUP  1525': 1, 'known-match SIMBAD 2MASS J05325854-0501030': 1, 'known-match SIMBAD 2MASS J05350416-0522243': 1, 'known-match SIMBAD 2MASS J05350689-0522092': 1, 'known-match SIMBAD V* V1332 Ori': 1, 'known-match SIMBAD 2MASS J05353625-0514300': 1, 'known-match SIMBAD JW  290': 1, 'known-match SIMBAD [AD95] 3374': 1, 'known-match SIMBAD 2MASS J05350644-0522075': 1, 'known-match SIMBAD [HAB84] 13': 1, 'known-match SIMBAD 2MASS J05344295-0523436': 1, 'known-match SIMBAD [DRS2009] 2079': 1, 'known-match SIMBAD 2MASS J05351767-0525106': 1, 'known-match SIMBAD [OW94] 183-405': 1, 'known-match SIMBAD V* V2090 Ori': 1, 'known-match SIMBAD Gaia DR3 3017363960254458112': 1, 'known-match SIMBAD COUP   540': 1, 'known-match SIMBAD V* V2154 Ori': 1, 'known-match SIMBAD [HAB84] 12': 1, 'known-match SIMBAD 2MASS J05352471-0521338': 1, 'known-match SIMBAD 2MASS J05352269-0521412': 1, 'known-match SIMBAD JW  584': 1, 'known-match SIMBAD 2MASS J05351357-0518573': 1, 'known-match SIMBAD 2MASS J05352173-0523486': 1, 'known-match SIMBAD SDSS J092352.85+264959.6': 1, 'known-match SIMBAD ATO J141.2072+26.6147': 1, 'known-match SIMBAD SDSS J092313.42+270255.9': 1, 'known-match SIMBAD 2MASS J09232224+2659456': 1, 'known-match SIMBAD LEDA 1784244': 1, 'known-match SIMBAD SDSS J092346.86+264915.2': 1, 'known-match SIMBAD 2MASS J09224047+2641544': 1, 'known-match SIMBAD 2MASS J05350303-0459597': 1, 'known-match SIMBAD 2MASX J09221732+2706073': 1, 'known-match SIMBAD SDSS J092401.70+264552.9': 1, 'known-match SIMBAD SDSS J092425.83+263644.7': 1, 'known-match SIMBAD LINEAR 6811624': 1, 'known-match SIMBAD SDSS J092354.62+264135.3': 1, 'known-match SIMBAD Gaia DR3 694112276047452032': 1, 'known-match SIMBAD SDSS J092348.36+263948.8': 1, 'known-match SIMBAD LEDA 1794629': 1, 'known-match SIMBAD SDSS J092420.38+264615.5': 1, 'known-match SIMBAD SDSS J102217.91+191822.6': 1, 'known-match SIMBAD CRTS J102308.5+190721': 1, 'known-match SIMBAD 2MASS J10211995+1917402': 1, 'known-match SIMBAD SDSS J102209.69+185543.9': 1, 'known-match SIMBAD HD  89930': 1, 'known-match SIMBAD Gaia DR3 624610260564773888': 1, 'known-match SIMBAD SDSSCGB 25861.3': 1, 'known-match SIMBAD UCAC4 584-044069': 1, 'known-match SIMBAD 2MASX J10221465+1919115': 1, 'known-match SIMBAD FIRST J102140.9+191222': 1, 'known-match SIMBAD NVSS J102111+192705': 1, 'known-match SIMBAD LEDA 1587272': 1, 'known-match SIMBAD 2MASS J10215309+1905442': 1, 'known-match SIMBAD SDSSCGB 41586.1': 1, 'known-match SIMBAD TYC 1423-74-1': 1, 'known-match SIMBAD LEDA 1598697': 1, 'known-match SIMBAD SDSSCGB 25861.4': 1, 'known-match SIMBAD TYC 6918-1820-1': 1, 'known-match SIMBAD WT 823': 1, 'known-match SIMBAD 2MASX J20194340-2947426': 1, 'known-match SIMBAD WISE J201937.44-300813.9': 1, 'known-match SIMBAD LEDA 1002117': 1, 'known-match SIMBAD UCAC4 409-138471': 1, 'known-match SIMBAD SDSS J222652.22-083520.2': 1, 'known-match SIMBAD Ton  13': 1, 'known-match SIMBAD BPS CS 29512-0084': 1, 'known-match SIMBAD SDSS J222701.80-081655.5': 1, 'known-match SIMBAD SDSS J222848.32-082919.3': 1, 'known-match SIMBAD LEDA 1003493': 1, 'known-match SIMBAD LEDA 1002936': 1, 'known-match SIMBAD 2MASX J16253228+7448529': 1, 'known-match SIMBAD ZTF J162623.65+744732.7': 1, 'known-match SIMBAD WISE J163207.26+750303.0': 1, 'known-match SIMBAD SDSS J222906.85-083246.4': 1, 'known-match SIMBAD SDSS J092453.68+263515.1': 1, 'known-match SIMBAD SDSS J092334.18+263810.1': 1, 'known-match SIMBAD TYC 1955-867-1': 1, 'known-match SIMBAD SDSS J092236.64+270042.3': 1, 'known-match SIMBAD BD+75   594': 1, 'known-match SIMBAD TYC 1955-500-1': 1, 'known-match SIMBAD ATO J140.6996+27.2527': 1, 'known-match SIMBAD LEDA 1799637': 1, 'known-match SIMBAD Gaia DR3 6797426692479718400': 1, 'known-match SIMBAD LEDA  101401': 1, 'known-match SIMBAD LEDA 2155433': 1, 'known-match SIMBAD 2MASX J20191990-2952112': 1, 'known-match SIMBAD Gaia DR3 6797389725698964864': 1, 'known-match SIMBAD 2MASX J20175810-2940548': 1, 'known-match SIMBAD Gaia DR3 6797398831029673472': 1, 'known-match SIMBAD 2MASX J20192744-2951332': 1, 'known-match SIMBAD TYC 6918-1583-1': 1, 'known-match SIMBAD LEDA 2149788': 1, 'known-match SIMBAD 2MASS J05345826-0450517': 1, 'known-match SIMBAD V* V1713 Ori': 1, 'known-match SIMBAD V* V1723 Ori': 1, 'known-match SIMBAD V* V1214 Ori': 1, 'known-match SIMBAD Brun 219': 1, 'known-match SIMBAD Gaia DR3 4413901022100161152': 1, 'known-match SIMBAD LCRS B151524.5-033801': 1, 'known-match SIMBAD SDSSCGB 25861.2': 1, 'known-match SIMBAD 2MASX J15170355-0329094': 1, 'known-match SIMBAD 2MASX J15174064-0325515': 1, 'known-match SIMBAD LCRS B151459.7-032320': 1, 'known-match SIMBAD LEDA  121022': 1, 'known-match SIMBAD [SHM2017] J229.49602-03.42786': 1, 'known-match SIMBAD Gaia DR3 6335363738431237376': 1, 'known-match SIMBAD Gaia DR3 4413888412076107136': 1, 'known-match SIMBAD 2MASX J15184516-0334018': 1, 'known-match SIMBAD Gaia DR3 4413880097019379968': 1, 'known-match SIMBAD V* V1042 Ori': 1, 'known-match SIMBAD V* V721 Ori': 1, 'known-match SIMBAD V* V1497 Ori': 1, 'known-match SIMBAD V* V1720 Ori': 1, 'known-match SIMBAD 2MASS J05353363-0503080': 1, 'known-match SIMBAD V* V2523 Ori': 1, 'known-match SIMBAD V* V1018 Ori': 1, 'known-match SIMBAD 2MASS J05360243-0458398': 1, 'known-match SIMBAD V* V1519 Ori': 1, 'known-match SIMBAD Haro 4-334': 1, 'known-match SIMBAD 2MASS J05362001-0451027': 1, 'known-match SIMBAD V* V2017 Ori': 1, 'known-match SIMBAD 2MASS J05355178-0452130': 1, 'known-match SIMBAD 2MASS J05355407-0447424': 1, 'known-match SIMBAD V* V2003 Ori': 1, 'known-match SIMBAD 2MASS J05353750-0447552': 1, 'known-match SIMBAD V* V836 Ori': 1, 'known-match SIMBAD SDSS J155945.55+055949.3': 1, 'known-match SIMBAD SDSSCGB 35507.3': 1, 'known-match SIMBAD SDSSCGB 10516.1': 1, 'known-match SIMBAD 2MASS J16000520+0600189': 1, 'known-match SIMBAD LEDA 3999406': 1, 'known-match SIMBAD LEDA 1375406': 1, 'known-match SIMBAD LEDA 1369997': 1, 'known-match SIMBAD Gaia DR3 4413906798832249856': 1, 'known-match SIMBAD SDSS J102607.72+094619.3': 1, 'known-match SIMBAD LEDA 3465872': 1, 'known-match SIMBAD SDSS J102511.14+100514.1': 1, 'known-match SIMBAD SDSS J102709.81+094521.7': 1, 'known-match SIMBAD SDSS J102624.98+093848.9': 1, 'known-match SIMBAD LEDA 1370088': 1, 'known-match SIMBAD LEDA 1377400': 1, 'known-match SIMBAD LEDA 3535628': 1, 'known-match SIMBAD SDSS J102551.12+100956.1': 1, 'known-match SIMBAD 2MASX J15184676-0339548': 1, 'known-match SIMBAD Gaia DR3 4426747509801751552': 1, 'known-match SIMBAD SDSS J155832.07+061458.5': 1, 'known-match SIMBAD SDSS J155859.20+061553.7': 1, 'known-match SIMBAD UCAC4 480-058579': 1, 'known-match SIMBAD Gaia DR3 4426745448217435520': 1, 'known-match SIMBAD TYC  365-719-1': 1, 'known-match SIMBAD Gaia DR3 4426908764350683648': 1, 'known-match SIMBAD SDSSCGB 35507.2': 1, 'known-match SIMBAD Gaia DR3 4426746723824887680': 1, 'known-match SIMBAD SDSS J155856.93+061954.6': 1, 'known-match SIMBAD SDSS J155905.01+055906.0': 1, 'known-match SIMBAD SDSS J155907.81+060435.5': 1, 'known-match SIMBAD UCAC4 482-057907': 1, 'known-match SIMBAD SDSS J155802.05+061706.4': 1, 'known-match SIMBAD SDSS J155826.33+060738.3': 1, 'known-match SIMBAD Gaia DR3 4426671098041064064': 1, 'known-match SIMBAD LEDA 1297905': 1, 'known-match SIMBAD MLLA   51': 1, 'known-match SIMBAD JW  355': 1, 'known-match SIMBAD V* V2172 Ori': 1, 'known-match SIMBAD Parenago  1508': 1, 'known-match SIMBAD [DRS2009] 2146': 1, 'known-match SIMBAD [DRS2009] 2236': 1, 'known-match SIMBAD JW  483': 1, 'known-match SIMBAD 2MASS J05352321-0521357': 1, 'known-match SIMBAD JW  495': 1, 'known-match SIMBAD V* V1215 Ori': 1, 'known-match SIMBAD JW  247': 1, 'known-match SIMBAD 2MASS J05344387-0512558': 1, 'known-match SIMBAD 2MASS J05344346-0514426': 1, 'known-match SIMBAD 2MASS J05350363-0513103': 1, 'known-match SIMBAD 2MASS J05352606-0508379': 1, 'known-match SIMBAD V* V1471 Ori': 1, 'known-match SIMBAD V* V2168 Ori': 1, 'known-match SIMBAD 2MASS J05323949-0520202': 1, 'known-match SIMBAD V* V2223 Ori': 1, 'known-match SIMBAD COUP   679': 1, 'known-match SIMBAD JW  720': 1, 'known-match SIMBAD 2MASS J05354320-0525162': 1, 'known-match SIMBAD [FW2011] J053513.796-052202.711': 1, 'known-match SIMBAD V* V2482 Ori': 1, 'known-match SIMBAD JW  569': 1, 'known-match SIMBAD V* V2409 Ori': 1, 'known-match SIMBAD 2MASS J05350416-0520156': 1, 'known-match SIMBAD [DRH2012] 131': 1, 'known-match SIMBAD 2MASS J05352411-0521556': 1, 'known-match SIMBAD [AD95]  956': 1, 'known-match SIMBAD [AD95] 1561': 1, 'known-match SIMBAD [AD95]  554': 1, 'known-match SIMBAD 2MASS J05361151-0526457': 1, 'known-match SIMBAD [DRS2009] 2213': 1, 'known-match SIMBAD COUP   934': 1, 'known-match SIMBAD 2MASS J05353501-0526220': 1, 'known-match SIMBAD V* V2163 Ori': 1, 'known-match SIMBAD V* V1524 Ori B': 1, 'known-match SIMBAD V* V2617 Ori': 1, 'known-match SIMBAD V* V2449 Ori': 1, 'known-match SIMBAD JW  741': 1, 'known-match SIMBAD 2MASS J05351336-0522261': 1, 'known-match SIMBAD 2MASS J05340574-0513398': 1, 'known-match SIMBAD 2MASS J05355676-0519579': 1, 'known-match SIMBAD VISION J05353321-0523500': 1, 'known-match SIMBAD 2MASS J05353068-0525111': 1, 'known-match SIMBAD V* V2202 Ori': 1, 'known-match SIMBAD 2MASS J05352005-0525140': 1, 'known-match SIMBAD V* V2289 Ori': 1, 'known-match SIMBAD 2MASS J05354267-0525450': 1, 'known-match SIMBAD 2MASS J05350579-0523160': 1, 'known-match SIMBAD V* V2314 Ori B': 1, 'known-match SIMBAD V* V2524 Ori': 1, 'known-match SIMBAD 2MASS J05353041-0534385': 1, 'known-match SIMBAD 2MASS J05352431-0528441': 1, 'known-match SIMBAD [DRH2012] 416': 1, 'known-match SIMBAD COUP   812': 1, 'known-match SIMBAD 2MASS J05345667-0514524': 1, 'known-match SIMBAD V* V1344 Ori': 1, 'known-match SIMBAD 2MASS J05351286-0515487': 1, 'known-match SIMBAD [H97b] 10760': 1, 'known-match SIMBAD 2MASS J05352512-0522252': 1, 'known-match SIMBAD V* V2234 Ori B': 1, 'known-match SIMBAD V* V2271 Ori A': 1, 'known-match SIMBAD COUP  1000': 1, 'known-match SIMBAD [DRS2009] 2207': 1, 'known-match SIMBAD 2MASS J05351272-0515432': 1, 'known-match SIMBAD 2MASS J05351083-0525569': 1, 'known-match SIMBAD JW 1028': 1, 'known-match SIMBAD 2MASS J05352052-0520522': 1, 'known-match SIMBAD V* V2167 Ori': 1, 'known-match SIMBAD V* V555 Ori': 1, 'known-match SIMBAD V* V2385 Ori': 1, 'known-match SIMBAD 6dFGS gJ211900.1-160911': 1, 'known-match SIMBAD 2MASS J05351577-0524247': 1, 'known-match SIMBAD V* V2102 Ori': 1, 'known-match SIMBAD V* LW Ori': 1, 'known-match SIMBAD 2MASS J05331969-0540122': 1, 'known-match SIMBAD MLLA  773A': 1, 'known-match SIMBAD V* V354 Ori': 1, 'known-match SIMBAD Kiso A-0976  15': 1, 'known-match SIMBAD 2MASS J05345399-0445374': 1, 'known-match SIMBAD V* V2164 Ori': 1, 'known-match SIMBAD Gaia DR3 3017269951996082048': 1, 'known-match SIMBAD V* V2441 Ori': 1, 'known-match SIMBAD V* V2093 Ori': 1, 'known-match SIMBAD V* V409 Ori': 1, 'known-match SIMBAD V* V2004 Ori': 1, 'known-match SIMBAD CRTS J201940.7-295036': 1, 'known-match SIMBAD 2MASX J20194224-2950376': 1, 'known-match SIMBAD V* V2331 Ori': 1, 'known-match SIMBAD UCAC4 825-017823': 1, 'known-match SIMBAD 2MASS J05351516-0523464': 1, 'known-match SIMBAD V* V387 Ori': 1, 'known-match SIMBAD 2MASS J05350468-0446219': 1, 'known-match SIMBAD V* V2547 Ori': 1, 'known-match SIMBAD V* V2703 Ori': 1, 'known-match SIMBAD V* V2516 Ori': 1, 'known-match SIMBAD V* V2038 Ori': 1, 'known-match SIMBAD V* V554 Ori': 1, 'known-match SIMBAD V* V2481 Ori': 1, 'known-match SIMBAD V* V421 Ori': 1, 'known-match SIMBAD V* WY Ori B': 1, 'known-match SIMBAD V* BT Ori': 1, 'known-match SIMBAD V* V2011 Ori': 1, 'known-match SIMBAD V* V2165 Ori': 1, 'known-match SIMBAD V* V1170 Ori B': 1, 'known-match SIMBAD 2MASS J05333661-0548217': 1, 'known-match SIMBAD [R2001] 1925': 1, 'known-match SIMBAD 2MASS J05355730-0602240': 1, 'known-match SIMBAD 2MASS J05350856-0553513': 1, 'known-match SIMBAD 2MASS J05371823-0605323': 1, 'known-match SIMBAD V* V418 Ori': 1, 'known-match SIMBAD 2MASS J05324881-0530543': 1, 'known-match SIMBAD 2MASS J05323512-0537172': 1, 'known-match SIMBAD 2MASS J05315678-0527229': 1, 'known-match SIMBAD 2MASS J05314454-0534060': 1, 'known-match SIMBAD 2MASS J05324252-0505374': 1, 'known-match SIMBAD 2MASS J05331491-0530335': 1, 'known-match SIMBAD ESO-HA 829': 1, 'known-match SIMBAD 2MASS J05321680-0531158': 1, 'known-match SIMBAD V* V1136 Ori': 1, 'known-match SIMBAD WISE J215454.41-480523.9': 1, 'known-match SIMBAD V* V2620 Ori': 1, 'known-match SIMBAD 2MASS J05351884-0522229': 1, 'known-match SIMBAD ATO J302.9151-19.6886': 1, 'known-match SIMBAD Gaia DR3 6866447302260845568': 1, 'known-match SIMBAD Gaia DR3 6866452662380095232': 1, 'known-match SIMBAD ZTF J201229.56-194557.7': 1, 'known-match SIMBAD Gaia DR3 6866472346213179136': 1, 'known-match SIMBAD 2MASS J05344013-0602197': 1, 'known-match SIMBAD Gaia DR3 6866444416042883584': 1, 'known-match SIMBAD Gaia DR3 6854435030350923008': 1, 'known-match SIMBAD LEDA 3094407': 1, 'known-match SIMBAD Gaia DR3 3209381502683027840': 1, 'known-match SIMBAD Brun 179': 1, 'known-match SIMBAD V* V400 Ori A': 1, 'known-match SIMBAD V* V2622 Ori': 1, 'known-match SIMBAD 2MASS J05340133-0545262': 1, 'known-match SIMBAD Gaia DR3 6866366449500643840': 1, 'known-match SIMBAD 2MASS J05355176-0517394': 1, 'known-match SIMBAD [AD95]  282': 1, 'known-match SIMBAD COUP  1064': 1, 'known-match SIMBAD 2MASS J05354166-0526040': 1, 'known-match SIMBAD V* V2471 Ori': 1, 'known-match SIMBAD 2MASS J05350822-0520469': 1, 'known-match SIMBAD 2MASS J05353290-0516301': 1, 'known-match SIMBAD V* V2375 Ori': 1, 'known-match SIMBAD 2MASS J05354138-0519564': 1, 'known-match SIMBAD 2MASS J05350518-0526036': 1, 'known-match SIMBAD COUP   638': 1, 'known-match SIMBAD JW  490': 1, 'known-match SIMBAD 2MASS J05351839-0520203': 1, 'known-match SIMBAD 2MASS J05353761-0519441': 1, 'known-match SIMBAD 2MASS J05363493-0538108': 1, 'known-match SIMBAD V* V2636 Ori': 1, 'known-match SIMBAD COUP   925': 1, 'known-match SIMBAD V* V2207 Ori': 1, 'known-match SIMBAD V* V2224 Ori': 1, 'known-match SIMBAD COUP   841': 1, 'known-match SIMBAD JW  302': 1, 'known-match SIMBAD 2MASS J05351851-0520427': 1, 'known-match SIMBAD V* V2237 Ori B': 1, 'known-match SIMBAD MLLA   10': 1, 'known-match SIMBAD 2MASS J05352618-0525203': 1, 'known-match SIMBAD 2MASS J05345596-0522070': 1, 'known-match SIMBAD JW  285': 1, 'known-match SIMBAD 2MASS J05352633-0517446': 1, 'known-match SIMBAD V* V827 Ori': 1, 'known-match SIMBAD V* V2298 Ori': 1, 'known-match SIMBAD V* V2389 Ori': 1, 'known-match SIMBAD JW  644': 1, 'known-match SIMBAD 2MASS J05352865-0522253': 1, 'known-match SIMBAD V* V1274 Ori A': 1, 'known-match SIMBAD MLLA  878': 1, 'known-match SIMBAD V* V2255 Ori': 1, 'known-match SIMBAD 2MASS J05351189-0520019': 1, 'known-match SIMBAD 2MASS J05350881-0517059': 1, 'known-match SIMBAD [DRS2009] 2374': 1, 'known-match SIMBAD 2MASS J05352012-0526041': 1, 'known-match SIMBAD MLLA   87': 1, 'known-match SIMBAD V* V2274 Ori': 1, 'known-match SIMBAD 2MASS J05352205-0528104': 1, 'known-match SIMBAD 2MASS J05350739-0525481': 1, 'known-match SIMBAD [H97b] 20009': 1, 'known-match SIMBAD COUP   588': 1, 'known-match SIMBAD [AD95] 1078': 1, 'known-match SIMBAD TYC 1955-879-1': 1, 'known-match SIMBAD V* V2342 Ori': 1, 'known-match SIMBAD COUP   774': 1, 'known-match SIMBAD 2MASS J05351162-0519122': 1, 'known-match SIMBAD Gaia DR3 3017360970954300032': 1, 'known-match SIMBAD [H97b] 3105': 1, 'known-match SIMBAD JW  806': 1, 'known-match SIMBAD MLLA   43': 1, 'known-match SIMBAD 2MASS J05352496-0524014': 1, 'known-match SIMBAD 2MASS J05351921-0522506': 1, 'known-match SIMBAD 2MASS J05351671-0522309': 1, 'known-match SIMBAD JW  616': 1, 'known-match SIMBAD COUP   996': 1, 'known-match SIMBAD JW  395': 1, 'known-match SIMBAD TKK   473': 1, 'known-match SIMBAD 2MASS J05354904-0515377': 1, 'known-match SIMBAD 2MASS J05353387-0515543': 1, 'known-match SIMBAD Gaia DR3 3017373340446059648': 1, 'known-match SIMBAD 2MASS J05351624-0528337': 1, 'known-match SIMBAD [MRD2012] 807': 1, 'known-match SIMBAD V* V2578 Ori': 1, 'known-match SIMBAD COUP   912': 1, 'known-match SIMBAD V* V2188 Ori': 1, 'known-match SIMBAD V* V2107 Ori': 1, 'known-match SIMBAD V* V1990 Ori': 1, 'known-match SIMBAD 2MASS J05352054-0524208': 1, 'known-match SIMBAD V* V2132 Ori': 1, 'known-match SIMBAD 2MASS J05351030-0540012': 1, 'known-match SIMBAD COUP  1397': 1, 'known-match SIMBAD COUP   870': 1, 'known-match SIMBAD 2MASS J05353570-0520331': 1, 'known-match SIMBAD 2MASS J05353185-0527105': 1, 'known-match SIMBAD JW  726': 1, 'known-match SIMBAD MLLA  926': 1, 'known-match SIMBAD 2MASS J05352284-0522269': 1, 'known-match SIMBAD 2MASS J05343249-0520299': 1, 'known-match SIMBAD 2MASS J05343594-0515241': 1, 'known-match SIMBAD V* V2511 Ori A': 1, 'known-match SIMBAD V* V495 Ori': 1, 'known-match SIMBAD COUP  1138': 1, 'known-match SIMBAD 2MASS J05350989-0523384': 1, 'known-match SIMBAD V* V1341 Ori': 1, 'known-match SIMBAD 2MASS J05353585-0528035': 1, 'known-match SIMBAD V* V1017 Ori': 1, 'known-match SIMBAD COUP   924': 1, 'known-match SIMBAD V* V1674 Ori': 1, 'known-match SIMBAD 2MASS J05350834-0516204': 1, 'known-match SIMBAD V* V2157 Ori': 1, 'known-match SIMBAD 2MASS J05351133-0514015': 1, 'known-match SIMBAD 2MASS J05355609-0525329': 1, 'known-match SIMBAD [H97b] 10572': 1, 'known-match SIMBAD 2MASS J05355498-0522355': 1, 'known-match SIMBAD COUP  1032': 1, 'known-match SIMBAD 2MASS J05350947-0520588': 1, 'known-match SIMBAD COUP   887': 1, 'known-match SIMBAD ALMA J053516.3122-052221.514': 1, 'known-match SIMBAD TKK  1117': 1, 'known-match SIMBAD [MRD2012] 1307': 1, 'known-match SIMBAD 2MASS J05352149-0523165': 1, 'known-match SIMBAD [OW94] 209-322': 1, 'known-match SIMBAD JW  205': 1, 'known-match SIMBAD 2MASS J05351793-0520494': 1, 'known-match SIMBAD Gaia DR3 3017362551501762560': 1, 'known-match SIMBAD V* V2304 Ori': 1, 'known-match SIMBAD COUP   964': 1, 'known-match SIMBAD COUP   958': 1, 'known-match SIMBAD JW  623': 1, 'known-match SIMBAD V* V2185 Ori': 1, 'known-match SIMBAD 2MASS J05350523-0523230': 1, 'known-match SIMBAD V* V2363 Ori': 1, 'known-match SIMBAD 2MASS J05351501-0521474': 1, 'known-match SIMBAD 2MASS J05350370-0522457': 1, 'known-match SIMBAD 2MASS J05352168-0526525': 1, 'known-match SIMBAD 2MASS J05350772-0521272': 1, 'known-match SIMBAD COUP   740': 1, 'known-match SIMBAD TKK   761': 1, 'known-match SIMBAD V* V2400 Ori': 1, 'known-match SIMBAD V* V2472 Ori': 1, 'known-match SIMBAD 2MASS J05350957-0519426': 1, 'known-match SIMBAD COUP  1148': 1, 'known-match SIMBAD V* V570 Ori': 1, 'known-match SIMBAD V* V2270 Ori': 1, 'known-match SIMBAD V* V2402 Ori': 1, 'known-match SIMBAD V* V2323 Ori': 1, 'known-match SIMBAD MLLA   44': 1, 'known-match SIMBAD V* V2380 Ori': 1, 'known-match SIMBAD 2MASS J05352262-0521373': 1, 'known-match SIMBAD 2MASS J05361987-0513064': 1, 'known-match SIMBAD COUP   987': 1, 'known-match SIMBAD COUP   757': 1, 'known-match SIMBAD V* V1342 Ori': 1, 'known-match SIMBAD JW  766': 1, 'known-match SIMBAD 2MASS J05355393-0528188': 1}.

Candidate-not-claimed rows (pixel not checked/failed or Roman-unconfirmed; not claimed): 852.

## Counts and controls (real vs shifted, frozen gates)

| field | n_gaia | n_match1 | n_match03 | ctrl_max |
| --- | --- | --- | --- | --- |
| s1020_p00 | 9158 | 2901 | 2866 | 197 |
| s1020_p01 | 10598 | 3459 | 3422 | 248 |
| s1020_p02 | 4425 | 1375 | 1351 | 98 |
| s1020_p03 | 4235 | 1401 | 1385 | 92 |
| s1020_p04 | 4463 | 1517 | 1490 | 156 |
| s1020_p05 | 4988 | 1691 | 1666 | 130 |
| s1020_p06 | 19942 | 7757 | 7692 | 867 |
| s1020_p07 | 4961 | 2114 | 2084 | 185 |
| s1020_p08 | 5717 | 2312 | 2288 | 232 |
| s1020_p09 | 12969 | 5141 | 5101 | 253 |
| s1020_p10 | 11948 | 4758 | 4707 | 260 |
| s1020_p11 | 10103 | 3974 | 3938 | 211 |
| s1020_p12 | 9528 | 3584 | 3547 | 196 |
| s1020_p13 | 9022 | 3378 | 3354 | 143 |
| s1020_p14 | 8517 | 3340 | 3305 | 153 |
| s1020_p15 | 7819 | 2990 | 2957 | 136 |
| s1020_p16 | 7685 | 2957 | 2926 | 124 |
| s1020_p17 | 7464 | 2803 | 2780 | 110 |
| s1020_p18 | 7625 | 2798 | 2766 | 129 |
| 1083_orion | 66593 | 19069 | 18593 | 1185 |
| 1083_303 | 19812 | 6550 | 6474 | 790 |

Planted test through the matching path: [{'field': 's1020_p00', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p01', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p02', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p03', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p04', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p05', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p06', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p07', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p08', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p09', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p10', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p11', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p12', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p13', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p14', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p15', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p16', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p17', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': 's1020_p18', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': '1083_orion', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}, {'field': '1083_303', 'planted': 20, 'recovered_rid': 20, 'n_match': 20}].

## Category A — DR4-only sources matched to Roman (top by max(plx,PM) S/N)

| field | gaia_source_id | roman_rid | roman_ra | roman_dec | phot_g | pm_tot | plx_sn | rank_score | sep_arcsec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s1020_p11 | 6836202864116203776 | 152785 | 319.8 | -16.06 | 15.63 | 23.45 | 14.66 | 290.6 | 0.003511 |
| s1020_p07 | 2621418037685581440 | 96757 | 337 | -8.496 | 20.92 | 118.1 | 2.037 | 100.4 | 0.01995 |
| s1020_p07 | 2621233147933111808 | 29852 | 337.4 | -8.492 | 20.89 | 58.45 | 1.582 | 79.9 | 0.007002 |
| s1020_p18 | 6560951329375065731 | 44162 | 329.2 | -48.05 | 21.68 | 3.019 | 33.46 | 33.46 | 0.03007 |
| s1020_p02 | 3876394386221363584 | 120321 | 156.5 | 10.24 | 21.03 | 28.6 | 3.3 | 33.18 | 0.009883 |
| s1020_p18 | 6560964867112718080 | 28725 | 329.1 | -47.95 | 21.1 | 60.6 | -0.6298 | 31.72 | 0.01064 |
| s1020_p00 | 4413912502548458112 | 35423 | 229.6 | -3.41 | 20.88 | 15.51 | 0.665 | 31.13 | 0.008694 |
| s1020_p07 | 2621388002980561664 | 98545 | 337.1 | -8.713 | 20.92 | 44.99 | 2.398 | 31.01 | 0.02483 |
| s1020_p02 | 3876179878375028736 | 47373 | 156.5 | 9.87 | 21.02 | 45.54 | 0.6867 | 29.36 | 0.01358 |
| s1020_p01 | 4426669861088006528 | 29146 | 240 | 5.904 | 21.13 | 50.97 | -2.384 | 28.08 | 0.03121 |
| s1020_p07 | 2621411470680002176 | 84059 | 336.8 | -8.413 | 20.78 | 18.76 | -0.5994 | 27.58 | 0.00829 |
| s1020_p07 | 2621414666137694976 | 122566 | 337.3 | -8.542 | 21.03 | 24.27 | 1.672 | 26.92 | 0.01294 |
| s1020_p00 | 4413898140177349376 | 73903 | 229.4 | -3.625 | 21.07 | 39.8 | -0.3932 | 26.6 | 0.04075 |
| s1020_p08 | 1703038374921551232 | 35931 | 247.3 | 74.85 | 21.05 | 27.22 | 1.438 | 26.26 | 0.01085 |
| s1020_p08 | 1703024459228400896 | 96125 | 246 | 74.84 | 15.21 | 8.977 | 7.527 | 26.2 | 0.01761 |
| s1020_p07 | 2621223213674399744 | 22665 | 337.3 | -8.695 | 20.76 | 22.19 | 0.5342 | 25.94 | 0.008731 |
| s1020_p00 | 6335438470862641792 | 37848 | 229.2 | -3.616 | 20.99 | 19.59 | 0.2336 | 23.76 | 0.019 |
| s1020_p07 | 2621441363654358912 | 9436 | 337.2 | -8.262 | 21.05 | 21.6 | 0.888 | 22.96 | 0.002689 |
| s1020_p02 | 3876149195128620800 | 61632 | 156.4 | 9.669 | 20.7 | 17.84 | 2.562 | 22.93 | 0.01586 |
| s1020_p02 | 3876344461521501952 | 47381 | 156.4 | 9.885 | 20.85 | 21.88 | 0.8097 | 21.4 | 0.01468 |
| s1020_p08 | 1703049163879348864 | 52103 | 246.6 | 74.93 | 21.13 | 30.58 | -0.5574 | 20.89 | 0.008421 |
| s1020_p02 | 3876181630722029056 | 129698 | 156.7 | 9.973 | 20.9 | 25.57 | 1.302 | 20.69 | 0.009751 |
| s1020_p08 | 1703030850138470016 | 59364 | 246.6 | 74.71 | 21.21 | 28.58 | 0.3484 | 19.29 | 0.03048 |
| s1020_p00 | 4414662678715857664 | 43285 | 229.4 | -3.397 | 21.14 | 38.39 | -0.2487 | 19.12 | 0.03875 |
| s1020_p00 | 4413827805793071744 | 117098 | 229.7 | -3.982 | 20.93 | 11.51 | 1.906 | 18.9 | 0.00305 |

## Category C — high-proper-motion DR4 stars with Roman counterparts

| field | gaia_source_id | roman_rid | roman_ra | roman_dec | phot_g | pm_tot | pm_sn | plx_sn | sep_arcsec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| s1020_p12 | 6829415407037576448 | 105938 | 321 | -20.43 | 16.76 | 363 | 1.565e+04 | 96.36 | 0.005446 |
| s1020_p12 | 6829581295853528576 | 66009 | 320.7 | -20.49 | 19.49 | 352.6 | 2291 | 71.73 | 0.01281 |
| s1020_p14 | 6786372584827094016 | 47517 | 323.6 | -29.67 | 15.68 | 295.6 | 2.45e+04 | 615.8 | 0.01661 |
| s1020_p17 | 6565904594899693952 | 78982 | 326.9 | -43.49 | 16.89 | 263.8 | 1.133e+04 | 223.7 | 0.01104 |
| s1020_p17 | 6565926928729723904 | 89129 | 327 | -43.18 | 15.57 | 252.4 | 2.245e+04 | 737.5 | 0.0184 |
| 1083_orion | 3209545153822194944 | 2915187 | 83.64 | -5.05 | 17.89 | 239.9 | 5519 | 55.64 | 0.001381 |
| s1020_p01 | 4426703945950478976 | 219958 | 239.6 | 6.095 | 13.06 | 238.4 | 5.714e+04 | 3282 | 0.6273 |
| s1020_p02 | 3876138685343072384 | 105132 | 156.6 | 9.701 | 16.54 | 230.5 | 1.119e+04 | 322.4 | 0.01343 |
| s1020_p02 | 3876381643053305088 | 120295 | 156.6 | 10.18 | 14.37 | 229.5 | 3.274e+04 | 873.1 | 0.01233 |
| s1020_p17 | 6565873499336501760 | 167572 | 328 | -43.41 | 14.7 | 224.7 | 2.922e+04 | 1039 | 0.01696 |
| s1020_p17 | 6565873499336501888 | 167573 | 328 | -43.41 | 14.64 | 223.3 | 3.082e+04 | 1093 | 0.01416 |
| s1020_p06 | 6797399552584183424 | 4 | 304.7 | -29.91 | 13.46 | 218.4 | 3.848e+04 | 200.2 | 0.006801 |
| s1020_p03 | 624606682856564608 | 104604 | 155.5 | 19.15 | 12.84 | 217.5 | 3.981e+04 | 2402 | 0.02641 |
| 1083_orion | 3017145878981034112 | 114205 | 83.86 | -6.238 | 15.2 | 210.2 | 1.947e+04 | 767 | 0.02175 |
| s1020_p03 | 624651178717931648 | 94192 | 155.5 | 19.49 | 16.23 | 201.3 | 9980 | 116.9 | 0.007625 |
| 1083_orion | 3017155534067635584 | 153209 | 83.54 | -6.182 | 17.85 | 198.3 | 4519 | 68.67 | 0.006186 |
| s1020_p11 | 6835847481339817216 | 181449 | 319 | -16.27 | 13.86 | 196.5 | 2.86e+04 | 717.7 | 0.01956 |
| s1020_p04 | 694046717666089088 | 33489 | 140.9 | 26.91 | 19.17 | 193.5 | 2037 | 12.34 | 0.005453 |
| s1020_p15 | 6590662641819603328 | 203454 | 324.4 | -34.06 | 15.17 | 187.8 | 1.447e+04 | 614.9 | 0.008749 |
| s1020_p06 | 6797451195271044352 | 152526 | 304.3 | -29.77 | 13.5 | 185.8 | 3.377e+04 | 1057 | 0.01397 |
| s1020_p03 | 624698938754280960 | 12357 | 155.4 | 19.52 | 18.78 | 185.3 | 2328 | 15.16 | 0.0005206 |
| s1020_p12 | 6829369227549247488 | 30922 | 321.2 | -20.75 | 17.14 | 183.8 | 6244 | 79.06 | 0.006137 |
| s1020_p14 | 6786377429550209024 | 181538 | 323.6 | -29.62 | 13.56 | 183.5 | 3.77e+04 | 241.8 | 0.008936 |
| s1020_p05 | 1388752321971134336 | 34578 | 228.7 | 39.56 | 14.85 | 179.1 | 1.928e+04 | 102.4 | 0.004055 |
| s1020_p05 | 1388752321970114688 | 79493 | 228.7 | 39.56 | 18.39 | 179 | 2291 | 13.11 | 0.007449 |

## Category B — DR4 vari sources with Roman epoch characterization (top by DR4 trimmed range)

| field | gaia_source_id | roman_rid | phot_g | trimmed_range_g_fov | period_days | period_source | classifier_class | roman_suggestive |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1083_orion | 3209521415539408384 | 2413269 | 16.94 | 3.362 | nan | nan | YSO | False |
| 1083_orion | 3017264626236631936 | 1366094 | 16.1 | 3.155 | nan | nan | YSO | False |
| 1083_orion | 3017264076480825856 | 1401109 | 15.74 | 3.053 | 0.02501 | short_timescale | YSO | False |
| s1020_p12 | 6829491926175599104 | 138815 | 21.15 | 2.668 | nan | nan | nan | False |
| 1083_orion | 3209576494199830784 | 3434532 | 19.4 | 2.524 | nan | nan | CV | False |
| 1083_orion | 3017252291087435008 | 1359904 | 18.74 | 2.502 | nan | nan | nan | False |
| 1083_orion | 3017264312701150336 | 1429690 | 18.19 | 2.363 | nan | nan | YSO | False |
| 1083_orion | 3016980093241655936 | 150513 | 16.7 | 2.34 | nan | nan | nan | False |
| 1083_orion | 3017373340461920384 | 2344744 | 18.66 | 2.321 | nan | nan | YSO | False |
| 1083_orion | 3017244319631273856 | 1019745 | 17.93 | 2.317 | nan | nan | YSO | False |
| 1083_orion | 3209547219702787840 | 3090897 | 17.24 | 2.305 | nan | nan | YSO | False |
| 1083_orion | 3017363994618554624 | 1862989 | 19.72 | 2.301 | nan | nan | nan | False |
| 1083_orion | 3017366395486078976 | 2151794 | 18.57 | 2.261 | 0.01455 | short_timescale | YSO | True |
| 1083_orion | 3017359184248230272 | 1571775 | 16.15 | 2.235 | nan | nan | YSO | False |
| 1083_orion | 3017267856052053120 | 1453742 | 17.56 | 2.186 | nan | nan | YSO | False |
| 1083_orion | 3209598587511656576 | 3334230 | 17.1 | 2.178 | nan | nan | YSO | False |
| 1083_orion | 3017248442799982976 | 1177239 | 17.3 | 2.162 | nan | nan | YSO | False |
| 1083_orion | 3017363582294575744 | 1785881 | 17.66 | 2.134 | nan | nan | YSO | False |
| 1083_orion | 3209526977520510464 | 2724917 | 17.45 | 2.116 | 0.01786 | short_timescale | YSO | False |
| 1083_orion | 3209576459840251776 | 3422943 | 16.15 | 2.111 | nan | nan | YSO | False |
| 1083_orion | 3017372786395094016 | 2343101 | 17.87 | 2.104 | nan | nan | nan | True |
| 1083_orion | 3017191405634329088 | 644504 | 16.65 | 2.084 | 0.0363 | short_timescale | YSO | False |
| s1020_p11 | 6836200458934084224 | 15625 | 20.79 | 2.076 | nan | nan | nan | False |
| 1083_orion | 3017361005333608320 | 1818638 | 15.76 | 2.076 | nan | nan | YSO | False |
| 1083_orion | 3017363685373806336 | 1772786 | 15.01 | 2.048 | nan | nan | YSO | False |

## Method in brief

Footprints, radii, gates and controls were frozen in RULES.md (2026-12-13) before Gaia cones, from on-disk Roman indices: 1020 ucd masters (19 fields), 1083 Orion irvar master, and 1083 303-deg stare polygon union with a frozen 12-exposure subset sample (no aggregated master exists on disk for that subfield; subset depth is stated as a limit). Gaia positions were propagated from each row ref_epoch to the Roman field epoch; primary radius 1 arcsec (vari tier 0.3 arcsec); shifted controls are +/-60 arcsec. Canaries (Sirius cone, 2-arcsec round-trip, Algol-field vari join, M13 canary id) passed before cones; every TAP attempt is logged and every tile cached (manifest in the bundle). Novelty gate before counting: muse_gaia4new/gaia4var/gaia4pm cover only 1049/1062/1084 on disk; muse_gaiadr4sso covers SSO linkage (different observable) — this search excludes moving objects by tracklet propagation plus Roman det-table motion/scatter cuts. Pixel stamps (L2 ranged reads) and the catalogue-level latent predecessor screen were run on the frozen triggers; SIMBAD fresh cones were canary-checked (Sirius) and Skydex match.py was run on the existing index (not rebuilt by this agent; index state is in the disposition log).

## What failed or was not checked

- TAP tile failures, if any, are listed per tile in the query log / manifest (failed tile = not checked for that tile, never treated as empty).
- SIMBAD failures are recorded per object as NOT CHECKED in the dispositioned shortlist; Skydex uses the existing on-disk index only.
- VSX/TNS direct checks: not checked (no on-disk list applied beyond Skydex/SIMBAD/DR3 as stated).
- 1083 303 subfield: Roman sample is the frozen 12-exposure subset (of 120); sources outside its linkage are not checked there.
- Orion motion test: catalogue linkage plus tracklet exclusion only (det-table motion fit not run for the mosaic; stated in RULES).
- Latent test is catalogue-level (predecessor catalogue detections on the same detector), not a pixel-level predecessor stamp, except where the stamp itself shows the source.

