---
id: roman-1087-kepler-companions
name: 'First NASA Roman Space Telescope High-Resolution Near-Infrared Imaging Survey of 1,265 Confirmed Kepler Exoplanet Hosts: 62'
short_description: First NASA Roman WFI F146 (0.93–2.00 μm, 0.11″/px) high-resolution imaging survey of 1,265 confirmed NASA Kepler...
claim: First NASA Roman High-Resolution NIR Survey of 1,265 Kepler Exoplanet Hosts & Six Uncataloged Multi-Exposure Companions
claim_type: new discovery
kind: exoplanet-host-close-stellar
uat:
- Binary stars
- Exoplanet systems
- Near infrared astronomy
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1087-kepler-companions/figure1.webp
  figure_caption: Multi-panel verification figure for Kepler-827, 1906, 1752, 1134, 1254 & 620 (Roman PID 1087) (AAS85123).
  survey: auto
coords:
  ra_deg: 294.965989
  dec_deg: 42.708558
identifiers:
- Kepler-827, 1906, 1752, 1134, 1254 & 620 (Roman PID 1087)
- AAS85123
summary_rows:
- label: RNAAS / Registry
  value: AAS85123
  dim: '2026-12-14'
- label: survey program
  value: 'NASA Roman PID 1087 (CAR-916.4: Kepler ...'
- label: hosts screened
  value: 1,265 confirmed Kepler hosts across 44,...
- label: ao benchmarks
  value: 65 known pairs (62 hosts); 57 Furlan+20...
- label: new companions
  value: 6 multi-exposure point-source companion...
- label: psf calibration
  value: EE(r=2.5 px) = 0.730 & FWHM = 1.38 ± 0....
reproduce:
  files:
  - path: findings/code/roman-1087-kepler-companions/summary.json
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
  date: '2026-12-14'
  sources:
  - Kepler High-Res AO/Speckle (Furlan+2017, Kraus+2016, Ziegler+2017/2018, Baranec+2016, Law+2014)
  - Gaia DR3, WDS, 2MASS, KIC, CatWISE, SIMBAD (5″)
  - Pan-STARRS DR1 (0.7″ cone)
  result: 0 detections across all 6 hosts (5 Robo-AO LP600 Nc=0; Kepler-1906 never previously imaged)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-14, AAS85123 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 11
---

## Plain-language summary
First NASA Roman High-Resolution NIR Survey of 1,265 Kepler Exoplanet Hosts & Six Uncataloged Multi-Exposure Companions.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-14`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-14, AAS85123 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A blind near-infrared high-resolution imaging survey of 1,265 confirmed NASA Kepler exoplanet host stars using NASA Roman Space Telescope Wide Field Instrument (WFI) commissioning Program 1087 (CAR-916.4 Kepler Mega Tile; F146 0.93–2.00 μm, 0.11″/px native Level-2 scale across 44,328 skycells in 29 projection cells). Screening 4,379 Level-4 visit catalogs and clustering multi-visit detections within 0.35″ yields 150 unique close sources around 141 hosts (0.18″–2.50″), blindly recovering 65 known adaptive-optics/speckle companions around 62 hosts (57 deduplicated Furlan et al. 2017 pairs across 56 hosts: 53 PA-matched with Δρ = +0.064″, MAD = 0.12″, ΔPA = −0.8°, plus 4 known 180° speckle PA-ambiguity flips). Calibrating r = 2.5 px encircled energy directly on 188 genuinely unsaturated (dq & 3 == 0), isolated field point sources (field PSF FWHM = 1.38 ± 0.07 px; EE = 0.730) and measuring aperture-integrated 5σ contrast curves anchored to unsaturated 2MASS host fluxes (ΔF146 = 6.06–7.32 mag at 1.10″–2.45″), strict multi-exposure (>=2 raw Level-2 frames) and point-source (FWHM < 2.0 px) vetting rejects single-exposure artifact Kepler-1013 (3.31 px) and extended background galaxy Kepler-375 (2.84 px, r50 = 0.41″) and confirms six uncataloged stellar companions around Kepler-827 (1.225″, ΔF146 = +3.14, M0.5V), Kepler-1906 (1.726″, +5.13, M4V, zero prior AO), Kepler-1752 (2.191″, +5.56, M6V, 2 visits 24 d apart), Kepler-1134 (2.250″, +6.75, M8.5V, 3 L2 exposures), Kepler-1254 (2.280″, +4.42, M5V, 3-planet super-Earth host with corroborating PS1 y-band excess), and Kepler-620 (2.382″, +5.77, M4.5V, 2 visits 24 d apart), collectively hosting eight confirmed exoplanets.

| Metric | Value |
| --- | --- |
| `survey_program` | NASA Roman PID 1087 (CAR-916.4: Kepler Mega Tile, F146 0.93–2.00 μm, 0.11″/px) |
| `hosts_screened` | 1,265 confirmed Kepler hosts across 44,328 skycells (29 projection cells) |
| `ao_benchmarks` | 65 known pairs (62 hosts); 57 Furlan+2017 pairs across 56 hosts (MAD 0.12″, ΔPA = −0.8°) |
| `new_companions` | 6 multi-exposure point-source companions (Kepler-827, 1906, 1752, 1134, 1254, 620; 8 planets) |
| `psf_calibration` | EE(r=2.5 px) = 0.730 & FWHM = 1.38 ± 0.07 px on 188 unsaturated (dq & 3 == 0) field stars |
| `contrast_5sig` | ΔF146 = 6.06, 6.56, and 7.32 mag at 1.10″, 1.75″, and 2.45″ (r=2.5 px aperture) |
| `detection_proof` | 2–3 raw Level-2 exposures each; 24–368σ; 3–8 mas repeatability; FWHM 1.18–1.51 px |
| `transit_impact` | Primary dilution < 1.0% (Kp) / 0.1–2.7% (F146); companion-hosted X_R,comp = 4.5–12.7× |

## Prior-Art Audit & Caveats
- **Kepler High-Res AO/Speckle (Furlan+2017, Kraus+2016, Ziegler+2017/2018, Baranec+2016, Law+2014):** 0 detections across all 6 hosts (5 Robo-AO LP600 Nc=0; Kepler-1906 never previously imaged)
- **Gaia DR3, WDS, 2MASS, KIC, CatWISE, SIMBAD (5″):** 0 companion entries across all 6 hosts
- **Pan-STARRS DR1 (0.7″ cone):** 0 multi-detection (nDet >= 2) or stack counterparts (Kepler-1254 shows faint ~2.4× y-band halo excess + single-epoch nDet=1 entry at 0.61″)

**Caveats:** Single-band F146 imaging establishes physical existence and point-source morphology (FWHM = 1.18–1.51 px matching the 1.38 ± 0.07 px field PSF across 2–3 independent raw Level-2 frames), but cannot yet distinguish gravitationally bound wide M-dwarf companions from unassociated background stars; exact local skycell Poisson chance-alignment probabilities span P_chance = 0.011–0.151 (highest for faint Kepler-1134 at F146 = 22.09 AB). Implied optical contrasts ΔKp ≈ ΔG from the updated Pecaut & Mamajek (2013) main-sequence dwarf table neglect Kp–G bandpass-edge differences and Galactic extinction at d = 0.6–2.3 kpc. Multi-color Roman imaging or future proper-motion epochs will confirm physical binarity.
