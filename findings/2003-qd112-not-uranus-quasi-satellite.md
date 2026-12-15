---
id: 2003-qd112-not-uranus-quasi-satellite
name: '2003 QD112 is not a quasi-satellite of Uranus: Saturn drives the signal, and a 276-object screen finds no new Uranus or Neptune quasi-satellite'
short_description: Proposed in 2026 as Uranus's first multi-opposition quasi-satellite, it shows the same signal with Uranus massless
subtitle: Not a Uranus quasi-satellite · Uranus massless → 101/101 clones still pass · Saturn massless → 0/101 · q = 7.95 au · no new quasi-satellite among 276 objects · AI-assisted
claim: 'The active Centaur 2003 QD112 (18 MPC observations, 2002-2007) is not a demonstrable quasi-satellite of Uranus, although a Zenodo note of 2026 November 26 (record 24554629) proposes it as the first one on a multi-opposition orbit. I reproduce the note''s result: in all 101 clones of the JPL orbit, lambda − lambda_Uranus has been within 90° since about 1.43 kyr ago and has a turning point there (at −48.6°, 317 years ago, on the nominal orbit). With Uranus made massless the same 101 of 101 clones still pass, and an IAS15 run with all eight planets as separate bodies gives the same turning points to within 4 years and 1° (−316 yr at −49.5° and +1045 yr at +5.9°, against −317 yr and +1041 yr with Uranus). With Saturn made massless, 0 of 101 pass, and the angle drifts without reversing. Each turning point follows a pass within 1.5 au of Saturn at perihelion (q = 7.95 au), which moves a across Uranus''s value (19.43 → 19.05 au at −356 yr). Saturn, not Uranus, makes the angle turn. The same control passes for the known Neptune quasi-satellite 2007 RW10 (101 of 101 clones now, 0 of 101 with Neptune massless). A clone screen of all 276 catalogued objects with a near Uranus or Neptune finds no other object that is a quasi-satellite of either planet now in most clones. 2007 RW10 remains the only current one that passes the control.'
claim_type: null-result
status: candidate
kind: outer-solar-system-candidates
moving: true
discoverer: '@ncvedi'
discovered_date: '2026-12-15'
viewer: figure
identifiers:
- 2003 QD112
- K03QB2D
images:
  figure: findings/assets/2003-qd112-not-uranus-quasi-satellite/figure.webp
  figure_caption: 'Top: lambda − lambda_Uranus, smoothed over one Uranian year, for the nominal orbit of 2003 QD112 in IAS15 runs with all eight planets (blue), with Uranus massless (orange, dashed) and with Saturn massless (green). Dotted lines mark passes within 1.5 and 1.05 au of Saturn. Middle: semimajor axis; grey line is Uranus. Bottom left: clones within 90° of Uranus now with a turning point inside that window (the Zenodo note''s test), for each model. Bottom right: the same test against Neptune for the known quasi-satellite 2007 RW10.'
summary_rows:
- label: orbit
  value: a 19.018 au · e 0.582 · i 14.49° · q 7.95 au
  dim: barycentric, JD 2461200.5 TDB · JPL #5, 18 obs 2002-08-20 to 2007-11-11, condition code 4 · Uranus a 19.186 au
- label: the claim tested
  value: within 90° of Uranus since −1.43 kyr, turning point, in 101/101 clones
  dim: reproduces Zenodo 24554629 (−1.44 kyr; turning point at −48° about 350 yr ago)
- label: control
  value: Uranus massless → 101/101 · Saturn massless → 0/101 · Jupiter massless → 0/101
  dim: QS label of my classifier 67/101 with Uranus, 99/101 without, 0/101 without Saturn
- label: cause
  value: Saturn passes at perihelion move a across Uranus's
  dim: 1.48 au at −356 yr (a 19.43 → 19.05 au) · 1.05 au at +1058 yr
- label: validation
  value: 2007 RW10 QS now in 101/101, 0/101 with Neptune massless
  dim: libration ±29° about −1°, period 6.6-7.6 kyr (published 7.5 kyr) · 2010 KR59 future QS +5.0 to +13.7 kyr in 101/101, 0/101 with Neptune massless
- label: census
  value: 276 objects, 234 with 100 clones each; no new current QS
  dim: 2012 DS85 has one Uranus-driven QS cycle at +2.6 to +3.6 kyr (101/101), as its horseshoe-QS label implies
