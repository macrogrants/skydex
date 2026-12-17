---
id: roman-1049-cosmos-sne
name: Two Live Post-Conjunction Extragalactic Supernovae in Three-Epoch NASA Roman COSMOS Commissioning Imaging
short_description: Dither-verified three-epoch (2026 Oct 24 – Dec 08) Roman PID 1049 discovery of two off-nuclear supernovae in...
claim: First Discovery & Multi-Epoch Characterization
claim_type: new discovery
kind: extragalactic-supernovae-post
uat:
- Supernovae
- Transient sources
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-10'
viewer: figure
images:
  figure: findings/assets/roman-1049-cosmos-sne/figure1.webp
  figure_caption: Multi-panel verification figure for ROMAN-COSMOS-SN1 & SN2 (AAS84957).
  survey: auto
coords:
  ra_deg: 150.16204
  dec_deg: 2.11703
identifiers:
- ROMAN-COSMOS-SN1 & SN2
- AAS84957
summary_rows:
- label: RNAAS / Registry
  value: AAS84957
  dim: '2026-12-10'
- label: exposures scanned
  value: '864'
- label: unique f158 sources
  value: '64088'
- label: sn1 z spec
  value: '0.24719'
- label: sn1 offset kpc
  value: '12.22'
- label: sn1 delta f062
  value: +1.58 mag (14.4σ)
reproduce:
  files:
  - path: findings/code/roman-1049-cosmos-sne/summary.json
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
  date: '2026-12-10'
  sources:
  - IAU TNS (30" cone)
  - ALeRCE / ZTF (15" cone)
  - RAPID PID 1049 (Kasliwal+2026)
  - Subaru HSC-DR3 UltraDeep
  - Gaia DR3 / SIMBAD / Chandra / Milliquas
  result: 0 matches for SN1 & SN2
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-11, AAS84957 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 2
---

## Plain-language summary
First Discovery & Multi-Epoch Characterization.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-10`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-11, AAS84957 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

- Cross-link note: Independently discovered and submitted to RNAAS on `2026-12-11`, the same day as `roman-j100038p020701-transient` (`2026-12-11` by `@pmcao`), which independently reports the lead COSMOS transient; our study characterizes both COSMOS post-maximum supernovae together.

## Methods & Results
A blind dither-verified three-epoch search across 864 Level-4 commissioning catalogs (64,088 unique F158 sources) in NASA Roman Space Telescope Program 1049 (COSMOS; 2026 October 24, November 12, and December 08) uncovered two previously unreported live extragalactic supernovae that exploded during COSMOS's June–October 2026 solar conjunction. ROMAN-COSMOS-SN1 (150.16204°, +2.11703°) lies 3.05" (12.22 kpc, P_cc=0.74%) SW in the outer disk of COSMOS2015 539635 (z_spec=0.24719 hCOSMOS / 0.24726 DESI DR1; d_L=1284.5 Mpc) and fades across 23/24 dithered WFI10 exposures from F062=23.22 to 24.80 AB (+1.58 mag, 14.4σ) and F158=23.36 to 24.36 AB (+1.00 mag, 10.3σ), reddening sharply with a Type Ia-like NIR secondary-maximum shoulder. ROMAN-COSMOS-SN2 (149.75411°, +2.07581°) lies 1.98" (4.57 kpc, P_cc=0.53%) NE in the spiral arm of COSMOS2015 511280 (z_spec=0.12458 / 0.12464; d_L=602.3 Mpc) and fades across 10/10 exposures spanning two detectors (WFI06 & WFI03) from F062=23.62 to 24.48 AB (7.5σ) and F158=23.24 to 24.37 AB (8.2σ). Both are confirmed in North-up median-stacked L2 pixel differences (+8.1σ to +21.7σ), astrometrically stationary (RMS ≤ 0.023"), absent in pre-explosion Subaru HSC-DR3 UltraDeep cutouts, and >14' from RAPID's two PID 1049 transients.

| Metric | Value |
| --- | --- |
| `exposures_scanned` | 864 |
| `unique_f158_sources` | 64088 |
| `sn1_z_spec` | 0.24719 |
| `sn1_offset_kpc` | 12.22 |
| `sn1_delta_f062` | +1.58 mag (14.4σ) |
| `sn1_delta_f158` | +1.00 mag (10.3σ) |
| `sn1_l2_diff_snr` | +21.7σ / +12.0σ |
| `sn2_z_spec` | 0.12458 |

## Prior-Art Audit & Caveats
- **IAU TNS (30" cone):** 0 matches for SN1 & SN2
- **ALeRCE / ZTF (15" cone):** 0 matches for SN1 & SN2
- **RAPID PID 1049 (Kasliwal+2026):** Distinct (>14'–38' from AT2026akgk & AT2026ajoc)
- **Subaru HSC-DR3 UltraDeep:** No pre-explosion point sources (r > 25.91 / > 26.20 AB local 3σ)

**Caveats:** Photometry uses provisional Roman commissioning Level-4 zero-points anchored to 12–34 field control stars (MAD 0.011–0.042 mag; cross-chip WFI03-to-WFI06 anchoring for SN2's single covering E3 frame). Reported absolute magnitudes M_AB = m − μ are uncorrected for K-correction or host-galaxy dust. Without spectroscopy or 2027 templates, SN1's Type Ia vs. cooling CC-SN subtype and SN2's post-plateau Type II vs. faint arm-knot floor (and rare foreground CV / background SN interlopers) remain open.
