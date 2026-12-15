---
id: 2025-xn6-earth-quasi-satellite
name: '2025 XN6: a small asteroid that its December 2025 flyby put on a quasi-satellite path around Earth'
short_description: A 4-9 m asteroid that a December 2025 flyby probably made Earth's newest quasi-satellite
subtitle: Aten NEA · H 29.2 · a 0.9978 au · e 0.404 · i 2.98° · Earth quasi-satellite in 339/501 clones (68%) · 0/501 with Earth massless · AI-assisted
claim: 'The 4-9 m near-Earth asteroid 2025 XN6 (21 MPC observations over 8 days, 2025 December 15-23, JPL orbit 3) was put on an Earth quasi-satellite path by its 2025 December 13 flyby at 0.0029 au (1.1 lunar distances). The flyby raised its semimajor axis from 0.9887 to 0.9980 au, slowing its drift relative to Earth about fivefold with its mean longitude 47° behind Earth''s. In 339 of 501 covariance clones (68%) its mean longitude then swings across Earth''s and back, turning on both sides of 0° within ±60°, which is the quasi-satellite signature. For the nominal orbit the turns are at +42.6° in 2100 and −40.7° in 2182, and JPL Horizons reproduces both to 0.1°. In 95% of the 339 the quasi-satellite phase lasts past 2203 (median 2325). With Earth and the Moon made massless the same 501 clones give 0 quasi-satellites: the angle keeps drifting past Earth. The share is 70-73% for transverse Yarkovsky drifts of ±1e-12 and ±3e-12 au/d². The object was discovered after the data cut-offs of the two 2026 Earth co-orbital censuses (Alessi & Jedicke 2026; Fenucci et al. 2026), and no paper, catalogue, web page or Skydex entry I checked calls it a co-orbital. The 8-day arc is the main uncertainty. It is V 22.5-23.7 near opposition on 2026 December 15-21, so a recovery now would decide the case.'
claim_type: new dynamical classification
status: candidate
kind: near-earth-asteroid-co-orbital
moving: true
discoverer: '@ncvedi'
discovered_date: '2026-12-15'
viewer: figure
coords:
  ra_deg: 57.1751583
  dec_deg: 17.7317361
  epoch_mjd: 61024.24601
identifiers:
- 2025 XN6
- K25X06N
- JPL SPK-ID 54567261
images:
  figure: findings/assets/2025-xn6-earth-quasi-satellite/figure.webp
  figure_caption: 'Mean longitude of 2025 XN6 minus that of Earth (top: full model; middle: Earth and Moon massless) and heliocentric semimajor axis (bottom), 1900-2400. Blue: nominal JPL orbit; grey: 100 of the 500 covariance clones. Dotted line: the 2025 December 13 flyby. With Earth''s gravity the angle turns back on both sides of 0° (quasi-satellite); without it the angle keeps drifting.'
summary_rows:
- label: resonance
  value: Earth quasi-satellite in 339/501 clones (68%)
  dim: 'turns both sides of 0° within ±60° · nominal turns +42.6° (2100), −40.7° (2182) · phase ends after 2203 in 95% (median 2325)'
- label: entry
  value: 2025 Dec 13 flyby at 0.0029 au (1.1 lunar distances)
  dim: a 0.9887 → 0.9980 au · left at λ − λ⊕ = −47°, drifting about five times slower
- label: control
  value: Earth and Moon massless → 0/501
  dim: angle drifts through 0° near 2058 and on past Earth; no turn
- label: Yarkovsky
  value: 70-73% at A2 = −3, −1, +1, +3 × 10⁻¹² au/d²
  dim: 201 clones each
- label: independent check
  value: JPL Horizons trajectory gives the same turns
  dim: 2100.4 (+42.6°) and 2182.2 (−40.7°); my model matches Horizons positions to within 4e-7 au through 2105
- label: orbit
  value: a 0.99781 au · e 0.4036 · i 2.985°
  dim: JPL #3, epoch JD 2461200.5 · 21 obs, 2025 Dec 15-23 · condition code 6 · σa 7.8e-5 au
- label: recover now
  value: V 22.5-23.7, 2026 Dec 15-21, near opposition
  dim: RA 08h02m→05h42m, Dec +17° to +18° · 3σ along-track 1.9-2.8°, across-track 0.2″
