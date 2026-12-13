---
id: rx-j2030-5-4751-misassigned-46-day-orbit
name: 'RX J2030.5+4751: the catalogued 46-day orbit belongs to another star, and Gaia shows a five-year motion'
short_description: This Be star's listed 46-day orbit is the pulsar EXO 2030+375's; in Gaia data it is an echo of a five-year motion
subtitle: B0.5 Be star (gamma Cas analogue) at 2.3 kpc · catalogued 46.02-d orbit is EXO 2030+375's · Gaia DR4 five-year photocentre motion of 0.64 mas
claim: 'The 46.02-d orbital period and eccentricity of 0.41 catalogued for the Be star RX J2030.5+4751 (Fortin et al. 2023) belong to the pulsar EXO 2030+375: the cited source, Sidoli & Paizis (2018), lists them only for that pulsar. In the Gaia DR4 epoch astrometry an orbit fixed at 46.02 d improves on a single star by Delta chi2 = 1362, but it is a scanning-law alias of the five-year photocentre motion that DR4 catalogues (1929 +- 154 d, 0.64 mas): the slow motion alone reproduces it in a noise-free simulation, and with the slow motion fitted it adds only 4.1. If the slow motion is an orbit, the companion has about 3 solar masses or more and an ordinary B star suffices; no compact object is claimed. Paper and code: doi:10.5281/zenodo.25147424.'
claim_type: catalogue correction and independent test (refutation of a catalogued orbit, with the mechanism)
kind: misassigned-catalogue-orbit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 307.62850374937
  dec_deg: 47.86406792934
identifiers:
- RX J2030.5+4751
- SAO 49725
- BD+47 3129
- Gaia DR4 2083644392294059520
- doi:10.5281/zenodo.25147424
images:
  figure: findings/assets/rx-j2030-5-4751-misassigned-46-day-orbit/figure.webp
  figure_caption: '(a) Improvement in chi-squared when one orbit of the trial period is added to a single-star model (blue: the 93 Gaia DR4 transits; orange dashed: a noise-free simulation containing only the slow motion, at the real epochs and scan angles) or to a model that already has the slow motion (grey). The simulation reproduces the blue curve, including the peak next to 46.02 d (dotted line); with the slow motion fitted first no signal is left at 46.02 d. (b) Along-scan residuals of each transit with the fitted slow motion left in (top) and removed (bottom). The fits are ours; the DR4 catalogue lists only the slow orbit.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: catalogued orbit
  value: P = 46.02 d · e = 0.41
  dim: Fortin et al. 2023, citing Sidoli & Paizis 2018, whose Table 2 has these values only for EXO 2030+375 (10 degrees away)
- label: 46.02-d fit, Gaia DR4
  value: Δχ² = 1362 alone · 4.1 once the slow motion is fitted
  dim: needs about 263 M☉ or more; reduced χ² 14.6; 29 times the reflex of a 1.4 M☉ neutron star
- label: alias test
  value: the slow motion alone reproduces 100% of it
  dim: noise-free simulation at the real epochs and scan angles; curves correlate at 0.99 below 500 d
- label: slow motion
  value: P = 1929 ± 154 d · a0 = 0.64 mas (Gaia DR4) · our fit 1887 d, 0.63 mas
  dim: Δχ² = 2410; 7 comparison stars give ≤ 32; the data cover one turn
- label: companion, if orbital
  value: about 3 M☉ or more
  dim: B0.5 primary at the DR4 distance, companion fainter than its mass share; a B star 4.3 mag fainter suffices; no compact object claimed
- label: neutron star at 46 d
  value: neither detected nor excluded
  dim: reflex 23 µas, below the 0.13-mas recovery threshold
