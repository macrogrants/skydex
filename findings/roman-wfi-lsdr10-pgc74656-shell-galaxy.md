---
id: "roman-wfi-lsdr10-pgc74656-shell-galaxy"
name: "PGC 74656 (ROMAN-SHELL-1): 8-Band NASA Roman WFI & LS DR10 Concentric Stellar Shell Caustic"
short_description: "8-band Roman WFI (0.055 arcsec/px) + LS DR10 discovery of an uncataloged stellar shell around PGC 74656 (z=0.0771)"
claim: "An eight-band dual-survey sweep across 7.935 deg² of exact NASA Roman WFI Level-3 and DESI Legacy Surveys DR10 overlap isolates a previously uncataloged concentric stellar shell caustic around the spectroscopic pure elliptical galaxy PGC 74656 (WINGS J033116.89-523301.3, 2MASX J03311684-5233015; z_spec = 0.077087, WINGS-MORPH T = -5.0). Across all five Roman filters (F062/F106/F146/F158/F213 at 0.05498 arcsec/px) and DECam g, r, z, the contiguous 130-deg SE-S caustic at R = 12.0 +/- 0.5 arcsec (18.1 kpc; 174 deg filled >2.5 sigma) is detected at +6.5 to +22.1 sigma in unscaled empirical blank-sky dipoles (+9.5 to +23.9 sigma plateau, +17.1 to +44.0 sigma residual; 5/5 independent 26-deg sub-wedges positive in every band; DECam g/r/z +13.3/+18.3/+9.0 sigma), plunging to radial slope d(ln I)/d(ln r) = -13.0 to -14.3 (2.2-2.7x steeper than the smooth in-frame control PGC 442337) with pure-residual shell stellar mass log(M*/M_sun) = 8.74 (0.45% of host log M* = 11.09) and dry/minor-merger outer-host-like colors."
hunt: extragalactic-tidal-features
topic: extragalactic
kind: extragalactic-tidal-features
status: finding
discoverer: "Wilson Ching Wai Fung (@wilsoncwfung)"
discovered: "2026-12-18"
survey: "NASA Roman Space Telescope WFI; DESI Legacy Imaging Surveys DR10"
data_release: "NASA Roman Public Commissioning L3/L4 (Program 1061 skycell 054m53x60y61; 7.935 deg² 6-program overlap) + DESI Legacy Surveys DR10 South"
known_check: "2026-12-18 · NED (11 catalog-only refs, 0 notes), WINGS-MORPH (Fasano+2012 T=-5.0 E; Vulcani+2023 T=-5.0 E), HyperLeda (PGC 74656, MType=E), and live Skydex findings (0 matches across all findings) · Note: Malin & Carter (1983) targeted bright cataloged southern ellipticals far brighter than PGC 74656 (V_iso = 16.75), and northern/equatorial specialist tidal catalogs (MATLAS, CFHTLS, SDSS, HSC) do not cover Dec = -52.55 deg."
ra: 52.82045
dec: -52.55036
coordinates_note: "J2000 optical/NIR center of PGC 74656 (WINGS J033116.89-523301.3 / 2MASX J03311684-5233015 / WISEA J033116.91-523301.3 / DRCG45-104) on Roman Program 1061 skycell 054m53x60y61; smooth in-frame control galaxy PGC 442337 (WINGS J033116.77-523242.0, T=+2.4, z=0.061999) lies 19.32 arcsec north."
identifiers:
  - "PGC 74656"
  - "WINGS J033116.89-523301.3"
  - "2MASX J03311684-5233015"
  - "WISEA J033116.91-523301.3"
  - "DRCG45-104"
  - "ROMAN-SHELL-1"
uat:
  - "Elliptical galaxies"
  - "Tidal tails"
  - "Galaxy mergers"
  - "Low surface brightness galaxies"
reported_to: "Skydex (primary open release; hunt: extragalactic-tidal-features); Zenodo Preprint DOI 10.5281/zenodo.25402093 (https://zenodo.org/records/25402093)"
reproduce:
  command: "python findings/code/roman-wfi-lsdr10-pgc74656-shell-galaxy/reproduce_shell_audit.py"
  files:
    - "findings/code/roman-wfi-lsdr10-pgc74656-shell-galaxy/summary.json"
    - "findings/code/roman-wfi-lsdr10-pgc74656-shell-galaxy/reproduce_shell_audit.py"
