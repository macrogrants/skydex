---
id: gaia-dr4-transits-weigh-psr-j2032-4127
name: Gaia DR4 transits hold three pulsar-companion orbits
short_description: 'Pulsar timing unlocks orbits the Gaia DR4 catalogue missed: PSR J2032+4127 weighed at 1.81 Suns, and a new orbit for'
subtitle: PSR J2032+4127 = MT91 213 = Gaia DR4 2067835682818358400 · PSR J2108+4516 = EM* UHA 138 · PSR B1259-63 = LS 2883 · Gaia DR4 epoch astrometry with timing ephemerides
claim: 'The Gaia DR4 catalogue gives none of the 35 binary-pulsar counterparts an astrometric orbit, but its transit astrometry contains the orbits of all three massive-star companions that pass the counterpart selection. With period, eccentricity and periastron fixed by pulsar timing, the transits of MT91 213 follow the orbit around the 2017 periastron of PSR J2032+4127 (2ΔlnL = 315; acceleration-plus-jerk 163), giving i = 128 (+4/-4) deg and M_psr = 1.81 (+0.22/-0.16) Msun, M_c = 14.9 (+2.8/-1.9) Msun with the DR4 parallax zero-point (2.02 Msun without it; 1.78-2.03 Msun with brightness-dependent photocentre terms, so the mass is systematics-limited); the transits prefer the Luo et al. (2026) ephemeris. EM* UHA 138, the OBe companion of PSR J2108+4516, shows its 269-day orbit for the first time (2ΔlnL = 62; at most 33 in 400 wrong ephemerides; a0 = 0.077 ± 0.010 mas), above the 0.038-0.045 mas expected for a 1.4 Msun pulsar with the companion masses of Andersen et al., but an edge-on orbit with a lighter companion fits within Δχ² = 2.5, so no heavy neutron star is claimed. LS 2883 confirms Li et al. (2026) on the same data. No DR4 orbit solution, including the supplementary tables, matches any ATNF pulsar in period. Paper and code: doi:10.5281/zenodo.25173518.'
claim_type: orbit and mass measurement (Gaia DR4 epoch astrometry with published pulsar-timing ephemerides)
kind: compact-object
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-14'
viewer: figure
coords:
  ra_deg: 308.05466
  dec_deg: 41.45675
identifiers:
- PSR J2032+4127 = MT91 213 = Gaia DR4 2067835682818358400
- PSR J2108+4516 = EM* UHA 138 = Gaia DR4 2162555482829978496
- PSR B1259-63 = LS 2883 = Gaia DR4 5862299960127967488
- doi:10.5281/zenodo.25173518
images:
  figure: findings/assets/gaia-dr4-transits-weigh-psr-j2032-4127/figure.webp
  figure_caption: '(a) Companions of the 33 binary pulsars with a Gaia DR4 counterpart and a transit fit: nominal 95% upper limits (triangles) against the wobble predicted for a 1.4 Msun pulsar (circles), and the three measured massive-star orbits (filled). (b) 2ΔlnL at the timing ephemeris (coloured) against wrong ephemerides (grey).'
summary_rows:
- label: MT91 213 / PSR J2032+4127
  value: i 128 (+4/-4) deg, node 352 deg; M_psr 1.81 (+0.22/-0.16), M_c 14.9 (+2.8/-1.9) Msun
  dim: 90 transits around the 2017 periastron (327 deg of true anomaly; one visit within 90 deg of periastron); 2ΔlnL 315; 2.02 Msun without the parallax zero-point; 1.78-2.03 with brightness terms
- label: EM* UHA 138 / PSR J2108+4516
  value: a0 0.077 ± 0.010 mas at P 269.4 d; 2ΔlnL 62
  dim: wrong ephemerides ≤ 33 (400); 36 nearby single stars ≤ 9; free period scan peaks at 265.1 d; unchanged with sin 3ψ / cos 3ψ terms; no heavy-NS claim (edge-on 1.4 Msun fits within Δχ² 2.5)
- label: LS 2883 / PSR B1259-63
  value: a0 0.235 (+0.018/-0.017) mas; 2ΔlnL 130
  dim: confirms Li et al. (2026) on the same transits; M_psr 1.80 (+0.43/-0.31) Msun with the radio inclination
