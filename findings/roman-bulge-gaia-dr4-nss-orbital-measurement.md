---
id: roman-bulge-gaia-dr4-nss-orbital-measurement
name: "Roman bulge (1054) box x Gaia DR4 NSS orbital tables: per-system dispositions and gated anomalies"
short_description: "DR4 NSS orbital tables in Roman bulge 1054 box x tiles: per-system verdicts, anomalies gated"
claim: "Gaia DR4 NSS orbital tables (nss_two_body_orbit, nss_two_body_orbit_supp, nss_multiple_orbits, nss_multiple_orbits_supp, rvs_two_body_orbit fetched by source_id for direct-box systems (Amendment A1: server JOIN strips failed HTTP 408; rvs-only sources not checked), and bh_two_body_orbit reused from the cached 126-row gaia4nss fetch) were queried in a frozen RA 264.20-269.70, Dec -31.70..-26.70 box around the Roman program-1054 footprint, with rules frozen on 2026-12-13 before any bulge NSS count or Roman matching. Main box: 8458 rows for 7584 unique sources; in the on-disk exposure-footprint union (662081 cells, 47.69% of the grid, 12.147 deg2): 4419 rows for 3974 unique sources. Verdicts in footprint (row counts): {'MATCHED_UNREMARKABLE': 3975, 'NEARMISS_1AS': 263, 'UNMATCHED_IN_FOOTPRINT': 109, 'KNOWN-SIMBAD': 53, 'ANOMALY_CANDIDATE_CROWDED': 19}. Positions propagated from ref_epoch (fallback 2017.5) to 2026.76 and matched at 0.3 arcsec to the bulge2 tile sample (46957696 rows, read-only sibling product): 4016 main rows are PRIMARY matches overall, 4010 of them in footprint. Flux offset0 = median(G-ref_F213) = 0.038 mag over PRIMARY matches; A-flux flags |G-ref_F213-offset0|>2.5 mag and A-colour flags F062-F213 or F184-F213 outside the frozen Roman locus band. Headline anomaly candidates (in footprint, PRIMARY, both-ways, nn_d>=0.4 arcsec, ref_F213>=15.5, anomaly gate fired) that also pass fresh SIMBAD cones where checked: 0 unique sources (see Evidence for the ranked list; full per-row table in tables.txt). BH candidates in footprint: 0 rows. Controls: shifted box (Dec+5 deg) counts per table in tables.txt, +-60 arcsec position-shift match rates and a planted synthetic recovered <0.3 arcsec (controls.csv). Crowded-field chance matches at 0.3 arcsec are expected at a measurable rate (tile nn_d<0.4 arcsec fraction 0.3076), so anomaly flags are gated candidates, not new objects; no BH, binary or orbital claim beyond the tabulated DR4 solution_type is made."
claim_type: measurement
status: candidate
kind: bulge-gaia-dr4-nss-orbital-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/roman-bulge-gaia-dr4-nss-orbital-measurement/fig_sky_counts_flux.png
  figure_caption: "Left: DR4 NSS orbital systems in the bulge box propagated to 2026.76 over the 1054 footprint union cells (grey), coloured by verdict. Centre: main-box versus shifted-box (+5 deg Dec) row counts per table. Right: Gaia G versus Roman ref_F213 for PRIMARY matches with the fitted offset line; anomaly-flagged points are red X symbols."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
- Gaia DR4 gaiadr4.nss_two_body_orbit
- Gaia DR4 gaiadr4.nss_two_body_orbit_supp
- Gaia DR4 gaiadr4.nss_multiple_orbits
- Gaia DR4 gaiadr4.rvs_two_body_orbit
- Gaia DR4 gaiadr4.bh_two_body_orbit
summary_rows:
- label: "Unknown-objects verdict (headline)"
  value: "0 unique strict anomaly-candidate sources passing fresh SIMBAD; 19 unique crowded segregated anomalies; 0 BH-table rows in footprint"
  dim: "Strict headline = 0 sources (PRIMARY, both-ways, nn_d>=0.4 arcsec, ref_F213>=15.5, A-flux |G-F213-offset0|>2.5 mag with offset0=0.038, or A-colour outside the frozen locus bin). Crowded anomalies (nn_d<0.4 arcsec) pass SIMBAD where checked but sit in the chance-neighbour regime of the +-60 arcsec controls; never headline"
- label: "Box denominator (frozen)"
  value: "8458 rows, 7584 unique sources in main box; 4419 rows / 3974 sources in footprint union"
  dim: "Per-table main vs shifted-box counts in tables.txt. Outside-footprint rows are counted, not dispositioned against Roman tiles"
