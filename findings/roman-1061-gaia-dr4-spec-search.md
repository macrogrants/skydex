---
id: roman-1061-gaia-dr4-spec-search
name: Gaia DR4 spectroscopic search in the Roman program 1061 cone (Abell 3128 field)
short_description: 'Gaia DR4 spec search in Roman 1061 cone: catalogue cross-match, frozen gates, canary-gated'
claim: 'Gaia DR4 spectroscopic catalogue cross-match in the Roman program 1061 cone (centre 52.67917, -52.53056, radius 1.3 deg), executed 2026-12-14 after ESA TAP canaries (endpoint logged in the bundle; AIP partner async fallback per the frozen endpoint rule if ESA was unavailable). DR4 spec union retrieved by tiled cones: galaxy_candidates 1432 rows, qso_candidates 643 rows, gum_galaxy 16136, gum_qso 220, grav_lens_redshift 650 (supporting); deduplicated spec union 18435 source_ids clipped to the cone. Roman master cross-check (compactgal 1061 master, finite m158 and S/N>=5, 1-arcsec dedupe): 692 spec objects have a Roman counterpart within 1 arcsec, against 365 for +60-arcsec Dec-shifted positions. Frozen headline gates H1-H6 (assigned DSC prob >=0.5, finite assigned redshift, Roman counterpart <=1 arcsec, not stellar-vetoed, not within 1 arcsec of a gaia4spec object) pass for 214 objects; known-object labels among the top 100 checked: {"KNOWN": 98, "NOT-CHECKED-KNOWN": 2}. DR4 classes/redshifts
  are catalogue facts; no new redshift is measured here. Tables or tiles that failed are NOT CHECKED (see bundle), never treated as absences.'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: ESA Gaia DR4 TAP (gaiadr4 galaxy_candidates, qso_candidates, gum_galaxy, gum_qso, grav_lens_redshift, ap_class; ESA sync with logged AIP partner async fallback) and Roman program 1061 master catalogue (compactgal, read-only)
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
data:
  survey: Gaia DR4 plus Roman commissioning program 1061 (Abell 3128)
  release: Gaia DR4 (2026-12); Roman first public commissioning release
images:
  cutouts: []
  figure: findings/assets/roman-1061-gaia-dr4-spec-search/fig_cone.png
  figure_caption: 'Left main panel: DR4 spec entries in the 1.3 deg cone around the 1061 centre by assigned class, with HEADLINE-UNKNOWN objects as stars where the frozen gates and known-object checks pass. The counts figure shows real Roman matches within 1 arcsec against the +60 arcsec Dec-shifted control.'
reproduce:
  command: sh findings/code/roman-1061-gaia-dr4-spec-search/run_all.sh
  files:
  - path: findings/code/roman-1061-gaia-dr4-spec-search/run_all.sh
    label: Gated pipeline in order (load gate before every step)
  - path: findings/code/roman-1061-gaia-dr4-spec-search/taplib.py
    label: ESA sync TAP with logged one-time AIP async fallback
  - path: findings/code/roman-1061-gaia-dr4-spec-search/01_inventory_canary.py
    label: TAP_SCHEMA inventory plus must-return canary controls C1-C5 and spaced waiter
  - path: findings/code/roman-1061-gaia-dr4-spec-search/02_tiles.py
    label: Tiled cone retrieval of galaxy qso gum and gravlens tables, clipped to 1.3 deg
  - path: findings/code/roman-1061-gaia-dr4-spec-search/03_classify_match.py
    label: Frozen classifier, planted test, Roman master match, headline gates H1-H6
  - path: findings/code/roman-1061-gaia-dr4-spec-search/04_known_checks.py
    label: Skydex SIMBAD and NED checks on top 100 ranked candidates
  - path: findings/code/roman-1061-gaia-dr4-spec-search/05_figs_entry.py
    label: Figures, tables bundle and this entry builder
  - path: findings/code/roman-1061-gaia-dr4-spec-search/30_stage.py
    label: Staging script with file and size limits and leftover-path checks
  - path: findings/code/roman-1061-gaia-dr4-spec-search/RULES.md
    label: Frozen rules dated 2026-12-14 before any TAP query by this search
  - path: findings/code/roman-1061-gaia-dr4-spec-search/tables_bundle.txt
    label: Counts, verdicts, canary log, planted test and failed tiles
  - path: findings/assets/roman-1061-gaia-dr4-spec-search/fig_cone.png
    label: DR4 spec entries in the 1061 cone by assigned class
  - path: findings/assets/roman-1061-gaia-dr4-spec-search/fig_counts.png
    label: Real versus shifted Roman match counts
  data_inputs: Gaia DR4 TAP sequential read-only queries (UA sky-gaiadr41061spec/1.0); Roman 1061 compactgal master read-only; muse_gaia4spec verdicts_AB.csv read-only for the H5 dedupe; Skydex index via code/skydex/match.py; SIMBAD Harvard TAP and NED TAP canary-first
