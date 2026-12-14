---
id: 2006-rh120-2020-cd3-minimoon-returns
name: 'Two of Earth''s first minimoons will be captured again: 2006 RH120 in 2028 and 2020 CD3 in 2044'
short_description: The first two asteroids ever seen orbiting Earth will each be briefly bound to it again, as 2024 PT5 was
subtitle: 2006 RH120 bound 2028 Jul 31 - Sep 15 · 2020 CD3 bound 2044 Mar 2 - Apr 21 · 201/201 clones each · same windows in JPL Horizons · AI-assisted
claim: 'By the energy test that gives 2024 PT5''s published capture window (two-body energy relative to the Earth-Moon barycentre below zero while within three Hill radii, 0.03 au), 2006 RH120, the first minimoon found, will be temporarily captured again from 2028 July 31 to September 15 (46 days), and 2020 CD3, the second, from 2044 March 2 to April 21 (50 days). Both are temporarily captured flybys: they stay 0.024-0.030 au away and do not complete a loop around Earth, like 2024 PT5. Both bind slightly more deeply than 2024 PT5 did (minimum energy -0.094 and -0.091 km^2/s^2 against -0.080). All 201 orbit clones agree for each, 2020 CD3''s window holds for any transverse drift up to 1e-11 au/d^2, and JPL Horizons trajectories, which use JPL''s own integrator and fitted non-gravitational model, give the same windows to the day. A census of 106 catalogued asteroids with slow Earth encounters (1900-2200) reproduces every published capture of 2006 RH120, 2020 CD3, 2022 NX1, 2022 RD2, 2024 PT5 and 2026 QQ8, and finds six earlier, shallower flybys that nobody noticed at the time. No paper or catalogue I checked calls either 2028 or 2044 event a capture; for 2044, Fedorets et al. (2020) say 2020 CD3 stays outside the Hill sphere. That is true, but 2024 PT5 also stayed outside it.'
claim_type: new dynamical prediction
status: candidate
kind: near-earth-asteroid-temporary-capture
moving: true
discoverer: '@ncvedi'
discovered_date: '2026-12-14'
viewer: figure
identifiers:
- 2006 RH120
- K06RC0H
- 2020 CD3
- K20C03D
images:
  figure: findings/assets/2006-rh120-2020-cd3-minimoon-returns/captures.webp
  figure_caption: 'Two-body energy relative to the Earth-Moon barycentre (top) and distance from it (bottom) for the nominal orbits of 2006 RH120 in 2028 (blue) and 2020 CD3 in 2044 (orange), against 2024 PT5''s published 2024 capture (grey, dashed). Time is counted from the day each object becomes bound. Below zero energy, inside 3 Hill radii, the object is temporarily captured.'
summary_rows:
- label: 2006 RH120
  value: bound 2028 Jul 31 - Sep 15 (46 d), 201/201 clones
  dim: closest 0.0271 au (10.5 lunar distances) on Aug 17-18 · min energy -0.094 km²/s² · V 23.0-23.9 near opposition · JPL #55 with fitted A1, A2, A3
- label: 2020 CD3
  value: bound 2044 Mar 2 - Apr 21 (50 d), 201/201 clones
  dim: closest 0.0245 au (9.5 lunar distances) on Mar 19-21 · min energy -0.091 km²/s² · V 25.0-25.9 · holds for any A2 in ±1e-11 au/d²
- label: reference
  value: 2024 PT5 bound 2024 Sep 30 - Nov 25 (57 d), min energy -0.080 km²/s²
  dim: published window Sep 29 - Nov 25 (de la Fuente Marcos & de la Fuente Marcos 2024)
- label: independent check
  value: JPL Horizons vectors (centre 500@3, 12 h) give the same windows to the day
  dim: Horizons uses DE441 and JPL's own non-gravitational model; my runs use REBOUND IAS15 from DE421
- label: census
  value: 106 asteroids with slow Earth encounters 1900-2200, 14 with any capture
  dim: every published capture reproduced; 6 earlier unnoticed shallow flybys (1971-2021)
