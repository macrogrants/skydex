---
id: mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156
name: "D32128 (3-Opposition 2012–2014 DECam Precovery Lock) and Gqxe1M5 + H260156 (Cross-Facility DECam + Subaru HSC 2-Opposition KBO Linkage)"
batch_count: 2
short_description: "Two MPC ITF outer Solar System locks: 3-opp DECam precovery of D32128 (a = 72.12 AU) and 1.80-yr Gqxe1M5 + H260156"
claim: "Two independently verified outer Solar System orbital locks from the IAU MPC Isolated Tracklet File (ITF) and NOIRLab Source Catalog DR2, archived openly on SkyDex without live MPC submission. (1) D32128 (3-opposition 2012–2014 precovery upgrade): upgrading the uncatalogued 2-opposition (2013–2014, 8 obs, W84 7, D. Gerdes / Dark Energy Survey) ITF object D32128 to 3 oppositions (2012+2013+2014, 7 nights, 15 obs, 2.034 yr) via 7 new 2012-11-04 DECam (W84) single-exposure r = 22.8–23.4 moving detections from Gaia-tied NOIRLab NSC DR2 (100134_2812 4 obs + 100134_6394 3 obs; 8.3″ WSW motion in 1.80 hr, dv = 0.088″/h, lin_rms = 0.059″) on pitch-blank Legacy Survey DR10 static sky (0 Gaia DR3 < 5″, SkyBoT HTTP 204). Adding the 2012 epoch shrinks sigma(a) 6.0x to a = 72.1224 ± 0.0254 AU, q = 23.2087 ± 0.0004 AU, e = 0.6782 ± 0.0001, i = 17.8937 ± 0.0001 deg, H_V = 9.28 (D = 41–93 km), 10-body DE441 RMS_1D = 0.0959″ (chi2/dof = 1.15 @ 0.10″), passing 3/3 cold-start full-opposition LOOOs (0.98s, 1.62s, 1.68s; cross-track u_min = 0.07″–0.18″) and collapsing 2015–2018 3-sigma ephemeris errors to 0.89″–5.67″; raw 2012 FITS cutout downloads from astroarchive.noirlab.edu were unreachable during verification. (2) Gqxe1M5 + H260156 (2-opposition cross-facility linkage): linking unlinked DECam (W84 !, F. Valdes, 2017, 4 obs) ITF tracklet Gqxe1M5 to unlinked Subaru HSC (T09 4, S. Urakawa / COIAS, 2019, 5 obs, 5.81 hr) ITF tracklet H260156 (2 opp, 3 nights, 9 obs, 1.80 yr) into a bound KBO orbit (a = 41.97 AU, q = 35.55 AU, e = 0.153, i = 12.807 deg, 98.3% MC bound, H_V = 7.69, D = 86–193 km, dH = 0.042 mag) with 10-body DE441 RMS_1D = 0.0676″ (chi2/dof = 1.07 @ 0.08″), 5.81-hr velocity match 0.007″/h (0.39s), cold-start cross-opp LONOs of 0.55s (0.44″) and 1.71s (1.93″), 0/200 empirical shift-null false pairings across 9,672 pairs (FAP < 1%), and an actionable 2018-03-06 ESO KiDS DR5.0 1,200 s i 3rd-opp follow-up image (ADP.2024-12-16T08:02:31.719, 3-sigma = 173.8″ x 0.69″; queued behind transient ESO SODA HTTP 502). Both locks are 100% Pure-I in live MPC WAMO with zero matches in live SkyBoT (600″), MPC Distant/Unusual/MPCORB (1,602,935 orbits), 3,032 zero-cap 1-opp 2025–2026 joint DE441 fits, GCT-509+ (GCT0307 ruled out at 0.74–0.80 deg and ~180 deg opposite sky), COIAS, and SkyDex (553 PSVs)."
claim_type: new discovery
kind: trans-neptunian-object
uat:
  - "Trans-Neptunian objects"
  - "Scattered disk objects"
  - "Orbit determination"
  - "Astrometry"
moving: true
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
affiliation: "Independent Researcher"
orcid: "0009-0007-9457-0096"
discovered_date: "2026-12-23"
viewer: solar-orbit
coords:
  ra_deg: 27.0868975
  dec_deg: -1.2774864
  epoch_mjd: 56235.109933
identifiers:
  - "D32128"
  - "Gqxe1M5"
  - "H260156"
