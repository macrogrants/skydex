---
id: roman-gaia-dr4-exoplanet-candidates-bulge-1054-census
name: 'Gaia DR4 exoplanet candidates in the Roman bulge (program 1054): one in-footprint host, Roman dip test inconclusive'
short_description: 'DR4 exoplanet candidates x bulge 1054: 1 in footprint (matched, saturated, dip INSUFFICIENT-LC), 0 transit-table in box'
claim: 'Gaia DR4 exoplanet-candidate lists were inventoried in TAP_SCHEMA (gaiadr4.gaia_exoplanet_candidates, 9,595 rows global; gaiadr4.vari_planetary_transit, 1,007 rows global with transit_period/depth/duration fields; gaiadr4.rvs_transit_description excluded as it carries no ephemeris) and matched, with proper-motion propagation from the DR4 epoch to Roman epoch 2026.76 at 1.0 arcsec, against the Roman bulge (1054) tile-master catalogues. The vari_planetary_transit table has 0 rows in the bulge box. Of the exoplanet candidates, 3 fall in the footprint bounding box (catalogue positions; an independent ESA TAP box query reproduced the identical 3 source_ids as the cached global join) and exactly 1 lies inside the Roman footprint union: Gaia-ASOI-00486 (source 4057563292254490752, G=11.22, BP-RP=0.95, parallax 6.03 mas; origin ExoProba;PDark), matched to a Roman tile-master row at 0.0096 arcsec (both-ways nearest). That Roman row has no finite reference magnitude in any filter (a saturated bright star; tile nn_d 0.215 arcsec), and there is no F146 night-2 light-curve entry within 0.5 arcsec (diagnostic: none within 10 arcsec), so the frozen candidate-led dip characterisation verdict is INSUFFICIENT-LC: Roman data here neither confirm nor refute a dip for this candidate, and no planet claim is made. Disposition: SIMBAD identifies the host as TYC 6840-135-1 (star, 0.7 arcsec); no Skydex index entry within 10 arcsec; no NASA Exoplanet Archive pscomppars/toi row within 2 arcsec (nearest 2768 arcsec). The other two in-box candidates lie outside the footprint union (coverage gaps, not faint-source verdicts). Shifted-position controls (+-60 arcsec) each also return 1 match per shift in this crowded field, so chance alignment at the 1-arcsec radius is common; the 9.6-mas real separation, a bright G=11.2 star with SIMBAD/Tycho identity at the same position, is the counterpart evidence.'
claim_type: null-result
status: candidate
kind: gaia-dr4-exoplanet-bulge-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1054 (bulge time series), public products via STScI bulge2 tile-master products on disk (read only); Gaia DR4 and SIMBAD and NASA Exoplanet Archive read-only via TAP'
reproduce:
  command: "sh findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/run_all.sh
      label: "Gated pipeline launcher: schema inventory (00), prepare/catalogue build (01), controls+fetch (02), matching (03), light-curve dip tests (04), disposition (05), figures (06), entry build (07)"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/00_tap_schema_inventory.py
      label: "TAP_SCHEMA-only inventory of the DR4 exoplanet/transit tables before the freeze"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/01_prepare.py
      label: "Verify the read-only gaia4nss exoplanet global-join cache, footprint union, build the Roman tile-master sample"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/02_controls_fetch.py
      label: "Must-return TAP controls, global vari_planetary_transit join fetch, exoplanet bulge-box cross-check (all cached in script outputs)"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/03_match.py
      label: "Footprint filter, PM propagation, 1-arcsec both-ways matching with +-60 arcsec shifted controls"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/04_lc_dip.py
      label: "Candidate-led F146 dip characterisation (T1 screen, T2 period-consistent, T3 single-event; scrambles/inverted; injections if sufficient)"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/05_disposition.py
      label: "Skydex cone, NEA TAP box, SIMBAD cone, sibling-overlap disposition"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/06_figs.py
      label: "Footprint map and host zoom figures"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/07_entry.py
      label: "This entry and tables.txt builder"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/bls_lib.py
      label: "Box/BLS/dip pipeline library copied read-only from muse_bulgetransit bls_lib.py"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/RULES.md
      label: "Frozen rules dated 2026-12-13 before any bulge cone/box count (incl. novelty gate vs muse_gaia4nss)"
    - path: findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/HANDOFF.md
      label: "Agent handoff: state, counts, failures, not-checked items"
    - path: findings/assets/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/tables.txt
      label: "Match statistics real vs shifted, per-host UNKNOWN table rows, in-box coverage-gap rows, LC verdicts, controls, NEA nearest rows, inventory and injection status"
    - path: findings/assets/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/fig_footprint.png
      label: "Footprint union map with the 3 in-box exoplanet candidates (1 in footprint, matched; 2 in box only)"
    - path: findings/assets/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/fig_host_zoom.png
      label: "Zoom at the single in-footprint host (ASOI-00486): matched tile row at 0.0096 arcsec with all reference magnitudes NaN (saturated G=11.22 star), tile edge visible"
  data_inputs: "Gaia DR4 via ESA TAP sync (gea.esac.esa.int), generic client name, sequential, 120 s/attempt (180 s for the exoplanet bulge-box cross-check), 3 attempts; queries and CSV caches written by scripts 00/02 into raw/ in the work products. The exoplanet global join (9,586 rows) is the read-only cache from muse_gaia4nss (raw/exo_joined_all.csv, sha256 in tables.txt) verified by 01_prepare.py and cross-checked by an own TAP box query. Roman inputs read-only: work/bulge2/tiles tile masters (via 01 sample build), work/bulge/lc F146 night-2 matrices, work/bulge2/footprint_grid.npz, work/exoplanet/ext NEA bulge caches. Frozen rules in RULES.md (staged), dated 2026-12-13 before any bulge-footprint row count; SIMBAD mechanics amendment recorded in HANDOFF.md."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/fig_footprint.png
      caption: 'Roman 1054 footprint union (yellow) in the survey box. Star: Gaia-ASOI-00486, the only exoplanet candidate inside the footprint union (matched at 0.0096 arcsec). Crosses: the other two in-box candidates, outside the union (coverage gaps). The vari_planetary_transit table (1,007 rows) has no row in the box.'
    - src: findings/assets/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/fig_host_zoom.png
      caption: 'Tile-master sources within 60 arcsec of ASOI-00486 (propagated position, red cross; 1-arcsec match circle). The matched Roman row is at the cross but every reference magnitude is NaN - a saturated G=11.22 star - and no F146 light-curve entry exists within 10 arcsec, hence the INSUFFICIENT-LC dip verdict. Sources fill only the south-west of the panel because the host sits at a tile edge.'
  figure: findings/assets/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/fig_footprint.png
  figure_caption: 'Footprint union and the 3 in-box DR4 exoplanet candidates; 1 in footprint.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 exoplanet candidate bulge 1054 census 2026-12-13 ASOI-00486 source 4057563292254490752
