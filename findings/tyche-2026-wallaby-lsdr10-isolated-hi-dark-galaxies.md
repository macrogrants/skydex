---
id: tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies
name: "WALLABY J123905-022950, J130810+044441 & J131011-112257: Three Isolated HI-Dark & Ultra-LSB Galaxies"
batch_count: 3
short_description: "3 isolated ASKAP WALLABY 30-arcsec HI-dark and ultra-LSB galaxies in DESI LS-DR10 (M_HI/L_r > 63 to > 324)"
claim: "A strictly zero-overlap, direct-pixel DESI Legacy Surveys DR10 census of 3,454 ASKAP WALLABY Pilot DR1 + PDR2 30-arcsecond interferometric 21-cm HI detections (0.0% overlap with all 1,840 published Skydex findings and all 7 prior hi-dark-galaxies submissions; live control WALLABY J132506-212109 recovered at mu_g,3sig = 27.92 mag arcsec^-2; 435/435 HTTP 200 direct native-0.262 arcsec/px cutout measurements with zero Silent-NULL drops) identifies three high-latitude, radio-quiet (NVSS = 0.0 mJy within 90 arcsec), strongly isolated (nearest 3D HECATE/2MRS/WALLABY neighbor at 1.38-1.83 Mpc within |dv| < 400 km/s) HI-dark and ultra-low-surface-brightness galaxy candidates: (1) Tier-1 Gold starless HI-dark galaxy candidate WALLABY J123905-022950 (NGC 4636 TR1, v_opt = 6,949 km/s, W50 = 195.4 km/s, SNR_int = 10.69, log M_HI = 9.74, r_15 > 21.40, mu_g,3sig = 28.22 / mu_r,3sig = 27.46 mag arcsec^-2, M_HI/L_r > 278.6, 3D isolation = 1,391 kpc); (2) Tier-2 Silver starless HI-dark candidate WALLABY J130810+044441 (NGC 4808 TR1, v_opt = 5,850 km/s, W50 = 109.2 km/s, SNR_int = 12.77, log M_HI = 9.64, r_15 > 21.44, mu_r,3sig = 27.50, M_HI/L_r > 324.4, 3D isolation = 1,384 kpc; single-release nTR=1 caveat pending raw 3D cube half-split confirmation); and (3) Tier-2 Silver ultra-faint HI-dominated LSB dwarf WALLABY J131011-112257 (NGC 5044 TR3, v_opt = 7,258 km/s, W50 = 42.2 km/s, SNR_int = 8.60, log M_HI = 9.51, r_ap10 = 20.78, mu_r,3sig = 27.98, M_HI/L_r = 63.4, 3D isolation = 1,825 kpc), while transparently documenting 28 vetted tidal-debris, radio-continuum, AllWISE, arXiv prior-art, and off-center beam-ring rejections."
claim_type: candidate
kind: hi-dark-and-ultra-lsb-galaxies
uat:
  - H I line emission
  - Neutral hydrogen clouds
  - Low surface brightness galaxies
  - Galaxy dark matter halos
moving: false
hunt: hi-dark-galaxies
discoverer: "Chris Korhonen (@ckorhonen)"
orcid: "0009-0005-5840-6649"
discovered_date: "2026-12-21"
reported_to: "not yet"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 63
  survey: legacy
  blink_surveys:
    - legacy
    - unwise
  scale_label: '20" (~9.6 kpc at 99 Mpc)'
  figure: "findings/assets/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/summary_figure.webp"
  figure_caption: "Five-panel optical and physical audit of the 3 isolated ASKAP WALLABY PDR2 x DESI LS-DR10 HI-dark and ultra-LSB candidates. Top (A-C): Native 0.262 arcsec/px DESI LS-DR10 g,r,z cutouts (62.9 x 62.9 arcsec, N up, E left) for Tier-1 Gold WALLABY J123905-022950 (A), Tier-2 Silver WALLABY J130810+044441 (B), and Tier-2 Silver WALLABY J131011-112257 (C), overlaid with 30-arcsec WALLABY HI beam circles (cyan dashed) and 10-arcsec inner apertures (solid). Bottom (D-E): Gas-to-light ratio M_HI/L_r (15-arcsec aperture) vs. 3D neighbor isolation distance d_3D (D) and log(M_HI/M_sun) vs. 3-sigma LS-DR10 surface-brightness limit mu_r,3sig (E) across all 31 screened WALLABY sources, cleanly separating the 1 Gold and 2 Silver isolated finalists from 11 beam-ring rejects (open squares), 17 Step 2 tidal/NVSS/AllWISE/arXiv vetoes (red crosses), and the live positive control WALLABY J132506-212109 (purple triangle)."
coords:
  ra_deg: 189.774604
  dec_deg: -2.497272
  epoch_mjd: null
identifiers:
  - "WALLABY J123905-022950"
  - "WALLABY J130810+044441"
  - "WALLABY J131011-112257"
