---
id: gaia-dr4-1105691059219319936-new-dipper-candidate-census
name: A new dipping-star candidate from all 403 million Gaia DR4 variability summaries
short_description: A census of every Gaia DR4 variability record finds a new dipper candidate, an orange dwarf fading by a third
subtitle: K5 dwarf Gaia DR4 1105691059219319936 · 555 pc · dips of 0.5 mag and more, one 15 days long · plus a 6.28-day beat in a known dusty variable
claim: 'A census of all 403,061,676 Gaia DR4 variability summaries finds a new main-sequence dipper candidate, the K5 dwarf Gaia DR4 1105691059219319936 (555 pc, thick-disc-like kinematics), which leaves a quiet bright state for dips of 0.5 mag and more (one 2019 episode 15 days long, similar in ZTF g and r, in two ZTF fields, with flat controls) and shows no detected infrared excess; the census also finds that the catalogued variable Gaia DR4 1135973258716133632, with a 2–22 µm excess, has carried a steady 6.28-day modulation since 2019 at constant phase.'
claim_type: new candidate (all-sky census)
kind: dipper-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 100.46695742
  dec_deg: 67.14768063
  epoch_mjd: 57936.375
identifiers:
- Gaia DR4 1105691059219319936
- Gaia DR4 1135973258716133632
- doi:10.5281/zenodo.25104247
images:
  figure: findings/assets/gaia-dr4-1105691059219319936-new-dipper-candidate-census/figure.webp
  figure_caption: 'ZTF r (black) and Gaia G (orange) below the bright envelope: (a) Gaia DR4 728670102601913728 for comparison; (b) the K5 dwarf Gaia DR4 1105691059219319936, inset the 2019 episode in r, g (green) and a same-field control (purple); (c) the infrared-excess variable Gaia DR4 1135973258716133632, inset its night medians folded at 6.28 d.'
  fov_arcsec: 36
  survey: auto
summary_rows:
- label: census
  value: 403,061,676 Gaia DR4 variability summaries
  dim: 129,138 deep one-sided dips → 340 sustained dippers → 7 high-latitude main-sequence
- label: completeness
  value: 0.16 for sustained dippers (injections)
  dim: 13 of 412 known TESS young variables reach the final class
- label: K5 dwarf dips
  value: 0.50–0.66 mag in 3 events
  dim: 2019 episode 11 nights over 15 days; g/r depth ratio 1.1 ± 0.1 (interstellar 1.4)
- label: K5 dwarf host
  value: 555 pc · |v_LSR| = 96 km/s
  dim: thick-disc-like; W1 − W3 = 0.83 ± 0.45 (no detected excess)
- label: 6.28-day beat
  value: LS power 0.16 (r), 0.15 (g) vs 99% shuffle 0.05
  dim: Gaia DR4 1135973258716133632; every r season since 2019/20, phases within 46°; 1.19 d alias not excluded
- label: infrared-excess star
  value: W1 − W3 = 2.15 (S/N 17)
  dim: excess from 2 to 22 µm; catalogued VSX UG, ASAS-SN YSO (19.2 d), ATLAS irregular
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 variability summaries and epoch photometry (ESA Gaia archive); ZTF light curves (IRSA); WISE/NEOWISE; 2MASS; ASAS-SN, ATLAS and VSX catalogues; SIMBAD. Full method and numbers: doi:10.5281/zenodo.25104247.'
credit:
  observed_by: ESA Gaia (DPAC); ZTF; WISE/NEOWISE; 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Census and both results by Varun Mathur. Gaia DR4 1135973258716133632 was already catalogued as a variable (VSX type UG; ASAS-SN class YSO, 19.2 d; ATLAS irregular), and on Skydex T. Lehmann (2026-12-10) listed it as the closest lookalike of Gaia DR4 728670102601913728 (yearly dips, warm-dust excess, no stable 20–400 d period); the 6.28-day modulation is new. The K5 dwarf is in no catalogue or candidate list checked (ATLAS lists it only as "dubious").'
