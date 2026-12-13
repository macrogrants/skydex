---
id: roman-supersoft-xray-provenance-reanalysis-limits
name: 'Roman commissioning COSMOS and EDFS: supersoft-provenance X-ray subset reanalysis, classification statistics and limits'
short_description: 'Provenance-only reanalysis of PR 761 X-ray matches: no fluxes, so no supersoft selection is measurable'
claim: 'Reanalysis of the wave-3 SIMBAD X-ray counterparts in PR 761 (roman-cosmos-edfs-xray-counterpart-search-limits) under a frozen 2026-12-13 provenance-proxy subset definition. The wave-3 tables carry only main_id, position and otype X for the 115 footprint sources (113 in COSMOS program 1049, 2 in EDFS program 1062); they contain no X-ray fluxes, band fluxes, hardness ratios or temperatures, so no supersoft or blackbody-like selection is measurable and none is claimed. The frozen subset S_softprov (XMM/ROSAT-labelled SIMBAD names with no Chandra-labelled row within 3 arcsec) turns out to be exactly the 77 XMM/ROSAT-labelled rows (1049: XMMC 64, XMMU 8, 2XMM 1, 1RXS 2; 1062: 1RXS 2), because no XMM/ROSAT row has a Chandra-labelled neighbour within 65 arcsec and fresh SIMBAD cones contain a Chandra-labelled X row for 0 of 77 members. Catalogue presence therefore does not establish that these sources lack hard counterparts. At the wave-3 primary <=1 arcsec tier, S_softprov in 1049 gives 15 real against a shifted-control mean of 6.75 (9, 9, 4, 5) at <=3 arcsec 51 against 39.0; the Chandra-labelled comparison group gives 16 against 1.75 at <=1 arcsec, a difference confounded by XMM positional errors of 1-3 arcsec versus sub-arcsecond Chandra positions. The 17 subset counterparts within 1 arcsec classify as X-only 13, host-galaxy 3, known-AGN-like 1: none is an unclassified or stellar candidate, so under the frozen rules no pixel checks were run and no new counterpart population is claimed. VizieR survey flux tables were retried once on 2026-12-13 (60 s TAP_SCHEMA control) and remained unreachable: not checked.'
claim_type: null-result
status: candidate
kind: supersoft-provenance-xray-reanalysis-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-supersoft-xray-provenance-reanalysis-limits/tier_counts.png
    label: 'Real (blue) against mean of four +-40 arcsec shifted controls (grey, dots are the individual shifts) for the provenance subsets at <=1 arcsec (left) and <=3 arcsec (right). The Chandra-labelled group in 1049 has the higher <=1 arcsec rate, expected from its smaller positional errors; catalogue presence does not measure hardness.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Parent entry roman-cosmos-edfs-xray-counterpart-search-limits (PR 761)
summary_rows:
- label: Subset definition and counts
  value: 'S_softprov 77 (1049: XMMC 64, XMMU 8, 2XMM 1, 1RXS 2; 1062: 1RXS 2); Chandra-labelled comparison 38 (1049 only); other prefixes 0'
  dim: 'Frozen 2026-12-13 in the bundled RULES before subsetting; SIMBAD main_id prefix plus a 3 arcsec co-listing test that no row comes within 65 arcsec of passing'
- label: Hardness information
  value: 'None in hand: no fluxes, band fluxes, hardness ratios or temperatures in the wave-3 tables'
  dim: 'Subset is a catalogue-provenance proxy only; absence of a Chandra-labelled SIMBAD row is not evidence of a soft spectrum'
- label: Real against shifted controls, <=1 arcsec
  value: '1049 S: 15 vs 6.75 mean (9, 9, 4, 5); 1049 C: 16 vs 1.75 (1, 3, 3, 0); 1062 S: 2 vs 1.25 (n=2)'
  dim: 'Wave-3 +-40 arcsec shifts and deduplicated Roman cuts reused read-only; excess at <=1 arcsec is positional-accuracy confounded between label groups'
- label: Real against shifted controls, <=3 arcsec
  value: '1049 S: 51 vs 39.0; 1049 C: 21 vs 15.25; 1062 S: 2 vs 1.75'
  dim: 'Wave 3 showed most 1-3 arcsec matches are chance alignments at these catalogue densities'
- label: Classifications of <=1 arcsec subset counterparts
  value: 'X-only 13, host-galaxy 3, known-AGN-like 1 (17 total; F062-F158 measured for 10 of them in 1049/1062 wave-3 filtinfo, range 0.20 to 3.50 mag where present)'
  dim: 'Wave-3 SIMBAD/NED 3 arcsec cones at Roman positions reused (74/74 answered in wave 3); X-only means the nearest SIMBAD type within 1 arcsec is the X source itself'
