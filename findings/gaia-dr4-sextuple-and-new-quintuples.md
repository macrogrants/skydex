---
id: gaia-dr4-sextuple-and-new-quintuples
name: Gaia DR4 sextuple candidate 5616018941846823424 + 18 new quintuples
batch_count: 22
short_description: New 6-star system (two triples, 144 pc) and 18 new 5-star systems from Gaia DR4 (corrected 11-12 Dec, was 23)
claim: A blind Gaia DR4 search (5.36 M stars within 200 pc) finds a new robust six-star system around Gaia DR4 5616018941846823424 (two co-moving triples 27,800 AU apart at 144 pc), 18 new robust five-star systems, one more (HD 156312) found independently of an earlier listing, and upgrades of MSC 05297-0048 and of a published quadruple (TYC 6468-534-1) to five stars; every system passes a whole-system chance test (at most 2 of 1000 field shuffles give even one matching companion) and every hidden companion pair is dynamically stable.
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
- Gaia DR4 6009769139682178176
- Gaia DR4 341080842082916864
- Gaia DR4 459340365699412992
- Gaia DR4 1609405545248504576
- Gaia DR4 2248077073472155008
- Gaia DR4 6024816059387932416
- Gaia DR4 6152363325207106048
- Gaia DR4 6911587576043058560
- Gaia DR4 505424952471835648
- Gaia DR4 1068919026699810432
- Gaia DR4 1381510354274969600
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
  value: 18 robust 5-star systems
  dim: not in MSC, Skydex, Zenodo or arXiv as 5-star; 6 not in WDS; + HD 156312 found independently
- label: upgrades
  value: 'MSC 05297-0048 and TYC 6468-534-1: 4 → 5'
  dim: 'SB1 0.888 d on A; third resolved star (quadruple: Rabtsevich, Zenodo 2026-12-04)'
- label: correction (11 Dec)
  value: 3 withdrawn, 2 reclassified
  dim: BD-17 5510, HD 28374 pair and TYC 4370-513-1 drop to 4 secure stars; see Corrections
- label: chance tests
  value: ≤ 2/1000 shuffles per system
  dim: max link R_chance 9e-4; lead system 4.8e-5 and 0/1000
- label: stability
  value: all Gaia orbit pairs P_out/P_in > 5
  dim: Mardling-Aarseth; same-star pairs closer than that merged
