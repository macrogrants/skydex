---
id: lspm-j0340-1734-brown-dwarf-candidate-hyades
name: 'A brown-dwarf candidate around a Hyades red dwarf: LSPM J0340+1734''s first known companion'
short_description: 'A Hyades red dwarf thought single has an unseen ~58 Jupiter-mass partner on a 30-year orbit: brown dwarf or tiny star'
subtitle: M4.5 dwarf, 42 pc · Gaia DR4 epochs + 16 years of ground positions · m2 = 58 (37-87) MJup · P = 30 yr · not a planet
claim: 'LSPM J0340+1734, an M4.5 Hyades dwarf catalogued as single, has an unseen companion of 58 (68%: 37-87; 95%: 26-97) Jupiter masses (log-uniform prior) on a 30 (22-42)-yr orbit, from Gaia DR4 epoch astrometry confirmed independently by 16 years of ground-based positions; a planet is excluded (Δχ² = 21.5 at 13 Jupiter masses), and it is a brown dwarf or a very small star: a brown dwarf is favoured under a log-uniform prior (P = 0.73) but P = 0.08-0.15 if stellar companions are 5-10 times more common.'
claim_type: new discovery (candidate)
kind: brown-dwarf-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 55.19166625
  dec_deg: 17.57982551
  epoch_mjd: 57388.0
identifiers:
- LSPM J0340+1734
- Gaia DR4 44388010264995200
- doi:10.5281/zenodo.25104215
images:
  figure: findings/assets/lspm-j0340-1734-brown-dwarf-candidate-hyades/figure.webp
  figure_caption: '(a, b) Ground-based positions of LSPM J0340+1734 minus its fitted linear motion and parallax, with a cubic fit to the Gaia DR4 epochs (violet; shaded: DR4 window) and 50 posterior orbits (orange). (c) Companion-mass posterior (log-uniform prior) with the 13 MJup and 0.075 solar-mass limits.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: companion mass
  value: 58 (37-87) MJup
  dim: '68%, log-uniform prior; 95%: 26-97 MJup'
- label: orbit
  value: P = 30 (22-42) yr · a = 5.6 AU
  dim: e = 0.28 (0.10-0.49), i = 68° (61-73)
- label: independent check
  value: 'ground astrometry alone: Δχ² = 57.9'
  dim: ≈7.3σ for two parameters; 2MASS, SDSS, Pan-STARRS1, ZTF
- label: not a planet
  value: Δχ² = 21.5 at 13 MJup
  dim: prior-free profile flat from 45 to 90 MJup
- label: class
  value: brown dwarf or very small star
  dim: P(brown dwarf) = 0.73 log-uniform; 0.08-0.15 if stars 5-10x more common
- label: decisive test
  value: aperture-masking image, 2028
  dim: 128 (81-156) mas; ΔK ≈ 3.7 brown dwarf vs 1.4 star
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry (636 CCD measurements) and acceleration solution (ESA Gaia archive); 2MASS, SDSS, Pan-STARRS1, ZTF positions; SDSS/APOGEE spectra; GALEX; SPHEREx. Method and numbers: Zenodo doi:10.5281/zenodo.25104215; code and result files available from the author.'
credit:
  observed_by: ESA Gaia (DPAC); 2MASS; SDSS/APOGEE; Pan-STARRS1; ZTF; GALEX; SPHEREx
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: Companion found by Varun Mathur from Gaia DR4 epoch astrometry and ground positions; Gaia DR4 published the star's acceleration (JerkColour) solution (Gaia Collaboration; Arenou et al. 2026). The star's radial velocity is from Hsu et al. (2024). First reported as one of two new Hyades companions in the entry hyades-two-new-companions-probable-brown-dwarf (same author), studied in depth here.
data:
  survey: Gaia DR4 + archival ground astrometry
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD (26 papers), arXiv and Zenodo, for both identifiers (searched 2026-12-11)
  - Brandner et al. 2023 (lists it as a single Hyades member); Nunez et al. 2022 (no binarity flag)
  - Gaia DR4 non-single-star catalogue (acceleration solution only, no orbit or mass)
  - Skydex findings ledger, including the companion entry hyades-two-new-companions-probable-brown-dwarf
  result: No companion had been reported for this star; it is the first. Gaia DR4 publishes only its acceleration. The same companion is one of the two new Hyades companions of the entry hyades-two-new-companions-probable-brown-dwarf (same author), where it is reported with the same mass range; this entry is the in-depth study.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104215 (2026-12-11).
