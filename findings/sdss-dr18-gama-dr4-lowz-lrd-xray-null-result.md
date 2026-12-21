---
id: sdss-dr18-gama-dr4-lowz-lrd-xray-null-result
name: "SDSS DR18 + GAMA DR4 + 6dFGS Low-z Little Red Dot X-Ray Null Result"
short_description: "Five-model X-ray sweep of 9,828 SDSS DR18 & GAMA DR4 broad-Balmer spectra finds 0/165 low-z LRDs and 2 open leads"
claim: "A five-model (M0-M4) joint spectroscopic, UV-optical-MIR SED, multi-observatory X-ray (eRASS1, 4XMM-DR13 + 13,243 pointed EPIC FOVs, Chandra CSC 2.1, 2SXPS, 2RXS), and 10-year NEOWISE-R + ZTF variability sweep across 9,828 untouched broad-Balmer spectra (drawn from 7,345 SDSS DR18, 2,172 non-SDSS GAMA DR4 AAOmega, and 757 6dFGS spectra at 0.05 < z < 0.58; 0% overlap with 590 excluded prior low-z LRD sky positions, minimum separation 15.39') confirms 0 / 165 X-ray-quiet candidates as X-ray-weak (Delta log L_X <= -1.0 dex, >= 2.5 sigma) compact V-shaped low-z Little Red Dots. Calibrated against an independent-generator sealed blind challenge (N = 24: 10/12 TPR = 83.3%, 0/12 FPR = 0.0%, ROC-AUC = 1.000) and real SDSS DR18 controls (N = 24: 5/8 TPR = 62.5%, 0/16 FPR = 0.0%, ROC-AUC = 0.898, TPR_gap = +0.208, max leakage delta = 0.0), forensic vetting exposes the archival X-ray depth floor, separates 5 bright eRASS1 X-ray-weak blue-optical QSOs (beta_opt = -1.28 to -0.80), eliminates 6 concrete false-positive traps (including a monotonic dust-reddened X-ray-weak QSO at -1.365 dex, an [O III]->Halpha redshift catastrophe, and a 2.64\" foreground blue-star blend), and isolates 2 visually verified compact PSF open_lead targets (SDSS J102721.77+295546.0 and SDSS J024529.43+012249.8) testable with 7-30 ks Chandra ACIS-S snapshots."
claim_type: null-result
status: candidate
kind: null-result
moving: false
hunt: low-z-little-red-dots
uat:
  - "Active galactic nuclei"
  - "Quasars"
  - "Supermassive black holes"
  - "X-ray active galactic nuclei"
  - "Spectral energy distribution"

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"
reported_to: "not yet"

identifiers:
  - "SDSS J102721.77+295546.0"
  - "SDSS J024529.43+012249.8"
  - "SDSS J144429.44+011058.0"
  - "SDSS J160641.42+272556.9"
  - "GAMAJ141533.70+025310.7"
  - "GAMAJ084819.70-015159.3"

viewer: figure
images:
  figure: "findings/assets/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/figure.webp"
  figure_caption: "Five-panel summary of the SDSS DR18 + GAMA DR4 + 6dFGS low-z Little Red Dot multi-observatory X-ray null result. (A) Raw SDSS 1D Halpha + [N II] profiles and M3 broad-line decompositions for visually verified compact PSF open leads SDSS J102721+2955 (FWHM = 8,340 km/s, Halpha/Hbeta = 5.86) and SDSS J024529+0122 (FWHM = 2,800 km/s), plus the killed redshift catastrophe SDSS J160641+2725 ([O III] 5007/4959 at true z = 0.5429 misfit as Halpha at pipeline z = 0.1768). (B) Rest-frame F_nu SEDs separating V-shaped open leads and Lin+25 J1025+1402 from killed monotonic dust-reddened QSO SDSS J144429+0110 (forced GALEX FUV/NUV to AllWISE W4 = 10 mJy). (C) L(2-10 keV) vs. L(Halpha, broad) relative to Stern & Laor (2012) and the -1.0 dex LRD threshold, showing real M1 QSO and Lin+25 LRD controls, 5 bright eRASS1 X-ray-weak blue-optical QSOs, SDSS J144429, and the archival X-ray depth floor with dashed arrows to the 7-30 ks Chandra ACIS-S depth needed for both open leads. (D) 19.2\" Legacy DR10 RGB and Tractor residual cutouts contrasting the clean PSFs of J102721 and J024529 against the killed 2.64\" SE Gaia DR3 blue-star blend in GAMAJ141533. (E) Five-model validation ROC curves for the sealed blind synthetic N = 24 challenge (AUC = 1.000, 10/12 TPR, 0/12 FPR) and real SDSS DR18 N = 24 controls (AUC = 0.898, 5/8 TPR, 0/16 FPR, TPR_gap = +0.208, 0.0 leakage)."