viewer_data:
  export_pill: 1 sextuple · 18 new quintuples · 1 found independently · 2 upgrades · ≤ 2/1000 shuffles each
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
    - label: new 5-star (18)
      color: '#2563eb'
      style: points
      points:
      - - 4.060471192797679
        - 138.0
      - - 3.910143961064513
        - 131.0
      - - 4.150510832907967
        - 182.5
      - - 3.1024337056813365
        - 186.7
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
      - - 4.470836637281425
        - 189.1
      - - 4.6269559514354475
        - 137.9
      - - 4.026369811573718
        - 173.6
      - - 3.144262773761991
        - 189.5
      - - 3.7704101315139065
        - 123.4
      - - 3.594613509160098
        - 122.4
    - label: upgrades (MSC 05297-0048, TYC 6468-534-1)
      color: '#d97706'
      style: points
      points:
      - - 3.7866094726486597
        - 91.5
      - - 4.398217868234877
        - 143.0
    - label: found independently (HD 156312)
      color: '#6b7280'
      style: points
      points:
      - - 3.0572856444182146
        - 124.6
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
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rvreflex_xc.py
    label: Per-transit RVs from Gaia DR4 epoch RVS spectra (correction, 11 Dec)
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rvreflex_fit.py
    label: BD-17 5510 A outer-orbit reflex test
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rv_inner_test.py
    label: Short-period test (HD 28374 pair)
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rv_bd-17-5510A.txt
    label: BD-17 5510 A per-transit RVs (24 epochs)
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rv_278601785327428480.txt
    label: 278601785327428480 per-transit RVs (32 epochs)
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rvreflex_gen.py
    label: General outer-reflex test (12 Dec epoch tests)
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/rv_epoch_tests_2026-12-12.txt
    label: Per-transit RVs of the eight stars tested on 12 Dec
  - path: findings/code/gaia-dr4-sextuple-and-new-quintuples/priorart.py
    label: Zenodo + arXiv search by source_id and catalogue name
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
  - 'Zenodo (added 11 Dec after a missed record): records API for every member source_id, SIMBAD name and WDS code (157 terms), plus the files of every Dec 2026 Gaia DR4 multiplicity record (Rabtsevich 24843857/24843286, Wallner 25025610/25026675, Pinho 25075218, slopdealer 24980823, Kupferberg 24962853) searched for the same ids'
  - arXiv API (title/abstract/comments) for the same 157 terms
  result: 'Lead system and 18 new quintuples are in neither the MSC, Skydex, Zenodo nor arXiv as five-star systems. Earlier listings: HD 156312 as a five-star system (Rabtsevich, Zenodo 2026-12-04; found independently, credited); TYC 6468-534-1 as a quadruple (Rabtsevich); BD-17 5510 as a five-body candidate (Wallner, Zenodo 2026-12-09; withdrawn here); two quintuples as wide triples in tyc-4192-01243-1 (credited). Five systems appear only in unclaimed intermediate tables (Wallner pairs5.csv: 139080, 314456, 1829543; Pinho expanded_candidates_tierA.csv: 101448, 1829543). Skydex''s checker: SIMBAD lists the lead star as CD-26 4169 with no multiplicity type; one member''s 15.7 d SB1 (Gaia DR3/DR4 1114978698362637312, system 314456) was already in Gaia DR3 NSS, its higher multiplicity is new; the NED match is the lead star''s own WISE source. SIMBAD identifiers for all members came from the Harvard mirror (CDS down); SB9 and a SIMBAD bibliography pass are not yet done.'
reported_to: not yet
---

## Evidence
- **Selection** (pre-registered, `PREREG.md`): resolved members are Gaia DR4 stars linked by parallax agreement, tangential-velocity difference below 1.5 v_orb + 2σ, and projected separation < 50,000 AU; each link's chance probability R comes from the local density of stars with matching parallax and proper motion. A member counts as robust only if it reaches the brightest member through links with R < 1e-3.
- **Hidden stars** come only from Gaia DR4 non-single-star solutions: orbital solutions with significance ≥ 10, SB1/SB2/AstroSpectroSB1, multiple-orbit solutions with stable period ratios, and accelerations ≥ 10σ that resolved members cannot explain. Scan-angle-alias periods, alternative fits and solutions on stars with a neighbour within 5" (astrometry) or 2" (spectra) are only candidates. RUWE or multi-peak flags alone never count.
- **Whole-system chance test:** each system's parallax and proper motion are moved to 1000 random positions 0.5–2° away; field stars give even one matching companion in at most 0.2% of trials for every system (0% for 19 of 22) (`shuffle.json`).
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
- BD-17 5510 (Gaia DR4 4087682008126083200 + 4087682008126081408) and the HD 28374 pair (278601888406641408 + 278601785327428480): four secure stars each, the fifth not confirmed in Gaia's epoch velocities (see Corrections).
- Epoch-velocity tests are complete for every system where a long astrometric orbit and a spectroscopic orbit sit on one star, and for every counted SB1 below significance 17 (see Corrections, 12 Dec). Stronger SB1/SB2 solutions and astrometric-only orbits were not epoch-tested. For the two double-lined stars (1380958 A, 1635103 A) our single-template velocities are blended and only coarse.

## Open questions
- Radial-velocity monitoring of A in the lead system would give Ab's orbit (expected period decades).
- High-resolution imaging of B-E would confirm the 0.9" pair and look for more.
- More TESS sectors or ground-based photometry for the 1768398 and 84340 signals.
- SB9 cross-check (unreachable on the check date).
- Why the outer-orbit reflex of BD-17 5510 A is a third of what its astrometric orbit implies; Wallner reports the same shortfall in three other stars. Independent spectroscopy would settle it.

