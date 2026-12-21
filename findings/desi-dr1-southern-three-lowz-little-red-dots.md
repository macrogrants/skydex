---
id: desi-dr1-southern-three-lowz-little-red-dots
name: "DESI J085828.84-062833.3"
batch_count: 3
short_description: "Three untouched Southern DESI DR1 X-ray-quiet low-z Little Red Dot analogs vetted by four competing models"
claim: "Applying a continuously optimized four-model competing-hypothesis framework (blind N=44 independent-generator challenge TPR 22/22, FPR 0/22, ROC-AUC 1.000; real DESI DR1 controls 8/10 published Lin+2025/2026 LRDs vs. 0/24 QSO/outflow/Type-2/M-dwarf impostors, +0.20 sim-to-real TPR gap) across 1,740,169 spectra in 18 untouched Southern and bright-program DESI DR1 FastSpecFit v4.0 catalogs isolates three isolated, compact, Gaia-DR4 zero-proper-motion, X-ray- and radio-quiet Southern (Dec = -8.84 to -6.48 deg, z = 0.3759-0.4315) low-redshift Little Red Dot AGN analog candidates led by DESI J085828.84-062833.3 (pure PSF, GALEX NUV = 22.24, eRASS1_DE log L_X/L_bb < -1.91, BB_Fnu = 1.78, FWHM_Ha = 3,677 km/s, Ha/Hb = 5.58, Delta_BIC = +3,986) and bright-program DESI J031329.13-073256.0 (eRASS1_DE log L_X/L_bb < -2.12, beta_opt = +0.29, RUWE = 1.003); all three unlock formal modeling-audit pass verdicts (8/8 perturbations, 3/3 feature concealment, bidirectional B+R <-> Z transfer, 0.0 leakage)."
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
  cutout: "findings/assets/desi-dr1-southern-three-lowz-little-red-dots/cutout.webp"
  cutout_label: "DESI J085828.84-062833.3 · LS DR10 grz RGB (24″ FOV)"
  crosshair: true
  fov_arcsec: 24.0
  scale_label: "24″ FOV (0.262″/px LS DR10)"
  figure: "findings/assets/desi-dr1-southern-three-lowz-little-red-dots/figure.webp"
  figure_caption: "Three untouched Southern DESI DR1 low-z Little Red Dot AGN analog candidates vetted by four competing models: (a) Milky-Way-dereddened rest-frame UV-optical-MIR SEDs (GALEX NUV, DESI B/R/Z binned continuum, LS-DR10 grz, unWISE W1/W2) showing Balmer breaks and 4,055-4,411 K thermal envelopes vs. a classical blue Type-1 QSO (H3); (b) H1_LRD vs. best-rival BIC margins across the three finalists, 8/10 real Lin+2025/2026 DESI controls, and 0/24 real DESI impostors alongside the frozen blind N=44 synthetic benchmark; (c) native B+R-camera Hbeta + [O III] 4959,5007 narrow-line locks (27.2-62.2 sigma); (d) native Z-camera broad Halpha + [N II] profiles (FWHM = 2,284-3,677 km/s) with the [N II]-free concealed blue-wing test band shaded; (e) bidirectional native-camera transfer (B+R <-> Z) showing H1_LRD beating every rival in both directions; (f) 24″ LS-DR10 grz cutouts with 6.5″ WISE beam circles, Gaia DR4 RUWE, neighbor fractions, and X-ray luminosity upper limits."

coords:
  ra_deg: 134.620177
  dec_deg: -6.475919
  epoch_mjd: 60000.0

identifiers:
  - "DESI J085828.84-062833.3"
  - "DESI 39627630189742664"
  - "Gaia DR4 5757387854808746752"
  - "DESI J031329.13-073256.0"
  - "DESI 39627604751287054"
  - "Gaia DR4 5169306402765884672"
  - "DESI J022447.93-085014.1"
  - "DESI 39627574631990908"
  - "Gaia DR4 5176426698333677312"

