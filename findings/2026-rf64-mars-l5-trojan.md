---
id: 2026-rf64-mars-l5-trojan
name: '2026 RF64: a small near-Earth asteroid that is currently a Trojan of Mars at L5, outside the Eureka family'
short_description: A 20-45 m near-Earth asteroid found in 2026 that trails Mars by about 60°, on an orbit unlike any known Mars Trojan
subtitle: Amor NEA · H 25.65 · a 1.5242 au · e 0.267 · i 7.40° · Mars L5 Trojan in 100/101 clones, 0/101 with Mars massless · AI-assisted
claim: 'The near-Earth asteroid 2026 RF64 (discovered by Pan-STARRS on 2026 September 11; 20 of 21 MPC observations over 33 days, JPL orbit 5) is a Trojan of Mars at the trailing L5 point. Its mean longitude relative to Mars librates about L5 with a period of about 1,340 years, between 276° and 307° from 1600 to 2500. It is at L5 today in 100 of 101 clones from the JPL covariance, 100 of 101 from the MPC orbit, 70 of 101 with the JPL uncertainties tripled, and 21 of 21 clones run with a second integrator. JPL Horizons trajectories agree with mine to within 0.2° over 1600-2500. With Mars made massless, 0 of 101 clones librate. The present Trojan spell began about 9,000 years ago and ends in about 7,000 years (clone medians). Over ±200,000 years the clones spend a median 23% of the time at L5, 10% at L4 and 31% on horseshoe orbits around both points. It is not a Eureka-family object: its e of 0.27 and i of 7.4° lie outside the ranges of all 16 L5 Mars Trojans in the MPC list (e 0.02-0.12, i 18.6-31.3°), none of which is a near-Earth asteroid. At 20-45 m it is about six times smaller than the smallest of them. The same screen of all 3,188 catalogued asteroids with a = 1.47-1.58 au recovers all 18 MPC-listed Mars Trojans, none of which librates when Mars is made massless, and turns up no new L4 Trojan with a usable orbit.'
claim_type: new dynamical classification
status: candidate
kind: near-earth-asteroid-co-orbital
moving: true
discoverer: '@ncvedi'
discovered_date: '2026-12-15'
viewer: solar-orbit
coords:
  ra_deg: 351.0037333
  dec_deg: -18.9327000
  epoch_mjd: 61286.46575
identifiers:
- 2026 RF64
- K26R64F
- JPL SPK-ID 54655024
images:
  figure: findings/assets/2026-rf64-mars-l5-trojan/figure.webp
  figure_caption: 'Top: mean longitude of 2026 RF64 minus that of Mars over ±20,000 years, nominal JPL orbit (blue) and 30 of 100 covariance clones (grey), with the Sun and all eight planets. It is librating about L5 now (between roughly -5,000 and +7,000 years for the nominal orbit) and on horseshoe orbits around both L4 and L5 either side. Middle: the same orbits with Mars made massless drift steadily and never librate. Bottom: share of 101 JPL-orbit clones (blue) and 101 MPC-orbit clones (aqua) in a librating tadpole at L5 (solid) or L4 (dotted) over ±200,000 years.'
summary_rows:
- label: resonance
  value: Mars L5 Trojan now, 100/101 JPL and 100/101 MPC clones
  dim: 'λ − λ_Mars 276-307° over 1600-2500 · libration period ~1,340 yr · 70/101 with 3σ errors · 21/21 with IAS15'
- label: control
  value: Mars made massless → 0/101 clones librate
  dim: 'all 18 MPC-listed Mars Trojans → 0/18 · whole screen: 1 of 3,188 objects librates without Mars'
- label: orbit
  value: a 1.52419 au · e 0.2671 · i 7.397°
  dim: 'heliocentric, JD 2461200.5 TDB (JPL #5) · q 1.117 au · Q 1.931 au · σ(a) 0.0004 au · Earth MOID 0.115 au'
- label: arc
  value: 33 days, 20 of 21 observations
  dim: 2026-09-03 to 2026-10-06 · Pan-STARRS discovery 2026-09-11 · JPL condition code 7, MPC U 6
- label: how long
  value: L5 spell from ~9,000 yr ago to ~7,000 yr ahead
  dim: 'clone medians; 10-90%: began 83,000-3,300 yr ago, ends +2,200 yr to beyond +200,000 yr'
