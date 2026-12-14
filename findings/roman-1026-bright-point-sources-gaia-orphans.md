---
id: roman-1026-bright-point-sources-gaia-orphans
name: 'Bright program-1026 Roman point sources with no fetched Gaia counterpart in a single F146 exposure: 32 UNKNOWN rows, no class claimed'
batch_count: 32
short_description: '32 UNKNOWN-family bright program-1026 sources with no Gaia DR3/DR4 counterpart; single-exposure census'
claim: 'Of 7,562 bright point-like Roman sources (F146<=20, S/N>=10) in program 1026 (one 101.2 s F146 exposure, 2026-10-23, 0.268 deg2), 1028 have no Gaia DR3 and DR4 counterpart within 1.0 arcsec at PM-propagated positions (0/2174 (0.00%) at F146<=18, 10/2135 (0.47%), 170/1432 (11.87%), 848/1821 (46.57%); the 20-21.5 control stratum gives 6306/7100 (88.82%), and +-30 arcsec shifted controls give 100.0%--100.0% orphans, i.e. a ~0.0% chance-match rate at 1 arcsec). The 40 brightest gate-passing orphans were pixel-vetted on same-exposure L2 stamps (cap 40) and checked with fresh SIMBAD cones and the Skydex index, each recorded per row in tables.txt (NED TAP was unreachable throughout and is NOT CHECKED for every row, never a pass); 32 rows are tabled as UNKNOWN-OBJECTS (0 plain UNKNOWN) with no physical class claimed and with the single-exposure caveat carried in every row: program 1026 has one epoch, so no latent/persistence, motion, variability or colour test exists or is claimed.'
claim_type: candidate
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (CAR-174: Dark Attenuation, single F146 exposure r0102601001001001001_0001, 2026-10-23), public products via STScI (L4 catalogues via the sibling muse_1026varnative cache, L2 cal stamps same exposure); Gaia DR3 and DR4 (gaiadr3.gaia_source / gaiadr4.gaia_source, ESA TAP fresh box query cached here), PM-propagated to the Roman epoch; SIMBAD Harvard TAP mirror and NED TAP cones queried fresh with canaries (failures recorded NOT CHECKED per row); Skydex index via match.py'
reproduce:
  command: "sh findings/code/roman-1026-bright-point-sources-gaia-orphans/run_all.sh"
  files:
    - path: findings/code/roman-1026-bright-point-sources-gaia-orphans/run_all.sh
      label: "Gated pipeline in order (1 worker, start only while 1-min load <40, never >=48): 00_stepzero.py parent aggregates (sibling cache, read-only); 01_build_parent.py frozen bright/faint parents; 02_gaia_fetch.py + 02b_gaia_dr4_retry.py fresh ESA TAP Gaia box queries with canaries; 03_match.py PM-propagated matching with +-30as controls; 04_select.py frozen gates and cap-40 ranking; 05_pixels.py + 05b_pixels_retry.py + 05c_visual.py same-exposure L2 stamps and visual record; 06_cones.py fresh SIMBAD/NED cones with canaries; 07_figs.py figures; 08_verdicts.py verdict merge; 09_draft.py this entry"
    - path: findings/code/roman-1026-bright-point-sources-gaia-orphans/RULES.md
      label: "Frozen rules dated 2026-12-13 (bright tier, radii, gates, cap, single-exposure scope), written before any Gaia matching"
    - path: findings/code/roman-1026-bright-point-sources-gaia-orphans/HANDOFF.md
      label: "Handover note: counts, services attempted and their outcomes, what was not checked"
    - path: findings/assets/roman-1026-bright-point-sources-gaia-orphans/tables.txt
      label: "Rates real vs shifted per stratum, UNKNOWN-OBJECTS headline table, all-finalist verdicts, Gaia/SIMBAD/NED/Skydex logs"
    - path: findings/assets/roman-1026-bright-point-sources-gaia-orphans/fig_rates.png
      label: "Orphan fraction per F146 stratum, real vs shifted controls"
    - path: findings/assets/roman-1026-bright-point-sources-gaia-orphans/fig_funnel.png
      label: "Frozen gate funnel counts"
  data_inputs: "Program 1026 L4 F146 catalogues of the single exposure (sibling muse_1026varnative cache read-only; scripts rebuild the parent from it) and L2 cal stamps from the same exposure via the STScI public bucket (in memory, deleted after use); Gaia DR3 & DR4 fresh ESA TAP box query over the padded footprint (cached under gaia/ in the work folder; ADQL logged in tables.txt); SIMBAD/NED TAP fresh cones (generic client name, canary-checked); Skydex index. Frozen RULES.md dated 2026-12-13."
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1026-bright-point-sources-gaia-orphans/fig_rates.png
  figure_caption: 'Gaia orphan fraction per F146 stratum in program 1026 (real vs +-30 arcsec shifted controls, 1.0 arcsec, PM-propagated DR3+DR4).'
coords:
  ra_deg: 282.25
  dec_deg: 38.333335
  epoch_mjd: 61336.17006
