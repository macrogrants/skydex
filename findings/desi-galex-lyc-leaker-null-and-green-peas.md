---
id: desi-galex-lyc-leaker-null-and-green-peas
name: "DESI DR1 x GALEX Lyman-Continuum Audit and HST/COS Green Pea Catalog"
short_description: "5-model DESI DR1 x GALEX LyC audit (z=0.65-0.96 null, f_esc<19%) + 7 LzLCS-calibrated z=0.26-0.45 HST/COS Green Peas"
claim: "A whole-sky 5-model competing audit of 17,995,896 DESI DR1 FastSpecFit v4.0 spectra cross-matched with GALEX FUV/NUV, Legacy Survey DR10/DR9 pixel cutouts, archival HST footprints, and all-sky X-ray/IR/QSO catalogs finds 0/34 unambiguous direct Lyman-continuum (LyC) detections in Regime B (0.65 <= z <= 0.96, where GALEX FUV probes rest-frame < 912 A), explains 6/11 catalog-clean survivors via exact SVO GALEX FUV red-leak (setting 95% CL bounds down to f_esc < 19.3% on DESI 39633339577008951), exposes a hidden broad-line QSO (39628448976602957), a 4.45\" blue blend (39627664633371674), and an 8.58\" 156.9-sigma foreground NUV star contaminating the sole borderline z=0.80 open lead (39633329380659106), and delivers 7 visually vetted, strictly uncatalogued Regime A (0.26 <= z <= 0.45) Green Pea HST/COS follow-up targets calibrated on the real HST/COS LzLCS (N=89) benchmark (f_esc,pred = 4.5-6.5%)."
claim_type: null-result
status: candidate
kind: null-result
moving: false
hunt: high-z-lyman-continuum-leakers
topic: extragalactic
uat:
  - Reionization
  - Starburst galaxies
  - Emission line galaxies
  - Ultraviolet photometry
  - Compact galaxies
discovered_date: "2026-12-19"
discoverer: "@SinatrasC, with Paradigma Discovery Well"
reported_to: "not yet"
survey: "DESI DR1 (FastSpecFit v4.0) + GALEX (AIS/MIS/DIS/GII) + Legacy Survey DR10/DR9 + HST/COS LzLCS"
data_release: "DESI DR1 FastSpecFit v4.0, MAST GALEX GR6/7, Legacy DR10/DR9, eRASS1/4XMM-DR13/CSC2.1/Milliquas v8"
identifiers:
  - "DESI 39633339577008951 (z=0.7409, clean M0 limit, f_esc < 19.3%)"
  - "DESI 39633329380659106 (z=0.8007, downgraded open_lead, 8.58\" NUV star)"
  - "DESI 39628448976602957 (z=0.7793, M2 hidden broad-line QSO kill)"
  - "DESI 39627835303793788 (z=0.2604, top uncatalogued Regime A Green Pea)"
  - "DESI 39627715409612972 (z=0.2844, uncatalogued Regime A Green Pea)"
  - "DESI 39628186266370551 (z=0.4454, uncatalogued Regime A Green Pea)"
  - "DESI 39627744870401910 (z=0.2632, uncatalogued Regime A Green Pea)"
  - "DESI 39627842866122366 (z=0.2985, uncatalogued Regime A Green Pea)"
  - "DESI 39632981811266740 (z=0.3528, uncatalogued Regime A Green Pea)"
  - "DESI 39628086655849334 (z=0.3472, uncatalogued Regime A Green Pea)"
viewer: figure
images:
  figure: findings/assets/desi-galex-lyc-leaker-null-and-green-peas/figure.webp
  figure_caption: "Four-panel summary of the DESI DR1 x GALEX Lyman-continuum audit and Regime A Green Pea target selection. (a) Real HST/COS LzLCS (N=89) O32 vs f_esc calibration (CV5 ROC-AUC=0.834, Tobit Spearman rho=0.610) overlaid with our 7 visually vetted, strictly uncatalogued DESI DR1 Regime A Green Pea HST/COS follow-up targets (f_esc,pred=4.5-6.5%). (b) Raw DESI DR1 spectra contrasting our top uncatalogued Green Pea (39627835303793788, 12.5-sigma [OIII] 4363, Te=17.2 kK) with hidden broad-line QSO 39628448976602957 exposed by M2 (broad Mg II +9.6 sigma, broad Hbeta FWHM=1648 km/s). (c) Multi-band 31\" Legacy RGB, GALEX FUV, and GALEX NUV deblending cutouts for four archetypes: clean M0 limit 39633339577008951 (f_esc<19.3%), downgraded open lead 39633329380659106 showing its 8.58\" SE 156.9-sigma foreground star, M1 offset blend kill 39627664633371674, and Grade-A Green Pea 39627835303793788. (d) Frozen N=40 blind challenge ROC (AUC=0.9675, 0/20 FPR across all four impostor classes vs 0.6200 naive FUV S/N baseline) and forward-modelled 48-patch GALEX FUV injection-recovery curves."
