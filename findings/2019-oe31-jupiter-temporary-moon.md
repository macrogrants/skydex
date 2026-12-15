---
id: 2019-oe31-jupiter-temporary-moon
name: '2019 OE31 will be a temporary moon of Jupiter from 2094 to 2107, with four close passes'
short_description: An active asteroid near Jupiter's orbit will be bound to Jupiter for 12.5 years and swing past it four times
subtitle: Bound to Jupiter 2094 Oct 22 - 2107 Apr 4 · 4 pericentres at 0.11-0.32 au · 1000/1000 clones · JPL Horizons agrees · Jupiter switched off → 0/500 · AI-assisted
claim: 'The active quasi-Hilda asteroid 2019 OE31 (H = 14.6, JPL orbit #3, 39 observations 2019-2020) will be temporarily captured by Jupiter. It enters 3 Hill radii (1.06 au) on 2093 August 14, is bound to Jupiter (two-body Jovicentric energy below zero) from 2094 October 22 to 2107 April 4, and leaves 3 Hill radii on 2108 July 31. While bound it passes Jupiter four times, at 0.140 au (2096 March), 0.324 au (2099 April), 0.124 au (2102 January) and 0.114 au (2105 June), on a Jovicentric orbit with a 0.24-0.39 au, e 0.15-0.62 and inclination 90-130°, and spends 8.6 years inside the Hill sphere. All 1,000 clones drawn from the JPL covariance give the same capture, with the bound interval 12.41-12.50 years long and the same four pericentres. JPL Horizons, with JPL''s own integrator and perturbers, gives 2094 October 20 to 2107 April 5. With Jupiter''s mass set to zero when the object arrives in 2093, all 500 clones make one pass at 0.455 au and leave, and none makes two pericentres. Adding non-gravitational forces up to ten times those JPL fits for the active quasi-Hilda comet 129P moves the exit by up to 2 years and leaves 3 or 4 pericentres. A screen of 27,041 catalogued comets and asteroids, 1700-2350, recovers the published captures of 111P, 82P, 147P, P/1996 R2 and 2002 GV28 with the published dates. I found no paper or catalogue that names 2019 OE31 as a past or future temporary satellite of Jupiter.'
claim_type: new dynamical prediction
status: candidate
kind: jupiter-temporary-capture
moving: true
discoverer: '@ncvedi'
discovered_date: '2026-12-15'
viewer: figure
identifiers:
- 2019 OE31
- K19O31E
images:
  figure: findings/assets/2019-oe31-jupiter-temporary-moon/figure.webp
  figure_caption: 'Top left: path of 2019 OE31 around Jupiter from 2093.5 to 2109 in the frame that rotates with Jupiter (Sun to the left), nominal JPL orbit with all planets (blue), the same orbit with Jupiter''s mass set to zero in 2093.5 (orange, dashed), and 2002 GV28, whose capture falls in the same years (aqua). Solid circle: Hill sphere (0.355 au); dotted: 3 Hill radii. Top right: distance from Jupiter, nominal and 5-95% range of 1,000 covariance clones (narrower than the line); shading marks the bound interval. Bottom right: eccentricity of the osculating orbit around Jupiter; below 1 the object is bound. Bottom left: share of clones that are bound and make at least two pericentres inside 3 Hill radii, with Jupiter and with Jupiter switched off.'
summary_rows:
- label: orbit
  value: a 4.381 au · e 0.100 · i 5.22° · q 3.94 au · T_J 3.006
  dim: heliocentric, JD 2461200.5 · JPL #3 (2021-10-22), 39 obs 2019-06-10 to 2020-09-12, condition code 3 · H 14.64, about 5-7 km if albedo 0.05-0.10
- label: capture
  value: bound 2094 Oct 22 - 2107 Apr 4 (12.45 yr), 4 pericentres
  dim: inside 3 R_H 2093 Aug 14 - 2108 Jul 31 · pericentres 0.140, 0.324, 0.124, 0.114 au · 8.6 yr bound inside the Hill sphere · Jovicentric i 90-130°
