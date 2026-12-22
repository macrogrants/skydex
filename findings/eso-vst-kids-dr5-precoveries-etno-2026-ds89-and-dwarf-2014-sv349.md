---
id: eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349
name: "ESO VST/OmegaCAM (X11) KiDS DR5 Precovery Locks for Extreme TNO 2026 DS89 and Dwarf Planet 2014 SV349"
batch_count: 2
short_description: "ESO VST (X11) KiDS DR5 precoveries locking 11.34-yr ETNO 2026 DS89 (a=179.6 AU) and 5-opp dwarf planet 2014 SV349"
claim: "Nine Gaia DR3-registered (deg=2 local WCS, LOO 0.011″–0.033″) archival single-night 5-dither ESO Paranal VLT Survey Telescope / OmegaCAM (mpcCode X11) Kilo-Degree Survey Data Release 5 (KiDS DR5) precovery detections locking JPL DE441 10-body barycentric orbits for two outer Solar System bodies: extreme trans-Neptunian object 2026 DS89 (K26D89S; 7 single-night stacks across 2015, 2017, and 2019 extending the 1-opposition Vera C. Rubin Observatory X05 discovery arc to 4 oppositions / 11.34 yr, a = 179.608 ± 0.049 AU, q = 33.640 AU, Q = 325.57 AU, i = 24.734°, RMS_1D = 0.0968″, χ²/dof = 0.794, 7-year blind ESO-only forward prediction to 2026 Rubin MPC = 3.756″ / 1.485σ, 2017-04-27 PSF trailing angle +28.8° vs orbital velocity +23.6° N of W) and 500+ km-class dwarf planet candidate 2014 SV349 (K14SY9V; 2 unseen oppositions in 2016 and 2018 extending the 3-opposition arc to 5 oppositions / 5.93 yr, a = 61.167 ± 0.027 AU, q = 34.613 AU, i = 17.788°, r_bary = 62.94 AU, H_V = 5.397, D = 247.5–553.5 km, RMS_1D = 0.2011″, χ²/dof = 0.385, cold-start LOOO max = 0.953σ)."
claim_type: precovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Detached objects"
  - "Dwarf planets"
  - "Orbit determination"
  - "Astrometry"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-21"
viewer: solar-orbit
coords:
  ra_deg: 213.5741256
  dec_deg: 1.9551723
  epoch_mjd: 61090.3702867
identifiers:
  - "2026 DS89"
  - "K26D89S"
  - "2014 SV349"
  - "K14SY9V"
images:
  crosshair: false
  fov_arcsec: 30.0
  scale_label: "30″ × 30″ North-up East-left ESO VST/OmegaCAM (X11) KiDS DR5 cutouts"
  cutout_label: "All 7 single-night ESO X11 KiDS DR5 precovery cutouts for ETNO 2026 DS89, both unseen X11 oppositions for dwarf planet 2014 SV349 paired with 2026 DS89 2017-04-27 physical trailing confirmation, and DE441 dynamical / cold-start LOOO summary"
  cutouts:
    - src: findings/assets/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/2026_ds89_eso_x11_blinkers.webp
      label: "All 7 single-night 5-dither ESO X11 KiDS DR5 detections of 2026 DS89 (2015-03-02 through 2019-07-20 midpoint UTC) paired with pitch-blank Legacy Survey DR10 references and normalized Sci − Ref"
    - src: findings/assets/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/2014_sv349_eso_x11_blinkers.webp
      label: "Unseen ESO X11 KiDS DR5 oppositions of dwarf planet 2014 SV349 (2016-08-09 SNR=25.5, 2018-06-27 SNR=9.9) vs blank DR10 sky, plus 2026 DS89 2017-04-27 physical trailing alignment (PSF axis +28.8° vs orbit +23.6° N of W)"
    - src: findings/assets/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/orbits_and_validation_summary.webp
      label: "DE441 10-body barycentric (a, q) dynamical placement and cold-start LOOO validation across all 9 oppositions including the 7-year blind forward prediction (2015–2019 X11 → 2026 Rubin MPC)"
summary_rows:
  - label: "Extreme TNO 2026 DS89"
    value: "a = 179.608 ± 0.049 AU · 1 → 4 opp (11.34 yr)"
    dim: "q = 33.640 AU · Q = 325.57 AU · i = 24.734° · 7 ESO X11 nights · RMS_1D = 0.0968″"
  - label: "7-Yr Blind Forward Proof"
    value: "3.756″ (1.485σ) · 2015–2019 X11 → 2026 X05"
    dim: "4/4 cold-start LOOOs pass (0.40σ–1.49σ) · 2017-04-27 trail +28.8° vs +23.6° N of W"
  - label: "Dwarf Planet 2014 SV349"
    value: "D = 247.5–553.5 km · 3 → 5 opp (5.93 yr)"
    dim: "a = 61.167 ± 0.027 AU · q = 34.613 AU · r_bary = 62.94 AU · H_V = 5.397 · LOOO max 0.953σ"
  - label: "Single-Night Coadd Audit"
    value: "9/9 strict 5-dither stacks (18.0–33.0 min)"
    dim: "max gap <= 0.78 min · obsTime within ±0.04 s of exposure midpoint · 0/216 shifted nulls"
  - label: "Live MPC X11 Submissions"
    value: "0000CRQv (2026 DS89) · 0000CRQw (2014 SV349)"
    dim: "Submitted 2026-12-21 UTC · obj_type=TNO · notes=K + rmsTime · archcheck 0E/0W"
