---
id: desi-dr1-wdj122822-polluted-daz
name: WDJ122822.88-024737.07
short_description: Nearby 77 pc white dwarf in DESI DR1 showing uncatalogued calcium, iron, and magnesium planetary-debris absorption
claim: We identify WDJ122822.88-024737.07 (Gaia DR4 3693624423762089216, d = 77.25 pc), previously catalogued as a pure DA white dwarf, as a strong uncatalogued multi-species metal-polluted DAZ candidate in native 3-camera DESI DR1 spectroscopy (Delta chi^2 = +249.7 vs pure DA; Delta BIC = +27.9 vs unconstrained narrow ISM, +88.8 vs WD+M, +198.2 vs pure DA), alongside two supporting Local-Bubble DAZ open leads.
claim_type: new discovery
status: candidate
kind: polluted-white-dwarf
moving: false
hunt: atypical-chemical-abundances
uat:
- White dwarf stars
- DZ stars
- Chemically peculiar stars
- Stellar abundances
discoverer: '@SinatrasC, with Paradigma Discovery Well'
discovered_date: '2026-12-19'
reported_to: not yet
viewer: figure
images:
  cutout: findings/assets/desi-dr1-wdj122822-polluted-daz/cutout.webp
  cutout_label: Legacy Survey DR10 (g, r, z) · N up, E left
  fov_arcsec: 31.4
  figure: findings/assets/desi-dr1-wdj122822-polluted-daz/figure.webp
  figure_caption: 'Four-panel verification of WDJ122822.88-024737.07 in native DESI DR1 spectroscopy: (A) Ca II H&K and H-epsilon region with competing physical fits and residuals; (B1-B4) RV-locked Fe I/Mg I UV, Mg I b, Na I D, and H-alpha windows; (C) real-control (N=82, AUC=0.905) and blinded synthetic challenge (N=50, AUC=1.000) calibration; (D1-D2) 7-perturbation stress suite (6/7 pass) and Gaia DR4 white-dwarf cooling locus.'
coords:
  ra_deg: 187.095087
  dec_deg: -2.793717
identifiers:
  wdj: WDJ122822.88-024737.07
  gaia_dr4: Gaia DR4 3693624423762089216
  gaia_dr3: Gaia DR3 3693624423762089216
  desi: DESI TARGETID 39627721428437108
summary_rows:
- label: Primary polluted DAZ
  value: WDJ122822.88-024737.07 (d = 77.25 pc, G = 17.73)
  dim: Delta chi^2 = +249.7 vs pure DA; Delta BIC = +27.9 vs ISM, +88.8 vs WD+M
- label: Metal lines locked
  value: Ca II H&K (EW 1.75 A), Fe I (4.2σ), Mg I UV/b (3.5σ), Na I D
  dim: RV = +44.3 km/s locked to H-alpha; 82 real controls (AUC 0.905) + N=50 blind (AUC 1.000)
reproduce:
  command: python3 findings/code/desi-dr1-wdj122822-polluted-daz/reproduce.py
  files:
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/reproduce.py
    label: Pure-stdlib offline verification script (hashes, transfer, ROC AUC, stress checks)
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/candidates_summary.csv
    label: Gaia DR4, DESI DR1, and 5-model summary for primary DAZ and 2 supporting leads
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/wdj122822_transfer_windows.csv
    label: Native DESI DR1 held-out M_A/M_B metal-window pixels and frozen transfer predictions
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/wdj122822_full_windows.csv
    label: Native DESI DR1 diagnostic windows (Fe/Mg UV, Ca II H&K, Mg b, Na D, H-alpha)
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/real_controls_summary.csv
    label: Calibration table across 82 real DESI DR1 white dwarf controls
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/blind_challenge_summary.csv
    label: Unblinded scores for the 50-case independent synthetic challenge
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/modeling_experiment.json
    label: Machine-auditable modeling experiment bundle (modeling-experiment/v1)
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/blind_predictions_frozen.json
    label: Sealed blind predictions frozen prior to unblinding
  - path: findings/code/desi-dr1-wdj122822-polluted-daz/audit_unblind_receipt.json
    label: Blind-challenge unblinding receipt and simulation-to-real calibration gap
  data_inputs: Public DESI DR1 iron main/bright healpix coadd spectra (healpix 26244, 12307, 10226), Gaia DR4 source and sibling tables, and MWDD.
