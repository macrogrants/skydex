---
id: gaia-binary-orbit-turning-sense
name: "Gaia DR3 binary orbits favour anticlockwise north of the ecliptic and clockwise south of it, mainly because quality cuts lose real binaries"
short_description: Gaia DR3 binaries favour anticlockwise orbits north of the ecliptic, clockwise south, as cuts lose real binaries
claim: "In Gaia DR3 (168,065 binary orbits) 53.7% turn anticlockwise north of the ecliptic and 45.9% south of it; random orientations would give equal shares. Between 100 and 1,000 days this is mainly a selection effect: a model of randomly oriented binaries on Gaia's scan pattern, passed through the published DR3 quality cuts and fixed before we read the DR3 directions, gives the right sign in all 15 period steps with a clear lean, and most of its size. In DR4 the lean is only 0.8 points. Separately, ESA's DR4 scan-angle limit removes real binaries with periods of 88 to 100 days: of 100 with clear orbits that velocities confirm but ESA's main orbit solutions lack, 73 reach the limit in our recomputation, against 2 of 60 at neighbouring periods."
claim_type: catalogue audit (selection effect)
kind: selection effect in Gaia binary orbits
uat:
- Astrometric binary stars
- Orbits
- Astronomy data analysis
moving: false
discoverer: Haden Wasserbaech (@spartanhaden)
discovered_date: '2026-12-23'
viewer: figure
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  figure: findings/assets/gaia-binary-orbit-turning-sense/figure.webp
  figure_caption: "Top: share of Gaia DR3 orbits turning anticlockwise, north minus south of the ecliptic (blue), and the prediction fixed beforehand (orange, band: its error). Bottom left: share of Gaia DR4 velocity binaries that also have an ESA position orbit of the same period. Bottom right: strength of the scan-angle signal that a real binary imitates, one dot per star; ESA drops orbits shorter than a year at 5 or more."
identifiers: []
summary_rows:
- label: DR3 orbits turning anticlockwise
  value: 53.7% north, 45.9% south
  dim: 168,065 orbits; difference 7.8 ± 0.24 percentage points
- label: DR3 near one year (345-385 d)
  value: 34 ± 4 points, predicted 32 ± 3
  dim: prediction fixed before the DR3 directions were read
- label: Real binaries at ESA's DR4 scan-angle limit
  value: 73 of 100 missing ones at 88-100 d
  dim: 2 of 60 missing ones at 76-86 and 101-112 d
- label: DR4 position orbits missing at 88-100 d
  value: 27-32% of those expected
  dim: expected from binaries with velocity orbits; the limit accounts for an estimated 17-23% of those expected
