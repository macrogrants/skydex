# What else could look like a disappearing star?

These three cases were studied separately from the 219 selected positions. Each illustrates a different problem with reading an apparent disappearance as the death of a star. We tested how well several light curves fit each field. A change in one filter need not track total power. The scores for different fields use different measurements and cannot be compared across galaxies.

## [NGC 6946 · HSC 21042694](https://skydex.org/ngc-6946-hsc-21042694-fade)

The star was already faint once. After matching resolution, its red flux in June 2001 was 34% of the 2010 level. March 2019 gave 19% of December 2018. Using the five original red aperture fluxes and an illustrative scale of 0.030 µJy per visit, a steady high state through December and a single drop gives a sum of squared standardized residuals of 40.4. Allowing low first and last visits gives 9.43 with the same two brightness levels. We chose that timing after inspecting the series.

Fourteen local minima in a scan over 80,001 frequencies corresponding to periods of 100–4,000 days give a nonnegative sine wave with score below five. Five visits and four free parameters leave the period undetermined. The [two-band thermal flash test](../ngc-6946-hsc-21042694-fade/report.md) found comparable changes at 26 or 32 of 100 controls depending on the background choice. A later terminal event is still possible. These checks establish no secure recovery after 2019.

Suppose the change occurred halfway across the 106-day gap. With no other light, all three histories below give exactly 18.95% after 53 days.

* A steady source behind thinning dust with launch optical depth 3.893 and expansion scale 100 days.
* A decline proportional to (1 + age / timescale) raised to −2/3 with timescale 4.77 days.
* A steeper decline with exponent −5/3 and timescale 30.95 days.

One low visit cannot distinguish those histories. A repeat in the same filter would be more informative.

## [NGC 4395 · HSC 23257348](https://skydex.org/ngc-4395-hsc-23257348-nova)

A classical nova best explains the optical eruption. Correcting 15 Hubble exposures for light outside the aperture and the background subtraction gives an absolute green AB magnitude of −5.87 at 4 Mpc before extinction correction. The [M87 comparison](../ngc-4395-hsc-23257348-nova/m87.csv) has 20 distinct nova matches. Allowing one X-ray count rate for the two December 2014 XMM visits and another for the other 17 improves twice the Poisson log likelihood by 60.4 over a common nonnegative rate. This uses fixed backgrounds and groups selected after seeing the observations. It ignores changes in response and detector position. The soft X-rays support a nova if associated.

Fitting five Hubble fluxes with equal log weights, zero extinction and a single blackbody gives about 9,140 K. The fit misses several optical colors and predicts 0.76 and 0.50 µJy at 3.6 and 4.5 µm. Assigning all the Spitzer rise to the optical event gives 6.36 and 6.50 µJy from February to March. Hubble observed two days later. An evolving nova, emission lines, dust or a neighboring variable could supply extra light. [Individual exposure tests](../ngc-4395-hsc-23257348-nova/update.md) leave the infrared source uncertain.

Taking February as the baseline, the August excesses after 129 days are 38% and 63% of the March values. Constant intrinsic flux would require additional optical depths of 0.97 and 0.46. Thinning dust alone would brighten this simple transmitted component. Without any persistent excess each decline law requires different timescales in the two bands. At a shared 30-day timescale both can fit by adding persistent excess in each band. The shallow law needs 0.49 and 2.93 µJy above February, the steep one 2.16 and 3.95. Two amplitudes fit two points by construction.

## [M74 · source 1293](https://skydex.org/m74-1293-infrared-pair)

Webb resolves the losses at 2 and 4.44 µm at locations separated by 0.128–0.134 arcseconds across nine registration and subtraction choices. The field brightened by factors of 2.37, 2.09 and 1.80 at 5.6, 12.8 and 15 µm between July 2023 and December 2025. Every usable later exposure exceeded every earlier exposure in its band.

Spitzer blended the sources. We fitted 28 observations at 4.5 µm, allowing separate offsets before and after modified Julian day 55,000. Visits separated by gaps over 75 days form 16 intervals. We omitted each interval in turn, fitted again and summed the prediction errors weighted by inverse scatter squared. The last column counts intervals with smaller errors for the wave.

| History | Weighted variation explained beyond offsets | Total prediction error | Wave wins |
|---|---:|---:|---:|
| Single drop | 28% | 268.93 | 15 |
| Constant source behind thinning dust | 44% | 254.09 | 14 |
| Shallow decline with thinning dust | 35% | 275.09 | 14 |
| Steep decline with thinning dust | 30% | 278.98 | 13 |
| Repeating wave | 84% | 56.57 | — |

The wave search uses periods from 260 to 2,850 days in two-day steps and peaks near 1,454 days. The [wider period scan](../m74-1293-infrared-pair/report.md) allows shorter alternatives. A recurring change in the blend predicts the observations better than any of the one-event histories here. The data do not tell us which star drove each peak or whether the recurrence will persist.

For each single event we chose an onset halfway between consecutive training dates and a nonnegative amplitude. The dust template has unit flux before onset and exp(−depth / h²) × h⁻ᵖ thereafter, where h = 1 + age / timescale. We tested p = 0, 2/3 and 5/3, 21 logarithmic timescales from 30 to 5,500 days and depth zero or 15 logarithmic values from 0.05 to 100.

## Reproduce

Run `python3 findings/code/hst-f814w-faders-infrared-219/comparisons.py` in the Skydex checkout. The [script](comparisons.py) reads the three sibling entries, recomputes the wave and step fits, and refits amplitudes for the saved dust templates. Add `--full-grid` to repeat the full dust search. No extra packages or downloads are required.

[tracks74.csv](tracks74.csv) lists the best dust shape for each omission. Index −1 uses all visits. Depth is dimensionless and the error sums squared residuals divided by the corresponding variances. [colors4395.csv](colors4395.csv) gives filter-integrated blackbody flux density ratios to F555W, with I1 and I2 for the two Spitzer bands. The temperature grid runs from 2,500 to 50,000 K in 50 K steps and in 1 K steps near the optimum. The calculations use published photometry in µJy and derived colors. They do not repeat detector processing or throughput integration.
