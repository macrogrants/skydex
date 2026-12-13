---
id: bd-48-95-neutron-star-candidate
name: 'A Nearby Neutron Star Candidate Orbits the Bright Giant BD+48 95'
short_description: 'A ninth-magnitude red giant orbits an unseen 1.59 solar-mass companion every 14.3 years'
subtitle: 'Neutron-star candidate · Gaia DR4 epoch astrometry + RVS epoch velocities (joint refit) · TESS asteroseismology · GALEX · ROSAT'
claim: 'The red giant BD+48 95 (G = 9.13, 513 pc) orbits an unseen companion of 1.59 (+0.09/-0.08) Msun every 14.3 years: a neutron-star candidate. Fitting 99 Gaia DR4 astrometric transits and 21 RVS velocities together gives P = 14.3 yr (3 sigma: 12.2-17.4), e = 0.372 +- 0.024, K = 5.59 +- 0.12 km/s. TESS oscillations (shown by pixel maps to be the giant''s own) and the K-band luminosity give the giant 1.42 +- 0.12 Msun, where the DR4 mass table used an isochrone mass of 0.96 Msun flagged as uncertain for a giant. With the giant''s mass and the parallax-bias correction included, the companion is above 1.34 Msun at 3 sigma and a white dwarf is disfavoured at 2.5 sigma (2.0 sigma in a conservative test with inflated orbit errors), so a white dwarf near its mass limit remains possible, as does an inner pair of dwarf stars or white dwarfs. Paper and code: doi:10.5281/zenodo.25166411.'
claim_type: 'neutron-star candidate (joint refit of Gaia DR4 epoch astrometry and velocities with an asteroseismic host mass; a massive white dwarf or an inner pair is not excluded)'
kind: neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 5.566439
  dec_deg: 49.776892
identifiers:
- 'BD+48 95 = TYC 3255-1214-1 = SAO 36302 = Gaia DR4 394291917765911552 = TIC 202327142'
- doi:10.5281/zenodo.25166411
images:
  figure: findings/assets/bd-48-95-neutron-star-candidate/figure.webp
  figure_caption: '(a) Gaia RVS velocities of BD+48 95 and the joint orbit; grey: span of the DR4 astrometry; dotted: 2027.0. (b) Companion mass against the giant''s mass (green: +-1 and +-2 sigma of the asteroseismic mass): 3-sigma limits with the giant''s mass fixed, the adopted companion mass with its 1-sigma error and 3-sigma lower limit, and the Gaia DR4 mass table. Dashed: the 1.38 Msun white-dwarf limit.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Orbit'
  value: 'P = 14.3 yr, e = 0.372 +- 0.024, K = 5.59 +- 0.12 km/s'
  dim: 'joint refit of 99 Gaia DR4 astrometric transits and 21 RVS velocities; 3-sigma period range 12.2-17.4 yr'
- label: 'Companion'
  value: '1.59 (+0.09/-0.08) Msun; above 1.34 Msun at 3 sigma'
  dim: 'giant 1.42 +- 0.12 Msun (TESS oscillations and K-band luminosity); white dwarf disfavoured at 2.5 sigma; below 1.20 / 1.30 Msun disfavoured at 4.7 / 3.5 sigma'
- label: 'Main limitation'
  value: 'conservative test with inflated orbit errors: above 1.28 Msun, white dwarf at 2.0 sigma'
  dim: 'the limit also needs both ends of the Gaia arc; only with an exact giant mass and parallax-bias correction would it be 1.48 Msun'
- label: 'Darkness'
  value: 'no single main-sequence star fits'
  dim: 'with its light, photocentre motion and mass linked the orbit allows one only for a giant lighter than 0.76 Msun (6.2 sigma); the near ultraviolet allows at most 1.20 Msun'
- label: 'Not excluded'
  value: 'a white dwarf near its mass limit; an inner pair of dwarf stars or of white dwarfs'
  dim: 'high-resolution spectra at several epochs and far-ultraviolet data can test the pair; the orbit predicts -25.7 km/s at 2027.0'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, epoch velocities and catalogue tables of source 394291917765911552 (public); TESS-SPOC and QLP light curves and TESScut cutouts (MAST); GALEX, 2MASS, Tycho-2, UCAC5, ROSAT (VizieR); MIST tables. Code: bd48_95_neutron_star_candidate_code.zip at doi:10.5281/zenodo.25166411.'
credit:
  observed_by: 'ESA Gaia (DPAC); NASA TESS; GALEX'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Gaia DR4 publishes non-single-star solutions for this star, including a spectroscopic orbit and a 2.0 Msun companion in its mass table (DPAC). Oscillations first detected by Hon et al. (2021). Asteroseismic host mass, joint refit and the neutron-star candidacy: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 non-single-star and mass tables (catalogue solutions and companion mass, credited)'
  - 'Shahaf et al. (2026) DR4 orbit triage (star not in its neutron-star sample; DR4 mass flag marks the primary as a giant)'
  - 'SIMBAD (Hon et al. 2021 and two angular-diameter catalogues); arXiv full-text search for the BD, Tycho, TIC and Gaia identifiers'
  result: 'We found no earlier claim of a compact companion to this star. Its non-single-star solutions are from Gaia DR4.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25166411 (2026-12-13)
---
