---
id: gaia-bhoi-032-sampling-alias-not-a-black-hole
name: 'BHOI-032 in Gaia''s black-hole table is a sampling illusion: its partner is a tiny star or brown dwarf'
short_description: Gaia's 30-day 'black-hole' orbit for this red dwarf is an echo of a real two-year orbit with a tiny partner
subtitle: M dwarf at 150 pc · catalogue 30.2-d orbit is an alias of the 728-d orbit DR4 also publishes · companion 0.067-0.083 solar masses if dark
claim: 'Gaia-BHOI-032, listed in the Gaia DR4 black-hole table with a 30.2-d orbit and f(M) = 2.7 solar masses and rated there "refuted or unreliable", is a sampling alias of a real 728-d orbit that DR4 also publishes: the spectral window of its transits peaks at 1/31.4 d, matching the frequency difference between the two orbits; with acceleration and jerk the two-year orbit wins (2 Delta ln L = 55-63); and noisy simulations of the real orbit produce the alias in a DR4-like fit (98% of 200). The companion is a very low-mass star or brown dwarf (0.067-0.083 solar masses if dark), not a black hole.'
claim_type: independent test of a catalogue candidate (refutation, with the mechanism)
kind: refuted-black-hole-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 240.92944223501954
  dec_deg: 67.27071135340547
  epoch_mjd: 57388.0
identifiers:
- Gaia-BHOI-032
- Gaia DR4 1643533595900161152
- doi:10.5281/zenodo.25104196
images:
  figure: findings/assets/gaia-bhoi-032-sampling-alias-not-a-black-hole/figure.webp
  figure_caption: '(a) Delta chi-squared periodogram of the 71 DR4 transit-averaged epochs (black) and of a noise-free 728-d orbit with acceleration and jerk sampled at the same transits (orange): the 30.21-d catalogue peak is reproduced. (b) Spectral windows of the transit times shifted by the 728-d frequency: the plain window peaks at 1/31.4 d. (c) Periodogram after fitting the 728-d orbit, acceleration and jerk.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: catalogue orbit (alias)
  value: P = 30.21 d · f(M) = 2.7 M☉
  dim: DR4 black-hole table; DPAC confidence level 3 ("refuted or unreliable", bad bootstrap)
- label: real orbit
  value: P = 728 ± 6 d · a0 = 1.61 ± 0.06 mas
  dim: e = 0.17, i = 96°; DR4 OrbitalAlternativeJerk gives 727.0 ± 5.2 d
- label: model comparison
  value: 2Δln L = 55-63 for the 728-d orbit
  dim: with acceleration and jerk, jitter fitted per model
- label: alias mechanism
  value: window peak at 1/31.4 d (|W| = 0.76)
  dim: frequency difference of the two orbits = 1/31.5 d
- label: simulations
  value: 98% of 200 noisy 728-d simulations produce the alias in a DR4-like fit
  dim: with the full model, all 30 prefer 728 d; none of 30 simulated 30-d orbits does
- label: companion
  value: 0.067-0.083 M☉ if dark (≤ 0.19 if luminous)
  dim: host M dwarf 0.28 M☉ at 150 pc; agrees with DR4 nss_masses
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, nss_two_body_orbit, nss_multiple_orbits, nss_masses and the black-hole table (ESA Gaia archive). Full method and numbers: doi:10.5281/zenodo.25104196. Code and derived data available on request.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Listed in the DR4 black-hole table by Gaia DPAC (Gaia Collaboration, Mazeh et al. 2026) and rated "refuted or unreliable" (bad bootstrap); DR4 also publishes the 727-d OrbitalAlternativeJerk solution (Arenou et al. 2026; Sahlmann et al. 2026), and nss_masses gives M2 = 0.07-0.19 solar masses. The alias mechanism, refits and simulations are by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 black-hole table and NSS tables (Gaia Collaboration, Mazeh et al. 2026, arXiv:2612.04279; Arenou et al. 2026, arXiv:2612.04623)
  - arXiv, Zenodo, GitHub and web searches for analyses of this source (2026-12-10)
  - Skydex existing findings (latest main checked by Gaia ID, name and position; no entry for this source)
  result: 'DPAC already rates this entry "refuted or unreliable" and publishes the two-year solution; no other analysis of this source was found. To our knowledge this is the first DR4 black-hole-table entry traced to an alias of a real orbit. No Skydex entry covers this source.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104196 (2026-12-11).
---

## Evidence
- The catalogue frequency sits between scan-law comb lines; its offset from the 31.49-d line equals the two-year orbital frequency to 0.06 of the frequency resolution. The plain spectral window of the 71 transits peaks at 1/31.4 d (|W| = 0.76), where the two orbits' frequency difference falls (|W| = 0.70); the scan-angle-weighted windows are only 0.009 and 0.06 there, so this is ordinary sampling aliasing, not a scan-angle signal.
- Without acceleration, the best orbit over 8-3000 d is at 30.20 d and matches the catalogue; a single acceleration term reverses this, and with acceleration and jerk the 728-d orbit wins (Delta chi2 = 97-140; 2 Delta ln L = 55-63 with jitter fitted per model).
- Null tests: in a DR4-like fit, 98% of 200 noisy 728-d simulations (and the noise-free orbit) prefer the 30-d alias, as do 82% of 200 bootstrap resamples of the data, which explains DPAC's "bad bootstrap"; with the full model all 30 noisy 728-d simulations prefer 728 d and none of 30 simulated 30-d orbits does. In both tests the data lie in the ~5% tail towards the alias.

## Measured
- Gaia DR4 1643533595900161152: G = 16.55, parallax 6.65 +- 0.08 mas (150 pc), host M1 = 0.28 (0.23-0.29) Msun.
- Refit two-year orbit: P = 728 +- 6 d, a0 = 1.61 +- 0.06 mas, e = 0.17 +- 0.10, i = 96 +- 2 deg; mass function 0.0035 Msun; acceleration 0.65 +- 0.07 mas/yr^2.

## Inferred
- A dark companion has M2 = 0.067-0.083 Msun over the M1 and a0 ranges; DR4 allows up to 0.19 Msun if it is luminous: a very low-mass star or brown dwarf, not a black hole. The acceleration, if real, implies an outer body (probably a hierarchical triple).

## Confidence
High that the 30-d black-hole orbit is an alias (model comparison, windows and simulations agree). The proposed four-step check for DR4 compact-object lists catches this alias; its false-positive rate is unmeasured. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
None: no Skydex entry covers this source.

## Left out
14 of 85 transits carry no astrometry; all 631 AGIS-used CCD observations of the other 71 are used.

## Open questions
A few radial velocities decide: the two-year orbit predicts K1 = 3.6-7.4 km/s, against about 94 km/s for a 3-solar-mass companion on the 30-d orbit.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104196. Code and derived data are available from the author on request.

## Corrections
