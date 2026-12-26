---
id: gaia-dr4-5601383548728752128-black-hole-candidate
name: "A candidate black hole of about 8 Suns beside a Sun-like star"
short_description: "A Sun-like star is pulled by an unseen body of about 8 Suns (5.7 to 15.6), weighed with Gaia and photographs since 1897"
subtitle: "Gaia DR4 5601383548728752128 · G = 13.3 · 394 parsecs · 34 photographs of 1897 to 1992"
claim: "Black hole candidate: the path of Gaia DR4 5601383548728752128, an ordinary dwarf much like the Sun, is bent by something that gives no light. From Gaia alone the unseen body could weigh anything from 0.8 to 31 Suns. Together with its places on 34 free photographs of 1897 to 1992 it weighs 5.7 to 15.6 Suns (99.7%), best about 8, and at least 5.2 with all errors of the photographs doubled. A black hole is the simplest explanation. No telescope has tested this orbit yet. It predicts that in January 2027 the star moves away from us at 43 km/s (95%: 37 to 45.5)."
claim_type: "candidate: weight of the unseen partner of a star whose bent path was already in Gaia's tables"
status: candidate
kind: dark-companion
uat:
  - Stellar mass black holes
  - Astrometric binary stars
  - Compact objects
moving: false
discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-25"
viewer: figure
coords:
  ra_deg: 116.701491
  dec_deg: -28.121365
  epoch_mjd: 57936.4
identifiers:
  - "Gaia DR4 5601383548728752128"
  - "Zenodo doi:10.5281/zenodo.25654473"
images:
  cutout: null
  figure: "findings/assets/gaia-dr4-5601383548728752128-black-hole-candidate/figure.png"
  figure_caption: "(a, b) Distance of the star from Gaia's straight path, north and east. Grey dots: single photographs. Black: our averages. Open circles: a blind checker's averages, drawn 1.3 years later. Blue triangles: other catalogues; those of 1967 and 1993 serve in one test only. Red line: best orbit with an unseen body of 8 Suns. Dashed grey: with 1.4 Suns. (c) How much the misfit grows for each weight, without the old photographs (dotted), with the checker's places (dashed) and with ours (red). (d) Speed away from us: Gaia's single passes, the two best orbits, and the 95% range to expect (band and diamond). (e) Mean distance of 88 other stars from their own Gaia paths on the Harvard plates; open circles have a bright star within 15 arcseconds. (f) The same for 203 other stars on the two Palomar photographs of 1956."
summary_rows:
  - label: unseen body
    value: "about 8 Suns, 5.7 to 15.6"
    dim: "99.7% range; at least 5.2 with all errors of the photographs doubled; a separate, blind measurement gives 6.4 to 20"
  - label: from Gaia alone
    value: "0.8 to 31 Suns"
    dim: "only the old places decide"
  - label: the star
    value: "about 0.95 Suns, G = 13.31"
    dim: "394 parsecs; all the light that we see is that of one ordinary dwarf"
  - label: orbit
    value: "at least about 90 years, best 125 to 150"
    dim: "much longer ones are allowed too"
  - label: other stars
    value: "none of 88 on the Harvard plates is as far from its path"
    dim: "ours 940 thousandths of an arcsecond; the two farthest others (834 and 630) have a bright star beside them"
  - label: prediction
    value: "43 km/s in January 2027"
    dim: "95%: 37 to 45.5; Gaia measured 31.4 ± 1.3 in its last year; a speed below about 35 would speak against the orbit"
reproduce:
  command: null
  files:
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/old_photographs.csv
      label: "Places on the old photographs, ours and the blind checker's, and the distance from Gaia's straight path"
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/plates.csv
      label: "The 35 photographs one by one"
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/neighbours.csv
      label: "88 other stars measured in the same way on the Harvard plates"
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/neighbours_schmidt.csv
      label: "209 other stars on the five Schmidt photographs"
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/best_orbits.csv
      label: "The best orbit for every weight and every data set"
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/predicted_speeds.csv
      label: "Speeds to expect from 2027 to 2035"
    - path: findings/code/gaia-dr4-5601383548728752128-black-hole-candidate/separate_check.md
      label: "Report of the blind checker (another run of the same AI)"
  repo: "https://doi.org/10.5281/zenodo.25654473"
  data_inputs: "Gaia DR4 epoch astrometry and speeds of single passes; 29 plates of Harvard's 24-inch telescope (DASCH); Palomar and UK Schmidt photographs (Digitized Sky Survey); UCAC5, 2MASS, DENIS, CMC15; WISE and NEOWISE single exposures; ZTF single images"
