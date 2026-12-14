---
id: ucac2-9255556-heaviest-neutron-star-or-lightest-black-hole
name: 'UCAC2 9255556 - a 2.3 Msun dark companion hidden in Gaia DR4, possibly the heaviest neutron star or lightest black hole'
short_description: 'A 2.3 Msun unseen companion on a decades-long orbit, solved beyond the Gaia DR4 catalogue; possibly a NS or BH'
subtitle: Orbit and mass measurement · Gaia DR4 epoch astrometry + RVS epoch velocities + RAVE 2012 + TESS asteroseismology · nature open
claim: 'The red giant UCAC2 9255556 (Gaia DR4 6077537779376095104, 1.65 kpc) has an unseen companion of about twice its mass on a decades-long orbit. A joint fit of Gaia DR4 epoch astrometry and velocities (which cover the 2015.4 periastron) and a 2012 RAVE velocity gives, for a companion that emits no light, M2 = 2.34 (+0.26, -0.22) Msun (95%: 1.94-2.91) on an eccentric (e = 0.60) orbit of 34 (+20, -8) yr; DR4 itself lists the star only as an acceleration and a velocity trend. Above about 2.3 Msun, the upper end of measured neutron-star masses, a single dark companion would more likely be a black hole in the lower mass gap, and below it one of the heaviest neutron stars: P(M2 > 2.3) = 0.57 (0.33-0.80 across 29 variants and three codes). As a single dark object it would have the longest orbit of any neutron star or black hole with a measured mass. The companion exceeds the 1.4 Msun white-dwarf limit (P > 0.999) and its 95% lower bound is 1.69-2.02 Msun in every variant. eRASS1 detects no X-rays (L_X < ~2e31 erg/s). The alternative is open: a hidden pair or triple of faint stars, or white dwarfs, also fits (likelihood ratios 0.07-26; under population priors a single neutron star or black hole has 0.05-7%, mostly as a neutron star). Prediction: Gaia-scale velocity -86.2 km/s (68%: -86.8 to -85.4) at the end of 2026.'
claim_type: orbit and dynamical-mass measurement (nature open)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-14'
viewer: figure
coords:
  ra_deg: 185.43637
  dec_deg: -52.34303
identifiers:
- UCAC2 9255556 = Gaia DR4 6077537779376095104 = TIC 15530449
- doi:10.5281/zenodo.25174599
images:
  figure: findings/assets/ucac2-9255556-heaviest-neutron-star-or-lightest-black-hole/figure.webp
  figure_caption: 'Every neutron star and black hole with a measured mass and orbital period (compilation: Mathur 2026, doi:10.5281/zenodo.25162299). Grey: accreting binaries and binary pulsars. Black squares and open vermilion circles: dormant black holes and candidates found from a star''s motion; purple: published mass-gap candidates. Blue: 68% and 95% regions for UCAC2 9255556 if its companion is one dark object. Radio pulsars in wider orbits (PSR J2032+4127, PSR J1024-0719) have no measured masses.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Companion mass (if dark)
  value: 2.34 (+0.26, -0.22) Msun; 95% 1.94-2.91 (95% lower bound 1.69-2.02 in all 29 variants); P(>1.4) > 0.999, P(>2.3) = 0.57, P(>2.5) = 0.27, P(>3) = 0.012
  dim: host 1.03 (+0.12, -0.10) Msun from TESS asteroseismology and stellar models; best-fitting mass below ~3.1 Msun at any fixed period (an envelope of best fits, not an upper limit)
- label: Orbit
  value: P = 34 (+20, -8) yr, e = 0.60, periastron 2015.4, a = 15.8 au
  dim: Gaia DR4 epoch astrometry (acceleration significance 119) + RVS velocities + RAVE 2012; DR4 catalogue gives no orbit
- label: Nature
  value: open - single neutron star or black hole, faint stellar multiple, or white-dwarf system
  dim: likelihood ratios 0.5-26 (10-55 with a flat 1.2-3.5 Msun NS/BH mass prior); exploratory population models P(single NS/BH) 0.0005-0.07, set by priors
- label: Test
  value: 'RV -86.2 km/s (68%: -86.8 to -85.4) at end of 2026; multi-epoch high-resolution spectra test the stellar alternatives'
  dim: one new velocity also shrinks the period range
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS epoch velocities for source 6077537779376095104 (public); RAVE DR6; TESS light curves. Code, inputs and posterior summaries: code.zip at doi:10.5281/zenodo.25174599.'
credit:
  observed_by: ESA Gaia (DPAC); RAVE; TESS
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Acceleration and velocity trend: Gaia DR3/DR4 non-single-star catalogues. Orbit and dynamical mass: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-14'
  sources:
  - Gaia DR3 SecondDegreeTrendSB1 and DR4 TrendSB1 + JerkColour (credited as the detection of the acceleration)
  - No published orbit or mass found (SIMBAD, arXiv, Zenodo, Skydex; Dec 13 2026)
---
