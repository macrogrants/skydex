---
parent: roman-1020-kbo-candidates
id: two-visit-links
title: "Independent check of the four two-date links in field r141: 048=049, 057=059, 051 and 060"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-13
summary: "Independent N-body fits confirm the parent entry's four two-date links in field r141 (048=049, 057=059, 051 and 060); heliocentric distances agree within a few au, except the 051 upper end, which is a range-definition offset."
images:
  figure: findings/followups/roman-1020-kbo-candidates/assets/two-visit-links/two_visit_links.webp
  figure_caption: "Left: chi-squared per degree of freedom of the best single N-body orbit through two tracks of the field at RA 140.84, Dec +26.88, seen on 2026-10-24 and 2026-11-01. Blue circles: the four linked pairs (two overlap near 1.0). Orange squares: the 52 other cross-date pairs. Green triangles: 84 controls, the second track of each linked pair moved by 60-600 arcsec or mirrored. Dashed line: the limit of 2 fixed before the fits. Right: residuals of the orbit through SH-R1020-048 and SH-R1020-049, 37 positions, rms 8.4 mas."
evidence:
  - label: Whose objects
    value: "SH-R1020-048, 049, 051, 057, 059 and 060 were found and reported by Aleks Keda (@rokkeds) in the parent entry, each from one visit. The positions used are the parent entry's detections. Two first-date tracks (1024_S5_004, 1024_S5_020) come from this project's own search of the same stare and are not in the parent's original list; the parent has since added the same 2026-10-24 detections for 051 and 060 to its detections.csv."
  - label: Priority and parent claim
    value: "This project entry roman-1020-two-visit-object-52au (discovered_date 2026-12-11), in Other pairs in the same field, named these four pairs first: 048 with 049, 057 with 059, and unpublished 2026-10-24 tracks with 060 and with 051, not claimed and fitted only quickly. The parent entry now claims the same four links in Two-date links and two_date_links.csv (2026-12-12), retracting its earlier no-link statement in Corrections. This follow-up is an independent check of the parent four claimed links, not a claim of discovery."
  - label: Test
    value: "Rules D1-D3 were written before any fit of this test (2026-12-12 06:05 UTC, amendment D-1 for the two unpublished tracks). All 56 cross-date pairs (8 tracks of 2026-10-24, 7 of 2026-11-01) were fitted with one N-body orbit each, using Roman position from the exposure metadata. LINK, fixed in advance: chi2/dof at most 2, mean residual of each date under 10 mas, bound orbit."
  - label: Result
    value: "4 of 56 pairs pass, exactly the four now claimed by the parent: 048+049 (chi2/dof 1.07, rms 8.4 mas, 37 positions), 057+059 (1.03, 18.1 mas, 15), 1024_S5_004+060 (0.97, 18.0 mas, 31), 1024_S5_020+051 (1.03, 9.5 mas, 23). The 52 other pairs all fail, the best at chi2/dof 2,428."
  - label: Controls
    value: "Each linked pair was refitted 21 times, with the second track moved by a random 60-600 arcsec (20 times, seed fixed) or mirrored through the field centre. None of the 84 control fits passes; the best reaches chi2/dof 133. A separate two-body test, propagating each object orbit family from one date to the other, selects the same four pairs and no other. The nearest wrong pair is 282 arcsec off."
  - label: Comparison with the parent ranges
    value: "Ours are bound orbits with free line-of-sight velocity, delta chi2 at most 9: 048=049 35.6-37.1 au against the parent's 35-38; 057=059 62.8-82.7 against 66-81 (ours at delta chi2 at most 4 is 65.5-78.0; the parent's range is stated for zero line-of-sight velocity at chi-squared within 4); 051 35.0-37.4 against 36-40; 060 28.4-31.1 against 29-32. The bounds at delta chi2 at most 9 are unchanged when the parent's 2026-10-24 positions are used instead of ours, so the 051 upper-end offset is a method or range-definition difference, not a position difference."
  - label: Parent positions (D10)
    value: "The parent's added 2026-10-24 tracks for 051 (8 positions) and 060 (13 positions) are the same detections as this project's tracks 1024_S5_020 and 1024_S5_004: 8 of 8 and 13 of 13, same exposure and detector. Position differences are median 5.3 and 0.2 mas, maximum 33.4 and 40.8 mas. Refitting with the parent's positions gives chi2/dof 1.03 and 0.97, rms 11.5 and 18.1 mas, against the parent's 11.4 and 18.1 mas."
  - label: Latent-image test
    value: "Run per detection (D9) for all 15 tracks of the field: 374 (detection, predecessor) pairs for 187 detections. For the four linked bodies nothing brighter than AB 24.29 lies within 6 px in the preceding one or two exposures on the same detector (the only within-6-px sources near a linked body are AB 24.29 and 25.06 near SH-R1020-048). The single pair in the whole test with a source brighter than AB 17.5 within 40 px is one detection of SH-R1020-061 (f087, detector 1, AB 16.46 at 5 px in the preceding f184 exposure); SH-R1020-061 is not a linked body, and its other seven detections have no such star."
  - label: Brightness and orbits
    value: "The two halves of each pair agree within 0.02 to 0.16 mag (048 AB 25.11, 049 25.20). Distance from the Sun (delta chi2 at most 9, bound orbits): 048+049 35.6-37.1 au, i 11.5-12.8 deg; 057+059 62.8-82.7 au, i 10.7-25.3; 060 pair 28.4-31.1 au, i 11.1-13.3; 051 pair 35.0-37.4 au, i 19.4-24.2. Eccentricity and semi-major axis are not constrained by 8 days."
  - label: Not done
    value: "Nothing was sent to the Minor Planet Center from this work. Whether the Minor Planet Center has linked the parent's submitted tracklets was not checked here; the parent entry reports its own submissions. No pixel was measured anew for these fits; the latent test is catalogue-based on the preceding exposures, as specified in the common rules."
