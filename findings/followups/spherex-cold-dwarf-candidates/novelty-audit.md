---
parent: spherex-cold-dwarf-candidates
id: novelty-audit
title: All 12 candidates are also listed as new T dwarfs in a November 2026 preprint; one also has a spectrum
kind: audit
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "All 12 are listed as new T7-T9 dwarfs by Cepeda-Arroita & Rebolo (arXiv:2611.37777, 27 Nov 2026), 13 days after the parent's data file. CWISE J1211-1600 also has a Magellan/FIRE spectrum, T8 (arXiv:2612.08216). None is in SIMBAD or the older lists searched."
evidence:
  - label: Independent report
    value: "12 of 12 in the catalogue of Cepeda-Arroita & Rebolo, arXiv:2611.37777v1 (2026-11-27; data release Zenodo 10.5281/zenodo.24527431 v1.0): status 'new', class 'Detection', SPHEREx types T7 (3), T8 (8), T9 (1)"
  - label: Spectrum
    value: "CWISE J121122.23-160045.9: Magellan/FIRE, 2023 June 30, T8 +/- 1 (Honaker et al., arXiv:2612.08216v1, 2026-12-04, Backyard Worlds: Planet 9)"
  - label: Older lists
    value: "0 of 12 in SIMBAD (CfA mirror), UltracoolSheet v2.1.0, Schneider et al. 2026 Table 1 (3,086 Backyard Worlds candidates), or 273 VizieR brown-dwarf catalogues (793 tables, CfA and IDIA mirrors)"
  - label: Controls
    value: "The 36 already-published sources of the parent's own run, 2 reference dwarfs and 1 classic T dwarf: 39 of 39 found by at least one path; SIMBAD 28 of 39; Cepeda-Arroita & Rebolo tables 21; arXiv source texts: Karpov 6 of 6, Burgasser 4 of 4, Schneider 1 of 1; VizieR (found of answered): Kirkpatrick 2024 17 of 17, Karpov 6 of 6, Brooks 3 of 3, Griffith 1 of 1, Meisner 6 of 6, Carnero Rosell 1 of 1, Luhman 2014 1 of 1, Burgasser 2002 1 of 1"
  - label: SDSS source by CWISE J0134+3337
    value: "A separate, stationary optical source (SDSS g = 23.7, r = 22.7 in 2008.8; PS1 r = 23.0, i = 22.6 in 2012.8). The dwarf passed 0.4 arcsec from it in 2011.5; PS1 y = 20.74 there matches the dwarf"
  - label: Not done
    value: "NASA ADS full-text search (no API token). VizieR all-catalogue cone (CDS Strasbourg was down; the mirror cannot run it). Both are recorded as not searched, not as no match"
reported_to: "not yet"
reproduce:
  command: "python3 findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/09_summary.py"
  files:
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/audit_summary.tsv
      label: One line per object (13 audited, 39 controls) with the result of every query path
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/control_recall.tsv
      label: How many controls each query path recovered, and which it missed
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/tables/car26_catalogue_rows_for_the_12.csv
      label: The 12 rows of the Cepeda-Arroita & Rebolo catalogue (CC BY 4.0)
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/tables/honaker26_rows_1211-1600.txt
      label: The two table rows of Honaker et al. for CWISE J1211-1600, with the table headers
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/j0134_sdss_source.txt
      label: Output of 06_sdss_source.py, the SDSS / Pan-STARRS1 / WISE comparison for CWISE J0134+3337
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/06_sdss_source.py
      label: Recomputes that comparison from the saved archive answers in data/j0134/
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/09_summary.py
      label: Rebuilds the two summary tables from the saved result tables (no network)
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/list_matches.tsv
      label: Matches against the downloaded lists and the arXiv source texts
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/simbad_results.tsv
      label: SIMBAD cone and identifier results
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/vizier_matches.tsv
      label: VizieR rows within 5 arcsec of each track
    - path: findings/followups/spherex-cold-dwarf-candidates/code/novelty-audit/vizier_coverage.tsv
      label: Per object, how many VizieR catalogues answered, and which of the named lists
  data_inputs: "Public services, 2026-12-10 UTC: SIMBAD TAP (CfA mirror), VizieR ASU (CfA and IDIA mirrors), IRSA TAP (CatWISE2020, AllWISE, unWISE), SDSS DR17 SkyServer, MAST Pan-STARRS1 DR2, ESA Gaia DR3 TAP, NOIRLab Data Lab (Legacy Surveys DR9/DR10), Zenodo, arXiv e-prints, OpenAlex"
