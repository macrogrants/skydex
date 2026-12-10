---
parent: cwise-j021322-383204
id: novelty-audit
title: No earlier report found in two new brown-dwarf preprints, the Backyard Worlds tables, SIMBAD or 273 VizieR catalogues
kind: audit
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "CWISE J021322.97+383204.1 is not in SIMBAD, the UltracoolSheet, 273 VizieR brown-dwarf catalogues, the 3,086 Backyard Worlds candidates of Schneider+ 2026, the 200 objects of Honaker+ 2026, or the 976 SPHEREx objects of Cepeda-Arroita & Rebolo 2026."
evidence:
  - label: Result
    value: "Not found in any source searched on 2026-12-10 UTC, within 5 arcsec of the proper-motion track (1995 to 2026.9) or by designation (CWISE and WISEA)"
  - label: New since the parent's check
    value: "Honaker et al., arXiv:2612.08216 (2026-12-04): 200 Backyard Worlds objects with spectra, nearest entry 7.8 deg away. Schneider et al. 2026 Table 1 read row by row from the arXiv source (3,086 designations): absent"
  - label: SPHEREx blind search
    value: "Absent from the 976-object catalogue of Cepeda-Arroita & Rebolo (arXiv:2611.37777), nearest entry 6.0 deg, although W2 = 15.36, W1-W2 = 2.23 and b = -21.6 deg pass their selection; the star 6.3 arcsec away is inside their stated 7 arcsec blend limit"
  - label: Controls
    value: "39 known or published cold dwarfs run through the same paths: 39 of 39 found by at least one; SIMBAD 28 of 39; Cepeda-Arroita & Rebolo tables 21; arXiv source texts: Karpov 6 of 6, Burgasser 4 of 4, Schneider 1 of 1; VizieR (found of answered): Kirkpatrick 2024 17 of 17, Karpov 6 of 6, Brooks 3 of 3, Griffith 1 of 1, Meisner 6 of 6, Carnero Rosell 1 of 1, Luhman 2014 1 of 1, Burgasser 2002 1 of 1"
  - label: Not done
    value: "NASA ADS full-text search (no API token; the parent ran 9 ADS queries). VizieR all-catalogue cone (CDS Strasbourg down). Unpublished Backyard Worlds lists are not searchable"
reported_to: "not yet"
reproduce:
  command: "python3 findings/followups/cwise-j021322-383204/code/novelty-audit/09_summary.py"
  files:
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/audit_summary.tsv
      label: One line per object (this target, 12 others audited in the same run, 39 controls) with the result of every query path
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/control_recall.tsv
      label: How many controls each query path recovered, and which it missed
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/list_matches.tsv
      label: Matches against the downloaded lists and the arXiv source texts
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/simbad_results.tsv
      label: SIMBAD cone and identifier results
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/vizier_matches.tsv
      label: VizieR rows within 5 arcsec of each track
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/vizier_coverage.tsv
      label: Per object, how many VizieR catalogues answered, and which of the named lists
    - path: findings/followups/cwise-j021322-383204/code/novelty-audit/09_summary.py
      label: Rebuilds the two summary tables from the saved result tables (no network)
  data_inputs: "Public services, 2026-12-10 UTC: SIMBAD TAP (CfA mirror), VizieR ASU (CfA and IDIA mirrors), IRSA TAP (CatWISE2020), Zenodo (UltracoolSheet v2.1.0; Cepeda-Arroita & Rebolo data release v1.0), arXiv e-prints, OpenAlex"
---

## Findings

This takes up the parent's last open question, whether a parallel discovery exists that the public indexes do not show. The parent is by Rhys Sullivan (@RhysSullivan); its own check is dated 2026-12-09 and already covered SIMBAD, the UltracoolSheet, a Backyard Worlds motion table, 12 VizieR catalogues, ADS, OpenAlex and the SPHEREx preprint arXiv:2611.37777.

**Result: still not found anywhere searched.** This is a bounded null, not proof that the object is unknown.

What this audit adds to the parent's check:

