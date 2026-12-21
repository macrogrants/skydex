---
id: desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1
name: "DESI DR1 x Euclid DR1 Compact Red Quasars as Low-z Little Red Dot Analog Candidates and Dual-Grism Broad Halpha in EUC-LRD-1"
short_description: "7 compact red DESI DR1 x Euclid DR1 quasars (0/7 SkyDex LRD overlaps), led by EUC-LRD-1 dual-grism broad Halpha (A·E2)"
subtitle: "DESI DR1 + Euclid DR1 NISP/VIS + LoTSS DR3 + RASS · EUC-LRD-1 Halpha A · E2 | EUC-LRD-1 A · E1 | 7-QSO Catalog A · E1 | #2-#7 B · E1"
claim: "Cross-matching DESI DR1 QSO spectra (Wu & Shen 2026) with Euclid DR1 VIS/MER and NISP BGS+RGS slitless spectroscopy yields a seven-object pilot catalog of compact red quasars at z = 0.262453-1.472725 with zero overlaps in macrogrants/skydex LRD findings (23,567 findings + 14 open PRs through 2026-12-20 16:22:45 UTC) and 0/27 vs Lin+2026 (A · E1 · [POP]). The lead target, EUC-LRD-1 (DESI 39633463535469116 / Euclid DR1 2716777246670135415, z = 0.959829, DEEP), shows a persistent extracted 1D broad Halpha excess across both Euclid NISP grisms (BGS000 and RGS000/180): joint FWHM = 6343.6 +/- 576.1 km/s, flux = 111.22 +/- 8.84 x 10^-17 erg s^-1 cm^-2, Delta BIC = +159.59 vs narrow lines and +78.39 vs a multi-line kinematic outflow rival (sigma <= 1100 km/s; +29.64 at <= 1800 km/s), 0/99 local signed block nulls, 7/7 BGS and 24/25 RGS positive single-dither fits (11/11 RGS180; same 7/7 & 24/25 in signed broad+narrow Halpha+[N II] controls; PTGID 11883 artifact -5857.76 rchi2=435.31 disclosed), and weak DESI Hbeta (4-model envelope 1.06-2.02 sigma, R = 2.58-4.86 unscaled / 2.06-5.83 at 0.8-1.2x; A · E2 · [PHYS] for the extracted dual-grism broad Halpha excess; A · E1 · [OBJ] as a low-z LRD analog candidate, since a reddened QSO + host remains viable). Six companion candidates EUC-LRD-2..7 are individually evaluated at B · E1 · [OBJ], with LoTSS DR3 144 MHz detections on 3/7 (#2 0.476 mJy, #4 2.527 mJy, #7 6.748 mJy) and primary RASS rate95 limits on 7/7. All four Scale v1.0 classifications are confirmed across GPT-6.3 Astra (max) R2-R3 audits (73/73 byte-exact cold replay, 273/273 JSON-CSV parity, 258,048 single-step classifier promotions with 0 regressions; all R3 technical/editorial notes disclosed verbatim)."
claim_type: characterization
status: candidate
known_host: true
kind: low-z-little-red-dot-analog
uat:
  - "Active galactic nuclei"
  - "Quasars"
  - "Supermassive black holes"
  - "Infrared spectroscopy"
moving: false
hunt: low-z-little-red-dots
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1"
coords:
  ra_deg: 271.677724
  dec_deg: 67.013553
identifiers:
  - "EUC-LRD-1"
  - "DESI 39633463535469116"
  - "Euclid DR1 2716777246670135415"
  - "DESI 39633390885930828"
  - "DESI 39633453863404999"
  - "DESI 39633369192990343"
  - "DESI 39633430664710355"
  - "DESI 39633445353161113"
  - "DESI 39633507303032729"
