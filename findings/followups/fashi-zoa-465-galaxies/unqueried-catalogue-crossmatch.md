---
parent: fashi-zoa-465-galaxies
id: unqueried-catalogue-crossmatch
title: Cross-match of the 465 candidates against the catalogues the parent did not query
kind: audit
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "All 465 positions checked against the parent's not-queried list and 40+ ZoA, H I and galaxy catalogues. 462 have no galaxy-catalogue entry or published identification; 3 do. 52 more have only a survey galaxy flag. Several large tables could not be reached."
evidence:
  - label: Data checked
    value: "145 tables or services answered for all 465 positions, each with a positive control: 2MZoA (all tables), APM-North, SDSS DR16, BASS DR3, Gaia FPR lens tables, Gaia DR4 galaxy/QSO candidates, LS DR10 tractor, WISExSCOS, LAMOST DR5/7/11, NED, SIMBAD, 2MASX, PGC, GLADE+, FASHI DR1, HIZOA, ALFA ZOA, EZOA, Nancay, Ramatsoku+, ZOAG optical lists, 2MRS, 2M++, CF4 and others. Accessed 2026-12-10 UTC"
  - label: Prior identification on the galaxy
    value: "3 of 465: J060959.71-053313.5 (Nazarova+ 2026, arXiv:2604.09082, new Local Volume candidate dwarf, optical position 11.8 arcsec away, cz 719 vs 720.5 km/s); J054646.71+303708.9 (FASHI DR1 Table 6 SDSS counterpart, 4.9 arcsec); J224153.89+534801.3 (2MASXi J2241550+534822 in NED, 4.7 arcsec, no type or redshift)"
  - label: Survey galaxy flags only
    value: "53 objects (1 of them among the 3 above): SDSS DR16 primary class-3 object on 28 (15 with r_Petro < 20; at positions shifted 180 arcsec north: 8 and 0), APM-North non-stellar or merged image on 19, LS DR10 extended tractor source on 7, Gaia DR4 galaxy_candidates source on 3 (chance level: 2 at shifted positions). None carries a spectroscopic redshift"
  - label: Unmatched
    value: "462 of 465 have no galaxy-catalogue entry or published identification in anything that answered; 410 of 465 also have no survey galaxy flag; 382 of 465 have no entry of any kind inside the parent's match radius"
  - label: Velocity comparison
    value: "No H I or optical velocity exists on any candidate galaxy except the Nazarova+ row (difference -1.5 km/s). Nearest catalogued galaxy with a consistent velocity is 231 arcsec away (outside the 2.9 arcmin FAST beam half-width). Control: 188 candidates re-found in FASHI DR1 within 30 arcsec, median |difference| 2.5 km/s"
  - label: Not reached (not non-matches)
    value: "SDSS DR7 classes (II/294), LS DR8 photo-z (VII/292), LS DR10 photo-z (VII/300 and Data Lab), Gaia FPR lens_observation (I/361/lensobs), UKIDSS GPS (II/316), HyperLEDA live, J/A+A/714/A250, the full Yuan & Wen 2026 table, and CDS Strasbourg itself (down all session; two mirrors used)"
