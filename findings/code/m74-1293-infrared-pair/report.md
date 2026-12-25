# Two changing sources inside a single infrared glow

**M74 · Two fading infrared sources** · Will DePue · 25 December 2026

For fifteen years Spitzer measured a changing glow in M74. Webb’s sharper view raises a question about that history. Which of the two points of light was changing?

## When two positions look like one

In the spiral galaxy M74, we found a striking example of how easily a telescope can combine two stories. Our source 1293 lies near 24.186400°, +15.758013°, separate from the original M74 target. Between July 29, 2022 and January 22, 2023, Webb saw the field fade at both wavelengths shown below. Subtracting the later image from the earlier one reveals where the missing light came from.

![Webb separates the two changing peaks in M74 and Spitzer traces their blended light](../../assets/m74-1293-infrared-pair/webb.webp)

Read the rightmost column first. At 2 microns most of the light was lost at the lower point, B. At 4.44 microns the strongest loss was at the upper point, A. The separation is just **0.13 arcseconds**. The losses at 1.50 and 1.87 microns also peak near B, while those at 3.35 and 4.05 peak near A. The same separation survives changes in the image alignment and a second method fitting the neighboring stars together. We have no evidence that the pair is physically connected.

By December 2025 the field had brightened again. At 5.6 microns the flux rose from about 5 to 12 microjanskys relative to July 2023. At 12.8 microns it rose from 10 to 21, and at 15 microns from 14 to 25. Every usable December exposure exceeded every July exposure in its filter. The returning light favors the redder source A. These are longer wavelengths than the ones in the first comparison, so we cannot tell whether A returned to its old brightness at 4.44 microns.

Spitzer could only see the blend. Its 4.5-micron images show earlier bright states in 2006, 2014 and 2018. A wave repeating about every **1,454 days**, just under four years, explains 84% of the weighted variation. It predicted the missing data better than a constant level in 14 of 16 tests where we hid one observing interval. But using only data through 2017 would have picked a much longer cycle and predicted 2018 badly. A second telescope, WISE, gives a weak hint of the four-year timing in 615 exposures. Much of its late support disappears if we drop one visit in 2021.

We also asked which star fits the older changes if we let its brightness vary freely on every date. A fits better than B, even when we leave out any one observing interval. But the difference is small. When we used surrounding Webb stars to line up the two telescopes and looked at 2006 alone, seven alignments favored A, seven favored B and two favored a third star. We cannot yet give every bright episode to the same star.

The two changing positions are the firm result. The four-year wave gives us a way to test which one dominates the historical signal. If the wave continues and belongs to A, its light should decline through 2027 toward a low around spring 2028. Simultaneous Webb observations at 2 and 4.44 microns can measure A and B separately. Repeating those observations within a few months would also test a shorter alternative near 214 days.


## Separating two changes

A is the reference point. B is about 0.064″ east and 0.113″ south. These are offsets on the local image grid, with north up and east left. Each row of the Webb figure shares a display scale between dates, and the subtracted image has its own scale. The positions below use the baseline alignment and the subtraction that matches the shapes of nearby stars.

| Wavelength (µm) | East from A (arcsec) | North from A (arcsec) | Dominant loss |
|---:|---:|---:|---|
| 1.50 | +0.067 | −0.119 | B |
| 1.87 | +0.061 | −0.115 | B |
| 2.00 | +0.064 | −0.115 | B |
| 3.35 | −0.002 | −0.002 | A |
| 4.05 | 0.000 | −0.001 | A |
| 4.44 | +0.001 | −0.003 | A |

We excluded the inner 0.56″ while matching the surrounding scene. Webb took the 2.00 and 4.44 µm images together on July 29, 2022 and again on January 22, 2023. For the other four rows the second visit was on January 15, a week earlier. Across nine versions of the alignment and subtraction, the peak at 2.00 µm stayed 0.063–0.065″ east of A and the peak at 4.44 µm stayed 0.001–0.002″ east. The 1.15 and 2.77 µm positions are less reliable. Fitting six sources to the original pixels also favored B in the shorter bands and A in the longer ones. A third peak lies 0.18″ to the southwest. The letter labels make no claim about stellar type or a binary orbit.

## What brightened again?

| Wavelength (µm) | July 20, 2023 (µJy) | Dec 18–19, 2025 (µJy) | Exposures per visit |
|---:|---:|---:|---:|
| 5.6 | 5.03 | 11.91 | 4 and 27 |
| 12.8 | 10.03 | 20.98 | 4 and 28 |
| 15 | 14.10 | 25.34 | 4 and 28 |