assets:
  - path: "findings/assets/roman-wfi-lsdr10-pgc74656-shell-galaxy/figure.webp"
    caption: "(a) Matched 48x48 arcsec (N up, E left) dual-survey cutouts of PGC 74656 (z=0.0771, T=-5.0) and in-frame control PGC 442337 (z=0.0620, T=+2.4) in LS DR10 (g,r,z), Roman F146 (with northern mosaic edge marked), Roman F062, and 2-galaxy smooth residual (green dashed 130-deg SE-S arc). (b) 360-deg polar unwrap of Roman F146 residual showing the razor-sharp R = 12.00 arcsec (18.1 kpc) caustic across PA 84-214 deg (174 deg filled >2.5 sigma). (c) SE-S radial surface-brightness profiles on a common angular scale comparing the flat caustic plateau (-0.34) and steep cliff (-14.0) against smooth host model and control PGC 442337 (median -4.2, steepest peak -5.2 in F146). (d) Extinction-corrected 8-band SED comparing model-free caustic step vs adjacent outer host (8.2-9.6 arcsec; DECam g,r,z shifted +0.046 mag to align r onto F062; statistical error bars only)."
code:
  - path: "findings/code/roman-wfi-lsdr10-pgc74656-shell-galaxy/summary.json"
    description: "Complete 8-band photometry, correlated-noise 1.5-arcsec blank-sky box and empirical sky-dipole significance metrics, radial profiles, in-frame control benchmarks, pure-residual Bell+03 stellar masses, and impostor-rejection ledger."
  - path: "findings/code/roman-wfi-lsdr10-pgc74656-shell-galaxy/reproduce_shell_audit.py"
    description: "Self-contained audit script verifying 8-band correlated-noise metrics, caustic slopes, and Bell+03 pure-residual shell stellar mass fraction directly from summary.json."
summary:
  - label: "Host & redshift"
    value: "PGC 74656 / WINGS J033116.89-523301.3 (z_spec = 0.077087, WINGS-MORPH T = -5.0 E)"
  - label: "Shell caustic geometry"
    value: "R = 12.0 +/- 0.5 arcsec (18.1 kpc) · 130 deg contiguous SE-S arc (174 deg filled >2.5s)"
  - label: "Correlated-noise S/N"
    value: "Roman 5-band +6.5 to +22.1s dipoles (+17.1 to +44.0s resid); DECam g/r/z +13.3/+18.3/+9.0s"
  - label: "Caustic steepness & mass"
    value: "d(ln I)/d(ln r) = -13.0 to -14.3 (2.2-2.7x steeper than control); pure-resid log M* = 8.74 (0.45%)"
---

## Summary & Discovery Context

Scanning **7.935 deg²** of exact overlap between six public NASA Roman Space Telescope WFI commissioning programs (`PID 1020, 1049, 1060, 1061, 1086, 1089`) and DESI Legacy Surveys DR10 South (`255` bright-galaxy bricks, `480` clean extended galaxies, `77` red early-type galaxies visually audited) yields the first positive NASA Roman WFI (`0.05498"/px`, `ZP_AB = 26.771` verified directly from `meta.wcs`) discovery on `hunt: extragalactic-tidal-features`: an uncataloged concentric stellar shell caustic around the spectroscopic pure elliptical galaxy **`PGC 74656`** (`WINGS J033116.89-523301.3`, `2MASX J03311684-5233015`, `WISEA J033116.91-523301.3`, `DRCG45-104`; `z_spec = 0.077087 +/- 0.000117` from Smith et al. 2004; `1.509 kpc/arcsec`, `d_L = 361.2 Mpc`; WINGS-MORPH `T = -5.0` pure elliptical).

Four bright-galaxy morphological impostors were cleanly rejected using `0.055"/px` Roman imaging and NED redshifts: `2MASX J03290307-5241404` (SW arc resolves into background spiral `GALEXASC J032902.55-524147.4` at `z = 0.1148` behind `z = 0.0626`), `2MASX J03313190-5243235` (symmetric `SB0(r)` barred resonance ring), `2MASX J03301645-5231325` (inclined bulge+disk S0 quadrupole), and `2MASX J03301063-5227080` (symmetric grand-design barred spiral).

## Eight-Band Correlated-Noise Photometry & Controls

Drizzled Roman Level-3 mosaics exhibit strong adjacent-pixel autocorrelation (`ACF_x(lag 1) = 0.94-0.96`), which inflates naive pixel-level `sqrt(N_pix)` statistics by `~8-9x`. All significances below are calibrated strictly against **394 independent `1.5" x 1.5"` blank-sky boxes** (`N_eff = 17.5` independent cells across the `130 deg` SE-S arc) and **303 empirical `Delta r = 2.8"` blank-sky radial dipoles** placed in clean E/W mosaic-interior sky excluding both the northern mosaic edge (`y >= 940`, NaN boundary `y = 961`) and a fainter outer SW debris shelf (`r = 15-23"`, `PA = 155-235 deg`, `mu_F146 = 26.13 AB/arcsec²`):

