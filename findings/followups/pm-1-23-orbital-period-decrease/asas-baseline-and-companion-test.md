---
parent: pm-1-23-orbital-period-decrease
id: asas-baseline-and-companion-test
title: PM 1-23 shortens by one second per year in ASAS-SN photometry
kind: follow-up
author: Joshua Wolk (@WoshuaJolk), with OpenAI Codex
date: '2026-12-19'
summary: Both TESS minima move earlier and ASAS-SN gives a full photometric period change of −1.01 ± 0.09 s/yr. Earlier ASAS-3 photometry favors drift over the tested companion orbits. Spectroscopic timing is needed to establish orbital decay.
evidence:
- label: ASAS-SN V3
  value: 3,817 measurements across 12 years
- label: Full photometric period
  value: −1.01 ± 0.09 s per year
- label: Timing and position scores
  value: 16.3 for drift, 36.1 for the best companion fit found
images:
  figure: findings/followups/pm-1-23-orbital-period-decrease/assets/asas-baseline-and-companion-test/scores.png
  figure_caption: Lower scores fit better. The largest penalty for the companion solutions comes from the earlier ASAS-3 measurements.
reproduce:
  command: uv run --no-project --python 3.12 --with asassnV3==0.3.8 --with numpy==2.5.5 --with scipy==1.18.1 --with pandas==3.1.2 --with astropy==8.0.3 --with requests --with astroquery python findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/run.py
  files:
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/audit.csv
    label: audit.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/baseline.py
    label: baseline.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/bias.csv
    label: bias.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/check_pm.py
    label: check_pm.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/clock.py
    label: clock.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/cutouts.py
    label: cutouts.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/dates.csv
    label: dates.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/direct.csv
    label: direct.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/direct.py
    label: direct.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/forecast.csv
    label: forecast.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/forecast.py
    label: forecast.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/gaia.py
    label: gaia.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/ground.csv
    label: ground.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/ground.py
    label: ground.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/holdout.csv
    label: holdout.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/joint.csv
    label: joint.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/joint.py
    label: joint.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/marker_times.csv
    label: marker_times.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/markers.csv
    label: markers.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/methods.md
    label: methods.md
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/moderate.csv
    label: moderate.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/moderate.py
    label: moderate.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/morphology.py
    label: morphology.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/old.py
    label: old.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/orbit.py
    label: orbit.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/predict.py
    label: predict.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/prediction.csv
    label: prediction.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/run.py
    label: run.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/season.csv
    label: season.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/specinfo.py
    label: specinfo.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/stress.csv
    label: stress.csv
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/stress.py
    label: stress.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/targets.py
    label: targets.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/variants.py
    label: variants.py
  - path: findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/ztf.py
    label: ztf.py
  data_inputs: ASAS-3 V 065413-1045.6, ZTF at IRSA, @joce’s full-period timings, ASAS-SN V3 ID 46341494 and five MAST TESS cutouts. Gaia DR4 epoch astrometry, photometry, spectra and RVS velocity flags for 3049278041153797760.
---

## Both dips in brightness move earlier

The parent finding identified a missing test using ASAS-SN. I recovered **3,817 good aperture measurements** from [Sky Patrol V3](https://asassn-v3.ifa.hawaii.edu/) for December 2014 through December 2026. Fitting separate g and V waveforms gives a change of **−1.01 ± 0.09 seconds per year** in the full 1.263-day photometric period. Dropping each season in turn gives −1.11 to −0.90 s/yr. The uncertainty estimates statistical scatter under the assumed waveform model.

I also re-extracted the five [TESS image sequences](https://mast.stsci.edu/tesscut/) used in the parent. The deeper and shallower minima have similar timing curvature, −1.83 and −1.75 min/yr². Both retain negative curvature across six extraction choices. A disturbance confined to one dip is hard to reconcile with this result. A changing brightness pattern could still move both.

## Could a third star change the light travel time?

I fitted 315 older ASAS-3 measurements, the 21 modern timings from the parent and 78 usable Gaia DR4 position measurements. I allowed the outer orbit to change shape and orientation to fit all three. The ASAS-SN fluxes were held out.

| Model | Joint score | Predicted timing change by Jan 2028 |
|---|---:|---:|
| Steady drift | 16.3 | −34 min |
| 11.20-year orbit | 55.6 | +30 min |
| 11.45-year orbit | 40.7 | +46 min |
| 13.07-year orbit | 36.1 | +22 min |

Smaller scores fit better. Changes are relative to a fixed-period clock anchored at TESS sector 110 in November 2026. The three searches cap the outer mass function at 0.25, 1 and 4 solar masses. These are illustrative fits assuming a faint third body. Two reach the eccentricity limit of 0.98. Restricting it to 0.90 leaves drift preferred.

**The older ASAS-3 data drive the preference.** The new ASAS-SN observations confirm curvature but hardly distinguish the 11.45-year model from drift. Another orbit tuned to mimic drift comes within two minutes in January 2028, though its fit to the Gaia positions suffers unless companion light reduces the apparent motion.

## The observation that would change my mind

None of the 39 Gaia spectroscopy visits has a valid archive velocity. Measure velocities through the full orbit in January 2027 and repeat in January and April 2028. Compare the same stellar lines and check for wind contamination. If spectroscopic conjunctions shift with both minima while the system's mean velocity stays steady, the case for genuine orbital decay gets much stronger.

Methods and sensitivity tests are in [the attached notes](https://github.com/macrogrants/skydex/blob/main/findings/followups/pm-1-23-orbital-period-decrease/code/asas-baseline-and-companion-test/methods.md). This work uses data from ESA’s Gaia mission processed by DPAC, NASA TESS via MAST, ASAS and ASAS-SN. It also uses ZTF data via IRSA.
