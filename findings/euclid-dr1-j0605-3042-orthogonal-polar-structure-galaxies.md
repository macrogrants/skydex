---
id: euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies
name: "Euclid DR1 J060520.202-304226.48 (PR01) and Seven Candidate Orthogonal Polar-Structure Galaxies"
short_description: "Eight candidate polar-structure galaxies in Euclid DR1 (7/8 outside Q1), led by PR01 (14.5\" blue band, dPA 84 deg)"
subtitle: "ESA Euclid DR1 (0.1\"/px) + DECam griz + 178 local Gaia DR3 PSF stars · Priority candidate PR01 A · E1 · [OBJ] · Overall A · E1 · [POP]"
claim: "Evaluates eight previously cataloged ESA Euclid DR1 galaxies (PR01-PR08; 7/8 strictly outside the Euclid Q1 footprint) selected via |q_VIS - q_NIR| > 0.14 as candidate polar-structure galaxies pending spatially resolved IFU/slit kinematics. Priority follow-up candidate PR01 (Euclid DR1 J060520.202-304226.48, object_id -913341754307073567, Wide Tile 102041099, Q1 = 0; calibrated grade A · E1 · [OBJ]) exhibits a 14.54 arcsec bilateral blue band (51.63 kpc conditional on integrated z_phot = 0.220 [0.18, 0.31]) intersecting a redder central component at WCS-rectified sky PAs 153.609 and 57.783 deg (Delta PA = 84.174 deg), transverse width FWHM_perp = 0.800 arcsec (3.87x local Gaia VIS PSF 0.2065 arcsec), centerline curvature 0.00559 arcsec^-1, and persistent blue-vs-red contrast Delta(VIS - H) = -0.6504 mag native and -0.3614 +/- 0.0428 mag at 0.65 arcsec PSF-matched common radii (1.6-3.0 arcsec; Delta(g - H) = -1.4632 mag at 1.35 arcsec). Under local-PSF-convolved rival modeling, a coaxial disk+bulge+dust screen (D_P = 34,235.9) outperforms a dust-free 2-Sersic fit (D_L = 37,345.0), while adding a second orientation with dust improves further to D_LP = 26,866.8 (Delta PA = 80.95 deg). PR04 retains Delta PA = 80.61 deg (A · E1 · [OBJ]; coaxial bulge G = 26,716.0 vs LP = 26,971.5 disclosed), while PR02 and PR06 collapse near-coaxial when unconstrained (B · E1 · [OBJ]). All eight grades and 362/362 byte-exact default and single-threaded offline replays (22/22 tests) were independently verified by GPT-6.3 Astra (max) Round 2; transparent R2 disclosures on ALT19 H-band coverage masking (dropping ALT19 from 7/7 to 6/7 cuts and raising 8-vs-21 AUC from 0.827 to 0.893), Subfamily-II LP convergence, and PR02 Q1 SPE warning are included."
claim_type: discovery
status: candidate
kind: polar-ring-galaxy-candidate
discoverer: "David Jiménez Alba (@Belzedar94)"
discovered_date: "2026-12-20"
viewer: figure
reproduce:
  repo: "https://github.com/Belzedar94/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies"
coords:
  ra_deg: 91.334175
  dec_deg: -30.707357
identifiers:
  - "Euclid DR1 J060520.202-304226.48"
  - "EUCL J060520.20-304226.5"
  - "Euclid DR1 -913341754307073567"
  - "WISEA J060520.20-304226.5"
