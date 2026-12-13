---
id: roman-bulge-microlensing-claims-recheck
name: Rechecking microlensing claims in Roman bulge images
batch_count: 15
short_description: 'Refits of 14 Roman bulge brightenings and one LMC pulse; most Einstein times stay open and none requires a heavy lens'
subtitle: Independent refit of the published photometry of three Skydex reports (pmcao; Anna Cao, Alex Cao) · Roman WFI program 1054 bulge + LMC time series
claim: 'Refitting the published photometry of the microlensing candidates in the first public Roman images of the Galactic bulge, with one blend fraction shared by all filters and without the points the discoverers derived through a colour relation, 13 of the 14 bulge stars admit an Einstein time of 100 d at Delta chi2 <= 4. The exception, Roman J174700.75-285411.4, excludes it without parallax with a shared blend at every published estimate of its pre-event brightness, which was transferred from ground-based surveys (Delta chi2 = 11.8 to 4.1), and still at the adopted level with a parallax as small as a black hole''s (|piE| <= 0.1, Delta chi2 = 5.4); a blend per filter at the faintest estimate, or a large parallax (|piE| >~ 0.5, a nearby low-mass lens), admits it. There the independent fit gives tE = 18.9 d (17.2-20.9 d) without blending, reproducing the discoverers'', and tE <= 63 d with a shared blend or <= 70 d with a blend per filter; at the faintest published pre-event level the limits are 98 and 189 d. The second lead, Roman J175114.97-290014.5, was brightest in the last public image: unblended it fits tE = 12.9 d (8.5-30.0 d), but a blend allows up to 337 d (shared) or 402 d (per filter) with the discoverers'' date-to-date error term, and 50 d without it. For the hour-long pulse of Roman J052226.92-692032.8 in the LMC field, self-lensing on a circular orbit, with the published finite-source crossing time, needs a 0.32-0.78 Msun companion, in the white-dwarf range; a neutron star or a 3 Msun black hole would need an eccentric orbit (e >~ 0.70 and >~ 0.93), and a 10 Msun black hole would be inside the star at periastron. No object here requires a heavy lens. In a noiseless simulation, one 2027 image of Roman J175114.97-290014.5 excludes 100 d at Delta chi2 ~ 10 if the event was short, but cannot by itself confirm a long one. Paper and code: doi:10.5281/zenodo.25166318.'
claim_type: audit of candidates found by others (refit of published photometry)
kind: microlensing-candidates-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 266.753121
  dec_deg: -28.903165
identifiers:
- Roman J174700.75-285411.4 (Skydex roman-j174700-285411-microlensing-candidate)
- Roman J175114.97-290014.5 and twelve companion bulge stars (Skydex roman-j175114-290014-bulge-brightening-candidates)
- Roman J052226.92-692032.8 (Skydex roman-j052226-692032-hour-long-brightening)
- doi:10.5281/zenodo.25166318
images:
  figure: findings/assets/roman-bulge-microlensing-claims-recheck/figure.webp
  figure_caption: '(a), (b) Published Roman photometry of the two best-sampled events as flux over the fitted pre-event level, all filters on one scale; open circle: the 2010-2019 VVV level in F213. Solid: best point-lens curve without blending; dashed: best curve with tE = 100 d and a free shared blend, with its Delta chi2 above the best blended fit. (c) Delta chi2 against Einstein time without blending (solid), with one blend fraction for all filters (dashed) and with a blend fraction per filter (dotted). Roman J174700.75-285411.4 (blue) is confined to short times under all three blend models at the adopted pre-event level, without parallax; Roman J175114.97-290014.5 (orange) is open to long times as soon as any blend is allowed.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Roman J174700.75-285411.4
  value: tE = 18.9 d (17.2-20.9) unblended; <= 63 d shared blend, <= 70 d blend per filter
  dim: 100 d costs Delta chi2 = 7.3 and 5.7 at the adopted pre-event level; limits 98 and 189 d at the faintest published level; a large parallax reopens long times
- label: Roman J175114.97-290014.5
  value: tE = 12.9 d (8.5-30.0) unblended; up to 337 d (shared blend) or 402 d (per filter)
  dim: 50 d without the discoverers' date-to-date error term; brightest in the last public image
- label: Other twelve bulge stars
  value: 100 d allowed for 11 of 12 with a shared blend (all 12 without the derived October 12 points)
  dim: Delta chi2 <= 4
- label: Roman J052226.92-692032.8 (LMC pulse)
  value: circular self-lensing needs a 0.32-0.78 Msun companion (white-dwarf range)
  dim: neutron star or 3 Msun black hole need e >~ 0.70 / 0.93; a 10 Msun black hole would be inside the star at periastron
- label: Heavy lenses
  value: none required
  dim: one 2027 image of Roman J175114.97-290014.5 can exclude 100 d if the event was short
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Photometry tables published with the three Skydex entries (public repository at one fixed commit; listed in the paper appendix), VVV/VIRAC2 and UKIDSS pre-event levels as published, OGLE 2026 alert list. Code: roman_bulge_lens_claims_code.zip at doi:10.5281/zenodo.25166318.'
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope (WFI commissioning program 1054, public images); VVV (VIRAC2); UKIDSS
  measured_by: 'Roman photometry: pmcao, Anna Cao and Alex Cao. Refits: Varun Mathur (analysis with Claude via Claude Code)'
  found_by: 'Roman J174700.75-285411.4 and Roman J052226.92-692032.8: Skydex user pmcao; Roman J175114.97-290014.5 and its twelve companions: pmcao, Anna Cao and Alex Cao. Finite-source fit and lensing-rate check of the LMC pulse: Skydex user uniquehuman. Latent-image and moving-object follow-ups: pmcao et al.'
data:
  survey: Roman WFI public commissioning data (as published by the discoverers)
  release: Roman program 1054 (2026 September 15 - October 20)
  usage_rules: Public data; photometry used only as published in the Skydex entries
known_check:
  date: '2026-12-13'
  sources:
  - Skydex roman-j174700-285411-microlensing-candidate, roman-j175114-290014-bulge-brightening-candidates, roman-j052226-692032-hour-long-brightening and their follow-ups (latent-image check, second-search moving-object test, lensing-rate check)
  - arXiv titles and abstracts (2026-12-13)
  result: 'No paper on these objects was found. The candidates and their photometry are the discoverers''; the discoverers call microlensing plausible, not established for the first and favoured but unproven for the lead of the second, and leave the third undecided. This entry is an independent refit of their published measurements, not new photometry.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25166318 (2026-12-13).
---

## Caveats (from the paper)
- With two to five dates per star, alternatives to lensing are not excluded by shape; the paper does not claim that any of the fourteen bulge stars is a lensing event.
- Ranges are profile-likelihood ranges at Delta chi2 <= 4 (descriptive, not posteriors) and depend on the floor set on the blend fraction where they are open.
- In a noiseless simulation, one 2027 image of Roman J175114.97-290014.5 excludes 100 d at Delta chi2 ~ 10 if the event was short, but cannot by itself confirm a long one.
