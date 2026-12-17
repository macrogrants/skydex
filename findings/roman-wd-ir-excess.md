---
id: roman-wd-ir-excess
name: 'NASA Roman 0.62–2.13 μm Survey of 37 Gaia White Dwarfs: MGAB-V3367 Real-Time Eclipse, a 0.26" Conjunction, and AllWISE Resolution'
short_description: First multi-program Roman WD census catches a real-time +0.84 mag eclipse ingress in MGAB-V3367, deblends a...
claim: 'First multi-program NASA Roman 0.62–2.13 μm white dwarf survey (37 WDs across 7 commissioning PIDs): catches real-time F087 primary eclipse ingress (+0.837 mag in 3.11 min, 17 JUMP_DET core pixels) and first 13-band M4V–M5V companion SED in MGAB-V3367,...'
claim_type: new discovery
kind: white-dwarfs-eclipsing-da-dm
uat:
- White dwarf stars
- Eclipsing binary stars
- Infrared excess
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-15'
viewer: figure
images:
  figure: findings/assets/roman-wd-ir-excess/figure1.webp
  figure_caption: Multi-panel verification figure for Roman Multi-Program White Dwarf Survey (37 WDs) (AAS85241).
  survey: auto
  cutout: findings/assets/roman-wd-ir-excess/cutout.webp
  cutout_label: Roman Multi-Program White Dwarf Survey (37 WDs) cutout (N up, E left)
coords:
  ra_deg: 206.518291
  dec_deg: 49.832595
identifiers:
- Roman Multi-Program White Dwarf Survey (37 WDs)
- AAS85241
summary_rows:
- label: RNAAS / Registry
  value: AAS85241
  dim: '2026-12-15'
- label: Roman Survey Scope
  value: 37 Gaia WDs (7 PIDs, 19 visits)
- label: Nominal Photosphere Scatter
  value: median −0.024, 1.48×MAD 0.112 mag
- label: MGAB-V3367 F213 Excess
  value: +0.752 mag (31.5σ; 51–55% dM flux)
- label: MGAB-V3367 Companion
  value: T ≈ 2,920–3,200 K (M4V–M5V, 0.135 R☉)
- label: MGAB-V3367 F087 Ingress
  value: +0.837 mag (−53.7%) in 3.11 min
reproduce:
  files:
  - path: findings/code/roman-wd-ir-excess/summary.json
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
  date: '2026-12-15'
  sources:
  - Gentile Fusillo et al. (2021)
  - AAVSO VSX / Bédard+2020
  - PS1 DR2 (2011.5–2012.0)
  - AllWISE (6" beam)
  result: 37 Gaia WDs (P_WD > 0.75); 0 prior Roman studies
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-15, AAS85241 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 37
---

## Plain-language summary
First multi-program NASA Roman 0.62–2.13 μm white dwarf survey (37 WDs across 7 commissioning PIDs): catches real-time F087 primary eclipse ingress (+0.837 mag in 3.11 min, 17 JUMP_DET core pixels) and first 13-band M4V–M5V companion SED in MGAB-V3367,....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-15`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-15, AAS85241 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).
- Cross-link note: Submitted to RNAAS on 2026-12-15 (AAS85241). Multi-program 37-WD Roman 0.62-2.13 um survey capturing real-time eclipse ingress in MGAB-V3367 and a 0.26" conjunction, complementing `roman-white-dwarf-infrared-excess-search` (2026-12-12) and its follow-up `j1346-ztf-eclipses`.

## Methods & Results
Auditing 19 multi-band visits across seven public NASA Roman Space Telescope commissioning programs (PIDs 1020, 1023, 1043, 1053, 1060, 1089, and 1093), I present a 0.62–2.13 μm survey of 37 Gaia white dwarfs directly verified on calibrated Level-2 (_cal.asdf) pixels. While identifying an early-commissioning F062 deficit (+0.88 to +4.00 mag) affecting seven stars in PIDs 1020/1043, 28 of 30 nominal-visit white dwarfs follow pure or mildly reddened photospheric SEDs (median −0.024 mag, 1.4826×MAD 0.112 mag). The sole intrinsic near-infrared excess is the P = 5.16 h eclipsing DA+dM binary MGAB-V3367 (WDJ134604.42+494957.29), where 13-band SDSS+Roman photometry reveals a +0.75 mag (31.5σ) F213 excess from a T ≈ 2,920–3,200 K M4V–M5V companion (R_comp ≈ 0.135 R☉) AND the final F087 exposure serendipitously caught primary eclipse ingress (ΔF087 = +0.837 mag in 3.11 min with 17 JUMP_DET ramp-discontinuity core pixels). Roman 0.11" imaging also deblends a real-time 0.26" conjunction behind 91.6 pc high-proper-motion white dwarf WDJ184201.32−033516.20 (predicted closest approach b_min = 0.145" in J2027.92, δθ ≈ 0.24–0.34 mas) and resolves every apparent AllWISE mid-infrared excess into 2.0"–4.8" background galaxies and red stars.

| Metric | Value |
| --- | --- |
| `Roman Survey Scope` | 37 Gaia WDs (7 PIDs, 19 visits) |
| `Nominal Photosphere Scatter` | median −0.024, 1.48×MAD 0.112 mag |
| `MGAB-V3367 F213 Excess` | +0.752 mag (31.5σ; 51–55% dM flux) |
| `MGAB-V3367 Companion` | T ≈ 2,920–3,200 K (M4V–M5V, 0.135 R☉) |
| `MGAB-V3367 F087 Ingress` | +0.837 mag (−53.7%) in 3.11 min |
| `Ingress JUMP_DET Core` | 17/17 pix (r ≤ 2.3 px) vs 0 in Exp 1 |
| `WDJ184201 Conjunction` | 0.26" sep (J2026.74), b_min 0.145" (J2027.92) |
| `Predicted Deflection δθ` | 0.24–0.34 mas (M = 0.39–0.55 M☉) |

## Prior-Art Audit & Caveats
- **Gentile Fusillo et al. (2021):** 37 Gaia WDs (P_WD > 0.75); 0 prior Roman studies
- **AAVSO VSX / Bédard+2020:** MGAB-V3367 EA/WD (P=5.16 h, DA 32.3 kK); 0 prior NIR/space SED
- **PS1 DR2 (2011.5–2012.0):** Resolves WDJ184201 + stationary BG star PS1 103692805049253451 (2.88" apart)
- **AllWISE (6" beam):** 5 apparent mid-IR excesses (+1.64 to +5.64 mag) — 100% resolved by Roman

**Caveats:** Blackbody two-component fits to MGAB-V3367 omit DA Balmer lines, M-dwarf molecular bands, and non-simultaneous SDSS/Roman reflection modulation (residual χ²_ν ≈ 7.8); propagating the 2018 VSX ephemeris over 14,576 cycles carries multi-minute timing uncertainty. WDJ184201's predicted 0.24–0.34 mas astrometric microlensing deflection assumes d_S ≫ d_L (reduced by ≤9% for d_S ≥ 1 kpc) over M = 0.39–0.55 M☉.