images:
  figure: findings/assets/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/fig1_pr01_morphology.webp
  crosshair: false
  scale_label: "PR01 (Euclid DR1 J060520.202-304226.48): Euclid H/Y/VIS RGB, DECam i/r/g, PSF-matched AB color map, and coaxial-dust vs 2-orientation residuals"
  cutout_label: "PR01 Forensics, 8-Candidate Gallery, 8-Band Resolved SED & Vetoes, and 53-Object Controls & Projection Sensitivity"
  cutouts:
    - src: findings/assets/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/fig1_pr01_morphology.webp
      label: "PR01 Euclid 0.1\" RGB vs 1.1\" DECam seeing, VIS+H contours with WCS-rectified sky PAs (153.6 / 57.8 deg), PSF-matched AB (VIS - H) map, and rival residuals (P vs LP)"
    - src: findings/assets/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/fig2_8candidates_gallery.webp
      label: "All eight Euclid DR1 candidates (PR01-PR08) compared side by side in Euclid H/Y/VIS and DECam i/r/g across matching 14.4 arcsec fields"
    - src: findings/assets/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/fig3_pr01_sed_vetoes.webp
      label: "PR01 azimuthal harmonics, PSF-matched 8-band resolved SED (DECam griz + Euclid VIS/YJH), transverse width (3.87x VIS PSF), and straight-chord curvature check"
    - src: findings/assets/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/fig4_controls_sensitivity.webp
      label: "Complete 53-object audit (8 selected + 24 controls + 21 discarded ALT), quadrature 1.2\" seeing retention (81.5-83.0%), and corrected DR1 projection sensitivity"
summary_rows:
  - label: priority target pr01
    value: "14.54\" blue band · Delta PA = 84.17 deg"
    dim: "Euclid DR1 J060520.202-304226.48 (Wide Tile 102041099, Q1=0); 51.63 kpc if z_phot=0.220 [0.18,0.31]"
  - label: psf-matched color
    value: "Delta(VIS - H) = -0.361 +/- 0.043 mag"
    dim: "At 0.65\" matched PSF & identical 1.6-3.0\" radii (-0.650 mag native); Delta(g - H) = -1.463 mag at 1.35\""
  - label: rival models & controls
    value: "D_LP = 26,867 vs D_P = 34,236 · AUC = 0.969"
    dim: "2-orientation+dust beats coaxial disk+bulge+dust on PR01; 0/21 ALT pass all 7 cuts after RMS>=1e15 H-mask"
  - label: calibrated grade & doi
    value: "Overall A · E1 · [POP] | PR01 A · E1 · [OBJ]"
    dim: "All 8 grades & 362/362 byte-exact replays verified (Astra R2); IFU kinematics pending; Zenodo 10.5281/zenodo.25433260"
---
## Summary

We present an offline-reproducible multi-band morphological and photometric study of **eight previously cataloged ESA Euclid DR1 galaxies (`PR01` to `PR08`; `7/8` strictly outside the Euclid Q1 footprint)** selected via optical-vs-near-infrared axis-ratio divergence (`|q_VIS - q_NIR| > 0.14`) as **candidate polar-structure galaxies pending spatially resolved spectroscopy**. All eight sources were previously cataloged as generic galaxies/IR sources in AllWISE, NED, DESI Legacy DR9/DR10 Tractor, and Euclid DR1 MER; this work contributes the candidate polar-structure interpretation, archived empirical local PSFs (`178` Gaia DR3 stellar cutouts), six PSF-convolved rival models (including coaxial dust lanes), a complete 53-object selection audit, and a prioritized spectroscopic follow-up plan.

- **Priority Target (`PR01 = Euclid DR1 J060520.202-304226.48`, `object_id = -913341754307073567`, Tile `102041099`, `VIS = 18.551`, `Q1 = 0`; `A · E1 · [OBJ]`):** Resolves a thin bilateral blue band spanning **`14.54"`** (`51.63 kpc` conditional on integrated `z_phot = 0.220 [0.18, 0.31]`, `[44.12, 66.22] kpc`) intersecting a redder central component at WCS-rectified sky position angles **`153.609 deg`** and **`57.783 deg`** (`Delta PA = 84.174 deg`). Its transverse width is `FWHM_perp = 0.800"` (**`3.87x`** the local Gaia VIS PSF `0.2065"`), centerline curvature is `|kappa| = 0.00559 arcsec^-1` (strongly disfavoring a single `r = 2.5"` Einstein arc), and the blue-vs-red differential survives PSF matching and common radii: **`Delta(VIS - H) = -0.6504 mag`** native (`+/- 0.041 / 0.059 / 0.083 mag` at `4 / 8 / 12` px block bootstrap) and **`-0.3614 +/- 0.0428 mag`** at **`0.65"`** PSF-matched common radii (`1.6"` to `3.0"`), reaching **`Delta(g - H) = -1.4632 mag`** at `1.35"` across 8 bands (`DECam griz + Euclid VIS/YJH`).
- **Rival Dust-Lane & Unconstrained 2-Component Models:** Convolved with empirical local VIS PSFs, a coaxial disk + bulge + dust-lane screen (`P`, `14p`) beats a dust-free free 2-Sersic fit (`L`, `14p`) on `PR01` (`D_P = 34,235.9` vs `D_L = 37,345.0`), showing that dust-free 2-Sersic residuals alone do not prove polarity. Adding the same dust screen to the 2-orientation model (`LP`, `17p`) improves the fit substantially further to **`D_LP = 26,866.8`** (`Delta PA = 80.95 deg`). Lifting angle/axis caps collapses `PR02` (`5.89 deg`) and `PR06` (`5.31 deg`) near-coaxial (`B · E1 · [OBJ]`), whereas `PR04` retains `80.61 deg` (`A · E1 · [OBJ]`, though independent R2 testing notes a coaxial bulge model `G = 26,716.0` slightly beats `LP = 26,971.5` on `PR04`, while lagging behind `LP` on `PR01` at `29,719.7`).

