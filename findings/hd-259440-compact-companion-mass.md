---
id: hd-259440-compact-companion-mass
name: 'Gaia Constrains the Compact Companion of HD 259440'
short_description: 'Gaia DR4 favours a neutron star in the gamma-ray binary HESS J0632+057; a black hole above 3 solar masses is unlikely'
subtitle: 'Mass constraint · Gaia DR4 epoch astrometry + published spectroscopic orbits (Matchett & van Soelen 2024) · gamma-ray binary HESS J0632+057'
claim: 'Gaia DR4 epoch astrometry, combined with the published spectroscopic orbits, favours a neutron-star companion in HD 259440 (MWC 148), the Be star of the gamma-ray binary HESS J0632+057, and makes a black hole above 3 Msun unlikely. With the period and shape from spectroscopy, the 85 Gaia transits show a photocentre orbit of 81 (+22, -23) microarcsec (Delta(2 lnL) = 23.5); a fit as good arises in 0.005-0.41% of simulated single-star data sets and in 1 of 91 nearby stars of similar brightness. Fitting astrometry and K together for the two solutions of Matchett & van Soelen (2024), with instrumental terms included, gives M2 = 1.40 (+0.22, -0.20) Msun (SALT+C12 H-alpha solution) or 1.38 (+0.40, -0.35) Msun (SALT+M18) for a Be star of 13-19 Msun, and 1.56 (+0.30, -0.26) or 1.53 (+0.48, -0.41) Msun for 13-25 Msun. The posterior probability of M2 > 3 Msun is below 0.03% and at most 0.91%. The penalised profile likelihood rejects 3 Msun for SALT+C12 H-alpha at Delta(2 lnL) >= 14.2 (>= 8.0 at 25 Msun) but for SALT+M18 only at 4.6-13.1 (1.4-2.8 at 25 Msun), so there the limit rests largely on the priors; 5 Msun is rejected at >= 26 and >= 12. The inclination is not measured. The mass limit needs only the upper bound on the orbit''s size, not the detection. Paper and code: doi:10.5281/zenodo.25157659.'
claim_type: 'companion-mass constraint (astrometry + published spectroscopic orbits); partly prior-dependent for one solution'
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 98.2469
  dec_deg: 5.80032
identifiers:
- 'HD 259440 = MWC 148 = HESS J0632+057 = Gaia DR4 3131822364779745536'
- doi:10.5281/zenodo.25157659
images:
  figure: findings/assets/hd-259440-compact-companion-mass/figure.webp
  figure_caption: 'Gaia DR4 and the companion of HD 259440, for the two published spectroscopic orbits (blue solid: SALT+C12 H-alpha; orange dashed: SALT+M18). (a) Fit quality against companion mass for a Be star of 16 Msun, from the astrometry and the spectroscopic K together, with the orbital shape held at the published values. Thick lines: single-star terms plus orbit. Thin lines: with scan-direction terms also fitted. Grey: M2 > 3 Msun. (b) The Be star''s velocity semi-amplitude predicted from the Gaia astrometry with the spectroscopic period and shape but without the spectroscopic K (histograms), and the spectroscopic measurements (points with 1-sigma bars). (c) Posterior of the companion mass from astrometry and K together, for a Be star of 13-19 Msun, with scan-direction terms and the parallax zero-point uncertainty included. Arrow: the range estimated by Zamanov et al. 2017.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Photocentre orbit'
  value: '81 (+22, -23) microarcsec, Delta(2 lnL) = 23.5, from 85 Gaia transits'
  dim: 'period and shape from spectroscopy; as good a fit in 0.005-0.41% of simulated single-star data sets and in 1 of 91 nearby stars of similar brightness'
- label: 'Companion mass, Be star 13-19 Msun'
  value: '1.40 (+0.22, -0.20) Msun (SALT+C12 H-alpha) or 1.38 (+0.40, -0.35) Msun (SALT+M18)'
  dim: '1.56 (+0.30, -0.26) or 1.53 (+0.48, -0.41) Msun for 13-25 Msun; spectroscopic solutions of Matchett & van Soelen 2024'
- label: 'Black hole above 3 Msun'
  value: 'posterior probability below 0.03% (SALT+C12 H-alpha) and at most 0.91% (SALT+M18)'
  dim: 'profile likelihood rejects 3 Msun at Delta(2 lnL) >= 14.2 for SALT+C12 H-alpha but only 4.6-13.1 for SALT+M18 (1.4-2.8 at 25 Msun), where the limit rests largely on the priors; 5 Msun rejected at >= 26 and >= 12'
- label: 'Consistency'
  value: 'astrometry predicts K = 6.2 (+1.8, -1.8) km/s against the measured 6.9 +- 0.8 km/s'
  dim: 'prediction made without the spectroscopic K'
- label: 'Not measured'
  value: 'the inclination'
  dim: 'it moves from edge-on to 112-138 deg when scan-direction terms are fitted, so the spin-orbit angle stays open'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 per-source epoch astrometry of source 3131822364779745536 (public); spectroscopic orbits of Matchett & van Soelen 2024. Code, inputs and results: hd259440_compact_mass_code.zip at doi:10.5281/zenodo.25157659.'
credit:
  observed_by: 'ESA Gaia (DPAC); Matchett & van Soelen 2024 (SALT), Casares et al. 2012 and Moritani et al. 2018 (spectroscopy)'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Spectroscopic orbits: Matchett & van Soelen 2024 (SALT velocities combined with those of Casares et al. 2012, C12, or Moritani et al. 2018, M18). Earlier mass estimate: Zamanov et al. 2017. Astrometric constraint on the companion mass: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Matchett & van Soelen 2024 (spectroscopic orbits); Zamanov et al. 2017 (mass range)'
  - 'SIMBAD and VizieR (CDS)'
  result: 'A known gamma-ray binary. Spectroscopy alone gave only a minimum companion mass, which left room for a massive companion on a nearly face-on orbit.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157659 (2026-12-13)
---
