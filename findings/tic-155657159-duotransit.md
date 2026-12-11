---
id: tic-155657159-duotransit
name: TIC 155657159 duotransit candidate
short_description: Saturn-sized planet candidate seen transiting twice, two years apart, in TESS data
subtitle: ~8 R⊕ candidate around an F star (T = 11.45, 493 pc) · two matching 8.5 h transits 717.58 d apart (TESS sectors 14 and 40) · periods 80–718 d allowed
claim: A previously unreported long-period transiting-planet candidate on TIC 155657159, shown by two matching 2.2 ppt, 8.5-hour transits 717.58 days apart in TESS sectors 14 and 40, confirmed in two independent light-curve pipelines and passing systematics, pixel-level and Gaia DR3 checks.
claim_type: new discovery
status: candidate
kind: exoplanet-transit-candidate
moving: false
discoverer: "Your Name (@your-github-handle)"
discovered_date: "2026-12-09"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: ["dss2", "ps1", "unwise"]
  scale_label: null
  figure: "findings/assets/tic-155657159-duotransit/two_pipelines.webp"
  figure_caption: "Both transits in TESS-SPOC (corrected) and MIT QLP (raw) light curves, 1-hour bins, with trapezoid fits; QLP offset by -4 ppt."
coords:
  ra_deg: 206.246190
  dec_deg: 83.717776
  epoch_mjd: null
identifiers:
  - TIC 155657159
  - Gaia DR3 1725370624313005312
summary_rows:
  - label: transits
    value: "BJD 2458691.2374 (S14) · 2459408.8167 (S40)"
    dim: "±0.0082 d · ±0.0070 d · 717.579 ± 0.011 d apart"
  - label: depth · duration
    value: "2245 ± 144 ppm · 8.45 ± 0.49 h"
    dim: "S14 2177 ± 207 ppm · S40 2309 ± 201 ppm (TESS-SPOC)"
  - label: size
    value: "~8.1 ± 0.4 R⊕ (Rp/R★ = 0.0474)"
    dim: "for R★ = 1.56 R☉ (TIC v8.2), no limb-darkening correction"
  - label: allowed periods
    value: "79.73, 119.60, 239.19, 358.79 or 717.58 d"
    dim: "717.58/n for n = 1, 2, 3, 6, 9; all others excluded by 11 more sectors"
  - label: host
    value: "F star · Teff 6607 K · T = 11.45 · 493 pc"
    dim: "Gaia DR3 RUWE 0.92 · RV steady over 23 visits (p = 0.84)"
  - label: known check
    value: "Not a TOI, CTOI or confirmed-planet host"
    dim: "ExoFOP TOI (8,183) + CTOI (5,139) lists, NASA Exoplanet Archive, 2026-12-09"
