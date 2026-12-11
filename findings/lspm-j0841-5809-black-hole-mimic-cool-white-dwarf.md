---
id: lspm-j0841-5809-black-hole-mimic-cool-white-dwarf
name: 'LSPM J0841+5809: a 19-solar-mass "black hole" alarm, unmasked by 71 years of sky photos as a cool white dwarf'
short_description: A Gaia jerk reading suggested a 19-Sun black hole; 71 years of positions show a 0.6-Sun probable white dwarf
subtitle: M dwarf + dark 0.61 M☉ companion · 15.1-yr orbit · 109 pc · 146 archival positions 1954-2025 + Gaia DR4 · black holes and neutron stars excluded
claim: 'A naive period from the Gaia DR4 acceleration and jerk of the M dwarf LSPM J0841+5809 (109 pc), taken in our own first-pass triage, implied a dark companion of about 19 solar masses; adding 146 archival positions from 1954-2025 to the DR4 epoch astrometry gives instead a dark 0.61 ± 0.03 solar-mass companion on a 15.1 (+0.7/-0.8) yr orbit, most likely a cool white dwarf, and excludes black holes (5 solar masses costs Δχ² = 327) and neutron stars (Δχ² = 160 at 1.4 solar masses); an SDSS-V velocity drop of 10.4 ± 3.3 km/s matches the predicted 10.3.'
claim_type: new companion classification (resolution of our own first-pass black-hole alarm)
kind: white-dwarf-companion
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 130.49680591
  dec_deg: 58.16125241
  epoch_mjd: 57936.375
identifiers:
- LSPM J0841+5809
- Gaia DR4 1040415837017464576
- 2MASS J08415920+5809435
- doi:10.5281/zenodo.25104317
images:
  figure: findings/assets/lspm-j0841-5809-black-hole-mimic-cool-white-dwarf/figure.webp
  figure_caption: '(a) Right-ascension residuals, 1950-2026, about the best fit''s linear motion and parallax: the white-dwarf orbit (solid) fits all archival positions, while the 42-yr, 18.5 solar-mass jerk-period black hole fitted to Gaia alone (dashed) misses the 1950s plates by arcseconds. (b) Zoom on 2009-2026. (c) Radial velocities and the astrometric prediction (68% and 95% bands): the 2023 SDSS-V velocity fell as predicted.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: companion mass
  value: 0.61 ± 0.03 M☉
  dim: 0.56-0.67 for host masses of 0.30-0.45 M☉; host 0.36 ± 0.03 M☉ (M1-M2 dwarf)
- label: orbit
  value: P = 15.1 +0.7/-0.8 yr · e = 0.10 · i = 79.2°
  dim: Gaia DR4 transits + 146 archival positions, 1954-2025
- label: black hole excluded
  value: 5 M☉ costs Δχ² = 327
  dim: 101.5 without any pre-2009 position; 18.5 M☉, 42-yr orbit fails the 1950s plates
- label: neutron star excluded
  value: 1.4 M☉ costs Δχ² = 160
  dim: profiled over period and eccentricity
- label: velocity check
  value: SDSS-V drop 10.4 ± 3.3 km/s
  dim: predicted 10.3 km/s; rise of 9.3 ± 2.1 km/s predicted for 2023-2031
- label: jerk period
  value: not a period
  dim: on this orbit the ratio runs 3-64 yr across the DR4 window; within 1.3x of the truth for only 19 of 87 known binaries
