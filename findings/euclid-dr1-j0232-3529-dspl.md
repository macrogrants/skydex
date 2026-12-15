---
id: euclid-dr1-j0232-3529-dspl
name: "EUCL J023206.34-352923.5"
short_description: "Candidate Euclid DR1 DSPL: 360° blue ring (1.51\") + concentric SE red arc (2.87\", η=1.90, 24.3σ color contrast)"
subtitle: "EUCL-DR1-L014670 / DESI-038.0264-35.4899 · z_l = 0.64 (phot) · R_E1 = 1.51\", R_E2 = 2.87\" · 0/84 arXiv:2611.20166"
claim: "Identifies a previously unclaimed candidate double-source-plane strong lens (DSPL) in ESA Euclid DR1 wide-field four-band (VIS, NIR_Y, NIR_J, NIR_H) imaging around the z_l = 0.64 (phot) elliptical galaxy EUCL J023206.34-352923.5 (DESI-038.0264-35.4899; previously listed only as a single-plane lens candidate in Jacobs et al. 2019b, Huang et al. 2021, and ECLIPSE DR1 Grade B EUCL-DR1-L014670, and absent from all 84/84 Euclid DR1 DSPLs in arXiv:2611.20166, nearest 216.7 arcmin away). Beyond its complete 360-degree electric-blue inner Einstein ring (R_E1 = 1.510 +/- 0.170\", VIS-H = +0.469 +/- 0.028, Y-H = +0.386 +/- 0.035, SNR_VIS = 123.4), Euclid resolves a concentric reddish southeastern outer tangential arc (R_E2 = 2.871 +/- 0.258\", VIS-H = +1.709 +/- 0.043, Y-H = +0.870 +/- 0.040, SNR_H = 50.9) with Einstein-radius ratio eta = R_E2/R_E1 = 1.90 and 24.3 sigma broadband color separation (|Delta(VIS-H)| = 1.240 +/- 0.051 mag; |Delta(Y-H)| = 0.484 +/- 0.053 mag, 9.1 sigma). Over PA = 120-167 deg (47 deg span), the NIR_H ridge remains concentric (r_ends - r_mid = +0.009\", rms_circle = 0.044\" vs straight-line rms_line = 0.085\" and +0.263\" required for a straight unlensed edge-on disk). After elliptical (m=0+m=2) host subtraction on clean NE/SW quadrants, no NW counter-image of the outer SE arc is detected above 3 sigma (H < 0.106 uJy, <14% of SE peak; best NW peak +1.9 sigma), leaving this a candidate DSPL awaiting spectroscopic measurement of z_s1 and z_s2."
claim_type: new discovery
status: candidate
kind: strong-gravitational-lens-dspl
moving: false
hunt: einstein-spirals-multiply-lensed
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-15"

viewer: figure
coords:
  ra_deg: 38.026399
  dec_deg: -35.489875
  epoch_mjd: null

identifiers:
  - "EUCL J023206.34-352923.5"
  - "EUCL-DR1-L014670"
  - "Euclid DR1 J023206.335-352923.54"
  - "DESI-038.0264-35.4899"
  - "Euclid MER -380263985354898746"

images:
  cutout: null
  cutout_label: null
  fov_arcsec: 14
  survey: legacy
  blink_surveys: ["legacy", "dss2"]
  scale_label: '1" (~7.1 kpc at z_l = 0.64)'
  figure: "findings/assets/euclid-dr1-j0232-3529-dspl.webp"
  figure_caption: "Euclid DR1 Tile 102034945 multi-band diagnostic for candidate double-source-plane strong lens EUCL J023206.34-352923.5 (EUCL-DR1-L014670, z_l = 0.64 phot; 7.0\" x 7.0\", North up, East left). (a) Euclid DR1 VIS (0.195\") showing the complete 360-degree inner ring (R_E1 = 1.51\") and concentric SE outer arc (R_E2 = 2.87\"). (b) Elliptical (m=0+m=2) host-subtracted VIS residual fitted on clean NE/SW quadrants, with concentric R_E1 = 1.51\" (cyan) and R_E2 = 2.87\" (gold, eta = 1.90) circles and the NW antipode 3-sigma upper-limit region (H < 0.106 uJy, <14% of SE peak). (c) NIR_H (0.437\") SE arc ridge radius across PA = 120-167 deg (47 deg span) compared to a concentric circle (r_ends - r_mid = +0.009\", rms = 0.044\") and a straight unlensed edge-on disk tangent at r = 2.91\" (+0.263\", rms = 0.085\"). (d) Calibrated H / Y / VIS false-color RGB highlighting the 24.3 sigma color contrast (|Delta(VIS-H)| = 1.24 mag, |Delta(Y-H)| = 0.48 mag) between the inner blue ring and outer SE red arc."

