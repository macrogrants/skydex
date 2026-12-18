---
id: roman-1053-pne
name: First Sub-Arcsecond Space Imaging & Central Star Discovery in Three Obscured Galactic Planetary Nebulae
short_description: Roman PID 1053 F062/F129/F184 (Paα) resolves PN G028.9+00.2, PN G031.1−01.3, and CBSS 2 and uncovers CBSS 2's...
claim: First sub-arcsecond space imaging (F062/F129/F184 Pa-alpha) of three obscured Galactic-plane PNe with zero prior HST/JWST data; direct discovery of CBSS 2's 100 kK white-dwarf central star (P_blue=4e-6) and a strong binary/dust-excess CSPN candidate in PN...
claim_type: new discovery
kind: obscured-galactic-planetary-nebulae
uat:
- Planetary nebulae
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-15'
viewer: figure
images:
  figure: findings/assets/roman-1053-pne/figure1.webp
  figure_caption: Multi-panel verification figure for Roman PID 1053 Obscured Galactic PNe (AAS85233).
  survey: auto
  cutout: findings/assets/roman-1053-pne/cutout.webp
  cutout_label: Roman PID 1053 Obscured Galactic PNe cutout (N up, E left)
coords:
  ra_deg: 284.065408
  dec_deg: -1.566908
identifiers:
- Roman PID 1053 Obscured Galactic PNe
- AAS85233
summary_rows:
- label: RNAAS / Registry
  value: AAS85233
  dim: '2026-12-15'
- label: Roman Program
  value: PID 1053 (CAR-907)
- label: Resolved Obscured PNe
  value: 3 (0 prior HST/JWST)
- label: CBSS 2 CSPN Offset
  value: 0.09"
- label: CBSS 2 CSPN P blue
  value: 4 × 10⁻⁶
- label: CBSS 2 (F062−F129) 0
  value: −1.65 ± 0.12 mag (100 kK WD)
reproduce:
  files:
  - path: findings/code/roman-1053-pne/summary.json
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
  - MAST (HST / JWST / HLA)
  - Gaia CSPN Catalogs (CW21 / GS21)
  - MASH-I / MASH-II / Cappellaro+94
  - Radio (MAGPIS / NVSS)
  result: 0 observations for all 3 PNe (first space imaging)
reported_to: "Zenodo DOI 10.5281/zenodo.25378591; prior RNAAS submission AAS85233 (2026-12-15) administratively withdrawn 2026-12-17 under 1-at-a-time policy"
batch_count: 3
---

## Plain-language summary
First sub-arcsecond space imaging (F062/F129/F184 Pa-alpha) of three obscured Galactic-plane PNe with zero prior HST/JWST data; direct discovery of CBSS 2's 100 kK white-dwarf central star (P_blue=4e-6) and a strong binary/dust-excess CSPN candidate in PN....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-15`
- **Formal submission record:** Zenodo DOI 10.5281/zenodo.25378591; prior RNAAS submission AAS85233 (2026-12-15) administratively withdrawn 2026-12-17 under 1-at-a-time policy
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
Auditing all seven high-extinction inner-Galactic WFI pointings of NASA Roman commissioning program PID 1053 (~2.0 deg² in F062, F129, and F184 spanning Earth-opaque Paα 1.8756 μm), I present the first sub-arcsecond space imaging of three heavily obscured planetary nebulae—PN G028.9+00.2, PN G031.1−01.3, and PN G032.0−01.7 (CBSS 2)—none of which have prior HST/JWST imaging or Gaia central-star identifications. Multi-dither stacks resolve PN G028.9+00.2 (A_V ≈ 8.19 mag) into a 10.6"×10.6" limb-brightened bipolar barrel, PN G031.1−01.3 (A_V ≈ 5.19 mag) into a 3.38×-contrast elliptical torus with 5.6"×3.7" bipolar lobes (morphologically confirming MASH-II against its automated SPICY 93842 YSO tag), and CBSS 2 (A_V ≈ 3.37 mag) into a 4.3"×3.7" pinched-waist bipolar ring. Directly inside the evacuated cores, I identify CBSS 2's previously unknown 100 kK white-dwarf central star (F062 = 22.04 ± 0.05, F062−F129 = +0.38 ± 0.12, P_blue = 4×10⁻⁶, dereddened color −1.65 mag) and a strong central-star candidate in PN G031.1−01.3 (P_blue = 0.0046–0.025) showing a ~1.4 mag NIR excess consistent with a cool G/K binary companion or ~2.3 mag of internal equatorial dust.

| Metric | Value |
| --- | --- |
| `Roman Program` | PID 1053 (CAR-907) |
| `Resolved Obscured PNe` | 3 (0 prior HST/JWST) |
| `CBSS 2 CSPN Offset` | 0.09" |
| `CBSS 2 CSPN P_blue` | 4 × 10⁻⁶ |
| `CBSS 2 (F062−F129)_0` | −1.65 ± 0.12 mag (100 kK WD) |
| `PN G031.1 Cavity Contrast` | 3.38× (R_ring = 1.07") |
| `PN G031.1 CSPN Excess` | ~1.4 mag NIR (binary/dust?) |
| `PN G028.9 Extinction A_V` | 8.19 [7.87–8.60] mag |

## Prior-Art Audit & Caveats
- **MAST (HST / JWST / HLA):** 0 observations for all 3 PNe (first space imaging)
- **Gaia CSPN Catalogs (CW21 / GS21):** 0 central stars identified for all 3 PNe
- **MASH-I / MASH-II / Cappellaro+94:** Ground-based unresolved / low-res smudges only
- **Radio (MAGPIS / NVSS):** 30.43 mJy (G028.9), 11.7 mJy (G031.1), 10.7 mJy (CBSS 2)

**Caveats:** Extinction A_V is anchored to archival 1.4 GHz radio continuum assuming optically thin Case B photoionization and broad-band line ratios under Wang & Chen (2019); mild 1.4 GHz free-free self-absorption would modestly shift A_V. The central-star candidate in PN G031.1−01.3 (P_blue = 0.0046–0.025 across shell-center definitions) and the non-unique interior star in PN G028.9+00.2 (P_blue = 0.046) require follow-up NIR spectroscopy for confirmation.