---

## Evidence
- Method: the 636 Gaia DR4 CCD measurements are fitted jointly with 2MASS, SDSS, 59 Pan-STARRS1 and 1639 ZTF positions (16 season-and-band means) calibrated on DR4 reference stars, with free survey zero points and refraction terms; the Keplerian model includes companion light (BHAC15 joined to Sonora Bobcat at 625 Myr), the Hyades velocity field, the system K-band luminosity and the radial velocity; dynesty samples four secondary-mass ranges, four seeds each.
- Independent of Gaia: the ground positions alone detect the acceleration (Δχ² = 57.9 for two parameters, ≈7.3σ; 26.6-62.7 across clipping, offset and drop-one-filter variants), with a parallax of 22.8 ± 2.6 mas that agrees with Gaia.
- Two indicative light tests favour the brown dwarf: a composite colour-magnitude test (P = 0.62-0.98 across priors) and SPHEREx spectrophotometry, which shows only 0.41-0.53 of the 1-5 µm excess the stellar branch predicts (disfavouring it at ≈3σ).

## Measured
- m2 = 58 (68%: 37-87; 95%: 26-97) MJup, P = 30 (22-42) yr, a = 5.6 (4.5-7.0) AU, e = 0.28 (0.10-0.49), i = 68° (61-73), m1 = 0.135 M☉ (log-uniform mass prior).
- Prior-free profile likelihood: flat from 45 to 90 MJup (Δχ² ≤ 0.6), rising to 2.3, 9.3 and 21.5 at 30, 20 and 13 MJup.
- Membership probability 0.997 from tangential velocities; adopted radial velocity 34.5 ± 3 km/s (Hsu et al. 2024: 36.0 +0.3/-0.5).

## Inferred
- Not a planet. Two branches: a brown dwarf around a 0.135 M☉ M dwarf, or a 0.08-0.09 M☉ star around a fainter primary. P(m2 < 0.075 M☉) = 0.73 (0.67-0.78) with a log-uniform prior; priors favouring stars by 5 and 10 to 1 give 0.15 and 0.08.
- SDSS u and GALEX NUV exclude a white dwarf; a neutron star or black hole needs e ≳ 0.95 and fits worse, but astrometry alone does not formally exclude it.

## Confidence
The companion and its mass range are measured (Gaia and ground astrometry agree). The class is prior-dependent: a candidate brown dwarf, not a confirmed one. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
The APOGEE pipeline velocities (42.82 and 35.30 km/s for two visits whose spectra differ by only -0.48 km/s, plausibly upset by the fast rotation) are replaced by a cross-correlation value; the declination component of the ground acceleration differs from the posterior by -2.5σ (plausibly colour systematics).

## Open questions
- In 2028.0 the predicted separation is 128 (81-156) mas with ΔK = 3.7 (2.5-5.1) for a brown dwarf and 1.4 (1.2-1.7) for a star: one Keck aperture-masking or JWST/NIRISS AMI image can decide if it detects the companion (the 95% lower separation is 27 mas, so a non-detection is not conclusive).
- One near-infrared velocity would confirm the systemic velocity and membership.

## Skydex entries tested
None. No Skydex entry by others covers this star (searched the full findings ledger on 2026-12-11).

## Reproduce
Method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104215. All inputs are public; code and result files are available from the author.

## Corrections