reproduce:
  command: 'mkdir -p out && python3 findings/code/2006-rh120-2020-cd3-minimoon-returns/energy_detail.py "2006 RH120" 2461900 2462100 && python3 findings/code/2006-rh120-2020-cd3-minimoon-returns/energy_detail.py "2020 CD3" 2467200 2468300'
  files:
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/README.md
    label: Set-up (DE421 via de421 + jplephem 1.2) and full command list
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/mmsim.py
    label: DE421 states, constants, orbital elements to state vectors
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/mmsim2.py
    label: REBOUND IAS15 model (Earth and Moon separate, J2, GR, radiation pressure, A2 drift) and capture test
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/run_v2.py
    label: Census of all 106 objects, 1900-2200
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/run_clones.py
    label: 200 covariance clones (A1 only)
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/run_clones_rx.py
    label: 200 covariance clones with fitted A1 and A2
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/run_a2fine.py
    label: Clones over a grid of transverse drift A2
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/energy_detail.py
    label: Nominal energy and distance through a window, EMB- and Earth-centred
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/agg.py
    label: Groups clone captures into events
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/summarize.py
    label: Lists census captures
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/fig.py
    label: Figure
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/orbits.txt
    label: JPL SBDB orbits of the 106 census objects (2026-12-14)
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/covel.txt
    label: Elements at each covariance epoch
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/cov.txt
    label: JPL covariance matrices of the 14 objects with captures
  - path: findings/code/2006-rh120-2020-cd3-minimoon-returns/results.json
    label: Every capture event in this write-up
  data_inputs: 'JPL SBDB API (sbdb.api, cov=mat, full-prec) and close-approach API (cad.api) queried 2026-12-14; JPL DE421; JPL Horizons API vectors for the independent check'
credit:
  observed_by: 'Catalina Sky Survey (2006 RH120 discovery, 2006) and Mount Lemmon Survey (2020 CD3 discovery, 2020); follow-up observers via the MPC'
  measured_by: '@ncvedi (orbit integrations; AI-assisted)'
  found_by: '@ncvedi (AI-assisted census of 106 catalogued asteroids with slow Earth encounters)'
data:
  survey: MPC astrometry; JPL SBDB orbits and covariances; JPL Horizons
  release: 'JPL orbit solutions 2006 RH120 #55, 2020 CD3 #27 (as of 2026-12-14)'
known_check:
  date: '2026-12-14'
  sources: [Fedorets et al. 2020 (AJ 160, 277; 2020 CD3), de la Fuente Marcos & de la Fuente Marcos 2020 (arXiv:2003.09220; 2020 CD3), Kwiatkowski et al. 2009 (2006 RH120), de la Fuente Marcos & de la Fuente Marcos 2024 and 2025 (2024 PT5), de la Fuente Marcos & de la Fuente Marcos 2025 RNAAS (2022 RD2), de la Fuente Marcos & de la Fuente Marcos 2026 RNAAS (2012 TF79), Fedorets et al. 2026 and Bolin et al. 2026 (2026 QQ8), Wikipedia pages for 2006 RH120, 2020 CD3, 2021 GM1 and Temporary satellite, web search, Skydex findings]
  result: 'No source calls the 2028 return of 2006 RH120 or the 2044 return of 2020 CD3 a capture. Wikipedia and Fedorets et al. (2020) describe the 2044 pass of 2020 CD3 as outside the Hill sphere and unlikely to capture. No Skydex finding covers either object.'
reported_to: 'Not yet reported.'
---

## Evidence

- **The capture test.** An object counts as temporarily captured while its two-body energy relative to the Earth-Moon barycentre is negative and it is within 3 Hill radii (0.0300 au), checked every 0.5 d. This is the usual definition (Granvik et al. 2012; Fedorets et al. 2017). A captured object that loops Earth at least once is an orbiter; one that does not is a flyby. With this test my code gives 2024 PT5's capture as 2024 September 30 to November 25, against the published September 29 to November 25.
- **Census.** I queried JPL's close-approach API for every Earth approach from 1900 to 2200 within 0.05 au at v∞ < 1.5 km/s, or within 0.15 au at v∞ < 0.8 km/s. That gave 108 objects; 106 have SBDB orbits. I integrated each from its covariance epoch to 1900 and to 2200: REBOUND IAS15, Sun, planets and Pluto plus Earth and Moon as separate bodies from DE421, Earth J2, solar GR, and JPL's fitted radial radiation pressure (A1). 14 objects show at least one capture.
- **Validation.** The census reproduces every published capture it should: 2006 RH120 in 2006-07 (an orbiter, 3.5 loops), 2020 CD3 until May 2020, 2022 NX1 in 1981, 2022 and 2051-52, 2022 RD2's three spells in 2043-44, 2024 PT5 in 2024 and 2084, and 2026 QQ8 in 2026 and 2059. 1991 VG is bound in February-March 1992 but 0.043 au away, so it fails the 3-Hill-radius test; it is a capture only under a looser test (de la Fuente Marcos & de la Fuente Marcos 2018). 2012 TF79's predicted February 2027 capture (de la Fuente Marcos & de la Fuente Marcos 2026) is at 0.033 au and also fails it.
- **Clones.** 200 clones drawn from each JPL covariance, plus the nominal orbit. 2006 RH120 is bound in 2028 in 201 of 201 clones, with its fitted A1 and A2 both drawn from the covariance (A3 is left out). 2020 CD3 is bound in 2044 in 201 of 201.
- **Unmeasured drift.** Metre-sized rocks feel a sideways push from sunlight (the Yarkovsky effect) that JPL has not measured for 2020 CD3. Re-running 41 clones at each of seven values from -1e-11 to +1e-11 au/d² leaves the 2044 window unchanged to within 3 days in all 287 runs. 2006 RH120's 2028 window uses its measured A2 (-4.6e-11 ± 0.7e-11 au/d²).
- **Independent check.** State vectors from JPL Horizons, centred on the Earth-Moon barycentre at 12-hour steps, give 2006 RH120 bound 2028 July 31 to September 15 and 2020 CD3 bound 2044 March 2 to April 21, the same windows as my runs. Horizons uses DE441, its own integrator and JPL's full non-gravitational model, A3 included.

