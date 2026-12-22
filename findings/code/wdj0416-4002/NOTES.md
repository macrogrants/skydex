# WDJ0416+4002: full methods, plate-by-plate results and checks

The entry gives the short version. This file is the long one. Every number is in the tables in this folder.

## Plates

DASCH lists 3,774 Harvard plates covering the position between 1891 and 1989 (405 in the 1900s, 930 in the 1930s, 202 in the 1950s,
14 in the 1960s, 221 in 1969 to 1989). A star of blue magnitude about 9 (Gaia DR3 227730818283957376, Tycho-2 BT 9.22, VT 7.94) lies
59 arcsec south. Most of the archive's own magnitudes at the target's position are that star, so we downloaded 153 plate cut-outs and
measured them ourselves: all 39 plates listed between October 1909 and mid-April 1910, all 21 between 1 September and 5 October 1939,
26 chosen for depth or because the archive lists a bright value at the position, 60 picked at random, and 7 looked at first.
Three cut-outs could not be measured. `plates.csv` has the 150 that could.

**Measurement (`measure.py`).** Each cut-out is re-centred on the neighbour. The target's position for the plate date is computed with
the proper motions of both stars. We sum the image in a 13-arcsec aperture there and subtract the sum at the mirror position, the same
distance on the opposite side of the neighbour, which removes the neighbour's glare when it is symmetric (`snr`); a second estimate
uses the median of three control positions (`snr3`). The noise is the scatter of 300 apertures on blank sky. `ratio_to_nb` is the
result as a fraction of the neighbour's own summed image. The glare is not perfectly symmetric: on the 100 plates outside the two
events that are not otherwise excluded, the fraction scatters from -0.23 to 0.12 (5th to 95th percentile), with extremes of -0.46
and 0.29, and `snr` reaches -15 and +10. A fraction near 1 means "as bright as the neighbour"; it is not photometry. `mag_est` comes
from a fit to a few catalogue stars and fails at the bright end, where the plates saturate.

**Left out.** 21 plates of the widest-field series (`wide_field`) do not separate the two stars. Five rows are marked `garbage`
(the neighbour was not found, or the plate solution is off by 45 arcsec or more).

## What the plates show

- **5 October to 5 November 1909:** 8 plates, fraction -0.13 to 0.06. Not seen.
- **1 to 22 December 1909:** nine plates.
  - Clean: 1 Dec (ac11105, 1.05), 5 Dec (ac11115, 0.92; ma00909, 1.03), 7 Dec (ac11129, 0.80; ac11131, 1.01), 20 Dec (i36422, 0.74).
    Three telescopes (plate series AC, MA and I).
  - 19 Dec (ac11169, 0.66): the plate is a double exposure shifted to the west; other stars have nothing at the target's offset.
  - 22 Dec (ac11193, 0.58): trailed plate; other stars show 0.12 to 0.14 at the offset, well below 0.58.
  - 5 Dec (ac11116): trailed so that the two images merge; other stars show 0.22 to 0.25 at the offset. Not counted.
- **1 January to 3 April 1910:** 17 plates, fraction -0.18 to 0.06. Not seen.
- **21 February 1939:** not seen. No plates are listed between then and 1 September.
- **1 September 1939 (ac35117):** fraction 0.86, image 0.6 arcsec from the predicted position. One plate.
- **15 September 1939:** rh09097 (0.60) and bm01512 (0.47), 17 minutes apart, two telescopes. Our magnitudes 11.24 and 11.20 from
  12 comparison stars each; the archive's own values are 11.67 and 11.74.
- **16 to 24 September 1939:** nine plates, no confirmed image. On 16 Sep one shallow plate shows nothing brighter than about 13.7 and
  a second is blurred, so whether the star dropped within a day is not settled. A weak image on 18 Sep (rh09126, fraction 0.25) was
  not confirmed by the blind measurement and is not counted. On 22 Sep one plate has a faint mark and another, an hour earlier, nothing.
- **Other dates:** no plate passes. A plate of 23 January 1939 (ac34705) has a broad smear around the neighbour and no separate star.

## Double exposures

