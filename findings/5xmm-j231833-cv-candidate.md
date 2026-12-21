---
id: 5xmm-j231833-cv-candidate
name: "5XMM J231833.9-364930"
short_description: "Hard, variable X-ray source matched to a blue variable white-dwarf star 421 pc away"
claim: "Serendipitous hard, variable X-ray source 5XMM J231833.9-364930 (Fx = 3.32e-13 erg cm^-2 s^-1, Lx = 7.04e30 erg s^-1, fvar = 0.308 +/- 0.082) coincides (0.36\" after proper-motion and field-boresight correction; P_wd = 1.6e-7) with the isolated white-dwarf-locus star Gaia DR4 6550179890699442816 (d = 421 pc, M_G = 11.75, Delta G = 0.42 mag) showing a composite UV-blue plus near-infrared-excess SED, identifying a previously uncatalogued cataclysmic variable candidate."
claim_type: "new discovery"
kind: "cataclysmic-variable-candidate"
uat:
  - Cataclysmic variable stars
  - X-ray sources
  - White dwarf stars
  - Accretion
moving: false
discoverer: "Siam Siraji (@SSJ2024)"
discovered_date: "2026-12-21"
viewer: data-plot
images:
  cutout: "findings/assets/5xmm-j231833-cv-candidate/cutout.webp"
  cutout_label: 'Legacy Surveys DR10 g/r/z · 36"×36" (N up, E left)'
  fov_arcsec: 36
  survey: legacy
  scale_label: '36"×36" (~15,000 AU at 421 pc)'
coords:
  ra_deg: 349.641055
  dec_deg: -36.824919
  epoch_mjd: 57935.5
identifiers:
  - "5XMM J231833.9-364930"
  - "Gaia DR4 6550179890699442816"
  - "Gaia DR3 6550179890699442816"
  - "WDJ231833.82-364929.33"
summary_rows:
  - label: "X-ray flux & luminosity"
    value: "3.32e-13 erg cm^-2 s^-1 (0.2-12 keV)"
    dim: "Lx = 7.04e30 erg s^-1 at 421 pc; 46% in 4.5-12 keV"
  - label: "X-ray / optical match"
    value: "0.361\" (PM + boresight corrected)"
    dim: "1.256\" raw; P_wd = 1.6e-7 (raw 1.95e-6)"
  - label: "Gaia DR4 astrometry"
    value: "d = 421 (+61/-47) pc, M_G = 11.75"
    dim: "G = 19.87, BP-RP = +0.163, RUWE = 0.994"
  - label: "Optical & X-ray variability"
    value: "Delta G = 0.423 mag (n = 72); fvar = 0.308"
    dim: "Constant-flux chi^2 = 1075/71; XMM chi^2 prob = 0.0085"
  - label: "Composite SED"
    value: "g-i = -0.38; i-J = +1.22; J-Ks = +1.17"
    dim: "GALEX + SkyMapper blue continuum + VHS DR5 NIR excess"
