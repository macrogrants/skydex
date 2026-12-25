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

## Three points that Webb can separate

The original label F marked a trial position. Rechecking eight short-wavelength Webb images puts the actual peak **0.164″ east and 0.035″ north** of A, a shift of 0.043″ from that trial. Use these revised coordinates for the following tests. B remains about 0.13″ southeast. A, B and F are labels for positions. Any of them could contain more than one star.

We learned the shape of a point source from five stars per band and date, normalizing each in a 0.40″ aperture. We fitted their median profile to six positions at once with a local sky plane within 0.36″. These are July 2022 minus January 2023 changes in µJy. A positive number means light was lost.

| Position | 2.00 µm | 3.35 µm | 4.05 µm | 4.44 µm |
|---|---:|---:|---:|---:|
| A | −0.008 | 0.660 | 1.670 | 2.382 |
| B | 0.512 | 0.275 | 0.183 | 0.167 |
| F | −0.037 | 0.001 | −0.069 | 0.052 |

This again places the strongest short-wave loss at B and the long-wave loss at A. The absolute flux depends on the shape used. At 4.44 µm the five individual profiles give A losses of 2.19–3.43 µJy. A simpler Gaussian fit to the central light yields 1.47–2.22 across 24 variants. Do not combine these scales to infer a precise luminosity.

### Which point carried the older changes?

The original 1,454-day estimate used Spitzer mosaics. We fitted 235 individual 4.5 µm exposures from 28 days in 2004–19, allowing a separate steady scene and mean for each mission era. At A the strongest wave had a period of 1,429.6 days. It recovered 84.6% of the improvement in fit from letting the light vary freely each day. That fraction measures the fit to the changing signal. The extrapolated loss between Webb visits is 1.73 µJy if the same amplitude transfers between filters. We knew the Webb data when selecting this test.

Webb also reveals four peaks 2–4″ away that faded in all four filters in the table. We selected them after looking at the images. Letting each vary independently on every Spitzer date gives **1,433.2 days** and an extrapolated loss of 1.66 µJy, close to the original result. Allowing ten field sources to vary gives 1,435 days. Fitting each telescope orientation separately favors much shorter periods that predict the wrong direction. Joint fits with orientation corrections recover long periods, while allowing an additional drift in each mission era can reverse the prediction. The 3.6 µm data give weaker and less stable timing evidence.

The close neighbors are a more serious problem. Spitzer's predicted images for variation at A and F have a correlation of 0.978 in one test. Letting the period and phase adjust separately at each trial position gives fit improvements of 172.77 for A and 173.06 for F. Both predict similar changes. Only A actually lost that much light in the Webb core fits. The identification rests on the assumption that the same variation persisted for years.

If B or F is completely free to vary day by day, very little independent light remains to measure at A. To quantify that sensitivity we allowed each of the long and short waves to choose its own best neighboring variations, with two farther sources free throughout. Comparing 1,433.2 with 214.48 days, the shorter wave catches up when B is allowed a peak-to-peak range of about 4.52 µJy within each Spitzer era, or F about 6.54, or both about 2.77 each. A specially chosen history at B with a range of only 0.95 can reverse the ranking if subtracted before fitting both periods, though that example fits worse overall. Webb's two visits cannot bound the historical variations.

### A third Webb visit tests the clock

A separate observation caught A at 3.35 µm on **July 17, 2022**, 11.66 days before the first visit in the figure. The Gaussian core fit gives 1.201 and 1.169 µJy on those two July dates and 0.685 on January 15, 2023. The second interval spans 170.38 days. A 165.38-day cycle would put the two later observations only five days apart in phase, despite a drop of about 41%.

We allowed any phase and asked how far at least one measurement must shift before all three fit a sinusoid whose total light stays nonnegative. The answer is **16.2%** for 165.38 days, ranging from 15.5% to 20.2% across 216 ways of measuring the same images. The 214.6-day alternative needs only 3.7% in the primary fit, though the older Spitzer phase predicts the wrong direction at 4.44 µm. A sharper pulse or drifting cycle could evade the test.

Even the 1,429.6-day solution cannot carry its exact Spitzer phase into every band as a nonnegative sine with positive amplitude. For example, at that phase the January to July ratio must be at least 0.736 at 4.44 µm. The Gaussian fit gives 0.608. A nearby period and phase can work. Requiring positive minima at 3.35, 4.05 and 4.44 in a local search gives an example at 1,391.5 days with a low in October 2027. Other fits put it in spring 2028. A practical test would resolve A, B and F at 2 and 4.44 µm twice within a month, then repeat around both possible lows. The example long and 215-day models respectively predict a 0.35 µJy decline and 2.48 µJy rise from July 28 to August 25, 2027. These are model comparisons at the Spitzer wavelength, with observing feasibility still to be checked.

