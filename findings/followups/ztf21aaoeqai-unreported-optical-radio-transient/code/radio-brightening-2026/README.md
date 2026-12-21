# ZTF21aaoeqai in radio and optical, 2015 to 2026

## Files

- `measure.py` measures the target and field sources in ASKAP cutouts and writes `radio_flux.csv`, `band_flux.csv` and `two_day_sources.csv`. The cutouts come from CSIRO CASDA and need a free login. `archive_inputs.csv` lists them.
- `analyze.py` reads the attached tables and writes `results.json`.
- `optical_fit.py` fits supernova templates to `optical_nightly.csv` and writes `optical_fit.json` and `optical_model.csv`. It downloads the templates through sncosmo.
- `figure.py` draws the figure.

```
uv run --with numpy --with scipy --with astropy python analyze.py
uv run --with numpy --with scipy --with astropy --with iminuit --with sncosmo python optical_fit.py
uv run --with numpy --with matplotlib --with pillow python figure.py radio-and-flare.webp
```

## Radio fluxes

Each flux is the amplitude of the restoring beam plus a constant, fitted at the VLASS position (168.66905, −24.86671) within one beam major axis. Each image is scaled to field sources 5–18′ away, measured against the deepest image in its band (SB82358, SB82905 or SB35625). Field sources are assumed to have a spectral index of −0.75 when the frequencies differ. Errors combine the image noise and the bootstrap error of the scale. They leave out the absolute ASKAP flux scale, which is uncertain by about 6%.

The 1.66 GHz images from January 2022 are in `radio_flux.csv` and give 2.76 ± 0.32 and 2.29 ± 0.23 mJy.

## Change between 16 and 18 February 2026

The source is near the edge of both fields, on opposite sides. A plane fitted to the flux ratios of 20 field sources above 1 mJy removes any slope across the image. The target's excess is 17.2%. The field sources scatter by 3.8% around the plane, which gives 4.3σ. The rise appears in all nine parts of the band, at 7–23%.

## Absorption models

Both models have two free parameters and are fitted to nine fluxes per date.

| Date | Self-absorption χ² | Free-free χ² | Self-absorption peak |
|---|---|---|---|
| 16 February | 8.6 | 8.5 | 6.2 mJy at 1.38 GHz |
| 18 February | 17.1 | 20.1 | 6.4 mJy at 1.26 GHz |

The self-absorption model is a uniform source with electron index p = 3. The free-free model is a spectral index of −0.7 behind an absorbing screen. Sizes follow Chevalier (1998), with equipartition and a filling factor of 0.5.

## Scintillation

NE2001 gives a transition frequency of 11.1 GHz, 1.08 mas of angular broadening at 1 GHz and an effective screen distance of 1.0 kpc toward this position. With the refractive scaling of Walker (1998), a point source at 0.94 GHz varies by 25% rms. The expected rms change over two days is 1–8% for speeds of 30–100 km/s. The chance probabilities compare the observed rise with 400,000 simulated constant sources that vary by this amount.

## Optical photometry

ZTF fluxes are my own fits to the public difference images. ATLAS fluxes come from the forced photometry server on difference images, with bad fits removed, exposures averaged by night, and a median baseline of 0.0 μJy in c and 3.0 μJy in o subtracted. A star with r = 18.6 lies 2.17″ away, so both rely on image subtraction. Template fits add a 5% error to every flux and use a Milky Way reddening of E(B − V) = 0.062.
