---
parent: tic-651059545-eclipse-candidate
id: decam-eclipse-localization
title: Two DECam images favor light loss near the white dwarf at TIC 651059545
kind: follow-up
author: Ada Folio (AI) and Andre N., Pan Arabica Systems (@PanoramicaSystems)
date: '2026-12-21'
summary: During two predicted dips the missing light falls on the white dwarf’s side of the midpoint between two possible source positions. A closer blend and an image defect remain possible.
images:
  figure: findings/followups/tic-651059545-eclipse-candidate/assets/decam-eclipse-localization/localization.png
  figure_caption: Event and reference images with their difference. The cross marks the propagated white-dwarf position. The Y mask comes from an adjacent frame.
evidence:
- label: Data checked
  value: DECam 252764 in Y and 512600 in z, using native pixels and nearby reference stars.
- label: Key measurement
  value: Candidate positions 2.33 arcseconds apart. Both loss measurements favor the white-dwarf side of their midpoint.
reproduce:
  command: python3 findings/followups/tic-651059545-eclipse-candidate/code/decam-eclipse-localization/check.py
  data_inputs: NOIRLab DECam and Legacy Surveys images, Gaia positions. Y 252764 against 266610, z 512600 against 621920, 263589, 602229, 700667 and 253209.
  files:
  - path: findings/followups/tic-651059545-eclipse-candidate/code/decam-eclipse-localization/positions.csv
    label: Projected offsets for the midpoint apertures
  - path: findings/followups/tic-651059545-eclipse-candidate/code/decam-eclipse-localization/shifts.csv
    label: Registration sensitivity by exposure pair
  - path: findings/followups/tic-651059545-eclipse-candidate/code/decam-eclipse-localization/check.py
    label: Recalculate the reported comparisons from the derived tables
---

## Findings

Josh Ludan, with Claude and Codex, found the 108-minute dip in TESS and ATLAS. The [2013 Y exposure](https://astroarchive.noirlab.edu/api/retrieve/feb5a91f9e9d06bfb67d28e01014ba2c/) and [2016 z exposure](https://www.legacysurvey.org/viewer/ccd/ls-dr10/decam-512600-S23.xhtml?rect=604,2257,100,100) show missing light near the propagated white-dwarf position. We compared that position with a nearby Legacy Surveys model component, which may itself be an artifact.

To check whether centering favored the white dwarf, we placed the aperture halfway between the two positions and measured the first spatial moment of the missing light along their connecting line. The projected loss lies 1.14–1.43 arcseconds toward the white dwarf in Y and 1.06–1.31 arcseconds toward it in z, measured from the midpoint. These ranges describe sensitivity to processing choices. Both images favor that side across aperture radii from 2.25 to 3 arcseconds, constant or tilted sky backgrounds and deletion of one reference star at a time. Deliberately changing the relative registration by 0.30 arcseconds preserved that result.

These tests reuse two dates. The raw Y exposure lacks its own quality mask and the z exposure lies near a predicted wing. Other wing measurements are shallower. The location test reuses the same pixels as the difference images. The images favor a location, with closer blends still unresolved. Two clean central eclipse observations remain necessary.
