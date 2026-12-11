# Catalogue & Archival Novelty Checks for DECam COSMOS KBO1 (CKB1301)

All catalogue checks below were performed on **2026-12-11 UTC** around the candidate's Gaia-DR3-anchored astrometric trajectory across 2013-02-10 to 2013-02-13 UTC (`RA = 150.04348° -> 149.97512°`, `Dec = +2.02534° -> +2.05696°`; midpoint anchor `RA = 149.99920°`, `Dec = +2.04576°` at `2013-02-12 05:51:52 UTC`, `JD 2456335.74435`, sky-plane rate `(-3.270, +1.507)"/hr`).

No candidate astrometry was submitted to any external reporting service. All checks below are read-only catalogue queries or offline local database comparisons.

## Summary Table

| # | Catalogue / Service | Scope & Parameters | Positive Control | Matches | Nearest Known Object |
|---|---|---|---|---|---|
| 1 | **MPC MPChecker** (`checkmp.cgi`) | `W84`, `2013-02-12.24 UT`, `20'` radius, `V <= 30.0`, `1,593,724` objects checked (also checked all 4 nights `15'-20'`) | Returned 27 known MBAs & Trojans including DECam 2013 discoveries `2013 CP266` (`V=22.8`) and `2013 CH268` (`V=23.4`) | **0** slow/outer-SS | `2011 UV108` (MBA, `2.5'` away, rate `-36"/h`) |
| 2 | **IMCCE SkyBoT** (`conesearch.php`) | `W84`, `JD 2456335.744353`, `15'` radius (`-rd=0.25`, `-filter=0`) | Returned 17 known MBAs & Trojans down to `V=24.8` (`2025 OS525`) | **0** slow/outer-SS | `2011 UV108` (`152.3"` away, rate `-36.45"/h`) |
| 3 | **NASA/JPL `sb_ident.api` + Horizons** | `W84`, `2013-02-12 05:51:52 UT`, `±2° × ±2°` box, `sb-class=TNO,CEN`, `vmag-lim=35`, two-pass | Returned 14 outer Solar System bodies (`V=22.8–32.6`) | **0** | `2015 FB562` at `3983.6"` (`38.6×` its Horizons 3σ ellipse); 3 bodies without published ellipses (`2026 EN139`, `2026 EP138`, `2026 GG24`) excluded at `9,754"–61,164"` via N-body trajectory checks |
| 4 | **MPC `Distant.txt`** (offline) | All `9,551` cataloged TNOs, Centaurs, and SDOs propagated to `2013-02-12.24 UT` | Verified known outer-SS positions across COSMOS | **0** | `2026 EX126` at `60.7'` |
| 5 | **MPC `CometEls.txt`** (offline) | All `983` cataloged comets propagated to `2013-02-12.24 UT` | — | **0** | `78P/Gehrels` at `196.5'` |
| 6 | **MPC Isolated Tracklet File (`itf.txt.gz`)** | Full official ITF downloaded `2026-12-11` (`sha256: e7ec6b356dbb367d2928780950c0451283aa9c7c6a3f332620103f6bd3e5a3e2`, `8,960,910` lines); all `2,758` optical positions on `2013-02-10..13 UT` plus all COSMOS Jan–Apr 2013 slow tracklets (`<10"/h`) | Recovered 6 fast `W84` MBAs from the exact `2013-02-11..13` COSMOS frames (`V=22.5–23.6`, starting `7.8'` away) | **0** | `t6f62eb` at `483.34"` (`8.1'`) |
| 7 | **MPC `obs_sbn` (LIneA replica)** — Same-Night Duplicate Check | `W84`, `2013-02-10` to `2013-02-13` inclusive (`531` public rows, `454` designated); `±60 s`, `10"` radius | 20 of 21 candidate exposure timestamps had concurrent `W84` public observations | **0** | `2013 CP266` (`trksub=tf9e3f1`) at `315.19"` on `2013-02-10 05:34:43` |
| 8 | **MPC `obs_sbn` (LIneA replica)** — Seasonal Linkage Check | All stations, `2013-01-15` to `2013-03-16 UT`, `RA ∈ [148°, 152°]`, `Dec ∈ [0°, +4°]` (`27,829` rows) tested against `594` bound trial orbits (`Δ ∈ [31.75, 48.0] AU`) | — | **0** | `(505357) 2013 DN12` (`I41`) at `58.22"` on `2013-03-13` (unrelated MBA) |
| 9 | **ESA Gaia DR3 TAP** (`gaiadr3.gaia_source`) | Static-star veto around all 4 nights' sky positions | Field calibration query returned `495` Gaia DR3 stars within `0.25°` (`16.5 <= G <= 20.8`) | **0** within `21.5"` | Static star (`G=19.97`) at `21.58"` |
| 10 | **Skydex Existing Entries** | All `24` existing `solar-orbit` entries propagated to `2013-02-12.24 UT`, plus `gct-archive-407-tnos` batch list | Verified `KBO0001` identifier collision with unrelated `decam-deep-kbo0001` and renamed tracklet to `CKB1301` | **0** | `82347d3c` at `3.79°` |

