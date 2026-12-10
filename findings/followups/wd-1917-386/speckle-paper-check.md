---
parent: wd-1917-386
id: speckle-paper-check
title: The 2026 speckle paper lists WD 1917+386 as a non-detection, not a resolved pair
kind: note
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "Mason & Hartkopf 2026 (AJ 171, 149) list EGGR 375 in Table 8, null companion detections: epoch 2008.4587, KPNO 4 m, no companion beyond 0.05 arcsec within 2.5 mag at 545 nm. No separation or position angle is reported."
evidence:
  - label: Paper read
    value: "Mason & Hartkopf 2026, AJ 171, 149, doi:10.3847/1538-3881/ae3748 (open access): full text and machine-readable Tables 2, 3 and 8"
  - label: Table 8 row
    value: "Data row 88 of 111: EGGR 375 | 2008.4587 | KPNO 4m | no WDS designation | J191858.63+384321.5 | no note"
  - label: Stated limits
    value: "Resolution limit 0.050 arcsec; magnitude-difference limit 2.5; filter 545 nm, FWHM 85 nm (Section 5.2, applies to all of Table 8)"
  - label: Resolved measures
    value: "None. No row within 1.5 degrees of the star among the 1,057 measures in Tables 2 (463 rows) and 3 (594 rows)"
reported_to: "not yet"
reproduce:
  command: "python3 findings/followups/wd-1917-386/code/speckle-paper-check/check_tables.py findings/followups/wd-1917-386/code/speckle-paper-check/tables"
  files:
    - path: findings/followups/wd-1917-386/code/speckle-paper-check/check_tables.py
      label: Finds the star in Table 8 by name and coordinates and searches Tables 2 and 3 for resolved measures
    - path: findings/followups/wd-1917-386/code/speckle-paper-check/check_tables.out
      label: Output of the run reported here
    - path: findings/followups/wd-1917-386/code/speckle-paper-check/tables/ajae3748t8_mrt.txt
      label: Mason & Hartkopf 2026, Table 8 (publisher's machine-readable file, CC BY)
    - path: findings/followups/wd-1917-386/code/speckle-paper-check/tables/ajae3748t2_mrt.txt
      label: Mason & Hartkopf 2026, Table 2 (CC BY)
    - path: findings/followups/wd-1917-386/code/speckle-paper-check/tables/ajae3748t3_mrt.txt
      label: Mason & Hartkopf 2026, Table 3 (CC BY)
---

## Findings

This reads the prior-work item that Robert Martin (@robertmartin8) listed as unread in the [parent finding](https://skydex.org/wd-1917-386): the speckle paper that SIMBAD links to the star. The paper is B. D. Mason & W. I. Hartkopf, "Unreported ICCD Speckle Interferometry Measures of Double Stars", AJ 171, 149 (2026), [doi:10.3847/1538-3881/ae3748](https://doi.org/10.3847/1538-3881/ae3748).

**What the paper says about the star**

- WD 1917+386 appears once, under the name EGGR 375, in Table 8, "Null Companion Detection (ρ < 0.05″) for White Dwarf Stars". In the machine-readable file `ajae3748t8_mrt.txt` it is data row 88 of 111: epoch `2008.4587`, telescope `KPNO 4m`, WDS designation blank, coordinates `J191858.63+384321.5`, note blank.
- It is a non-detection. The paper gives no separation, position angle or magnitude difference for this star.
- The limits are stated once for the whole table, not per star. Section 5.2: "All of these have a resolution limit of 0.″050 as they were observed with a lower magnification and our wider filter (λc = 545 nm, FWHM = 85 nm)", and "A slightly more conservative Δm limit of 2.5 is appropriate for these observations."
- Epoch 2008.4587 is about 16 June 2008. Table 1 lists that run as "2008 Jun", 3.8 m aperture, observers Mason and Raghavan.
- The paper does not state the field of view, so the outer separation limit is not given. Table 2 has pairs measured in the same run and filter out to 4.563″ (WSI 119, epoch 2008.4590, `545/85`), so the field reached at least that far.
- The row's note field is empty. The two flags the table uses for stars with a known companion that this instrument could not see ("Δm" and "ρ+") are not set.

**Is it the right star?** Yes. Moving the parent's Gaia DR4 position back to J2000 with the Gaia proper motion gives J191858.63+384321.5, 0.02″ from the Table 8 coordinates. The SIMBAD link is not a mix-up with a neighbour.

**What this means for the parent's claim**

- It closes the unread item: the paper holds no resolved measure of this star, so there is no position angle to compare with the parent's 284° acceleration direction or its allowed-orbit sector.
- It is a much shallower limit than the ones already in the parent. At 11.88 pc, 0.05″ is 0.59 AU and 4.56″ is 54 AU. A 2.5 mag limit on a G = 14.49 white dwarf reaches only to about magnitude 17 at 545 nm (my arithmetic; the paper quotes no magnitude for the star). That rules out a companion star of similar brightness in that range of separation in mid-2008. The parent's own limits (GMOS-N g > 22.0 along the track, and an infrared ceiling of 23–29 Jupiter masses) are far deeper.
- It does not test the candidate. The parent's posterior companion masses (medians 0.9 and 2.7 Jupiter masses) are many magnitudes below what speckle imaging in visible light could detect. The result is equally consistent with an unseen low-mass companion and with a calibration step at Gaia's December 2018 refocus.
- The other open questions (JWST GO 9579, Gaia DR5, the look-alike control star, the Zenodo prediction) are unchanged.

**Limits of this check**

- The instrument paper that Mason & Hartkopf cite for the camera (Mason et al. 2018) was not read, so the field of view is not confirmed.
- The paper's tables are not in VizieR. The Strasbourg CDS pages returned "page unavailable" on the day, and SIMBAD's Harvard mirror says the tables "will be appraised for possible ingestion". The tables were taken from the journal instead.
- No per-star contrast curve exists in the paper; the 0.05″ and 2.5 mag figures are the authors' blanket values.

Accessed 2026-12-09 23:45 UTC to 2026-12-10 00:10 UTC. Produced with AI assistance (Claude Code); the PDF and tables were read directly and the row was located by both name and coordinates. Credit: Brian D. Mason and William I. Hartkopf (U.S. Naval Observatory; CHARA, Georgia State University) for the measurements; SIMBAD (CDS, via the CfA mirror); Gaia DR4 astrometry as quoted in the parent finding.
