---
id: roman-gaia-dr4-spec-search-1043
name: "Gaia DR4 galaxy/quasar spectroscopic classifications in the Roman program 1043 cone"
short_description: "Gaia DR4 galaxy/quasar spec cross-match in Roman 1043 cone vs shifted controls; novelty pixel-passed only"
claim: 'Catalogue cross-identification in the Roman program 1043 cone only (box RA 293.60-295.05, Dec +45.80 to +46.82). Gaia DR4 galaxy_candidates (redshift_ugc) and qso_candidates (redshift_qsoc) were retrieved by tiled cones joined to gaiadr4.gaia_source, with gum_galaxy/gum_qso supporting boxes and ap_class/vari_agn/grav_lens_redshift supporting joins for matched rows (TAP_SCHEMA inventory and must-return controls C1-C4 passed on endpoint PASS endpoint=aip, 2026-12-14; HTML outage bodies rejected, never parsed). The union DR4 spec catalogue has 3566 entries in the box (GALAXY 3393, QSO 173, BOTH/AMBIG 0). Matched within 1 arcsec to the 60,266-row Roman program 1043 deepvar parent (PM-propagated where |pm|>10 mas/yr; Roman-to-DR4 nearest counts here, DR4-to-Roman head table in bundle): GALAXY 51, QSO 34, BOTH/AMBIG 0, against +60 arcsec Dec-shifted controls GALAXY 55, QSO 1, BOTH/AMBIG 0 (2 arcsec ring in bundle). Frozen novelty criterion (qso_candidates prob>=0.5, finite redshift_qsoc and qsoc prob>=0.5, Roman mag_f158 19-25 within 1 arcsec, no Skydex within 5 arcsec, not within 2 arcsec of prior 1043 lists): 5 candidates pass pre-pixel screens. Pixel vet froze a cap of 5 brightest; pixel-passed novelty cross-ids claimed here: 5. DR4 redshifts are catalogue facts; no new redshift is measured. GALAXY matches are catalogue cross-identifications only, with no novelty claim.'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-search-1043
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
batch_count: 5
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1043 (public products via STScI; deepvar parent catalogue read-only); Gaia DR4 via ESA TAP sync with Gaia@AIP async TAP fallback (logged per run)"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman WFI commissioning program 1043 + Gaia DR4
  release: First public Roman commissioning release (program 1043 as listed 2026-12-13 in sibling cache); Gaia DR4 as served 2026-12-14
images:
  cutouts:
    - findings/assets/roman-gaia-dr4-spec-search-1043/pixel_montage.png
  figure: findings/assets/roman-gaia-dr4-spec-search-1043/fig_main.png
  figure_caption: "Left: Roman parent to DR4 spec matches within 1 arcsec by class, real against plus-60-arcsec shifted controls in Dec and RA. Right: DR4 qso_candidates redshift against Roman F158 magnitude for matched QSO rows, stars mark pixel-passed novelty cross-ids."
reproduce:
  command: "sh findings/code/roman-gaia-dr4-spec-search-1043/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-spec-search-1043/00_audit.py
      label: "staged pipeline file 00_audit.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/01_inventory.py
      label: "staged pipeline file 01_inventory.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/02_tiles.py
      label: "staged pipeline file 02_tiles.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/03_match.py
      label: "staged pipeline file 03_match.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/04_planted.py
      label: "staged pipeline file 04_planted.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/05_pixel.py
      label: "staged pipeline file 05_pixel.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/06_figs_entry.py
      label: "staged pipeline file 06_figs_entry.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/30_stage.py
      label: "staged pipeline file 30_stage.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/HANDOFF.md
      label: "staged pipeline file HANDOFF.md"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/RULES.md
      label: "staged pipeline file RULES.md"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/gate.py
      label: "staged pipeline file gate.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/run_all.sh
      label: "staged pipeline file run_all.sh"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/tables_bundle.txt
      label: "staged pipeline file tables_bundle.txt"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/taplib.py
      label: "staged pipeline file taplib.py"
    - path: findings/code/roman-gaia-dr4-spec-search-1043/wait_esa_chain.sh
      label: "staged pipeline file wait_esa_chain.sh"
---

## What was searched