- label: clones
  value: 1000/1000 bound, 1000/1000 with 4 pericentres
  dim: bound 12.41-12.50 yr (full range) · start 2094.802-2094.807 · closest 0.113-0.115 au
- label: control
  value: Jupiter switched off in 2093.5 → 0/500 with 2+ pericentres
  dim: single pass at 0.455 au, never inside the Hill sphere
- label: independent check
  value: JPL Horizons, bound 2094 Oct 20 - 2107 Apr 5
  dim: same four pericentres (2096.19, 2099.26, 2102.02, 2105.49)
- label: past
  value: 2013 Oct 1 at 0.0171 au, bound 2010 Sep - 2015 Sep, one pericentre
  dim: a temporarily captured flyby, 500/500 clones · also 1945 Nov 24 at about 0.002 au (nominal), one pericentre
- label: census
  value: 27,041 objects, 1700-2350; 86 checked on JPL Horizons, 1900-2150
  dim: recovers 111P, 82P, 147P, P/1996 R2 and 2002 GV28 captures; besides 2019 OE31, the other new-looking cases are in 1907-1918 or on short arcs
reproduce:
  command: 'bash findings/code/2019-oe31-jupiter-temporary-moon/run_all.sh work'
  files:
  - path: findings/code/2019-oe31-jupiter-temporary-moon/README.md
    label: Set-up, method, capture criteria and the order of the steps
  - path: findings/code/2019-oe31-jupiter-temporary-moon/run_all.sh
    label: Full pipeline, catalogue query to figure (about 25 minutes on 4 cores)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/hz.py
    label: JPL Horizons vector queries (planet states and Jovicentric trajectories)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/screen.py
    label: WHFast screen of all 27,041 objects, 1700-2350, logging passes within 1.5 Hill radii
  - path: findings/code/2019-oe31-jupiter-temporary-moon/candidates.py
    label: Objects bound to Jupiter inside the Hill sphere in the screen
  - path: findings/code/2019-oe31-jupiter-temporary-moon/multi.py
    label: Objects with two or more Jovicentric minima within 15 years
  - path: findings/code/2019-oe31-jupiter-temporary-moon/make_hzlist.py
    label: Hits to check on JPL Horizons
  - path: findings/code/2019-oe31-jupiter-temporary-moon/hz_classify.py
    label: Horizons trajectories 1900-2150 and capture classification
  - path: findings/code/2019-oe31-jupiter-temporary-moon/tccount.py
    label: Capture criteria (3 Hill radii, pericentre count, bound time inside the Hill sphere)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/clones.py
    label: IAS15 covariance clones, with an option to switch Jupiter off at a given date
  - path: findings/code/2019-oe31-jupiter-temporary-moon/clone_stats.py
    label: Clone statistics
  - path: findings/code/2019-oe31-jupiter-temporary-moon/ngtest.py
    label: Non-gravitational force test (129P-type A1, A2, scaled ±1 and ±10)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/fig.py
    label: Figure
  - path: findings/code/2019-oe31-jupiter-temporary-moon/inputs/oe31_sbdb.json
    label: JPL SBDB orbit and covariance of 2019 OE31 (queried 2026-12-15)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/inputs/gv28_sbdb.json
    label: JPL SBDB orbit and covariance of 2002 GV28 (queried 2026-12-15)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/results/clone_stats.txt
    label: Clone statistics (future capture, 2013 and 1945 passes, control, 2002 GV28)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/results/hz_classify.out
    label: Horizons classification of the 86 screen hits
  - path: findings/code/2019-oe31-jupiter-temporary-moon/results/hzscan2.json
    label: All Horizons episodes inside 3 Hill radii for the 86 objects
  - path: findings/code/2019-oe31-jupiter-temporary-moon/results/cands.json
    label: Screen hits bound inside the Hill sphere (84 objects)
  - path: findings/code/2019-oe31-jupiter-temporary-moon/results/ngtest.out
    label: Non-gravitational test output
  data_inputs: 'JPL SBDB query API (moid_jup < 1 au, 2.7 < T_J < 3.3; 26,525 asteroids and 520 comets) and sbdb.api with cov=mat and full-prec, queried 2026-12-15; JPL Horizons vectors and osculating elements (DE441 planets), queried 2026-12-15.'