summary_rows:
  - label: "audited survey"
    value: "17,995,896 DESI DR1 spectra x GALEX FUV/NUV + Legacy DR10/DR9 pixels + all-sky X-ray/IR/QSO vetoes"
  - label: "Regime B (z=0.65-0.96)"
    value: "0/34 unambiguous direct LyC detections; 6/11 clean M0 red-leak limits down to f_esc < 19.3% (95% CL)"
  - label: "blind & real calibration"
    value: "N=40 blind ROC-AUC=0.9675 (0/20 FPR, 50% TPR) vs LzLCS-89 ROC-AUC=0.834 (5.1% FPR, 47.4% TPR); leakage=0.0"
  - label: "Regime A HST/COS targets"
    value: "7 strictly uncatalogued Green Peas (z=0.26-0.45, O32=7.8-17.1, Te=14.4-17.2 kK, f_esc,pred=4.5-6.5%)"
credit:
  observed_by: "Dark Energy Spectroscopic Instrument (DESI DR1); NASA Galaxy Evolution Explorer (GALEX); DESI Legacy Imaging Surveys (DR9/DR10); NASA/ESA Hubble Space Telescope (LzLCS HST/COS)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)"
data:
  survey: "DESI DR1 FastSpecFit v4.0, GALEX GR6/7, Legacy Survey DR9/DR10, HST/COS LzLCS"
  release: "Public NERSC DESI DR1, MAST GALEX, Legacy Survey Viewer, Flury et al. (2022) LzLCS"
  usage_rules: "Public archival data via NERSC, MAST, Legacy Survey, HEASARC, and NED/SDSS TAP services"
known_check:
  date: "2026-12-19"
  sources:
    - "Flury et al. (2022a,b) HST/COS Low-redshift Lyman Continuum Survey (LzLCS, N=66) + 23 archival HST/COS leakers (Izotov et al. 2016-2021, Wang et al. 2019)"
    - "Cardamone et al. (2009), Yang et al. (2017), and Jaskot et al. (2019) Green Pea and extreme emission-line galaxy catalogs"
    - "Live NED 10\" cone search and live SDSS DR18 SpecObjAll 3\" spectroscopic cross-matches across all 20 top Regime A and Regime B targets"
    - "All-sky X-ray and QSO catalogs: eROSITA eRASS1, 4XMM-DR13, Chandra CSC 2.1, Swift 2SXPS, ROSAT 2RXS, and Milliquas v8"
  result: "Zero of the 7 headline Regime A Green Pea targets and zero of the 8 audited Regime B galaxies appear in LzLCS, published Green Pea catalogs, SDSS DR18 spectroscopy, or NED literature citations (0 refs). Archival HST/COS LzLCS overlap galaxies were held out as real positive/negative controls."
reproduce:
  command: "python3 findings/code/desi-galex-lyc-leaker-null-and-green-peas/reproduce.py"
  files:
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/reproduce.py
      label: "Offline pure-stdlib script verifying harvest counts, Regime B 5-model null, 48-patch injection-recovery, LzLCS/transfer metrics, blind N=40 challenge, 7 Regime A Green Peas, and sealed bundle integrity"
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/modeling_experiment.json
      label: "Sealed modeling-experiment/v1 bundle (bidirectional N<->S transfer vs 5 rivals, LzLCS-89 controls, frozen N=40 blind challenge, 10 perturbations, leakage=0.0, multi-radius concealment, GALEX visit deduplication, detectability)"
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/regimeB_audit_table.csv
      label: "Complete 5-model competing fit, raw DESI spectral AGN veto, 2D GALEX PSF, 95% CL f_esc limit, and visual vetting table for all 34 Regime B targets"
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/regimeA_7gp_targets.csv
      label: "Strictly uncatalogued, visually vetted DESI DR1 Regime A Green Pea HST/COS follow-up targets (N=7)"
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/lzlcs_and_transfer_metrics.json
      label: "DESI DR1 harvest counts, LzLCS-89 5-fold CV calibration, bidirectional transfer metrics, and zero-leakage check"
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/blind_challenge_summary.json
      label: "Unblinded N=40 synthetic challenge summary, per-class 100% impostor rejection breakdown, naive baseline comparison, and sim-vs-real gap"
    - path: findings/code/desi-galex-lyc-leaker-null-and-green-peas/injection_recovery.csv
      label: "Forward-modelled 48-patch GALEX FUV injection-recovery grid (f_esc = 5% to 100%) across 6 clean Regime B galaxies"
