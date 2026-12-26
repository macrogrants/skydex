# Files

`python check_numbers.py` recomputes the numbers on the page from the tables here (numpy only). `python make_figure.py` draws the figure (numpy, matplotlib, pillow).

| File | Content |
|---|---|
| `fluxes.csv` | Light at every galaxy, per reduction, image and circle, in units of the published brightness (F336W 28.52, F275W 28.32 mag; F225W in units of the AstroSat value, 27.16 mag). `covered` = no: too few exposures, not used |
| `noise.csv` | Scatter of one blank place in the same units, number of blank places, and the share of the light that planted sources return (`check_numbers.py` divides by it; empty = already included or not measured) |
| `blanks.csv` | 4,000 blank places per reduction (circles of 0.30 and 0.15 arcsec); last column: second reduction without leaving out places that hold a source |
| `positions.csv` | The ten positions |
| `pictures.csv` | The two small pictures: mean of the eight galaxies, and the same plus a star profile of 28.52 mag taken from the planted-source run. Smoothed with a disc of 0.12 arcsec radius, in units of the noise |
| `refill_settings.csv` | The mask-and-refill imitation, all settings tried |
| `other_tests.csv` | Checks quoted from the logs; not recomputed by `check_numbers.py`, which only takes the errors of the `nocut.py` rows from it |
| `PLAN.md` | What was fixed before measuring, and what came out |
| `first/`, `second/`, `blind/` | The three reductions |
| `fourth/` | A shorter fourth reduction and repeat checks, made on 2026-12-26 before posting |

## Inputs (not attached)
- 64 F336W single exposures (`flc` files, 11 GB) of Hubble programme 18004, public at MAST.
- UVUDF version 2.0 mosaics (60 mas, taken in 2012) and catalogue in F225W, F275W and F336W, public at MAST. The preprint names the F275W and F336W ones as its own data. They sit at RA -0.063, Dec +0.262 arcsec from the JWST frame. G10 has no data in any of the three mosaics (the whole 5 arcsec cut-out is empty), although the preprint counts it in its F275W and F336W stacks.
- JADES catalogue (JWST), MUSE DR2 catalogue (VizieR J/A+A/670/A4), WFC3/UVIS star profiles (STScI library), filter curves (SVO).

## Running the reductions
The scripts are the ones that were run, with local folders replaced by `WORK` (output folder) and `PILOT` (folder of downloaded files and of the earlier stack). They were not run again after that replacement.
- `first/`: `combine18004.py` (earlier stack, used only as alignment reference), `jades_pos.py`, `geom_coef.py`, `stack.py align | single | median | final | sum`, `transfer.py`, the same with `plant`, `phot.py _main`, `direct.py`, `f225w_bound.py`, `f225w_stack.py`, `recipe_sex.py`, `nocut.py` (2026-12-26: noise with no blank place dropped). 52 exposures used, six visits with failed guiding left out.
- `second/`: `targets.py`, `extract.py`, `combine.py` (sums of detector pixels, no resampling), `oldmos.py`, `offs.py`, `recipe2.py`, `centres.py` (2026-12-26: the same sums at three sets of centres). 60 exposures used.
- `blind/`: `prep.py`, `setgrid.py`, `align.py`, `pick.py`, `chain_stack.sh`, `plant.py`, `final.py`, `extra.py`, `offset.py`, `old3.py`, `cte.py`, `cte2.py`, `zpcheck.py`, `nocut.py` (2026-12-26, as above). 55 exposures used.

- `fourth/`: `mosaics2012.py`, `places.py`, `extract.py 0/3 | 1/3 | 2/3`, `stack.py`, `loss.py inner outer`, `refill.py f336w | f275w`. 56 exposures used. `muse_ten.tsv` holds the MUSE DR2 catalogue rows of the ten galaxies. The agent that made it knew all earlier results.

All of them share the exposures and the positions, so they test the processing, not the data. All were written and run by AI agents (Claude). The blind agent was given the files, the positions and the published brightness, so it knew the claim being tested, and none of our results.

Centres: JWST (JADES) for eight galaxies. For G6 and G8, which have no JWST counterpart in the preprint, the centres were recovered by shifting our plain stacks of the 2012 mosaics until they matched the preprint's stacked picture. The preprint centres on the MUSE positions and reports offsets of 0.2 arcsec between the MUSE and JWST places for G7 and G9.

## The mask-and-refill imitation
The preprint masks detected objects outside the central circle, fills the holes with nearby sky pixels, and measures the noise on the result. It gives a detection threshold of 0.8 sigma and 6 connected pixels for the AstroSat image, "an identical stacking procedure" for Hubble, and 8 to 15% masked pixels. It does not give the smoothing filter. With settings that mask 8 to 15%, our blank stacks are pushed up by 2.6 to 4.2 sigma on average. The preprint's own blank-sky test (60 places, chosen to have no known source at the centre) is centred near zero, with 2.3% (F336W) and 1.8% (F275W) of stacks above 3 sigma. Settings that mask under 6% come close to that, but then the galaxies reach at most 2.1 sigma in F336W and 1.5 in F275W. A third version (`fourth/refill.py`) behaves the same way. No setting tried gives both published results. If the blank places are chosen to have nothing detected at the centre in the image itself, the first version gives averages of -1.1 to -0.2 sigma at these settings and none above 3 sigma, so a blank test built that way would not show the effect; it would not give the published 2.3 and 1.8% either.
