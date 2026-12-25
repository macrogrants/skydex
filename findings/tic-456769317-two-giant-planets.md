---
id: "tic-456769317-two-giant-planets"
name: "TIC 456769317: two giant planet candidates tugging on each other's orbits"
short_description: "Two giant planet candidates around one star: one's transits are getting shorter, the other's longer"
claim: "TESS transits of TIC 456769317 come from two giant planet candidates at 16.92 and 37.62 days. One set is getting shorter and the other longer from 2019 to 2026, and one two-planet gravity model fits all 14 transits with about 0.6 and 0.85 Jupiter masses."
claim_type: "new discovery"
kind: "exoplanet candidate"
uat: ["Exoplanets", "Transits", "Transit duration variation method", "Transit timing variation method"]
moving: false
discoverer: "Naelis (@NaelisSegal)"
discovered_date: "2026-12-24"
viewer: "figure"
images: {"figure": "findings/assets/tic-456769317-two-giant-planets/figure.png", "figure_caption": "Top: one transit of each planet in 2021 and 2026. Bottom: every transit's length and the gravity model. Rings: dates predicted beforehand."}
coords: {"ra_deg": 113.001354, "dec_deg": -17.907778, "epoch_mjd": 59243.45}
identifiers: ["TIC 456769317", "Gaia DR3 3026687921929629696", "CTOI-456769317.01"]
summary_rows: [{"label": "periods", "value": "16.92 and 37.62 d"}, {"label": "inner transit length", "value": "5.3 h (2019) to 3.7 h (2026)"}, {"label": "outer transit length", "value": "about 2.4 h (2019) to 4.9 h (2026)"}, {"label": "model masses", "value": "about 0.6 and 0.85 Jupiter masses"}]
viewer_data: {}
reproduce: {"command": "python3 findings/code/tic-456769317-two-giant-planets/two_planet_model.py", "files": [{"path": "findings/code/tic-456769317-two-giant-planets/transits.csv", "label": "All 14 transits"}, {"path": "findings/code/tic-456769317-two-giant-planets/transits_2027.csv", "label": "Predicted transits in 2027"}, {"path": "findings/code/tic-456769317-two-giant-planets/two_planet_model.py", "label": "Two-planet gravity model checked against the 14 transits"}], "repo": null, "data_inputs": "TESS sectors 7, 34, 61, 88 and 108-111 (MAST)"}
credit: {"observed_by": "NASA TESS", "measured_by": "Analysis and draft largely by Claude (Anthropic AI), directed by Naelis; not checked by a professional astronomer", "found_by": "First transit: ExoFOP community listing (August 2024). Three more, and another similar dip: S. S. Lo (Zenodo 25450517). Two-planet solution: Naelis"}
data: {"survey": "TESS", "release": "public archive data", "usage_rules": "public"}
known_check: {"date": "2026-12-25", "sources": ["ExoFOP", "NASA Exoplanet Archive", "Gaia DR4 exoplanet candidates and double-star tables", "arXiv", "VSX", "ALeRCE", "Skydex", "S. S. Lo long-period catalogue (Zenodo 25450517)"], "result": "No report of two planets or of changing transit lengths found. Gaia DR4 does not list the star as an exoplanet candidate or a double star in the tables we checked. We could not search the full text of every paper."}
reported_to: "not yet"
---

## Plain-language summary
This star seems to have two giant planets, whose gravity is slowly tilting each other's orbits. As their paths across the star shift, one planet's transits are getting shorter and the other's are getting longer.

## Introduction
One transit of this star was already listed on ExoFOP; S. S. Lo then found three more and showed that no single period fits them. Here we show that two planets can explain them, and that both sets of transits are changing length.

## Methods
We found 12 transits in TESS data from 2019 to October 2026, sorted them into two sets, and checked in the TESS pixels that they come from this star. Before opening the two newest sectors, we wrote down when the next transits should happen. We then fitted all 14 transits with one model, in which two planets pull on each other.

## Results
Two of the predicted transits fell in good data, and both were there, inside the time ranges we had written down. A third fell in a gap in the data.

The model matches all 14 transit times to within 4 minutes. Without the planets pulling on each other, some would be off by more than an hour and a half. The model also follows the change in transit length, and the orbits stayed stable for 100,000 years in all 20 versions we tested.

| | Inner planet | Outer planet |
|---|---|---|
| Period | 16.92 days | 37.62 days |
| Transits seen | 9 | 5 |
| Transit length in 2019 | 5.3 hours | about 2.4 hours |
| Transit length in 2026 | 3.7 hours | 4.9 hours |
| Size | about Jupiter's | about Jupiter's |
| Mass from the model | about 0.6 Jupiters (0.57–0.65) | about 0.85 Jupiters (0.77–0.91) |

Two unrelated pairs of eclipsing stars would not affect each other like this, and the masses are far too low for stars or brown dwarfs. Other pairs of large planets are already known to shift each other's transits, such as TOI-216 (arXiv 2212.07450) and TOI-4504 (arXiv 2603.05720).

## Discussion
Nobody has weighed these planets directly yet, so they are still candidates. Our masses come from the model, which assumes a star of 0.95 Suns. Catalogues give 0.87 to 0.92, which would make both planets slightly lighter. Gaia shows no sign of a companion star, but a hidden one would change the sizes and masses. The outer planet's 2019 transit is faint and is the least certain of the 14.

TRICERATOPS, a tool that estimates the chance that a signal is not a planet around this star, gives about 2–13% for the inner planet and 33–36% for the outer. It looks at each planet separately, so it can't use the way they affect each other, which is our main evidence.

The next transits will test the model: 3 January 2027 at about 16:10 UT (inner) and 22 January at about 00:20 UT (outer), give or take half an hour. If the model is right, the inner planet's transits will keep shrinking, from 3.7 hours now to roughly 2 hours by 2032. Measuring the star's wobble would give the masses directly, though its spots will make that difficult.
