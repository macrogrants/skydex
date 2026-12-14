---
id: roman-ecliptic-bright-gaia-orphans
name: 'Roman ecliptic-stare bright sources with no Gaia DR3 or DR4 counterpart (programs 1020 and 1083)'
batch_count: 8
short_description: 'Roman 1020/1083 bright sources with no Gaia DR3/DR4 counterpart: 8 pixel-passed UNKNOWN rows of 40 vetted'
claim: 'Roman-first search of the stationary linked samples in programs 1020 (19 stare fields) and 1083 (Orion mosaic plus the frozen 12-exposure 303-deg subset) on disk. The bright tier was frozen first (best-filter AB <= 20.0, point-like ext <= 0.5; 94,905 parents of 2,405,998 sample rows) under dated rules written 2026-12-13 before any Gaia matching in this search. Gaia DR3 and DR4 cached cones (queried by a sibling search with must-return canaries, reused read-only) were proper-motion propagated to each subfield Roman epoch and matched Roman-first at a frozen 1.0 arcsec primary radius; 22,590 bright-tier parents have no DR3 and no DR4 counterpart within 1.0 arcsec, against shifted-position controls reported per stratum in the body. Frozen gates (nearest propagated Gaia > 2 arcsec, no catalogue-position or unpropagatable neighbour, Roman neighbour >= 2 arcsec, mover-tracklet exclusion, and in the single repeat field s1020_p04 Roman-PM back-propagation) leave 18,631 eligible orphans of which the 40 brightest were pixel-vetted on L2 stamps with a predecessor-exposure latent screen; 8 finalist(s) pass every completed check and are tabled as UNKNOWN-OBJECTS with no physical class claimed. Moving objects and SSO tracklets are excluded explicitly and never searched here. This is the inverse selection to the Gaia-first DR4 census in the same footprints, which matched Gaia sources to Roman and never selected, ranked, pixel-vetted or dispositioned Roman sources with no Gaia counterpart.'
claim_type: measurement
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope WFI commissioning programs 1020 and 1083 (public products); ESA Gaia DR4 and DR3 via TAP cached cones (public); SIMBAD Harvard TAP fresh cones for finalists; Skydex index via match.py'
reproduce:
  command: 'sh findings/code/roman-ecliptic-bright-gaia-orphans/run_all.sh'
  files:
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/00_stepzero.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/01_match.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/02_select.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/03_pixels.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/pixlib.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/04_cones.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/05_figs.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/06_verdicts.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/07_draft.py
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/code/roman-ecliptic-bright-gaia-orphans/run_all.sh
    label: 'Pipeline script (see run_all.sh order)'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/tables.txt
    label: 'Tables bundle (RULES, rates real vs shifted, planted test, all-40 verdicts, disposition, logs, step-zero)'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/fig_rates.png
    label: 'Figure'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/fig_positions.png
    label: 'Figure'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/pixel_montage.png
    label: 'Figure'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid250197.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid250197.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid717099.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid717099.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid140148.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid140148.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid51252.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid51252.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid58761.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid58761.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid182833.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid182833.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid96994.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid96994.png'
  - path: findings/assets/roman-ecliptic-bright-gaia-orphans/stamp_1083_orion_rid386401.png
    label: 'L2 pixel stamp for UNKNOWN row stamp_1083_orion_rid386401.png'
  data_inputs: 'Roman programs 1020 and 1083 public L4 catalogues via the sibling stationary linked samples on disk (read-only reuse, matching redone Roman-first here) and L2 cal stamps by ranged reads; Gaia DR4 gaiadr4.gaia_source and DR3 gaia_source cached cone CSVs (sibling queries, canary-checked there) propagated here; SIMBAD TAP fresh cones (generic client, canary-gated); Skydex index on disk (not rebuilt)'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-ecliptic-bright-gaia-orphans/fig_rates.png
  figure_caption: 'Left: orphan rate by Roman best-filter AB stratum, real vs shifted controls. Right: Gaia-matched fraction by stratum.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1020 (19 stare fields) and 1083 (Orion mosaic and 303-deg stare subset)