- label: "Footprint coverage"
  value: "Union 662081/1388356 cells = 0.4769 of grid, 12.147 deg2; in-footprint fraction of main-box rows = 0.5225"
  dim: "Footprint = union over all 14 filter/epoch layers in work/bulge2/footprint_grid.npz (read-only). Tile sample extent matches the union bbox"
- label: "Roman counterpart tiers"
  value: "PRIMARY (<=0.3 arcsec) 4016 main rows (4010 in footprint)"
  dim: "Tile sample carries no sharpness/saturation columns (A-sharp NOT CHECKED). Bright-end saturation risk is flagged via implied F213 = G-offset0 < 15.0 (tile ref_F213 p01 = 14.94)"
- label: "Known-object disposition"
  value: "Fresh SIMBAD cones (2 arcsec, canary-verified) for up to 60 ranked finalist sources; Skydex local index check (2 arcsec) for all in-footprint unique sources"
  dim: "SIMBAD hits become KNOWN-SIMBAD. NED NOT CHECKED (not queried under frozen rules). Skydex hits flagged SKYDEX_HIT in tables.txt and demote novelty wording"
- label: "Controls"
  value: "Shifted-box counts, +-60 arcsec shift match counts, CONTROL30, planted synthetic; see controls.csv in tables.txt"
  dim: "Bulge crowding (nn_d<0.4 arcsec in 30.76% of tile rows) makes chance 0.3 arcsec neighbours common; shift rates are the headline false-match measure"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054; data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia DR4 products served by ESA Gaia TAP (gea.esac.esa.int), queried read-only. Roman bulge2 tile masters and the footprint grid are earlier bulge products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054; Gaia DR4 (ESA TAP)
  release: Roman first public commissioning release; Gaia DR4 release 2026-12-02
viewer_data:
  export_pill: "Measurement: dispositioned DR4 NSS orbital census in the 1054 box; gated anomaly candidates, no new-object claim"
reproduce:
  command: "sh run_all.sh (attached code bundle) runs in order: 00_stepzero.py, 01_canary.py, 02_tap_box.py, 02c_tap_rvs_byid.py, 02b_tap_byid.py, 03_match.py, 04_simbad_skydex.py, 05_fig.py, 06_entry.py. Staged files: roman-bulge-gaia-dr4-nss-orbital-measurement.md (this entry), fig_sky_counts_flux.png (images.figure), tables.txt, code files 00_stepzero.py 01_canary.py 02_tap_box.py 02c_tap_rvs_byid.py 02b_tap_byid.py 03_match.py 04_simbad_skydex.py 05_fig.py 06_entry.py, run_all.sh, and RULES.md (frozen 2026-12-13 with Amendment A1). Query caches are regenerated by 01/02/02c/02b/04 into work/muse_gaiadr4bulgenss/raw/ as ADQL+CSV pairs (ctrl_bh_*, canary_bulge_tinybox, cone_*_main, shift_*_shift, rvs_byid_*, gaia_source_byid_*, masses_src_*, masses_supp_src_*, simbad_* and canaries), enumerated with row counts in tables.txt under query_cache_manifest. Read-only inputs not staged: the muse_gaia4nss cached inventory and bh_all.csv, the muse_gaiadr4nsslmc cached rvs/multiple_supp counts, work/bulge2/footprint_grid.npz, and work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet."
  data_inputs: "Read-only bulge2 footprint grid (exposure layers) and tile sample (ref_F213/F184/F062/F146/F087, nn_d, crowd05); Gaia DR4 TAP tables named in the claim; cached bh_two_body_orbit (126 rows) from the gaia4nss inventory; SIMBAD TAP cones in 04_simbad_skydex.py; Skydex local index via code/skydex/match.py."
---

## Evidence