summary_rows:
  - label: sweep sample
    value: "9,828 broad-Balmer spectra · 165 X-ray-quiet modeled"
    dim: "7,345 SDSS DR18 + 2,172 GAMA DR4 + 757 6dFGS; 0/590 prior LRD overlap"
  - label: headline null result
    value: "0 / 165 confirmed · 6 traps killed · 2 PSF open leads"
    dim: "0 meet joint PSF + V-SED + broad Hα + Δlog L_X ≤ −1.0 dex (≥2.5σ)"
  - label: blind & real controls
    value: "Blind N=24: AUC 1.000 (10/12 TPR, 0/12 FPR)"
    dim: "Real SDSS N=24: AUC 0.898 (5/8 TPR, 0/16 FPR) · TPR gap +0.208 · 0.0 leak"
  - label: open lead #1
    value: "SDSS J102721.77+295546.0 (z = 0.3608, pure PSF)"
    dim: "FWHM 8,340 km/s · Hα/Hβ 5.86 · flat W1→W2 · needs 7–12 ks Chandra"
  - label: open lead #2
    value: "SDSS J024529.43+012249.8 (z = 0.3812, pure PSF)"
    dim: "FWHM 2,800 km/s · XMM 13.4 ks (−0.29 dex) · needs 18–30 ks Chandra"

reproduce:
  command: "python3 findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/reproduce.py"
  files:
    - path: "findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/reproduce.py"
      label: "Offline pure Python 3 stdlib verification script asserting all funnel counts, ROC-AUCs, table metrics, leakage invariance, and sealed digest integrity"
    - path: "findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/vetted_candidates.csv"
      label: "Complete spectroscopic, photometric, real X-ray exposure, and forensic disposition table for all 8 vetted targets and 5 X-ray-weak blue QSOs"
    - path: "findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/controls_and_blind_summary.json"
      label: "Machine-readable sweep funnel, 590-position exclusion summary, sealed blind N=24 unblind scores, and real SDSS DR18 N=24 control scores"
    - path: "findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/modeling_experiment.json"
      label: "Sealed modeling-experiment/v1 bundle for open lead SDSS J024529.43+012249.8 incorporating real ESA NXSA 13.4 ks XMM-Newton exposure forensics"
    - path: "findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/modeling_audit_receipt.json"
      label: "Automated modeling-audit receipt (verdict: open_lead, leakage = 0.0, unconstraining 0.71 sigma XMM null documented)"
  repo: null
  data_inputs: "SDSS DR18 SkyServer & BOSS/eBOSS 1D FITS spectra; GAMA DR4 DataCentral TAP & AAOmega spectra; 6dFGS FDR TAP; Legacy Surveys DR10 Tractor catalogs & RGB/residual cutouts; GALEX AIS & DR16Q forced UV; AllWISE & 10-yr NEOWISE-R; ZTF DR light curves; eROSITA eRASS1; ESA NXSA XMM-Newton exposures & 4XMM-DR13 (13,243 EPIC FOVs); Chandra CSC 2.1; Swift 2SXPS; ROSAT 2RXS; Gaia DR3; FIRST; Milliquas v8; SDSS DR16Q; NED."

credit:
  observed_by: "SDSS Collaboration (DR18), GAMA Survey (DR4), 6dFGS, DESI Legacy Imaging Surveys (DR10), NASA GALEX/WISE/NEOWISE, ZTF, eROSITA-DE (eRASS1), ESA XMM-Newton & Gaia (DR3), and NASA Chandra"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted five-model multi-wavelength inference and forensic vetting; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted archival sweep and independent validation; not human peer-reviewed)"

data:
  survey: "SDSS DR18, GAMA DR4, 6dFGS, Legacy Surveys DR10, GALEX, WISE/NEOWISE-R, ZTF, eRASS1, XMM-Newton/4XMM-DR13, Chandra CSC 2.1, Gaia DR3"
  release: "SDSS DR18, GAMA DR4, LS DR10, eRASS1 DR1, 4XMM-DR13, CSC 2.1, Gaia DR3"
  usage_rules: "All spectra, imaging cutouts, light curves, and multi-observatory X-ray catalogs are open public archival products"

known_check:
  date: "2026-12-19"
  sources:
    - "Master 590-position exclusion registry combining all 6 prior Skydex low-z-little-red-dots submissions, Lin et al. (2025, arXiv:2507.10659), Lin et al. (2026, arXiv:2605.21574), Ma et al. (2025, arXiv:2504.08032), and Juodzbalis et al. (2024)"
    - "Multi-observatory X-ray archives (eRASS1 Main/Hard, 4XMM-DR13 + ESA NXSA EPIC exposures, Chandra CSC 2.1, Swift 2SXPS, ROSAT 2RXS)"
    - "Gaia DR3, SDSS DR16Q, Milliquas v8, FIRST 1.4 GHz, NED, arXiv, and OpenAlex cross-matches on all 8 vetted targets"
  result: "0% overlap with the 590 excluded low-z LRD sky positions (nearest excluded object is 15.39' away). Both surviving open leads (SDSS J102721.77+295546.0 and SDSS J024529.43+012249.8) are catalogued SDSS DR16Q quasars with zero prior LRD claims, zero X-ray detections, and zero radio detections."
