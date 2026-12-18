---
id: "tess-cvz-extended-kilonova-null"
name: "TESS Extended-Mission (Sectors 56–98) Difference-Imaging Kilonova Search Across 25 Nearby CVZ Galaxies"
short_description: "379 TESS galaxy-sectors (28.3 gal-yr, ZTF-blind South CVZ): 146/146 triggers vetted, SN 2018fhw recovered, 0 kilonovae"
claim: "A difference-imaging AT 2017gfo matched-filter kilonova search across 379 TESS FFI galaxy-sectors (28.31 gal-yr; 21.22 effective gal-yr; 10.38 effective MWEG-yr) in 25 massive nearby (11.9–32.4 Mpc) North and South CVZ galaxies yields 0 vetted kilonovae after multi-galaxy coincidence (117/146), spatial/edge (20/146), and raw 7x7 difference-image monopole-vs-dipole vetting (9/9), setting a calibrated 95% CL rate limit of <0.289 MWEG^-1 yr^-1."
hunt: kilonovae-in-tess
topic: transients
kind: kilonova-null-constraint
status: finding
discoverer: "Wilson Ching Wai Fung (@wilsoncwfung)"
discovered: "2026-12-18"
survey: "NASA TESS"
data_release: "STScI MAST TESScut Full-Frame Images (Sectors 1–98; emphasis on 200s Sectors 56–98)"
known_check: "2026-12-18 · Mo et al. 2023 (arXiv:2302.04881, O3 Sectors 10–26), Vallely et al. 2019 (SN 2018fhw), IMCCE SkyBoT, Skydex kilonovae-in-tess (0 prior submissions) · First Skydex submission for kilonovae-in-tess; extends beyond Mo+2023 into untouched 2022–2026 200-second Extended Mission Sectors 56–98 including 15 deep Southern CVZ hosts (Dec < -55 deg) completely outside ZTF and Pan-STARRS."
ra: 71.42725
dec: -59.24729
coordinates_note: "Representative coordinates of primary South CVZ host NGC 1672 (d = 19.1 Mpc, 44 TESS sectors) within the 25-galaxy North and South TESS CVZ sample."
identifiers:
  - "NGC 1672"
  - "SN 2018fhw"
uat:
  - "Neutron stars"
  - "Transient sources"
  - "Time domain astronomy"
reported_to: "Zenodo DOI 10.5281/zenodo.25381431; Skydex open hunt kilonovae-in-tess"
reproduce:
  command: "python findings/code/tess-cvz-extended-kilonova-null/reproduce_rate_limit.py"
  files:
    - "findings/code/tess-cvz-extended-kilonova-null/summary.json"
    - "findings/code/tess-cvz-extended-kilonova-null/reproduce_rate_limit.py"
assets:
  - path: "findings/assets/tess-cvz-extended-kilonova-null/figure.webp"
    caption: "Top-left: Host distance vs AT 2017gfo effective monitoring time across 25 nearby North and South CVZ galaxies (marker area proportional to L_B/L_MW). Top-right: Artifact elimination funnel (146 raw -> 29 unique-epoch -> 9 on-galaxy -> 0 vetted). Bottom-left: Blind positive-control recovery of SN 2018fhw (T=16.8, +47σ, pure 12.6x monopole) contrasted against rejected pointing-drift dipole NGC 1796 S061 (1.1x) and 13.7d CCD-strap Earthshine glint NGC 6236 S075. Bottom-right: Real-lightcurve AT 2017gfo injection-recovery efficiencies across all 379 galaxy-sectors and 95% CL rate limits."
code:
  - path: "findings/code/tess-cvz-extended-kilonova-null/summary.json"
    description: "Complete 25-galaxy exposure ledger, 379-sector efficiency summary, SN 2018fhw control metrics, and 9-survivor monopole-vs-dipole forensic table."
  - path: "findings/code/tess-cvz-extended-kilonova-null/reproduce_rate_limit.py"
    description: "Standalone script reproducing the exact MWEG-weighted exposure and 95% CL volumetric kilonova rate limit."