- Gaia DR4 and DR3 gaia_source cached cones via ESA TAP (sibling queries, read-only reuse)
summary_rows:
- label: 'Bright parents and orphans'
  value: '94905 bright-tier parents; 22590 with no Gaia DR3 or DR4 counterpart within 1 arcsec propagated'
  dim: 'best-filter AB <= 20, ext <= 0.5; 20-21.5 faint control stratum in body table'
- label: 'UNKNOWN rows passing all completed gates'
  value: '8'
  dim: 'cap-40 brightest eligible orphans pixel-vetted; no physical class claimed'
- label: 'Planted catalogue-level test'
  value: 'PASS'
  dim: '315 of 315 synthetic parents at propagated DR4 positions recovered non-orphan through the identical matching function'
- label: 'Cuts frozen'
  value: '2026-12-13'
  dim: 'before any matching in this search; amendments dated in RULES.md in tables.txt'
---

# Roman ecliptic bright sources with no Gaia DR3 or DR4 counterpart

## UNKNOWN-OBJECTS table (headline)

| field | rid | ra_deg | dec_deg | best_ab | stratum | ndet | nearest DR4 prop as | nearest DR3 prop as | pixel centroid off as | SIMBAD nearest sep as | Skydex sep as | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1083_orion | 250197 | 83.88579 | -6.08001 | 13.03 f213 | S1 | 13 | 34.4 | 34.4 | 0.06 | none | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 717099 | 83.89822 | -5.84214 | 13.74 f213 | S1 | 15 | 11.3 | 11.3 | 0.07 | 5.961483994026954 | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 140148 | 83.97703 | -6.19967 | 13.90 f213 | S1 | 15 | 39.5 | 39.5 | 0.07 | none | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 51252 | 83.84619 | -6.32137 | 14.18 f213 | S1 | 10 | 32.4 | 32.4 | 0.06 | none | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 58761 | 84.08306 | -6.30767 | 14.31 f213 | S1 | 15 | 34.4 | 34.4 | 0.06 | none | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 182833 | 83.89845 | -6.14662 | 14.41 f213 | S1 | 10 | 15.3 | 15.3 | 0.04 | none | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 96994 | 84.20199 | -6.26371 | 14.42 f213 | S1 | 14 | 54.9 | 54.9 | 0.06 | none | none | UNKNOWN-NED-NOT-CHECKED |
| 1083_orion | 386401 | 83.79449 | -5.99818 | 14.45 f158 | S1 | 13 | 28.9 | 28.9 | 0.05 | 6.551051590755723 | none | UNKNOWN-NED-NOT-CHECKED |

Orphan means only no Gaia DR3 and no Gaia DR4 counterpart within the frozen
1.0 arcsec radius at proper-motion-propagated positions. No row is assigned
a physical class. Verdict counts over the 40 cap finalists: {'UNKNOWN-NED-NOT-CHECKED': 8, 'KNOWN-SIMBAD COUP   919': 1, 'KNOWN-SIMBAD [H97b] 20350': 1, 'KNOWN-SIMBAD TCC  59': 1, 'KNOWN-SIMBAD 2MASS J05354607-0604408': 1, 'KNOWN-SIMBAD 2MASS J05350278-0540310': 1, 'KNOWN-SIMBAD V* V2369 Ori': 1, 'KNOWN-SIMBAD 2MASS J05352964-0520021': 1, 'KNOWN-SIMBAD V* V2520 Ori': 1, 'KNOWN-SIMBAD V* V2553 Ori': 1, 'KNOWN-SIMBAD COUP   808': 1, 'KNOWN-SIMBAD 2MASS J05352030-0519578': 1, 'KNOWN-SIMBAD V* V2309 Ori': 1, 'KNOWN-SIMBAD V* V2667 Ori': 1, 'KNOWN-SIMBAD [L2024] ONC J083.75675-05.36361': 1, 'PIXEL-UNCLEAR': 1, 'KNOWN-SIMBAD TKK   878': 1, 'KNOWN-SIMBAD ALMA J053514.6977-052249.427': 1, 'KNOWN-SIMBAD 2MASS J05353851-0504515': 1, 'KNOWN-SIMBAD TKK   471': 1, 'KNOWN-SIMBAD 2MASS J05353856-0508033': 1, 'KNOWN-SIMBAD 2MASS J05351541-0530232': 1, 'KNOWN-SIMBAD 2MASS J05350864-0516132': 1, 'KNOWN-SIMBAD [TMV2019] HOPS-66-A': 1, 'KNOWN-SIMBAD 2MASS J05350141-0538591': 1, 'KNOWN-SIMBAD V* V2692 Ori': 1, 'KNOWN-SIMBAD 2MASS J05351691-0518410': 1, 'KNOWN-SIMBAD V* V2287 Ori': 1, 'KNOWN-SIMBAD 2MASS J05352486-0506216': 1, 'KNOWN-SIMBAD 2MASS J05350568-0458334': 1, 'KNOWN-SIMBAD V* V2253 Ori': 1, 'KNOWN-SIMBAD V* V2159 Ori': 1, 'KNOWN-SIMBAD 2MASS J05352732-0521357': 1}.