### An earlier mid-infrared decline

We recovered a second usable view at **11.3 µm** on July 17, 2022 by masking two defective central pixels and fitting the remaining light. Its 9.13 µJy agrees with 9.31 in the next pointing 161 seconds later. All four July 20, 2023 exposures gave 2.41–3.21 µJy. The means fall from **9.22 to 2.73 µJy**. Independent slopes from the original detector reads gave about 9.05 in both early images after removing flagged pixels. The images have different defects and share calibration uncertainties.

The combined decline favors A. When we changed the alignment and background in 40 image comparisons, the first early image alone always favored A and the second always favored F. The telescope blurs a point over about 0.37″ here. A fit sharing the loss between A and F assigns 5.79 and 1.05 µJy respectively, with only a slight improvement over A alone. F could contribute. Its variability is unconfirmed.

One model in which the same material heats and cools periodically can reproduce much of the timing. Its inferred heating is particularly fragile. Changing the allowed late-to-early 11.3 µm ratio from 0.296 to 0.344 by changing masks and sky shape moves the required heating range in example fits from 61-fold to about eightfold. The first fit better matches the relative Spitzer amplitudes and Webb loss ratios under a single grey spectrum. It overpredicts the 11.3 µm loss if the absolute Spitzer scale must transfer too. The measurements do not establish a heating amplitude or temperature.

### Why so little light at 10 microns?

Webb observed the three early filters within 24 minutes. The patch subsequently lost 7.44 µJy at 7.7 µm by January 2023 and 6.49 at 11.3 by July 2023. Yet the whole early source measured only **3.96 µJy at 10 µm**. Assuming nonnegative source light, steady contamination and consistent flux recovery, the early variable emission must at least supply both losses. Those later measurements need not be simultaneous.

We integrated thermal spectra through the filter transmissions. A single temperature with wavelength-independent emissivity needs at least 7.03 µJy in the middle band. A mixture spanning 150–2,500 K needs at least 5.99. On the sampled temperature grid the latter bound follows by multiplying the 7.7 loss by 0.4134 and the 11.3 loss by 0.4491 and adding them. Extending the grid to 60 K reduces the bound to 5.13. Correlated detector problems, calibration, crowding and diffuse emission matter. Adverse changes of about 8% in each underlying flux can erase the mixture discrepancy, and a wider aperture can erase even the single-temperature discrepancy. Spectroscopy across 8–13 µm would test whether there is an absorption feature. No dust species is identified.

### Reading the additional tables

In profiles.csv the band code gives hundredths of a micron. Epoch 0 is July 29 and 1 is January. Donor −1 uses the median profile and 0–4 use single stars. In spitzer_models.csv the base case fits A, both frees two farther points, all4 and ten free the larger comparison sets and plusB or plusF adds the indicated close source to the two farther points. P is in days, low in Modified Julian Date and predict is July minus January in µJy. The score is the improvement in weighted fit. The free column uses independent daily amplitudes. The cases and optical reductions reuse images.

In third.csv each set of three times shares registration, profile, radius, background, masking and position choices. For three distinct phases a nonnegative sine in flux can be written as the squared modulus of a constant plus a rotating complex number. The three lengths formed by multiplying each square root of flux by the absolute sine of π times the other two dates' difference divided by period must form a triangle. If the largest length is L and the other two sum to S, the least allowed fractional adjustment is the positive part of (L² − S²)/(L² + S²). The checker repeats this test. In spectrum.csv a3 and a4 are the two early pointings. The columns a and b give the mixture coefficients. The erase counts use overlapping field patches, with S for a single temperature and M for a mixture. These checks use reduced data and do not repeat the image fits or spectral integrations.

We thank the Webb program 2107 teams for the additional NIRCam and MIRI visits and the Spanish Virtual Observatory Filter Profile Service for the filter curves.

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
- [Six positions fitted together using local Webb star profiles](profiles.csv)
- [Fits to individual 4.5 micron images with nearby sources allowed to change](spitzer_models.csv)
- [The third 3.35 micron visit and 216 fits to the same three images](third.csv)
- [Individual early Webb mid-infrared measurements](early_miri.csv)
- [Predicted minimum 10 micron light for one or several temperatures](spectrum.csv)

Analysis by Will DePue with OpenAI Codex. We thank the Webb, Hubble, Spitzer, WISE and NEOWISE observing and archive teams for the public data. NASA/ESA Hubble and NASA/ESA/CSA Webb observations are available from MAST at STScI. Infrared archive data are available from NASA/IPAC IRSA.

*This exploratory analysis does not establish a stellar death.*

[Companion investigation · NGC 6946 and the 2001 image](../ngc-6946-hsc-21042694-fade/report.md) · [Earlier search of Hubble images](https://skydex.org/hst-f814w-faders-infrared-219)
