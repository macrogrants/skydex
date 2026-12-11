---
id: sylvia-gravity-missing-from-gaia-dr4-asteroid-orbits
name: (87) Sylvia's pull is missing from Gaia DR4's asteroid orbits
short_description: 'Eleven asteroids that flew past Sylvia show Gaia DR4''s orbits left out its pull: essentially its full mass'
subtitle: Audit of the Gaia DR4 asteroid orbits · 11 close passes 2015-2017 · ΔGM = 0.94 ± 0.10 of Sylvia's mass · confirmed with JPL dynamics
claim: 'Gaia DR4''s published asteroid orbits, computed with a force model that lists 22 massive asteroids including (87) Sylvia, lack Sylvia''s pull at its close encounters: the public along-scan residuals of the 11 asteroids that passed close to Sylvia require a mass correction of 0.898 ± 0.092 km³ s⁻² (0.94 ± 0.10 of Sylvia''s mass), against −0.037 expected had the listed mass been applied (rejected at 9.4σ), and an independent check with JPL''s orbits and dynamics confirms it target by target.'
claim_type: audit
kind: asteroid-orbit-force-model-audit
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: solar-orbit
identifiers:
- (87) Sylvia
- Gaia DR4 sso_source / sso_observation
- 63050 (2000 WG96)
- 307514 (2003 AO31)
- 34794 (2001 SS25)
- 55420 (2001 TV20)
- 84316 (2002 TP43)
- 16370 (1981 DA2)
- 8680 Rone (1992 EJ9)
- 135293 (2001 SY164)
- 204151 (2003 YY127)
- 27990 (1997 VD6)
- 49558 (1999 CN92)
- doi:10.5281/zenodo.25104083
summary_rows:
- label: missing pull
  value: ΔGM = 0.898 ± 0.092 km³ s⁻²
  dim: 0.94 ± 0.10 of Sylvia's mass; −0.037 expected if applied (rejected at 9.4σ)
- label: control test
  value: 11.9 control units
  dim: at most 4.1 in joint fits with fictitious encounters
- label: independent check
  value: 'JPL dynamics: 0.82 ± 0.11 km³ s⁻²'
  dim: three decisive asteroids; pipeline applied −0.054 to 0.00 vs listed 0.987
- label: misplaced Sylvia
  value: excluded (Δχ² > 9)
  dim: −19 to +18 days along its orbit, 0.002–0.01 au across it
- label: other masses
  value: consistent with applied as listed
  dim: three cannot be told from absent; Thisbe applied (0.7230 ± 0.0081 vs listed 0.714)
- label: data
  value: 60.5 million per-CCD rows
  dim: 276,921 Gaia DR4 pipeline orbits with along-scan residuals
viewer_data:
  export_pill: Gaia DR4 orbits lack (87) Sylvia's pull · 0.94 ± 0.10 of its mass
  el:
    a: 3.490930821312107
    e: 0.09424185252826336
    i: 10.84931414002298
    node: 72.94598366200401
    peri: 267.1015444388611
    M0: 123.9199379392146
    n: 0.1511096535833
    epoch: 2461200.5
  obs_jd:
  - 2457258.056
  - 2457426.758
  - 2457485.245
  - 2457488.278
  - 2457533.273
  - 2457608.292
  - 2457693.328
  - 2457787.071
  - 2457942.286
  - 2458032.062
  - 2458038.503
  orbits:
  - a: 3.392708
    e: 0.095297
    i: 11.18384
    node: 72.27264
    peri: 0.71484
    label: '63050 (2000 WG96): passed 2.6 million km from Sylvia, 2015.64'
  - a: 3.09171
    e: 0.136075
    i: 11.30055
    node: 74.7225
    peri: 359.32904
    label: '307514 (2003 AO31): passed 5.2 million km from Sylvia, 2016.10'
  - a: 3.088719
    e: 0.121013
    i: 1.32925
    node: 108.9125
    peri: 294.87707
    label: '34794 (2001 SS25): passed 6.7 million km from Sylvia, 2016.26'
  - a: 3.162671
    e: 0.092129
    i: 21.59728
    node: 248.76765
    peri: 158.72652
    label: '55420 (2001 TV20): passed 0.5 million km from Sylvia, 2016.27'
  - a: 3.036351
    e: 0.130234
    i: 1.23357
    node: 15.9847
    peri: 74.87754
    label: '84316 (2002 TP43): passed 4.7 million km from Sylvia, 2016.39'
  - a: 3.155554
    e: 0.124193
    i: 6.75449
    node: 295.62562
    peri: 95.95268
    label: '16370 (1981 DA2): passed 2.3 million km from Sylvia, 2016.60'
  - a: 3.130567
    e: 0.164786
    i: 5.90414
    node: 36.54823
    peri: 359.64305
    label: '8680 Rone (1992 EJ9): passed 2.8 million km from Sylvia, 2016.83'
  - a: 3.098402
    e: 0.147849
    i: 10.87741
    node: 346.17676
    peri: 62.7005
    label: '135293 (2001 SY164): passed 2.4 million km from Sylvia, 2017.09'
  - a: 3.034081
    e: 0.063696
    i: 10.96356
    node: 71.98124
    peri: 129.1575
    label: '204151 (2003 YY127): passed 1.2 million km from Sylvia, 2017.51'
  - a: 3.047845
    e: 0.039097
    i: 10.63378
    node: 79.98799
    peri: 86.31185
    label: '27990 (1997 VD6): passed 4.8 million km from Sylvia, 2017.76'
  - a: 2.990274
    e: 0.112353
    i: 10.66817
    node: 63.71782
    peri: 51.38095
    label: '49558 (1999 CN92): passed 6.6 million km from Sylvia, 2017.78'
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 sso_observation (all 80 bulk-download files) and sso_source (ESA Gaia archive); DE440; JPL Horizons barycentric vectors (queried 2026-12-11). Code, the 821-row perturber-target table and the 15.9 MB per-transit subset used by every fit: Zenodo doi:10.5281/zenodo.25104083.'
credit:
  observed_by: 'ESA Gaia (DPAC Solar System processing: orbits and along-scan residuals)'
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: Audit by Varun Mathur. The Gaia DR4 global mass fit (Gaia Collaboration, Tanga et al. 2026) finds Sylvia's full mass in the same DR4 data; reference masses from Fuentes-Muñoz et al. (2025).
data:
  survey: Gaia DR4 Solar System objects
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Gaia DR4 documentation, Table 12.9 (perturbers listed for the SSO orbits)
  - Gaia Collaboration, Tanga et al. 2026, arXiv:2612.04628 (DR4 small bodies; global mass fit)
  - Fuentes-Muñoz et al. 2025, doi:10.3847/1538-3881/ae0cc9 (reference masses)
  - arXiv and Skydex searches for audits of the DR4 SSO force model
  result: No earlier test of the perturber masses applied in the Gaia DR4 SSO pipeline was found (to our knowledge the first). DR4's own global mass fit recovers Sylvia's full mass from the same observations, so the pull is in the data and missing from the published orbits. No Skydex entry on this.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104083 (2026-12-11).
