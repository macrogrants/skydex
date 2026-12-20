---
id: tyche-2026-desi-southern-lrd-z045-080
name: "DESI J143154.32+010935.7"
short_description: "Unclaimed z = 0.4786 eRASS1_DE Little Red Dot analog with falling W2 < W1 turnover and two warm-dust companions"
claim: "Screening 1,340,588 spectra across 18 untouched Southern and bright/special DESI DR1 FastSpecFit v4.0 catalogs in the strictly zero-overlap intermediate-low-z window 0.45 < z <= 0.80 (261 Stage-1 broad-Balmer survivors, 17 X-ray/radio AGN cut, 34 native 3-camera spectra fitted, 10 eRASS1_DE dossiers triaged) isolates one unclaimed thermal-turnover low-z Little Red Dot analog, DESI J143154.32+010935.7 (DESI 39627818581104101, z = 0.4786, sv1-other), exhibiting a V-shaped Fe-masked rest-frame continuum (beta_opt = +0.40 +/- 0.03, beta_UV = -2.43 +/- 0.12, Balmer break BB_Fnu = 1.85), multi-line-locked broad Halpha (FWHM = 3,012 km/s, Delta_BIC = +99) and narrow [O III] (+11.4 sigma, 423 km/s), a falling mid-IR turnover (W1_AB = 19.05 to W2_AB = 19.43, W3 undetected SNR = 2.32, joint optical+W1/W2/W3 T_bb = 3,200 K preferred over a reddened QSO by Delta_BIC = +61.5 and over reddened QSO + warm dust by Delta_BIC = +99.9), compact LS DR10 PSF (1.11x local stars, Delta_theta_g-z = 0.020 arcsec, WISE beam neighbor 12.8%), and 0/6 X-ray (eRASS1_DE log L_X/L_bb < -0.91) plus 0/4 radio detections, alongside two cleanly separated warm-dust-excess V-shaped eRASS1_DE transition analogs (DESI J025938.77-042114.1 at z = 0.4575 and DESI J033005.06-074037.7 at z = 0.7251)."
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

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-20"

viewer: figure

images:
  cutout: "findings/assets/tyche-2026-desi-southern-lrd-z045-080/cutout.webp"
  cutout_label: "DESI J143154.32+010935.7 · LS DR10 grz RGB (24″ FOV)"
  crosshair: true
  fov_arcsec: 24.0
  scale_label: "24″ FOV (0.262″/px LS DR10)"
  figure: "findings/assets/tyche-2026-desi-southern-lrd-z045-080/figure.webp"
  figure_caption: "Zero-overlap DESI DR1 intermediate-low-z (0.45 < z <= 0.80) Little Red Dot audit: (a) Milky-Way-dereddened rest-frame DESI 1D spectrum of lead DESI J143154.32+010935.7 (z = 0.4786) showing V-shaped beta_UV = -2.43, 3645 A Balmer break (BB_Fnu = 1.85), and Fe-masked beta_opt = +0.40; (b) multi-line lock on narrow [O III] 4959,5007 (+11.4 sigma, 423 km/s) and broad Halpha (FWHM = 3,012 km/s, Delta_BIC = +99); (c) joint optical-spectrum + unWISE W1/W2/W3 SED comparing J1431+0109 (falling W2 < W1, W3 3-sigma upper limit, T_bb = 3,200 K beating reddened QSO by Delta_BIC = +61.5) against warm-dust companion DESI J025938.77-042114.1 (W3 10.4 sigma, Delta_BIC = -142.7); (d) eRASS1_DE log(L_X/L_bb) upper limits vs. W1-W2 across all 10 staged eRASS1_DE finalists."

coords:
  ra_deg: 217.976315
  dec_deg: 1.159915
  epoch_mjd: 60000.0

identifiers:
  - "DESI J143154.32+010935.7"
  - "DESI 39627818581104101"
  - "WISEA J143154.33+010935.8"

summary_rows:
  - label: lead candidate
    value: "DESI J143154.32+010935.7 (z = 0.4786)"
    dim: "sv1-other, eRASS1_DE log(L_X/L_bb) < -0.91, 0/6 X-ray, 0/4 radio"
  - label: v-shape & break
    value: "beta_opt = +0.40 · beta_UV = -2.43"
    dim: "BB_Fnu = 1.85; broad Halpha 3,012 km/s (Delta_BIC +99), [O III] 423 km/s"
  - label: joint sed turnover
    value: "T_bb = 3,200 K (Delta_BIC = +61.5 / +99.9)"
    dim: "W1_AB = 19.05 -> W2_AB = 19.43 (W2 < W1), W3 undetected (SNR = 2.32)"
  - label: compactness
    value: "1.11x local PSF · Delta_theta_g-z = 0.020″"
    dim: "WISE 6.5″ neighbor 12.8%; 0 ZTF alerts; faint below Gaia DR4 (g0 = 22.22)"
  - label: warm-dust companions
    value: "2 separated transition analogs"
    dim: "DESI J0259-0421 (z=0.4575) & J0330-0740 (z=0.7251): W3 5.3-10.4 sigma"