images:
  figure: findings/assets/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/fig2_joint_desi_nisp_spectra.webp
  crosshair: false
  scale_label: "Joint DESI DR1 + Euclid DR1 NISP BGS/RGS spectroscopy showing dual-grism broad Halpha in EUC-LRD-1 (FWHM = 6343.6 +/- 576.1 km/s, Delta BIC = +159.59/+78.39) and companion NIR lines"
  cutout_label: "Euclid VIS PSF Morphology, Joint DESI+NISP Dual-Grism Spectra, Optical-IR SEDs & Broad-Line Benchmarks, and LoTSS/RASS/Null/Mass Diagnostics"
  cutouts:
    - src: findings/assets/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/fig1_euclid_vis_psf_morphology.webp
      label: "Euclid DR1 VIS 0.10 arcsec/px PSF-vs-Sersic decomposition (n=1 and fixed-box n=3) and idealized VIS resolution degeneracy test (816 pc at 0.10 arcsec)"
    - src: findings/assets/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/fig2_joint_desi_nisp_spectra.webp
      label: "EUC-LRD-1 dual-grism BGS000 + RGS000/180 broad Halpha fit (6343.6 +/- 576.1 km/s), per-dither persistence (7/7 BGS, 24/25 RGS), weak DESI Hbeta envelope, and companion spectra"
    - src: findings/assets/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/fig3_vshaped_sed_and_lrds2_benchmark.webp
      label: "Rest-frame UV-optical-MIR SEDs (with censored AllWISE W3 flags) and broad-line width comparison against Lin+2026 low-z LRD benchmarks"
    - src: findings/assets/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/fig4_xray_weakness_mbh_and_null_controls.webp
      label: "Primary RASS rate95 limits, LoTSS DR3 144 MHz forced/integrated fluxes (3/7 detected), local signed 0/99 block nulls, and black-hole mass comparison"
summary_rows:
  - label: euc-lrd-1 halpha (dual-grism)
    value: "6343.6 +/- 576.1 km/s · A · E2 · [PHYS]"
    dim: "BGS+RGS Delta BIC +159.59 (N) / +78.39 (O); 0/99 local block nulls; 7/7 BGS & 24/25 RGS positive (11/11 RGS180)"
  - label: euc-lrd-1 (analog candidate)
    value: "z = 0.959829 · A · E1 · [OBJ]"
    dim: "Compact VIS (f_PSF 0.820 n=1 / 0.780 n=3), weak DESI Hbeta (1.06-2.02s, R=2.58-4.86); reddened QSO+host viable"
  - label: 7-qso pilot catalog
    value: "z = 0.262-1.473 · A · E1 · [POP]"
    dim: "0/7 SkyDex LRD overlaps (16:22 UTC), 0/27 vs Lin+2026; 3/7 LoTSS DR3 144 MHz (#2, #4, #7); 7/7 RASS rate95"
  - label: euc-lrd-2..7 (companions)
    value: "6 individual candidates · B · E1 · [OBJ]"
    dim: "Each evaluated individually with object-specific unmet E2 gates (band edge, SPE flag, radio, host, or UV slope)"
---

## Summary

We present a seven-object pilot catalog of compact red `DESI DR1 x Euclid DR1` quasars (`z = 0.262453-1.472725`) for **`/hunt: low-z-little-red-dots`**, with **zero overlaps** against `macrogrants/skydex` LRD entries (`23,567` findings + `14` open PRs through `2026-12-20 16:22:45 UTC`) and `0/27` vs `Lin et al. (2026)`.

