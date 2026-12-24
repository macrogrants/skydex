---
parent: tyc-7060-1284-1
id: joint-positions-velocities
title: "Joint fit of Gaia positions and velocities: normal stars are excluded unless the giant is lighter than 0.8 solar masses"
kind: follow-up
author: "Tharindu Jayasinghe (@tjayasinghe)"
date: 2026-12-24
summary: "One orbit fitted to 88 Gaia positions and 53 velocities gives 1.91 solar masses (1.79–2.04) if the companion is dark. A normal close pair is excluded unless the giant is lighter than about 0.8. A neutron star fits, and so does a massive white dwarf with a faint star."
repo: "https://github.com/tjayasinghe/longarc/tree/ac1216c439666c8e82f7348d940b9202bd3ea961"
evidence:
  - label: Data
    value: "88 Gaia DR4 position transits and 53 radial velocities, 2014.8–2020.0"
  - label: Companion mass if dark
    value: "1.91 (1.79–2.04) solar masses; 95% range 1.71–2.17"
  - label: Orbit
    value: "8.29 (8.12–8.47) yr, eccentricity 0.08, inclination 22.4°"
  - label: Velocity orbit over sky orbit
    value: "1.05 ± 0.10 (1 if the companion gives no light)"
  - label: Two equal ordinary stars
    value: "worse by Δχ² 83 (giant of 0.90 solar masses) to 561 (1.30)"
  - label: Giant's mass
    value: "Gaia gives 1.13 (0.95–1.31) solar masses; its spectroscopic gravity alone implies only 0.4–0.5"
  - label: Still possible
    value: "neutron star; white dwarf of at least 0.9–1.2 solar masses with a faint star; two white dwarfs"
reproduce:
  command: "python3 findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/fit_orbit.py"
  files:
    - path: findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/fit_orbit.py
      label: Joint fit, posterior and companion tests (about two minutes on four cores)
    - path: findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/results.json
      label: Output of the script
    - path: findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/gaia_transits.csv
      label: 88 Gaia DR4 position transits, reduced
    - path: findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/radial_velocities.csv
      label: 53 Gaia DR4 radial velocities
    - path: findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/posterior_draws.csv
      label: 1,500 orbits drawn from the posterior
    - path: findings/followups/tyc-7060-1284-1/code/joint-positions-velocities/comparison_stars.csv
      label: A single-star and an orbit fit for 30 nearby stars of similar brightness and colour
  data_inputs: "Gaia DR4 epoch astrometry and epoch radial velocities (ESA Gaia archive, DataLink)"
images:
  figure: findings/followups/tyc-7060-1284-1/assets/joint-positions-velocities/sky-orbit.webp
  figure_caption: "Left: path on the sky. Right: the joint orbit (cream), Gaia's positions, and other orbits that the data allow (faint)."
---

## Findings

Rohan Bhatt's entry fits the velocities and takes the sky orbit from Gaia's table. This follow-up fits Gaia's individual positions and velocities with one orbit, using separate code.

- **The orbit holds.** The period is 8.29 (8.12–8.47) years and the velocity half-range 5.1 (4.9–5.3) km/s. An orbit lowers the χ² of the positions from 227,771 to 78 for 88 transits. Of 29 usable comparison stars, 21 show no orbit in the same search (χ² gain below 18); the other 8 have signals of their own.
- **Positions and velocities agree.** The orbit seen in the velocities is 1.05 ± 0.10 times the one on the sky.
- **The mass, if dark, is 1.91 (1.79–2.04) solar masses.** The 95% range is 1.71–2.17, for a giant of at least 0.90. The entry's lower end of 1.41 needs a giant of about 0.55. With a giant of 0.90 or more, a single white dwarf is too light: 1.38 solar masses is worse by Δχ² 198 or more.
- **Normal stars do not fit a giant of 0.90 or heavier.** The table shows how much worse each companion is than a dark one (Δχ²) for three masses of the giant. Values above 9 count as excluded.

| Companion | Giant of 0.90 | Giant of 1.13 | Giant of 1.30 |
|---|---:|---:|---:|
| Dark companion | 0 | 0 | 0 |
| One ordinary star | 5,287 | 8,500 | 11,264 |
| Two equal ordinary stars | 83 | 301 | 561 |
| The same pair, 40% fainter than normal | 15 | 119 | 267 |
| The same pair, half as bright as normal | 6 | 80 | 199 |
| White dwarf of 0.8 solar masses with a star | 42 | 194 | 384 |
| White dwarf of 1.0 solar mass with a star | 0 | 32 | 105 |
| White dwarf of 1.2 solar masses with a star | 0 | 0 | 9 |

![Left: Gaia velocities and the joint orbit, with its 68% and 95% ranges to 2033. Right: how much worse other companions fit than a dark one.](findings/followups/tyc-7060-1284-1/assets/joint-positions-velocities/joint.webp)

A white dwarf with a faint star needs a white dwarf of at least about 0.9 solar masses for a giant of 0.90, and about 1.2 for a giant of 1.30.

## Limits

- **The result depends on the giant's mass.** At 0.80 solar masses a normal pair is still worse by 32, but at 0.70 only by 5, so it fits. A star of Gaia's metal content (+0.1) should need longer than the age of the Universe to become a giant below about 0.9.
- **One Gaia value disagrees.** The spectroscopic gravity (log g 2.89) alone would give the giant only 0.4–0.5 solar masses. The photometric one (3.41) gives 1.5–1.7.
- These are the same Gaia data as in the entry, so this checks the analysis and not the measurements. Gaia saw 63% of the orbit.
- For a giant of 0.90, a close pair half as bright as normal is not excluded.

## What would decide it

A deep, sharp spectrum would give the giant's gravity and could show faint lines of a second star. Velocities would test the orbit: it predicts 33.8 km/s (33.6–34.0) at the start of 2027, in line with the entry's 33.7 km/s, and 38.7 km/s (37.8–39.8) two years later.
