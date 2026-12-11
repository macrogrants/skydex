---
id: hd165353-nearest-neutron-star-candidate
name: HD 165353
short_description: Nearest known neutron-star candidate in a binary, 250 light-years away
subtitle: Sun-like star + unseen 1.40 solar-mass companion · 9.8-yr orbit · 77 pc · Gaia DR4 raw epochs + RVS
claim: 'HD 165353 hosts the nearest known neutron-star candidate in a binary: Gaia DR4 raw-epoch astrometry plus RVS velocities give an unseen companion of 1.40 [1.36, 1.44] solar masses (>1.256 at 3 sigma) on a 9.8-yr orbit at 77 pc, dark to <1.9% of the G-band light without any stellar model; P(NS) = 0.79 if the host has near-solar metallicity (0.47 if metal-poor).'
claim_type: new candidate classification
kind: neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 272.03709
  dec_deg: -48.85579
  epoch_mjd: 57388.0
identifiers:
- HD 165353
- Gaia DR4 6706374111666408960
- TYC 8365-476-1
- 2MASS J18080879-4851187
- TIC 365019343
- doi:10.5281/zenodo.25082242
images:
  figure: findings/assets/hd165353-nearest-neutron-star-candidate/figure.webp
  figure_caption: 'Our neighbourhood seen from above the Milky Way disc: HD 165353 (252 ly) against known nearby neutron stars and the previous nearest candidates, at true distances and directions.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: companion mass
  value: 1.40 [1.36, 1.44] M☉
  dim: '> 1.256 M☉ at 3σ; DR4 catalogue 1.39'
- label: orbit
  value: P = 3584 ± 63 d (9.8 yr) · e = 0.52
  dim: i = 122.6° · f(M) = 0.540 ± 0.009 M☉
- label: distance
  value: 77 pc (252 ly)
  dim: nearer than J1527 (~118 pc) and J2354 (128 pc)
- label: darkness
  value: < 1.9% of G-band light (2σ)
  dim: model-free, from spectroscopic vs astrometric orbit; WISE/SPHEREx IR clean
- label: P(neutron star)
  value: 0.79 (near-solar host)
  dim: 0.47 if metal-poor; prior-dominated
- label: decisive test
  value: one high-resolution host spectrum
  dim: RV in 2027 Mar–Apr; next periastron 2035
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epoch velocities and orbit tables (ESA Gaia archive); 2MASS, WISE, SPHEREx, SkyMapper, APASS, TESS, eROSITA, ROSAT, ASKAP/RACS, MWA/GLEAM, Fermi-LAT, ATNF; Tycho-2. Full method and numbers: doi:10.5281/zenodo.25082242.'
credit:
  observed_by: ESA Gaia (DPAC processing); 2MASS, WISE, SPHEREx, SkyMapper, APASS, TESS, eROSITA, ROSAT, ASKAP, MWA, Fermi
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: Orbit catalogued by Gaia DPAC (DR3/DR4); first flagged as a 77-pc neutron-star finalist in Pinho (2026, Zenodo 24962371); listed in Russell (2026). Raw-epoch joint orbit, darkness tests, NS-vs-WD analysis and distance ranking by Varun Mathur.
data:
  survey: Gaia DR4 + multiwavelength archives
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Compilation of 10,445 published Gaia dark-companion entries (23 papers, incl. El-Badry+2024/2026, Shahaf+2023/2024, Andrews+2022, Nelemans+2026)
  - Russell (2026) 7441-row DR4 table; Stahl (2026); Srivastava (2026); Pinho (2026) Zenodo archives
  - Own census of 45,100 Gaia DR4 orbit solutions within 500 pc
  - ATNF pulsar catalogue; SIMBAD
  result: No published candidate with median M2 >= 1.25 Msun is closer; closer dark companions at 39 and 48 pc lie below the maximum white-dwarf mass; the only closer dark orbit of such mass is refuted by its constant RVS velocities. Previously flagged by Pinho (2026) and listed by Russell (2026); this work is the first full analysis.
reported_to: Zenodo preprint doi:10.5281/zenodo.25082242 (2026-12-11).
---

## Evidence
- Joint fit of 88 raw Gaia DR4 astrometric transits and 34 RVS velocities; systematics from injection-recovery; the orbit also matches the 1991.7 Tycho-2 position.
- The spectroscopic and astrometric orbits agree to 2%, which limits any companion without spectral lines to < 1.9% of the G-band light (2σ) without a stellar model.
- Infrared photometry to 5 µm (WISE, SPHEREx), a light-budget test of 1–6 hidden luminous stars, and orbital stability exclude luminous multiples carrying this mass.

## Measured
- P = 3584 ± 63 (stat) ± 127 (sys) d, e = 0.522, i = 122.6°, f(M) = 0.540 ± 0.009 M☉; distance 77 pc.
- Companion mass M2 = 1.40 [1.36, 1.44] M☉ (DR4 catalogue value 1.39); M2 > 1.256 M☉ at 3σ on either host-mass route.

## Inferred
- The companion is a neutron star, an ultramassive white dwarf, or an inner white-dwarf pair. Spectroscopic and HR-diagram host masses give P(M2 > 1.382) = 0.88 and 0.46.
- Census-based P(NS) = 0.79 (0.71–0.88 across placements) if the host has near-solar metallicity; 0.47 if its blue colour reflects lower metallicity. Values are prior-dominated (0.15–0.88 across variants).
- If it is a neutron star, it is nearer than every neutron star with a significant parallax (RX J1856.5−3754 at ~123 pc).

## Confidence
The mass and darkness are measured; the neutron-star vs white-dwarf classification is probabilistic and prior-dependent. A candidate, not a confirmation. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
Blended and multi-peak transits (97 → 88) and 5σ outliers are excluded from the astrometric fit.

## Open questions
- One high-resolution host spectrum fixes [Fe/H] and the host mass branch (it cannot alone decide NS vs WD).
- A radial velocity in 2027 March–April; a far-UV image; VLTI/GRAVITY interferometry. Next periastron: 2035.

## Reproduce
Full method, numbers and references in the Zenodo paper: https://doi.org/10.5281/zenodo.25082242. All inputs are public.

## Corrections
