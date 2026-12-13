---
id: roman-bulge-colour-change-search
name: "Roman bulge (1054) sources with cross-epoch colour changes"
short_description: "Bulge 1054 colour changers: 416 screen passers, 21 pixel PASS, 9 unknown"
claim: "Cross-epoch delta-colour search in Roman bulge program 1054. Two frozen sub-samples: SEP core, primary colour F146-F213 between E1 (2026-09-15/16) and E2 (2026-09-29/30); OCT wide, primary colour F184-F213 between E3 (2026-10-07/08) and E5 (2026-10-19/20). Epoch magnitudes are the bulge2 tile zero-point-corrected per-epoch filter magnitudes (ref+r) for F213-master sources; errors are the tile empirical scatters inflated by split-half repeat factors (audit) plus a 0.025 mag per-epoch-filter floor. Frozen screen: at least 1 tile measurement in each primary filter at each epoch (OCT E5 maximum is 1 by construction; SEP E1 F213 uses the odd-half rb value), reference mags 15-22, nn>=1.5 arcsec, epoch sigma_C<=0.12 mag, delta-colour D>=0.35 mag and S>=6. Screen passers: 416 (SEP 0, OCT 416); pixel vetting (L2 ranged reads, r=4 px apertures, both filters at both epochs) of up to 24 ranked finalists: 21 PASS. Disposition against Skydex (5 arcsec), Gaia DR4 vari TAP cones with controls (propagated match <1 arcsec), and SIMBAD cones with Sirius control (counterpart <2 arcsec) leaves 9 UNKNOWN object(s). No physical class is claimed."
claim_type: "candidate list"
status: candidate
kind: cross-epoch-colour-change-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-bulge-colour-change-search/fig_epoch_colours.png
    label: "Epoch primary colours with errors for the 24 pixel-vetted finalists (SEP left, empty: no SEP passers; OCT right). Frozen screen requires a colour change of at least 0.35 mag at at least 6 sigma."
  - src: findings/assets/roman-bulge-colour-change-search/fig_D_vs_S.png
    label: "Delta-colour versus significance for sampled eligible sources (points) and screen passers (x), per subfield. Red dashed lines are the frozen gates."
  - src: findings/assets/roman-bulge-colour-change-search/montage_finalists.png
    label: "L2 pixel stamps (25x25 px) for finalists at both epochs in both primary filters, catalogue position marked. Verdict in each panel title; viewed before verdicts were finalised."
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-colour-change-search/fig_D_vs_S.png
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Sources with primary measurements at both epochs
  value: "{'SEP': {'sources_present': 427956, 'elig': 7326}, 'OCT': {'sources_present': 11004857, 'elig': 1914526}}"
  dim: "At least 1 tile measurement in each primary filter at each epoch (SEP E1 F213: odd-half rb)"
- label: Frozen screen passers (D>=0.35 mag, S>=6)
  value: "416"
  dim: "SEP: 0, OCT: 416; controls in Measured"
- label: Pixel PASS (both filters, both epochs)
  value: "21"
  dim: "Of 24 finalists vetted (cap 24); montage viewed"
- label: UNKNOWN objects
  value: "9"
  dim: "Pixel PASS with no Skydex <5 arcsec hit, no Gaia DR4 vari propagated match <1 arcsec, no SIMBAD counterpart <2 arcsec; no class claimed"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-series survey); data processed and served by the Roman Science Operations Center at STScI (MAST). On-disk bulge/bulge2 tile products reused read-only; L2 pixel checks by ranged reads from the public bucket."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order (audit, catalogue screen, controls/injections, pixel vetting, Gaia DR4/SIMBAD/Skydex disposition, figures and this entry)."
  data_inputs: "Read-only on-disk bulge2 tile products work/bulge2/tiles and compact catalogues work/bulge/cat, work/bulge2/cat, work/bulge/lc; exposures_1054.csv; public bucket L2 calibrations by ranged reads for finalists; ESA Gaia DR4 TAP and Harvard SIMBAD TAP cones for finalists; Skydex index in this repository"
---

## Evidence