viewer_data:
  export_pill: Earth quasi-satellite candidate · 68% of clones · since the 2025 flyby
  el:
    a: 0.9978113623643307
    e: 0.4035698506310822
    i: 2.984989124600009
    node: 262.0826391568301
    peri: 66.87954410161255
    M0: 240.6983443236459
    epoch: 2461200.5
  obs_jd:
  - 2461024.74601
  - 2461024.75895
  - 2461024.77187
  - 2461024.93235
  - 2461024.93300
  - 2461025.65495
  - 2461025.65674
  - 2461025.65853
  - 2461025.66031
  - 2461026.65127
  - 2461026.67008
  - 2461026.68889
  - 2461026.69446
  - 2461026.69982
  - 2461026.70518
  - 2461026.71054
  - 2461026.81355
  - 2461026.81455
  - 2461026.81552
  - 2461032.79771
  - 2461032.88597
reproduce:
  command: 'python3 findings/code/2025-xn6-earth-quasi-satellite/clones.py sbdb_2025XN6.json 500 2025 0 1 1 2597997.25 out && python3 findings/code/2025-xn6-earth-quasi-satellite/clones.py sbdb_2025XN6.json 500 2025 0 1 -1 2378482.0 out && python3 findings/code/2025-xn6-earth-quasi-satellite/analyse_clones.py out 2025XN6 60'
  files:
  - path: findings/code/2025-xn6-earth-quasi-satellite/README.md
    label: Set-up (DE440s, REBOUND 5.2.4, REBOUNDx 5.1.0) and full command list
  - path: findings/code/2025-xn6-earth-quasi-satellite/qslib.py
    label: DE440s states, element conversions, resonant angle and the two QS classifiers
  - path: findings/code/2025-xn6-earth-quasi-satellite/screen.py
    label: Census of 1,568 objects (Earth-Moon barycentre model), with a massless-Earth switch
  - path: findings/code/2025-xn6-earth-quasi-satellite/analyse_screen.py
    label: Census episodes, zero-crossing classifier
  - path: findings/code/2025-xn6-earth-quasi-satellite/analyse_screen2.py
    label: Census episodes, libration (turning-point) classifier
  - path: findings/code/2025-xn6-earth-quasi-satellite/flag_new.py
    label: Cross-match with the 2026 censuses and known quasi-satellites
  - path: findings/code/2025-xn6-earth-quasi-satellite/clones.py
    label: Covariance clones, Earth and Moon separate, GR, optional massless Earth and Yarkovsky drift
  - path: findings/code/2025-xn6-earth-quasi-satellite/analyse_clones.py
    label: Quasi-satellite phases per clone
  - path: findings/code/2025-xn6-earth-quasi-satellite/check_horizons.py
    label: Model against JPL Horizons positions
  - path: findings/code/2025-xn6-earth-quasi-satellite/horizons_check.py
    label: Resonant angle from Horizons' own trajectory
  - path: findings/code/2025-xn6-earth-quasi-satellite/itf_match.py
    label: Search of the MPC Isolated Tracklet File along the line of variations
  - path: findings/code/2025-xn6-earth-quasi-satellite/fig.py
    label: Figure
  - path: findings/code/2025-xn6-earth-quasi-satellite/sbdb_2025XN6.json
    label: JPL SBDB record with covariance (orbit 3), fetched 2026-12-15
  - path: findings/code/2025-xn6-earth-quasi-satellite/census_flagged.json
    label: Every census episode (libration classifier) with its literature flag
  - path: findings/code/2025-xn6-earth-quasi-satellite/results.json
    label: Every number in this write-up
  data_inputs: 'JPL SBDB query API (a 0.96-1.04 au, 1,568 objects) and SBDB API (cov=mat) queried 2026-12-15; JPL DE440s; JPL Horizons vectors, elements and observer ephemerides; MPC get-obs; MPC Isolated Tracklet File (2026-12-15)'
credit:
  observed_by: 'Pan-STARRS (F51, F52; discovery 2025 December 15) and follow-up from Catalina (V06), Cerro Tololo (807) and Mauna Kea (T12, T14), via the MPC'
  measured_by: '@ncvedi (orbit integrations; AI-assisted)'
  found_by: '@ncvedi (AI-assisted census of 1,568 catalogued asteroids with a = 0.96-1.04 au)'
