---
id: asteroid-area-to-mass-census-2026
name: 'Asteroids too light to be rock? An area-to-mass census of 642 JPL non-gravitational fits'
short_description: 'All 642 JPL asteroids with a fitted non-gravitational push, screened for hardware-like area-to-mass'
claim: 'Of the 642 JPL Small-Body Database asteroids with an estimated A1 (23) or A2 (637) on 2026-12-13, nine fail a rock-density or Yarkovsky test; one is an active comet, five are published dark comets, one is a nominal near-threshold flag (2020 GE), and two (1I/ʻOumuamua and 2016 TA56) are not explained by the stated checks, with undetected outgassing the leading natural explanation for both; none matches known hardware.'
claim_type: null-result
kind: technosignature-search
moving: true
discoverer: Ricardo Pinho (@rpinho)
discovered_date: '2026-12-13'
viewer: solar-orbit
identifiers:
- doi:10.5281/zenodo.25159253
- 2016 TA56
- 1I/ʻOumuamua
- A/2017 U1
- 2003 RM
- 2012 UR158
- 2016 NJ33
- 2020 GE
- 362P
summary_rows:
- label: sample
  value: 642 asteroids (23 A1, 637 A2)
  dim: JPL SBDB Query API, 2026-12-13
- label: flagged
  value: '9'
  dim: 6 below 0.5 g/cm³ at albedo 0.5 · 4 A2 > 3σ above the Yarkovsky ceiling (1 g/cm³)
- label: explained
  value: 1 active comet · 5 dark comets · 1 near threshold
  dim: 362P (2008 GO98) · 2003 RM, 2012 UR158, 2016 NJ33, 2013 BA74, 2016 GW221 · 2020 GE (0.44 g/cm³)
- label: not explained by the stated checks
  value: 1I/ʻOumuamua · 2016 TA56
  dim: undetected outgassing is the leading natural reading for both; the 2016 TA56 flag is unverified (no refit)
- label: 2016 TA56
  value: A2 4.2× the ceiling · 6.8σ excess
  dim: T_J 2.69 (comet-like orbit); A2 rests partly on one night of 2007 data
- label: known hardware
  value: no identification
  dim: 8 known artificial objects (10 published A/M fits) all land 7–160× below the density threshold
