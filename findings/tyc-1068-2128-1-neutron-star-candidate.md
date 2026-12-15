---
id: tyc-1068-2128-1-neutron-star-candidate
name: TYC 1068-2128-1 - a 1.8 Msun unseen companion beside a K giant
short_description: 'A K giant orbits a massive unseen companion every 6.9 years; a neutron-star candidate from Gaia DR4 epoch data'
subtitle: Orbit and mass measurement · Gaia DR4 epoch astrometry + RVS epoch velocities · neutron-star candidate
claim: 'A joint fit of the public Gaia DR4 transit astrometry and RVS epoch velocities shows that the K giant TYC 1068-2128-1 (Gaia DR4 4317842949006530048) orbits a massive unseen companion every 6.9 years (P = 2514 +104/-89 d, e = 0.17), refining the poorly constrained DR4 orbit (P = 4435 +- 2831 d). At the StarHorse host mass of 1.09 Msun the best-fit companion mass is 1.79 Msun and its nominal 3-sigma lower limit is 1.49 Msun; the mass function f = 0.69 (+0.08/-0.07) Msun needs no distance or light assumption. The 3-sigma limit is less secure than the best fit: it exceeds 1.38 Msun for host masses >= 0.92 Msun and in 7 of 8 models, but rests on the final transits; without the last transit it is 1.15 Msun. A single dark companion would be a neutron star; an inner pair of faint dwarfs or of white dwarfs is not excluded.'
claim_type: orbit and dynamical-mass measurement (neutron-star candidate; nature open)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-15'
viewer: figure
coords:
  ra_deg: 294.02688
  dec_deg: 13.62367
identifiers:
- TYC 1068-2128-1 = Gaia DR4 4317842949006530048
- doi:10.5281/zenodo.25258382
images:
  figure: findings/assets/tyc-1068-2128-1-neutron-star-candidate/figure.webp
  figure_caption: '(a) Gaia RVS epoch velocities (filled: fitted; open: flagged, not fitted) and the joint orbit. (b) The 3-sigma lower limit on the companion mass against the giant mass for five models and for the adopted model without the final transit; dot: adopted model at the StarHorse median host mass, grey band: its 16-84% range.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Companion mass
  value: 1.79 Msun best fit; 3 sigma lower limit 1.49 Msun at the StarHorse host mass 1.09 Msun
  dim: 3 sigma limit above 1.38 Msun for host masses >= 0.92 Msun; 1.15 Msun without the final transit
- label: Orbit
  value: P = 2514 (+104, -89) d, e = 0.17, i = 116.1 deg, f(M) = 0.69 Msun
  dim: Gaia DR4 epoch astrometry + RVS velocities; DR4 published P = 4435 +- 2831 d
- label: Nature
  value: a single dark companion would be a neutron star
  dim: an inner pair of faint dwarfs or white dwarfs is not excluded; a coeval single main-sequence star is strongly disfavoured
- label: Test
  value: velocities through the next periastron (2027.6)
  dim: would confirm or lower the mass limit
reproduce:
  command: null
  files: []
  repo: null
---
