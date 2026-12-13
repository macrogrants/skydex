---
id: hd178774-heavy-possibly-dark-companion
name: HD 178774 hides a heavy, possibly dark companion
short_description: 'An eighth-magnitude B star orbits an unseen partner heavier than 2.3 Suns every 3.4 years'
subtitle: HD 178774 = HIP 94139 = Gaia DR4 4305603185519234816 · 627 pc · Gaia DR4 orbit refit from the epoch data
claim: 'Refitting the Gaia DR4 epoch astrometry and 38 RVS velocities of the B9 star HD 178774 (P = 1244.5 d) with the velocity amplitude free gives K = 13.93 ± 0.85 km/s against 14.04 ± 0.31 km/s predicted for a dark companion. The photocentre orbit needs a companion heavier than 2.34 Msun (2.5th percentile) whatever its light, while the B star dominates it; if the velocities trace the B star the companion is 2.62 (+0.27/-0.25) Msun and gives at most 4.6% of the G light. A blended B6-7 dwarf is disfavoured by the 38 epoch RVS spectra at 3.0-5.2 sigma if its lines are as strong as the host''s, but only at 1.6-3.4 sigma if they are 30-50% weaker, so that luminous option stays open; a hot stripped helium star would alone give 2.4 times the far-ultraviolet flux. It is a compact object, a hierarchy (two similar dwarfs, a dwarf with a compact object, two white dwarfs) or a weak-lined blended B dwarf.'
claim_type: measurement (independent analysis of a published Gaia DR4 orbit)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 287.44020
  dec_deg: 5.67720
identifiers:
- HD 178774
- HIP 94139
- BD+05 4049
- Gaia DR4 4305603185519234816
- doi:10.5281/zenodo.25163858
images:
  figure: findings/assets/hd178774-heavy-possibly-dark-companion/figure.webp
  figure_caption: '(a) Gaia RVS epoch velocities of HD 178774 folded on the joint orbit: the free fit (black), the amplitude predicted from the astrometry for a dark companion (blue) and for a single main-sequence or twin-dwarf companion. (b) Companion mass against host mass from the velocities and the astrometric inclination, with the host-mass posterior and the heaviest measured neutron stars.'
summary_rows:
- label: orbit
  value: P 1244.5 ± 4.8 d, e 0.070 ± 0.020
  dim: joint refit of DR4 epoch astrometry (70 transits) and 38 RVS velocities; agrees with the DR4 AstroSpectroSB1 solution
- label: velocity test
  value: K 13.93 ± 0.85 vs 14.04 ± 0.31 km/s
  dim: measured vs predicted for a dark companion; light < 4.6% of G (95%) if the velocities trace the B star
- label: companion mass
  value: '> 2.34 M☉; 2.62 (+0.27/−0.25) M☉'
  dim: light-independent lower limit (2.5th percentile, B-star side of the photocentre branch); velocity mass for host 4.3 (+0.5/−0.4) M☉
- label: blended companion
  value: disfavoured 3.0–5.2σ (host-like lines); 1.6–3.4σ (lines 30–50% weaker)
  dim: matched filter on 38 DR4 epoch RVS spectra across the host-mass posterior; the weak-lined case stays open
- label: hot stripped star
  value: 2.4× the observed FUV flux
  dim: Götberg et al. (2018) model at the median mass, reddened with the fitted extinction (1.6× at the 95% lower mass)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, epoch velocities, epoch RVS spectra and catalogue rows (Bhumi mirror of the ESA archive); TD1, Tycho-2, 2MASS, AllWISE, Hipparcos and the Kervella et al. (2019) anomaly table (VizieR); Georgy et al. (2013) tracks; ATLAS9; Götberg et al. (2018). Method, numbers and code: doi:10.5281/zenodo.25163858.'
credit:
  observed_by: ESA Gaia (DPAC); TD1; Tycho-2; 2MASS; WISE
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The orbit and mass table (M2 2.90 Msun, flux ratio 0.002) are Gaia DPAC results in DR4 (Arenou et al. 2026). The Hipparcos-Gaia proper-motion anomaly catalogues (Kervella et al. 2019; Brandt 2021) flagged the star as a binary; MacConnell (1981) and Kohoutek & Wehmeyer (1999) list it with H-alpha emission. Refit, host mass, light and blending tests by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Gaia DR4 nss_two_body_orbit and mass table (DPAC; Arenou et al. 2026)
  - SIMBAD (CfA and IDIA mirrors, 2026-12-13): 13 references, catalogues only
  - arXiv searches for HD 178774, HIP 94139 and the Gaia identifier; full texts of the DR4 content, astrometric-binary and black-hole papers
  result: 'The orbit and a heavy, faint companion are in the Gaia DR4 catalogue. No study reporting an orbit outside the Gaia catalogue papers was found. This entry is an independent analysis of the published DR4 orbit.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25163858 (2026-12-13).
---

## Evidence
- Joint fit of 70 DR4 astrometric transits and 38 RVS velocities with a and K independent: K = 13.93 ± 0.85 km/s, K_dark = 14.04 ± 0.31 km/s (corrected parallax), K/K_dark = 0.99 ± 0.06; stable across transit-combination choices and drop-one-velocity tests.
- Photocentre orbit with the host-mass posterior: dark-companion mass 2.65 (+0.18/−0.16) Msun, a lower limit for any companion light on the B-star branch (2.5th percentile 2.34).
- Epoch RVS spectra: no antiphase line-profile changes detected; a blended B6–7 dwarf is disfavoured at 3.0–5.2σ with lines like the host's and at only 1.6–3.4σ with lines 30–50% weaker (injection-recovery and permutation nulls on the real spectra).

## Measured
- P 1244.5 ± 4.8 d, e 0.070 ± 0.020, i 104.3 ± 0.5°, a0 2.637 ± 0.029 mas, f(M) 0.38 ± 0.07 Msun (inclination-corrected).
- Host: Teff 11700 ± 1000 K, log L 3.00 ± 0.17, M1 4.3 (+0.5/−0.4) Msun (SED + rotating tracks; extinction law and bands dominate the error).

## Inferred
- If the velocities trace the B star: M2 2.62 (+0.27/−0.25) Msun, light < 4.6% of G (95%); P(M2 > 2.35) = 0.86 (0.99 with K ≥ K_dark imposed).
- A single unblended main-sequence companion is disfavoured (2.5–5.3σ across the host-mass range, approximate); a weak-lined blended B dwarf remains possible; a hot stripped helium star is excluded at the median mass for our extinction.

## Confidence
The orbit and the mass limit are measurements; the nature of the companion is not established. The light and single-star tests assume the velocities trace the B star or that a companion's lines resemble the host's. AI agreement is not independent confirmation.

## Left out
The Hipparcos-Gaia anomaly is not forward-modelled from the orbit; LAMOST and other optical spectra were not checked; no IUE/HST/FUSE spectrum exists in MAST.

## Open questions
- Multi-epoch high-resolution spectra: twin ~1.3 Msun dwarfs (1.3% of G, 4% at Ks) and a blended B6–7 dwarf with weak lines.
- A far-ultraviolet spectrum (He II 1640 Å) and the extinction curve, the main systematic on the host mass.
- Next periastron near 2027.4.

## Reproduce
Full method, numbers and code list in the Zenodo record: https://doi.org/10.5281/zenodo.25163858.

## Corrections
