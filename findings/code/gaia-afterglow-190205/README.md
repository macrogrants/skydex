# Files

Run `uv run --with numpy python recheck.py`; it needs a few seconds. `make_figure.py` also needs matplotlib and pillow.

| File | Content |
|---|---|
| `gaia_passes.csv` | Gaia DR4 passes over the place on 2019-02-05, UTC at Gaia. The three G values are from the epoch photometry (times there are barycentric TCB and were converted). BP-RP is given for the first pass only: on the other two, light of a neighbour or the background spoils BP and RP. The passes marked `no` are in the scanning law; the on-board detection table has neighbouring stars, and nothing at the place. The limit there is between G 20 and 20.7: two analyses of the same table gave different values. |
| `konus_curve.csv` | Konus-Wind detector S2, counts per second in 2.944 s bins, read from the plot at https://www.ioffe.ru/LEA/kw/wm/2019/kw190205_24923.html. Good to a few counts per second. Empty cells could not be read. |
| `mars_odyssey_counts.csv` | HEND outer scintillator, 0.25 s bins, UTC seconds of the day at Mars, from `hend_spectra_20190205.dat` in the NASA PDS data set ODY-M-GRS-2-EDR-V1.0. The 240 samples of a profile end at its trigger time. This was checked with GRB 190114C, which arrives within 1 s of the prediction. |
| `odyssey_orbit.csv` | Mars Odyssey relative to the centre of Mars, km, ICRF axes, from the same file |
| `geometry.json` | Wind, Mars, INTEGRAL, Fermi and Swift relative to the Earth, km, ICRF axes |
| `control_bursts.csv` | The same test for ten bursts with positions from Swift: predicted delay, Konus counts, Mars counts per Konus count. Two were hidden behind Mars and show nothing. Of the other eight, kw180925 (7.3 sigma) and kw180626 (4.1 sigma) carry about three quarters of the weight of the mean; the rest are at -0.7 to 2.1 sigma. |
| `chance_pairs.csv` | The same test for 16 other pairs: a Gaia source seen on one pass only, and a Konus-Wind burst in the hours before. Eleven could be tested and give -0.9 to 1.1 sigma; three were hidden behind Mars, two fall in a gap. These sigma values are from the first calculation. |
| `atlas_exposures.csv` | ATLAS forced photometry on difference images at the place, every exposure: time, band (o or c), flux and error in microjansky, chi2 per pixel of the fit |
| `integral_counts.csv`, `swift_counts.csv` | INTEGRAL SPI-ACS and Swift BAT counts around the burst |

# How separate calculations compare

Five pieces of code were written by different AI agents. The last one, of 26 December 2026, used only the tables in this folder. The blind one was given the position and the burst time, but not the result; it had read our note on the time axis of the Mars data. `recheck.py` uses the blind reading of the Konus-Wind plot.

| Quantity | First | Critic | Blind | `recheck.py` | Last |
|---|---|---|---|---|---|
| Delay demanded by the Gaia position (s) | -487.5 | -487.5 | -487.4 | -487.5 | -487.5 |
| Strongest signal (s) | -486.8 | -487.0 to -486.5 | -486.5 ± 1.25 | -486.6 | -487.0 |
| Sigma at the demanded delay | 3.5 | 3.7 | 4.1 | 4.1 | 3.8 |
| Sigma at the strongest point | 3.9 | 4.4 | 4.5 | 4.6 | 4.4 |
| Mars counts per Konus count, 80-350 keV | 0.086 ± 0.025 | 0.093 ± 0.025 | not computed | 0.096 ± 0.024 | 0.092 ± 0.024 |
| Share of the sky that fits as well | 0.0005 | 0.00035 | not computed | 0.00026 | 0.00034 |

The page quotes the range of the sigma values, the strength from `recheck.py`, and the chance as a range over the shares of the sky. The errors on the delay come from about 350 planted bursts (blind analysis).

The Mars counts scatter by only 0.61 (`recheck.py`) to 0.66 (critic) of what pure counting noise would give. The 0.25 s profile holds half of the counts in the spectra of the same file (ratio 0.50), which by itself gives 0.71. All sigma values use the scatter that was measured. In units of pure counting noise the signal at the demanded delay is about 2.5 sigma.

