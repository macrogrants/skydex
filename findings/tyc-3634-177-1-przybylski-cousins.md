---
id: "tyc-3634-177-1-przybylski-cousins"
name: "TYC 3634-177-1"
batch_count: 4
short_description: "Four stars that resemble Przybylski's Star; one pulses every few minutes as it turns"
claim: "Ranking 1,419 published LAMOST Ap candidates by likeness to Przybylski's Star picks out four close relatives. The clearest case, TYC 3634-177-1, is a roAp star candidate. It pulses at 281.70 per day (5.11 min; 9.58 min not excluded), and the pulse strength follows its 5.687-day rotation."
claim_type: "new discovery"
kind: "chemically peculiar star"
uat: ["Rapidly oscillating Ap star", "Chemically peculiar stars", "Stellar rotation"]
hunt: "atypical-chemical-abundances"
moving: false
discoverer: "Naelis (@NaelisSegal)"
discovered_date: "2026-12-26"
viewer: "figure"
images: {"figure": "findings/assets/tyc-3634-177-1-przybylski-cousins/figure.png", "figure_caption": "Top: lines in each star, with a normal star drawn over. Bottom: TYC 3634-177-1's light and pulse strength as it turns."}
coords: {"ra_deg": 345.28971, "dec_deg": 50.67984}
identifiers: ["TYC 3634-177-1", "TIC 252560309", "Gaia DR3 1986050056579136512", "TIC 29167901", "HD 245968", "TIC 328227618"]
summary_rows: [{"label": "pulse", "value": "5.11 min (9.58 min not excluded)"}, {"label": "rotation", "value": "5.687 days"}, {"label": "iron lines", "value": "weaker than in 24 of 25 matched normal stars"}, {"label": "stars compared", "value": "1,419"}]
viewer_data: {}
reproduce: {"command": null, "files": [{"path": "findings/code/tyc-3634-177-1-przybylski-cousins/stars.csv", "label": "The four stars and the comparison stars"}, {"path": "findings/code/tyc-3634-177-1-przybylski-cousins/lines.csv", "label": "Every line tested, including those not seen"}, {"path": "findings/code/tyc-3634-177-1-przybylski-cousins/pulse_by_rotation.csv", "label": "Pulse strength through the rotation"}], "repo": null, "data_inputs": "LAMOST DR12 low and medium resolution; ESO HARPS archive; Gaia DR4 RVS spectra; TESS sectors 16, 17, 57, 77, 84 and others (MAST)"}
credit: {"observed_by": "LAMOST; ESA Gaia; NASA TESS; ESO HARPS", "measured_by": "Analysis and draft largely by Claude (Anthropic AI), directed by Naelis; not checked by a professional astronomer", "found_by": "Listed as Ap candidates by Yang et al. 2024 (ApJS 272, 43). Likeness ranking, pulse and rotation: Naelis"}
data: {"survey": "LAMOST, Gaia, TESS", "release": "LAMOST DR12; Gaia DR4; public TESS data", "usage_rules": "public"}
known_check: {"date": "2026-12-26", "sources": ["VizieR (Harvard mirror): peculiar-star, variable-star and pulsating-star tables", "VSX", "arXiv 2604.19255", "ExoFOP (TYC 3634-177-1)", "Skydex"], "result": "All four are Ap candidates in Yang et al. 2024. No report of the pulse or rotations found. SIMBAD was unavailable."}
reported_to: "not yet"
---

## Plain-language summary
Przybylski's Star is famous for a spectrum crowded with rare metals such as neodymium and europium. We found four stars with similar spectra, and one of them flickers every few minutes, most strongly when one side faces us.

## Introduction
No true twin of Przybylski's Star (HD 101065) is known, but it has known magnetic relatives such as HD 217522 and HD 213637. We asked which of the magnetic-star candidates already listed from the LAMOST survey look most like it.

## Methods
We blurred sharp HARPS spectra of Przybylski's Star to LAMOST quality and compared them with 1,419 listed candidates cooler than 7,500 K. Normal stars observed with each instrument let us remove differences between the two. Where sharper LAMOST spectra existed, we measured four iron lines that rare metals barely touch. As a separate check, we repeated the comparison with Gaia's own spectra, which cover near-infrared light that LAMOST's don't. We then searched TESS data for pulses and rotation.

## Results
On a scale where Przybylski's Star scores 1, the four stars score 0.77 to 0.79. The best of 200 normal stars scores 0.49, and the known relative HD 217522 scores 0.79. We left out a fifth, TIC 104386214 (0.79): its sharper spectrum is noisy and its iron looks ordinary.

| Star | Likeness (LAMOST) | Likeness (Gaia) | Iron lines (mÅ) | Rotation | Pulse |
|---|---|---|---|---|---|
| TYC 3634-177-1 | 0.79 | 0.77 | 33 | 5.687 days | 5.11 min (or 9.58) |
| HD 245968 | 0.78 | 0.66 | unclear | about 20 days | none seen |
| TIC 29167901 | 0.77 | 0.69 | 32 | none seen | none seen |
| TIC 328227618 | 0.77 | 0.72 | unclear | unclear | hint, one sector |
| *HD 217522, known relative* | 0.79 | no spectrum | 24 | none seen (published) | about 13.7 min (published) |
| *Przybylski's Star* | 1 | 1 | 7 | perhaps 188 years (published, tentative) | 12.1 min |

Gaia agrees: all four score 0.66 to 0.77 there, against at most 0.31 for 65 normal stars.

Single lines show it too. We chose lines that are strong in Przybylski's Star, and counted one as seen only if it was stronger than in every normal star we compared. In LAMOST's sharper spectra, TYC 3634-177-1 passes on 9 of 13 neodymium, praseodymium and europium lines, and TIC 29167901 on 11. For HD 245968 and TIC 328227618, LAMOST has only blurrier spectra, which show neodymium at 6327 Å and europium at 4205 Å. Gaia then shows at least 7 of 8 further lines in all four stars; we haven't identified which elements make those.

We compared iron with 25 normal stars of matching hydrogen-line width, where 54 to 56 mÅ is typical. TYC 3634-177-1 has weaker iron than 24 of them, and TIC 29167901 is level with the weakest.

In TYC 3634-177-1 the same pulse is the strongest in all three TESS sectors fast enough to show it. It grows and nearly vanishes once per turn, as expected when a star pulses along a tilted magnetic axis. A neighbouring star or a camera fault would be unlikely to do that.

## Discussion
We claim these as magnetic A or F stars rich in rare earths, not as old iron-poor or carbon-rich stars. They are relatives, not twins: Przybylski's Star has far weaker iron than the two we could measure. The likeness score compares patterns of lines; we haven't measured the amounts of each element or any magnetic field. LAMOST's signal-to-noise is 77 to 557, with one flagged pixel among the four main spectra.

TESS took one image every 200 seconds, so pulses of 5.11 and 9.58 minutes look almost the same. The faster one stays steadier from sector to sector, but it fits less well than simulated stars do, so we can't rule out the slower one. The signal in TIC 328227618 (8.08 or 5.68 minutes) needs a second sector. Weak pulses in the other two stars could have been missed.

Faster brightness measurements of TYC 3634-177-1 would settle its pulse. Gaia's spectra of HD 245968 and TIC 328227618 were too noisy to measure iron, so those two need sharper ones.

Published values: rotation of Przybylski's Star from Hubrig et al. 2018 (arXiv 1804.07260), HD 217522 from Medupe et al. 2015 (arXiv 1411.3766) and Holdsworth et al. 2021 (arXiv 2105.13274).
