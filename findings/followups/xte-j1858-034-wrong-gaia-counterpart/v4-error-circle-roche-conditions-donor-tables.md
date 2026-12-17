---
parent: xte-j1858-034-wrong-gaia-counterpart
id: v4-error-circle-roche-conditions-donor-tables
title: "Version 4: no DR4 source in the pulsar's Chandra error circle; Roche argument made conditional; works listing the M dwarf now cited"
name: "Version 4: no DR4 source in the pulsar's Chandra error circle; Roche argument made conditional; works listing the M dwarf now cited"
kind: follow-up
author: Varun Mathur (@twobitapps)
date: '2026-12-17'
summary: "Version 4 of our XTE J1858+034 paper. Star, period and distances unchanged; no DR4 source in the 1.2 arcsec Chandra circle; CV donor ruled out only if the modulation follows spin or orbit; X-rays consistent with a saturated corona; cites Zhang et al. 2025, Kim et al. 2023."
evidence:
- label: Paper
  value: "Mathur 2026, XTE J1858+034 Has the Wrong Gaia Counterpart. First published 2026-12-13 as https://doi.org/10.5281/zenodo.25157507 (version 1). Always the latest version: https://doi.org/10.5281/zenodo.25157506 (concept DOI). Updated version (v4): https://doi.org/10.5281/zenodo.25320146"
- label: The pulsar's position
  value: "No Gaia DR4 source inside the 1.2 arcsec Chandra error circle; the nearest is 6.1 arcsec from the published Chandra position and 5.9 arcsec from the infrared counterpart. The DR4 tables of sources outside the main catalogue add only a two-parameter detection 14 arcsec away, flagged as probably spurious. The entry above says only that the pulsar has no Gaia counterpart."
- label: Cataclysmic variable
  value: "At 14 or 28 h the star (0.43 Rsun, 0.44 Msun) fills at most 0.46 of its Roche lobe radius; a lobe-filling star of this size would orbit in 3.7-3.8 h (3.1-4.3 h over the DR4 radius and mass intervals). Given the DR4 radius and mass and synchronous rotation, this rules out the donor of an ordinary cataclysmic variable if the modulation follows the spin or the orbit; a detached white dwarf is not excluded. The colour argument is qualitative (no SED fit), and the ZTF injection test (0.03 mag) is supporting evidence only. The entry above says flatly 'it is not the donor of a cataclysmic variable'."
- label: Light curve
  value: "Light varies every 14.0 h (0.58480 +- 0.00014 d, unchanged); rotation of a spotted star in 14 h is the simplest reading and 28 h is not excluded (the evidence for alternating cycles is weak and inconclusive). New: a second, unexplained 0.343-d signal in ZTF r (full amplitude 0.020 +- 0.002 mag), absent in g; a faint DR4 row 0.6 arcsec from the star (G 21.9, 0.8% of its flux) is too faint to make it unless it varies by more than its own brightness."
- label: X-rays and H-alpha
  value: "The Chandra flux, a single detection of modest significance, is consistent with a saturated corona: log LX/Lbol = -2.94 (-3.16 to -2.72; -2.73 for zero extinction). In 2006 XMM-Newton found the star about 16 times brighter (about 12 at the flux bounds) and variable within the observation; the X-ray level alone does not decide between a flaring corona and accretion. The entry above says magnetic activity accounts for the X-rays and the H-alpha emission."
- label: Catalogues
  value: "SIMBAD read at two mirrors (CfA, IDIA) on 2026 December 13 still places the pulsar on the M dwarf; XRBcats (2023) gives the star's position, its 2MASS, Chandra and XMM-Newton identifiers and its X-ray fluxes, with an identification flag that marks a tentative counterpart. Fortin et al. (2023) has the correct source."
- label: Works that list the M dwarf (new citations)
  value: "Zhang et al. (2025, PASP 137, 104202): their donor-star table lists for XTE J1858+034 the Gaia DR3 temperature of the foreground M dwarf, 3392 K, and a mass of 0.256 Msun derived from its DR3 parameters. Kim et al. (2023, ApJS 268, 21): their catalogue of pulsars in high-mass X-ray binaries lists the pulsar at the position adopted by Liu et al. (2006), with the 'Be' class and the photometry of Reig et al. (2005)."
---

## Findings
- **What is unchanged.** The star SIMBAD attaches to XTE J1858+034 is an M dwarf 204 pc away (bias-corrected DR4 parallax 4.901 +- 0.045 mas; Teff = 3430 K, 0.43 Rsun, 0.44 Msun), 120 arcsec from the pulsar, which is about 50 times more distant (7-14 kpc). Its DR4 period, 0.58480 +- 0.00014 d, is recovered in 7.6 years of public ZTF photometry, and a luminosity scaled from SIMBAD's parallax is too low by a factor of about 2800.
- **What changed since the entry above.** The pulsar test is now stated for the 1.2 arcsec Chandra error circle and includes the DR4 tables of sources outside the main catalogue. The case against a cataclysmic variable is now conditional: it holds given the DR4 radius and mass and synchronous rotation, if the modulation follows the spin or an orbit; one alias of the unexplained r-band signal (4.05 h) lies inside the lobe-filling range, so that case is not empty. The X-ray statement is "consistent with a saturated corona", not "accounts for"; the H-alpha line is at the strength usual for active M dwarfs, though a disc seen at low inclination can look the same. XRBcats' identifier columns name the M dwarf.
- **Replaced wording.** "Whose spots modulate its light" (now "whose light varies"), "it is not the donor of a cataclysmic variable" (now conditional, as above) and "ZTF would have shown 0.03 mag at that period" (now a sensitivity test with gaps, supporting evidence only).
- **New citations.** Zhang et al. (2025) and Kim et al. (2023), published works that carry data of the foreground M dwarf (the earlier optical candidate) for the pulsar; Mukherjee et al. (2006), Mandal & Pal (2021) and Manikantan et al. (2024), X-ray timing studies of the pulsar's quasi-periodic oscillations; Malacaria (2022), next to the spin-up distance. No change to results, numbers, figures or tables in this citation update.
- **Credit.** The Chandra position, the infrared counterpart and the statement that the earlier optical candidate is a foreground star are the work of Tsygankov et al. (2021); the paper adds the nature of the star they set aside, the DR4 test of both positions and the state of the catalogues.
