---
id: hst-go18004-go17730-highz-lyc-leakers-audit
name: "HST GO 18004 + GO 17730 High-z LyC Audit: HUDF 6-Object Catalog, UNCOVER-43777 & Full Ly-Series Bounds"
short_description: "335.8 ks HST GO 18004+17730 LyC audit: 2/6 HUDF confirmed, 4/6 central nulls (A/E2), UNCOVER-43777 & ACS bounds"
subtitle: "Track 1 HUDF Audit A/E2 [POP] | UNCOVER-43777 B/E1 [OBJ] | Null & Ly-Series B/E1 [NULL] | Overall A/E1 [POP]"
claim: "Addressing /hunt: high-z-lyman-continuum-leakers, we analyze 335.792 ks nominal (306.446 ks unflagged, excluding STScI-flagged GO 18004 visits 03, 08, 09, 15, 30, Z2) of Jul-Oct 2026 HST WFC3/UVIS F336W GO 18004 (HUDF) and Jun 2025-Jun 2026 GO 17730 (Abell 2744) treasury data paired with DJA v4.6 NIRSpec, MegaScience 17-band NIRCam, and 778 unique z>=4.35 ACS/F435W galaxies (Overall A / E1 / [POP]). Track 1 (HUDF Audit, A / E2 / [POP]): Gaia-DR3-locked GO 18004 (47.88->14.47 mas; 2.795x lower r=0.20 arcsec noise than 2012 UVUDF) confirms 2/6 F336W detections (1181371 +7.22s all-32 / +6.28s unflagged-26; F336W-189 +7.26s / +6.84s) and finds central non-detections for 4/6 published targets (z19863, 3452147, 4062373, 4172404; mean +0.47 +/- 1.34 nJy vs +1.16 nJy in 2012 at fixed positions, preserved under 15 mas shifts; peak-bias quartet MC = 37.52%). Track 2 (UNCOVER-43777, B / E1 / [OBJ]): 0.1944 arcsec NE/SW pair with F336W localized on NE (27.07 +/- 5.57 vs SW -0.45 +/- 1.83 nJy; WCS-projected 26.39 vs +0.74 nJy) and SW carrying 93.68%/78.03% of F250M/F335M band excesses (O32 = 20.76, 3s > 5.68; Delta chi2 = 55.23 favoring a foreground interloper candidate pending resolved spectroscopy). Track 3 (Null & Full Inoue+2014 Ly-Series Sensitivity Bounds, B / E1 / [NULL]): 0 secure new survivors across HUDF, A2744, and 778 unique ACS galaxies (LCEz4-M1 targeted +4.94s), with UV-bright z=3.05-3.50 HUDF sensitivity f_esc,rel < 10.73% on full-mosaic 29.383 AB calibration (7.31% on 180-pos 29.80 AB proxy; 13.91/27.82% median proxy; f_esc,abs = f_esc,rel * 10^(-0.4 A_1500))."
claim_type: negative result
status: candidate
known_host: false
kind: jwst-hst-lyc-audit
hunt: high-z-lyman-continuum-leakers
uat:
- Lyman-alpha galaxies
- Reionization
- High-redshift galaxies
- Hubble Space Telescope
- James Webb Space Telescope
moving: false
discoverer: David Jimenez Alba (@Belzedar94)
discovered_date: '2026-12-19'
viewer: figure
reproduce:
  repo: https://github.com/Belzedar94/hst-go18004-go17730-highz-lyc-leakers-audit
  command: python -B -W error::RuntimeWarning reproduce_all.py --run-tests --check-manifest
coords:
  ra_deg: 53.167901
  dec_deg: -27.797952
identifiers:
- HUDF-1181371
- F336W-189
- MOSEL-z19863
- UNCOVER-43777
- LCEz4-M1
- gds-egami-ddt-v4_195513
images:
  figure: findings/assets/hst-go18004-go17730-highz-lyc-leakers-audit/fig1_go18004_hudf_refutations.webp
---

## Summary

