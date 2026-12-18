---
id: roman-1062-strong-lenses
name: Four Uncataloged Galaxy- and Group-Scale Strong Gravitational Lens Candidates in NASA Roman Commissioning Program 1062 (Euclid Deep
short_description: Blind 6-band NASA Roman WFI (F062–F184, 0.11″/px native, 0.055″/px drizzled) strong-lensing search across all...
claim: Four Uncataloged Galaxy- and Group-Scale Strong Gravitational Lens Candidates in Roman PID 1062 (EDF-S)
claim_type: new discovery
kind: strong-gravitational-lenses-einstein
uat:
- Strong gravitational lensing
- Gravitational lensing
- Galaxy clusters
moving: false
discoverer: Wilson Ching Wai Fung (@wilsoncwfung)
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/roman-1062-strong-lenses/figure1.webp
  figure_caption: Multi-panel verification figure for R1062-SL1..SL4 (Roman PID 1062 Strong Lenses) (AAS85131).
  survey: auto
coords:
  ra_deg: 59.315085
  dec_deg: -49.306517
identifiers:
- R1062-SL1..SL4 (Roman PID 1062 Strong Lenses)
- AAS85131
summary_rows:
- label: RNAAS / Registry
  value: AAS85131
  dim: '2026-12-14'
- label: survey program
  value: NASA Roman PID 1062 (Euclid Deep Field ...
- label: deflectors screened
  value: 15,584 red early-type galaxies -> 51 cl...
- label: new lenses
  value: '4 uncataloged candidates: 2 Grade A (SL...'
- label: deflector photoz
  value: z_d = 0.58–0.86 (2-param CWW_E / EAZY s...
- label: einstein radii
  value: θ_E = 1.25″–2.31″ (R_E = 9.5–17.5 kpc; ...
reproduce:
  files:
  - path: findings/code/roman-1062-strong-lenses/summary.json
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
  - Euclid Q1 Strong Lensing Discovery Engine (Zenodo 15025832; 2,584 entries, 32 in PID 1062)
  - VizieR Strong-Lens Catalogs (10″), SIMBAD & NED
  result: 0 matches across all 51 candidates (min sep 18.7″; SL1–SL4 nearest 99.6″–412.3″)
reported_to: "Submitted to New Astronomy (Elsevier, 2026-12-18); Zenodo DOI 10.5281/zenodo.25378601; prior RNAAS submission AAS85131 (2026-12-14) administratively withdrawn 2026-12-17 under 1-at-a-time policy"
batch_count: 4
hunt: strong-lenses-roman
---

## Plain-language summary
Four Uncataloged Galaxy- and Group-Scale Strong Gravitational Lens Candidates in Roman PID 1062 (EDF-S).

## Submission & Priority Record
- **Original discovery & submission date:** `2026-12-14`
- **Formal submission record:** Submitted to New Astronomy (Elsevier, 2026-12-18); Zenodo DOI 10.5281/zenodo.25378601; prior RNAAS submission AAS85131 (2026-12-14) administratively withdrawn 2026-12-17 under 1-at-a-time policy
- **Author:** Wilson Ching Wai Fung (ORCID `0009-0008-2810-6612`, `@wilsoncwfung`).

## Methods & Results
A blind six-band near-infrared strong gravitational lens search across all 351 multi-band Level-3 skycells (~1.0 deg²; F062, F087, F106, F129, F158, F184) of NASA Roman Space Telescope commissioning Program 1062 in the Euclid Deep Field South (EDF-S). Screening 15,584 red early-type deflectors and tightening to 51 clean luminous red candidates, cross-matching against all 2,584 Euclid Q1 Strong Lensing Discovery Engine entries (Zenodo 15025832; 32 inside PID 1062), VizieR strong-lens catalogs, SIMBAD, and NED (top 30) returns zero matches. Visual and 2D elliptical Sérsic vetting rejects spirals, edge-on disks, trails, and a clumpy n~0.65 disk with 10% masked NaNs, confirming four uncataloged galaxy- and group-scale candidates (R1062-SL1 and SL2 Grade A; R1062-SL3 and SL4 Grade B) with primary arcs verified across dual raw Level-2 F062 exposures (6–33σ across WFI13, WFI14, WFI06, and WFI01) and non-overfitted two-parameter passive-galaxy photometric redshifts z_d = 0.58–0.86 (θ_E = 1.25″–2.31″, σ_SIE = 299–406 km/s at z_s = 2.0), alongside Roman's resolution of the complete Einstein ring of Euclid Q1 Grade A benchmark 102020532_NEG589257492489565961.

| Metric | Value |
| --- | --- |
| `survey_program` | NASA Roman PID 1062 (Euclid Deep Field South; 351 six-band skycells, ~1.0 deg²) |
| `deflectors_screened` | 15,584 red early-type galaxies -> 51 clean luminous red candidates |
| `new_lenses` | 4 uncataloged candidates: 2 Grade A (SL1, SL2) + 2 Grade B (SL3, SL4) |
| `deflector_photoz` | z_d = 0.58–0.86 (2-param CWW_E / EAZY sed1, dof=4, χ²_ν=0.08–1.31) |
| `einstein_radii` | θ_E = 1.25″–2.31″ (R_E = 9.5–17.5 kpc; M(<θ_E) = 0.62–2.10 × 10¹² M☉) |
| `sie_dispersions` | σ_SIE = 299–406 km/s (z_s = 2.0, Planck 2018 ΛCDM; ±8–15% for z_s=1.5–3.0) |
| `raw_l2_proof` | All primary arcs verified in dual raw L2 F062 frames (6–33σ across 4 WFI detectors) |
| `euclid_q1_benchmark` | Resolves full ring of EQ1-A (θ_E=1.24″, VIS=20.99); VIS_est=21.92–23.54 for SL1–SL4 |

## Prior-Art Audit & Caveats
- **Euclid Q1 Strong Lensing Discovery Engine (Zenodo 15025832; 2,584 entries, 32 in PID 1062):** 0 matches across all 51 candidates (min sep 18.7″; SL1–SL4 nearest 99.6″–412.3″)
- **VizieR Strong-Lens Catalogs (10″), SIMBAD & NED:** 0 matches across top 30 ranked candidates including all 4 final lenses

**Caveats:** Deflector redshifts (z_d = 0.58–0.86) are six-band two-parameter passive-galaxy photometric redshifts (CWW_E and EAZY v1.1 sed1, agreeing within Δz <= 0.03), with Calzetti dust (A_V <= 0.8) extending plausible lower bounds to z_d = 0.37–0.80. SIE velocity dispersions assume fiducial z_s = 2.0 (varying z_s = 1.5–3.0 shifts σ_SIE by ~8–15%). Raw Level-2 F062 exposures are un-dithered (<0.3 px shift, 5.4 min apart), so cosmic rays are ruled out by dual L2 exposures while single-band detector defects are ruled out by Sérsic-subtracted F106/F158 detections. R1062-SL3 and SL4 are conservatively graded Grade B awaiting spectroscopy.