reproduce:
  command: 'cd findings/code/gaia-binary-orbit-turning-sense/ && uv run --with numpy python filter_test.py && uv run python dr3_lean.py'
  files:
  - path: findings/code/gaia-binary-orbit-turning-sense/README.md
    label: What each file is, definitions, checks and slips
  - path: findings/code/gaia-binary-orbit-turning-sense/dr3_lean.py
    label: Counts the DR3 directions from ESA's file and compares them with the prediction (100-1,000 days)
  - path: findings/code/gaia-binary-orbit-turning-sense/dr3_lean.csv
    label: The DR3 counts by period step
  - path: findings/code/gaia-binary-orbit-turning-sense/prediction_dr3.csv
    label: The prediction, as fixed beforehand
  - path: findings/code/gaia-binary-orbit-turning-sense/filter_test.py
    label: ESA's scan-angle test on 220 real binaries and their mirror images
  - path: findings/code/gaia-binary-orbit-turning-sense/stars.csv
    label: The 220 binaries
  - path: findings/code/gaia-binary-orbit-turning-sense/visits_missing.csv
    label: Averaged Gaia visits of the 100 missing ones
  - path: findings/code/gaia-binary-orbit-turning-sense/visits_comparison.csv
    label: Averaged Gaia visits of the 120 comparison stars
  - path: findings/code/gaia-binary-orbit-turning-sense/filter_strength.csv
    label: Result of the test, star by star
  - path: findings/code/gaia-binary-orbit-turning-sense/velocity_binaries.csv
    label: Velocity binaries with and without a position orbit, by period
  - path: findings/code/gaia-binary-orbit-turning-sense/missing_binaries.csv
    label: 1,441 velocity-confirmed binaries of 88-100 days in neither of ESA's orbit tables, with turning direction
  - path: findings/code/gaia-binary-orbit-turning-sense/model_geometry.py
    label: The model, step 1 (needs large inputs that are not attached)
  - path: findings/code/gaia-binary-orbit-turning-sense/model_cuts.py
    label: The model, step 2, the published cuts
  - path: findings/code/gaia-binary-orbit-turning-sense/model_predict.py
    label: The model, step 3, writes the prediction
  - path: findings/code/gaia-binary-orbit-turning-sense/second_model.py
    label: A second model, written separately, on other stars, after the DR3 directions were known
  - path: findings/code/gaia-binary-orbit-turning-sense/second_model.csv
    label: Result of the second model, cut by cut
  - path: findings/code/gaia-binary-orbit-turning-sense/two_year_peak.py
    label: Why there is a second peak near two years, a small calculation (its visit list is not attached)
  - path: findings/code/gaia-binary-orbit-turning-sense/make_figure.py
    label: Draws the figure
  repo: null
  data_inputs: Public Gaia DR3 and DR4 tables and per-visit positions; the OpenOrbit catalogue. Not attached because of their size.
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Haden Wasserbaech, working with Claude AI agents
  found_by: "Haden Wasserbaech, working with Claude AI agents. Known before: that the DR4 orbit table is depleted at 89-94 days (Varun Mathur, Skydex gaia-dr4-quarter-year-black-hole-candidates, doi:10.5281/zenodo.25104115); that the real orbit of one star, J0553-1349, trips the scan-angle limit (Varun Mathur, Skydex gaia-dr4-discarded-real-orbit-and-new-dark-companion, doi:10.5281/zenodo.25104160; its removal was reported by Arenou et al. 2026); that ESA's cuts also removed good orbits (Arenou et al. 2026) and that good orbits shorter than one year are missing from the DR4 table more often than longer ones (El-Badry et al. 2026, arXiv:2612.30798); that a model of the scan pattern and the published cuts gives a catalogue much like DR3's, and that the parallax cut removes almost all one-year orbits, because orbit and parallax look alike (El-Badry, Lam, Holl, Halbwachs et al. 2024, arXiv:2411.00088; the confusion also in Halbwachs et al. 2023). Not found in earlier work: the turning direction, its flip across the ecliptic, and how many real binaries reach the scan-angle limit."
data:
  survey: Gaia DR3 and DR4
  release: Two-body orbit tables and velocity orbits of Gaia DR3 and DR4; DR4 per-visit positions; DR4 scan pattern; OpenOrbit catalogue (El-Badry et al. 2026, made from Gaia DR4)
  usage_rules: 'Public data. Gaia: ESA Gaia mission, processed by the Gaia DPAC (CC BY-NC 3.0 IGO, credit required). OpenOrbit: El-Badry et al. 2026, arXiv:2612.30798.'
known_check:
  date: '2026-12-26'
  sources:
  - 'Papers: El-Badry et al. 2024 (arXiv:2411.00088), Arenou et al. 2026 (arXiv:2612.04623), El-Badry et al. 2026 (arXiv:2612.30798), Halbwachs et al. 2023 (arXiv:2206.05726), Gaia Collaboration, Arenou et al. 2023 (arXiv:2206.05595), Holl et al. 2023 (scan-angle signals), Sahlmann et al. 2026 (arXiv:2612.02820), Dubey et al. 2026 (arXiv:2612.28484), Makarov 2025 (arXiv:2502.20553), Guo et al. 2026 (arXiv:2612.01890), Lam et al. 2025 (arXiv:2411.00654)'
  - 'ADS full text (18 queries), arXiv, Zenodo, GitHub code: searched 2026-12-26'
  - Skydex entries (2,627) and pull requests (to number 3987), 2026-12-26
  result: "No report of the turning direction of Gaia's binary orbits as a whole found, and no share of real binaries lost to the scan-angle limit. The depletion near 91 days and the mechanism for one star are Varun Mathur's (see credit). El-Badry et al. 2024 modelled DR3 with the same cuts and compared inclinations, but we found nothing in it on turning direction or on north against south. Makarov 2025 reports too few face-on orbits in DR3, a different effect. Dubey et al. 2026 compare the turning direction of planet candidates and wide companions, and check their own statistic north and south; so does Jerry Jiaheng Chen for inner and outer orbits of triples (Skydex gaia-dr4-wide-triple-coherence), to rule out a bias from the scan pattern. Adhir Badul (doi:10.5281/zenodo.25142658) showed that many DR3 velocity orbits missing from DR4 belong to real binaries. El-Badry et al. 2026 note that more good orbits are missing from ESA's table below one year (3-7%), and that their own search recovers slightly fewer orbits near a quarter, half and one year. The authors of the catalogues were not asked. SIMBAD was offline; the finding is about a catalogue as a whole, and no star here is claimed as a new binary."
