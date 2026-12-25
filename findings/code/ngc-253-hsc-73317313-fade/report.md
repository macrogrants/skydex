# Optical and infrared fading at the position of a compact Webb source in NGC 253

**Preliminary research note · not peer reviewed · 24 December 2026 · HSC 73317313**

A point source projected on NGC 253 was bright in red optical images in 2004 and 2006. It was probably faint by December 2014 and is undetected in later Hubble images at the sensitivity achieved. A joint fit to individual Spitzer exposures measures declines of approximately 213 and 147 µJy at 3.6 and 4.5 µm. Their positions agree with the optical source, although multiple unresolved sources could contribute. The 2015–16 Spitzer images already show a compact red excess near this position. VISTA images independently show a 22 µJy decrease at 2.15 µm between October 2009 and 2019. A recovered NEWFIRM stack shows a similar 21 µJy excess over the 2019 level on June 4, 2010. The unresolved region appears fainter in WISE images from June 2010 than expected from the 2006 Spitzer data. The mid-infrared source at the optical position in Webb images is unresolved at 7.7 and 10 µm. We cannot establish the time of a single transition, prove uninterrupted fading or identify the physical state of the star.

## Identification and selection

We adopt ICRS 11.95491828°, −25.23591332° for the 2006 Hubble source. The [Williams & Bonanos catalog](https://arxiv.org/abs/1601.06970) lists a source 0.25″ away, also designated NGC_253-275 by [Maravelias et al.](https://doi.org/10.1051/0004-6361/202554866). The [Spitzer Source List](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/368/sstsl2) entry SSTSL2 J004749.17−251409.0 lies 0.24″ away. Catalog photometry and our early measurements share observations. The automated yellow-supergiant label for NGC_253-275 has a score of 0.348 with 20% band completeness. We adopt no spectral classification.

We compared repeated Hubble images, grouping optical flags within 0.09″, and searched for infrared changes at these positions. This site lacked a second bright Hubble date. In a subsequent NGC 253 search, 282 positions had early coverage in both Spitzer channels plus at least six later paired days. Three passed an initial early-decline screen, two repeated under an alternate extraction and this source showed the clearest localized change. Displaced controls also produced selections. We assess the individual source here and make no inference about a population rate.

## Optical history

Two separate ACS/WFC F814W exposures from program 10915 on 9 September 2006 have clean cores at the source. Local 0.13″ aperture estimates give 1.13 and 1.10 µJy. Correcting for light outside the aperture gives a point-source estimate of about **1.6 µJy (AB 23.4)** in 2006. Forced measurements at that position in November 2020 and July 2025 are consistent with zero after background subtraction.

![Two Hubble exposures at the bright epoch, compared with later visits](../../assets/ngc-253-hsc-73317313-fade/f01.webp)

*Figure 1. The target is in the upper row. The first three panels show the 2006 combination and its two component exposures. The last two show 2020 and 2025. The lower row shows HSC 409296, an optical variable used for comparison.*

Seven CFHT images place a bright source here on 20 November 2004. After matching the ground images to a common resolution, the earlier minus later i-band signal is +2.01 µJy from 2004 to 15 December 2014 and +1.99 µJy from 2004 to 2019. The respective local scatters are 0.61 and 0.26 µJy. The 2014 and 2019 images differ by only +0.06 µJy against 0.46 µJy scatter. A z image on 25 December 2014 also agrees with the later faint state. The ground flux scale is a local F814W equivalent, sensitive to filter mismatch and the source's extreme color. It should not be divided by the Hubble aperture values to infer a fade factor.

No comparable decline appeared at 116 similar-brightness Hubble peaks in the 2004 to 2014 test. These are spatial controls selected after identifying the target. The strongest optical interval is **9 September 2006 to 15 December 2014**. Shallower intermediate images do not establish a tighter interval.

### Would Hubble have recovered the original source?

We fitted a stellar profile and a background plane at the same position in three combined images. The fitted values on the local aperture scale are +1.095, −0.042 and +0.015 µJy for 2006, 2020 and 2025. Adding 1.12 µJy at the target using seven field-star profiles distinct from the fitting templates gave 0.90–1.21 µJy in 2020 and 0.82–1.16 µJy in 2025.

We repeated the test at 423 and 283 nearby positions. We divided each field into two groups of spatial blocks and set the detection threshold in each group to the 99th percentile of the other group's measurements without injections. Before injections, 1.7% and 1.1% of positions respectively exceeded this threshold. The flux needed for 90% recovery was 0.380 and 0.405 µJy. Even a copy of the broader 2006 target profile cleared the threshold at every tested position at the original brightness. These tests reuse sky patches and donor profiles, keep the alignment fixed and omit additional photon noise from injected stars. They measure sensitivity and allow a fainter survivor.

A second test used the seven individual calibrated detector frames. We excluded all flagged pixels, fit a Moffat profile and a tilted plane and normalized the profile in a 0.13″ aperture. The 2006 fits give +1.22 and +1.25 µJy, about 10% higher than direct apertures. The two November 2020 fits and three July 2025 fits range from −0.083 to +0.104 µJy. For each later frame we added 1.12 µJy with Poisson counting noise, 0.01″ per-axis position scatter and six profile shapes at each of 163–216 nearby positions. Of 66,888 additions across the five frames, 66,851 passed a 99th percentile cut derived from separate spatial blocks. All 360 additions at the target passed. The trials reuse the same fields and keep registration and masks fixed. These tests establish that the earlier state would be apparent in each later exposure.

### Absolute flux and color

The earlier tests retain their original aperture normalization. To estimate total light from a point source we compared local stellar profiles with 0.20″ measurements, including corrections from the [ACS](https://www.stsci.edu/hst/instrumentation/acs/data-analysis/aperture-corrections) and [WFC3 UVIS1](https://www.stsci.edu/hst/instrumentation/wfc3/data-analysis/photometric-calibration/uvis-encircled-energy) encircled energy tables. The calibrated fits give 1.55, −0.061 and +0.021 µJy in 2006, 2020 and 2025. The corresponding robust field scatters are 0.094, 0.082 and 0.068 µJy. The primary 90% recovery scales convert to 0.35 and 0.36 µJy in the two later images. With thresholds at the 99th percentile the scales are 0.54 and 0.55 µJy. These are estimates of sensitivity, separate from the original injection counts.

![Hubble colors in 2006 and the difference against 2020](../../assets/ngc-253-hsc-73317313-fade/f02.webp)

*Figure 2. Same-day ACS images and a matched subtraction against the 2020 observation. All panels use the same brightness scale after median removal. The circles have radius 0.15″.*

The two individual detector estimates are 1.64 and 1.60 µJy. Transferring photometry with a flux-conserving image matching kernel gives 2006 minus 2020 and 2006 minus 2025 differences of 1.64 and 1.59 µJy. These estimates share images. Allow about 0.1 µJy for differences between core methods in addition to field scatter. Wider apertures give as much as 1.9 µJy with uncertain contributions from neighbors.

The 2006 F475W and F606W measurements are consistent with zero, with approximate 90% recovery levels of 0.076 and 0.148 µJy. A cool spectrum and reddening can both suppress the blue flux. For the tested stellar spectra and reddenings, the predicted ratio of UVIS1 to ACS flux through F814W is 0.995–1.072. A filter difference of this size cannot account for the observed decline. Very red spectra could also affect the aperture correction.

## Locating the infrared change

The bright Spitzer data all come from 12 August 2006, 28.5 days before Hubble. Seven paired observing days between 25 February 2015 and 9 March 2016 show much lower flux. We registered Spitzer images to field stars in Webb mosaics and tied those to Hubble, excluding the target during alignment. We fit the early minus late images with a stellar profile derived from surrounding sources and a local background plane. The two well-sampled maps put the missing light **0.039″ and 0.090″** from the Hubble star at 3.6 and 4.5 µm, respectively. Varying the direct profile fit, background and reference visits gives separations of 0.031–0.060″ and 0.076–0.127″. Matching the two epochs to a common blur gives 0.006″ and 0.080″ in the baseline fit.

![Registered 2006 Spitzer images, later images, differences and controls](../../assets/ngc-253-hsc-73317313-fade/f03.webp)

*Figure 3. The origin is the early Hubble position. The purple point marks a discrepant low-coverage product. Source recovery tests in the lower right omit the additional uncertainty in image alignment.*

The Hubble position fits both bands better than all 35 other filtered optical peaks and nine weaker pixel maxima tested. The 68% recovery radii from injected changes and resampled registration solutions are 0.072″ and 0.074″. Bright field stars held out of the alignment give broader radii of 0.163″ and 0.151″. These checks share images. They do not give a probability of identity.

An overlapping 4.5 µm map yields an offset of about 0.38″ and favors a different weak maximum. Only one long exposure covered the source there. The better maps have 19 and 15 overlapping long exposures. One of the latter is only partially covered near an edge. Separate fits to 19 and 14 usable detector exposures give median offsets of (+0.044″,+0.032″) and (−0.006″,+0.088″) in east and north. The sparse measurement warrants caution. The deeper data strongly favor a common position while allowing a close companion or an optically invisible neighbor.

### Measuring the change in individual Spitzer exposures

We fitted the unresampled detector pixels across dates. We adopted a static model with a component at Hubble and 12 Webb F770W peaks, an independent plane for each exposure and one extra source allowed to brighten in 2006. We used [IRAC detector response functions](https://irsa.ipac.caltech.edu/data/SPITZER/docs/irac/calibrationfiles/psfprf/) specific to the observing phase and detector location. We recentered each profile, normalized its integral within a ten-pixel radius and fitted within 5.2″ of the target. We did not apply a source color correction.

| Band | Early and late exposures | Best offset east and north | Decline at Hubble | Separate aperture check |
|---|---|---|---:|---:|
| 3.6 µm | 19 and 49 | +0.003″, +0.028″ | 213 µJy | 216–219 µJy |
| 4.5 µm | 14 deep plus 1 overlap and 49 late | +0.012″, +0.058″ | 147 µJy | 142–144 µJy |

The check uses a three-pixel radius with a 3–7 pixel sky annulus, two sky estimators and [IRAC aperture corrections](https://irsa.ipac.caltech.edu/data/SPITZER/docs/irac/iracinstrumenthandbook/17/). Varying the background, fitting radius, static neighbors and alignment gives 211–214 and 146–148 µJy in the profile fits. This range omits shared calibration errors. Leaving out the sparse 4.5 µm measurement changes the estimate to 148 µJy. The sparse frame alone gives 138 µJy. Its position is sensitive to how the static light is modeled.

The earlier combined-image fits gave 160 and 111 µJy with locally sky-subtracted, truncated stellar profiles. Those profiles omit light in the wings. The new aperture check supports the larger flux scale. At 3.5 Mpc, as adopted by [Williams & Bonanos](https://arxiv.org/abs/1601.06970), νΔLν is approximately 68,000 and 37,500 solar luminosities at 3.6 and 4.5 µm respectively. Each describes the change per logarithmic frequency interval assuming membership. The total power change is unknown.

![Neighbors, registration and predictive tests on individual Spitzer frames](../../assets/ngc-253-hsc-73317313-fade/f04.webp)

*Figure 4. Left shows how a two-source fit divides the missing light. The middle panel tests a common positional error. The last compares fits on exposures withheld from training. Splits reuse data.*

The nearest weak optical maximum is 0.205″ from Hubble. Assigning all the change to that peak increases the summed squared residuals on held-out early exposures by 49–57% and 14–15% relative to Hubble. Allowing both locations to vary splits the changes into about 183 plus 32 µJy and 102 plus 45 µJy. A common registration shift toward the weak peak of 0.075″ or 0.040″ can reverse the single-source ranking. A combination of other optical peaks including weak pixel maxima can predict the held-out data to within 3% of the Hubble fit. The measurements favor the Hubble source among the individual alternatives tested. The allocation among multiple close sources is uncertain.

### The infrared color after the large decline

**A compact red excess is visible in the 2015–16 Spitzer data alone.** Fitting a point and tilted background within 3.1″ of Hubble in each exposure gives late contrasts of 20.5 and 32.7 µJy after taking medians within and across visits. At 880 nearby grid positions the contrasts in the two bands correlate at 0.95. Where the absolute 3.6 µm contrast exceeds 10 µJy, the median 4.5 to 3.6 µm ratio is 0.61. Subtracting 0.62 times the 3.6 µm contrast from the 4.5 µm contrast therefore removes much of the common structure. This leaves **Q = 20.0 µJy** here. The reference describes field structure. At 40 Webb-selected peaks with 3.6 µm contrasts of 10–40 µJy the median ratio is 0.94. Adopting that value would give 13.4 µJy here. These are local contrasts in a crowded field.

A simultaneous fit to the 98 late exposures allows a structured field with that color, a plane per exposure and an extra 4.5 µm point. It places the excess 0.025″ from Hubble. With artificial sources of 20.0 and 32.4 µJy added to the two bands at 165 nearby sites, the 68th and 95th percentiles of position errors are 0.094″ and 0.255″. Fixing the excess at the weak optical peak 0.205″ away retains 95% of the improvement in the fit. As a separate check we blurred each archive mosaic with the measured stellar profile of the other band. The same seven visits all show a positive excess, with a combined offset of 0.13″ and 17.4 µJy at Hubble on the truncated profile scale.

![Red residual in Spitzer mosaics and two tests on individual exposures](../../assets/ngc-253-hsc-73317313-fade/f05.webp)

*Figure 4a. The map uses the 2015–16 observations only. The center panel compares the two late contrasts at matched locations. The histogram tests how often a source dimming by the same factor in both bands would appear to change color this much on nearby backgrounds.*

For proportional dimming of a single isolated source, the early and late fluxes should give E₁ L₂ − E₂ L₁ = 0. Dividing by the reference 3.6 µm decline of 213.265 µJy gives **S = +17.9 µJy** at Hubble, independent of the choice of 0.62 above. The early contrasts are 229.7 and 180.0 µJy from the deep exposures. Changing the radius and sky model gives S from 15.3 to 19.1 µJy. We added same-color fades with the measured declines and 20 µJy left at 3.6 µm to both epochs at matched locations. Only 5 of 880 grid locations and 2 of 100 selected near other Webb peaks reached the measured S. The patches overlap and contain real stars. These counts test the measurement procedure. A second unresolved red emitter could account for the excess without any change in the color of the fading component.

The last visit in March 2016 appears fainter than the February–March 2015 mean by 5.9 and 8.0 µJy in a fit with a common sky and separate visit amplitudes. We checked for selection of favorable dates by searching all 21 earlier–later pairs and ranking the largest simultaneous decline by its weaker band. Thirteen of 164 controls matched or exceeded the target, including when we added a stationary source. The data give only a hint of further fading.

## A near-infrared change between 2009 and 2019

VISTA gives an independent detection at an intermediate wavelength. We recovered 31 Ks exposures on 16, 22, 23 and 30 October 2009, six in 2017 and twelve in August–September 2019. After calibrating each detector image against 2MASS stars, we registered the surrounding field to Hubble outside a central 3″ mask. Each trimmed yearly stack was blurred with the measured stellar profile of the other. A point source and tilted background fit within 2.2″ gives **+22.2 µJy in 2009 minus 2019** at the Hubble position. The scatter among 268 nearby comparison positions was 3.8 µJy. None showed as large a positive difference. These positions share background structure.

![VISTA images of the Hubble site, change in Ks, night splits and comparison positions](../../assets/ngc-253-hsc-73317313-fade/f06.webp)

*Figure 5. North is up and east is left. The first two panels have the same scale. The circles mark the Hubble position. Red in the difference means brighter in 2009. Each night is compared with all the data from the opposite year. Bars show local scatter. The dashed line gives the full measurement.*

The best position for the changing light is 0.09″ west and 0.06″ north of the Hubble source. Artificial 22 µJy stars at 36 nearby sites gave a median position error of 0.12″. Injected stars used a different set of calibrators from the fit. Adding the same 100 µJy in both years moved the difference by −7.1 to −1.1 µJy across the 36 sites and target. A second analysis using compensated apertures directly on detector pixels gives 21.7 µJy with 3.5 µJy scatter. Simple untrimmed averages give 21.1 µJy but also produce four more extreme control residuals. The worst lie on detector defects. Excluding affected frames gives 21.4 µJy. The 2009 minus 2017 estimate is 14.1 µJy with 7.6 µJy scatter. The intermediate visit cannot establish when the change occurred.

### Could the 2006 source have remained unchanged in October 2009?

The site was already faint in Ks on 16 October. The forced contrast above the local background is 8.8 µJy with 13.9 µJy scatter that night and 10.9 with 12.1 scatter across October. These contrasts do not measure an isolated star’s total flux. A 100 µJy artificial star added to the 2009 images increases the monthly measurement by 96 µJy at the target and 82–87 µJy at offsets of 0.3″.

If the Spitzer differences describe one disappearing spectrum, their ratio of 1.45 constrains how red that spectrum could have been. We normalized each trial spectrum to the same 3.6 µm flux and minimized Ks over positive mixtures matching the 4.5 µm change. The grid used [PHOENIX atmospheres](https://ssb.stsci.edu/trds/grid/phoenix/phoenixm00/) at 2,400–4,000 K, thermal continua with emissivity proportional to frequency to powers 0, 1 or 2, and extinction up to six magnitudes in Ks with slopes of 1, 1.6 or 2.2. At the central Spitzer values the minimum was 159 µJy. Moving the two Spitzer values to 192 and 162 µJy reduces it to 53. Extra absorption over 4.5 µm, changing dust, a different extinction law or mixed variables could also weaken the test.

One illustration at 3.5 Mpc combines a 3,900 K star of 142,000 solar luminosities, attenuated by 1.55 mag at Ks with inverse wavelength exponent 1.8, and 1,110 K dust emitting 115,000 solar luminosities with emissivity proportional to frequency squared. This matches the September optical brightness and August Spitzer differences and requires about 91% of the removed stellar power if extinction is pure absorption in all directions. The match relies on extrapolating the dust emissivity law into the optical, where the model attributes 98% of F814W to hot dust. A second example with a 3,700 K star and 970 K dust gives 81% of F814W from the star and predicts 159 µJy at 4.5 µm, about 8% high. The two predicted Ks fluxes are 230 and 185 µJy. At 8 µm the hotter dust model predicts 44 µJy, below the approximate 70 µJy obtained by subtracting a scaled Webb 7.7 µm image. The cross-band comparison is sensitive to dust structure. The illustration ignores radiative transfer and has no unique interpretation.

**A large change by October 2009 is likely if the spectrum kept its shape.** The further Ks decline through 2019 shows that the site still had variable light in 2009. We lack a 2009 observation at 3.6 or 4.5 µm.

### Was the site this bright in July 1999?

Two [2MASS](https://irsa.ipac.caltech.edu/Missions/2mass.html) scans on July 22, 1999 let us test whether the high state could have lasted for years before 2006. We compared each to the 2019 VISTA field. We measured stellar profiles and flux scales with 20 and 24 stars and excluded the central 6″ when registering the images. Blurring each survey with the other's stellar profile gives **+3 µJy** for 1999 minus 2019, with 59 µJy local scatter. Fitting the original scan pixels with a noise covariance measured outside 55″ gives +28 and +32 µJy, averaging **+30 µJy** with 51 µJy scatter. Both methods use the same two scans. We do not detect a change.

![The 1999 minus 2019 Ks measurements and sensitivity to the assumed Spitzer spectrum](../../assets/ngc-253-hsc-73317313-fade/f07.webp)

*Figure 6. The dashed line at left marks the minimum expected for a component present throughout 1999–2006 at the central Spitzer values and gone by 2019. The curves at right show how often such a star would give a measurement at or below the horizontal-axis value under two spectral assumptions.*

For a component that disappeared, the same mixture calculation through [2MASS Ks](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=2MASS%2F2MASS.Ks) gives a minimum of 161 µJy. We inserted this much light before registration, using the shape measured for each calibration star in turn. Median recoveries on the original pixels were 158 and 156 µJy. Combining these responses with the residuals at 980 overlapping positions, only 0.75% of combinations gave +30.3 µJy or less. Reducing the 3.6 µm change by 3% and increasing the 4.5 µm change by 3% lowers the minimum to 118 µJy and raises that fraction to 5.0%. With the redder Spitzer inputs of 192 and 162 µJy, the minimum drops to 56 µJy and 31% of combinations fall that low. The comparison positions and profiles are reused, so these are sensitivity estimates. A rise before 2006 is plausible. The 1999 data alone cannot establish one.

### The site in June and October 2010

**On June 4, 2010 the Ks excess was still close to the October 2009 value.** A [CTIO NEWFIRM stack](https://astroarchive.noirlab.edu/api/retrieve/a386a578891c72f7374b224546067f38/) lacked sky coordinates and filter information in the archive search results. We found the science image through its program and associated exposure map. All 18 input exposures cover the target between 06:15 and 06:59 UTC. The [exposure map](https://astroarchive.noirlab.edu/api/retrieve/2454b4a2957acb0588660563cd8cbd28/) gives 1,080 s at the position. The quality mask is clear.

Relative to VISTA 2019, the June 2010 image gives **+21.4 µJy with 5.7 µJy local scatter** after calibration on 22 stars and matching the image profiles. None of 268 overlapping controls gives as large an absolute residual. Relative to October 2009 the result is +1.3 µJy with 4.5 µJy scatter. The offset of the fitted change is 0.30″. Artificial sources gave a median error of 0.33″. A separate subtraction, fitting a pixel kernel outside the central 4″, gives +21.0 µJy against 2019 and +1.6 against 2009. Both reductions use the same data.

A third comparison puts all three Ks epochs at the same resolution. The June 2010 excess relative to 2019 is 1.07 times the October 2009 excess. We subtracted trial multiples of the October excess from the June excess at each position so the shared late image enters with the correct weight. Multipliers of 0.66–1.57 place the target in the middle 90% of residuals at 268 nearby positions. This range describes scatter in this field. The observations permit some change between October 2009 and June 2010.

![Three NEWFIRM difference images and six measurements compared with VISTA](../../assets/ngc-253-hsc-73317313-fade/f08.webp)

*Figure 7. Red indicates extra light in 2010 at the position marked by the circle. North is up and east is left. Bars show the scatter at nearby positions. The narrowband points use a broadband reference and are sensitive to color. The two October timestamps are header labels for separate observing nights.*

Five additional NEWFIRM stacks in the narrow 2124 filter on June 3–6 and October 20–22 also give positive changes relative to the late Ks reference. A direct comparison in the same narrow filter gives June minus October of +2.0 µJy with 4.0 µJy scatter. The October broadband exposures are too noisy to establish persistence independently. **The later Ks decline can now be bracketed between June 2010 and 2019.** We cannot date it to the four months between NEWFIRM visits or assume the source stayed steady between measurements.

### How red was the remaining light?

In October 2009 a local fit to field stars gives Ks minus 1.06 times H of +13.4 µJy at the site, with 2.8 µJy scatter at displaced positions. A comparison of J from 2009 and 2017 gives only +3.2 µJy with 2.5 µJy scatter. The H observation in 2025 is too shallow for a useful test. This establishes a red contrast against surrounding stars. It does not measure the isolated color of one star.

## The WISE constraint in 2010

About 17 days separate the NEWFIRM Ks measurement from the first WISE visit. They probe different bands, resolutions and reference years. A remaining Ks excess in June is compatible with an earlier loss at longer wavelengths. The WISE observations span 21–22 June and 17–18 December 2010 UT. We used 26 frames in W1 (3.4 µm) and 27 in W2 (4.6 µm). The six-arcsecond beam includes several sources. We measured W1 at the fixed Hubble position relative to scans from December 2014 through June 2016 in the corresponding scan directions. The two visits together give +28 µJy with spatial scatter 22 µJy. Using a longer 2013–24 reference gives +45 µJy with scatter 17 µJy. Selecting an unusually faint reference interval in 2019–21 raises the result to +72 µJy with scatter 20 µJy.

![The 2010 WISE comparison and artificial source test](../../assets/ngc-253-hsc-73317313-fade/f09.webp)

*Figure 8. A 140 µJy addition gave a result as low as the target in one of 336 trials using two empirical profiles on 168 positions. The test amplitude was chosen using the earlier small-aperture scale. Stellar profiles and positions are reused. An independent addition at the target before stacking recovered 136 of 140 µJy.*

As a separate reduction, we matched the Spitzer and WISE scenes to a common resolution and fit the field outside the central 15″. Relative to the scaled 2006 image, the June W1 estimate is −159 µJy with 26 µJy spatial scatter and December gives −121 µJy with 35 µJy scatter. Relative to the 2015–16 scene, both 2010 visits combined give +26 µJy with 22 µJy scatter. The [WISE photometric calibration](https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec4_4h.html) and a field color adjustment cannot remove unknown spectral differences at the target.

To compare amplitudes without assuming the same aperture correction, we formed two differences at a common resolution. We blurred each image with the profiles of the other three and used the surrounding field to transfer the flux scale. The ratio of the W1 change since 2010 to the Spitzer 3.6 µm change since 2006 is 0.16 for June, 0.07 for December and 0.12 for both visits together, using the near-contemporaneous late references. The combined estimate spans 0.06–0.19 as we vary the kernels, field fits, control regions and aperture. The month ordering reverses in some fits. Using the faint 2019–21 WISE reference instead gives 0.29–0.45. These fractions concern the blended field and depend on color and reference date. They cannot measure a surviving star’s luminosity.

We separately added time-dependent profiles measured from a field star to 26 resampled W1 frames before rejection and stacking, substituting the visit profile for two frames. At the target we recovered 213.4 µJy of an injected 213.3 µJy. For an assumed W1 signal of 65% of that amplitude, none of 168 combined control trials gave a result as low as the observed one. These trials share data with Figure 8 and omit additional source photon noise.

**The unresolved region appears substantially fainter near 3–4 µm by June 2010**, assuming a smooth spectrum across these bands. The strongest W1 deficit relative to the 2006 image is displaced by about 2″. A point source there could fit the WISE residual about as well as one at the Hubble position. It would need to fade by roughly 157 µJy to explain the entire deficit. A simultaneous fit to the sharper 2006 Spitzer image finds about 168 µJy at the Hubble position and no comparably bright source at the displaced position. Forcing a 50 µJy decline at the latter position still leaves 109–118 µJy of decline at the former across the tested fitting radii. The native Spitzer fit allowing changes at both locations gives 214 and 148 µJy of decline at Hubble and −8 and −4 µJy at the displaced site. The WISE and Spitzer fits have different bands and spatial responses. This is a sensitivity test. Color differences and variability of nearby sources prevent dating the decline of the individual star from WISE alone. The 4.6 µm comparison is less reliable. We cannot establish which band faded first.

### Did the unresolved source change again?

We refit the WISE detector images after excluding invalid pixel samples. Relative to December 2014 through June 2016, the two 2010 visits combined give a W1 excess of 33 µJy with 20 µJy spatial scatter, consistent with the original 28 µJy estimate. The choice of comparison period matters because the light in the beam continued to vary.

Across 611 individual post-2010 exposures in both bands, we compared the ten visits from November 2019 through June 2024 with the twelve visits from December 2013 through June 2019. The later W1 measurements were fainter by 21 µJy in fits to individual images and 24 µJy in stacks of the same data. The respective scatter among 168 comparison positions was 8 and 7 µJy. Both scan directions gave the same sign. We picked the date after seeing the measurements. When allowed to try 15 break dates, 9 of 168 comparison positions reached the observed relative change in the first analysis and 3 in the second. The comparison apertures overlap.

![Two reductions of WISE measurements at the source and the effects of scan direction](../../assets/ngc-253-hsc-73317313-fade/f10.webp)

*Figure 9. The 4.6 µm data give a weaker change. For the four visits from late 2019 through mid-2021 the two seasons disagree at 4.6 µm. The observations leave open whether the longer W1 change arose from a neighbor. We use the comparison period closest to the later Spitzer images for the timing argument.*

### Could one growing dust screen account for the timing?

The 161 µJy minimum in Figure 6 assumes that the component responsible for both Spitzer changes disappeared by the late visits. If a screen transmits more light at longer wavelengths, the spectrum of the lost light differs from the original one. We constructed two mixtures matching the central Spitzer declines and the September 2006 F814W flux that give 1999 Ks excesses of only **102 and 87 µJy** over the 2019 level. Under the timing assumptions below these examples predict W1 excesses of 93 and 123 µJy in 2010. They illustrate the color effect without requiring a consistent energy budget. The earlier Ks measurement and the later W1 measurement constrain opposite ends of this tradeoff.

We tested a fixed source already bright in 1999 and unchanged through 2006. We placed a uniform absorbing screen in front of the full source with additional extinction proportional to wavelength raised to the power −p. We neglected emission from this screen. We assumed the 22.15 µJy Ks excess in October 2009 persisted through the WISE visits and the source had one late state from 2014–16 through 2019. We allowed up to 40 µJy to remain in each late Spitzer band. The static amplitudes in the joint fit are about 20 and 32 µJy, but they depend strongly on which neighbors enter the fit. The 40 µJy allowance is a trial value.

At a 1999 Ks excess of 118 µJy, about 5% of our 2MASS tests give a reading as low as observed. A brighter source would be harder to miss. If the excess was at most 118 µJy, at least about 19% of the Ks change was still present in 2009. This limits the intervening extinction. For p = 1.6 the additional Ks extinction could be at most 1.83 magnitudes, equivalent to only 0.82 magnitudes at 3.55 µm. Substantial infrared light would still reach us.

![Predicted W1 excess as a function of the allowed 1999 Ks brightness and recovery of added light on the original WISE frames](../../assets/ngc-253-hsc-73317313-fade/f11.webp)

*Left, conditional lower bounds for three extinction slopes. Right, the fraction of 168 sky patches that measured as faint as the source after adding a trial W1 signal. The markers use the 118 µJy benchmark and the WISE comparison closest to the late Spitzer visits.*

We integrated 45,750 initial spectra through the separate filter responses. For each tested p we bounded the W1 excess from below by a linear combination of the two Spitzer declines, checking each spectrum over intervals of allowed screen extinction. The inequality then holds for any nonnegative mixture behind the same screen. For p = 1.6 and 2.2 respectively, **at least 71 and 92 µJy** would remain in W1 above the late state. The native detector measurement gives **33 µJy with 20 µJy scatter**. Adding those signals to the original 2010 detector pixels at 168 nearby positions gave results as faint as observed in 8 and 1 trials. Substituting a measured field-star profile gave 7 and 1. Reducing the assumed W1 response by 20% gave 20 and 6. The patches overlap and reuse the same images. These counts describe sensitivity and cannot be multiplied by the 2MASS fractions to estimate odds.

Using only the June 4 Ks excess and assuming it persisted for the next 17 days gives W1 bounds of 70 and 91 µJy. June alone measured 19 µJy with 27 µJy scatter. The test weakens for a shallower law, a lower intermediate Ks flux or a brighter late source. For p = 1.6, reducing the intermediate excess to 16 µJy and allowing 80 µJy in each late Spitzer band lowers the bound to 40 µJy. An earlier rise, varying coverage of the source, changes in the emitting material and different variables in the beam remain viable.

A second calculation replaces both individual late flux ceilings with **Q ≤ 28 µJy for the screened source**. This trial allowance exploits the correlation of the two backgrounds. Adding sources at Q = 28 to the grid gave a contrast as low as observed at 14 of 880 locations for aligned profiles, rising to 47–63 for profiles broadened by 5% and shifted by 0.20″. Relative calibration errors or a blue blend can weaken this constraint. For the two steeper laws the longer band always transmits a larger fraction of the initial flux on the tested library. The measured declines and the limit on Q then require a minimum late extinction. Enforcing the two declines and the Ks history jointly over all remaining extinction intervals gives **W1 bounds of 73.7 and 98.8 µJy** for p = 1.6 and 2.2 under the original timing assumptions. At these values 6 and 1 of the 168 WISE trials were as faint as observed. This reuses the same measurements.

We also tried a case where the same fraction of light gets through at every wavelength, as might happen if opaque material covers part of the source. A 4,000 K star with 800 K dust can then give a 1999 Ks excess of 118 µJy and a 2010 W1 excess of 36 µJy. This example requires Spitzer declines of 192 and 163.5 µJy, about 10% shifts in opposite directions from our measurements. It predicts a 2009 Ks minus 1.06 times H contrast of 12.0 µJy and a later J decline of 3.9 µJy. Neither entered the fit. Both agree with the measured contrasts within the local scatter.

This gray example contributes just 1.45 µJy of the observed 20 µJy in Q. To test the blend alternative we added a steady unresolved component with two freely chosen temperatures, 120 and 480 K, and emissivity falling as wavelength to the power −2 beyond 2 µm. At about 2,220 and 7,980 solar luminosities these components bring the total to 22 and 34 µJy in the late Spitzer bands and 4.6 µJy at Ks. They give totals of 34, 26, 24 and 41 µJy in the four Webb bands below, within 23% of the approximate measurements. This illustrates spectral flexibility across noncontemporaneous data. It provides no independent evidence for a second star. A resolved comparison at 2, 3.6 and 4.4 µm registered to the Webb source could test for such a neighbor.

## What remains

Webb MIRI shows a compact source most clearly at 7.7 and 10 µm. The F770W and F1000W centroids fall 0.002″ and 0.009″ from the Hubble position after local registration, within the 0.01–0.02″ field scatter. The accuracy of the absolute positions is poorer than those measured offsets.

![The same location in the 2006 optical image and Webb MIRI observations](../../assets/ngc-253-hsc-73317313-fade/f12.webp)

*Figure 10. Each panel spans 2.4″. The circles mark the Hubble position. Each band has its own intensity scale.*

| Observation | Approximate flux densities |
|---|---|
| 4 November 2023 | 32 µJy at 7.7 µm and 41 µJy at 21 µm |
| 4 November 2026 | 22 µJy at 10 µm and 31 µJy at 11.3 µm |

We checked the detector exposures underlying these mosaics. Of 32 nominally overlapping exposures, 16 supplied usable target pixels. All four usable images per band contain the localized peak at 7.7 and 10 µm. Their plane-background aperture fluxes span 32.4–34.2 and 22.2–22.8 µJy. Tying the 7.7 µm frames directly to 8–15 Hubble field stars gives separations of 0.010–0.014″. These exposures share the same sky and calibration.

![Individual Webb measurements at 7.7 and 10 microns with independent exposure predictions](../../assets/ngc-253-hsc-73317313-fade/f13.webp)

*Figure 11. We fitted three exposures per filter and predicted the fourth, repeating for each exposure. Each fit allows a quadratic background. Relative to a single component at Hubble, 13 alternative optical peaks together give 19.5 and 3.8 times the mean squared error at 7.7 and 10 µm. The bars use separate scales. A weaker feature about 0.46″ east improves the 7.7 µm fit, changing the primary amplitude by about 2%. The feature may reflect background structure or profile error.*

### A color measured on a single day

On 4 November 2026, fits to the individual exposures at the Hubble position give 22.78 µJy in F1000W and 29.47 µJy in F1130W. Their difference is +6.69 µJy with 1.98 µJy local scatter. Convolving each mosaic with the response measured in the other filter before fitting the source and its eastern neighbor gives +5.49 µJy with 1.55 µJy scatter. In two trials with disjoint stellar templates and 0.012″ or 0.018″ registration jitter per axis, only 2 and 3 of 328 equal-flux injections gave as large a difference. These trials share sky and omit extra photon noise. Both estimates use the same exposures. The fitted color peak is displaced by 0.064″, smaller than the scatter recovered in injection tests.

![Same-day infrared color and conditional luminosity limits in NGC 253](../../assets/ngc-253-hsc-73317313-fade/f14.webp)

*Figure 11a. The 11.3 minus 10 µm contrast survives matching the image resolutions. The simulations test equal flux densities in the two bands. The luminosity comparisons use additional assumptions about the spectrum.*

The division of the excess among the stars is less certain. Allowing separate amplitudes at Hubble, at the weak optical peak 0.205″ away and to the east gives differences of +4.89, +3.45 and +3.43 µJy respectively. The Hubble coefficient stays positive in each of four dither comparisons. Neither the two-band color nor a dip inferred by combining it with the 2023 observations identifies a particular emission or absorption feature.

There is a conditional energy test. At 3.5 Mpc, any nonnegative mixture of unobscured blackbodies produces at most 0.00172 µJy of Q per solar luminosity under our filter convention. If at least 16 µJy of Q in one of the 2015–16 visits belongs to this component, that requires at least 9,300 solar luminosities, assuming little change between paired exposures. A single blackbody supplying both 2023 Webb contrasts would have about 7,070 solar luminosities, at most 8,500 even allowing independent 20% shifts. The discrepancy depends on the one-temperature assumption in 2023. Modified emissivity, multiple temperatures or different emitters can remove it. These estimates apply to the inferred thermal component alone.

An explicit counterexample keeps the total radiated power constant while changing the spectrum. At 3.5 Mpc the Spitzer pair can be reproduced by a 729 K blackbody at 11,728 solar luminosities. Dividing the same power between 4,268 solar luminosities at 320 K and 7,460 at 1,000 K reproduces the 2023 pair. A split of 5,531 at 187 K and 6,197 at 1,000 K reproduces the 2026 pair. This last mixture gives 14.0 µJy in F356W and 76.6 µJy in F2100W at the 2026 epoch. The construction treats each pair as one spectrum and supplies no physical geometry or heating history. The data alone do not require a fall in total power.

Raising the 3.6 µm contrast and lowering the 4.5 µm contrast by 12% each would bring the lower bound based on Q alone to about 8,450 solar luminosities. That overlaps the 2023 allowance. Assigning all of the shifted 4.5 µm light to this thermal component would still require more than 10,000 solar luminosities. The opposing shifts are a stress test.

Two examples show how to distinguish cooling from a fixed spectrum. A steady two-temperature modified spectrum with an illustrative absorption profile centered at 9.7 µm matches the six infrared points within 1.1%. It omits re-emission by the absorber. An expanding effective blackbody radius with changing luminosity matches them within 3.6%. The steady example gives 20.6 and 31.6 µJy in F356W and F770W. The cooling example gives 0.13 and 12.4 µJy **at the 2026 epoch**. These flexible fits illustrate the value of repeating F770W together with F356W and the two longer filters. They supply no measured same-band change between 2023 and 2026.

### Can the same components simply cool at constant power?

The constant-power example above moves energy between temperatures. We tested a narrower possibility. Suppose each contribution is a blackbody between 25 and 1,800 K that retains its own power and can only stay at the same temperature or cool. Let its equivalent emitting radius grow by at most a factor of 16 between Spitzer and November 2023 and by 1.38 between then and November 2026. These limits include a shell coasting since the beginning of 2014 or earlier. We have no direct size measurement.

For each allowed history, the following weighted sum of flux densities in µJy must be zero or negative. Here I1 and I2 are the two Spitzer contrasts, F770W and F2100W are from 2023, and F1000W and F1130W are from 2026.

**S = −0.13 I1 + 0.07 I2 + 0.48 F770W − 0.022 F2100W − F1000W + 0.50 F1130W.**

We bounded each band over 50,000 logarithmic temperature intervals and maximized the sum over all permitted transitions, rounding each interval outwards. An inequality satisfied by every component also holds for any sum with nonnegative weights. We measure **+5.96 µJy** using the Spitzer medians and +5.50 to +6.29 for the individual pairs. A separate check uses Webb alone and allows the final radius to grow by a factor of 1.40. The quantity 0.34 F770W − 0.04 F2100W − F1000W + 0.60 F1130W should likewise be nonpositive. We obtain +4.15 µJy, with a local scatter of 1.19 µJy.

![Tests of constant power at fixed or unrestricted rates of expansion](../../assets/ngc-253-hsc-73317313-fade/f15.webp)

*Figure 11b. Left, the six-band test with the weights above. Right, required emitting area without restricting the rate of expansion, depending on the WISE change assigned to this source. The radii are model requirements.*

We chose the weights after inspecting the measurements. With those weights, only one of 344 field patches containing a simulated cooling source and measured stellar response errors gives as large a discrepancy. We then let **each patch choose its own strongest discrepancy**. We fitted the allowed mixture that minimizes the largest residual, dividing each band by the main observed flux at that wavelength to keep the scales fixed. With independent field profiles, **13 of 344** patches match or exceed the candidate’s 11.0% mismatch. Shifting the injected fluxes by 5% in opposing directions raises the count to 35, and 10% raises it to 133. These are sensitivity tests on shared images.

Even without an expansion-rate limit, the central contrasts require an equivalent 2026 radius of at least 674 AU in this family. Allowing independent 20% shifts lowers the bound to 112 AU. The equivalent radius describes emitting area and need not be a physical shell radius. Wavelength-dependent emissivity, absorption near 10 µm or reheating can all defeat the test. For example, a constructed 11,728 solar luminosity history with changing emissivity and reheating reproduces the six contrasts and the 2009–19 Ks decline. It was chosen with these data in hand and leaves tension with the WISE trend. **The observations challenge simple cooling more directly than they establish a fall in total radiated power.**

### What would a repeat image decide?

There is an important ambiguity in the four Webb measurements. The 2023 and 2026 visits used different filters. With the right wavelength dependence, **one unchanging spectrum fits both visits**. For example, put a 635 K emitter behind a spherical 131 K layer with a broad opacity peak at 9.7 µm. The layer absorbs and reradiates 2,338 of the central 12,174 solar luminosities. Its radial optical depth is 0.681 at the peak. We assumed a continuum opacity proportional to inverse wavelength beyond 2 µm, multiplied by one plus a Gaussian of height eight and width σ = 1.15 µm. We integrated the emergent intensity through both hemispheres and set the radius by energy balance. The fit uses four parameters for four measurements and a profile selected after trying alternatives. It establishes neither a particular mineral nor the luminosity of any surviving star.

A second F770W observation tests a wider class of cooling models. Let each component retain its own power and emissivity law, with temperature between 25 and 1,800 K, no heating and at most 1.60 times the November 2023 equivalent radius. For emissivities proportional to min(1, 2 µm / λ) raised to any power between zero and two, the following bound applies, in µJy.

The November 2023 detector fits give 31.75 µJy in F770W and 38.69 µJy in F2100W.

**F770W(repeat) ≥ 0.78 F770W(2023) − 0.15 F2100W(2023) = 18.96 µJy.**

We enclosed the band and integrated powers on 16,000 temperature and 2,000 slope intervals, maximizing the possible violation over permitted pairs of temperatures. Each component satisfies the inequality, so their sum does too. We also checked 810 fixed spectral shapes with opacity features on a discrete grid. Opposing 10% shifts in the old photometry lower the prediction to 15.91 µJy before accounting for the new measurement error. A steady nonnegative blend contributes positively to the margin if measured consistently.

**Measure F356W near the same date.** As a shell thins, it can absorb less power even if the central source stays unchanged. In one example, a fixed mass of gray dust surrounding a steady 1,200 K emitter expands from 107 to 172 AU between November 2023 and November 2028. It matches the existing Webb measurements to within 6%. In late 2028 it gives 11.79 µJy in F770W and 29.61 in F356W. The declining-power example gives 5.65 and 0.02 µJy. The short-wavelength image is particularly useful because it can reveal light that escapes through the thinning shell. Both examples require isolating the same compact source from its neighbors.

### Could the weak optical peak supply the red excess?

In the two-temperature example the steady emitter provides 94% and 96% of the light at 7.7 and 10 µm. More generally, to supply the missing 18.55 µJy in Q, nonnegative mixtures on a thermal grid require at least 22 µJy at 7.7 µm. We maximized Q per unit 7.7 µm flux over 100–1,800 K in 1 K steps with emissivity indices 0, 1, 2 and 2.2 beyond 2 µm. This comparison assumes persistence through the Webb visit and smooth spectra.

The weak optical peak 0.205″ away fits the Spitzer color residual nearly as well as Hubble. In Webb images, however, fitting both positions plus the eastern peak gives the weak peak only −0.3% and +1.5% of the reference primary amplitude at 7.7 and 10 µm. We repeated the fits at nearby positions with half the primary light added at each location in the pair and registration scatter of 0.020″ per coordinate. Only 0 of 182 and 1 of 124 trials yielded coefficients this low, respectively. This disfavors placing the steady thermal emitter at that particular peak. A more closely aligned source or one that faded before Webb remains possible.

### How much structure does Webb resolve?

We constructed an empirical point-spread function in each band from local stars in the original exposures, excluding the target. A two-source model allows for the eastern excess. The fitted width of the primary is **1.016 times the stellar width at 7.7 µm and 1.010 times at 10 µm**. Independent tests on withheld stars give medians of 1.003 and 0.998 and robust scatters of 0.035 and 0.020. The 7.7 µm center lies 0.003″ from the Hubble position in the adopted frame, within the approximately 0.01″ uncertainty of registration.

![Residuals around the primary and recovered widths of simulated single and extended sources](../../assets/ngc-253-hsc-73317313-fade/f16.webp)

*Figure 12. The left panels compare one and two fitted components. The right panels show width recovery for artificial sources in the local background. Separate halves of the reference stars generate and fit the simulated sources. Widths are relative to the empirical profile for each band.*

At 3.5 Mpc a separation of 0.16″ corresponds to 2.7 pc. At 7.7 µm only 4 of 182 equal pairs at that separation and 2 of 182 circular Gaussian sources of that intrinsic full width at half maximum were recovered as narrow as the observed source. Single stars met the same criterion in 140 trials. At 10 µm the counts are 8, 4 and 68 out of 124. The experiments disfavor those particular extended models. The trials share templates and background structure. These counts do not give an upper confidence limit on source size.

The eastern excess recurs in the four 7.7 µm exposures. Adding it changes the fitted primary peak by only 1.3% and 1.7% in the two bands. A search around artificial primaries in the same field found comparable two-band features in 28 of 124 nearby patches. We therefore leave its identity open. A close or unequal blend and compact heated dust remain possible at the primary position.

The 11.3 µm data discriminate less clearly between these models. At 21 µm the neighbor model fits almost as well as a source at Hubble. The long-wavelength aperture flux could include several sources. None of these tests separates a compact dust knot from an unresolved star.

The different filters preclude a direct variability measurement between these years. The field contains structured emission, particularly at longer wavelengths. Comparing Spitzer 8 µm with a scaled, blurred Webb 7.7 µm field gives an additional compact early excess near 70 µJy. Bandpass and background differences limit its interpretation.

A short flare confined to 2006 fits the ground observations poorly. A prolonged bright phase, recurrent variability, obscuration by cooling dust and a fading remnant remain viable. Measurements across these epochs cannot be combined as one simultaneous spectrum. The most informative follow-up would pair a repeat optical F814W visit with resolved near-infrared photometry around 2–5 µm and repeat MIRI filters. A search for a stellar absorption spectrum or another bright phase could directly test survival.

### Could the same power be hidden by dust?

Consider a source still radiating **100,000 solar luminosities**. This is a test luminosity. The optical decline and the infrared difference fluxes cannot by themselves establish that luminosity or place all the power at one star. The two simultaneous Webb measurements on 4 November 2023 give about 32 µJy at 7.7 µm and 41 µJy at 21 µm for the unresolved region. To allow for extraction choices, take 1.5 times each value as an illustrative ceiling. These allowances have no statistical confidence level.

An opaque sphere reradiating the full power at a single temperature would exceed at least one ceiling from about 61 to 2,070 K. At the cold boundary its radius would be about 13,070 AU. A shell starting at 50 AU in September 2006 would have to expand at roughly 3,600 km/s on average. This argument leaves room for older obscuring material or dust covering a small fraction of the sky as seen from the star.

![Comparing the 2004 optical response, a 2019 near-infrared recovery test and 2023 thermal models](../../assets/ngc-253-hsc-73317313-fade/f17.webp)

*The three panels use separate dates. The middle panel shows artificial sources added before registration and stacking. The right panel tests what the 2023 infrared measurements permit.*

A wider test allows nonnegative mixtures of thermal spectra with dust as hot as 1,800 K. Suppose the emitting region began within 200 AU and grew at up to 300 km/s, reaching at most 1,286 AU. The surface brightness of material below 100 K can supply at most 6,884 solar luminosities over that projected disk if bounded by the Planck function. For the remaining power, each tested spectrum satisfies a common upper bound in solar luminosities of 380 times the F770W flux plus 170 times F2100W plus 1,050 times Ks, with all fluxes in µJy. The inequality survives addition of components. We tested blackbodies and two smooth emissivity prescriptions with turnover wavelengths from 1 to 5 µm and indices from 0 to 2.2.

**A discriminating observation would measure F200W, F770W and F2100W together.** At the adopted ceilings, reradiating the full 100,000 solar luminosities in the modeled compact region would require at least 61.4 µJy in Ks and, using an analogous bound, 58.6 µJy in F200W. A partial screen gives a different prediction. One example uses a 3,700 K star, warm dust and a 220 K screen intercepting just 2% of the luminosity while transmitting 6% of the bright complex toward us. It gives about 13 µJy in F200W before blending. This example leaves some short-wavelength MIRI light unexplained and assumes a constant late state. The contrast is useful for designing a test. It cannot establish that the star survived.

For this 3,700 K example, we also tested whether the source could have been faint in 1999. We fitted a single brightness multiplier to the 1999 J and H differences against 2009 and Ks against 2019, using the model fluxes at the reference dates. We weighted the three bands by the covariance of nearby residuals. The fitted 1999 multiplier relative to 2006 is 0.31, or 0.28 and 0.34 in separate scans. Varying stellar profiles and subtracting residuals at matched sky positions gives 5th and 95th percentiles of 0.01 and 0.63. Both the modeled 2009 multiplier of 0.155 and the later value of 0.06 lie within this spread. The scans cannot securely distinguish those two faint states.

Inserting a 40 µJy source into the twelve individual 2019 VISTA Ks exposures yielded a larger signal than at the target in all 240 comparison trials with a fitted background plane. The 2019 images would have been sensitive to the required hot component. Four years separate this test and Webb. Applying it to 2023 requires the source to have stayed in the same state.

### Could the power be escaping at longer wavelengths?

An exceptionally cold, opaque surface would radiate strongly at millimeter wavelengths. We tested public images from the Atacama Large Millimeter/submillimeter Array (ALMA projects 2018.1.01321.S and 2025.1.00576.L). The November 2025 image at 225 GHz has a 6.84″ × 4.11″ beam spanning about 116 × 70 pc at 3.5 Mpc. A point source plus a sloping background gives **+0.36 mJy with 0.66 mJy local scatter** from 216 displaced measurements. The fit changes to −0.13 mJy with a quadratic background. Dropping the spectral window containing the CO line gives −0.02 mJy at the center by direct interpolation, compared with +0.09 in the delivered continuum image. Neither this image nor a less sensitive 2018 observation establishes a detection.

![Far-infrared and millimeter maps, models with different optical depths, and neighboring molecular gas](../../assets/ngc-253-hsc-73317313-fade/f18.webp)

The 2011 Herschel images may predate the fading. A 61 K opaque source reradiating 100,000 solar luminosities would supply about 4 mJy at 70 µm. Nearby structure produces 12–17 mJy scatter in the two images. The molecular gas seen nearby by ALMA cannot measure the extinction toward an individual star.

We use **3.10 mJy** as a broad sensitivity scale for a compact source in the 2025 ALMA image. It is the largest of the four empirical scales from aperture, central pixel and two background fits. It has no assigned confidence level. A 15 K blackbody carrying the full illustrative power predicts 4.45 mJy. The blackbody curve crosses that scale at 17.2 K within the 8–61 K range tested. The conclusion depends strongly on opacity. Even at 15 K, setting the optical depth at 225 GHz to one can bring the prediction below this scale. The images do not rule out a cold survivor.

For example, take a constant circular source of effective radius 0.119 pc and temperature 54.97 K, with optical depth proportional to frequency raised to the power 1.8. A depth of 0.003 at 225 GHz becomes about 5.3 at 21 µm. The model reaches the adopted 61.5 µJy allowance at 21 µm in 2023 yet contributes only **0.83 µJy** at 225 GHz in 2025. This illustrates how the two tests differ. It specifies the emerging radiation without solving the heating of the material. Such a large structure would be hard to form during the observed fade. A pre-existing cloud must still explain why we could see the optical source in 2006.

### How much material would cold emission require?

The Webb measurement alone gives a conditional constraint on the mass involved in 2023. Suppose a compact collection of emitting regions carries 100,000 solar luminosities, entirely at 8–100 K. Each region has a smooth opacity proportional to frequency raised to a power between one and two, an arbitrary positive optical depth and a common mass absorption coefficient of 0.01 cm²/g at 225 GHz. Their emergent spectra add without further absorption. Under these assumptions, keeping the whole collection below 61.5 µJy in F2100W requires **at least 30 solar masses of emitting material**. This scale varies inversely with the adopted absorption coefficient. It refers to the material whose mass defines that coefficient.

![Conservative mass inequality for mixtures of cold components under the adopted 21 micron ceiling](../../assets/ngc-253-hsc-73317313-fade/f19.webp)

Colder material can avoid the 21 µm band but generally radiates less power per unit mass. To test whether different temperatures can offset one another, scale each component to 100,000 solar luminosities and call its mass in solar units m and its F2100W flux divided by 61.5 µJy q. We bounded the thermal integrals over successively smaller ranges of temperature, opacity and spectral slope. Every component in this family satisfies m + 25.6(q − 1) ≥ 30 in the numerical check. Weighting by each component’s share of the luminosity preserves the inequality. The weighted q is at most one. A separate search for low-mass mixtures reaches about 35 solar masses.

This result uses the assumed power, geometry, opacity law and flux allowance. There is no measured mass of ejecta here. If only 50,000 solar luminosities emerge this way, a separate calculation giving that component the entire 21 µm allowance requires only **8.5 solar masses as a conservative lower bound**. Other spectra, more extended emission or more transparent lines of sight require separate tests. Dense material already present around the source remains a plausible alternative to new ejecta.

## The optical spectrum in September 2022

We isolated a single VLT/MUSE visit on 19 September 2022. The eight 2018 and 2019 exposures in the combined mosaic were centered more than 282″ away. The usable September visit has a nominal 844 s per pixel. Two other September cutouts contain no science pixels here.

![MUSE minus Hubble maps, hydrogen line emission across the field and a compact-source test](../../assets/ngc-253-hsc-73317313-fade/f20.webp)

*Figure 13. We matched the earlier images to MUSE resolution outside a 1.2″ central mask. Blue in the first panel shows missing light relative to 2006. The second panel uses the faint 2020 reference. The third shows Hα over the same field. The lower panels compare the field spectrum with a test for excess emission at the star.*

We integrated the spectrum through the appropriate F814W response up to 9350 Å. This covers 96–97% of the response for constant flux density per unit frequency. A very red star could lose a larger fraction. We fitted the displacement, Gaussian width, gain and a background plane, then measured an unresolved residual at the Hubble position. In 2022 the source was fainter by 1.29 µJy relative to 2006 with a local scatter of 0.25 µJy. Relative to 2020 the difference was +0.08 µJy with a scatter of 0.26 µJy. The 2006 deficit ranges from 1.11 to 1.38 µJy across choices of mask, background and spatial profile. This adds a faint epoch between the two later Hubble visits.

The field shows strong line emission. We fitted Hα and the flanking [N II] lines simultaneously over 6510–6619 Å. The field velocity is +74 km/s. At the source a 1.10″ Gaussian and spatial plane yield a compact Hα excess of 0.9 × 10⁻¹⁸ erg s⁻¹ cm⁻² relative to the control median, with scatter of 3.9 × 10⁻¹⁸. A separate aperture extraction also shows no significant excess.

A narrow line matching the field profile reached 90% recovery at about 1.35 × 10⁻¹⁷ erg s⁻¹ cm⁻², equivalent to 2.0 × 10³⁴ erg s⁻¹ at 3.5 Mpc before extinction correction. Accounting for the finite spatial and wavelength bins gave 1.40 × 10⁻¹⁷. The adjacent continuum matches Hubble with a broader effective width of 1.38–1.39″. Applying that width to the line increases the scale to 1.87–2.01 × 10⁻¹⁷. For a 1,000 km/s Gaussian component the corresponding scale was 3.83 × 10⁻¹⁷. These trials use 173 overlapping positions and thresholds from alternating spatial blocks. Shifting a narrow line by 120 km/s reduces the fixed filter response to 27%. Searching ±180 km/s with five widths also failed to isolate a source. These tests constrain bright exposed line emission at one date. They permit obscuration, a cool survivor or an earlier flash.

## Data and scope

The analysis uses public observations from HST programs 10915, 15938 and 17809, CFHT MegaPrime, DECam, VLT/MUSE program 108.2289.001 (ADP.2022-10-17T18:30:00.546), VISTA programs 60.A-9285(A), 179.A-2010(O) and 198.D-2010(D), CTIO NEWFIRM programs 2010A-0266 and 2010B-0100, 2MASS images from scans 129 and 130 on 22 July 1999 and 2MASS calibration stars, Spitzer IRAC observations including AORs 18377728 and 18378240, WISE and NEOWISE, and JWST programs 2987 and 10046. The quoted scatters summarize control positions with correlated backgrounds. The optical images, infrared visits and two reductions each sample different systematics. Tables here contain selected measurements. A complete independent reduction would also require the product inventory, calibration choices, field selection and treatment of the discrepant exposure.

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST, CFHT, DECam, VISTA, CTIO NEWFIRM, 2MASS, Spitzer, WISE/NEOWISE, JWST, VLT/MUSE, Herschel and ALMA teams. MAST HST 10915, 15938, 17809 and JWST 2987, 10046. IRSA Spitzer AORs 18377728, 18378240 and subsequent IRAC visits at the listed coordinates. NOIRLab NEWFIRM 2010A-0266, 2010B-0100. VISTA and MUSE program IDs in the report.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/ngc-253-hsc-73317313-fade) for the summary and all attachments.
