---
id: hip29970-heavy-faint-companion
name: HIP 29970 has a heavy, optically faint companion on a decades-long orbit
short_description: 'A seventh-magnitude red giant circles an unseen partner of about 1.5 Suns every ~37 years'
subtitle: HIP 29970 = HD 44382 = Gaia DR4 5500641276860579072 · 270 pc · joint orbit fit of Gaia DR4, Hipparcos and positions back to 1925
claim: 'A joint fit of Gaia DR4 epoch astrometry and velocities, Hipparcos intermediate data, Hipparcos-Gaia proper motions and positions from 1925 and 1999 gives the G8 giant HIP 29970 an eccentric orbit (P = 37.4 yr, e = 0.727; 32.8-74 yr allowed at 3 sigma) with a companion of 1.48 Msun (1 sigma 1.31-1.78) for the asteroseismic giant mass of 1.61 ± 0.13 Msun. At 3 sigma, with the giant-mass uncertainty folded in, the companion is heavier than 1.08 Msun at every allowed period. A single coeval main-sequence companion with its light tied to its mass is disfavoured (likelihood ratio about 49). Near the best period it can be a neutron star, a massive white dwarf or a close pair of dwarfs; the data do not separate them. A half-century orbit (57 yr) is allowed but not preferred (Δχ² = 5.8). An independent fit without the 1925 and 1999 positions agrees on the 3-sigma floor but leaves 35-200 yr open, so the upper limits on the period and the mass depend on the model; heavier companions on longer orbits are not excluded.'
claim_type: measurement (orbit for a known astrometric accelerator)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 94.63501
  dec_deg: -53.63087
identifiers:
- HIP 29970
- HD 44382
- TIC 238926625
- Gaia DR4 5500641276860579072
- doi:10.5281/zenodo.25167338
images:
  figure: findings/assets/hip29970-heavy-faint-companion/figure.webp
  figure_caption: '(a) Proper motion of the photocentre: Hipparcos (1991), the 1991-2016 Hipparcos-Gaia mean and Gaia DR4, with the best orbit (solid) and, for illustration, the best orbits at 57 yr (allowed) and 119 yr (excluded). (b) Gaia DR4 epoch velocities with the same orbits continued to 2034. (c) Companion mass against period for the asteroseismic giant mass: best fit and 3-sigma lower limit at each period; the dotted line is the global 3-sigma floor with the host-mass uncertainty included.'
summary_rows:
- label: orbit
  value: P 37.4 yr (3σ 32.8–74), e 0.727
  dim: joint fit of 78 DR4 transits, 41 DR4 velocities, 84 Hipparcos abscissae, Hipparcos-Gaia proper motions, AC 2000.2 (1925.1) and 2MASS positions
- label: companion mass
  value: 1.48 M☉ (1σ 1.31–1.78); > 1.08 M☉ at 3σ
  dim: for the asteroseismic giant mass 1.61 ± 0.13 M☉; the floor includes the host-mass uncertainty and holds at every allowed period
- label: mass function
  value: '> 0.211 M☉ (3σ)'
  dim: needs no host mass
- label: single-star test
  value: likelihood ratio ≈ 49 against
  dim: a coeval main-sequence companion with its light tied to its mass; ≈ 197 with the scan-angle velocity terms the data prefer
- label: prediction
  value: 47.4 km/s in 2027 (53.2 at 57 yr)
  dim: periastron passed in about 2022.3; a velocity series fixes the period and the mass
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and velocities (Bhumi mirror of the ESA archive); Hipparcos 1997 intermediate data; Hipparcos-Gaia Catalog of Accelerations (Brandt 2021); AC 2000.2; 2MASS; TESS asteroseismology (Hon et al. 2021, 2022); eRASS1. Method, numbers and code: doi:10.5281/zenodo.25167338.'
credit:
  observed_by: ESA Gaia (DPAC); ESA Hipparcos; Astrographic Catalogue; 2MASS; TESS; eROSITA
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The curved motion was known: Hipparcos acceleration solution (ESA 1997), Makarov & Kaplan (2005), Frankowski et al. (2007), the Hipparcos-Gaia anomaly catalogues (Brandt 2018, 2021; Kervella et al. 2019, 2022), with Kervella et al. (2022) estimating 1.13 Msun at an assumed 5 au. Gaia DR4 gives an acceleration solution, not an orbit. Asteroseismic data: Hon et al. (2021, 2022). Orbit, mass floor and single-star test by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - arXiv checked for "HIP 29970" and "HD 44382" (2026-12-13)
  - Gaia DR4 non-single-star tables (acceleration solution and velocity trend only)
  - Washington Double Star Catalog (no entry); SIMBAD and radial-velocity compilations at the CfA mirrors
  result: 'Earlier work records the acceleration and an anomaly-based mass estimate at an assumed separation; no published orbit was found.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25167338 (2026-12-13).
---

## Evidence
- One Keplerian fit to six data sets spanning 1925–2020; Gaia DR4 velocities rise by 0.58 ± 0.02 km/s per year over 2015–2020.
- Period profile: best 37.4 yr; 1σ 35.2–41.9, 2σ 33.5–49.2, 3σ 32.8–74 yr. Orbits at 57 yr have Δχ² = 5.8; at 119 yr, 15.1 (excluded in this fit). An independent fit without the 1925/1999 positions gives the same 3σ floor (1.11 M☉ at M1 − 2σ) but a flat profile from 35 to 200 yr.
- Velocity scan-angle terms preferred by the data give P = 39.3 yr and M2 = 1.65 M☉ and strengthen the single-star rejection.

## Measured
- P 37.4 yr, e 0.727, i 113.6°, photocentre semi-major axis 28.9 mas, periastron about 2022.3.
- Host: G8 giant, M1 1.61 ± 0.13 M☉ from TESS ν_max and the luminosity (plus a 5% scaling-relation systematic where used as a prior).

## Inferred
- M2 1.48 M☉ (1σ 1.31–1.78) at the best period; > 1.08 M☉ at 3σ at every allowed period; longer or more eccentric orbits (Δχ² ≥ 4.9) need more than the maximum neutron-star mass.
- A single main-sequence companion is disfavoured; near the best period a neutron star, a massive white dwarf or a close dwarf pair remain. The upper limits on the period and the mass depend on the 1925/1999 positions, so heavier companions on longer orbits are not excluded.

## Confidence
The orbit and the mass floor are measurements, but the period is only loosely bounded and the single-star test rests on the asteroseismic host mass. The nature of the companion is not established. AI agreement is not independent confirmation.

## Left out
No radial velocities before Gaia exist; an unsourced value in Kervella et al. (2022) is not used. Tycho-2, UCAC5 and SPM4 are not fitted (correlated with the data used).

## Open questions
- Radial velocities from 2027 on fix the period and the mass (best orbit: 47.4 km/s in 2027).
- High-resolution spectra or interferometry can test the close-dwarf-pair option.

## Reproduce
Full method, numbers and code list in the Zenodo record: https://doi.org/10.5281/zenodo.25167338.

## Corrections