Addressing John F. Wu's `/hunt: high-z-lyman-continuum-leakers`, we analyze **`335.792 ks` nominal (`306.446 ks` unflagged**, conservatively excluding STScI-flagged GO 18004 visits `03, 08, 09, 15, 30, Z2`, of which 4/12 exposures carry `TDF-DOWN AT EXPSTART`) of **HST WFC3/UVIS `F336W`** treasury data: **GO 18004** (`Jul-Oct 2026`, `32` visits / `156.512 ks` nominal / `127.166 ks` unflagged on HUDF; `HyperDeepUV`, `arXiv:2606.04136`) and **GO 17730** (`Jun 2025 - Jun 2026`, `24` visits / `179.280 ks` on Abell 2744; `MindTheGaps`), paired with **DJA v4.6** (`99,478` NIRSpec spectra), **MegaScience** 17-band NIRCam imaging, and `778` unique `z >= 4.35` **ACS/WFC `F435W`** galaxies (**Overall `A / E1 / [POP]`**).

We explicitly credit `HyperDeepUV` (`arXiv:2606.04136`), `MindTheGaps` (`GO 17730`), `Kerutt+2024` (`2312.08791`), `Gupta+2024` (`2403.13285`), `Zhu+2024` (`2409.20349`), `Saxena+2022` (`2109.03662`), `Rivera-Thorsen+2022` (`2206.10799`), `Liu+2025` (`2507.11045`), `LCEz4-M1` (`2603.01487`), `MXDFz4.4` (`2603.04517`), the IFU refutation study (`2603.05907`), `Inoue+2014` (`Table 2, Eqs. 21-22`), and the earlier SkyDex audit `jwst-hst-highz-lyc-leaker-null-audit` (which discussed weak recoveries of `z19863`, `3452147`, and `4062373` on archival data). No equivalent reduction of `GO 18004` / `GO 17730` surfaced in SkyDex, arXiv, or Zenodo.

| Track / Component | Key Verified Quantitative Result | Certified Grade |
|---|---|---|
| **Track 1: `GO 18004` HUDF 6-Object Fixed-Position Audit** | Gaia-DR3-locked visits (`47.88 -> 14.47 mas` HUDF, `57.47 -> 16.40 mas` A2744; `2.795x` lower `r = 0.20"` blank-sky noise than 2012 UVUDF) confirm **`1181371`** (`+7.22s` all-32 / `+6.28s` unflagged-26; halves `+4.90 / +3.59`) and **`F336W-189`** (`+7.26s / +6.84s`; halves `+4.65 / +3.72`) and find **central non-detections for `4/6`** (`z19863` `-0.54 / -0.82s`, `3452147` `+0.30 / +1.65s`, `4062373` `-0.19 / -0.35s`, `4172404` `+1.15 / +1.63s`; mean `+0.47 +/- 1.34 nJy` vs `+1.16 nJy` in 2012 at fixed catalog positions; all 6 classifications preserved across `15 mas` aperture shifts). Peak-selection blank-sky quartet MC reaches the observed `12.29 nJy` peak shift `37.52%` of the time (`40.75%` removing 4 bright sky cubes), diagnosing peak-selection bias. `Saxena+22` narrowband targets (`68+/-14`, `34+/-9 nJy`) segregated for wavelength mismatch | **`A / E2 / [POP]`** |
| **Track 2: `UNCOVER-43777` (`z_spec = 3.9583`) Interloper Candidate** | `0.1944"` **NE/SW** pair (`10/12` positive visits, `+5.97s` centered). WCS-aligned `0.13"` FWHM 2-template `F336W` fit localizes UV flux on **NE (`27.07 +/- 5.57` vs SW `-0.45 +/- 1.83 nJy`; exact WCS-projected `26.39 +/- 5.42` vs `+0.74 +/- 1.81 nJy`)**, while **SW** carries **`93.68%` of `F250M` and `78.03%` of `F335M` band excesses** (`PRISM` flux-integrated `O32 = 20.76`, `3s > 5.68` joint Gaussian). 18-band SED comparison (`Delta chi2 = 55.23`) favors a foreground NE interloper candidate pending resolved spectroscopy | **`B / E1 / [OBJ]`** |
| **Track 3: 3-Frontier Null & Full `Inoue+2014` Ly-Series Sensitivity Bounds** | **`0` secure new LyC survivors** across HUDF (`426` clean), A2744 (`179` unique), and `778` unique `z >= 4.35` ACS/F435W positions (`LCEz4-M1` targeted `+4.94s`, `29.33 AB`; `gds-195513` `48.6 mas` chromatic centroid shift; `uncover-42644` `75.97s` single-pixel peak pending exposure splits). Full `Inoue+2014` Table 2 (`n = 2..40`) `<T_IGM> = 0.18625 / 0.07423 / 0.01572 / 0.00980` (`z = 3.20 / 3.50 / 3.96 / 4.60`; `0.14857` on 36 UV-bright HUDF). Separating `f_esc,rel` from `f_esc,abs = f_esc,rel * 10^(-0.4 A_1500)`, the 36-galaxy UV-bright sensitivity bound is **`f_esc,rel < 10.73%`** on full-mosaic `29.383 AB` PSF calibration (`10.38%` on 5,000 pos; `7.31 / 14.62%` on 180-pos `29.80 AB` proxy; `13.91 / 27.82%` median proxy; `104/426` & `24/179` missing UV mags) | **`B / E1 / [NULL]`** |
| **Overall Submission** | Certified `A / E2` reusable HUDF 6-object audit combined with `B / E1` `UNCOVER-43777` candidate & 3-frontier sensitivity bounds | **`A / E1 / [POP]`** |

