---
id: roman-bds124-hii
name: First Sub-Arcsecond Near-Infrared Imaging of the Obscured Scutum H II Bubble MWP2G0288010+0017290 ([BDS2003] 124) with the NASA
short_description: First 0.055"/px space-based 0.62–1.84 μm resolution of an optically invisible inner-Galaxy H II bubble, 0.49 pc...
claim: First sub-arcsecond space-based imaging (NASA Roman PID 1053, 0.055"/px, F062/F129/F184; zero prior HST/JWST data in MAST) of the obscured inner-Galaxy H II bubble MWP2G0288010+0017290 ([BDS2003] 124; d = 7.9 kpc) and sibling MWP2G0288151+0019400,...
claim_type: new discovery
kind: galactic-h-ii-bubble-dark-dust
uat:
- H II regions
- Star formation
- Interstellar dust
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-16'
viewer: figure
images:
  figure: findings/assets/roman-bds124-hii/figure1.webp
  figure_caption: Multi-panel verification figure for MWP2G0288010+0017290 / [BDS2003] 124 Scutum H II Bubble (Project Wren / AAS85305).
  survey: auto
  cutout: findings/assets/roman-bds124-hii/cutout.webp
  cutout_label: MWP2G0288010+0017290 / [BDS2003] 124 Scutum H II Bubble cutout (N up, E left)
coords:
  ra_deg: 280.8192
  dec_deg: -3.5967
identifiers:
- MWP2G0288010+0017290 / [BDS2003] 124 Scutum H II Bubble
- AAS85305
summary_rows:
- label: RNAAS / Registry
  value: AAS85305
  dim: '2026-12-16'
- label: F184 Nebular Flux (r≤42")
  value: 291.7 ± 64.7 mJy (+2.24 MJy/sr; 2.10× rim)
- label: F129 / F062 Nebular Flux
  value: 19.8 ± 11.3 mJy / 0.4 ± 1.2 mJy (3σ < 3.6)
- label: Ionizing Rate & Radio
  value: log Q₀ = 49.0 (O6 V); S₅=1.61 Jy, VLA 5...
- label: Nebular Extinction A V
  value: 15–19 mag (WC19) / 10–18 mag (CCM89)
- label: NW Dark Dust Pillar
  value: 12.8" (0.49 pc) wide; +3.92→+1.16 in 1....
reproduce:
  files:
  - path: findings/code/roman-bds124-hii/summary.json
    label: Derived measurements, metrics & prior-art audit JSON
  data_inputs: NASA Roman Space Telescope WFI Commissioning (Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/))
credit:
  observed_by: NASA Roman Space Telescope / STScI Commissioning Team
  measured_by: Wilson Ching Wai Fung (Project Wren)
  found_by: Wilson Ching Wai Fung (@wilsoncwfung)
data:
  survey: NASA Roman Space Telescope WFI Commissioning
  release: Public Commissioning S3 Archive (stpubdata.s3.amazonaws.com/roman/public/)
  usage_rules: Public non-embargoed archival data
known_check:
  date: '2026-12-16'
  sources:
  - Bica et al. (2003)
  - White et al. (2005)
  - Simpson et al. (2012) / Jayasinghe et al. (2019)
  - Urquhart et al. (2018) / Csengeri et al. (2014)
  - NASA Roman PID 1053
  result: 2MASS infrared embedded star cluster catalog entry [BDS2003] 124
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85305 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
---

## Plain-language summary
First sub-arcsecond space-based imaging (NASA Roman PID 1053, 0.055"/px, F062/F129/F184; zero prior HST/JWST data in MAST) of the obscured inner-Galaxy H II bubble MWP2G0288010+0017290 ([BDS2003] 124; d = 7.9 kpc) and sibling MWP2G0288151+0019400,....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-16`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85305 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
Using public NASA Roman Space Telescope Wide Field Instrument commissioning mosaics (PID 1053, skycell 280m03x41y56, obs 1–3 at 0.055"/px in F062, F129, and F184; zero prior HST or JWST imaging in MAST), I present the first sub-arcsecond space-based 0.62–1.84 μm study of the obscured inner-Galaxy H II bubble MWP2G0288010+0017290 (WISE G028.801+00.170; [BDS2003] 124; d = 7.9 kpc, V_LSR = 106–108 km/s) and its northwest sibling MWP2G0288151+0019400. Matched 3σ-clipped star-masked photometry reveals a luminous limb-brightened F184 (Pa-α, higher Brackett lines, and Pfund+/free-free continuum) shell emitting 291.7 ± 64.7 mJy (+2.24 MJy/sr; 2.10× rim-to-cavity contrast peaking at +3.28 MJy/sr at r = 20"–25") and F129 = 19.8 ± 11.3 mJy, versus complete optical opacity in F062 (0.4 ± 1.2 mJy; 3σ < 3.6 mJy). Combining Case-B nebular F129/F184 = 0.068 ± 0.042 (intrinsic 0.478) with optically thin radio free-free continuum (NVSS 1.645 Jy, Parkes 5 GHz 1.61 Jy, log Q_0 = 49.0 matching an O6 V star; VLA 6 cm shell sum 541.6 mJy) yields A_V ≈ 15–19 mag under Wang & Chen (2019) (10–18 mag under Cardelli et al. 1989). Along the NW rim, Roman resolves a 12.8" (0.49 pc) photoevaporated dark dust pillar protruding from AGAL028.806+00.181 (1,230–1,690 M_sun), plunging from +3.92 to +1.16 MJy/sr in 1.1" (0.04 pc). Uniform r = 0.275" forced photometry of 14,197 active-silicon stars isolates a +3.4σ overall (+5.1σ faint F184 = 19.5–22.2; +10.4σ obs 4–6-confirmed F184-only) embedded cluster excess inside r ≤ 40" against a +0.0σ Gaia DR3 foreground null control (d_med = 1.51 kpc), plus three compact, unsaturated, optically dark extreme-red Spitzer-detected YSO candidates (Y1–Y3; F129 − F184 = 4.75–7.71 mag).

| Metric | Value |
| --- | --- |
| `F184 Nebular Flux (r≤42")` | 291.7 ± 64.7 mJy (+2.24 MJy/sr; 2.10× rim) |
| `F129 / F062 Nebular Flux` | 19.8 ± 11.3 mJy / 0.4 ± 1.2 mJy (3σ < 3.6) |
| `Ionizing Rate & Radio` | log Q₀ = 49.0 (O6 V); S₅=1.61 Jy, VLA 541.6 mJy |
| `Nebular Extinction A_V` | 15–19 mag (WC19) / 10–18 mag (CCM89) |
| `NW Dark Dust Pillar` | 12.8" (0.49 pc) wide; +3.92→+1.16 in 1.1" (0.04 pc) |
| `ATLASGAL Clump Mass` | 2,700–3,700 M☉ across 3 co-moving clumps (7.9 kpc) |
| `[BDS2003] 124 Excess` | +3.4σ all · +5.1σ faint · +10.4σ F184-only (+0.0σ blue) |
| `Extreme-Red Candidates` | Y1 (+7.71), Y2 (+4.75), Y3 (+5.08); obs 4–6 Δ≤0.047" |

## Prior-Art Audit & Caveats
- **Bica et al. (2003):** 2MASS infrared embedded star cluster catalog entry [BDS2003] 124
- **White et al. (2005):** VLA 6 cm MAGPIS radio continuum resolving 3 shell arcs + UCH II 28.806+0.180
- **Simpson et al. (2012) / Jayasinghe et al. (2019):** Spitzer Milky Way Project DR1/DR2 bubble catalog (R_eff = 34.2")
- **Urquhart et al. (2018) / Csengeri et al. (2014):** ATLASGAL 870 μm cold clumps at V_LSR = 104–106 km/s, d = 7.9 kpc

**Caveats:** Observations 4–6 (v...004001–006001) exhibit a 0.5–1.3 mag commissioning throughput deficit and broader PSFs relative to observations 1–3, so all fluxes use observations 1–3 while observations 4–6 provide independent astrometric verification. Parkes 5 GHz (4.1' beam) blends emission outside r ≤ 42" whereas VLA 6 cm (541.6 mJy shell sum) spatially filters extended emission, and dust-scattered starlight may enter broadband F184; combined cavity extinction lies near A_V ≈ 11–19 mag. Diffraction spikes from a bright foreground star 5" SW of UCH II [WBH2005] 28.806+0.180 preclude diffuse photometry there, and MG028.8123+00.1611 is core-saturated in F184. Because Y1's flat [5.8]−[8.0] = −0.01, Y2's possible 5.8 μm PAH rim blend, and Y3's missing >4.5 μm bands remain degenerate with heavily reddened background AGB/giant stars (A_V ~ 35–55 mag), NIR spectroscopy is required to confirm their YSO nature.