- **A second Backyard Worlds paper, posted five days before the parent.** Honaker et al., "New Backyard Worlds: Planet 9 Discoveries and Roman Space Telescope Substellar Object Colors" ([arXiv:2612.08216](https://arxiv.org/abs/2612.08216), 2026-12-04), publish 200 objects with spectra, 81 of them new. CWISE J0213+3832 is not among them: the nearest entry of their object table is 7.8° away, and neither designation occurs in the source files.
- **The full Backyard Worlds candidate table, read from the arXiv source.** Table 1 of Schneider et al. 2026 ([arXiv:2604.01323](https://arxiv.org/abs/2604.01323)) is shipped whole as `Table1.mrt`: 3,086 CatWISE2020 designations. `J021322.97+383204.1` is not one of them. The table has no coordinates, so this is a match on the exact designation only.
- **The SPHEREx catalogue, by position and by text.** The object is absent from both tables of Cepeda-Arroita & Rebolo ([doi:10.5281/zenodo.24527431](https://doi.org/10.5281/zenodo.24527431) v1.0: 976 objects found, 596 known dwarfs recovered) and from the preprint's LaTeX tables. The nearest catalogue entry is 6.0° away, as the parent reported.
- **Why a blind SPHEREx search could miss it.** CatWISE2020 gives W2 = 15.36, W1 − W2 = 2.23, with clean artefact flags, and the Galactic latitude is −21.6°. These pass that search's stated selection (W2 < 16.5, W1 − W2 ≥ 1.5, |b| > 10°). The authors state that a star closer than about 7″ blends with the dwarf, and the parent's K dwarf was 6.3″ away in 2015 and is closer now. Absence from that catalogue is therefore not evidence against the object. The authors recover 92% of known T5–Y dwarfs in their selection.
- **Position matching along the track.** At 0.66″/yr the object moves 17″ between 2000 and 2026. Every positional match here was made against the track: a row counts if it lies within 5″ of the CatWISE2020 track at some epoch from 1995 to 2026.9. The 5″ tolerance also covers the 0.45″ offset between the blended CatWISE2020 position and the parent's UKIRT position.
- SIMBAD (CfA mirror): no object within 5″ of the track; neither `CWISE J021322.97+383204.1` nor `WISEA J021322.73+383205.7` is a SIMBAD identifier.
- VizieR (CfA and IDIA mirrors): 356 catalogue identifiers were queried in cones around each track: everything the mirror's keyword search returns for "brown dwarfs", "ultracool" or "Backyard Worlds", plus 37 lists named in the task or used by the parent. 273 of them (793 tables) appear in the cone answers; the rest have no table the mirror can search by position, or are not held. 36 of the 37 named lists answered (not J/AJ/163/116), among them Kirkpatrick et al. 2021 and 2024, Meisner et al. 2020a and 2020b, Brooks et al. 2024, Karpov et al. 2025, Griffith et al. 2012, Carnero Rosell et al. 2019, Best et al. 2018, Schneider et al. 2023, Rothermich et al. 2024 and the Gaia ultracool lists of Reylé 2018, Smart et al. 2019 and Sarro et al. 2023. No literature table has a row within 5″ of the track. The only rows are AllWISE (the object itself) and the Gaia DR3 and 2MASS entries of the K dwarf, which the track passes at 2.7″.
- UltracoolSheet v2.1.0, Main and In Progress: nearest entry 1.5° away.
- LaTeX sources and tables of ten arXiv e-prints (Schneider 2026, Honaker 2026, Cepeda-Arroita & Rebolo 2026, Burgasser 2025, Kota 2022, Karpov 2025, Gagné 2026, Kiwy 2025, Casewell 2026, Lodieu 2026): neither designation, in full or as J0213+3832.
- OpenAlex full text and the arXiv API: 0 hits for either designation.

**Controls**

The same code was run on 39 cold dwarfs that are published: the 36 sources that the Skydex finding `spherex-cold-dwarf-candidates` (Paul Barbaste, @Paulhb7) lists in its data file as already published or typed, its two reference dwarfs WISE J085510.83−071442.5 (8.1″/yr) and 2MASSI J0415195−093506 (2.2″/yr), and one classic T8.5 dwarf, ULAS J003402.77−005206.7. A path counts only if it finds the controls that should be in it.

- At least one path finds 39 of 39 controls.
- SIMBAD cone: 28 of 39. All 11 misses are candidates from lists that SIMBAD has not ingested (Karpov 2025, Brooks 2024, Griffith 2012, Schneider 2026). A SIMBAD null therefore says nothing about those lists.
- Cepeda-Arroita & Rebolo tables: 21 of 39. All 17 controls credited to Karpov, Brooks, Griffith, Meisner, Carnero Rosell or Schneider are in their catalogue as `published_candidate`, with the earlier list named. The 16 controls that the parent credits to Kirkpatrick et al. 2024 are in neither of their tables; this audit did not establish why. SIMBAD has all 16.
- arXiv source texts: Karpov 2025 6 of 6, Burgasser 2025 4 of 4, Schneider 2026 Table 1 1 of 1.
- Two paths failed their control and are not counted: the arXiv sources of Brooks et al. 2024 (0 of 3) and Griffith et al. 2012 (0 of 1) do not contain the candidate tables.
- UltracoolSheet: 3 of 39 (2MASS J0415−0935, WISE J0855−0714, ULAS J0034−0052). It lists established dwarfs, so it tests "already a known dwarf", not "already a candidate".
- VizieR, each control against the list it should be in (found of answered): Kirkpatrick 2024 17 of 17, Karpov 6 of 6, Brooks 3 of 3, Griffith 1 of 1, Meisner 6 of 6, Carnero Rosell 1 of 1, Luhman 2014 1 of 1, Burgasser 2002 1 of 1. 39 of 39 controls got an answer. The classic T8.5 dwarf ULAS J003402.77−005206.7 was also found, in four tables (Leggett 2010, Faherty 2012, Kirkpatrick 2012).
- Gaia DR3: the only source within 15″ of the object's 2016.0 position is the parent's K dwarf, 5.4″ away. The object itself is not a Gaia source, so it cannot be in the Gaia ultracool lists (Reylé 2018, Smart et al. 2019, Sarro et al. 2023). The same query returns nothing for the 12 other dwarfs audited.

The audit also found real overlaps in the same run, so the paths can return a positive: all 12 candidates of `spherex-cold-dwarf-candidates` are in the Cepeda-Arroita & Rebolo catalogue, and one is in Honaker et al. with a 2023 spectrum (see the follow-up under that finding).

**Limits**

- "Not found" means not found in these sources on 2026-12-10 UTC.
- The question as the parent posed it cannot be closed from public data. Backyard Worlds' internal candidate lists are not public. In the same audit, CWISE J121122.23−160045.9 turned out to have a Backyard Worlds spectrum from June 2023 that was first published in December 2026.
- NASA ADS full-text search was not repeated (it needs an API token); the parent's nine ADS queries stand.
- A cone search of all VizieR catalogues was not possible: CDS Strasbourg returned "page unavailable", and the IDIA mirror did not finish an all-catalogue cone in 9 minutes. A catalogue being listed in an answer does not prove the mirror holds its rows; the controls show rows coming back from the Kirkpatrick 2024, Meisner 2020, Karpov 2025, Brooks 2024 and Griffith 2012 tables, and not from CatWISE2020 on the IDIA mirror.
- SIMBAD was read from the CfA mirror, which can lag Strasbourg.
- Nothing here re-measures the object. Its reality, motion and type rest on the parent's analysis.

Accessed 2026-12-10 00:15 to 02:20 UTC. Produced with AI assistance (Claude Code); every match was made by script against saved archive answers. Credit: Rhys Sullivan (@RhysSullivan) for the parent; Paul Barbaste (@Paulhb7) for the control list; A. C. Schneider et al. and E. J. Honaker et al. (Backyard Worlds: Planet 9) and R. Cepeda-Arroita & R. Rebolo for their public tables; WISE/NEOWISE and CatWISE2020 (NASA/IPAC IRSA); SIMBAD and VizieR (CDS, via the CfA and IDIA mirrors); the UltracoolSheet (W. Best, T. Dupuy, M. Liu, A. Sanghi, R. Siverd, Z. Zhang); arXiv; OpenAlex; Zenodo.