reproduce:
  command: 'bash findings/code/2003-qd112-not-uranus-quasi-satellite/run_qd112.sh'
  files:
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/README.md
    label: Set-up, inputs and full command list for the census and the controls
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/run_qd112.sh
    label: Fetches inputs and runs the 2003 QD112 and 2007 RW10 controls, IAS15 checks and figure (about 2 minutes on 4 cores)
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/qslib.py
    label: DE440s planets, element conversions, IAS15 propagation
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/build_list.py
    label: Union of the JPL SBDB and MPC lists (276 objects)
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/make_states.py
    label: Nominal barycentric states at JD 2461200.5
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/fetch_cov.py
    label: JPL SBDB orbits and covariances
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/make_clones.py
    label: 100 covariance clones per object
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/fix_clones.py
    label: One-at-a-time propagation for short-arc objects with near-parabolic draws
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/screen.py
    label: TRACE integrator; MSCALE makes a planet massless for control runs
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/qsclass.py
    label: Quasi-satellite classifier (zero crossings of the smoothed angle between passages through 180°)
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/run_classify.py
    label: Classifier on the nominal screen
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/clone_summary.py
    label: Classifier statistics over clones
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/control.py
    label: Clones of one object with all planets and with one planet massless
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/ctrl_stats.py
    label: Control statistics, including the Zenodo note's 90° and turning-point test
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/encounters.py
    label: IAS15 run with the Sun and all 8 planets separate, optional massless planet, planet distances
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/plot_ctrl.py
    label: Control plots
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/fig_qd112.py
    label: Figure
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/census.csv
    label: Per-object results for all 276 objects
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/control_stats.json
    label: Control statistics for 2003 QD112, 2007 RW10, 2020 PG3, 2012 DS85, 2022 OU15 and 2010 KR59
  - path: findings/code/2003-qd112-not-uranus-quasi-satellite/results.txt
    label: Output of a fresh-directory run of run_qd112.sh
  data_inputs: 'JPL SBDB query API and sbdb.api (cov=mat, full-prec) queried 2026-12-15; MPC Distant.txt and get-obs for 2003 QD112 (2026-12-15); JPL DE440s.'
credit:
  observed_by: 'Discovery and follow-up observers of 2003 QD112 via the MPC (2002-2007)'
  measured_by: '@ncvedi (clone integrations and control runs; AI-assisted)'
  found_by: '@ncvedi (AI-assisted census of 276 catalogued objects near the orbits of Uranus and Neptune)'
data:
  survey: MPC astrometry; JPL SBDB orbits and covariances
  release: 'JPL orbit solution 2003 QD112 #5 (2021-04-14), as of 2026-12-15'
  usage_rules: Public data.
known_check:
  date: '2026-12-15'
  sources: [Zenodo record 24554629 (2026-11-26; 2003 QD112 as Uranus quasi-satellite), de la Fuente Marcos & de la Fuente Marcos 2012 (A&A 545, L9; 2007 RW10), de la Fuente Marcos & de la Fuente Marcos 2012 (A&A 547, L2; 2010 KR59 and three other Neptune co-orbitals), de la Fuente Marcos & de la Fuente Marcos 2014 (arXiv:1404.2898; 2002 VG131 as Uranus quasi-satellite candidate), de la Fuente Marcos & de la Fuente Marcos 2017 (arXiv:1507.07449; 2015 DB216), Alexandersen et al. 2013 (arXiv:1303.5774), Pan & Gallardo (arXiv:2410.20015; co-orbital catalogue), Wlodarczyk et al. 2022 (Bulg. Astron. J. 37, 31; 2012 DS85), Wikipedia pages for 2007 RW10 and 2001 XA255, arXiv and web search, Skydex findings (1,056 entries)]
  result: 'Zenodo 24554629 proposes 2003 QD112 as a transient quasi-satellite of Uranus, tested with clones, inflated uncertainties and an 8-planet model but not with Uranus made massless. It is the only claim on this object I found. The published quasi-satellites of these planets are 2007 RW10 (Neptune), the Uranus candidate 2002 VG131 (26-day arc) and the horseshoe-QS objects Crantor, 2012 DS85 and 2022 OH10 of Pan & Gallardo. No Skydex finding covers 2003 QD112, 2012 DS85 or a Uranus or Neptune quasi-satellite.'
reported_to: 'Not yet reported.'
---

## Evidence

