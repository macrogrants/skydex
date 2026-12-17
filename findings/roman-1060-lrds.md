---
id: roman-1060-lrds
name: Six Compact Extreme-Red "Little Red Dot" and Obscured Quasar Candidates in NASA Roman Program 1060
short_description: Four-band 256-skycell (1.11M F213 source, ~1.2 deg²) Roman Fornax discovery of six multi-detector-verified...
claim: First Optical/NIR Discovery & Sub-Arcsecond Characterization
claim_type: new discovery
kind: little-red-dots-obscured-red-quasars
uat:
- Quasars
- Supermassive black holes
- Active galactic nuclei
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-11'
viewer: figure
images:
  figure: findings/assets/roman-1060-lrds/figure1.webp
  figure_caption: Multi-panel verification figure for ROMAN-1060-LRD1..LRD6 (AAS85018).
  survey: auto
coords:
  ra_deg: 51.045693
  dec_deg: -36.974461
identifiers:
- ROMAN-1060-LRD1..LRD6
- AAS85018
summary_rows:
- label: RNAAS / Registry
  value: AAS85018
  dim: '2026-12-11'
- label: skycells scanned
  value: '256'
- label: survey area deg2
  value: ~1.2 deg²
- label: f213 sources scanned
  value: '1111593'
- label: f158 sources scanned
  value: '2648720'
- label: candidates verified
  value: '6'
reproduce:
  files:
  - path: findings/code/roman-1060-lrds/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD (2,625 field objects)
  - Milliquas v8
  - Gaia DR4
  - Chandra CSC2 & 4XMM-DR13 (374)
  - Spitzer SEIP (slphotdr4, 5")
  - CASDA RACS Radio (15")
  result: 0 / 6
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85018 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 6
---

## Plain-language summary
First Optical/NIR Discovery & Sub-Arcsecond Characterization.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-11`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85018 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A four-band search across 256 populated Level-3/Level-4 skycells (1,111,593 F213 sources; ~1.2 deg²) in NASA Roman Space Telescope commissioning Program 1060 (Fornax; F062, F146, F158, F213; 9.5° south of Euclid Deep Field Fornax) uncovered six isolated, compact extreme-red extragalactic candidates (ROMAN-1060-LRD1 through LRD6; F213 = 21.47–23.78 AB, F158−F213 = +1.46 to +2.08 AB, β_opt = +2.49 to +4.40). All six lie 11.7′–27.9′ outside NGC 1316 (Fornax A), match or approach the 0.18″ Roman F213 PSF (r_50 = 0.178″–0.247″), and are independently verified across 6–18 dithered F213 exposures spanning 1–3 WFI detectors (Δxy = 1,900–3,832 px). The sample includes a textbook V-shaped Little Red Dot (LRD5; Legacy DR10 PSF + Roman, β_UV = −1.72, β_opt = +2.52), an extreme-red compact core flanked by two Roman-resolved flat-SED companion/host knots (LRD2; K1 + K2 at 0.352″ SW and K3 at 0.296″ NNW), three optically faint compact red sources (LRD3, LRD4, LRD6), and the first optical/NIR point-source identification and diffraction-ringed PSF morphology for the obscured AllWISE red quasar/DOG LRD1 (WISEA J032410.96-365828.2; F062−W4_AB = +10.81 mag).

| Metric | Value |
| --- | --- |
| `skycells_scanned` | 256 |
| `survey_area_deg2` | ~1.2 deg² |
| `f213_sources_scanned` | 1111593 |
| `f158_sources_scanned` | 2648720 |
| `candidates_verified` | 6 |
| `f213_range_ab` | 21.47 – 23.78 AB |
| `f158_f213_range` | +1.46 to +2.08 AB |
| `beta_opt_range` | +2.49 to +4.40 |

## Prior-Art Audit & Caveats
- **SIMBAD (2,625 field objects):** 0 / 6
- **Milliquas v8:** 0 / 6
- **Gaia DR4:** 0 / 6
- **Chandra CSC2 & 4XMM-DR13 (374):** 0 / 6

**Caveats:** Without spectroscopy, dusty z ≈ 2–5 starbursts, extreme emission-line galaxies (Hα+[O III]), or heavily reddened z ≳ 5 AGN remain viable interpretations for the three optically faint sources (LRD3, LRD4, LRD6) and V-shaped LRD5. Forced Legacy DR10 W1/W2 photometry on LRD5 is <2σ (W1 > 22.3 AB 3σ). For LRD2, sky-background and local-star PSF subtraction confirms that only the compact core K1 is extreme-red (+1.98 AB, 6.2×) while adjacent knots K2 (0.352″ SW) and K3 (0.296″ NNW) have flat SEDs. Provisional Level-4 commissioning zero-points are used.
