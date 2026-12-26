---
parent: gaia-dr4-tess-four-ellipsoidal-compact-binaries
id: gaia-sees-the-wobble
title: "The nearest system (38.7 pc): Gaia's positions show the orbit, and the unseen companion weighs about 0.90 Suns"
kind: follow-up
author: Haden Wasserbaech (@spartanhaden)
date: '2026-12-26'
summary: "Gaia DR4's positions show the star circling every 15.9 hours with a radius of 0.25 mas, in step with its velocities. The orbit is tilted by 79 degrees, so the companion has about 0.90 Suns (95% range 0.84 to 0.96). DR4's acceleration is no longer evidence for a third star."
reproduce:
  command: cd findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/ && uv run --with numpy python orbit.py
  files:
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/README.md
    label: "What each file is, and how far five analyses agree"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/orbit.py
    label: "Wobble, period search, control stars, tilt, mass, light, acceleration (one or two minutes)"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/numbers.json
    label: "Results of orbit.py"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/positions.csv
    label: "Gaia DR4 positions of the star, 48 visits"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/velocities.csv
    label: "The 18 Gaia DR4 velocities"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/control_visits.csv
    label: "Gaia DR4 positions of the 51 single stars"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/colours.py
    label: "Would two M dwarfs show in the colours?"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/comparison_stars.csv
    label: "Single K dwarfs used by colours.py"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/eclipse.py
    label: "Eclipse search with planted dips"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/tess.csv
    label: "TESS light curves, sectors 23 and 50"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/accelerations.py
    label: "Test on 60 random close pairs (needs Gaia files that are not attached)"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/pairs.csv
    label: "The pairs, their DR4 orbits and the OpenOrbit periods"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/accelerations.csv
    label: "Results of accelerations.py"
  - path: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/code/gaia-sees-the-wobble/make_figure.py
    label: "Draws the figure"
  data_inputs: Gaia DR4 epoch astrometry, epoch velocities and binary-star tables; Gaia DR3 with 2MASS; TESS sectors 23 and 50
images:
  figure: findings/followups/gaia-dr4-tess-four-ellipsoidal-compact-binaries/assets/gaia-sees-the-wobble/figure.webp
  figure_caption: 'Top left: how well an orbit of each period fits the Gaia positions, without using the velocities. Top right: the 48 visits against an orbit whose size and phase come from the velocities; only its tilt and direction are fitted. Bottom left: size of the wobble in this star and in 51 single stars. Bottom right: DR4 accelerations of 60 other close pairs, without and with the known orbit in the fit.'
evidence:
- label: Wobble
  value: 0.25 mas at 0.6616 days; 51 single stars, same fit, at most 0.05 mas
- label: Tilt of the orbit
  value: 79 degrees (95% range 73 to 85; 90 would be edge-on)
- label: Companion
  value: 0.90 solar masses (95% range 0.84 to 0.96) for a K dwarf of 0.76 ± 0.04; 0.88 for one of 0.73, 0.92 for one of 0.80
- label: Light of the companion
  value: 0 ± 3% of the G light, under about 6% (95%)
- label: DR4 acceleration
  value: 5.4 sigma without the orbit in the fit, 1.5 with it (DR4 lists 5.8, for the change of the acceleration)
---

Wilson Ching Wai Fung's entry found, from Gaia's velocity orbit and TESS, that this K dwarf (Gaia DR4 3719202126535830912, TYC 0306-00079-1) circles something unseen every 15.9 hours. We looked for the same orbit in Gaia's single-visit positions.

