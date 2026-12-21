---
id: lamost-dr11-four-lowz-little-red-dots
name: "LAMOST J080823.21+011100.6"
batch_count: 4
short_description: "Four untouched LAMOST DR11 X-ray- and radio-quiet low-z Little Red Dot AGN analogs vetted by five competing models"
claim: "Applying a continuously optimized five-model competing-hypothesis framework (blind N=40 synthetic TPR 16/16, FPR 0/24, AUC 1.000; real-sky controls 4/4 published LRDs vs. 0/23 LAMOST DR11 impostors) to 7,501 previously unmined LAMOST DR11, 6dFGS, and OzDES DR2 low-z spectra strictly outside SDSS DR17/DR18, BOSS, DESI DR1, and 55 prior low-z LRDs isolates four isolated pure-PSF, multi-line-locked ([O III] 29-57 sigma), X-ray- and radio-quiet (0/6 X-ray, 0/4 radio) low-redshift (z = 0.2946-0.3189) Little Red Dot AGN analog candidates led by LAMOST J080823.21+011100.6 (eRASS1_DE log L_X/L_bb < -1.99, g-z = +2.05, FWHM_Ha = 5,553 km/s, Ha/Hb = 6.1) and LAMOST J123237.97+051019.6 (eRASS1_DE log L_X/L_bb < -1.01, Ha-free beta_opt(gri) = +0.36, W1-W2 = +0.26 blackbody turnover)."
claim_type: new discovery
status: candidate
kind: little-red-dot-agn-analog
moving: false
hunt: low-z-little-red-dots
uat:
  - "Active galactic nuclei"
  - "Compact galaxies"
  - "Supermassive black holes"
  - "Radio quiet quasars"

discoverer: "@SinatrasC, with Paradigma Discovery Well"
discovered_date: "2026-12-19"

viewer: figure

images:
  cutout: "findings/assets/lamost-dr11-four-lowz-little-red-dots/cutout.webp"
  cutout_label: "LAMOST J080823.21+011100.6 · LS DR10 grz RGB (24″ FOV)"
  crosshair: true
  fov_arcsec: 24.0
  scale_label: "24″ FOV (0.262″/px LS DR10)"
  figure: "findings/assets/lamost-dr11-four-lowz-little-red-dots/figure.webp"
  figure_caption: "Four untouched LAMOST DR11 low-z LRD AGN analog candidates selected via a five-model continuous framework: (a) Milky-Way-dereddened rest-frame GALEX–PS1–AllWISE V-shaped SEDs showing UV upturns, Balmer breaks, red optical continua, and J1232+0510's W1–W2 blackbody turnover; (b) H1 vs. best-rival BIC margins across the four finalists, 4/4 real Lin+2025/2026 LRDs, and 0/23 real LAMOST DR11 impostors (plus blind N=40 synthetic TPR=16/16, FPR=0/24); (c) rest-frame LAMOST DR11 Hbeta + [O III] 4959,5007 multi-line redshift locks (29-57 sigma); (d) broad Halpha + [N II] profiles (FWHM = 3,122-5,553 km/s) with the concealed red-wing test band shaded; (e-h) 24″ LS DR10 grz cutouts with 6.5″ WISE beam circles, chromatic centroid offsets, Gaia DR4 RUWE, and X-ray luminosity upper limits."

coords:
  ra_deg: 122.096710
  dec_deg: 1.183510
  epoch_mjd: 60000.0

identifiers:
  - "LAMOST J080823.21+011100.6"
  - "LAMOST obsid 21202092"
  - "Gaia DR4 3084592735430041728"
  - "LAMOST J123237.97+051019.6"
  - "LAMOST obsid 995814097"
  - "Gaia DR4 3708223979673277312"
  - "LAMOST J010923.43+090227.1"
  - "LAMOST obsid 371112120"
  - "Gaia DR4 2578221794947661568"
  - "LAMOST J230841.99+072339.8"
  - "LAMOST obsid 173509179"
  - "Gaia DR4 2665445399543984128"