---

## Evidence
- A linearised encounter model fitted to the public Gaia DR4 along-scan residuals of the 11 asteroids that passed close to Sylvia in 2015-2017, each with its orbit free, needs ΔGM = 0.898 ± 0.092 km³ s⁻²: 11.9 in control units, against at most 4.1 in joint control fits with fictitious encounters, including Sylvia-like outer-belt geometries. Three targets, (27990), (204151) and (55420), each lie beyond every control fit.
- Independent dynamics: with JPL's orbits and perturbers (which include Sylvia) and a fitted constant 23 km offset between Gaia's positions and the DE440/441 barycentre, the three decisive asteroids require Sylvia's pull (jointly 0.82 ± 0.11 km³ s⁻², 7.6σ from zero), and the pipeline's computed positions show no applied Sylvia mass (−0.054 ± 0.060, 0.00 ± 0.10, −0.01 ± 0.17 against the listed 0.987). The same test reads Thisbe's applied mass correctly (0.7230 ± 0.0081; listed 0.714).
- The Gaia DR4 global mass fit finds Sylvia's full mass in DR4 data, so the pull is in the observations.

## Measured
- ΔGM(Sylvia) = 0.898 ± 0.092 km³ s⁻² = 0.94 ± 0.10 of Sylvia's mass (Fuentes-Muñoz et al. 2025 reference); −0.037 expected had the listed mass been applied, rejected at 9.4σ.
- A Sylvia at the listed mass but misplaced along its orbit by −19 to +18 days, or by 0.002-0.01 au across it, is excluded (Δχ² > 9).
- The other audited masses are consistent with having been applied as listed (three cannot be told from absent); the documentation's "6 Astraea" and "7 Hebe" entries refer to bodies (6) and (7). One encounter suggests Bamberga's applied mass is 8.4% too high, as the DR4 global fit predicts. Masses for 11 asteroids outside the pipeline model agree with published values.

## Inferred
- The published DR4 orbits (and hence the residuals) of asteroids that passed close to Sylvia were computed without Sylvia's pull; their residuals carry the missing term and should be corrected before use (the paper lists the affected asteroids).

## Confidence
High for the missing pull (control-calibrated, and confirmed with independent JPL dynamics). Whether Sylvia was absent from the orbit run, misplaced by more than the tested range, or dropped at the residual step cannot be told from public data. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
Of 821 evaluated perturber-target pairs, only the 11 Sylvia targets passing the selection (χ²ν and clipping cuts) enter the Sylvia fit; all 821 and their status are in the deposited table. (1125), the fourth-best Sylvia target, fails the χ²ν cut.

## Open questions
- The Gaia DPAC Solar System team can check the perturber list of the DR4 orbit run directly.
- The origin of the 23 km offset between Gaia's positions and the DE440/441 barycentre (DE440 vs INPOP?).

## Reproduce
Code, the 821-row perturber-target table and the per-transit subset used by every fit are deposited with the Zenodo paper: https://doi.org/10.5281/zenodo.25104083. All inputs are public.

## Skydex entries tested
None. No Skydex entry covers these objects or this claim (searched the full findings ledger on 2026-12-11).

## Corrections
