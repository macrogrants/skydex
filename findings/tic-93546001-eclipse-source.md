---
id: tic-93546001-eclipse-source
name: TIC 93546001
short_description: The fainter star in a TESS pair shows a 2.789-day eclipse cycle
claim: "Candidate source attribution and ephemeris. The alternating eclipses in the TIC 93545990 aperture repeat every 2.789069 days and localize to TIC 93546001, 10.60 arcsec away."
claim_type: link
kind: eclipsing-binary
status: candidate
moving: false
discoverer: "Mehul Rao (@mehulrao)"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/tic-93546001-eclipse-source/evidence.webp
  figure_caption: "Top, the projected position of missing TESS light relative to the blend. Positive shifts point toward the fainter source. Bottom, resolved Gaia and NEOWISE measurements around TESS predictions."
  survey: dss2
  fov_arcsec: 74
coords:
  ra_deg: 129.96653586221515
  dec_deg: -51.921452950249325
  epoch_mjd: 57936.375
identifiers:
  - TIC 93546001
  - Gaia DR4 5321626211032534912
  - Gaia DR3 5321626211032534912
  - 2MASS J08395199-5155174
  - WISE J083951.97-515517.2
  - UCAC4 191-019844
summary_rows:
  - {label: "Full cycle", value: "2.789069 days", dim: "Alternating depths in all seven sectors"}
  - {label: "TESS eclipse centers", value: "123", dim: "60 deeper, 63 shallower"}
  - {label: "Eclipse source", value: "TIC 93546001", dim: "Four Gaia fades within 28 minutes"}
  - {label: "Infrared fading", value: "0.119 mag in W1", dim: "30 measurements over 18 seasons"}
reproduce:
  command: uv run findings/code/tic-93546001-eclipse-source/analyze.py
  data_inputs: "TESSCut 9 by 9 pixels in sectors 8, 36, 61–63, 89 and 90, MAST PRFs, Horizons TESS -95, Gaia DR4 epoch photometry and IRSA NEOWISE-R single exposures. Add --rebuild replay to download and refit."
  files:
    - {path: findings/code/tic-93546001-eclipse-source/analyze.py, label: Timing fit and control checks}
    - {path: findings/code/tic-93546001-eclipse-source/pixels.py, label: TESS extraction and eclipse injections}
    - {path: findings/code/tic-93546001-eclipse-source/bary.py, label: Barycentric time correction}
    - {path: findings/code/tic-93546001-eclipse-source/photometry.py, label: Gaia and NEOWISE reductions}
    - {path: findings/code/tic-93546001-eclipse-source/dr4.py, label: Public Gaia archive reader}
    - {path: findings/code/tic-93546001-eclipse-source/register.py, label: Additional detector registration test}
    - {path: findings/code/tic-93546001-eclipse-source/plot.py, label: Evidence plot}
    - {path: findings/code/tic-93546001-eclipse-source/events.csv, label: Eclipse centers and blended depths}
    - {path: findings/code/tic-93546001-eclipse-source/windows.csv, label: All predicted and control windows}
    - {path: findings/code/tic-93546001-eclipse-source/trials.csv, label: Event and injection measurements}
    - {path: findings/code/tic-93546001-eclipse-source/stacks.csv, label: Stacked difference-image fits}
    - {path: findings/code/tic-93546001-eclipse-source/registration.csv, label: Fits to out-of-eclipse images}
    - {path: findings/code/tic-93546001-eclipse-source/registered_trials.csv, label: Injections after aligning the field}
    - {path: findings/code/tic-93546001-eclipse-source/gaia.csv, label: Resolved Gaia photometry and flag counts}
    - {path: findings/code/tic-93546001-eclipse-source/infrared.csv, label: NEOWISE photometry after quality cuts}
    - {path: findings/code/tic-93546001-eclipse-source/catalogs.py, label: Direct checks of six Gaia tables}
    - {path: findings/code/tic-93546001-eclipse-source/catalogs.csv, label: Gaia source matches and file checksums}
    - {path: findings/code/tic-93546001-eclipse-source/known_check.csv, label: Catalog and literature query log}
    - {path: findings/code/tic-93546001-eclipse-source/plan.md, label: Local test plan recorded before injections}
    - {path: findings/code/tic-93546001-eclipse-source/README.md, label: Reproduction and column guide}
credit:
  observed_by: "NASA TESS, ESA Gaia, NASA WISE and NEOWISE"
  measured_by: "AI-assisted archival analysis with OpenAI Codex"
  found_by: "Mehul Rao (@mehulrao), using the MIT Quick-Look Pipeline light curve and public Gaia orbits"
data:
  survey: "TESS, Gaia, NEOWISE"
  release: "Calibrated TESS full-frame images from MAST, Gaia DR4, NEOWISE-R single exposures from IRSA"
  usage_rules: "Public archival data. Derived measurements, an analysis figure and code are included. No bulk images are redistributed."
known_check:
  date: "2026-12-14"
  sources:
    - "Gaia DR4 all_source_flags, vari_classifier_result and vari_eclipsing_binary"
    - "SIMBAD and VizieR within 42 arcsec, including VSX, ASAS-SN and the Kostov et al. tables"
    - "Villanova TESS EB catalog, ExoFOP, Skydex, arXiv, OpenAlex and Zenodo"
    - "Wallner v1.1, doi:10.5281/zenodo.25026675, evidence/v2_plx2_pairs.csv.gz"
  result: "Gaia flags TIC 93546001 as ECL. Earlier lists include both stars and the two long Gaia orbits. No previous report of this full short period and source assignment was located in the material checked. No priority claim."
reported_to: "not yet"
---

## Evidence

