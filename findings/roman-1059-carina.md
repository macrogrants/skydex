---
id: roman-1059-carina
name: Discovery of an Uncataloged Compact Embedded Protostellar Group and First Sub-Arcsecond Near-Infrared Resolution of the Bipolar EGO
short_description: 8-band (0.62–2.13 μm, 0.11″/px) Roman sweep of 4.75M detections across 1.29 deg² of the Carina–Sagittarius...
claim: First Discovery (Compact Embedded Protostellar Group R1059-EC1) & First Sub-Arcsecond NIR Resolution (Bipolar EGO Outflow R1059-OUT1)
claim_type: new discovery
kind: embedded-protostellar-group-bipolar
uat:
- Protostars
- Star formation
- Star clusters
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/roman-1059-carina/figure1.webp
  figure_caption: Multi-panel verification figure for R1059-EC1 & R1059-OUT1 (Carina PID 1059) (AAS85096).
  survey: auto
  cutout: findings/assets/roman-1059-carina/cutout.webp
  cutout_label: R1059-EC1 & R1059-OUT1 (Carina PID 1059) cutout (N up, E left)
coords:
  ra_deg: 159.12423
  dec_deg: -58.09604
identifiers:
- R1059-EC1 & R1059-OUT1 (Carina PID 1059)
- AAS85096
summary_rows:
- label: RNAAS / Registry
  value: AAS85096
  dim: '2026-12-13'
