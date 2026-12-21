---
id: des-x3-stacked-tno-x011
name: "X011"
short_description: "A faint body beyond Neptune, seen by adding up images of a supernova field, followed to 19 nights"
subtitle: "Candidate · stacked DECam images of the Dark Energy Survey's field X3, 2014–2015"
claim: "A candidate uncatalogued body beyond Neptune, about V 25.2, shows in public DECam images when each night's exposures are shifted along its motion and added: 19 nights of 2014 and 2015, 16 of them found where an orbit foretold it; a 67.1 au, e 0.34, i 29.9°, perihelion 44.3 au. Reported to the Minor Planet Center, not designated."
claim_type: discovery in archival images
status: candidate
kind: trans-neptunian-object-candidate
uat:
  - Trans-Neptunian objects
  - Kuiper belt
  - Astrometry
moving: true
discoverer: "Sergiy Usatyuk (@Rasbora1337)"
discovered_date: "2026-12-20"
viewer: solar-orbit
identifiers:
  - "X011 (working name; trkSub in the attached ADES file)"
coords:
  ra_deg: 35.671173
  dec_deg: -4.863625
  epoch_mjd: 56980.116173
images:
  cutouts:
  - src: findings/assets/des-x3-stacked-tno-x011/x011_2014-11-11_whole.webp
    label: "X011 · 2014-11-11 · all 22 exposures added along its motion · strength 13.5"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tno-x011/x011_2014-11-11_half1.webp
    label: "X011 · same night · half 1, 9 exposures · strength 10.2"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tno-x011/x011_2014-11-11_half2.webp
    label: "X011 · same night · half 2, 13 other exposures · strength 9.4"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tno-x011/x011_2014-11-11_held-still.webp
    label: "X011 · same night · all 22 exposures held still, for comparison · smeared, strength 3.5"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tno-x011/x011_2014-06-22_whole.webp
    label: "X011 · 2014-06-22, the earliest night used (programme 2014A-0239) · 12 exposures · strength 5.3"
    crosshair: [0.5, 0.5]
  - src: findings/assets/des-x3-stacked-tno-x011/x011_2015-11-18_whole.webp
    label: "X011 · 2015-11-18, a year later, where 2014 alone foretold it · 22 exposures · strength 8.7 · marks at the upper left are not the body"
    crosshair: [0.5, 0.5]
  fov_arcsec: 16.1
  scale_label: "16″ · north up, east left · fixed light subtracted"
summary_rows:
  - label: orbit
    value: "a 67.12 ± 0.02 au · e 0.340 · i 29.86°"
    dim: "about the Sun; q 44.3 au, 44.3 au from the Sun in 2014 · barycentric a 67.20 · two seasons"
  - label: nights
    value: "3 of 3 claimed confirmed · followed to 25: found 16, missed 0"
    dim: "7 could not decide (too shallow or too noisy), 1 open, 1 clouded; each region committed before the images were fetched"
  - label: 2036
    value: "region 0.194° long on 2036-12-01 (limit 0.2°)"
    dim: "narrow: 0.158 to 0.268° with one night left out; needs the 0.069″ night error the fit asks for"
  - label: MPC
    value: "positions submitted 2026-12-21 UTC"
    dim: "22 positions on 11 nights; pending, not designated"
  - label: next
    value: "2027-11-15: RA 49.010°, Dec +8.035°"
    dim: "95 % within 128″ along its path, 1″ across"
viewer_data:
  export_pill: "Candidate · a faint body beyond Neptune · stacked archival DECam images"
  orbits_file: findings/code/des-x3-stacked-tno-x011/orbits.json
  el:
    a: 67.123667
    e: 0.340466
    i: 29.861968
    node: 65.852163
    peri: 317.404998
    M0: 2.405959
    n: 0.001792217
    epoch: 2457000.5
  obs_jd:
  - 2456831.920941
  - 2456855.880474
  - 2456890.822573
  - 2456912.733969
  - 2456915.733501
  - 2456916.778112
  - 2456924.702496
  - 2456931.696101
  - 2456936.702215
  - 2456949.648568
  - 2456956.728071
  - 2456973.577234
  - 2456980.596330
  - 2456987.600960
  - 2457345.644290
  - 2457355.680708
  - 2457356.550020
  - 2457365.574532
  - 2457366.580137