- label: recovery
  value: V 25.7 on 2026-12-15 and fading; 3σ ≈ 20″
  dim: next brighter than V 26 only in 2058 · no Rubin alerts on the path Jul-Dec 2026
- label: family
  value: not Eureka family
  dim: 'e 0.27 and i 7.4° against e 0.02-0.12 and i 18.6-31.3° for every MPC-listed L5 Trojan · H 25.65, D ≈ 20-45 m'
viewer_data:
  export_pill: Mars L5 Trojan · a = 1.524 AU · e = 0.27
  el:
    a: 1.524190993690746
    e: 0.2671341131484602
    i: 7.396973672681804
    node: 353.4015137617714
    peri: 11.55461988643307
    M0: 301.1442643083953
    epoch: 2461200.5
  obs_jd:
  - 2461286.96575
  - 2461286.97721
  - 2461287.00030
  - 2461294.91296
  - 2461294.92310
  - 2461294.93324
  - 2461295.06099
  - 2461295.06181
  - 2461301.74330
  - 2461301.74847
  - 2461301.75364
  - 2461301.75883
  - 2461302.75212
  - 2461302.75391
  - 2461302.75570
  - 2461302.75748
  - 2461303.93147
  - 2461303.94514
  - 2461303.95875
  - 2461319.66912
  - 2461319.68281
reproduce:
  command: 'cd findings/code/2026-rf64-mars-l5-trojan/pipeline && bash run_all.sh'
  files:
  - path: findings/code/2026-rf64-mars-l5-trojan/README.md
    label: Set-up, inputs and the order of the steps
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/run_all.sh
    label: Whole pipeline, about 1.5 h on 4 cores
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/common.py
    label: REBOUND set-up from Horizons states and vectorised heliocentric elements
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/screen.py
    label: WHFast test-particle integration, optional massless Mars
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/libration.py
    label: The libration test (one side of 180°, at least two full cycles)
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/clones.py
    label: JPL covariance clones
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/clones_mpc.py
    label: MPC covariance clones
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/ias15_check.py
    label: Second-integrator check
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/horizons_check.py
    label: JPL Horizons check, 1600-2500
  - path: findings/code/2026-rf64-mars-l5-trojan/pipeline/fink_rf64.py
    label: Rubin alert search along the predicted path
  - path: findings/code/2026-rf64-mars-l5-trojan/data/results.json
    label: Every number in this write-up
  data_inputs: 'JPL SBDB query API (3,188 orbits with 1.47 < a < 1.58 au) and SBDB API (cov=mat) fetched 2026-12-15; MPC get-obs and get-orb; JPL Horizons (DE441 planet states, small-body elements); Fink LSST conesearch API'
credit:
  observed_by: 'Pan-STARRS (F52 discovery 2026 September 11, F51), Mount Lemmon Survey (G96), V06 and H21, via the MPC'
  measured_by: '@ncvedi (orbit integrations; AI-assisted)'
  found_by: '@ncvedi (AI-assisted screen of 3,188 catalogued asteroids near the orbit of Mars)'
data:
  survey: MPC astrometry; JPL SBDB and MPC orbits and covariances; JPL Horizons
  release: 'JPL orbit solution 5 (2026-11-06); MPC orbit fitted 2026-11-05'
known_check:
  date: '2026-12-15'
  sources: [MPC List of Martian Trojans (18 objects; fetched 2026-12-15), Pan and Gallardo 2024 co-orbital catalogue (arXiv:2410.20015), Christou et al. 2025 A&A 698 A42 (arXiv:2502.16231), de la Fuente Marcos and de la Fuente Marcos 2021 MNRAS (arXiv:2101.02563), de la Fuente Marcos et al. 2024 A&A (2023 FW14; arXiv:2403.04061), Connors et al. 2005 PSS 53 617, Carruba et al. 2026 CeMDA, arXiv API (Mars with trojan, co-orbital or quasi-satellite, to 2026-12-14), Wikipedia Mars trojan list, web search for 2026 RF64, Skydex findings]
  result: 'No source names 2026 RF64. It was designated in September 2026, after every catalogue above was compiled. The MPC list has 2 L4 and 16 L5 Mars Trojans, all with e ≤ 0.16 and none a near-Earth asteroid. No Skydex finding mentions it.'