---

## Evidence

Wide-field searches for ionizing Lyman-continuum (LyC; rest-frame `< 912 A`) radiation with GALEX FUV (`1344-1786 A` official SVO bandpass) span two physical regimes. Below `z = 0.47`, GALEX FUV samples only non-ionizing UV, so direct LyC confirmation requires HST/COS spectroscopy. Between `0.65 <= z <= 0.96`, rest-frame `< 912 A` photons enter GALEX FUV, but non-ionizing red-leak flux, foreground blends inside the `4.2"` PSF, hidden AGN, and detector artifacts mimic leakers.

We scanned all `17,995,896` DESI DR1 FastSpecFit v4.0 spectra (40 catalog files) and cross-matched them against MAST GALEX FUV/NUV (deduplicating overlapping AIS/MIS/DIS/GII tiles to one canonical visit per galaxy), Legacy Survey DR10/DR9 pixel cutouts, ESA eHST UV footprints, and all-sky X-ray/IR/QSO catalogs (eRASS1, 4XMM-DR13, CSC 2.1, 2SXPS, 2RXS, Milliquas v8, unWISE). In Regime B (`0.65 <= z <= 0.96`), `9,017` extreme `O32 >= 4.5` starbursts yielded `155` GALEX FUV `S/N >= 3` detections, `34` priority targets, and `11` catalog-clean survivors. In Regime A (`0.22 <= z <= 0.45`), `2,565` compact starbursts (`O32 >= 4`, `EW(Hbeta) >= 50 A`) yielded `45` clean survivors.

Each priority target was fitted with five continuously optimized competing models: exact SVO red-leak (`M0`), foreground blend inside the `4.2"` PSF (`M1`), hidden broad-line `Mg II`/`Hbeta`/`[Ne V]`/`He II` AGN (`M2`), genuine LyC leaker (`M3`), and GALEX PSF/edge artifact (`M4`), checked directly on raw DESI coadd spectra and 2D GALEX/Legacy FITS cutouts.

## Measured

Across all `34` modeled Regime B galaxies, **zero** achieve an unambiguous direct LyC discovery (`0/34` full-joint `M3` winners). Among the `11` catalog-clean survivors:

- **SVO red-leak (`M0`)** explains `6/11` targets; visual inspection confirms `4` isolated galaxies setting 95% CL upper limits down to **`f_esc < 19.3%`** on `DESI 39633339577008951` (`z = 0.7409`, centered FUV `6.7 sigma`, NUV `45.1 sigma`).
- **Hidden broad-line QSO (`M2`)** exposed `DESI 39628448976602957` (`z = 0.7793`, Redrock `GALAXY`): raw DESI spectroscopy revealed broad `Hbeta` (`FWHM = 1648 km/s`, `Delta BIC = +11.6`), broad `Mg II 2798` (`+9.6 sigma`), and `He II 4686` (`+4.0 sigma`).
- **Pixel/PSF vetting** killed `DESI 39627664633371674` (`M1`: `4.45"` blue optical neighbor, FUV `off = 6.78"`, `Delta BIC_img = +25.0`), `DESI 39628427686318064` (`M1`: `off = 5.15"`), and `DESI 39627672573184993` (`M4`/`M1`: `PSF_SNR = 1.26`).
- **Sole borderline `open_lead`**: `DESI 39633329380659106` (`z = 0.8007`, `81%` LyC band, centered two-visit DIS `5.9 sigma` FUV source, `+2.56 sigma` SED excess, `Delta BIC_joint = -3.30`) is downgraded because visual cutout inspection revealed a `156.9 sigma` saturated foreground star `8.58"` SE (`WISEA J160733.30+552552.7`) contaminating its GALEX NUV baseline (`nuv_flux = NaN` in MAST).

