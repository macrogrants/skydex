# Why the same star kept going dark

*An archival investigation in Andromeda · Will DePue with OpenAI Codex · 25 December 2026*

Hubble took two pictures almost a decade apart. In June 2012 a star in Andromeda was down to a fifth of its old brightness. In February 2022 it looked almost exactly as faint. We were hunting for massive stars that might have collapsed into black holes without a brilliant explosion. What happened between those pictures makes this a very different story.

Six months after the first low, **Hubble saw the same spot shine nearly ten times as brightly**. Once we knew to look for a cycle, we could ask a much harder question. Could pictures taken years earlier have told us when to look for the star again?

![Four Hubble images showing red light at 100%, 19%, 180% and 20% of the October 2003 level.](../../assets/m31-hsc-31470216-pulsation/hubble.webp)

## A test across a decade

We pulled 40 images from Pan-STARRS, a survey in Hawaii. In January 2011 the star was bright. In July it was faint. By February 2012 it had brightened again. Even the light that returned in these earlier pictures came from within a fraction of an arcsecond of the position Hubble would later see change.

Using only the Hubble and Pan-STARRS measurements through 2014, we found a cycle of roughly 324 days. We carried that timing forward without resetting it, then compared it with 167 usable red images from the Zwicky Transient Facility in California. The star was generally brighter in the predicted bright months. The old timing also put it near a low in February 2022. Another team of observers had left a clue years before our search began. A [catalog published in 2004](https://arxiv.org/abs/astro-ph/0401374) places a variable with a roughly 328-day cycle very close to this spot once we correct a systematic offset in its coordinates.

We designed this test after finding the Hubble return. We adjusted the scale and baseline of the predicted curve to the later observations. [Timing, annual sampling and failed tests](timing.md)

The California images on their own favor about 316 days. Combining the optical observations gives roughly **322 days**, or ten and a half months. An exact 328-day cycle drifts out of step by the later years. The changing estimates could reflect real variation, gaps in the observations or both. The conclusion we trust is that the star gets bright and faint repeatedly on a timescale close to a year.

## Why a giant star can look as though it switched off

Our leading explanation is a pulsating red giant. Gravity pulls the star’s extended outer layers inward and pressure pushes them outward. In a giant, the trip can take months. As the gas cools, molecules can form that absorb particular colors very efficiently. In oxygen-rich giants, titanium oxide can block so much visible light that the star appears to vanish even while it continues to radiate strongly in the infrared. [Stellar pulsation models](https://arxiv.org/abs/1702.05433) · [How molecules change a giant’s visible light](https://arxiv.org/abs/astro-ph/0106571)

That explanation led to two tests. First, the Canada–France–Hawaii Telescope had photographed the field through filters sensitive to two different molecules. We compared the star with nearby giants whose chemistry other astronomers had estimated. Its color fell right among the oxygen-rich candidates, far from the small carbon-rich comparison group. Second, the Spitzer telescope saw infrared light fade and return close to the same position, in step with the optical cycle. The same shifts in color and temperature that dim visible light can also change the infrared. Matching the sizes of both swings with one simple stellar model was harder. Spitzer caught only three seasons during the cycle test, and its images blend several stars. [Comparison catalog](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/259/41)

![Predictions compared with later measurements, the independently fitted cycle lengths and the two-filter color test.](../../assets/m31-hsc-31470216-pulsation/timing.webp)

One prediction failed. The changing-star model that best matched Hubble predicted a much larger infrared swing than Spitzer recorded. A more flexible dust model can fit both if a different star supplies about a fifth of the faint light in one near-infrared filter. We have no direct measurement of that contribution. [Colors, positions and model tests](atmosphere.md)

A single cloud orbiting once every eleven months has a problem. Around a star twice the Sun’s mass, that orbit would sit at about 1.2 times Earth’s distance from the Sun. For a giant shining as brightly as 5,000 Suns, directly illuminated grains that absorb and emit efficiently would reach about 2,200 kelvin there. That is hot enough to make ordinary dust difficult to maintain. The mass and brightness are examples. Pulsation could still lift gas into cooler regions where dust forms and adds to the dimming.

The star resembles the pulsating giants called Miras. One infrared measurement is unusually faint compared with the Miras astronomers use to measure distances. A spectrum during a bright phase and another during a low could tell us whether molecular absorption strengthens as the star dims. Measuring the motion of the atmosphere would give us a direct test of pulsation. [Mira calibration](https://arxiv.org/abs/2312.08423)

## How many other disappearances could work this way?

We started with [219 positions](https://skydex.org/hst-f814w-faders-infrared-219) where red light faded and something interesting happened in the infrared. Hubble came back late enough to check 110 of them under our timing and image-quality rules. At 35, the light climbed back above half its old level. Eight of those were caught faint yet again. We cannot estimate how often this happens to stars in general from a sample chosen for fading.

![Eight positions before, during and after a return](../../assets/hst-f814w-faders-infrared-219/again.webp)

Only those eight returns had enough later coverage for this test. Some entered the sample because of that final faint image. At 75 other positions we saw no return on the dates Hubble sampled. Another 105 lacked suitable follow-up. The original low was inconclusive in four. [Every position](../hst-f814w-faders-infrared-219/recovery-census.csv) · [How we counted](../hst-f814w-faders-infrared-219/recovery.md)

Of the 35 recoveries, 26 were in Andromeda. At six of those positions, repeating cycles predicted missing seasons in the California images better than both a constant brightness and a yearly cycle. Only three of 312 nearby comparison positions passed those same tests. Making a stricter allowance for seasonal observing gaps reduced the six to three, including the star pictured above. For all six, cycles fitted to the California observations alone put the earlier Hubble recovery above the preceding low.

A useful check came from a different galaxy. In Triangulum we found a position that dropped to 19% of its old light, returned to 70% and fell to 24%. Just 0.05 arcseconds from that spot, [another group had already identified a likely Mira with a 257-day cycle](https://doi.org/10.1093/mnras/stae1140). This is a concrete example of how a search designed to find dying stars can pick out stars still pulsating.

## The star that still worries us

In the [Sculptor galaxy](https://skydex.org/ngc-253-hsc-73317313-fade), one source lost so much infrared light that we could find no match among [417 SPIRITS catalog entries](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJ/877/110/table3) when we required both the size and the fraction of the decline at two wavelengths. Assign half the change but none of the remaining light to another source in the same patch of sky and five comparisons qualify. Getting the identity right matters enormously.

Dust gives us a way to test what happened. If it encloses a star, the light it absorbs has to come back out as heat. In a simple model with a steady 3,100-kelvin star and a complete, expanding shell, the most generous of our main calculations allowed about 64,000 Suns of starlight. A star still shining at 100,000 Suns would have heated the shell too much. A cloud crossing our particular view could block the star while absorbing only a sliver of its total light. Colder material, uncertain measurements of the infrared background or a change in the star’s own power could also change the conclusion.

An abrupt, quiet shutdown also runs into trouble. If the star stopped shining by October 2009, ordinary dust reradiating its earlier light would be far too cold to explain the near-infrared light in June 2010. This assumes both measurements trace the same source and limits the earlier luminosity to 200,000 Suns. A brighter flash or a neighbor could change the answer. [Energy budget](../ngc-253-hsc-73317313-fade/hidden.md) · [Survival, merger and accretion](../ngc-253-hsc-73317313-fade/heaters.md)

For [the star in NGC 3621 that started this search](https://skydex.org/ngc-3621-hsc-44261340-fade), the same test is much less decisive. A small change in a near-infrared measurement leaves room for a surviving star. A new Hubble image in the original red filter would measure whether it has brightened again.

## The other investigations

In [NGC 4395](https://skydex.org/ngc-4395-hsc-23257348-nova) the bright image appears to have caught a nova in eruption. In [M74](https://skydex.org/m74-1293-infrared-pair) Webb separates two changing sources. A repeating wave predicts the combined infrared light better than one permanent drop in 15 of 16 intervals. The [NGC 6946 star](https://skydex.org/ngc-6946-hsc-21042694-fade) had been faint in 2001, long before its 2018–19 decline. We have no secure return after that decline. [Model comparisons](../hst-f814w-faders-infrared-219/comparisons.md)

In [M83](https://skydex.org/m83-spirits-14akj-optical) the proposed optical counterpart of SPIRITS 14akj remains uncertain. A different M83 source, HSC 69672763, brightened in the predicted seasons. Five apparent disappearances in Triangulum were image-combination errors. [The earlier illustrated review](../hst-f814w-faders-infrared-219/returns.md) covers these cases and the wider searches.

The most useful clue in Andromeda was the timing. **The star looked faint twice in ten years because both pictures appear to have caught a repeating low.** For Sculptor we have a different clue, the missing heat. Measuring it more precisely will narrow down where a surviving star could hide. We have yet to identify a new black hole.
