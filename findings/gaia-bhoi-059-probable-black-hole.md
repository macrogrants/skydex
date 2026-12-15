---
id: gaia-bhoi-059-probable-black-hole
name: Gaia-BHOI-059
short_description: 'Gaia''s ''maybe'' black hole tested: probable 8.5-solar-mass black hole with a hot young star'
subtitle: B6 V star + unseen 8.5 solar-mass companion · 141.6-day orbit · 1.86 kpc · K confirmed in 7 spectral lines
claim: 'Gaia-BHOI-059, listed by Gaia DPAC as an uncertain DR4 black-hole candidate, is a probable black hole (P = 0.88): the young B6 V host orbits an unseen 8.5 (+0.7/-0.6) solar-mass companion every 141.6 d, the RV amplitude measured line by line in public HERMES spectra matches the dark-companion prediction, and no single star, pair or triple fits the light.'
claim_type: independent test of a published candidate
kind: black-hole-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 355.75181
  dec_deg: 75.25039
  epoch_mjd: 57388.0
identifiers:
- Gaia-BHOI-059
- Gaia DR4 2232326539342829056
- TYC 4602-169-1
- doi:10.5281/zenodo.25240195
- arXiv:2612.21116
images:
  figure: findings/assets/gaia-bhoi-059-probable-black-hole/figure.webp
  figure_caption: Gaia-BHOI-059's 4.6 solar-mass B-star partner against the partner masses of Gaia DR4's 26 solid black holes.
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: companion mass
  value: 8.5 +0.7/-0.6 M☉
  dim: '> 6.8 M☉ at 3σ; > 4.0 M☉ with no isochrone'
- label: orbit
  value: P = 141.57 d · e = 0.36
  dim: Gaia DR4 astrometric orbit
- label: host
  value: B6 V, 4.6 M☉
  dim: log g 4.09; SPB pulsations (TESS)
- label: RV amplitude
  value: K = 28.5 ± 1.5 km/s
  dim: five He I lines unused by DPAC; predicted 30.5 for a dark companion
- label: P(black hole)
  value: '0.88'
  dim: 0.56–0.96 single-assumption variants; 0.27 all sceptical
- label: distance
  value: 1.86 kpc (~6,000 ly)
  dim: ''
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 bh_two_body_orbit, epoch astrometry and photometry (ESA Gaia archive); public Mercator/HERMES spectra obtained by DPAC; TESS; 2MASS; WISE. Full method and numbers: doi:10.5281/zenodo.25240195.'
credit:
  observed_by: ESA Gaia (DPAC); Mercator/HERMES spectra obtained by DPAC; TESS; 2MASS; WISE
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: Candidate listed by Gaia DPAC (DR4 bh_two_body_orbit, uncertain grade); Qi et al. (2026) first fitted the systemic velocity and node. Line-by-line RV amplitudes, mass floors, stellar parameters and luminous-configuration tests by Varun Mathur.
data:
  survey: Gaia DR4 + public spectra
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 bh_two_body_orbit table (Gaia Collaboration 2026)
  - Qi et al. 2026 (LAMOST)
  - An et al. 2026, arXiv:2612.09953 (reassessment of DR4 candidates; lists BHOI-059 as unverified)
  - OpenAlex/arXiv (Skydex literature check)
  - Skydex existing findings
  result: Listed by DPAC as an uncertain-grade (confidence-level-2) candidate; Qi et al. (2026) fitted its systemic velocity; An et al. (2026, arXiv:2612.09953) reassessed the DR4 candidates and list BHOI-059 among those weakly constrained or unverified, lacking decisive RV confirmation. This work is an independent test that upgrades it to a probable black hole.
reported_to: Zenodo preprint doi:10.5281/zenodo.25082950 (2026-12-11); arXiv:2612.21116 (announced 2026-12-15); version 2 with code and data doi:10.5281/zenodo.25240195 (2026-12-15).
---

## Evidence
- Gaia DR4 astrometric orbit (P = 141.57 d, e = 0.36) gives an astrometric mass function requiring > 2.56 Msun (3 sigma) for any host.
- Seven spectral lines measured separately in the 12 public HERMES spectra give the same RV amplitude; the five He I lines DPAC did not use give K = 28.5 +- 1.5 km/s, matching the 30.5 (+4.1/-4.0) km/s predicted for a dark companion; leave-one-out cross-correlation gives K = 28.9 +- 1.7 km/s.
- No single main-sequence star, pair, triple or hot stripped star produces the photocentre orbit within the system's light; TESS shows no ellipsoidal signal and 2MASS/WISE no cool-star excess.

## Measured
- M2 = 8.5 +0.7/-0.6 (stat) +1.7/-0.5 (sys) Msun for an isochrone host of 4.6 Msun (> 6.8 at 3 sigma); > 4.0 Msun for any host allowed by the measured log g = 4.09.

## Inferred
- Luminous alternatives need seven to eight stars in near-contact pairs around the B star, judged improbable; with stated priors P(BH) = 0.88.
- If confirmed, the first Gaia black hole with a B-type main-sequence partner, about twice as massive as the partner of any of Gaia DR4's solid black holes.

## Confidence
Probable, not confirmed: the RV data are DPAC-obtained spectra reduced independently. P(BH) depends on priors (0.56-0.96 for single changes; 0.27 with all sceptical choices). AI agreement is not independent confirmation.

## Left out
Nothing beyond standard outlier clipping of the RV epochs.

## Open questions
- Full-orbit radial velocities from an independent spectrograph (periastron 2027 May 5 and 2027 Sep 23).
- Gaia DR5.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25240195.

## Corrections
