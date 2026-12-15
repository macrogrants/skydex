---
id: ucac2-9255556-heaviest-neutron-star-or-lightest-black-hole
name: 'UCAC2 9255556 - a 2.4 Msun dark companion hidden in Gaia DR4, possibly the heaviest neutron star or lightest black hole'
short_description: 'A 2.4 Msun unseen companion on a ~39-yr orbit, solved beyond the Gaia DR4 catalogue; possibly a NS or BH'
subtitle: Orbit and mass measurement · Gaia DR4 epoch astrometry + RVS epoch velocities + RAVE 2012 + TESS asteroseismology · nature open
claim: 'The red giant UCAC2 9255556 (Gaia DR4 6077537779376095104, 1.65 kpc) has an unseen companion on a decades-long orbit. A joint fit of Gaia DR4 epoch astrometry and velocities (which cover the 2015.4 periastron) and a 2012 RAVE velocity gives, for a companion that emits no light, M2 = 2.39 (+0.28, -0.22) Msun (95%: 1.98-2.98; one-sided 95% > 2.0) on an eccentric (e = 0.63) orbit of 39 (+24, -11) yr, with the Gaia DR4 chromatic term fixed at the catalogue''s own value (2.34 Msun without it, 2.44 with it free; the term is absent within single transits and its cause is unidentified). DR4 itself lists the star only as an acceleration and a velocity trend. Orbits fitted without RAVE predict the 2012 velocity within 0.2 sigma. A dark companion exceeds the 1.4 Msun white-dwarf limit (P > 0.999); as one object it would lie where neutron-star and black-hole masses overlap. The alternative is open: three dwarfs of about 0.74 Msun in a compact stable hierarchy fit as well (likelihood ratio about 1), white-dwarf hierarchies match the mass, and a 1.15+1.15 Msun twin is disfavoured only at about 2.7 sigma; under population priors a single neutron star or black hole has a probability of 0.1-20% (about 3% calibrated), set by priors, not data.'
claim_type: orbit and dynamical-mass measurement (nature open)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-15'
viewer: figure
coords:
  ra_deg: 185.43637
  dec_deg: -52.34303
identifiers:
- UCAC2 9255556 = Gaia DR4 6077537779376095104 = TIC 15530449
- doi:10.5281/zenodo.25217392
images:
  figure: findings/assets/ucac2-9255556-heaviest-neutron-star-or-lightest-black-hole/figure.webp
  figure_caption: 'Every neutron star and black hole with a measured mass and orbital period (compilation: Mathur 2026, doi:10.5281/zenodo.25162299). Grey: accreting binaries and binary pulsars. Black squares and open vermilion circles: dormant black holes and candidates found from a star''s motion; purple: published mass-gap candidates. Blue: 68% and 95% regions for UCAC2 9255556 if its companion is one dark object. Radio pulsars in wider orbits (PSR J2032+4127, PSR J1024-0719) have no measured masses.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Companion mass (if dark)
  value: 2.39 (+0.28, -0.22) Msun; 95% 1.98-2.98; P(>1.4) > 0.999, P(>2.5) = 0.33, P(>3) = 0.022; 2.34 without and 2.44 with a free chromatic term; 2.53 with equal weight on non-seismic host masses
  dim: host 1.03 (+0.12, -0.10) Msun from TESS asteroseismology and stellar models; best-fitting mass below ~3.1 Msun at any fixed period (an envelope of best fits, not an upper limit)
- label: Orbit
  value: P = 39 (+24, -11) yr, e = 0.63, periastron 2015.4
  dim: Gaia DR4 epoch astrometry (acceleration significance 119) + RVS velocities + RAVE 2012; DR4 catalogue gives no orbit
- label: Nature
  value: open - single neutron star or black hole, faint stellar multiple, or white-dwarf system
  dim: three 0.74 Msun dwarfs fit as well (likelihood ratio about 1); population priors give P(single NS/BH) 0.1-20% (about 3% calibrated), set by priors
- label: Test
  value: 'RV -86.5 km/s (68%: -87.0 to -85.8) at end of 2026; multi-epoch high-resolution spectra test the stellar alternatives'
  dim: one new velocity also shrinks the period range
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS epoch velocities for source 6077537779376095104 (public); RAVE DR6; TESS light curves. Code, inputs and posterior summaries: code.zip at doi:10.5281/zenodo.25217392.'
credit:
  observed_by: ESA Gaia (DPAC); RAVE; TESS
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Acceleration and velocity trend: Gaia DR3/DR4 non-single-star catalogues. Orbit and dynamical mass: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-15'
  sources:
  - Gaia DR3 SecondDegreeTrendSB1 and DR4 TrendSB1 + JerkColour (credited as the detection of the acceleration)
  - No published orbit or mass found (SIMBAD, arXiv, Zenodo, Skydex; Dec 13 2026)
---
