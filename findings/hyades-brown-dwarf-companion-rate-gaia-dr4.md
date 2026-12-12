---
id: hyades-brown-dwarf-companion-rate-gaia-dr4
name: Brown-dwarf companions are rare in the 650-Myr-old Hyades (Gaia DR4 census)
batch_count: 35
short_description: About 1 Hyades star in 115 has a close brown-dwarf companion; low mass ratios are at least 2x rarer
subtitle: Gaia DR4 nss_acceleration_astro + nss_two_body_orbit + epoch astrometry · 1344 Hyades members · P = 1-20 yr
claim: 'To our knowledge the first brown-dwarf companion rate measured with Gaia DR4 for any star cluster: 0.86% (16-84%: 0.57-1.21%) of Hyades members (650 Myr) host a 13-80 Jupiter-mass companion at P = 1-20 yr, against 4.2% for stellar companions. Per dex of mass ratio, companions at q = 0.01-0.1 are rarer than at q = 0.1-0.3 by a median 5.7x with no population prior (13.9x with the default prior) and by at least 2x at 95% confidence in all 37 all-host, regional, unvetted and FGK variants: a deficit on the stellar side of the brown-dwarf desert is in place at 650 Myr. It is carried by the FGK hosts; for M dwarfs alone no deficit is detected. The 35 vetted substellar candidates are DR4 solutions, not confirmed companions.'
claim_type: new measurement (population occurrence rate) with a candidate list
kind: substellar-companion-census
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-12'
coords: { ra_deg: 66.75, dec_deg: 15.87 }
viewer: figure
identifiers:
- Hyades (Melotte 25)
- Gaia DR4 nss_acceleration_astro, nss_two_body_orbit, epoch astrometry
- doi:10.5281/zenodo.25126197
images:
  figure: findings/assets/hyades-brown-dwarf-companion-rate-gaia-dr4/figure.webp
  figure_caption: 'Companions per Hyades member per dex of mass ratio at P = 1-20 yr from Gaia DR4, for three population-prior treatments (blue: default, 16-84%). Grey band: the field desert floor at q = 1.8-3.2% (Thompson et al. 2026). Companions at q = 0.1-0.3 outnumber those at q = 0.01-0.1 by 14x per dex for the default prior (5.7x with no prior), 4-24x over 37 variants, and by more than 2.1x at 95% confidence in every one of them.'
summary_rows:
- label: brown dwarfs, 13-80 MJup, P 1-20 yr
  value: 0.86% (0.57-1.21%) of members
  dim: about 1 star in 115; 0.92% with no population prior, 0.59% with a host-independent prior (biased for the lowest-mass hosts); 0.48-1.10% over 18 variants
- label: by host and region
  value: hosts >= 0.15 Msun 0.53% (FGK 0.51%); hosts < 0.15 Msun 2.3%; inside 30 pc 1.19%
  dim: 72% of members are M dwarfs; 3.9 of the 9.1 weighted brown dwarfs orbit 0.08-0.12 Msun hosts; 4.9 orbit hosts fainter than G = 16
- label: stellar companions, same periods
  value: 4.22% (3.61-4.94%)
  dim: brown-dwarf-to-star ratio 0.20 (0.13-0.30)
- label: mass-ratio contrast
  value: 5.7x (no prior) to 13.9x (default) per dex
  dim: q 0.1-0.3 over q 0.01-0.1; 5th percentile >= 2.1 in all 37 fixed-bin variants (2.0 with shifted bins or flat priors); P(contrast <= 1) <= 0.1%; M dwarfs alone not significant
- label: census
  value: 1344 members (1131 effective), 151 counted DR4 solutions
  dim: 46 lean substellar, 35 pass vetting (light budget, duplicity, neighbours, release history, RV membership)
- label: known answers
  value: HD 30246 b and Gaia-7 recovered; HIP 21152 acceleration points towards its imaged brown dwarf
  dim: HD 30246 b raised from 34 MJup (DR3) to 49 MJup; HD 30355 B classified as a star