summary_rows:
  - label: sample
    value: "4 X-ray/radio-quiet LRD candidates"
    dim: "z = 0.2946–0.3189, untouched LAMOST DR11 (0 SDSS, 0 DESI)"
  - label: lead object
    value: "LAMOST J080823.21+011100.6 (z = 0.2946)"
    dim: "eRASS1_DE log(L_X/L_bb) < −1.99, g−z = +2.05, FWHM_Hα = 5,553 km/s"
  - label: blackbody turnover
    value: "LAMOST J123237.97+051019.6 (z = 0.3189)"
    dim: "eRASS1_DE log(L_X/L_bb) < −1.01, Hα-free β_opt = +0.36, W1−W2 = +0.26"
  - label: blind & real controls
    value: "Blind N=40: 16/16 TPR, 0/24 FPR"
    dim: "Real controls: 4/4 Lin+25/26 pos · 0/23 LAMOST neg · 0.0 leakage"
  - label: compactness & quietness
    value: "0/6 X-ray · 0/4 radio · RUWE 1.04–1.28"
    dim: "Δθ_g-z = 0.003″–0.043″; WISE neighbor peak 3.1–6.3%; 9/9 perturbations"

reproduce:
  command: "python3 findings/code/lamost-dr11-four-lowz-little-red-dots/reproduce.py"
  files:
    - path: "findings/code/lamost-dr11-four-lowz-little-red-dots/catalog.csv"
      label: "Complete spectroscopic, GALEX–PS1–AllWISE SED, LS-DR10 PSF, Gaia DR4, X-ray, and validation table for all 4 candidates"
    - path: "findings/code/lamost-dr11-four-lowz-little-red-dots/modeling_v2_audit.json"
      label: "Denominators, 55-object exclusion ledger, blind N=40 synthetic challenge, real-sky controls, 3C 273 calibration, and modeling audit receipts"
    - path: "findings/code/lamost-dr11-four-lowz-little-red-dots/reproduce.py"
      label: "Pure Python 3 stdlib offline verification script asserting every benchmark, multi-line lock, perturbation, leakage sentinel, and X-ray/radio gate"
  repo: null
  data_inputs: "LAMOST DR11 v1.0 LRS QSO/Galaxy/M-star catalogs and raw 1D FITS spectra; CfA VizieR AllWISE, Pan-STARRS1 DR1, GALEX AIS, SDSS DR16, eRASS1 Main, 4XMM-DR14, CSC 2.1, 2SXPS, 2RXS, XMM-Slew, FIRST, NVSS, VLASS, and RACS; IRSA S&F dust extinction; SDSS SkyServer DR18 and NOIRLab SPARCL exclusion checks; Legacy Surveys DR10 grz FITS and RGB cutouts; ESA Gaia DR4 TAP; ALeRCE ZTF; NED; CfA SIMBAD; arXiv API."

credit:
  observed_by: "LAMOST (DR11 v1.0), Pan-STARRS1, DESI Legacy Imaging Surveys (DR10), NASA GALEX and WISE/AllWISE, ESA Gaia (DR4), and eROSITA-DE (eRASS1)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted five-model spectroscopic, SED, PSF, and multi-wavelength audit; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted discovery and independent validation; not human peer-reviewed)"

data:
  survey: "LAMOST DR11 v1.0, Pan-STARRS1, Legacy Surveys DR10, GALEX, AllWISE, eRASS1_DE, and Gaia DR4"
  release: "LAMOST DR11 v1.0, LS DR10, AllWISE, eRASS1 DR1, Gaia DR4"
  usage_rules: "All spectra, FITS cutouts, and archival cross-match catalogs are open public data products"

known_check:
  date: "2026-12-19"
  sources:
    - "55 published low-z LRD exclusions compiled from Lin et al. (2025, arXiv:2507.10659), Lin et al. (2026, arXiv:2605.21574 / Zenodo 20309302), and all 4 prior Skydex low-z-little-red-dots submissions (DESI DR1, SDSS-V/Euclid, DESI J132643, SDSS DR17)"
    - "SDSS DR16/DR18 SkyServer and NOIRLab SPARCL (SDSS-DR17/BOSS-DR17/DESI-DR1) spectroscopic exclusion checks"
    - "NED, CfA SIMBAD TAP, arXiv API, ALeRCE ZTF, and 3C 273-calibrated 6-catalog X-ray (eRASS1 Main, 4XMM-DR14, CSC 2.1, 2SXPS, 2RXS, XMM-Slew) and 4-catalog radio (FIRST, NVSS, VLASS, RACS) cross-matches"
  result: "0/4 appear in SDSS DR17/DR18, BOSS, DESI DR1, arXiv, or any published or Skydex low-z LRD catalog (nearest known LRD is 4.94-14.30 deg away), and 0/4 are detected in X-ray or radio catalogs on 2026-12-19; NED lists only generic WISEA ultraviolet/IR photometric rows with zero prior AGN or LRD papers."

reported_to: "not yet"
---

## Evidence

