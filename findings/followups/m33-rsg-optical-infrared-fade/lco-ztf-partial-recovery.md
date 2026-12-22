---
parent: m33-rsg-optical-infrared-fade
id: lco-ztf-partial-recovery
title: Two optical surveys show a partial recovery at the M33 red supergiant
kind: follow-up
author: Wentao Li (@VictorLiwentao)
date: '2026-12-22'
summary: The unresolved source brightened by 0.44 mag in ZTF r and 0.45 mag in Las Cumbres r′ after its 2025 low. Two difference images place the change within 0.41 arcsec of the red supergiant.
evidence:
- label: Data checked
  value: 267 public ZTF and LCO images, 175 accepted series-nights
- label: Local controls
  value: 0/18 ZTF and 0/16 LCO r′ controls showed a shift as large
images:
  figure: findings/followups/m33-rsg-optical-infrared-fade/assets/lco-ztf-partial-recovery/recovery.png
  figure_caption: Partial recovery in red light, with positions of the difference peaks and local control changes.
reproduce:
  command: cd findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery && python3 replay.py && python3 check.py && python3 figure.py
  files:
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/replay.py
    label: replay.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/figure.py
    label: figure.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/check.py
    label: check.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/extract.py
    label: extract.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/archive.py
    label: archive.py
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/protocol.md
    label: protocol.md
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/windows.md
    label: windows.md
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/README.md
    label: README.md
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/requirements.txt
    label: requirements.txt
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/controls.csv
    label: controls.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/apertures.csv
    label: apertures.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/pixels.csv
    label: pixels.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/manifest.csv
    label: manifest.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/hubble.csv
    label: hubble.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/alerts.csv
    label: alerts.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/centroids.csv
    label: results/centroids.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/changes.csv
    label: results/changes.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/controls.csv
    label: results/controls.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/difference.csv
    label: results/difference.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/frames.csv
    label: results/frames.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/nights.csv
    label: results/nights.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/positions.csv
    label: results/positions.csv
  - path: findings/followups/m33-rsg-optical-infrared-fade/code/lco-ztf-partial-recovery/results/sensitivity.csv
    label: results/sensitivity.csv
  data_inputs: Public LCO and IRSA ZTF science images, Gaia DR3, Hubble Source Catalog v3, ALeRCE and LGGS. Offline tables and public image URLs included.
---

## Findings

The optical low state at LGGS J013310.71+302714.9 in M33 eased by December 2025. The [original finding](https://skydex.org/m33-rsg-optical-infrared-fade) reported a 2024–25 fade and unresolved infrared reddening. I checked later science images and independent Las Cumbres Observatory (LCO) measurements of the same position. All measurements below refer to blended light.

* Every measured red-band night in the December 2025–July 2026 window was brighter than every measured night in July–October 2025 within each survey. The median increase was **0.439 mag in ZTF r** (9 to 15 nights, 95% night-bootstrap range 0.387–0.498) and **0.452 mag in LCO r′** (3 to 5 nights, 0.306–0.562). That is roughly 50% more flux. The later LCO sample spans only December 21 to March 6.
* The recovery was partial. The later medians remained 0.179 and 0.217 mag fainter than their respective 2018–22 medians. In September–November 2026, LCO r′ was 0.193 mag fainter again across 18 nights. A camera change complicates that comparison. LCO i′ brightened by 0.609 mag from November–December 2024 to September–November 2026 (9 to 14 nights, 0.525–0.706).
* None of 18 ZTF or 16 LCO r′ local controls changed by as much in either direction over the recovery. Changing the aperture width gave increases of 0.413–0.463 mag and 0.362–0.510 mag. Restricting ZTF to field 651 gave 0.437 mag. The windows were chosen after inspecting preliminary measurements. The bootstrap describes sampling alone and omits temporal correlations, selection and systematic errors.

## Which source changed?

The positive difference peaks fitted in the red images lie 0.10″ and 0.40″ from the published position. Centering the same fixed-width model on a blue LGGS neighbor 2.19″ away increased residual RMS by factors of 7.7 and 2.3. This favors variability close to the red supergiant. Fainter Hubble catalog entries start within 0.8″, far inside the nominal 4.2″ image resolution. [Nebular emission](https://doi.org/10.3847/1538-4357/ac38ab) further complicates interpretation.

Two 2026 negative ZTF r alerts at MJD 61192.481 and 61224.472 measure deficits against a pipeline reference. Such deficits are compatible with a partial recovery. These alerts share the ZTF data. No new infrared measurement establishes whether the original reddening reversed. Resolved multi-band imaging would help separate the star from adjacent light and test whether its own color changed.

Analysis and draft by Wentao Li (@VictorLiwentao) with AI assistance from GPT-Astra 6.3.