data:
  survey: MPC astrometry; JPL SBDB orbit and covariance; JPL Horizons
  release: 'JPL orbit solution 3 (2026-01-09)'
known_check:
  date: '2026-12-15'
  sources: [Alessi & Jedicke 2026 (arXiv:2604.13296 v1 and v2; SBDB as of 2025 Nov 19), Fenucci et al. 2026 (arXiv:2605.27683; ESA NEOCC co-orbital list of 2026 Jan 16), de la Fuente Marcos & de la Fuente Marcos papers on 2025 PN7 and other Earth quasi-satellites, arXiv API (all:"2025 XN6"; abs:quasi-satellite, newest first), Wikipedia Quasi-moon page, web search, MPEC 2025-Y18, MPC get-obs, Skydex findings]
  result: 'No source calls 2025 XN6 a co-orbital or quasi-satellite. It was discovered on 2025 December 15, after the 2025 November 19 SBDB snapshot of Alessi & Jedicke, and it is not in Fenucci et al.''s list of known Earth co-orbitals. The only Skydex co-orbital entry on a similar object is 2024 XP16 (a horseshoe-like co-orbital). The MPC holds no observations after 2025 December 23.'
reported_to: 'Not yet reported.'
---

## Evidence

- **Census.** I took every object in JPL's Small-Body Database with a = 0.96-1.04 au (1,568 objects, 2026-12-15) and integrated the nominal orbits from 1776 to 2326. The model was REBOUND IAS15 with the Sun, the planets and the Earth-Moon barycentre from DE440s. I used the angle φ = λ − λ⊕ between the heliocentric mean longitudes of the asteroid and the Earth-Moon barycentre, smoothed over one year. A quasi-satellite phase means φ turns back at least once on each side of 0° without passing 180°.
- **Validation.** The census recovers all eight Earth quasi-satellites that Wikipedia lists as current: 164207 Cardea, 277810 (2006 FV35), 2013 LX28, 2014 OL339, Kamo`oalewa, 2022 YG, 2023 FW13 and 2025 PN7. It also recovers the past episodes of 2003 YN107 (2001-04) and 2020 PP1 (1971-2010). 2025 PN7 comes out quasi-satellite from 1968 to 2073; the published span is the 1960s to 2083.
- **Control on the whole census.** I reran all 1,568 objects with the Earth-Moon barycentre made massless. Under the libration classifier 26 objects show a quasi-satellite phase in the real run and 1 in the control (2025 UK9, a 2-day arc). Under a looser zero-crossing classifier the counts are 121 and 0.
- **New objects.** Of the 26, six are not in the 2026 censuses or the known lists. Four have arcs of 0-5 days and phases in the past (2019 JH7, 2017 CB36, 2022 BY39) or an assumed orbit (2010 NT134, a = 1 fixed). 2000 SG344 has only a 1.3-year episode during a close approach in 2125. 2025 XN6 is the only one with a long phase that starts now.
- **Clones.** I drew 500 clones from the JPL covariance (epoch 2025-12-19, after the flyby) and kept the nominal orbit too. The model had the Sun, eight planets, Pluto, and Earth and Moon as separate bodies (DE440s), with solar GR (REBOUNDx), IAS15, sampled every 5 days from 1799 to 2401. 339 of 501 clones (68%) are in a quasi-satellite phase that contains 2026 December 15. The angle turns on both sides of 0° within ±60°, 2 to 8 times. Every clone stays within 60° of Earth's longitude until 2040; 98% do until 2060 and 76% until 2100.
- **Control on the clones.** The same 501 clones with Earth and the Moon massless give 0 quasi-satellites now. Five show a phase that starts after 2226, long after the present. Without Earth's gravity the nominal angle drifts through 0° in 2058 and past +60° in 2096, with no turn.
- **Yarkovsky.** I re-ran 201 clones at each of four transverse drifts standing in for A2: −3, −1, +1 and +3 × 10⁻¹² au/d², about the size expected for a body this small. 142, 146, 144 and 144 of 201 are quasi-satellites (70-73%), against 68% with no drift.
- **Independent check.** I took JPL Horizons' own heliocentric osculating elements for 2025 XN6 (orbit 3) and the Earth-Moon barycentre, 1950-2400 at 20-day steps. They give the same turning points, 2100.4 at +42.6° and 2182.2 at −40.7°. Horizons uses DE441, its own integrator and 16 large asteroids. My nominal orbit agrees with Horizons' barycentric positions to within 4e-7 au at five dates from 2028 to 2105.

## Measured

- JPL orbit 3 (2026-01-09): 21 observations, 2025-12-15 to 12-23, condition code 6. At JD 2461200.5: a 0.9978114 ± 0.0000777 au, e 0.40357 ± 0.00016, i 2.9850 ± 0.0014°, Ω 262.0826°, ω 66.8795°, M 240.698°; q 0.595 au, Q 1.400 au. H 29.20 ± 0.28.
- Earth approaches from JPL: 2025 Dec 13 at 0.00287 au (v∞ 12.8 km/s); 2026 Dec 12 at 0.0177 au (3σ range 0.0156-0.0199); 2027 Dec 12 at 0.051 au; 2028 Dec 11 at 0.088 au.
- Nominal orbit in this model: φ −46.7° and a 0.99699 au on 2026-12-15. φ crosses 0° near 2058, turns at +42.6° (2100), crosses back near 2140, turns at −40.7° (2182) and leaves past +60° in 2229. During the phase a stays within 0.9924-1.0028 au, and the distance from the Earth-Moon barycentre is 0.04-1.67 au.

## Inferred

- About 4-9 m across for albedos 0.25-0.05 (3-10 m including the ±0.28 uncertainty in H). That would make it one of the smallest known Earth quasi-satellites, near 2025 SC (H 30.1).
- With e = 0.40 it is a high-eccentricity quasi-satellite like 2014 OL339 (e 0.46) and 2006 FV35 (e 0.38). Seen from Earth it traces a large retrograde loop each year while the centre of that loop swings slowly from one side of Earth to the other.
- The flyby captured it; it does not circle Earth. Before December 2025 it was an ordinary Aten drifting about 6° a year relative to Earth (a 0.9887 au); afterwards it drifts about 1.2° a year.

## Confidence

- Computed: 68% of covariance clones (70-73% with Yarkovsky drift), 0% with Earth massless, and the same nominal turns from JPL Horizons.
- The other third of the clones: in 71 the angle drifts past +60° around 2060-2100 without turning back. In 39 it turns once at about +40° and leaves below −60° (2077-2170), a single loop. In the rest the angle wanders below 0° and leaves before crossing it. What decides the split is how well the 2025 flyby geometry is known, and that rests on an 8-day arc.
- Judgment: I call this a candidate until the arc is extended. The two 2026 censuses define a quasi-satellite as φ librating about 0°, and that holds here in two-thirds of the clones.

## Left out

- 2024 XP16, which the census flags as a single turn at Earth after its 2024 flyby; it already has a Skydex entry as a horseshoe-like co-orbital.
- Single-turn events in other new objects (2026 MH, 2020 GE, 2026 FU, 2019 TK5, 2021 VH2 and others). Each is a close encounter that flips a across 1 au once, not a libration.
- 2010 NT134, whose quasi-satellite phase is an artefact of its assumed orbit (a fixed at 1 au, 2-day arc).
- Radial radiation pressure (A1). For a body this size it changes the effective a by about 1e-7 au, far below the clone spread.

## Open questions

- 2025 XN6 passed Earth again on 2026 December 12 at 0.018 au and is now near opposition. It is V 22.5 on Dec 15, 22.7 on Dec 17, 23.1 on Dec 19 and 23.7 on Dec 21, moving from RA 08h02m to 05h42m at Dec +17° to +18°. The 3σ uncertainty is 1.9-2.8° along the track and 0.2″ across it. The rate falls from 0.57°/h on Dec 15 to 0.08°/h on Dec 21, so a single Rubin field or a deep wide-field search could cover it. A one-year arc would shrink the uncertainty enough to settle the quasi-satellite question.
- No MPC Isolated Tracklet File observation from 2026-11-20 to 12-14 lies within 0.3° of the line of variations. That says little: only 5 ITF observations fall within 3° of the predicted path in that window, because the object was within 45° of the Sun until December 9.

## Reproduce

See `findings/code/2025-xn6-earth-quasi-satellite/README.md`. Inputs are the JPL SBDB record fetched on 2026-12-15 (`sbdb_2025XN6.json`) and DE440s from JPL. The census takes about 5 minutes on 4 cores, and each 125-clone chunk takes 1-2 minutes. `results.json` lists every number above.

## Corrections

None yet.