summary_rows:
  - label: lensing geometry
    value: "R_E1 = 1.51\" · R_E2 = 2.87\" (η = 1.90)"
    dim: "360° blue inner ring + concentric SE red outer arc · z_l = 0.64 (phot)"
  - label: 4-band color contrast
    value: "|Δ(VIS−H)| = 1.240 ± 0.051 mag (24.3σ)"
    dim: "|Δ(Y−H)| = 0.484 ± 0.053 mag (9.1σ) · |Δ(J−H)| = 0.296 mag"
  - label: NIR_H curvature proof
    value: "r_ends − r_mid = +0.009\" (rms 0.044\")"
    dim: "47° PA span (120°–167°) vs straight unlensed disk +0.263\" (rms 0.085\")"
  - label: NW counter-image limit
    value: "H < 0.106 μJy (3σ, <14% SE peak)"
    dim: "After m=0+m=2 host subtraction · best NW peak +1.9σ at r = 2.44\""
  - label: prior DSPL check
    value: "0 / 84 arXiv:2611.20166 (nearest 216.7')"
    dim: "ECLIPSE DR1 single-plane Grade B (EUCL-DR1-L014670) · awaiting z_s1, z_s2"

reproduce:
  command: "python3 -I findings/code/euclid-dr1-j0232-3529-dspl/verify.py"
  files:
    - path: findings/code/euclid-dr1-j0232-3529-dspl/verify.py
      label: "Pure Python 3 stdlib verifier (geometry, 4-band AB color recomputation from uJy fluxes, 47-deg curvature geometry, Planck 2018 SIS cosmology integration, prior-claim audit, NW counter-image limit, and funnel checks)"
    - path: findings/code/euclid-dr1-j0232-3529-dspl/summary.json
      label: "Self-contained locked measurements, Euclid DR1 Tile 102034945 product metadata, prior-claim audit totals, NW upper limits, and left-out candidate log"
  repo: null
  data_inputs: "Public ESA Euclid DR1 wide-field Tile 102034945 science mosaics (VIS, NIR_Y, NIR_J, NIR_H) and MER/PHZ/SPE catalogs via ESA Euclid TAP & NASA IRSA; ECLIPSE DR1 object catalog (arXiv:2611.15883, Zenodo 10.5281/zenodo.19654904); Euclid DR1 84-DSPL catalog (arXiv:2611.20166); Jacobs et al. (2019b) and Huang et al. (2021) single-plane lens catalogs."

credit:
  observed_by: "ESA Euclid mission (DR1 VIS & NISP), Dark Energy Survey / DESI Legacy Imaging Surveys"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
  found_by: "Prior single-plane strong lens candidate discovered by Jacobs et al. (2019b) and Huang et al. (2021) and cataloged in ECLIPSE DR1 as Grade B single-plane lens EUCL-DR1-L014670; outer concentric red second source plane identified, curved-arc verified, and adversarially audited by Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"

data:
  survey: "ESA Euclid DR1 (VIS + NIR_Y + NIR_J + NIR_H) + DES / DESI Legacy Imaging Surveys"
  release: "Euclid DR1 (2026); ECLIPSE DR1 (Nov 2026)"
  usage_rules: "Public non-embargoed ESA Euclid DR1 and NOIRLab archival data"