- Gaia DR4 gaiadr4.gaia_exoplanet_candidates (9595) and gaiadr4.vari_planetary_transit (1007) bulge1054 exo-bulge-20261213
summary_rows:
- label: headline result
  value: 'exoplanet candidates: 3 in box, 1 in footprint, 1 matched (0.0096 arcsec, saturated, no Roman mags); vari transit table: 0 in box'
  dim: 'The matched host ASOI-00486 (G=11.22) has no F146 LC entry within 0.5 arcsec, so its Roman dip verdict is INSUFFICIENT-LC.'
- label: real vs shifted matching
  value: 'exo real 1 vs +-60 arcsec shifts 1/1/1/1; vari real 0 vs shifts 0/0/0/0'
  dim: 'In this crowded field a 1-arcsec circle has order-unity chance occupancy; the 9.6-mas separation plus SIMBAD TYC identity carry the counterpart case.'
- label: dip disposition
  value: '1 host tested: INSUFFICIENT-LC (0 dip-consistent verdicts, 0 single-dips, 0 no-dip); injections not run (no sufficient series)'
  dim: 'SIMBAD: TYC 6840-135-1 star at 0.7 arcsec. Skydex 10-arcsec cone: 0. NEA pscomppars/toi: none within 2 arcsec.'
---