viewer_data:
  plot:
    mode: timeseries
    x_label: "Epoch [Julian year, TCB]"
    y_label: "Gaia DR4 G magnitude"
    invert_y: true
    y_ref: 19.867
    series:
      - label: "Gaia DR4 G (72 transits)"
        color: "#2563eb"
        style: "points"
        points:
          - [2014.8037, 19.8058, 0.0259]
          - [2014.8039, 19.8451, 0.0153]
          - [2014.871, 19.8544, 0.0175]
          - [2015.3378, 19.8442, 0.0267]
          - [2015.338, 19.8222, 0.0378]
          - [2015.4883, 19.8286, 0.0238]
          - [2015.8326, 19.8196, 0.021]
          - [2015.8328, 19.7787, 0.02]
          - [2015.9742, 19.7969, 0.0341]
          - [2015.9744, 19.8934, 0.0317]
          - [2016.3668, 19.8862, 0.0273]
          - [2016.4535, 19.8281, 0.0276]
          - [2016.5174, 19.9574, 0.0221]
          - [2016.8615, 19.8504, 0.0145]
          - [2016.8617, 19.8101, 0.0147]
          - [2016.9479, 19.8497, 0.0178]
          - [2016.9484, 19.9074, 0.038]
          - [2017.0004, 19.8918, 0.0371]
          - [2017.2595, 19.9053, 0.0416]
          - [2017.2906, 19.9257, 0.0363]
          - [2017.397, 19.9358, 0.0806]
          - [2017.4983, 20.0201, 0.0537]
          - [2017.4985, 19.9754, 0.0494]
          - [2017.499, 19.9773, 0.028]
          - [2017.4992, 20.0521, 0.037]
          - [2017.543, 19.9723, 0.0229]
          - [2017.5435, 19.9864, 0.0203]
          - [2017.5437, 19.9688, 0.0156]
          - [2017.5442, 20.0385, 0.0219]
          - [2017.755, 20.0234, 0.0212]
          - [2017.7557, 20.035, 0.0171]
          - [2017.7559, 19.957, 0.0377]
          - [2017.7564, 19.9475, 0.0148]
          - [2017.7566, 19.9859, 0.0277]
          - [2017.7573, 19.977, 0.0313]
          - [2017.7806, 20.0181, 0.0228]
          - [2017.7811, 19.9243, 0.0177]
          - [2017.7813, 19.9807, 0.0191]
          - [2017.7818, 19.9595, 0.043]
          - [2017.782, 19.9609, 0.0543]
          - [2017.8905, 19.8044, 0.0196]
          - [2017.8907, 19.9148, 0.0243]
          - [2017.9863, 19.9026, 0.0196]
          - [2018.0255, 19.6495, 0.2264]
          - [2018.2831, 19.8621, 0.0168]
          - [2018.2836, 19.8333, 0.0251]
          - [2018.3308, 19.7688, 0.0396]
          - [2018.3311, 19.7386, 0.0388]
          - [2018.4273, 19.8044, 0.0266]
          - [2018.7764, 19.7934, 0.0227]
          - [2018.7766, 19.7855, 0.0281]
          - [2018.7771, 19.8486, 0.0188]
          - [2018.7773, 19.8571, 0.0229]
          - [2018.8298, 19.815, 0.0166]
          - [2018.83, 19.8565, 0.0287]
          - [2019.0256, 19.911, 0.0348]
          - [2019.0261, 19.841, 0.0231]
          - [2019.0263, 19.6584, 0.0622]
          - [2019.0459, 19.7776, 0.0195]
          - [2019.0461, 19.7925, 0.039]
          - [2019.0466, 19.7479, 0.0189]
          - [2019.0468, 19.7859, 0.024]
          - [2019.3097, 19.8011, 0.0237]
          - [2019.3099, 19.844, 0.0507]
          - [2019.4578, 19.7042, 0.027]
          - [2019.5496, 19.6288, 0.152]
          - [2019.5501, 19.7325, 0.0157]
          - [2019.5503, 19.7552, 0.0168]
          - [2019.5508, 19.6653, 0.0296]
          - [2019.8815, 19.6976, 0.0234]
          - [2019.8817, 19.7523, 0.0499]
          - [2019.9631, 19.7333, 0.0296]
reproduce:
  command: "python3 findings/code/5xmm-j231833-cv-candidate/reproduce.py"
  files:
    - path: "findings/code/5xmm-j231833-cv-candidate/reproduce.py"
      label: "Boresight/PM match, chance-alignment, X-ray/SED, and epoch-variability verification"
    - path: "findings/code/5xmm-j231833-cv-candidate/summary_data.json"
      label: "Exact archival XMM-Newton, Gaia DR4, GALEX, SkyMapper DR4, and VHS DR5 measurements"
    - path: "findings/code/5xmm-j231833-cv-candidate/gaia_dr4_epoch_photometry.csv"
      label: "Raw Gaia DR4 EPOCH_PHOTOMETRY table (72 transits)"
  repo: null
  data_inputs: "ESA Gaia DR4 TAP & DataLink (source_id=6550179890699442816); XMM-Newton 5XMM-DR14 (ObsID 0894000501, PI Tim Schrabback, target SPT-CLJ2317-3648); GALEX GR6/7, SkyMapper DR4, VHS DR5, Legacy Surveys DR10."
