---
parent: atlas-known-black-holes-neutron-stars-gaia-dr4
id: v6-recount-6954-entries-820-gaia-dr4-sources
title: "Version 6: duplicates folded and statuses revised; 6,954 entries (was 6,993), 820 with a Gaia DR4 source (was 831)"
name: "Version 6: duplicates folded and statuses revised; 6,954 entries (was 6,993), 820 with a Gaia DR4 source (was 831)"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-14'
summary: "Version 6 of our compact-object atlas. 6,954 entries (was 6,993), 820 with a Gaia DR4 source (was 831), 736 of them confirmed or in force (was 748). 38 doubly listed pulsars folded, two fused X-ray binaries separated. Stellar positional matches: about 11% chance."
evidence:
- label: Paper
  value: "Mathur 2026, An Atlas of 7,146 Known Black Holes and Neutron Stars, 901 Seen by Gaia DR4. First published 2026-12-13 as https://doi.org/10.5281/zenodo.25161190 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25161189 (concept DOI). Updated version (v6): https://doi.org/10.5281/zenodo.25213787. The title keeps the version-1 counts; Section 8 accounts for every change."
- label: Entries
  value: "6,954 (was 6,993): 6,235 confirmed (was 6,296), 635 published candidates (was 613), 14 refuted and 70 rejected by Gaia DR4 (unchanged). Without gravitational-wave merger entries (876 from 297 events), 5,387 confirmed (was 5,440)."
- label: By class
  value: "5,145 neutron stars (was 5,184), 1,065 stellar-mass black holes (was 1,066), 156 one or the other (was 155); 34 intermediate-mass black holes, 134 dwarf-galaxy nuclei and 420 supermassive black holes unchanged. Confirmed: 5,056 neutron stars, 860 stellar-mass black holes (23 dynamically confirmed X-ray binaries), 26 intermediate-mass black holes (all merger components or remnants), 289 supermassive black holes."
- label: Gaia DR4 counterparts
  value: "820 entries (819 distinct sources; was 831), 736 confirmed or candidates still in force (was 748), 312 confirmed (was 332). About 6.5 unrelated field sources expected (model-based; 4.3 for stellar targets) over 967 positional searches (was 965), which yielded 372 positional matches (was 373). For the 40 stellar matches that is about 11%, so stellar positional counterparts should be checked before use; for galaxy nuclei about 0.7%."
- label: Masses
  value: "1,539 entries with a mass value (1,511 of them central estimates), 31 with a range only, 5,384 with none; Gaia DR4 bounds stored as ranges or lower limits; the GW170817 remnant is an upper limit; minimum masses labelled."
---

## Findings
- **Why the counts moved.** 38 pulsars listed twice under two names are folded; four X-ray binary aliases are reconciled; two X-ray binaries that a catalogue position had fused are separated (1E 1740.7-2942 / XMMU J174445.5-295044, and GC X-2 / 1A 1742-294). Within the GWTC series the latest analysis that lists an event decides, so GW190424_180648, GW190426_152155 and GW190909_114149 (8 entries) are candidates; tentative neutron-star evidence and gamma Cas analogues give candidates.
- **New columns.** status_basis says which rule set each row's status; dr4_offset_flag grades every identifier match (ok / offset / wide_error_circle / no_independent_position); 603 confirmed or in-force entries have a positional or ok identifier match (272 confirmed). The table has 39 columns.
- **Checks.** A separately written program re-derives the counts from the table and, for 9 inputs, from the raw files; the ESA archive confirms every DR4 identifier; an input manifest gives the size and MD5 of every input. The atlas is a compilation of objects found and weighed by others.
