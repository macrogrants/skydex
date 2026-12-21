---
id: tic-64599527-b-candidate
name: TIC 64599527 b (candidate)
short_description: "Uncataloged 3.23-day grazing transit candidate in a Gaia DR4 hierarchical brown-dwarf + M-dwarf triple (T = 10.06)"
subtitle: 'Bright 148.7 pc G2V solar twin (T = 10.06) · P = 3.232080 d (20.6σ, 6 TESS sectors) · Gaia DR4 45.2 M_Jup BD + 1.635" M1.5V triple'
claim: >-
  Six sectors of NASA TESS photometry spanning 7.8 years (Sectors 7, 33, and 34 TESS-SPOC FFIs; Sectors 87 and 88 QLP FFIs; and Sector 109 SPOC 120 s; 42 transits across 883 orbital cycles) reveal an uncataloged, high-significance (20.57 sigma, combined depth 996.2 +/- 48.4 ppm) grazing periodic transit signal at P = 3.23208029 +/- 0.00000188 d around the bright solar twin TIC 64599527 (TYC 6528-02343-1, Gaia DR4 5611405700286465024; T = 10.06, d = 148.69 +/- 0.16 pc). Six archival SMARTS 1.5 m / CHIRON high-resolution spectra (R = 80,000; 2021 Feb-Mar) show a single-lined G2V star (Teff = 5877 +/- 154 K, M = 1.091 +/- 0.075 M_sun, R = 0.999 +/- 0.064 R_sun, SB2 negative to < 5.85% at 3 sigma) and exclude any stellar, brown-dwarf, or massive hot-Jupiter eclipsing companion on Primary A (95% < 0.64-0.66 M_Jup, 3 sigma < 1.83-1.91 M_Jup). ESA Gaia DR4 resolves the host into a hierarchical triple containing an inner 5.78-year, 45.2 +3.6/-3.8 M_Jup astrometric brown dwarf Ab (a = 3.36 AU, e = 0.448, i = 83.7 deg; ascending-node degeneracy broken against the -1.27 +/- 0.39 km/s CHIRON-Gaia RV offset at Bayes factor 70.6) and a bound M1.5V outer companion B at 1.635 arcsec (243 AU projected, 6.31 sigma curved relative acceleration). Because the short V-shaped transit (T14 = 0.85-0.92 h, 99.3% grazing) admits both a grazing giant-planet candidate on Primary A (Rp = 7.39 +6.39/-2.35 R_Earth) and an eccentric grazing eclipsing binary on the unresolved 1.635 arcsec Companion B (TRICERATOPS v1.1.0 FPP = 0.381-0.469, NFPP = 0.0058-0.0067 with Companion B retained and zero archival speckle/AO imaging), I report this target honestly as a high-priority conditional planet candidate pending 1.65 arcsec resolved southern transit photometry (first prime CTIO window 2027-02-01 UTC, 46 sigma host-separation test) and high-resolution imaging.
claim_type: new discovery
kind: exoplanet candidate
uat:
  - Exoplanet astronomy
  - Transit photometry
  - Brown dwarfs
  - Trinary stars
moving: false
discoverer: "Anton Wilhelm Doos (@dlab-anton)"
discovered_date: "2026-12-19"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  blink_surveys:
    - dss2
    - ps1
    - unwise
coords:
  ra_deg: 107.039185
  dec_deg: -25.169002
identifiers:
  - TIC 64599527
  - TYC 6528-02343-1
  - TYC 6528-2343-1
  - 2MASS J07080941-2510086
  - WISEA J070809.40-251008.3
  - Gaia DR4 5611405700286465024
  - Gaia DR3 5611405700286465024
  - TIC 778987026
  - Gaia DR4 5611405700298272512
  - Gaia DR3 5611405700294045056