credit:
  observed_by: "ESA XMM-Newton (ObsID 0894000501, PI Tim Schrabback); ESA Gaia (DPAC); Legacy Surveys; GALEX; SkyMapper; VISTA VHS"
  measured_by: "Siam Siraji (@SSJ2024) with AI-assisted archival analysis"
  found_by: "Optical white-dwarf candidate catalogued as WDJ231833.82-364929.33 by Gentile Fusillo et al. (2021) and X-ray source in 5XMM-DR14 (Webb et al.); X-ray/Gaia association, composite NIR-excess SED, and CV-candidate identification by Siam Siraji (@SSJ2024)"
data:
  survey: "XMM-Newton 5XMM-DR14 + Gaia DR4 + GALEX + SkyMapper DR4 + VHS DR5 + Legacy Surveys DR10"
  release: "5XMM-DR14; Gaia DR4 (Dec 2026); Legacy Surveys DR10"
  usage_rules: "All archival catalogs and Legacy Surveys DR10 cutout are public data."
known_check:
  date: "2026-12-21"
  sources:
    - "Skydex index (1,889 findings) + GitHub code search"
    - "SIMBAD CfA TAP (data to 2026-10-14), Gaia DR4 (gaia_source, vari_classifier_result), Gaia DR3 (DSC), ALeRCE/ZTF"
    - "HEASARC XMM-Newton 5XMM-DR14, 4XMM-DR13/14, eRASS1, Chandra CSC, Swift 2SXPS, RASS, XMMSL3"
    - "VizieR CfA: B/vsx/vsx (2026-10-18 snapshot), B/cb/cbdata (Ritter & Kolb), V/123A (Downes), J/MNRAS/524/4867 (Inight+23), J/MNRAS/508/3877 (Gentile Fusillo+21), VII/294 (Milliquas)"
    - "NED TAP, TNS, ASAS-SN, OpenAlex, arXiv, Zenodo, Google Search"
  result: "Uncatalogued as an X-ray source counterpart or cataclysmic variable. SIMBAD CfA (data to 2026-10-14) lists only Gaia DR3 6550179890699442816 (WD?, 1 ref: 2021MNRAS.508.3877G Gentile Fusillo+21, P_WD = 0.762), Gaia DR3 DSC misclassifies it as a quasar (0.999), and NED lists only the 2.1\" NW AllWISE entry WISEA J231833.76-364927.8 (excluded from our core SED); 0 hits in 4XMM, eRASS1, CSC, Swift, ALeRCE/ZTF, VSX (CfA 2026-10-18 snapshot), Ritter-Kolb, Downes, Inight+23, TNS, Skydex, and literature."
reported_to: "not yet"
---

## Plain-language summary
We matched an unstudied hard X-ray source detected serendipitously by XMM-Newton to a faint, flickering blue star 421 parsecs away that had previously been listed only as a passive white-dwarf candidate and misclassified as a distant quasar. Combining its hard, variable X-rays, decade-scale optical variability, and a red near-infrared excess points to an accreting white dwarf—a candidate magnetic cataclysmic variable—hiding in plain sight at high Galactic latitude.

## Introduction
High-latitude accreting white dwarfs (cataclysmic variables, or CVs) are often missed by optical quasar or single-white-dwarf selections unless paired with hard X-ray detections. `5XMM J231833.9-364930` sits 10.1 arcminutes off-axis in a 31.4 ks XMM-Newton observation targeting the galaxy cluster SPT-CLJ2317-3648 (`ObsID 0894000501`, 2022 December 7) and has no counterpart in earlier X-ray catalogs or CV compilations.

