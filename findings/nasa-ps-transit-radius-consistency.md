---
id: nasa-ps-transit-radius-consistency
name: TOI-4427 b
batch_count: 10
short_description: "Ten inconsistencies between transit ratios and radii across four references in NASA’s Exoplanet Archive"
claim: "Ten published solutions in the Planetary Systems table fail a radius consistency test, including six default rows. Later TESS transits support a discrepancy in both TOI-4427 b and TOI-2049 b."
claim_type: new discovery
kind: Exoplanet catalog audit
uat: ["Exoplanets"]
moving: false
discoverer: "@yaosio"
discovered_date: "2026-12-18"
viewer: data-plot
coords: {ra_deg: 135.0492615, dec_deg: 72.1477473}
identifiers: ["TOI-4427 b", "TIC 207339000", "Gaia DR3 1119137502311125248"]
summary_rows:
  - {label: "Eligible solutions", value: "7,703"}
  - {label: "Default rows flagged by strict test", value: "6"}
viewer_data:
  plot:
    mode: scatter
    x_label: "TOI-4427 b transit number in retained sample"
    y_label: "Local depth (ppm)"
    series:
      - label: "TESS Sector 74"
        points: [[1, 19295.77623207], [2, 20007.41491467]]
      - label: "Published radius ratio squared, uniform disk"
        points: [[1, 11513.29], [2, 11513.29]]
reproduce:
  command: python3 findings/code/nasa-ps-transit-radius-consistency/run.py
  files:
    - path: findings/code/nasa-ps-transit-radius-consistency/run.py
      label: "Catalog screen and photometric controls (numpy, pandas, astropy, requests)"
    - path: findings/code/nasa-ps-transit-radius-consistency/catalog.csv
      label: "All 25 initial flags, including ten with strong=True"
  data_inputs: "NASA Exoplanet Archive TAP ps table, TESS sectors 57, 74, 78 and K2 campaigns 1 and 6 from STScI. Exact URLs in script."
credit:
  observed_by: "NASA TESS and Kepler/K2 teams"
  measured_by: "Original studies cited below. Catalog comparison and aperture light curve checks by @yaosio with Codex."
  found_by: "@yaosio with Codex"
data:
  survey: "NASA Exoplanet Archive, TESS and K2"
  release: "Planetary Systems, 2026-12-18 snapshot"
  usage_rules: "Public NASA Exoplanet Archive and MAST products. Derived measurements only."
known_check:
  date: "2026-12-18"
  sources: ["Skydex", "OpenAlex", "arXiv", "Zenodo", "ExoFOP", "Crossref", "SIMBAD", "NASA Exoplanet Archive"]
  result: "Known planets. No matching audit or erratum located in limited searches by name, identifiers and coordinates. Skydex validator matched the known planet in SIMBAD and NASA. Gaia DR4 exoplanet query timed out. Priority remains uncertain."
reported_to: "not yet"
---

## Plain-language summary

A planet's size divided by its star's size should match the ratio listed for its transit. Ten records disagree even after allowing wide margins, so using different columns can lead to very different predictions for how much light a planet blocks.

## Introduction

The [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) preserves multiple solutions per planet. An exploratory depth screen motivated a check within each published solution, avoiding mixtures of different papers in composite rows.

## Methods

For 7,703 transiting solutions with ADS links and positive, uncensored radii and ratios, I compared the listed ratio k with g = (planet radius in Jupiter units × 71492)/(stellar radius in solar units × 695700). I flagged k/g outside [0.8, 1.25], then required two-sided errors and disagreement even when moving all three values three quoted errors toward agreement. All three HD 209458 b solutions agreed within 0.1%, while shuffling k 1,000 times gave a median 6,332 initial flags versus 25 observed.

## Results

Ten of 7,159 solutions with two-sided errors survived, six of them defaults. The first two cases motivated the screen and share a source, [Guenther et al., Table 4](https://doi.org/10.3847/1538-3881/ae6449), where TOI-4427 b repeats TOI-2578 b's ratio and TOI-2049 b's ratio resembles its radius in Jupiter units.

| Planet | Listed k | g (approx.) | Median depth (ppm) | Shifted phases as deep / 701 |
|---|---:|---:|---:|---:|
| TOI-4427 b | 0.1073 | 0.1349 | 19652 | 0 |
| TOI-2049 b | 1.49 | 0.0477 | 1954 | 0 |
| K2-43 b | 0.04298 | 0.0763 | 5689 | 0 |
| K2-43 c | 0.02319 | 0.0409 | 1472 | 0 |
| K2-198 d | 0.022 | 0.0295 | 1187 | 0 |
| GJ 3929 b | 0.0156 | 0.0312 | 464 | 2 |

The other four are nondefault [Morton et al.](https://doi.org/10.3847/0004-637X/822/2/86) rows for Kepler-444 c through f with k/g below 0.008. Their radii of 69.82–90.81 Earth radii are already present in [Table 6](https://content.cld.iop.org/journals/0004-637X/822/2/86/revision1/apj523473t6_mrt.txt) as K03158.02–05.

## Discussion

TESS sectors 74 and 57 independently support the depth scale implied by the two TOI radii, but Sector 78 missed the predicted 600 ppm threshold for [GJ 3929 b](https://doi.org/10.3847/1538-4357/ac8480). A post hoc Sector 78 check using the [updated ephemeris](https://arxiv.org/abs/2606.07511) gives 748 ppm (0/701), consistent in scale with [Xue et al.](https://arxiv.org/abs/2508.12516) who report k = 0.0318. Reusing K2 observations checks the same data, and all seven ratios in [Hedges et al., Table 1](https://doi.org/10.3847/2041-8213/ab2a74) lie within 6.3% of the planet radius expressed in solar units, suggesting a normalization issue. Local median depths and correlated phase shifts cannot resolve dilution, limb darkening or parameter covariance. Check the original fit samples before adopting any replacement values.
