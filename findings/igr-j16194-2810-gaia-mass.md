---
id: igr-j16194-2810-gaia-mass
name: 'Gaia Weighs the Compact Object in IGR J16194-2810'
short_description: 'Gaia DR4 resolves the red giant''s 0.25 mas orbit in this symbiotic X-ray binary and measures its inclination'
subtitle: 'Orbit and mass measurement · Gaia DR4 epoch astrometry + RVS epoch velocities + published ground velocities · Swift/XRT check'
claim: 'Gaia DR4 resolves the 0.248 mas orbit of the red giant in the symbiotic X-ray binary IGR J16194-2810 and measures its inclination by geometry: i = 86.6 (+2.4, -3.5) deg, and above 72.0 deg at 95% confidence in every fit we tried. With the inclination no longer taken from a model of the giant''s shape, the 192.5 d spectroscopic orbit yields the mass of the accreting compact object, Mc = 1.27 +- 0.02 Msun, from Gaia''s 68 astrometric transits and 22 radial velocities alone, for a giant of 0.99 Msun. The astrometry by itself finds the orbit (Delta chi2 = 485) at the spectroscopic period and with the size the velocities predict, so the companion is dark. The result confirms the nearly edge-on orbit that Nagarajan et al. (2024) inferred from ellipsoidal light curves and excludes the 55-70 deg of Hinkle et al. (2024); the giant fills 0.76-0.82 of its Roche lobe. What now limits the mass is the velocity amplitude: the two published ground-based data sets give amplitudes 4% and 5% below Gaia''s, and Mc = 1.18 and 1.17 Msun, and Mc scales as the giant mass to the power 0.47. Every combination lies below the Chandrasekhar mass: given its X-ray spectrum, this is a light neutron star. The giant should eclipse the neutron star for about 15.9 d each orbit; predicted mid-eclipses are 2027 March 17 and 2027 September 26. Paper and code: doi:10.5281/zenodo.25157503.'
claim_type: 'orbit inclination and compact-object mass measurement (astrometric + spectroscopic)'
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 244.88893
  dec_deg: -28.12778
identifiers:
- 'IGR J16194-2810 = Gaia DR4 6039227323926220544'
- doi:10.5281/zenodo.25157503
images:
  figure: findings/assets/igr-j16194-2810-gaia-mass/figure.webp
  figure_caption: 'Gaia weighs the compact object in IGR J16194-2810. (a) The giant''s orbit on the sky from the combined fit, with the 68 Gaia DR4 transits; each transit measures position along one direction only, drawn as a bar of +-1 sigma through the point. (b) Radial velocities of the giant from Gaia, Hinkle et al. 2024 (H24) and Nagarajan et al. 2024 (N24), folded on the orbit; the curve has Gaia''s amplitude. (c) Swift/XRT count rate at every public pointing against orbital phase from the conjunction with the giant in front; the band is the predicted eclipse, the arrow is the upper limit of Bozzo et al. 2023. (d) Compact-object mass against the assumed giant mass: Gaia alone (band, 68%) and with the two ground-based amplitudes; the dotted line is the Chandrasekhar mass.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Inclination'
  value: 'i = 86.6 (+2.4, -3.5) deg; above 72.0 deg at 95% in every fit tried'
  dim: 'geometric, from 68 Gaia DR4 transits; confirms Nagarajan et al. 2024 (ellipsoidal light curves); excludes the 55-70 deg of Hinkle et al. 2024'
- label: 'Astrometric orbit'
  value: '0.248 mas photocentre orbit, Delta chi2 = 485, at the 192.5 d spectroscopic period'
  dim: 'DR4 lists the star as a single-lined spectroscopic binary (P = 192.54 d); the astrometric orbit has the size the velocities predict for a dark companion'
- label: 'Compact-object mass'
  value: '1.27 +- 0.02 Msun from Gaia data alone, for a giant of 0.99 Msun'
  dim: '1.18 and 1.17 Msun with the two published ground-based amplitudes (4% and 5% below Gaia''s); scales as the giant mass to the power 0.47; all below the Chandrasekhar mass'
- label: 'Roche lobe'
  value: 'the giant fills 0.76-0.82 of its Roche lobe'
  dim: 'not all of it'
- label: 'Predicted eclipse'
  value: 'about 15.9 d per orbit; mid-eclipse 2027 March 17 and 2027 September 26'
  dim: 'the only Swift pointing that failed to detect the source began 7.9 d after conjunction, at the predicted end of an eclipse'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS epoch velocities of source 6039227323926220544 (public); published velocities of Hinkle et al. 2024 and Nagarajan et al. 2024; public Swift/XRT pointings (HEASARC). Code, inputs and results: igr_j16194_2810_mass_code.zip at doi:10.5281/zenodo.25157503.'
credit:
  observed_by: 'ESA Gaia (DPAC); K. Hinkle et al. and P. Nagarajan et al. (ground velocities); Swift/XRT team'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Spectroscopic orbit: Hinkle et al. 2024, Nagarajan et al. 2024 and the Gaia DR4 non-single-star tables (P = 192.54 d). Neutron-star nature from the X-ray spectrum: Kitamura et al. (cited in the paper). Nearly edge-on inclination first inferred from ellipsoidal light curves by Nagarajan et al. 2024. Swift upper limit: Bozzo et al. 2023. Astrometric orbit, geometric inclination and the mass from it: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Hinkle et al. 2024 (arXiv 2405.02270); Nagarajan et al. 2024 (arXiv 2405.17560); Bozzo et al. 2023'
  - 'Gaia DR4 non-single-star tables (single-lined spectroscopic orbit, P = 192.54 d, K = 27.09 km/s)'
  result: 'A known symbiotic X-ray binary with a known spectroscopic orbit. The geometric inclination confirms Nagarajan et al. 2024.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157503 (2026-12-13)
---
