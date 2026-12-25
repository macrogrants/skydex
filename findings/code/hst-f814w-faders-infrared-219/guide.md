# A star faded in the Sculptor Galaxy. What kept the dust warm?

*Will DePue with OpenAI Codex · 25 December 2026 · Preliminary archival investigation*

In September 2006, Hubble photographed a star in the direction of [NGC 253](https://skydex.org/ngc-253-hsc-73317313-fade), the Sculptor Galaxy, about 11 million light-years away. When Hubble looked again in 2020 and 2025 the star was too faint to detect. Webb sees a compact infrared glow at almost exactly that spot. We wanted to know whether a star could still be shining there.

![Two Hubble exposures in September 2006 and the later visits in 2020 and 2025](../../assets/ngc-253-hsc-73317313-fade/f01.webp)

We started with [Craig Vander Galien’s discovery in NGC 3621](https://skydex.org/ngc-3621-hsc-44261340-fade). A star had lost about 97% of its red light. A massive star might collapse into a black hole without a brilliant supernova. A surviving star could also disappear behind its own dust. Both possibilities made us curious about the other apparent disappearances hidden in the archives.

We searched roughly ten million points of light in Hubble images. We found **219 places** where a big drop in red light coincided on the sky with a change in infrared light. Four optical changes were inconclusive and 105 lacked a suitable later visit. Of the 110 we could check, 35 rose above half their old brightness. Of those, 15 went above their original level. Eight had enough coverage for us to see what happened next. All eight faded again. We had selected these places partly because they looked faint on a later date, so that pattern deserves caution.

![Hubble catches eight returns followed by another low](../../assets/hst-f814w-faders-infrared-219/again.webp)

**The remaining 75 are positions where we saw no return on the dates available.** They include stars that could have risen and faded between visits. We cannot count stellar deaths from these images. We can identify individual stars worth watching and test what powered their changing light.

## What makes NGC 253 unusual

If one star supplied both the changing light and the remaining light in Spitzer images, it lost about 92% of its brightness at 3.6 microns and 82% at 4.5 microns between 2006 and 2015–16. Of 417 comparison sources, five showed changes at least that large in absolute terms in both bands. Four did so in percentage terms. None passed both tests. If neighbors supplied half the decline and none of the remaining light, five pass. This comparison depends on resolution and sampling. [Positions, comparison objects and alternative fits](../ngc-253-hsc-73317313-fade/hidden.md)

![The 2006 Hubble position compared with Webb infrared observations](../../assets/ngc-253-hsc-73317313-fade/f12.webp)

By October 2009 the position already looked faint in red light. If the star had quietly stopped shining by then, any echo of its last light reaching us in June 2010 would have to come from dust a long way from the star. In our tests, ordinary dust at that distance stays too cold to account for even 1% of the near-infrared excess measured that June relative to 2019. That calculation allows up to 200,000 Suns of earlier luminosity and assumes grains in thermal equilibrium. A bright flash, a later shutdown, very small grains or light from another star could change the answer.

**If the June light belonged to this system, something probably continued heating the dust.** A complete expanding shell around a steady star as powerful as 100,000 Suns would usually give off too much infrared light in our models. A small patch in our direction could hide the star while letting much of its light escape. A contracting remnant after a merger or gas falling into a black hole could also supply the heat. The three explanations fit about equally well. [Model comparison](../ngc-253-hsc-73317313-fade/heaters.md) · [Dust along our line of sight](../ngc-253-hsc-73317313-fade/sightline.md)

## What happened in the other fields

| Investigation | What the observations tell us |
|---|---|
| [NGC 3621](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) | A 2.7-fold rise in red light is the upper end of one model of expanding dust. Gemini limits some versions of that model. We need another Hubble image in the original filter for a direct test. The February 2009 Siding Spring images remain unavailable. |
| [Andromeda](https://skydex.org/m31-hsc-31470216-pulsation) | A star caught faint nearly a decade apart brightened almost tenfold in six months between those visits. A roughly 320-day cycle predicted later bright months. A pulsating red giant is the leading explanation. |
| [NGC 4395](https://skydex.org/ngc-4395-hsc-23257348-nova) | Hubble likely caught a nova in March 2014. Two close stars complicate the infrared identification. The August change lines up better with the optical transient than the March change does. |
| [NGC 6946](https://skydex.org/ngc-6946-hsc-21042694-fade) | The position was already faint in 2001, long before the later 81% decline. We could establish neither a later return nor which star brightened in the infrared. |
| [M74](https://skydex.org/m74-1293-infrared-pair) | Webb separated two changing infrared sources only 0.128 arcseconds apart. Older observations combine their light. A repeating curve predicted changes in that blend better than the single-event models. |
| [M83](https://skydex.org/m83-spirits-14akj-optical) | The eastern star lost about 88% of its red light. It is a plausible optical counterpart of the known infrared variable SPIRITS 14akj. The crowded field leaves room for other contributors. |

![The Andromeda star in four Hubble images](../../assets/m31-hsc-31470216-pulsation/hubble.webp)

The [survey](https://skydex.org/hst-f814w-faders-infrared-219) and the seven investigations above include work from separate searches. The NGC 4395, NGC 6946 and M74 cases in the table came from outside the 219. The [earlier illustrated review](returns.md) also covers NGC 4258, NGC 300, the other M74 variables, the M33 image failures and tests on the individual exposures.

## Check the measurements

| Question | Data and calculations |
|---|---|
| What happened at every position? | [All 219 outcomes](recovery-census.csv) · [1,058 Hubble visits](recovery-visits.csv) · [Criteria and control tests](recovery.md) |
| Could the early images predict the later ones? | [Optical fits](optical.md) · [3,176 paired Spitzer measurements](spitzer-days.csv) · [Infrared refits](cadence.md) · [Why the two time cutoffs matter](forecasts.md) |
| What did Webb see twice? | [378 measurements](webb-visits.csv) · [46 same-filter comparisons](webb-ratios.csv) · [Two contrasting stars in NGC 300](webb.md) |
| Could a survivor, a merger or a black hole power the glow? | [Refit the heating models for both galaxies](../ngc-253-hsc-73317313-fade/refit.md) · [Test a passing dust cloud](../ngc-253-hsc-73317313-fade/geometry.md) · [Three other light curves](comparisons.md) |

The most useful next image of NGC 253 would repeat Webb’s earlier filters. In particular, repeating 7.7 microns alongside a shorter wavelength would help separate a change in temperature from a change in the amount of dust. Finding a stellar spectrum at the old position would give much more direct evidence of survival. We have no confirmed stellar collapse.
