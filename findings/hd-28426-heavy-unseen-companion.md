---
id: hd-28426-heavy-unseen-companion
name: HD 28426 hides an unseen companion of about 1.8 solar masses
short_description: A 32-year joint orbit of Gaia DR4 and Griffin's velocities weighs the dark companion of HD 28426 at 1.78 Msun
subtitle: Gaia DR4 epoch astrometry + RVS + Griffin (2006) velocities + Hipparcos · P = 11.15 yr · companion < 2.5% of the G light
claim: 'One Keplerian orbit fitted to 127 Gaia DR4 transits, 40 Gaia RVS velocities and the 13 velocities with which Griffin (2006) discovered the binary gives P = 11.15 +- 0.02 yr, i = 67.8 deg and an inclination-corrected mass function of 0.536 Msun. With the asteroseismic giant mass (1.44 +- 0.19 Msun) the companion is 1.78 (+0.11/-0.12) Msun, above 1.41 Msun at 3 sigma and 1.5 Msun at 98.9%. The giant mass is the main limitation (floor 1.32-1.50 Msun across host choices). It gives < 2.5% of the G light, so a single main-sequence star is excluded; a neutron star or a close pair is favoured. Paper and code: doi:10.5281/zenodo.25165348.'
claim_type: measurement (joint orbit fit)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 67.013291
  dec_deg: -25.992250
identifiers:
- HD 28426
- HIP 20846
- Gaia DR4 4892933366168367872
- doi:10.5281/zenodo.25165348
images:
  figure: findings/assets/hd-28426-heavy-unseen-companion/figure.webp
  figure_caption: '(a) Photocentre orbit of HD 28426 from the joint fit, with the arcs observed by Hipparcos and Gaia DR4. (b) Griffin (2006) and Gaia DR4 radial velocities with the joint-fit curve. (c) Companion mass against the mass of the giant: best fit, 1 and 3 sigma bands with the photocentre ratio free, and the 3 sigma floor for any companion light (dashed); grey bands: the asteroseismic giant mass.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Companion mass
  value: 1.78 (+0.11/-0.12) Msun; > 1.41 Msun at 3 sigma; 1.5 Msun at 98.9% (2.3 sigma)
  dim: host 1.44 +- 0.19 Msun (TESS nu_max, Hon et al. 2021); 3 sigma floor 1.32-1.50 Msun across host choices
- label: Orbit
  value: P = 4072 +- 7 d, e = 0.216, i = 67.8 +- 0.4 deg; mass function / sin^3 i = 0.536 Msun (no parallax needed)
  dim: period 36x more precise than the Gaia DR4 orbit, 9x more than Griffin's
- label: Light
  value: companion < 2.5% of the G-band light (3 sigma; about 3% with visit-averaged velocities)
  dim: single main-sequence star excluded; neutron star or close pair favoured, as Griffin proposed
reproduce:
  command: 'see code/README.md in the code archive (./run_py.sh code/fetch_data.py ... cd paper && ./build.sh)'
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS velocities; Griffin (2006) velocities (SBX); Hipparcos intermediate data; Brandt (2021) HGCA; Hon et al. (2021). Code and inputs: code zip at doi:10.5281/zenodo.25165348.'
credit:
  observed_by: ESA Gaia (DPAC); R. F. Griffin (1987-2000 velocities); ESA Hipparcos; TESS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'R. F. Griffin (2006) found the orbit and the large mass function; Gaia DR4 (DPAC) published the orbit and a 1.74 Msun companion mass; S. Russell (AS-028, Zenodo, not refereed) listed the star.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Griffin 2006, MNRAS 371, 1159 (orbit and mass function)
  - Gaia DR4 non-single-star tables (orbit, companion mass 1.74 Msun)
  - Russell AS-028, doi:10.5281/zenodo.25017468 (listing)
  - arXiv full-text query for "HD 28426" and "HIP 20846" (2026-12-13); no other study found
---