reproduce:
  command: null
  files:
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/rules_links.txt
      label: Rules D1-D3 written before any fit, what had been seen by then, and amendment D-1 (adds the two unpublished first-date tracks)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/joint_fits_links.txt
      label: Every joint fit, real pairs best first, then the controls per linked pair
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/joint_fits_links.csv
      label: The same as a table (140 fits)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/orbit_ranges.txt
      label: Distance, inclination and the unconstrained elements of each linked pair, delta chi2 1 and 9
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/positions_and_residuals.csv
      label: Positions, times, Roman state, errors used and residuals of the four linked pairs
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/cloud_gate.txt
      label: The two-body family test of every pair
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/cloud_gate.csv
      label: The same as a table
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/map.txt
      label: Which search tracklet each SH-R1020 object is
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/two_visit_links_points.csv
      label: The points plotted in the figure
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/latent_check.txt
      label: Per-detection latent-image (persistence) test of all 15 tracks of the field, 374 pairs (D9)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/latent_check.csv
      label: The same as a table (D9)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/parent_comparison.txt
      label: Side-by-side comparison with the parent two_date_links.csv, including the parent-position refits (D10, D11)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/parent_comparison.csv
      label: The same as a table (D11)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/code/D3_jointfit.py
      label: Joint N-body fit of two tracks (procedure of the 52 au entry 20_jointfit.py)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/code/D2_cloud_gate.py
      label: Two-body family test
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/code/D9_latent_r141.py
      label: Per-detection latent-image test (D9)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/code/D10_parent_positions.py
      label: Parent 2026-10-24 positions for 051 and 060 against this project tracklets (D10)
    - path: findings/followups/roman-1020-kbo-candidates/code/two-visit-links/code/D11_parent_compare.py
      label: Comparison with the parent two-date links (D11)
  data_inputs: "Parent entry detections.csv (now including the parent's added 2026-10-24 tracks of 051 and 060); positions of two unpublished tracks from this project's search of Roman WFI program 1020, stare of 2026-10-24 (field RA 140.84, Dec +26.88); Roman level-2 wcs metadata for times and spacecraft position (public bucket s3://stpubdata/roman/public); L4 catalogues of preceding exposures for the latent test"
---

## Findings
The field at RA 140.84, Dec +26.88 was observed by Roman on 2026-10-24 and again on 2026-11-01, 7.7 days later. The parent entry lists 13 candidates there, each found on one of the two dates, and now claims, in its Two-date links section and two_date_links.csv, that four bodies are seen on both dates. This follow-up independently checks those four claimed links with full N-body fits under pass rules fixed before fitting. It confirms the same four pairs, and no others.