reported_to: "not yet"
reproduce:
  command: "python3 findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/analyse.py"
  files:
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/README.md
      label: Order in which the scripts were run, environment variables, and what each one writes
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/vz.py
      label: VizieR multi-position cone harness with in-request control positions and the proven-answer test
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/runner.py
      label: Runs the cone job lists (jobs*.txt), including the 180 arcsec offset control
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/whole.py
      label: Whole-table download and local match for the small catalogues, with row-count and self-match tests
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/ned_dl.py
      label: NED TAP cone per candidate, with a periodic control field
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/simbad.py
      label: SIMBAD TAP cone per candidate (CfA mirror)
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/gaia_dr4.py
      label: Gaia DR4 galaxy_candidates and qso_candidates cones (gaia_dr4_offset.py is the shifted-position control)
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/ls10_viewer.py
      label: Legacy Surveys DR10 tractor box query through the legacysurvey.org viewer
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/wxscos_filter.py
      label: Streams the WISExSCOS bulk file and keeps rows near the candidates
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/lit_match.py
      label: Matches positions printed in four 2024-2026 FASHI papers (arXiv sources) to the candidates
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/analyse.py
      label: Builds the tables below from the stored answers
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/tables/catalogue_summary.csv
      label: One row per table or service - radius, positions with a proven answer, control, matches, status
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/tables/per_object_matches.csv
      label: Every entry found on or near a candidate - catalogue, name, separation, velocity difference
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/tables/per_object_status.csv
      label: All 465 candidates with their tier (A prior identification, B survey flag, C other source, none)
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/tables/neighbours_with_velocity.csv
      label: Catalogued galaxies and H I detections within 600 arcsec that carry a velocity
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/tables/controls.json
      label: FASHI DR1 velocity control and the shifted-position chance rates
    - path: findings/followups/fashi-zoa-465-galaxies/code/unqueried-catalogue-crossmatch/tables/final_counts.json
      label: Final counts, split by the parent's class A/B and by catalogue half
  data_inputs: "Parent catalog.csv (465 rows). VizieR mirrors at IDIA and CfA (CDS was down), NED TAP, SIMBAD TAP (CfA mirror), ESA Gaia archive TAP (DR4, FPR), legacysurvey.org viewer (ls-dr10), WFAU WISExSCOS bulk file, arXiv e-print sources. All public, accessed 2026-12-10 UTC."
---

## Findings

This follow-up addresses the parent's open question: "Catalogs not queried (listed above) could hold some of these galaxies." The parent is by Paul Barbaste (@Paulhb7); its catalogue, match rule and per-object records are used unchanged. Produced with AI assistance (Claude Code); numbers below come from the stored query answers in the attached tables, and a human reviewer should spot-check the three identifications before relying on them.

**Method.** The parent's rule is kept: an entry counts as on the galaxy when it lies within max(12", 0.6 x visible size) of the candidate galaxy position. Cones were 30" for source catalogues and 90" for galaxy catalogues; small catalogues were downloaded whole and matched locally out to 600" of both the galaxy and the H I position. A position counts as answered only when the same request also returned known rows of that table (control positions taken from the table itself), the number of answer blocks equalled the number of positions sent, and no error was present. Anything else is listed as not reached.

**Result.**

- **462 of 465 candidates have no galaxy-catalogue entry and no published identification** in any catalogue or service that answered. That is a bounded statement: it covers the 145 tables and services marked `ok` in `catalogue_summary.csv` and not the ones listed under "Not reached".
- **3 of 465 have a prior entry on the galaxy** that the parent's records do not list:

| FASHI DR2 | Source | Entry | Sep. | Velocity difference |
|---|---|---|---|---|
| J060959.71-053313.5 | Nazarova, Makarov, Karachentsev & Zhang 2026 (arXiv:2604.09082), table of new Local Volume candidates | FASHI ID 20230057490, optical position J061001.06-053315.0 | 11.8" (rule 14.6") | cz 719 vs 720.5 km/s: -1.5 km/s |
| J054646.71+303708.9 | FASHI DR1 Table 6 (Zhang et al. 2024), SDSS counterparts | FASHI ID 20230006528 paired with SDSS objid 1237664089688967827 = SDSS J054646.85+303724.5 (DR16 primary, class 3, r_Petro 20.8) | 4.9" (rule 12") | none (no spectrum) |
| J224153.89+534801.3 | NED | 2MASXi J2241550+534822 (2MASS incremental-release extended source; absent from the final XSC; NED gives no type and no redshift) | 4.7" (rule 21.6") | none |

  The first is a published optical identification of the same H I source as a candidate dwarf galaxy, so that object is not new. The second shows that the FASHI team had already paired this H I source with the same faint SDSS object. The third is a catalogued extended infrared source at the position, without a classification. One more is borderline: FASHI DR1 Table 6 pairs J060432.34+330221.7 with SDSS J060432.58+330235.9, 13.3" from the candidate galaxy (rule 12").