known_check:
  date: "2026-12-15"
  sources:
    - "Euclid Collaboration: T. Li et al. (arXiv:2611.20166; all 84/84 Euclid DR1 DSPLs — 11 Gold + 73 Silver — checked row-by-row)"
    - "Euclid Collaboration: N. E. P. Lines et al. (ECLIPSE DR1, arXiv:2611.15883, Zenodo 10.5281/zenodo.19654904; all 26,662 graded lenses checked)"
    - "Euclid Q1 DSPLs (arXiv:2503.15327; 4 systems), AGEL DR2 (arXiv:2503.08041), and Euclid DR1 faint ML lenses (arXiv:2612.10219)"
    - "VizieR ground-based lens catalogs (Jacobs et al. 2019b; Huang et al. 2021), SIMBAD TAP, and SkyDex existing findings catalog"
  result: "Previously known only as a single-plane lens candidate (DESI-038.0264-35.4899 in Jacobs+2019b & Huang+2021; ECLIPSE DR1 Grade B EUCL-DR1-L014670 with disc_deflector=False and no DSPL flag). Zero matches among all 84/84 Euclid DR1 DSPLs in arXiv:2611.20166 (nearest 216.7 arcmin), zero matches in AGEL DR2 / arXiv:2503.15327 / arXiv:2612.10219 / SIMBAD / SkyDex."

reported_to: "not yet"
---

## Evidence

- **Systematic Euclid DR1 wide-field search and independent red-team screening.** Cross-matching `5,892` VizieR ground-based lens entries (`5,365` deduplicated) against the ESA Euclid DR1 wide-field footprint (`668` in footprint; `640` outside Q1 and existing SkyDex entries; `496` matched to Euclid MER hosts, alongside a `310`-target pure Euclid wide disk pool), we sliced and visually inspected `102` VIS cutouts, carried `23` leads to multi-band `NIR_Y`/`NIR_H` RGB inspection, and subjected `4` DSPL finalists to full four-band (`VIS`, `NIR_Y`, `NIR_J`, `NIR_H`) localized photometry, elliptical `m=0+m=2` host modeling, and live prior-claim auditing. Only **`EUCL J023206.34-352923.5`** (`A25` / `EUCL-DR1-L014670`) survived all adversarial gates as a Gold DSPL candidate.
- **Complete 360° inner blue ring plus concentric outer SE red tangential arc.** Centered cleanly (`0.00"` offset) on the `z_l = 0.64` (Euclid PHZ median) elliptical deflector (`VIS = 20.502`, `VIS - H = +1.522`), Euclid VIS (`0.195"` FWHM) resolves a complete `360°` electric-blue inner Einstein ring at **`R_E1 = 1.510" ± 0.170"`** (`SNR_VIS = 123.4`, `SNR_H = 43.8`) surrounded by a concentric reddish southeastern outer tangential arc at **`R_E2 = 2.871" ± 0.258"`** (`SNR_VIS = 40.8`, `SNR_H = 50.9`, ratio **`η = R_E2 / R_E1 = 1.90`**).
- **24.3σ four-band color separation robust to host subtraction.** PSF-matched four-band residual photometry yields **`|Δ(VIS - H)| = 1.240 ± 0.051 mag` (`24.3σ`)**, **`|Δ(Y - H)| = 0.484 ± 0.053 mag` (`9.1σ`)**, and **`|Δ(J - H)| = 0.296 ± 0.043 mag`** between the blue inner ring (`VIS - H = +0.469`, `Y - H = +0.386`, `J - H = +0.160`) and the redder SE outer arc (`VIS - H = +1.709`, `Y - H = +0.870`, `J - H = +0.456`). Switching to a stricter 50th-percentile median host subtraction slightly *increases* the measured contrast (`|Δ(VIS - H)| = 1.321 mag`, `|Δ(Y - H)| = 0.543 mag`), ruling out host-wing color leakage.
- **Direct concentric curvature proof against an unlensed edge-on disk.** Across `PA = 120°–167°` (`47°` azimuthal span), the `NIR_H` (`0.437"` FWHM) SE arc ridge stays at nearly constant radius (**`r_ends - r_mid = +0.009"`**, **`rms_circle = 0.044"`** vs straight-line **`rms_line = 0.085"`**), whereas an unlensed straight edge-on background disk tangent at `r_mid = 2.91"` must flare outward by **`r_ends - r_mid = +0.263"`** (`2.91" × [sec(23.5°) - 1]`). Euclid `VIS` independently confirms concentric curvature (`r_ends - r_mid = +0.062"` vs `+0.249"` straight, `rms_circle = 0.050"` vs `rms_line = 0.065"`).
- **Zero prior DSPL claim.** Row-by-row checks against all `84/84` Euclid DR1 DSPLs in `arXiv:2611.20166` (`11` Gold + `73` Silver) return `0` matches (nearest `13,001.85"` = `216.7'`). In ECLIPSE DR1 (`arXiv:2611.15883` / `Zenodo 10.5281/zenodo.19654904`, `26,662` entries), the system is cataloged only as a single-plane Grade B lens (`EUCL-DR1-L014670`, `expert_score = 2.30346`, `7A/2C/1X`, `disc_deflector = False`, `dspl_claimed = False`, earliest publication `Jacobs et al. 2019b`).