Novelty was checked first on disk. muse_gaia4nss covers only the deep fields 1049/1062/1084 (no 1054 rows in its RULES/HANDOFF/code), and muse_gaiadr4bulgepm covers the 1054 cone only as a gaiadr4.gaia_source RUWE/PM screen with no orbital-table joins (zero hits for the orbital table names in its RULES/HANDOFF/code); muse_gaiadr4nsslmc covers the LMC cone only. This measurement is the bulge orbital-table remainder. Its cached TAP inventory was reused read-only for schema and global counts (bh_two_body_orbit 126, nss_two_body_orbit 5901111, supp 37603, nss_multiple_orbits 16681, nss_masses 4323300) plus the nsslmc cache for rvs_two_body_orbit (638966, no ra/dec) and nss_multiple_orbits_supp (1153); no schema was re-queried. Step-zero (Roman/footprint alone, before the freeze) measured the footprint union (662081 cells, 0.4769 of the grid, 12.147 deg2) and the tile colour locus by F213 bin. RULES.md was then frozen on 2026-12-13 before any bulge NSS box count or Roman matching: box RA 264.20-269.70 / Dec -31.70..-26.70 with a disjoint shifted box at Dec+5 deg, propagation to 2026.76, 0.3 arcsec PRIMARY radius, A-flux/A-colour gates, verdicts, finalist ranking (cap 60) and controls. BH TOP1 canaries (by source_id and 1=CONTAINS cone) precede the box queries in 01_canary.py (True / True). Box-strip TAP failures, if any: rvs_two_body_orbit_main bad_strips=['-31.70', '-31.20', '-30.70'].

## Measured

- **Box census.** 8458 main-box rows / 7584 unique sources across the frozen tables (per-table main and shifted counts in tables.txt, Figure centre). In footprint: 4419 rows / 3974 sources; outside: 4039 rows. Row verdicts in footprint: {'MATCHED_UNREMARKABLE': 3975, 'NEARMISS_1AS': 263, 'UNMATCHED_IN_FOOTPRINT': 109, 'KNOWN-SIMBAD': 53, 'ANOMALY_CANDIDATE_CROWDED': 19}; overall row verdict bases: {'OUTSIDE_FOOTPRINT': 4039, 'MATCHED_UNREMARKABLE': 3975, 'NEARMISS_1AS': 263, 'UNMATCHED_IN_FOOTPRINT': 109, 'KNOWN-SIMBAD': 53, 'ANOMALY_CANDIDATE_CROWDED': 19}.
- **BH table.** Rows in footprint: 0 (of the cached 126-row catalogue filtered locally to the box). Details:
- none in footprint
  A refuted BH candidate (refute_reason non-empty) is reported verbatim and is never called a BH here.