- **SH-R1020-048** (found 2026-10-24) and **SH-R1020-049** (found 2026-11-01) are one body. A single orbit fits all 37 positions with an rms of 8.4 mas, at the level of each track's own scatter. The body is 36 au from the Sun (35.6 to 37.1) on an orbit inclined 12 degrees. Its brightness is AB 25.11 on the first date and 25.20 on the second.
- **SH-R1020-057** and **SH-R1020-059** are one body, 63 to 83 au away on the delta chi2 at most 9 bound range. This is the most distant of the four and the least constrained.
- **SH-R1020-051** and **SH-R1020-060**, both listed from 2026-11-01, each match a track of 2026-10-24. In this project search those tracks are 1024_S5_020 for 051 and 1024_S5_004 for 060. The parent has since added the same 2026-10-24 detections to its own detections.csv (8 positions for 051, 13 for 060). The bodies are 36 au and 30 au away in this fit.
- **The other 52 pairs are not links.** Every other combination of a first-date and a second-date track fails by a wide margin: the best has chi2/dof 2,428 against a limit of 2.

| pair | positions | chi2/dof | rms (mas) | distance from the Sun, au (delta chi2 <= 1; <= 9) | inclination, deg (<= 9) | AB, first / second date |
| --- | --- | --- | --- | --- | --- | --- |
| 048 + 049 | 12 + 25 | 1.07 | 8.4 | 36.2-36.5; 35.6-37.1 | 11.5-12.8 | 25.11 / 25.20 |
| 057 + 059 | 7 + 8 | 1.03 | 18.1 | 68.3-74.2; 62.8-82.7 | 10.7-25.3 | 25.96 / 26.12 |
| 1024_S5_004 + 060 | 13 + 18 | 0.97 | 18.0 | 29.4-30.4; 28.4-31.1 | 11.1-13.3 | 26.01 / 26.14 |
| 1024_S5_020 + 051 | 8 + 15 | 1.03 | 9.5 | 35.9-36.5; 35.0-37.4 | 19.4-24.2 | 25.68 / 25.70 |

For the two unpublished tracks, the magnitude is the search PSF magnitude. For the SH objects it is the parent entry's median magnitude. When the parent's own 2026-10-24 positions for 051 and 060 are used instead, the rms values become 11.5 and 18.1 mas (see below).

## Comparison with the parent two-date links
The parent entry (Two-date links, two_date_links.csv, Corrections 2026-12-12) now claims these same four links. Its Corrections line retracts its earlier statement that no body was linked across the two dates, and explains that the earlier test propagated a roughly two-hour single-date rate over eight days, whose error grows to several arcseconds, so the true pairs were missed; the new parent fit uses all positions of both dates at once, scanning distance and line-of-sight velocity. That explanation is the parent's own; it is recorded here because it changed the parent claim that this follow-up checks.

Ours are bound grid orbits of one N-body fit with the line-of-sight velocity free, delta chi2 at most 9 unless stated. The parent distance range is stated in the parent entry only for 057=059 (zero line-of-sight velocity, chi-squared within 4 of the minimum); for the other three the parent csv gives the range without that definition.

| body | parent rms (mas) | parent distance, au | ours chi2/dof | ours rms (mas) | ours distance, au (delta chi2 <= 9) | ours distance, au (delta chi2 <= 4) |
| --- | --- | --- | --- | --- | --- | --- |
| 048 = 049 | 8.4 | 35-38 | 1.07 | 8.4 | 35.6-37.1 | 35.9-36.8 |
| 057 = 059 | 18.0 | 66-81 | 1.03 | 18.1 | 62.8-82.7 | 65.5-78.0 |
| 051 (2026-10-24 track + 2026-11-01) | 11.4 | 36-40 | 1.03 | 11.5 with parent positions (9.5 with ours) | 35.0-37.4 | 35.6-37.1 with parent positions |
| 060 (2026-10-24 track + 2026-11-01) | 18.1 | 29-32 | 0.97 | 18.1 with parent positions (18.0 with ours) | 28.4-31.1 | 28.9-30.6 with parent positions |

The delta chi2 at most 9 bounds do not move when the parent's 2026-10-24 positions are used for 051 and 060 (051 stays 35.0-37.4 au, 060 stays 28.4-31.1 au). The 051 upper-end offset from the parent's range (ours 37.4 au against the parent 40 au) therefore does not come from the positions; it is a difference of fitting method or of range definition.