The frozen 1043 cone box RA 293.60-295.05, Dec +45.80 to +46.82 (parent extent expanded; RULES.md), Gaia DR4 `galaxy_candidates`, `qso_candidates`, `gum_galaxy`, `gum_qso` (MATCH-READY only after TAP_SCHEMA inventory and controls C1-C4 passed on the endpoint used), matched at 1 arcsec (2 arcsec ring in the bundle) to the 60,266-row Roman program 1043 deepvar parent catalogue, with PM propagation to epoch 2026.82 where |pm| exceeds 10 mas/yr. Endpoint rule frozen before queries: ESA TAP sync first, Gaia@AIP partner async TAP fallback on HTML outage (the eclipticxp/1061xp precedent), one endpoint per run once chosen; if neither passes controls the run is NOT CHECKED, explicitly not a null.

## Measured

## Novelty candidates (frozen criterion; pixel-passed only are claimed)

| 2128109050530025088 | 294.351050 | +46.356741 | 0.868 | 1.000 | 11519 | 0.003 |
| 2128126436563199104 | 294.089833 | +46.544039 | 0.393 | 1.000 | 43423 | 0.005 |
| 2128166091989650560 | 293.824274 | +46.415067 | 1.606 | 1.000 | 47891 | 0.001 |
| 2128124615491590144 | 294.114119 | +46.396171 | 1.723 | 1.000 | 33989 | 0.002 |
| 2128175369121468800 | 293.807181 | +46.536189 | 1.163 | 1.000 | 48077 | 0.002 |

## Pixel vet (5 brightest novelty by Roman F158 mag; cap frozen)

| 2128109050530025088 | MEASURED | PASS |  |
| 2128126436563199104 | MEASURED | PASS |  |
| 2128166091989650560 | MEASURED | PASS |  |
| 2128124615491590144 | MEASURED | PASS |  |
| 2128175369121468800 | MEASURED | PASS |  |

## Planted test

planted on-position: 20/20 recovered same source_id within 1arcsec (pool isolated=110)
planted offset +30arcsec Dec: 0/20 recovered same source_id within 1arcsec (expect 0)
PLANTED TEST PASS


## Dedup

Own folders were absent before this agent; no 1043 sibling RULES file on the host mentions `qso_candidates`/`galaxy_candidates`; the Skydex program-1043 list contains no DR4 spec cross-match (8 entries, none this observable). The sibling `muse_gaiadr41043xp` search is AP-XP stellar classification, a different observable, and is a prior-overlap list here (2 arcsec) when its tables exist. Per-candidate Skydex 5-arcsec screening is criterion (3) of the frozen novelty rule. Missing prior lists are recorded NOT CHECKED in the bundle, never silently passed.

## Not checked and limits


- Full per-tile raw TAP caches and the full matched catalogue are rebuilt by run_all.sh and kept in the project work folder; only the head table and summaries are staged here (staging limits).
- Roman parent is a point-source multi-date (8+ dates) catalogue: no extended-source/sharpness cut exists in it, so galaxy counterparts are positional cross-ids, not morphological measurements. nn_med is carried per row.
- ap_class, vari_agn, grav_lens_redshift are supporting joins for matched rows only; a table failing there is NOT CHECKED in the bundle and no verdict rests on it alone.
- Pixel vet rests on the multi-date parent position (one L2 stamp for verification, image deleted after use); the single-date latent test is inapplicable as frozen and is stated, not skipped silently.
- No submission to any outside service was made; queries were read-only sequential TAP with a generic client name.

## Reproduce

Run `sh findings/code/roman-gaia-dr4-spec-search-1043/run_all.sh` from the project root (gated: wait while 1-minute load >= 40, never start at >= 48; 1 worker; nice/ionice; single-threaded numeric env set in every script). Steps in order: 00_audit (dedup/inventory, no Gaia query), 01_inventory (TAP_SCHEMA + controls C1-C4), 02_tiles (tiled cones + gum boxes, cached), 03_match (union catalogue, matching, shifted controls, novelty + Skydex screen), 04_planted (offline planted matcher test), 05_pixel (L2 stamp vet, cap 5), 06_figs_entry (this draft). Staging is by 30_stage.py with limits enforced (at most 95 files, under 4 MB total, at most 500 KB per file, at most 150 KB per image) and an offline validator run in a scratch checkout.
