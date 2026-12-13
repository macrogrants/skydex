---
id: tyc-8923-1133-1-neutron-star-candidate
name: 'A Neutron Star Candidate Orbits TYC 8923-1133-1 Every Nine Years'
short_description: 'A red giant with an asteroseismic mass orbits an unseen 1.68 solar-mass companion every 8.8 years'
subtitle: 'Neutron-star candidate · Gaia DR4 epoch astrometry + RVS epoch velocities (catalogue orbit refitted) · TESS asteroseismology · GALEX'
claim: 'The red giant TYC 8923-1133-1 (G = 11.06, 1.07 kpc) orbits an unseen companion of 1.68 +- 0.08 Msun every 8.80 years: a neutron-star candidate. Gaia DR4 publishes the orbit and a 1.66 [1.34, 2.02] Msun companion that leaves a white dwarf open. Refitting 63 astrometric transits and 32 radial velocities gives P = 8.80 (+0.63/-0.51) yr, e = 0.256 +- 0.030, K = 10.55 +- 0.21 km/s. TESS oscillations in 38 sectors (shown by pixel maps to be the giant''s own) and the K-band luminosity give the giant 1.24 +- 0.08 Msun. With that error included the companion is above 1.46 Msun at 3 sigma and 1.38 Msun or less is disfavoured at 4.2 sigma (3.5-3.7 sigma for a lighter giant), assuming chi-square behaviour that is untested for an orbit covering 59% of a cycle. The limit rests on the last year of DR4 astrometry: without the last 13 transits it falls to 1.35 Msun (2.6 sigma), so a white dwarf near its mass limit remains possible, as does an inner pair of dwarfs or white dwarfs. Paper and code: doi:10.5281/zenodo.25166013.'
claim_type: 'neutron-star candidate (refit of a Gaia DR4 catalogue orbit with an asteroseismic host mass; a massive white dwarf or an inner pair is not excluded)'
kind: neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 119.74795
  dec_deg: -66.22665
identifiers:
- 'TYC 8923-1133-1 = Gaia DR4 5274668959928784256 = TIC 306579232'
- doi:10.5281/zenodo.25166013
images:
  figure: findings/assets/tyc-8923-1133-1-neutron-star-candidate/figure.webp
  figure_caption: '(a) Gaia RVS velocities of TYC 8923-1133-1 with the joint orbit. (b) Companion mass against the giant''s mass (grey bands: +-1 and +-2 sigma of the asteroseismic mass): best fit and 3-sigma lower limits for the adopted model, without the last 13 transits, and for the combined stress test. Dotted: the 1.38 Msun white-dwarf limit.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Orbit'
  value: 'P = 8.80 (+0.63/-0.51) yr, e = 0.256 +- 0.030, K = 10.55 +- 0.21 km/s'
  dim: 'joint refit of 63 Gaia DR4 astrometric transits and 32 RVS velocities; 3-sigma period range 7.6-11.3 yr'
- label: 'Companion'
  value: '1.68 +- 0.08 Msun; above 1.46 Msun at 3 sigma'
  dim: 'giant 1.24 +- 0.08 Msun (TESS oscillations, 38 sectors, and K-band luminosity); 1.38 Msun or less disfavoured at 4.2 sigma, 3.5-3.7 sigma for a lighter giant'
- label: 'Main limitation'
  value: 'without the last 13 transits: above 1.35 Msun (2.6 sigma)'
  dim: 'the last year of DR4 astrometry carries the period; 1.9-2.1 sigma if the giant is also lighter. Velocities good to 1 km/s before 2030 test it'
- label: 'Darkness'
  value: 'photocentre moves 0.94 (+0.08/-0.07) times as far as the giant'
  dim: 'a single main-sequence companion is excluded above 1.16 Msun by the near ultraviolet and above 1.62 Msun by the photocentre'
- label: 'Not excluded'
  value: 'a white dwarf near its mass limit; an inner pair of dwarfs (0.7-1.7% of the light) or of white dwarfs'
  dim: 'a high-resolution spectrum tests the brighter dwarf pairs; Gaia DR5 covers the whole orbit'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, epoch velocities and catalogue tables of source 5274668959928784256 (public); TESS-SPOC and QLP light curves and TESScut cutouts (MAST); GALEX, SkyMapper, 2MASS, AllWISE, Tycho-2, UCAC5 (VizieR); MIST tables. Code: tyc8923_neutron_star_candidate_code.zip at doi:10.5281/zenodo.25166013.'
credit:
  observed_by: 'ESA Gaia (DPAC); NASA TESS; GALEX'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'The orbit and a companion mass of 1.66 Msun are published in the Gaia DR4 non-single-star and mass tables (DPAC). Oscillations first detected by Hon et al. (2021). Asteroseismic host mass, joint refit and the neutron-star candidacy: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 nss_two_body_orbit and mass table (catalogue orbit and 1.66 Msun companion, credited)'
  - 'SIMBAD (one reference: Hon et al. 2021, asteroseismology); arXiv full-text search for the Tycho, TIC and Gaia identifiers'
  result: 'We found no earlier claim of a compact companion to this star. The orbit itself is from Gaia DR4.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25166013 (2026-12-13)
---