viewer_data:
  export_pill: "~8 R⊕ · two transits 718 d apart · P 80–718 d"
  plot:
    mode: scatter
    title: "Both transits, baseline-divided TESS-SPOC flux, 1-hour bins"
    x_label: "Hours from fitted mid-transit"
    y_label: "Relative flux (ppt)"
    y_ref: 0
    series: [{"label": "Sector 14 (2019)", "color": "#64748b", "style": "points", "points": [[-27.73, -0.378, 0.458], [-26.73, -0.117, 0.119], [-25.73, 0.917, 0.217], [-24.73, -0.522, 0.182], [-23.73, 0.182, 0.768], [-22.73, 0.048, 0.719], [-21.73, -0.172, 0.128], [-20.73, -0.643, 0.023], [-19.73, -0.493, 0.319], [-18.73, -1.126, 0.01], [-17.73, -0.819, 0.515], [-16.73, -0.238, 0.349], [-15.73, -0.369, 0.135], [-14.73, 0.558, 0.469], [-13.73, 0.493, 0.132], [-12.73, 0.893, 0.538], [-11.73, 0.394, 0.281], [-10.73, 0.447, 0.041], [-9.73, 0.559, 0.14], [-8.73, 0.364, 0.417], [-7.73, 0.005, 0.038], [-6.73, 0.97, 0.792], [-5.73, 0.158, 0.041], [-4.73, 0.218, 0.384], [-3.73, -0.559, 0.393], [-2.73, -1.88, 0.158], [-1.73, -2.173, 0.107], [-0.73, -2.221, 0.332], [0.27, -1.9, 0.425], [1.27, -2.537, 0.557], [2.27, -2.327, 0.526], [3.27, -0.81, 0.777], [4.27, -0.833, 0.231], [5.27, -0.048, 0.034], [6.27, -0.476, 0.501], [7.27, 0.386, 0.685], [8.27, -0.332, 0.113], [9.27, 0.059, 0.097], [10.27, 0.316, 0.707], [11.27, -0.435, 0.164], [12.27, -0.453, 0.464], [14.27, -0.382, 0.495], [15.27, 0.289, 0.734], [16.27, 0.535, 0.654], [17.27, 0.284, 0.138], [18.27, -0.206, 0.13], [19.27, 0.254, 0.125], [20.27, 0.656, 0.373], [21.27, 0.414, 0.167], [22.27, -0.346, 0.266], [23.27, -0.27, 0.354], [24.27, 0.363, 0.467], [25.27, 0.045, 0.437], [26.27, -0.403, 0.241], [27.27, -0.926, 0.195]]}, {"label": "Sector 40 (2021)", "color": "#1d4ed8", "style": "points", "points": [[-27.48, -0.142, 0.584], [-26.48, -0.055, 0.33], [-25.48, 0.115, 0.219], [-24.48, 1.161, 0.255], [-23.48, 1.186, 0.317], [-22.48, 0.719, 0.562], [-21.48, -0.164, 0.378], [-20.48, 0.407, 0.241], [-19.48, 0.185, 0.432], [-18.48, -0.331, 0.355], [-17.48, -0.22, 0.569], [-16.48, 0.356, 0.283], [-15.48, -0.072, 0.485], [-14.48, -0.32, 0.148], [-13.48, -1.148, 0.431], [-12.48, -0.726, 0.576], [-11.48, -0.28, 0.578], [-10.48, 0.336, 0.357], [-9.48, -0.119, 0.416], [-8.48, 0.263, 0.371], [-7.48, -0.519, 0.464], [-6.48, -0.374, 0.638], [-5.48, -0.236, 0.78], [-4.48, -0.348, 0.529], [-3.48, -1.221, 0.666], [-2.48, -2.587, 0.731], [-1.48, -1.992, 0.414], [-0.48, -2.261, 0.303], [0.52, -2.606, 0.417], [1.52, -1.877, 0.614], [2.52, -2.209, 0.317], [3.52, -1.329, 0.672], [4.52, -1.077, 0.661], [5.52, 0.25, 0.157], [6.52, -0.21, 0.343], [7.52, -0.157, 0.307], [8.52, -0.333, 0.445], [9.52, 0.298, 0.625], [10.52, -0.372, 0.322], [11.52, 0.093, 0.348], [12.52, 0.409, 0.362], [13.52, 0.023, 0.357], [14.52, 0.234, 0.432], [15.52, 0.184, 0.517], [16.52, 0.652, 0.429], [17.52, 0.661, 0.549], [18.52, 0.344, 0.303], [19.52, 0.222, 0.295], [20.52, -0.496, 0.395], [21.52, 0.247, 0.143], [22.52, -0.505, 0.267], [23.52, -0.191, 0.501], [24.52, 0.449, 0.452], [25.52, 0.406, 0.542], [26.52, -0.426, 0.416], [27.52, 0.007, 0.212]]}]