Novelty was checked first (2026-12-13). muse_deepcolvar (PR1356) is the cross-epoch delta-colour census of the deep fields 1049/1062/1084 and muse_kepcolvar covers only the Kepler-tile program-1043 overlap sub-tile (program 1087 is single-filter F146, so no delta-colour is possible there); neither searches bulge program 1054. The earlier bulge chromatic work (code/bulge/12_multiband.py, 26_chromatic_control.py) measured two-epoch F146-vs-F213 change ratios for a single microlensing candidate field and catalogued variables, not a bulge-wide delta-colour census with frozen gates. Rules were frozen 2026-12-13 in the dated RULES.md in the attached code bundle after an audit of filter-repeat geometry, on-disk catalogue completeness and split-half repeat scatter only, and before any per-source delta-colour statistic. Audit result, stated plainly: filter pairs repeat across nights only within two disjoint epoch sets -- SEP (E1 2026-09-15/16 and E2 2026-09-29/30: F087, F146, F213 over a small core) and OCT (E3 2026-10-07/08 and E5 2026-10-19/20: F062, F184, F213 over the wide mosaic); the E4 filters F106/F129/F158 occur on E4 (2026-10-12) only, so no cross-epoch colour exists for them. The frozen primary pairs are SEP F146-F213 and OCT F184-F213 (OCT choice from audit completeness/scatter, not from colour changes; F062-F184 and other secondary pairs are diagnostics only for finalists). E1 exposures are partly trailed/degraded (bulge work quality tables; the tile stage uses 0.4-arcsec aperture magnitudes for E1) -- this is in the tile errors and is why E1 sources must also pass the epoch sigma gate.

## Measured

Funnel (frozen cuts, in order): sources meeting the measurement-count requirement per subfield ("sources_present" in tables) and eligible sources after the magnitude, neighbour and sigma gates are in tables.txt. Screen passers: 416 total (SEP 0, OCT 416). Controls (frozen, seeded, per subfield): magnitude-bin colour-vector permutation, wrong-star filter pairing (5 realisations each), and catalogue-level one-epoch colour-jump injections (0.30/0.50/0.80 mag, 1000 trials each amplitude per subfield). SEP: real 0 passers vs vecperm 0-1 and wrong-star 2-4 per realisation. OCT: real 416 vs vecperm 412-419 and wrong-star 483-499. There is therefore no population excess of colour changers over controls in either subfield; the UNKNOWN objects below are individual pixel-passing outliers in a control-consistent tail, stated plainly. Injected one-epoch jumps of 0.30/0.50/0.80 mag are recovered at SEP 0.001/0.031/0.961 and OCT 0.004/0.991/1.000 (1000 trials each), which is the sensitivity statement, not a detection claim. Full control output is in tables.txt.

Pixel vetting (capped at 24 ranked finalists): representative highest-S/N clean detection per (epoch, filter) from the on-disk compact catalogues (F146 representatives from the bulge light-curve matrices), L2 ranged-read r=4 px aperture photometry, centroid offsets, per-exposure neighbour guard (no other detection within 1.5 arcsec), split-half tile replication per finalist, and a same-programme latent-predecessor estimate (back-1/back-2 same-detector exposures). PASS requires the pixel colour change to have the catalogue sign, at least half the catalogue amplitude and at least 0.15 mag, centroid offsets below 0.33 arcsec, and no latent estimate at or above 20 per cent of the aperture deviation. Montages were viewed; morphology anomalies override an automated PASS.

Disposition (2026-12-13): Skydex index cones at 5 arcsec returned 0 hits for all 24 finalists (existing index, not rebuilt by this agent). Fresh Gaia DR4 vari_summary TAP cones at 5 arcsec passed both must-return controls (Sirius gaia_source cone 5 rows; M13 vari_summary cone 21,618 rows) and were propagated with DR4 proper motions to the program-1054 median epoch; seven cones first returned HTTP 503 and were retried with a two-step query (amendment A3), after which no Gaia disposition remained failed. SIMBAD Harvard TAP cones passed the Sirius control (alf CMa returned). Of the 21 pixel-PASS finalists, 11 have a SIMBAD counterpart within 2 arcsec (all 11 are OGLE-named bulge eclipsing-binary entries) and 9 have a Gaia DR4 vari_summary propagated match within 1 arcsec (8 overlap); 12 are excluded by at least one of those, leaving the 9 UNKNOWN objects below. Per-finalist separations are in tables.txt.

## UNKNOWN-OBJECTS