reproduce:
  command: bash code/run_all.sh
  files: []
  repo: null
  data_inputs: 'Gaia DR4 per-source epoch astrometry of Gaia DR4 2083644392294059520; Gaia DR3 source row; VizieR rows of Fortin et al. 2023 and Liu et al. 2006; Table 2 of Sidoli & Paizis 2018; Table 20 of Naze et al. 2022. Scripts, inputs and results: rxj2030_code.zip at doi:10.5281/zenodo.25147424.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The five-year orbital solution is Gaia DR4''s (Arenou et al. 2026). The 46.02-d orbit is that of EXO 2030+375 (Wilson et al. 2002; listed by Sidoli & Paizis 2018). RX J2030.5+4751 was identified by Motch et al. (1997), classed as a gamma Cas analogue by Lopes de Oliveira et al. (2006) and monitored in velocity by Naze et al. (2022). Scanning-law aliasing is described by Holl et al. (2023). The tracing of the catalogue entry and the alias test are by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Fortin et al. 2023 (VizieR J/A+A/671/A149 and Table A.2 of arXiv:2302.02656), Sidoli & Paizis 2018 (Table 2), Liu et al. 2006, Naze et al. 2022
  - Gaia DR4 orbital solution of the source (Arenou et al. 2026, arXiv:2612.04623)
  - arXiv and Zenodo metadata searches by source identifier and names (2026-12-13)
  - Skydex existing findings (checked by Gaia ID, names and position; no entry for this source)
  result: 'No earlier report of the misassigned period or of the alias was found in arXiv or Zenodo metadata; ADS full text and GitHub were not searched. The five-year orbit itself is published in Gaia DR4. No Skydex entry covers this source.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25147424 (2026-12-13).
---

## Evidence
- Catalogue: the VizieR table and the printed Table A.2 of Fortin et al. (2023) give P = 46.02 d and e = 0.41 for RX J2030.5+4751 with the reference Sidoli & Paizis (2018). Table 2 of that paper has 46.02 d and 0.41 for EXO 2030+375 only; RX J2030.5+4751 is not in it. Fortin et al.'s own row for EXO 2030+375 is correct (Wilson et al. 2002). Liu et al. (2006) list RX J2030.5+4751 without a period.
- Gaia DR4, 93 transits: an orbit fixed at 46.02 d gives Delta chi2 = 1362 over a single star, with a photocentre orbit of 0.69 mas that needs about 263 Msun or more and leaves a reduced chi2 of 14.6.
- Alias: the DR4 slow orbit computed at the real epochs and scan angles, with no noise, gives 1364 at 46.02 d and reproduces the whole trial-period curve (correlation 0.99 below 500 d). With the slow orbit in the model the 46.02-d orbit adds 4.1, which noise alone exceeds in 83% of simulations (71-82% when the real residuals are resampled).
- Slow motion: present in both gates fitted separately and in every subset; fitted less well by polynomial drifts or flux-proportional shifts; unchanged with a field-of-view offset and with three error models; 7 comparison stars of similar brightness give Delta chi2 of 32 or less against 2410.

## Measured
- Gaia DR4 2083644392294059520: G = 9.04; DR4 orbital solution P = 1929 +- 154 d, a0 = 0.64 mas, i = 21 +- 10 deg.
- Our fit of the epoch astrometry: P = 1887 d, a0 = 0.63 mas, i = 25 deg.

## Inferred
- If the slow motion is an orbit, then for a B0.5 primary at the DR4 distance (2.34 kpc) and a companion with a smaller share of the light than of the mass, the companion has about 3 Msun or more (3.4 for the nominal inputs, 2.8 with all low-end inputs). A main-sequence star of 3.8 Msun, 4.3 mag fainter in V, suffices. No compact object is claimed.
- Astrometry favours an inclination below about 40 deg; the published H-alpha velocities change less than the best-fitting orbit predicts and favour the low end of that range.

## Confidence
High that the catalogued period and eccentricity are misassigned (source tables alone) and that the 46.02-d Gaia signal is an alias of the slow motion (simulation and joint fits agree). The slow motion is robust in all tests made, but the data cover one turn, so that it repeats is not yet shown, and the star's excess scatter between transits is unexplained. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
None: no Skydex entry covers this source.

## Left out
The A&A journal PDF of Fortin et al. was not opened (the arXiv version and VizieR were). Gaia RVS epoch velocities of this emission-line star are not used.

## Open questions
Gaia DR5 (about ten years) should show whether the path repeats and with what period. A five-year velocity series would measure the inclination. The short-period companion proposed by Naze et al. (2022; 26.11 or 137.0 d, preliminary) is neither detected nor excluded by DR4; if it is real and the slow motion is an orbit, the system is a hierarchical triple. A companion 2.7-3.7 mas away and 4.3 mag fainter is a target for optical interferometry.

## Reproduce
Paper and code package (scripts, public inputs, results): https://doi.org/10.5281/zenodo.25147424. `bash code/run_all.sh` regenerates every number and figure on one core.

## Corrections