## Reproducible Query Details

### 1. IMCCE SkyBoT Query
```text
https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2456335.744353&-ra=149.99920&-dec=2.04576&-rd=0.25&-observer=W84&-filter=0&-mime=text&-output=all
```
Returned 17 known Solar System bodies (all Main-Belt Asteroids or Jupiter Trojans with sky rates `19"–38"/hr`); closest was `2011 UV108` at `152.34"` (`-36.45, +4.56 "/hr`).

### 2. MPC MPChecker Query
- Endpoint: `https://www.minorplanetcenter.net/cgi-bin/checkmp.cgi`
- Parameters: `date = 2013-02-12.24 UT`, `station = W84`, `center = 10 00 00 +02 02 45.0`, `radius = 20'`, `V_lim = 30.0`.
- Checked `1,593,724` objects; returned 27 known MBAs/Trojans (`V = 19.3–24.7`), zero slow outer-Solar-System objects.

### 3. NASA/JPL Small-Body Identification API (`sb_ident.api`) & Horizons 3σ Verification
```text
https://ssd-api.jpl.nasa.gov/sb_ident.api?mpc-code=W84&obs-time=2013-02-12_05:51:52&fov-ra-center=09-59-59.81&fov-dec-center=02-02-44.72&fov-ra-hwidth=2&fov-dec-hwidth=2&sb-class=TNO,CEN&vmag-lim=35&mag-required=false&two-pass=true&suppress-first-pass=true
```
- Note: An initial single-pass query timed out at 25 s; the two-pass `TNO,CEN` query completed cleanly on 2026-12-11 and returned 14 objects (`2015 DX249`, `2015 FA559`, `2015 FB562`, `2015 FC562`, `2015 FE562`, `2016 ES367`, `2016 EF391`, `2017 BK235`, `2017 DV159`, `2024 PE10`, `2025 NY8`, `2026 EP138`, `2026 EN139`, `2026 GG24`).
- All 11 objects with published Horizons ephemeris uncertainty ellipses lay `5.56×` (`2025 NY8`) to `104,958×` (`2024 PE10`) outside their 3σ uncertainty ellipses (`>= 3,984"` away).
- The 3 objects without published Horizons ellipses (`2026 EN139`, `2026 EP138`, `2026 GG24`) were tested directly against 2013-fitted Solar System N-body trajectories and missed by `9,754"–61,164"`.

### 4. MPC Isolated Tracklet File (`itf.txt.gz`)
- Source: `https://minorplanetcenter.net/iau/ITF/itf.txt.gz` (downloaded `2026-12-11`, SHA-256 `e7ec6b356dbb367d2928780950c0451283aa9c7c6a3f332620103f6bd3e5a3e2`, `8,960,910` lines).
- Compared all `2,758` optical ITF positions on `2013-02-10` to `2013-02-13 UT` across all observatory codes against the 4-night linear track: `0` matches within `15"` (nearest `t6f62eb` at `483.34"`).

### 5. ESA Gaia DR3 Static-Star Veto
```sql
SELECT TOP 500 source_id, ra, dec, pmra, pmdec, phot_g_mean_mag
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 150.0000, 2.0450, 0.250))
```
- Zero Gaia DR3 sources fall within `21.5"` of any of the 21 measured sky positions across all four nights (`nearest = 21.58"`).

## Scope Limitations

Catalogue checks establish that `CKB1301` is not matched in the public MPC orbit catalog, public `obs_sbn` observation replica, MPC ITF, SkyBoT, or JPL Small-Body Database as of **2026-12-11**. They cannot rule out private/embargoed survey queues or unsubmitted archival detections held by other teams. Formal novelty and discovery attribution require review by the IAU Minor Planet Center.