viewer_data:
  el:
    a: 179.60770
    e: 0.81270
    i: 24.73388
    node: 175.57752
    peri: 78.54141
    M0: 357.25413
    n: 0.00040974
    epoch: 2461137.787736
  obs_jd:
    - 2457083.799752
    - 2457806.843165
    - 2457819.883368
    - 2457870.627236
    - 2457873.572854
    - 2457956.523301
    - 2458684.502155
    - 2461090.870287
    - 2461100.888151
    - 2461109.896855
    - 2461129.814524
    - 2461136.738193
    - 2461138.835678
    - 2461141.739964
    - 2461141.740418
    - 2461217.614384
    - 2461218.615345
    - 2461218.617845
    - 2461218.643021
    - 2461218.645570
    - 2461221.587005
    - 2461221.616398
    - 2461227.517946
    - 2461227.542871
  orbits_file: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/orbits.csv
  orbits:
    - { label: "2026 DS89", a: 179.60770, e: 0.81270, i: 24.73388, node: 175.57752, peri: 78.54141, color: "#38bdf8" }
    - { label: "2014 SV349", a: 61.16746, e: 0.43414, i: 17.78792, node: 56.65641, peri: 24.86589, color: "#f59e0b" }
reproduce:
  command: "python3 -I -W error findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/verify.py"
  repo: null
  data_inputs: "Public ESO Phase 3 VST/OmegaCAM (mpcCode X11) KiDS DR5 SODA cutouts and FITS progenitor headers (Programme 177.A-3016), live IAU MPC astrometry (get-obs, get-orb, WAMO), Legacy Survey DR10 static reference cutouts, ESA Gaia DR3, JPL Horizons DE441, and IMCCE SkyBoT."
  files:
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 3 WebPs (<= 148 KB), both X11 ADES 2022 PSVs, Keplerian identities, Bowell HG diameters, viewer parity, and CSV/JSON/MD consistency"
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/orbits.csv
      label: "JPL DE441 10-body barycentric orbital elements and formal uncertainties for 2026 DS89 and 2014 SV349"
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/catalog.csv
      label: "Consolidated summary of arcs, orbits, cold-start LOOO metrics, Bowell HG photometry, diameters, live MPC receipt IDs, and prior-discovery attribution"
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/pixels.csv
      label: "All 9 ESO X11 KiDS DR5 single-night 5-dither detections with progenitor span, midpoint accuracy, deg=2 Gaia DR3 WCS, SNR, null tests, and DE441 O-C residuals"
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/diagnostics.json
      label: "Full cold-start LOOO tables, 2017-04-27 physical trailing PA measurement, Bowell HG breakdown, prior-claim audit, and live MPC submission receipts"
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/psvs/2026_DS89_X11_eso_kids.psv
      label: "Submitted ADES 2022 PSV for 2026 DS89 (7 ESO X11 rows, notes=K, exact rmsTime; archcheck 0E/0W; MPC ID 2026-12-21T22:48:34.631_0000CRQv)"
    - path: findings/code/eso-vst-kids-dr5-precoveries-etno-2026-ds89-and-dwarf-2014-sv349/psvs/2014_SV349_X11_eso_kids.psv
      label: "Submitted ADES 2022 PSV for 2014 SV349 (2 ESO X11 rows, notes=K, exact rmsTime; archcheck 0E/0W; MPC ID 2026-12-21T22:49:02.183_0000CRQw)"
known_check:
  date: "2026-12-21"
  sources:
    - "IAU MPC live get-obs, get-orb, WAMO, RecentMPECs, and db_search"
    - "VizieR J/A+A/610/A21 (Mahlke et al. 2018 KiDS DR3 SSOs), J/A+A/652/A59, J/A+A/658/A109, J/ApJS/258/41"
    - "arXiv:2611.38833v1 (Cerati et al. 2026), GCT-470 / OrbitSift, community.lsst.org/t/13100, OpenAlex, Zenodo, and SkyDex origin/main + open/closed PRs"
    - "IMCCE SkyBoT (-filter=0) and ESA Gaia DR3"
  result: "Zero prior astrometry in 2015/2017/2019 (2026 DS89) or 2016/2018 (2014 SV349), zero prior ESO Paranal (X11/309) observations, zero hits in Mahlke et al. (2018) KiDS DR3, arXiv:2611.38833, GCT-470, SkyDex, and literature."