- OCT 18_44_8873: RA 266.40219 Dec -27.13489, primary colour F184-F213, catalogue delta-colour 1.053 mag (S=18.730, epochs E5 to E3), pixel delta-colour 0.926 mag, reference mags 18.141/18.264, nn 2.303 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest OGLE BLG-ECL-93596 at 32.396 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 5_25_10197: RA 264.93988 Dec -29.05287, primary colour F184-F213, catalogue delta-colour 0.931 mag (S=17.230, epochs E5 to E3), pixel delta-colour 0.976 mag, reference mags 18.073/17.948, nn 1.614 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest 2MASS J17394520-2903192 at 10.069 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 11_35_15500: RA 265.66039 Dec -28.05566, primary colour F184-F213, catalogue delta-colour 0.872 mag (S=16.238, epochs E3 to E5), pixel delta-colour 0.798 mag, reference mags 17.479/18.101, nn 1.617 arcsec; Gaia DR4 vari: cone_hit_prop_ge1arcsec; SIMBAD: field_neighbours_only nearest 2MASS J17423813-2803238 at 6.129 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 13_29_12783: RA 265.82963 Dec -28.67448, primary colour F184-F213, catalogue delta-colour 0.858 mag (S=15.967, epochs E5 to E3), pixel delta-colour 0.927 mag, reference mags 18.462/17.969, nn 1.603 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest CD-28 13479 at 7.763 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 26_37_15910: RA 267.31640 Dec -27.88865, primary colour F184-F213, catalogue delta-colour 0.800 mag (S=14.425, epochs E3 to E5), pixel delta-colour 0.712 mag, reference mags 18.243/18.463, nn 1.602 arcsec; Gaia DR4 vari: cone_hit_prop_ge1arcsec; SIMBAD: field_neighbours_only nearest AGAL G001.318-00.142 at 24.907 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 14_23_42633: RA 265.94500 Dec -29.20488, primary colour F184-F213, catalogue delta-colour 0.791 mag (S=13.820, epochs E3 to E5), pixel delta-colour 0.704 mag, reference mags 18.725/18.928, nn 1.802 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest ISOGAL-P J174350.7-291216 at 51.066 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 15_28_7622: RA 266.04885 Dec -28.74623, primary colour F184-F213, catalogue delta-colour 0.718 mag (S=13.648, epochs E5 to E3), pixel delta-colour 0.847 mag, reference mags 17.662/17.389, nn 1.544 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest [BCM2019] b333 314  53233 at 19.818 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 10_19_15938: RA 265.45022 Dec -29.61615, primary colour F184-F213, catalogue delta-colour 0.732 mag (S=13.612, epochs E3 to E5), pixel delta-colour 0.524 mag, reference mags 17.879/18.178, nn 2.091 arcsec; Gaia DR4 vari: NO_MATCH_5arcsec; SIMBAD: field_neighbours_only nearest [RHI84] 10-376 at 29.394 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.
- OCT 19_45_12184: RA 266.49983 Dec -27.07125, primary colour F184-F213, catalogue delta-colour 0.763 mag (S=13.581, epochs E3 to E5), pixel delta-colour 0.752 mag, reference mags 18.365/18.557, nn 2.089 arcsec; Gaia DR4 vari: cone_hit_prop_ge1arcsec; SIMBAD: field_neighbours_only nearest 2MASS J17455842-2704148 at 20.538 arcsec; no Skydex hit within 5 arcsec. No physical class is claimed.

## Inferred

What is established is measured only: tile epoch colours and their changes under the frozen error model, pixel aperture colours at both epochs, and catalogue dispositions. What is NOT established: any physical class, period or mechanism for any object; whether the change is a step or a single-epoch excursion (each sub-sample has only 2 epochs); and behaviour in filters outside the primary pair.

## Confidence

Moderate for the catalogue measurements (frozen gates, controls and injections bundled; errors use measured split-half repeat factors rather than nominal catalogue errors, plus a 0.025 mag floor above the within-visit drift and colour-offset systematics measured elsewhere). Pixel verdicts rest on single representative exposures per (epoch, filter); a representative-exposure artefact that also lifted the epoch value in the same direction cannot be excluded from pixels alone, which is why the epoch-median screen, the split-half diagnostic and the control counts are reported together. Gaia DR4 and SIMBAD dispositions are only as complete as their cones and controls on the query date; in the reddened bulge a Gaia non-detection is a sensitivity statement, not proof of constancy.

## Left out

- E4 (F106/F129/F158, 2026-10-12 only) cannot form a cross-epoch colour and is not searched; stated limitation.
- Mixed-pair colours spanning SEP and OCT epochs (for example F146-F213 at E2 against F184-F213 at E3) are not a single colour and are not searched.
- Secondary pairs (SEP F087 colours; OCT F062 colours) are not used for selection; at most they are recorded as diagnostics for finalists.
- Latent test uses same-programme predecessors only (cross-programme predecessors on the same detector not checked).
- Gaia DR4 disposition covers vari_summary rows in 5-arcsec cones propagated to the Roman epoch; variables below Gaia sensitivity in the bulge are not excluded by a NO_MATCH.
- SIMBAD disposition is a 60-arcsec TOP-50 cone; wide hits are field neighbours, not counterparts.
- No spectrum, period or physical classification is attempted. Nothing was submitted anywhere beyond read-only catalogue cones.

## Open questions

- Do any UNKNOWN objects show the same-sign change in a secondary pair, which would separate a sustained colour-state change from a single-epoch excursion?
- Forced pixel photometry at all epochs (rather than representative exposures) would test pixel-versus-tile agreement exposure by exposure.

## Reproduce

The attached code bundle contains the frozen dated rules, audit, catalogue screen, controls/injections, pixel vetting (with the ranged-read L2 reader copied read-only from muse_deepcolvar), disposition cones, figure/entry generator, run_all.sh and the staging script. Every number in this entry is in the attached tables bundle.