reproduce:
  command: null
  files:
    - path: findings/code/des-x3-stacked-tno-x011/X011_W84.psv
      label: "ADES (PSV): the 22 positions on 11 nights sent to the Minor Planet Center; names of reporter and measurer are placeholders"
    - path: findings/code/des-x3-stacked-tno-x011/X011_W84.xml
      label: "The same as ADES XML"
    - path: findings/code/des-x3-stacked-tno-x011/what_is_sure.md
      label: "What is sure and what is not: every night, why the undecided ones decide nothing, chances, the weak nights, the orbit, 2036"
    - path: findings/code/des-x3-stacked-tno-x011/nights.csv
      label: "Every night looked at, in the order followed: region and when it was committed, verdict and why, strengths and levels, places"
    - path: findings/code/des-x3-stacked-tno-x011/orbits_with_errors.json
      label: "The orbit with errors from different choices of nights, the 2036 region against the error common to a night, each night left out"
    - path: findings/code/des-x3-stacked-tno-x011/orbits.json
      label: "The orbit for the viewer"
    - path: findings/code/des-x3-stacked-tno-x011/exposures.csv
      label: "Every exposure behind every position: band, true mid-exposure time, programme, observers as in the header and as credited"
    - path: findings/code/des-x3-stacked-tno-x011/acknowledgements.md
      label: "The providers' acknowledgement texts, verbatim"
  repo: null
  data_inputs: "NSF NOIRLab Astro Data Archive: DECam InstCal images of DES supernova field X3, 2014–2015 (exposures.csv); DES DR2 star magnitudes through the Astro Data Lab; Gaia DR3"
credit:
  observed_by: "The Dark Energy Survey and its supernova programme (2012B-0001, PI J. Frieman) with DECam on the Blanco 4-m telescope at Cerro Tololo (W84); the two earliest nights, 2014-06-22 and 2014-07-16, not among the positions sent, by programme 2014A-0239 (SUDSS, PI M. Sullivan). Observers as the image headers name them: C. Smith, A. De Cia, S. Kent, R. Kron, A. Plazas, E. Luque, B. Santiago, D. James, J. Annis, C. Davis, D. Capozzi, A. Kim, H. Spinka, K. Grabowski, A. Elliott, K. Bechtol, E. Buckley-Geer, C. D'Andrea, D. Gangkofner, T. Li, C. Krawiec, L. Clerkin, N. Kuropatkin, D. Brout, E. Neilsen, J. Aleksic, K. Romer, A. Palmese, C. Bonnett, A. Zenteno, R. Das, D. Nagasawa. Five of these names are written out by us from initials or surnames in the headers, after other headers of the survey: D. James (DJJ), A. Zenteno (A.Z), K. Bechtol (Bechtol), E. Buckley-Geer (Buckley-Geer), C. D'Andrea (C.DAndrea); every exposure's header string is in exposures.csv. Images from the Astro Data Archive at NSF NOIRLab; star places from Gaia DR3."
  measured_by: "AI agent sessions directed by the poster"
  found_by: "AI agent sessions directed by the poster; checked and followed by a separate session with separately written programs"
data:
  survey: "Dark Energy Survey, supernova field X3 (DECam InstCal, griz); two nights of programme 2014A-0239"
  release: "Public archive images as served in December 2026"
  usage_rules: "Public archive data; acknowledgements required (acknowledgements.md)"