summary_rows:
  - label: period
    value: "3.232080 d"
    dim: "±0.000002 d (42 transits across 6 TESS sectors, 7.8 yr; 20.57σ)"
  - label: transit depth & shape
    value: "996 ± 48 ppm"
    dim: "T_14 = 0.85–0.92 h · grazing V-shape (99.3% grazing; b = 1.01)"
  - label: candidate radius (Host A)
    value: "7.39 R⊕"
    dim: "+6.39/−2.35 R⊕ (0.66 R_Jup; 5–95% 4.4–20.7 R⊕ · T_eq = 1350 K)"
  - label: CHIRON RV limit (Host A)
    value: "< 0.64 M_Jup (95%)"
    dim: "3σ < 1.83–1.91 M_Jup (6 R = 80,000 spectra; SB2 negative < 5.85%)"
  - label: Gaia DR4 brown dwarf Ab
    value: "45.2 M_Jup"
    dim: "+3.6/−3.8 M_Jup · P = 5.78 yr · e = 0.448 · a = 3.36 AU · node BF = 70.6"
  - label: bound companion B
    value: '1.635" M1.5V'
    dim: "243 AU projected · G = 15.01 · F_B/F_A = 2.54% (TESS) · 6.3σ DR4 curvature"
  - label: status & TRICERATOPS
    value: "Candidate (not validated)"
    dim: "FPP = 0.381–0.469 · NFPP = 0.0058–0.0067 (Comp B retained, 0 AO/speckle)"
  - label: decisive test
    value: "2027-02-01 CTIO"
    dim: '1.65" resolved transit (46σ if on B: 4.02% depth) + southern AO/speckle'
viewer_data:
  plot:
    mode: phase
    title: "TIC 64599527 — 6-sector (42 transits) & Sector 109 SPOC 120 s phase-folded light curve (P = 3.232080 d)"
    x_label: "Time from mid-transit (hours)"
    y_label: "Relative flux (ppm)"
    y_ref: 0
    series:
      - label: "All 6 TESS sectors (42 transits, 9-min bins)"
        points:
          - [-2.325, 18.0, 89.7]
          - [-2.175, -77.0, 88.4]
          - [-2.025, 82.9, 80.8]
          - [-1.875, 103.6, 88.0]
          - [-1.725, 67.0, 92.5]
          - [-1.575, 2.9, 84.2]
          - [-1.425, -119.7, 93.0]
          - [-1.275, -25.8, 90.3]
          - [-1.125, -79.2, 84.2]
          - [-0.975, -119.0, 87.1]
          - [-0.825, 39.5, 92.6]
          - [-0.675, 63.9, 91.4]
          - [-0.525, 1.0, 81.7]
          - [-0.375, -166.3, 90.4]
          - [-0.225, -773.2, 92.2]
          - [-0.075, -1039.7, 84.7]
          - [0.075, -901.2, 94.6]
          - [0.225, -836.6, 90.3]
          - [0.375, -266.6, 83.6]
          - [0.525, -37.0, 87.9]
          - [0.675, 63.6, 92.8]
          - [0.825, -126.0, 90.4]
          - [0.975, 194.6, 82.3]
          - [1.125, -89.0, 91.0]
          - [1.275, -26.1, 94.1]
          - [1.425, 55.1, 84.8]
          - [1.575, -51.8, 94.0]
          - [1.725, 18.2, 92.1]
          - [1.875, 67.2, 83.6]
          - [2.025, 105.9, 87.7]
          - [2.175, 16.5, 92.5]
          - [2.325, -51.7, 90.9]
      - label: "SPOC 120 s Sector 109 (6 transits, 9-min bins)"
        points:
          - [-2.325, 247.4, 212.2]
          - [-2.175, 514.4, 220.2]
          - [-2.025, 199.4, 216.1]
          - [-1.875, 53.9, 220.1]
          - [-1.725, -50.5, 216.1]
          - [-1.575, -396.1, 234.2]
          - [-1.425, -431.5, 212.0]
          - [-1.275, -53.0, 224.3]
          - [-1.125, -138.3, 215.7]
          - [-0.975, -174.5, 220.0]
          - [-0.825, -43.6, 212.0]
          - [-0.675, -103.8, 228.9]
          - [-0.525, -22.6, 215.9]
          - [-0.375, 6.5, 220.0]
          - [-0.225, -808.9, 211.9]
          - [-0.075, -735.4, 219.9]
          - [0.075, -899.0, 228.0]
          - [0.225, -1054.4, 224.3]
          - [0.375, 130.0, 211.9]
          - [0.525, 185.0, 233.9]
          - [0.675, 397.9, 220.1]
          - [0.825, -2.7, 219.9]
          - [0.975, -7.4, 215.8]
          - [1.125, -184.4, 229.1]
          - [1.275, -255.9, 215.8]
          - [1.425, -180.4, 233.5]
          - [1.575, 111.8, 219.5]
          - [1.725, 75.2, 228.5]
          - [1.875, 302.1, 215.8]
          - [2.025, 170.2, 224.4]
          - [2.175, 53.2, 215.5]
          - [2.325, 131.6, 228.7]
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: "Public NASA MAST TESS SPOC 120 s (Sector 109), TESS-SPOC FFI (Sectors 7, 33, 34), and MIT QLP FFI (Sectors 87, 88) light curves and Target Pixel Files for TIC 64599527; 6 public SMARTS 1.5 m / CHIRON high-resolution spectra on ExoFOP-TESS (UT 2021-02-17 to 2021-03-26, PIs G. Zhou & S. Quinn); and ESA Gaia DR4/DR3 astrometry, Non-Single-Star orbital tables, and 17-epoch RVS spectroscopy."
credit:
  observed_by: "NASA TESS Mission (SPOC, TESS-SPOC, MIT QLP), SMARTS 1.5 m / CHIRON (PIs G. Zhou & S. Quinn via ExoFOP-TESS), ESA Gaia"
  measured_by: "Anton Wilhelm Doos (@dlab-anton)"
  found_by: "Anton Wilhelm Doos (@dlab-anton)"
