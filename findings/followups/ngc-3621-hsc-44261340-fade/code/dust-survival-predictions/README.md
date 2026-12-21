# Reproduce the HSC 44261340 survival tests

Read the [model assumptions and results](methods.md) alongside the [observational analysis](../faint-counterpart-and-motion/methods.md). Download [explorer.html](explorer.html) and open the saved file in a browser to compare examples offline. The curves are conditional predictions. Two Webb fluxes constrain each model by construction.

## Rebuild the full grid

Run from the root of a Skydex checkout. The calculation works offline once the packages are installed. It uses the included [SVO filter responses](filters/), the [Spitzer observing dates](../multiband-fade-and-dust-models/irac1.csv), the earlier reduction’s Python modules and photometry specified in the scripts. No FITS files are required.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
code=findings/followups/ngc-3621-hsc-44261340-fade/code
python -m pip install -r "$code/multiband-fade-and-dust-models/requirements.txt"
python "$code/dust-survival-predictions/run.py"
```

Results go to `dust-work` by default. Use `--work-dir` for a different output directory. The [filter profiles](https://svo2.cab.inta-csic.es/theory/fps/) tabulate wavelength in angstroms and transmission.

- `dust.py` tests early spectral fits and prescribed dust temperatures. It writes `early_sed.csv` and `survivors.csv`.
- `equilibrium.py` balances absorption and emission. The full `equilibrium.csv` includes both expanding and static cases. [examples.csv](examples.csv) selects Lstar = 45000, p = 1 or 1.5 and F77 = 8.18, rounded to eight significant digits.
- `redtest.py` and `limits.py` test the residual light and sensitivity to model choices. See [residual_models.csv](residual_models.csv) and [sensitivity.csv](sensitivity.csv).
- `figures.py` and `explore.py` rebuild the figure and offline explorer.

Flux densities are in μJy. The columns `F200` and `F444` describe the 2024 epoch, while `now200` and `now444` refer to December 2026. The grid samples assumptions and gives no probability for survival.