Some plates carry two exposures with a small shift, so every star has a second image. If the shift is about 59 arcsec northward,
the neighbour's second image lands on the target. The 20 plates chosen for a bright archive value are selected for exactly this.

Test (`twin_test.py`, `twin_test.csv`): on the same plate, cut-outs centred on two other stars of the same brightness 0.6 degrees
away (TYC 2882-1384-1 and TYC 2882-1816-1), and the same measurement at the same offset beside each.

- Double exposures: ca00607 (6 Dec 1935; 0.78, 0.87), rl03498 (1 Feb 1941; 0.78, 0.77), rh11311 (8 Nov 1942; 0.57, 0.51). Not counted.
- rl03533 (22 Feb 1941): plate solution off by 47 arcsec; nothing at the star after re-centring. Not counted.
- The eight clean plates: -0.04 to 0.12 beside the other stars, against 0.47 to 1.05 at the target.
- ac35117 (1 Sep 1939): 0.01 beside the one test star that is well recorded (the other is too weak on this plate).

## Blind measurement

A second measurement of 40 plates (the 13 we first counted, 4 we had rejected, 23 others), with neutral file names, no dates and
separate code, is in `blind_remeasure.csv`. It called the star present on ma00909, i36422, rh09097 and bm01512; "unclear" (an image
as bright as the neighbour, double exposure not testable from that cut-out alone) on the shallow plates ac11105, ac11115, ac11129,
ac11131, ac11116, ac11193 and ac35117; and absent on rh09126 and ac11169. It judged ac11169 a double exposure, which it is, but the
test above shows the second images on that plate do not fall at the target's offset. It confirmed the double exposures rl03498 and
rh11311 and found nothing on 21 of the 23 other plates (two "unclear" at the 5-sigma level beside the glare).

## Other checks

- **Asteroid.** SkyBoT for 15 September 1939: no known object within 30 arcmin; the brightest within 6 degrees is magnitude 13.5.
- **Position.** On the eight clean plates the image centre is 1.6 to 6.8 arcsec from the predicted position, mostly displaced
  towards the neighbour, as its glare would do. The nearest other star brighter than G 17 is 19.5 arcsec away.

## Recent surveys

- **Gaia DR4** (`gaia_visits.csv`): G 16.62 with a scatter of 0.04 mag on 36 visits from September 2014 to 17 March 2017; 15.73 and
  15.65 on 27 July 2017; 15.92 on 18 September 2017; 16.30 on 4 February 2018; 16.35 to 16.54 in 2019.
- **ASAS-SN** (`asassn_monthly.csv`, `asassn_2017_nights.csv`): the aperture also holds neighbouring stars, so only changes mean
  something. V season medians 1.37 to 1.45 mJy up to 11 March 2017; 2.2 to 3.1 mJy on ten nights from 23 July to 16 August 2017;
  about 1.4 to 1.5 mJy from November 2017. Monthly values scatter by about 0.15 mJy between cameras.
- **ZTF g** (`ztf_seasons.csv`): season medians 16.39 (2018-19), 16.50, 16.54, 16.55, 16.58, 16.64, 16.64 (2024-25) and 16.57 in
  autumn 2025 (20 points). Scatter within a season 0.02 to 0.09 mag against point errors of 0.02.

## Period searches

- **ZTF** (497 points): nothing we would call a detection between 5 minutes and 12 hours. The strongest peak, at 7.07 minutes, has
  power 0.068, less than the highest of 60 shuffles (0.076).
  A first version of this search used ZTF times corrected to the Sun twice.
- **Gaia's catalogue period** of 27.69 minutes: best sine in ZTF 0.013 mag, no higher than noise peaks elsewhere. Not in TESS.
- **TESS** (sectors 59 and 86, 200-second images; `TESS_TEST.md`, `tess_pix.py`): the star adds about 40 e/s to about 1,000 e/s from
  the neighbour's wing. Nothing passes the pre-set test. Planted signals of 3% are recovered in one sector and missed in the other.
  A 3.56-hour signal at the position is the known eclipsing binary ZTF J041637.11+400234.2, 24 arcsec west.
- **ATLAS** is not usable: the neighbour saturates its images.
