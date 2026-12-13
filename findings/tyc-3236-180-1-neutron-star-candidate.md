---
id: tyc-3236-180-1-neutron-star-candidate
name: 'A Third Neutron Star Candidate Orbits TYC 3236-180-1'
short_description: 'A red giant with an asteroseismic mass orbits an unseen 1.78 solar-mass companion every 13.5 years'
subtitle: 'Neutron-star candidate · Gaia DR4 epoch astrometry + RVS epoch velocities (catalogue orbit refitted) · TESS asteroseismology · GALEX'
claim: 'The red giant TYC 3236-180-1 (G = 10.67, 0.93 kpc) orbits an unseen companion of 1.78 +- 0.08 Msun every 13.5 years: a neutron-star candidate. Gaia DR4 publishes the orbit. Refitting it from the public measurements, 138 astrometric transits and 67 radial velocities, gives P = 13.5 +- 1.3 yr, e = 0.31 +- 0.04, i = 64.8 +- 0.8 deg and K = 9.65 +- 0.14 km/s. The giant oscillates: TESS photometry and its K-band luminosity give it a mass of 1.47 +- 0.11 Msun. With that uncertainty included, the companion is above 1.54 Msun at 3 sigma and the 1.38 Msun white-dwarf limit is excluded at a formal 5.1 sigma (2.8 sigma if the host-mass error is doubled). The Gaia DR4 mass table lists a companion of 1.49 Msun for an isochrone host mass of 0.96 Msun, at which a massive white dwarf would still be allowed; the asteroseismic mass removes that option. The photocentre moves 1.00 +- 0.04 times as far as the giant, as it must if the companion is dark. One ordinary star of the companion''s mass is excluded. The companion is dark only if it is not a close pair of K dwarfs, which would give 1.0-4.7% of the light; the present data cannot exclude such a pair, and one high-resolution spectrum can. The data cover 35% of the orbit, so the period is known to 10% (3 sigma: 10.6-20.4 yr); the mass limits allow for this. Paper and code: doi:10.5281/zenodo.25157521.'
claim_type: 'neutron-star candidate (refit of a Gaia DR4 catalogue orbit with an asteroseismic host mass; a close K-dwarf pair is not excluded)'
kind: neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 355.86263
  dec_deg: 40.69817
identifiers:
- 'TYC 3236-180-1 = Gaia DR4 1921926469721826560'
- doi:10.5281/zenodo.25157521
images:
  figure: findings/assets/tyc-3236-180-1-neutron-star-candidate/figure.webp
  figure_caption: '(a) Gaia RVS velocities of TYC 3236-180-1 with the joint orbit (line) and the range of orbits within 3 sigma in period (band); grey: span of the DR4 astrometry. (b) Companion mass against the giant''s mass: best fit (dotted) and 3-sigma lower limits for the adopted model and two test variants. Green bands: asteroseismic mass of the giant, +-1 and +-2 sigma; the dot marks M1 - 2 sigma. Square: the Gaia DR4 mass table, with its intervals.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Orbit'
  value: 'P = 13.5 +- 1.3 yr, e = 0.31 +- 0.04, i = 64.8 +- 0.8 deg, K = 9.65 +- 0.14 km/s'
  dim: 'refit of the Gaia DR4 catalogue orbit from 138 astrometric transits and 67 radial velocities; data cover 35% of the orbit (3 sigma: 10.6-20.4 yr)'
- label: 'Companion'
  value: '1.78 +- 0.08 Msun; above 1.54 Msun at 3 sigma'
  dim: 'host 1.47 +- 0.11 Msun (TESS oscillations and K-band luminosity); 1.38 Msun excluded at a formal 5.1 sigma, 2.8 sigma if the host-mass error is doubled; excluded for any giant heavier than 1.03 Msun'
- label: 'Against the DR4 mass table'
  value: 'DR4 lists 1.49 Msun for an isochrone host mass of 0.96 Msun'
  dim: 'at that host mass a massive white dwarf would still be allowed; the asteroseismic mass removes that option'
- label: 'Darkness'
  value: 'photocentre moves 1.00 +- 0.04 times as far as the giant'
  dim: 'one ordinary star of the companion''s mass (13% or more of the light) excluded at 7.2 sigma and by the near ultraviolet'
- label: 'Not excluded'
  value: 'a close pair of K dwarfs giving 1.0-4.7% of the light'
  dim: 'one high-resolution spectrum can exclude it; one new velocity will fix the period'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, epoch velocities and catalogue tables of source 1921926469721826560 (public); TESS light curves and GALEX (MAST, VizieR); Tycho-2, 2MASS, UCAC5 (VizieR); MIST tables. Code, inputs and results: tyc3236_neutron_star_candidate_code.zip at doi:10.5281/zenodo.25157521.'
credit:
  observed_by: 'ESA Gaia (DPAC); NASA TESS; GALEX'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'The orbit and a companion mass of 1.49 Msun (for an isochrone host mass) are published in the Gaia DR4 non-single-star and mass tables. Asteroseismic host mass, refit and the neutron-star candidacy: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 nss_two_body_orbit and mass table (catalogue orbit and 1.49 Msun companion, credited)'
  - 'SIMBAD and VizieR (CDS)'
  result: 'We found no earlier claim of a compact companion to this star. The orbit itself is from Gaia DR4.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157521 (2026-12-13)
---
