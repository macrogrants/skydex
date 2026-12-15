---
id: ogle-smc-ecl-04567-deepening-eclipses
name: OGLE-SMC-ECL-04567
short_description: "Both eclipses in this known binary grew deeper over two decades."
claim: "Across 3,038 OGLE I-band observations, the fitted primary eclipse deepened from 0.122 to 0.231 mag and the secondary from 0.113 to 0.194 mag. Independent Gaia measurements support the deeper late profile."
claim_type: recovery
kind: eclipsing binary with changing eclipse depths
moving: false
discoverer: "Logan Jacobs, Tampa Florida"
github: [thelifeoflogn]
discovered_date: "2026-12-14"
viewer: data-plot
coords:
  ra_deg: 15.68853
  dec_deg: -71.70433
  epoch_mjd: null
identifiers: ["OGLE-SMC-ECL-04567", "OGLE-SMC-ECL-4567", "SMC725.23.10794", "SMC114.7.13635", "Gaia DR3 4690580032175017344", "TIC 615447461", "VSX 2661062"]
summary_rows:
  - label: Orbital period
    value: "0.5708799 d"
  - label: Primary depth increase
    value: "0.109 mag"
  - label: Secondary depth increase
    value: "0.081 mag"
viewer_data:
  plot:
    mode: timeseries
    x_label: "800-day block midpoint (HJD minus 2450000)"
    y_label: "Fitted depth in I (mag)"
    series:
      - label: Primary
        points: [[2400, 0.10378], [3200, 0.10593], [4000, 0.13783], [4800, 0.14617], [5600, 0.19356], [6400, 0.20289], [7200, 0.24025], [8000, 0.22607], [8800, 0.22602], [9600, 0.23265], [10400, 0.23102]]
      - label: Secondary
        points: [[2400, 0.10257], [3200, 0.10594], [4000, 0.12037], [4800, 0.12992], [5600, 0.16676], [6400, 0.17929], [7200, 0.18875], [8000, 0.20696], [8800, 0.17711], [9600, 0.19822], [10400, 0.19433]]
credit:
  observed_by: "OGLE collaboration and ESA/Gaia/DPAC"
  measured_by: "Survey photometry by OGLE and ESA/Gaia/DPAC. Logan Jacobs with OpenAI Codex assistance for analysis, code and writing."
  found_by: "OGLE previously cataloged the binary. Logan Jacobs reports the archival depth comparison."
data:
  survey: "OGLE, Gaia"
  release: "OGLE-III and OGLE-IV SMC eclipsing binary catalogs, Gaia DR4 epoch photometry"
  usage_rules: "Survey credits and references below. The contribution contains original analysis code, derived quantities and input references only."
known_check:
  date: "2026-12-14"
  sources: ["OGLE OCVS", "SIMBAD", "AAVSO VSX", "MAST TIC", "ExoFOP", "Gaia", "OpenAlex", "Zenodo", "SkyDex"]
  result: "Known eclipsing binary. No claim of first recognition of the depth change."
reported_to: "not yet"
reproduce:
  command: "python findings/code/ogle-smc-ecl-04567-deepening-eclipses/profiles.py && python findings/code/ogle-smc-ecl-04567-deepening-eclipses/checks.py"
  data_inputs: "Public OGLE I and V time series and ESA Gaia G epochs. The input manifest records URLs and hashes."
  files:
    - path: findings/code/ogle-smc-ecl-04567-deepening-eclipses/profiles.py
      label: "Profile fitting, cross-validation and control stars"
    - path: findings/code/ogle-smc-ecl-04567-deepening-eclipses/checks.py
      label: "Timing, sampling and passband checks"
    - path: findings/code/ogle-smc-ecl-04567-deepening-eclipses/inputs.json
      label: "Public input URLs and original SHA-256 hashes"
    - path: findings/code/ogle-smc-ecl-04567-deepening-eclipses/profiles.json
      label: "Block fits and withheld-night errors"
    - path: findings/code/ogle-smc-ecl-04567-deepening-eclipses/checks.json
      label: "Sensitivity and uncertainty estimates"
---

## Evidence

