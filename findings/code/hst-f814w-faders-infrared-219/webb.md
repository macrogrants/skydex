# The same patch of sky in two Webb images

Hubble saw two stars in the galaxy NGC 300 fade between September 2002 and July 2012. In October 2025, Webb observed both through the same infrared filter. By the following year one was almost three times as bright in that filter. The other had lost more than four fifths of its light. The Hubble images from May 2026 also show how far their paths had diverged.

| Hubble Source Catalog ID | Hubble red light in July 2012 | Hubble red light on 21 May 2026 | Webb 1.5 µm profile ratio | Webb 1.5 µm aperture ratio |
|---|---:|---:|---:|---:|
| [7822334](webb-visits.csv) | ≤13% | ≥376% | 2.71 | 2.81 |
| [90637155](webb-visits.csv) | ≤16% | ≥19% | 0.17 | 0.17 |

The Hubble columns are relative to September 2002. For the first low we give the largest of three measurements, rounded up. For 21 May 2026 we give the smallest, rounded down. The [Hubble visits](recovery-visits.csv) give all three measurements for each date. The Webb ratios divide the last F150W measurement by the first, using the product start dates 30 November 2026 and 15 October 2025. The two telescopes sampled different colors and different years. The factor of 2.71 in NGC 300 has no connection to the predicted upper limit on red recovery in [NGC 3621](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry).

## What Webb could check

Our [219 positions](recovery-census.csv) intersected the repeated-filter Webb sample at 44 locations. We have 378 measurements from 97 image products at those locations. At 36 positions at least one product started after the original selected faint Hubble date. Requiring two such measurements through the same filter at least 150 days apart gave **46 comparisons at 23 positions**. In the separate Hubble test, four of those 23 positions returned above half their earlier red brightness, nine never met that criterion on the dates observed and ten lacked an eligible later visit.

Three changes exceeded a factor of two by both Webb estimates. Besides the two sites in NGC 300, HSC 61859826 in Triangulum dropped to about 46% of its earlier F090W brightness. We picked these examples after looking at the changes. A close neighbor can contribute, observing schedules vary, and a pulsating star can look very different on two dates. These comparisons cannot identify the star responsible, establish a permanent loss or measure how often stars die.

## Reproduce the comparison

Run [webb.py](webb.py) with Python 3 in the survey directory. It joins the [measurements](webb-visits.csv) to the census using the site number and Hubble Source Catalog ID, checks the dates and reconstructs all [46 pairs of ratios](webb-ratios.csv) and the counts in [forecasts.csv](forecasts.csv). The cutoff uses the survey’s originally selected faint date. The optical return test starts at the first qualifying low, which can be earlier.

The image identifiers refer to [MAST](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) products. A mosaic can span multiple observations. The date and start_mjd columns give the product start in UTC and Modified Julian Days. The original screen retained repeated dates with successful measurements and local or group alignment to the reference image, with a correlation above 0.40. All 378 matches here used local alignment.

The two columns in approximate microjanskys measure the same pixels. The profile estimate filters the image with a difference of Gaussians at the aligned position. The aperture estimate sums the light inside 1.24 times the adopted image width after subtracting the median sky between 2.25 and 3.5 widths. We use the earliest and latest qualifying measurements in each filter. A valid ratio requires both estimates to be positive at both dates. All 46 passed that check. Agreement between the two methods is useful for checking the measurement, though it gives no independent confirmation of stellar identity.
