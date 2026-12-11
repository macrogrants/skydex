---
id: gaia-dr4-159946613624145408-probable-neutron-star-impostor
name: A near-perfect neutron-star look-alike, probably exposed by a wobble that is too small
short_description: Red giant whose velocities imply a hidden 1.3-2.5-Sun partner, but Gaia sees only 60% of the wobble a dark one needs
subtitle: K giant + unseen companion · 12.37-day ellipsoidal orbit · ~940 pc · Gaia DR4 transit astrometry at the RV phase
claim: 'The K giant Gaia DR4 159946613624145408 (no orbit or companion previously reported) looks like a strong dormant neutron-star or mass-gap candidate from its velocities (f(M) = 0.82 +- 0.09 solar masses) and ellipsoidal light curve (an unseen companion of 1.3-2.5 solar masses), but Gaia DR4 per-transit astrometry at the RV-predicted phase finds a photocentre orbit of 0.064 (+0.011/-0.010) mas, about 60% of the >= 0.104 mas a dark companion requires (p of about 4e-4 formally, about 1e-2 from a jackknife), so the companion is probably not dark: a probable neutron-star impostor.'
claim_type: new discovery (binary) with a probable-impostor verdict on the dark-companion interpretation
kind: probable-neutron-star-impostor
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 73.51474706463905
  dec_deg: 30.94157786506727
  epoch_mjd: 57388.0
identifiers:
- Gaia DR4 159946613624145408
- ATO J073.5147+30.9415
- doi:10.5281/zenodo.25104336
images:
  figure: findings/assets/gaia-dr4-159946613624145408-probable-neutron-star-impostor/figure.webp
  figure_caption: 'Photocentre semi-major axis from the 71 Gaia DR4 transits (68% intervals) with the phase free (square) and with the RV conjunction phase imposed (diamond, the quoted value), against injected dark-companion orbits recovered by the same fit (medians and 16-84% ranges of 2000 trials each). Dotted line: a1 sin i from the RVs, the smallest orbit a dark companion allows.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: photocentre orbit
  value: a0 = 0.064 +0.011/-0.010 mas
  dim: 71 DR4 transits, RV phase imposed; a dark companion needs ≥ 0.104 ± 0.005 mas
- label: significance of the deficit
  value: p ≈ 4×10⁻⁴ formal, ~10⁻² jackknife
  dim: 6 of 2000 injected dark orbits recovered this small (0.3%); 1 of 2000 for a realistic dark orbit
- label: orbit
  value: P = 12.369 d · f(M) = 0.82 ± 0.09 M☉
  dim: K1 = 86.3 km/s; ellipsoidal light curve
- label: companion if dark
  value: 1.3-2.5 M☉
  dim: what the velocities and light curve alone imply
- label: extra light
  value: 0.20-0.31 of G-band light in a ≈6000-8000 K source
  dim: joint models; dark companion with no other light disfavoured (ln B ≈ 6.6 ± 0.6; 1.6-7.9 across error models)
- label: verdict
  value: probable impostor
  dim: set by population arguments; a third star beside a dark 1.3-2.4 M☉ companion is not excluded (|ln B| ≲ 2)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, epoch photometry and RVS epoch spectra and velocities (ESA Gaia archive); TESS; ZTF; LAMOST; OGLE; 2MASS; WISE; APASS; Pan-STARRS1. Full method and numbers: doi:10.5281/zenodo.25104336.'
credit:
  observed_by: ESA Gaia (DPAC); TESS; ZTF; LAMOST; OGLE; 2MASS; WISE; APASS; Pan-STARRS1
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Top-ranked lead of the author''s own search of Gaia DR4 ellipsoidal and compact-companion variables; the star was known only as a variable (ATLAS, ASAS-SN and ZTF labels). Orbit, astrometric test and light-budget analysis by Varun Mathur.'
data:
  survey: Gaia DR4 + time-domain and spectroscopic archives
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR3 and DR4 dark-companion claims in arXiv papers, Zenodo deposits and Skydex (cross-checked to 2026-12-10)
  - Gaia DR3 ellipsoidal compact-companion candidates (Gomel et al. 2023)
  - ATLAS, ASAS-SN and ZTF variable-star catalogues; SIMBAD
  - Skydex existing findings (latest main checked by Gaia ID and position; no entry for this source)
  result: No orbit or companion had been reported for this star; it is not in the DR3 ellipsoidal compact-companion list or among the DR3/DR4 dark-companion claims checked. Survey labels (ATLAS ATO J073.5147+30.9415, modulated sinusoid at 12.373 d; ASAS-SN type II Cepheid at 6.18 d; ZTF suspected variable) are all consistent with an unrecognised ellipsoidal binary. No Skydex entry covers this source.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104336 (2026-12-11).
---

## Evidence
- Fixed-ephemeris fit of the 71 Gaia DR4 transits at the period and phase set by photometry and RVs: a0 = 0.064 (+0.011/-0.010) mas against a1 sin i = 0.104 +- 0.005 mas from the RVs. With the phase free, the wobble is also below the dark-companion minimum (Figure).
- Injection test on the real transit times and scan angles: of 2000 circular orbits with a0 = 0.104 mas (i = 55-90 deg), 6 are recovered at or below the observed best fit (0.3%); for a realistic dark orbit (a0 = 0.111 mas, i = 65-75 deg) only 1 of 2000.
- Two weaker tests agree: the ellipsoidal amplitude is the same in g and r, and the H-alpha, H-delta and summed blue Balmer lines of a LAMOST spectrum are stronger than in every same-plate reference giant.
- A calibrated scan of the 32 Gaia RVS epoch spectra finds absorption beyond the giant's, stronger than in 15 of 16 null giants, but cannot locate the companion.

## Measured
- Gaia DR4 159946613624145408: K giant, P = 12.369 d, K1 = 86.3 km/s, f(M) = 0.82 +- 0.09 Msun, parallax 1.06 +- 0.03 mas (about 940 pc).

## Inferred
- Joint models disfavour a dark companion with no other light and put 0.20-0.31 of the G-band light in a 6000-8000 K source. Whether that source is the companion, other light moving with it, or a third star beside a dark 1.3-2.4 Msun companion is not determined.
- The giant has about 0.6-0.9 Msun, probably stripped if the companion is a main-sequence star, as in the impostor V723 Mon.

## Confidence
The astrometric deficit is measured (p about 1e-2 by jackknife, the conservative figure). "Probable impostor" is a judgment set by population arguments, not by the Bayes factors. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
None: no Skydex entry covers this source.

## Left out
One Gaia RVS epoch is rejected as an outlier in the RV fit (marked in the paper's orbit figure); transit-level quality cuts are as stated in the paper.

## Open questions
- 8-10 high-resolution spectra including both quadratures (next: 2026 December 20 and 26) would show the second star's lines moving in antiphase at K2 of about 25-30 km/s, or a third star's stationary lines.
- The lesson for other candidates: fit Gaia per-transit astrometry before calling an ellipsoidal or spectroscopic candidate dark; fixed-ephemeris transit astrometry can test a candidate's light at a0 of about 0.07 mas.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104336. All inputs are public.

## Corrections