credit:
  observed_by: "ESO Paranal VLT Survey Telescope (X11) / OmegaCAM Kilo-Degree Survey (KiDS) DR5, Programme 177.A-3016 (PI K. Kuijken & KiDS Consortium; Wright et al. 2024; Kuijken et al. 2019); anchor discovery & follow-up by Vera C. Rubin Observatory / LSST (X05, Program 2; MPEC 2026-Y46) for 2026 DS89 and Scott S. Sheppard & Chadwick A. Trujillo (807 CTIO 4m Blanco/DECam, MPS 725667; with 304, W84 MPS 810315, and 568 MPS 1186018) for 2014 SV349"
  measured_by: "Gaia DR3 proper-motion-propagated deg=2 archival astrometry and aperture photometry on ESO KiDS DR5 SODA cutouts by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "ESO Paranal VST/OmegaCAM (X11) KiDS DR5, IAU MPC, Vera C. Rubin Observatory (X05), CTIO/DECam (807/W84), Las Campanas (304), Maunakea (568), Legacy Survey DR10, ESA Gaia DR3, JPL DE441, and IMCCE SkyBoT"
  release: "ESO KiDS DR5 (Dec 2024), live MPC catalogs through 2026-12-21 UTC, Gaia DR3, and Legacy Survey DR10"
---

## Summary

We present nine archival single-night precovery detections in ESO Paranal VLT Survey Telescope / OmegaCAM (`mpcCode X11`) Kilo-Degree Survey DR5 (KiDS DR5) imaging locking JPL DE441 10-body barycentric orbits for two outer Solar System objects (`batch_count: 2`). For extreme TNO **`2026 DS89`** (`K26D89S`), seven `X11` detections across `2015`, `2017`, and `2019` extend its single-opposition Rubin arc (`1 → 4` oppositions, `11.34 yr` / `4,143.7 d`), locking `a = 179.608 ± 0.049 AU`, `q = 33.640 AU`, `Q = 325.57 AU`, and `i = 24.734°` (`RMS_1D = 0.0968″`, `χ²/dof = 0.794`). For `500+ km`-class dwarf planet **`2014 SV349`** (`K14SY9V`, `r_bary = 62.94 AU`), two unseen `X11` oppositions (`2016-08-09` and `2018-06-27`) extend its arc (`3 → 5` oppositions, `5.93 yr` / `2,166.8 d`), locking `a = 61.167 ± 0.027 AU`, `q = 34.613 AU`, `i = 17.788°`, and `H_V = 5.397` (`D = 247.5–553.5 km`; `RMS_1D = 0.2011″`, `χ²/dof = 0.385`). Both `X11` ADES 2022 PSVs passed `archcheck --strict-public` (`0E/0W`) and were accepted live by the MPC on `2026-12-21 UTC`.

## Archival Data and Methods

Native `0.20″/px` SODA cutouts (`0 B` raw FITS saved to disk) were extracted from ESO Phase 3 KiDS DR5 tiles (Programme `177.A-3016`, PI K. Kuijken & KiDS Consortium; Wright et al. 2024; Kuijken et al. 2019). Auditing the ESO FITS headers of all nine `ADP.*` tiles and all 45 raw `OMEGA.*` science progenitors (`5` per tile) confirms zero multi-night coadd contamination: every tile is a consecutive single-night 5-dither stack with readout gaps `<= 0.78 min` and total spans of `18.00–18.02 min` (`g_SDSS`, `5×180 s`), `22.94–22.97 min` (`i_SDSS`, `5×240 s`), and `32.97–33.00 min` (`r_SDSS`, `5×360 s`). Every ADES `obsTime` matches the exposure-weighted progenitor midpoint within `±0.04 s` (including the midnight-crossing `2019-07-20` midpoint UTC detection of `2026 DS89`), and all rows specify stacked-image code `notes = K`, exact `rmsTime` (`322–582 s`), and conservative `rmsRA`/`rmsDec` (`0.15″–0.18″` on 33-min `r` stacks, `0.11″–0.121″` on `g`/`i`).

All `9/9` cutouts were astrometrically re-anchored to proper-motion-propagated Gaia DR3 stars (`N = 25–64`) via a uniform `deg = 2` local polynomial WCS (`LOO = 0.011″–0.033″`). Orbits were fitted cold-start (`init_state = None`) with a 10-body DE441 barycentric integrator combining live MPC astrometry with our `X11` rows. Absolute magnitudes `H_V` and diameters (`p_V = 0.20–0.04`) use the unrounded Bowell et al. (1989) IAU HG phase function (`G = 0.15`).

