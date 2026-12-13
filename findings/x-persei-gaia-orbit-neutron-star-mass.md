---
id: x-persei-gaia-orbit-neutron-star-mass
name: X Persei's neutron star is lighter than its spin suggested
short_description: 'Gaia DR4 and pulse timing weigh the neutron star in X Persei at 1.55 Suns, below the spin-torque 2.03'
subtitle: Orbit and mass measurement · Gaia DR4 epoch astrometry + published pulse-timing orbit · 623 pc
claim: 'To our knowledge the first astrometric orbit of the Be/X-ray binary X Persei (no earlier one found in a NASA ADS full-text search, 2026 December 13), from Gaia DR4 epoch astrometry fitted jointly with the pulse-timing orbit of Delgado-Marti et al. (2001), formal errors scaled by 2.28: the astrometry accepts the timing elements (delta chi2 = 2.0 for four constraints); P = 250.69 +- 0.45 d, a0 = 0.300 (+0.022, -0.019) mas. The neutron star weighs 1.55 (1.42-1.68) Msun for a Be-star mass of 13.5 +- 1.5 Msun and 1.71 (1.56-1.88; 95 per cent 1.44-2.03) Msun for 13-20 Msun; the parallax zero-point correction lowers both by 0.06. Both are lower than the spin-torque estimate 2.03 +- 0.17 Msun (Yatabe et al. 2018); only the 95 per cent interval for 13-20 Msun reaches it. With five colour terms (the star changed colour; method of Waikar 2026, doi:10.5281/zenodo.25002120), which predict held-out visits better, the mass is 1.54 (+0.24, -0.21) Msun, and with scan-angle harmonics 1.30 Msun, for the spectroscopic Be-star mass 15.5 (12-20) Msun; central values 1.25-1.71 Msun across models and Be-star masses. Gaia alone traverses the orbit clockwise (by 68 in log-likelihood). The Gaia DR4 archive first recorded the periodicity (252.6 d) with no orbit; the amplitude is close to the one Tomsick & Muterspaugh (2010) predicted. Paper and code: doi:10.5281/zenodo.25167750.'
claim_type: orbit and mass measurement (joint fit of Gaia DR4 astrometry and the published pulse-timing orbit)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 58.84615
  dec_deg: 31.04584
identifiers:
- X Persei = 4U 0352+309 = HD 24534 = Gaia DR4 168450545792009600
- doi:10.5281/zenodo.25167750
images:
  figure: findings/assets/x-persei-gaia-orbit-neutron-star-mass/figure.webp
  figure_caption: 'The orbit of the Be star in X Persei on the sky, about the centre of mass. Blue: joint fit to Gaia DR4 astrometry and pulse timing (colour model). Orange: Gaia, one point per visit (30 visits, 86 transits), placed at the model position plus its along-scan residual, error bar along the scan. Gaia measures only the along-scan coordinate, so this is a reconstruction; the paper shows the fit in the measured quantity.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Orbit (Gaia alone)
  value: a0 = 0.275 (+0.018, -0.015) mas, P = 250.2 +- 0.9 d, clockwise; i > 141 deg (bound only)
  dim: 86 transits in 30 visits over 4.75 yr; pulse-timing period 250.3 +- 0.6 d; sense preferred by 68 in log-likelihood
- label: Neutron-star mass
  value: 1.55 (1.42-1.68) Msun for a 13.5 +- 1.5 Msun Be star; 1.71 (1.56-1.88) Msun for 13-20 Msun (Gaia + pulse timing)
  dim: below the spin-torque 2.03 +- 0.17 Msun (only the 95 per cent range for 13-20 Msun reaches it); colour-term model 1.54, harmonics 1.30 (Be star 15.5 Msun); parallax zero point -0.06
- label: Against artefacts
  value: 11 bright single stars nearby gain at most 10 in log-likelihood; none of 3000 orbit-free simulations with colour terms and visit-correlated noise reaches the signal
  dim: the period is within 2.4 sigma of four Gaia precession periods (252.5 d), so the period alone does not separate orbit from artefact
- label: Decisive test
  value: Be-star radial-velocity semi-amplitude predicted at 3.5 +- 0.4 km/s (colour model)
  dim: would give the mass ratio directly and remove the dependence on the Be-star mass
reproduce:
  command: 'bash code/run_all.sh'
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and archive rows for source 168450545792009600 and 11 nearby control stars (public; Bhumi mirror and ESA archive); pulse-timing orbit of Delgado-Marti et al. 2001; Be-star mass of Lyubimkov et al. 1997. Code, inputs and result files: xper_gaia_weighs_neutron_star_code.zip at doi:10.5281/zenodo.25167750.'
credit:
  observed_by: ESA Gaia (DPAC); RXTE pulse timing (Delgado-Marti et al. 2001)
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Periodicity: Gaia DR4 spurious_signal table (DPAC). Pulse-timing orbit: Delgado-Marti et al. 2001. Predicted astrometric orbit: Tomsick & Muterspaugh 2010. Colour-term method and DR4+timing masses of three pulsar binaries: Waikar 2026. Astrometric orbit and mass: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Gaia DR3 and DR4 non-single-star tables (no orbit); Gaia DR4 spurious_signal (252.6 d periodicity, no orbit) - credited
  - Delgado-Marti et al. 2001 (pulse-timing orbit); Tomsick & Muterspaugh 2010 (predicted orbit); Yatabe et al. 2018 (torque-model mass 2.03 Msun); Waikar 2026 (X Per used only as a colour-calibration test star, no orbit); Hipparcos (single-star fit)
---