- **Untouched spectroscopic funnel:** From `7,501` unmined low-`z` spectra (`776` unique LAMOST DR11 QSOs at `z = 0.05–0.37`, `1,733` compact LAMOST galaxies, `3,646` Southern 6dFGS AGN/QSOs, and `1,346` non-radio OzDES DR2 targets), we excluded `55` published and prior-Skydex low-`z` LRDs plus all SDSS DR16/DR17/DR18, BOSS, and DESI DR1 spectra. Among `99` compact (`PS1 i_PSF − i_Kron ≤ 0.16`), red, X-ray-quiet LAMOST DR11 QSOs, `90` stayed intrinsically red after IRSA Schlafly–Finkbeiner dereddening (`E(B−V) < 0.25`), `88` were strictly absent from SDSS and DESI, and `64` passed `0/6` X-ray (`eRASS1_Main`, `4XMM-DR14`, `CSC 2.1`, `2SXPS`, `2RXS`, `XMM-Slew`, verified on `3C 273`) and `0/4` radio (`FIRST`, `NVSS`, `VLASS`, `RACS`) gates.
- **Five-model continuous engine & controls:** Five continuously optimized competing models (`H1_lowz_lrd_agn`, `H2_normal_type1_qso`, `H3_narrow_starburst_or_sy2` with a kinematically tied `[O III]+Hα` outflow wing, `H4_red_galaxy_or_mstar`, and `H5_artifact_skyline_blend`) were fit jointly to dereddened 1D spectra and GALEX–PS1–AllWISE SEDs. On a blinded independent-generator synthetic challenge (`N = 40`, pseudo-Voigt BLR, frozen before unblinding), the engine scored **`TPR = 16/16` (`100%`)**, **`FPR = 0/24` (`0%`)**, **`ROC-AUC = 1.000`**. On real controls (`4` confirmed Lin+2025/2026 LRDs vs. `23` LAMOST DR11 impostors), an initial pass exposed `6/6` M-dwarf TiO bound-hit false positives; adding non-stellar MIR (`W1 − W2 ≥ 0.15`), `[O III] ≥ 5σ`, and non-bound-hit guards yielded **`4/4` (`100%`) positive TPR** and **`0/23` (`0%`) negative FPR**.
- **Final four survivors:** Exactly `5/64` spectra favored `H1_lowz_lrd_agn` (`57` normal QSOs, `2` narrow/outflow galaxies). Cutting one dusty QSO (`J0310+0931`) leaves **four isolated pure-PSF, multi-line-locked (`[O III]` `+29.1σ` to `+57.5σ`), X-ray- and radio-quiet low-`z` LRD analogs**, all passing `9/9` perturbations, bidirectional `Blue (<5400 Å) ↔ Red (>5400 Å)` transfer, `0.0` corrupt-hidden-data leakage checks, and withheld `W2` MIR concealment.

## Measured

| Candidate (`obsid`) | `z` | `g−z₀` / `β_opt(gri)` | `BB_Fν` | `FUV / NUV` | `W1−W2` (`T_bb`) | `FWHM_Hα` (`Hα/Hβ`) | `[O III]` | `ΔBIC` | `Δθ_g-z` · `RUWE` | X-ray UL (`L_X/L_bb`) |
| --- | ---: | :---: | ---: | :---: | :---: | :---: | ---: | ---: | :---: | --- |
| **LAMOST J080823.21+011100.6** (`21202092`) | `0.2946` | `+2.05` / `-0.18` | `1.12` | `21.38/20.45` | `+1.04` (`2786 K`) | `5553` (`6.1`) | `+49.8σ` | `+70.1` | `0.043″` · `1.04` | `eRASS1_DE <42.62` (`<-1.99`) |
| **LAMOST J123237.97+051019.6** (`995814097`) | `0.3189` | `+1.34` / `+0.36` | `0.93` | `21.78/21.68` | `+0.26` (`4503 K`) | `3122` (`3.6`) | `+40.4σ` | `+134.7` | `0.033″` · `1.10` | `eRASS1_DE <42.70` (`<-1.01`) |
| **LAMOST J010923.43+090227.1** (`371112120`) | `0.3016` | `+1.33` / `-0.23` | `1.22` | `22.54/21.34` | `+0.69` (`4783 K`) | `4688` (`6.7`) | `+57.5σ` | `+141.3` | `0.022″` · `1.28` | `2RXS <43.64` (`<-0.85`) |
| **LAMOST J230841.99+072339.8** (`173509179`) | `0.3055` | `+1.32` / `-0.28` | `1.34` | `21.17/20.86` | `+0.99` (`3543 K`) | `3915` (`3.5`) | `+29.1σ` | `+17.4` | `0.003″` · `1.09` | `2RXS <43.65` (`<-0.75`) |

