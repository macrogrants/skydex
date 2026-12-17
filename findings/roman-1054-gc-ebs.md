---
id: roman-1054-gc-ebs
name: Discovery of Ten Eclipsing Binaries within 18′ of Sagittarius A*, Including an X-Ray-Variable Chandra Counterpart, in NASA Roman
short_description: 7-detector (413,642-star, 5.01 hr) exposure-level Roman F146 sweep around Sgr A* uncovering ten optically...
claim: First Discovery & Chandra X-Ray Binary Counterpart Identification
claim_type: new discovery
kind: galactic-center-eclipsing-binaries-x
uat:
- Eclipsing binary stars
- Galactic center
- Variable stars
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-1054-gc-ebs/figure1.webp
  figure_caption: Multi-panel verification figure for RGC-EB01..EB10 (CXOGC 174542.2-290131) (AAS85067).
  survey: auto
coords:
  ra_deg: 266.425878
  dec_deg: -29.025552
identifiers:
- RGC-EB01..EB10 (CXOGC 174542.2-290131)
- AAS85067
summary_rows:
- label: RNAAS / Registry
  value: AAS85067
  dim: '2026-12-12'
- label: detectors scanned
  value: '7'
- label: exposures per chip
  value: 35 × 66.4 s (5×5 + 5×2 visits)
- label: stars screened
  value: '413642'
- label: median rms mag
  value: 0.0129–0.0139 mag
- label: new binaries count
  value: '10'
reproduce:
  files:
  - path: findings/code/roman-1054-gc-ebs/summary.json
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
  date: '2026-12-12'
  sources:
  - AAVSO VSX / OGLE-IV / VIVACE / Gaia DR3
  - Keck Galactic Center (Gautam+2024) & Matsunaga+
  - Chandra GC Catalogs (Muno+09, Zhu+18)
  - Raw Roman L2 Sub-Pixel Audit
  result: 0 / 10 prior variables (9/10 completely undetected in Gaia DR3; EB10 has G = 21.0)
reported_to: Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85067 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
batch_count: 10
---

## Plain-language summary
First Discovery & Chandra X-Ray Binary Counterpart Identification.

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-12`
- **Formal submission record:** Submitted to Research Notes of the AAS (RNAAS) on 2026-12-12, AAS85067 (administratively withdrawn 2026-12-17 under RNAAS one-submission-at-a-time policy; open for independent journal submission)
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).
- Cross-link note: Submitted to RNAAS on 2026-12-12 (AAS85067), the same day as `roman-1054-bulge-ir-variables` by @RUTURAJROCks; coordinate matching shows 0 exact (<=2") overlaps (at least 9/10 of our Galactic Center eclipsing binaries are distinct).

## Methods & Results
An exposure-level 1.46 μm (F146) variability sweep of 413,642 uniformly selected stars across seven Wide Field Instrument detectors surrounding Sagittarius A* in NASA Roman Space Telescope Program 1054 (CAR-910 Early GBTDS, 35 × 66.41 s exposures spanning 5.007 hr across 5×5-dither bursts + 5×2-dither visits = 10 visits; 0.0129–0.0139 mag median RMS) discovered ten previously uncataloged eclipsing binaries (RGC-EB01 through RGC-EB10; total PSF F146 = 17.26–20.23 AB, depths 0.47–0.72 mag) at 1.17′–17.84′ from Sgr A*. Every binary passes sub-pixel-registered, NaN-safe raw Level-2 pixel verification (54–965σ Out − In point sources locked within 3.6–28.6 mas) and clears AAVSO VSX, OGLE-IV, VIVACE, Gaia DR3, and Keck Galactic Center catalogs (9/10 undetected in Gaia). RGC-EB01 (1.17′ from Sgr A*, 0.69 mag detached eclipse, 0.005 mag out-of-eclipse RMS, 965σ) matches the soft, X-ray-variable Chandra Galactic Center source CXOGC 174542.2−290131 within 0.05″ (Muno+2009 Seq 2443) and 0.12″ (Zhu+2018 Seq 220; trials-corrected P_corr = 1.0 × 10⁻²), consistent with a coronally active foreground RS CVn/BY Dra binary. Combining total-PSF Roman F087/F146/F213 colors with VLT/HAWK-I GALACTICNUCLEUS and VVV DR2 photometry separates six heavily extinguished Bulge/Galactic Center systems (A_V ≈ 14–27 mag, up to A_V ≈ 27.2 mag for RGC-EB08) from four foreground/inner-disk binaries (A_V ≈ 4–13 mag).

| Metric | Value |
| --- | --- |
| `detectors_scanned` | 7 |
| `exposures_per_chip` | 35 × 66.4 s (5×5 + 5×2 visits) |
| `stars_screened` | 413642 |
| `median_rms_mag` | 0.0129–0.0139 mag |
| `new_binaries_count` | 10 |
| `sgra_separation_range` | 1.17′ – 17.84′ |
| `f146_psf_range_ab` | 17.26 – 20.23 AB |
| `eclipse_depth_range` | 0.47 – 0.72 mag |

## Prior-Art Audit & Caveats
- **AAVSO VSX / OGLE-IV / VIVACE / Gaia DR3:** 0 / 10 prior variables (9/10 completely undetected in Gaia DR3; EB10 has G = 21.0)
- **Keck Galactic Center (Gautam+2024) & Matsunaga+:** 0 / 10 (all lie in 1.17′–17.84′ Nuclear Stellar Disk / inner bulge)
- **Chandra GC Catalogs (Muno+09, Zhu+18):** RGC-EB01 matches CXOGC 174542.2−290131 at 0.048″ (Muno+09) & 0.118″ (Zhu+18, P_corr = 0.010)
- **Raw Roman L2 Sub-Pixel Audit:** 10 / 10 confirmed (54–965σ, 3.6–28.6 mas centroid locks; NaN-safe registration)

**Caveats:** Epoch-2 F087 (+1.1 hr) and F213 (+2.2 hr) observations were taken after the 5.01 hr F146 sequence, so rapid eclipsing binaries can sit at different orbital phases across bands (notably explaining RGC-EB06's and RGC-EB09's F146−F213 colors). Provisional commissioning F213 psf_flux retains a ~+0.27 mag offset relative to GALACTICNUCLEUS Ks_AB. Because a 5.01 hr baseline captures single eclipses for seven systems, orbital periods are constrained only for double-minimum candidates RGC-EB06 (P_cand = 0.287 ± 0.013 d) and RGC-EB10 (P_cand = 0.298 ± 0.007 d, both subject to P/2 and 2P single-night aliasing) and RGC-EB07 (P_orb ≥ 0.34 d from one minimum plus a second ingress). While RGC-EB01's soft X-ray spectrum (⟨E⟩ = 1.8 keV, HR0 = −0.291) and flat detached baseline favor an active RS CVn/BY Dra binary, a low-Ṁ cataclysmic variable cannot be strictly excluded without optical/NIR spectroscopy.
