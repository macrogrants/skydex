---
id: gaia-dr4-sextuple-and-new-quintuples
name: Gaia DR4 sextuple candidate 5616018941846823424 + 23 new quintuples
batch_count: 25
short_description: New 6-star system (two triples, 144 pc) and 23 new 5-star systems from Gaia DR4, none in the MSC
claim: A blind Gaia DR4 search (5.36 M stars within 200 pc) finds a new robust six-star system around Gaia DR4 5616018941846823424 (two co-moving triples 27,800 AU apart at 144 pc), 23 robust five-star systems absent from the MSC and Skydex, and an upgrade of MSC 05297-0048 from four to five stars; every system passes a whole-system chance test (at most 2 of 1000 field shuffles give even one matching companion) and every hidden companion pair is dynamically stable.
claim_type: new discovery
status: candidate
kind: hierarchical-multiple-star
moving: false
discoverer: Sam Shapley (@samshapley)
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: 60" (~8,700 AU at 144 pc)
  figure: null
coords:
  ra_deg: 109.730639
  dec_deg: -26.736634
  epoch_mjd: 57936.0
identifiers:
- CD-26 4169 (lead system, star A)
- Gaia DR4 5616018941846823424
- Gaia DR4 3220337139620598784
- Gaia DR4 5885915442658792576
- Gaia DR4 278601888406641408
- Gaia DR4 6009769139682178176
- Gaia DR4 341080842082916864
- Gaia DR4 459340365699412992
- Gaia DR4 1114978698362637312
- Gaia DR4 1609405545248504576
- Gaia DR4 2248077073472155008
- Gaia DR4 6024816059387932416
- Gaia DR4 6152363325207106048
- Gaia DR4 6911587576043058560
- Gaia DR4 505424952471835648
- Gaia DR4 1068919026699810432
- Gaia DR4 1381510354274969600
- Gaia DR4 4087682008126083200
- Gaia DR4 4893187761375116160
- Gaia DR4 5011056202443169408
- Gaia DR4 5204401199020160128
- Gaia DR4 5776191054129718784
- Gaia DR4 5914662930070832128
- Gaia DR4 6127787758567056128
- Gaia DR4 6355336878249966592
- Gaia DR4 6434967564786169344
- Gaia DR4 5616019422887371776 (new close companion in the lead system)
- MSC 05297-0048
summary_rows:
- label: lead system
  value: Gaia DR4 5616018941846823424 · 6 robust stars
  dim: A+Ab(accel 30σ)+D 1,690 AU · B+E 0.90" + C 18" · 27,800 AU apart · 144 pc
- label: new quintuples
  value: 23 robust 5-star systems
  dim: not in MSC or Skydex; 8 not in WDS
- label: MSC upgrade
  value: '05297-0048: 4 → 5'
  dim: Gaia DR4 SB1 0.888 d (K 27 km/s) on A
- label: chance tests
  value: ≤ 2/1000 shuffles per system
  dim: max link R_chance 9e-4; lead system 4.8e-5 and 0/1000
- label: stability
  value: all Gaia orbit pairs P_out/P_in > 5
  dim: Mardling-Aarseth; same-star pairs closer than that merged
