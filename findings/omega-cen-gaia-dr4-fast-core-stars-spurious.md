---
id: omega-cen-gaia-dr4-fast-core-stars-spurious
name: Gaia DR4's fast stars near Omega Centauri's core are spurious
batch_count: 6
short_description: 'Six Gaia DR4 stars that seem to escape Omega Centauri''s core have spurious speeds; DR4 cannot test its black hole'
subtitle: ω Cen (NGC 5139) · six source-environment (SEA) solutions within 20 arcsec · checked against crowded-field and AGIS solutions of the same stars · nine cluster cores
claim: 'Taken at face value, Gaia DR4 lists six stars within 20 arcsec (0.53 pc) of the centre of omega Centauri that move faster than the central escape speed of 62 km/s at 6 to 148 sigma (94-449 km/s, errors 2.5-4.9 km/s). None of the six is evidence for a fast-moving cluster star: their fast speeds are spurious, coming from astrometric fits that fail checks against other DR4 data or, for one star, possibly from a foreground star placed at the cluster distance. As bound members they would need central black holes of 1.1e5 to 8.2e6 Msun (lower limits), far above the HST result of Haberle et al. (2024b). All six proper motions come from DR4''s source-environment (SEA) pipeline; DPAC already flags four (S2, S4, S5, S6) as unreliable_astrometry. For the other two, DR4''s crowded-field solutions of the same stars give ordinary speeds (both 38 km/s) and the flagged AGIS solutions are also slow; with errors inflated until AGIS and crowded-field agree, S1''s SEA motion still differs at 3.5 sigma and S3 is no longer formally fast. The flagged four are SEA detections 0.5-1.0 arcsec from a brighter star with parallaxes 8.6-146 sigma from the cluster''s. DR4 has no precise proper motion inside 3 arcsec, where the HST fast stars lie, so it neither confirms nor contradicts the black hole in omega Cen; across nine cluster cores DR4 offers at most 4 precise stars inside 3 arcsec of any centre. Paper and code: doi:10.5281/zenodo.25166083.'
claim_type: audit of catalogue values (spurious Gaia DR4 proper motions)
kind: spurious-astrometry-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 201.696991
  dec_deg: -47.479473
identifiers:
- omega Centauri = NGC 5139 (centre above, Baumgardt & Vasiliev 2021)
- S1 = Gaia DR4 6083701813403594496
- S2 = Gaia DR4 6083701774702560009
- S3 = Gaia DR4 6083701779043865984
- S4 = Gaia DR4 6083701779000989187
- S5 = Gaia DR4 6083701779001009285
- S6 = Gaia DR4 6083701779001009289
- doi:10.5281/zenodo.25166083
images:
  figure: findings/assets/omega-cen-gaia-dr4-fast-core-stars-spurious/figure.webp
  figure_caption: '(a) Plane-of-sky speed relative to omega Cen against distance from the centre for the 57 Gaia DR4 stars within 20 arcsec with precise proper motions. Orange diamonds: the six stars that formally exceed the central escape speed (dashed) at > 3 sigma, all source-environment (SEA) solutions. Grey: the central 3 arcsec where the HST fast stars of Haberle et al. (2024b) lie; DR4 has no precise star there. (b) For the same six stars, the speeds from the other DR4 solutions of the same star (crowded field, and AGIS, which DPAC flags as unreliable) where they exist, the crowded-field detection 14 mas from S4, and the offset of the SEA parallax from the cluster''s.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Formally fast stars
  value: 6 of 57 precise stars within 20 arcsec; 94-449 km/s against a 62 km/s escape speed
  dim: all six are SEA solutions; none of the 32 precise AGIS and crowded-field stars is significantly faster than escape (fastest 68 +- 7 km/s)
- label: S1 and S3 (flag field empty)
  value: crowded-field solutions of the same stars give 38 km/s each
  dim: SEA 106 and 94 km/s; flagged AGIS solutions also slow (26 and 18 km/s); with inflated errors S1 still differs at 3.5 sigma, S3 not formally fast
- label: S2, S4, S5, S6 (DPAC-flagged)
  value: SEA-only detections 0.5-1.0 arcsec from brighter stars; parallaxes 8.6-146 sigma from the cluster's 0.184 mas
  dim: two parallaxes negative at > 100 sigma; a crowded-field detection 14 mas from S4 moves at 88 +- 41 km/s
- label: Implied central masses
  value: 1.1e5 to 8.2e6 Msun (conditional lower limits)
  dim: far above the HST result (lower limit 8,200 Msun; N-body 39,000-47,000 Msun; above 50,000 Msun excluded)
- label: Black hole test
  value: DR4 neither confirms nor contradicts the omega Cen black hole
  dim: no precise DR4 proper motion inside 3 arcsec; at most 4 precise stars inside 3 arcsec of any of nine cluster centres
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 gaia_source, all_source_astrometry, crowded_field_source, gaia_source_environment and all_source_match rows within 20 arcsec of nine globular-cluster centres (ESA archive); globular-cluster parameters of Baumgardt & Hilker 2018, Vasiliev & Baumgardt 2021, Baumgardt & Vasiliev 2021. Code and retrieved DR4 rows: omega_cen_fast_stars_spurious_code.zip at doi:10.5281/zenodo.25166083.'
credit:
  observed_by: ESA Gaia (DPAC); HST (Haberle et al. 2024b)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The fast HST stars and the intermediate-mass black hole result in omega Cen: Haberle et al. 2024b. The six DR4 speeds are catalogue values (Gaia Collaboration 2026); DPAC itself flags four of them as unreliable_astrometry. Cluster parameters: H. Baumgardt and collaborators. Cross-pipeline checks: Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Haberle et al. 2024b (HST fast stars and black hole limits); Noyola et al. 2008; Anderson & van der Marel 2010; van der Marel & Anderson 2010; Zocchi et al. 2017; Baumgardt et al. 2019
  - Gaia DR4 unreliable_astrometry flags and all_source_match links (DPAC)
  - Skydex findings list (no entry on omega Cen or these six stars)
  result: 'No earlier claim that these DR4 stars are fast cluster members was found; this entry checks the catalogue values and finds them spurious.'
---
