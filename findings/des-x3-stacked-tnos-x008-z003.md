---
id: des-x3-stacked-tnos-x008-z003
name: "X008 and Z003"
batch_count: 2
short_description: "Two faint bodies beyond Neptune, seen by adding up images of a supernova field; one followed across two years"
subtitle: "Candidates · stacked DECam images of the Dark Energy Survey's field X3, 2013–2014"
claim: "Two candidate uncatalogued bodies beyond Neptune, about V 25.5 and 25.2, show in public DECam images when each night's exposures are shifted along their motion and added: X008 on 10 nights of 2013 and 2014 (a 52.4 au, e 0.32, i 18.8°), found blind by two separate searches, and Z003 on 9 nights of 2013 (a 83 au, e 0.54, i 33°). Both reported to the Minor Planet Center, not designated."
claim_type: discovery in archival images
status: candidate
kind: trans-neptunian-object-candidates
uat:
  - Trans-Neptunian objects
  - Kuiper belt
  - Astrometry
moving: true
discoverer: "Sergiy Usatyuk (@Rasbora1337)"
discovered_date: "2026-12-21"
viewer: solar-orbit
identifiers:
  - "X008 (working name; trkSub in the attached ADES file; Z008 in the search of 2013)"
  - "Z003 (working name; trkSub in the attached ADES file)"
coords:
  ra_deg: 37.085346
  dec_deg: -4.711439
  epoch_mjd: 56924.225000
images:
  cutouts:
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/x008_2014-09-23_whole.webp
    label: "X008 · 2014-09-23 · all 19 exposures added along its motion · strength 12.0"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/x008_2014-09-23_half1.webp
    label: "X008 · same night · half 1, 5 exposures · strength 8.3"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/x008_2014-09-23_half2.webp
    label: "X008 · same night · half 2, 14 other exposures · strength 9.2"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/x008_2014-09-23_held-still.webp
    label: "X008 · same night · 18 exposures held still, for comparison · smeared, strength 4.6"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/x008_2013-10-10_whole.webp
    label: "X008 · 2013-10-10, a year earlier, found blind by the search of 2013 · 8 exposures · strength 8.9"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/z003_2013-10-10_whole.webp
    label: "Z003 · 2013-10-10 · all 8 exposures added along its motion · strength 11.1"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/z003_2013-10-10_half1.webp
    label: "Z003 · same night · half 1, 3 exposures · strength 7.9"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/z003_2013-10-10_half2.webp
    label: "Z003 · same night · half 2, 5 other exposures · strength 8.7"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tnos-x008-z003/z003_2013-10-10_held-still.webp
    label: "Z003 · same night · all 8 exposures held still, for comparison · smeared, strength 4.5"
    crosshair: [0.5, 0.5]
  fov_arcsec: 16.1
  scale_label: "16″ · north up, east left · fixed light subtracted"
summary_rows:
  - label: X008
    value: "a 52.36 ± 0.25 au · e 0.318 · i 18.81°"
    dim: "about the Sun; q 35.7 au, 46.7 au from the Sun · barycentric a 52.27 · 2013 and 2014"
  - label: Z003
    value: "a 83.2 ± 0.2 au · e 0.536 · i 33.07°"
    dim: "about the Sun; q 38.6 au, 38.6 au from the Sun · barycentric a 82.98 · one season, 113 days"
  - label: nights
    value: "X008 9 of 10 claimed confirmed · Z003 9 of 15"
    dim: "none refuted; tests on unused nights: X008 found 2, missed 0; Z003 found 1, missed 0"
  - label: 2036
    value: "X008 0.47° · Z003 0.90° (limit 0.2°)"
    dim: "neither orbit is good for ten years; past 0.2° from 2031 and 2025"
  - label: MPC
    value: "positions submitted 2026-12-21"
    dim: "10 positions on 5 nights each; pending, not designated"
  - label: next
    value: "2027-10-15: X008 RA 52.84°, Dec -0.72° · Z003 RA 62.23°, Dec -8.24°"
    dim: "95 % within 280″ and 686″ along their paths"
