---
id: 2012-yy6-mars-quasi-satellite
name: '2012 YY6: a potentially hazardous asteroid that is currently a quasi-satellite of Mars'
short_description: A near-Earth asteroid that has stayed on Mars's side of the Sun for about 500 years and will until about 2190
subtitle: Apollo PHA · H 21.3 · a 1.5252 au · e 0.681 · i 4.03° · Mars quasi-satellite in 200/200 clones · AI-assisted
claim: 'The potentially hazardous Apollo asteroid 2012 YY6 (69 MPC observations, 2012-2016, JPL orbit 18, condition code 2) is in 1:1 resonance with Mars as a quasi-satellite: its mean longitude relative to Mars has stayed within ±60° since about 1500 (nominal 1476; clones 1014-1515), reversed at +57° in about 1942, and will pass −60° and leave the quasi-satellite state in 2190, after which it circulates. All 200 covariance clones agree, as do runs with the covariance inflated threefold, with the Moon as a separate body, and with half the time step. The same pipeline reproduces the published states of Kamo`oalewa, 2010 TK7, 2020 XL5, 2013 ND15 and 2023 FW14. No paper, catalogue or Skydex entry names 2012 YY6 as a Mars co-orbital as of 2026-12-14; the only Mars quasi-satellites in the literature are 2021 FV1, 2017 XG62 and 2020 LE1 (Pan and Gallardo 2025).'
claim_type: new dynamical classification
status: candidate
kind: near-earth-asteroid-co-orbital
moving: true
discoverer: '@ncvedi'
discovered_date: '2026-12-14'
viewer: solar-orbit
coords:
  ra_deg: 40.4979083
  dec_deg: 42.9132722
  epoch_mjd: 56290.22507
identifiers:
- 2012 YY6
- K12Y06Y
- JPL SPK-ID 50621828
images:
  figure: findings/assets/2012-yy6-mars-quasi-satellite/qs_angle.webp
  figure_caption: Mean longitude of 2012 YY6 minus that of Mars, 1014-3014, nominal orbit (orange) and 100 of 200 clones (grey); lower panel heliocentric a. Shaded, the quasi-satellite phase (|φ| < 60°).
summary_rows:
- label: resonance
  value: Mars quasi-satellite, 200/200 clones
  dim: '|λ − λ_Mars| < 60° from ~1500 to 2190 · turn at +57° in ~1942'