reported_to: not yet
---

## Plain-language summary
Binary stars should turn clockwise as often as anticlockwise. In Gaia DR3 more turn anticlockwise north of the ecliptic (the plane of Earth's orbit) and more clockwise south of it. This comes mainly from ESA's quality cuts, not from aligned stars: the cuts drop real binaries but keep some of their mirror images.

## Results
**DR3.** We fixed a prediction for 100 to 1,000 days, then read the DR3 directions. (We knew the lean in DR4, which contains 85% of these orbits, but copying it does not fit DR3; see `README.md`.) With all cuts the model gives an average lean of 6.4 points (observed 8.0 ± 0.3); with the cut on parallax significance alone 8.2; with the other cuts alone 1.9. A second model, written separately on other stars after the directions were known, gives 6.3, 8.1 and 1.4.

The lean peaks near one year (34 ± 4 points, predicted 32 ± 3). There an orbit is easily confused with the star's yearly parallax loop (El-Badry et al. 2024), and orbits that turn like that loop are lost. Most of the lean comes from 600 to 1,000 days, with a peak near two years (16 ± 1, predicted 15). The likely reason is that a fit with free eccentricity adds a loop of half the period, there one year. In a small calculation this peak vanishes when the orbit's shape is held fixed, but is two to four times too high when it is free. In DR3 the lean at 660-800 days falls from 29 ± 2 points (eccentricity below 0.1) to -4 ± 2 (above 0.6).

**DR4, 88-100 days.** ESA drops orbits shorter than a year when a signal that follows the scan angle reaches 5 sigma. Varun Mathur showed that one real orbit trips this limit and that the table is depleted near 91 days. We tested binaries whose periods agree in Gaia's velocities and in OpenOrbit (El-Badry et al. 2026), drawn at random among those with clear orbits:

| Binaries | At the limit | At the limit if they turned the other way |
|---|---|---|
| missing from ESA's main solutions | 73 of 100 | 34 |
| the same, 76-86 and 101-112 days | 2 of 60 | 1 |
| listed by ESA | 4 of 60 | 20 |

Together, such binaries turn evenly (49.6% anticlockwise north, 50.3% south); the listed (56.4%, 41.5%) and the 1,441 missing from both of ESA's tables (38.1%, 65.1%) do not.

Of the position orbits expected for velocity binaries, 27-32% are missing: an estimated 17-23% through the limit, the rest through lower sensitivity or other cuts. The missing share could be 37-39%, because velocity binaries are themselves 8-11% too few at these periods (`README.md`).

## Ruled out

| Other explanation | Why not |
|---|---|
| Stars really aligned | A model with random orientations gives most of the DR3 lean, and DR4, with 20 times as many orbits, leans by only 0.8 points. The lean also changes with the period much as the model says: none at 200-310 days, -8 ± 1 points at 147-200 days |
| False orbits in DR3 make the lean | The 85% of DR3 orbits that DR4 finds again at the same period (within 10%) lean by 8.1 ± 0.3 points, as much as all of them |
| The orbits missing from DR4 are false | Of those with a velocity orbit, 95% agree in period within 1% (random: under 1%); 89% of the well-measured ones have 0.3 to 1.15 times the size that the velocities give (median 0.94; with another star's velocities 64%) |

## Limits
- The model is not exact: chi-square 74 for 19 steps, where a perfect model would give about 19 (no lean at all: 1,204). Beyond 600 days, where most of the lean arises, it predicts 1.5 to 4 times too many orbits, and at 490-600 days it gives only half the lean.
- No prediction below 100 days: 517 orbits of 68-88 days lean the other way (-22 ± 4 points), unexplained.
- Three planned DR3 tests missed the thresholds set beforehand, and we claim nothing from them: whether false orbits share a turning direction (4.8 sigma, 5 needed), and two of the scan-angle effect with about 30 orbits each (2.6 sigma, 5 needed; 2.3 sigma, 3 needed).
- We recomputed the value ESA's limit uses; ours puts 4 of 60 listed stars over it. ESA's paper does not define the error of this value; other usual definitions give 63 to 76 of the 100. Our first check failed and was replaced (`README.md`).
- Positions and velocities are both Gaia's; velocities reach about G 14.
