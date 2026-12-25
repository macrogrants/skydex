# Will the fading star in NGC 3621 come back?

**HSC 44261340 lost roughly 97% of its red light between two Hubble observations.** If the star survived behind an expanding cloud of dust, we might catch it brightening again. A simple expanding cloud permits up to 2.7 times as much red light in December 2026 as in December 2023. The star could also stay faint behind a patchy cloud. We searched the archives for a way to test that prediction.

We found a useful test at another wavelength. In 25 Gemini South exposures from early 2026, we see **no substantial return of the lost near-infrared light**. For one steady red supergiant spectrum and a specific dust law with strongly wavelength-dependent extinction, a substantial red rise would have required more near-infrared light than we see. Other versions still allow a large optical rebound. The red Hubble measurement that would settle the original prediction is missing.

This investigation builds on Craig Vander Galien’s [original Skydex finding](https://skydex.org/ngc-3621-hsc-44261340-fade) and archival analyses by Joshua Wolk and James Guillochon. The coordinates are **169.553735°, −32.828286°** in the ICRS reference frame. The target is in the same galaxy as supernova SN 2024ggi, at a different position.

## Why a small change in dust could make a large difference

Imagine a steady star ejecting a fixed mass of dust. If the cloud expands at constant speed and covers the same fraction of the sky seen from the star, its material spreads over an area proportional to the square of its age. The column of dust in our sightline falls in inverse proportion. The fraction of light that gets through depends exponentially on that column.

We remeasured the star in Hubble's broad red F814W filter. At the original position, we estimate **3.0 ± 0.2 microjanskys (µJy)** on 3 February 2003 and **0.10 ± 0.04 µJy** on 28 December 2023. These are flux densities. The uncertainties include variation between measurement methods. In each image we fitted a nearby star separately, just 0.285 arcseconds to the north-northwest. We checked the calibration by [adding artificial stars to the field](color_inject.csv).

The early source was exceptionally red. In Hubble’s green F555W filter it supplied about 0.20 µJy, just one fifteenth of its red flux density. The [near-infrared measurements](adopt.csv) eleven months later point to a much brighter source at long wavelengths. A reddened supergiant spectrum can fit those colors, although the star may have changed between visits.

If all the residual light comes directly from the original star, about one photon in thirty was getting through in 2023. With a 2008 launch, the optical depth of the new dust falls from about 3.40 in late 2023 to 2.41 three years later. The forecast rises to **0.27 µJy**, still only about 9% of the 2003 flux. Moving the launch from January 2004 to February 2008 gives a range of 2.30–2.71 times the late 2023 level. We chose these dates to illustrate the effect of timing. The observations do not establish a launch date.

**The 2.7× figure is a ceiling within this model.** Let E and L be the early and late total red fluxes, and C any steady contribution. For each part of the star and each wavelength, let X be the fraction transmitted in 2023. In late 2026 the fraction becomes X raised to p, with p = [(2023.99 − 2008)/(2026.99 − 2008)]². Averaging that power over a patchy screen gives at most the power of the average, because the function bends downward. The total must therefore obey

```
L ≤ F(2026) ≤ C + (E − C) × [(L − C)/(E − C)]^p
```

With E = 3.0 and L = 0.10 µJy, the maximum is 0.269 µJy. If a steady source supplies half of L, it drops to 0.214 µJy. Clear gaps between opaque patches could give almost no increase even with no other star. Moving the launch to mid-2006 lowers the maximum without a companion to 0.252 µJy. These [direct light calculations](screens.json) assume a steady spectrum, fixed coverage and optical depth falling as the inverse square of time since launch. Scattering and thermal emission need separate treatment.

The biggest uncertainty is who owns that last bit of light. Even after fitting the northern neighbor, another source could lie almost exactly along the same sightline. Webb offers a clue. In [Joshua Wolk’s analysis](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faint-counterpart-and-motion) of the June 2024 data, all four exposures at 7.7 µm and six at 21 µm favored the old position over the northern neighbor. Blending complicates the measurement, especially at 21 µm.

We calculated [two examples](color_M2fit.csv) with the same kind of cool star, the same 2008 launch and graphite dust. We adjusted the dust radius and coverage in each to match the two Webb measurements. The examples also differ in stellar luminosity and foreground extinction. We included scattered light, which can reach us even when the direct view is blocked.

| Fraction of 2023 red light from the star and its shell | December 2026 F814W | December 2027 F814W | December 2027 Webb F200W |
|---|---:|---:|---:|
| 100% | 0.263 µJy | 0.331 µJy | 0.681 µJy |
| 2.5% | 0.116 µJy | 0.127 µJy | 0.135 µJy |

Both examples leave the star shining behind dust. One would look almost unchanged in a new red image. Even a strong recovery could include a substantial contribution from scattered light.

## How close could a second star hide?

We tested [stellar colors and positions](positions.json) in 16 individual Hubble exposures. At each trial separation we put a simulated second star into 708 patches of the galaxy, varying the direction, telescope response and registration. We compared its recovered signal with the largest fitted amplitude in 36 directions on the real images. We let the primary and northern neighbor vary. The 2003 red image sets the origin. The fit uses the early blue and green images and the three late optical bands.

For example, a projected giant at 4,477 K can account for 0.079 µJy of the 2023 red light. In one direct-light fit that leaves only a 1.66× total rise. With 5 milliarcseconds of alignment scatter per axis, 520 of 708 simulated giants looked as faint as the real limit at a separation of 10 milliarcseconds. At 40 milliarcseconds only 25 did. Raising the alignment scatter to 12 milliarcseconds raises that last count to 86. A heavily reddened star of the same age as the primary can give a 1.06× rise, though it needs much more extinction than the primary. The tests constrain wider blends much better than close companions.

These examples use a reddened M2 supergiant, solar Geneva evolution tracks and CK04 atmospheres for the second source, with a wavelength exponent of 0.5 for the new dust. They fit the optical colors and earlier infrared constraints without balancing the energy reradiated by the dust. They do not identify a companion. A future measurement should report both the light at the known position and the location of any change. Even a simulated rise placed exactly at the star can shift by about 20 milliarcseconds between reductions of the two 2023 visits when different core pixels are masked.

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

## Which dust models would already have revealed themselves?

The February 2026 images give a second test. Compared with VLT on 13 January 2004, eight Gemini exposures in J and seventeen in H on 6–7 February show losses of **5.31 and 6.63 µJy** near 1.25 and 1.65 µm. After fitting the neighbor separately, the February levels are −0.31 and −1.07 µJy. Negative estimates mean the fits fell below the local background. The two early H pointings independently give losses of 5.14 and 8.22 µJy, a warning about precision.

The [two peaks to the north](positions.json) lie approximately 0.26″ and 0.29″ away. Letting both vary separately gives losses of 5.48 and 5.98 µJy at the Hubble star. In each full-stack test, at most one of 284 trials with a simulated loss confined to the two northern peaks produced so large a deficit at the target. This test uses the fitted profiles, shifts the northern pair by up to 0.06″ along one axis and adds no new photon noise. The early images and astrometric reference are shared. Closer contributors remain possible.

**Suppose Hubble measured an increase of 0.15 µJy from December 2023 to December 2026.** How much would Kₛ have brightened between January 2013 and February 2026? Use direct light from a steady M2 supergiant with 2.1 magnitudes of fixed visual extinction and a dust launch in 2008. Let the added optical depth vary as wavelength to the power −s. At each possible dust depth, integrate both changes across the filters, using 2MASS bands as infrared proxies. The [lowest ratio of infrared to red change](minima.csv) applies to any fixed mixture of these patches. Each patch contributes at least that ratio times its red change. Constant neighbors cancel. Neither optical total has to be exact.

| Dust exponent s | Minimum Kₛ increase for +0.15 µJy in red | Minimum J + H + ΔKₛ |
|---:|---:|---:|
| 0.25 | 1.48 µJy | 3.19 µJy |
| 0.50 | 2.38 µJy | 5.18 µJy |
| 1.00 | 3.62 µJy | 8.04 µJy |
| 1.50 | 4.18 µJy | 9.88 µJy |
| 2.00 | 3.23 µJy | 10.64 µJy |

The last column separately minimizes the sum of the February J and H levels and the Kₛ increase. The sum tests consistency across bands. It has no interpretation as a luminosity. At high s some infrared light already escapes in 2013, reducing the available Kₛ change. With perfectly gray dust this ratio argument alone gives no positive floor because Gemini observed earlier than the proposed red repeat.

**The twelve February 7 Kₛ exposures give +0.54 µJy with local scatter of 0.98.** The three-band sum is −0.83 µJy with scatter of 3.71. We fitted two positions and a sloping background within 1.08″ for J and H and 0.84″ for Kₛ. The [284 comparison positions](february.csv) use the same locations in each band. The table starts at the target, followed by offsets in 0.12″ grid pixels. Jloss and Hloss compare 2004 to February 2026, Kloss compares 2004 to 2013 and dK compares February 2026 to 2013. The J and H levels have correlation +0.86, so adding separate variances would underestimate the scatter. After adding the minima for s = 1.5 to the comparisons, zero trials in Kₛ and one in the sum were as low as the observations. The patches overlap. These counts describe sensitivity and cannot give rejection probabilities.

For s = 1.5 the minimum ratio lies between 27.8627 and 27.8650. We bounded the ratios by dividing each change by depth and bounding the resulting decreasing functions at opposite ends of each interval. Beyond depth 200 at 0.8 µm, a subset of Kₛ wavelengths alone supplies a rising lower bound. The grid uses 2013.07 for the early epoch. Using the actual January 1–2 dates raises 4.18 to about 4.20 µJy. With fixed extinction between 1.7 and 2.5 and three launch dates from 2006.5 to 2009.097, the sampled minima span 3.23–4.93 µJy.

**Calibration changes the strength of this result.** The February fit implies a 2004–13 loss of 9.19 µJy. An [alternate reduction](screens.json) uses the working 11.3 µJy loss, for which 4.18 µJy means 37% recovery. February alone gives 6.7% recovery. Subtracting the predicted fraction of each local loss preserves the common 2013 image. Six of 268 comparison residuals are as low. With a loss of 15.3 µJy and 80% response the count grows to 38. These February estimates share exposures with the January–February result above.

For fixed optical totals and no steady neighbor, the three-band sum reaches the observed value at a predicted 3.08 µJy plus the fifth percentile of the comparison fluctuations. Using that as a working sensitivity threshold, the largest red ratios are 2.69× for gray dust, 1.81× for s = 0.5, 1.55× for s = 1 and 1.46× for s = 1.5. Using the first percentile instead raises the last to 1.92×. These are conditional thresholds.

We also fitted six Hubble fluxes and the six infrared measurements jointly, allowing the optical totals, fixed extinction and 2004 infrared brightness to move. The weighted squared residuals include correlations within each instrument group and allowances for calibration. Requiring +0.15 µJy changes the cost from 4.80 to 24.92 at s = 1.5 and from 4.34 to 4.75 for gray dust. Fitting only one star with Kₛ rescaled to an 11.3 µJy loss and 80% response reduces the first penalty from 20.12 to 9.27. A forced 2.5× fit at s = 1.5 can start at just 0.017 µJy and end at 0.043. **Measure the absolute increase on a common scale.** The costs compare assumptions. They give no odds of survival.

## Could the shell itself change?

[Two experiments with a silicate shell](shells.json) include scattered light. In one, letting the outer edge hit an equal mass of gas in mid-2024 changes the late-2026 red ratio from 2.61 to 2.27. The inner layers continue expanding before they collide. In a separate fit with initial grain radius 1 µm, gas at 1,400 K and one extra dust mass available to stick, suppressing the rise through grain growth would require about 74% more dust mass, or 69 times the smooth collision rate. This is a model requirement. We have no measurement of such growth. The no-growth and 70-fold cases predict 12.89 and 8.47 µJy at 10 µm in late 2026, while both give about 25 µJy at 21 µm. A simultaneous pair of Webb measurements would help separate them. Changing coverage, new dust, evolving thermal or scattered light and stellar variability can all invalidate the direct-light limits.

## Which star faded in Spitzer?

Spitzer blurs the two stars together. We went back to the detector images and asked where a change in brightness would best reproduce the pattern across pixels. The stars land on different parts of the detector from exposure to exposure. That gives us several slightly different views of the same crowded field.

![Spitzer changes, artificial-source trials and best positions for the changing light](../../assets/recovery-and-infrared-astrometry/f02.webp)

*H marks the Hubble position and N the northern neighbor. Each position map has its own scale. The first includes the 2004 observations. The other two use only later images.*

At the Hubble position the 2004 source exceeded the 2014–19 average by **10.56 µJy at 3.6 µm and 8.40 µJy at 4.5 µm**. We simulated the loss of a source in [156 comparison regions](paired.csv). When we placed the disappearing light at the northern neighbor, five trials favored the Hubble position as strongly as the real data did. When we placed it at Hubble, 38 did. The large decline favors the original star. The smaller [2014–19 decline](light.csv) could belong to either star.

We also fitted the two northern peaks separately in 278 Spitzer frames. The [long decline still favors Hubble](positions.json). For the change from 2014–15 to 2016–19 the preferred site switches depending on which northern peak we use. That smaller decline is a poor test of dust around this particular star.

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

The [25 December 2026 archive check](archives.json) found 155 Hubble records at the position, with no later F814W visit. The Siding Spring release manifest and two directory orderings still lacked 5 February 2009. The direct night address returned 404. The manifest and alternate listing recovered all four July 2013 comparison images. This tests public availability only.

Could one February entry have been a moving object? A source 28″ south on the fourth exposure matches the first entry within 0.004 magnitude. Its catalog flux rose by 48% between exposures two and four while its normalized peak rose just 3%. The extraction flag changed from 0 to 2. Excluding the February event and July control night, on 40 of 41 nights with both flags, the same source averaged brighter under flag 2. Brightness alone gives little support for the proposed track. The pixels are still needed.

## Could we have missed a periodic return?

Four [additional Gemini nights](cadence.json) challenge some repeating light curves. Sixteen exposures on 28 June 2025 UTC, with filenames starting S20250629, show little recovery. A model changing period from 355.968 to 357.929 days in January 2013 fits June yet predicts 74% recovery on 10 December 2025. We measured −17% with local scatter of 21 percentage points relative to January 1, 2013. Using January 2 gives −11% with scatter of 17 points. Both estimates share the December data. Short May and December 2024 visits also favor a faint source.

Other curves still fit. To bracket recurrence of the January 2004 phase, try June 23 and 30 and July 7 and 15 in 2027 near midnight UTC for the short cycles, then April 10 and 24 and May 8 in 2028 near 01:00 UTC for periods of 737.85–739.87 days. Within the tested clock ranges, at least one visit in each respective set should recover 73% or 81% of the lost Kₛ light if the curve has a fixed shape with at most seven harmonics and stays between −0.2 and 4 in recovery units. A sharper peak or further period changes could evade the test. These are proposed dates.

## What would resolve the question?

A surviving star behind dust, an intrinsic decline or a collapse to a black hole all remain possible. A distant dust cloud could also be reradiating a past flash as an infrared echo. An independent calculation with [interstellar dust spectra](https://www.astro.princeton.edu/~draine/PAHspec/PAHspec.html) can reproduce the color from the two Webb bands. Measuring 10 µm light alongside fresh 7.7 and 21 µm observations would test that explanation. An apparent age of 16–20 million years for eleven nearby blue stars depends strongly on extinction and membership. Those stars cannot establish the fate of this one.

**The most useful single measurement is a repeat Hubble ACS F814W image.** The January 2025 Hubble exposures at the site used a narrow filter around hydrogen emission. Ground images with red filters have so far lacked the precision needed to measure the expected changes.

![Recovery of simulated red-light increases in 708 patches of the galaxy](../../assets/recovery-and-infrared-astrometry/f05.webp)

We tested a repeat by adding artificial stars at [708 nearby positions](depth_results.csv), including the close neighbor and varying the assumed image blur and alignment. With about 700 seconds of exposure per epoch in different years, 97.5% of the simulated fast recoveries exceeded a change of 0.089 µJy, halfway between the two December 2026 examples. Only 1.4% of the slow recoveries crossed that line. Intermediate cases overlap. These are simulations of the measurement, and the forecast must be updated for the actual observation date.

Keep the 2023 image in the comparison. Under the direct model with the same totals and 2008 launch, the largest rise from late 2026 to late 2027 is only 0.071 µJy. [Simulations using the 2023 visits](screens.json) picked up a one-year rise of 0.069 µJy in 44% of trials at a threshold exceeded by about 5% of unchanged sources. Using one deeper image raised that to 75%. A precise December 2026 measurement of 0.200 µJy would predict 0.236–0.248 µJy in December 2027 assuming exact earlier totals. Allowing 2.8–3.2 and 0.06–0.14 for those totals widens that interval to 0.218–0.262. Another ±0.03 on the hypothetical repeat widens it to 0.178–0.297.

A red repeat close in time to Webb images at 2 and 4.4 µm would go further. It would tell us both whether the light at the original position is increasing and whether its color matches the predictions of a star emerging from dust.

## Supporting tables

The [near-infrared recovery measurements](recovery.csv) accompany the Gemini comparison. The [initial 87 tests](initial-tests.csv) record the earlier exploration, including negative and inconclusive results. Later measurements in this article and the [survey](https://skydex.org/hst-f814w-faders-infrared-219) supersede preliminary estimates.

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST, VLT, Gemini South, Spitzer, JWST and Siding Spring teams. HST F814W on 2003-02-03 and 2023-12-28, VLT Ks in January 2004 and 2013, Gemini South J and H on 2026-02-06/07, additional Ks from 2024–25 and Ks on 2026-01-17 and 2026-02-07, IRSA Spitzer IRAC 2004 and 2014–19, JWST 2024 at ICRS 169.553735, −32.828286 deg. The February 2009 Siding Spring detections are catalog entries only.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) for the summary and all attachments.