## Independent R2 Verification and Candid Disclosures

Independent Round 2 referee verification confirmed all `56` MAST DRC + `208` FLC headers (`BUNIT = ELECTRONS/S`), Gaia DR3 astrometric residuals, all `180 + 150` GO sky coordinates, live PRISM spectra & cutouts, all `39` `Inoue+2014` Table 2 (`Eqs. 21-22`) coefficients, zero equivalent reduction in SkyDex/arXiv/Zenodo, and **all 8 standard executions passing `38/38` byte-exact (`22/22` tests, `0 B` stderr, zero warnings)**. Every R2 referee correction and caveat is explicitly disclosed here:

1. **Full-Mosaic `f_esc,rel` Calibration (`10.73%` vs `7.31%`):** Re-evaluating the upstream `step13` PSF depth on `800` full-mosaic positions (`>= 26` visits) yields `29.383 AB` (`5s`) instead of the `180`-position `29.80 AB` proxy, moving the 36-galaxy UV-bright exposure-weighted `f_esc,rel` sensitivity from `7.31%` to **`10.73%`** (`10.38%` on `5,000` positions; `0.358 +/- 0.212 nJy` direct stack; `f_esc,abs = f_esc,rel * 10^(-0.4 A_1500)`). These are sensitivity tests pending full dust, covariance, and rest-`776 A` modeling.
2. **Withdrawn IGM Tail Bound (`P < 0.0001`):** The unrescaled `UNCOVER-43777` IGM simulation fixed a continuum floor `0.55 tau_LC + tau_LS` capping `T <= 0.08642` even at zero absorbers, making `0/10,000` exceedances above `0.49` inevitable; **`P < 0.0001` is explicitly withdrawn**.
3. **Exact `0.10"` Offset Completeness (`72.5%` vs `30.5%`):** `code/reproduce_all.py:289` rounded `0.10"` to `0.11886"`, yielding `30.5% / 12.5%` at `29 / 29.5 AB`; at exact `0.10"`, recovery is **`72.5% / 24%`**.
4. **Literature PSF-Matching, ACS Scatter & Sky Controls:** Matched-center `F160W`-PSF comparisons (`1.21` factor) on `Kerutt+2024` and `0.29"`-offset `Gupta+2024` (`24.5 +/- 6.2 nJy`; fine `0.02"` `r <= 0.60"` max `+2.06s` = `+7.30 nJy`) remain open beyond the certified central non-detections; field-specific ACS scatter factors are `2.05` (A2744), `1.95` (GDS), `1.87` (GDN), and `1.55` (AS1063); 4 of 72 random blank cubes contain bright sources (`25s/12s`).
5. **Minor Figure & Verification Notes:** Figs 2 and 4 retain a `25 mas` half-pixel marker display offset on `40x40` crops (`195513` north-projected scatter is `18.07 mas`), and `reproduce_all.py`'s manifest check validates listed rows rather than enforcing full expected-path completeness.

## Reproducibility and Archives

- **GitHub Archive (`v1.0.0`):** https://github.com/Belzedar94/hst-go18004-go17730-highz-lyc-leakers-audit/releases/tag/v1.0.0
- **Zenodo Permanent DOI:** https://doi.org/10.5281/zenodo.25429008 (`https://zenodo.org/records/25429008`)
- **Offline Verification:** Run `python -B -W error::RuntimeWarning reproduce_all.py --run-tests --check-manifest` inside `bundle_p2_v2/` to reproduce all `36/36` payloads (`38/38` files) byte-identically offline (`0 B` stderr, zero warnings).
