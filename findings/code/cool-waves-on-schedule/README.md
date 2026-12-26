# Seven cool white dwarfs: do their waves come back on schedule?

`uv run --with numpy,pandas python check_schedule.py --clocks 300` rebuilds every period and match (under a minute). `--clocks 2000 --out results.csv` gives the quoted numbers (about four minutes). `--without TESS` leaves a survey out. `uv run --with numpy,pandas,matplotlib,pillow python make_figure.py` draws the figure from the tables here.

| File | What it is |
|---|---|
| `stars.csv` | The seven stars and the known J0719+7141: Gaia DR4 number, position (epoch 2016.0), G, catalogue temperature and mass (Gentile Fusillo et al. 2021, hydrogen atmosphere), start period, whether alternate cycles differ (`double`), probable full cycle, spectral type and its source, where a period was public before |
| `discovery.csv` | Gaia DR4 G and ZTF g, r: the only data used to fix period, moment and shape. Magnitudes; errors widened to match the scatter |
| `unused.csv`, `unused_atlas_1.csv`, `unused_atlas_2.csv` | DECam, Pan-STARRS (`PS1`), ZTF i (`ZTFi`) and ATLAS: relative brightness `y` (0.01 = 1 % brighter), error, exposure time. One free level per `group` (filter, field, or season and telescope) |
| `tess_*.csv` | TESS brightness for every image, in thousandths of the star's expected light. One row holds 40 images, `-` is a missing one. The `#sector` line gives the times as a Chebyshev series over image numbers 0 to `last_frame` |
| `results.csv` | Every match with 2,000 random schedules. `main`: the main wave; `whole`: the full curve; `odd`: the part that makes alternate cycles differ. `planned`: ATLAS, DECam and TESS pooled (pooling was not in the plan, see below). `all`: everything. Other rows: one survey alone |
| `check_schedule.py`, `make_figure.py` | The test and the figure |
| `gaia_then_ztf.py` | Fixes the wave with Gaia alone and looks for it in ZTF (see "Do Gaia and ZTF agree?") |

All times are barycentric (TDB), in days from MJD 58600.

## How the light was measured
- **Gaia, ZTF:** catalogue magnitudes; ZTF through the SNAD viewer. Gaia times changed from TCB to TDB.
- **ATLAS:** forced photometry on difference images.
- **DECam:** NOIRLab Source Catalog DR2, 2-arcsecond aperture, against comparison stars in the same exposures.
- **Pan-STARRS:** DR2 single detections.
- **TESS:** full-frame images. In each image the star's light spread and a tilted plane are fitted to the pixels, after slow changes are taken out. TESS cannot test J1957-2504: its images there are as long as the wave.

## Plan and changes
**The plan** was written before any DECam or TESS result, and before the ATLAS results of J1957-2504, J0744+6004 and J0529+0131, were seen. The ATLAS match of J0134-3946 was already known (3.2 sigma in an early version, 1.8 to 2.0 here), and so was that of J0749+7032 (2.1 sigma). The plan's rule: the main wave must show in ATLAS, DECam or TESS, **one survey alone**, with fewer than 1 in 1,000 random schedules as good and a size of 0.4 to 2 times the prediction.

**Result of that rule in these files** (`check_schedule.py` prints it):

| Star | Rule | Random schedules as good, of 2,000 | The three surveys pooled, main wave (sigma) |
|---|---|---|---|
| J1957-2504 | passed | ATLAS 0 | 6.9 |
| J0840-1428 | passed | TESS 0 | 6.7 |
| J0529+0131 | passed | ATLAS 0, TESS 0, DECam 2 | 4.5 |
| J0138+0614 | passed, after change 4 | TESS 0, DECam 84 | 3.8 |
| J0134-3946 | not passed | DECam 2, ATLAS 42, TESS 85 | 3.9 |
| J0917+1942 | not passed | DECam 3, TESS 101 | 3.1 |
| J0744+6004 | not passed | ATLAS 101, TESS 213 | 2.0 |

In our first analysis J0917+1942 (0 of 4,000) and J0134-3946 (1 of 4,000) passed in DECam. J0744+6004 passed in neither.

**Changes after some results were seen:**
1. all surveys pooled into one test;
2. the whole curve (main wave, overtone, and a part that differs from one cycle to the next) as a second test;
3. Pan-STARRS and ZTF i band. Their results for all stars but J0134-3946 had been seen earlier the same day;
4. a TESS sector is dropped when the star falls on the unlit edge of the detector. This removes sector 43 of J0138+0614. That sector holds almost no starlight but little noise, so it outweighs everything else: with it, neither TESS nor all data together show the wave. Without any TESS data the star reaches 3.5 sigma (1 of 2,000 random schedules as good).

The plan also counted a wave far smaller than predicted as evidence against a star, and two such surveys as a rejection. J0529+0131 breaks that rule in ATLAS, and in DECam in the first analysis (about half the predicted size), so by the letter of the plan the first analysis rejects it. It is kept because ATLAS and TESS each show the wave at 4 sigma or more.

## Do Gaia and ZTF agree?
`gaia_then_ztf.py` fits the wave to Gaia alone and looks for it in ZTF green and red light at Gaia's period and moment, with 2,000 random schedules as control. Both surveys were used to find the stars, so this is a check, not an independent discovery. J0134-3946 has no ZTF data.