These medians compare two selected observing windows. At 5.6 µm we also have eight exposures on January 15, 2023, with a median of 8.18 µJy. All eight were brighter than any July exposure in this band. We found the site by searching for large changes at several wavelengths, so the size of the rise is subject to selection. Forcing the increase to B in place of A worsens the fit at 12.8 and 15 µm. The residuals share calibration and neighboring pixels, which limits how confidently we can assign the rise to A alone.

Six usable Hubble F814W visits from 2003 to 2021 show no compelling optical disappearance at A. The nearest Hubble catalog entry sits on another peak. The Spitzer graph shows changes around separate means for the cold and warm stages of the mission. Its error bars show local field scatter. There are long gaps, and holding out one interval at a time tests interpolation as well as prediction. The poor forecasts of the late data matter more for deciding whether the apparent cycle will continue.

### Testing the older positions

We let one point change freely on each of 28 dates at 4.5 µm. We removed separate mean images for the two Spitzer mission stages. In locations.csv, higher scores mean more weighted variation explained at the trial position. The tests omit one of 16 observing intervals, use a plane or curved sky, and fit either an analytic profile or a profile from 8, 16 or 30 field stars. A beats B in all 128 tests and leads all six positions in 122. The six exceptions omit March and April 2014. The tests reuse the data and do not give independent odds.

We also blurred four Webb catalogs to Spitzer resolution, leaving the central 6″ out of the alignment. In alignments.csv smaller residuals fit better. The full sample uses the 1,454-day signal, old compares 2006 to 2004–05, and late compares 2014 to 2015–16. Cross denotes image correlation. The other fits use a shift or an affine transformation. The full signal favors A for all 16 correlations but only 17 of the other 32 fits. The six trial positions in arcseconds east and north from A are A (0, 0), B (0.064, −0.113), C (−0.159, −0.090), D (0.112, 0.305), E (−0.270, 0.323) and F (0.140, 0.070). A mixed source remains possible.

## Archive guide

The [MAST archive](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) has the paired NIRCam observations in program 1783, target 008, observations 004 and 904. Program 2107 gives a second July 2022 view at 2 µm. The MIRI measurements include programs 1783, 2666 and 8564. The exposure roots in return.csv identify the individual frames. [IRSA](https://irsa.ipac.caltech.edu/) holds the Spitzer IRAC and WISE observations. WISE measured the entire crowded patch in two broad bands, with 308 exposures in W1 and 307 in W2.

## Catalog checks

1293 is a search index. The nearest Hubble Source Catalog position, HSC 86524320, is 0.33″ from A at a different peak. NED and SIMBAD return objects at least 3″ away. No Gaia DR3 source within 15″ or VSX variable within 20″ was returned. ZTF25abwymky lies 14.5″ away. We claim the measured variability and separation only. We used the IDIA mirror for SIMBAD on December 25, 2026. Cross-matches are incomplete in crowded regions.

## Check the numbers

MAST JWST NIRCam 1783 observations 004 and 904, 2107 observation 040. MIRI programs 1783, 2666 and 8564. Spitzer IRAC 4.5 µm on the dates in spitzer.csv. IRSA WISE and NEOWISE W1 and W2, 2010–24.

Download this directory and run [check.py](check.py) with Python 3. The script uses the standard library and the reduced tables below. It recalculates summary values without downloading or reducing telescope images. Dates use UTC. Flux densities use microjanskys (µJy), wavelengths use microns (µm) and sky offsets use arcseconds. Blank entries indicate unavailable or inapplicable measurements.

- [Positions of the light lost between July 2022 and January 2023](webb.csv)
- [Webb mid infrared measurements by exposure](return.csv)
- [Unresolved Spitzer light at 4.5 microns](spitzer.csv)
- [Prediction errors with one observing interval hidden](holdouts.csv)
- [Alternative periods in five search ranges](periods.csv)
- [Period fits with different reductions and years omitted](subsets.csv)
- [Prediction errors with the final observing years hidden](forecasts.csv)
- [WISE visit measurements in two bands](wise.csv)
- [Sensitivity of the WISE fit to individual visits](omissions.csv)
- [Free daily brightness fits with one time interval omitted, higher scores fit better](locations.csv)
- [Spitzer residual sums at six positions for alternative field alignments, lower scores fit better](alignments.csv)

Analysis by Will DePue with OpenAI Codex. We thank the Webb, Hubble, Spitzer, WISE and NEOWISE observing and archive teams for the public data. NASA/ESA Hubble and NASA/ESA/CSA Webb observations are available from MAST at STScI. Infrared archive data are available from NASA/IPAC IRSA.

*This exploratory analysis does not establish a stellar death.*

[Companion investigation · NGC 6946 and the 2001 image](../ngc-6946-hsc-21042694-fade/report.md) · [Earlier search of Hubble images](https://skydex.org/hst-f814w-faders-infrared-219)