credit:
  observed_by: DESI Collaboration (DR1), ESA Gaia Collaboration (DR3/DR4), Legacy Surveys (DR10)
  measured_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis; not human peer-reviewed)'
  found_by: '@SinatrasC, with Paradigma Discovery Well (AI-assisted analysis and independent validation; not human peer-reviewed)'
data:
  survey: NERSC Public DESI DR1, ESA Gaia Archive, MWDD, Legacy Survey Cutout Service
  release: DESI DR1 (iron main/bright coadds), Gaia DR4, Montreal White Dwarf Database (MWDD), Legacy Survey DR10
  usage_rules: Public archival releases; compact derived windows and verification tables attached.
known_check:
  checked_on: '2026-12-19'
  sources: MWDD (163,231 WDs), SIMBAD, AAVSO VSX, VizieR (Gentile Fusillo+21, Manser+24, Hollands+17, Coutu+19, Kepler+21), OpenAlex, literature search
  result: Uncatalogued as metal-polluted; listed only as pure DA in MWDD with zero SIMBAD or VSX entries. Three known literature DAZ stars recovered blindly during the same sweep were excluded.
---

## Plain-language summary

White dwarfs have surface gravity so strong that heavy elements sink out of sight within days to millions of years, so spotting metals in their atmospheres reveals recently accreted rocky asteroids or planetesimals. Searching native DESI DR1 spectra of nearby white dwarfs previously typed as pure hydrogen stars, we find a 77 pc star, WDJ122822.88-024737.07, showing radial-velocity-locked calcium, iron, magnesium, and sodium absorption lines, along with two narrower-line nearby open leads.

## Introduction

Metal-polluted hydrogen-atmosphere white dwarfs (DAZ stars) provide direct bulk chemistry of extrasolar rocky bodies. Because rapid automated survey typing can miss weak or moderate Ca II and Fe/Mg metal lines sitting near Stark-broadened Balmer wings (notably Ca II H at 3969.6 A next to H-epsilon at 3971.2 A), nearby white dwarfs catalogued as pure DA stars remain a productive discovery space for uncatalogued planetary-debris accretors.

## Methods

We cross-matched the Montreal White Dwarf Database (MWDD) and Gaia DR4 white-dwarf locus against DESI DR1 `main/bright` and `main/dark` spectroscopic reductions, screening 1,193 native three-camera (`B`, `R`, `Z`) spectra. For every candidate we checked all Gaia DR4 sibling tables (`nss_two_body_orbit`, `nss_acceleration`, `vari_summary`, `ap_class`), inspected 10-arcsecond Gaia neighbors and Legacy Survey DR9/DR10 cutouts, and swept MWDD, SIMBAD, VSX, VizieR, and OpenAlex.

To separate genuine photospheric metal pollution from interstellar absorption, cool K/M companions, and continuum ripples, we fit five competing continuous multi-start physical models jointly across native DESI cameras with empirically calibrated pixel variances: (1) a coupled Voigt metal-polluted white dwarf (`Ca II H&K`, `Ca I 4227`, `Fe I/Mg I` forest, `Na I D`, Balmer, and `He I` at one radial velocity `v_rad` and Lorentzian width `gamma_L`), (2) pure `DA/DB/DC`, (3) an unconstrained unresolved interstellar `Ca II + Na I D` rival (`gamma_L = 0.05 A` at free velocity), (4) a `WD + K/M` binary template (`CH`, `MgH`, `CaH`, `TiO`, `D4000`), and (5) a high-order Legendre throughput ripple null. We calibrated the decision gate on 82 real DESI DR1 controls (30 known MWDD `DZ/DZA/DAZ` positives; 30 pure `DA/DB` and 22 `WD+M` negatives) and a sealed 50-case blinded synthetic challenge built by an independent Planck + Holtsmark + numerical-convolution generator using real DESI noise vectors.

## Results

