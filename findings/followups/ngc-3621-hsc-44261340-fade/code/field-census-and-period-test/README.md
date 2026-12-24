# Field census and period test

`check.py` needs only numpy and repeats the reported numbers from the attached tables. Published luminosities, rates, distance and extinction are typed into it. `figure.py` redraws the figure.

To repeat the measurements (numpy, scipy, astropy, photutils), run from this folder:

```sh
python3 fetch.py n3621 DATA_DIR             # public mosaics from MAST
python3 census.py n3621 DATA_DIR OUT_DIR    # writes n3621_sources.csv and n3621_large.csv
python3 extra_epochs.py n3621 DATA_DIR      # Webb and older Hubble fluxes of the inspected stars
```

## Method

- **Images.** Hubble Advanced Product mosaics, one per visit and filter. Each is registered to the first image on matched stars, to 0.007–0.014″.
- **Photometry.** Fluxes in a 0.10″ aperture with a clipped median sky from 0.35 to 0.60″. There is no aperture correction. Each epoch is scaled to the first with isolated stars that changed by less than 0.5 mag.
- **Selection.** Stars within 0.75 mag of the target's bright flux, above 12σ, with no neighbour four times brighter within 0.8″. The search runs once from the 2003 images and once from the December 2023 images. The image used for selection must have full exposure over the whole star. The comparison image needs only typical exposure, so that single-exposure edges are not lost.
- **Dates.** `late` holds the six December 2023 visits. May 2023 and January 2025 are kept apart, because some stars change between them.
- **Moved stars.** For each change above 1 mag the script looks for a star of similar flux 0.05–0.8″ away at the other epoch that is missing at this one.
- **Inspection.** Every remaining change above 1 mag was viewed at all epochs. `inspected.csv` gives the verdicts.
- **Period test.** For each trial period, `check.py` asks whether one stretch of phase holds every bright epoch and no faint one.

## Tables

- `sources.csv`: `early` (2003), `late` (December 2023), `may2023` and `jan2025` in nJy; `n_early` and `n_late` count the images; `color` is F555W − F814W (AB) in 2003; `moved_arcsec` is the distance to a displaced copy.
- `inspected.csv`: `change_mag` compares 2003 with December 2023, with fluxes below 20 nJy set to 20 nJy.
- `epochs.csv`: bright and faint epochs of the target and the follow-up that measured each.
- `extra_epochs.csv`: Webb and 1994–2000 Hubble fluxes. The error covers sky noise only.
- `pitfalls.csv`: how 18 known failed-supernova pitfalls apply to this star.
- `stamps.csv`: 61 × 61 cutouts (0.025″ pixels, north up, east left) used by `figure.py`.