credit:
  observed_by: "ASKAP WALLABY Survey Team (Pilot DR1 & PDR2 via CASDA), DESI Legacy Imaging Surveys DR10 (Blanco DECam), GALEX, AllWISE, NRAO NVSS, and ESA Gaia DR3"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen), Project Tyche"
data:
  survey: "ASKAP WALLABY PDR2 & Pilot DR1 (CASDA TAP), DESI Legacy Surveys DR10, GALEX GR6/7, AllWISE, NVSS, Gaia DR3, HECATE v1.1, 2MRS, GLADE+"
  release: "Public archival releases (WALLABY PDR2 v01 / LS-DR10 / GALEX AIS / AllWISE / NVSS / Gaia DR3)"
  usage_rules: "All ASKAP WALLABY PDR1/PDR2, DESI Legacy Surveys DR10, GALEX, AllWISE, NVSS, and Gaia DR3 products are public open-access archives."
known_check:
  checked_date: "2026-12-21"
  sources: "All 7 prior Skydex hi-dark-galaxies submissions (alfalfa-lsdr10-hi-udgs-and-dark-halos, euclid-dr1-meerkat-fornax-41hi-clouds, fashi-dr2-lsdr10-hi-udgs-and-dark-halos, fashi-wallaby-twelve-hi-dark-and-almost-dark, hi-dark-apertif-fashi-wallaby-census, lsdr10-southern-cluster-outer-halo-lsb-udgs, wallaby-four-isolated-hi-dark-halos); all 1,840 Skydex findings; HECATE v1.1; 2MRS; GLADE+; SIMBAD CfA TAP; arXiv API"
  result: "Strictly 0.0% overlap with all 1,840 Skydex findings and all 7 prior hi-dark-galaxies submissions (>= 180 arcsec clearance from all 65 prior HI coordinates). All 3 finalists have 0 arXiv papers, 0 NVSS continuum sources within 90 arcsec, and 0 luminous 3D galaxy neighbors within 1.38 Mpc."
summary_rows:
  - label: Zero-overlap census
    value: "3,454 WALLABY -> 435 LS10"
    dim: "0.0% Skydex overlap; 0 HTTP Silent-NULLs; J1325-2121 control OK"
  - label: Tier-1 Gold HI-Dark
    value: "WALLABY J123905-022950"
    dim: "M_HI/L_r > 278.6, log M_HI = 9.74, mu_g = 28.22, 1,391 kpc iso"
  - label: Tier-2 Silver Isolated
    value: "J1308+0444 & J1310-1122"
    dim: "M_HI/L_r > 324.4 (nTR=1 caveat) & 63.4 (LSB); 1.38-1.83 Mpc iso"
  - label: Audit rejections
    value: "28/31 vetoed transparently"
    dim: "11 beam-ring contaminants + 17 tidal/NVSS/WISE/arXiv vetoes"
reproduce:
  repo: "https://doi.org/10.57967/hf/12508"
  command: "python3 findings/code/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/reproduce.py"
      label: "Pure-stdlib offline verifier checking all 3 finalists, 28 audit-table rejections, live control recovery, zero Silent-NULLs, and M_HI recomputation."
    - path: "findings/code/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/catalog_finalists.csv"
      label: "Machine-readable catalog of the 3 isolated Gold and Silver WALLABY x LS-DR10 finalists."
    - path: "findings/code/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/audit_vetoes_and_rejects.csv"
      label: "Complete 28-object audit ledger of Step 2 deterministic vetoes and Step 3 off-center beam-ring rejections (outside batch_count)."
    - path: "findings/code/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/summary.json"
      label: "Strict RFC 8259 JSON summary of funnel counts, live positive control calibration, and finalist parameters."
---

## Summary

We conducted a strictly zero-overlap, direct-pixel **DESI Legacy Surveys DR10** (`g, r, z`) census of the **ASKAP WALLABY Pilot DR1 + PDR2** 30-arcsecond interferometric 21-cm H I archive (`3,454` unique detections across `NGC 5044 TR1-TR3`, `Hydra TR1-TR2`, `NGC 4808 TR1`, and `NGC 4636 TR1`). Prior `hi-dark-galaxies` submissions covered ALFALFA Kwon+25 clouds, MeerKAT Fornax, FASHI DR1/DR2 + Apertif, optical-only southern cluster UDGs, and only 14 WALLABY sources. Excluding all 1,840 prior Skydex findings (`>= 180"` clearance from all 65 prior HI-hunt coordinates) and screening `435/435` optically uncataloged WALLABY detections directly on native `0.262"/px` DECam FITS cutouts (zero HTTP/429 Silent-NULL errors), we isolate **three high-latitude, radio-quiet, strongly isolated (`1.38-1.83 Mpc` 3D isolation) HI-dark and ultra-LSB galaxy candidates** (`batch_count: 3`), while transparently auditing **28** rejected beam-ring, tidal-debris, radio-continuum, AllWISE, and arXiv prior-art impostors outside `batch_count`.

## Live Positive-Control Calibration & Screening Funnel