| Star | Gaia alone (s) | Size in ZTF (1 = as in Gaia) | Sigma | Random schedules as good |
|---|---|---|---|---|
| J1957-2504 | 200.19584 ± 0.00002 | 1.02 ± 0.18 | 5.6 | 0 |
| J0744+6004 | 677.9415 ± 0.0002 | 0.55 ± 0.10 | 5.3 | 0 |
| J0840-1428 | 1303.1155 ± 0.0010 | 0.97 ± 0.18 | 5.3 | 0 |
| J0529+0131 | 2477.048 ± 0.003 | 1.16 ± 0.17 | 6.7 | 0 |
| J0917+1942 | 3091.851 ± 0.006 | 0.80 ± 0.15 | 5.3 | 0 |
| J0138+0614 | 4245.138 ± 0.015 | 0.95 ± 0.17 | 5.5 | 0 |
| J0719+7141 (known) | 629.6491 ± 0.0002 | 0.47 ± 0.11 | 4.3 | 0 |

## Second analysis
Two analyses with separate code measured all stars. The files here, the figure and the counts out of 2,000 are from the second; the first used 1,000 random schedules per star, and none did as well either. Strength of the whole curve in all unused data (sigma):

| Star | First | Second (these files) | Rerun with a new program |
|---|---|---|---|
| J1957-2504 | 6.2 | 6.7 | 7.0 |
| J0744+6004 | 5.0 | 4.8 | 4.7 |
| J0134-3946 | 4.3 | 3.9 | 3.9 |
| J0840-1428 | 8.2 | 8.1 | 8.2 |
| J0529+0131 | 7.9 | 5.4 | 5.6 |
| J0917+1942 | 5.7 | 5.3 | 5.3 |
| J0138+0614 | 5.3 | 4.8 | 4.9 |
| J0719+7141 (known) | 4.7 | 4.3 | 4.3 |

J0529+0131 differs because its DECam images come from only five nights; the second analysis allows for that.

The 677.94 s wave of J0744+6004 alone, without the part that makes alternate waves differ, reaches 3.1 sigma in the first analysis (2 of 1,000 random schedules as good) and 2.9 in the second (1 of 2,000).

The last column (2026-12-26) is a new program run on the tables attached here, with its own random schedules: again 0 of 2,000 did as well for every star. It checks the arithmetic, not the light measurements.

**From the raw files again** (2026-12-26, programs not attached). ATLAS measured afresh: J1957-2504 6.2 sigma, J0529+0131 4.3, J0744+6004 2.8, J0134-3946 1.8 (whole curve). TESS measured as the plain sum of 3 by 3 pixels, which is noisier: J0840-1428 5.6 sigma, J0744+6004 4.1, J0138+0614 3.5, J0529+0131 2.7, J0134-3946 1.8, J0917+1942 0.3. So TESS does not support J0917+1942 firmly; without TESS that star stands at 4.9 sigma. ATLAS data for J0840-1428, J0917+1942 and J0138+0614 were not at hand.

**J0134-3946** was also searched blind by a third program, from its Gaia number alone, without a period: 699.7074 ± 0.0002 s, half-size 2.37 ± 0.27 %; none of 80 shuffled copies came close. DECam alone gives 2.5 to 4.0 sigma, depending on how the images are measured and on one bad exposure. This star leans on DECam: without it, ATLAS and TESS together give 2.5 sigma (18 of 2,000 random schedules as good; `--without DECam`). With the third program's own DECam measurements in place of ours, the total is 4.0 sigma. Dropping any one DECam night leaves 3.6 to 4.2 sigma.

**Test on known stars:** J0341+1908 (1402.66 s, entry cool-fast-cycles) comes back in TESS at about 10 sigma at the predicted moment. The size of known waves is not reliable in TESS (0.4 to 1.3 of the prediction), so TESS shows whether a wave is there, not how large it is.

**Full cycle.** The part that makes alternate cycles differ, fitted to Gaia and ZTF: J1957-2504 1.13 ± 0.17 %, J0744+6004 0.83 ± 0.09, J0917+1942 0.85 ± 0.17, J0138+0614 1.56 ± 0.31. For these four the full cycle is probably twice the wave. J0529+0131 (0.55 ± 0.15) is open; J0134-3946 and J0840-1428 show none. In the unused data alone: 4.3 sigma in J0744+6004, 2.1 to 2.7 in the other three.

**Hydrogen emission in J0917+1942?** Its two SDSS spectra have weak bumps where hydrogen would glow in a magnetic field near 9 million gauss. In the 2024 spectrum none of 3,000 wrong positions matched as well; in the 2005 spectrum, asked only at that field, 48 of 3,000 did. A lead, not a result; the test is not part of these files.

**Neighbour of J0744+6004.** A Gaia star of about the same brightness (G 18.2) lies 8.9 arcsec away. In Gaia and ZTF it does not show the wave (0.7 ± 0.9 thousandths of a magnitude).

**Atmospheres.** The temperatures in `stars.csv` assume hydrogen; with helium the same catalogue gives 6,870 to 8,600 K. For J0138+0614, which shows no lines, Kilic et al. (2026) fit 7,574 ± 150 K and 0.61 ± 0.07 solar masses.

**Size.** The seven waves return at 0.72 ± 0.05 of the predicted size. Two ordinary reasons, not tested: sizes run high in the data where a wave is found, and most unused data are redder.

**Weaker stars, not claimed**, out of twelve tested (sigma, first and second analysis): J0315+0521 3.2, 2.9; J1010+4131 3.3, 3.4; J0637-1544 0.8, 1.0; J0749+7032 3.9, 3.8 (its period is already in cool-fast-cycles).