reproduce:
  command: "python3 findings/code/tyche-2026-desi-southern-lrd-z045-080/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-desi-southern-lrd-z045-080/catalog.csv"
      label: "Joint optical+W1/W2/W3 SED, spectral, PSF, X-ray/radio, and NED/SIMBAD table for lead LRD and 2 warm-dust companions"
    - path: "findings/code/tyche-2026-desi-southern-lrd-z045-080/audit_summary.json"
      label: "Screening denominators, 0% overlap exclusion ledger, 3C 273 calibration, and full vetting counts"
    - path: "findings/code/tyche-2026-desi-southern-lrd-z045-080/reproduce.py"
      label: "Offline pure-stdlib verification script asserting all funnel, SED, PSF, and X-ray/radio gates"
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "DESI DR1 Iron FastSpecFit v4.0 (18 Southern and bright/special/SV catalogs, 1,340,588 spectra) and native 3-camera B/R/Z healpix coadd FITS; Legacy Surveys DR10 grz FITS/RGB cutouts; unWISE and AllWISE W1/W2/W3; ESA Gaia DR4 TAP; CfA VizieR eRASS1 Main/Hard, 4XMM-DR14, CSC 2.1, 2SXPS, 2RXS, FIRST, NVSS, VLASS, RACS, Milliquas, SDSS DR16Q; CfA SIMBAD TAP; NED; ALeRCE ZTF; arXiv API."

credit:
  observed_by: "DESI Collaboration (DR1), DESI Legacy Imaging Surveys (DR10), NASA WISE/unWISE, ESA Gaia (DR4), and eROSITA-DE (eRASS1)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen), Project Tyche"

data:
  survey: "DESI DR1, Legacy Surveys DR10, unWISE/AllWISE, eRASS1_DE, and Gaia DR4"
  release: "DESI DR1 Iron / FastSpecFit v4.0, LS DR10, AllWISE, eRASS1 DR1, Gaia DR4"
  usage_rules: "All input spectra, cutouts, and archival catalogs are open public data products"

known_check:
  date: "2026-12-20"
  sources:
    - "All 6 prior merged Skydex low-z-little-red-dots submissions plus euclid-dr1-six-compact-reddened-agn (36 unique coordinates and 11 DESI TARGETIDs explicitly excluded)"
    - "CfA SIMBAD TAP (5 arcsec cone), NED Near Position Search, CfA VizieR Milliquas (VII/294) and SDSS DR16Q (VII/289), ALeRCE ZTF, and arXiv API"
    - "3C 273-calibrated CfA VizieR 6-catalog X-ray (eRASS1 Main/Hard, 4XMM-DR14, CSC 2.1, 2SXPS, 2RXS) and 4-catalog radio (FIRST, NVSS, VLASS, RACS) sweeps"
  result: "0 prior Skydex, SIMBAD, Milliquas, SDSS DR16Q, ALeRCE ZTF, arXiv, X-ray, or radio matches on 2026-12-20. NED lists only generic unstudied WISEA photometric entries (0 references) for DESI J143154.32+010935.7 (WISEA J143154.33+010935.8, type G, refs=0), DESI J025938.77-042114.1 (WISEA J025938.77-042113.9, type IrS, refs=0), and DESI J033005.06-074037.7 (WISEA J033005.05-074037.6, type G, refs=0)."

reported_to: "not yet"
---

## Evidence