credit:
  observed_by: "ESA Gaia (DPAC); Harvard College Observatory plates (DASCH); Palomar and UK Schmidt telescopes (Digitized Sky Survey); 2MASS; DENIS; UCAC5; CMC15; WISE and NEOWISE; ZTF"
  measured_by: "Danielius Stasiulis with Claude (Anthropic)"
  found_by: "Danielius Stasiulis with Claude (Anthropic). The bent path of the star is in Gaia's own tables since DR3. The method is not ours: Kareem El-Badry and colleagues (arXiv:2612.05617, arXiv:2612.41239), Simone Scaringi and colleagues (arXiv:2612.39784), Varun Mathur (doi:10.5281/zenodo.25104317, 25103987, 25167363), Brandon Yates (doi:10.5281/zenodo.25551758) and Ethan Mitchell (doi:10.5281/zenodo.25584895) weighed other stars with Gaia DR4 and old positions or photographs before us. The star itself stands as a plain row in a public table of the GitHub project exploringtheuniverse (Zer0codestuff)"
data:
  survey: "Gaia; DASCH; Digitized Sky Survey; 2MASS; DENIS; UCAC5; CMC15; WISE and NEOWISE; ZTF"
  release: "Gaia DR4; DASCH DR7; NEOWISE to 2024; ZTF to 2025"
  usage_rules: "Public data. This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). It has made use of data provided by Digital Access to a Sky Century @ Harvard (DASCH), which has been partially supported by NSF grants AST-0407380, AST-0909073, and AST-1313370. Work on DASCH Data Release 7 received support from the Smithsonian American Women's History Initiative Pool. The Digitized Sky Surveys were produced at the Space Telescope Science Institute under U.S. Government grant NAG W-2166. The other thanks are in the Zenodo note."
known_check:
  date: "2026-12-26"
  sources:
    - "arXiv:2612.41239 (twelve black holes, 24 December 2026): one of its three searches covers the distance of this star, but the star is not among the finds. By the published rules it drops out before the step with old positions (we ran them: probability 13 to 39%, 50% is needed)"
    - "532 public GitHub projects (Skydex among them), by place on our own computer: one plain row in a table of 22,417 stars with bent paths (Zer0codestuff, 24 December 2026, period 75.0 years), not called a black hole"
    - "23,585 files of 8,318 Zenodo works, by place: nothing. River Baig searched all stars with bent paths and reports no certain black hole above 5 Suns (doi:10.5281/zenodo.25436376, 25586153)"
    - "374 catalogues of VizieR at its place: 69 hold the star, all of them large surveys. SIMBAD does not list it. The whole OGLE collection: not in it"
    - "The Gaia team's list of 126 entries (arXiv:2612.04279) leaves out stars with only a part of an orbit"
    - "More than 20 archives of spectra: no spectrum of this star found"
    - "Not read: the table of OpenOrbit (arXiv:2612.30798), 383 Zenodo files, about 1,500 files above 60 MB, table 4 of the TARS survey, the full text of NASA ADS, journals behind a paywall, and the archives of the Italian and the British telescopes on La Palma"
  result: "We found no earlier text that names this star as a candidate for a black hole."
reported_to: "Zenodo doi:10.5281/zenodo.25654473"
---

## Plain-language summary
A star much like the Sun, about 1,280 light-years away, does not move in a straight line. Something that gives no light pulls it. The data that the European satellite Gaia has published cover only five years, a small part of a very long orbit, so Gaia alone cannot tell how heavy the unseen body is. We looked where the star stood on photographs taken since 1897. In 1901 it was 1.25 arcseconds away from the place that Gaia's straight path gives. A body of about 8 Suns explains this, and one lighter than about 5 does not. White dwarfs weigh at most 1.4 Suns and the heaviest known neutron stars about 2.3, so a black hole is the simplest explanation. It stays a candidate until a new spectrum agrees.