viewer_data:
  export_pill: "Candidates · two faint bodies beyond Neptune · stacked archival DECam images"
  orbits_file: findings/code/des-x3-stacked-tnos-x008-z003/orbits.json
  el:
    a: 52.356339
    e: 0.318299
    i: 18.80601
    node: 139.907533
    peri: 341.044455
    M0: 308.027798
    n: 0.002601658
    epoch: 2457000.5
  obs_jd:
  - 2456564.776328
  - 2456575.799334
  - 2456576.633590
  - 2456890.819260
  - 2456924.704671
  - 2456943.773335
  - 2456949.644719
  - 2456973.573295
  - 2456980.595348
  - 2457001.569095
reproduce:
  command: null
  files:
    - path: findings/code/des-x3-stacked-tnos-x008-z003/X008_W84.psv
      label: "ADES (PSV): X008's 10 positions on 5 nights sent to the Minor Planet Center; names of submitter and measurer are placeholders"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/X008_W84.xml
      label: "The same as ADES XML"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/Z003_W84.psv
      label: "ADES (PSV): Z003's 10 positions on 5 nights sent to the Minor Planet Center; names of submitter and measurer are placeholders"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/Z003_W84.xml
      label: "The same as ADES XML"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/what_is_sure.md
      label: "What is sure and what is not: every claimed night, the tests, 2014 foretelling 2013, the chance of two bodies, the orbits and their regions, brightness"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/nights.csv
      label: "Every night the check looked at, both bodies: verdict and why, strengths and levels, places; for the test nights, the region and when it was committed"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/orbits_with_errors.json
      label: "The orbits with errors from different choices of nights, the region by year, each night left out, X008's two years joined"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/orbits.json
      label: "The orbits for the viewer"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/exposures.csv
      label: "Every exposure behind every position: band, true mid-exposure time, programme, observers as in the header and as credited"
    - path: findings/code/des-x3-stacked-tnos-x008-z003/acknowledgements.md
      label: "The providers' acknowledgement texts, verbatim"
  repo: null
  data_inputs: "NSF NOIRLab Astro Data Archive: DECam InstCal images of DES supernova field X3, 2013–2014 (exposures.csv); DES DR2 star magnitudes through the Astro Data Lab; Gaia DR3"
credit:
  observed_by: "The Dark Energy Survey and its supernova programme (2012B-0001, PI J. Frieman) with DECam on the Blanco 4-m telescope at Cerro Tololo (W84); Z003's earliest night, 2013-07-15, not among the positions sent, by programme 2013A-0618, whose principal investigator we could not identify. Observers as the image headers name them: NFM, SK, DT, D.James, HW, AA, JM, JH, NM, Steve Kent, Rich Kron, Andres Plazas, James Annis, Christopher Davis, F Sobreira, A Carnero, A. Elliot, H.Spinka, K.Grabowski, A.Elliott, C.DAndrea, D.Gangkofner, Ting Li, Christina Krawiec, Dominik Gangkofner, Chris DAndrea, M.Schubnell, R.Cawthon, R.Ogando, C Lidman, SMK, RGK, AEE, JD, MST, HS, Josh Frieman, Erin Sheldon, Felipe Menanteau, Brian Nord, March, Buckley-Geer, Zhang. Many headers give initials, kept as written; one, DJJ, was written out by the check as D.James, as other headers of the survey give that name. Every exposure's header string is in exposures.csv. Images from the Astro Data Archive at NSF NOIRLab; star places from Gaia DR3."
  measured_by: "AI agent sessions directed by the poster"
  found_by: "AI agent sessions directed by the poster: X008 by a search of 2014 and again, blind, by a search of 2013; Z003 by the search of 2013; both checked by a separate session with separately written programs"
data:
  survey: "Dark Energy Survey, supernova field X3 (DECam InstCal, griz); one night of programme 2013A-0618"
  release: "Public archive images as served in December 2026"
  usage_rules: "Public archive data; acknowledgements required (acknowledgements.md)"