- **Permanent Zenodo Archive (`v1.0.0`, 73 sealed files + Astra R1-R3 audits):** [10.5281/zenodo.25457685](https://doi.org/10.5281/zenodo.25457685)
- **Reproducible GitHub Release (`v1.0.0`):** [https://github.com/Belzedar94/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/releases/tag/v1.0.0](https://github.com/Belzedar94/desi-dr1-euclid-dr1-lowz-lrd-candidates-euc-lrd-1/releases/tag/v1.0.0)

## Audited Targets & Grades (`GPT-6.3 Astra max` R2 & R3 Confirmed)

| ID | DESI `TARGETID` | `z` | Survey | `f_PSF` (`n=1 / n=3`) | Primary Broad Line (`km/s`) | `LoTSS DR3` (`mJy`) | Audited Grade |
|---|---|---:|---|---:|---|---:|---|
| **`EUC-LRD-1`** | `39633463535469116` | `0.959829` | DEEP | `0.820 / 0.780` | NISP `BGS+RGS` `Halpha`: **`6343.6 +/- 576.1`** | `< 0.21` (`0.175` forced) | **`A · E2 · [PHYS]`** / **`A · E1 · [OBJ]`** |
| `EUC-LRD-2` | `39633390885930828` | `0.840563` | WIDE | `0.927 / 0.901` | Wu&Shen `Hbeta`: `3827.0 +/- 46.0` (RGS edge) | **`0.476`** | `B · E1 · [OBJ]` |
| `EUC-LRD-3` | `39633453863404999` | `1.472725` | DEEP | `0.840 / 0.794` | NISP `RGS` `Halpha` (marg.): `7436.5 +/- 2192.6` | `< 0.21` | `B · E1 · [OBJ]` |
| `EUC-LRD-4` | `39633369192990343` | `0.376391` | WIDE | `0.800 / 0.755` | DESI `Halpha`: `2856.3 +/- 24.5` (`PaB 2172.6`) | **`2.527`** | `B · E1 · [OBJ]` |
| `EUC-LRD-5` | `39633430664710355` | `0.326615` | DEEP | `0.655 / 0.550` | DESI `Halpha`: `5799.3 +/- 59.3` | `< 0.21` | `B · E1 · [OBJ]` |
| `EUC-LRD-6` | `39633445353161113` | `0.304752` | WIDE | `0.723 / 0.637` | DESI `Halpha`: `5216.7 +/- 49.8` | `< 0.21` | `B · E1 · [OBJ]` |
| `EUC-LRD-7` | `39633507303032729` | `0.262453` | WIDE | `0.944 / 0.927` | DESI `Halpha`: `4323.0 +/- 22.3` (`PaB 3495.7`) | **`6.748`** | `B · E1 · [OBJ]` |

## Dual-Grism `EUC-LRD-1` Evidence & Transparent R3 Referee Disclosures

In **`EUC-LRD-1`**, independent Cholesky-whitened joint fitting across `204` NISP pixels (`109 BGS + 95 RGS`) confirms a broad `Halpha` excess (`FWHM = 6343.6 +/- 576.1 km/s`, `Delta BIC = +159.59` vs narrow lines and `+78.39` vs a `<= 1100 km/s` outflow rival; `+29.64` at `<= 1800 km/s`; `0/99` local signed block nulls conditional on candidate and covariance). Per-dither persistence passes in **`7/7` `BGS000` and `24/25` `RGS` exposures (`11/11` `RGS180`)**, both in raw fits and in signed broad+narrow `Halpha+[N II]` controls (`PTGID 11883` is a single detector artifact at `-5857.76`, `rchi2=435.31`; leave-11883-out `RGS = 126.41`, `RGS000 = 121.70`). DESI `Hbeta` is weak across four continuum models (`1.06-2.02 sigma`, `R = 2.58-4.86` unscaled / `2.06-5.83` at `0.8-1.2x`).

Three rounds of independent `GPT-6.3 Astra (max)` audits (archived verbatim in GitHub/Zenodo) verified `73/73` cold-replay outputs (`rc = 0`, `0` warnings, `273/273` JSON-CSV parity, `258,048` single-step classifier promotions with `0` regressions) and confirmed all four grades. Key R3 errata are disclosed transparently: (1) pilot pool is `65 + 129 = 194` (Branch B `TOP 5000` pilot vs `18,793` untruncated; measured `_survey` `PLP` counts are `33/187 < 0.45` and `31/187 < 0.35` with `7` missing DEEP values imputed as `0` in `step29`, leaving the `194` set unchanged); (2) live ESA `_survey` `3"` cones find `8` MER neighbors across `6` fields (`EUC-LRD-1`: `2716774584670140030` at `1.703"`, `J=2.52 uJy`; plus `#3, #5, #6, X2, X3` at `1.32-2.67"`); (3) exact table values above correct minor `REPORT.md` typos (`#3` `7436.5 +/- 2192.6 km/s`, `X1/X2/X3` `2143.0/2156.4/2143.0 A` gaps, VIS `0.06"` simulation `0.8195`, and `euclid-dr1-six-compact-reddened-agn` adjacent without the `hunt` tag); and (4) minor 1:1 plot polish notes (`fig2` bridges 8 DESI pixel gaps and clips 1 DESI outlier in `#4`; small legend touches in `fig1-fig4`) remain logged in `ASTRA_AUDIT_EUCLID_DESI_LOWZ_LRDS_R3.md`.
