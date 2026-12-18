---
id: "roman-wfi-lsdr10-three-lsb-udgs"
name: "Three Uncataloged Dual-Survey Extreme LSB/UDG Candidates in NASA Roman WFI & LS DR10"
short_description: "3 uncataloged Roman WFI (0.055 arcsec/px) + LS DR10 extreme LSB/UDGs across 7.94 deg² (+3 blind controls)"
claim: "A dual-survey sweep across 7.935 deg² of exact DESI Legacy Surveys DR10 South and NASA Roman WFI Level-3 overlap (6 commissioning programs, 317 bricks) isolates three previously uncataloged extreme low-surface-brightness / ultra-diffuse galaxy candidates (ROMAN-UDG-1, -2, -3; mu0_g = 25.36-26.15 AB/arcsec², +49.9σ to +118.5σ Roman diffuse S/N, symmetric negative inverted nulls) alongside blind recoveries of FDS 25 0043 and two prior Skydex Roman LSB candidates."
hunt: lsb-dwarf-galaxies
topic: extragalactic
kind: ultra-diffuse-galaxy
batch_count: 3
status: finding
discoverer: "Wilson Ching Wai Fung (@wilsoncwfung)"
discovered: "2026-12-18"
survey: "NASA Roman Space Telescope WFI; DESI Legacy Imaging Surveys DR10"
data_release: "NASA Roman Public Commissioning L3/L4 (PIDs 1020, 1049, 1060, 1061, 1086, 1089) + DESI Legacy Surveys DR10 South"
known_check: "2026-12-18 · SIMBAD TAP, NED, SMUDGes V (Zaritsky+23), DES LSBG (Tanoglidis+21), FDS (Venhola+18), ELVES (Carlsten+22), Paudel+23, WINGS/OmegaWINGS, HyperLEDA, AllWISE, SDSS DR16, 6dFGS, and live Skydex findings · Blindly recovered FDS 25 0043 (SIMBAD/SMUDGes/DES/FDS) plus two prior Skydex Roman LSB candidates by @pmcao, Anna Cao, Alex Cao, and Ayan Mitra (roman-j034248-473222-dwarf-candidate and roman-j033138-522330-lsb-galaxy-candidate, 2026-12-12); all three novel candidates (ROMAN-UDG-1, -2, -3) have 0 matches within 10.9 arcsec across all 14 catalogs and Skydex."
ra: 156.805907
dec: 9.884575
coordinates_note: "Coordinates of lead 7-band candidate nucleated UDG ROMAN-UDG-1 (PID 1020 156p09); ROMAN-UDG-2 (52.527313, -52.501904) and ROMAN-UDG-3 (52.557669, -52.509356) lie in PID 1061 (Abell 3128 sightline)."
identifiers:
  - "ROMAN-UDG-1"
  - "ROMAN-UDG-2"
  - "ROMAN-UDG-3"
uat:
  - "Low surface brightness galaxies"
  - "Dwarf galaxies"
  - "Galaxy structure"
reported_to: "Skydex (primary open release; hunt: lsb-dwarf-galaxies); Zenodo Preprint DOI 10.5281/zenodo.25387897 (https://zenodo.org/records/25387897)"
reproduce:
  command: "python findings/code/roman-wfi-lsdr10-three-lsb-udgs/reproduce_udg_audit.py"
  files:
    - "findings/code/roman-wfi-lsdr10-three-lsb-udgs/summary.json"
    - "findings/code/roman-wfi-lsdr10-three-lsb-udgs/reproduce_udg_audit.py"
assets:
  - path: "findings/assets/roman-wfi-lsdr10-three-lsb-udgs/figure.webp"
    caption: "(a) Matched 33x33 arcsec (N up, E left) dual-survey cutouts comparing LS DR10 RGB vs 0.055 arcsec/px Roman L3 native and artifact-masked smoothed imaging for ROMAN-UDG-1..3 and 3 blind controls. (b) Azimuthally averaged Roman L3 radial surface-brightness profiles and 2D Sersic fits down to mu ~ 28 AB/arcsec². (c) Extinction-corrected 0.48-2.13 um radial-infill core SEDs showing coherent evolved stellar populations. (d) Extreme LSB/UDG discovery space (mu0_g vs true Roman r_e)."
code:
  - path: "findings/code/roman-wfi-lsdr10-three-lsb-udgs/summary.json"
    description: "Exact 7.935 deg² dual-survey area ledger, 0.055 arcsec/px 2D Sersic fits, radial profiles, extinction-corrected SEDs, candidate-NSC photometry, symmetric PSF-filtered GC counts, and prior-art clearance."
  - path: "findings/code/roman-wfi-lsdr10-three-lsb-udgs/reproduce_udg_audit.py"
    description: "Self-contained verification script reproducing physical sizes, stellar masses, control comparisons, and symmetric GC statistics from summary.json."
summary:
  - label: "Dual-survey footprint"
    value: "7.935 deg² exact DR10-South ∩ Roman L4 overlap (6 PIDs, 317 bricks)"
  - label: "Novel Roman UDGs (3)"
    value: "ROMAN-UDG-1 (7-band, r_e=5.98 arcsec, cNSC) · UDG-2 & UDG-3 (PID 1061, mu0_g=26.0-26.2)"
  - label: "Blind positive controls"
    value: "FDS 25 0043 + 2 @pmcao et al. (2026-12-12) Roman LSBs (0.04-0.26 arcsec r_e match)"
  - label: "Symmetric GC audit"
    value: "0 significant excesses (-0.7σ to +1.6σ) at commissioning depth"