viewer: figure
---

## What this is

A catalogue cross-identification of Gaia DR4 spectroscopic-classification entries inside the Roman program 1061 cone (centre 52.67917, -52.53056, radius 1.3 deg, the Abell 3128 field) against the existing Roman 1061 master catalogue. No new redshift is measured: every DR4 class and redshift is a catalogue value from the named table, and every label applies the frozen rules in the attached RULES.md (written 2026-12-14 before any TAP query by this search). Sibling method: muse_gaia4spec (deep fields 1084/1049/1062 only; 1061 was not in its scope, verified on disk before freezing — no prior 1061 spec product exists). muse_gaiadr41061xp is a different observable (AP-XP stellar classification of bright point sources) and is dedupe-flagged only.

## Canaries and endpoints

Must-return controls C1-C5 (3C 273 gaia_source and qso joins, M31 galaxy join, 2-arcsec round-trip, 1061-centre TOP 20) gate all retrieval. ESA sync is tried first; on a non-CSV/unavailable response the chain switches once per run to the AIP partner async TAP (the muse_gaiadr4eclipticxp precedent), logged in the bundle. If the canary ends NOT_CHECKED after the spaced waiter, the search is recorded NOT EXECUTED below and in the claim — explicitly not a null result, with zero fabricated rows.

## Results (counts from the executed chain)

Spec union 18435 unique source_ids in cone (galaxy 1432, qso 643, gum_galaxy 16136, gum_qso 220, gravlens 650 tile rows before dedupe/clip). Class counts {"GUM-GALAXY": 16136, "STELLAR-VETO": 790, "GALAXY": 706, "QSO": 473, "GUM-QSO": 220, "GRAVLENS-ONLY": 109, "BOTH/AMBIG GALAXY": 1}. Roman counterparts within 1 arcsec: 692 real vs 365 shifted +60 arcsec Dec. Headline gates H1-H6 pass: 214. Known-object labels (top 100 ranked, 5 arcsec): {"KNOWN": 98, "NOT-CHECKED-KNOWN": 2}; SIMBAD canary ok=True; NED status: NOT_CHECKED. Failed tiles/tables are listed in the bundle and are NOT CHECKED in those areas.

HEADLINE-UNKNOWN objects (frozen definition: H1-H6 plus Skydex, SIMBAD and NED all checked with no match within 5 arcsec): 0.

KNOWN within 5 arcsec in at least one of Skydex/SIMBAD/NED: 98 of the top 100 (named in the bundle). NOT-CHECKED-KNOWN (a check failed or was not run): 2; these are never called unknown.

## Limits and not checked

- Pixel-level Roman verification: NOT CHECKED as frozen (catalogue-level cross-check only; the Roman sample rests on multi-exposure stacked catalogues, so no new latent-image test applies).

- Tables/tiles failing TAP after retries are NOT CHECKED in the bundle, never treated as absences; denominators are the retrieved union clipped to the cone.

- SIMBAD/NED/Skydex failures are NOT CHECKED per object with dates and canary results in the bundle; NED uses schema discovery plus a must-return control cone.

- Abell 3128 cluster galaxies are expected in gum_galaxy/galaxy_candidates at z~0.06 and will normally be KNOWN via SIMBAD/NED; only the frozen HEADLINE-UNKNOWN definition above supports any novelty wording, and the coordinator decides publication.
