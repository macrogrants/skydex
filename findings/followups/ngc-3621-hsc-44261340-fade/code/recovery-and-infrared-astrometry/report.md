# Will the fading star in NGC 3621 come back?

**HSC 44261340 lost roughly 97% of its red light between two Hubble observations.** If the star survived behind an expanding cloud of dust, we might catch it brightening again. One simple model predicts 2.7 times as much red light in December 2026 as in December 2023. We searched the archives for a way to test that prediction.

We found a useful test at another wavelength. In 25 Gemini South exposures from early 2026, we see **no substantial return of the lost near-infrared light**. That puts pressure on some versions of the dust explanation. Other versions still allow a large optical rebound. The red Hubble measurement that would settle the original prediction is missing.

This investigation builds on Craig Vander Galien’s [original Skydex finding](https://skydex.org/ngc-3621-hsc-44261340-fade) and archival analyses by Joshua Wolk and James Guillochon. The coordinates are **169.553735°, −32.828286°** in the ICRS reference frame. The target is in the same galaxy as supernova SN 2024ggi, at a different position.

## Why a small change in dust could make a large difference

Imagine a steady star ejecting a fixed mass of dust. If the cloud expands at constant speed and covers the same fraction of the sky seen from the star, its material spreads over an area proportional to the square of its age. The column of dust in our sightline falls in inverse proportion. The fraction of light that gets through depends exponentially on that column.

We remeasured the star in Hubble's broad red F814W filter. At the original position, we estimate **3.0 ± 0.2 microjanskys (µJy)** on 3 February 2003 and **0.10 ± 0.04 µJy** on 28 December 2023. These are flux densities. The uncertainties include variation between measurement methods. In each image we fitted a nearby star separately, just 0.285 arcseconds to the north-northwest. We checked the calibration by [adding artificial stars to the field](color_inject.csv).

The early source was exceptionally red. In Hubble’s green F555W filter it supplied about 0.20 µJy, just one fifteenth of its red flux density. The [near-infrared measurements](adopt.csv) eleven months later point to a much brighter source at long wavelengths. A reddened supergiant spectrum can fit those colors, although the star may have changed between visits.

If all the residual light comes directly from the original star, about one photon in thirty was getting through in 2023. With a 2008 launch, the optical depth of the new dust falls from about 3.40 in late 2023 to 2.41 three years later. The forecast rises to **0.27 µJy**, still only about 9% of the 2003 flux. Moving the launch from January 2004 to February 2008 gives a range of 2.30–2.71 times the late 2023 level. We chose these dates to illustrate the effect of timing. The observations do not establish a launch date.

The biggest uncertainty is who owns that last bit of light. Even after fitting the northern neighbor, another source could lie almost exactly along the same sightline. Webb offers a clue. In [Joshua Wolk’s analysis](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faint-counterpart-and-motion) of the June 2024 data, all four exposures at 7.7 µm and six at 21 µm favored the old position over the northern neighbor. Blending complicates the measurement, especially at 21 µm.

We calculated [two examples](color_M2fit.csv) with the same kind of cool star, the same 2008 launch and graphite dust. We adjusted the dust radius and coverage in each to match the two Webb measurements. The examples also differ in stellar luminosity and foreground extinction. We included scattered light, which can reach us even when the direct view is blocked.

| Fraction of 2023 red light from the star and its shell | December 2026 F814W | December 2027 F814W | December 2027 Webb F200W |
|---|---:|---:|---:|
| 100% | 0.263 µJy | 0.331 µJy | 0.681 µJy |
| 2.5% | 0.116 µJy | 0.127 µJy | 0.135 µJy |

Both examples leave the star shining behind dust. One would look almost unchanged in a new red image. Even a strong recovery could include a substantial contribution from scattered light.

## What Gemini should have seen

The Very Large Telescope measured a loss of roughly 11.3 ± 2.0 µJy between January 2004 and January 2013 in Kₛ, a near-infrared band centered around 2.15 µm. We compared that change with the difference between the 2013 field and Gemini South images taken on 17 January and 7 February 2026. We allowed both the target and its neighbor to change. Comparing the same patch of galaxy across all three epochs helps remove steady background light.

We measured a return of **−2.7% of the lost Kₛ light**. The standard deviation at comparison positions was 11.2 percentage points. The small negative estimate is consistent with zero recovery. A faint source could still be there.

![Comparison of dust models against Gemini and Spitzer measurements](../../assets/recovery-and-infrared-astrometry/f01.webp)

Two examples show why the distinction between red and near-infrared matters. Both put silicate dust across our view of a steady star and reproduce the two Webb fluxes. Both assign the 2023 red light to the star and its shell.

| Grain radius and scattering treatment | Predicted red rise by December 2026 | Predicted Kₛ return in early 2026 |
|---|---:|---:|
| 0.316 µm, spherical grains | 2.33× | 60.2% |
| 1.00 µm, approximate scattering | 2.63× | 4.2% |

We [rescaled measured artificial-star responses](oxygen_ks.csv) to those predicted returns. For the smaller grains, just one of 227 trials gave a result as low as the real measurement. For the larger grains, 51 did. The comparison patches share images and background structure. These counts test sensitivity to specific models and cannot set universal limits on grain size.

The smaller-grain example also predicts **a gain of 1.25 µJy** at 4.5 µm from 2004 to 2014–19. Spitzer measured a loss of about 8 µJy. The larger grains get the direction right but predict a loss of only about 3 µJy. The early star itself may have varied. Holding its January 2004 spectrum fixed underpredicts both May and June Spitzer measurements in examples with widely different recovery rates.

## Which star faded in Spitzer?

Spitzer blurs the two stars together. We went back to the detector images and asked where a change in brightness would best reproduce the pattern across pixels. The stars land on different parts of the detector from exposure to exposure. That gives us several slightly different views of the same crowded field.

![Spitzer changes, artificial-source trials and best positions for the changing light](../../assets/recovery-and-infrared-astrometry/f02.webp)

*H marks the Hubble position and N the northern neighbor. Each position map has its own scale. The first includes the 2004 observations. The other two use only later images.*

At the Hubble position the 2004 source exceeded the 2014–19 average by **10.56 µJy at 3.6 µm and 8.40 µJy at 4.5 µm**. We simulated the loss of a source in [156 comparison regions](paired.csv). When we placed the disappearing light at the northern neighbor, five trials favored the Hubble position as strongly as the real data did. When we placed it at Hubble, 38 did. The large decline favors the original star. The smaller [2014–19 decline](light.csv) could belong to either star.

There is a second, more puzzling signal. Three matched pairs of exposures on 27 May and 10 June 2004 give rises of 5.57, 6.08 and 5.68 µJy at 3.6 µm when we force the change to occur at the Hubble position. Letting the position move puts the strongest change about 1.6″ southeast. Fitting both positions reduces the rise at Hubble to 3.35 µJy, a value reached by 13 of 87 comparison patches. One pair is near the detector edge, and 4.5 µm shows no corresponding rise to the southeast. We cannot assign this possible two-week event to the star.

## Did the star fade before February 2009?

Four ground-based red images from 15 February 2008 favor an already faint source. We matched the sharp Hubble images to the ground camera's blur and estimated how the surrounding stars would look through its filter. A bright spot near the target appeared in just one of two 2023 Hubble F606W exposures, consistent with a cosmic ray. Combining both exposures and suppressing discrepant pixels substantially improved the comparison for other red stars in the field.

![Comparison of the two Hubble visits and ground-based residuals against the early and late fields](../../assets/recovery-and-infrared-astrometry/f03.webp)

The 2008 measurement was **0.72 µJy below** the prediction from the bright 2003 scene, with local scatter of 0.15 µJy. It was only **0.12 µJy above** the prediction from the faint 2023 scene, with scatter of 0.16 µJy. The [individual frame checks](jack.csv) agree. Comparing 2008 directly to ground images from 2004 is less conclusive, especially when the close neighbor can vary. A weak red excess in April 2009 depends on the assumed stellar color. Images taken through a helium filter show no persuasive excess above the surrounding continuum.

If the star had already faded in February 2008, our illustrative 2008 launch would be too late to explain that change. In the silicate models, the ejected material needs roughly a year to cool enough for grains to survive at 1,400 K. A 2006 launch would allow time for this and would still predict a substantial rebound if the star supplied most of the late red light.

Two [Siding Spring catalog entries](sss_orphans.csv) on 5 February 2009 make a tempting case for a flash. The reported brightness increased by a factor of 2.46 in 58 minutes. The position moved closer to the star. But it also crossed from south to north.

![Expected and measured Siding Spring positions for an increase in light at the Hubble star](../../assets/recovery-and-infrared-astrometry/f04.webp)

If the same background stars contributed to both measurements, adding light at the Hubble position would pull the center of light straight toward it. The first entry was 3.80″ west and 2.43″ south. At the reported brightness ratio we expect 1.54″ west and 0.99″ south. The second entry was 1.92″ west and 0.89″ **north**, a 1.91″ mismatch. The software may have grouped different pixels together in the two exposures. A real flare mixed with that effect remains possible.

All four exposures from that night remain missing from the [public Siding Spring image archive](https://sbnarchive.psi.edu/pds4/surveys/gbo.ast.catalina.survey/data_calibrated/E12/). Four comparison exposures from July 2013 were retrievable. Cerro Burek observations in Argentina on 4 and 6 February 2009 could bracket the event if the site fell on the detector and the frames are deep enough. We have no target pixels from either station on those nights.

## What would resolve the question?

A surviving star behind dust, an intrinsic decline or a collapse to a black hole all remain possible. A distant dust cloud could also be reradiating a past flash as an infrared echo. An independent calculation with [interstellar dust spectra](https://www.astro.princeton.edu/~draine/PAHspec/PAHspec.html) can reproduce the color from the two Webb bands. Measuring 10 µm light alongside fresh 7.7 and 21 µm observations would test that explanation. An apparent age of 16–20 million years for eleven nearby blue stars depends strongly on extinction and membership. Those stars cannot establish the fate of this one.

**The most useful single measurement is a repeat Hubble ACS F814W image.** The January 2025 Hubble exposures at the site used a narrow filter around hydrogen emission. Ground images with red filters have so far lacked the precision needed to measure the expected changes.

![Recovery of simulated red-light increases in 708 patches of the galaxy](../../assets/recovery-and-infrared-astrometry/f05.webp)

We tested a repeat by adding artificial stars at [708 nearby positions](depth_results.csv), including the close neighbor and varying the assumed image blur and alignment. With about 700 seconds of exposure per epoch in different years, 97.5% of the simulated fast recoveries exceeded a change of 0.089 µJy, halfway between the two December 2026 examples. Only 1.4% of the slow recoveries crossed that line. Intermediate cases overlap. These are simulations of the measurement, and the forecast must be updated for the actual observation date.

A red repeat close in time to Webb images at 2 and 4.4 µm would go further. It would tell us both whether the light at the original position is increasing and whether its color matches the predictions of a star emerging from dust.

## Supporting tables

The [near-infrared recovery measurements](recovery.csv) accompany the Gemini comparison. The [initial 87 tests](initial-tests.csv) record the earlier exploration, including negative and inconclusive results. Later measurements in this article and the [survey](https://skydex.org/hst-f814w-faders-infrared-219) supersede preliminary estimates.

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST, VLT, Gemini South, Spitzer, JWST and Siding Spring teams. HST F814W on 2003-02-03 and 2023-12-28, VLT Ks in January 2004 and 2013, Gemini South Ks on 2026-01-17 and 2026-02-07, IRSA Spitzer IRAC 2004 and 2014–19, JWST 2024 at ICRS 169.553735, −32.828286 deg. Siding Spring detections are catalog entries only.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) for the summary and all attachments.