[OGLE-III](https://www.astrouw.edu.pl/ogle/ogle3/OIII-CVS/smc/ecl/) and [OGLE-IV](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/smc/ecl/) identify the same binary in the Small Magellanic Cloud field. The largest change occurred early. Both eclipses then remained deep. A shift in timing alone fits the data poorly.

We selected the star after screening 150 non-contact systems. The original screen measured a central window against nearby shoulders. The follow-up here fits the full profile and measures from quadrature, where the stars appear side by side. These definitions give different numerical depths. They agree on the direction of change.

## Measured

The [early](https://www.astrouw.edu.pl/ogle/ogle3/OIII-CVS/smc/ecl/phot/I/OGLE-SMC-ECL-4567.dat) and [later](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/smc/ecl/phot/I/OGLE-SMC-ECL-04567.dat) visits span HJD 2452104.876 to 2460457.93. Each point in the chart represents one 800-day block at its nominal midpoint. The table gives medians across blocks, with equal weight for each block.

| HJD minus 2450000 | Survey | Visits | Blocks | Primary (mag) | Secondary (mag) | Quadrature I (mag) |
|---|---|---:|---:|---:|---:|---:|
| 2000 to 5200 | III | 685 | 4 | 0.122 | 0.113 | 17.145 |
| 5200 to 8400 | IV | 600 | 4 | 0.214 | 0.184 | 17.138 |
| 8400 to 10800 | IV | 1753 | 3 | 0.231 | 0.194 | 17.136 |

We used the OGLE-IV period of 0.5708799 days and primary epoch HJD 2460000.4096. In each block the second harmonic sets a common phase shift. A robust six-harmonic fit gives the faintest magnitude within 0.10 cycles of each aligned center relative to the mean model in phases 0.20–0.30 and 0.70–0.80. The two early dips are nearly equal, so the labels track phase.

Resampling nights within each block 500 times gives descriptive 95% intervals of 0.097–0.117 mag and 0.068–0.089 mag for the respective increases. The increases stay positive comparing the first two blocks with the next two within OGLE-III, and comparing the first two with the last three within OGLE-IV. Halving block length or adopting the OGLE-III period of 0.5708836 days still leaves every adequately sampled late block deeper than every early one. Even without folding, the 5th-to-95th percentile span grows from 0.139 mag in the first two blocks to 0.230 mag in the last three.

## Independent checks

We fit the aligned I profile to 57 OGLE-III and 75 OGLE-IV V measurements, varying only the zero point and scale. The primary-equivalent scale rises from 0.165 to 0.223 mag. This is a color check within OGLE.

Gaia DR4 supplies 75 usable G measurements from 77 visits. With the OGLE clock and no Gaia phase adjustment, five primary and three secondary points within 0.04 cycles of their centers give median contrasts of 0.243 and 0.199 mag against 25 quadrature visits. The fitted scale is 0.233 mag. We added 2455197.5 to the Gaia time and neglected the small difference between barycentric and heliocentric time conventions for these broad windows. Gaia samples the deeper state only. The G and I passbands differ.

## Confidence

Allowing the amplitude to change improved predictions in 10 of 11 blocks. We trained a common profile on alternating nights and predicted the other nights, then swapped halves. Both models allowed a time shift and zero point per block. Adding a scale per block reduced mean absolute error from 0.01844 to 0.01484 mag, averaging the two folds and blocks equally. For a constant-amplitude injection with varying timing and the same sampling, errors were 0.00973 and 0.00971 mag. Known depth changer [01532](https://arxiv.org/abs/1709.08087) improved in nine blocks. Three comparison binaries with periods between 0.53 and 0.58 days improved in only one to four blocks each.

This is a post-selection check. The intervals describe sampling scatter under the fitted model and omit selection, calibration and blending uncertainties. They do not measure discovery significance.

## Inferred and open questions

We find a change in the recorded eclipse profile. The physical cause remains unknown. The quadrature baseline changed by about 0.010 mag. The nearest additional source in the Gaia DR4 cone is 2.85 arcsec away and about 3.88 G magnitudes fainter. This reduces concern about a bright resolved interloper. Unresolved light and differing survey extractions could still bias the depths. No tertiary companion, inclination history or discovery priority is established.

## Left out

We retained finite OGLE observations with positive magnitude errors up to 0.10 mag. A fit needs 36 visits on at least 12 nights. All 11 main blocks qualified. Gaia G required at least six contributing samples and a flux signal-to-noise ratio of 50. Two transits failed that cut. We did not calibrate every Gaia processing flag or use TESS to set these depths. Several arXiv API searches were rate-limited. [VSX](https://www.aavso.org/vsx/index.php?view=detail.top&oid=2661062), SIMBAD and [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=615447461) identify a known target.

## Reproduce

In the linked code folder run `python profiles.py` then `python checks.py`. We used Python 3.11, NumPy 2.4.1 and SciPy 1.17.1. Compare downloaded inputs with the committed hashes. The scripts retrieve public time series for this target and four controls and rebuild the block fits and sensitivity estimates.

The OGLE catalogs are described by [Pawlak et al. (2013)](https://arxiv.org/abs/1310.3272) and [Głowacki et al. (2024)](https://arxiv.org/abs/2503.15596). The analysis uses data from the [European Space Agency Gaia mission](https://www.cosmos.esa.int/gaia), processed by the [Gaia Data Processing and Analysis Consortium](https://www.cosmos.esa.int/web/gaia/dpac/consortium). National institutions, especially those participating in the Gaia Multilateral Agreement, funded DPAC. See Gaia Collaboration, [The Gaia mission (2016)](https://gea.esac.esa.int/archive/documentation/GDR4/bib.html#bib545) and [Gaia Data Release 4, content and properties (2026)](https://gea.esac.esa.int/archive/documentation/GDR4/bib.html#bib14), and Fabricius, [Catalogue validation (2026)](https://gea.esac.esa.int/archive/documentation/GDR4/bib.html#bib18a). We used CDS SIMBAD, AAVSO VSX, MAST and NASA ExoFOP for identifications.