## Findings
- **Wobble.** The positions alone give the period of the velocities, 0.6616 days, and match their phase to about 0.01 cycles. With the orbit in the fit, the scatter of 48 visits falls from 0.13 to 0.04 mas (thousandths of an arcsecond). The radius of the orbit, 0.25 mas, is 1.00 ± 0.06 times that expected for a dark companion.
- **Mass.** The orbit is tilted by 79 degrees (95%: 73 to 85; 90 would be edge-on). The brightness wave had given 64 (68%: 49 to 81) in the entry's table and 71 (68%: 54 to 84) in Avi Agola's follow-up files. For a K dwarf of 0.76 ± 0.04 Suns (Gaia's value, with a wider error) and a dark companion, our tilt gives 0.90 Suns (95%: 0.84 to 0.96), most simply a white dwarf. Gaia DR4's own mass table gives at least 0.86. The entry gives at least 0.90 and prefers 1.07 (68%: 0.93 to 1.41), for a K dwarf of 0.80 Suns; with that star we get 0.92. Avi Agola's follow-up, which allows for starspots, gives 0.96 (95%: 0.85 to 2.06). Our tilt and mass agree with both and are narrower.
- **Third star.** DR4 also lists a slow bend in the star's path (an "acceleration"), which the entry reads as the pull of a third star. With the orbit in the fit it drops from 5.4 to 1.5 sigma. Both figures count the nine camera readings of one visit as independent, as DR4 seems to do; with one error per visit it is 2.4 sigma even without the orbit. A third star is not excluded, but this evidence for it is gone.

## Other pairs
Short-period pairs are known to produce accelerations ([Arenou et al. 2023](https://arxiv.org/abs/2206.05595); [Halbwachs et al. 2023](https://arxiv.org/abs/2206.05726)), and DR4's main search of the positions skipped orbits under 10 days ([Arenou et al. 2026](https://arxiv.org/abs/2612.04623)). Of 60 random pairs with velocity orbits of 4 to 30 days, expected wobbles above 0.1 mas and weak accelerations (below 12 sigma), 50 exceed 5 sigma without the orbit in the fit, 9 with it, and 46 with wrong periods. With one error per visit only 5 do without the orbit, and 7 with it. OpenOrbit ([El-Badry et al. 2026](https://arxiv.org/abs/2612.30798)) already lists 31 of the 60; with the orbit in the fit none of these exceeds 5 sigma. It stops at 1 day, so our star is not in it.

## Ruled out or disfavoured
| Idea | Why |
|---|---|
| Measurement fault | The same fit on 51 single stars gives at most 0.05 mas |
| Starspots shifting the light | The K dwarf's own radius is only about 0.09 mas |
| Ordinary star of 0.9 Suns | It would outshine the K dwarf |
| Two M dwarfs of 0.45 Suns | G−J would be 0.21 mag redder; it is normal (0.00 ± 0.02). The wobble alone disfavours them by only 2.3 sigma. The entry disfavours them too |
| Equal pair 0.4" apart, listed from Tycho data in the Washington Double Star Catalog (TDS 8798) | Gaia saw no second peak on any of 62 visits, and the brightness is that of one K dwarf |
| Neutron star | The lightest one measured precisely has 1.17 Suns ([Martinez et al. 2015](https://ui.adsabs.harvard.edu/abs/2015ApJ...812..143M)); a lighter one has been claimed ([Doroshenko et al. 2022](https://doi.org/10.1038/s41550-022-01800-1)) |

## Limits
- The white dwarf itself is not seen; it is inferred from its mass and darkness. Velocities and positions both come from Gaia.
- The tilt is the softest number: the 95% ranges of our five analyses together span 72 to 87 degrees, or 0.95 to 0.88 Suns.
- TESS shows no eclipse, as Agola also found. This says little: at this tilt there may be none, and when the K dwarf hides a cool white dwarf, too little light is lost to be seen.
- J−Ks is 0.08 mag redder than in similar stars (3 sigma); we cannot explain this.

## Prior work and credit
Searched on 24 to 26 December 2026: Skydex and its pull requests, ADS, arXiv, Zenodo, GitHub, VizieR (SIMBAD was offline). Apart from the two tilts above, we found no tilt or wobble for this star.

Measured by Haden Wasserbaech, working with Claude AI agents. Data: Gaia DR4 and DR3 (ESA/Gaia/DPAC, CC BY-NC 3.0 IGO); TESS (NASA, MAST); 2MASS (University of Massachusetts and IPAC/Caltech, NASA, NSF); Washington Double Star Catalog (USNO).