| Band | Facility | `mu_outer` (`8.2-9.6"`) | `mu_step` (model-free) | `m_shell,res` (pure resid) | Dipole S/N (unscaled; p95 null) | Plateau S/N (`1.5"` box) | Resid S/N (`1.5"` box) | Peak Slope (`PGC 74656` vs Control `PGC 442337`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **F062** | Roman WFI | `24.72` | `25.81 +/- 0.02` | `22.34` (`0.39%`) | **`+13.3σ`** (`3.26σ`) | `+10.9σ` | `+20.8σ` | **`-13.8`** vs `-5.5` peak (`-4.9` med) |
| **F106** | Roman WFI | `23.98` | `25.11 +/- 0.02` | `21.70` (`0.33%`) | **`+13.7σ`** (`2.79σ`) | `+18.9σ` | `+32.0σ` | **`-13.6`** vs `-4.6` med |
| **F146** | Roman WFI | `23.75` | `24.88 +/- 0.01` | `21.48` (`0.34%`) | **`+22.1σ`** (`3.64σ`) | `+23.9σ` | `+44.0σ` | **`-14.0`** vs `-5.2` peak (`-4.2` med) |
| **F158** | Roman WFI | `23.67` | `24.82 +/- 0.02` | `21.47` (`0.31%`) | **`+17.3σ`** (`3.28σ`) | `+19.8σ` | `+33.3σ` | **`-13.0`** vs `-4.6` med |
| **F213** | Roman WFI | `23.75` | `24.90 +/- 0.04` | `21.54` (`0.31%`) | **`+6.5σ`** (`2.64σ`) | `+9.5σ` | `+17.1σ` | **`-14.3`** vs `-6.6` peak (`-4.3` med) |
| **g** | DECam DR10 | `25.24` | `26.61 +/- 0.10` | `22.77` (`0.57%`) | — | — | **`+13.3σ`** | `+1.13 mag` cliff drop |
| **r** | DECam DR10 | `24.46` | `25.77 +/- 0.06` | `22.11` (`0.48%`) | — | — | **`+18.3σ`** | `+1.40 mag` cliff drop |
| **z** | DECam DR10 | `23.90` | `25.34 +/- 0.11` | `21.82` (`0.35%`) | — | — | **`+9.0σ`** | `+1.36 mag` cliff drop |

- All **5/5 independent `26 deg` sub-wedges** across `PA 84-214 deg` are positive in every Roman filter.
- Cross-facility pixel correlation between Roman `F146` and DECam `r`: raw cliff `r = +0.857`, shell-only residual `r = +0.453`.
- Joint 2-galaxy smooth modeling simultaneously subtracts neighboring control galaxy `PGC 442337` (`WINGS J033116.77-523242.0`, smooth `T = +2.4` S0a/spiral, `z = 0.061999`, `19.32"` N) with exact `4x4`-binned centroid mapping (`4*x4 + 1.5 px`).

## Stellar Populations, Mass, & Caveats

- **Pure-residual shell stellar mass:** Integrating strictly the residual excess above the smooth two-component host model (`0.31-0.57%` of host flux across 8 bands) yields `log(M*/M_sun) = 8.74` (`0.45%` of host `log M* = 11.09` via Bell et al. 2003).
- **Model-free caustic-step colors:** Because fixed-color smooth host models map host radial color gradients into residual magnitudes, stellar populations are interpreted strictly from model-free radial step photometry: `F062 - F158` shifts gently from `1.150` (core) to `1.056` (outer host `8.2-9.6"`) to `0.994` (shell step, `Delta = -0.062`), while `g - r` is `0.789` (outer host) vs `0.838` (shell step, `Delta = +0.049`), consistent with an old, metal-rich population from a dry minor merger or mild radial gradient.
- **Caveats & follow-up:** Beyond the primary `12.0"` caustic, Roman `F146` shows a fainter outer SW debris shelf (`r = 15-23"`, `PA = 155-235 deg`, `mu_F146 = 26.13 AB/arcsec²`). While the unilateral `130-174 deg` SE-S arc, sharp `-14.0` caustic slope, and WINGS-MORPH `T = -5.0` pure elliptical classification strongly favor a merger-induced stellar shell, deep integral-field spectroscopy (e.g. MUSE) is needed to measure shell kinematics and definitively exclude a low-contrast, nearly face-on asymmetric outer lens or truncated S0 disk.