- **53 candidates carry a survey-level galaxy flag** (1 of them is among the 3 above, so 55 have either). These are detections of an extended object by an imaging survey, not identifications, and none has a redshift:
  - SDSS DR16 photoObj (V/154): 39 candidates fall where SDSS has imaging; 28 have a primary class-3 ("galaxy") object on the galaxy, 15 of them with r_Petro < 20.
  - APM-North (I/267): 32 candidates have any APM row within 30"; 24 have an APM image on the galaxy, classed non-stellar on 13, merged on 6, stellar or noise only on 5.
  - Legacy Surveys DR10 tractor: 10 candidates lie in the DR10 footprint; 7 have an extended (non-PSF) source on the galaxy. Photometric redshifts were not obtained.
  - Gaia DR4 galaxy_candidates: a source on 3 candidates; qso_candidates: 1. These are at the chance rate (see Controls).
- **410 of 465 have neither a prior entry nor a survey galaxy flag. 382 of 465 have no entry of any kind** inside the rule radius (the other 28 have only a GALEX, NVSS, Chandra, LAMOST "Unknown"-class or transient entry; see `per_object_status.csv`). One of these is a reported transient, AT 2017juj / PS17gcd, 7.5" from the candidate for J050530.21+184827.2.

**The parent's not-queried list, item by item.**

| Catalogue | Positions answered | On the galaxy | Control |
|---|---|---|---|
| 2MZoA tables without positional search (J/A+A/704/A252 tablea2, tablea3) | 465 (whole tables, 8,572 and 4,939 rows, positions decoded from the 2MASX names) | 0; nearest 2MZoA galaxy to any candidate is 126.7" | row count equals catalogue metadata; shifted-row self-match |
| APM-North (I/267/out) | 465 | 24 objects (see above) | 2 table rows re-found in every request |
| SDSS DR16 photometry (V/154/sdss16) | 465 | 28 objects with a class-3 primary; no spectroscopic redshift | 2 table rows re-found in every request |
| BASS DR3 (J/MNRAS/506/1651) | 465 | 0 rows within 30" of any candidate (outside the footprint) | 2 table rows re-found in every request |
| Gaia FPR lens tables (I/361 lenscand, lenscatn, lensout) | 465, on both mirrors | 0; nearest 21" | as above; both mirrors agree row for row |
| Gaia FPR lens_observation (I/361/lensobs) | not reached | - | - |
| SDSS DR7 classes (II/294/sdss7) | not reached (DR16 covers the same imaging) | - | - |
| LS DR10 photo-z (VII/300/desils10) | not reached; the DR10 tractor catalogue it is built on was queried instead | 7 extended sources | control box returned 116 rows on 10 of 13 calls; 3 control calls failed at TLS |
| LS DR8 photo-z, Duncan 2022 (VII/292) | not reached | - | - |

**Other catalogues (all 465 positions answered, control passed, nothing on any galaxy).** 2MASX (VII/233), PGC (VII/237), SGA-2020, 2MRS, 2M++, GLADE+ (48 candidates have a GLADE+ row within 90", none on the galaxy), WISExSCOS (20,416,142 rows streamed, both control rows re-found; 0 on the galaxy), 2MZoA tablea1, HIZOA-S and HIZOA-N, HICAT and NHICAT, ALFA ZOA (2010, 2019), EZOA, the Nancay ZoA surveys (J/MNRAS/481/1262, J/A+A/505/29), Ramatsoku+ 2016, ALFALFA 100%, Macri+ 2019, the ZOAG optical lists (seven J/A+AS tables), Kraan-Korteweg 2000 and Woudt & Kraan-Korteweg 2001, the VVV NIRGC, the SARAO MeerKAT Galactic Plane Survey H I tables (J/MNRAS/528/542), Cosmicflows-4, J/A+A/695/A79, J/A+A/703/A295, NED (0 failed cones, control field returned 162 rows on each of 13 calls; no galaxy-type or redshift entry on any candidate), SIMBAD (0 galaxy-type objects within 90"), LAMOST DR5, DR7 and DR11 (stellar spectra and 3 on-galaxy "Unknown" spectra; no galaxy redshift), and the positions printed in Karachentsev+ 2024, Monaci+ 2026 and the sample rows of Yuan & Wen 2026. In the whole-table catalogues other than FASHI DR1 itself, no entry lies within 113" of any candidate galaxy. `catalogue_summary.csv` lists every table.

