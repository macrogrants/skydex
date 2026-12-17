---
id: fashi-zoa-pps-5spirals
name: Near-Infrared Counterparts, Tully–Fisher Validation, and Extinction Tests for Five Obscured Perseus–Pisces Zone-of-Avoidance Spiral
short_description: 5 heavily obscured (|b| ≤ 1.51°, A_V = 3.6–5.9 mag) FASHI DR1 + 2MASX/unWISE spirals behind the Galactic plane
claim: First 2MASX/unWISE near-infrared counterpart identifications, 2MTF Ks-band & W50 baryonic Tully–Fisher validations, and SFD/SF11 Galactic extinction tests for five high-SNR (SNR = 57–127), massive (log M_HI = 9.52–10.16) FASHI DR1 spiral galaxies at |b| ≤...
claim_type: new discovery
kind: obscured-zoa-spiral-galaxies
uat:
- Spiral galaxies
- H I line emission
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-10'
viewer: figure
images:
  figure: findings/assets/fashi-zoa-pps-5spirals/figure1.webp
  figure_caption: Multi-panel verification figure for FASHI ZoA Perseus–Pisces 5-Spiral Sample (Project Wren / 162097).
  survey: auto
coords:
  ra_deg: 68.8959
  dec_deg: 48.219
identifiers:
- FASHI ZoA Perseus–Pisces 5-Spiral Sample
- RNAAS-162097
summary_rows:
- label: RNAAS / Registry
  value: 'RNAAS #162097'
  dim: '2026-12-10'
- label: zoa sample size
  value: 5 spirals (from 68 |b|≤2.5° HI sources)
- label: zoa gal lat
  value: 0.00° to 1.51° (ℓ = 144.6°–159.3°)
- label: zoa extinction
  value: 3.62–5.90 mag (SF11)
- label: zoa velocity range
  value: 3,788–8,356 km/s
- label: zoa distance range
  value: 53.2–118.4 Mpc
reproduce:
  files:
  - path: findings/code/fashi-zoa-pps-5spirals/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: FAST All Sky HI Survey (FASHI) + 2MASS / VHS / WISE (FASHI DR1 + 2MASS + AllWISE + Pan-STARRS1)
credit:
  observed_by: FAST FASHI Survey / 2MASS / WISE Teams
  measured_by: Wilson Ching Wai Fung (Project Wren)
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: FAST All Sky HI Survey (FASHI) + 2MASS / VHS / WISE
  release: FASHI DR1 + 2MASS + AllWISE + Pan-STARRS1
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-10'
  sources:
  - FASHI DR1 (Zhang+2024)
  - NED / SIMBAD
  - HyperLEDA / 2MRS / 2MTF
  - 2MZoA (Schröder+2019 & 2025)
  - Ramatsoku+2016 (WSRT 3C 129)
  result: Blank optical ID (OID) for all 5; blind 21-cm HI detections only
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-10, ms_id=162097
batch_count: 5
---

## Plain-language summary
First 2MASX/unWISE near-infrared counterpart identifications, 2MTF Ks-band & W50 baryonic Tully–Fisher validations, and SFD/SF11 Galactic extinction tests for five high-SNR (SNR = 57–127), massive (log M_HI = 9.52–10.16) FASHI DR1 spiral galaxies at |b| ≤....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-10`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-10, ms_id=162097
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.
- Cross-link note: Submitted to RNAAS on 2026-12-10 (ms_id=162097). Deep NIR counterpart, extinction, and Tully-Fisher validation of five obscured Zone-of-Avoidance HI spirals, complementing `fashi-zoa-465-galaxies` (2026-11-09, @Paulhb7).

## Methods & Results
Cross-matching all 68 deep Zone-of-Avoidance (|b| ≤ 2.5°), massive (W50 ≥ 220 km/s, SNR ≥ 40) blind 21-cm HI detections in FAST All Sky HI Survey DR1 against 2MASX and unWISE yields five obscured Perseus–Pisces spiral galaxies at |b| ≤ 1.51° (A_V = 3.6–5.9 mag) lacking prior redshifts in NED, HyperLEDA, 2MZoA, or Nançay/WSRT HI surveys. All five have Galactic-extinction-corrected Ks⁰ = 11.35–12.75 mag, explaining why they fell below the Ks⁰ ≤ 11.25 mag 2MZoA limit, while lying outside the 2.4° × 2.4° Ramatsoku et al. (2016) WSRT 3C 129 mosaic. Under a uniform H₀ = 70 km/s/Mpc Hubble-flow distance scale (D = 53–118 Mpc), all five lie within 0.06–0.27 dex of the Lelli et al. (2019) W50/2 baryonic Tully–Fisher relation; [1], [3], and [5] match the Masters et al. (2014) 2MTF Ks relation within 0.23–0.42 mag, while near-IR color excesses track Schlafly & Finkbeiner (2011) at A_V = 3.6–4.2 mag and highlight localized molecular-cloud excess reddening (1.19× SF11) plus high-extinction isophotal dimming in [2] 2MASX J03294764+5432530 (A_V = 5.90 mag).

| Metric | Value |
| --- | --- |
| `zoa_sample_size` | 5 spirals (from 68 |b|≤2.5° HI sources) |
| `zoa_gal_lat` | 0.00° to 1.51° (ℓ = 144.6°–159.3°) |
| `zoa_extinction` | 3.62–5.90 mag (SF11) |
| `zoa_velocity_range` | 3,788–8,356 km/s |
| `zoa_distance_range` | 53.2–118.4 Mpc |
| `zoa_w50_range` | 221–312 km/s (SNR 57–127) |
| `zoa_logmhi_range` | 9.52–10.16 |
| `zoa_ks0_range` | 11.35–12.75 mag (> 11.25 2MZoA cut) |

## Prior-Art Audit & Caveats
- **FASHI DR1 (Zhang+2024):** Blank optical ID (OID) for all 5; blind 21-cm HI detections only
- **NED / SIMBAD:** All 5 resolve as unreferenced WISEA galaxies with zero redshifts
- **HyperLEDA / 2MRS / 2MTF:** Zero prior entries or redshifts for all 5
- **2MZoA (Schröder+2019 & 2025):** Zero matches — all 5 fainter than Ks⁰ ≤ 11.25 mag 2MZoA cutoff

**Caveats:** Two additional distant candidates (FASHI 20230030067 at 16,804 km/s and FASHI 20230013949 at 22,089 km/s) were excluded as unconfirmed 4–6σ bright TF outliers likely reflecting foreground galaxies aligned with dust-hidden background HI in FAST's 2.9′ beam. For [4] FASHI 20230027568, a fainter 2MASX galaxy (Ks = 13.88, 37″ away) also sits in the beam, and inclination spread across 2MASX/unWISE (47°–59°) dominates the Ks TF distance error. A-priori 35″ Poisson false-match probabilities (0.0005–0.0043) bound 2MASX interlopers only and do not exclude dust-hidden non-2MASX HI sources.