## Measured

- **Deflector (`EUCL J023206.34-352923.5` / `EUCL-DR1-L014670` / `DESI-038.0264-35.4899`):**
  - Position (ICRS): `RA = 38.026399°`, `Dec = -35.489875°` (Euclid MER `object_id = -380263985354898746`, Tile `102034945`, `0.00"` offset from ECLIPSE center).
  - Photometric redshift & core colors: `z_l = 0.64` (Euclid DR1 PHZ median), `VIS = 20.502 mag`, core `VIS - H = +1.522 mag`, `Y - H = +0.629 mag`.
  - Euclid DR1 SPE: no reliable spectroscopic redshift for the lens or either arc (central `spe_z = 1.010` has `spe_z_rel = 0.013`, unusable).
  - Euclid DR1 mosaic products (Tile `102034945`, `0.10"/px`): `VIS` (`MAGZERO = 24.5`), `NIR_Y` (`29.8`), `NIR_J` (`30.1`), `NIR_H` (`30.0`).
- **Four-band PSF-matched arc photometry (`uJy`, AB magnitudes):**

| Component | `N_px` | `R_mean ± σ_R` (") | `SNR_VIS` | `SNR_H` | `F_VIS` (μJy) | `F_Y` (μJy) | `F_J` (μJy) | `F_H` (μJy) | `VIS − H` | `Y − H` | `J − H` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Inner 360° blue ring** | `473` | `1.510 ± 0.170` | `123.4` | `43.8` | `4.268` | `4.611` | `5.677` | `6.577` | `+0.469 ± 0.028` | `+0.386 ± 0.035` | `+0.160 ± 0.031` |
| **Outer SE red arc** | `247` | `2.871 ± 0.258` | `40.8` | `50.9` | `1.147` | `2.483` | `3.635` | `5.534` | `+1.709 ± 0.043` | `+0.870 ± 0.040` | `+0.456 ± 0.030` |
| **Contrast (`Outer − Inner`)** | — | **`η = 1.90`** | — | — | — | — | — | — | **`+1.240 ± 0.051` (`24.3σ`)** | **`+0.484 ± 0.053` (`9.1σ`)** | **`+0.296 ± 0.043`** |

- **Outer SE arc curvature (`PA = 120°–167°`, `47°` span):**
  - `NIR_H` (`0.437"`): `r_ends - r_mid = +0.009"`, `rms_circle = 0.044"` vs straight-line `rms_line = 0.085"` (straight tangent disk at `r = 2.91"` requires `+0.263"`).
  - `VIS` (`0.195"`): `r_ends - r_mid = +0.062"` vs `+0.249"` straight, `rms_circle = 0.050"` vs `rms_line = 0.065"`.
- **Honest NW counter-image `3σ` upper limit (critical red-team constraint):**
  - Naive circular host subtraction produced an apparent NW excess driven by host ellipticity (`NIR_H` major axis `PA = 145°–165°` along SE–NW).
  - After fitting and subtracting an elliptical **`m=0 + m=2`** host model strictly on the clean NE and SW quadrants, the SE outer arc remains detected at **`+24.1σ` (`VIS`)** and **`+21.9σ` (`NIR_H`)** in 5×5-pixel peak flux, whereas the NW antipode (`PA = 280°–358°`, `r = 1.9"–3.2"`) shows **no corroborated red counter-image above `3σ`**:
    - **`NIR_H`:** empirical 5×5 `3σ` upper limit **`H < 0.106 μJy` (`< 14%` of SE peak)**; highest NW peak is **`+1.9σ`** at `r = 2.44"`, `PA = 295°`.
    - **`NIR_Y`:** `3σ` upper limit **`Y < 0.106 μJy` (`< 30%` of SE peak)**; highest NW peak is **`+1.5σ`**.
    - **`NIR_J`:** isolated `+3.2σ` bump at `r = 2.68"`, `PA = 323°` not corroborated in `NIR_H` or `NIR_Y`.
    - **`VIS`:** `+5.3σ` residual at `r = 1.94"`, `PA = 280°` is the outer wing of the `1.51"` inner blue ring.

## Inferred

- **Planck 2018 flat-ΛCDM physical scale and SIS consistency (`H_0 = 67.4 km s⁻¹ Mpc⁻¹`, `Ω_m = 0.315`):**
  - At `z_l = 0.64`, the angular diameter distance is `D_A = 1465.1 Mpc` (`7.103 kpc/arcsec`), corresponding to physical Einstein radii `R_E1 = 10.73 kpc` and `R_E2 = 20.39 kpc`.
  - Under an isolated singular isothermal sphere (SIS) mass profile, the observed ratio **`η = R_E2 / R_E1 = 1.901`** (`β = 1/η = 0.526`) is reproduced naturally for a blue inner source at **`z_s1 ≈ 1.00–1.10`** and a red/dusty or higher-redshift outer source at **`z_s2 ≈ 2.4–3.2`** (for example, `z_l = 0.64, z_s1 = 1.05, z_s2 = 2.60` yields `η = 1.903`, `β = 0.526`).
- **Outer-arc lensing regime given the NW upper limit:**
  - The absence of a bright NW counter-image (`H < 0.106 μJy`, `< 14%` of the SE peak after `m=0+m=2` subtraction) places the outer SE source in the **singly-imaged or strongly demagnified-counter-image tangential arc regime** (e.g., an asymmetric source near/just outside the outer tangential caustic, or with a demagnified NW image buried beneath the `1.51"` inner ring and host core). While the `47°` concentric curvature in both `NIR_H` and `VIS` strongly disfavors a straight unlensed edge-on disk, definitive separation from a curved background galaxy requires spectroscopic redshifts for `z_s1` and `z_s2` and multi-plane SIE+shear lens modeling.

## Confidence

High imaging confidence as a **Grade-A / Gold DSPL candidate** (complete `360°` blue inner ring, `24.3σ` `VIS-H` and `9.1σ` `Y-H` color separation surviving 50th-percentile and `m=0+m=2` host subtraction, `47°` concentric curvature in both `NIR_H` and `VIS`, physical Planck 2018 SIS ratio, and zero prior DSPL claim across `84/84` `arXiv:2611.20166` systems and `26,662` ECLIPSE DR1 entries). Status is strictly **`candidate`** pending spectroscopic measurement of `z_l`, `z_s1`, and `z_s2` and deeper imaging/modeling of the NW antipode (`H < 0.106 μJy` 3σ limit).

## Left out

Four other finalists from the same Euclid DR1 Hunt #3 screening pipeline were explicitly excluded from this submission after independent adversarial pixel and spectroscopic auditing:

- **`A11` (`EUCL J042451.20-231145.8` / `EUCL-DR1-L002128` / `DESI-066.2134-23.1960`):** Held at **Silver**. Although an E–W surface-brightness slice rules out a tidal bridge to the `1.97"` W companion (`>8×` flux trough) and the W red excess is tangentially elongated, 4-band centroiding revealed that the true deflector core sits `0.40"` East of the blended MER center (matching ECLIPSE's `0.48"` offset). Centered on the true East core, the `0.65"` W red feature reaches `85%` of the primary core's `NIR_H` peak surface brightness without an East counter-image, leaving a dusty merging-core / binary-deflector degeneracy.
- **`A04` (`EUCL J103255.17+751853.8` / `EUCL-DR1-L000942` / `AGEL103255+751854A`):** Held out (**No-Go**). Live ESA TAP inspection of `dr1.spectro_line_features` showed that both initial low-reliability SPE redshifts (`z = 1.418`, `rel = 0.283`; `z = 2.239`, `rel = 0.145`, `chi2_red = 4.84`, `[O III] 5008` Gaussian fit failed) are single-line slitless detections separated by only `119 Å` (`~2.6"` at NISP RGS dispersion), consistent with slitless cross-contamination from the same `~1.58 μm` arc line. Subtracting both the strongly elliptical (`PA = 140°`) host and its `z_phot = 0.64` NW group companion collapsed the inner NW knot's warm color excess to blue (`VIS - H = -0.82` to `-1.19`), favoring a single-plane inner counter-image in a group potential.
- **`A23` (`EUCL J124245.75+755223.3` / `EUCL-DR1-L013656` / `DESI-190.6911+75.8730`):** Held out (**No-Go**). Shows no broadband color contrast (`|Δ(VIS - H)| = 0.036 mag`), an extreme radius ratio (`R_E2 / R_E1 = 4.19`) incompatible with an isolated SIS at `z_l = 0.33`, and an ultra-low-reliability central SPE redshift (`rel = 0.093`).
- **`SP_20` (`EUCL J043039.62-255058.0` / `DESI-067.6651-25.8495`):** Held out (**No-Go**). Completely absent from all `26,662` ECLIPSE DR1 graded lens candidates (nearest `592.5"`); the western `2.1"` blue arc around this `n ≈ 1.5` inclined disk is likely an asymmetric outer star-forming ring or spiral arm rather than an Einstein spiral lens.

## Open questions

- **Spectroscopic confirmation (`z_l`, `z_s1`, `z_s2`):** Integral-field or long-slit optical + NIR spectroscopy (e.g., VLT/MUSE for the `z_l ≈ 0.64` deflector and blue `1.51"` ring; VLT/KMOS, VLT/ERIS, or Keck/MOSFIRE for the red `2.87"` SE arc) is needed to measure both source redshifts and confirm `z_s2 > z_s1 > z_l`.
- **Two-plane lens modeling and deep NIR counter-image search:** Joint multi-band MGE/Sérsic host subtraction and two-plane SIE + external shear modeling (using the full `360°` inner ring to anchor `θ_E1`, ellipticity, and shear) will predict the exact position and magnification of any faint NW counter-image below Euclid DR1's `H < 0.106 μJy` `3σ` limit.

## Reproduce

Run the zero-dependency Python 3 standard-library verifier from the repository root:

```bash
python3 -I findings/code/euclid-dr1-j0232-3529-dspl/verify.py
```

- Verifier: `findings/code/euclid-dr1-j0232-3529-dspl/verify.py`
- Locked data & audit summary: `findings/code/euclid-dr1-j0232-3529-dspl/summary.json`
- Figure: `findings/assets/euclid-dr1-j0232-3529-dspl.webp`
- Public inputs: ESA Euclid DR1 Tile `102034945` mosaics (`EUC_MER_BGSUB-MOSAIC-{VIS,NIR-Y,NIR-J,NIR-H}_TILE102034945*`), ESA Euclid DR1 MER/PHZ/SPE TAP tables, ECLIPSE DR1 (`Zenodo 10.5281/zenodo.19654904`), and `arXiv:2611.20166` (all 84 DSPLs).

## Corrections

- `2026-12-15`: Initial standalone submission for `EUCL J023206.34-352923.5` (`A25` / `EUCL-DR1-L014670`) after independent red-team pixel, curvature, elliptical-subtraction, and live `arXiv:2611.20166` / ECLIPSE DR1 scoop audits.