credit:
  observed_by: 'Discovery and follow-up observers of 2019 OE31 via the MPC (2019-2020)'
  measured_by: '@ncvedi (clone integrations, controls and Horizons checks; AI-assisted)'
  found_by: '@ncvedi (AI-assisted screen of 27,041 catalogued comets and asteroids near Jupiter)'
data:
  survey: MPC astrometry; JPL SBDB orbits and covariances; JPL Horizons
  release: 'JPL orbit solution 2019 OE31 #3 (2021-10-22), as of 2026-12-15'
  usage_rules: Public data.
known_check:
  date: '2026-12-15'
  sources: [Ohtsuka et al. 2008 (A&A 489, 1355; arXiv:0808.2277; 147P), Emel'yanenko 2012 (Solar System Research 46, no. 3; temporary satellite captures of 97 Jupiter-family comets), Emel'yanenko 2013 (Solar System Research 47, 189; P/2010 TO20, now 467P), 'MNRAS 534, 902 (2024; temporary capture in the Sun-Jupiter system via Lagrangian coherent structures; 2002 GV28)', 'MNRAS 543, 625 (2025; spatial temporary capture; P/2010 C1 and 2014 QV343)', 'RNAAS, doi:10.3847/2515-5172/ad14f5 (2023; cometary activity on 2019 OE31)', Chandler et al. 2024 (AJ 167; arXiv:2403.09768; Active Asteroids), Project Pluto pseudo-MPEC for 2019 OE31 (2021-02-17), Wikipedia pages on quasi-Hilda comets, temporary satellites and the Active Asteroids project, OpenAlex full-text search for "2019 OE31" (2 works, the RNAAS note and Chandler et al.), Crossref, arXiv title and abstract search, MPC observations (get-obs, 2026-12-15), web search, Skydex findings (1,096 entries)]
  result: 'The published temporary satellites of Jupiter among catalogued objects are 39P, 74P, 82P, 111P, 147P, P/1996 R2, 467P (P/2010 TO20), P/2010 C1, 2002 GV28 and 2014 QV343, plus Shoemaker-Levy 9 before its impact. 2019 OE31 is not among them. The 2023 RNAAS note and Chandler et al. 2024 describe its 2013 October 1 pass at 0.017 au, which moved it from a Centaur orbit to its present one, and predict more encounters, but do not describe either the 2013 pass or a future one as a capture. The 2025 MNRAS screen covered 1950-2100, and its table of nine capture objects does not include 2019 OE31. No Skydex finding covers 2019 OE31 or a Jupiter capture.'
reported_to: 'Not yet reported.'
---

## Evidence