## Methods
We cross-matched high-significance, clean (`sum_flag = 0`) serendipitous `5XMM-DR14` sources against isolated Gaia DR4 white-dwarf-locus stars and checked field astrometry using 7 nearby `<2"`-error XMM-Gaia matches within 9 arcminutes. We verified optical variability using raw Gaia DR4 `EPOCH_PHOTOMETRY` (72 transits), assembled a UV-to-NIR spectral energy distribution from GALEX, SkyMapper DR4, and VISTA VHS DR5, and audited catalog/literature novelty across SIMBAD, HEASARC, VizieR CfA, NED, OpenAlex, arXiv, and Skydex.

## Results
Propagating Gaia DR4 `6550179890699442816` (`G = 19.87`, `BP-RP = +0.163`, `d = 421 +61/-47 pc`, `M_G = 11.75`, `RUWE = 0.994`) from J2017.5 to the 2022.93 XMM epoch (`pmRA = +22.50`, `pmDec = -21.51 mas yr^-1`) and removing the 7-source field boresight offset (`-0.44", +0.58"`) reduces the X-ray/optical separation from `1.256"` to `0.361"` (chance coincidence `P_any = 1.18e-4`, `P_wd = 1.61e-7`; raw `P_wd = 1.95e-6`). The X-ray source (`ep_det_ml = 3621`, `980.5 +/- 36.5` pn counts, `pn_pileup = 0.136`) has `Fx(0.2-12 keV) = 3.32e-13 erg cm^-2 s^-1` (`Lx = 7.04e30 erg s^-1`, `Fx/Fopt = 1.17`), with 46% of its flux in 4.5-12 keV and intra-observation variability `fvar = 0.308 +/- 0.082` (`chi^2` probability `0.0085`). Gaia DR4 epoch photometry spans `G = 19.63-20.05` (`chi^2 = 1075/71`, `rchi^2 = 15.15`, untrained Gaia CV score `0.988`), while the SED shifts from a blue UV-optical continuum (`NUV = 19.89`, `g = 19.78`, `i = 20.15`, `g-i = -0.38`) to a strong near-infrared excess in VHS DR5 (`0.26"` match: `J = 18.93`, `Ks = 17.77`, `i-J = +1.22`, `J-Ks = +1.17`).

| Observable | Value | Context |
|---|---|---|
| Astrometric match | `0.361"` (PM + boresight) | `1.256"` raw; `0` other Gaia sources `<15"` |
| X-ray `Fx` / `Lx` | `3.32e-13 erg cm^-2 s^-1` / `7.04e30 erg s^-1` | 46% in 4.5-12 keV; `fvar = 0.308 +/- 0.082` |
| Gaia DR4 optical | `G = 19.87` (`19.63-20.05`), `M_G = 11.75` | `d = 421 pc`, `BP-RP = +0.163`, `rchi^2 = 15.15` |
| Composite SED | `g-i = -0.38`, `i-J = +1.22`, `J-Ks = +1.17` | Hot WD/accretion + cool donor or cyclotron IR |

## Discussion
We intentionally do not claim an orbital period from Gaia's sparse 72-epoch sampling because candidate periodogram peaks cluster near Gaia's `4 d^-1` spin-rate harmonics, and we note that the nearest AllWISE catalog entry (`W1 = 17.68, W2 = 16.59`) is offset `~2.0"` northwest and left out of our core SED claim. The hard X-rays, `Fx/Fopt = 1.17`, and VHS near-infrared excess favor a magnetic CV (polar or intermediate polar), though a quiescent dwarf nova or white-dwarf+M-dwarf binary with an active donor remains possible without spectroscopy. A single low-resolution optical spectrum checking for Balmer and He II `4686 A` emission lines (or cyclotron humps) will definitively confirm or refute the CV classification.
