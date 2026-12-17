---
parent: sdss-j023012-quintuple
id: v3-mass-budget-corrected-tyc7188-prior-work-credited
title: "Version 3 on Zenodo: total mass 2.4-3.0 Msun, excess 1.2-3.4 sigma, TYC 7188 hinges on D's flux, Pinho's PM J10251-3245 credited"
name: "Version 3 on Zenodo: total mass 2.4-3.0 Msun, excess 1.2-3.4 sigma, TYC 7188 hinges on D's flux, Pinho's PM J10251-3245 credited"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-17'
summary: "Current version (v3) of our paper on SDSS J023012 and TYC 7188-1606-1. A-B binding neither shown nor excluded: excess 1.2-3.4 sigma (v1: 1.9-3.0), total mass 2.4-3.0 Msun. TYC 7188 hinges on D's flux. Pinho's PM J10251-3245 and Gathright's TTC-0043 credited."
evidence:
- label: Paper
  value: "Mathur 2026, Do Gaia DR4 Quintuple and Seven-Star Systems Hold Together? First published 2026-12-13 as https://doi.org/10.5281/zenodo.25162923 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25162922 (concept DOI). Current version (v3): https://doi.org/10.5281/zenodo.25166339"
- label: Mass budget corrected
  value: "The two Gaia DR4 nss_masses rows for SDSS J023012 A agree: the ORBITAL_M1 row's primary (1.1075 Msun) is Aa+Ab from the ORBITAL_SB1_M1 row, and its secondary is Ac, so Ab is not counted twice. Total mass 2.4-3.0 Msun; escape speed at most 3.0-3.4 km/s at 454 au (version 1: 3.0-3.5 km/s)."
- label: Binding of A-B
  value: "Systemic velocities differ by 3.9 +- 0.7 km/s: a 3-D speed of 4.5 km/s. Binding would need a 1.3-1.8 km/s zero-point error, or 5.1 Msun instead of 2.4-3.0. Excess 1.2-3.4 sigma across epoch selections and orbit models, including a new fit with A's 15-d inner orbit shape free; 0.4 sigma with rubleseth's velocity difference. Neither shown nor excluded."
- label: A's reflex
  value: "A's 1394-d reflex is 3.4-4.4 sigma smaller than its astrometric orbit requires, and at least 3.3 sigma for any orbital phase with errors scaled to the fit, as Jack Wallner noted; light from Ac cannot explain it."
- label: TYC 7188-1606-1
  value: "The two groups, 6,450 au apart, are bound-compatible on the sky only if D carries 0.04-0.43 of its group's mass. If D is as bright as DR4 reports, bound orbits move this fast only about 3% of the time or less; if D is fainter (mD <= 0.30 Msun), the motion is ordinary. D's flux is the deciding quantity; Gaia's spectrograph is slitless, so C's blended velocities cannot measure it at 0.43 arcsec."
- label: Prior work credited
  value: "R. Pinho's Skydex finding 'Gaia DR4 Exotic Stellar Multiples' (10 December 2026; data doi:10.5281/zenodo.25075217) lists TYC 7188 independently as PM J10251-3245, first of 18 DR4 higher-order multiples, with six components robust and the link between the two groups passing his chance-alignment test only conditionally. D. Gathright's blind exploration on GitHub (transit-trials TTC-0043, 5 December 2026) also left binding unshown."
---

## Findings
- **Why this follow-up.** The entry above quoted the revised numbers before they were on Zenodo, and cited the version-2 record, which is identical to version 1. Version 3 is the first Zenodo version that contains them.
- **What changed since version 1.** A's two DR4 mass rows are read as one hierarchy, Aa+Ab then Ac (total 2.4-3.0 Msun, escape speed at most 3.0-3.4 km/s); a fit with A's 15-d inner orbit shape free is added and included in every model range (excess 1.2-3.4 sigma, version 1: 1.9-3.0 sigma); epochs free of B's light also show no reflex of A; the TYC 7188 conclusion is now stated as orbit fractions for a bright and a faint D.
- **Decisive tests (unchanged).** Ground-based velocities of SDSS J023012 A and B on separate slits; a C-D flux ratio for TYC 7188.