### Parent positions are the same detections (D10)
All 8 detections of this project's track 1024_S5_020 and all 13 of 1024_S5_004 are in the same exposure and detector as the parent's added 2026-10-24 tracks of 051 and 060 respectively. Parent minus this project's positions: median 5.3 mas, maximum 33.4 mas for 051; median 0.2 mas, maximum 40.8 mas for 060. Joint fits with the parent's positions give chi2/dof 1.03 (051, rms 11.5 mas) and 0.97 (060, rms 18.1 mas), against the parent's published rms values of 11.4 and 18.1 mas.

## Latent-image test
A per-detection latent-image (persistence) test was run for every detection of the 15 tracks of this field (the 13 SH-R1020 objects plus the two 2026-10-24 tracks the parent added for 051 and 060): 374 (detection, predecessor) pairs for 187 detections, looking in the one and two preceding exposures on the same detector for a bright star at the detection pixel.

For the four linked bodies (048, 049, 051 on both dates, 057, 059, and 060 on both dates) nothing brighter than AB 24.29 lies within 6 px in a preceding exposure. The only sources within 6 px of a linked detection are two faint sources near SH-R1020-048, at AB 24.29 (2.0 px) and AB 25.06 (4.3 px), far too faint to leave a persistence image at the level of these detections. In 9 of the 374 pairs any catalogued source lies within 6 px.

The one flagged pair in the whole test is not a linked body. One detection of SH-R1020-061 (exposure ending _0001, f087, detector 1) has a source of AB 16.46 at 5.0 px in the preceding f184 exposure on the same detector, the only pair of the 374 with a source brighter than AB 17.5 within 40 px. The other seven detections of SH-R1020-061 have no such star. SH-R1020-061 is an unlinked candidate, not one of the four bodies checked here, so this flag does not affect the four links; it is recorded as a caveat on that single 061 detection. The full per-pair table is attached as latent_check.txt and latent_check.csv.

## What repeats published work, and what this adds
This project entry roman-1020-two-visit-object-52au (discovered_date 2026-12-11) already named these four pairs in its Other pairs in the same field section: SH-R1020-048 with SH-R1020-049, SH-R1020-057 with SH-R1020-059, and two unpublished 2026-10-24 tracks with SH-R1020-060 and SH-R1020-051. They were stated there as not claimed and fitted only quickly (heliocentric two-body, coarse grid), with distances 37, 77, 30 and 36 au for the same pairs. The parent entry now claims the same four links on the basis of its own all-positions fits. The link statements are therefore not new to either entry, and this follow-up does not present them as this project discovery. What this follow-up adds is an independent check:

- full N-body fits with Roman's own position, under pass rules fixed before fitting;
- a fixed pass rule tested on all 56 pairs, with wrong-pair and shifted controls for each link;
- distance and inclination ranges on a stated delta chi2 definition, and a side-by-side comparison with the parent ranges (parent_comparison.txt);
- the mapping from the search track names to the parent's SH-R1020 names, and the check that the parent's added 2026-10-24 positions for 051 and 060 are the same detections (D10);
- the per-detection latent-image test (D9).

## How the test was run
The rules were written before any fit (rules_links.txt), together with a list of what had already been seen.

1. **Names.** Each SH-R1020 object was matched to a track of this project search by its detections: same exposure, within 0.1 arcsec. All 13 match one track each (92 to 100% of their detections).
2. **Two-body family test.** For each object with an orbit family (all bound orbits that fit its one-date arc, distant prograde set T and low-eccentricity set B, 20,000 samples each), the family was propagated to the other date. The test asks whether any sample lands within 2 arcsec and 0.05 arcsec/h of a track there. Exactly the four pairs above pass (057 only through T, its distant set; its low-eccentricity set misses by 42 arcsec). The nearest wrong pair is 282 arcsec away. SH-R1020-059 has no family: its sampler did not finish, so the test was run from 057's side only.
3. **Joint fit.** One N-body orbit (Sun and eight planets, light time) was fitted to the positions of both tracks, for all 56 pairs. The distance and line-of-sight velocity of the orbit were searched on a grid from 1 to 300 au. Position errors are the scatter of each track about a straight line, per axis, floored at 5 mas (5 to 27 mas). LINK requires chi2/dof at most 2, a mean residual under 10 mas on each date, and a bound orbit.
4. **Controls.** For each linked pair, the second track was moved by a random vector of 60 to 600 arcsec (20 times) or mirrored through the field centre, and fitted again. None of the 84 control fits passes. Their chi2/dof are 133 to about 330,000.
5. **Parent-position sensitivity and comparison (D10, D11).** The two parent's added 2026-10-24 tracks were matched detection by detection to this project's tracks, the joint fits were repeated with the parent's positions, the distance ranges were recomputed on the same grid, and the results were tabulated against two_date_links.csv.
6. **Latent-image test (D9).** For each of the 187 detections, the same detector catalogue of the one and two preceding exposures was searched within 6, 40 and 200 px, with the brightest source in each radius recorded.