viewer_data:
  export_pill: 1 sextuple · 23 quintuples · 1 MSC upgrade · ≤ 2/1000 shuffles each
  plot:
    mode: scatter
    title: Distance vs widest projected separation
    x_label: log10 widest projected separation (AU)
    y_label: Distance (pc)
    x_min: 2.5
    x_max: 5
    y_min: 0
    y_max: 220
    legend_pos: top-left
    series:
    - label: 6-star (lead)
      color: '#dc2626'
      style: points
      points:
      - - 4.44092481708748
        - 143.8
    - label: new 5-star (23)
      color: '#2563eb'
      style: points
      points:
      - - 4.060471192797679
        - 138.0
      - - 3.6093809442507068
        - 195.3
      - - 3.910143961064513
        - 131.0
      - - 4.150510832907967
        - 182.5
      - - 3.1024337056813365
        - 186.7
      - - 3.334252642334231
        - 142.9
      - - 4.611776396997311
        - 82.5
      - - 4.570998010109707
        - 147.5
      - - 3.766561552637531
        - 137.7
      - - 4.457185256553668
        - 123.8
      - - 3.999695887410839
        - 136.1
      - - 4.412309316059834
        - 195.2
      - - 3.025715383901341
        - 100.7
      - - 3.6672661193822744
        - 191.1
      - - 3.27415784926368
        - 135.5
      - - 4.398217868234877
        - 143.0
      - - 4.470836637281425
        - 189.1
      - - 4.6269559514354475
        - 137.9
      - - 3.0572856444182146
        - 124.6
      - - 4.026369811573718
        - 173.6
      - - 3.144262773761991
        - 189.5
      - - 3.7704101315139065
        - 123.4
      - - 3.594613509160098
        - 122.4
    - label: MSC 05297-0048 upgrade
      color: '#d97706'
      style: points
      points:
      - - 3.7866094726486597
        - 91.5
reproduce:
  command: 'see code/README in this folder; derived tables: systems.csv, members.csv, close_companions.csv, shuffle.json'
  files:
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/systems.csv
    label: 'One row per system: robust/upper star counts, distance, link chance probability, shuffle test, MSC/WDS'
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/members.csv
    label: Every resolved member with the evidence for each counted star
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/close_companions.csv
    label: Close co-moving companion found without BP-RP
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/shuffle.json
    label: Whole-system chance test results
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/PREREG.md
    label: Pre-registered rules and dated change log
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/groups.py
    label: Co-moving links and chance probability
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/systems.py
    label: Star counting per member
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/close.py
    label: Close-companion search
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/verify.py
    label: Shuffle test and stability
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/wds.py
    label: WDS cross-match
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/extra.py
    label: Extra Gaia DR4 tables
  repo: null
  data_inputs: 'Gaia DR4 TAP (gea.esac.esa.int): gaia_source parallax > 5 & parallax_over_error > 5; nss_two_body_orbit, nss_multiple_orbits, nss_acceleration_astro, nss_non_linear_spectro, vari_eclipsing_binary'
credit:
  observed_by: ESA Gaia (DR4)
  measured_by: Gaia DPAC (astrometry, NSS solutions)
  found_by: Sam Shapley (with Claude)
data:
  survey: Gaia
  release: DR4
  usage_rules: 'Gaia data: cite Gaia Collaboration; MSC (Tokovinin 2018, version 2026-06-19) and WDS used for the known-check'