TESS records two stars half a pixel apart as a blend. A is the brighter **TIC 93545990** (Gaia DR4 5321626211032534784). B is **TIC 93546001** (5321626211032534912). While screening wide pairs with Gaia orbits, I noticed alternating dips in [MIT QLP](https://archive.stsci.edu/hlsp/qlp) photometry labeled A. I used the TESS images to measure the period, then tested that prediction on two other missions.

**Where did the light disappear?** For each predicted eclipse I fitted a quadratic baseline and a fixed eclipse profile to each pixel. I projected the displacement from the blended baseline centroid to the missing-light centroid onto the line from A to B. All 123 usable events had positive shifts, toward B. The sign held for both eclipse families and all three spatial weights. A separate point-source fit to each sector’s median difference image also landed closer to B in all seven sectors.

**Can the method tell the stars apart?** I repeated the measurement in windows 0.45 day before and after the predictions. I subtracted artificial eclipses from individual calibrated images using [MAST pixel response functions](https://archive.stsci.edu/missions-and-data/tess/data-products). The two positions got the same blended loss in separate copies of each window. The estimator used the image moments, without fitting the injected response.

| Test at the nominal positions | Toward A | Toward B | Below 3% depth |
|---|---:|---:|---:|
| Real predicted eclipses | 0 | 123 | 0 |
| Eclipse injected at A | 235 | 0 | 0 |
| Eclipse injected at B | 0 | 235 | 0 |
| Untouched control images | 0 | 0 | 235 |

**Limits of the simulation.** The observed and simulated B shifts differ in size, particularly in sectors 36, 61 and 90. Widening the Gaussian spatial weight from 1.15 to 1.40 pixels misassigned 17 of 235 nominal B injections, all in sector 90. At the default width, moving B injections 0.10 pixel toward A misassigned 19, increasing to 82 at 0.20 pixel. The reverse 0.20-pixel test misassigned three A injections.

I then estimated a common image offset from out-of-eclipse frames, using the catalog TESS flux ratio. With that correction, the stacked eclipse positions were 0.021–0.093 pixel from B and 0.488–0.578 pixel from A. Repeating the injections gave 470 correct assignments at the default width and 469 at the widest. The figure and table retain the original test. Both versions reuse the same windows.

## Measured

The 60 even minima have a median blended depth of 6.48%, the 63 odd minima 5.52%. The even median is deeper in each sector. For integer dip count n, the fitted centers are

```
BJD_TDB = 2458520.210656 + 1.394534326 n + 0.000347 (n mod 2)
```

The full cycle is **2.78906865 days**. Leaving out one observing season at a time gives 2.78906767–2.78906923 days. This range measures sensitivity to sampling. The timing residual RMS is 1.01 minutes in the fit and 1.21 minutes in held-out seasons.

**Gaia DR4.** B’s four faintest G visits out of 89 land within 28 minutes of predicted eclipses. They are also its faintest BP and RP visits. B fades by 0.125–0.177 mag in G while A stays within 0.009 mag of its median at all four simultaneous visits. Eight or nine CCDs per fade carry [source-mean rejection flags](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html). Excluding all such visits would remove the four fades. Excluding only visits flagged for anomalously high samples leaves the three deeper fades as the faintest three of 50. The three passbands share transits.

**NEOWISE.** Comparing measurements within 50 minutes of predicted minima to those over 150 minutes away, B fades by 0.119 mag in W1 and 0.108 in W2. A changes by 0.0025 and 0.006 mag. In an additional comparison of simultaneous exposures, B faded relative to A in both bands in each of 18 seasons with coverage near minima. The 30 central measurements per band share exposures. Image blending can bias the amplitudes.

## Earlier work

The [Gaia DR4 classifier](https://cdn.gea.esac.esa.int/?prefix=Gaia/gdr4/Variability/VariClassifierResult/) already flags B as eclipsing. Neither source ID appears in the dedicated Gaia eclipse solution table. I checked the bulk files directly during a Gaia query service outage. [Kostov et al. (2025), Table 2](https://vizier.cfa.harvard.edu/viz-bin/VizieR-3?-source=J/ApJS/279/50/table2) lists both in an unvetted sample. [Wallner’s screening table](https://doi.org/10.5281/zenodo.25026675) includes both stars with periods of 151.55 and 235.34 days. I found no earlier report of this short cycle and localization in the sources checked. Text searches can miss supplementary tables and other designations.

## Inferred

The alternating eclipses most likely originate in an eclipsing binary at the position of B. An unresolved contaminant there remains possible. Neither the association of the eclipses with the 235-day orbit nor gravitational binding of the wider pair is established here.

## Confidence

High confidence in the measured recurrence and the identification of B among the two resolved stars. This judgment combines the direction of the missing light with the timing of the resolved fades. The trials test localization for this field at a known period and depth. They cannot establish survey completeness, a population false-alarm rate or discovery priority.

## Left out

Sectors 9 and 35 lacked usable coverage. In sectors 8, 36, 61–63, 89 and 90, the quality and finite-data cuts retained 60,529 of 60,935 frames. Nine of 132 predicted centers and 29 of 264 control windows lacked adequate coverage. The analysis uses Gaia transit photometry. Individual CCD photometry was unavailable in the attempted retrieval.

## Open questions

Can spatially resolved ground-based photometry recover both minima on B with A steady? Do velocities measured separately for the two stars support an additional companion?

## Reproduce

Run `uv run findings/code/tic-93546001-eclipse-source/analyze.py` from the repository root. Add `--rebuild replay` to retrieve the public inputs and repeat the pixel, timing and cross-mission analyses. The attached guide describes all cuts and additional tests.

## Corrections

- 14 December 2026. Added the discoverer’s full name to the credit. The measurements and conclusions are unchanged.