images:
  crosshair: false
  fov_arcsec: 26.2
  scale_label: "26.2″ × 26.2″ North-up East-left Legacy Survey DR10 static-sky cutout plus DE441 orbit diagnostics"
  cutout_label: "D32128 3-opposition 2012–2014 precovery verification (LS-DR10 blank sky, 1.80-hr motion, DE441 residuals, 3/3 LOOO) and Gqxe1M5 + H260156 linkage audit (residuals, 200-shift null, KiDS DR5.0 target, ecliptic orbits)"
  cutouts:
    - src: findings/assets/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/d32128_3opp_precovery_and_orbit.webp
      label: "D32128 (W84 DECam): Legacy Survey DR10 blank static sky at both 2012-11-04 epochs (8.3″ WSW motion in 1.80 hr, 0 Gaia DR3 < 5″, SkyBoT HTTP 204), 7-detection NSC DR2 motion vs DE441 with 6.0× sigma(a) shrinkage, and 15-obs 3-opp DE441 O-C residuals with 3/3 cold-start full-opposition LOOO results"
    - src: findings/assets/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/gqxe1m5_h260156_linkage_and_orbits.webp
      label: "Gqxe1M5 + H260156 (W84 + T09, 1.80 yr): 9-obs 10-body DE441 O-C residuals (RMS_1D = 0.0676″, 5.81-hr velocity match 0.39 sigma), 200-shift empirical null audit across 9,672 pairs (0/200 matches, FAP < 1%) with GCT0307 exclusion and 2018-03-06 ESO KiDS DR5.0 target, and ecliptic orbits of both locked objects"
summary_rows:
  - label: "D32128 (3-Opp Precovery Lock)"
    value: "3 opp (2012–2014, 7n, 15 obs, 2.034 yr) · a = 72.122 ± 0.025 AU"
    dim: "7 new 2012-11-04 W84 NSC DR2 obs (r = 22.8–23.4, 8.3″/1.80h) · q = 23.209 AU · i = 17.894° · RMS_1D = 0.0959″ · 3/3 LOOO (0.98–1.68σ)"
  - label: "Gqxe1M5 + H260156 (2-Opp Linkage)"
    value: "2 opp (2017 W84 + 2019 T09, 3n, 9 obs, 1.80 yr) · a = 41.97 AU"
    dim: "q = 35.55 AU · i = 12.807° · H_V = 7.69 (86–193 km, ΔH = 0.042) · RMS_1D = 0.0676″ · 5.81h Δv = 0.007″/h (0.39σ)"
  - label: "Empirical Null & Holdouts"
    value: "D32128 3/3 LOOO 0.98–1.68σ · Gqxe1M5+H260156 0/200 shifts (FAP < 1%)"
    dim: "Gqxe1M5+H260156 cross-opp LONO 0.55σ (0.44″) & 1.71σ (1.93″) across 9,672 fitted null pairs"
  - label: "Follow-Up & Anti-Scoop"
    value: "100% Pure-I WAMO · 0 MPC/SkyBoT/GCT/SkyDex matches"
    dim: "D32128 2015–2018 3σ = 0.89″–5.67″ · Gqxe1M5+H260156 2018-03-06 ESO KiDS DR5.0 1,200 s i · SkyDex-only"
viewer_data:
  el:
    a: 72.1224
    e: 0.678204
    i: 17.8937
    node: 63.0942
    peri: 345.5966
    M0: 357.0290
    n: 0.00161024
    epoch: 2456607.120362
  obs_jd:
    - 2456235.609933
    - 2456235.611308
    - 2456235.612699
    - 2456235.614073
    - 2456235.680612
    - 2456235.683354
    - 2456235.684740
    - 2456592.633403
    - 2456604.735463
    - 2456604.736840
    - 2456619.694803
    - 2456619.696181
    - 2456931.849294
    - 2456933.836771
    - 2456978.629236
  orbits_file: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/orbits.csv
  orbits:
    - { label: "D32128 (3-Opp DECam)", a: 72.1224, e: 0.678204, i: 17.8937, node: 63.0942, peri: 345.5966, color: "#2563eb" }
    - { label: "Gqxe1M5 + H260156 (2-Opp W84+T09)", a: 41.9697, e: 0.152973, i: 12.8069, node: 308.9587, peri: 344.5495, color: "#ea580c" }
