# Files for wdj2043-0705

**The cycle**
- `epochs.csv`: all measurements, barycentric times. Columns: `bmjd` barycentric modified Julian date; `mag` magnitude; `err` error (mag); `d` magnitudes fainter than before; `phase` phase of the fitted cycle; `dm` magnitude minus the band's fitted mean.
- `numbers.json`: quoted numbers of the cycle.
- `fit_cycle.py`: period check, each survey on its own. `uv run --with numpy --with pandas python fit_cycle.py`
- `assemble.py`: how the table was made, and the earlier figure (reads local copies of the public survey tables, which are not attached).

**The magnetic field**
- `spectrum.csv`: SDSS DR20, field 101033, MJD 60123, one exposure of 900 s. `wave` in vacuum (angstrom), `flux`, `ivar` inverse variance (0 = not used).
- `hydrogen_lines.py`, `hydrogen_lines.csv`: hydrogen lines from the n=2 states in a uniform field, computed by us.
- `fit_field.py`: fits dipole models, centred and shifted along the axis, then shifted and mirrored copies of the star's own spectrum. A minute or two. `uv run --with numpy python fit_field.py`
- `field_fit.json`: its results.
- `neighbours.csv`, `check_neighbours.py`: depth between 4,100 and 4,320 angstrom of every star bluer than BP-RP 0.45 and with signal-to-noise above 2 in the same exposure (negative = dip). Most of these stars have ordinary hydrogen lines on both sides of that window, which raises their values. The script needs the raw spectra.
- `make_figure.py`: draws the figure. `uv run --with numpy,pandas,matplotlib,pillow python make_figure.py`

**What each analysis found** (MG = million gauss; "dipole" is the field the dipole would have at the pole if it were centred)

| Analysis | Best dipole | Best centred dipole | Average over the visible face, good fits: main fit | the same, all variants | Copies as good as the star, main fit |
|---|---|---|---|---|---|
| First | 339 MG, shifted | 314 MG, chi-square 19 worse; 195 MG, 25 worse | 206 to 307 | 206 to 376 | 0 of 228 |
| Second, separate hydrogen code | 342 MG, shifted (389 to 463 as good with a larger shift) | 196 MG, 23 worse | 165 to 323 | 163 to 330 | 0 of 166 |
| Third, separate code, done without seeing the others | 316 MG, shifted | 194 MG, 4 worse | 130 to 293 | 78 to 362 | 0 of 469 |
| `fit_field.py` (line table of the second) | 466 MG, shifted; 337 MG is 3 worse | 312 MG, 30 worse; 194 MG, 32 worse | 163 to 317 | 158 to 325 | 0 of 164 |
| Check of 26 December, separate fit with the same line table | 341 MG, shifted | 193 MG, 28 worse; 321 MG, 30 worse | 163 to 300 | 127 to 397 | 0 of 112 |

"Good fits" are within 9 in chi-square of the best (9 times the reduced chi-square of the best fit in the third analysis and in `fit_field.py`). The variants use other smooth curves or a shorter wavelength range (blue of 7,600 or red of 4,400 angstrom). The 78 to 362 comes from red light only; with the whole spectrum the third analysis gives 107 to 293. All these are ranges of fits, not calibrated errors.

**The third analysis counts the field as "not determined"**, by the rule written down before it began: the next different field had to be worse by more than 25, and fewer than 1% of the copies as good. Copies as good as the star in its variants: 4 of 469 with a smooth curve of degree 5 (the main fit has degree 7), 2 of 469 with degree 9, 4 of 469 with degree 11 (these three with centred dipoles), 6 of 389 in red light only (5 of 187 shifted, 1 of 202 mirrored). It checked its hydrogen lines against the tables of Wunner, Geyer & Ruder (1987).

Without the dip at 4,100 to 4,320 angstrom, dipoles from 124 to 614 MG fit within 7 in chi-square of each other in `fit_field.py`; in the check of 26 December averages over the visible face from 119 to 523 MG then fit within 9.

The first version of `fit_field.py` stopped at shifts of 0.45 of the star's radius, where the best model lies. With shifts of 0.5 and 0.6 added, the best model stays at 0.45 and the average over the visible face is unchanged; the dipoles that fit within 9 now run from 328 to 515 MG.

**Tests that are not attached**
- `hydrogen_lines.csv` was compared on 26 December with a third way of solving the atom (Laguerre mesh), at 100, 194, 302, 468 and 803 MG: all lines stronger than f = 0.02 agree within 0.05 angstrom.
- The SDSS software labels the spectrum a galaxy at redshift 0.655, with a warning flag (its best star fits are almost as good). Gaia's parallax, 4.43 +- 0.21 mas, rules a galaxy out.
- 150 featureless SDSS white dwarfs through the same fit: they gain at most 38 (star: 98) in the second analysis and at most 45 (star: 100) in the check of 26 December.
- Known magnetic white dwarfs with published fields (Külebi et al. 2009, A&A 506, 1341; Kepler et al. 2013, MNRAS 429, 2934; Amorim et al. 2023, ApJ 944, 56; tables from VizieR), made as noisy as this spectrum. First analysis: 53 stars, 318 trials, 52% more than 40% off. Second: 184 stars, 4,600 trials, 58% more than 40% off; of the 126 trials (47 stars) with a gain of at least 60 and the next different field worse by at least 15, 26%. The star itself has 94 to 98 and 20 to 25.
- Gaia's low-resolution spectra from each visit, added up. First analysis: 1.1 to 1.4 times the depth seen by SDSS, with errors of 0.3 to 0.4. Second: 4.1 to 4.5 sigma with a 3rd-degree smooth curve (at most 1 of 318 comparison stars as high) and 1.6 to 2.2 with a 4th-degree one (2 to 10 of 318). They do not choose between fields of 196 and 342 MG.
- The cycle by colour in the same Gaia spectra, half-amplitude as a share of the light at 3,900 to 4,600 angstrom: 0.069 +- 0.017 (first), 0.092 +- 0.035 (second). An equal cycle comes out this weak there in 0 of 5,000 and 32 of 3,000 shuffles. Over all colours together, equal amplitudes are rejected by the first (13 of 5,000) but not by the second (213 to 258 of 3,000).
- Line lists without a field: ionised carbon is matched by 22 to 35 of 50 shifted lists, neutral carbon by 10 to 21, C2 by 28 to 34, helium by 37 to 44, hydrogen by 25 to 39 (smooth curves of degree 5 and 9). Helium in a field gains 46, against 94 for hydrogen in the same analysis, and 118 of 228 shifted or mirrored copies gain as much. Repeated on 26 December with other code (degrees 5 and 8): neutral carbon matched by 7 and 14 of 56 shifted lists, all others by 26 to 52.
- Infrared: the forced W1 flux at the star in the Legacy Surveys DR10 catalogue is 0.56 +- 0.47 nanomaggies, so W1 is fainter than 19.1 (Vega, 3 sigma). At 226 pc a red dwarf of the latest types (absolute W1 about 10) would be at 16.8.
