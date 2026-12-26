# Files

| File | What it is |
|---|---|
| `rows.csv` | All 2,144 rows of the list that have a DESI DR1 spectrum, with both classes |
| `check_numbers.py` | Recomputes the counts and 95% ranges of the entry from `rows.csv` (exact binomial). The scrambled controls need the spectra |
| `examples.csv`, `measure_examples.py` | The two spectra in the figure (DESI DR1, vacuum wavelengths, 1e-17 erg/s/cm2/angstrom) and the positions of their lines |
| `make_figure.py` | Draws the figure |
| `rule/` | Our rule, as run, with `PLAN.md` as it stood before the 750 unseen rows were opened. `shard.py` runs `refit.py` and `both.py`, then `pair.py`, then `final.py`. `doublet.py` measures the line shape and is not part of the rule. `recheck.py` is separately written code for the same rule, run on 2026-12-26 |
| `second_test/` | The second test, as run. Order: fetch_sparcl, analyse, scan, summary (its first-run classes), crule, plant, single3, scan3, final |

The scripts in `rule/` and `second_test/` need the list (Zenodo 20616755), DR1 spectra from SPARCL and the public Redrock templates, which are not attached.

## Columns of rows.csv
- `p_lens`, `z_foreground`, `z_source`: published values (Karp et al. 2026). `p_lens` is the chance of lensing if both redshifts are right.
- `sample`: `pilot` and `building` rows helped to build the rule; `unseen` rows (750, of which 245 above 0.9) did not.
- `rule`, `rule_z`; `second`, `second_z`: class and redshift from each test. `none` = published reading not contradicted. The second test covers only the 713 rows above 0.9. No redshift is given for foreground-line rows.
- `eye`: class given by an AI agent looking at plots mixed with unflagged rows, without the rule's answer. Only part of the rows. `noline` = no line seen.
- `quasarnet_z`, `quasarnet_confidence`: from DESI's public DR1 QuasarNet files.
- `second_first_run`: class from the second test as first run, before its rules were changed.
- `line_pair_minus_single`: chi-square of one line minus chi-square of an [O II] pair at the claimed wavelength; above 0 the pair fits better. `line_gain`: chi-square gain of the line itself (above 50 = shape measurable).
- `wise_w1_w2` (Vega magnitudes), `image_type`: from the Legacy Surveys columns of the list. `PSF` = point-like.
- `literature_lens`: `yes` if within 1.5 arcsec of a lens or lens candidate in lenscat (149 rows) or the Euclid lens catalogue ECLIPSE (1 row).
- `z_dr1`: DR1's own Redrock redshift. The list's redshifts come from DR2.
- `recheck`: class from `rule/recheck.py`, only for the 245 rows.
- `foreground_light`: only for the 25 one-object rows of the 245. `share` = a galaxy at the published foreground redshift carries at least 25% of the light at 6500-9500 angstroms, with higher significance than at 25 wrong redshifts; `gain` = adding galaxy templates at that redshift helps the fit more than at all 60 random redshifts (in the run of the rule or in the recheck), but in the run of the rule too little to pass part 2. Either one is a hint, not proof.
- `partners_4sigma`: for the rule's other-galaxy rows, number of partner lines at 4 sigma or more.
- `note`: known doubts.

## The rule
1. Foreground line: the claimed line lies within 200 km/s of a line of the foreground galaxy that the authors did not mask, in a spectrum with strong lines.
2. One object: a single redshift fits better than the published pair by more than 25 in chi-square, and adding a galaxy at the published foreground redshift does not clearly help (compared with 60 random redshifts).
3. Another galaxy's line: read as H-alpha, [N II], [O III] or H-beta, the claimed line has partner lines at that redshift (one at 4 sigma and a second at 3 sigma), and the published reading has none at 4 sigma.

In 21 of the 28 other-galaxy rows (245-row sample) the line comes from behind the published foreground galaxy, in 7 from in front of it. The second test puts 3 of the rule's 4 foreground-line rows behind it too.

In 22 of the 25 one-object rows, and in all 14 of the second test, the single redshift is the published source redshift (within 0.005(1+z)). There the [O II] line and its redshift stand; the published foreground galaxy is in doubt.

## The second test and its changes
It has its own code and thresholds, but uses the same spectra and the same public Redrock galaxy and quasar templates, and starts from the same line. When both tests agree on a redshift, they chose the same line identification; these are not two independent redshift measurements.

Its rules were changed after its first results on these same rows: the foreground-line rule was tightened, the one-object fit was rebuilt with quasar templates, and a guard on the line shape was relaxed.

| 245 rows | First run | Final | 
|---|---|---|
| Another galaxy's line | 41 | 45 |
| One object | 0 | 14 |
| Foreground line | 2 | 1 |
| Flagged | 43 | 60 |
| Flagged by our rule too | 25 | 41 |

Over all 713 rows above 0.9 the one-object class went from 7 to 73. With galaxy templates alone it is no larger than chance, so it depends on the quasar templates.

Its own check by eye (an AI agent, 150 random rows of the 713): of 22 other-galaxy rows, 19 were read the same way; of 21 one-object rows only 10, while 8 looked like the published pair, 2 were unclear and 1 was another galaxy's line.