- **Strictly zero-overlap `0.45 < z <= 0.80` Southern/bright/special DESI DR1 lane:** Prior Skydex DESI searches covered Northern dark/SV fields (`Dec > +2.5 deg`) or cut strictly at `z <= 0.45`. Streaming `1,340,588` spectra across `18` untouched DESI DR1 FastSpecFit v4.0 catalogs (`main-dark-hp08..11`, `main-bright-hp08..11`, `special`, `main-backup`, `sv1-3` bright/other, `cmx-other`) in `0.45 < z <= 0.80` (`ZWARN = 0`) yielded `158,569` intermediate-low-`z` spectra, `8,393` compact (`FIBERFLUX/FLUX >= 0.55`), low-extinction (`E(B-V) < 0.15`), non-stellar MIR (`W1 - W2 >= 0.15`) red-optical non-`STAR` sources (`0` prior-art collisions), and `261` unique Stage-1 broad-Balmer survivors (`FWHM >= 1,000 km/s`, `[O III] sigma < 450 km/s`).
- **Live `3C 273`-calibrated X-ray/radio veto & native 3-camera spectroscopy:** Live CfA VizieR calibration on `3C 273` confirmed `3/6` X-ray and `2/4` radio hits. Screening `68` top-ranked targets cut `17` active X-ray/radio AGN. Fitting `34` raw native 3-camera (`B/R/Z`) DESI coadd spectra (Milky-Way CCM89 dereddened, strictly emission-line and optical Fe II masked) with Legacy Surveys DR10 `grz` FITS cutouts produced `10` isolated, pure-PSF, Fe-masked red-optical, `eRASS1_DE` X-ray/radio-quiet dossiers.
- **Joint optical-spectrum + `W1/W2/W3` two-component SED separation:** Independent astrophysical triage (`tyche-astro-v4.9`) elevated `3` V-shaped `eRASS1_DE` leads and rejected `7` reddened QSOs. A joint optical-continuum + unWISE `W1/W2/W3` three-model comparison (`M1`: UV power law + thermal blackbody; `M2`: reddened QSO + UV; `M3`: reddened QSO + UV + warm dust) cleanly separates **one genuine thermal-turnover LRD analog (`DESI J143154.32+010935.7`)** from **two warm-dust-excess transition analogs (`DESI J025938.77-042114.1` and `DESI J033005.06-074037.7`)**.

## Measured

| Candidate (`DESI TARGETID`, Tier) | `z` (`cat`) | `W1-W2` / `W3` (`SNR`) | `beta_opt,Fe` / `beta_UV` | `BB_Fnu` | Broad Balmer (`Delta_BIC`) | `[O III]` (`FWHM`) | Joint `T_bb` (`Delta_BIC M2/M3`) | PSF Ratio · `Delta_theta` · `nb` | `eRASS1_DE` `log(L_X/L_bb)` |
| :--- | :---: | :---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: |
| **DESI J143154.32+010935.7** (`39627818581104101`, **Primary LRD**) | `0.4786` (`sv1-other`) | `+0.27` / `UL 17.80 AB` (`2.32`) | `+0.40±0.03` / `-2.43±0.12` | `1.85` | `Halpha 3012` (`+99`) · `Hbeta` (`+55`) | `+11.4σ` (`423`) | `3,200 K` (**`+61.5` / `+99.9`**) | `1.11×` · `0.020″` · `12.8%` | **`< -0.91`** (`<43.60`) |
| *DESI J025938.77-042114.1* (`39627682845035767`, *Warm-dust*) | `0.4575` (`dark-hp08`) | `+0.92` / `11.42 Vega` (`10.44`) | `+0.14±0.05` / `-3.23±0.19` | `1.69` | `Halpha 4088` (`+258`, `Ha/Hb=7.46`) | `+68.6σ` (`423`) | `2,700 K` (`-142.7` / `-157.7`) | `0.99×` · `0.059″` · `5.6%` | **`< -1.24`** (`<43.56`) |
| *DESI J033005.06-074037.7* (`39627598828930872`, *Warm-dust*) | `0.7251` (`dark-hp08`) | `+1.05` / `11.79 Vega` (`5.29`) | `+0.16±0.07` / `-1.08±0.10` | `1.48` | `Hbeta 3485` (`+217`) | `+21.0σ` (`846`) | `3,000 K` (`-190.6` / `-192.1`) | `1.03×` · `0.011″` · `4.9%` | **`< -1.22`** (`<44.03`) |

## Inferred

- **Thermal-turnover LRD lead (`DESI J143154.32+010935.7`):** Exhibits a falling mid-IR flux density (`W1_AB = 19.05` to `W2_AB = 19.43`, `W1 - W2_AB = -0.37`, AllWISE `W1 - W2_Vega = +0.18`, `ccf = 0000`) and non-detection at `W3` (`SNR = 2.32`, `3-sigma` UL `17.80 AB`). Joint fitting of the dereddened rest-frame DESI continuum (`0.25-0.62 um`) plus `W1/W2/W3` strongly prefers a `T_bb = 3,200 K` thermal envelope + UV power law over both a reddened QSO (`Delta_BIC = +61.5`) and a reddened QSO + warm-dust model (`Delta_BIC = +99.9`), establishing it as our single primary compact, X-ray- and radio-quiet low-`z` LRD analog.
- **Warm-dust transition companions (`J0259-0421`, `J0330-0740`):** Both are pure-PSF (`0.99x-1.03x`), `eRASS1_DE` X-ray-quiet (`log L_X/L_bb < -1.22` to `-1.24`), V-shaped broad-Balmer AGN (`Halpha/Hbeta = 7.46` in `J0259-0421`), but strong `W3` detections (`5.3-10.4 sigma`) and rising `W1 - W2 = +0.92` to `+1.05` favor a warm-dust-bearing reddened QSO over a single-temperature blackbody (`Delta_BIC = -142.7` to `-192.1`). They are therefore documented transparently as warm-dust transition analogs rather than primary LRD claims.

