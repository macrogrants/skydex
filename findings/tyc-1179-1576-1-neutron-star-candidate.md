---
id: tyc-1179-1576-1-neutron-star-candidate
name: TYC 1179-1576-1 - a 1.45 Msun unseen companion heavier than its red giant
short_description: 'An unseen companion heavier than its red giant, from Gaia DR4 epoch data; a neutron-star candidate'
subtitle: Orbit and mass measurement · Gaia DR4 epoch astrometry + RVS epoch velocities + LAMOST · neutron-star candidate
claim: 'A joint fit of the Gaia DR4 epoch astrometry and RVS velocities of the red giant TYC 1179-1576-1 (Gaia DR4 2768541352135906688) gives a 2209-d (e = 0.393) orbit and an unseen companion of 1.45 Msun, heavier than the 1.12 Msun giant (probability 99.8%) and giving less than 10% of the light. It exceeds the 1.38 Msun white-dwarf limit with probability 72-88%, but its 3 sigma lower limit (1.18-1.20 Msun) does not: a neutron-star candidate, with a heavy white dwarf or a close pair of dwarfs still possible.'
claim_type: orbit and dynamical-mass measurement (neutron-star candidate; nature open)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-15'
viewer: figure
coords:
  ra_deg: 3.60671
  dec_deg: 15.13092
identifiers:
- TYC 1179-1576-1 = Gaia DR4 2768541352135906688
- doi:10.5281/zenodo.25258376
images:
  figure: findings/assets/tyc-1179-1576-1-neutron-star-candidate/figure.webp
  figure_caption: '(a) Gaia RVS epoch velocities with the joint orbit; LAMOST 2017 and 2022 velocities (not fitted). (b) The photocentre orbit from Gaia DR4 along-scan transits. (c) Companion mass against host mass from the mass function (best fit, 1 sigma band, 3 sigma lower limit), the host-mass range and the 1.38 Msun white-dwarf limit.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Companion mass
  value: 1.45 (+0.09, -0.08 orbit; +0.11, -0.07 host) Msun; P(>1.38) = 72-88%; P(> giant) = 99.8%
  dim: marginal 3 sigma lower limit 1.18-1.20 Msun (below the white-dwarf limit)
- label: Orbit
  value: P = 2209 +- 39 d, e = 0.393, i = 71.2 deg, f(M) = 0.460 Msun
  dim: Gaia DR4 epoch astrometry (40 transits) + 25 RVS velocities; DR4 publishes no orbit
- label: Light
  value: companion gives < 10% of the G-band light (3 sigma); a single main-sequence star is excluded
  dim: a close pair of two 0.71 Msun dwarfs fits as well as a dark companion
- label: Test
  value: 'velocity -23 +- 3 km/s predicted for 2027.0; next periastron 2032.0'
  dim: a second line spectrum or short-period signal would reveal an inner pair
reproduce:
  command: null
  files: []
  repo: null
---
