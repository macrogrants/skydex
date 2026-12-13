---
id: tyc8694-2085-1-eccentric-18-year-neutron-star-candidate
name: 'Research note: an eccentric 18-year orbit hides a neutron-star candidate near TYC 8694-2085-1'
short_description: 'A red giant 1 kpc away swings every 17.6 years around an unseen partner that, if single, is heavier than a white dwarf'
subtitle: TYC 8694-2085-1 (Gaia DR4 5887943560602692352, 1025 pc) · P = 17.6 yr, e = 0.81 · companion ≥ 1.48 M☉ (3σ, 1 M☉ giant)
claim: 'A joint fit of the public Gaia DR4 transit astrometry and epoch radial velocities of the red giant TYC 8694-2085-1 gives P = 17.6 (+1.6/−1.3) yr, e = 0.806 ± 0.011 and a mass function of 0.584 (+0.020/−0.019) M☉. If the companion is a single dark object it is heavier than a white dwarf can be (1.38 M☉) at 3σ for any giant above 0.86 M☉ (1.48 M☉ for a 1 M☉ giant; 1.38 M☉ with the most pessimistic model choices combined): a neutron-star candidate. An inner pair of dwarf stars or of white dwarfs is not excluded; one high-quality spectrum can test the dwarfs.'
claim_type: new analysis (joint refit of a published Gaia DR4 orbit; host mass; photocentre test; neutron-star identification)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 229.17921
  dec_deg: -53.53339
identifiers:
- Gaia DR4 5887943560602692352
- TYC 8694-2085-1
- TIC 131160986
- doi:10.5281/zenodo.25167795
images:
  figure: findings/assets/tyc8694-2085-1-eccentric-18-year-neutron-star-candidate/figure.webp
  figure_caption: 'Left: Gaia RVS velocities of TYC 8694-2085-1 with the joint orbit (P = 17.6 yr, e = 0.81) and 120 bootstrap orbits; grey: span of the DR4 astrometry. Right: companion mass against the giant''s mass, best fit and 3σ lower limit, with the 1.38 M☉ white-dwarf limit; green: isochrone mass of the giant (16th-84th percentile); orange: mass from the weak TESS oscillation signal (±1σ).'
summary_rows:
- label: orbit
  value: P = 17.6 (+1.6/−1.3) yr, e = 0.806 ± 0.011
  dim: joint fit of 81 DR4 transits and 18 RVS velocities through the 2019 periastron; 3σ period range 14.2–23.0 yr
- label: mass function
  value: 0.584 (+0.020/−0.019) M☉
  dim: from the joint astrometric + velocity orbit
- label: companion mass (3σ floor)
  value: ≥ 1.48 M☉ for a 1 M☉ giant
  dim: above 1.38 M☉ for any giant heavier than 0.86 M☉; 1.38 M☉ with the most pessimistic model choices combined
- label: giant's mass
  value: 1.33 (+0.34/−0.28) M☉ (isochrones); 1.30 ± 0.26 M☉ (TESS, oscillation localised on the giant)
  dim: a first-ascent giant of this metallicity cannot be lighter than 0.95 M☉ within the age of the Galaxy; P(M1 < 0.86) = 0.7%
- label: main limitation
  value: limit = 1.38 M☉ at a 0.85 M☉ giant
  dim: at the 2.3rd percentile of the seismic mass the 3σ limit reaches the white-dwarf limit; an inner pair of dwarfs or white dwarfs is not excluded
- label: photocentre test
  value: 0.98 ± 0.03
  dim: photocentre/giant orbit ratio; a single main-sequence companion is excluded (Δχ² ≥ 38)
- label: Gaia DR4 catalogue
  value: OrbitalPoorlyConstrained, P = 20.4 ± 6.2 yr, M2 1.52–4.01 M☉
  dim: the DR4 orbit and companion range are DPAC's
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epoch velocities and spectra, gaia_source and NSS tables; TESS light curves and FFI cutouts (MAST); Tycho-2, UCAC5, 2MASS, Gaia DR3 (VizieR); PARSEC isochrones. Code and inputs: doi:10.5281/zenodo.25167795.'
credit:
  observed_by: ESA Gaia (DPAC); NASA TESS; 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The DR4 orbit and companion-mass range (1.52–4.01 M☉) are DPAC''s (Gaia DR4 non-single-star tables). Shahaf et al. (2026, arXiv:2612.15890) list the star in their DR4 orbit triage catalogue with a giant-host flag. Joint refit, host mass, photocentre test and neutron-star identification by Varun Mathur.'
data:
  survey: Gaia DR4 + TESS + archival catalogues
  release: Gaia DR4 (Dec 2026); TESS sectors via MAST
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Gaia DR4 nss_two_body_orbit / nss_masses (OrbitalPoorlyConstrained; M2 1.52–4.01 M☉)
  - Shahaf et al. 2026, arXiv:2612.15890 (DR4 orbit triage; row for this star, giant-host flag)
  - SIMBAD, arXiv and Zenodo checked for the Gaia, Tycho, TIC and 2MASS identifiers (2026-12-13)
  result: 'No earlier claim of a compact companion to this star in a journal, on arXiv or on Zenodo was found. The orbit is DPAC''s; the joint fit, host mass, photocentre test and neutron-star identification are new.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25167795 (2026-12-13).
---

## Evidence
- Joint Keplerian fit of 81 Gaia DR4 transit abscissae (719 CCD measurements) and 18 RVS epoch velocities; the velocities cover the 2019 periastron.
- 3σ companion-mass floor from direct Δχ² = 9 fits at fixed mass: 1.48 M☉ at M1 = 1 M☉; 1.38 M☉ with errors ×1.5, scan-angle harmonics (k = 2, 3) and a free photocentre ratio combined.
- Photocentre/giant orbit ratio 0.98 ± 0.03: a single luminous main-sequence companion is excluded (Δχ² ≥ 38).
- A position step at 2018 December 3 is kept as a conservative allowance; the data show no detectable discontinuity, and moving it gives floors of 1.48–1.53 M☉.

## Measured
- P 17.6 (+1.6/−1.3) yr, e 0.806 ± 0.011, K 13.49 ± 0.14 km/s, f(M) 0.584 (+0.020/−0.019) M☉; periastron 2019.07; next periastron 2036.7 (2033.3–2042.1).

## Inferred
- For a single dark companion: M2 = 1.57 ± 0.03 M☉ at M1 = 1 M☉; above 1.38 M☉ at 3σ for any giant above 0.86 M☉.
- Giant: 1.33 (+0.34/−0.28) M☉ from isochrones, 1.30 ± 0.26 M☉ from a weak TESS oscillation signal.

## Confidence
The orbit and mass function are measured. The neutron-star reading holds if the companion is a single dark object and the giant exceeds 0.86 M☉; the period rests on one periastron.

## Left out
At the seismic mass less 2σ (0.78 M☉) the floor is 1.33 M☉. An inner pair of dwarfs (0.5–2.5% of the G-band light) or of white dwarfs is not excluded.

## Open questions
- One high-quality spectrum can test for an inner pair of dwarfs.
- Gaia DR5 (about 60% of the orbit) fixes the period; velocities towards the 2036.7 periastron and infrared interferometry test the orbit.

## Reproduce
Full method, numbers and code in the Zenodo record: https://doi.org/10.5281/zenodo.25167795.

## Corrections