known_check:
  date: "2026-12-21"
  sources:
    - "Minor Planet Center's checker within 30′ (1,598,234 objects): at X008 on 2014-11-18 the nearest is 2016 EH32 at 5.6′, at X008 on 2013-10-10 2013 TL263 at 1.9′, at Z003 on 2013-10-10 2013 RF98 at 5.5′; nothing within 1′; slower than 8″ an hour only (437360) 2013 TV158, 2013 RF98, 2013 TH159, catalogued, measured elsewhere in the same images. Controls: (437360) 2013 TV158 back 0.6″ and 2013 RF98 back 0.5″ from their measured places."
    - "JPL small-body identification, half-box 3′: no match at X008 (2014-11-18), Z003 (2013-10-10); at X008 (2013-10-10) only 2013 TL263 1.9′ away, moving 25″ an hour; the controls (437360) 2013 TV158 and 2013 RF98 back 0.6″ and 0.4″. IMCCE SkyBoT within 10′: at X008 (2014-11-18) 2016 EH32 (MB>Middle) 5.6′, 2009 VM128 (MB>Outer) 6.4′, 2011 AJ22 (MB>Outer) 7.1′; at X008 (2013-10-10) 2013 TL263 (MB>Cybele) 1.9′, 2013 TC279 (MB>Inner) 3.4′, 2000 FR19 (MB>Outer) 3.6′; at Z003 (2013-10-10) 2013 RF98 (KBO>SDO) 5.5′, 2004 XL122 (MB>Middle) 8.1′; the controls back 0.06″ and 0.25″."
    - "Minor Planet Center files on this disk, read by the check: neither body in the orbit file of 2026-12-20; in the file of unlinked observations of 2026-12-21 (8,926,810 lines) nothing near X008's path; 9 lines (3 tracklets of 2019–2025) lie near Z003's path, which has widened to minutes of arc by then, all of magnitude 21.8 to 22.2, about three magnitudes brighter than Z003."
    - "The survey's published tables (Bernardinelli et al. 2020, 316 bodies and 33 of other searches; 2022, 814 rows): no orbit like Z003's; one near X008's a, e, i, 2014 UK277, has its node 78° away; the control TV158 is listed and came back where measured."
    - "Skydex at commit c789e5fe of 2026-12-21: 1,934 entries and their files; no dated position, orbit or name of either."
  result: "Neither body is catalogued or in any public list found. What the survey's team has not published cannot be known from here."
reported_to: "Minor Planet Center, 2026-12-21: X008 as submission 2026-12-21T14:46:42.639_0000CRNX, Z003 as 2026-12-21T14:46:44.189_0000CRNY (10 positions on 5 nights each, W84); pending, not designated"
---

## Plain-language summary

Two small worlds beyond Neptune, too faint for single images, appear when all the images of a night are shifted along their slow motion and added. X008 is seen in two years, 2013 and 2014; Z003 over four months of 2013.

## Introduction

This is the same field and method as our entries on [X003 and X004](https://skydex.org/des-x3-stacked-tnos-x003-x004), [Y004 and Y002](https://skydex.org/des-x3-stacked-tnos-y004-y002) and [X011](https://skydex.org/des-x3-stacked-tno-x011). X008 was found by the search of November 2014 and found again, blind, by a separate search of the season of 2013; Z003 was found by that search of 2013. Three more bodies of the 2013 search are not reported and are not in this entry.

## Methods

A separate session, with separately written programs, checked every claimed night at its claimed place in two ways, a stack along the motion and measurements in the raw exposures, against planted stars and 2,000 random places. It then tested each body on nights nobody had used, committing where it had to be before fetching the images. All software was written and run by AI agents directed by the poster.

## Results

| | X008 | Z003 |
|---|---|---|
| Claimed nights: confirm, open, refuted | 9, 1, 0 | 9, 6, 0 |
| Test nights: found, missed, undecided | 2, 0, 2 | 1, 0, 3 |
| Orbit nights | 10, over two years | 9, over 113 days |
| a about the Sun (95 %) | 52.4 (51.9–52.9) au | 83.2 (82.9–83.6) au |
| Perihelion | 35.7 au | 38.6 au |
| Region 2027 / 2036 | 0.16° / 0.47° | 0.38° / 0.90° |

The seven nights of 2014 alone put X008 on its 2013 nights inside a region 1.5 by 29″ (99 %); every 2013 place lies inside, 3.7 to 4.2″ from its centre. The chance that the two years are two bodies is 7 in 100,000. Z003's test decided on one night of 4; its open nights mostly cannot decide.

## Discussion

X008's orbit rests on two years but is not good for ten: its 2036 region passes the 0.2° limit in 2031. Z003's rests on one season: its region passed 0.2° in 2025 and reaches 1° in 2039, so it should be seen again before then, best in 2026–27.

Neither was found blind by the check, which looked where the claims put them; X008 was found blind twice, by the searches of 2014 and 2013. Brightness rests on assumed colours. The survey's own team has the same images; its tables do not list either. Every night and doubt is in `what_is_sure.md`.