# Gaia DR4 exoplanet candidates in the Roman bulge (1054): per-host verdicts

## UNKNOWN-OBJECTS table (per-host verdicts first)

| host (DR4) | Roman match | Roman characterisation | dip verdict (frozen gates) | disposition |
|---|---|---|---|---|
| Gaia-ASOI-00486, source 4057563292254490752; origin ExoProba;PDark; solution Orbital;OrbitalAlternative; G=11.22, BP-RP=0.95, parallax 6.03 mas, PMtot 27.7 mas/yr | PRIMARY, sep 0.0096 arcsec (propagated 2017.5 to 2026.76), tile 14_30, nn_d 0.215 arcsec | tile row exists at the position but ref_F213/ref_F184/ref_F062/ref_F146/ref_F087 are all NaN (saturated bright star); crowding-suspect by nn_d | INSUFFICIENT-LC: no F146 night-2 light-curve entry within 0.5 arcsec (diagnostic: none within 10 arcsec); T1/T2/T3 not run, scrambles/inverted/injections not applicable | SIMBAD TYC 6840-135-1 [*] at 0.7 arcsec (known star); Skydex 10-arcsec cone 0 matches; NEA pscomppars/toi none within 2 arcsec (nearest 2768/5165 arcsec); known_system empty in DR4 table |
| Gaia-ASOI-04086 (269.055, -29.949; G=13.76) and Gaia-ASOI-03886 (268.668, -30.913; G=14.87, no PM) | no Roman match possible: propagated/catalogue positions are in the survey box but outside the footprint union (coverage gaps) | none | not tested (no coverage) | listed in tables.txt; not faint-source verdicts |
| gaiadr4.vari_planetary_transit (1,007 rows global, transit_period/depth/duration fields) | 0 rows in box, 0 in footprint | n/a | not tested (no hosts); nearest row is 2.89 deg from the box centre | catalogue periods quoted in tables.txt only; units/epoch of its transit fields are unstated in TAP_SCHEMA, so no epoch folding is claimed |

No planet claim is made for any row: DR4 candidates remain candidates, and Roman data here can confirm or refute a dip only under the frozen gates of RULES.md - for the single matched host those gates return INSUFFICIENT-LC because the bright saturated star has no usable F146 light-curve entry.

## Evidence

Novelty gate (on disk before freezing): muse_gaia4nss (PR1085) covers the DR4 exoplanet list only in the deep fields 1049/1062/1084 - its RULES/HANDOFF/fetch lists contain no 1054 - so the bulge remainder is not a duplicate; if that agent extends to 1054 this entry must be re-gated. TAP_SCHEMA inventory (script 00, 2026-12-13T06:27Z, before the freeze and before any bulge row count): gaiadr4.gaia_exoplanet_candidates n=9,595 (no coordinates; join to gaiadr4.gaia_source), gaiadr4.vari_planetary_transit n=1,007 (solution_id/source_id/transit_reference_time/transit_period/transit_depth/transit_duration/num_in_transit; units and epoch unstated in the schema descriptions, treated verbatim), gaiadr4.rvs_transit_description (CCD validity/arrays only; global COUNT timed out HTTP 408 three times, recorded; excluded per frozen rules - no ephemeris to test). Rules were frozen in RULES.md dated 2026-12-13 before any footprint cone/box count or Roman matching. Must-return controls passed before matching: vari and exoplanet TOP-1 joins n=1, a 0.1-deg gaiadr4.gaia_source cone at the bulge centre n=20. The exoplanet global join cache (9,586 rows, read-only reuse with hash verification) and an independent own TAP bulge-box query return the identical 3 in-box source_ids.

## Measured

