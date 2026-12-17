---
id: roman-1020-six-tdwarfs
name: Six Uncataloged Cold Methane T5–T9 Brown Dwarfs Across All Seven Bands of NASA Roman PID 1020
short_description: Blind 2,713-skycell (4.71M-source) Roman WFI F062–F213 discovery of six L3-verified, PSF-flux-calibrated late-T...
claim: First Identification & Classification
claim_type: new discovery
kind: cold-methane-brown-dwarfs-t5-t9
uat:
- T dwarfs
- Brown dwarfs
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-11'
viewer: figure
images:
  figure: findings/assets/roman-1020-six-tdwarfs/figure1.webp
  figure_caption: Multi-panel verification figure for ROMAN-1020-T1..T6 (AAS84945).
  survey: auto
coords:
  ra_deg: 248.961009
  dec_deg: 75.164297
identifiers:
- ROMAN-1020-T1..T6
- AAS84945
summary_rows:
- label: RNAAS / Registry
  value: AAS84945
  dim: '2026-12-11'
- label: skycells scanned
  value: '2713'
- label: sources scanned
  value: '4713903'
- label: n discoveries
  value: '6'
- label: spt range
  value: T5.0 – T9.0
- label: f129 psf range ab
  value: 20.42 – 23.42 AB
reproduce:
  files:
  - path: findings/code/roman-1020-six-tdwarfs/summary.json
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
  - SIMBAD
  - UltracoolSheet v2.0.0 (3,890 UCDs)
  - Gaia DR3/DR4 + 2MASS/UKIDSS/VHS/DES
  - AllWISE / CatWISE2020
  - Literature / 2026 arXiv
  result: 0 matches within 30" for all 6
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-11, AAS84945 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 6
---

## Plain-language summary
First Identification & Classification.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-11`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-11, AAS84945 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).
- Priority & overlap note: Originally discovered and submitted to RNAAS on 2026-12-11 (AAS84945), one day prior to `roman-wfi-t-dwarf-candidates` (2026-12-12) by @pmcao; both independent searches confirm methane T-dwarf candidates in Roman PID 1020.

## Methods & Results
A blind seven-band (F062–F213) search across 2,713 populated skycells (4,713,903 F129 sources) in public NASA Roman Space Telescope Commissioning Program 1020 (CAR-168: Backgrounds) uncovered six previously unclassified, raw Level-3 pixel-verified cold methane T5–T9 brown dwarfs (ROMAN-1020-T1 through T6). All six are undetected in F062 (>26.6–28.0 AB), peak sharply in F129 (total PSF magnitudes 20.42–23.42 AB, 37–2,234σ), show deep 1.6–1.8 μm CH4+H2O troughs (F129−F184 = −0.85 to −1.55 AB), rebound in F213 (+0.45 to +1.20 AB), and match local field-star PSFs within ≤1.6σ. Empirical SpeX Prism fits rule out M/L stars (Δχ² = +41 to +471) and z=6–8 quasars (+53 to +379), placing the sample at d ≈ 58–313 pc via Dupuy & Liu (2012) Table 14. ROMAN-1020-T1 (T6, d ≈ 66 pc) is confirmed by a 16.3-yr AllWISE–CatWISE2020–Roman proper-motion trajectory (1.58" NE since 2015.4, v_tan ≈ 43 km/s) after Roman resolved a 3.80" WSW background galaxy that blended into WISE's 6.1" beam, while ROMAN-1020-T5 is a nearby T9 dwarf (T_eff ≈ 550 K, d ≈ 58 ± 19 pc) below WISE sensitivity.

| Metric | Value |
| --- | --- |
| `skycells_scanned` | 2713 |
| `sources_scanned` | 4713903 |
| `n_discoveries` | 6 |
| `spt_range` | T5.0 – T9.0 |
| `f129_psf_range_ab` | 20.42 – 23.42 AB |
| `f129_f184_range` | -0.85 to -1.55 AB |
| `f184_f213_rebound` | +0.45 to +1.20 AB |
| `dchi2_vs_ml` | +41 to +471 |

## Prior-Art Audit & Caveats
- **SIMBAD:** 0 matches within 30" for all 6
- **UltracoolSheet v2.0.0 (3,890 UCDs):** 0 matches within 120" for all 6
- **Gaia DR3/DR4 + 2MASS/UKIDSS/VHS/DES:** 0 counterparts for all 6
- **AllWISE / CatWISE2020:** T1 previously unclassified blended counterpart (2.85"/1.58" SW, W1−W2=1.55); T2–T6 undetected

**Caveats:** Spectral types (T5–T9, ±0.5–1 subtype) and Dupuy & Liu (2012) Table 14 distances (±21% for T5–T6; ±32% for T9 given Table 11 N=2 calibrator rms=0.66 mag) rely on 6-band total PSF photometry pending spectroscopy. T1's +0.47 mag F213 excess (χ²/dof=70.1/5) suggests high metallicity, low gravity, or unresolved binarity; T3's suppressed F213 at |z|≈121 pc (χ²/dof=34.4/5) suggests a low-metallicity thick-disk T6–T7 subdwarf; T6 uses psf_flux to avoid a weight=0 pixel at r=4.3–5.6 px.