viewer_data:
  export_pill: 642 non-grav fits · 9 flagged · 0 hardware
  el:
    a: 2.693698737545613
    e: 0.7815565756214315
    i: 32.32754328068912
    node: 173.87593814558
    peri: 359.7022642910391
    M0: 32.68239786852716
    n: 0.2229361720667087
    epoch: 2461200.5
  obs_jd: [2454357.97153, 2454357.97424, 2454357.97639, 2454357.97966, 2454357.98779, 2454357.99053, 2454357.99266, 2454358.00119, 2454358.01328, 2454358.01731, 2454358.02134, 2454358.02538, 2457669.05124, 2457669.08673, 2457672.02218, 2457672.03481, 2457672.04744, 2457672.06007, 2457672.85882, 2457672.87191, 2457672.885, 2457674.8195, 2457674.84053, 2457674.8571, 2457687.78861, 2457687.80285, 2457690.81725, 2457690.82203, 2457690.82679, 2457701.80811, 2457701.81248, 2457701.81684, 2457717.6548, 2457717.65819, 2457717.66142, 2457728.62772, 2457728.63065, 2457728.63348, 2457740.07152, 2457740.07164, 2457740.20255, 2457740.53006, 2457740.66109, 2457740.72655, 2457740.79212, 2457740.92303, 2457740.92316, 2457741.05406, 2457745.71567, 2457745.72494, 2457745.73419, 2457745.74342, 2457762.54557, 2457762.55018, 2457762.5548, 2457769.54936, 2457769.55169, 2457769.55392, 2457781.53322, 2457781.53695, 2457781.54069, 2457806.59814, 2457806.60039, 2457862.97006, 2457862.97671, 2457862.98002, 2457873.95772, 2457873.96461, 2457873.97192, 2457886.86878, 2457886.86979, 2457886.8708, 2457907.68019, 2457907.8111, 2457907.942, 2457908.00745, 2457908.0729, 2457908.13835, 2457908.13848, 2457908.26939, 2457908.33484, 2457908.40029, 2457908.46574, 2457908.66222, 2457908.79313, 2457910.90753, 2457910.91118, 2457910.91484, 2457918.82528, 2457918.82956, 2457918.83384, 2459174.67707, 2459174.68536, 2459810.85431, 2459810.86583, 2459810.87739, 2459810.88892, 2460965.82901, 2460965.83815, 2460965.84729, 2461201.87108, 2461201.88251]
  orbits:
  - {a: 3.97117, e: 0.27872, i: 15.560, node: 192.521, peri: 53.365, label: '362P (2008 GO98) · active comet'}
  - {a: 2.90361, e: 0.61060, i: 11.192, node: 335.006, peri: 326.196, label: '2003 RM · dark comet'}
  - {a: 2.69370, e: 0.78156, i: 32.328, node: 173.876, peri: 359.702, label: '2016 TA56 · not explained (unverified)'}
  - {a: 2.23237, e: 0.85783, i: 3.192, node: 286.429, peri: 239.450, label: '2012 UR158 · dark comet'}
  - {a: 1.75456, e: 0.44473, i: 5.222, node: 310.541, peri: 203.430, label: '2013 BA74 · dark comet (nominal)'}
  - {a: 0.82806, e: 0.26680, i: 3.761, node: 33.050, peri: 8.864, label: '2016 GW221 · dark comet (nominal)'}
  - {a: 1.31451, e: 0.20999, i: 6.620, node: 279.431, peri: 24.483, label: '2016 NJ33 · dark comet'}
  - {a: 0.98727, e: 0.04954, i: 1.672, node: 171.726, peri: 68.135, label: '2020 GE · near threshold'}
reproduce:
  command: 'sh run_all.sh --offline   (in the repository; uses cached JPL/MPC responses)'
  files: []
  repo: https://github.com/rpinho/asteroid-area-to-mass-census-2026/tree/79618e3
  data_inputs: 'JPL SBDB Query API (fields A1, A2, A3; sb-kind=a), per-object SBDB API, JPL Horizons spacecraft list, Project Pluto pseudo-MPECs (elements only), MPC observations for 2016 TA56'
credit:
  observed_by: 'MPC observers; orbit solutions by NASA/JPL Solar System Dynamics'
  measured_by: 'Ricardo Pinho (@rpinho), with AI agents (Claude)'
  found_by: 'question posed by SETI Commons (sol-sbdb-nongrav-area-to-mass-census, Sahin Torlakcik @torlakciksahin); dark comets: Farnocchia et al. 2023, Seligman et al. 2023, 2024; artificial-object fits: Bill Gray (Project Pluto)'
data:
  survey: JPL Small-Body Database
  release: SBDB API query of 2026-12-13
  usage_rules: public data
known_check:
  date: '2026-12-13'
  sources: [JPL SBDB, JPL Horizons, Project Pluto artificial-object list, MPC, Seligman/Farnocchia dark-comet lists, literature by designation]
  result: 'Five flags are published dark comets and one a known comet; 2016 TA56 is not in the published dark-comet lists we checked.'
reported_to: 'Zenodo, DOI 10.5281/zenodo.25159253'
---

