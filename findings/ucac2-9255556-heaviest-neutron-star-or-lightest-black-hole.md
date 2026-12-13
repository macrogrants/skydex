---
id: ucac2-9255556-heaviest-neutron-star-or-lightest-black-hole
name: UCAC2 9255556 - a 2.3 Msun unseen companion on a ~34-year orbit
short_description: A 2.3 Msun unseen companion on a ~34-yr orbit, solved beyond the Gaia DR4 catalogue; if single, a NS or BH
subtitle: Orbit and mass measurement · Gaia DR4 epoch astrometry + RVS epoch velocities + RAVE 2012 + TESS asteroseismology · nature open
claim: 'If it contributes no light, the unseen companion of the red giant UCAC2 9255556 (Gaia DR4 6077537779376095104, 1.65 kpc) has M2 = 2.34 (+0.26, -0.22) Msun (95%: 1.94-2.91) on an eccentric (e = 0.60) orbit of 34 (+20, -8) yr, from a joint fit of Gaia DR4 epoch astrometry and velocities (which cover the 2015.4 periastron) and a 2012 RAVE velocity; DR4 itself lists the star only as an acceleration and a velocity trend, because its pipeline does not solve orbits much longer than its 5.5-yr baseline. The companion exceeds the 1.4 Msun white-dwarf limit with P > 0.999 for every host mass allowed by stellar models. If it is a single object it is a dormant neutron star or black hole at the boundary between the two classes, on the longest orbit of any neutron star or black hole with a measured mass. Its nature is undetermined: a faint stellar multiple and white-dwarf systems also fit, and an exploratory population model gives a single neutron star or black hole a probability of about 0.005 (0.0005-0.047). Prediction: Gaia-scale velocity -86.2 km/s (68%: -86.8 to -85.4) at the end of 2026.'
claim_type: orbit and dynamical-mass measurement (nature open)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 185.43637
  dec_deg: -52.34303
identifiers:
- UCAC2 9255556 = Gaia DR4 6077537779376095104 = TIC 15530449
- doi:10.5281/zenodo.25165249
images:
  figure: findings/assets/ucac2-9255556-heaviest-neutron-star-or-lightest-black-hole/figure.webp
  figure_caption: 'Every neutron star and black hole with a measured mass and orbital period (compilation: Mathur 2026, doi:10.5281/zenodo.25162299). Grey: accreting binaries and binary pulsars. Black squares and open vermilion circles: dormant black holes and candidates found from a star''s motion; purple: published mass-gap candidates. Blue: 68% and 95% regions for UCAC2 9255556 if its companion is one dark object. Radio pulsars in wider orbits (PSR J2032+4127, PSR J1024-0719) have no measured masses.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Companion mass (if dark)
  value: 2.34 (+0.26, -0.22) Msun; 95% 1.94-2.91; P(>1.4) > 0.999, P(>2.5) = 0.27, P(>3) = 0.012
  dim: host 1.03 (+0.12, -0.10) Msun from TESS asteroseismology and stellar models; best-fitting mass below ~3.1 Msun for any period
- label: Orbit
  value: P = 34 (+20, -8) yr, e = 0.60, periastron 2015.4, a = 15.8 au
  dim: Gaia DR4 epoch astrometry (acceleration significance 119) + RVS velocities + RAVE 2012; DR4 catalogue gives no orbit
- label: Nature
  value: open - single neutron star or black hole, faint stellar multiple, or white-dwarf system
  dim: likelihood ratios 0.5-26; exploratory population model P(single NS/BH) ~ 0.005 (0.0005-0.047)
- label: Test
  value: 'RV -86.2 km/s (68%: -86.8 to -85.4) at end of 2026; multi-epoch high-resolution spectra test the stellar alternatives'
  dim: one new velocity also shrinks the period range
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS epoch velocities for source 6077537779376095104 (public); RAVE DR6; TESS light curves. Code, inputs and posterior summaries: code.zip at doi:10.5281/zenodo.25165249.'
credit:
  observed_by: ESA Gaia (DPAC); RAVE; TESS
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Acceleration and velocity trend: Gaia DR3/DR4 non-single-star catalogues. Orbit and dynamical mass: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Gaia DR3 SecondDegreeTrendSB1 and DR4 TrendSB1 + JerkColour (credited as the detection of the acceleration)
  - No published orbit or mass found (SIMBAD, arXiv, Zenodo, Skydex; Dec 13 2026)
---