identifiers:
- Roman program 1026 (CAR-174: Dark Attenuation), single F146 exposure r0102601001001001001_0001
- Gaia DR3 gaiadr3.gaia_source and DR4 gaiadr4.gaia_source
summary_rows:
- label: headline result
  value: '32 UNKNOWN-family rows pass the frozen gates, same-exposure pixel vetting, and the completed catalogue checks (per-row NOT CHECKED variants in tables.txt)'
  dim: 'No physical class claimed. Single exposure: latent/multi-epoch NOT TESTED on every row.'
- label: orphan rates
  value: 'S1<=18: 0/2174 (0.00%); S2 18-19: 10/2135 (0.47%); S3: 170/1432 (11.87%); S4: 848/1821 (46.57%); faint 20-21.5: 6306/7100 (88.82%)'
  dim: 'Shifted controls are ~100% orphans in every stratum (chance-match rate at 1 arcsec ~0%).'
---
# Bright program-1026 Roman point sources with no fetched Gaia counterpart (single-exposure census)

## UNKNOWN-OBJECTS table

| rid | RA (deg) | Dec (deg) | F146 | Stratum | Det | Sharp | nn (as) | DR3 prop (as) | DR4 prop (as) | Pixel (same exposure) | SIMBAD min (as) | NED min (as) | Skydex hits | Latent/multi-epoch | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8549 | 282.133768 | 38.477740 | 18.35 | S2 18-19 | 11 | 0.93 | 4.8 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 13197 | 281.864578 | 38.408212 | 18.82 | S2 18-19 | 17 | 0.79 | 5.2 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 14388 | 281.799205 | 38.550641 | 18.87 | S2 18-19 | 18 | 0.44 | 4.2 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 4248 | 282.601304 | 38.537943 | 18.89 | S2 18-19 | 6 | 0.89 | 5.6 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 12141 | 282.020420 | 38.572722 | 18.91 | S2 18-19 | 15 | 0.82 | 6.1 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 1099 | 282.427138 | 38.404844 | 18.93 | S2 18-19 | 2 | 0.88 | 3.4 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 5193 | 282.573187 | 38.185219 | 18.95 | S2 18-19 | 7 | 0.85 | 4.4 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 14086 | 281.806873 | 38.517765 | 18.99 | S2 18-19 | 18 | 0.78 | 5.8 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 274 | 282.270108 | 38.265976 | 19.04 | S3 19-19.5 | 1 | 0.74 | 4.6 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 2771 | 282.427073 | 38.257403 | 19.05 | S3 19-19.5 | 4 | 0.82 | 5.0 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 9374 | 282.168075 | 38.558346 | 19.05 | S3 19-19.5 | 12 | 0.93 | 6.8 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 9414 | 282.208587 | 38.589393 | 19.08 | S3 19-19.5 | 12 | 0.75 | 4.2 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 286 | 282.364896 | 38.328304 | 19.08 | S3 19-19.5 | 1 | 0.86 | 8.4 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 14107 | 281.902908 | 38.522576 | 19.09 | S3 19-19.5 | 18 | 0.73 | 2.5 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 5223 | 282.580526 | 38.105740 | 19.10 | S3 19-19.5 | 7 | 0.81 | 4.6 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 2673 | 282.440841 | 38.294061 | 19.11 | S3 19-19.5 | 4 | 0.83 | 3.1 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 10987 | 282.101320 | 38.484856 | 19.13 | S3 19-19.5 | 14 | 0.88 | 4.5 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 11748 | 282.093728 | 38.526798 | 19.15 | S3 19-19.5 | 15 | 0.79 | 4.8 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 10202 | 282.042432 | 38.314559 | 19.16 | S3 19-19.5 | 13 | 0.90 | 3.4 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 2779 | 282.548295 | 38.207150 | 19.16 | S3 19-19.5 | 4 | 0.85 | 3.4 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 7801 | 282.206450 | 38.365014 | 19.17 | S3 19-19.5 | 10 | 0.90 | 4.8 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 6891 | 282.754953 | 38.368508 | 19.20 | S3 19-19.5 | 9 | 0.91 | 2.7 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 4276 | 282.500099 | 38.509279 | 19.22 | S3 19-19.5 | 6 | 0.80 | 4.9 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 12588 | 281.875168 | 38.286716 | 19.23 | S3 19-19.5 | 16 | 0.56 | 4.9 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 8617 | 282.271887 | 38.442318 | 19.23 | S3 19-19.5 | 11 | 0.91 | 4.0 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 3588 | 282.484811 | 38.321592 | 19.23 | S3 19-19.5 | 5 | 0.86 | 5.3 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 4423 | 282.566896 | 38.497321 | 19.24 | S3 19-19.5 | 6 | 0.89 | 3.9 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 1900 | 282.405720 | 38.601501 | 19.25 | S3 19-19.5 | 3 | 0.63 | 5.5 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 5264 | 282.701221 | 38.166894 | 19.25 | S3 19-19.5 | 7 | 0.85 | 3.2 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 3648 | 282.514005 | 38.342630 | 19.25 | S3 19-19.5 | 5 | 0.84 | 6.4 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 5181 | 282.633110 | 38.191506 | 19.25 | S3 19-19.5 | 7 | 0.97 | 5.1 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |
| 3052 | 282.551084 | 38.219159 | 19.25 | S3 19-19.5 | 4 | 0.66 | 2.8 | none<5as | none<5as | PASS/PASS | none<5as | NOT_CHECKED | 0 | NOT_TESTED_SINGLE_EXPOSURE | UNKNOWN-NED-NOT-CHECKED |