reported_to: 'Not yet reported.'
---

## Evidence

- **Screen.** I took JPL SBDB orbits for all 3,188 catalogued asteroids with 1.47 < a < 1.58 au and brought them to JD 2461200.5 TDB with IAS15. I then integrated them ±20,000 years as test particles: REBOUND WHFast with a 4-day step, the Sun and the eight planet-system barycentres from JPL Horizons (DE441), sampled every 10 years. Every object is checked for a librating tadpole episode. In such an episode φ = λ − λ_Mars stays on one side (L4: 0-180°, L5: 180-360°), and its 150-year running mean turns back at least four times by 3° or more, which is two full cycles. Periods below 900 years come from planetary encounters, not the resonance, and are dropped.
- **Validation.** All 18 MPC-listed Mars Trojans librate for the whole ±20,000 years, with periods of 1,297-1,510 years: 1999 UJ7 and 2023 FW14 at L4, and Eureka and 15 others at L5. In a ±200,000-year run, 1999 UJ7, 2023 FW14, Eureka and 1998 VF31 stay at their points throughout. The screen also reproduces the transient Mars Trojans in the literature: 2016 NZ55 and 2016 QY10 are at L4 in 101 of 101 clones, as Pan and Gallardo (2024) list them, and 1999 ND43 is at L4 in 41 of 101 clones, matching Connors et al. (2005), who found it alternating between horseshoe and Trojan motion.
- **Control.** I re-ran everything with Mars's mass set to zero. Without Mars, none of the 18 known Trojans librates. Across all 3,188 objects, 28 librate today with Mars (the 18 plus 10 others) and only 1 without Mars (2014 UM115, which is therefore not claimed). Over the full ±20,000 years, 67 objects have at least one episode with Mars and 8 without.
- **Clones.** For the 46 objects flagged by a looser first cut, I drew 100 clones each from the JPL covariance and re-ran them with and without Mars. 2026 RF64 is at L5 today in 100 of 101 clones with Mars and in 0 of 101 without.
- **Robustness for 2026 RF64.** 100 of 101 clones from the MPC's own orbit and covariance are at L5 today. So are 70 of 101 clones with the JPL covariance inflated threefold in σ. Re-running the nominal orbit and 20 clones with IAS15 (adaptive step) puts all 21 at L5 today, with periods of 1,256-1,725 years. φ computed from JPL Horizons osculating elements, which use JPL's own integrator and force model, matches my nominal run to within 0.17° (rms 0.05°) every 5 years from 1600 to 2500.
- **Extra sightings.** I searched the Rubin alert stream through Fink's LSST conesearch along the predicted path, in 0.05-day windows, from 2026 July 10 to December 15. This was 1,581 searches covering the time when 2026 RF64 was brighter than V 24.5 before and after discovery. None returned an alert. No Rubin alert at all lies within 30′ of the path on any of the 159 nights, so Rubin either did not observe those fields or did not send alerts from them. The same query returns a known alert used as a check.

## Measured