reproduce:
  command: "Run pipeline/run_sector.py on TESS-SPOC sectors 14 and 40, then vet_sector.py and duotransit.py (see Reproduce)"
  files:
    - path: findings/code/tic-155657159-duotransit/candidate.json
      label: "Candidate parameters: transit fits, QLP check, star, Gaia DR3, allowed periods, neighbours, plotted points"
    - path: findings/code/tic-155657159-duotransit/dipfinder.py
      label: "Single-dip search for one TESS light curve"
    - path: findings/code/tic-155657159-duotransit/run_sector.py
      label: "Resumable whole-sector search job"
    - path: findings/code/tic-155657159-duotransit/vetting.py
      label: "Screening, light-curve checks, detector-dropout test, planted-dip pixel test, Gaia DR3 checks"
    - path: findings/code/tic-155657159-duotransit/vet_sector.py
      label: "Runs the vetting chain on one sector"
    - path: findings/code/tic-155657159-duotransit/duotransit.py
      label: "Cross-sector pairing of one-off dips and chance-pair estimate"
  repo: null
  data_inputs: "Public NASA MAST TESS-SPOC HLSP light curves and target pixel files (sectors 14, 19, 21, 26, 40, 41, 47, 53, 59, 60, 73, 74, 79) and MIT QLP HLSP light curves (sectors 14, 40)"
credit:
  observed_by: "NASA TESS (TESS-SPOC and QLP pipelines, via MAST)"
  measured_by: "Your Name, with Claude (Anthropic) as AI research agent"
  found_by: "Your Name (@your-github-handle)"
data:
  survey: NASA TESS
  release: "TESS-SPOC full-frame-image light curves, sectors 14 (2019) and 40 (2021); MIT QLP light curves"
  usage_rules: "Public NASA archive data, no restriction on republication"
known_check:
  date: "2026-12-09"
  sources:
    - "ExoFOP-TESS TOI list (8,183 rows, downloaded 2026-12-09)"
    - "ExoFOP-TESS CTOI list (5,139 rows, downloaded 2026-12-09); no CTOI within 5 arcmin"
    - "NASA Exoplanet Archive TOI table, TAP query by TIC"
    - "Skydex findings (no entry for this TIC or its neighbours, 2026-12-11)"
  result: "Not a TOI, CTOI or confirmed-planet host; no CTOI within 5 arcmin. Literature and Zenodo not searched."
reported_to: "not yet"
---

## Evidence

The two events were found blind, as the strongest dip in each sector's TESS-SPOC light curve, during a whole-sector single-dip search of all 156,214 (sector 14) and 156,808 (sector 40) stars, then paired across the two sectors. The search recovers the known beta Pictoris exocomet blind at 23σ.

- **Two matching transits.** Depths 2177 ± 207 and 2309 ± 201 ppm, durations 8.42 ± 0.72 and 8.48 ± 0.67 h, both flat-bottomed (trapezoid + linear baseline fits).
- **Independent pipeline.** MIT QLP raw (SAP) flux shows both transits at 2600 ± 290 and 2740 ± 260 ppm, with mid-times within 0.2 h of the TESS-SPOC fits. QLP's detrended (KSPSAP) flux shows only about 0.8 ppt, consistent with its detrending partly removing an 8-hour dip; this may be why standard searches did not flag the star.
- **Pairing is not chance.** Of 87,882 stars searched in both sectors, 39 had matching one-off dips. Shuffling sector 40's results between stars gives 0.3 such pairs on average (at most 3 in 20 shuffles). The same pairing recovers 8 known TOIs (TOI-1274, 1642, 1692, 2271, 3832, 4117, 4168, 4553) as positive controls.
- **Systematics.** Neither transit repeats within its sector, falls near a data gap or thruster firing, or falls in a time bin crowded with dips on the same CCD. Neither shows a sudden onset or a raw-flux step (detector sensitivity dropout). Flux-weighted star position and sky background are steady through both.
- **Pixel location.** The difference-image centroid shift is within the spread of 16 artificial dips of the same depth planted on the target at other times, in both sectors.
- **Host star.** Gaia DR3 RUWE 0.92, radial velocity steady over 23 visits (χ² p = 0.84), no non-single-star flag. 1.8% of the aperture light comes from neighbours (TIC contamination ratio).

## Measured