data:
  survey: "NASA TESS, SMARTS 1.5 m / CHIRON, ESA Gaia DR4/DR3"
  release: "TESS Sectors 7, 33, 34, 87, 88, 109; ExoFOP-TESS CHIRON (2021); Gaia DR4/DR3"
  usage_rules: "Public NASA MAST, ExoFOP-TESS, and ESA Gaia archive data"
known_check:
  date: "2026-12-19"
  sources:
    - "NASA Exoplanet Archive (ps, pscomppars, toi)"
    - "ExoFOP-TESS (TOIs, CTOIs, planet_parameters, spectroscopy, imaging, observing notes)"
    - "SIMBAD (CfA mirror, 30 arcsec cone) & VizieR (CfA mirror: Prsa et al. 2022 TESS EB catalog & HARPS-RVBank)"
    - "MAST TESS products & ExoMAST TCEs"
    - "ESA Gaia DR4 & DR3 (astrometry, RVS, Non-Single-Star, Variability, and Exoplanet tables)"
    - "Bibliographic & preprint indices (arXiv, Crossref, OpenAlex full-text search, Zenodo)"
    - "Public precision-RV archives (ESO Science Archive TAP, Keck KOA HIRES/KPF/NIRC2, WIYN NEID TAP, TNG/IA2 HARPS-N TAP)"
    - "Automated candidate registries & portals (Eumemic, sciscape.io)"
    - "Skydex published findings, follow-ups, code catalogs, & open pull requests; public GitHub searches; public web searches"
  result: "0 prior planet claims, 0 TOIs, 0 CTOIs, 0 SPOC TCE/DV reports, 0 Gaia DR4 transit/EB/exoplanet entries, 0 arXiv/Crossref/OpenAlex/Zenodo/Eumemic/Skydex/GitHub/web planet records. ExoFOP-TESS hosts 6 archival SMARTS/CHIRON spectra (0 imaging, 0 planet parameters); all external precision-RV archives return 0 spectra."
reported_to: "not yet — archival manuscript and ground-based follow-up coordination in preparation"
---

## Plain-language summary

I report a newly discovered, uncataloged `3.232080`-day periodic transit signal (`20.6σ` across six NASA TESS sectors spanning `7.8 years`) around the bright (`T = 10.06`), nearby (`148.7 pc`) solar-type star **TIC 64599527** (`TYC 6528-02343-1`), which ESA Gaia DR4 reveals to be a hierarchical triple hosting both a `5.78`-year, `45.2 M_Jup` astrometric brown dwarf (`Ab`) and a bound `1.635"` M1.5V outer stellar companion (`B`). Six public SMARTS `1.5 m` / CHIRON high-resolution spectra decisively rule out any eclipsing star or brown dwarf around the bright primary star (`3σ < 1.83–1.91 M_Jup`), leaving a grazing giant-planet candidate on Primary A competing against an eccentric eclipsing binary on the unresolved `1.635"` M-dwarf companion — a dichotomy that a single `2.5`-hour resolved southern ground-based transit observation (starting `2027-02-01 UTC` at CTIO) will settle at `~46σ`.

## Prior-art & Novelty Check

I executed a comprehensive live multi-archive prior-art, literature, and radial-velocity audit on **`2026-12-19 UTC`** across Primary A aliases (`TIC 64599527`, `TYC 6528-02343-1`, `TYC 6528-2343-1`, `2MASS J07080941-2510086`, `Gaia DR4/DR3 5611405700286465024`) and Companion B aliases (`TIC 778987026`, `Gaia DR4 5611405700298272512`, `Gaia DR3 5611405700294045056`), querying every channel listed below:

