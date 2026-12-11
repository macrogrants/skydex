---
id: 2024-xp16-temporary-earth-co-orbital
name: '2024 XP16: a tiny asteroid''s pass inside the Moon''s distance made it Earth''s temporary co-orbital'
short_description: A 6-16 m asteroid passed Earth at 0.42 lunar distances and now shares Earth's path around the Sun until 2099
subtitle: Near-Earth asteroid · 6-16 m · flyby 2024 Dec 8 at 0.0010897 au · horseshoe-like co-orbital in all 201 clones · ATLAS pre-discovery images
claim: The 2024 December 8 flyby of the 6-16 m asteroid 2024 XP16 at 0.0010897 au (0.42 lunar distances) carried its semimajor axis across 1 au and reversed its drift relative to Earth in all 201 orbit clones, turning a circulating orbit into a horseshoe-like Earth co-orbital (it shares Earth's path around the Sun; it does not circle Earth) until the December 2099 encounter reverses it again; public ATLAS images recover it 0.79 d after the flyby, before its first reported observation, and it is not a space-age rocket stage.
claim_type: new dynamical classification and precovery
kind: near-earth-asteroid-co-orbital
moving: true
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: solar-orbit
identifiers:
- 2024 XP16
- doi:10.5281/zenodo.25104224
summary_rows:
- label: flyby
  value: 0.0010897 au (0.42 lunar distances)
  dim: 2024 Dec 8; v∞ = 4.7 km/s; ±3 km in all fits
- label: orbit change
  value: a 1.0111 → 0.9942 au
  dim: a - 1 changes sign and the drift reverses in all 201 clones
- label: next turn
  value: December 2099 encounter
  dim: reverses the drift again in every clone; a > 1 au to 2150
- label: later fate
  value: set by the Yarkovsky drift
  dim: all 72 clones with A2 > 0 stay co-orbital to 2200; 63% of all clones
- label: pre-discovery
  value: ATLAS, 0.79 d after the flyby
  dim: 3 detections before the first report (2024 Dec 10.45 UT)
- label: size
  value: 6-16 m
  dim: Ho = 27.79 ± 0.09, pV 0.25-0.05
- label: not a rocket stage
  value: ≥ 0.037 au from Earth 1957-2024
  dim: in every clone; area/mass < 7×10⁻⁴ m²/kg (2σ)
viewer_data:
  export_pill: Earth co-orbital since the 2024 flyby · until 2099
  el:
    a: 0.9932513086350611
    e: 0.1396568450176808
    i: 2.853202344000859
    node: 257.7132838657168
    peri: 83.85895682670386
    M0: 263.5731998587543
    n: 0.9956698468122185
    epoch: 2461200.5
  obs_jd:
  - 2460654.02425
  - 2460654.02762
  - 2460654.83696
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'ATLAS images via PDS Small Bodies Node (CATCH); ZTF images (IRSA); MPC astrometry; JPL Horizons/SBDB orbit 5; Gaia DR3 for the astrometric registration; ASSIST/REBOUND with DE440. Method and numbers: Zenodo doi:10.5281/zenodo.25104224.'
credit:
  observed_by: ATLAS (Haleakala and Mauna Loa units; images via PDS SBN/CATCH); ZTF
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 2024 XP16 was discovered by ATLAS (first reported 2024 December 10.45 UT); its orbit is from NASA JPL. The co-orbital dynamics, the pre-discovery ATLAS detections, the astrometric refit and the photometry are new here (Varun Mathur).
data:
  survey: ATLAS, ZTF and MPC astrometry
  release: public archives (PDS SBN/CATCH, IRSA, MPC, JPL SBDB)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - arXiv, Crossref and web searches for 2024 XP16 (2026-12-10)
  - JPL SBDB orbit 5 (69 observations, 2024-12-10 to 2025-12-19) and Sentry (removed 2025-12-31)
  - 'Pre-discovery search along the track: 165,641 ZTF quadrant images, NOIRLab archive, 63,992 Las Cumbres frames, CADC SSOIS, ATLAS and Catalina via CATCH'
  - Skydex findings ledger
  result: No publication on 2024 XP16 was found, so this is the first study of its dynamics. Only ATLAS imaged it before its first report; its three pre-discovery detections and four unreported December 11 ATLAS frames and one ZTF frame are measured here (not submitted to the MPC). No Skydex entry covers it.
reported_to: Zenodo preprint doi:10.5281/zenodo.25104224 (2026-12-11); the pre-discovery positions have not been submitted to the MPC.
---

## Evidence
- Method: 201 orbit clones of an ASSIST refit (DE440, 16 asteroids, general relativity, each clone with its own transverse Yarkovsky term A2) propagated from 1700 to 2400, with encounters sampled every 14 minutes inside 0.03 au.
- In every clone the 2024 encounter moves the semimajor axis across 1 au (1.0111 → 0.9942 au) and reverses the relative mean longitude at λ - λ⊕ ≈ -17°; the December 2099 encounter reverses it again in every clone.
- Pre-discovery: ATLAS images of 2024 December 9 (12:34:55.1 and 12:39:46.7 UT, Haleakala, 0.96 lunar distances) and December 10 08:05:13.7 UT (Mauna Loa) show it before the first report; positions lie within 1.3″ and 0.55″ of JPL orbit 5. Adding the 8 new positions moves the flyby by only 2.0 km (0.8σ).

## Measured
- Closest approach 0.0010897 au ± 3 km on 2024 December 8 (v∞ = 4.7 km/s).
- Ho = 27.79 ± 0.09 from 10 ATLAS o-band detections, so HV ≈ 27.9-28.3 and D ≈ 6-16 m for pV = 0.25-0.05; colours c - o = 0.25 ± 0.22 and o - i = 0.25 ± 0.30 fit every taxonomic class.
- No radiation pressure: area-to-mass < 7 × 10⁻⁴ m²/kg (radiation-pressure coefficient 1, A1 ≥ 0, Δχ² = 4).

## Inferred
- Since the flyby it is a horseshoe-like Earth co-orbital: it shares Earth's path around the Sun and does not circle Earth (no clone is ever geocentrically bound). Its 2019-2033 turn comes close to a quasi-satellite loop (|λ - λ⊕| ≲ 17°, near the kinematic bound 2e ≈ 16°).
- Not a space-age rocket stage: between 1957 and the flyby no clone came within 0.037 au (14 lunar distances) of Earth, even for stage-like radiation pressure.

## Confidence
The flyby, the reversal in 2024 and the next reversal in 2099 hold in every clone. The fate after 2099 is a probability set by the unmeasured A2 (63% of clones stay co-orbital to 2200; 57-78% under other size priors). Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
The fit used for the clones omits the 8 new positions (they move the flyby by 0.8σ; the later evolution is set by A2). Pan-STARRS, ATLAS-Teide and TESS were not searched for pre-discovery images.

## Open questions
- Astrometry before the May 2033 and 2034 approaches (V ≈ 23.7 and 23.2; the clones spread by 0.9-1.5′ and 1.2-2.7′ along track) can measure A2 to about (1-2) × 10⁻¹³ au d⁻², which decides the fate after 2099.
- A spectrum or simultaneous colours to fix its taxonomic class and test a lunar origin.

## Skydex entries tested
None. No Skydex entry covers this object (searched the full findings ledger on 2026-12-11).

## Reproduce
Method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104224. All inputs are public.

## Corrections
