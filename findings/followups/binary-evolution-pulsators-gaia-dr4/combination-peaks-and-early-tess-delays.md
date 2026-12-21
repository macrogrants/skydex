---
parent: binary-evolution-pulsators-gaia-dr4
id: combination-peaks-and-early-tess-delays
title: Gaia spectra and eight earlier TESS sectors test two possible stripped stars
kind: follow-up
author: Joshua Wolk (@WoshuaJolk), with OpenAI Codex
date: '2026-12-19'
summary: Gaia velocity predictions reduce pulse timing scatter in eight more TESS sectors. A new calcium-line reduction recovers both short periods, though V0739 Pup is sensitive to one visit. Neither pulsator has a measured dynamical mass.
evidence:
- label: V1047 Cas
  value: Three earlier sectors, rms 32.1 → 20.1 s, measured scale 0.95
- label: V0739 Pup
  value: Five earlier sectors, rms 30.4 → 18.5 s, measured scale 1.07
- label: Median sum / extra in flux
  value: 0.80 and 0.84 versus 0.16–0.55 for ten comparison stars
plot:
  mode: scatter
  x_label: Timing scatter before prediction (s)
  y_label: Timing scatter after prediction (s)
  series:
  - label: Earlier sectors
    color: '#17776f'
    style: points
    points:
    - - 22.300661
      - 18.253823
    - - 35.286483
      - 24.912487
    - - 34.332999
      - 16.16213
    - - 27.598825
      - 14.02999
    - - 40.75807
      - 22.545686
    - - 27.942137
      - 20.625191
    - - 23.182397
      - 14.072508
    - - 31.192999
      - 19.738384
  - label: Sectors used in parent
    color: '#cf632a'
    style: points
    points:
    - - 36.380689
      - 27.602213
    - - 34.129048
      - 21.276689
    - - 44.245091
      - 28.800109
    - - 28.262412
      - 15.066889
    - - 32.153864
      - 12.058223
    - - 30.889369
      - 18.334329
  - label: Equal scatter
    color: '#4b6bb2'
    style: line
    points:
    - - 10.0
      - 10.0
    - - 45.0
      - 45.0
images:
  figure: findings/followups/binary-evolution-pulsators-gaia-dr4/assets/combination-peaks-and-early-tess-delays/calcium.png
  figure_caption: Calcium velocities after fitting pulsations. The two outlined points show alternative velocities from one V0739 Pup spectrum.
reproduce:
  command: uv run --no-project --python 3.12 --with asassnV3==0.3.8 --with numpy==2.5.5 --with scipy==1.18.1 --with pandas==3.1.2 --with astropy==8.0.3 --with requests python findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/run.py
  files:
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/audit.csv
    label: audit.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/baseline.py
    label: baseline.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/blind.py
    label: blind.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/ca.py
    label: ca.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/calcium.csv
    label: calcium.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/chunks.csv
    label: chunks.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/components.py
    label: components.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/delays.csv
    label: delays.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/early.py
    label: early.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/extended.py
    label: extended.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/gaia.py
    label: gaia.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/ground.csv
    label: ground.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/ground.py
    label: ground.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/harmonics.csv
    label: harmonics.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/historical.csv
    label: historical.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/influence.csv
    label: influence.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/influence.py
    label: influence.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/mass.py
    label: mass.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/masses.csv
    label: masses.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/methods.md
    label: methods.md
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/modes.csv
    label: modes.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/modes.py
    label: modes.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/orbit.py
    label: orbit.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/peaks.csv
    label: peaks.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/phases.csv
    label: phases.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/pulses.py
    label: pulses.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/qlp.py
    label: qlp.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/run.py
    label: run.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/scan.csv
    label: scan.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/season.csv
    label: season.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/secondary.csv
    label: secondary.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/secondary.py
    label: secondary.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/secular.csv
    label: secular.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/secular.py
    label: secular.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/specinfo.py
    label: specinfo.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/stars.json
    label: stars.json
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/targets.py
    label: targets.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/timing.py
    label: timing.py
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/velocities_new.csv
    label: velocities_new.csv
  - path: findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/wide.csv
    label: wide.csv
  data_inputs: Gaia DR4 velocities and periods from Cătălin’s tables, 77 MAST QLP TESS light curves, ASAS-SN V3 for 12 sources in targets.py, ASAS-3 075127-4136.2. Gaia DR4 epoch spectra and RVS velocity flags for sources 417906781837888896 and 5535693054726123136, plus the parent position table.
---

## Can the pulsations and the spectra tell the same story?

Cătălin's finding predicts something quite specific. As each star moves away from us and comes back, the extra distance should delay its pulses by tens of seconds. I used the Gaia velocities to predict those delays and tested eight earlier [TESS sectors](https://archive.stsci.edu/hlsp/qlp) outside the parent timing table. I kept the predicted amplitude and phase fixed. **Timing scatter fell in every additional sector**, including when I changed the time bins from one to 1.5 days.

| Star | Extra sectors | Scatter before → after | Strongest TESS timing period, 5–40 day search |
|---|---|---:|---:|
| V1047 Cas | 17, 18, 57 | 32.1 → 20.1 s | 12.082 d |
| V0739 Pup | 7, 8, 34, 35, 61 | 30.4 → 18.5 s | 20.233 d |

The period search used all 14 sectors with free orbital phase, amplitude and period. Pup also has an almost equally strong 19.69-day peak. Cas needs the more precise velocity period to extrapolate over years.

## The 20-day orbit in the spectra

I remeasured three calcium lines in 117 [Gaia DR4 epoch spectra](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_spectroscopy/ssec_dm_rvs_epoch_spectrum.html). These are the visits underlying the archive velocities. The parent flagged a failure to recover Pup's catalog orbit in a broad search of those velocities.

With a ±160 km/s window for measuring each visit, the strongest peaks over 1.5–300 days occur at 12.09 and 20.25 days. Expanding the window to ±250 km/s changes **one** Pup measurement from −42 to +242 km/s. A 1.93-day peak then wins. Using velocity ranks to limit the influence of extreme values restores the 20-day peak in 38 of 40 leave-one-out tests. Cas retains the 12-day peak in all 77. At the adopted periods, fitting the spectra jointly gives circular velocity amplitudes of 73.6 and 56.5 km/s.

## What remains uncertain

A comparison star, TIC 201252114, has an even stronger periodic timing signal. Interpreting the main harmonic as orbital motion predicts 123 km/s, while fitting Gaia velocities gives only 2.3 km/s. A changing pulse shape can be deceptive.

Both candidates' pulsations have sped up recently. Two of ten comparison stars show faster decreases in ASAS-SN g. Neither that trend nor the unusually strong combination peaks establish low mass. I found no convincing second set of calcium lines, and the inferred inclinations depend strongly on companion light. High-resolution spectra of Cas at opposite orbital quadratures would be my first choice to look for the companion.

Methods and sensitivity tests are in [the attached notes](https://github.com/macrogrants/skydex/blob/main/findings/followups/binary-evolution-pulsators-gaia-dr4/code/combination-peaks-and-early-tess-delays/methods.md). This work uses data from ESA’s Gaia mission processed by DPAC, NASA TESS via MAST, ASAS and ASAS-SN.
