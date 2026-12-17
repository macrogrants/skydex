---
parent: gaia-bhoi-075-hidden-eclipsing-binary
id: v3-separation-limit-13-au-wang-credited
title: "Version 3: separation limit now 4-5 mas (10-13 au), was 3-4 mas; Wang (2026) credited for the dilution; full code archive"
name: "Version 3: separation limit now 4-5 mas (10-13 au), was 3-4 mas; Wang (2026) credited for the dilution; full code archive"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-17'
summary: "Current version (v3) of our Gaia-BHOI-075 paper. The eclipsing binary lies within 4-5 mas (10-13 au; 95%) of the giant, not 3-4 mas (8-10 au) as in v1; wider bound orbits are disfavoured. Wang (2026) credited for the dilution. Ephemeris and masses unchanged."
evidence:
- label: Paper
  value: "Mathur 2026, A Hidden Eclipsing Binary Explains Gaia-BHOI-075's Black Hole. First published 2026-12-13 as https://doi.org/10.5281/zenodo.25157470 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25157469 (concept DOI). Current version (v3): https://doi.org/10.5281/zenodo.25163236"
- label: Separation limit
  value: "No photocentre shift during the eclipses places the binary within 4-5 mas (10-13 au; 95%) of the giant for a fixed offset, a few times the size of the 873.5-d orbit; version 1 said 3-4 mas (8-10 au). The 95% limit on the shift is now 3.2 mas, the larger of two estimates: 3.2 mas with a jackknife over the 6 eclipse visits, 2.5 mas with the version-1 permutation scatter. Chance of an unrelated star within the limit: 2e-10."
- label: Wider bound orbit
  value: "In simulations of circular orbits of 13-100 au, at most about 0.9% of orientations and phases pass both the astrometric and velocity criteria, so a binary on a wider bound orbit is disfavoured. These are fractions of simulated orbits, not probabilities."
- label: Unchanged
  value: "Mean period 4.90607 +- 0.00004 d; 6 Gaia eclipse events 0.85 mag bluer than the system; all 5 TESS minima of 2024 predicted to within 1.4 h, 476 cycles later; dynamical mass 12.0-14.1 Msun for a 3-5 Msun giant. That the binary carries the companion's mass is still not shown; eclipse timing over 2027-2029 is the direct test."
- label: Credit
  value: "Wang (2026, Sciscape, 4 December 2026) independently found, from the ratio of the photocentre orbit to the giant's orbit given by the velocities, that the companion is luminous, with about a quarter of the light. The paper now cites it next to An et al. (2026) for the dilution."
---

## Findings
- **What changed since the entry above.** The separation limit is 4-5 mas (10-13 au at the corrected parallax), not 3-4 mas (8-10 au): the limit now also uses a jackknife over the 6 eclipse visits, which keeps the real epochs and scan angles. The conclusion reads "the binary very probably belongs to the system". The binary supplies at least 0.12 of the G light, and its stars have a combined mean density of about 0.040-0.045 solar, a model-dependent range.
- **Credit.** Wang (2026) reached the dilution reading independently, before An et al. (2026); both are cited in the abstract, introduction and discussion.
- **Code.** The Zenodo code archive is now complete for reproduction: scripts, the public inputs for this object (except the 51 MB TESS cutout), results and the LaTeX sources; one command rebuilds every number and figure.