summary_rows:
  - label: sample
    value: "3 Southern DESI DR1 LRD analogs"
    dim: "z = 0.3759–0.4315, Dec = −8.84° to −6.48° (dark + bright)"
  - label: lead object
    value: "DESI J085828.84-062833.3 (z = 0.4212)"
    dim: "Pure PSF, GALEX NUV = 22.24, eRASS1_DE log(L_X/L_bb) < −1.91"
  - label: deepest x-ray limit
    value: "DESI J031329.13-073256.0 (z = 0.3759)"
    dim: "main/bright, eRASS1_DE log(L_X/L_bb) < −2.12, RUWE = 1.003"
  - label: blind & real controls
    value: "Blind N=44: 22/22 TPR, 0/22 FPR"
    dim: "Real DESI controls: 8/10 Lin+25/26 pos · 0/24 neg · +0.20 gap"
  - label: audit & isolation
    value: "3/3 audit pass · 0.0 leakage"
    dim: "BiDir B+R↔Z wins · 8/8 perts · 3/3 conceal · WISE nb 1.9–2.4%"

reproduce:
  command: "python3 findings/code/desi-dr1-southern-three-lowz-little-red-dots/reproduce.py"
  files:
    - path: "findings/code/desi-dr1-southern-three-lowz-little-red-dots/catalog.csv"
      label: "Complete spectroscopic, photometric SED, LS-DR10 morphology, Gaia DR4, X-ray, and audit table for all 3 candidates"
    - path: "findings/code/desi-dr1-southern-three-lowz-little-red-dots/modeling_experiment.json"
      label: "Canonical sealed modeling-experiment/v1 bundle for lead object DESI J085828.84-062833.3"
    - path: "findings/code/desi-dr1-southern-three-lowz-little-red-dots/audit_summary.json"
      label: "Denominators, 59-object exclusion ledger, blind N=44 unblind receipt, real DESI controls, 3C 273 calibration, and all 3 pass receipts"
    - path: "findings/code/desi-dr1-southern-three-lowz-little-red-dots/reproduce.py"
      label: "Pure Python 3 stdlib offline verification script checking sealed integrity, controls, transfer wins, perturbations, concealment, and leakage"
  repo: null
  data_inputs: "DESI DR1 FastSpecFit v4.0 (18 Southern and bright/special/backup catalogs, 1,740,169 spectra) and native 3-camera B/R/Z iron healpix coadd FITS spectra; Legacy Surveys DR10 Tractor photometry and grz FITS/RGB cutouts; unWISE W1/W2; GALEX AIS; ESA Gaia DR4 TAP; CfA VizieR eRASS1 Main/Hard, 4XMM-DR14, CSC 2.1, 2SXPS, 2RXS, FIRST, NVSS, VLASS, RACS, Milliquas, SDSS DR16Q; SIMBAD basic; NED; ALeRCE ZTF; arXiv API."

credit:
  observed_by: "DESI Collaboration (DR1), DESI Legacy Imaging Surveys (DR10), NASA WISE/unWISE and GALEX, ESA Gaia (DR4), and eROSITA-DE (eRASS1)"
  measured_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted four-model 3-camera spectroscopic, SED, morphology, and multi-wavelength audit; not human peer-reviewed)"
  found_by: "@SinatrasC, with Paradigma Discovery Well (AI-assisted discovery and independent validation; not human peer-reviewed)"

data:
  survey: "DESI DR1, Legacy Surveys DR10, unWISE, GALEX, eRASS1_DE, and Gaia DR4"
  release: "DESI DR1 Iron / FastSpecFit v4.0, LS DR10, eRASS1 DR1, Gaia DR4"
  usage_rules: "All spectra, FITS cutouts, and cross-match catalogs are open public archival products"

known_check:
  date: "2026-12-19"
  sources:
    - "59 prior low-z LRDs excluded from Lin et al. (2025, arXiv:2507.10659), Lin et al. (2026, arXiv:2605.21574 / Zenodo 20309302), four prior Skydex low-z-little-red-dots submissions (all prior DESI DR1 dark/SV finds at Dec > +2.5 deg), and the disjoint LAMOST DR11 four-object sample"
    - "SIMBAD basic cross-match (0/3 within 5 arcsec), CfA VizieR Milliquas (VII/294) and SDSS DR16Q (VII/289), NED conesearch, arXiv API, and ALeRCE ZTF"
    - "3C 273-calibrated CfA VizieR 6-catalog X-ray (eRASS1 Main/Hard, 4XMM-DR14, CSC 2.1, 2SXPS, 2RXS) and 4-catalog radio (FIRST, NVSS, VLASS, RACS) sweeps"
  result: "0/3 match any published or prior Skydex low-z LRD (nearest known LRD is 9.76-13.59 deg away), SIMBAD, Milliquas, SDSS DR16Q, arXiv, ZTF alert stream, X-ray, or radio catalog on 2026-12-19; NED returns zero entries for J0858-0628 and J0313-0732 and only an unstudied WISEA photometric entry for J0224-0850."