## Complete Eight-Candidate Catalog & Calibrated Grades

| ID | Euclid DR1 Designation | Tile | Q1? | `VIS` | `z_phot` `[70%]` | Native `d(VIS-H)` | Free `L` `dPA` | Calibrated Grade | Key Prior Notes |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | --- | --- |
| **PR01** | `J060520.202-304226.48` | `102041099` | No (`0`) | 18.55 | `0.22 [0.18, 0.31]` | `-0.650` (`-0.361` PSF-m) | `80.95` (`LP`) | **`A · E1 · [OBJ]`** | Priority target; Wide `SPE z=1.614` (`rel=0.001`) rejected |
| **PR04** | `J033938.222-411621.46` | `102028177` | No (`0`) | 18.15 | `0.21 [0.15, 0.27]` | `-0.313` | `80.61` | **`A · E1 · [OBJ]`** | Near-circular 2nd comp `q2=0.913`; coaxial `G` competitive |
| **PR02** | `J034203.480-482826.41` | `101283329` | Yes (`14` in `10.8"`) | 18.93 | `0.21 [0.16, 0.30]` | `-0.290` | `5.89` | **`B · E1 · [OBJ]`** | Outside Guerrette+26's 26 tiles; La Marca+25 CNN merger `0.83` (GZ Q1 `0.016`); Q1 `SPE z=0.434 (flag=2)` rejected |
| **PR06** | `J043227.903-234442.02` | `102050068` | No (`0`) | 18.83 | `0.23 [0.18, 0.35]` | `-0.587` | `5.31` | **`B · E1 · [OBJ]`** | Strong central dust lane; coaxial `P` strongly beats `L` |
| **PR03** | `J050909.373-305301.02` | `102040453` | No (`0`) | 18.05 | `0.21 [0.17, 0.26]` | `-0.623` | `3.34` (`LP`) | **`B · E1 · [POP]`** | Subfamily II spindle; no resolved orthogonal axis |
| **PR05** | `J235152.549-641005.38` | `102008790` | No (`0`) | 18.76 | `0.28 [0.20, 0.38]` | `-0.503` | `30.78` (`LP`) | **`B · E1 · [POP]`** | Subfamily II spindle; `D_P` beats `D_L` |
| **PR07** | `J020623.953-534755.28` | `102015981` | No (`0`) | 18.39 | `0.21 [0.15, 0.25]` | `-0.498` | `2.59` (`LP`) | **`B · E1 · [POP]`** | Wang & Kang non-warp `0.9976`; thick-disk/dust viable |
| **PR08** | `J051025.271-243338.15` | `102048766` | No (`0`) | 18.29 | `0.21 [0.17, 0.26]` | `-0.402` | `2.70` (`LP`) | **`B · E1 · [POP]`** | Wang & Kang cataloged warp `0.9976`; H-band tile edge gap |

## Prior Art, Selection Audit & Independent R2 Referee Disclosures