WDJ122822.88-024737.07 (`Gaia DR4 3693624423762089216`, `DESI TARGETID 39627721428437108`, `d = 77.25 +/- 0.42 pc`, `G = 17.73`, `BP-RP = 0.484`, `RUWE = 0.968`, `T_eff ~ 7,311 K`, `log g ~ 8.00`, zero Gaia NSS or variability flags) shows deep `Ca II K` (`tau = 0.91`, `EW = 1.75 A`, `RV = +54.0 +/- 8.4 km/s`) aligned with Balmer `H-alpha` (`+36.0 +/- 10.9 km/s`; joint `v_rad = +44.3 km/s`, `gamma_L = 0.41 A`), paired with `Ca II H` (`H/K = 0.57`), `Fe I` (`4.2 sigma`), `Mg I UV` (`3.5 sigma`), `Mg I b` (`3.5 sigma`), and `Na I D` (`2.8 sigma`).

| Target | Gaia DR4 ID | Dist (pc) | G | Delta chi^2 (vs DA) | Delta BIC (vs DA / WD+M / ISM) | Role |
|---|---|---:|---:|---:|---|---|
| WDJ122822.88-024737.07 | 3693624423762089216 | 77.25 | 17.73 | +249.7 | +198.2 / +88.8 / +27.9 | Primary DAZ open lead |
| WDJ211136.89+043030.14 | 1732176768792860032 | 62.37 | 17.57 | +157.1 | +105.6 / +47.8 / -9.3 | Supporting DAZ lead |
| WDJ172522.97+620936.79 | 1439283711720415872 | 68.80 | 17.22 | +46.0 | -5.5 / +2.4 / -20.8 | Supporting DAZ lead |

WDJ122822.88-024737.07 beats all four rivals in full-spectrum `BIC` and zero-refit bidirectional transfer between strictly disjoint metal windows (`M_A -> M_B`: reduced `chi^2 = 0.9539` vs best rival `narrow_ism` `0.9620`; `M_B -> M_A`: `1.2167` vs `1.3566`), with exact `0.0` leakage under `1e9` held-out corruption. Masking `Ca II H` at both `+/-12 A` and `+/-22 A` recovers the concealed line without collapse (predicted-to-observed EW ratios `1.30` and `0.73`; centroid miss `0.22-0.25 A`, `< 0.15` DESI FWHM). Real-control calibration yields `12/30` TPR (`0.400`), `0/52` FPR (`0.000`), and `ROC AUC = 0.9051`; the independent blinded challenge yields `22/25` TPR (`0.880`), `0/25` FPR (`0.000`), and `ROC AUC = 1.0000`, giving an explicit simulation-to-real TPR gap of `+0.480` (`FPR gap = 0.000`).

## Discussion

Three known literature DAZ stars recovered blindly during the same sweep (`Gaia DR3 1565012935076040832`, `2759588063311504768`, and `1692520339315508224`) plus nine bright-neighbor, diffraction-spike, or low-`P_WD` contaminants were excluded. WDJ122822.88-024737.07 passes 6 of 7 perturbation sweeps with zero parameter bound hits, but under an under-parameterized quadratic B-camera continuum (`deg=2`) its forward `M_A -> M_B` margin slips by `-0.0050` against unconstrained `narrow_ism` even while `Delta BIC` rises to `+54.2`; the automated audit therefore classifies it conservatively as an `open_lead`. A faint red background galaxy ~2 arcseconds northwest blends inside the 6-arcsecond WISE PSF, making AllWISE mid-infrared excess unconstraining (`0.45 sigma`; no debris disk is claimed). The two supporting leads (`WDJ211136` and `WDJ172522`) lie inside the Local Interstellar Bubble (`62-69 pc`, where ISM `Ca II K EW < 0.02 A` vs observed `1.70-2.49 A`) but have weaker `Fe/Mg` lines that leave unconstrained `narrow_ism` favored in `BIC`. High-resolution (`R > 15,000`) blue-optical spectroscopy of all three targets will decisively resolve photospheric `Ca II`, `Fe I`, and `Mg I` profiles and measure exact `[Ca/H]` and `[Fe/Ca]` abundances.