## Evidence

Frozen rules (RULES.md, staged) were written on 2026-12-13 before any Gaia
matching in this search, after a novelty gate (no pre-existing
muse_1026orphan folders; muse_1026varnative stopped at this same single
exposure for a period search and its catalogue cache is reused read-only
here; the Kepler-tile orphan search muse_keporphanx covers program 1087,
not 1026). Scope, stated in the rules and carried through every verdict:
program 1026 is one 101.2 s F146 exposure (2026-10-23T04:04:01-04:05:45 UTC,
18 detectors, 0.268 deg2). This is a catalogue-level orphan census of that
snapshot. Pixel evidence is a stamp from the same exposure. No
latent/persistence claim, no multi-epoch claim, and no physical class is
made for any row.

The parent sample is 7,562 point-like sources (F146<=20, S/N>=10,
sharpness 0.3-1.3, no image-flags cut) from the 18 detector catalogues of
the single exposure, plus a 7,100-source faint control stratum at
20-21.5. Gaia DR3 and DR4
(17299 deduped box rows; 16385 DR4 rows)
was PM-propagated to the Roman epoch (MJD 61336.17) and matched at a frozen
1.0 arcsec primary radius (0.5/2.0 arcsec sensitivities and
catalogue-position distances in tables.txt).

## Measured

Orphan counts (no fetched Gaia catalogue within 1.0 arcsec propagated):
0/2174 (0.00%) at F146<=18; 10/2135 (0.47%) at 18-19; 170/1432 (11.87%);
848/1821 (46.57%); and 6306/7100 (88.82%) in the faint control stratum.
Four +-30 arcsec shifted controls give 100.0% / 100.0% /
100.0% / 100.0% / 100.0% orphans in the
same strata (chance-match probability at 1 arcsec), so the real matched
fractions measure catalogue completeness directly in this footprint.
Frozen gates (nearest propagated Gaia >2 arcsec, no catalogue-position
match <=1 arcsec, Roman neighbour >=2 arcsec, sharpness in range) leave
894 eligible bright orphans; the frozen cap of the 40 brightest
were pixel-vetted on same-exposure L2 stamps, each viewed individually
(centred point source = PASS). Fresh SIMBAD (Harvard mirror) and NED TAP
cones (30 arcsec query, 2 arcsec identity radius, canaries first), the
Gaia matching itself, and Skydex index cones (10 arcsec) are recorded per
row in tables.txt; services that failed are NOT CHECKED for that row,
never passes. 32 rows (0 plain UNKNOWN) form the UNKNOWN-OBJECTS
table above. No class is claimed: at these magnitudes with no Gaia
counterpart, very red stars faint in G are an expected population, and
F146-only single-exposure data carry no colour, motion or variability
information to test any alternative. Artefact origins that a second epoch
would exclude (persistence/latent images, moving objects, detector
events) are explicitly NOT TESTED here.

## Limits and not checked

- Single exposure: no latent/persistence test, no second-epoch
  confirmation, no colour (F146 only), no motion, no variability. Pixel
  PASS means a centred point-like source in this one exposure only.
- Gaia DR3+DR4 both checked. NED NOT CHECKED for every row (NED TAP canary HTTP 502 x3 plus a ReadTimeout retry on 2026-12-14; logged in tables.txt) — hence UNKNOWN-NED-NOT-CHECKED, never plain UNKNOWN. SIMBAD per-row outcomes in tables.txt.
- Gaia completeness is colour-dependent, so orphanhood is a catalogue
  statement, not a class.
- PS1/CatWISE counterpart status was not re-derived (Gaia/SIMBAD/NED/
  Skydex only).
- Pixel vetting covers the frozen cap of 40 brightest gate-passing
  orphans; 854 further eligible orphans are catalogue-level only.
- The parent sample is the sibling muse_1026varnative catalogue cache
  reused read-only (provenance in tables.txt); a synthetic-source
  injection through the Gaia catalogues is impossible and none is claimed.
- progress-muse.md and PLAN_BACKGROUND.md were not present on this host
  (checked 2026-12-13); dedup is by program/observable plus the Skydex
  program check.

## Reproduce

Code and frozen rules are staged under findings/code/roman-1026-bright-point-sources-gaia-orphans/ (run_all.sh
lists the commands in order; RULES.md is the dated rule set). Inputs:
program 1026 L4 catalogues (sibling cache) and L2 cal stamps from the same
single exposure via the STScI public bucket, fresh Gaia/SIMBAD/NED TAP
queries (responses cached in the work folder, ADQL logged), and the Skydex
index. Python 3.12 with numpy, pandas, scipy, astropy/asdf, matplotlib,
Pillow, requests and pyarrow. L2 cal files are held in memory only and
deleted after each use.

## Corrections

None yet.