- label: ROSAT sub-subset
  value: '4 rows labelled 1RXS (2 per field): 1062 both match within 1 arcsec as X-only extended red counterparts (wave 3); 1049 one at 1.52 arcsec (1-3 arcsec low-confidence tier), one beyond 3 arcsec'
  dim: 'ROSAT positional errors are ~10-30 arcsec, so arcsec-tier matching is not expected to isolate true counterparts for these rows'
- label: Fresh checks 2026-12-13
  value: 'SIMBAD cones 77/77 answered (M31 control OK); 0/77 contain a Chandra-labelled X row; VizieR TAP_SCHEMA retry timed out at 60 s'
  dim: 'Cones 3 arcsec (30 arcsec for 1RXS); the two 1049 1RXS self rows were absent from TOP-20 cone returns but name queries confirm them at the wave-3 coordinates; NED not re-queried (wave-3 cones reused)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1062; data processed and served by the Roman Science Operations Center at STScI (MAST). X-ray source positions and classifications: SIMBAD Harvard mirror TAP (fresh cones 2026-12-13) and wave-3 SIMBAD/NED cones; parent matching in PR 761.'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1062
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No supersoft selection measurable without fluxes; provenance subset = the 77 XMM/ROSAT-labelled rows; no new counterpart population; VizieR not checked'
  plot:
    mode: line
    x_label: Separation upper edge to nearest Roman source (arcsec)
    y_label: Cumulative count of sources
    y_ref: 0.5
    series:
    - label: "1049 S_softprov real (75 sources)"
      color: "#257de0"
      points: [[1, 15], [3, 51]]
    - label: "1049 S_softprov shifted +-40 arcsec mean of 4"
      color: "#e07b2a"
      points: [[1, 6.75], [3, 39.00]]
    - label: "1049 C_hardprov real (38 sources)"
      color: "#2ca02c"
      points: [[1, 16], [3, 21]]
    - label: "1049 C_hardprov shifted mean of 4"
      color: "#9467bd"
      points: [[1, 1.75], [3, 15.25]]
    - label: "1062 S_softprov real (2 sources)"
      color: "#d62728"
      points: [[1, 2], [3, 2]]
    - label: "1062 S_softprov shifted mean of 4"
      color: "#8c564b"
      points: [[1, 1.25], [3, 1.75]]

reproduce:
  command: 'sh findings/code/roman-supersoft-xray-provenance-reanalysis-limits/run_all.sh'
  files:
  - path: findings/code/roman-supersoft-xray-provenance-reanalysis-limits/run_all.sh
    label: 'Pipeline driver: subset rebuild (01), fresh SIMBAD cones + VizieR retry (02), summary/figure/entry/tables (03)'
  - path: findings/code/roman-supersoft-xray-provenance-reanalysis-limits/RULES.md
    label: 'Frozen 2026-12-13 rules and dated amendment A1'
  - path: findings/code/roman-supersoft-xray-provenance-reanalysis-limits/tables.txt
    label: 'Bundled tables: subset membership and matches, tier counts, fresh cones, Skydex matches, logs'
---

# A provenance-proxy reanalysis of the PR 761 X-ray counterparts: the supersoft subset cannot be selected without fluxes, and the 77 XMM/ROSAT-labelled sources have no unclassified Roman counterpart within 1 arcsec. This is a classification-statistics and limits follow-up to `roman-cosmos-edfs-xray-counterpart-search-limits` (PR 761); it claims no new counterpart population and no supersoft source.

## What was inherited, and the honest hardness limit