1. **Live Positive Control (`WALLABY J132506-212109`):** Recovered live from CASDA TAP prior to exclusion filtering (`v_opt = 8,165.0 km/s`, `log M_HI = 9.408`), yielding direct pixel-level LS-DR10 3-sigma limits `mu_g,3sig = 27.921` and `mu_r,3sig = 27.702 mag arcsec^-2` (matching the published Skydex benchmark to `0.02 mag arcsec^-2`).
2. **Extragalactic HI Quality & Zero-Overlap Pool:** `3,454` unique WALLABY detections -> `1,707` clean high-latitude detections (`|b| >= 20 deg`, `Dec <= +32 deg`, `qflag = 0`, `rel >= 0.90`, `SNR_int >= 6.0`, `rms <= 3.0 mJy/beam`, `v_opt >= 500 km/s`; `26` prior Skydex overlaps excluded).
3. **Catalog Pre-Screen & Direct Native-Pixel LS-DR10 Photometry:** Deduplicating multi-release TR1/TR2/TR3 rows and removing bright cataloged galaxies (`HECATE v1.1`, `2MRS`, `GLADE+ B < 18.0`) left `435` optically faint/uncataloged WALLABY sources. Every source (`435/435`, `0` HTTP errors) was measured directly on native `0.262"/px` LS-DR10 `g, r, z` FITS cutouts (`301` inside footprint), yielding `31` candidates with `M_HI / L_r >= 10`.
4. **Multi-Facility Veto & Adversarial Beam-Ring Audit:** Wide `62.9" x 62.9"` LS-DR10 multi-aperture (`5"`, `10"`, `15"`, `22"`, and `10"-25"` outer-beam ring) forensics paired with `GALEX GR6/7`, `AllWISE`, `NVSS`, `Gaia DR3`, `SIMBAD`, `arXiv API`, and 3D `HECATE + 2MRS + WALLABY` isolation vetoed `17/31` candidates deterministically (including `10` tidal-debris clouds at `d_3D < 100 kpc`, `3` NVSS continuum sources `5.6-19.2 mJy`, `5` AllWISE `W1 < 16.0` dusty/red galaxies, and `1` prior-art match `arXiv:2401.09738v1` on `WALLABY J103508-283427`). Independent scientific triage (`tyche-astro-v4.9`) rejected a further `11/14` survivors due to off-center bright galaxies sitting in the `10"-25"` outer WALLABY beam ring, leaving **1 Tier-1 Gold** and **2 Tier-2 Silver** isolated finalists.

## Isolated HI-Dark & Ultra-LSB Finalists (`batch_count = 3`)

| Tier | WALLABY Name | Field (`nTR`) | RA / Dec (deg) | `v_opt` (km/s) | `W50` (km/s) | `SNR` | `log M_HI` | `r` (15") | `M_HI/L_r` (15") | `mu_g` / `mu_r` (3σ) | 3D Iso (kpc) | NVSS |
|---|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| **Gold** | `WALLABY J123905-022950` | `NGC 4636 TR1` (`1`) | `189.7746, -2.4973` | `6,949.0` | `195.4` | `10.69` | `9.740` | `>21.40` | `>278.6` | `28.22` / `27.46` | `1,391.4` | `0.0 mJy` |
| **Silver** | `WALLABY J130810+044441` | `NGC 4808 TR1` (`1`) | `197.0434, +4.7448` | `5,849.7` | `109.2` | `12.77` | `9.639` | `>21.44` | `>324.4` | `27.92` / `27.50` | `1,383.8` | `0.0 mJy` |
| **Silver** | `WALLABY J131011-112257` | `NGC 5044 TR3` (`1`) | `197.5467, -11.3827` | `7,258.4` | `42.2` | `8.60` | `9.511` | `20.46` (`r10=20.78`) | `63.4` | `28.44` / `27.98` | `1,825.2` | `0.0 mJy` |

## Caveats & Follow-Up Priorities

- **Single-Release (`nTR = 1`) 3D Cube Verification:** All three finalists lie in single-release WALLABY PDR2 fields (`NGC 4636 TR1`, `NGC 4808 TR1`, `NGC 5044 TR3`), with `WALLABY J130810+044441` explicitly flagged at Tier-2 Silver pending raw 3D HI cube velocity half-split (`blue/red >= 3.5 sigma`) and channel-map inspection to rule out residual RFI or sidelobes.
- **Deep Optical / Interferometric Follow-Up:** Targeted `Subaru HSC` / `Rubin LSST` ultra-deep imaging (`mu_r ~ 29-30 mag arcsec^-2`) and higher-resolution `MeerKAT` / `VLA` 21-cm mapping (`5"-10"` beam) will distinguish genuinely starless dark-matter halos (`J123905-022950`, `J130810+044441`) from extreme low-surface-brightness HI-dominated dwarfs (`J131011-112257`).

## Offline Reproduction

```bash
python3 findings/code/tyche-2026-wallaby-lsdr10-isolated-hi-dark-galaxies/reproduce.py
```