## Reproduce
Scripts in this folder (`groups.py` → `systems.py` → `close.py` → `verify.py shuffle`), rules and change log in `PREREG.md`. Inputs are Gaia DR4 TAP tables listed under `data_inputs`.

## Corrections
**2026-12-11 (after Jack Wallner's follow-up `earlier-listing-bd-17-5510`; thank you).**
- **BD-17 5510 withdrawn from the quintuples.** Its fifth star rested on the 1,238 d astrometric orbit of A. Per-transit velocities measured from A's 24 Gaia DR4 epoch RVS spectra (`rvreflex_xc.py`; the 6.67 d orbit comes out at K 37.4 km/s against Gaia's 37.1) show an outer reflex of 0.52 ± 0.21 km/s, against at least 1.43 km/s for the photocentre orbit of the OrbitalAlternativeMultiple solution even if the companion is dark (`rvreflex_fit.py`). A luminous companion would need a larger reflex. Wallner found the same (0.4 ± 0.2 against at least 1.7 km/s). Four stars are secure; the fifth is a candidate. Wallner reported it as a five-body candidate first (doi:10.5281/zenodo.25025610, 2026-12-09), after Paliwal's wide-triple listing (tyc-4192-01243-1, 2026-12-03).
- **HD 28374 pair (system 84340) withdrawn.** Its fifth star was the 2.12 d SB1 (significance 7.9) on 278601785327428480. In its 32 epoch spectra that period gives K 3.8 ± 1.0 km/s against Gaia's 11.8 (F-test p 0.05) and ranks 233rd in the periodogram (`rv_inner_test.py`). Wallner's v1.1 record also lists it as not confirmed.
- **HD 156312 (system 1635103) found independently.** Pavel Rabtsevich listed it as a five-star system on the same Gaia orbits (doi:10.5281/zenodo.24843857, 2026-12-04). It stays in the table but is not counted as new.
- **TYC 6468-534-1 (system 1380958) reclassified as an upgrade.** Rabtsevich listed it as a quadruple (same record); the fifth star, a third resolved member at G 17.2, is added here.
- **Headline:** 23 new quintuples → 19 new, plus 1 found independently and 2 upgrades; batch 25 → 23 systems. The lead sextuple is unchanged.
- **Prior-art sources:** Zenodo and arXiv added (see `known_check`, `priorart.py`). The original check covered only the MSC, WDS and Skydex.

**2026-12-12: epoch-velocity tests of the remaining at-risk systems.**
- **TYC 4370-513-1 (system 314456) withdrawn.** Its fifth star was the 16.52 d SB1 (significance 6.3, K 5.8 km/s) on the G 13.3 member Gaia DR4 1114978702659123328. Its 49 epoch spectra give K 1.5 ± 1.0 km/s, F-test p 0.42, periodogram rank 1586 (`rv_inner_test.py`). Gaia's amplitude would show at about 5σ. The same star's 2,059 d astrometric orbit (e 0.90) is also short of its reflex: −1.6 ± 2.0 km/s against at least 5.5 km/s at Gaia's ω (`rvreflex_gen.py`). The partner's 15.7 d AstroSpectroSB1 is recovered (K 25.7 vs 29.0 km/s). Four secure stars.
- **Passed:** TYC 6468-534-1 A (1380958) shows an outer reflex at Gaia's ω (57° vs 58°), K 11 ± 3 km/s against at least 1.1. HD 156312 A's (1635103) outer orbit is in Gaia's own SB2SB1 velocities (K 4.7 km/s against at least 4.15). HD 156312 B's 235 d SB1 (significance 6.4) is recovered at K 1.63 ± 0.22 km/s against Gaia's 1.94 (p 5e-7). The weakest other counted SB1s are recovered too: 1711470 (2.45 d, K 3.9 ± 0.4 vs 4.25), 637515 (1,512 d, 2.7 ± 0.3 vs 3.3) and 1688231 (1.52 d, 71 ± 5 vs 73).
- **Headline:** 19 → 18 new quintuples; batch 23 → 22 systems. Lead sextuple unchanged.
