---
id: 4u-1954-319-joint-gaia-orbit
name: 4U 1954+319 - first joint astrometric and spectroscopic orbit
short_description: Gaia DR4 astrometry and velocities give the four-year orbit of a red-supergiant X-ray binary and weigh its neutron star
subtitle: Orbit measurement · Gaia DR4 epoch astrometry + RVS epoch velocities + published ground velocities · Swift/BAT check
claim: 'First joint astrometric and spectroscopic orbit of the red-supergiant X-ray binary 4U 1954+319: P = 1452 (+23, -19) d, e = 0.162 +- 0.029, i = 113.1 (+3.6, -3.4) deg. The mass function and the astrometric inclination give a compact object of 1.20 (+0.06, -0.05) Msun for a 9 Msun donor (1.02-1.66 Msun for 7-15 Msun), without the distance. The Gaia DR4 catalogue orbit (1531 +- 87 d, astrometry only) was the first measurement; ours agrees with it at 0.9 sigma and has a statistical error 4 times smaller. The 1296.6 d value in one catalogue is a Roche-lobe lower limit (Hinkle et al. 2020), not a period. Errors include velocity noise correlated over weeks; slower noise of 0.5 km/s, neither required nor excluded, would move the best-fitting period from 1445 to 1460-1472 d. Paper and code: doi:10.5281/zenodo.25154935.'
claim_type: orbit and mass measurement (joint astrometric + spectroscopic fit)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 298.92640
  dec_deg: 32.09693
identifiers:
- 4U 1954+319 = Gaia DR4 2034031438383765760
- doi:10.5281/zenodo.25154935
images:
  figure: findings/assets/4u-1954-319-joint-gaia-orbit/figure.webp
  figure_caption: '(a) The 47 Gaia RVS epoch velocities (orange) and the 27 AST/FFES velocities of Hinkle et al. 2020 (blue squares, shifted to the Gaia zero point), with the adopted joint orbit (solid) and the best orbit of the same model at the DR4 catalogue period (dashed). (b) Period likelihood profiles from the Gaia astrometry alone, the velocities alone, all data with white velocity noise, and all data with correlated velocity noise (black dashed, the adopted noise model). Grey: the DR4 catalogue period and its 1-sigma range; purple dotted: the 1296.6 d Roche-lobe minimum period of Hinkle et al. 2020.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Orbit
  value: P = 1452 (+23, -19) d, e = 0.162 +- 0.029, i = 113.1 (+3.6, -3.4) deg
  dim: 109 Gaia transits, 47 Gaia + 27 ground velocities; errors statistical, with week-scale correlated velocity noise
- label: Compact object
  value: 1.20 (+0.06, -0.05) Msun for a 9 Msun donor; 1.02-1.66 Msun for 7-15 Msun
  dim: from the mass function 0.0129 +- 0.0012 Msun and the astrometric inclination; no distance needed
- label: Against the DR4 catalogue orbit
  value: agrees at 0.9 sigma of 1531 +- 87 d; statistical error 4 times smaller; 1.0% of the posterior above 1531 d
  dim: slow velocity noise of 0.5 km/s would move the best period to 1460-1472 d; astrometry alone prefers a longer period (1.6 sigma)
- label: Swift/BAT
  value: hard X-ray flux higher near periastron, p = 0.007 for the adopted orbit (median 0.04 over its posterior)
  dim: modest significance; independent of the optical data
reproduce:
  command: 'FULL=1 paper/build.sh'
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epoch velocities and nss_two_body_orbit row for source 2034031438383765760 (public); Table 1 of Hinkle et al. 2020; Swift/BAT transient-monitor light curve. Code, inputs and result files: 4u1954_orbit_code.zip at doi:10.5281/zenodo.25154935.'
credit:
  observed_by: ESA Gaia (DPAC); K. Hinkle et al. (AST/FFES velocities); Swift/BAT team
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Counterpart and Roche-lobe period limit: Hinkle et al. 2020. First orbit (astrometric): Gaia DR4 non-single-star catalogue. Joint orbit and mass: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Gaia DR4 nss_two_body_orbit (astrometric orbit, 1531 +- 87 d) - credited as the first measurement
  - Hinkle et al. 2020 (period lower limit); Bozzo et al. 2022, Mao & Li 2024, Salganik et al. 2026 (no measured orbit used)
---