- label: white dwarf
  value: Teff ≲ 4,900-5,300 K, cooling age ≳ 4.2 Gyr
  dim: no blue excess (He/H atmospheres); GALEX NUV non-detection
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and JerkColour solution (ESA archive); photographic plates (POSS-I/II via DSS, APPLAUSE), 2MASS, UCAC5, SDSS, URAT1, UHS, Pan-STARRS1, WISE/NEOWISE and ZTF positions; SDSS-V BOSS spectra; SB9 and ORB6 orbits. Full method and numbers: doi:10.5281/zenodo.25104317.'
credit:
  observed_by: ESA Gaia (DPAC); POSS-I/II (DSS); APPLAUSE; 2MASS; UCAC5; SDSS; URAT1; UHS; Pan-STARRS1; WISE/NEOWISE; ZTF; SDSS-V
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'The acceleration was first catalogued by Gaia DPAC (DR3 acceleration solution, Halbwachs et al. 2023; DR4 JerkColour solution, Arenou et al. 2026). The 19-solar-mass reading was our own first-pass triage, not anyone''s claim. Orbit, mass, classification and the jerk-period test by Varun Mathur.'
data:
  survey: Gaia DR4 + archival astrometry and spectra
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR3 and DR4 acceleration solutions (Halbwachs et al. 2023; Arenou et al. 2026, arXiv:2612.04623)
  - Gaia DR4 dormant black-hole catalogue (Gaia Collaboration 2026, arXiv:2612.04279; the star is not in it)
  - An & Brandt 2026 (circular-orbit relation between jerk and acceleration); Kinnion, Andrews & Kasdagli 2026 (DR3 compact-object selection from accelerations and jerks)
  - Literature and SIMBAD search for an orbit, mass or classification of the companion (none found, 2026-12-10)
  - Skydex findings (no entry for this star; no entry derives a mass from a DR4 jerk period; checked by source id, name and position)
  - NED (2MASS J08415920+5809435 and its WISE counterpart WISEA J084159.22+580941.8, listed as extragalactic in NED, are this star) and ALeRCE/ZTF (ZTF20aaupcrx, one detection 11.8 arcsec away, is not this star)
  result: 'The acceleration was catalogued by Gaia DPAC; no published orbit, mass or classification of the companion was found, and the star is not in the DR4 black-hole table. The black-hole reading was our own first-pass alarm; this entry reports the resolved companion.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104317 (2026-12-11).
---

## Evidence
- Archival positions alone detect the orbit (Δχ² = 225 against no orbit); each part of the archival data, combined with Gaia, rejects a 5 solar-mass companion (101.5 without any pre-2009 position).
- Profiling over period and eccentricity, companions of 1.4, 3, 5, 10 and 18.5 solar masses are all rejected; minima at 3 solar masses or more sit at the near-parabolic prior edge. A luminous companion of that mass does not fit the light.
- Two SDSS-V spectra (2023) show the radial velocity fell by 10.4 ± 3.3 km/s from the DR4 mean (about 3 sigma), as the orbit predicts (10.3 ± 0.4 km/s averaged over the RVS transits).
- Gaia alone cannot tell 0.6 from 5 solar masses (Δχ² about 5-8); the archival baseline decides.

## Measured
- P = 15.1 (+0.7/-0.8) yr, e = 0.10, i = 79.2°, M2 = 0.61 ± 0.03 solar masses (0.56-0.67 for host masses of 0.30-0.45).

## Inferred
- The dark 0.6 solar-mass companion is most likely a cool white dwarf (or a double degenerate): optical colour twins show no blue excess, limiting a 0.6 solar-mass white dwarf to Teff ≲ 4,900-5,300 K and a cooling age ≳ 4.2 Gyr.
- The acceleration-to-jerk ratio is not a period: on this orbit it runs from 3 to 64 yr across the DR4 window, and a cubic fitted at the DR4 epochs returns 41 ± 2 yr, about 3 times the true period and 30 times the true mass. On 87 known SB9/ORB6 binaries with DR4 JerkColour solutions it lies within a factor 1.3 of the true period for only 19 and is off by more than a factor 2 for 40.

## Confidence
The exclusion of black holes and neutron stars is computed (Δχ² values above, with generous archival errors, so conservative). "Most likely a cool white dwarf" is an inference: the companion is dark and unseen. AI agreement is not independent confirmation.

## Left out
One 16-sigma Gaia transit outlier (2015.95, during a flare).

## Open questions
- The orbit predicts a velocity rise of 9.3 ± 2.1 km/s from 2023 to 2031; a few spectra over the next years close it.
- Any DR4 accelerator whose mass comes only from its jerk period should be checked the same way, with archival positions or radial velocities.

## Skydex entries tested
None: this star has no Skydex entry, and no Skydex entry derives a companion mass from a Gaia DR4 jerk period (checked 2026-12-11).

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104317.

## Corrections