- label: per-star literature
  value: 18 of 35 candidates with no pre-DR4 companion report
  dim: 4 of the 18 are DPAC DR4 exoplanet candidates (3 gold, masses reproduced); first substellar mass for 4 more
- label: main caveat
  value: absolute rates may be low by up to 1.7x
  dim: stellar-class detections reach 0.59 of a field-like prediction (0.79 in the core, 0.42 in the corona, 0.50 in the tails)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 gaia_source, nss_acceleration_astro, nss_two_body_orbit, nss_multiple_orbits, gaia_exoplanet_candidates and epoch astrometry; Gaia DR2/DR3; Roeser et al. 2019 tail members; SIMBAD, WDS, HGCA, NASA Exoplanet Archive for the literature check. Full method, tables and per-variant rates: doi:10.5281/zenodo.25126197.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Census, occurrence rates and candidate list by Varun Mathur. Prior work credited: HD 30246 b (Diaz et al. 2012); HIP 21152 B (Bonavita et al. 2022; Kuzuhara et al. 2022; Franson et al. 2023); Gaia-7 and the DR4 exoplanet candidates HD 285837, TYC 700-935-1, TYC 1240-572-1, 2MASS J0436+1151 and 2MASS J0355+1439 (Gaia DPAC, Sahlmann et al. 2026); 2MASS J04422788+0043376 as a DR3 brown-dwarf candidate (Stevenson et al. 2023); earlier Hyades limits by Guenther et al. (2005) and Paulson et al. (2004); the split of solar-type Hyades companions into q > 0.05 and q < 0.02 groups from Gaia DR3 by Gratton et al. (2025); Hyades binary statistics by Torres et al. (2026); the field desert in mass ratio by Thompson et al. (2026). Two candidates were published earlier by the same author (Zenodo 10.5281/zenodo.25104206 and 10.5281/zenodo.25104215) and are used here as known answers.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-12'
  sources:
  - 'arXiv API, titles and abstracts, 2026-12-12: "brown dwarf" + "Gaia DR4" + cluster/Hyades/Praesepe/Pleiades (1 result, unrelated); "brown dwarf desert" + open cluster (3, none a rate); Hyades + "Gaia DR4" (2); occurrence + "brown dwarf" + "Data Release 4" (0); "substellar companions" + Hyades (6, discovery and earlier search papers). Zenodo keyword search the same day: no such rate (one preregistered Gaia DR4 test for dark companions of cluster members, not read). ADS full text was not searched.'
  - 'Full-text search of Gratton et al. 2025 (A&A 694, A175), Boffin 2026 (arXiv:2608.02814) and Torres et al. 2026 (ApJS 283, 81) for a brown-dwarf companion rate: none.'
  - 'SIMBAD bibliographies and object hierarchy, NASA Exoplanet Archive, Gaia DR3 NSS and binary_masses, WDS, HGCA (Brandt 2021), Kervella et al. 2022 for all 35 candidates (2026-12-12; failed queries re-run on a working mirror, query paths checked on a known object); Gaia DR4 gaia_exoplanet_candidates and the DPAC validation table.'
  - 'Guenther et al. 2005 (A&A 442, 1031; Hyades RV + AO, <~2% brown dwarfs within 8 au); Gaia Collaboration, Segransan et al. 2026 (arXiv:2612.06171; DR4 field brown-dwarf desert, no occurrence rate); Thompson et al. 2026 (arXiv:2611.12881; field mass-ratio desert).'
  result: 'No brown-dwarf companion rate measured with Gaia DR4 for any star cluster was found, and no completeness-corrected brown-dwarf companion rate for the Hyades. Of the 35 vetted candidates, 18 have no pre-DR4 companion report in these services (4 of them are DPAC DR4 exoplanet candidates), 4 had a known substellar companion (HD 30246 b, HIP 21152 B, Gaia-7, 2MASS J04422788+0043376), 3 had Gaia DR3 solutions without a substellar mass, 8 had other indications or an unchecked index entry (HD 283066: tables of Griffin 2012 and Gratton et al. 2025 not checked), and 2 are the author''s earlier Zenodo notes. Not cross-matched star by star: the DPAC brown-dwarf sample table of Segransan et al. 2026 and the companion tables of Gratton et al. 2025, so no first-detection claim is made for individual stars.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25126197 (2026-12-12).
