---
id: white-dwarf-pairs-gw-decay-factor-21-correction
name: 'A Missing Factor of 21: Seven White-Dwarf Pairs Should Spiral In 21× Faster Than Tabulated'
batch_count: 7
short_description: Seven eclipsing white-dwarf pairs should spiral in 21 times faster than a 2025 preprint tabulated
subtitle: Seven eclipsing double white dwarfs · tabulated decay rates short by (2π)^(5/3) = 21.4 · lead system ZTF J0720+6439 (45.2 min)
claim: 'The gravitational-wave period derivatives tabulated for seven eclipsing double white dwarfs in a preprint by van Roestel et al. (2025, arXiv:2505.15580v1) are all too small by (2π)^(5/3) = 21.4, because the preprint''s Eq. 3 writes the orbital angular frequency 2π/P as 1/P; corrected, the eclipses of the 45-min ZTF J0720+6439 should shift by about 13 s in ten years rather than 0.6 s, and three of the seven become measurable within about a decade.'
claim_type: correction
kind: double-white-dwarf-orbital-decay
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 110.0125
  dec_deg: 64.66317
  epoch_mjd: 57388.0
identifiers:
- ZTF J0720+6439
- Gaia DR4 1101298609049180672
- ZTF J0221+1710
- ZTF J0238+0933
- ZTF J1110+7445
- ZTF J1356+5705
- ZTF J1758+7642
- ZTF J2249+0117
- doi:10.5281/zenodo.25104028
images:
  figure: findings/assets/white-dwarf-pairs-gw-decay-factor-21-correction/figure.webp
  figure_caption: '(a) Tabulated decay rates of the seven systems against our recomputation from the same masses and periods: all sit on the 21.4× line. (b) Seasonal eclipse O-C of ZTF J0720+6439 from Gaia DR4 and ZTF, with the corrected (solid) and tabulated (dashed) decay and the forecast window.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: correction factor
  value: (2π)^(5/3) = 21.4
  dim: the preprint's Eq. 3 reproduces every tabulated value within 0.5-15%
- label: ZTF J0720+6439 decay
  value: Ṗ = -7.2 × 10⁻¹³ (corrected)
  dim: tabulated -0.34 × 10⁻¹³
- label: eclipse shift in 10 yr
  value: ≈ 13 s (corrected) vs 0.6 s (tabulated)
  dim: J0221+1710 3.6 s, J1356+5705 2.7 s
- label: formula checks
  value: SDSS J0651+2844 -8.2 vs measured -9.8 ± 2.8 (×10⁻¹²)
  dim: ZTF J1539+5027 within 8% of a 0.2% measurement (Eq. 3 would be 23× low)
- label: Gaia DR4 + ZTF timing
  value: Ṗ = (+0.7 ± 1.4) × 10⁻¹²
  dim: 2017.6-2024.9; cannot yet tell corrected from tabulated
- label: decisive test
  value: yearly 0.5 s eclipse timings from 2027
  dim: S/N ≈ 3 by 2029 (circular orbit; 2032 if eccentricity is fitted)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'van Roestel et al. 2025 (arXiv:2505.15580v1) Table 3 masses and periods; Gaia DR4 epoch photometry (ESA Gaia archive); ZTF light curves (IRSA). Full method and numbers: doi:10.5281/zenodo.25104028.'
credit:
  observed_by: ZTF; ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: The seven eclipsing double white dwarfs were discovered and characterised by van Roestel et al. (2025, arXiv:2505.15580v1); their measured masses, radii, periods and eccentricities are unaffected. Correction of the tabulated decay rates, the Gaia DR4 + ZTF timing constraint and the forecast by Varun Mathur.
data:
  survey: ZTF + Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - van Roestel et al. 2025, arXiv:2505.15580 (only v1 on arXiv; no journal version or erratum found via Crossref)
  - OpenAlex citing works of arXiv:2505.15580 (eight checked in full text)
  - van Zeist et al. 2025, arXiv:2505.20953 (lists J0720+6439, citing the preprint)
  - Ma et al. 2026, arXiv:2611.00475 (double white dwarfs with circumbinary disks; uses the eccentric eclipsing systems; checked in full text, no comment on the decay rates)
  - van Zeist 2026, PhD thesis, Radboud University (hdl:2066/329210; full text not retrievable, HTTP 403; the author's A&A paper, van Zeist et al. 2025, was checked)
  - Hermes et al. 2012 (SDSS J0651+2844); Burdge et al. 2019 (ZTF J1539+5027)
  - 'Skydex entries tested: none (no Skydex entry covers these objects; name and position search)'
  result: 'The systems are known (van Roestel et al. 2025). Later papers that name these systems (van Zeist et al. 2025; Ma et al. 2026) use them for population studies. No correction, erratum or comment on the preprint''s Eq. 3 or its tabulated decay rates was found in the arXiv versions, Crossref or the citing works checked. This entry is a correction of tabulated values, not a discovery of the binaries.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104028
---

## Evidence
- The preprint's Eq. 3, evaluated at the central masses and periods of its Table 3, falls 0.5-15% below every tabulated value (1.8% for J0720+6439); with the total masses implied by the tabulated semi-major axes it reproduces all seven within 5.2%. The tabulated values are what Eq. 3 gives.
- The full quadrupole formula (Peters & Mathews 1963; Peters 1964) reproduces the two measured binaries: SDSS J0651+2844 (-8.2 vs measured -9.8 +- 2.8, ×10⁻¹²) and ZTF J1539+5027 (-2.18 +- 0.15 vs measured -2.373 +- 0.005, ×10⁻¹¹); Eq. 3 would be 23 times below the latter.
- The table's own merger times contradict its decay rates: the tabulated Ṗ imply merger times 24-36 times longer than those tabulated (957 Myr vs 32 Myr for J0720+6439).

## Measured
- Gaia DR4 and ZTF eclipse times of J0720+6439 (2017.6-2024.9) give Ṗ = (+0.7 +- 1.4) × 10⁻¹².

## Inferred
- Corrected decay of J0720+6439: Ṗ = -7.2 × 10⁻¹³, an eclipse shift of about 13 s in ten years (0.6 s with the tabulated rate); J0221+1710 and J1356+5705 shift by 3.6 and 2.7 s per decade if circular.
- The preprint's apsidal rates for J0238+0933 and J1758+7642 are also about 5 times too low (4.1 and 3.7 deg/yr, not 0.7).

## Confidence
The factor is algebraic and checked against two measured binaries. The corrected decay of these seven systems is a prediction from general relativity, not yet measured: current timing cannot distinguish the corrected from the tabulated rate. AI agreement is not independent confirmation.

## Left out
For J0720+6439, the 2014-2016 Gaia season (one in-eclipse point) and Pan-STARRS1 (2010-2014; ingress only, time stamps uncertain at the 15-70 s level) were excluded from the timing fit.

## Open questions
- Yearly 0.5 s high-speed eclipse timings of J0720+6439 from 2027, tied to existing epochs, would detect the decay at S/N ≈ 3 by 2029 for a circular orbit (2032 if a small eccentricity must be fitted).
- A corrected table from the authors.

## Skydex entries tested
None. No Skydex entry covers any of the seven systems (searched by name and position, Dec 11 2026).

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104028.

## Corrections
