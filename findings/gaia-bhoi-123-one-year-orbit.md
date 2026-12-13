---
id: gaia-bhoi-123-one-year-orbit
name: 'Gaia''s Black Hole BHOI-123 Is a One-Year Illusion'
short_description: 'Gaia''s own velocities put this black-hole candidate on a one-year orbit with a 0.5-0.8 solar-mass companion'
subtitle: 'Re-analysis of a catalogue black-hole candidate · Gaia DR4 epoch astrometry + RVS epoch velocities · RAVE 2009 check'
claim: 'The Gaia DR4 black-hole candidate Gaia-BHOI-123 is a one-year binary with a companion of 0.5-0.8 Msun, not the catalogued 125.1 d orbit around a 4.46 Msun black hole. Gaia''s own 14 epoch radial velocities fit a Keplerian orbit of 368.8 d with chi2 = 10.3, and no orbit at the catalogue period does better than chi2 = 129.7. The catalogue solution used 13 of those velocities; the one it left out lies 12.2 sigma from the catalogue orbit and on the one-year orbit. With the catalogue solution reproduced from the public epoch data (to 0.004 in chi2) and the period freed on the same inputs, a 370.9 d orbit fits better by Delta chi2 = 30.4, and by more than 21 whichever visit is removed. A RAVE velocity from 2009, used in no fit, is -26.9 km/s; the one-year orbit predicts -25.1 and the catalogue orbit -46.8 km/s. Gaia DR4''s spectroscopic table already lists a 370.8 d orbit for this star. The mass function is 0.070 Msun and the orbit is nearly edge-on, so the companion is a low-mass star or a white dwarf, not a neutron star. An et al. (2026) first reported the velocity deficit. A few spectra in one season will confirm the one-year orbit. Paper and code: doi:10.5281/zenodo.25157461.'
claim_type: 'refutation of a catalogue black-hole candidate (orbit re-analysis)'
kind: dark-companion-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 308.24738
  dec_deg: -6.90426
identifiers:
- 'Gaia-BHOI-123 = Gaia DR4 6907829587034411520'
- doi:10.5281/zenodo.25157461
images:
  figure: findings/assets/gaia-bhoi-123-one-year-orbit/figure.webp
  figure_caption: 'Top: Gaia DR4 epoch velocities of Gaia-BHOI-123 (filled: used by the catalogue solution; open square: not used) and the RAVE velocity of 2009 (diamond). Orange: the catalogue orbit. Blue: the orbit found on exactly the catalogue''s inputs with the period free; neither open symbol was fitted. Bottom: chi2 of the best Keplerian orbit at each trial period, all 14 Gaia velocities.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Period'
  value: '368.8 d from the 14 Gaia velocities (chi2 = 10.3); 370.9 d from the catalogue inputs with the period free'
  dim: 'catalogue: 125.1 d; best orbit at the catalogue period has chi2 = 129.7; Delta chi2 = 30.4 for one year on the catalogue inputs, more than 21 whichever visit is removed'
- label: 'Companion'
  value: '0.5-0.8 Msun; mass function 0.070 Msun, orbit nearly edge-on'
  dim: 'catalogue: 4.46 Msun dark companion; a low-mass star or a white dwarf, not a neutron star'
- label: 'Left-out velocity'
  value: '12.2 sigma from the catalogue orbit, on the one-year orbit'
  dim: 'the catalogue solution used 13 of the 14 velocities'
- label: 'RAVE 2009 (used in no fit)'
  value: '-26.9 km/s measured; -25.1 predicted by the one-year orbit, -46.8 by the catalogue orbit'
  dim: 'independent of Gaia'
- label: 'Checks'
  value: 'data simulated from the catalogue orbit never favour one year (300 trials, Delta chi2 <= -1); not a scan-angle artefact (chi2 = 112 for that model)'
  dim: 'velocity range 29.3 km/s, a third of the 92 km/s a 4.46 Msun companion on the catalogue orbit would give; the one-year fit needs a parallax of 2.95 instead of 1.92 mas'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epoch velocities and non-single-star catalogue rows for source 6907829587034411520 (public); RAVE DR5/DR6 (VizieR). Code, input files and results: bhoi123_one_year_illusion_code.zip at doi:10.5281/zenodo.25157461.'
credit:
  observed_by: 'ESA Gaia (DPAC); RAVE'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Black-hole candidate list and catalogue orbit: Gaia DR4 (Gaia Collaboration 2026). The velocity deficit was first reported by An et al. 2026 (arXiv 2612.09953). Gaia DR4''s spectroscopic table already lists a 370.8 d orbit for this star. One-year orbit shown to replace the catalogue solution on its own inputs, and companion mass: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gaia DR4 non-single-star tables (catalogue orbit 125.1 d; spectroscopic orbit 370.8 d)'
  - 'An et al. 2026, arXiv 2612.09953 (velocity deficit, credited as first)'
  result: 'Not a new object. An et al. 2026 first reported that the velocities are too small for the catalogue black hole; this entry shows the one-year orbit and the 0.5-0.8 Msun companion.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157461 (2026-12-13)
---