summary:
  - label: "CVZ sample & sectors"
    value: "25 galaxies (11.9–32.4 Mpc; 15 South ZTF-blind), 379 valid sectors"
  - label: "Effective monitoring"
    value: "28.31 gal-yr total (21.22 eff AT 2017gfo gal-yr; 10.38 eff MWEG-yr)"
  - label: "Artifact vetting"
    value: "146 raw -> 117 multi-gal coincident, 20 edge/off-gal, 1 strap, 8 dipoles"
  - label: "Positive control"
    value: "SN 2018fhw (S001) blindly recovered at T=16.79 (+46.6σ, 12.6x monopole)"
  - label: "95% CL KN rate limit"
    value: "< 0.289 MWEG^-1 yr^-1 (< 3.35e6 Gpc^-3 yr^-1, AT 2017gfo-like)"
---

## Overview

Prior TESS Full-Frame Image (FFI) kilonova searches focused on LIGO/Virgo O3 gravitational-wave localization windows during Sectors 10–26 (Mo et al. 2023). Here I present the first systematic difference-imaging kilonova search targeting **untouched 200-second Extended Mission Sectors 56–98 (2022–2026)** across **25 massive nearby galaxies (`d = 11.9–32.4 Mpc`)** in the North and South TESS Continuous Viewing Zones (CVZs), including **15 deep Southern hosts (`Dec < -55°`, e.g., `NGC 1672`, `NGC 1559`, `NGC 1553`, `NGC 1566`, `NGC 1796`)** completely outside ZTF and Pan-STARRS footprints.

## Difference-Imaging Pipeline & Positive Control

From Siena Galaxy Atlas 2020 (`sga2020.ellipse`) cross-matched with STScI MAST TESScut, I extracted `7 × 7` pixel (`147" × 147"`) FFI cubes across **379 valid galaxy-sectors** (`28.31 galaxy-years` total; median 4-hour `5σ` depth `T = 16.88 AB`). Each sector underwent strict `QUALITY == 0` filtering, temporal-median difference imaging, outer-ring sky subtraction, 4-hour median binning, and an `AT 2017gfo` matched-filter scan (`0.6 d` rise, `2.8 d` decay). Synthetic `AT 2017gfo` injections (`M_T = -15.8`) directly into every sector's real lightcurve yield **`21.22` effective `galaxy-years`** (**`10.38` effective `MWEG-years`**, normalized to `M_B,MW = -20.4`).

Running the identical pipeline blindly on Sector 1 Type Ia supernova **`SN 2018fhw` (`ASASSN-18tb`)** recovered it at `T = 16.79` (`+46.6σ`) as a clean central **positive monopole** (central `3 × 3` peak-to-trough ratio **`12.6×`**), establishing an empirical morphological benchmark against instrumental artifacts.

## Multi-Galaxy Coincidence & Difference-Image Vetting

- **Multi-galaxy simultaneous coincidence veto (`117/146` killed, `80.1%`):** Because CVZ galaxies share simultaneous TESS camera epochs, flagging triggers recurring within `|Δt| <= 2.5 d` across `>= 2` independent galaxies cleanly eliminated spacecraft-wide Earthshine and momentum-dump glints, leaving 29 unique-epoch triggers.
- **Spatial, edge, and background vetting (`20/146` killed):** Eliminating off-galaxy border peaks, sector-boundary ramps (`< 1.5 d`), and high-background frames left **9 final on-galaxy candidates** (all with 0 IMCCE SkyBoT asteroid matches within `180"`).
- **Direct `7 × 7` difference-image monopole audit (`9/9` refuted):** `NGC 6236 S075` is a `13.7 d` orbital-period CCD-strap Earthshine glint illuminating half the cutout uniformly (`+4,500 e-/s`). All 8 remaining triggers (`NGC 6015 S058`, `NGC 1566 S031`, `NGC 1796 S061`, `NGC 1672 S005`, `NGC 6217 S078`, and recurrent `UGC 10803` in `S056/S057/S076`) exhibit equal-amplitude positive/negative nuclear pointing-drift dipoles (`monopole ratio = 0.77–3.18×` vs `12.6×` for `SN 2018fhw`).

## Calibrated 95% CL Rate Limit

With **0 vetted kilonovae** over `10.38` effective `MWEG-yr` (`ρ_MWEG = 0.0116 Mpc⁻³`), the 95% CL upper limit on `AT 2017gfo`-like kilonovae is **`< 0.289 MWEG⁻¹ yr⁻¹`** (**`< 3.35 × 10⁶ Gpc⁻³ yr⁻¹`**). Full galaxy tables, per-sector efficiencies, and forensic dispositions are archived in `findings/code/tess-cvz-extended-kilonova-null/summary.json`.
