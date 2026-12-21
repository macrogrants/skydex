# HSC 44261340 • Counterpart and variability tests

[Reproduction instructions](README.md) · [Companion models](../dust-survival-predictions/README.md)

Flux densities are in μJy unless specified. Sky offsets are in arcseconds east and north.

## 1. A faint peak remains in Hubble

The target lies at ICRS 169.553735°, −32.828286°. Hubble's F814W aperture retained 3.12% of its 2003 flux in December 2023. The [motion test](search_result.txt) found no replacement within 3″ even half as bright. Nearby red controls retained a median 95.4%.

![Motion comparison](../../assets/faint-counterpart-and-motion/motion.webp)

I separated the two 2023 visits, taken on the same day at different detector positions, and checked the two 515-second exposures alone. Both contain a compact positive signal. After subtracting broad structure, their combined local peak lies one 0.02″ grid step east of the old position. All four exposures combined peak on the original grid position. This makes a one-frame defect less convincing. Smoothing and distortion corrections limit the precision. These are repeat samples of the same sky, with the same stars in the background.

For an empirical crowding check I applied the same filter to the surrounding field and counted positions close to peaks at least as strong as the target. With 0.040″ Gaussian smoothing and a 2.6 times broader subtraction kernel, **2.35%** of eligible grid positions 1–10″ away fell within 0.04″ of such a peak in the long-exposure stack. Across three scales and two exposure selections this ran from about 1% to 3%. The cells overlap and the choices followed discovery. This cannot be read as the probability of an unrelated star. At 6.64 Mpc even 0.04″ spans 1.3 parsecs. A companion, cluster member, scattered light, unrelated star or faint remnant could occupy this region.

A profile fit using field stars, a sloping background, and either two or seven source positions gave 2.76–2.79 in 2003 and 0.071–0.110 in 2023 in F814W. These use a profile normalized within 0.20″. The 2023 F606W estimate is only 0.017–0.024, comparable to field fluctuations, and F475W is weaker. I would avoid deriving a temperature from the late optical color. The 2001 and 2025 narrowband frames show no compelling central excess. Their filters and detectors differ, and neither is a continuum-subtracted line measurement.

[Peak controls](residual.csv) · [Profile fits](optical_psf.csv) · [Aperture fluxes](optical_flux.csv)

## 2. The source was already changing before the long gap

