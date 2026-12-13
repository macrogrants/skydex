---
id: kic-6448982-neutron-star-candidate
name: 'A New Neutron Star Candidate Orbits the Kepler Giant KIC 6448982'
short_description: 'A red-clump giant with an asteroseismic mass orbits an unseen 1.74 solar-mass companion every 6.9 years'
subtitle: 'Neutron-star candidate · Gaia DR4 transit astrometry + RVS epoch velocities · APOGEE, LAMOST, Kepler · asteroseismic host mass (APOKASC-3)'
claim: 'The red-clump giant KIC 6448982 (G = 12.56, 2.31 kpc) orbits an unseen companion of 1.74 +- 0.09 Msun every 6.86 years: a neutron-star candidate. A joint fit of the public Gaia DR4 transit astrometry and epoch radial velocities gives P = 2506 +- 113 d, e = 0.309 +- 0.030, i = 85.6 +- 0.4 deg and K = 13.6 +- 0.4 km/s, and predicts the star''s one APOGEE velocity to +0.12 +- 0.22 km/s. The giant''s mass is asteroseismic, 1.294 +- 0.053 Msun (APOKASC-3). With that uncertainty included, the companion is above 1.48 Msun at 3 sigma and the conventional 1.38 Msun white-dwarf limit is excluded at a formal 4.5 sigma (3.6 sigma if the host-mass error is doubled). The photocentre moves 1.04 +- 0.07 times as far as the giant, consistent with a dark companion. A single main-sequence star of that mass is disfavoured by the photocentre at 2.0-3.5 sigma. The data cannot exclude a close inner binary instead: two dwarfs giving 0.7-4.1% of the light if equal and up to 5% if unequal, or a pair containing a white dwarf. Velocities through the 2028.5 maximum test the orbit, and repeated spectra test the binary. Paper and code: doi:10.5281/zenodo.25157482.'
claim_type: 'neutron-star candidate (joint astrometric + spectroscopic orbit; a close inner binary is not excluded)'
kind: neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 293.78438
  dec_deg: 41.84291
identifiers:
- 'KIC 6448982 = Gaia DR4 2077614911039516928 = 2MASS J19350826+4150345'
- doi:10.5281/zenodo.25157482
images:
  figure: findings/assets/kic-6448982-neutron-star-candidate/figure.webp
  figure_caption: 'Top: Gaia RVS, APOGEE and LAMOST velocities of KIC 6448982 with the joint orbit (grey band: span of the DR4 astrometry). Bottom: 3-sigma lower limit on the companion mass against the giant''s mass: adopted model (blue), without the distance (orange) and without the parallax-bias correction (green). Bands: APOKASC-3 mass, +-1 and 2 sigma (Pinsonneault et al. 2025); the dot marks M1 - 2 sigma.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Orbit'
  value: 'P = 2506 +- 113 d, e = 0.309 +- 0.030, i = 85.6 +- 0.4 deg, K = 13.6 +- 0.4 km/s'
  dim: 'joint fit of Gaia DR4 transit astrometry and epoch velocities; predicts the one APOGEE velocity to +0.12 +- 0.22 km/s; excludes the central period of the poorly constrained DR4 catalogue orbit (Delta chi2 = 15.6)'
- label: 'Companion'
  value: '1.74 +- 0.09 Msun; above 1.48 Msun at 3 sigma'
  dim: 'host 1.294 +- 0.053 Msun (asteroseismic, APOKASC-3); 1.38 Msun excluded at a formal 4.5 sigma, 3.6 sigma if the host-mass error is doubled'
- label: 'Darkness'
  value: 'photocentre moves 1.04 +- 0.07 times as far as the giant'
  dim: 'consistent with a dark companion; one main-sequence star of that mass (at least 9% of the light) disfavoured at 2.0-3.5 sigma'
- label: 'Not excluded'
  value: 'a close inner binary: two dwarfs (0.7-4.1% of the light if equal, up to 5% if unequal) or a pair containing a white dwarf'
  dim: 'about a third of injected equal-mass dwarf pairs cross the detection threshold of the one APOGEE spectrum; no Kepler eclipses excludes 6-8% of them; unequal pairs not tested'
- label: 'Tests'
  value: 'velocities through the 2028.5 maximum; repeated spectra'
  dim: 'the first tests the orbit, the second the inner-binary alternative'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epoch velocities and catalogue rows of source 2077614911039516928 (public); APOGEE DR17 visit velocity and spectra; LAMOST DR5 velocity; APOKASC-3; 2MASS; Kepler long-cadence light curves. Code, inputs and results: kic6448982_neutron_star_candidate_code.zip at doi:10.5281/zenodo.25157482.'
credit:
  observed_by: 'ESA Gaia (DPAC); SDSS/APOGEE; LAMOST; NASA Kepler'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Asteroseismic host mass: APOKASC-3 (Pinsonneault et al. 2025). A poorly constrained orbit for the star is in the Gaia DR4 non-single-star catalogue. Joint orbit, companion mass and the neutron-star candidacy: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 nss_two_body_orbit (poorly constrained catalogue orbit, credited)'
  - 'SIMBAD and VizieR (CDS)'
  result: 'We found no earlier claim of a compact companion to this star.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157482 (2026-12-13)
---
