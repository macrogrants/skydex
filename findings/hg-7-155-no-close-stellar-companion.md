---
id: hg-7-155-no-close-stellar-companion
name: 'HG 7-155: what spins up this Hyades red dwarf? Not a close stellar partner'
short_description: 34 years of velocities rule out a close star around a Hyades red dwarf that spins once every 21 hours
subtitle: Hyades M dwarf, 44.8 pc · P_rot = 0.87223 d · 12 CfA velocities 1982-2016 · m2 sin i < 8.6 MJup on spin-up orbits (99%)
claim: 'Twelve CfA velocities over 34 years (Torres, Stefanik & Latham 2026) give the first companion limits for HG 7-155, a 0.45 solar-mass Hyades M dwarf rotating in 0.87223 ± 0.00013 d: for circular orbits short enough to spin it up (0.3 d to the rotation period) m2 sin i < 8.6 Jupiter masses over 99% of log P, a close stellar companion is excluded (hidden in 0.4% of orientations at 80 Jupiter masses), and a spin-aligned companion there is below 14-25 Jupiter masses.'
claim_type: null result (companion limits)
kind: companion-limits
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 64.4797866
  dec_deg: 16.54437117
  epoch_mjd: 57936.0
identifiers:
- HG 7-155
- HAN 175
- LP 414-199
- Gaia DR4 3312381071912436864
- doi:10.5281/zenodo.25104254
images:
  figure: findings/assets/hg-7-155-no-close-stellar-companion/figure.webp
  figure_caption: '(a) ZTF r periodogram of HG 7-155 (inverted: a sampled rotation sinusoid). (b) Photometry folded on the 0.872-d rotation period. (c) Velocities relative to the CfA mean (Gaia DR4 RVS and LAMOST shown, not used). (d) CfA 99% limit on m2 sin i for circular orbits of 0.3-3 d: maximum and median per period bin; stars: refined spikes above 20 Jupiter masses.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: rotation
  value: 0.87223 ± 0.00013 d
  dim: TESS + ZTF; ASAS-SN (VSX) 0.872289 d; Núñez et al. 2024 0.87 d
- label: velocities
  value: 12 CfA, 1982-2016, constant
  dim: χ² = 8.4 for 10 dof (Torres, Stefanik & Latham 2026)
- label: spin-up orbits
  value: m2 sin i < 8.6 MJup
  dim: 99%, circular orbits, over 99% of log P from 0.3 d to P_rot
- label: close star
  value: excluded
  dim: an 80 MJup companion hides in 0.4% of orientations
- label: spin-aligned
  value: < 14-25 MJup
  dim: spin axis 20-39° from the line of sight; 13-23 at P_rot
- label: still open
  value: twin or wide companion
  dim: '0.43-0.48 mag overluminous: activity, near-equal-mass twin, or ~0.3 M☉ beyond ~70 yr'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'CfA Digital Speedometer and TRES velocities (Torres, Stefanik & Latham 2026, table 3); TESS and ZTF light curves; Gaia DR3/DR4; LAMOST DR7 MRS; 2MASS; ASAS-SN period in VSX. Method and numbers: Zenodo doi:10.5281/zenodo.25104254.'
credit:
  observed_by: CfA Digital Speedometer and TRES (Torres, Stefanik & Latham 2026); TESS; ZTF; Gaia (ESA/DPAC); LAMOST; 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: The velocities are Torres, Stefanik & Latham's (2026); Hyades velocity surveys (Griffin et al. 1988; Torres et al. 2026) reported no orbit. The rotation period was known (Núñez et al. 2024; ASAS-SN in VSX). Companion limits, eclipse non-detection, companion-space simulations and the refined period by Varun Mathur.
data:
  survey: CfA Hyades velocity survey + TESS, ZTF, Gaia
  release: Torres et al. 2026 (ApJS 283, 81); Gaia DR4
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Torres, Stefanik & Latham 2026 (CfA velocities; no orbit reported); Griffin et al. 1988
  - Núñez et al. 2024 and Brandner et al. 2023 (list it as single); Douglas et al. 2016, 2019 (Hyades rapid rotators and multiplicity)
  - SIMBAD bibliography; Skydex findings ledger
  result: No companion limit had been derived for HG 7-155; the velocity surveys report no orbit and two catalogues list it as single. These are the first companion limits. No Skydex entry covers the star.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104254 (2026-12-11).
---

## Evidence
- Method: Bayesian 99% limits for circular orbits (uniform K ≤ 40 km/s and phase) at 373,473 periods in 0.3-3 d, refining every spike, from 12 CfA velocities with separate instrument zero points (χ² = 8.4 for 10 dof).
- TESS shows no eclipses (a brown dwarf would give ≈48 ppt; 2-ppt injections are recovered at the rotation period; eclipse probability 19%, zero if aligned).
- The 11-33 mmag modulation is not ellipsoidal (≤ 0.6 mmag for 55 MJup); the 1.168-d ZTF peak is an alias of the rotation.

## Measured
- Rotation 0.87223 ± 0.00013 d (TESS-ZTF difference adopted as the error).
- Within 4 × 10⁻⁴ d of the rotation period: K < 2.8 km/s and m2 sin i < 7.9 MJup (99%); 13 and 20 MJup companions escape in 20% and 8.0% of random orientations.
- Over 0.3-3 d: log P-weighted median 5.7 MJup; < 12 MJup over 99% of log P; 18 aliases exceed 20 MJup (up to 55 MJup).

## Inferred
- A close stellar companion is excluded; a circular, spin-aligned companion able to spin it up is below about 25 MJup over 99% of log P. Only an aligned companion of 6-8 to 13-23 MJup could hold it synchronous.
- The star's 0.43-0.48 mag overluminosity may reflect activity, a near-equal-mass twin, or a ~0.3 M☉ companion beyond ~70 yr; wider survivors could have spun it up through early disk truncation.

## Confidence
The limits are computed (Bayesian, 99%) for circular orbits; eccentric pseudo-synchronous orbits (spin-up range ~1.4-2.5 d) are not covered by these numbers. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
Gaia DR4 RVS and LAMOST DR7 MRS velocities are offset low and scatter beyond their errors (p = 0.003, 0.002) without periodicity, so they are not used.

## Open questions
- Six or more near-infrared velocities (≤ 0.3 km/s; Subaru/IRD or CARMENES) over all rotation phases in the 2027 Hyades season, with simultaneous optical velocities to remove spot signals, would detect a synchronous aligned 7 MJup companion at 5σ.
- A K-band adaptive-optics image resolves twins with P ≳ 8 yr and a 0.3 M☉ companion at 100 yr (438 mas).

## Skydex entries tested
None. No Skydex entry covers this star (searched the full findings ledger on 2026-12-11).

## Reproduce
Method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104254. All inputs are public.

## Corrections