In Regime A (`0.26 <= z <= 0.45`), where GALEX FUV probes non-ionizing UV only, we identify **7 visually vetted, strictly uncatalogued** (`0` local, SDSS DR18, or NED citation hits) Green Pea HST/COS follow-up targets (`39627835303793788`, `39627715409612972`, `39628186266370551`, `39627744870401910`, `39627842866122366`, `39632981811266740`, `39628086655849334`) with `O32 = 7.8-17.1`, `EW(Hbeta) = 106-383 A`, `[S II]` deficiency `-0.38` to `-0.98 dex`, direct auroral `T_e([O III] 4363) = 14.4-17.2 kK`, and LzLCS-calibrated `f_esc,pred = 4.5-6.5%` (passing `100%` of perturbations).

## Inferred

Forward-modelled source injections across `48` blank real GALEX sky patches per `f_esc` bin quantify the Regime B null: mean `2 sigma` LyC excess recovery above SVO `M0` red-leak is `2.1%` at `f_esc = 5-10%`, `16.7%` at `20%`, `31.2%` at `40%`, `62.5%` at `60%`, and `100.0%` at `100%`. For `39633339577008951`, recovery reaches `87.5%` at `f_esc = 20%`, yielding a constraining `f_esc < 19.3%` (95% CL) bound. Archival GALEX FUV thus excludes extreme unobscured `z ~ 0.7` leakers (`f_esc >= 20-60%`) while remaining insensitive to typical `5-15%` leakers.

## Confidence

High confidence in both Regime B null bounds and Regime A target rankings. On real HST/COS LzLCS (`N = 89`), 5-fold CV reaches `log10(f_esc)` `R^2 = 0.386` (`RMSE = 0.623 dex`), Tobit Spearman `rho = 0.610`, and `ROC-AUC = 0.834` (`9/19` strong-leaker TPR `47.4%` at `2/39` non-leaker FPR `5.1%`). Bidirectional held-out transfer succeeds across DESI hemispheres (`North BASS/MzLS <-> South DECam` `NUV_mag` `R^2 = 0.543 / 0.582`, beating all five rivals), DESI spectral arms (`B+R <-> Z` `R^2 = 0.861 / 0.867`), optical-UV blocks, and `LzLCS-66 <-> Lit-23`. Sentinel corruption (`+/-1e9`) yields an exact `0.0` leakage delta. On a cryptographically frozen `N = 40` independent blind challenge, our 5-model engine reached `ROC-AUC = 0.9675` (vs `0.6200` naive `FUV_SNR`), `50.0%` TPR (`10/20`), and **`0.0%` FPR (`0/20` — 100% rejection across all four impostor classes, every impostor routed to its exact rival `M0`/`M1`/`M2`/`M4`)**, with a tight simulation-vs-real gap (`+2.6%` TPR, `+5.1%` FPR). Multi-radius (`2.5"`, `3.5"`) concealment and `10/10` perturbations pass with zero audit vetoes.

## Left out

Regime A Green Peas are not direct GALEX LyC detections because FUV probes `> 912 A` at `z <= 0.47`; their `f_esc,pred` rankings await HST/COS spectroscopy. An eighth clean Green Pea (`39633140867661934`) had an archival eBOSS spectrum (`0` NED refs) and was omitted from the strictly uncatalogued list.

## Open questions

HST/WFC3 UVIS (`F225W`/`F275W`) imaging is needed to separate `DESI 39633329380659106` (`z = 0.8007`) from its `8.58"` SE foreground star and test its centered `5.9 sigma` FUV emission. HST/COS spectroscopy of the 7 uncatalogued Regime A Green Peas will directly test LzLCS escape-fraction scaling in DESI-selected `[S II]`-deficient starbursts.

## Reproduce

Run `python3 findings/code/desi-galex-lyc-leaker-null-and-green-peas/reproduce.py` (Python 3 stdlib, offline, `< 1 s`) to verify bundle integrity, zero leakage, harvest counts, Regime B 5-model null limits, 48-patch injection-recovery, LzLCS/transfer metrics, `N = 40` blind challenge results, and the 7 Regime A Green Pea targets.

## Corrections

None yet.