---

## Summary & Discovery Context

Scanning **7.935 deg²** of exact overlap between six public NASA Roman Space Telescope WFI commissioning programs (`PID 1020, 1049, 1060, 1061, 1086, 1089`) and DESI Legacy Surveys DR10 South isolates **three previously uncataloged extreme low-surface-brightness / ultra-diffuse galaxy candidates** independently confirmed across 5 to 7 Roman filters (`0.62–2.13 μm`) at native resampled Level-3 resolution (`0.05497"/pix`, `ZP_AB = 26.771` verified directly from `meta.wcs`):

| Candidate | PID / Field | RA, Dec (J2000) | LS DR10 μ0,g, (g-r)0 | Roman 2D Sérsic (r_e, n, b/a, m_tot) | Diffuse S/N (Inv. Null) | Notes / Distance Scale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ROMAN-UDG-1** | 1020 (`156p09`) | `156.80591, +9.88457` | `25.36`, `+0.58` | `F158`: `5.98"`, `0.95`, `0.84`, `19.52` | `+49.9σ` (`-49.9σ`) | 7-band field candidate; `r_e >= 1.5 kpc` for `d >= 51.7 Mpc`; 7-band compact `cNSC` (`0.31"`, `F158=25.30`, `+14.3σ`) |
| **ROMAN-UDG-2** | 1061 (A3128) | `52.52731, -52.50190` | `26.15`, `+0.84` | `F146`: `2.79"`, `0.31`, `0.74`, `21.60` | `+118.5σ` (`-118.5σ`) | 5-band; `r_e = 3.32 kpc`, `log M_* = 8.57` if in A3128 (`z=0.060`); 5-band compact knot (`F146=25.49`, `+45.4σ`) |
| **ROMAN-UDG-3** | 1061 (A3128) | `52.55767, -52.50936` | `26.01`, `+0.62` | `F146`: `3.39"`, `0.66`, `0.46`, `21.71` | `+93.7σ` (`-93.7σ`) | 5-band; `r_e = 4.03 kpc`, `log M_* = 8.21` if in A3128 (`z=0.060`); 0 catalog hits even in `20"` |

## Blind Positive Controls & Prior-Art Credit

The identical selection and `55" × 55"` `0.055"/pix` 2D Sérsic pipeline blindly recovered three benchmark systems:
1. **`FDS 25 0043`** (`PID 1060`, Fornax Cluster): `r_e = 6.23"`, `n = 0.77`, `b/a = 0.65`, `m_tot,F146 = 19.75`, core `r=5.0"` `F062 = 21.28` (`+313.5σ` diffuse).
2. **`roman-j034248-473222-dwarf-candidate`** (`PID 1089`, discovered on Skydex `2026-12-12` by `@pmcao, Anna Cao, Alex Cao, Ayan Mitra`): reproduced `r_e = 4.01"` (vs `4.27"`), `n = 0.99` (vs `0.97`), `m_tot,F158 = 19.95` (vs `20.12`).
3. **`roman-j033138-522330-lsb-galaxy-candidate`** (`PID 1061`, discovered on Skydex `2026-12-12` by `@pmcao, Anna Cao, Alex Cao`): reproduced `r_e = 3.14"` (vs `3.10"`), `m_tot,F146 = 21.11`, core `r=4.71"` `F158 = 21.37` (vs total `21.25`).

## Measured vs Inferred & Open Caveats

- **Measured:** Angular 2D Sérsic parameters (`r_e`, `n`, `b/a`, `μ_0`, `m_tot`) on `55" × 55"` `0.05497"/pix` Roman L3 cutouts after 2D linear sky-plane subtraction (`13"–25"` outer annulus), explicit masking of linear artifacts (satellite trail on `ROMAN-UDG-2`, vertical diffraction spike on `ROMAN-UDG-3`, and edge-on neighbor `WISEA J102712.66+095304.3` `11.0"` W of `ROMAN-UDG-1`), extinction-corrected radial-infill core SEDs (`0.48–2.13 μm`), and symmetric PSF-compactness dual-band GC counts (`-0.7σ` to `+1.6σ`, zero significant excess).
- **Inferred & Caveats:** All three candidates lack spectroscopic redshifts. Physical radii (`r_e = 3.32–4.03 kpc`) and Bell+03 stellar masses (`log M_* = 8.21–8.57` using Planck 2018 `d_A = 245.1 Mpc`, `d_L = 275.4 Mpc`) for `ROMAN-UDG-2` and `ROMAN-UDG-3` assume Abell 3128 (`z = 0.060`) membership; foreground dwarf projections remain open without spectroscopy (`r_e >= 1.5 kpc` requires `d >= 91.3–110.9 Mpc` for `UDG-2/-3` and `d >= 51.7 Mpc` for `UDG-1`). The compact central sources in `ROMAN-UDG-1` (`0.313"` offset) and `ROMAN-UDG-2` (`0.236"` from LS center, `0.97"` from clumpy Sérsic centroid) are reported strictly as **candidate** nuclear star clusters pending spectroscopy/proper-motion checks to exclude a ~1% chance foreground-star or background-galaxy superposition.