reported_to: "not yet"
---

## Evidence

- **Untouched Southern and bright-program funnel:** Scanning `1,740,169` spectra across `18` untouched Southern (`hp08–11`) and `bright`/`special`/`backup` DESI DR1 FastSpecFit v4.0 catalogs (strictly disjoint from Northern `dark`-only DESI searches and LAMOST DR11) yielded `1,087,266` low-`z` (`0.05–0.45`, `ZWARN = 0`) spectra, `39,476` compact low-dust (`E(B−V) < 0.15`) red optical/MIR sources, `1,716` broad-`Hα` candidates `> 30″` from `59` prior low-`z` LRDs, and `136` Tier-A compact, high-Balmer-decrement, narrow-`[O III]` targets. After `3C 273`-calibrated CfA VizieR X-ray/radio (`0/6` X-ray, `0/4` radio) and SIMBAD vetoes, we fitted native 3-camera (`B/R/Z`) DESI coadd spectra for `34` clean targets.
- **Four-model engine & controls:** Four continuously optimized models — `H1_LRD` (UV power law + Balmer-step optical-MIR thermal envelope + broad `Hα` BLR + attenuated `Hβ` + narrow `[O III]/[N II]`), `H2_narrow_sf_outflow` (equal continuum freedom + tied `[O III]+Hα` outflow wing), `H3_normal_blue_qso` (blue power law + unattenuated `Hβ`), and `H4_star_artifact` (stellar/passive continuum) — were fitted jointly to dereddened `B/R/Z` spectra and LS-DR10/unWISE/GALEX SEDs. On a blinded independent-generator challenge (`N = 44`, frozen before unblinding), the engine scored **`22/22` TPR (`100%`)**, **`0/22` FPR (`0%`)**, **`ROC-AUC = 1.000`**. On real DESI controls, it recovered **`8/10` (`80%`)** published Lin+2025/2026 LRDs vs. **`0/24` (`0%`)** real impostors (`+0.20` sim-to-real TPR gap from two published LRDs with strong `[O III]` outflows or blue Fe-masked continua).
- **Three audited survivors:** From `15/34` `H1_LRD` passers, LS-DR10 FITS and visual checks cut `6` WISE-beam neighbor blends (`nb = 20–230%`). Three isolated Southern candidates (`nb = 1.9–2.4%`, zero Gaia DR4 PM/parallax) unlock formal **`verdict = pass`** receipts (`0` vetoes), winning bidirectional `B+R ↔ Z` transfer, `8/8` perturbations (zero bound hits), `3/3` concealment tests, and `0.0` leakage.

## Measured

| Candidate (`TARGETID`) | `z` (`prog`) | Morph · `FWHM_z` · `Δθ` | `g−z₀` / `β_opt` | `BB_Fν` (`T_bb`) | `FWHM_Hα` (`Hα/Hβ`) | `[O III]` | `ΔBIC` (`H2`/`H3`) | BiDir `B+R↔Z` | Gaia (`RUWE`, `PM`) | X-ray UL (`L_X/L_bb`) |
| --- | :---: | :---: | :---: | :---: | :---: | ---: | :---: | :---: | :---: | --- |
| **DESI J085828.84-062833.3** (`39627630189742664`) | `0.4212` (`dark`) | `PSF` · `1.04″` · `0.017″` | `+1.93` / `-0.02` | `1.78` (`4368 K`) | `3677` (`5.58`) | `+62.2σ` | `+3986` / `+4548` | `2.81<12.13` · `11.03<15.55` | `1.10`, `2.2σ` | `eRASS1_DE <42.98` (`<-1.91`) |
| **DESI J031329.13-073256.0** (`39627604751287054`) | `0.3759` (`bright`) | `REX 0.20″` · `1.06″` · `0.003″` | `+1.99` / `+0.29` | `1.75` (`4055 K`) | `3147` (`6.15`) | `+27.2σ` | `+1464` / `+3765` | `3.84<12.18` · `7.59<10.38` | `1.00`, `0.8σ` | `eRASS1_DE <42.86` (`<-2.12`) |
| **DESI J022447.93-085014.1** (`39627574631990908`) | `0.4315` (`dark`) | `PSF` · `1.03″` · `0.017″` | `+2.26` / `+0.35` | `2.22` (`4411 K`) | `2284` (`7.43`) | `+35.9σ` | `+506` / `+3882` | `2.71<7.41` · `7.64<9.72` | `1.10`, `1.0σ` | `2RXS <44.01` (`<-0.89`) |