- **NASA Exoplanet Archive (`ps`, `pscomppars`, `toi`):** `0` confirmed-planet rows in `ps` and `pscomppars` and `0` TESS Objects of Interest in `toi` by ID, alias, or sky-cone query.
- **ExoFOP-TESS (`TOIs`, `CTOIs`, `planet_parameters`, spectroscopy, imaging, observing notes):** `0` TOIs, `0` CTOIs, `0` planet-parameter entries, `0` high-resolution imaging observations or contrast curves, and `0` observing notes. ExoFOP-TESS archives `6` public SMARTS `1.5 m` / CHIRON (`R = 80,000`) spectra obtained between `2021-02-17` and `2021-03-26 UT` (PIs G. Zhou & S. Quinn) plus spectroscopic stellar-parameter summaries, with no accompanying planet alert or published candidate.
- **SIMBAD & VizieR (CfA mirror):** SIMBAD (`30"` cone) returns solely the single star `TYC 6528-2343-1` (`otype = *`, `0` planet children, `1` non-exoplanet catalog citation: Ruiz-Dern et al. 2018 photometric red-clump calibration). VizieR (`60"` cone) returns `0` entries in the Prša et al. (2022) TESS Eclipsing Binary catalog (`J/ApJS/258/16`) and `0` entries in HARPS-RVBank (`J/A+A/636/A74`).
- **MAST TESS Products & ExoMAST TCEs:** Public light curves exist in `SPOC` (Sector 109), `TESS-SPOC` (Sectors 7, 33, 34), `QLP` (Sectors 7, 33, 34, 87, 88), `TARS`, `TGLC`, `T16`, and `GSFC-ELEANOR-LITE`, with `0` SPOC Data Validation (DV) reports or Threshold Crossing Events (TCEs).
- **ESA Gaia DR4 & DR3:** `0` matches in `gaiadr4.gaia_exoplanet_candidates`, `gaiadr4.vari_planetary_transit`, and `gaiadr4.vari_eclipsing_binary`. Gaia DR4 Non-Single-Star tables do catalog the inner astrometric brown-dwarf orbit (`gaiadr4.nss_two_body_orbit` + `nss_masses`, `P = 2112.4 d`) and the wide bound M-dwarf pair (`gaiadr4.nss_resolved_pair`, `sep = 1.635"`), which form part of the hierarchical architecture analyzed here.
- **Bibliographic & Preprint Indices (`arXiv`, `Crossref`, `OpenAlex`, `Zenodo`):** `0` matches across `5` quoted `arXiv` API queries, `0` exact title/abstract matches across `3` `Crossref` queries, `0` matches across `14` completed `OpenAlex` full-text queries covering Primary A (`8` queries) and Companion B (`6` queries), and `0` matches across `4` quoted `Zenodo` API queries plus `33` scanned community exoplanet records (`170` attachments).
- **Automated Registries & Portals (`Eumemic`, `sciscape.io`):** `0` entries across all `4` public `Eumemic` candidate tables and `0` results on `sciscape.io`.
- **Public Precision Radial-Velocity & Adaptive-Optics Archives:** `0` spectra or AO frames across the **ESO Science Archive TAP** (`ivoa.ObsCore`, `20"` and `60"` cones), **Keck Observatory Archive TAP** (`HIRES`, `KPF`, `NIRC2` AO), **WIYN NEID Archive TAP** (`neidl0` and `neidl2_all`), and **TNG/IA2 HARPS-N Async TAP** (`120"` cone and target-name queries). Automated queries to the Gemini Archive and OHP SOPHIE/ELODIE portals returned `HTTP 403` and are not counted as cleared (at $\delta = -25.17^\circ$, the target also sits low from OHP).
- **Skydex, Public GitHub, & Web Search:** `0` published Skydex findings, follow-ups, code catalog entries, or open pull requests (`macrogrants/skydex` checked `2026-12-19 UTC`), `0` public GitHub repository or code matches, and `0` exoplanet claims in public web searches.

## Evidence

### 1. Six-Sector TESS Photometry, Localization, & Grazing Dual-Host Modeling