## Measured

- 2006 RH120 (JPL #55, 136 observations 2006-09-11 to 2007-06-22, H 29.5, A1 1.42e-10, A2 -4.62e-11, A3 -1.18e-11 au/d²): bound 2028-07-31 to 2028-09-15 (46 d). Closest 0.0271 au (10.5 lunar distances) on 2028 August 17-18. Minimum energy -3.15e-8 au²/d² (-0.094 km²/s²) at 0.027 au; 0.12 of a loop. Horizons gives V 23.0-23.9 and solar elongation 117-158° during the capture.
- 2020 CD3 (JPL #27, 128 observations 2018-05-09 to 2020-05-20, H 31.7, A1 1.36e-10 au/d²): bound 2044-03-02 to 2044-04-21 (50 d). Closest 0.0245 au (9.5 lunar distances) on 2044 March 19-21. Minimum energy -3.04e-8 au²/d² (-0.091 km²/s²) at 0.025 au; 0.15 of a loop. V 25.0-25.9.
- For comparison, 2024 PT5 in 2024: 57 d, minimum energy -2.68e-8 au²/d² (-0.080 km²/s²) at 0.027 au.
- Earth-centred instead of barycentre-centred energy changes these windows by at most a day.

## Inferred

- Both are temporarily captured flybys of the same kind and depth as 2024 PT5. Neither enters Earth's Hill sphere (0.01 au), and neither loops Earth. They are not repeats of the 2006-07 and 2018-20 captures, when both objects orbited Earth.
- With the 1979 flyby below, 2006 RH120 has three captures in this record (1979, 2006-07 and 2028), as 2022 NX1 does (1981, 2022 and 2051-52).
- Six earlier flybys that nobody noticed at the time pass the same test in all or nearly all clones and in Horizons. All are shallower than 2024 PT5's: 2022 RD2 (1971 Nov 6-16), 2006 RH120 (1979 Jun 8 - Jul 8), 2022 BX5 (1989 Nov 6 - Dec 8, the deepest at -1.98e-8 au²/d², from an 18-day arc), 2009 BD (2010 Jun 6-24, during its observed arc), 2021 GM1 (2021 May 19 - Jun 4) and 2022 BX5 again (2021 Dec 11-22). The last three are only 7-26% as deep as 2024 PT5.

## Confidence

- Computed: all 201 clones of each object, robust to unmeasured drift for 2020 CD3, and the same windows from JPL's own trajectories. The orbit uncertainty is small at these ranges: across the clones the start of each window moves by about a day.
- Judgment: whether a shallow flyby like this counts as a "minimoon" is a matter of definition. Under the 3-Hill-radius test, the stricter of the two in common use, both events qualify exactly as 2024 PT5 did.

## Left out

- Longer-range recaptures that the clones agree on but that cannot be predicted. Without sideways drift, 2020 CD3 is recaptured in 2082-83 for about 300 days in all 201 clones (26% loop Earth at least once). 2026 QQ8 is recaptured in 2106-07 in all 201, and 2006 RH120 returns around 2060. Adding a sideways drift of only ±2e-13 au/d², far below what metre-sized rocks are expected to have, removes the 2082 and 2106 captures in most clones. With 2006 RH120's measured A2, the 2060 return disappears. These are possibilities, not predictions.
- Captures found in fewer than about 60% of clones, such as 2022 RD2 in 2083, 2022 NX1 in 2075-76 and 2026 TQ128.
- 2020 OB7 and 2021 EN5, which have no SBDB elements.

## Open questions

- 2006 RH120 will be V 23.0-23.9 near opposition during its 2028 capture, within reach of the Rubin Observatory and of 4-8 m telescopes. Recovering it would test this prediction and sharpen its non-gravitational parameters for the next return.
- The 2044 capture of 2020 CD3 will be faint (V 25-26). Measuring its Yarkovsky drift would decide whether the 2082 deep recapture happens.

## Reproduce

See `findings/code/2006-rh120-2020-cd3-minimoon-returns/README.md`. Inputs are the JPL SBDB orbits and covariances fetched on 2026-12-14 (`orbits.txt`, `covel.txt`, `cov.txt`). The two key windows take a few minutes with `energy_detail.py`. The 200-clone runs take 5-15 minutes each. `results.json` lists every event above.

## Corrections

None yet.
