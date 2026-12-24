# Field census

`check.py` needs only numpy and repeats the reported numbers from the attached tables. The 2023 noise, distance, extinction, published bright fluxes and rates are typed into it. `figure.py` redraws the figure.

To repeat the measurements (numpy, scipy, astropy, photutils), run from this folder:

```sh
python3 fetch.py n7250 DATA_DIR             # public mosaics from MAST
python3 census.py n7250 DATA_DIR OUT_DIR    # writes n7250_sources.csv and n7250_large.csv
python3 extra_epochs.py n7250 DATA_DIR      # Webb fluxes of the inspected stars
python3 f350lp.py DATA_DIR                  # late-2013 F350LP series and the 2023 noise
```

## Method

- **Images.** Hubble Advanced Product mosaics, one per visit and filter. Each is registered to the first image on matched stars, to 0.007–0.014″.
- **Photometry.** Fluxes in a 0.12″ aperture with a clipped median sky from 0.35 to 0.60″. There is no aperture correction. Each epoch is scaled to the first with isolated stars that changed by less than 0.5 mag.
- **Selection.** Stars within 0.75 mag of the target's bright flux, above 12σ, with no neighbour four times brighter within 0.8″. The search runs once from the 2013 images and once from the 2023 images. The image used for selection must have full exposure over the whole star. The comparison image needs only typical exposure.
- **Moved stars.** For each change above 1 mag the script looks for a star of similar flux 0.05–0.8″ away at the other epoch that is missing at this one.
- **Inspection.** Every remaining change above 1 mag was viewed at all epochs. `inspected.csv` gives the verdicts.
- **F350LP.** A parabola in time is fitted to the 11 visits of each red star. A smooth swing needs a chi-squared gain above 20 over a constant and a good fit.

## Tables

- `sources.csv`: `early` (2013), `late` (2023) and `oct2015` in nJy; `n_early` and `n_late` count the images; `color` is F555W − F814W (AB) in 2013; `moved_arcsec` is the distance to a displaced copy.
- `inspected.csv`: `change_mag` compares 2013 with 2023, with fluxes below 20 nJy set to 20 nJy.
- `lightcurves.csv`: every measurement of the target and seven variables.
- `f350lp_red.csv`: fit results for the red stars.
- `extra_epochs.csv`: Webb fluxes. The error covers sky noise only.
- `pitfalls.csv`: how 18 known failed-supernova pitfalls apply to this star.
- `stamps.csv`: 61 × 61 cutouts (0.025″ pixels, north up, east left) used by `figure.py`.