Wave 3 (PR 761) matched SIMBAD `basic` rows with otype X inside the Roman cell-union footprints to deduplicated Roman catalogue sources: 113 sources in COSMOS (program 1049, 0.990 deg2) and 2 in EDFS (program 1062, 0.602 deg2), with the only excess at <=1 arcsec (1049: 31 real vs 8.5 shifted mean). Those tables contain only `main_id, ra, dec, otype`. There are no X-ray fluxes, no soft/medium/hard band fluxes, no hardness ratios and no temperatures in the data reused here, and the Chandra/XMM/eROSITA survey tables that would carry them were unreachable via VizieR TAP in wave 3 and again on the single frozen retry on 2026-12-13 (TAP_SCHEMA control, 60 s connect timeout; recorded not checked, no scraping). Accordingly this reanalysis does not select supersoft or blackbody-like sources: it tests, under rules frozen on 2026-12-13 before any subset count was computed (bundled RULES, section 0 discloses the wave-3 results seen), whether the catalogue-presence proxy "XMM/ROSAT-labelled and no Chandra-labelled SIMBAD row within 3 arcsec" isolates a subset with Roman counterparts of a distinct classification. It does not: no XMM/ROSAT-labelled row has any Chandra-labelled row within 65 arcsec in either footprint list, and fresh SIMBAD cones for all 77 subset members (3 arcsec; 30 arcsec for the four 1RXS rows) contain a Chandra-labelled X row for 0 of 77 (self row present in the cone return for 75; the two 1049 1RXS rows fell outside the TOP-20 cone returns but name queries confirm both in SIMBAD basic at exactly the wave-3 coordinates; M31 must-return control returned its row). In SIMBAD `basic` main_id space the two provenance prefix sets are disjoint, so absence of a Chandra-labelled row carries no hardness information and may reflect compilation and cross-identification choices. The subset is therefore reported for what it is: the 77 XMM/ROSAT-labelled rows (1049: XMMC 64, XMMU 8, 2XMM 1, 1RXS 2; 1062: 1RXS 2), against a 38-row Chandra-labelled comparison group that exists only in 1049.

## Roman matches: real against shifted controls, by provenance group

Reusing the wave-3 deduplicated Roman sources and the four +-40 arcsec shifted controls read-only (same cuts: det_significance >= 5, psf_flux > 0, psf S/N >= 3), at the primary <=1 arcsec tier the subset gives 15 real in 1049 against shifted counts 9, 9, 4, 5 (mean 6.75, excess 8.25), and the Chandra-labelled group gives 16 against 1, 3, 3, 0 (mean 1.75, excess 14.25). At <=3 arcsec the counts are 51 vs 39.0 (subset) and 21 vs 15.25 (comparison), where wave 3 showed most 1-3 arcsec matches are chance. In EDFS both subset sources (both 1RXS) match within 1 arcsec real and 1-2 of 2 under shifts: no measurable excess at n=2. The higher <=1 arcsec rate of the Chandra-labelled group (16/38 vs 15/75) is expected from positional accuracy alone (Chandra sub-arcsecond vs XMM 1-3 arcsec; ROSAT ~10-30 arcsec) and must not be read as a hardness difference: the four ROSAT-labelled rows illustrate the point, with the two 1049 1RXS sources at 1.52 arcsec (the low-confidence 1-3 arcsec tier) and beyond 3 arcsec, so arcsec-tier matching cannot isolate their true counterparts. Per-object separations, colours and sizes are in the bundled tables.

## Classifications, and why no pixel checks were run

The 17 subset counterparts within 1 arcsec (15 in 1049, 2 in 1062) classify, from the wave-3 SIMBAD/NED cones at the Roman positions and the wave-3 per-filter Roman sizes, as: X-only 13, host-galaxy 3, known-AGN-like 1. F062-F158 colours are measured for 10 of the 17 (range 0.20 to 3.50 mag); colour is reported descriptively and no temperature is inferred from it. The frozen novelty rule required an excess plus at least one unclassified or stellar <=1 arcsec counterpart before any pixel work; there are none, so no cutouts were downloaded and no new subset is claimed. The Skydex index (match.py, 10 arcsec, 2026-12-13) returns 17 hits in 6 findings for the 77 subset positions, all bulk-table rows of other entries at >= 2.10 arcsec and none a primary-object match to a subset counterpart. Latent-image test: inapplicable, as in wave 3, because no claim rests on a single date or visit (all positions are multi-visit catalogue sources); stated here per the common brief.

## What was not checked

- X-ray fluxes, hardness ratios, blackbody temperatures and survey completeness: not checked. VizieR TAP was retried once as frozen (60 s) and timed out on connect; SIMBAD/NED carry no such fluxes in the queries used.
- NED: not re-queried fresh; classifications reuse the wave-3 NED cones (74/74 answered in wave 3), recorded as reuse rather than a new check.
- Pixel-level verification and forced photometry: not run, because the frozen precursor criteria failed (no unclassified/stellar <=1 arcsec counterpart). Wave 3 already forced one subset-relevant position (XMMC 10804, no central source in the F158 L3 coadd); that result is inherited from PR 761, not repeated.
- Any statement that subset members lack hard X-ray counterparts: not established and not claimed. Establishing it needs the survey flux tables above, with band fluxes and positional errors per source.