- **Prior-Art & Catalog Checks:** Confirmed `0/8` matches in `Guerrette et al. (2026)` BEST (`94` rows / `26` tiles; `PR02` tile `102021006` lies `1.483 deg` outside those 26 tiles; `14/92` BEST entries have `sma >= 25.815 kpc`, so `PR01` is not claimed as a size record), `ECLIPSE` (`26,662` lenses, `min_sep = 285.7"`), Q1 strong-lens lists (`Discovery Engine`, `Golden`, `Bright`), `COUGS-DESI`, `SPRC`, `CIPRG` (`Dobrycheva+2025`), `Mosenkov+2022` (Stripe 82), `Gaia DR3/DR4` (`10"`), and `SkyDex` (`0/8` coordinate matches, explicitly crediting prior SkyDex Euclid DR1 findings `EUCL J033713.77-594145.0`, `EUCL J034025.45-551006.0`, four-ring-and-shell, and interacting candidates). Degraded `SIMBAD` endpoints and the dynamic `arXiv:2612.10219` portal remain explicitly marked `PENDING` (never counted as zero).
- **Complete 53-Object Audit & Uncovered-Pixel Disclosure:** Across `8` selected + `24` normal controls + `21` frozen discarded `|q_VIS - q_NIR|` candidates (`332` untouched ESA FITS), retrospective annular separation gives `ROC AUC = 0.96875` (`8 vs 24`) and `0.82738` (`8 vs 21`), while `1.20"` quadrature seeing retains `81.5%` to `83.0%` of color contrast (confirming Euclid's key advantage is resolving the thin crossing morphology rather than creating the color contrast). Crucially, independent Round-2 review by `GPT-6.3 Astra (max)` checked Euclid MER RMS weight maps across all 53 cutouts and showed that excluding uncovered zero-flux H-band pixels (`RMS >= 1e15`) shifts discarded spiral `ALT19` (`-681187712508900504`) from `Delta(VIS - H) = -0.3439` to `-0.1111 mag`, dropping it from `7/7` to `6/7` literal R1 cuts (`0/21` discarded candidates pass all 7 cuts, and `8 vs 21` AUC rises to `0.89286`), while `PR01` retains `-0.6504 mag`.
- **Additional Transparent R2 Referee Disclosures:**
  1. In the sealed R2 bundle, `LP` fits were gated to Subfamily I (`44/48` fits); independent R2 recomputation converged on all 4 remaining Subfamily-II `LP` fits (`PR03: 24,727.0 / 3.34 deg`, `PR05: 26,355.3 / 30.78 deg`, `PR07: 28,891.2 / 2.59 deg`, `PR08: 25,428.6 / 2.70 deg`), confirming their near-coaxial `B · E1` status.
  2. Alongside the six unreliable Wide `SPE` rows (`PR01 z_SPE = 1.614`, `rel = 0.001`), `PR02` carries a flagged Q1 `SPE` row (`z = 0.4337`, `rel = 0.4747`, `spe_warning_flag = 2`) inconsistent with `z_phot = 0.21-0.22`; both are excluded from distance assignment.
  3. Broadband imaging alone cannot establish a shared redshift (`z_1 = z_2`) or orthogonal 3D rotation (`V_polar perp V_host`). **Falsifiable Confirmation Test:** Two-axis long-slit or IFU spectroscopy (VLT/MUSE or Magellan/IMACS at `PA = 153.6 deg` and `57.8 deg` on `PR01`) testing whether the blue band and red core share the same systemic redshift and exhibit perpendicular rotation curves.

## Reproducibility & Open Archive

- **GitHub Release (`v1.0.0`, full 362-file bundle + R1 & R2 referee audits):** [https://github.com/Belzedar94/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/releases/tag/v1.0.0](https://github.com/Belzedar94/euclid-dr1-j0605-3042-orthogonal-polar-structure-galaxies/releases/tag/v1.0.0)
- **Permanent Zenodo Archive (DOI):** [10.5281/zenodo.25433260](https://doi.org/10.5281/zenodo.25433260)
- **Offline Replay Verified:** Default and single-threaded cold replays (`python -B -W error::RuntimeWarning reproduce_all.py --rebuild --run-tests --check-manifest`) pass `22/22` automated tests and match all `362/362` manifested files byte-for-byte with zero warnings and zero stderr.
