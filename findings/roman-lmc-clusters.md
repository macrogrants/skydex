---
id: roman-lmc-clusters
name: Homogeneous 0.62–2.13 μm Roman WFI Photometry, Structure, and 2D Differential Dust Reddening of Star Clusters in the LMC Bar
short_description: Six resolved LMC bar clusters (~10 Myr–13 Gyr) in one 0.28 deg² Roman PID 1041 pointing, multi-band EFF profiles...
claim: 'First homogeneous 0.62–2.13 μm Roman WFI census of six LMC bar star clusters spanning ~10 Myr to ~13 Gyr in one 0.28 deg² pointing, resolving NGC 1916''s tighter F213/F062 EFF wings (r_c = 1.47"–2.12") and mapping localized 14.1σ (Pass 2: 11.8σ) SW–NE...'
claim_type: new discovery
kind: extragalactic-resolved-star-clusters
uat:
- Star clusters
- Large Magellanic Cloud
- Interstellar reddening
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-16'
viewer: figure
images:
  figure: findings/assets/roman-lmc-clusters/figure1.webp
  figure_caption: Multi-panel verification figure for LMC Bar Star Clusters (NGC 1916 / NGC 1928) (Project Wren / AAS85340).
  survey: auto
  cutout: findings/assets/roman-lmc-clusters/cutout.webp
  cutout_label: LMC Bar Star Clusters (NGC 1916 / NGC 1928) cutout (N up, E left)
coords:
  ra_deg: 79.6562
  dec_deg: -69.4072
identifiers:
- LMC Bar Star Clusters (NGC 1916 / NGC 1928)
- AAS85340
summary_rows:
- label: RNAAS / Registry
  value: AAS85340
  dim: '2026-12-16'