- label: survey footprint
  value: PID 1059 (CAR 169.1, 1.29 deg², 536 sky...
- label: detections mined
  value: '4746047'
- label: ec1 point only
  value: Z_emb = +12.3σ (13 vs 0.70, p = 2.95×10...
- label: ec1 all masked
  value: Z_tot = +7.8σ (99 vs 46.1); King r_c = ...
- label: ec1 apex protostar
  value: 'R1059-EC1-P1 (SPICY 7402): F062=23.52 →...'
reproduce:
  files:
  - path: findings/code/roman-1059-carina/summary.json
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
  date: '2026-12-13'
  sources:
  - SIMBAD / Bica+2019 / Hunt+2024 / VVV / WISE
  - MAST HST / JWST Archive
  - Gaia DR3 Foreground Separation
  result: '0 prior cluster entries at R1059-EC1 (3 SPICY YSOs: 7402, 7400, 7406); Spitzer/Herschel EGO [OPG2012] J104040.5−585319 (Ohlendorf+2012) inside AGAL G286.726−00.194 (Contreras+2013) at R1059-OUT1'
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-13, AAS85096 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
---

## Plain-language summary
First Discovery (Compact Embedded Protostellar Group R1059-EC1) & First Sub-Arcsecond NIR Resolution (Bipolar EGO Outflow R1059-OUT1).

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-13`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-13, AAS85096 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A blind three-band near-infrared (F158, F184, F213) search of 4,746,047 overlapping skycell detections across 536 skycells (1.29 deg²) of the Carina–Sagittarius midplane (l = 286.33°, b = −0.05°) in NASA Roman Space Telescope commissioning Program 1059 (CAR 169.1), followed by native 0.11″/px eight-band (0.62–2.13 μm) raw Level-2 verification, blindly recovered the benchmark protocluster BYF 73 and discovered an uncataloged compact embedded protostellar group, R1059-EC1 (G285.86+0.23; 159.12423°, −58.09604°), directly behind the unrelated 1.36 kpc foreground star TYC 8609−185−1 (zero prior cluster entries in SIMBAD/Bica+2019/Hunt+2024/VVV/WISE and zero prior HST or JWST observations within 3′). Masking r < 10″ around every external 2MASS (K_s < 11.0) and Gaia DR3 (G < 14.0) bright star with 10⁵-point Monte Carlo area integration and using exclusively Level-4 psf_flux, R1059-EC1 shows Z_tot = +7.8σ (99 vs 46.1; King r_c = 7.3″ ± 2.3″ = 0.083 ± 0.026 pc, Σ₀ = 998 ± 414 arcmin⁻², χ²/dof = 6.94/6) across all masked detections, and strictly among point-like (~is_extended) sources yields Z_emb = +12.3σ optically invisible embedded stars (13 vs 0.70, Fisher p = 2.95×10⁻¹¹, A_V = 21.5 mag) and 7/40 (17.5%) K-band disk-excess YSOs vs 1.19% field (p = 1.12×10⁻⁶), anchored by apex protostar R1059-EC1-P1 (SPICY 7402 / 2MASS J10362979−5805471; F062 = 23.52 → F213 = 14.70 AB, F062 − F213 = +8.82 mag). Roman also delivers the first sub-arcsecond near-infrared resolution of Spitzer/Herschel Extended Green Object [OPG2012] J104040.5−585319 (R1059-OUT1; M_* = 8.3 M☉, M_env = 350 M☉, L_bol = 1,700 L_sun; Ohlendorf et al. 2012) inside AGAL G286.726−00.194 (zero prior HST or JWST imaging), resolving a symmetric PA = 77.2° east–west bipolar outflow cavity (5.60″ lobe-peak separation = 0.064 pc, ~16″ full span) bisected by a 3.00″ (7,050 AU) equatorial dark dust lane plunging 19.5× below the west lobe peak.

| Metric | Value |
| --- | --- |
| `survey_footprint` | PID 1059 (CAR 169.1, 1.29 deg², 536 skycells, 8 WFI bands) |
| `detections_mined` | 4746047 |
| `ec1_point_only` | Z_emb = +12.3σ (13 vs 0.70, p = 2.95×10⁻¹¹); 7/40 (17.5%) K-excess YSOs vs 1.19% field (p = 1.12×10⁻⁶); A_V = 21.5 mag |
| `ec1_all_masked` | Z_tot = +7.8σ (99 vs 46.1); King r_c = 7.3″ ± 2.3″ (0.083 pc), Σ₀ = 998 ± 414 arcmin⁻² (χ²/dof = 6.94/6) |
| `ec1_apex_protostar` | R1059-EC1-P1 (SPICY 7402): F062=23.52 → F213=14.70 AB (F062−F213 = +8.82 mag) |
| `out1_bipolar` | EGO [OPG2012] J104040.5−585319 (AGAL G286.726−00.194): PA=77.2°, 5.60″ lobe sep, 3.00″ (7,050 AU) dust lane (19.5× dip) |
| `benchmark_byf73` | BYF 73 recovered blindly: Z_tot=+7.6σ (+3.6σ pt), Z_emb=+12.8σ (+8.6σ pt), 13.4% (7.6% pt) YSOs, A_V=29.5 mag |
| `prior_space_nir` | 0 / 2 prior HST or JWST observations across R1059-EC1 and R1059-OUT1 |

## Prior-Art Audit & Caveats
- **SIMBAD / Bica+2019 / Hunt+2024 / VVV / WISE:** 0 prior cluster entries at R1059-EC1 (3 SPICY YSOs: 7402, 7400, 7406); Spitzer/Herschel EGO [OPG2012] J104040.5−585319 (Ohlendorf+2012) inside AGAL G286.726−00.194 (Contreras+2013) at R1059-OUT1
- **MAST HST / JWST Archive:** 0 HST and 0 JWST observations within 3′ of R1059-EC1 and R1059-OUT1 (first sub-arcsecond NIR imaging ever)
- **Gaia DR3 Foreground Separation:** TYC 8609−185−1 (9.2″ NE of EC1) confirmed unrelated foreground star at d = 1.36 ± 0.04 kpc (plx = 0.736 ± 0.023 mas)

**Caveats:** Physical scales adopt the Carina Nebula complex Gaia distance d = 2.35 ± 0.05 kpc (Göppl & Preibisch 2022) and scale linearly with d/2.35 kpc pending individual kinematic or spectroscopic distances. Extinction A_V adopts the Wang & Chen (2019) near-infrared power-law α = 2.07 and carries ±3 mag systematic uncertainty from intrinsic colors, disk excess, and dense-cloud α flattening. On R1059-OUT1, relative to Wang & Chen (2019) reddening from consistent intrinsic colors (−0.15, −0.13), the East lobe matches pure A_V ≈ 39 mag scattered continuum (+0.04 mag residual), while the West lobe's +0.24 mag F213 excess permits shocked H₂ 2.122 μm / Brγ / warm-dust emission (noting F184 also admits Paα) or steeper far-lobe extinction; follow-up Roman G150 grism spectroscopy is required to separate line emission from scattered continuum. External-masked counts around R1059-OUT1 show no total stellar overdensity (Z_tot = +0.0σ all, −2.3σ pt; 1/63 pt YSOs), confirming its 18 reddened point sources predominantly trace background disk stars reddened by the 350 M☉ clump.