- **March 2002.** I recovered an earlier Kₛ detection from ESO NTT/SOFI. Eighteen of twenty Kₛ exposures passed the field registration cuts. I blurred and scaled separate VLT templates to match the 2002 images, fitting the surrounding field outside 1.6″. The peak in the 2002 minus January 2013 image lies about 0.1″ from the target in the full stack.
- **Relative brightness.** Using the 2013 template as a common baseline, the 2002 excess was 2.63 times the 2004 excess. Odd and even splits gave 2.51 and 2.74. Separate pointings gave 2.11 and 5.35, the latter with much poorer image matching and local scatter of 1.72 in the same units. Changing background scale gave 2.58–3.05 for the full stack. The robust conclusion is a bright 2002 source and evidence for a decline by 2004. The ratio is sensitive to resolution and crowding. It is a ratio of differences, so it does not directly measure the total flux ratio.
- **January 2004.** Using off-target frames for the sky and a small set of [2MASS](https://irsa.ipac.caltech.edu/data/2MASS/docs/releases/allsky/faq.html) calibrators, a 0.30″ aperture gives about 12.6, 9.7 and 12.5 in J, H and Kₛ. Only one J exposure covers the position and its calibrator scatter is 0.47 mag. H and Kₛ are more useful. Kₛ is higher than the first follow-up's estimate of about 9. Sky treatment, aperture scale, detector response and light from the northern neighbor matter. The 0.30″ radius includes that neighbor. This is exploratory photometry without a full standard-star and flat-field reduction.
- **February 2008.** Four ESO Wide Field Imager Rc exposures register to Hubble. After subtraction of the later scene using F606W and F814W, the target residuals are roughly 2–18 in image units against field scatter near 11. Stable red comparison sources show systematic residuals comparable to the expected signal. The source's strong color makes subtraction uncertain. The 2009 FORS2 frames have a related problem. I cannot date the transition from either set.
- **January 2013.** Kₛ is weak on two nights, at about 11% and 21% of the 2004 aperture level. The weak excess can include the neighbor. If the Spitzer and Kₛ changes reflect one event, June 2004 to January 2013 remains a working interval. A gradual decline or more than one change is possible.

[SOFI splits](ks02.csv) · [VLT calibration](nearflux.csv) · [2008 subtraction](rc08.csv)

## 3. Does Webb see the same source?

I aligned the 2024 MIRI mosaics to Hubble positions from late 2023. The target was excluded from alignment. The 7.7 μm solution used 46 matches from the brighter part of the late Hubble catalog, with a median separation of 0.039″ after correction. The 21 μm solution used just six. The corresponding offsets were approximately (−0.067, −0.007)″ and (−0.071, −0.011)″ east and north. I then tied each individual detector exposure to other peaks in its own mosaic.

The fit compares light at the target with light at the known star 0.285″ to its north-northwest. I built empirical profiles from 19 or 32 other field peaks and normalized them using [STScI's aperture corrections](https://jwst-docs.stsci.edu/jwst-mid-infrared-instrument/miri-performance/miri-zero-magnitude-flux-densities-aperture-corrections-and-color-corrections). The main fit uses a plane for the local background. I tested other backgrounds, fitting radii and a narrower profile.

| Measurement | F770W | F2100W |
|---|---:|---:|
| Earlier aperture flux | 8.18 | 23.75 |
| Profile fixed at target | 8.60 | 30.98 |
| Free peak flux | 9.28 | 33.13 |
| Free peak distance from target | 0.062″ | 0.136″ |
| Individual target fits | 8.61–10.00 | 21.02–41.73 |
| Exposures favoring target over neighbor | 4 of 4 | 6 of 6 |
| Scatter in nearby profile fits | 1.02 | 5.86 |

At 7.7 μm the squared residual for the neighbor-only fit is 4.3 times the target-only value. At 21 μm the ratio is only 1.4. Allowing both sources to contribute gives 8.82 and −0.85 at 7.7 μm. The negative neighbor estimate reflects noise and profile mismatch. The 21 μm profile is about 0.77″ wide, broader than the [nominal 0.685″](https://jwst-docs.stsci.edu/jwst-mid-infrared-instrument/miri-instrumentation/miri-filters-and-dispersers). A narrower profile moves the target estimate to 28.65. I retain the aperture and profile results as separate cases.

**Artificial-source test.** I selected 1,444 patches on the final mosaics from a jittered grid with nominal radii of 2.5–17″. I required at least 80% of the expected pixels in the fit region and a valid pixel within 0.75 pixel of each candidate position. This left 1,307 patches at 7.7 μm and 1,374 at 21 μm. I added sources of 8.6 and 25 μJy respectively, with random registration offsets of 0.030″ and 0.045″ per coordinate. I then compared the two fixed positions after fitting the background. With the source at the target, the correct position won in 1,293 of 1,307 and 1,277 of 1,374 trials. With the source at the neighbor, the target incorrectly won in 8 of 1,307 and 99 of 1,374 trials. A narrower injected profile gave similar results. The tests share sky structure and use approximate profiles. They test this particular confusion problem, without measuring the odds that the star survived.

**Local coincidence check.** Five of 1,286 unmodified sky positions with coverage in both bands were at least as bright as the target in both fits. Two of 28 nearby red Hubble sources exceeded it at 7.7 μm and none of 29 exceeded the 21 μm profile flux. The field is structured, and several other optically selected sources do have bright infrared counterparts. At this distance the 7.7 μm beam spans about ten parsecs. The northern neighbor alone is a poor explanation, while a closer star or dust knot remains possible.

[Individual exposures](dithers.csv) · [Mosaic fits](webb_fits.csv) · [Injection trials](injections.csv) · [Injection code](inject.py)

## 4. Spitzer can test the direction of change

Three reductions give a 2004 excess of roughly 7.7–11.9 at 3.6 μm and 7.9–11.0 at 4.5 μm over 2014–2019. Later flux could remain in both bands. The 2004 Spitzer 5.8, 8 and 24 μm images are dominated by spatial structure at the fluxes of interest. Negative fitted values at 8 μm reflect the local background. They cannot establish that the Webb source appeared after 2004.

Within the warm mission, the seven 2014–15 dates average about 1.2–1.3 brighter than the twelve 2016–19 dates when the two bands are averaged. The sign survives leaving out any single date. Depending on measurement method, **5, 8 or 16 of 204 control positions** have a larger positive change. The two bands' control residuals correlate at 0.62–0.67, so treating them as independent would exaggerate the evidence. The epoch split was suggested by the original follow-up. I regard continued fading as suggestive. The late data cannot exclude pulsations before 2004.

[Spitzer measurements](spitzer_tests.csv) · [Omitted-date and joint controls](tailcheck.csv) · [Longer wavelengths](spitzer_long.csv)