**Velocities.** Apart from the Nazarova+ row, no entry on any candidate carries a velocity, so there is no H I or optical velocity to compare on the galaxy itself. Within 600", 16 candidates have a catalogued galaxy or H I detection whose velocity agrees with the FASHI value (|difference| < max(300 km/s, 0.75 W50)); the nearest is 231" from the candidate galaxy, which is beyond the half-width of the 2.9' FAST beam. They read as group neighbours, not as the same object (`neighbours_with_velocity.csv`).

**Controls.**

- Positive control per catalogue: stated in the `positive_control` column for every row.
- Velocity pipeline: 188 of the 465 H I sources are re-found in FASHI DR1 within 30" of the DR2 position, with median |cz difference| 2.5 km/s and maximum 38.3 km/s.
- A control that can fail: the same SDSS query at positions shifted 180" north finds a class-3 primary on 8 positions (28 at the candidates) and none with r_Petro < 20 (15 at the candidates). So the 15 brighter SDSS objects are tied to the candidates, while a chance rate of about 8 per 465 positions means that most of the 13 fainter ones could be unrelated background objects. For APM, the shifted run completed for the first 240 positions only: non-stellar or merged image on 2 shifted positions against 16 candidates. For Gaia DR4 the shifted run (465 of 465 answered) finds a galaxy_candidates source on 2 positions against 3 at the candidates, and a qso_candidates source on 2 against 1, so the Gaia DR4 flags are not distinguishable from chance.
- Split: by the parent's class, A (124) has 0 prior entries and 23 survey flags, B (341) has 3 and 30. By catalogue order, the first 232 have 0 and 33, the last 233 have 3 and 20. The survey-flag rate follows survey footprint, which is uneven along the plane.
- Mirror replicate: the Gaia FPR tables were run on both the IDIA and CfA mirrors with identical rows. A CfA replicate of APM and BASS did not complete.

**Caveats.**

- CDS Strasbourg did not answer during the session, so TAPVizieR, X-Match and the tables only CDS serves were out of reach. The tables under "Not reached" remain open; they are not evidence of absence.
- HyperLEDA refused scripted requests (HTTP 403). The parent did query HyperLEDA; here only the 2003 PGC snapshot was checked.
- SDSS, APM and Legacy Surveys cover only a minority of the sample (39, 32 and 10 candidates), so their zero counts elsewhere say nothing.
- The 2MASXi entry appears in NED without an object type; the parent's NED check selected by type, which is the likely reason it was not listed. Whether it counts as a "catalog entry on the galaxy" is for the parent's author to decide.
- The literature match covers only positions printed in the papers' sources. The full Yuan & Wen 2026 table sits at CDS and was not checked.

**Credit.** Parent finding and catalogue: Paul Barbaste (@Paulhb7). FASHI DR1 and DR2: the FAST All Sky H I survey team (Zhang et al. 2024). Identification of J060959.71-053313.5: Nazarova, Makarov, Karachentsev & Zhang 2026. Data services: VizieR (CDS) through the IDIA and CfA mirrors, NED, SIMBAD, the ESA Gaia archive, the DESI Legacy Imaging Surveys viewer, WFAU (WISExSCOS), arXiv; surveys: SDSS, APM, 2MASS, BASS, LAMOST, Gaia, WISE, SuperCOSMOS, HIPASS/HIZOA, ALFA ZOA, EZOA, Nancay, WSRT.