- **The claim, reproduced.** Zenodo 24554629 finds 2003 QD112 within 90° of Uranus's longitude since 1.44 kyr ago in all 100 clones, with at least one turning point, ending 1.5 to 8.0 kyr from now. With 101 clones from the JPL covariance (nominal plus 100 draws) I get the window from −1.43 kyr (median) to +2.13 kyr (+1.47 to +6.09), a turning point in all 101 and three or more in 48. On the nominal orbit the angle turns at −48.6° 317 years ago, against the note's −48° about 350 years ago. My own classifier, which asks for at least one full libration cycle about 0° with no passage through 180°, labels 67 of 101 as quasi-satellites now.
- **Control 1, Uranus massless.** Rerunning the same 101 clones with Uranus's mass scaled by 10⁻⁶, all 101 are still within 90° of Uranus now with a turning point (73 with three or more), from −1.45 to +2.31 kyr. My classifier labels 99 of 101, more than with Uranus. An IAS15 run of the nominal orbit with the Sun and all eight planets as separate bodies follows the same path with and without Uranus from 1.8 kyr ago to 1.9 kyr ahead, and the turning points agree to 4 years and 1°.
- **Control 2, Saturn massless.** 0 of 101 clones have a turning point within 90° of Uranus, and my classifier labels none. The angle rises steadily through 0° (0.34-0.90° per decade, never reversing). In the IAS15 run, a stays between 18.94 and 19.18 au over ±2 kyr, always just below Uranus's value.
- **Control 3, Jupiter massless.** 0 of 101 clones pass the note's test; my classifier labels 4.
- **Mechanism.** q = 7.95 au puts every perihelion inside Saturn's orbit. In the 8-planet IAS15 run, Saturn passes 1.48 au from the object 356 years ago and moves a from 19.43 to 19.05 au, across Uranus's 19.19 au. The angle then stops falling and turns at −48.6°. A pass at 1.05 au in about 1058 years moves a back above Uranus's and causes the next turning point. a moves in steps at perihelion passages throughout ±2 kyr, as in the HD7 case, but here Saturn rather than Jupiter makes the steps.
- **Validation on a real quasi-satellite.** The same pipeline and control on 2007 RW10, the known Neptune quasi-satellite: 101 of 101 clones are quasi-satellites now, librating about −1° with half-amplitude 29° and period 6.6-7.6 kyr, from −10.4 to +10.9 kyr on the nominal orbit (published: about ±12.5 kyr, 7.5 kyr period). With Neptune massless 0 of 101; with Saturn massless 101 of 101; with Jupiter massless 101 of 101. The published prediction that 2010 KR59 will become a Neptune quasi-satellite is reproduced: +5.0 to +13.7 kyr in 101 of 101 clones, 0 of 101 with Neptune massless.
- **Census.** I took every object in the JPL SBDB with heliocentric a of 17.5-21.0 au or 28.5-31.8 au, plus 8 objects only in the MPC distant-object file: 276 objects (144 near Uranus, 132 near Neptune). All were integrated ±50 kyr on their nominal orbits. The 234 with a JPL covariance were integrated as nominal plus 100 clones from −15 to +40 kyr: 16,399 orbits for the 170 with q ≥ 5 au and 2,130 for the Jupiter-crossers (30 clones each) and short-arc objects whose draws needed one-at-a-time propagation. Each was checked against both planets.

## Measured

- 2003 QD112: JPL orbit #5 (2021-04-14), 18 observations from 2002-08-20 to 2007-11-11 (the MPC has the same 18), condition code 4. Barycentric osculating ecliptic J2000 elements at JD 2461200.5 TDB: a 19.018 au, e 0.582, i 14.49°, q 7.95 au (heliocentric a 19.0566 ± 0.0028 au, e 0.57907, q 8.0215 au). H = 10.7, which includes coma light (Jewitt 2009).
- Turning points of the smoothed angle within ±2 kyr, nominal orbit, IAS15: all planets −317 yr (−48.6°), +1041 yr (+5.9°), +1811 yr (−28.3°). Uranus massless −316 yr (−49.5°), +1045 yr (+5.9°). Saturn massless: none.
- Census results by object are in `census.csv`. Current quasi-satellite in more than half of the clones: 2007 RW10 (Neptune, 101/101), 2022 OU15 (Neptune, 78/101, a compound orbit about −38° that encloses L5 and the QS point, already described in Zenodo 24554629), 2020 PG3 (Uranus, 70/101) and 2003 QD112 (Uranus, 67/101). A quasi-satellite episode starting within 5 kyr in more than half: 2010 KR59 (Neptune, 101/101) and 2012 DS85 (Uranus, 101/101).

