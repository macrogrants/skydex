# Could a dust patch hide a luminous survivor in NGC 253?

A patch directly between us and HSC 73317313 could block almost all of the star’s light in our direction while absorbing very little of its total power. Two difficulties remain. The patch would have to become opaque quickly and stay opaque for years, including at infrared wavelengths. The observations give no direct evidence that such a patch formed. The [energy comparison](hidden.md) also allows a much fainter source of heat.

## A tradeoff between heat and speed

Consider a 3,100 K star radiating 110,500 times the Sun’s power at maximum. Its effective radius would be 5.36 astronomical units (AU). A circular patch just large enough to cover that disk, perfectly centered on our line of sight, would cover a fraction (1 − √(1 − (5.36/R)²))/2 of the sky seen from the star at distance R in AU. At 50 AU it would intercept only 0.29% of the light. This is a geometrical fraction. The chance of seeing an event also depends on how many such patches exist and how long they last.

| Distance in October 2009 | Peak intercepted power in Suns | Circular speed around five Suns | Time for a straight edge to cross the peak diameter |
|---|---:|---:|---:|
| 15 AU | 3,647 | 17.2 km/s | 3.0 years |
| 25 AU | 1,284 | 13.3 km/s | 3.8 years |
| 50 AU | 318 | 9.4 km/s | 5.4 years |
| 100 AU | 79 | 6.7 km/s | 7.6 years |

Only about three years separate the bright Hubble image in September 2006 and the faint ground observations in October 2009. The filters and resolutions differ. A circular orbit at 50 AU would be slow for a full crossing at the assumed mass and peak radius. A smaller star, larger central mass, faster transverse motion or dust forming along the sightline could change the timing. A patch only as wide as the star also gives very little time at full coverage in transit.

In a separate [heat test](patch.csv) the patch expands radially at 30 km/s, retaining its solid angle from October 2009. Radial expansion does not supply the sideways motion used in the crossing estimate. Starting at 50 AU, reradiating the intercepted light as gray thermal emission shifts each predicted measurement by less than 0.43 of its adopted uncertainty scale in the two examples below. Starting at 15 AU shifts some by over three scales. We kept the other model parameters fixed and ignored heating by nearby dust.

The [transmission test](opacity.csv) lets the optical depth decline as inverse radius squared. At 50 AU a gray patch needs a starting optical depth near 40 at 0.814 µm. If opacity instead falls as wavelength to the power −1.6, the first acceptable grid values rise to 672 and 262. Leakage at 10 or 7.7 µm sets the tightest constraint. We required the 27 terms below to fall within twice their individual scales and applied separate Hubble limits of 0.096 µJy in 2020 and 0.187 µJy in 2025. The limits use artificial stars in the surrounding field. The estimated optical depths depend on the extrapolated stellar spectrum and opacity law. Counting maximum absorption as heat while allowing some light to escape is an approximation.

## Could the star still be pulsating?

One [early spectrum model](extended.csv) gives 220, 188, 158 and 154 µJy in the four Spitzer bands against approximately 233, 179, 177 and 172 measured. The two longer wavelengths have less secure source assignments. This 110,500-Sun model uses a 3,100 K stellar template plus 370–970 K dust. Its predicted red Hubble flux is 1.36 µJy versus 1.55 observed. We used this spectrum to set an illustrative peak luminosity.

We assumed maximum light on August 12, 2006 and sinusoidal luminosity with fractional amplitude 0.4 about 78,928 Suns. Two expanding regions intercept part of the power. Each temperature scales as luminosity to the quarter power divided by the square root of radius. Optical depth falls as inverse radius squared. The initial fits suppress direct starlight completely and omit the patch’s own emission. The tests above add those contributions separately.

* [P2227](pulse.csv), the row with period 2,227.42 days, uses speeds of 26 and 100 km/s. It matches all 17 [summary measurements](predicted.csv) within one adopted scale. Replacing four Spitzer summaries with seven nights in each band gives 27 terms, with a largest residual of 1.34 scales. But the predicted Webb 11.3 minus 10 µm difference is only about 2.0 µJy against 6.69 ± 1.98.
* [P1668](color_challenge.csv), the row at 1,668.08 days, includes that difference in the fit. The speeds are 34 and 43 km/s. It predicts a difference of 3.97 µJy and stays within 1.82 scales on the 27 terms plus the color. The 4.5 µm decline measured separately from the nightly values is underpredicted by about two scales. The color shares data with the original fluxes.

These periods came from a broad search over 250–2,800 days. One early Spitzer night cannot establish a cycle. The fits assume a changed dust configuration by October 2009 and leave its formation unexplained. In the tables P is in days, v in km/s, temperatures in K, radii in AU and flux densities in µJy. The n0–n6 columns cover 3.6 µm in time order and n7–n13 cover 4.5 µm. The nightly scales combine local scatter with 12% of the measured flux in quadrature. Measurements overlap and residuals are correlated.

## Why a complete shell is harder

By July 2025 P2227 and P1668 would radiate about 104,000 and 98,000 Suns. An unobscured star would supply 12.34 and 11.66 µJy in Hubble F814W. In a spherical shell, absorption along our sightline applies in all directions. The shell must reradiate that power while the transmitted star and hot dust together stay below 0.187 µJy.

For an absorption law proportional to wavelength to the power −2.2, the [best compromise](screen_cost.csv) in P2227 requires 64.5% of the star’s power to be absorbed but permits only 51.7% in dust emission. For P1668 the figures are 62.5% and 40.6%. Smaller tested exponents of 1 and 1.6 widen the gaps. Holding other allowances fixed, the March 9, 2016 ceiling at 3.6 µm would have to reach at least 36.7 or 49.4 µJy. The local estimate is 18.2 µJy and we allowed 26.7.

The [bounds](spherical25_bound.csv) allow mixtures of gray, graphite, silicate and modified blackbody emission at 100–1,800 K. Each component has fixed emissivity, a nonincreasing absorbed fraction and an expanding radius without acceleration since October 2009. We minimized earlier flux per unit power separately in each band over the allowed temperatures. The [weights](spherical25_weights.csv) multiply each flux ceiling by a nonnegative coefficient. Summing the products gives the upper bound on absorbed fraction before reserving any red flux for the star. For the all-grain, 100 K minimum, nights rows with constrained expansion, those bounds are 0.578 and 0.472. The [finer temperature test](finecheck.csv) repeats the check at 1 K spacing. A bound above one imposes no physical restriction.

The inequality excludes 2026 measurements and depends on the assumed phase history. Allowing 60 K dust, unconstrained expansion, or 60 µJy per Spitzer band can remove this conflict. Scattering, new grains, shielding, a different stellar spectrum or an unrelated neighbor also change the calculation. Repeat Webb imaging in the same filters would distinguish some [illustrative histories](future.csv). A 2,227-day example and a separate 1,667-day fit predict roughly 15 and 30 µJy at 7.7 µm in November 2028. The latter forecast uses a different fit from P1668. Neither forecast measures a period.