known_check:
  date: '2026-12-11'
  sources:
  - Tokovinin Multiple Star Catalog (MSC, 2026-06-19, 15" match)
  - Washington Double Star Catalog (WDS summary, GSU copy, 10" match)
  - All Skydex findings and their code tables (source_id match), incl. gaia-dr4-exotic-multiples, nss-tess-eclipses, gaia-dr4-three-eclipsing-nss-systems, tyc-4192-01243-1
  result: 'Lead system and 23 quintuples are in neither the MSC nor Skydex as multiples; two quintuples appear as wide triples in tyc-4192-01243-1 (credited). Skydex''s checker: SIMBAD lists the lead star as CD-26 4169 with no multiplicity type; one member''s 15.7 d SB1 (Gaia DR3/DR4 1114978698362637312, system 314456) was already in Gaia DR3 NSS, its higher multiplicity is new; the NED match is the lead star''s own WISE source. SB9 and a full SIMBAD pass for all 25 systems are not yet done.'
reported_to: not yet
---

## Evidence
- **Selection** (pre-registered, `PREREG.md`): resolved members are Gaia DR4 stars linked by parallax agreement, tangential-velocity difference below 1.5 v_orb + 2σ, and projected separation < 50,000 AU; each link's chance probability R comes from the local density of stars with matching parallax and proper motion. A member counts as robust only if it reaches the brightest member through links with R < 1e-3.
- **Hidden stars** come only from Gaia DR4 non-single-star solutions: orbital solutions with significance ≥ 10, SB1/SB2/AstroSpectroSB1, multiple-orbit solutions with stable period ratios, and accelerations ≥ 10σ that resolved members cannot explain. Scan-angle-alias periods, alternative fits and solutions on stars with a neighbour within 5" (astrometry) or 2" (spectra) are only candidates. RUWE or multi-peak flags alone never count.
- **Whole-system chance test:** each system's parallax and proper motion are moved to 1000 random positions 0.5–2° away; field stars give even one matching companion in at most 0.2% of trials for every system (0% for 22 of 25) (`shuffle.json`).
- **Stability:** two Gaia orbits on one star count as two companions only if P_out/P_in > 5 (Mardling–Aarseth 2001 for q≈1, moderate e). Ten candidate systems in an earlier pass were reduced by this rule.
- **Lead system, Gaia DR4 5616018941846823424 (144 pc):** triple 1 is A (G 9.65, F-type, ~1.2 M☉) with an unseen companion Ab (Jerk solution, 30σ, |a| = 0.182 mas yr⁻²; the resolved star D at 1,690 AU explains < 0.1% of it) plus D (G 17.5, M dwarf, 11.7"). Triple 2, 192" (27,800 AU) away, is B (G 12.8) with a close companion E (Gaia DR4 5616019422887371776, G 15.65, 0.90", parallax 6.86 ± 0.08 vs 6.97 ± 0.01 mas, Δv_t 1.4 km/s < v_orb 2.9 km/s) plus C (G 16.2, 18" from B). Gaia RVs of A and B agree (15.23 ± 0.20 and 14.87 ± 0.95 km/s). Mardling–Aarseth ratios (projected separations, e = 0.3): 17 (A-Ab-D), 3.7 (B-E-C), 1.8 (outer) — all stable.
- **MSC 05297-0048:** Gaia DR4 gives an SB1TrendSB1 solution with P = 0.888 d (K 27 km/s) on A in addition to the known 1699 d astrometric orbit, so the system has five robust stars against four in the MSC.

## Measured
Per-member Gaia DR4 values and the solution behind each counted star are in `members.csv`; per-system counts, distance, widest separation, largest link R and shuffle results in `systems.csv`.

## Inferred
Masses come from a main-sequence M_G–mass relation (white dwarfs flagged), used only for orbital-velocity limits and stability ratios. Unseen companions' masses are not derived.

## Confidence
Computed: chance-alignment probabilities and shuffles. Judgement: that Gaia DR4 NSS solutions passing the quality rules are real companions; DR4 validation papers report low false-positive rates for these cuts, but individual solutions can still be wrong. The close companion E has RUWE 5.3 (expected for a 0.9" pair).

## Left out
- TESS eclipse signals. Five quintuples have TESS signals that could add a sixth star; all five were checked with difference-image centroids, folded light curves and flux feasibility, and none is counted. Rejected: 101448 (0.963 d, 7%: a real eclipsing binary, but the centroid sits by a G 13.3 background star about 12" away), 1711470 (8.13 d: centroid on a non-member 2.8" away), 637515 (42.9 d: artefacts). Still candidates: 1768398 (3.39 d, 1%: its one significant sector centres about 5" from members A/B, but a background star 19.5" away could cause it with a 30% eclipse and the shape is ambiguous) and 84340 (0.20 d, 1.4%: a sinusoid, likely a contact binary or spots, with no significant centroid).
- Systems whose brightest member is fainter than G = 13 (dominated by globular-cluster and crowded-field artefacts), clusters and groups larger than 30 sources.
- Systems already in the MSC or Skydex, except the one MSC upgrade.

## Open questions
- Radial-velocity monitoring of A in the lead system would give Ab's orbit (expected period decades).
- High-resolution imaging of B-E would confirm the 0.9" pair and look for more.
- More TESS sectors or ground-based photometry for the 1768398 and 84340 signals.
- SIMBAD/SB9 cross-check (unreachable on the check date).

## Reproduce
Scripts in this folder (`groups.py` → `systems.py` → `close.py` → `verify.py shuffle`), rules and change log in `PREREG.md`. Inputs are Gaia DR4 TAP tables listed under `data_inputs`.

## Corrections
None yet.
