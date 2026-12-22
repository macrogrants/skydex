# A five-dimensional linkage test for the six Brundibar candidates

**What it tests.** Could these six form a single chain at the usual 10 m/s cutoff in [Nesvorný et al. 2025, §2.3, Eq. 1](https://arxiv.org/abs/2508.00753)? The answer depends on the angular weight. The paper gives both coefficients as 10⁻⁷ and lists angles in degrees in Table 4. Equation 1 does not specify angular units. At 2.311 au and zero 3D separation the maximum combined angular separation per link is about 1.60° if the coefficient multiplies degrees squared, or 91.8° if it multiplies radians squared. Only the first would tightly select angles at this cutoff. This scale argument cannot establish the authors' implementation.

With **degrees**, all four models link 79354, 194579, 541175, 642334 and 824553 below 10 m/s at some grid times. None links all six. With **radians**, all six link below 10 m/s at every grid time including now. These models share data.

| Degrees, model | Lowest link for ≥5 (m/s) | Grid times with ≥5 below 10 (Myr ago) | Lowest link for 6 (m/s) | Grid time for 6 minimum (Myr ago) |
|---|---:|---|---:|---:|
| PDS | 7.53 | 4.3, 4.4, 4.5 | 23.94 | 3.3 |
| AstDyS | 8.55 | 4.1 | 23.04 | 3.3 |
| Forward rates | 9.62 | 3.8 | 21.38 | 3.1 |
| Backward 4 Myr fit | 9.04 | 4.1, 4.2 | 22.05 | 3.3 |

In the PDS proxy, 533837 can link to 541175 near 0.76 Myr or 194579 near 3.00 Myr. At 4.4 Myr, when the other five connect most easily, its shortest link is 70.09 m/s. Searching continuously gives a six-object minimum of 22.43 m/s at 3.359 Myr. These minima describe graph connectivity. They cannot date a breakup or establish that 533837 is an interloper.

**Limits.** The public PDS rows used here contain proper elements and frequencies but lack the survey's fitted phases. Our short centered phase estimates, and even the longer single-mode alternative, differ from §2.2 in epoch, orbit solution, integration and forced-term treatment. A differential rate change of 0.001 arcsec/yr shifts an angle by 1.11° in 4 Myr. The survey tried several cutoffs and inspected candidates visually. Tables 2–3 give 3D membership following 5D identification. Section 3.5 notes incompleteness for older groups with small fragments. A five-object seed is therefore plausible. This test cannot explain a particular catalogue omission or establish priority.

## Reproduction

Run `python check.py` with Python 3 and `inputs.csv` to regenerate `summary.csv` and `links.csv` using the standard library. Distances are in m/s. Times are positive lookback in Myr. The angular channels are longitude of perihelion ϖ and node Ω. Their present phases are in degrees. Rates g and s are in arcsec/yr. At lookback T, subtract rate × T × 10⁶/3600 from the phase. The pairwise differences stay within ±180° for these data after initial wrapping.

At each 0.1 Myr step from 0 through 10 Myr, use the pair's mean proper a in au and Eq. 1 with 30,000 m/s at 1 au. Sort the 15 distances and merge components in increasing order. The reported link is the first distance that joins at least the indicated number of bodies at that instant. Squared distances are quadratic in T, so testing endpoints, vertices and all edge-order changes also checks continuous time. The PDS 3D link is 4.456 m/s here or 4.424 with the 29,784.69 m/s normalization used in the separate selection audit. That audit's first outside edge is 50.98 m/s before rescaling. Adding angular terms can only increase distances, ruling out outside bridges at 10 m/s in this sample.

The calculations start from the provided inputs.csv. The first three estimates use free phases estimated over a centered ±240 kyr interval at JD 2461200.5. The forward estimate uses the change in those phases to +1.10 Myr. The last two rows fit both phases and rates over 4 Myr backward using the dominant Hann-weighted modes of eccentricity and inclination. These are approximate phases from this project. Proper24 supplied frequencies and elements only. The authors’ phase estimates and code were unavailable. All rows here assume linear precession and zero thermal drift.

## Later thermal sensitivity check

Run `python screen_test.py` with NumPy to recreate screen_test.csv from inputs.csv and gradients.csv. The latter contains derivatives of apsidal and nodal rates in arcsec/yr/au. They come from robust linear regressions of g and s on proper a, e and sin i excluding the six, within five radii about their mean orbit, keeping rates within 6 arcsec/yr of 35.64 and −37.76. The tab fits use Proper24. The syn fits use AstDyS. Each fit uses 10 Huber-weighted iterations with a 1.345 threshold and a median absolute residual scale multiplied by 1.4826.

Holding the three proper elements at their catalog values as in the linkage screen, add 0.5 × derivative × forward drift × T² × 10⁶/3600 degrees to each of the two angles of 533837 alone at lookback T in Myr. This is the integrated phase correction for linear changes in frequency with orbit size. It does not move the elements used in the three-dimensional distance, model individual encounters or simulate a physical collision. Keep angular differences in degrees. A connected six at the threshold exists under the negative trial in all four approximations at every radius. Neither zero nor the positive trial passes. The local gradients and observed phases motivated the chosen trial rate, so this result is conditional on a choice informed by the data.