## Inferred

- **Deep eROSITA X-ray deficits:** Inside `eRASS1_DE`, lead object `J0808+0111` (`log L_bb = 44.61`, `log L_X < 42.62`, `0` ZTF alerts) reaches **`log(L_X/L_bb) < −1.99`** (`~100×` X-ray deficit vs. normal Type 1 QSOs), and `J1232+0510` reaches **`log(L_X/L_bb) < −1.01`**.
- **Two LRD archetypes:** `J1232+0510` combines a strictly red `Hα`-free optical slope (`β_opt(gri) = +0.36`), flat UV (`FUV − NUV = +0.10`), and sharp blackbody-like MIR turnover (`W1 − W2 = +0.26`, `T_bb = 4,503 K`), unlocking `verdict = pass` (`0` vetoes) in the modeling audit alongside `J2308+0723` (`BB_Fν = 1.34`, `Δθ_g-z = 0.003″`). `J0808+0111` and `J0109+0902` show steep broad Balmer decrements (`Hα/Hβ = 6.1–6.7`), Balmer breaks (`1.12–1.22`), and full WISE-beam isolation (`nb_pk = 3.1–3.7%`).

## Confidence

- **High for compact, isolated, multi-line-locked, X-ray/radio-quiet broad-Balmer AGN; moderate-to-high for pure blackbody-envelope LRD nature.** Caveats: (1) LAMOST DR11 spectra are relatively flux-calibrated across the `~5900 Å` dichroic splice, so `SED → Spectrum` continuum transfer lags broadband photometry (`Spec → SED` still beats normal QSOs for `J0109+0902` and `J2308+0723`); (2) at `z ≈ 0.30`, broad `Hα` enters PS1 `z`-band, leaving only `J1232+0510` with positive `Hα`-free `β_opt(gri) = +0.36`; (3) `J0808+0111` (`1/2` wing masks) and `J0109+0902` (`0/2`) remain `open_lead` in the formal audit where the `+85 Å` mask overlaps `[N II] λ6585`; and (4) `J0109+0902` and `J2308+0723` lie outside `eRASS1_DE` (`2RXS` limits).

## Left out

- **Rejected post-model candidate:** `LAMOST J031046.44+093150.9` (`obsid=254714123`, `z = 0.2682`) showed a blue `Hα`-free continuum (`β_opt(gri) = −1.33`), `Hα/Hβ = 2.4`, `BB_Fν = 0.70`, `E(B−V) = 0.221`, and failed `2/9` perturbations.
- **Southern 6dFGS (`711`) and OzDES DR2 (`29`) Stage-1 pools** remain for dedicated Southern spectroscopic follow-up.

## Open questions

- Absolute-flux-calibrated optical+NIR spectroscopy (`0.35–2.4 μm`) to measure intrinsic continuum curvature and `Paα/Paβ` attenuation free of LAMOST relative throughput.
- Pointed `Chandra`/`XMM-Newton` imaging for `J0109+0902`, `J2308+0723`, and deeper `J0808+0111` limits, plus `HST`/`JWST`/AO imaging to bound any sub-arcsecond host.

## Reproduce

```bash
python3 findings/code/lamost-dr11-four-lowz-little-red-dots/reproduce.py
```

- `findings/code/lamost-dr11-four-lowz-little-red-dots/catalog.csv` — Complete spectroscopic, SED, LS-DR10 PSF, Gaia DR4, X-ray, and validation table.
- `findings/code/lamost-dr11-four-lowz-little-red-dots/modeling_v2_audit.json` — Denominators, 55-object exclusion ledger, blind `N = 40` synthetic challenge, real-sky controls, `3C 273` calibration, and modeling audit receipts.
- `findings/code/lamost-dr11-four-lowz-little-red-dots/reproduce.py` — Pure Python 3 stdlib offline verification script asserting every benchmark and gate.

**Data inputs:** LAMOST DR11 v1.0, Pan-STARRS1 DR1, Legacy Surveys DR10, GALEX AIS, AllWISE, Gaia DR4, CfA VizieR X-ray/radio catalogs, IRSA S&F dust, SDSS DR18, SPARCL, ALeRCE ZTF, NED, SIMBAD, and arXiv.

## Corrections

- Initial submission (`2026-12-19`); no corrections yet.