known_check:
  date: "2026-12-21"
  sources:
    - "Minor Planet Center's checker at X011's place on 2014-11-19 UTC, 1,598,234 objects, within 30′: nothing within 8′; the nearest, 2018 PZ41 (8.3′), moves like a main-belt asteroid; nothing slower than 8″ an hour. Control: the catalogued (437360) 2013 TV158 came back 0.6″ from its place."
    - "JPL small-body identification, same place, half-box 3′: no match; the control came back 0.6″ from its place. IMCCE SkyBoT within 10′: 3 main-belt asteroids, nearest 8.2′, no body beyond Neptune; the control 0.06″ away."
    - "Minor Planet Center files of 2026-12-19 on this disk: the nearest catalogued orbit passes 25′ away; no line of the file of unlinked observations near its path, 2012–2026."
    - "The survey's published tables (Bernardinelli et al. 2020, 316 bodies and 33 of other searches; 2022, 814 rows): no orbit like it; the nearest place, 41′ away, is the control."
    - "Skydex at commit dbc938ef of 2026-12-21: 1,891 entries and their files; no dated position, orbit or name of X011."
  result: "X011 is not catalogued and is in no public list found. What the survey's team has not published cannot be known from here."
reported_to: "Minor Planet Center, 2026-12-21 UTC: submission 2026-12-21T03:19:17.105_0000CRJM (22 positions on 11 nights, W84); pending, not designated"
---

## Plain-language summary

A small world beyond Neptune, too faint for single images, appears when all the images of a night are shifted along its slow motion and added. Found on three nights of November 2014, it was then followed to 19 nights over two years, enough for an orbit.

## Introduction

This is the same field and method as our entries on [X003 and X004](https://skydex.org/des-x3-stacked-tnos-x003-x004) and [Y004 and Y002](https://skydex.org/des-x3-stacked-tnos-y004-y002): X011 comes from the 2014 season once its finds were linked again with mended code. Another body of that work has one season and no orbit, and is not reported.

## Methods

A first search claimed three nights. A second session, with separately written programs, confirmed them and followed X011 night by night: before each night's images were fetched it committed where X011 had to be, then searched only there, against planted stars and 2,000 random places. All software was written and run by AI agents directed by the poster.

## Results

| | |
|---|---|
| Claimed nights confirmed | 3 of 3, strength 10 to 13.5 |
| Nights followed: found, missed, undecided | 16, 0, 9 |
| Nights of 2015 tried | 7: 5 found, 2 undecided |
| Chance a found night is false or another body | 1 in 100 |
| Orbit about the Sun (95 %) | a 67.12 (67.08 to 67.17) au, e 0.340, i 29.86°, perihelion 44.27 (44.25 to 44.29) au |
| 2036 region | 0.194° long on 2036-12-01 (first posted as 0.196°, which was for 2036-11-01) |
| V (assumed colours) | about 25.2 |

The first night of 2015 found was foretold from 2014 alone; X011 lay 0.45″ from the centre of the region. Undecided, being too shallow or too noisy for a body this faint: 2013-08-12, 2014-07-13, 2014-08-28, 2014-10-30, 2014-11-04, 2015-11-02, 2015-11-12; open: 2014-10-12; clouded: 2014-10-31. The weakest night found, 2014-07-16, is not needed by the orbit.

## Discussion

The orbit rests on two seasons. A perihelion of 44 au, beyond Neptune's close reach, and a tilt of 30° make it a detached-looking orbit; its resonances were not tested. Its 2036 region passes the 0.2° limit narrowly: leaving out any one of 10 of its 19 nights, or a night error larger than about 0.072″ instead of the 0.069″ the fit asks for, takes it over. A third season would settle it.

X011 was looked for at given places, never found blind a second time; one session both checked and followed it, and no third has looked. The survey's own team has the same images and may know it; its published tables do not list it. Every night and doubt is in `what_is_sure.md`.

## Correction, 2026-12-21

The 2036 figures first posted here were computed for 2036-11-01, not for 2036-12-01 as labelled: a date mistyped in our code (MJD 64998 where 65028 was meant). On 2036-12-01 the region is 0.194° long, not 0.196°. The figures with one night left out (0.158 to 0.268°) and with a larger night error were not computed again; they belong to 2036-11-01 and should change by a per cent or so. The conclusion is unchanged: a narrow pass under 0.2°.

