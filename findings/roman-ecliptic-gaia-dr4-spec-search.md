---
id: roman-ecliptic-gaia-dr4-spec-search
name: "Gaia DR4 galaxy/quasar spectroscopic candidates in Roman ecliptic cones (1020/1083)"
short_description: "DR4 galaxy/qso spec cross-match in ecliptic 1020/1083 cones: 5046 primary Roman matches, 729 novelty candidates"
claim: "Catalogue cross-identification only; no new redshift is measured here. Frozen own-cone queries of Gaia DR4 galaxy_candidates (redshift_ugc) and qso_candidates (redshift_qsoc), with gum_galaxy/gum_qso supporting tables, over the 21 ecliptic subfields of Roman programs 1020 and 1083 (endpoints: partial retrieval via the AIP partner async TAP after the ESA unavailable page, completion via ESA sync after recovery; canaries C1-C6 passed) yielded 91953 coalesced spec entries. Matched to the existing Roman quality samples at 1.0 arcsec primary (2.0 arcsec ring separate): 5046 primary and 9284 within 2 arcsec, against +60 arcsec Dec-shifted 1904 and RA-shifted 1804 controls at 1 arcsec. Verdict counts: {'RING1_2': 4238, 'CONFIRM-GALAXY': 1978, 'GUM-GALAXY': 1641, 'CONFIRM-QSO': 724, 'CONFIRM-GALAXY-NOZ': 539, 'SPEC-UNCLASS': 71, 'CONFIRM-QSO-NOZ': 38, 'BOTH-AMBIG': 34, 'GUM-QSO': 21}. Frozen novelty screens N1-N5 leave 729 candidates, of which the frozen pixel cap checked 5 rows with 3 PASS-CENTRED (see the per-row SIMBAD/NED table in the body). DR4 classes and redshifts are catalogue facts quoted from the named tables; no new object is claimed."
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-ecliptic
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning programs 1020 and 1083 (existing quality samples); ESA Gaia DR4 TAP (gaiadr4.*) via the endpoint recorded in the bundle, read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning ecliptic programs + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-ecliptic-gaia-dr4-spec-search/fig_sky.png
  figure_caption: "Ecliptic subfield centres sized by DR4 spec matches within 1 arcsec (count labelled); see fig_controls.png and fig_z.png in the assets for real vs shifted counts and matched redshift distribution"
reproduce:
  command: "sh findings/code/roman-ecliptic-gaia-dr4-spec-search/run_all.sh"
  files:
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/run_all.sh
      label: "Gated pipeline in order (load gate wait>=40 never>=48, 1 worker, nice/ionice, single-threaded)"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/gated.sh
      label: "Load-gate launcher (wait while load>=40, never start at >=48)"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/taplib.py
      label: "Sequential TAP client (ESA once, then AIP partner async fallback)"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/pixlib.py
      label: "L2 stamp range-reader copied from muse_gaiadr4eclipticxp (declared)"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/00_audit.py
      label: "Dedup audit and parent sample inventory"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/01_canary.py
      label: "TAP_SCHEMA inventory and must-return canaries C1-C6"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/02_fetch.py
      label: "Own-cone tiled galaxy/qso queries plus gum boxes for 1020/1083 only"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/03_match.py
      label: "Matching, propagation, shifted controls, planted test, verdicts, novelty screens"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/04_pixel.py
      label: "Pixel verification of novelty candidates with latent screen (frozen set per Amendment A7)"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/06_checks.py
      label: "SIMBAD (canary-first) and NED cones for pixel-pass novelty rows, NOT CHECKED labelled per row"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/05_figs_entry.py
      label: "Figures, tables bundle and this entry builder"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/RULES.md
      label: "Frozen rules dated 2026-12-14 before matching"
    - path: findings/code/roman-ecliptic-gaia-dr4-spec-search/tables.txt
      label: "Counts, verdicts, novelty and pixel tables (full matched table rebuilt by 03_match.py)"
    - path: findings/assets/roman-ecliptic-gaia-dr4-spec-search/fig_sky.png
      label: "Subfield map with primary match counts"
    - path: findings/assets/roman-ecliptic-gaia-dr4-spec-search/fig_controls.png
      label: "Real vs +60 arcsec shifted control counts per field"
    - path: findings/assets/roman-ecliptic-gaia-dr4-spec-search/fig_z.png
      label: "DR4 catalogue redshifts of primary matches"
  data_inputs: "Roman quality samples and footprint audit from muse_gaiadr4ecliptic read-only; Gaia DR4 TAP sequential read-only queries with generic client name; Skydex index via match.py for novelty screen N2"
viewer: figure
---

## What this is

A Gaia DR4 spectroscopic-classification cross-match confined to own cones over the Roman
ecliptic programs 1020 (19 fields) and 1083 (Orion mosaic and the 303-deg stare). Method is
adapted from muse_gaia4spec (deep fields 1049/1062/1084), whose per-object cone and verdict
logic is frozen here for footprint tiles instead. No Roman spectrum is extracted and no new
redshift is measured; every class and redshift quoted is a catalogue value from the named
DR4 table.

Distinct from the ecliptic siblings on disk: muse_gaiadr4ecliptic searched DR4-only,
variability and high-proper-motion sources, and muse_gaiadr4eclipticxp searched AP-XP
stellar parameters. Neither searched galaxy_candidates/qso_candidates redshifts in
1020/1083. Their Roman quality samples and footprint audit are reused read-only, and their
headline positions are dedupe exclusions under screen N4.

