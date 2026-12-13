---
id: gaia-dr4-xray-binary-distances-speeds
name: Gaia DR4 Distances and Speeds of 275 X-ray Binaries; Cen X-4 Lies at 2.1 kpc on a Retrograde Orbit
batch_count: 275
short_description: 'Gaia DR4 distances and speeds for 275 X-ray binaries; Cen X-4 lies at 2.1 kpc, beyond its 1.2 kpc burst limit'
subtitle: Six public X-ray binary catalogues · Gaia DR4 astrometry · 123 parallaxes at ≥ 5σ with and without the bias correction · 101-system statistical sample
claim: 'Gaia DR4 astrometry, distance and transverse-speed posteriors and flags for the proposed optical counterparts of 275 Galactic X-ray binaries from six public catalogues; distances and speeds are measured for the 123 with parallaxes of at least 5 sigma with and without the tentative DR4 bias correction. Cen X-4 lies at 2.13 (+0.46/-0.32) kpc, 3.9 sigma beyond the 1.2 kpc upper limit from its 1969 thermonuclear flash, and moves at 452 km/s on a retrograde Galactic orbit. Low-mass systems move faster across the line of sight than high-mass ones (median 50 vs 15 km/s), confirming the known difference; six neutron-star binaries exceed 100 km/s under every bias prescription. Paper and code: doi:10.5281/zenodo.25164205.'
claim_type: uniform catalogue + one object result (Cen X-4 distance); population result confirms earlier work
kind: x-ray-binary-kinematics-catalogue
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 224.59140
  dec_deg: -31.66902
  epoch_mjd: 57388.0
identifiers:
- Cen X-4
- Gaia DR4 6205715168442046592
- Sco X-1
- Cyg X-1
- Cyg X-2
- doi:10.5281/zenodo.25164205
images:
  figure: findings/assets/gaia-dr4-xray-binary-distances-speeds/figure.webp
  figure_caption: 'The 101 field X-ray binaries of the statistical sample. (a) Positions on the Galactic plane from the Gaia DR4 distances. (b) Transverse peculiar speed (relative to circular Galactic rotation) against distance, with 16th-84th percentile bars; low-mass systems (squares) reach several hundred km/s, high-mass systems (circles) mostly stay below 32 km/s.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Catalogue
  value: 275 X-ray binaries with DR4 astrometry; 123 class A (≥ 5σ with and without the bias correction)
  dim: other rows' distances mostly or entirely reflect the prior; 3-D speeds for the 66 with literature radial velocities
- label: Cen X-4 distance
  value: 2.13 (+0.46/-0.32) kpc; 2.4 kpc without the bias correction
  dim: 3.9σ beyond the 1.2 kpc burst limit; P = 95% beyond the 1.65 kpc empirical-luminosity limit
- label: Cen X-4 orbit
  value: 452 km/s Galactocentric, retrograde
  dim: the only retrograde system among the 44 with radial velocities; 17% chance of exceeding the local escape speed
- label: Low- vs high-mass
  value: median 50 vs 15 km/s across the line of sight (KS p = 2.9 × 10⁻⁶)
  dim: confirms earlier work; holds for every bias prescription and sample cut, weakens at |b| < 10° (p = 0.04)
- label: Fast systems
  value: 6 neutron-star binaries > 100 km/s with ≥ 99% probability under the full, half and no bias correction
  dim: 8 in transverse or 3-D speed
---

## Evidence
- Method: counterparts from six public catalogues (BlackCAT, WATCHDOG, Avakyan et al. 2023, Neumann et al. 2023, Fortin et al. 2023, 2024), carried into Gaia DR4; distances from an exponentially decreasing space-density prior (L = 2 kpc, also 1 and 4 kpc); transverse and 3-D peculiar velocities relative to circular Galactic rotation from 20 000 Monte Carlo draws per source.
- Bias: class A requires ≥ 5σ with and without the tentative DR4 parallax-bias correction; every result is repeated with half and none of the correction and with a 10.3 µas systematic floor.
- Checks: counterpart position and designation checks, distance-conflict, faint-donor, orbital-solution, environment-astrometry and binary-nature flags; 11 radial velocities checked against the original papers.
- Benchmarks: the six radio parallaxes agree with DR4 within about 2σ.

## Measured
- Cen X-4: DR4 parallax 0.512 ± 0.082 mas (6.2σ), d = 2.13 (+0.46/-0.32) kpc; transverse peculiar speed 553 km/s, 3-D 594 km/s.
- Statistical sample: 101 systems; median transverse peculiar speed 50 (low-mass) against 15 km/s (high-mass), nominal KS p = 2.9 × 10⁻⁶.

## Inferred
- Cen X-4's 1969 flash peaked at 3.1 times the hydrogen-rich Eddington luminosity assumed for the 1.2 kpc limit; against the empirical radius-expansion peak the limit is 1.65 kpc (P = 95% beyond it), so the residual tension depends on the burst physics.
- Cen X-4 is on a retrograde Galactic orbit (Galactocentric speed 452 km/s), as earlier kinematics suggested (González Hernández et al. 2005); a bound orbit is favoured (17% chance of exceeding the local escape speed).

## Confidence
Distances and speeds are measured for the 123 class-A rows only; the other rows mostly reflect the prior. Counterparts are those of the source catalogues. The population difference confirms earlier work (e.g. Zhao et al. 2023) and is conditional on the Gaia-selected sample. AI agreement is not independent confirmation.

## Left out
Natal kicks: present-day peculiar velocities do not fix them. Neutron-star and black-hole low-mass systems are not distinguishable with 14 and 4 objects (p = 0.54).

## Open questions
- An independent parallax of Cen X-4 (HST, or radio interferometry in outburst) would settle the tension with its burst limit.

## Skydex entries tested
None. No Skydex entry covers Cen X-4 or a Galactic X-ray binary distance catalogue (searched by name, Dec 13 2026).

## Reproduce
Full method, table and code in the Zenodo record: https://doi.org/10.5281/zenodo.25164205.

## Corrections