- **The capture, nominal orbit.** An IAS15 integration from the JPL covariance epoch (JD 2458780.5) with the Sun and the eight planet-system barycentres from JPL Horizons, sampled every 2 days, puts 2019 OE31 inside 3 Hill radii of Jupiter (1.06 au; R_H = 0.355 au) from 2093 August 14 to 2108 July 31. Its two-body energy relative to Jupiter is negative from 2094 October 22 to 2107 April 4, a continuous 12.45 years. It makes four Jovicentric pericentres: 2096 March 10 at 0.140 au, 2099 April 6 at 0.324 au, 2102 January 9 at 0.124 au and 2105 June 29 at 0.114 au. For 8.6 of the bound years it is also inside the Hill sphere.
- **JPL Horizons.** Horizons vectors and osculating elements relative to the Jupiter barycentre (centre 500@5), which use JPL's own integrator and perturber set, give the same capture: from daily vectors the Jovicentric energy turns negative on 2094 October 20 and positive on 2107 April 5, two days before and one day after my dates. The pericentres fall at 2096.19, 2099.26, 2102.02 and 2105.49 at the distances above. The Jovicentric orbit has a 0.24-0.39 au, e 0.15-0.62 and inclination 90-130°: it is polar to retrograde around Jupiter.
- **Clones.** All 1,000 clones drawn from the JPL covariance are bound, from 2094.802-2094.807 to 2107.215-2107.303, for 12.41-12.50 years. All 1,000 make exactly four pericentres inside 3 Hill radii, with the closest at 0.113-0.115 au. The orbit is well enough known that the clones do not spread: there is no close approach to Jupiter between now and 2093 (the last one was in 2013).
- **Control, Jupiter switched off.** I integrated 500 clones with Jupiter to 2093.5, when the object is 1.06 au from Jupiter and still unbound, then set Jupiter's mass to zero and continued. Every clone makes one slow pass, closest 0.455 au, never enters the Hill sphere, and leaves. None makes two pericentres. Its energy relative to Jupiter is below zero for 2.3 years in this run, purely because it moves slowly past Jupiter's position. This is why I require two or more pericentres as well as negative energy.
- **Non-gravitational forces.** 2019 OE31 has shown a tail. Its JPL orbit has no non-gravitational terms. I added radial and transverse accelerations with the parameters and g(r) law JPL fits to the active quasi-Hilda comet 129P (A1 = 1.2e-9, A2 = -2.6e-10 au/d², R0 = 5 au), with both signs and ten times as large. The capture starts on 2094.77-2094.84 in all seven runs. It ends between 2105.6 and 2109.5, with 3 or 4 pericentres.
- **The method recovers the known captures.** The screen and Horizons check, applied without tuning, return 111P (in 3 R_H 2067.0-2087.4, 6 pericentres; published 2067 Feb to 2087 Apr), 82P (2054.8-2066.0, 3 pericentres; published 2054 Nov to 2065 Oct), P/1996 R2 (1981.7-1994.9, 4; published 1980-1994), 147P (1951.7-1962.4, 2; published 1949-1961), 111P's past capture (1965.9-1986.6), 82P's (1965.5-1975.5) and 467P (2002.1-2012.5, 2). On JPL's current orbit of 2002 GV28 its capture is 2094.1-2108.8 (3 pericentres, 500/500 clones), not the 2064-2078 given in the 2024 MNRAS paper.
- **Census.** I took every catalogued comet and asteroid with Jupiter MOID below 1 au and Tisserand parameter between 2.7 and 3.3 (26,524 asteroids and 517 comets, after dropping 4 objects with orbit epochs before 1950). All were integrated with WHFast from 1700 to 2350, logging every 12-day output within 1.5 Hill radii. 84 objects are at some point bound to Jupiter inside the Hill sphere, and 277 (not counting Shoemaker-Levy 9 fragments) have two or more Jovicentric minima within 15 years. The 86 with condition code 6 or better and an event between 1895 and 2150 were recomputed from JPL Horizons trajectories (2-day steps, 1900-2150).

## Measured