## Inferred

- 2003 QD112 is a Saturn-crossing Centaur whose a happens to sit near Uranus's. Saturn's kicks at perihelion make its angle with Uranus reverse. Removing Uranus changes nothing over the claimed episode, so the object is not held near Uranus by Uranus.
- **2020 PG3** is not a quasi-satellite either. My classifier flags one swing from +135° to −144° that never passes 180°. The angle has no turning point within 90° of Uranus (0 of 101 clones), and the label drops to 1, 2 and 16 of 101 with Uranus, Saturn or Jupiter massless. It is a transient, large-amplitude Uranian co-orbital shaped by Saturn as well as Uranus.
- **2012 DS85** is on a horseshoe orbit now and, in all 101 clones, makes one quasi-satellite libration cycle (±16°) from +2.60 kyr (2.56 to 2.64) to +3.61 kyr (3.35 to 3.72). It passes 0.58 au from Uranus at +2.83 kyr, then is scattered. With Uranus massless 0 of 101 do this; with Saturn or Jupiter massless 69 and 61 of 101 still do. This is the Uranus-driven transition that Pan & Gallardo's horseshoe-QS label implies. The Zenodo note gives the end of the horseshoe at +2.45 kyr. It is one cycle, not a lasting quasi-satellite.
- So no catalogued object is now a quasi-satellite of Uranus that survives the control, and 2007 RW10 is still the only current quasi-satellite of Neptune.

## Confidence

- High that the 2003 QD112 signal does not come from Uranus. It is computed: the same pass rate with and without Uranus over 101 clones, the same 8-planet trajectory, and no turning point at all once Saturn is removed. The orbit uncertainty does not matter for this. All clones agree until about +1 kyr, and the control result holds in every clone.
- The note's test and mine are geometric: they ask where the angle is and whether it turns. Neither can tell a planet's 1:1 resonance from another planet moving a across that planet's value. Objects with q inside Saturn's orbit need the massless-planet control, as do those with q inside Jupiter's (the HD7 case).
- The census rests on catalogued orbits. 42 objects have no JPL covariance (most have arcs under 60 days) and were judged on their nominal orbits only.

## Left out

- The 28 retrograde objects (i > 90°), whose 1:1 angle is defined differently. They are covered in a separate retrograde co-orbital search.
- Non-gravitational forces on 2003 QD112. It was active in 2004-2007, but outgassing changes the orbit slowly, and that cannot move Uranus's role in the controls.
- 2002 VG131, the earlier Uranus candidate. Its 6 observations over 26 days leave 52 of 101 covariance draws unbound or nearly so (e ≥ 0.99). Of the other 49, 2 are quasi-satellites now. That orbit can support no statement either way.

## Open questions

- 2026 HY22 (H = 8.0, 12 observations over 53 days, MPC uncertainty 8) is a Neptune co-orbital on its nominal orbit. Its angle librates from −127° to +29° (a compound L5-QS orbit like 2022 OU15's) and stops doing so with Neptune massless. It has no covariance, and a second-opposition orbit would show whether this holds.
- 2003 QD112 has not been observed since 2007. New astrometry would not change the control result, but it would show whether the coma is still present.

## Reproduce

Python 3 with rebound 5.2, numpy, scipy, jplephem, astropy, requests and matplotlib. `bash findings/code/2003-qd112-not-uranus-quasi-satellite/run_qd112.sh` downloads DE440s and the JPL orbits and covariances for 2003 QD112 and 2007 RW10. It draws 100 clones of each, runs the controls (TRACE, ±20 kyr, all planets and each of Uranus or Neptune, Saturn and Jupiter massless), prints the statistics, runs the IAS15 checks and makes the figure, in about 2 minutes on 4 cores. Its clones are drawn for these two objects only, so individual counts can differ by a few from the census run (a fresh run gave 101/101, 101/101, 0/101 and 0/101 for 2003 QD112; `results.txt`). The full census (all 276 objects with clones) takes about 2 hours on 4 cores; the steps are in `README.md`. Analysis was AI-assisted.

## Corrections

- 2026-12-15: first posted.