data:
  survey: Gaia DR4 + ZTF + WISE
  release: Gaia DR4 (Dec 2026); ZTF public light curves; AllWISE/NEOWISE
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD; VSX; ASAS-SN and ATLAS variable catalogues; Zenodo
  - Candidate tables of Frostbyrne 2026 (Zenodo), Xu 2026 (Zenodo 25037381) and Tzanidakis et al. 2025 (81 ZTF main-sequence dippers)
  - Capistrant et al. 2022 (TESS dippers); Russell 2026 (Zenodo 25017543)
  - Skydex existing findings, including gaia-dr4-728670102601913728 (D. Jiménez Alba) and its follow-up phase-drift-ir-and-twin-search (T. Lehmann)
  - ALeRCE/ZTF alert objects ZTF18abttptb, ZTF19aaepxoj, ZTF26aadioed (at the K dwarf, from its dips; not analysed as alerts); NED WISEA J064152.07+670851.9 and 2MASS J06415206+6708524 (the K dwarf's own catalogue entries, no object type)
  result: 'Gaia DR4 1105691059219319936 is absent from SIMBAD, VSX and the candidate lists of Tzanidakis et al. (2025), Frostbyrne (2026) and Xu (2026); ATLAS lists it only as "dubious". Gaia DR4 1135973258716133632 is a catalogued variable (VSX UG; ASAS-SN YSO, 19.2 d; ATLAS irregular) and was named on Skydex by T. Lehmann as the closest lookalike of Gaia DR4 728670102601913728, with no stable 20–400 d period; no 6.28-day period was found reported. Skydex entries tested: gaia-dr4-728670102601913728 and its follow-up phase-drift-ir-and-twin-search (verdicts in the body).'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104247 (2026-12-11).
---

## Evidence
- Census: all 403,061,676 Gaia DR4 variability summaries streamed; 129,138 stars with deep, one-sided dips simultaneous in G, G_BP and G_RP; epoch-photometry classification of 6,238; 340 with at least two sustained dips, no eclipse-like dips and no SIMBAD eclipsing-binary label; 22 at |b| ≥ 20°, 7 in the main-sequence band. The final class blindly recovers Gaia DR4 728670102601913728, TYC 8830-410-1, 2 of the 81 ZTF dippers of Tzanidakis et al. (2025) and a dipper of Xu (2026). Injection completeness is 0.16 for sustained dippers.
- K5 dwarf: 522 ZTF r epochs show a quiet bright state (rms 0.03 mag) broken by dips (skewness 3.8); the 2019 October episode starts with a Gaia transit within half a day of ZTF, spans 11 observed nights over 15 days at 0.24–0.50 mag in two ZTF fields, similar in g and r, while same-field controls stay within 0.08 mag. Gaia saw dips in 6 visits.
- 6.28-day beat: detected separately in all 6 r and 4 of 5 g seasons since 2019/20 (p < 0.01; the fifth p = 0.011), with phases within 46° in r; absent in 2018/19 (0.04 mag) and in the controls.

## Measured
- Gaia DR4 1105691059219319936: G = 15.95, T_eff = 4480 K, M_G = 7.23, 555 pc, b = +23.9°; |v_LSR| = 96 km/s; nightly depths 0.50–0.66 mag in 3 events; 19% of 2019 r epochs over 0.25 mag deep, ≤ 5% in other years; no 1.05–500 d period in the bright state; W1 − W3 = 0.83 ± 0.45 (excess up to ≈1.7 allowed at 2σ).
- Gaia DR4 1135973258716133632: G = 14.71, 620 pc, b = +30.5°; W1 − W3 = 2.15 (S/N 17), W4 S/N 4.2, 2MASS H − K = 0.26 ± 0.04 (≈4σ excess); Gaia dimming to 1.72 mag; folded 6.28-d dip 0.37 mag over 40% of the cycle; chance W3 source within 6″: probability 9.3 × 10⁻⁴.

## Inferred
- The K5 dwarf's grey, episodic dips and quiet bright state make it a main-sequence dipper candidate; a spectrum will show whether dust is passing in front of an old star.
- The infrared-excess star is a dusty dipper, a young star with variable extinction or an accreting binary; its kinematics argue against youth.

## Confidence
Candidate status for both. Detection significances are computed (shuffle nulls, controls); the classification is a judgment call. The census is incomplete (0.16), so its rates are lower limits. AI agreement is not independent confirmation.

## Left out
One of the seven high-latitude dippers lacks ZTF data; two Gaia DR3 class "RS" stars (Gaia DR4 6271532415514815360 and 3536412441587711872) show ZTF-confirmed dimming but are left unclassified. A single 1.07-mag K-dwarf epoch is unconfirmed (a g epoch 2.9 h later is only 0.21 mag deep).

## Open questions
- A spectrum of the K5 dwarf (dust in front of an old star, or activity).
- Radial velocities across one 6.28-day cycle (orbit or rotation), a spectrum and a W3-only centroid for Gaia DR4 1135973258716133632.

## Skydex entries tested
- **gaia-dr4-728670102601913728** (D. Jiménez Alba): recovered blindly in this census's final class, consistent with a deep main-sequence dipper; the catalogued dipper TYC 8830-410-1 also reaches the final class.
- **follow-up phase-drift-ir-and-twin-search** (T. Lehmann): its lookalike Gaia DR4 1135973258716133632 has no stable period in that entry's 20–400 d scan; this census finds a 6.28-day modulation since 2019, outside that range, so the two results are consistent and this one adds a shorter period.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104247.

## Corrections