| Quantity | Sector 14 (2019) | Sector 40 (2021) |
| :-- | :-- | :-- |
| Mid-transit (BJD_TDB) | 2458691.2374 ± 0.0082 | 2459408.8167 ± 0.0070 |
| Depth, TESS-SPOC PDCSAP (ppm) | 2177 ± 207 | 2309 ± 201 |
| Duration, TESS-SPOC (h) | 8.42 ± 0.72 | 8.48 ± 0.67 |
| Search significance (moving-average statistic) | 8.3σ | 7.7σ |
| Depth, QLP raw flux (ppm) | 2600 ± 290 | 2740 ± 260 |
| Duration, QLP raw flux (h) | 8.4 ± 0.9 | 11.5 ± 1.1 |

Combined TESS-SPOC: depth 2245 ± 144 ppm, duration 8.45 ± 0.49 h, Rp/R★ = 0.0474 ± 0.0015. Separation 717.579 ± 0.011 d. Binned points for both transits are in the plot and in [`candidate.json`](findings/code/tic-155657159-duotransit/candidate.json).

## Inferred

- **Radius** ≈ 8.1 ± 0.4 R⊕, from Rp = R★·√depth with R★ = 1.56 ± 0.07 R☉ (TIC v8.2). No limb-darkening correction; assumes the signal is on the target with no dilution beyond the pipeline's crowding correction.
- **Allowed periods.** Every alias 717.58/n down to 3 d was tested against 11 further TESS-SPOC sectors (19, 21, 26, 41, 47, 53, 59, 60, 73, 74, 79). An alias is excluded where a predicted transit falls in good data and the depth there is below half the observed depth at more than 5σ. Remaining: 79.73, 119.60, 239.19, 358.79 or 717.58 d.
- **Transit geometry.** For a circular orbit and the TIC stellar density (M★ ≈ 1.38 M☉), the observed 8.45 h duration implies impact parameters of about 0.68, 0.79, 0.89, 0.93 and 0.98 for those periods. The two shortest periods give ordinary geometry; the longer ones need a near-grazing or eccentric orbit.

## Confidence

The transit fits, pairing statistics and vetting checks are computed. Whether this is a planet is a judgment call: it is a **candidate**. The signal is real and astrophysical with high confidence (two pipelines, two epochs, consistent shape). The main open question is its source: a faint blended eclipsing binary within about one TESS pixel cannot be excluded from TESS data.

## Left out

- A second new pair that passed the automatic checks, TIC 256326226, is not claimed: its 2.8 h transit is far too short for its 3.5 R☉ host at any allowed period and implies about 27 R⊕, so it is most likely a background eclipsing binary.
- The exocomet part of the same search (a null result over about 313,000 light curves) and the other 37 pairs are not part of this entry.
- No TESS data after sector 79 was available for this star when the period analysis was done.

## Open questions

- **Blend test.** Four catalogued stars within 1′ could mimic the signal: TIC 155657157 (15″, T = 16.8, would need a 31% eclipse), 155657158 (30″, T = 16.5, 24%), 155657161 (49″, T = 15.2, 7%) and 155657155 (57″, T = 17.9, 82%). High-resolution imaging, or ground photometry resolving these stars at a predicted transit, would settle it.
- **Period.** Ground photometry at predicted times for the 79.73 d and 119.60 d aliases is the cheapest test. TESS observes the star again in sectors 119, 120, 125 and 126; none of the allowed periods puts a transit in sectors 119–120 (July–August 2027).
- **Mass.** Radial velocities would distinguish a planet from a low-mass star; Gaia's RVs (±1.2 km/s) do not exclude a stellar companion.

## Reproduce

Code is attached under `findings/code/tic-155657159-duotransit/` (Python 3; numpy, pandas, scipy, astropy, astroquery). Inputs are public MAST files fetched by URL.

```bash
# whole-sector search (about 2 h per sector on 2 cores); CACHE holds targets_s00NN.csv from
# https://archive.stsci.edu/hlsps/tess-spoc/target_lists/s00NN.csv
python3 run_sector.py 14 "$CACHE"
python3 run_sector.py 40 "$CACHE"
# then, in Python: vet_sector.vet_sector(S, CACHE) for each sector,
# and duotransit.pair(results_14, results_40, 14, 40) for the cross-sector pairs
```

## Corrections

- 2026-12-11: first posted.