- **Anomaly candidates.** Strict headline candidates (PRIMARY, both-ways, nn_d>=0.4 arcsec, ref_F213>=15.5, A-flux or A-colour fired): 0 unique sources (0 passing fresh SIMBAD where checked) -- i.e. none. Segregated crowded anomalies (A-flux fired, nn_d<0.4 arcsec; ranked brightest G first, up to 25 shown; full table in tables.txt): 19 unique sources.
- Gaia 4056561735941022592 (268.291965 -29.291338, nss_two_body_orbit_supp Orbital): G=11.665 BP-RP=1.537 plx=0.841 mas P=1880.00 d ref_F213=15.024 F062-F213=nan F184-F213=nan nn_d=0.263 sep=0.284as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057383655239161984 (268.277886 -28.528355, nss_two_body_orbit Orbital): G=11.750 BP-RP=0.542 plx=0.650 mas P=111.56 d ref_F213=14.390 F062-F213=nan F184-F213=nan nn_d=0.151 sep=0.020as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056603178188881664 (268.462831 -28.988030, nss_two_body_orbit OrbitalPoorlyConstrained): G=11.897 BP-RP=0.471 plx=0.902 mas P=4614.40 d ref_F213=14.498 F062-F213=nan F184-F213=nan nn_d=0.169 sep=0.016as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057357266968156672 (268.272360 -28.867499, nss_two_body_orbit OrbitalPoorlyConstrained): G=12.298 BP-RP=0.959 plx=0.633 mas P=863.51 d ref_F213=15.136 F062-F213=nan F184-F213=nan nn_d=0.200 sep=0.012as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056614340700406144 (268.445733 -28.810506, nss_two_body_orbit OrbitalPoorlyConstrained): G=12.485 BP-RP=0.590 plx=0.673 mas P=2893.32 d ref_F213=15.674 F062-F213=nan F184-F213=nan nn_d=0.131 sep=0.009as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056459206479657984 (267.747747 -29.782595, nss_two_body_orbit Orbital): G=12.629 BP-RP=1.279 plx=1.189 mas P=43.46 d ref_F213=16.100 F062-F213=nan F184-F213=nan nn_d=0.070 sep=0.032as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057375752499349504 (268.044480 -28.685362, nss_two_body_orbit OrbitalPoorlyConstrained): G=12.647 BP-RP=1.106 plx=0.271 mas P=2590.64 d ref_F213=15.251 F062-F213=nan F184-F213=nan nn_d=0.191 sep=0.013as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057180417396465536 (267.188330 -29.970746, nss_two_body_orbit Orbital): G=13.128 BP-RP=0.963 plx=0.769 mas P=1271.11 d ref_F213=16.648 F062-F213=nan F184-F213=nan nn_d=0.307 sep=0.009as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056467212300454656 (267.659431 -29.548472, nss_two_body_orbit Orbital): G=13.147 BP-RP=0.814 plx=0.394 mas P=322.41 d ref_F213=17.428 F062-F213=nan F184-F213=nan nn_d=0.206 sep=0.009as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056434815459486592 (267.537686 -29.831573, nss_two_body_orbit Orbital): G=13.675 BP-RP=1.230 plx=0.321 mas P=1756.30 d ref_F213=16.832 F062-F213=nan F184-F213=nan nn_d=0.209 sep=0.032as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056473676332594816 (267.718121 -29.481986, nss_two_body_orbit OrbitalPoorlyConstrained): G=13.881 BP-RP=1.050 plx=0.403 mas P=2953.34 d ref_F213=17.595 F062-F213=nan F184-F213=nan nn_d=0.163 sep=0.007as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056402066244370816 (268.163262 -29.876465, nss_two_body_orbit Orbital): G=13.968 BP-RP=0.880 plx=0.416 mas P=1791.80 d ref_F213=18.187 F062-F213=nan F184-F213=nan nn_d=0.191 sep=0.008as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056442237164830976 (267.956524 -29.894049, nss_two_body_orbit Orbital): G=14.185 BP-RP=1.118 plx=0.761 mas P=660.36 d ref_F213=17.967 F062-F213=nan F184-F213=nan nn_d=0.064 sep=0.013as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056587956817225984 (268.439995 -29.163422, nss_two_body_orbit Orbital): G=14.616 BP-RP=1.168 plx=1.358 mas P=934.17 d ref_F213=17.394 F062-F213=nan F184-F213=nan nn_d=0.268 sep=0.010as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057221752156747264 (267.467120 -29.445539, nss_two_body_orbit Orbital): G=14.834 BP-RP=1.466 plx=0.341 mas P=1519.31 d ref_F213=17.689 F062-F213=nan F184-F213=nan nn_d=0.045 sep=0.015as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057221752156844800 (267.468540 -29.438857, nss_two_body_orbit Orbital): G=14.967 BP-RP=1.239 plx=0.399 mas P=518.38 d ref_F213=18.352 F062-F213=nan F184-F213=nan nn_d=0.340 sep=0.018as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057221855235944064 (267.443559 -29.448556, nss_two_body_orbit OrbitalPoorlyConstrained): G=14.971 BP-RP=1.444 plx=0.703 mas P=1347.74 d ref_F213=18.649 F062-F213=nan F184-F213=nan nn_d=0.224 sep=0.009as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4057218904626182400 (267.591386 -29.495460, nss_two_body_orbit Orbital): G=15.197 BP-RP=1.729 plx=0.491 mas P=575.38 d ref_F213=17.790 F062-F213=nan F184-F213=nan nn_d=0.061 sep=0.017as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
- Gaia 4056573319563343488 (268.049531 -29.161554, nss_two_body_orbit Orbital): G=15.974 BP-RP=2.111 plx=0.324 mas P=1385.45 d ref_F213=12.921 F062-F213=nan F184-F213=nan nn_d=0.230 sep=0.010as; verdict=ANOMALY_CANDIDATE_CROWDED (passes SIMBAD)
  offset0 = median(G-ref_F213) over PRIMARY matches with both finite = 0.038 mag (n=708 of 4016 PRIMARY rows; the rest lack a finite ref_F213 or G in the tile/gaia_source join). All segregated anomalies above are A-flux only (no finite F062/F184 colour on the matched tile row, so A-colour could not fire). They pass fresh SIMBAD cones where checked but are NOT headline candidates: with nn_d<0.4 arcsec the Roman neighbour is plausibly a chance alignment, consistent with the +-60 arcsec shift match rates in controls.
- **Controls.** control,n_infootprint,match_0p3as,sep_as,roman_idx
shift_RA+60as,4419,385,,
shift_RA-60as,4419,381,,
shift_Dec+60as,4419,374,,
shift_Dec-60as,4419,407,,
CONTROL30_Dec+30as,4419,359,,
REAL_primary,4419,4010,,
shifted_box_primary_total,6515,0,,
planted_synthetic,1,1,1.1789130245221146e-08,10866.0

  The +-60 arcsec shifts re-match the same in-footprint positions against the same dense tile sample; their PRIMARY counts are the chance-neighbour rate for the headline anomaly gates. The shifted box (Dec+5 deg) is disjoint from the main box and from the tile extent, so its near-zero match count is expected and is reported as a density control, not as the primary false-match estimate.