- **High-significance multi-cycle transit recovery (`42` transits, `7.8 yr`, `883` cycles):** Combining `S7` (`1800 s`), `S33` (`600 s`), and `S34` (`600 s`) TESS-SPOC FFI light curves, `S87` and `S88` (`200 s`) MIT QLP FFI light curves, and `S109` (`120 s`) SPOC light curves yields a coherent periodic signal at **$P = 3.23208029 \pm 0.00000188\,\mathrm{d}$** and **$T_{0,\mathrm{ref}} = 2460700.696587 \pm 0.000638\,\mathrm{BJD}_{\mathrm{TDB}}$** (first Sector 7 epoch `2458493.185750 ± 0.001433 BJD_TDB`). The combined 6-sector transit depth is **`996.2 ± 48.4 ppm`** ($\mathrm{SNR} = 20.57$), with independent detections in every individual sector (`S7`: `1104 ± 133 ppm`, `8.31σ`; `S33`: `1003 ± 114 ppm`, `8.81σ`; `S34`: `1115 ± 104 ppm`, `10.77σ`; `S87`: `905 ± 134 ppm`, `6.77σ`; `S88`: `899 ± 117 ppm`, `7.66σ`; `S109`: `918 ± 119 ppm`, `7.71σ`).
- **Photometric diagnostics:** Odd and even transit depths agree within `1.08σ` raw (`1.04σ` after Gaussian-process whitening; `1.24σ` in `S109` alone). A full-phase ($\phi \in [0.05, 0.95]$) variable-duration secondary-eclipse scan calibrated against `1,000` empirical block-shift null draws yields no significant secondary eclipse (`p = 0.4456`, `3σ < 240 ppm`; at $\phi = 0.50$: `39.2 ± 57.5 ppm`, `3σ < 212 ppm`). Profile-likelihood per-transit timing across `27` well-constrained epochs shows no significant TTVs ($\Delta\chi^2 = 28.84$ for `25` dof, $p = 0.2708$). Primary A shows a `~2,300 ppm` rotational spot modulation near `P_rot = 6.11 ± 0.43 d` (confirmed in `gaiadr4.vari_rotation_modulation`, $\mathrm{FAP} = 6.8 \times 10^{-4}$), explaining the elevated raw out-of-transit red noise ($\beta_{\mathrm{red}} = 4.26$ raw vs. `1.14` after local transit-window detrending).
- **Target Pixel File localization:** Out-of-transit PSF-fixed 2D Gaussian difference imaging across all four SPOC/TESS-SPOC TPFs (`S7, S33, S34, S109`) places the transit centroid on the `TIC 64599527` pair (`S109` offset `0.79"`, $z_{2\mathrm{D}} = 0.12$) and decisively excludes the bright `21.3"` (`4.81%` flux) neighbor `TIC 64599542` at **`16.5σ`** combined ($\Delta\chi^2 = +270.88$; `12.0σ` in `S109` alone). However, TESS's `21"/px` pixels cannot spatially separate Primary A from the `1.635"` bound Companion B (`0.60σ`).
- **Grazing V-shape geometry & Host A vs. Host B modeling:** Because the measured transit duration ($T_{14} = 0.85\text{–}0.92\,\mathrm{h}$) is roughly one-third of an equatorial circular G2V transit (`2.62 h`), limb-darkened `Mandel & Agol (2002)` MCMC fits across all six sectors show a strongly grazing geometry:

| Model (All 6 Sectors) | $\Delta\chi^2_{\mathrm{formal}}$ | $\Delta\mathrm{BIC}$ | $R_p$ or $R_{\mathrm{comp}}$ ($R_\oplus$) | Impact Parameter $b$ | $e$ (med / 95% UL) | $T_{14}$ (h) | Grazing Frac. ($T_{23} = 0$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Host A Circular (`A1`)** | `0.00` | **`0.00`** | $7.39^{+6.39}_{-2.35}$ (`0.66 R_Jup`) | $1.012^{+0.071}_{-0.031}$ | `0` (fixed) | `0.916` | `99.3%` |
| **Host A Eccentric (`A2`)** | `+0.05` | `+16.97` | $5.55^{+4.01}_{-1.37}$ (`0.50 R_Jup`) | $0.990^{+0.049}_{-0.027}$ | `0.20 / < 0.59` | `0.903` | `84.0%` |
| **Host B Circular (`B1`)** | `+11.05` | `+18.45` | $17.90^{+6.14}_{-4.34}$ (`1.60 R_Jup`) | $1.085^{+0.144}_{-0.119}$ | `0` (fixed) | `1.174` | `99.9%` |
| **Host B Eccentric (`B2`)** | `+1.14` | `+25.13` | $23.67^{+12.63}_{-9.20}$ (`2.11 R_Jup`) | $1.174^{+0.293}_{-0.247}$ | `0.47 / < 0.70` | `0.989` | `99.6%` |

Under Host A (`M_A = 1.091 ± 0.075 M_sun`, `R_A = 0.999 ± 0.064 R_sun`, `Teff = 5877 ± 154 K`), the candidate orbits at $a = 0.04405\,\mathrm{AU}$ ($S_{\mathrm{inc}} = 553\,S_\oplus$, $T_{\mathrm{eq}} = 1350\,\mathrm{K}$ at $A_B = 0$ or `1234 K` at $A_B = 0.3$). While circular Host A beats circular Host B by $\Delta\mathrm{BIC} = +18.45$, an **eccentric grazing eclipsing binary on Companion B (`B2`) matches the transit shape within $\Delta\chi^2 = +1.14$** ($\Delta\mathrm{BIC}(B2 - A2) = +8.16$), demonstrating that TESS photometry alone cannot separate Host A from an eccentric Companion B scenario.

### 2. Six Public SMARTS/CHIRON Spectra: No Stellar/BD EB on Primary A

Extracting multi-order radial velocities, line widths, and bisector inverse slopes across `24` clean optical orders (`4770–6260 Å`) of all `6` archival SMARTS `1.5 m` / CHIRON (`R = 80,000`, Feb 17 – Mar 26, 2021; `37.83 d` baseline covering both orbital quadratures $\phi = 0.33$ and $\phi = 0.78\text{–}0.79$) yields:

- **Single-lined G2V spectrum:** Zero secondary spectral peaks across optical (`3σ F_2/F_1 < 5.85%`), red (`6400–6800 Å`, `< 8.39%`), and far-red (`7400–8750 Å`, `< 16.18%`) orders. Bisector inverse slopes show zero correlation with RV (G2 mask Pearson $r = +0.071$, $p = 0.893$), and line widths are constant ($\mathrm{FWHM} = 10.844 \pm 0.090\,\mathrm{km\,s}^{-1}$, $v\sin i = 6.69 \pm 0.50\,\mathrm{km\,s}^{-1}$ CCF / `7.73 ± 0.06 km/s` spectral synthesis, consistent with nearly edge-on spin for $P_{\mathrm{rot}} = 6.11\,\mathrm{d}$).
- **Tight planetary mass ceiling on Host A:** Leave-one-out self-template RVs exhibit `RMS = 32.8 m/s` (G2 binary-mask `RMS = 40.1 m/s`, dropping `24%` to **`30.5 m/s`** after subtracting the Gaia DR4 brown dwarf `Ab` acceleration). Evaluated at the 6-sector transit ephemeris and $M_A = 1.091\,M_\odot$, CHIRON strictly excludes any stellar, brown-dwarf, or massive hot-Jupiter companion on Host A:
  - **Circular orbit (G2 mask, `Ab` drift subtracted):** **`95% < 0.641 M_Jup`** (`K < 83.1 m/s`), **`3σ < 1.834 M_Jup`** (`K < 237.6 m/s`).
  - **Circular orbit (LOO raw):** **`95% < 0.656 M_Jup`** (`K < 85.1 m/s`), **`3σ < 1.912 M_Jup`** (`K < 247.6 m/s`).
  - **Eccentric orbit ($e \le 0.5$, LOO):** `95% < 0.787 M_Jup`, `3σ < 2.101 M_Jup`.
- **Fiber-geometry boundary:** Because CHIRON's entrance fiber has radius `1.35"` (`2.7"` diameter), Companion B at `1.635"` lies `0.285"` outside the fiber edge, contributing only `0.28%–0.38%` optical contamination under the observed `0.70"–1.92"` seeing. Consequently, CHIRON rules out an eclipsing binary on **Primary A** (`>99.5%` of fiber light), but leaves an eclipsing companion on **Companion B** unconstrained.

### 3. Gaia DR4 Hierarchical Triple Architecture, Ascending-Node Break, & Two-Stage ZLK Cascade

- **Inner astrometric brown dwarf `Ab` (`gaiadr4.nss_two_body_orbit` + `nss_masses`):** Exact `12 × 12` Gaia DR4 covariance propagation yields $P_{Ab} = 2112.4 \pm 225.6\,\mathrm{d}$ (`5.78 yr`), $e_{Ab} = 0.448 \pm 0.074$, $i_{Ab} = 83.73^\circ \pm 1.85^\circ$, $a_{Ab} = 3.36^{+0.24}_{-0.25}\,\mathrm{AU}$ ($q = 1.86\,\mathrm{AU}$ to $Q = 4.85\,\mathrm{AU}$), $m_{Ab} = 45.16^{+3.55}_{-3.82}\,M_{\mathrm{Jup}}$ (`44.8 M_Jup` in DPAC `nss_masses`), and primary RV semi-amplitude $K_1 = 0.730 \pm 0.030\,\mathrm{km\,s}^{-1}$.
- **Breaking the `180°` ascending-node degeneracy (`BF = 70.6`):** The 2021 CHIRON systemic velocity (`+33.210 ± 0.15 km/s`) sits **`-1.27 ± 0.39 km/s`** below the 17-epoch Gaia DR4 RVS velocity (`+34.485 ± 0.363 km/s`, `2015–2020`) and `-1.58 ± 0.43 km/s` below Gaia DR3 RVS (`+34.788 ± 0.408 km/s`), while displaying a positive intra-campaign G2 slope (`+1.79 ± 2.59 m/s/d`). Joint Bayesian comparison of the two astrometrically identical `180°` node branches decisively favors the flipped branch (**$\omega_1 = 203.3^\circ$, $\Omega = 221.8^\circ$**) with **`BF = 70.6` (`98.60%` posterior probability)** (`BF = 9.50` even with a conservative `0.50 km/s` systematic zero-point margin); `0.0%` of unconditioned draws from the opposite branch match the CHIRON–DR4 offset even within `2σ`. Shifting `+1.2σ` along the astrometric `(a_0, P)` covariance valley to $P_{Ab} = 2392^{+142}_{-123}\,\mathrm{d}$ ($e = 0.363$, $m_{Ab} = 48.6 \pm 2.7\,M_{\mathrm{Jup}}$) places periastron at `2021.21`, matching both the `-1.12 km/s` RV offset (`0.4σ`) and the `+1.79 m/s/d` CHIRON slope simultaneously.
- **Bound M1.5V outer companion `B` (`TIC 778987026`, `Gaia DR4 5611405700298272512`):** Located at `1.635"` (`PA = 344.23°`, `243.2 AU` projected, `~306 AU` typical deprojected), solved jointly with Primary A in `gaiadr4.nss_resolved_pair` with **`6.31σ` curved orbital acceleration** (`>99.99%` physically bound; $\Delta v_{\mathrm{tan}} = 2.63\,\mathrm{km\,s}^{-1} < v_{\mathrm{esc}} = 3.44\,\mathrm{km\,s}^{-1}$). Unblended Gaia DR4 `G = 15.009` ($M_G = 9.145$ at `148.69 pc`) indicates an M1.5V dwarf (`Teff = 3612 K`, `R_B = 0.481 R_sun`, `M_B = 0.484 M_sun`, clean `T_B = 14.046`, TESS flux ratio `F_B/F_A = 2.54%`, Gaia `G` flux ratio `1.57%`). Gaia DR4 also lists a highly disturbed entry (`5611405700294045056` at `1.061"` from A, `RUWE = 161.6`, missing `RP`) along the A–B axis, likely a PSF-bridge split artifact or unresolved close sub-binary within Companion B (`RUWE = 3.83`) that high-resolution imaging will resolve directly.
- **Two-stage secular von Zeipel–Lidov–Kozai (ZLK) cascade:** Both hierarchical tiers are deeply Holman & Wiegert (1999) stable ($a_{\mathrm{in}} = 0.044\,\mathrm{AU} \ll 0.69\,\mathrm{AU}$; $a_{Ab} = 3.36\,\mathrm{AU} \ll 55.9\,\mathrm{AU}$). Outer M-dwarf `B` actively pumps brown dwarf `Ab`'s eccentricity via ZLK oscillations on a **`1.09–1.68 Myr`** timescale ($\epsilon_{\mathrm{GR}} = 0.014 \ll 1$), naturally explaining $e_{Ab} = 0.448$. At the present `0.04405 AU` orbit of the transiting candidate, general relativistic apsidal precession ($\epsilon_{\mathrm{GR}} = 5.90 > 3$) quenches ZLK excitation from `Ab`; however, for any primordial formation separation beyond `a_crit,GR = 0.052 AU` (e.g., `0.10–0.50 AU`), `Ab` drives rapid ZLK + eccentric-octupole oscillations ($\tau_{\mathrm{ZLK}} = 400\text{–}4,400\,\mathrm{yr}$), providing a direct dynamical pathway for high-eccentricity migration into a grazing orbit ($i_{\mathrm{in}} = 83.68^\circ$ vs. $i_{Ab} = 83.73^\circ$, minimum mutual inclination `0.05°`, though true 3D mutual inclination depends on the unconstrained transit node $\Omega_{\mathrm{in}}$).

### 4. Statistical Vetting (`TRICERATOPS v1.1.0`) & Companion Completeness

Because no archival high-resolution imaging or ground-based resolved transit photometry exists, I retained Companion B (`TIC 778987026`) in all five active `TRICERATOPS v1.1.0` suites (`106` total trials at `10^6` draws/trial, Galactic-safe `TRILEGAL` parity `1.05×` vs. Gaia):

- **6-sector combined photometry (Companion B retained, `20` trials):** **`FPP_mean = 0.3808`** (`median = 0.3836`, `max = 0.4594`), **`NFPP_mean = 0.00577`** (`max = 0.00977`), with Companion B contributing `99.3%` of total `NFPP` (`0.00573`).
- **Sector 109 SPOC 120 s photometry (Companion B retained, `20` trials):** **`FPP_mean = 0.4695`** (`median = 0.4686`, `max = 0.5073`), **`NFPP_mean = 0.00672`** (`max = 0.00755`), with Companion B contributing `93.8%` of total `NFPP` (`0.00631`).
- **Diagnostic counterfactual without Companion B (`10` trials):** Dropping Companion B lowers `NFPP` to `0.00068`, **but `FPP` remains `0.4682`** (`>> 0.015`) because the grazing V-shaped transit (`T_14 = 0.84–0.92 h`) and absence of speckle/AO contrast curves leave a `10–100 AU` (`0.07"–0.68"`) companion-completeness blind spot (`2.3%` completeness in Monte Carlo injection-recovery simulations combining Gaia DR3/DR4 astrometry and CHIRON RVs).

## Confidence

**This discovery is reported explicitly as an unvalidated conditional planet candidate, not a statistically validated or dynamically confirmed exoplanet. Photometric and reconnaissance-spectroscopic vetting does not constitute statistical validation or dynamical mass confirmation. Statistical validation does not constitute dynamical mass confirmation.**

- **What is firmly established:** (1) The `P = 3.23208029 d` transit signal is astrophysical, coherent over `7.8 years` (`20.57σ`), and localized to the `TIC 64599527` A/B pair (`21.3"` neighbor excluded at `16.5σ`); (2) Primary A hosts an astrometric `45.2 M_Jup` Gaia DR4 brown dwarf `Ab` (`5.78 yr`, ascending-node `BF = 70.6`) and a bound `1.635"` M1.5V companion `B`; and (3) Primary A itself does not host a short-period stellar or brown-dwarf eclipsing binary (`3σ < 1.83–1.91 M_Jup`).
- **What remains open (and the exact decisive follow-up tests):**
  1. **Single-night `1.65"` resolved ground-based transit photometry (`<= 1.0"` seeing, $i'/z_s$):** If the transit occurs on Companion B (`F_B/F_A = 2.54%`), its undiluted depth is **`4.02%` (`40,164 ppm` / `44.6 mmag`)**, producing a **`~46σ`** single-transit detection even at `3 mmag / 3-min` PSF-deblended precision. Across `2027–2028`, `43` full low-airmass windows occur from southern `1 m`–`2 m` sites (`15` CTIO, `14` SAAO, `14` SSO), led by **`2027-02-01 02:33:17Z ± 1.11 min`** at CTIO (`01:18–03:48Z`, airmass `1.01`, Sun `-19°`, Moon `50°`) and `2027-02-07 13:41:54Z` at SSO.
  2. **Southern speckle or AO imaging (e.g., Gemini-South/Zorro or SOAR HRCam):** Closes the `0.07"–0.68"` (`10–100 AU`) completeness blind spot driving `TRICERATOPS` `SEB`/`STP` probability and directly resolves the disturbed Gaia DR4 `1.061"` split entry along the A–B axis.
  3. **2027–2028 southern precision radial velocities (`2–3` epochs over `6–12` months + phase coverage at `3.232 d`):** Will directly measure `Ab`'s predicted `0.6–1.1 km/s` RV swing through its `2027.8` periastron (`> 20σ`), lock its orbit and mass to `< 3%`, and measure or tighten the dynamical mass of the `3.232 d` inner candidate if confirmed on Primary A.

## Reproducibility

All input observations are publicly archived on NASA MAST (TESS Sectors `7, 33, 34, 87, 88, 109`), ExoFOP-TESS (six SMARTS `1.5 m` / CHIRON spectra `UT 2021-02-17` through `2021-03-26`), and the ESA Gaia Archive (`gaiadr4.gaia_source`, `nss_two_body_orbit`, `nss_masses`, `nss_resolved_pair`, `vari_rotation_modulation`, and `rvs_transit_description`). An archival technical manuscript and complete `CC-BY-4.0` reproducibility package are in preparation and will be linked in an in-place update once archived on Zenodo.