---

## Evidence

- **Untouched archival funnel (`0%` prior-LRD overlap):** Harvesting broad-Balmer spectra (`0.05 < z < 0.58`) across SDSS DR18 (`7,345` clean after blindly recovering/dropping `15` known LRDs), non-SDSS GAMA DR4 AAOmega (`2,172`), and untouched 6dFGS (`757`, all failing Legacy DR10 cuts) against `590` excluded sky positions (all six prior Skydex `low-z-little-red-dots` submissions plus `Lin+25`/`Lin+26`/`Ma+25`) yielded **`9,828` untouched spectra** (min separation `15.39'`). Sweeping `eRASS1`, `4XMM-DR13` (`13,243` pointed EPIC FOVs; `761` within `12'`), `Chandra CSC 2.1`, `Swift 2SXPS`, and `ROSAT 2RXS` plus Legacy DR10 Tractor checks retained `243` compact/V-shaped sources (`78` X-ray-detected removed), leaving **`165` X-ray-quiet candidates** (`113` Wave-1 + `52` Wave-2).
- **Five-model calibration & zero leakage:** Joint spectral, UV–optical–MIR SED, X-ray, and 10-yr `NEOWISE-R` + `ZTF` fits competed five hypotheses: starburst (`M0`), blue QSO (`M1`), dust-reddened X-ray-normal AGN (`M2`), compact X-ray-weak V-shaped LRD (`M3`), and transient (`M4`). On a sealed independent-generator blind challenge (`N = 24`: `12` synthetic LRDs, `12` `M0/M1/M2/M4` impostors), the engine scored **`10/12` TPR (`83.3%`)**, **`0/12` FPR (`0.0%`)**, **`ROC-AUC = 1.000`**. On real SDSS DR18 controls (`N = 24`: `8` published LRDs incl. `Lin+25` J1025+1402 & J1047+0739 vs. `16` real impostors), it scored **`5/8` TPR (`62.5%`)**, **`0/16` FPR (`0.0%`)**, **`ROC-AUC = 0.898`** (`TPR_gap = +0.208`). Sentinel leakage tests gave `max_abs_delta = 0.0` across all `24` blind, `24` real-control, and `165` candidate bidirectional folds (`UV–opt ↔ MIR–Xray–LC`).
- **Forensic null result (`0 / 165` confirmed):** ESA NXSA XMM exposure forensics, Legacy DR10 RGB/residual cutouts, 1D sky-mask audits, and forced UV/MIR photometry confirmed **`0 / 165`** X-ray-weak (`Δlog L_X ≤ −1.0 dex`, `≥ 2.5σ`) compact V-shaped low-`z` LRDs: `6/8` finalists failed concrete traps, leaving `2` pure-`PSF` X-ray-unconstrained `open_lead` targets.

## Measured

| Target | `z` | Morph | Real X-Ray Depth (`3σ F`) | `Δlog L_X` (`sep`) | `FWHM_Hα` (`Hα/Hβ`) | Verdict |
| --- | :---: | :---: | --- | :---: | :---: | --- |
| **SDSS J102721.77+295546.0** | `0.3608` | `PSF` (`0.001`) | `eRASS1 88.1 s` (`1.37e-14`) | `-0.30` (`0.75σ`) | `8340±274` (`5.86`) | **`OPEN_LEAD` #1** (`7–12 ks` CXO) |
| **SDSS J024529.43+012249.8** | `0.3812` | `PSF` (`0.004`) | `XMM 13.4 ks` (`6.14e-15`) | `-0.29` (`0.71σ`) | `2800±304` (`3.61`) | **`OPEN_LEAD` #2** (`18–30 ks` CXO) |
| **SDSS J144429.44+011058.0** | `0.3288` | `PSF` (`0.001`) | `eRASS1 170.4 s` (`9.86e-15`) | `-1.37` (`3.41σ`) | `5451±148` (`10.68`) | **`KILLED`** (monotonic red QSO) |
| **SDSS J160641.42+272556.9** | `0.5429`* | `SER 0.64″` | `XMM 3.0 ks` (`1.30e-14`) | `-0.78`* (`1.94σ`) | Fake (`[O III]`) | **`KILLED`** (`[O III]→Hα`; `3.7 mJy`) |
| **GAMAJ141533.70+025310.7** | `0.3082` | `REX`+`2.64″` `*` | `eRASS1 161.3 s` (`1.01e-14`) | `-0.63` (`1.57σ`) | `4494±275` (`3.54`) | **`KILLED`** (`2.64″` star blend) |
| **GAMAJ084819.70-015159.3** | `0.3095` | `SER 0.48″` | `XMM 0.72 ks` (`1.39e-14`) | `-0.20` (`0.50σ`) | `4714±689` (`5.44`) | **`KILLED`** (AAOmega edge; `2.75 ks`) |
| **SDSS J111528.46+430303.8** | `0.5059` | `PSF` (`0.004`) | `XMM MOS 18.1 ks` (`5.27e-15`) | `-0.43` (`1.08σ`) | `4337±350` (`3.33`) | **`KILLED`** (blue QSO; PN off-chip) |
| **SDSS J014156.72-001113.8** | `0.5014` | `REX 0.24″` | `XMM 3.1 ks` (`1.27e-14`) | `+0.07` (`0.00σ`) | `3371±413` (`3.33`) | **`KILLED`** (faint QSO; OH sky) |