reproduce:
  command: "python3 -I -W error findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/verify.py"
  repo: null
  data_inputs: "Live IAU MPC Isolated Tracklet File (itf.txt.gz, 8,940,914 lines), MPC WAMO API, MPC Distant.txt, Unusual.txt, MPCORB.DAT.gz, get-obs, NOIRLab Source Catalog DR2 (DECam W84), Legacy Survey DR10, ESA Gaia DR3, ESO ObsCore TAP (KiDS DR5.0), JPL DE441, and IMCCE SkyBoT."
  files:
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/verify.py
      label: "Zero-dependency stdlib verifier checking pure LF, 2 WebPs (<= 148 KB), ADES 2022 PSV integrity, Keplerian identities, RMS_1D recomputation across all 24 observations, Bowell HG diameters, and frontmatter/JSON parity"
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/orbits.csv
      label: "10-body JPL DE441 barycentric orbital elements for D32128 (3-opp, 15 obs) and Gqxe1M5 + H260156 (2-opp, 9 obs)"
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/catalog.csv
      label: "Consolidated catalog summary of arcs, orbits, residuals, LOOO/LONO holdouts, empirical null statistics, follow-up targets, and attribution"
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/observations.csv
      label: "All 24 astrometric observations across D32128 (7 new 2012 W84 NSC DR2 precoveries + 8 existing 2013–2014 DES ITF obs) and Gqxe1M5 + H260156 (4 W84 + 5 T09 ITF obs) with DE441 O-C residuals"
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/itf_reference_obs80.txt
      label: "Verbatim 17 existing 80-column MPC ITF records for D32128 (8), Gqxe1M5 (4), and H260156 (5) archived read-only for provenance"
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/diagnostics.json
      label: "Structured verification ledger: 2-opp vs 3-opp D32128 comparison, 3/3 LOOO, 2015–2018 ephemerides, Gqxe1M5+H260156 velocity lock, 200-shift empirical null, KiDS DR5.0 target, and live anti-scoop audit"
    - path: findings/code/mpc-itf-tno-locks-d32128-3opp-and-gqxe1m5-h260156/psvs/D32128_2012_W84_precovery_ades2022.psv
      label: "Sanitized ADES 2022 PSV containing solely the 7 new 2012-11-04 DECam (W84) NSC DR2 precovery observations for D32128 (archcheck --strict-public 0E/0W; SkyDex-only)"
known_check:
  date: "2026-12-23"
  sources:
    - "Live MPC WAMO API (100% Pure-I across D32128, Gqxe1M5, H260156) and streamed Dec 23 2026 itf.txt.gz (8,940,914 lines)"
    - "Live IMCCE SkyBoT (600″ cone, 13/13 HTTP 200; plus 2012-11-04 D32128 HTTP 204)"
    - "Live MPC Distant.txt (10,376), Unusual.txt (43,543), streamed MPCORB.DAT.gz (1,602,935 orbits), and zero-cap joint 10-body DE441 fits across all 3,032 1-opp 2025–2026 TNOs"
    - "Live GCT-509+ catalog (509 orbits with exact topocentric 360-deg sky-ellipse checks), COIAS repositories (Mira-Ao/COIAS_TNO, dkbk/misc_coias), and SkyDex origin/main (553 PSVs, 10,832 rows, 15 open PRs)"
  result: "Zero prior claims for either lock; ssd-api.jpl.nasa.gov failed strict TLS certificate-chain verification (verify=True) during checks and was fully covered by SkyBoT (600″) plus the live MPC Distant/Unusual/MPCORB joint DE441 sweep. GCT0307 is decisively ruled out for Gqxe1M5+H260156 (0.744–0.797 deg topocentric ellipse separation, ~180 deg opposite sky, dH = 1.09 mag)."
credit:
  observed_by: "Existing MPC ITF astrometry by D. Gerdes / Dark Energy Survey (W84 7, D32128 2013–2014), F. Valdes / DECam (W84 !, Gqxe1M5 2017), and S. Urakawa / COIAS / Subaru HSC (T09 4, H260156 2019); 2012-11-04 DECam (W84) precovery exposures catalogued in NOIRLab Source Catalog DR2 (D. L. Nidever et al.)"
  measured_by: "All-sky ITF linkage search, 2012-11-04 DECam NSC DR2 precovery extraction, 10-body DE441 orbit determination, cold-start LOOO/LONO holdouts, 200-shift empirical null calibration, and live anti-scoop verification by Nikhil Vinay Sharma"
  found_by: "Nikhil Vinay Sharma (@nnnvs, ORCID 0009-0007-9457-0096, Independent Researcher)"