Before the Mars Odyssey file was opened, two time windows were fixed from the Konus-Wind curve. In the first calculation the counts 6.5 to 22.5 s after the demanded arrival are 3.5 sigma high, and 0.02% of 9,437 other windows of that day are as high. The counts 0 to 24 s after it are 2.0 sigma high, and 3% of 6,273 other windows are as high. With the Konus shape moved through the whole day, one to five other separate peaks are as high as this one, depending on the method, all at times that no direction of the burst allows. Within the allowed 777 s either way nothing else reaches 3 sigma. The whole-day scan holds for a background fitted over 80 to 100 s either side. These whole-day numbers need the raw file; the table here covers only the allowed delays.

The width of the background matters. `recheck.py` fits a curve (degree 2) over 80 s either side. Over 52 or 40 s the signal at the demanded delay falls to 3.3 or 2.7 sigma (2.8 or 2.4 with the first reading of the Konus-Wind plot), another possible delay (-69 s) gets about as high as the peak near the demanded one, and so do 11 or 41 other peaks of the whole day (first reading). With a straight line instead of a curve the signal stays at 3.8 to 4.2 sigma for all three widths. The share of the sky stays at 0.0003 in every case (`recheck.py`, part 5).

INTEGRAL confirms that the burst is real but hardly limits its direction: all places on the sky give delays within about 6 s.

# Chance

Konus-Wind lists 162 events that are not solar flares in the 120 days around the date, 1.35 a day. One in the 4.2 hours between the last empty Gaia pass and the first detection has a chance of 0.21. Times the share of the sky, this gives 1 in 9,000 to 18,000. Four fading sources were checked for a burst, which makes it 1 in 2,400 to 4,500. This does not cover the choice of the source by hand from a larger search.

# The burst

The Konus-Wind list gives this event no type (in its table for 2019 only triggered events are marked GRB, and this one did not trigger). We call it a gamma-ray burst because the Interplanetary Network lists it as a confirmed cosmic event, INTEGRAL saw it too, and more than half of its Konus-Wind counts lie at 80-350 keV. The list has two more events that day, at 09:24:15 UT (after Gaia first saw the light) and at 22:29:58 UT (also seen by Fermi; GRBweb calls that one GRB 190205A).

# The fade and a flare

`recheck.py` fits one power law to the three passes. Counted from the burst it fails: chi2 18.4 for 1 degree of freedom, 12.6 with 0.02 mag added to the errors. With the start left free it begins at 05:43 UT (95%: 04:19 to 06:30 with 0.02 mag added), before the burst. A bend between the passes removes the conflict, but with three points that is an assumption. The flare shape of Davenport et al. (2014), with free height, width and time, fits the three points exactly (blind analysis), so the shape of the fade does not exclude a flare.

The colour does not either. In our wider search 25% of the 263 red-dwarf flares brighter than G 19.5 with a colour are at least as red as BP-RP 0.78 (36% of all 500 that have a colour).

The images have limits of about g 24.7, r 24.3 and z 23.5. Any red dwarf below them would have to brighten by 6.6 to 7.6 magnitudes in G, more for cooler ones.

# Looking for an earlier or later flare

- ATLAS: no other flash. `atlas_exposures.csv` has 5,126 exposures on 1,241 nights from 19 October 2015 to 22 December 2026 (difference images, forced photometry at the place, read on 26 December 2026). The highest night is at 3.0 sigma, about what noise gives for so many nights, and no night has two exposures above 3 sigma. The 5 sigma depth of a night is typically 19.9, and between 18.9 and 20.3 on four nights in five; it is deeper than 19.0 on 1,099 nights and than 20.0 on 514. There are no data between 18 January and 4 April 2019. One exposure (MJD 58474.202926, 22 December 2018) lists 8,087 microjansky with chi2 per pixel 3,054: not the shape of a star, and exposures 40 s earlier and 20 min later show nothing, so it is an artefact. `recheck.py` moves the light of 5 February to other dates: ATLAS would have reached 5 sigma if it began in 160 days out of 4,082. No repeat in 160 days means fewer than one in about 50 days (95%). So a star that does this often is ruled out, a rare giant flare is not.
- Gaia: the source has the three passes of 2019-02-05 and no others. The G 19.9 star 23 arcsec away was matched on 94 passes in the 5.2 years of the data.
- ZTF: ALeRCE has no alert within 15 arcsec, and at least 100 objects within 10 arcmin. The same star has measurements on 923 nights from April 2018 to October 2025, so ZTF often reached that depth here. Only alerts of the public survey were searched. ZTF has no public exposure of the place from 31 January to 15 February 2019.