- Osculating heliocentric elements at JD 2461200.5 TDB (JPL #5, 2026-11-06): a 1.524191 ± 0.000393 au, e 0.267134, i 7.3970°, Ω 353.4015°, ω 11.5546°, M 301.144°; q 1.1170 au, Q 1.9314 au. The MPC orbit gives a 1.524205 ± 0.000214 au. H 25.65, so D ≈ 20-45 m for albedos of 0.25-0.05. Earth MOID 0.115 au.
- Libration about L5: φ between 276.5° and 307.2° from 1600 to 2500 (Horizons), with a period of 1,336 years (median of the JPL clones; 1,215-1,720). Over the whole present spell the nominal orbit reaches φ = 180-329°.
- Present spell, JPL clones: began a median 8,970 years ago (10-90%: 83,100 to 3,300 years ago) and ends a median 7,350 years from now (10-90%: 2,200 years to beyond 200,000 years; 26 of 100 clones are still in it at +200,000). MPC clones: began 5,570 years ago (30,600 to 3,500) and ends in 6,120 years (2,500 to 16,100).
- Over ±200,000 years, the share of time spent in each state (median across JPL clones; 10-90% in brackets): L5 23% (6-73%), L4 10% (1-27%), horseshoe 31% (6-54%), quasi-satellite 0%, and circulating or between states 21%. The MPC clones give 23%, 15%, 38%, 0% and 21%.

## Inferred

- 2026 RF64 is a transient but recurring Mars co-orbital. It is at L5 now, and in most clones it moves between L5, horseshoe orbits and L4 for at least ±200,000 years rather than being lost. Its orbit spans 1.117-1.931 au from the Sun and crosses Mars's (1.381-1.666 au). While it is a Trojan, it stays roughly 60° away from Mars.
- It is outside the Eureka family on every count. Every MPC-listed L5 Trojan has e 0.02-0.12 and i 18.6-31.3°, and none is a near-Earth asteroid. The closest analogues are the transient L4 Trojans 2016 NZ55 and 2016 QY10 (e 0.25; Pan and Gallardo 2024), and 2020 JO1 (e 0.29), which Pan and Gallardo class as "jumping" and which is at L5 today in 72 of 101 of my clones.
- At H 25.65 it is about four magnitudes fainter than the faintest MPC-listed Mars Trojan (2023 FW14, H 21.56), so about six times smaller. It was found only because it passed 0.116 au from Earth in September 2026. Between 2010 and mid-2026 it was never brighter than V 24, and it will not be again until 2058. Many more Mars Trojans this small are probably out there, and none of them has come close enough to be seen.

## Confidence

- Computed: the L5 state today holds in every independent test (JPL and MPC orbits, inflated uncertainties, two integrators and JPL Horizons) and disappears when Mars has no mass.
- Limits: the arc is only 33 days. The clones sample the linear covariance, and both orbit solutions agree, but a longer arc could still move a by more than the quoted σ. The start and end of the present spell vary between clones because encounters with Mars and Earth make the orbit chaotic over thousands of years. Neither radiation pressure nor the Yarkovsky drift was modelled. For a 20-45 m body the Yarkovsky change in a is of order 1e-4 au per 10,000 years, smaller than σ(a), but it matters for the ±200,000-year statistics.

## Left out

- **2022 TP1** (e 0.13, i 24°, close to the Eureka family) librates about L5 for the whole ±20,000 years on its nominal orbit, but it was seen for 3 days. Its σ(a) is 0.04 au, and only 1 of 101 clones librates. It is lost unless it can be linked to other observations.
- **2014 UM115** is at L4 in 79 of 101 clones, but also in 19 of 101 with Mars made massless, so the signal is not Mars's.
- One-apparition objects that are Trojans in only a minority of clones: 2012 UV158 (L4, 24 of 101; 7-day arc), 2017 BP6 (L4, 22; 5-day arc), 2022 LM2 (L5, 19; 2-day arc), 2018 XK1 (L4, 17; 9-day arc) and 2025 BX2 (L4, 15; 63-day arc).
- Already published: 2016 NZ55 (L4 from 12,100 years ago until 53,600 years ahead in all 101 clones), 2016 QY10, 1999 ND43, 2020 JO1, 2014 SA224 and 2015 CW12.
- No new L4 Trojan with a usable orbit turned up. The MPC lists two (1999 UJ7 and 2023 FW14), and Pan and Gallardo add the transient 2016 NZ55 and 2016 QY10.

## Open questions

- Recovery is urgent. On 2026 December 15, 2026 RF64 is at V 25.7 (RA 01h38m, Dec +35.6°, 129° from the Sun), with a 3σ position uncertainty of about 20″. It fades to V 26.1 by December 25 and V 26.5 by January 4, within reach of 8-10 m telescopes. Horizons shows it does not come brighter than V 26 again until September 2058, when the uncertainty will have grown to tens of degrees. If it is not recovered this winter it is effectively lost.
- Archival images from late July and August 2026 could add precovery positions: V 22.9-24.5, declination -35° to -26°. Rubin sent no alerts from there. Searching the MPC Isolated Tracklet File and survey archives for those weeks is the remaining option.
- Spectra or colours would show whether it resembles the Mars-crossers or the olivine-rich Eureka family.

## Reproduce

See `findings/code/2026-rf64-mars-l5-trojan/README.md`. `pipeline/run_all.sh` regenerates every number from the inputs in `data/` (fetched 2026-12-15) in about 1.5 hours on 4 cores. `data/results.json` collects the numbers above.

## Corrections

None yet.