data:
  survey: "IAU MPC Isolated Tracklet File (W84 DECam, T09 Subaru HSC), NOIRLab Source Catalog DR2, Legacy Survey DR10, ESA Gaia DR3, ESO KiDS DR5.0 (ObsCore TAP), JPL DE441, and IMCCE SkyBoT"
  release: "Live MPC ITF and orbital catalogs through 2026-12-23 UTC, NOIRLab NSC DR2, Legacy Survey DR10, Gaia DR3, and ESO KiDS DR5.0"
---

## Summary

We report two verified outer Solar System orbital locks from the IAU Minor Planet Center Isolated Tracklet File (`ITF`) and archival `DECam` (`W84`) photometry, archived openly on SkyDex without live MPC submission: (1) a **3-opposition (`2012–2014`, `7n / 15 obs`, `2.034 yr`) precovery lock of `D32128`** (`a = 72.1224 ± 0.0254 AU`, `q = 23.2087 ± 0.0004 AU`, `e = 0.6782`, `i = 17.8937°`) adding **7 new `2012-11-04` DECam (`W84`) moving detections** from `NOIRLab NSC DR2` to the uncatalogued 2-opposition (`2013–2014`) DES ITF object; and (2) a **brand-new 2-opposition (`1.80 yr`, `3n / 9 obs`) cross-facility linkage `Gqxe1M5 + H260156`** joining unlinked DECam (`W84 !`) and Subaru HSC (`T09 4`) ITF tracklets (`a = 41.97 AU`, `q = 35.55 AU`, `i = 12.807°`, `RMS_1D = 0.0676″`, `0/200` shift-null false pairings across `9,672` pairs). Our blind streaming sweep of all `8,939,510` live Dec 2026 MPC ITF observations (`10/10` positive-control recoveries including Sedna, Eris, Farfarout, and retrograde Niku) found `0` unclaimed `>= 3`-opp pure-ITF TNOs remaining, making cross-archive precoveries and cross-facility linkages the productive frontier.

## Discovery and Astrometry

All orbital fits use an independent 10-body JPL `DE441` barycentric integrator (`Sun + 8 planets + Pluto`, `1PN` GR, topocentric station parallax; `RK4` vs `DOP853` agreement `<= 0.0001 mas`) and Bowell et al. (1989) IAU `HG` (`G = 0.15`) diameters for `p_V = 0.20–0.04`.

- **`D32128` 2012 precovery (`W84`):** Propagating the existing 2-opposition (`2013–2014`, `8` obs) DES `W84 7` ITF orbit back to `2012-11-04` (`3σ = 8.73″ × 0.44″`) and querying live `NOIRLab NSC DR2` (`nsc_dr2.meas` joined with `nsc_dr2.object`, Gaia DR2 astrometric frame) recovered **7 single-exposure `90 s r = 22.8–23.4` detections on CCD 43** across two epochs separated by `1.80 hr` (`expnums 146430–146433` at `02:38–02:44 UT`, `100134_2812`, `4` obs; `expnums 146492, 146494, 146495` at `04:20–04:26 UT`, `100134_6394`, `3` obs). The `8.3″` WSW shift (`v_obs = [-4.536, -0.811]″/h`) matches `DE441` (`[-4.580, -0.888]″/h`) to `dv = 0.088″/h` (`lin_rms = 0.059″`). **Catalog caveat:** these 7 detections come from Gaia-tied single-exposure `NSC DR2` catalog astrometry verified on pitch-blank Legacy Survey DR10 static sky (`0` Gaia DR3 stars `< 5″`, SkyBoT `HTTP 204`) because `astroarchive.noirlab.edu` raw FITS downloads were unreachable during verification.
- **`Gqxe1M5 + H260156` (`W84 + T09`):** Blind cross-facility ITF linking paired 2-night DECam (`W84 !`, `2017-03-25..26`, `4` obs, `V = 24.4`) tracklet `Gqxe1M5` with 5-exposure Subaru HSC (`T09 4`, `2019-01-11`, `5.81 hr`, `z = 23.6–23.8`) tracklet `H260156` (`ΔH = 0.042 mag`).

## Results

Both locks achieve sub-`0.10″` 1D residuals and pass strict cold-start holdouts (`observations.csv`, `orbits.csv`).

