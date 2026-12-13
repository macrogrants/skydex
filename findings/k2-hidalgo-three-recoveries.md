---
id: k2-hidalgo-three-recoveries
name: Three K2 transit signals from a 2020 thesis
batch_count: 3
short_description: "Three K2 light curves show dips at times listed in a 2020 thesis."
claim: "At the transit times listed by Diego Hidalgo Soto, all three K2 light curves show dips in both time halves and no comparable dip half an orbit later."
claim_type: recovery
kind: exoplanet transit candidates
moving: false
discoverer: "Lucas Igel (@dukeeagle)"
discovered_date: "2026-12-13"
viewer: data-plot
coords: {ra_deg: 257.081722, dec_deg: -20.85614}
images: {survey: auto, fov_arcsec: 45}
identifiers: ["EPIC 230607978", "TIC 100544690", "Gaia DR3 4127729245276460416", "EPIC 212409658", "TIC 335009833", "EPIC 248527709", "TIC 277697921"]
summary_rows:
  - {label: "EPIC 230607978", value: "170 ± 9 ppm", dim: "95 usable transit windows"}
  - {label: "Half an orbit later", value: "−2 ± 8 ppm"}
  - {label: "Published period", value: "0.701 ± 0.001 d"}
viewer_data:
  plot:
    mode: phase
    x_label: "Hours from the published transit center"
    y_label: "Relative flux (ppm)"
    y_ref: 0
    series:
      - label: "EPIC 230607978 · K2 C11"
        points: [[-2.875, -0.6, 10.76], [-2.625, -30.54, 12.67], [-2.375, 8.58, 9.81], [-2.125, -17.7, 10.4], [-1.875, -31.51, 10.98], [-1.625, -8.03, 13.41], [-1.375, 4.63, 14.46], [-1.125, -0.01, 11.49], [-0.875, -7.23, 11.34], [-0.625, -20.59, 13.28], [-0.375, -126.71, 13.09], [-0.125, -226.62, 11.7], [0.125, -215.7, 14.01], [0.375, -101.46, 11.43], [0.625, -0.71, 13.86], [0.875, 18.95, 12.48], [1.125, 16.86, 12.1], [1.375, -0.07, 11.72], [1.625, 6.22, 11.78], [1.875, 22.35, 12.64], [2.125, 15.24, 10.02], [2.375, 13.84, 8.25], [2.625, -5.18, 11.15], [2.875, 15.16, 9.72]]
reproduce:
  command: python3 findings/code/k2-hidalgo-three-recoveries/measure.py
  files:
    - {path: findings/code/k2-hidalgo-three-recoveries/catalog.csv, label: "Three hosts, original timings, fitted timings and input checksums"}
    - {path: findings/code/k2-hidalgo-three-recoveries/measure.py, label: "Transit, split-time and half-orbit measurements"}
    - {path: findings/code/k2-hidalgo-three-recoveries/230607978.csv, label: "EPIC 230607978 · K2 C11 residuals"}
    - {path: findings/code/k2-hidalgo-three-recoveries/212409658.csv, label: "EPIC 212409658 · K2 C6 residuals"}
    - {path: findings/code/k2-hidalgo-three-recoveries/248527709.csv, label: "EPIC 248527709 · K2 C14 residuals"}
    - {path: findings/code/k2-hidalgo-three-recoveries/timeline.csv, label: "Search dates and earlier reports for all 11 candidates, including the three recoveries"}
  data_inputs: "NASA K2 long cadence via MAST, EVEREST v2 FLUX. Each per-star CSV contains retained times and derived fractional flux residuals in parts per million."
credit:
  observed_by: "NASA Kepler/K2 mission, archived at MAST. EVEREST light curves by Luger et al."
  measured_by: "Lucas Igel, with AI-assisted analysis and a separate timing check"
  found_by: "Diego Hidalgo Soto listed all three signals in 2020. Planet Hunters contributor zoo3hans reported EPIC 248527709 in 2017. Lucas Igel recovered the signals in 2026."