## Counts and controls (real vs shifted, frozen gates)

| stratum | n parents | n orphan 1as | n orphan 2as | n matched 0.3as | shifted orphan rate (pooled +-30as x4) | n eligible |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | 37529 | 2001 (5.33%) | 1896 | 35257 | 99.1% | 1367 |
| S2 | 23361 | 3317 (14.20%) | 3245 | 19960 | 99.6% | 2781 |
| S3 | 15311 | 5512 (36.00%) | 5435 | 9737 | 99.7% | 4664 |
| S4 | 18704 | 11760 (62.87%) | 11601 | 6845 | 99.7% | 9819 |
| FAINT | 76415 | 67856 (88.80%) | 67274 | 8389 | 99.7% | 0 |

Shifted controls shift parent positions by +-30 arcsec in RA and Dec with
identical radii and propagation (per-subfield rates in tables.txt). The
planted catalogue-level test recovered 315/315 synthetic
parents placed at propagated DR4 positions as non-orphans.

## Method in brief

Parent samples are the stationary linked samples built for the sibling
Gaia-first DR4 census of the same footprints (read-only reuse declared;
matching here is redone Roman-first). The bright tier (best-filter AB
<= 20.0, ext <= 0.5) was frozen before matching. Gaia positions were
propagated from each row ref_epoch to the subfield Roman epoch; primary
radius 1.0 arcsec, with 0.5/2.0 arcsec sensitivities and
catalogue-position distances recorded. In the only repeat-baseline field
(s1020_p04/r141, 7.7 d) Roman proper motions from the sibling PM search
were reused read-only: back-propagation to the Gaia epochs and measured
Roman movers exclude headline status, and its four published Gaia-absent
PM candidates are deduped by position. Mover/SSO tracklets were propagated
linearly to each subfield epoch and excluded within 2 arcsec. Pixel stamps
are L2 ranged reads for the best detection of each finalist, with the
predecessor-exposure latent screen stated per row in tables.txt. SIMBAD
fresh cones were canary-gated; Skydex used the existing index via
match.py (not rebuilt, staleness in tables.txt).

## What failed or was not checked

- NED cones were not completed where recorded NOT CHECKED in tables.txt; affected UNKNOWN rows are labelled accordingly and never upgraded silently.
- Pixel vetting covers only the cap-40 brightest eligible orphans; the remaining eligible orphans are catalogue-level only (counts in tables.txt).
- Roman proper motion exists only for s1020_p04; all other subfields are single-night or single-date and carry the tracklet exclusion as their motion guard (stated).
- The 1083 303-deg sample is the frozen 12-exposure subset of the sibling census, not the full 120-exposure stare; sources outside that subset linkage are NOT CHECKED there.
- VSX and TNS were not freshly queried for this catalogue-scope search.