## Confidence

- **High for compact, multi-line-locked, X-ray/radio-quiet V-shaped broad-Balmer nature; moderate-to-high for pure dense-envelope LRD status on `DESI J143154.32+010935.7`.** Explicit caveats:
  1. **Faintness below Gaia DR4:** All three targets (`g0 = 21.48-22.22 AB`) are fainter than Gaia DR4 (`NOT_IN_GAIA_DR4`), so extragalactic status is established by multi-line `[O III] 4959,5007` + Balmer redshift locks (`+11.4 sigma` to `+68.6 sigma`) and LS DR10 local-star PSF ratios (`0.99x-1.11x`) rather than Gaia proper motion/RUWE.
  2. **Moderate broad Balmer decrement on lead:** `DESI J143154.32+010935.7` shows `Halpha/Hbeta = 2.39` in our simple Gaussian decomposition where broad `Hbeta` (`FWHM = 6,099 km/s`) is near the continuum S/N floor (`z = 0.4786` places `Halpha` near DESI's `9700 A` red edge); higher-S/N NIR spectroscopy (`Pa_beta`/`Pa_alpha`) is needed to measure intrinsic BLR reddening.
  3. **Generic NED photometric rows:** All three carry unstudied `WISEA` photometric rows in NED with `0` literature references (`0` SIMBAD, `0` Milliquas, `0` SDSS DR16Q, `0` ZTF, `0` arXiv).
  4. **Local PSF star count:** In the `67 arcsec` LS DR10 `z`-band stamp around `J1431+0109` and `J0330-0740`, only `1` high-S/N compact field star met our `25-sigma` threshold (`4` stars for `J0259-0421`), though all three have seeing-limited `z_FWHM = 1.03″-1.19″` and sub-pixel `Delta_theta_g-z = 0.011″-0.059″`.

## Left out

- **17 X-ray/radio-active AGN** rejected by live `3C 273`-calibrated CfA VizieR 6-catalog X-ray + 4-catalog radio sweeps.
- **7 staged `eRASS1_DE` reddened QSO impostors** (`DESI J0301-0712`, `J0852-0148`, `J0932-0718`, `J0930-0722`, `J0427-0637`, `J0157-1718`, `J1312+0817`) rejected by independent `tyche-astro-v4.9` triage due to warm-dust reddened-QSO SEDs, elevated Gaia `RUWE = 1.47`, or non-V-shaped UV slopes.
- **2 warm-dust transition analogs** (`DESI J025938.77-042114.1`, `DESI J033005.06-074037.7`) documented above for comparison but excluded from the primary LRD claim.

## Open questions

- Pointed `10-20 ks` `Chandra` or `XMM-Newton` observations of `DESI J143154.32+010935.7` to push below `log(L_X/L_bb) < -1.5`.
- Near-IR (`JHK`) imaging and spectroscopy (`Pa_beta`/`Pa_alpha`) to pin down the `1-2 um` peak and test for dense-envelope Balmer absorption in `J1431+0109`.

## Reproduce

```bash
python3 findings/code/tyche-2026-desi-southern-lrd-z045-080/reproduce.py
```

- `findings/code/tyche-2026-desi-southern-lrd-z045-080/catalog.csv` — Full spectroscopic, joint optical+`W1/W2/W3` SED, PSF, X-ray/radio, and NED/SIMBAD table.
- `findings/code/tyche-2026-desi-southern-lrd-z045-080/audit_summary.json` — Complete funnel denominators, `0%` overlap exclusion counts, `3C 273` calibration, and stage counts.
- `findings/code/tyche-2026-desi-southern-lrd-z045-080/reproduce.py` — Offline pure-stdlib verifier asserting every selection, joint-SED, PSF, and X-ray/radio gate.

## Corrections

- `2026-12-20`: Initial staging bundle prepared for Gate 2 adversarial refereeing.