- label: NGC 1916 Overdensity (r≤18")
  value: +40.2σ (622 vs 129.8)
- label: NGC 1916 SW−NE Reddening (P1
  value: +0.379 ± 0.027 mag (14.1σ)
- label: NGC 1916 SW−NE Reddening (P2
  value: +0.363 ± 0.031 mag (11.8σ)
- label: Inferred ΔA V (WC19 Bandpass
  value: 0.51 ± 0.04 mag (slope 3.68/4.86 vs 4.26)
- label: NGC 1928 Null Control (P1/P2
  value: +0.041 (1.8σ) / +0.018 mag (0.9σ)
reproduce:
  files:
  - path: findings/code/roman-lmc-clusters/summary.json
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
  - Bica et al. (2008)
  - Olsen et al. (1998)
  - Mackey & Gilmore (2003, 2004)
  - Wagner-Kaiser et al. (2018)
  result: Optical LMC cluster catalog listing 114 entries overlapping the 18 PID 1041 WFI detector bounding boxes.
reported_to: Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85340 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
batch_count: 20
---

## Plain-language summary
First homogeneous 0.62–2.13 μm Roman WFI census of six LMC bar star clusters spanning ~10 Myr to ~13 Gyr in one 0.28 deg² pointing, resolving NGC 1916's tighter F213/F062 EFF wings (r_c = 1.47"–2.12") and mapping localized 14.1σ (Pass 2: 11.8σ) SW–NE....

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-16`
- **Formal submission record:** Research Notes of the AAS (RNAAS), submitted 2026-12-16, AAS85340 (administratively withdrawn 2026-12-16 under RNAAS 1-at-a-time queue rule; queued for sequential resubmission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`), Project Wren.

## Methods & Results
Using a single 0.28 deg² NASA Roman Space Telescope commissioning pointing toward the Large Magellanic Cloud bar (PID 1041; F062, F146, F213; 66.41 s exposures), I present homogeneous 0.62–2.13 μm photometry, Elson–Fall–Freeman structural profiles, and 2D dust extinction mapping across six verified clusters spanning ~10 Myr to ~13 Gyr: young H II cluster SL 371 (+4.8σ diffuse F062 Hα emission, 3.0× bluer than bar continuum), young red-supergiant cluster NGC 1922 (B/R = 2.81), intermediate clusters NGC 1926 (B/R = 3.70, ruling out cataloged neighbor LOGLE 375 at +0.1σ) and SL 385 (B/R = 1.09), and ancient globular clusters NGC 1928 (B/R = 0.47, uniform reddening control) and NGC 1916 (B/R = 0.05, +40.2σ). Excluding core saturation (r < 2.0"), NGC 1916's F213 (r_c = 1.47 ± 0.62", γ = 1.85) and F062 (2.12 ± 0.41", γ = 2.04) wings agree within 0.9σ and resolve a tighter core than HST/WFPC2's crowding-limited optical fit (3.35"). Strictly unsaturated giants (n = 361 Pass 1; 349 Pass 2) map a localized 5–7 pc foreground bar dust filament across NGC 1916's SW face with Δ(F062 − F213) = +0.379 ± 0.027 mag (14.1σ, ΔA_V = 0.51 ± 0.04 mag; Pass 2 11.8σ) and two-color slope 3.68/4.86 straddling Wang & Chen's 4.26 prediction, while NGC 1928 and NGC 1916's local field show zero SW–NE gradient.

| Metric | Value |
| --- | --- |
| `NGC 1916 Overdensity (r≤18")` | +40.2σ (622 vs 129.8) |
| `NGC 1916 SW−NE Reddening (P1)` | +0.379 ± 0.027 mag (14.1σ) |
| `NGC 1916 SW−NE Reddening (P2)` | +0.363 ± 0.031 mag (11.8σ) |
| `Inferred ΔA_V (WC19 Bandpass)` | 0.51 ± 0.04 mag (slope 3.68/4.86 vs 4.26) |
| `NGC 1928 Null Control (P1/P2)` | +0.041 (1.8σ) / +0.018 mag (0.9σ) |
| `NGC 1916 EFF r_c (F213 / F062)` | 1.47±0.62" (0.35 pc) / 2.12±0.41" (0.51 pc) |
| `NGC 1926 EFF r_c (F062)` | 6.80 ± 0.71" (1.63 ± 0.17 pc) |
| `B/R Age Sequence` | 3.70 (1926) · 2.81 (1922) · 1.09 (SL385) · 0.47 (1928) · 0.05 (1916) |

## Prior-Art Audit & Caveats
- **Bica et al. (2008):** Optical LMC cluster catalog listing 114 entries overlapping the 18 PID 1041 WFI detector bounding boxes.
- **Olsen et al. (1998):** HST/WFPC2 optical CMDs identifying severe differential reddening across NGC 1916.
- **Mackey & Gilmore (2003, 2004):** HST/WFPC2 crowding-limited optical profile of NGC 1916 (r_c=3.35", γ=2.70) and low-extinction NGC 1928 ACS photometry (E(V-I)=0.08).
- **Wagner-Kaiser et al. (2018):** Ancient LMC globular-cluster age synchronization using optical HST photometry.

**Caveats:** Point-source saturation in 66.41 s commissioning ramps begins near F062 ≈ 17.35, F146 ≈ 17.95, and F213 ≈ 15.75 AB mag; NGC 1916's inner r < 2.0" is excluded from EFF fits (with 68 F213 / 109 F062 ramp-recovered SATURATED-flagged pixels in 2"–3"), and all differential reddening measurements enforce strict unsaturation cuts (F062 ≥ 18.0, F146 ≥ 18.4, F213 ≥ 16.5). NGC 1916's 45"–80" local field has zero SW–NE gradient (0.6σ) but exhibits an orthogonal, 3.6× smaller +0.106 ± 0.028 mag (3.9σ) SE dust patch. Lower-mass NGC 1928's integrated EFF core (5.1"–5.6") is broadened by stochastic giant light at 0.11"/px.
