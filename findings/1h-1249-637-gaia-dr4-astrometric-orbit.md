---
id: 1h-1249-637-gaia-dr4-astrometric-orbit
name: Gaia DR4 revises the orbit of 1H 1249-637
short_description: 'First astrometric orbit of the gamma Cas analogue HD 110432 from Gaia DR4 (223 d), with a ~1.2 Msun companion'
subtitle: 1H 1249-637 = HD 110432 = BZ Cru = Gaia DR4 6055103928246312960 · B0.5 IVpe gamma Cas analogue · own orbit fit to Gaia DR4 epoch astrometry (103 transits, 2014-2020)
claim: 'Gaia DR4 epoch astrometry gives the first astrometric orbit of the gamma Cas analogue 1H 1249-637 (HD 110432), and the first confirmation of its binarity that does not rest on velocities. The Be star traces a photocentre orbit with P = 223.0 +- 1.2 d, a0 = 0.36 (+0.05, -0.04) mas, i = 117 (+8, -6) deg (63 (+6, -8) deg ignoring the sense of motion) and node Omega = 35 +- 8 deg. The period is 7.9 d longer than the spectroscopic 215.1 +- 3.0 d of Naze et al. (2026) (2.4 sigma) and 2.5 times more precise; the 226 d in X-ray binary catalogues is an X-ray cycle fitted to 155 d of data (Smith et al. 2012), as Langer et al. (2020) noted. The orbit improves chi^2 by 115; no permutation of the residuals, including 2000 that keep visits intact, reaches this, and injections show the posterior intervals are calibrated. The fit needs a constant along-scan offset more significant than in all but one of 150 comparison stars; the orbit is found without it too. For a dark companion and an assumed Be-star mass of 9.6-15 Msun, the astrometry alone gives M2 = 1.22 (+0.22, -0.19) Msun (24% above the Chandrasekhar mass for this range), and the spectroscopic mass function with our inclination 0.90 (+0.14, -0.12) Msun, confirming the ~1 Msun companion of Naze et al. (2026). If the companion is compact and the emission-line velocities trace the star, a white dwarf is favoured. The inclination and node are consistent with a disc in the orbital plane (Stee et al. 2013). The astrometric a1 sin i is 1.37 times the spectroscopic value, a 1.5-1.9 sigma tension. Paper and code: doi:10.5281/zenodo.25165857.'
claim_type: orbit measurement (first astrometric orbit, from Gaia DR4 epoch astrometry)
kind: gamma-cas-analogue-binary-orbit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 190.70931
  dec_deg: -63.05864
identifiers:
- 1H 1249-637
- HD 110432
- BZ Cru
- Gaia DR4 6055103928246312960
- doi:10.5281/zenodo.25165857
images:
  figure: findings/assets/1h-1249-637-gaia-dr4-astrometric-orbit/figure.webp
  figure_caption: '(a) Period profile of the astrometric orbit of HD 110432 in Gaia DR4, with the 1-sigma band, the 226 d X-ray cycle of Smith et al. (2012) listed as the orbital period in catalogues (dashed) and the 215.1 d spectroscopic period of Naze et al. (2026) (dotted). (b) The photocentre orbit on the sky for the best fit and 60 posterior draws; the companion mass in the title is for a dark companion and a Be star of 9.6-15 Msun. (c) Along-scan displacement of each of the 103 transits against the displacement the best orbit predicts, with binned means and the one-to-one line.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Astrometric orbit
  value: P = 223.0 +- 1.2 d, a0 = 0.36 (+0.05, -0.04) mas, i = 117 (+8, -6) deg, Omega = 35 +- 8 deg
  dim: 103 Gaia DR4 transits 2014.9-2020.0; e poorly constrained (0.21 +0.24/-0.15); not in the DR4 non-single-star tables
- label: Significance
  value: Delta chi^2 = 115; no permutation of 2000 (or 2000 visit-preserving) reaches it
  dim: needs a constant along-scan offset (0.114 +- 0.016 mas) of unknown origin; the orbit is found without it too
- label: Period comparison
  value: 7.9 d longer than the spectroscopic 215.1 +- 3.0 d (2.4 sigma); 226 d X-ray cycle disfavoured (Delta chi^2 = 6.9)
  dim: the two data sets do not overlap in time (2014-2020 vs 2020 onwards)
- label: Companion mass
  value: 1.22 (+0.22, -0.19) Msun (astrometry, dark companion); 0.90 (+0.14, -0.12) Msun (spectroscopic mass function with this inclination)
  dim: Be-star mass assumed 9.6-15 Msun; data treatments span -0.07/+0.30 Msun; a white dwarf favoured if compact
- label: Tension
  value: astrometric a1 sin i = 1.37 x spectroscopic (1.5-1.9 sigma)
  dim: chance, the velocities, the calibration or the disc
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, epoch photometry and gaia_source row of source 6055103928246312960 and of 150 comparison stars (public); spectroscopic orbit of Naze et al. (2026). Code: 1h1249_637_orbit_code.zip at doi:10.5281/zenodo.25165857.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'First spectroscopic orbit and ~1 Msun companion: Naze et al. (2026); probable binary: Naze et al. (2022). 226 d X-ray cycle: Smith et al. (2012); its status as a cycle, not a period, noted by Langer et al. (2020). Disc inclination: Stee et al. (2013). Astrometric orbit: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Naze et al. 2026 (spectroscopic orbit, 215.1 +- 3.0 d); Naze et al. 2022; Smith et al. 2012; Langer et al. 2020; Stee et al. 2013
  - Fortin et al. 2023 and Neumann et al. 2023 HMXB catalogues (226 d listed as orbital period)
  - Gaia DR4 non-single-star tables (star absent); literature search for Hipparcos or Gaia astrometric orbits (2026 December)
  result: 'No published astrometric orbit was found. The binary and its ~1 Msun companion are Naze et al. (2026)''s spectroscopic result; this entry adds the independent astrometric orbit, period, inclination and mass.'
---