## Limits
- **Eight days of arc.** The distance from the Sun and the inclination are measured. The eccentricity and semi-major axis are not: the best fits for 057+059 and the 060 pair are near-parabolic, and every pair allows e from about 0.05 to 1. No dynamical class is claimed.
- **Coarse ranges.** The ranges come from the grid nodes of one fit with one refinement level. They are good to about one grid step (0.8% in distance), and they assume a bound orbit. The parent ranges use definitions stated only for 057=059; the 051 upper-end difference is therefore left as a method or range-definition offset, not attributed to positions, which D10 shows are the same detections.
- **Model.** Roman's position comes from the exposure metadata, not from JPL Horizons. The 52 au entry found the two to agree to 2.5 km. There is no frame-offset term between the dates.
- **Unpublished tracks.** Two of the four links rely on first-date tracks that only this project's search found, and that the parent has since added for 051 and 060; they are near AB 25.7 and 26.0. Their positions are attached.
- **Latent images.** The D9 test found nothing brighter than AB 24.29 within 6 px for any linked detection. The single AB 17.5-or-brighter within-40-px flag in the field is one detection of the unlinked SH-R1020-061, stated precisely in the latent section above.
- The steps were run one by one, not re-executed end to end.

## What this changes
A planned pixel search of the other stare for 048, 049, 051, 057, 059 or 060 would only rediscover the partner track. These six objects are dropped from any such search. For the other seven objects of the field, no partner was found among the catalogued tracks of the other date.

## Known-object check
- Skydex index of 2026-12-12 at the positions of 048 and 049 (30 arcsec): only the parent entry rows. The 52 au entry mentions these pairs, as said above.
- Minor Planet Center: not checked by this work. The parent entry reports that its tracklets were submitted there on 2026-12-11, and that the 2026-10-24 tracklets of 051, 052 and 060 were sent on 2026-12-12 so that the Minor Planet Center can join the two dates. Nothing was sent to it from this work.

## Credit
SH-R1020-048, 049, 051, 057, 059 and 060 were found and reported by Aleks Keda (@rokkeds), Skydex entry roman-1020-kbo-candidates. The four pairs were named first in this project's entry roman-1020-two-visit-object-52au (2026-12-11), not claimed there; the parent entry now claims the four links from its own fits. Observations: Nancy Grace Roman Space Telescope, Wide Field Instrument, program 1020 (NASA / STScI); data processed and served by the Roman Science Operations Center at STScI. The two unpublished first-date tracks and this independent link test were found by @pmcao, Anna Cao and Alex Cao, with Claude (AI agents). Measured by @pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products.

## Reproduce
The scripts are under findings/followups/roman-1020-kbo-candidates/code/two-visit-links/code/, run in order: D0, D0b, D1, D2, then D3_jobs.py real with D3_run_gated.sh, D3_jobs.py controls with D3_run_gated.sh, then D4, D5, D6, D7 (including the parentpos_051 and parentpos_060 range runs), D9, D10 with the two sens_parentpos joint fits, D11, then D8. They read the parent entry's detections.csv and the public Roman level-2 wcs files, and the L4 catalogues of preceding exposures for D9. The N-body model they import is the one published at findings/code/roman-cosmos-distant-object-ct1/orbfit.py. The orbit families used by D2 are made by C1_ranging.py, published with the second-epoch-search follow-up of SH-R1020-007. The unpublished tracks were found by findings/code/roman-1020-two-visit-object-52au/04_search.py.