- **Known-object checks.** Fresh SIMBAD TAP cones (2 arcsec) for ranked finalists (cap 60 unique sources; canary Abell 3128 must-return, pass): see simbad_disposition in tables.txt (53 in-footprint rows became KNOWN-SIMBAD). Skydex local index (2 arcsec, existing index commit recorded in skydex_match_stdout.txt in work) for all 3974 in-footprint unique sources: 19 source(s) hit existing Skydex findings (roman-gaia-dr4-dormant-bh-remnant-candidates and gaia-dr4-astrometric-eclipses; full match list in tables.txt) and are flagged SKYDEX_HIT -- those sources are not new here. NED was not queried under the frozen rules (NOT CHECKED). TNS was not checked (persistent stellar/binary systems, not transients).

## Inferred

The defensible reading is narrow. Gaia DR4 orbital solutions projected on the bulge box fall on an extremely crowded Roman tile sample (47M rows over 12.1 deg2; 30.76% of tile rows have a neighbour within 0.4 arcsec), so a 0.3 arcsec Roman neighbour is often a chance alignment unless the +-60 arcsec shift controls say otherwise for that subset; the gates above (both-ways, nn_d>=0.4 arcsec, flux and colour consistency with the Gaia primary) are designed to isolate the minority of systems whose Roman counterpart is plausibly the Gaia source itself and whose Roman flux/colour is inconsistent with that Gaia primary. Any anomaly candidate surviving all gates is a candidate for follow-up (unsaturated photometry, pixel stamps), not a demonstrated new object, and its DR4 orbital class is a catalogue value quoted from solution_type/subtype, not re-derived here. Systems outside the footprint union, and bright systems whose implied F213 falls below the tile sample bright truncation (saturation_risk_bright flag), cannot be dispositioned against the primary tile sample and are counted as such.

## Confidence

High confidence in the box denominator and per-table counts where strips completed (direct TAP box queries with canaries, cached responses; strip failures listed above). High confidence in the BH disposition for the cached 126-row table filtered locally. Moderate confidence in PRIMARY match identification (0.3 arcsec separations verified by the planted synthetic and by the +-60 arcsec shift rates in controls). Low confidence in any individual anomaly candidate as a novel object: dense-field chance alignment and saturated/crowded tile photometry can produce exactly the A-flux/A-colour signatures, which is why crowded/not-both-ways cases are segregated and SIMBAD/Skydex checks gate the headline list.

## Left out

- Scoped-out DR4 tables inventoried in caches but not box-queried: nss_acceleration_astro(+supp), nss_resolved_pair(+supp), nss_non_linear_spectro, nss_vim_fl, nss_multiplicity, lmc_smc_members, gaia_exoplanet_candidates standalone, rv_combined_orbital_solutions, rv_constrained_single/multiple_systems, resolved_pair_orbit. Their global counts sit in the cached inventories cited above.
- Pixel stamps, wing photometry for saturated counterparts, and Roman orbit/light-curve fitting: not done; this is a catalogue-level cross-match. The latent-image test is inapplicable to multi-exposure tile masters and no claim rests on a single exposure (stated, per frozen rules).
- Sharpness/extent anomaly gate (A-sharp): NOT CHECKED -- the tile sample carries no sharp/ext columns.
- NED disposition: NOT CHECKED (not queried under frozen rules). SIMBAD for in-footprint sources beyond the capped ranked finalist set: not fresh-checked (stated here; those rows keep their pre-SIMBAD verdicts, with ANOMALY_UNCHECKED labelling where applicable).
- Sources in the box but outside the footprint union are counted per table in tables.txt but receive no Roman disposition.

## Open questions

- Do the headline anomaly candidates survive at pixel level (a point source at the propagated position in L3 coadds) with unsaturated colours, or are they crowded-field chance neighbours?
- Would the scoped-out acceleration/resolved-pair tables add bulge systems with fainter, unsaturated Roman counterparts that this orbital-table census misses?
- Can the tiles_sat bright sample (excluded from the primary tile sample) disposition the saturation_risk_bright systems in footprint?

## Reproduce

The attached code bundle contains the dated frozen rules, step-zero footprint/locus audit, canaries, box and by-id TAP queries with all ADQL/CSV caches regenerated into raw/, the matching and disposition scripts, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle (counts_by_table, controls, the full in-footprint master table, SIMBAD dispositions, inventory counts, colour locus, Skydex matches, and the query-cache manifest).