---

## Evidence
- Membership: own 3D convergent-point selection plus the Roeser et al. (2019) tidal tails; per-star probabilities updated with Gaia RVs and the CMD (sum 1131).
- Companion posteriors: orbits from the published DR4 covariance; accelerations from a forward model of the DR4 release fit on each star's scanning-law transits (self-consistency coverage test: 68% intervals hold the true mass 68% of the time).
- Light budget on the narrow cluster sequence removes twin binaries (e.g. Melotte 25 VR 6, HD 286770); image duplicity and resolved-neighbour tests remove a partially resolved pair (LP 247-13) and the mutually accelerating pair BD+25 522A/B; Gaia RVs remove eight field stars.
- Raw DR4 epoch refits with the 2018-12-03 refocus step: no counted orbit is an artefact; six threshold-level accelerations drop below the DR4 threshold and are down-weighted.
- Null tests on single-star control epoch sets (G = 11-16); injection into 249 real epoch sets agrees with the efficiency model to 0.03 for 13-80 MJup at 2-20 yr.
- Positive controls: HD 30246 b (49 MJup, P(BD) = 1.00), Gaia-7 (4.3 MJup), HD 30355 B (star, P = 1.00); the DR4 acceleration of HIP 21152 points at position angle 218 (209-227) deg, consistent with the imaged brown dwarf (215-218 deg).

## Measured
- Brown dwarfs 13-80 MJup, P 1-20 yr: 0.86% (0.57-1.21%), 9.1 weighted companions, with a host-aware population prior; 0.92% with none; 0.59% with a host-independent prior; 0.77% at significance >= 10.
- FGK hosts 0.51% (0.17-1.07%, one weighted companion); M dwarfs 1.06% (0.69-1.55%); hosts >= 0.15 Msun 0.53% (0.29-0.85%); hosts < 0.15 Msun 2.29% (1.20-3.73%); hosts brighter than G = 16 0.52%; core + corona 1.19% (0.78-1.68%).
- Stellar companions 80-1500 MJup, P 1-20 yr: 4.22% (3.61-4.94%); FGK hosts 9.0%, M dwarfs 3.2%.
- Mass-ratio contrast, q 0.1-0.3 over 0.01-0.1 per dex (P 1-20 yr): 5.7 (no prior), 9.5, 13.9 (default); smallest 5th percentile 2.1 over 37 fixed-bin variants; FGK 10.3-17.6 (5th percentile >= 2.9); M dwarfs alone 2.6-4.6 (5th percentile 0.7-1.0, not significant).
- Giant planets 1-13 MJup: 1.3% at all significances but 0.55% at significance >= 10 (threshold-dependent; no conclusion drawn).

## Inferred
- A deficit like the stellar side of the field brown-dwarf desert is already present at 650 Myr in a cluster whose encounters cannot disrupt these hard (a < 15 au) companions; this is what a primordial desert predicts but does not prove it.
- The planet-side wall, the M-dwarf mass-ratio function and the depth relative to the field are not constrained.

## Open questions
- Stellar-class detections reach only 0.59 of a field-like prediction: efficiency, mass segregation, kinematic selection or DR4 validation cuts?
- The companion light model is dark below 0.075 Msun; for 0.08-0.12 Msun hosts companion masses above ~55 MJup are biased low, so part of their weighted brown dwarfs may be very-low-mass stars.
- Five M dwarfs are brown-dwarf hosts on the cluster sequence but have a DPAC field-based dark probability below 0.25: imaging or spectroscopy decides.
- An RV survey of the ~335 FGK members (5-10 m/s, 3-5 yr) would test the FGK deficit independently of Gaia; Gaia DR5 (10.5 yr) will test the planet side.