- 2019 OE31: JPL orbit #3 (2021-10-22), 39 observations from 2019-06-10 to 2020-09-12, condition code 3. Heliocentric osculating elements at JD 2461200.5: a 4.3813 ± 0.00003 au, e 0.10016, i 5.221°, q 3.9425 au, T_J 3.006, Jupiter MOID 0.54 au. H = 14.64, which may include coma.
- Future capture (nominal, IAS15; clone range in brackets): in 3 R_H 2093-08-14 to 2108-07-31; bound 2094-10-22 to 2107-04-04 (12.41-12.50 yr); pericentres 0.140, 0.324, 0.124, 0.114 au; closest 0.114 au (0.113-0.115).
- 2013 pass: closest 0.01708 au (2.56 million km) on 2013 October 1.0 TDB (Horizons). Bound to Jupiter from 2010 September 30 to 2015 September 16 (4.94-4.99 yr over 500 clones; Horizons 2010 September 29 to 2015 September 17), with one pericentre.
- 1945 pass: Horizons closest 0.0020 au (300,000 km, inside Io's orbit) on 1945 November 24. Bound 1944-1947 (3.0-3.3 yr), one pericentre, in all 500 backward clones. With 2-day sampling the clones' closest distances spread from about 0.001 to 0.010 au.
- 2002 GV28 on JPL orbit #1 (2024-06-05, 10 observations 2002-2017): in 3 R_H 2094.07-2108.79, bound 2096.68-2106.31 on the nominal orbit (500/500 clones bound; 8.7-11.6 yr for 5-95%), 3 pericentres.
- Other two-pericentre events in the Horizons check, weaker than a capture inside the Hill sphere: 284P (1963.7-1976.9, 3 pericentres, closest 0.36 au, never bound inside the Hill sphere), P/2005 L1 (1907.9-1918.3, bound inside R_H 2.6 yr), 129P (1907.5-1916.0, 1.3 yr), 147P (1908.5-1918.0, 1.6 yr), 74P (2020.5-2033.0, closest 0.33 au), 2018 BJ11 (from 2141.2 to past the 2150 end of the check, bound inside R_H 1.6 yr, 108-day arc), and P/1998 VS24, P/1999 XN120, 215P, 345P and P/2026 C2 (never bound inside the Hill sphere). Full list in `results/hz_classify.out`.

## Inferred

- 2019 OE31 will be a temporary moon of Jupiter for about 12.5 years, and a loose one: its orbit around Jupiter reaches beyond the Hill sphere, as do those of 111P and 82P during their captures. Among the 86 objects I checked on Horizons for 1900-2150, only 111P (6 pericentres) makes more close passes while captured, and P/1996 R2 makes as many.
- It will share the years 2096-2106 with 2002 GV28. On current JPL orbits, Jupiter will have two temporary satellites at once.
- The 2013 pass that moved it inside Jupiter's orbit was itself a brief capture without a full loop, a "temporarily captured flyby" in the terms used for Earth's minimoons. 2019 OE31 was found six years later.
- After escaping in 2107-2108 it stays inside Jupiter's orbit (heliocentric a 4.58 au, q 4.23 au in 2112 on the Horizons orbit), so further encounters are likely.

## Confidence

- High for the 2094-2107 capture. It is a computed prediction from an orbit with no encounter in between. All clones agree to within weeks, Horizons agrees independently, the Jupiter-off control removes it, and non-gravitational forces ten times those of an active quasi-Hilda comet do not remove it.
- Moderate for the details of the 1945 pass. Before the 2013 encounter, the clones spread, and the closest distance is known only to a factor of a few.
- The capture criterion matters. Published Jupiter captures use different tests: negative energy inside the Hill sphere, or two or more pericentres inside 3 Hill radii. 2019 OE31 passes both. 39P, P/2010 C1 and 2014 QV343 make one pericentre at a time inside 3 Hill radii on JPL's current orbits, so my stricter test does not count them.

## Left out

- 2018 BJ11, whose 108-day arc (condition code 5) cannot support a prediction for the 2140s.
- Objects with condition codes 7-9 and events outside 1900-2150, which I checked only on the WHFast screen. Many single-opposition asteroids show repeated close passes there (for example 2001 FO215 around 2023 and 2015 NY42 around 2175), but their orbits cannot support a prediction.
- The screen started from catalogued orbits without non-gravitational terms. Comets were checked on JPL Horizons, which includes JPL's fitted terms, for 1900-2150 only.
- The earlier possible captures of 147P, 129P and P/2005 L1 in 1907-1918. Emel'yanenko (2012) studied 97 Jupiter-family comets over 800 years but I could not see which comets that paper names, so I do not claim them.

## Open questions

- 2019 OE31 has 39 observations from two oppositions. More astrometry, especially with its activity measured, would tighten the 1945 pass and could support a non-gravitational fit.
- Will it be bright enough to watch? At 0.1-0.3 au from Jupiter it would be within about 4° of the planet. With H = 14.6 it would be near magnitude 21 at opposition, in Jupiter's glare.

## Reproduce

Python 3 with rebound 5.2, numpy, astropy and matplotlib. `bash findings/code/2019-oe31-jupiter-temporary-moon/run_all.sh work` queries the JPL SBDB, runs the screen (about 4 minutes on 2 cores), checks the hits on JPL Horizons (about 5 minutes), runs the clone integrations and controls (about 5 minutes on 4 cores), the non-gravitational test and the figure. Catalogue orbits change, so a later run will differ slightly in the census counts. Analysis was AI-assisted.

## Corrections

- 2026-12-15: first posted.