| Object (`Facilities`) | Opps / Nights / Obs (`Arc`) | `a` / `q` / `e` / `i` | `RMS_1D` (`χ²/dof`) | Velocity Lock & Holdouts | `H_V` (`D` km) & Follow-Up |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`D32128`** (`W84` 3-opp) | `3` / `7` / `15` (`2.034 yr`, `+7` new) | `72.1224 ± 0.0254 AU` / `23.2087 ± 0.0004 AU` / `0.6782` / `17.8937°` | `0.0959″` (`1.15` @ `0.10″`) | `2012` `dv = 0.088″/h`; **3/3 LOOO**: `0.98σ`, `1.62σ`, `1.68σ` (`u_min = 0.07″–0.18″`) | `9.28` (`41–93`); `2015–2018` `3σ = 0.89″–5.67″` |
| **`Gqxe1M5 + H260156`** (`W84 + T09`) | `2` / `3` / `9` (`1.80 yr`) | `41.97 AU` / `35.55 AU` / `0.153` / `12.807°` (`98.3%` bound) | `0.0676″` (`1.07` @ `0.08″`, `0.69` @ `0.10″`) | `5.81 h` `dv = 0.007″/h` (`0.39σ`); **LONO**: `0.55σ` (`0.44″`), `1.71σ` (`1.93″`) | `7.69` (`86–193`); `2018-03-06` KiDS DR5.0 `1,200 s i` |

- **`D32128` precision gain:** Locking the 2012 opposition shrinks `σ(a)` **`6.0×`** (`0.1536 -> 0.0254 AU`) and `σ(q)` `24×` (`0.0097 -> 0.0004 AU`), with `100%` bound MC clones and `2015–2018` `3σ` ephemeris corridors of `0.89″–5.67″` (`2015`: `RA 37.505°, Dec +5.901°`) for straightforward 4th-opposition pixel confirmation.
- **`Gqxe1M5 + H260156` 2-opp rigor & 3rd-opp target:** Linking `H260156` reproduces its `5.81 hr` motion to `0.007″/h` (`0.39σ`) and improves `Gqxe1M5`'s own two-night velocity consistency (`1.62σ/2.31σ -> 0.53σ/1.79σ`). **2-opp caveat:** 3rd-opposition pixel confirmation awaits extraction from the identified `2018-03-06` ESO KiDS DR5.0 `1,200 s i` tile (`ADP.2024-12-16T08:02:31.719`, `5×240 s`, `RA = 159.74774°, Dec = +0.95149°`, `3σ = 173.8″ × 0.69″`), which sat behind transient ESO SODA `HTTP 502` outages during verification.

## Validation and Prior-Claim Audit

- **Empirical false-pairing calibration:** Running `200` shifted-catalog null trials (`9,672` fitted pairs) around `Gqxe1M5 + H260156` yields **`0/200` false pairings** matching its residual, velocity, and magnitude consistency (`analytic FAP < 1%`).
- **Live anti-scoop (`2026-12-23`):** All three ITF tracklets (`D32128`, `Gqxe1M5`, `H260156`) are `100% Pure-I` in live MPC `WAMO` and intact in the live `8,940,914`-line Dec 23 ITF. Because `ssd-api.jpl.nasa.gov` failed strict TLS certificate-chain verification (`verify=True`), known-object exclusion relies on live `13/13` HTTP 200 IMCCE SkyBoT (`600″`, plus `2012-11-04` `HTTP 204`), live MPC `Distant.txt` (`10,376`), `Unusual.txt` (`43,543`), streamed `MPCORB.DAT.gz` (`1,602,935`), zero-cap joint `DE441` fits across all `3,032` 1-opp `2025–2026` TNOs (closest non-matches: `2026 DD87` at `26.40″`, unbound `e = 2.77`, and `2025 TC60` at `1,691″`), `GCT-509+` (`GCT0307` ruled out at `0.744°–0.797°` topocentric ellipse separation and `~180°` opposite sky, `ΔH = 1.09`), COIAS repositories, and SkyDex (`553` PSVs, `15` open PRs).

## Discussion and Attribution

We explicitly credit **D. Gerdes / Dark Energy Survey (`W84 7`)** for the existing 2-opposition (`2013–2014`, `8` obs, WAMO block `2019-04-29T16:48:57.001_0000D8uZ_01`) ITF tracklet `D32128`; our sole novel contribution on `D32128` is locking the 3rd opposition via 7 new `2012-11-04` DECam `NSC DR2` precoveries. We explicitly credit **F. Valdes / DECam (`W84 !`)** for `Gqxe1M5` and **S. Urakawa / COIAS / Subaru HSC (`T09 4`)** for `H260156`; our novel contribution is their `1.80-yr` linkage and `2018-03-06` KiDS DR5.0 follow-up target. Neither lock was submitted live to MPC; the 7 new `2012-11-04` `W84` precoveries are bundled as an `archcheck --strict-public` `0E/0W` ADES 2022 PSV alongside complete CSV/JSON tables and `verify.py`.