- label: DR4 catalogue
  value: no astrometric orbit at any ATNF pulsar
  dim: 4503 pulsars against nss_two_body_orbit, nss_multiple_orbits, their supplementary tables and bh_two_body_orbit; astrometric hits at the chance rate of offset positions
reproduce:
  command: 'PY=python3 sh paper/build.sh'
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and catalogue tables (ESA archive; Bhumi mirror); ATNF pulsar catalogue v2.9.0; timing ephemerides of Luo et al. (2026), Andersen et al. (2023) and Shannon et al. (2014). Method, numbers and code: doi:10.5281/zenodo.25173518.'
credit:
  observed_by: ESA Gaia (DPAC); radio timing as published
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'PSR J2032+4127 was found in Fermi LAT gamma rays, its radio pulsations by Camilo et al. (2009); Lyne et al. (2015) showed it orbits the Be star and Ho et al. (2017) and Luo et al. (2026) refined the orbit; PSR J2108+4516 by Andersen et al. (2023); PSR B1259-63 by Johnston et al. (1992). Li et al. (2026) first reported the LS 2883 orbit in DR4. An unrefereed public record (sciscape a6fa2ef8, Dec 7) fitted MT91 213 from the same transits and listed LS 2883 as a marginal detection. Transit fits, masses and the EM* UHA 138 orbit by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-14'
  sources:
  - arXiv searches for PSR J2032+4127, MT91 213, PSR J2108+4516, EM* UHA 138, LS 2883 with Gaia DR4 (2026-12-13)
  - GAMS triage of the DR4 astrometric orbits (Shahaf et al. 2026), public TAP table
  - Gaia DR4 non-single-star tables
  result: 'Li et al. (2026) reported the LS 2883 orbit first. No refereed or arXiv mass determination from Gaia was found for PSR J2032+4127, and no earlier report of the EM* UHA 138 orbit; an unrefereed AI-generated record fitted MT91 213 and is cited.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25173518 (2026-12-14).
---

## Evidence
- MT91 213: 2ΔlnL = 315 with the Luo et al. (2026) ephemeris (287 with the older ATNF orbit); periastron moved outside the data gives at most 137 in 400 trials; dropping any tenth of the transits leaves 228-301.
- EM* UHA 138: 2ΔlnL = 62 at the timing ephemeris against at most 33 in 400 wrong ephemerides and at most 9 for 36 nearby single stars; both halves of the data agree.
- LS 2883: 2ΔlnL = 130, at most 112 in 2000 wrong ephemerides.

## Measured
- MT91 213: a0 2.413 ± 0.049 mas, i 128 (+4/-4) deg, node 352 (+2/-1) deg, parallax 0.624 ± 0.022 mas (zero-point corrected).
- EM* UHA 138: a0 0.077 ± 0.010 mas, i 108 (+10/-9) deg, node 253 deg.

## Inferred
- PSR J2032+4127: M_psr 1.81 (+0.22/-0.16) Msun, M_c 14.9 (+2.8/-1.9) Msun; 2.02 Msun without the parallax zero-point. Brightness-dependent photocentre terms (the Be star varied by 0.5 mag) give 1.78-2.03 Msun; an 8 microarcsec rms along-scan pattern would mimic a 4 deg inclination change (1.66-2.01 Msun).

## Confidence
The three orbits are detections. The J2032+4127 masses assume the photocentre follows the Be star and depend on the DR4 parallax zero-point; they rest on the orbit-fit noise model. The EM* UHA 138 mass is not claimed. AI agreement is not independent confirmation.

## Left out
No radial velocities of the Be stars were used; the limits for the other 29 companions are nominal, not coverage-calibrated.

## Open questions
- Gaia DR5 (126 months) would sharpen the EM* UHA 138 amplitude (a0/sigma about 8 now, about 11 in an illustrative scaling).
- Be-star radial velocities of MT91 213 near periastron would give the mass ratio independently.

## Reproduce
Full method, numbers and code list in the Zenodo record: https://doi.org/10.5281/zenodo.25173518.

## Corrections