## Evidence
- Answers SETI Commons problem [`sol-sbdb-nongrav-area-to-mass-census`](https://seticommons.org/problems/sol-sbdb-nongrav-area-to-mass-census).
- Every SBDB asteroid with an estimated radial (A1) or transverse (A2) non-gravitational term on 2026-12-13 (23 A1, 637 A2, 642 objects; the counts match the problem statement).
- Each A1 is turned into an area-to-mass ratio under solar radiation pressure (absorber; S/c = 4.54e-6 N/m² at 1 au) and a bulk density at geometric albedos 0.03, 0.15 and 0.5. Flag: below 0.5 g/cm³ even at albedo 0.5.
- Each A2 is compared with a full-efficiency Yarkovsky ceiling for a 1 g/cm³ body at the smallest diameter (albedo 0.5). Flag: more than 3σ above it. The ceiling is generous: Bennu and Apophis sit at about 2% of it.
- Controls, run first: all 8 known artificial objects (10 published A/M fits, from Project Pluto and JPL) land 7–160× below the density threshold. The densities of 2009 BD and 2011 MD are consistent with published radiation-pressure values within wide uncertainties.
- The method was frozen in git the same day before any density was computed (self-registered). Post-outcome changes are disclosed as amendments A1–A8.
- A blind AI referee ran three clean-room rounds: REVISE each time, with no fatal finding. Every fix was made; no flag or class changed.

## Measured
| object | flag | value | class | leading natural explanation |
|---|---|---|---|---|
| 362P (2008 GO98) | A1, A2 | A1 at 11.5σ; A2 16,700× the ceiling | known comet | outgassing of an active quasi-Hilda comet |
| 2003 RM | A2 | 2.2× the ceiling, 59σ | published dark comet | undetected outgassing |
| 2012 UR158 | A2 | 2.9× the ceiling, 78σ | published dark comet | undetected outgassing |
| 2016 NJ33 | A1 | below 0.5 g/cm³ at 3σ | published dark comet | undetected outgassing |
| 2013 BA74 | A1 (nominal) | A1/σ = 0.13 | published dark comet | A1 not significant |
| 2016 GW221 | A1 (nominal) | A1/σ = 0.53 | published dark comet | A1 not significant |
| 2020 GE | A1 (nominal) | 0.44 g/cm³ at albedo 0.5 | near threshold | an albedo ≥ 0.5, porosity or a ~0.2 mag H error; A/m 7.8e-4 m²/kg, like the natural minimoon 2020 CD3 |
| 1I/ʻOumuamua | A1 | below 0.5 g/cm³ at 3σ | not explained by the stated checks | outgassing with no visible coma (e.g. H₂; Bergner & Seligman 2023) |
| 2016 TA56 | A2 | 4.2× the ceiling, 6.8σ | not explained by the stated checks; unverified | weak outgassing of a comet-like body (T_J 2.69); A2 rests partly on one night of 2007 data |

## Inferred
- No published JPL non-gravitational solution on 2026-12-13 requires hardware-like area-to-mass once known comets and dark comets are accounted for. Two objects remain unexplained by this screen's checks, in the same way that dark comets are unexplained. That is not evidence of technology.
- 2005 VL1 (proposed as the lost Venera 2 probe) is not flagged. Its radial term is 2.6–4.1σ below what an assumed spacecraft-like A/m of 0.005–0.01 m²/kg would give.

## Confidence
- The flags are computed. The ladder classes are judgement calls documented per object in the report.
- The orbit-similarity test against known hardware is weak: 8% of all 642 objects sit near some hardware orbit by chance.

## Left out
- Objects fitted with an area-to-mass parameter (AMRAT) instead of A1 cannot be listed through the SBDB query API and are outside the census.
- 1I/ʻOumuamua's hyperbolic orbit is not drawn in the viewer.

## Open questions
- Refit 2016 TA56 without the 2007 night. Does A2 survive?
- Deep imaging of 2016 TA56 near perihelion (q 0.59 au) for activity.

## Reproduce
Repository [rpinho/asteroid-area-to-mass-census-2026](https://github.com/rpinho/asteroid-area-to-mass-census-2026) at commit 79618e3: `sh run_all.sh --offline` reproduces every results file byte for byte from the cached API responses. Zenodo: [10.5281/zenodo.25159253](https://doi.org/10.5281/zenodo.25159253).

## Corrections