With scrambled wavelengths it gives 1.8% (one object, 13 of 713), 0.3% (another galaxy's line) and 1.1% (foreground line). It recovers 221 of 239 planted lines of other galaxies.

## Recheck with separately written code
`rule/recheck.py` imports nothing from the other scripts and has its own template sampling, solver, line filter and random draws; conditions, thresholds, spectra and templates are the same. It flags 56 of the 245 rows, all with the same class as the rule and no row that the rule does not flag. The one difference is DESI-005.1667+06.5244, which sits on the limit of part 2. With 20 scrambled patterns per row, 40 of 4,900 pass (0.8%), against 29 of 245 with the real pattern. This tests for coding errors, not for errors in the rule itself. A separate line-shape fit gave 111 and 6 pair-like rows where `doublet.py` gives 110 and 6.

## Controls of the rule
- Scrambled partner patterns, all conditions of part 3: 24 of 2,450 trials pass for the 245 rows (1.0%), against 29 of 245 (12%) with the real pattern; one of the 29 is classed as a foreground line, which leaves 28. For all 750 unseen rows: 42 of 7,500 (0.6%) against 51 of 750. Without the condition on the published reading: 32 of 2,450 and 72 of 7,500.
- Stricter line cut (two partner lines at 4 sigma, not one at 4 and one at 3): 18 of the 28 other-galaxy rows stay, so the total is 47 of 245 (19%); 5 of 2,450 scrambled trials pass (0.2%).
- Shuffled source redshifts: part 1 flags 3 of 1,561 and 4 of 1,560; the one-object fit passes 3 of 1,252 and 4 of 1,077. The plan named three shuffles; the third (seed 13) was not run.
- By eye (an AI agent, 139 mixed plots of unseen rows): of the 57 flagged rows above 0.9, 53 looked misread, 1 fine, 3 unclear. Of 30 random unflagged ones, 22 looked fine, 6 unclear, 1 like one object, and 1 showed no line. The plots showed the lines of the best other redshift for every row, so this check is not fully independent.
- The plan also said that a flagged row stays only if the by-eye class or QuasarNet agrees. The counts in the entry do not apply that filter.
- Lenses and lens candidates from earlier lists: 150 have a DR1 spectrum and the rule flags 2, one of them among the 53 unseen ones. DESI-119.4754+43.2316 (J0757+4313) passes the rule narrowly and looks fine by eye: probably a false flag. DESI-121.6031+38.2032 (J0806+3812) is flagged by both tests, perhaps [O III] at redshift 0.531: open. The second test flags 3 of the 69 above 0.9. The control is weaker than it sounds: 100 of the 150 are in the spectroscopic list of Talbot et al. 2021, which also reads single lines as [O II].
- QuasarNet is confident (line confidence above 0.5) for 16 of the 25 one-object rows and gives the rule's redshift in all 16 (within 0.02(1+z); largest difference 0.0115(1+z)). In 15 of them that is the published source redshift, so it supports the quasar, not a correction of the source. In 5 unflagged rows it is confident of another redshift than the published foreground: possible misses (`note`).
- Infrared colour and image type are not part of either test; the colour was a control while the rule was built. W1-W2 above 0.8, a common sign of a quasar or other active galaxy: 24 of 25 one-object rows, 1 of 28 other-galaxy rows, 13 of 188 unflagged rows. Point-like image: 23, 2 and 7.
- Line shape. The authors kept only lines that fit two peaks with a flux ratio between 0.5 and 2, so their selection did test the shape. Where it can be measured, an [O II] pair fits better (by more than 4 in chi-square) in 110 of 171 unflagged rows and in 6 of 28 other-galaxy rows; one line fits better in 6 and 11. The 6 pair-like rows have partner lines at the other redshift, and a galaxy's rotation can also split a line, but two of the flags are weak: DESI-244.2616+06.4055 and DESI-214.9840+05.0501 (`note`).
- Redrock's DR1 redshift differs from the list's in 28 of the 713 rows above 0.9 (6 of the 245).

## Slips and failed predictions
- A first version of the rule failed two of its controls (it flagged two known lenses, and too few flagged rows had quasar colours). It was replaced by the rule above, built on the `pilot` and `building` rows. Some results of the first version for the unseen rows were already on disk, but were not opened.
- Three rows at or below 0.9 that the rule counts as another galaxy's line are, on inspection, H-beta of the foreground galaxy (`note`). They stay in the 34 of 505.
- `rule/PLAN.md` also predicted that misread active galaxies explain a streak at 6326 angstroms which the authors removed. The peak reached 3.5 sigma; we had asked for 5. Failed.
- `rule/PLAN.md` also planned a test of the 1,945 rows without a DR1 spectrum, using spectra digitised from the plots in the authors' Zenodo record. It was run, but its cuts for other galaxies' lines were not fixed beforehand, so its result is left out of the entry.

## Versions of the list
The paper and the first Zenodo version (17795798, 2025-12-03) have 4,110 rows. The version used here (20616755, 2026-06-09) has 4,089: 21 targets were listed twice and were merged into one row each, with new values. The other rows are the same apart from rounding. The paper's expected 53% lenses (2,165 of 4,110) refers to the first version.

## References
Karp et al. 2026, ApJ 999, 198 (the list). McArthur et al. 2026, ApJ 1006, 147, arXiv:2511.02009 (search for quasars acting as lenses in DR1; section 5.1 warns that quasar emission lines at higher redshift can be misidentified as [O II]). DESI Collaboration et al. 2026, AJ 171, 285 (DR1). Bailey et al. 2026, arXiv:2611.23636 (Redrock; section 5.5 says that its quasar templates do not capture the full diversity of highly reddened quasars, and that DESI adds separate quasar tests). QuasarNet: Busca & Balland 2018, arXiv:1808.09955; Farr et al. 2020, JCAP 2020, 015; Green et al. 2025, arXiv:2505.01596. Earlier lens lists: lenscat (Vujeva et al.), arXiv:2406.04398; Talbot et al. 2021, MNRAS 502, 4617; ECLIPSE (Euclid DR1 lenses), Zenodo 19654904. Search method: Warren et al. 1996, MNRAS 278, 139; Bolton et al. 2004, AJ 127, 1860.