*\*`J160641` pipeline `z = 0.1768` misfit `[O III] 5007/4959` (`7723/7651 Å`) as `Hα`; true `z = 0.5429` (`DR16Q`, `28` NED refs, `FIRST 3.71 mJy`).*

## Inferred

- **Archival X-ray depth floor:** For `z = 0.30–0.58` broad-`Hα` AGN (`log L_Hα ≈ 41.5–42.5`), `eRASS1` (`80–170 s`) and short off-axis XMM mosaic tiles (`2.8–13 ks`) remain unconstraining (`< 2σ` below Stern & Laor 2012). Five bright `eRASS1` X-ray-weak PSF/REX AGN (`J123852`, `J133658`, `J123312`, `J115054`, `J090148`; `Δlog L_X = −1.09` to `−1.49 dex`) cleanly separate as blue-optical QSOs (`β_opt = −1.28` to `−0.80`).
- **Six quantified false-positive traps:** Archival LRD searches are systematically contaminated by monotonic dust-reddened X-ray-weak QSOs (`J144429`, forced `GALEX FUV/NUV = 2.5/6.5 μJy` rising to `W4 = 10 mJy`, `L_X/L_bol < 7.6×10⁻⁴`, `β_UV = +0.55`), `[O III]→Hα` redshift errors (`J160641`), `< 3″` foreground blue stars inside `GALEX`/`WISE` beams (`GAMAJ141533`), AAOmega blue-arm edge spikes (`GAMAJ084819`), `9850–9883 Å` NIR OH sky lines, and XMM EPIC-PN Small Window off-chip gaps (`J111528`).

## Confidence

- **High for the archival null result and trap diagnoses.** Real SDSS controls give `62.5%` recall (`0%` FPR, `+0.208` sim-to-real gap). For `SDSS J024529`, the sealed modeling audit returns `verdict = open_lead` (`BiDir = (True, True)`, concealment `0.87/1.14`, `4/4` perturbations, `0.0` leakage), explicitly flagging the `0.71σ` XMM null as unconstraining and logging `beta_uv` bound hits.

## Left out

- Both clean pure-`PSF` `open_lead` targets are withheld pending X-ray depth: **`SDSS J102721.77+295546.0`** (`log M_BH = 8.69`, `wSNR = 24.4/24.1`, flat/falling `W1 80 → W2 75 μJy`, persistent 9.4-yr `NEOWISE`+`ZTF`) and **`SDSS J024529.43+012249.8`** (`log M_BH = 7.53`, `GALEX FUV/NUV = 11 μJy`, persistent 10-yr `NEOWISE`+`ZTF`, `Hα/Hβ = 3.61`, rising marginal `W3`).
- All `78` X-ray-detected and `5` X-ray-weak blue-optical QSOs are excluded from LRD confirmation.

## Open questions

- **Falsifiable Chandra predictions:** `7–12 ks` `Chandra ACIS-S` on `SDSS J102721.77+295546.0` and `18–30 ks` on `SDSS J024529.43+012249.8` directly test `Δlog L_X ≤ −1.0` to `−1.2 dex` (`2.5–3.0σ`). Deeper rest-UV (`u`/`NUV`) and `JWST/MIRI` (`5–15 μm`) can test `J102721`'s UV break and `J024529`'s MIR turnover.

## Reproduce

```bash
python3 findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/reproduce.py
```

- Frozen bundle (`vetted_candidates.csv`, `controls_and_blind_summary.json`, `modeling_experiment.json`, `modeling_audit_receipt.json`, pure-stdlib `reproduce.py`) in `findings/code/sdss-dr18-gama-dr4-lowz-lrd-xray-null-result/`.

## Corrections

- Initial submission (`2026-12-19`); no corrections yet.