## Inferred

- **Deep Southern X-ray deficits:** Lead pure-`PSF` source `J0858-0628` (`GALEX NUV = 22.24`, `nb = 2.1%`, `0` ZTF alerts) reaches **`log(L_X/L_bb) < −1.91`** (`~81×` X-ray deficit), while untouched bright-program `J0313-0732` (`nb = 1.9%`, `Δθ_g-z = 0.0027″`, `RUWE = 1.003`) reaches **`log(L_X/L_bb) < −2.12`** (`~132×` deficit).
- **Obscured compact BLRs:** Broad-to-narrow width ratios (`6.0–11.9×`), steep broad Balmer decrements (`5.58–7.43`), strong Balmer breaks (`1.75–2.22`), and `4,055–4,411 K` optical-MIR turnovers establish compact dusty BLRs over outflows or blue QSOs.

## Confidence

- **High for compact, isolated, zero-PM broad-Balmer red AGN; moderate-to-high for dense-envelope LRD nature.** Caveats: (1) `J0224-0850` lies outside `eRASS1_DE`, so its `2RXS` limit (`< −0.89`, `1.11σ`) is explicitly flagged as an unconstraining null in the audit; (2) `J0313-0732` has `REX r_eff = 0.200″` (`~1.04 kpc`) despite seeing-limited `FWHM_z = 1.061″` and `RUWE = 1.003`; (3) `J0313-0732` and `J0224-0850` rely on DESI's `B`-camera (`2500–3600 Å` rest) for UV coverage without GALEX detections; and (4) `J0858-0628` shows a flat Fe-masked optical slope (`−0.02`) paired with its `BB_Fν = 1.78` break.

## Left out

- **Withheld one-way transfer lead:** Pure-`PSF` `DESI J210105.73-024604.7` (`39627723580113653`, `z = 0.3252`, `ΔBIC = +545`, `8/8` perturbations) failed Forward `B+R → Z` transfer (`8.82` vs. `H4 = 7.68`) and is withheld (`ONE_WAY_TRANSFER_ONLY`).
- **Rejected WISE-beam blends:** Six spectral passers (`J0827+0601`, `J0925-0610`, `J0331-1027`, `J2056-0602`, `J0406-1435`, `J2054-0209`) failed LS-DR10 isolation (`nb = 20–230%`).

## Open questions

- Pointed `Chandra`/`XMM-Newton` observations for `J0224-0850` and deeper X-ray limits on `J0858-0628` and `J0313-0732`.
- Near-infrared spectroscopy (`Paα`/`Paβ`) and `HST`/`JWST`/AO imaging to separate dense-envelope vs. dusty-torus attenuation and bound any sub-kpc host in `J0313-0732`.

## Reproduce

```bash
python3 findings/code/desi-dr1-southern-three-lowz-little-red-dots/reproduce.py
```

- `findings/code/desi-dr1-southern-three-lowz-little-red-dots/catalog.csv` — Complete properties and audit metrics.
- `findings/code/desi-dr1-southern-three-lowz-little-red-dots/modeling_experiment.json` — Sealed `modeling-experiment/v1` bundle for lead object `DESI J085828.84-062833.3`.
- `findings/code/desi-dr1-southern-three-lowz-little-red-dots/audit_summary.json` — Denominators, `59`-object exclusions, blind `N = 44` unblind receipt, real controls, `3C 273` calibration, and all `3` pass receipts.
- `findings/code/desi-dr1-southern-three-lowz-little-red-dots/reproduce.py` — Pure stdlib offline verifier asserting every control, transfer, perturbation, concealment, and leakage check.

**Data inputs:** DESI DR1 FastSpecFit v4.0 and `B/R/Z` coadds, LS DR10, unWISE, GALEX AIS, Gaia DR4, CfA VizieR X-ray/radio/QSO catalogs, SIMBAD, NED, ALeRCE ZTF, and arXiv.

## Corrections

- Initial submission (`2026-12-19`); no corrections yet.