data:
  survey: "NASA K2"
  release: "MAST EVEREST v2, campaigns 6, 11 (111 and 112), 14"
  usage_rules: "Public archival data. Only derived photometry is included."
known_check:
  date: "2026-12-13"
  sources: ["Hidalgo Soto 2020 Appendix A", "Planet Hunters Talk", "NASA Exoplanet Archive", "ExoFOP", "Skydex", "arXiv", "OpenAlex", "Zenodo", "Gaia", "NED"]
  result: "All three have earlier reports at the same periods and epochs. The local checker could not reach SIMBAD, VSX or the Gaia DR4 exoplanet table."
reported_to: "not yet"
---

## Evidence

The periods and transit times in [Appendix A of Diego Hidalgo Soto’s 2020 thesis](https://riull.ull.es/xmlui/handle/915/24297?show=full) predict repeated dips in three K2 light curves. Both analyses use the same observations. The agreement establishes that we recovered the signals, though their causes remain uncertain.

- [EPIC 230607978, p. 96](https://riull.ull.es/xmlui/bitstream/handle/915/24297/491505_1260670.pdf?sequence=1#page=106) is the star in both panels. The October fit predicts the thesis transit center within a minute.
- [EPIC 212409658, p. 92](https://riull.ull.es/xmlui/bitstream/handle/915/24297/491505_1260670.pdf?sequence=1#page=102) has two rows. The second, labeled c, gives 4.127 days. The first gives 3.746 days.
- [EPIC 248527709, p. 100](https://riull.ull.es/xmlui/bitstream/handle/915/24297/491505_1260670.pdf?sequence=1#page=110) also appears in [a December 2017 Planet Hunters post by zoo3hans](https://talk.planethunters.org/boards/BPH0000007/discussions/DPH0001l5s/#5a2ba5ceb9419078ab00006a) at 0.903151 days.

We selected these three retrospectively from seven K2 candidates because the periods and transit times matched the thesis. The first matching search files for EPIC 248527709 and EPIC 212409658 were saved on October 13, 2026 at 20:45:30 and 21:04:54 UTC, respectively. The first file for EPIC 230607978 was saved on October 16 at 23:03:45 UTC. December 13 is the date we matched the three signals to the thesis and tested its predictions.

## Measured

Using the printed thesis timings without refitting, we compared each one-hour window with nearby flux 1.5–3 hours from center. Each window needs a measurement inside and at least one on either side in the baseline. We gave each usable transit equal weight. BKJD is barycentric Julian date minus 2,454,833. Positive depth means dimming. Depths and standard errors across windows are in parts per million (ppm).

| EPIC | Period (days) | Epoch (BKJD) | Windows | Depth | First half | Second half | Half-orbit control |
|---|---:|---:|---:|---:|---:|---:|---:|
| 230607978 | 0.701 | 2825.140 | 95 | 170 ± 9 | 155 ± 10 | 186 ± 15 | -2 ± 8 |
| 212409658 | 4.127 | 2390.435 | 14 | 768 ± 97 | 832 ± 49 | 704 ± 193 | -36 ± 77 |
| 248527709 | 0.903 | 3075.544 | 69 | 382 ± 28 | 404 ± 38 | 357 ± 41 | 13 ± 31 |

The time split uses the midpoint of the retained observations. The control repeats the measurement half an orbit later with its own coverage cuts. The graph averages the detrended flux in 15-minute bins with standard errors across cadences. It omits bins with fewer than two samples.

The October fits gave 0.700972 ± 0.000022, 4.12739 ± 0.00015 and 0.903148 ± 0.000052 days, respectively. These fits assumed circular orbits, a catalog-based stellar density prior, and integration over each 29.4-minute exposure. Durations close to the cadence make depths sensitive to window width.

## Inferred

The agreement supports identification with the earlier signals. Stellar eclipses and light from nearby stars remain possible. In particular, [Gemini South observations of EPIC 230607978](https://exofop.ipac.caltech.edu/tess/get_file.php?id=81838) from 2019 May 22 give contrast limits of 4.60 and 4.18 magnitudes at 0.10 arcsec in the [562 nm](https://exofop.ipac.caltech.edu/tess/get_file.php?id=81835) and [832 nm](https://exofop.ipac.caltech.edu/tess/get_file.php?id=81836) bands. Our preliminary blend model omitted these curves. Its roughly 20% false-positive estimate used only three runs and needs a new fit.

## Confidence

The recovery is convincing for these signals. All three persist across the time split, with weaker measurements at the control phase. The uncertainties describe event scatter and do not account for the search over many periods.

This is a single retrospective timing comparison drawn from two October searches with different controls. For the 4,992-star search that found EPIC 230607978, 42 of 46 sufficiently strong catalog controls returned at the fundamental period, including K2-277 b (6.326751 days versus 6.326768 catalogued). Of 1,248 inverted light curves, none passed the shape cuts and a calibrated strength of 14. The one-sided 95% upper bound scales to 12 false alarms over that search.

For the 1,041-host search, 56 of 68 eligible out-of-sample controls were recovered. The earlier control list yielded 29 of 37, below the planned 80% target. Among 520 inverted light curves, six passed the shape cuts at calibrated strength ≥7, two at ≥10 and none at ≥14. That corresponds to roughly 12, four and zero expected before manual review, with an upper bound of six at ≥14. Strength here is depth divided by the scatter from random trial timings. EPIC 212409658 scored 14.01. EPIC 248527709 scored 13.74, below the threshold of 14 where no inverted signals passed. These controls cannot assign a probability that a particular candidate is a planet.

## Left out

The accompanying `timeline.csv` documents the full selection of seven K2 and four TESS candidates. Eight rows provide context only. For example, the private search saved a 24.313391-day signal for EPIC 211754117 on October 13 at 20:45:28 UTC. The October fit of 24.313114 ± 0.000082 days agrees with [Giorgio Santoni’s December 9 report](https://zenodo.org/records/25024946) of 24.31322 ± 0.00018 days. The two analyses used the same K2 observations. At K2-194, the 14.72-day signal fell below the search threshold and a nearby source remains possible.

We used public [EVEREST](https://archive.stsci.edu/hlsp/everest) v2 long-cadence flux, retaining quality flags 0 or 2²⁴ and normalizing each campaign. Catalogued transits on the two known hosts were masked. We omitted candidate windows in estimating a 0.75-day median trend, then excluded masked, nonfinite and high outlier samples above five robust standard deviations. The trend estimation therefore used the October results. The December comparison is a retrospective check on processed flux. The available TESS data did not meet the original criteria for a timing test of these three objects.

## Open questions

Would new observations at predicted times reproduce the dips on the intended stars? The pixel fit for EPIC 248527709 showed an unresolved offset, and EPIC 212409658 gave a deeper dip in the pixel extraction than in EVEREST. For EPIC 230607978, the Skydex checker also returned a NED source (WISEA J170819.60-205122.0) about 0.12 arcsec away and a Gaia orbital solution 13.9 arcsec away with a 908-day period. Neither catalog association identifies the source of the 0.701-day dips. A new blend analysis should incorporate the Gemini curves and nearby stars.

## Reproduce

Run `python3 findings/code/k2-hidalgo-three-recoveries/measure.py` with Python 3.9 or newer. It reads the supplied unbinned, detrended residuals and reproduces the timing comparison, the control, the split measurements and the plot. Each summary lists count, mean depth and standard error. The catalog supplies the October fit and search outputs for the three recoveries. The script does not rerun the survey, transit fits or blend modeling.

The timeline separates the original search period from the period used for comparison. The latter comes from the October K2 fit or the TESS ledger. K2 epochs use BKJD, and TESS epochs use BTJD (barycentric Julian date minus 2,457,000). Timing offsets use the nearest cycle at the comparison period. Extra digits allow numerical reproduction. The UTC dates and SHA-256 hashes document the earliest matching private output we located, followed by the first ledger and vetting commits. These timestamps do not establish public priority. External dates refer to the linked record, which may be an automated search, a discussion post or a repository deposit.

## Corrections

Initial recovery analysis prepared December 13, 2026.
