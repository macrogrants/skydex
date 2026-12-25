# Repeating the heating calculation

If a bright star survives, how much of its light can the surrounding dust absorb without becoming brighter than what Webb sees? We fit the same set of heating histories to [NGC 253](https://skydex.org/ngc-253-hsc-73317313-fade) and [NGC 3621](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry). The three leading histories have very similar errors. The observations constrain how much power the dust absorbed more tightly than they constrain its origin.

[Results and model assumptions](heaters.md) · [Can this dust also hide the star?](sightline.md) · [Limits on a quiet shutdown](hidden.md)

## Running the fits

From this directory, run the following with Python 3, NumPy, pandas and SciPy. We tested with Python 3.12. These commands use reduced measurements and make no network requests. They leave the published data unchanged.

```sh
python3 shared.py --all
python3 sightline.py --refit
```

[shared.py](shared.py) without flags runs the ten main fits. With `--all` it repeats all 130 fits, including alternate event dates, different assignments of the light, and tests that withheld part of the data. Use `--workers 1` to reduce peak memory. The script compares the scores, withheld errors, absorbed power at two dates and November 2028 predictions at 7.7 µm against [80 rows for NGC 253](heating.csv) and [50 for NGC 3621](../../followups/ngc-3621-hsc-44261340-fade/code/recovery-and-infrared-astrometry/heating.csv). Both galaxies run even if a reference file is absent. Preserve the repository layout to check both tables automatically.

[sightline.py](sightline.py) alone checks the direct red light and 36 scores from the published tables using only the standard library. Adding `--refit` reruns the 24 models that require at least one emitting region to hide the central source. This requirement makes a difference if the same material absorbs light in all directions. It cannot exclude a separate cloud along our line of sight.

## Inputs and units

* [Measurement definitions](thermal-terms.json) list a label, observed flux density, adopted scale and a list of contributions. Each contribution contains its signed weight, calendar year and filter. Weights of opposite signs encode differences between dates or filters. All flux densities and scales are in microjanskys. A zero scale marks a requested prediction. The NGC 3621 optical value is reserved for a separate check. The early infrared data in NGC 253 share reference images.
* [Temperature responses](thermal-bands.csv) tabulate each band’s flux density in microjanskys for a blackbody radiating one solar luminosity at one megaparsec. The first column gives the natural log of temperature in kelvins. The Spitzer channels I1 and I2 use their reference spectrum convention. I is a red optical approximation, Nk is the NEWFIRM near-infrared band and W1 is the first WISE band. See the [measurement notes](report.md) for instrument details.
* [thermal.py](thermal.py) computes the evolving temperature and light intercepted by each region. [compact.py](compact.py) tests pairs of emitting regions with a common source of energy. It fits nonnegative absorbed powers subject to the luminosity, size and speed limits.

These are conditional comparisons. The observations combine different telescopes, visits, filters and angular resolutions. Scores include approximate error scales and ignore some shared errors. A lower score does not measure the probability of forming a black hole.
