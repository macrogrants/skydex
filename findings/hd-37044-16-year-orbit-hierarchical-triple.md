---
id: hd-37044-16-year-orbit-hierarchical-triple
name: The 16-year orbit of HD 37044, unsolved since 2006
short_description: 'A K giant''s 16-year orbit, open since 2006, gives a ~2 Msun companion too faint for one star; likely a triple'
subtitle: HD 37044 = HIP 26152 = Gaia DR4 2909176963869265536 · K0 III, G = 8.91, 460 pc · CORAVEL 1987-1997 + Gaia DR4 epoch astrometry and velocities + Hipparcos-Gaia proper motions
claim: 'HD 37044, a ninth-magnitude K giant, has a companion of 2.05-2.29 Msun, about its own mass, that supplies only about 5% of the G-band light. Its photocentre orbit rules out a dark companion and its light is far below that of one main-sequence star of its mass, so the companion is most likely an unresolved stellar subsystem and the system a hierarchical triple. Griffin (2006) could not derive an orbit from the 1987-1997 CORAVEL velocities of Griffin & Cornell (2006). A joint fit of these with the Gaia DR4 epoch astrometry and velocities and the Hipparcos-Gaia proper motions gives P = 5888 +- 32 d (16.12 yr; 16.27 yr with separate CORAVEL zero points), e = 0.222 +- 0.006, i = 60.3 +- 0.3 deg and K = 8.63 +- 0.10 km/s, with one competitive period between 3 and 80 yr. The photocentre orbit is 0.904 +- 0.012 times the giant''s, so the companion supplies 4.7 +- 0.7% of the light (3.4% with no parallax zero-point correction); a dark companion is rejected with Delta chi^2 = 54 (27). Two dwarfs of about one solar mass match the light if the giant''s mass is near 1.86 Msun (Gaia FLAME: 1.89); at the asteroseismic mass of 2.36 +- 0.24 Msun they are 1.5 sigma too bright, and a dwarf with a massive white dwarf also fits. The components are 14 mas apart in 2027. Paper and code: doi:10.5281/zenodo.25166424.'
claim_type: orbit and mass measurement (joint astrometric + spectroscopic fit)
kind: hierarchical-triple-orbit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 83.63250
  dec_deg: -25.54725
identifiers:
- HD 37044
- HIP 26152
- Gaia DR4 2909176963869265536
- doi:10.5281/zenodo.25166424
images:
  figure: findings/assets/hd-37044-16-year-orbit-hierarchical-triple/figure.webp
  figure_caption: 'Radial velocities of HD 37044 from CORAVEL (1987-1997; Griffin & Cornell 2006, shifted by the fitted zero-point offset) and Gaia DR4 (2015-2020), with the joint orbit (black). Dashed: the best orbit the Gaia astrometry and velocities alone allow at the DR4 catalogue period; it fits the Gaia data nearly as well (Delta chi^2 = 1.5) and misses the 1987-1997 velocities.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Orbit
  value: P = 5888 +- 32 d (16.12 yr), e = 0.222 +- 0.006, i = 60.3 +- 0.3 deg, K = 8.63 +- 0.10 km/s
  dim: 104 Gaia DR4 transits, 32 Gaia and 13 CORAVEL velocities, Hipparcos-Gaia proper motions; 15.94-16.27 yr over data-set variants; DR4 catalogue 7748 +- 5740 d (OrbitalPoorlyConstrained)
- label: Companion mass
  value: 2.29 +- 0.12 Msun (asteroseismic giant mass 2.36 +- 0.24); 2.05 +- 0.04 Msun (FLAME giant mass 1.89)
  dim: mass function 0.363 +- 0.013 Msun
- label: Light
  value: companion supplies 4.7 +- 0.7% of the G light; dark companion rejected at Delta chi^2 = 54 (27)
  dim: photocentre orbit 0.904 +- 0.012 times the giant's; a single dwarf of that mass would give about 37-42%
- label: Interpretation
  value: most likely a hierarchical triple (two ~1 Msun dwarfs, or a dwarf with a massive white dwarf)
  dim: the dwarf pair fits at the FLAME mass and is 1.5 sigma too bright at the asteroseismic mass; components 14 mas apart in 2027
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and velocities of source 2909176963869265536 (Bhumi mirror of the Gaia archive); CORAVEL velocities of Griffin & Cornell (2006, Table 4); Brandt (2021) Hipparcos-Gaia proper motions and Hon et al. (2021) asteroseismic values (VizieR); Hipparcos intermediate astrometric data; Gaia DR3 flags. Code: hd37044_16yr_orbit_code.zip at doi:10.5281/zenodo.25166424.'
credit:
  observed_by: ESA Gaia (DPAC); R. F. Griffin and A. P. Cornell (CORAVEL, ESO and OHP); ESA Hipparcos; TESS (asteroseismology by Hon et al. 2021)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Spectroscopic binary flagged, and an orbit sought, by Griffin & Cornell (2006) and Griffin (2006). Acceleration in Hipparcos-Gaia proper motions: Kervella et al. (2019, 2022), Brandt (2021). Poorly constrained two-body solution: Gaia DR4 (Arenou et al. 2026). Joint orbit, companion mass and light: Varun Mathur.'
data:
  survey: Gaia DR4 + CORAVEL + Hipparcos
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Griffin & Cornell 2006; Griffin 2006 (data inadequate for an orbit; conjectured P ~ 4500 d, e ~ 0.5)
  - Gaia DR4 nss_two_body_orbit (OrbitalPoorlyConstrained, 7748 +- 5740 d) and TrendSB1; Shahaf et al. 2026 DR4 triage catalogue (no primary mass)
  - SIMBAD (16 references, catalogues apart from Griffin's two papers); arXiv searches for HD 37044 and HIP 26152 (2026-12-13)
  result: 'No well-constrained orbit has been published. The DR4 catalogue period agrees with this orbit at 0.3 sigma; the joint fit removes its uncertainty.'
---