- label: orbit
  value: a 1.52516 au · e 0.6812 · i 4.03°
  dim: heliocentric, JD 2461200.5 TDB (JPL #18) · q 0.486 au · Q 2.564 au
- label: arc
  value: 3.4 yr, 69 observations
  dim: 2012-12-29 to 2016-06-02 · condition code 2 · σ(a) 2.2e-7 au
- label: robustness
  value: same result with 3σ-inflated covariance, Moon separate, dt 0.5 d
  dim: exit year 2190 in every run; start 1014-1515 (chaotic Earth and Venus encounters)
viewer_data:
  export_pill: Mars quasi-satellite · a = 1.525 AU · e = 0.68
  el:
    a: 1.52516342332902
    e: 0.6811645525355425
    i: 4.028359372107642
    node: 22.60570243585149
    peri: 317.7920223231104
    M0: 79.26049758577294
    epoch: 2461200.5
  obs_jd:
  - 2456290.72507
  - 2456290.73657
  - 2456291.28245
  - 2456291.28958
  - 2456291.29518
  - 2456291.37096
  - 2456291.38511
  - 2456291.39469
  - 2456291.39723
  - 2456291.41179
  - 2456291.42885
  - 2456291.67963
  - 2456291.68384
  - 2456291.6886
  - 2456291.6935
  - 2456292.20325
  - 2456292.20457
  - 2456292.24935
  - 2456292.25571
  - 2456292.2621
  - 2456292.35361
  - 2456292.36667
  - 2456292.37975
  - 2456292.4659
  - 2456292.47236
  - 2456292.47822
  - 2456292.90607
  - 2456292.90775
  - 2456292.90942
  - 2456292.91109
  - 2456294.69577
  - 2456294.70137
  - 2456294.70665
  - 2456295.58705
  - 2456295.60794
  - 2456296.88777
  - 2456296.88839
  - 2456296.88901
  - 2456297.64718
  - 2456297.65284
  - 2456297.65731
  - 2456298.77433
  - 2456298.77507
  - 2456298.7758
  - 2456299.70598
  - 2456299.71031
  - 2456299.71451
  - 2456299.71843
  - 2456300.75843
  - 2456300.76248
  - 2456300.76639
  - 2456300.87912
  - 2456300.88091
  - 2456302.77223
  - 2456302.774
  - 2456302.77576
  - 2456304.74048
  - 2456304.747
  - 2456311.77115
  - 2456311.77857
  - 2456311.78599
  - 2456312.8346
  - 2456312.84515
  - 2456312.85571
  - 2457537.75843
  - 2457537.75993
  - 2457537.76143
  - 2457541.75535
  - 2457541.75915
reproduce:
  command: python3 findings/code/2012-yy6-mars-quasi-satellite/clones.py "2012 YY6" M 200 1000 yy6.npz && python3 findings/code/2012-yy6-mars-quasi-satellite/qs_phase.py yy6.npz 60
  files:
  - path: findings/code/2012-yy6-mars-quasi-satellite/eph.py
    label: DE440s planet states and vectorised elements
  - path: findings/code/2012-yy6-mars-quasi-satellite/clones.py
    label: Covariance clones and REBOUND MERCURIUS integration
  - path: findings/code/2012-yy6-mars-quasi-satellite/qs_phase.py
    label: Quasi-satellite phase and turning points
  - path: findings/code/2012-yy6-mars-quasi-satellite/README.md
    label: How to rerun (needs de440s.bsp from JPL)
  data_inputs: JPL SBDB API (sstr=2012 YY6, cov=mat); JPL DE440s; MPC get-obs
credit:
  observed_by: Pan-STARRS (F51) discovery and follow-up observers via the MPC
  measured_by: '@ncvedi (clone integrations; AI-assisted)'
  found_by: '@ncvedi (AI-assisted census of 2,518 catalogued asteroids near the semimajor axes of Venus, Earth and Mars)'
data:
  survey: MPC astrometry; JPL SBDB orbit and covariance
  release: JPL orbit solution 18 (2021-04-15)
known_check:
  date: '2026-12-14'
  sources: [Pan and Gallardo 2025 co-orbital catalogue (arXiv:2410.20015), Carruba et al. 2026 terrestrial-planet co-orbitals (CeMDA), Connors et al. 2005 Mars co-orbital survey, Christou et al. 2021 MNRAS Mars co-orbitals, arXiv API, Wikipedia quasi-satellite and Mars trojan lists, Zenodo, web search, Skydex findings and pull requests, MPC get-obs, JPL SBDB]
  result: 'No mention of 2012 YY6 as a co-orbital anywhere; no new MPC observations since 2016-06-02; no Skydex finding or pull request.'
reported_to: 'Not yet reported.'
---

## Evidence

- Census: JPL SBDB orbits of all 2,518 catalogued asteroids with a within 2% of Venus, Earth or Mars, integrated ±1000 yr (REBOUND MERCURIUS, Sun and planets from DE440s). 175 are co-orbital now; every well-observed Earth and Venus case is already published, so the search narrowed to Mars.
- 2012 YY6: 200 clones from the JPL covariance (epoch 2014-06-21), Sun, eight planets, MERCURIUS with a 1-day step, sampled every 0.5 yr over 1014-3014. Every clone keeps |λ − λ_Mars| < 60° from at least 1515 to 2190 and turns on both sides of 0°.
- Checks: 3× inflated covariance (200 clones), Earth and Moon as separate bodies (200), 0.5-day step (200), and 50 clones over ±10,000 yr. Exit is 2190 in every run.
- Validation with the same code: Kamo`oalewa is a quasi-satellite from 1893 to 2351; 2010 TK7, 2020 XL5 and 2023 FW14 are L4 tadpoles; 2013 ND15 is a Venus L4 tadpole; Eureka and nine Eureka-family objects are L5 tadpoles.

## Measured

- Osculating heliocentric elements at JD 2461200.5 TDB (JPL #18): a 1.525163 au, e 0.681165, i 4.0284°, Ω 22.606°, ω 317.792°, M 79.260°; q 0.486 au, Q 2.564 au. H 21.3 (D about 150-350 m).
- During the quasi-satellite phase a stays within 1.521-1.526 au against Mars's 1.5237 au.

## Inferred

- A transient quasi-satellite, like most known Earth quasi-satellites. The orbit crosses those of Mercury, Venus and Earth, and close approaches to Earth and Venus (0.04-0.10 au) make the capture date uncertain; the exit in 2190 is the same in every clone.
- It would be the fourth Mars quasi-satellite named, after 2021 FV1, 2017 XG62 and 2020 LE1 (Pan and Gallardo 2025).

## Open questions

- No observations since 2016. The next good apparition would tighten the orbit, though σ(a) is already 2.2e-7 au.
- Two one-opposition objects, 2024 WA14 and 2024 TY11, look like long-lived Mars quasi-satellites in their clones but have 24- and 31-day arcs; they are not claimed here.