---

## Findings

This answers the parent's open question, "a full-text literature search could find some of them already reported", and checks the SDSS source next to CWISE J013425.70+333752.4. The parent is by Paul Barbaste (@Paulhb7); its check for earlier publications is dated 2026-11-14.

**Result: all 12 have since been reported by another team, as new discoveries.**

- R. Cepeda-Arroita & R. Rebolo, "New cold brown dwarfs with SPHEREx" ([arXiv:2611.37777](https://arxiv.org/abs/2611.37777), v1 posted 2026-11-27, submitted to A&A, not yet refereed), searched SPHEREx for T and Y dwarfs among 708,947 red WISE sources. Their catalogue ([doi:10.5281/zenodo.24527431](https://doi.org/10.5281/zenodo.24527431), v1.0, 976 objects) holds every one of the parent's 12 under the same CatWISE2020 designation, with status `new` and class `Detection`. None carries their contamination warning.
- One candidate also has a ground-based spectrum. E. J. Honaker et al., "New Backyard Worlds: Planet 9 Discoveries and Roman Space Telescope Substellar Object Colors" ([arXiv:2612.08216](https://arxiv.org/abs/2612.08216), v1 posted 2026-12-04), list CWISE J121122.23−160045.9 with a Magellan/FIRE spectrum taken on 2023 June 30 and a type of T8 ± 1. Its discovery credit reads `CAR26,SG,TB,MK,LG`: Cepeda-Arroita & Rebolo, and the Backyard Worlds volunteers Sam Goodman, Tom Bickle, Martin Kabatnik and Leopold Gramaize.
- The parent's check was correct on its date. Both preprints appeared after it.

| Candidate | Parent fit | Cepeda-Arroita & Rebolo (SPHEREx type, S/N, distance) | Other publication | Status |
|---|---|---|---|---|
| CWISE J235953.52−280957.6 | T7 (firm dip) | T8, S/N 20.9, 21 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J043050.49−072453.9 | T7 (firm dip) | T8, S/N 18.7, 26 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J111646.88−233305.8 | T7 (firm dip) | T8, S/N 10.2, 24 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J121122.23−160045.9 | T7 (firm dip) | T8, S/N 14.7, 23 pc | Honaker et al. 2026: Magellan/FIRE spectrum, T8 ± 1 | published with a spectrum (preprint) |
| CWISE J143401.92−065526.3 | T8 (likely dip) | T9, S/N 9.9, 25 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J020114.67−325005.1 | T7 (firm dip) | T7, S/N 22.0, 33 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J114142.55+592837.2 | T7 (firm dip) | T8, S/N 9.2, 26 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J101027.39+152220.6 | T7 (likely dip) | T8 (T7-T8), S/N 11.0, 26 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J000415.20−213707.8 | T7 (firm dip) | T7, S/N 8.5, 31 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J140138.51−200050.1 | T8 (firm dip) | T8 (T7-T8), S/N 6.8, 29 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J013425.70+333752.4 | T7 (likely dip) | T7, S/N 10.8, 32 pc | none found | reported as new (preprint); no spectrum found |
| CWISE J234020.49−084813.3 | T7 (likely dip) | T8, S/N 9.4, 27 pc | none found | reported as new (preprint); no spectrum found |

The two SPHEREx type scales differ. Cepeda-Arroita & Rebolo state that their types run 0.5 to 1.2 subtypes later than near-infrared types. All 12 agree with the parent's fits within one subtype. Their proper motions (CatWISE2020 to SPHEREx, 6σ to 13σ) agree with the CatWISE2020 motions the parent used to within 2.4σ in each component.

**Timeline and independence**

- 2023-06-30: Backyard Worlds obtains the FIRE spectrum of CWISE J1211−1600 (published 2026-12-04).
- 2026-11-14: the parent's data file `cold-dwarfs.json` is committed to the public repository Paulhb7/blinking-sky (commit `d29b258d`, 13:03 UTC).
- 2026-11-27: arXiv:2611.37777 v1. 2026-11-30: its data release on Zenodo.
- 2026-12-09: the parent is merged on Skydex.
- Neither SPHEREx work cites the other: the preprint's LaTeX source, bibliography and data-release README do not contain "Barbaste", "Blinking Sky" or "Space Apps". On these dates the two SPHEREx identifications look independent, and the parent's file is public 13 days earlier. This note does not judge priority.

**Where none of the 12 was found** (so neither preprint missed an older report that these sources hold)

- SIMBAD, CfA mirror, cone around each object's track and identifier lookup: no object within 5″ for any of the 12. The mirror does not yet hold either preprint as a reference.
- VizieR, CfA and IDIA mirrors: 356 catalogue identifiers were queried in cones around each track: everything the mirror's keyword search returns for "brown dwarfs", "ultracool" or "Backyard Worlds", plus 37 lists named in the task or used by the parent. 273 of them (793 tables) appear in the cone answers; the rest have no table the mirror can search by position, or are not held. 36 of the 37 named lists answered (not J/AJ/163/116), among them Kirkpatrick et al. 2021 and 2024, Meisner et al. 2020a and 2020b, Brooks et al. 2024, Karpov et al. 2025, Griffith et al. 2012, Carnero Rosell et al. 2019, Best et al. 2018, Schneider et al. 2023, Rothermich et al. 2024 and the Gaia ultracool lists of Reylé 2018, Smart et al. 2019 and Sarro et al. 2023. All 12 objects were searched in all of them. No literature table has a row within 5″ of any track. The only rows are survey detections: each object's own AllWISE entry and, for J0134+3337, the SDSS source discussed below. The service was down for part of the session (Strasbourg throughout, the mirrors from about 01:16 to 01:52 UTC); every failed request was repeated until it was answered.
- UltracoolSheet v2.1.0, Main and In Progress tables (Best et al., Zenodo 10.5281/zenodo.15802304): none within 5″ of a track.
- Schneider et al. 2026, "Thousands of Motion-Confirmed L and T Dwarf Candidates from Backyard Worlds: Planet 9" (arXiv:2604.01323), Table 1 as shipped in the arXiv source, 3,086 CatWISE2020 designations: none of the 12.
- LaTeX sources and tables of ten arXiv e-prints, searched for each designation in full and short form: Burgasser et al. 2025 (arXiv:2411.01378), Kota et al. 2022 (arXiv:2112.11314), Karpov et al. 2025 (arXiv:2408.15067), Gagné et al. 2026 (SPIFF, arXiv:2604.22012), Kiwy et al. 2025 (arXiv:2512.17494), Casewell et al. 2026 (arXiv:2612.00379), Lodieu et al. 2026 (arXiv:2611.17519), Schneider et al. 2026, and the two preprints above. Only the two preprints above contain any of the 12.
- OpenAlex full-text search on each designation: one hit each, arXiv:2611.37777. arXiv API (titles and abstracts): no hit.
- Cepeda-Arroita & Rebolo ran their own check (SIMBAD, UltracoolSheet, the 20-pc census, Backyard Worlds, the candidate lists of Griffith 2012, Carnero Rosell 2019, dal Ponte 2023, Brooks 2024 and Karpov 2025, VizieR brown-dwarf catalogues, arXiv sources) and also found no earlier candidacy for these 12.

**Controls**

Proper motions of 0.24 to 0.40″/yr move these objects 4 to 10″ between 2000 and 2026, so every positional match was made against the track, not a single position: a catalogue row counts if it lies within 5″ of the CatWISE2020 track at some epoch from 1995 to 2026.9.

The control set is mostly the parent's own: the 36 sources of the same SPHEREx run that its data file lists as already published or typed, its two reference dwarfs WISE J085510.83−071442.5 (8.1″/yr) and 2MASSI J0415195−093506 (2.2″/yr), and one classic T8.5 dwarf, ULAS J003402.77−005206.7. A path counts only if it finds the controls that should be in it.

- At least one path finds 39 of 39 controls.
- SIMBAD cone: 28 of 39. All 11 misses are candidates from lists that SIMBAD has not ingested (Karpov 2025, Brooks 2024, Griffith 2012, Schneider 2026). A SIMBAD null therefore says nothing about those lists.
- Cepeda-Arroita & Rebolo tables: 21 of 39. All 17 controls credited to Karpov, Brooks, Griffith, Meisner, Carnero Rosell or Schneider are in their catalogue as `published_candidate`, with the earlier list named. The 16 controls that the parent credits to Kirkpatrick et al. 2024 are in neither of their tables; this audit did not establish why. SIMBAD has all 16.
- arXiv source texts: Karpov 2025 6 of 6, Burgasser 2025 4 of 4, Schneider 2026 Table 1 1 of 1.
- Two paths failed their control and are not counted: the arXiv sources of Brooks et al. 2024 (0 of 3) and Griffith et al. 2012 (0 of 1) do not contain the candidate tables.
- UltracoolSheet: 3 of 39 (2MASS J0415−0935, WISE J0855−0714, ULAS J0034−0052). It lists established dwarfs, so it tests "already a known dwarf", not "already a candidate".
- VizieR, each control against the list it should be in (found of answered): Kirkpatrick 2024 17 of 17, Karpov 6 of 6, Brooks 3 of 3, Griffith 1 of 1, Meisner 6 of 6, Carnero Rosell 1 of 1, Luhman 2014 1 of 1, Burgasser 2002 1 of 1. 39 of 39 controls got an answer. The classic T8.5 dwarf ULAS J003402.77−005206.7 was also found, in four tables (Leggett 2010, Faherty 2012, Kirkpatrick 2012).
- Gaia DR3: no source within 15″ of any of the 12 at epoch 2016.0, so none can be in the Gaia ultracool lists (Reylé 2018, Smart et al. 2019, Sarro et al. 2023), which hold Gaia sources only. The same query does return a source where one exists: the K dwarf next to CWISE J0213+3832.

**The SDSS source next to CWISE J013425.70+333752.4**

It is a different object, and the dwarf has spent the WISE years almost on top of it.

- SDSS DR17 objid 1237678893890339962, at RA 23.60667°, Dec +33.63138°, observed 2008.83. It lies 1.5″ from the CatWISE2020 position (epoch 2015.4). PSF magnitudes g = 23.67 ± 0.24, r = 22.70 ± 0.20, i = 23.19 ± 0.39, z = 21.45 ± 0.35; u is not detected. SDSS classes it as a galaxy (`type` = 3, Petrosian radius 1.4 ± 0.7″), which is not reliable at r ≈ 22.5. Flags: `BINNED1`, `STATIONARY`, `NOPETRO`, `TOO_FEW_GOOD_DETECTIONS`.
- Pan-STARRS1 DR2 has a stack object 0.3″ from it, PSO J023.6067+33.6315: g = 24.07 ± 0.45, r = 22.98 ± 0.17, i = 22.56 ± 0.13, z = 22.12 ± 0.19, y = 20.74 ± 0.16.
- It is not the dwarf, for two reasons. A T7 dwarf is not detectable at g and r: the control below has r > 24 in the same survey. And the optical source does not move: between SDSS (2008.83) and the PS1 i stack (2012.82) it shifts by (+0.02″, +0.32″), where the dwarf moves (+1.48″, −0.19″).
- The PS1 y-band flux is the dwarf. The y centroid (mean epoch 2011.87) is 0.21″ from the dwarf's predicted position. y − J = 2.79 ± 0.16 with J = 17.95 from the Cepeda-Arroita & Rebolo catalogue; 66 known T6.5–T8 dwarfs in the UltracoolSheet have a median of 2.91. PS1 has merged the dwarf and the optical source into one catalogue object. This is a detection of the dwarf outside WISE and SPHEREx at the position its motion predicts, although at that epoch the two sources are only about 0.5″ apart, so the position alone does not separate them.
- Control: the same two queries on an isolated T7.5 dwarf of the same brightness, ULAS J015024.37+135924.0 (J = 17.73), return PS1 y = 20.68 ± 0.08 with g, r and i undetected (errors 0.6 to 1.0 mag), and no SDSS object within 6″. An extra optical source is therefore needed at the J0134 position.
- Geometry: the CatWISE2020 track passes 0.40″ from the SDSS position in 2011.5. The separation is 0.6″ at 2010.5, 1.5″ at 2015.4, 3.2″ at 2020.0 and 5.4″ at 2025.9. The source is inside the 6″ WISE beam at every WISE epoch and inside one 6.2″ SPHEREx pixel of the dwarf in 2025.
- Can it contaminate the WISE photometry? Yes in principle, and this check cannot measure by how much. Its mid-infrared flux is unknown: Legacy Surveys DR9 and DR10 have no imaging here (no source within 2′), so there is no forced WISE photometry at its position, and unWISE lists a single source. In W1 the dwarf is faint (17.52 ± 0.07), so a galaxy of ordinary colour could add a real fraction of the W1 flux and make W1 − W2 look bluer than the dwarf is. In W2 the dwarf is 7 times brighter than in W1, so the same added flux matters 7 times less. One weak hint: the W2 magnitude that Cepeda-Arroita & Rebolo synthesise from SPHEREx in 2025 is 0.33 mag fainter than CatWISE2020 (15.90 against 15.57); 6% of their detections of similar brightness differ by that much or more.
- No Gaia DR3 source lies within 20″. Two other CatWISE2020 sources lie 7.3″ and 10.2″ away (W1 = 17.5 and 16.6).

**Limits of this audit**

- "Not found" means not found in the sources above on 2026-12-10 UTC.
- NASA ADS full-text search was not run (it needs an API token). OpenAlex full text is the substitute and covers fewer papers.
- A cone search of all VizieR catalogues was not possible. CDS Strasbourg returned "page unavailable" for SIMBAD and VizieR. The mirrors answered named-catalogue queries, but the IDIA mirror did not finish an all-catalogue cone in 9 minutes, so a catalogue outside the 356 queried was not searched. A catalogue being listed in an answer does not prove the mirror holds its rows; the controls show rows coming back from the Kirkpatrick 2024, Meisner 2020, Karpov 2025, Brooks 2024 and Griffith 2012 tables, and not from CatWISE2020 on the IDIA mirror.
- SIMBAD was read from the CfA mirror, which can lag Strasbourg.
- Both preprints are unrefereed. Eleven of the 12 still have no ground-based spectrum.
- The Backyard Worlds project's internal candidate lists are not public. The 2023 spectrum of CWISE J1211−1600 shows that such lists can hold these objects years before publication.
- The types and distances quoted from the preprints are theirs; nothing here re-measures the SPHEREx data.

Accessed 2026-12-10 00:15 to 02:20 UTC. Produced with AI assistance (Claude Code); every match was made by script against saved archive answers, and the rows quoted here were read directly. Credit: Paul Barbaste (@Paulhb7) for the parent and its public data file; R. Cepeda-Arroita and R. Rebolo, and E. J. Honaker and the Backyard Worlds: Planet 9 team, for the preprints and their data; NASA/JPL-Caltech/SPHEREx; WISE/NEOWISE, CatWISE2020 and unWISE (NASA/IPAC IRSA); SIMBAD and VizieR (CDS, via the CfA and IDIA mirrors); the UltracoolSheet (W. Best, T. Dupuy, M. Liu, A. Sanghi, R. Siverd, Z. Zhang); SDSS DR17; Pan-STARRS1 DR2 (MAST); Gaia DR3 (ESA); Legacy Surveys (NOIRLab Astro Data Lab); arXiv; OpenAlex; Zenodo.