- Counts: exoplanet candidates 9,586 joined global -> 3 in box (catalogue) -> 1 in footprint union -> 1 PRIMARY match (median-separation sanity: the single match is at 0.0096 arcsec). Vari transit table 1,007 global joined -> 0 in box -> 0 in footprint. Shifted controls (+-60 arcsec RA/Dec, identical matching): exo 1 per shift (1/1/1/1), vari 0 per shift.
- The matched host is bright (G=11.22) with a 6.03 mas parallax (about 166 pc at face value, inferred) and small proper motion; SIMBAD/Tycho identity at 0.7 arcsec confirms a known bright star, not a new object. Its Roman tile row has no finite magnitude in any filter and its nearest tile neighbour is 0.215 arcsec away, so even the catalogue characterisation is saturation/crowding limited - stated, not repaired by widening cuts.
- Dip characterisation (frozen RULES s5): F146 night-2 matrices (108 units, 35 exposures, about 5 h) were searched for an entry within 0.5 arcsec of the propagated host position: none. A diagnostic widening to 10 arcsec also finds no light-curve entry (the saturated source is absent from the F146 master lists), so the verdict is INSUFFICIENT-LC and the scramble/inverted/injection stages were not run (no sufficient series). This neither confirms nor refutes a dip; a forced-photometry dip test on the pixel data would be a different, unfrozen measurement and is not claimed here.
- Disposition: Skydex index cone (10 arcsec, control cone on AT 2026amvp returning it, index c6143cc7) gives 0 matches for the host. NASA Exoplanet Archive TAP box queries over the full bulge box (controls HAT-P-7 b and TOI-700 pass) return 109 pscomppars and 2 toi rows, none within 2 arcsec of the host (nearest 2768 and 5165 arcsec); the on-disk NEA bulge caches (1.2-deg cone only) also have no match. SIMBAD (Algol control pass, Harvard endpoint; first DISTANCE-form attempt timed out on both endpoints, retained in the log) returns TYC 6840-135-1 [star] at 0.7 arcsec and an X-ray-source catalogue entry at 9.8 arcsec. The DR4 row itself has empty known_system/gaia_confirmed_id fields.

## What is claimed

A census measurement only: in the Roman bulge (1054) footprint there is 1 Gaia DR4 exoplanet candidate with a Roman tile-master counterpart (ASOI-00486, saturated, no Roman magnitudes, dip verdict INSUFFICIENT-LC), 2 further candidates inside the bounding box but outside Roman coverage, and 0 vari_planetary_transit rows. No new object and no planet claim is made; the host is a SIMBAD-known bright star whose DR4 candidacy Roman F146 catalogue data cannot test.

## Not checked / limitations

- Pixel-level dip test (forced photometry) for ASOI-00486: not run - frozen rules allow pixel work only for a DIP-CONSISTENT-CATALOGUE finalist, and none exists. The latent/persistence predecessor test is therefore inapplicable (no pixel claim rests on a single exposure or visit).
- Injections: not run (no sufficient host series); the blind-search sensitivity quoted in tables.txt is muse_bulgetransit prior work, not re-measured here.
- transit_reference_time/transit_depth/transit_duration units and epoch in vari_planetary_transit are unstated in TAP_SCHEMA; no epoch folding at the catalogue reference time was performed (only period-consistency would have been used, and there are no in-footprint vari hosts).
- rvs_transit_description: global COUNT unavailable (HTTP 408 x3, recorded); the table carries no ephemeris and was excluded by frozen rules rather than queried per-object.
- The tile master is F213-defined and saturated stars have all-NaN reference magnitudes: the single host is exactly that failure mode. The two in-box non-footprint candidates are coverage gaps (footprint union = 0), not evidence of absence in Roman data.
- SIMBAD first attempt (DISTANCE/ORDER BY query form) timed out on both endpoints; the simplified circle query (Harvard endpoint, Algol control pass) is the recorded mechanics amendment in HANDOFF.md.
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products". Observed_by: Roman WFI commissioning program 1054 public products via STScI; Gaia DR4, NEA and SIMBAD read-only via TAP.
