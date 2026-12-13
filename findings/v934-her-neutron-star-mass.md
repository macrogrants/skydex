---
id: v934-her-neutron-star-mass
name: 'Gaia Weighs the Neutron Star in V934 Herculis'
short_description: 'Gaia DR4 resolves the M giant''s 12-year orbit: the neutron star is 1.56 solar masses if the giant is 1.6'
subtitle: 'Orbit and mass measurement · Gaia DR4 epoch astrometry + 252 radial velocities, 1982-2020 · Hipparcos-Gaia proper-motion check'
claim: 'The neutron star in the symbiotic X-ray binary V934 Her (4U 1700+24) has a mass of 1.56 +- 0.04 Msun (statistical) +- 0.03 Msun (parallax zero point) if its M-giant companion has the 1.6 Msun estimated from spectroscopy. The mass follows from the size of the giant''s own orbit, which Gaia DR4 epoch astrometry resolves: a semi-major axis of 6.92 +- 0.11 mas, or 3.84 au at the fitted distance of 554 +- 6 pc. The 138 Gaia transits are fitted together with 252 radial velocities from 1982 to 2020 in one Keplerian model with P = 4454 +- 28 d. The orbit lies 12.7 +- 0.4 deg from the plane of the sky, which is why velocities alone give a mass function of only 0.004 Msun and no mass. The neutron-star mass scales with the assumed giant mass: 1.46 Msun for 1.4 Msun and 1.65 Msun for 1.8 Msun, and it exceeds 1.38 Msun for any giant heavier than 1.25 Msun. The proper motion between the Hipparcos and Gaia epochs, which the fit did not use, agrees with the orbit''s prediction to 0.08 mas/yr; the Hipparcos-epoch proper motion differs by 2.7 sigma in one component, and including both moves the mass by +0.03 Msun. The dominant uncertainty is the giant''s mass, not the astrometry. Paper and code: doi:10.5281/zenodo.25157639.'
claim_type: 'orbit and neutron-star mass measurement (joint astrometric + spectroscopic fit; conditional on the giant mass)'
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 256.64376
  dec_deg: 23.97182
identifiers:
- 'V934 Her = 4U 1700+24 = Gaia DR4 4571810378118789760'
- doi:10.5281/zenodo.25157639
images:
  figure: findings/assets/v934-her-neutron-star-mass/figure.webp
  figure_caption: 'The orbit of the M giant in V934 Her and the mass of its neutron star. (a) The giant''s photocentre orbit on the sky (dark line: best fit; light lines: posterior draws; north up, east left). The thick orange arc is the part observed by Gaia DR4. (b) Radial velocities, 1982-2020, with instrument zero points and the 420-d pulsation term removed. The curve is not fitted to the velocities separately: its amplitude is fixed by the astrometric orbit size, parallax and inclination. (c) Neutron-star mass against the assumed giant mass (line: median; bands: 68% and 95%). The grey band is the spectroscopic range for the giant from Hinkle et al. 2019; the point marks 1.6 Msun.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Neutron-star mass'
  value: '1.56 +- 0.04 (statistical) +- 0.03 (parallax zero point) Msun, for a 1.6 Msun giant'
  dim: '1.46 Msun for a 1.4 Msun giant, 1.65 Msun for 1.8 Msun; above 1.38 Msun for any giant heavier than 1.25 Msun'
- label: 'Astrometric orbit'
  value: 'semi-major axis 6.92 +- 0.11 mas = 3.84 au at 554 +- 6 pc'
  dim: '138 Gaia DR4 transits'
- label: 'Period and inclination'
  value: 'P = 4454 +- 28 d; orbit 12.7 +- 0.4 deg from the plane of the sky'
  dim: 'one Keplerian model with 252 radial velocities, 1982-2020; velocities alone give a mass function of only 0.004 Msun'
- label: 'Hipparcos-Gaia check'
  value: 'proper motion between the two epochs agrees with the prediction to 0.08 mas/yr (not used in the fit)'
  dim: 'the Hipparcos-epoch proper motion differs by 2.7 sigma in one component; including both moves the mass by +0.03 Msun'
- label: 'Dominant uncertainty'
  value: 'the giant''s mass, not the astrometry'
  dim: 'giant mass from Hinkle et al. 2019'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS epoch velocities of source 4571810378118789760 (public); published radial velocities, 1982-2020 (CfA, Fairborn Observatory, and infrared and coude spectrographs at Kitt Peak, Mount Stromlo and Gemini South, as compiled by Hinkle et al. 2019); Hipparcos-Gaia proper motions. Code, inputs and results: v934_her_neutron_star_mass_code.zip at doi:10.5281/zenodo.25157639.'
credit:
  observed_by: 'ESA Gaia (DPAC); ESA Hipparcos; K. Hinkle et al. 2019 (ground velocities, 1982-2020: CfA, Fairborn, Kitt Peak, Mount Stromlo, Gemini South)'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Spectroscopic orbit (P = 4391 +- 33 d), giant mass estimate and the ground velocities: Hinkle et al. 2019. Astrometric orbit and the neutron-star mass from it: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Hinkle et al. 2019 (spectroscopic orbit and giant mass)'
  - 'SIMBAD and VizieR (CDS)'
  result: 'A known symbiotic X-ray binary with a known spectroscopic orbit. The mass is conditional on the giant mass.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157639 (2026-12-13)
---
