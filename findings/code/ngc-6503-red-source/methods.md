# How much red light remains?

The lower of the two central points in the cutouts is at ICRS 267.33306410°, +70.15238187° on the 2003 Hubble frame. Extra digits specify where to repeat the fit. They do not imply that level of absolute accuracy. We use HSC v4 MatchID 80305817 to identify the position. The upper point is about 0.36″ north. The [prior-work check](PRIOR.md) identifies both sources across two catalog releases.

## What we measured

We used public [NASA/ESA Hubble Space Telescope observations](https://stdatu.stsci.edu/publishing/data-use) held by the Mikulski Archive for Space Telescopes (MAST) and the ESA Hubble Science Archive. The Space Telescope Science Institute operates Hubble for NASA through the Association of Universities for Research in Astronomy. We thank the teams led by [Holland Ford](https://doi.org/10.5270/esa-nymqq44) (9293), [R. Brent Tully](https://www.stsci.edu/ftp/presto/ops/program-lists/HST-TAC.html) (12546), [Daniela Calzetti](https://doi.org/10.5270/esa-3fhulwo) (13364) and [Patrick O. Seitzer](https://doi.org/10.5270/esa-255xqqw) (8601, coverage only). [Source files, dates and SHA-256 digests](sources.csv) include both the original FITS and local gzip hashes. Different packaging can change the latter. Use the FITS hashes to identify the versions we measured.

| Date | Program / visit | Camera | F814W exposure | Fixed fit | With matched blur | Neighbor, fixed fit |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 2003-04-21 | 9293 / 11 | ACS/WFC | 700 s | 1.000 | 1.000 | 1.000 |
| 2012-04-22 | 12546 / 75 | ACS/WFC | 900 s | 0.682 | 0.729 | 1.014 |
| 2013-08-21 | 13364 / 32 | WFC3/UVIS | 1,016 s | 0.211 | 0.181 | 0.985 |

Each column uses its own 2003 value as one. Only 486 days separate the last two visits. The time of the decline, its duration and whether the point later returned are unknown. A 2000 WFPC2 pointing (8601/C2) appears to cover the field, but the relevant position projects beyond the detector, at row 801.84 compared with an edge at 799.5 in zero-based coordinates. We excluded that date.

## Why we chose this point

On 20 December 2026 our survey selected the position as G051_0_17217. The broad F814W screen yielded 16 of 7,909 brighter and 21 of 12,841 fainter eligible reference records across the fields in [coverage.csv](coverage.csv). We grouped alternative references within 0.1″ in each host and brightness category. Fields, dates and candidate windows overlap. These are counts of screening flags, including cases later explained by movement or variability. This is a measurement of [one selected position](screen.csv). The table gives aggregate counts for the rest of the search. We make no claim about individual objects elsewhere or the rate of stellar deaths.

Two early detections had to be separated by at least 0.79 years. The repeat had to be within 0.08″, retain 50–200% of the starting brightness and pass a source-shape check. Each later usable fit in the discovery data had to retain at most 20%. All 37 flags had only one later usable measurement at that stage. The group that includes this source had 718 eligible bright records and one such flag. The screen fit here gave 75.13% and 19.75%. The latter is close enough to the cutoff that a different reasonable fit reverses the selection. Negative fitted fluxes elsewhere in the table are allowed when the sky estimate exceeds the measured signal.

## Two measurements of the same light

A separate reduction started with the selected position and no numerical results. Its fit aligned the 2012 and 2013 visits to 2003 using 498 and 450 field matches outside the central arcsecond. A stellar profile describes how the camera spreads one point of light. We fitted this profile at fixed coordinates with a tilted background and normalized the ratios to the median ratio for 161 field stars. In [profile.csv](profile.csv), object −1 is the target and −2 is the neighbor. We held the position fixed even when a nearest-source lookup would have selected the northern neighbor. The fixed fits are the two plotted series. Times use the catalog start MJD converted to decimal calendar years. A direct check against the six original FITS products found exact agreement for all 16,710 science samples in the three combined and three detector fields and all 5,547 detector quality flags.

For a second measurement, we resampled each pair on the 0.05″ grid and blurred each image by the other image’s measured stellar profile. A fit to the shared profile gives the [pair ratios](paired.csv). A separate set of [15 fit choices per date](variants.csv) gives 0.686–0.745 in 2012 and 0.102–0.249 in 2013. These ranges show sensitivity to the chosen settings. They carry no confidence level. The paired measurements use the same underlying visits. None accounts for every possible mixture of unresolved stars.

In 2012, the fitted F606W to F814W flux density ratio was 0.098. Only eight of 209 [comparison points](color.csv) with usable data and similar F814W brightness were as red or redder. These are profile measurements on a finite area. We have no unique stellar temperature, dust correction, total radiated power or secure distance for this point.

## How a neighbor can erase the signal

We kept the 2013 image and the 0.19″ measuring radius fixed. Subtracting the mean light in a surrounding ring estimates how much of the signal came from the background. Moving the ring across the north star changed the sign of the answer.

| Sky ring, arcsec | Measured µJy | After fitting and removing the neighbor, µJy |
| --- | ---: | ---: |
| 0.225–0.310 | +0.111 | +0.484 |
| 0.300–0.400 | −0.986 | +0.484 |

The close agreement applies to those two rings. All six choices per date and the median-sky comparison are in [rings.csv](rings.csv). The radii there are in units of 0.05″. These finite apertures capture a different fraction of the point from the profile fits. Do not compare their absolute fluxes as if they were interchangeable.

## Do the detector pixels agree?

We required a positive point within 0.030″ in at least two of the three component exposures. The threshold in each was the larger of the 99th percentile of the nearby grid and its median plus three robust scatters (1.4826022 times the median absolute deviation). We excluded flagged pixels. The fitted fractions relative to 2003 were 20.42%, 21.42% and 21.24% on scales set by 47, 31 and 43 reference stars. The telescope shifted the position by 49.20 to 80.04 pixels. None of the pixels carrying the fitted signal was shared between exposures. This rules out a single fixed bad pixel. These are three checks on one visit, all used in the combined image.

Two of 583 common comparison locations also passed in all three exposures. They sample real sky, including persistent stars, so this fraction cannot be used as a false-alarm probability for collapse. The detector comparison tests repeatability. It cannot tell which star supplies the residual light. We did not separately test the earlier ACS component exposures.

As an additional control after selection, we deliberately broke the alignment of the three grid lists. Among the 583 common locations, 2, 2 and 4 respectively passed the individual cuts. We sorted by numerical grid ID, then shifted the second and third lists cyclically by k and 2k for every k from 1 through 582. No mismatched triple passed, versus two of 583 correctly aligned locations. The 339,306 combinations reuse the same measurements. They check that agreement depends on position and cannot measure the false-positive rate of the original search. We did not run a blind recovery trial of known collapses, inject stars through the parent pipeline or test this result against an unused later visit.

## Reproduce the numbers

Run `python3 check.py` from this folder with NumPy and SciPy (tested with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1). No network is needed. The code refits the supplied calibrated SCI samples and paired patches, checks the shifts and detector masks, repeats the sky-ring calculation and derives the plotted values. It uses the supplied alignments, camera profiles, comparison measurements and sample membership. It does not rerun the parent survey, derive the profiles from the full frames or repeat the 2000 footprint analysis.

The visit JSON files store detector-grid samples in electrons per second, coordinate transformations, star shapes and the fitted northern star. The chip JSON files contain electrons and quality masks from individual calibrated exposures. The pair JSON files hold the matched central patches. In calibration.json the combined-image origin is (x0, y0), x and y are nominal coordinates within that crop and the first row of the registration adds a translation. All pixel indices start at zero. The remaining rows transform x and y offsets from the 2003 grid. The script uses the recorded AB zero points and calibrates ratios against field stars.

The cutouts use the original combined SCI values with no star removed. [render.js](render.js) applies the local transformations, bilinear sampling, pixel-area scaling and one shared inverse-hyperbolic-sine display stretch to all three dates. Call plotVisit on a square 512-pixel canvas with the two-character year string, the corresponding visit JSON object and calibration.json parsed into an object. North is up, east is left. The cutouts and table refer to the same position.

## What would change the interpretation?

An exposure in F814W that resolves the northern point and recovers the lower point near its old brightness would argue against a lasting loss. If it remains faint, observations in the near and mid infrared could test for a surviving dusty source. The present data do not establish galaxy membership, a massive progenitor, the absence of an explosion or black hole formation.