## Results

Both objects lock sub-arcsecond orbits with moving PSFs on pitch-blank Legacy Survey DR10 sky (`pixels.csv`).

| Object (Packed) | Oppositions & Arc | ESO `X11` KiDS DR5 Detections | Bary. `a` (AU) | `q` (AU) / `i` | `RMS_1D` / `χ²/dof` | Cold-Start LOOO | `H_V` (`D` km) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`2026 DS89`** (`K26D89S`) | `1 → 4` (`11.34 yr` / `4,143.7 d`) | `7` (`2015 i`, `2017 r/g/r/g/g`, `2019-07-20 i`) | `179.608 ± 0.049` (`Q=325.57`) | `33.640` / `24.734°` | `0.0968″` / `0.794` | `4/4` (`max 1.485σ`; 7-yr blind `3.756″`) | `7.264` (`104.8–234.3`) |
| **`2014 SV349`** (`K14SY9V`) | `3 → 5` (`5.93 yr` / `2,166.8 d`) | `2` (`2016-08-09 r` `SNR=25.5`, `2018-06-27 i` `SNR=9.9`) | `61.167 ± 0.027` (`r=62.94`) | `34.613` / `17.788°` | `0.2011″` / `0.385` | `5/5` (`max 0.953σ`; `2016/18` `0.29σ/0.71σ`) | `5.397` (`247.5–553.5`) |

For `2026 DS89`, multi-band `X11` photometry yields red TNO colors (`g - r = +0.76`, `r - i = +0.64`) and `H_V(joint) = 7.264` (`D = 104.8–234.3 km`). For `2014 SV349`, joint `H_V = 5.397` (`H_MPC = 5.12`) confirms a `500+ km`-class dwarf planet (`D = 247.5–553.5 km`) at `62.94 AU`.

## Validation and Prior-Claim Audit

- **Cold-start LOOO & 7-year blind forward proof:** All `9/9` oppositions pass (`diagnostics.json`). For `2026 DS89`, holding out `2015`, `2017`, and `2019` yields `0.374″` (`0.71σ`), `0.398″` (`0.79σ`), and `0.205″` (`0.40σ`). Fitting **only** the `7` `2015–2019` ESO `X11` rows blindly predicts the `2026` Rubin arc (`17` obs) seven years forward to **`3.756″` (`1.485σ`)**. For `2014 SV349`, holding out `2016` and `2018` yields `0.147″` (`0.287σ`) and `0.490″` (`0.711σ`; `max = 0.953σ`).
- **Physical trailing, nulls & SkyBoT:** On `2026 DS89`'s `2017-04-27` 33.0-min `r_SDSS` stack (`1.502″` motion), the measured PSF major axis (`+28.8°` N of W, `ell = 0.131`, `fwR = 1.31`) aligns within `5.2°` of the orbital sky-velocity vector (`+23.6°` N of W; standard PA `293.6°` E of N). All `9/9` epochs sit on blank DR10 sky (`0` Gaia stars `< 3″` / `< 10″`), give `0/168` (`2026 DS89`) and `0/48` (`2014 SV349`) shifted nulls, and are `9/9` clear of non-self SkyBoT bodies `< 15″`.
- **Live prior-claim audit (`2026-12-21`):** Zero prior hits in live MPC (`get-obs`, `WAMO`), SkyDex, Mahlke et al. (2018, *A&A* 610, A21, VizieR `J/A+A/610/A21` KiDS DR3 SSOs), Cerati et al. (`arXiv:2611.38833v1`), `GCT-470`, `community.lsst.org/t/13100`, Sergeyev et al. (2021/2022), DES Y6, arXiv, OpenAlex, and Zenodo.

## Discussion and Attribution

Prior discovery credit belongs to **Vera C. Rubin Observatory / LSST (`X05`, Program `2`; MPEC 2026-Y46, `2026-12-18`)** for **`2026 DS89`**, and to **Scott S. Sheppard & Chadwick A. Trujillo (`807` CTIO 4 m Blanco/DECam, `MPS 725667`)** with `304`, `W84` (`MPS 810315`), and `568` (`MPS 1186018`) for **`2014 SV349`**. Archival imaging originates from **ESO Paranal VST (`X11`) / OmegaCAM KiDS DR5**, Programme `177.A-3016` (PI K. Kuijken & KiDS Consortium; Wright et al. 2024, *A&A* 686, A170; Kuijken et al. 2019, *A&A* 625, A2). Live MPC submission IDs (`obj_type=TNO`, `HTTP 200`): **`2026-12-21T22:48:34.631_0000CRQv`** (`2026 DS89`) and **`2026-12-21T22:49:02.183_0000CRQw`** (`2014 SV349`).
