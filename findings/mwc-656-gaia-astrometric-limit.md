---
id: mwc-656-gaia-astrometric-limit
name: 'Gaia''s Astrometry Limits the Companion of MWC 656'
short_description: 'Gaia DR4 shows no orbital motion of this Be star: an independent confirmation that its black hole is disfavoured'
subtitle: 'Independent confirmation of a non-detection · Gaia DR4 epoch astrometry · confirms Gandhi et al. 2026; agrees with Wen & Liao 2026'
claim: 'Gaia DR4 epoch astrometry shows no orbital motion of the Be star MWC 656 at its 59-60 d binary period. This independent analysis confirms the non-detection and the upper limit that Gandhi et al. (2026) obtained first from the same data, and agrees with the joint astrometric and velocity fit of Wen & Liao (2026). With no assumption about the orbital phase or orientation, and an eccentricity e <= 0.3, the semi-major axis of the photocentre orbit is a0 < 0.054 mas (95%) and < 0.077 mas (3 sigma); at the spectroscopic ephemeris of Mueller-Horn et al. (2026) it is a0 < 0.043 mas (95%). The black-hole model of Casares et al. (2014), a 3.8-6.9 Msun black hole orbiting a 10-16 Msun Be star, predicts a0 = 0.082-0.165 mas. Gaia excludes its central masses at a formal 5.4 sigma and its lightest pair at 3 sigma (Delta chi2 = 10.5). The latter is marginal: the exclusion falls to about 3 sigma or below for e > 0.3, without the parallax bias correction, with scan-direction terms in the model, or without one year of the data. For a dark companion the astrometry alone caps the Be star''s velocity semi-amplitude at K < 27 km/s (3 sigma), and the companion must be lighter than 2.3 Msun for a 7.4 Msun Be star and 3.6 Msun for a 16 Msun one (3 sigma). The stripped-star companion of Mueller-Horn et al. (2026) predicts a0 = 0.038-0.054 mas and is allowed. For e <= 0.9 the black hole is not excluded, but every spectroscopic orbit since 2014 has e <= 0.1. Paper and code: doi:10.5281/zenodo.25157515.'
claim_type: 'independent confirmation of an astrometric non-detection and upper limit (first obtained by Gandhi et al. 2026)'
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 340.73874
  dec_deg: 44.72172
identifiers:
- 'MWC 656 = HD 215227 = Gaia DR4 1982359580155628160'
- doi:10.5281/zenodo.25157515
images:
  figure: findings/assets/mwc-656-gaia-astrometric-limit/figure.webp
  figure_caption: 'What Gaia DR4 allows for the photocentre orbit of MWC 656. Curves: profile Delta chi2 of the semi-major axis a0, with the orbit''s phase and orientation free, for the two published periods and e <= 0.3 (blue) and for e <= 0.9 (grey dots). Orange band: prediction of the black-hole model of Casares et al. 2014 over its published mass range; the point marks its central masses. Green band: prediction for the stripped star of Mueller-Horn et al. 2026, for a companion giving 0-5% of the light.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: 'Photocentre orbit'
  value: 'a0 < 0.054 mas (95%) and < 0.077 mas (3 sigma), phase and orientation free, e <= 0.3'
  dim: 'a0 < 0.043 mas (95%) at the spectroscopic ephemeris of Mueller-Horn et al. 2026'
- label: 'Black-hole model (Casares et al. 2014)'
  value: 'predicts a0 = 0.082-0.165 mas; central masses excluded at a formal 5.4 sigma, lightest pair at 3 sigma (Delta chi2 = 10.5)'
  dim: 'the lightest-pair exclusion is marginal: about 3 sigma or below for e > 0.3, without the parallax bias correction, with scan-direction terms, or without one year of the data'
- label: 'Dark companion'
  value: 'K of the Be star < 27 km/s (3 sigma); lighter than 2.3 Msun for a 7.4 Msun Be star, 3.6 Msun for a 16 Msun one (3 sigma)'
  dim: 'against the 32.0 +- 5.3 km/s from disc lines on which the black-hole mass rested'
- label: 'Stripped star (Mueller-Horn et al. 2026)'
  value: 'predicts a0 = 0.038-0.054 mas: allowed'
  dim: 'a companion that gives no optical light lies at the 95% limit; Gaia DR5 should be able to detect the orbit'
- label: 'Not excluded'
  value: 'the black hole for e <= 0.9'
  dim: 'but every spectroscopic orbit since 2014 has e <= 0.1'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 per-source epoch astrometry of source 1982359580155628160 (public); published spectroscopic ephemerides. Code, inputs and results: mwc656_astrometric_limit_code.zip at doi:10.5281/zenodo.25157515.'
credit:
  observed_by: 'ESA Gaia (DPAC)'
  measured_by: Varun Mathur (with Claude via Claude Code)
  found_by: 'Astrometric non-detection and upper limit: Gandhi et al. 2026 (first, same data). Joint astrometric and velocity fit: Wen & Liao 2026. Stripped-star model and spectroscopic ephemeris: Mueller-Horn et al. 2026. Black-hole model: Casares et al. 2014. Independent re-analysis with phase and orientation free: Varun Mathur.'
data:
  survey: 'Gaia DR4'
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - 'Gandhi et al. 2026 (credited as first); Wen & Liao 2026; Mueller-Horn et al. 2026; Casares et al. 2014'
  result: 'Not a first result: Gandhi et al. 2026 obtained the non-detection and upper limit first. This entry is an independent confirmation with a different treatment of phase, orientation and eccentricity.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25157515 (2026-12-13)
---