## Introduction
Gaia DR4 lists the star with a bent path (solution type JerkColour) and names no partner and no weight. Many now weigh unseen partners with Gaia DR4 and older positions; see the credit above. New here are only the star, the weight of its partner and the speed to expect. The star came out of a search of our own among 18,607 stars whose pull is more than 15 times its error. For 8,581 of them the old catalogue places were good enough, and we fitted all data with one unseen partner of free weight. We turned to old photographs only after this star stood out, so they are a separate test of it.

## Methods
We measured 29 Harvard plates of 1897 to 1939 and five photographs of the Palomar and UK Schmidt telescopes of 1956 to 1992. Before measuring we wrote down where the star must stand with a light and with a heavy partner. Each photograph was calibrated anew on Gaia stars around ours, moved back to the date of the photograph. Every neighbour went through the same steps and was left out of its own calibration. A separate checker, who was not told our result, measured the same photographs with programs of its own. The checker is another run of the same AI, not an outside astronomer.

One fit then takes everything together: 127 passes and 55 speeds of Gaia DR4, four catalogue places of 1998 to 2005, 23 places of WISE, 73 of ZTF and the old photographs.

## Results
Distance of the star from the straight path that Gaia DR3 gives, in thousandths of an arcsecond, east / north:

| Year | Photographs | Measured | Blind checker | Orbit with 8 Suns | Orbit with 1.4 Suns |
|---|---|---|---|---|---|
| 1901 | 4 Harvard | +681 / -1051 (± 113 / 105) | +641 / -1077 (± 84 / 87) | +685 / -1055 | +253 / -200 |
| 1924 | 15 Harvard | +454 / -826 (± 43 / 36) | +505 / -881 (± 45 / 37) | +463 / -860 | +206 / -162 |
| 1956 | 2 Palomar | +189 / -527 (± 58 / 65) | +200 / -530 (± 57 / 70) | +215 / -545 | +117 / -112 |

Weights of the unseen body that fit, in Suns:

| Data | 95% | 99.7% |
|---|---|---|
| Gaia alone | 0.9 to 15.0 | 0.8 to 30.8 |
| All data without the old photographs | 2.7 to 19.7 | 2.3 to 30.6 |
| **All data** | **6.3 to 11.6** | **5.7 to 15.6** |
| All data, errors of the photographs doubled | 5.9 to 12.9 | 5.2 to 18.1 |
| The blind checker's own program | | 6.4 to 20 |

- None of 88 other stars on the Harvard plates is as far from its own Gaia path as ours (940; the two farthest, 834 and 630, have a bright star 14 and 12 arcseconds away). On the Palomar photographs none of 203 others is (ours 551, farthest 419).
- 28 of the 29 Harvard plates are, each taken alone, nearer to the orbit with 8 Suns than to the one with 1.4 Suns.
- The infrared light leaves room only for a red dwarf of less than 0.40 Suns beside the star.
- Two white dwarfs or two of the heaviest neutron stars on separate orbits do not fit either.

## Discussion
Two or more lighter black holes in a tight group are possible, because the photographs weigh the dark side as a whole. A tight pair of two of the heaviest neutron stars (up to 4.6 Suns) is excluded with the Harvard plates, but not without them. Our own estimate, not a measurement: 99% that the body is heavier than any white dwarf, 95% that it is a black hole.

Weak points: only the old places decide; the star has to be near its closest point just now, which is a lucky moment for an orbit of a century or more; the upper limit is soft; all checkers are the same AI, and no outside astronomer has looked at this yet.

One spectrum good to 1 km/s would test the orbit. If the body is a black hole on this orbit, the star should move away from us at 43 km/s in January 2027. The note with all tests, tables and programs is on Zenodo: https://doi.org/10.5281/zenodo.25654473. The search and analysis were done with Claude (Anthropic), working for the author. The work has not been peer reviewed.