## Method and controls

Canaries C1-C6 (3C 273 gaia_source and qso joins, M31 galaxy join, source_id round-trip,
an ecliptic cone, and the known control quasar 1652371603508534656 at z 1.178) were required
to pass before any footprint query. The ESA endpoint was tried once; on its unavailable page
the run switched once to the AIP partner async TAP under the frozen precedent and stayed
there (endpoint recorded in the bundle). Galaxy and quasar candidates were fetched in
0.5-deg-radius tiles on a 0.6-deg grid per subfield, joined to gaia_source for positions,
plus direct gum_galaxy/gum_qso boxes. Matches use a 1.0-arcsec primary radius (2.0-arcsec
ring reported separately), propagation only for sources with proper motion above
10 mas/yr, nearest Roman entry, and +60-arcsec Dec and RA shifted controls. A planted test
of 20 synthetic sources at known Roman positions is logged in the bundle.

## Counts

Real matches at 1 arcsec: 5046; at 2 arcsec: 9284. Shifted controls at 1 arcsec:
Dec 1904, RA 1804. Verdict counts (primary): {'RING1_2': 4238, 'CONFIRM-GALAXY': 1978, 'GUM-GALAXY': 1641, 'CONFIRM-QSO': 724, 'CONFIRM-GALAXY-NOZ': 539, 'SPEC-UNCLASS': 71, 'CONFIRM-QSO-NOZ': 38, 'BOTH-AMBIG': 34, 'GUM-QSO': 21}. Novelty: 3 pixel-passed novelty cross-identification(s) are listed in the tables bundle and below. All pixel-passed rows have a SIMBAD galaxy counterpart within 1 arcsec in the per-row table below; none is claimed as uncatalogued or unknown.

SIMBAD/NED columns are per-row 10-arcsec cone results for pixel-pass rows (canary-first); NOT CHECKED means that check failed and the row is not thereby uncatalogued.

| source_id (Gaia DR4) | field | RA | Dec | DR4 z | pixel status | pixel pass | SIMBAD nearest 10as | NED nearest 10as | latent screen |
|---|---|---|---|---|---|---|---|---|---|
| 2621405839978754176 | s1020_p07 | 336.944668 | -8.527827 | 0.0171 | MEASURED | True | NVSS J222746-083139 (rG) (0.01as) | NOT CHECKED (canary fail) | pass est0 vs flux6.88e+05 () |
| 4426937695250905600 | s1020_p01 | 239.323975 | 6.394003 | 0.0793 | MEASURED | True | LEDA 1299896 (G) (0.08as) | NOT CHECKED (canary fail) | pass est68.6 vs flux7.32e+05 (back1:d0.3px ) |
| 6797485829888409472 | s1020_p06 | 305.004009 | -29.817496 | 0.0419 | MEASURED | False | NOT CHECKED (no check run) | NOT CHECKED (no check run) | pass est0 vs flux6.62e+05 () |
| 2621429719996715904 | s1020_p07 | 336.969704 | -8.478694 | 0.0662 | MEASURED | False | NOT CHECKED (no check run) | NOT CHECKED (no check run) | pass est0 vs flux6.2e+05 () |
| 3876161603289163392 | s1020_p02 | 156.695614 | 9.731320 | 0.0961 | MEASURED | True | LEDA 1369228 (G) (0.00as) | NOT CHECKED (canary fail) | pass est0 vs flux7.1e+05 () |

## Not checked

PARTIAL COVERAGE in this run: retrieved cone tiles cover subfields ['1083_303', '1083_orion', 's1020_p00', 's1020_p01', 's1020_p02', 's1020_p03', 's1020_p04', 's1020_p05', 's1020_p06', 's1020_p07', 's1020_p08', 's1020_p09', 's1020_p10', 's1020_p11', 's1020_p12', 's1020_p13', 's1020_p14', 's1020_p15', 's1020_p16', 's1020_p17', 's1020_p18'].
Subfields none have no retrieved tiles and are NOT CHECKED here (both TAP endpoints
failed partway through retrieval; the fetch is resume-safe and rerunning 02_fetch.py after
TAP recovery completes the remaining tiles from cache). Gum boxes retrieved for the fields
listed in the bundle; missing gum boxes are likewise NOT CHECKED. The ap_class stellar guard
and grav_lens fetch status are recorded in match_summary.json in the bundle (NOT CHECKED if
TAP failed there; the guard is then inert and stated as such). Tables or tiles that failed
after bounded retries are recorded NOT CHECKED in the bundle and in fetch_log.csv (or, if the
fetch was stopped mid-pass by the outage, by the retrieved-file inventory above); no verdict
rests on a table whose canary failed. Per-source XP spectra are
not used here. SIMBAD and NED cones were run per-row for pixel-pass novelty rows only
(canary-first; failures labelled NOT CHECKED per row in the table above, never
uncatalogued); for all other catalogue cross-ids SIMBAD/NED are NOT CHECKED (the Gaia
source is already a catalogued DR4 entry; Skydex was checked under screen N2 for novelty
candidates). Objects beyond the frozen pixel cap (Amendment A7) were not pixel-checked,
stated in the bundle. If the TAP-outage fallback applies, every scientific quantity above is
NOT CHECKED by construction and the staged pipeline is to be rerun unchanged.
