# TIC 447960604, the end of sector 35: what each file is

| file | content |
|---|---|
| `measure.py` | prints our measured numbers from the tables below (numpy only, under a minute); the public light curves quoted under 'What is weak' were measured separately |
| `common.py` | functions shared by the scripts |
| `sector35_end.csv` | the last piece of sector 35 before the data stop (BTJD 2266.38 to 2267.15), 10-minute images, 56 stars, apertures of 1.0, 1.4 and 1.8 pixels, each star divided by its median |
| `sector35_pixels.csv` | the 5 x 5 pixels around the star in the same images, sky removed, electrons per second |
| `stops.csv` | the same recipe at all 14 data stops of the seven sectors: change of every star in the last 0.09 day |
| `dips.csv` | every star around the three complete dips and the three 109-day transits, aperture 1.4 pixels |
| `hourly.csv` | hourly means of the star and of star 7, a variable star 1.1 arcmin away, relative to similar stars |
| `stars.csv` | Gaia DR3 stars in the field; star 0 is TIC 447960604 |
| `fetch.sh`, `photometry.py` | download of the public pixels, and the tables made from them |
| `make_figure.py` | the figure |

Times are BTJD = BJD (TDB) - 2457000, corrected for this star's position.

The sector 35 tables come from a TESScut file fetched with the command in `fetch.sh`. For the other six sectors the same pixels were cut from the public TESS image cubes (the files that TESScut itself cuts from) and put in the same layout, so the six other downloads in `fetch.sh` were not run by us at this size. Sector 35 made in both ways gives the same fade: 9.9 and 9.7 parts per thousand.

## The recipe

In the last piece of sector 35 all stars drift, by up to several percent, in ways that many of them share. For each star, the three strongest changes shared by the *other* stars of similar brightness are fitted to the images before BTJD 2267.02 and removed from the whole piece. The images after that time play no part in the fit of the star itself. Versions with 2, 3, 4 or 6 shared changes, two starting times, three apertures, with and without an extra slope (48 in all) give a mean change after 2267.06 of -8.1 to -10.2 parts per thousand. Of 55 other stars none falls as far in 35 versions, and one or two do in 13 (12 of those have the extra slope).

## What is weak

- **Only the start is seen.** Sixteen images, 2.7 hours. A step within ten minutes fits as well as a fall that takes one to four hours, so the shape alone does not tell a transit from a sudden fault of the detector.
- **Its place.** The loss lies 2 to 10 arcsec from the star, depending on the version. With an extra slope a G 16.4 star 15 arcsec away fits as well as the star itself; without the slope it fits much worse. The complete dips do not have this problem.
- **The depth may be off by up to 4 parts per thousand.** Fitted to earlier images only, the same recipe predicts two-hour blocks before the fade with misses of up to 4 (part 8 of `measure.py`), more than the spread of the 48 versions.
- **Middle and depth assume a shape.** The middle, 2267.175 (2267.172 to 2267.177 in 36 versions), uses the mean length and edges of the three complete dips.
- **Public light curves of the same images disagree on the size**, with a straight line through 2266.80 to 2267.02: TGLC 17 to 24 parts per thousand (four versions), TARS 7.5, QLP 3.3 with single points scattering by 5.5. TARS is already corrected for instrument effects with a causal pixel model; the TGLC and QLP curves used here are not corrected for the shared drift.

## Separate analyses

Two earlier analyses by our AI agents, with other code on the same images, also found this fade: middle 2267.170 ± 0.008, and 2267.175 ± 0.015 in a run that was not shown any other result. That second run did not find the sector 89 dip at first, because it took pixels past the detector edge as sky; with that corrected it does.
