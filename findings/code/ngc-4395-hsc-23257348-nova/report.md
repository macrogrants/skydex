# A March 2014 nova candidate in NGC 4395

**HSC 23257348 · Preliminary research note · not peer reviewed · 25 December 2026**

My best interpretation is a classical nova in NGC 4395. Hubble saw a bright point of light in all 15 exposures on March 27. Spitzer caught an infrared rise in the same small area two days earlier. The optical event is a plausible source of that rise, though the images cannot securely distinguish it from a nearby red star. Nine months later XMM-Newton saw a temporary source of very low-energy X-rays close by. Each signal survives checks in the individual exposures or detector records. The uncertainty is whether all three came from the same binary.

In a classical nova a white dwarf collects gas from a companion until a layer of hydrogen ignites on its surface. The eruption ejects material. As the gas thins, the still-hot white dwarf can become visible in very soft X-rays. This would explain why a source that went back to being optically faint could still be conspicuous at much higher energies. The white dwarf can survive. There is no evidence here for a star collapsing into a black hole.

**What changed in this revision.** A partial Spitzer exposure places the outburst near the edge of the detector. Including it weakens the case for assigning the March infrared light to the optical source. Omitting one other frame then reverses the weak preference. The August excess is more stable. The proposed day 31 optical test remains unmeasured.

[New measurements and tests](update.md) · [Read the survey](https://skydex.org/hst-f814w-faders-infrared-219)

## Which star lit up?

The target is at ICRS **186.43972638°, +33.58254693°**, registered to Gaia at the 2014 epoch. Allow about 0.02–0.03″ for astrometry and blending. In the first image below the faint red star immediately above the circle is 0.257″ north of the target. At 4 Mpc the projected separation is about five parsecs. These two points would be far too widely separated to identify them as the members of a nova binary. Any binary at the target remains unresolved.

![Hubble before, during and after the transient](../../assets/ngc-4395-hsc-23257348-nova/f01.webp)

*The upper left and the first three March red images are the crucial comparison. The final panel uses a different green filter. Each circle marks the March position.*

In 2004 the northern star was measurable. The exact March location was consistent with blank sky. In March 2014 the same northern star remained faint while the optical event dominated. Simultaneous fits give roughly 0.19 and 0.15 µJy at the northern star in the two red epochs. The three March apertures on the transient give about 5.7–5.8 µJy. A microjansky (µJy) is a unit of flux density. Correcting the March F814W apertures for light outside the aperture and removed by the sky estimate gives 8.10 µJy. The clean 2004 aperture gives +0.008 µJy, too noisy to use as a denominator for a brightness ratio.

![Positions measured from original Spitzer exposures with injection checks](../../assets/ngc-4395-hsc-23257348-nova/f02.webp)

*The black diamond is the joint infrared position. T marks the optical event and N the northern star. The right panel shows how often simulated rises at either location look like the data.*

The earliest infrared measurement favored the northern star. Two things changed. We aligned Spitzer to Hubble and Webb using surrounding stars while excluding the target. We also fitted a third infrared source 1.34″ northwest, which shifts the apparent center of the change if its light is modeled imperfectly.

A joint fit relative to February using the [Spitzer detector response](https://irsa.ipac.caltech.edu/data/SPITZER/docs/irac/calibrationfiles/psfprf/) places the change **0.057″ from the optical event and 0.229″ from the northern star**. The corresponding fixed-position changes at 3.6 and 4.5 µm are approximately +6.4 and +6.6 µJy with the northwest source free. With separate constant light for both close sources the separations become 0.099″ and 0.176″. The shorter-wavelength result favors the optical event each time one exposure is left out. The longer-wavelength result can flip if a single frame is removed.

We simulated each option in 311 patches of real sky. A change at the northern star looked at least this favorable to the optical transient in 24 trials. A change at the transient itself did so in 213. These trials share data and depend on the assumed scene. They are a test of how easily the method can make a mistake, not a percentage probability of identity.

### Can the images distinguish the two stars?

![Infrared changes and the sensitivity of the position to another star](../../assets/ngc-4395-hsc-23257348-nova/f03.webp)

*Left, the change at the optical position relative to later images. The dots show what happens when each late visit is tested against the others. Bars show spatial scatter in 2008 and estimated pixel noise alone in 2014. Right, as we allow a larger brightness change at the northwest star, the preferred March position switches. The score measures the difference in weighted squared residuals between fitting the northern star and the optical event.*

We rebuilt the background directly from later detector pixels at similar camera orientations. This requires no list of stars for the background. With the northwest source free, **all 12 March and 11 August exposures** give positive changes at the optical position. The March averages are +5.97 and +5.19 µJy. August gives +2.19 and +2.94 µJy. The exposures share references and cannot be counted as independent trials. In 18 long exposures on June 15, 2008 the corresponding changes were +0.33 and −0.65 µJy, within the field scatter of 0.93 and 0.85 µJy.

Both this subtraction and a fit to individual stars favor the northern star in March if the northwest star is held steady. Allowing it to vary gives the optical event a small advantage. When we fit all but one March exposure at a time and predict the omitted pixels, that advantage virtually vanishes. August weakly favors the optical position in both treatments. We find no compelling independent evidence of variability at the northwest star. In Hubble green and red images its changes are comparable to those of similarly colored stars.

How much would the northwest star have to change? We forced it to brighten in March by the same fraction in both infrared bands and predicted each omitted exposure. The preference switches from the northern star to the optical transient at a brightening of 8.4% or 10.5%, depending on the stellar profile. Dropping one March exposure before repeating the prediction shifts the threshold across a range from −0.9% to +22.1%. Hubble aperture measurements suggest a 5% increase at the northwest star compared with other years. Profile fits give changes within 1.2% of zero. Those optical observations have different baselines and came two days after Spitzer. They provide little support for a large simultaneous change of the same fraction at all wavelengths and cannot rule out infrared variability.

The two dates together still favor some contribution from the optical event. After fitting a change at the northern star separately for each visit and band, all four remaining estimates at the optical position are positive. Only 3–6 of 162 trials with a rise entirely at the northern star match the combined residual, depending on the treatment of the northwest star. The positions share registration errors, so these counts depend on the assumed astrometry. We cannot assign all the infrared light to the optical event.

I repeated the fit after changing both the detector response and the estimated pointing of each exposure. With the northwest star free to vary, the preferred position in March switches from the optical transient to its northern neighbor. Requiring all steady stellar fluxes to be nonnegative switches it back. August more consistently favors the optical transient. A common origin remains possible.

![Sensitivity of the March and August infrared positions to calibration and reference visits](../../assets/ngc-4395-hsc-23257348-nova/f04.webp)

*Positive scores favor the transient. The March channels disagree after recalibration. The same images enter several reductions, so these comparisons cannot be counted as independent votes.*

### Does the choice of reference stars change the answer?

We shifted the absolute registration using different sets of stars and repeated the image fit each time. With the northwest neighbor W allowed to vary, the standard alignment favors the optical transient over its northern neighbor by 2.61 or 3.80 in weighted squared residual cost, depending on the stellar profile. Registering to stars on the northern side alone shifts the 3.6 µm image by about 0.10″ west. The cost differences change sign to −0.70 and −0.57. This alignment performs worse on other comparison stars, so we give it less weight.

In 128 trials varying the weights of spatial groups of reference stars, the optical transient wins 126 and 127 times with W free. Holding W constant reduces the counts to 12 and 23. The trials share the same measurements. They show how much the identification depends on W and the position calibration. They do not give the probability that either star erupted.

### Can we measure the northwest change without choosing the outburst position?

We constructed a measurement of the two northwest stars that gives zero response to a March change at either T or N under the fitted camera model. With the response from field stars the combined change is +0.94 ± 0.96 µJy at 3.6 µm and +0.82 ± 1.17 µJy at 4.5 µm. These nominal errors allow a steady pair and also a change large enough to reverse the preferred identification. A 3 µJy change at either northwest star was difficult to hide in 101 artificial-source trials.

![Effect of changing the northwest light in the two Spitzer bands separately](../../assets/ngc-4395-hsc-23257348-nova/f27.webp)

*The solid curves mark equal prediction errors for T and N. The dashed curves use a different alignment to Webb. The bars show uncertainty in the northwest change when the fainter northwest companion is held steady.*

We estimated the northwest change separately in each filter while leaving out one March exposure at a time. We fixed that change for both proposed positions and predicted the omitted pixels. T wins with both camera responses under the usual alignment. N wins with both under an alternative alignment. Comparing T with the learned northwest change against N with a steady northwest source leaves little separation. The outburst is real. Which star supplied the infrared light remains open.

### How much of that correction predicts another image?

We checked both choices of alignment on eight later visits taken with the opposite camera orientation. Withholding one visit at a time, the original alignment predicted the images better at 76 of 101 comparison locations with one model of the camera and 85 with the other. We then estimated how much of the northwest correction predicts withheld March exposures, first removing the contributions of both proposed outburst positions. The differences in weighted prediction error between N and T were **−0.101 and +0.007**. The two stars are effectively tied.

Dividing the extra light equally between T and N predicts the pixels better than putting all of it on either one. This remains true whichever one of the twelve March exposures we remove, with either camera model. A single point halfway between them does about as well. An offset of just 70–80 milliarcseconds in the local positions can erase this advantage, and later exposures give little leverage on that offset. The apparent intermediate position does not establish two simultaneous eruptions or a third star. The optical event and the infrared high remain distinct observations whose association is plausible.

### Which part of the image favors the optical transient?

We allowed both northwest neighbors to contribute arbitrary amounts of light independently in every March exposure. Mathematically, we removed the two patterns their light would produce from the data and from every prediction. In the pixels remaining after that operation, T predicts the held exposures better than N by 3.98 and 5.47 in summed weighted squared error for the two camera models. Both filters contribute, and the preference survives removing any one March image. A single point halfway between T and N still does slightly better than T, by 0.72 and 0.02.

The conclusion depends on what we discard. Giving the neighbors small position adjustments as well reverses one camera result. When scoring entire images with physically nonnegative fluxes, N wins if the neighbors stay nearly steady, and T wins narrowly if they may vary. This locates the source of the disagreement. The evidence linking the infrared outburst to the March 27 optical transient is stronger in the part of the image least sensitive to neighbor brightness, but we cannot assign it uniquely or infer that either neighbor actually varied.

### Do both sides of the March image give the same brightness?

We split detector pixels by whether their centers were closer to the pair T and N or to the northwest pair W and U. On each side we fitted a separate plane per exposure and a single change at T. At 3.6 µm the two sides give 6.44 and 12.11 µJy with the empirical response, or 6.19 and 11.49 with the corrected library response. The northwest side sees only part of T, so we calibrated the difference by repeating each fit on the predicted image of a unit change at W. The mismatch would correspond to 2.40 or 2.27 µJy of extra light there. The 4.5 µm results, −0.38 and +0.66, do not corroborate it.

We planted changes in 101 patches with a real Webb peak in the corresponding northwest position. We divided the difference by the norm of the linear weights in noise-weighted pixels to account for the different leverage of each patch. With only T varying, one patch reached the observed 3.6 µm discrepancy for each response. Adding 2 µJy at W raised those counts to 25 and 39. Assigning the March rise to N instead reduces the observed discrepancy to 1.17 or 1.29 µJy, reached in 13 or 17 trials with N alone. The direction of the excess persists when omitting each March exposure separately. Rotating the division between the two pairs weakens it for some choices. The mismatch could arise from the quiet scene or camera response. It does not identify a second eruption.

### Could errors measured on other stars account for the northwest mismatch?

We measured residual patterns on 28 comparison stars observed in all seven March 3.6 µm exposures. We applied one pattern at the central pair and another at W and U. Holding U steady, we solved for the flash and the change at W that reproduce the two regional measurements. For a flash at T, zero of 784 combinations with the empirical response and one with the corrected library response removed the need for a positive change at W. The corresponding counts at N were 53 and 58. None of those combinations also improved predictions of omitted exposures with W fixed. The patterns reuse the same stars, so the counts are sensitivity checks.

We then allowed the northwest pair to vary together with its later flux ratio. Fitting six exposures at a time and predicting the seventh gives total weighted squared error differences of +2.17 and +1.33 in favor of T. Allowing measured field-star patterns up to a quarter of the response reverses the signs to −0.13 and −0.52. Choosing the permitted weights for both hypotheses together by withholding images within each training set gives +0.31 and +0.44. Choosing separately gives +0.87 and −1.61. The original T prediction beats every tested N prediction for each response. The reversals arise in part because extra flexibility degrades predictions for T. These small differences depend on how we model the camera, and the overlapping fits provide no calibrated detection significance. A northwest mismatch and an uncertain identification of the central pair can coexist.

We also formed a weighted difference of Spitzer pixels that cancels the modeled steady light. A unit increase at T contributes +1 and the same increase at N contributes −1. When W and U can vary in each exposure and their image shapes can interpolate independently between the two camera models, the sum across both bands stays above +0.88 µJy in March and +3.58 µJy in August. Those bounds describe sensitivity to the model alone. Some distortions measured on other stars can reverse the March result.

Giving the two image patterns independent coefficients removes more information. This gives −0.78 µJy in March and +5.41 µJy in August. In 101 nearby patches the March test assigned the correct sign to 94 artificial flashes at T and 87–88 at N, depending on which camera model we used for the artificial stars. The actual March contrast is small compared with the 9.53 µJy scatter in the same patches without a flash. The August preference for T is more consistent, but we cannot safely assign the March light to either star.

### Does the location within a detector pixel explain the ambiguity?

We used later observations to predict how the camera response would change as a star moved across a pixel, withholding groups of comparison stars in turn. In the 4.5 µm images the correction reduced prediction error by about 1.6% on 33 field stars on each date. For 26 stars outside the original calibration sample the gain was only about 0.7%, shrinking below 0.1% when we allowed small shifts of the fitted centers.

After applying this correction to the two northwest neighbors, the most flexible comparison changes from −0.78 to +1.44 µJy in March, summed over the two infrared bands. The positive sign favors the Hubble transient over the northern red star. Leaving out one exposure at a time reverses the sign in two of twelve trials. Estimating the correction at fitted centers also reverses it. In August the corrected contrast is +5.83 µJy and stays positive in all eleven omission trials. The correction thus gives a weak preference in March that depends on how the camera response is estimated. The March infrared source still lacks a secure identification.

### What can other galaxies tell us about the March measurement?

Spitzer imaged five unrelated galaxies within nine days of the March visit. One exposure of NGC 4490 began less than four minutes before our first fitted frame. We used 70 exposures in each band to estimate how each detector pixel differed from its neighbors. Subtracting the resulting map, built with a five by five pixel window, reduced squared residuals in the event pixels by 6.3% at 3.6 µm and 5.3% at 4.5 µm. Moving the map one pixel in any of eight directions made the fit worse in both bands. The detector contributed a small, measurable pattern.

The summed March contrast rose from +1.44 to +3.00 µJy and remained positive in all twelve trials omitting one exposure. A three by three window gave +2.34 µJy with two reversals. Both corrections leave 4.5 µm alone favoring the northern red star by 0.64 µJy. These tests lend some support to the Hubble transient, but the difference is small compared with the roughly 9.5 µJy scatter from an earlier control experiment. A similar map from the one comparison galaxy available in August worsened the fit, so we retained the previous August result.

### What changed when we included the partial March image?

A 96.8 second Spitzer exposure at 4.5 µm on March 25 placed the optical transient T just inside the detector edge, with two northwest neighbors beyond the last row. We registered it on 20 stars. Adding this exposure to the 12 used above weakens the identification. With the five by five pixel detector correction, the 4.5 µm contrast shifts from −0.64 to −1.59 µJy toward the northern neighbor N. The sum across bands falls from +3.00 to +2.05 µJy in favor of T. Dropping one 3.6 µm exposure now reverses the result to −0.78 µJy. We have no independent reason to drop that exposure. In 70 tests adding a flash at T to the same edge pixels in other fields, the partial image alone gave the correct sign just 30 or 35 times, depending on the response model.

We also fitted one source at intermediate positions along the 0.257″ from T to N. The best single positions lay 42.5–45% of the way to N. A single source predicted withheld images about as well as sharing the outburst between the two positions. Three of 11 comparison stars with independent optical or Webb coordinates showed offsets of at least 0.077″ along the same axis. Such shifts can imitate a split. The extra exposure gives us less confidence in identifying the March infrared source. It leaves the August data unchanged.

### Can a different astrometric calibration reverse the identification?

We varied the comparison field used to align Spitzer exposures with the Hubble frame, testing 80 distinct halves defined by rotating a line through the transient. After removing both northwest responses separately in every exposure, eight selections with the field profile and nine with the library profile switch the March preference from the transient to the red neighbor. None switches the August preference.

Each March reversal makes the aggregate prediction for 109 new eastern patches worse than omitting the extra correction for that date. This also holds for 18 patches within 45″ of the transient, including patches on both sides of the field, and under alternative weights. These tests examine only the date-dependent part of the correction and reuse images. The preference for the transient survives this particular challenge. The more important uncertainty is how to treat the light of the northwest neighbors.

### Do March and August point to the same star?

We estimated the steady sky using only the fifteen 2015–19 visits, withholding all the March and August 2014 images. When each detector exposure is allowed its own amplitude for each of the two northwest neighbors, the remaining light favors the optical transient over the red star in both months. This comparison survives all 4,225 tested combinations of northwest position errors through 150 milliarcseconds. The inference is more sensitive to the tie between the optical pair and its neighbors. Moving just the pair south by 90 milliarcseconds reverses the combined preference. There is no evidence for that particular shift.

The choice of which light to retain matters. A single amplitude change per neighbor per band over the visit favors a March source between the two stars. In a separate signed comparison, 41–42% of the shift in the fitted March contrast between the fixed and freely varying neighbor models cannot arise from a constant change in brightness over the visit at any of the four modeled positions. This fraction describes how the diagnostic changes. It cannot be used to apportion the light. Noise, additional sources, time variability and errors in the image model can contribute. The common origin remains plausible and unconfirmed.

### Does the rise survive removing unreliable detector pixels?

**Yes.** A 4.5 µm pixel at FITS coordinates (106, 232) in the March 25 image `SPITZER_I2_50621952_0002_0000_3_cbcd.fits` deviated from either model by 8.8 times the estimated noise. It lies 3″ from the transient, inside the patch used to estimate the background. Telescope offsets put that detector pixel on different parts of the sky. In 23 of 42 usable later exposures, it differed from its local surroundings by more than four times the noise. Only four of the 2,298 detector positions checked in that band had a rate this high. A separate estimate of local noise found excursions on six of the seven later dates with usable coverage.

We excluded pixels failing this check more than 20% of the time in 2015–19. With the corrected library response, assigning both visits to the optical transient gives March increases of **6.42 and 6.28 µJy** at 3.6 and 4.5 µm. Assigning both to the northern star gives 6.43 and 6.77 µJy. Both fits allow the northwest star to vary.

![How the fitted March and August positions depend on the assumed variability of the northwest star](../../assets/ngc-4395-hsc-23257348-nova/f05.webp)

*W is the northwest star. Positive scores favor the optical event T over the northern star N, keeping the other visit at T. Higher cost on the right means poorer agreement with the later data. Only the purple curve retains the original detector mask.*

We used 128 spatial resamplings of field stars to carry shared position and brightness errors across dates. The 2023 Webb image at 5.6 µm shows W clearly and neither close source securely. We used nearby stars’ colors to estimate how much steady infrared light each close source could contribute. This assumes roughly comparable colors and little change between the Spitzer and Webb years.

In the field-derived camera model the March score changes from −0.60 with W steady to +0.84 with W varying by 0.4 µJy rms at 3.6 µm. This example assumes changes correlated across bands and a 90-day timescale. The later images fit best with W steady but leave room for modest variation. August scores about +2.76 in both cases. These differences do not establish a unique source.

We repeated the March test using different stars to set the infrared coordinates. Suppose the northwest star W brightened by 5% in both bands. Predicting each omitted March exposure then favors the optical transient T when we use significant Spitzer detections at Hubble star positions. It favors the northern star N when we use Webb positions or the Webb image. Keeping weak and negative measurements in the 2004 Hubble sample also moves the preference back to N. No alternate alignment consistently improves the independent reference stars.

If we impose a 23% increase at W, every full comparison favors T. Removing one March frame from both training and testing reverses 8 of 204 comparisons across 17 choices of alignment and instrument response. Five involve the same 4.5 µm frame. We found no independent reason to discard it. The assumed changes at W are tests of sensitivity. We have no direct measurement that places W on either side of the transition.

### Would a source in between work?

A second test fitted a common background to 244 Spitzer exposures and predicted each omitted 2014 exposure. We compared a brightening at the optical transient T, at the northern star N, and divided equally between them. For each option we kept whichever treatment of the northwest star W performed better. In March the equal split beats either endpoint, by 1.59 units of weighted squared prediction error with the stellar response measured from field stars and 1.48 with the corrected library response. In August T alone performs better than the split in both reductions.

![Predicting omitted Spitzer exposures with different fractions assigned to the northern star](../../assets/ngc-4395-hsc-23257348-nova/f06.webp)

*The March position depends on how much W can change. An intermediate position can arise from a single point, a blend or a small registration error.*

In 101 comparison patches with the extra March light placed only at T, an equal split gained this much in two and three cases for the respective responses. Shifting the artificial source 0.060″ north increased those counts to eight and ten. With W free, replacing the equal split by a single point halfway between T and N changes the March prediction cost by −0.24 and +0.45. **Spitzer cannot establish that two stars erupted or that a third star exists between them.** The two calibrations share the same data.

A stronger check chooses the position using only the other exposures before predicting each withheld image. With W free, learning the best position along the T–N line improves on T by just 0.59 and 0.09 units. Allowing offsets of 0.040″ to either side makes T itself better by 0.70 and 0.48 units. The apparent intermediate position is too sensitive to the fitting choices to identify a particular star.

We tested that midpoint in all 15 Hubble exposures from March 27. Fitting T, N and the midpoint simultaneously gives signed amplitudes at the midpoint of −0.058 µJy in F555W and −0.072 µJy in F814W. Both are close to the field baseline. Adding the response of a 0.50 µJy companion to the scaled comparison residuals gives no values this low in 32 green and 26 red comparisons. A separate check using opposite apertures gives two and zero. This disfavors a bright optical companion there on March 27. A redder source or one that faded during the roughly two days between the telescopes remains possible.

We then allowed the March point to move in both sky coordinates, independently at the two wavelengths. With W variable, the centers at 3.6 and 4.5 µm differ by 0.207″ across the line from T to N with the field response and 0.259″ with the corrected library. The displacement stays in the same direction when we remove each of the twelve exposures in turn. Adjusting the relative contributions of T and N alone would shift a perfect centroid along the line.

A single simulated outburst can also produce a comparable improvement when the two positions are free. When we ask those positions to predict the omitted images, a fixed midpoint performs better. We find no convincing extra optical light at either proposed position in the March 27 Hubble data. The infrared measurements in the two bands were separated by about thirteen minutes. A local mismatch in the telescope response, blending or a change between the two sequences could all complicate the interpretation. We cannot identify a second outburst or assign the first to one star with confidence.

### Can we measure the change at W directly?

We let both close sources change independently in each band and measured the remaining change at W relative to 2015–19. We then asked how bright W would have to be for the fits at T and N to be equally good. For this test we assume W changes by 70% as much at 4.5 µm as at 3.6 µm. The preceding figure tests long-term variability. Here we measure a signed change on a single date.

![The measured change in the northwest star and the change needed to distinguish the two close sources](../../assets/ngc-4395-hsc-23257348-nova/f07.webp)

*Each dot estimates the 3.6 µm change at W, allowing both close stars to vary. The horizontal bars show nominal errors at fixed calibration. Each diamond marks a tie between two fits assigning the close pair’s change entirely to T or entirely to N. The lower three rows compare exposures where W falls at nearly the same place within a detector pixel. They require no image resampling.*

In March a flexible background fit gives **+0.98 ± 0.83 µJy** at W, above its tie point of +0.57. Direct differences using two separate late exposures for each early one give **+0.74 ± 0.93 µJy**, below their tie point of +0.98. Both uncertainty ranges span the switch, even if we discard a 5 × 5 square around the bad pixel or drop the affected March exposure entirely.

We planted artificial eruptions next to 101 real sources selected from the Webb image, preserving their original brightness changes. In the sky fit, 14 of 101 comparisons matched or exceeded the measured change at W for either placement of the eruption. In the direct differences, 25–27 did so. These tests give little evidence that W itself changed in March.

In August both estimates of W lie near zero. The two fits would switch to the northern star if W were roughly 1.4–1.7 µJy fainter than in the later images. The preference for the optical event weakens when we use just one reference per exposure.

We repeated both measurements under the same 128 changes to the field-star calibration used above, fitting W separately for each proposed location. In March the optical event won 121 comparisons with the flexible sky fit and only 49 with direct differences. In August it won 128 and 127. Those counts test sensitivity to calibration alone. They give no probability of identification.

### Could the northwest star explain the whole infrared rise?

A footprint search recovered 83 CFHT/WIRCam images from 2015–18, most archived under an unrelated target. They reveal persistent light 1.34″ northwest of the optical transient. In the combined 60 Kₛ exposures the northwest feature measures 9.85 µJy with 0.96 µJy local scatter. At the optical transient the fit gives −0.03 µJy with 0.84 µJy scatter. Substituting the close northern star gives +0.04 µJy with 0.87 µJy scatter. The apparent decline at the northwest position largely disappears after calibration against local stars. These later images cannot tell us how bright any of the stars were in March 2014.

![Hubble optical event and later CFHT near-infrared detections of the northwest source](../../assets/ngc-4395-hsc-23257348-nova/f08.webp)

*The first panel shows Hubble in March 2014. The next four panels show the northwest source in J and Kₛ between 2015 and 2018. T and N mark the optical transient and the star 0.26″ to its north.*

We tested the northwest explanation in the original March Spitzer pixels. Fitting that star first still leaves +5.85 and +5.27 µJy near the close pair at 3.6 and 4.5 µm. We simulated a rise confined to the northwest star in 238 nearby patches with both channels available, first adding 6.05 and 5.55 µJy, then 12 µJy in both channels. Neither experiment produced a residual as large as observed in either band. With a second northwest star free to vary independently the close pair still contributes +5.89 and +5.12 µJy. The patches overlap and share a model, so these counts give no formal probability. This weakens the northwest-only explanation. The two inner stars remain difficult to distinguish.

### Would a search of the whole patch find it?

The February-to-March rise stands out even if we set aside the Hubble star list. I divided each visit into alternating exposures and asked where both halves brightened in both infrared bands. Over the 2.04 square arcminutes with adequate coverage, the strongest common rise landed on the grid point at the optical transient. The search used 0.4″ steps, larger than the separation of the two candidate stars. The dates and field center were already known. Moving the sampling grid by half a step keeps the peak near the transient but lets a later comparison field score higher.

![Paired infrared changes and individual exposures at the transient and a control](../../assets/ngc-4395-hsc-23257348-nova/f09.webp)

*Left, brighter colors indicate a rise in all four comparisons. The gray area has insufficient coverage. Each dot on the right is a separate detector exposure. The other infrared variable, 26″ away, was already bright in February.*

In a second check we fitted the original detector pixels, using 49 later exposures per band to predict the steady sky. The rise in the median stayed between 6.06 and 7.26 µJy at 3.6 µm and between 4.95 and 6.35 µJy at 4.5 µm across 36 settings. One February exposure contains an extreme detector hit. Rejection of that hit matters for individual measurements. These fluxes include unresolved neighbors.

### Did the northern star also flare?

Hubble saw no comparably large optical outburst at N. A 0.080″ F814W aperture there gives 0.130 µJy in 2004 and 0.124 µJy on 27 March 2014. Relative to 129 stars selected in the earlier image by color and brightness, this is a factor of 1.09. Subtracting the median 0.021 µJy expected from the wings of T using 26 field stars gives 0.91. Independent profile fits give approximately 0.22 µJy in 2004 and 0.18 µJy in 2014. In these fits the 2014 source at T contributes about 8.15 µJy. The two aperture measurements are partial fluxes and should be compared with one another.

![Hubble and Spitzer constraints on the northern alternative](../../assets/ngc-4395-hsc-23257348-nova/f10.webp)

*The upper panels span 1″. The lower panels test the amount of light expected at N from the transient and the sensitivity of a 4.5 µm measurement to the local background.*

There is a useful timing constraint despite the 42–47 hour separation between the March Spitzer and Hubble exposures. Suppose the same visible star at N supplied both infrared increases in a single event that brightened by the same factor at all wavelengths. If there was no intervening minimum, the amplification on 27 March was at least the smaller of the amplifications on 25 March and 1 August. Writing Q for its steady 4.5 µm flux density, the nominal N-only excesses imply a factor of at least 1 + 3.56 µJy / Q. Keeping the optical amplification below two would require Q of at least 3.56 µJy.

We inserted this steady source at 220 comparison positions and measured the late Spitzer light without subtracting W. With four choices of sky annulus, only 6, 0, 1 and 1 placements gave a measurement as faint as the real site. These are overlapping controls. A separate estimate based on Webb F560W and the median infrared color of just four comparison stars gives Q up to 0.48 µJy under our adopted three-scatter allowance. It would require roughly eightfold optical brightening. That conversion is particularly uncertain.

This test weighs against an ordinary color-preserving flare of N explaining both dates. The cost of imposing the twofold ceiling in a direct image fit falls sharply when the background can change by season. That flexible model can trade a large field of positive sources against a negative sky plane, so a low cost alone does not make the resulting scene physically credible. In the most flexible example, the other fitted sources sum to 644 and 669 µJy in the two orientations, with sky planes 8.71 and 8.46 µJy per detector pixel below the surrounding median. Capping each sum at an illustrative 100 µJy raises the residual cost of the twofold ceiling from 0.16 to 7.84 in weighted squared units. The cap has no calibrated statistical meaning. The argument also weakens if other stars supply some of the light. An infrared-only component, a March-only event or two separate peaks remain viable. This result cannot by itself identify the March emitter.

## What happened in March?

| Date | Evidence |
|---|---|
| 22 and 27 February 2014 | The sharpest Pan-STARRS images favor a faint state. A claimed positive February residual depends heavily on one blurry exposure. February 27 is also the infrared comparison date. |
| 25 March | From 20:36 to about 21:00 UTC, Spitzer recorded the brightest sampled infrared epoch in both channels. In a separate quality-screened measurement every accepted March exposure was brighter than every accepted February exposure in its band. |
| 27 March | Hubble observed the star from 14:54 to 19:56 UTC, first in ultraviolet and last in red. The inner 0.08″ is clear of detector flags in every exposure. The first UV exposure started about 42 hours after the March Spitzer measurements. |
| 27 April and 4 May | Fourteen newly identified V and I exposures from the Isaac Newton Telescope appear to cover the target. The images are pending. |
| 5 May | Three Pan-STARRS r exposures together were 3.54 µJy below a prediction based on the bright Hubble scene with 1.02 µJy local scatter. Their difference from earlier Pan-STARRS data was only +0.80 with 1.46 µJy scatter. A fainter remnant could remain. |
| 1 August | Spitzer measured a residual at the site 129 days later, clearest at 4.5 µm. Its origin remains uncertain. |
| 28 and 30 December | XMM detected a very soft source nearby on the 28th. The second visit favors a lower rate. Continued emission is uncertain. |
| 20 March 2015 | The Hubble field is faint at the target in a green filter. A weak residual is displaced from the transient. |

For May 5 we also fit mixtures of the faint F547M and bright F555W scenes transferred to Pan-STARRS r. Subtracting the earlier r baseline gives a best fit of 15% of the modeled excess. Direct subtraction of r images gives 22%. No residual excess is also compatible. One of the three exposures is 4–5 µJy below the others in same-night differences. Omitting it raises those estimates to 43% and 52%. No single missing or discrepant pixel explains the difference. These fractions describe a model with different filters and uncertain emission lines. This measurement about 39 days later cannot decide the pre-recorded day 31 decline test.

The best working window for reaching the March bright state is **after February 27 and by March 25–27**. The bracket assumes a comparable spectrum and one event. A fainter precursor, missed maximum or several episodes could change it. The interval between telescopes is an observing gap. It measures neither the eruption date nor a delay between infrared and optical emission.

![The five Hubble filters and individual exposures across March 27](../../assets/ngc-4395-hsc-23257348-nova/f11.webp)

*Each upper panel shows a different band. The white cross marks the northern star. Only measurements in the same color can trace changes with time directly.*

The F555W images suggest a decline of about 6–8% over 66 minutes. The stellar profiles broadened in the last exposure. A second analysis predicting the star shape from hundreds of other stars found a 6.7% decline with 4.5% comparison scatter. I would leave this out of a claim about the eruption speed.

## Was the site still bright in August?

Yes, particularly at 4.5 µm. We built a new reference from 210 long detector exposures on 15 dates from 2015 to 2019. No February or March target pixels enter the August comparison. At the optical position the August excess is **+2.14 and +2.98 µJy** at 3.6 and 4.5 µm. With the same reference March gives +6.08 and +5.37 µJy. These differ from the earlier values because the earlier comparison used February alone.

![The August excess, controls and relative positions](../../assets/ngc-4395-hsc-23257348-nova/f12.webp)

*The reference excludes all three 2014 dates. In the right panel each star symbol combines the two bands with separate amplitudes. The close northern star is marked N.*

Omitting any one August exposure leaves 2.68–3.30 µJy at 4.5 µm. None of 106 nearby comparison positions reached the measured value. One of 15 later visits exceeded the August measurement at 3.6 µm. In this fit March leans toward the optical position, although it is sensitive to the choice of exposures and neighbors. August favors that position more consistently, although 8 of 106 simulated brightenings at the northern star gave at least this strong an August preference for the optical site. The patches overlap. Shifting the registration 0.05″ can reverse the longer-wavelength ranking. The observations do not establish a continuous decline, color evolution or a common source.

We also looked for an infrared peak within ten days of a bright Hubble visit at 323 optical positions, each with at least six paired Spitzer dates. Ten positions have a centered maximum in both bands on the same date that survives two registrations and a contrast cut, allowing any date. Three are close to the optical high. This source has the largest contrast of the ten. The screen was designed after identifying this event. Visits in a galaxy are shared, and the selected optical stars tend to vary in infrared too. These counts cannot determine an association probability.

### Could a repeating neighbor mimic the infrared event?

A slowly pulsating star has a problem. The region brightened in just 26.5 days between the February and March Spitzer visits. Assigning that change to the northern star in a fit with 16 source positions gives a 7.15 µJy rise at 4.5 µm. After subtracting a separate average for each camera orientation, the scatter over the next 15 visits in 2015–19 is only 0.64 µJy.

![How much later variation a sinusoid requires, and which periods Spitzer missed](../../assets/ngc-4395-hsc-23257348-nova/f13.webp)

For a sine wave in flux with a fixed period between 500 and 1,600 days, we chose the phase and amplitude that minimize the later root mean square variation while supplying the whole rise. The smallest variation we found was **13.29 µJy**. Repeating the optimization for a sinusoid in magnitude, which allows sharper peaks, still required 3.57 µJy or more in our search up to eight magnitudes peak to trough. These are checks on particular shapes. The measured scatter includes noise and the fit can mix nearby stars.

Short bursts can evade this argument. If one continuous bright interval extended from March through August and repeated identically, the later visits missed that whole interval for periods around **1,241–1,347 or 1,476–1,501 days**. A 1,280-day example fits through the gaps. With shorter bright intervals or different sources in March and August, many more possibilities remain.

Among 1,236 nearby optical peaks seen in both Hubble epochs, none rose by at least 3 µJy in both infrared bands over the same February to March interval. The optical selection misses red stars and the infrared measurements overlap. This comparison supports an unusual local event but cannot identify its source or give a chance-alignment probability.

## The X-ray clue

![The December 28 X-ray source compared with the other epochs and Hubble](../../assets/ngc-4395-hsc-23257348-nova/f14.webp)

*The cyan mark is the optical position. The center panel combines the 17 observations outside December 2014. The right panel shows how many stars fit inside the X-ray position uncertainty.*

The [4XMM catalog](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=IX/69/xmm4d13s) lists **4XMM J122545.5+333456**, 1.07″ away with a quoted error of 1.73″. The source was detected on [December 28](https://heasarc.gsfc.nasa.gov/FTP/xmm/data/rev0/0744010101/PPS/), **276 days after Hubble**. Four other cataloged optical sources are closer to the X-ray center. None showed a comparable optical brightening in the Hubble comparison. A source this soft appearing here is interesting, but the X-rays cannot resolve the two stars at issue.

At the registered optical site the exposure-corrected image analysis found **42 counts against 8.9 expected** at 0.2–0.5 keV. Across 17 other visits outside December 2014 the same measurement found 74 against 83.7 in 412.5 kiloseconds. There is no persistent excess of comparable strength. Of the X-ray imaging cameras, only pn covered this location during the December visits. It is a single-camera detection.

![Photon positions and time sequences for December 28 and 30](../../assets/ngc-4395-hsc-23257348-nova/f15.webp)

*Counting directly in the event lists gives 24 and 18 soft counts in the two halves of December 28. The corresponding background estimates are 5.1 and 6.3. This full-exposure test uses a different local background from the pipeline image analysis above.*

The counts span 13 physical detector pixels. The signal survives standard quality filtering and is concentrated below 0.35 keV. The [December 30](https://heasarc.gsfc.nasa.gov/FTP/xmm/data/rev0/0744010201/PPS/) exposure has heavy particle background. The cleaned image retains only about 8.9 kiloseconds, with six counts on a background of about three. A separate reduction gives a 95% interval of 0.05–1.15 for the later to earlier rate ratio. We cannot establish that the X-ray source switched off within two days.

### Was the March source still bright in ultraviolet light during the X-rays?

XMM-Newton’s Optical Monitor took 33 ultraviolet images on each December visit. Those exposures include 36 of 42 soft X-ray counts on December 28 and 36 of 43 on December 30 in the 10″ aperture, including background. At the optical transient’s position the average UVW1 changes relative to December 2018 were **+0.00 and +0.30 µJy**, with local scatter of 0.55 and 0.57 µJy. A shallower 2002 reference gives a similar result. Moving the measurement to the northern star hardly changes it.

A smooth spectrum through the March Hubble ultraviolet measurements predicts an extra 3.74 µJy if that bright state persisted. We inserted sources this bright at 386 nearby positions on each date and repeated the image alignment and measurement. Every trial gave more light than we observed at the transient. This weighs against sustained March-like emission, assuming a quiet reference and that spectral shape. A very hot white dwarf could easily escape this test. At 4 Mpc the 522,000 K blackbody model considered below would give just 0.00048 µJy in UVW1 before extinction.

![Ultraviolet changes and soft X-ray counts in December 2014](../../assets/ngc-4395-hsc-23257348-nova/f28.webp)

The blue points show individual ultraviolet measurements with local scatter. Each red tick marks a soft X-ray count in that exposure. The circles mark the Hubble position. The first five exposures of both visits (shaded) look brighter than the rest. We noticed the pattern after examining the data. Allowing every comparison position to choose its own strongest common split, 5 of 253 similar backgrounds showed at least as large a change. Accounting for image shifts, background and other exposure conditions raised that count to 65 of 253. The ultraviolet measurements do not convincingly track the X-rays. We cannot claim a repeated pulse or identify the X-ray source from these images.

We repeated the measurement using the original detector counts, before the ultraviolet images were projected onto the sky. **The strongest apparent drop occurs at different times in the two visits.** The strongest early-to-late contrast on December 28 comes after exposure nine. At the same split on December 30 the contrast is just 0.36 times its estimated error. The combined data favor a split after exposure five. Giving each comparison position the same choice of timing produces a change at least this strong at 15 of 435 locations. A simple aperture raises the count to 57.

The soft X-rays on December 28 continued after either apparent ultraviolet change. During ultraviolet exposures six through 33, the 18 X-ray detector pixels centered within 10″ of the site recorded **27 single-pixel events against 6.5 expected** from the surroundings. Excluding the brightest central pixel still leaves 21 against 6.1. Splitting at exposure nine instead gives fitted X-ray rates of 1.91 counts per live kilosecond on each side. We lack a common change that would tie the two signals together.

### What changed over two days?

![Full-exposure X-ray comparison, central detector pixel in other fields, and aperture sensitivity](../../assets/ngc-4395-hsc-23257348-nova/f16.webp)

*We used the full detector exposure in both visits, splitting the background by particle rate. The gray bars show the same physical pixel when XMM was pointed at other fields. The different estimates at left share the same events.*

In a three-by-three patch around the source on December 30, the central detector pixel held six events from 247 to 283 eV. The other eight pixels had 21 events between 201 and 500 eV, none in that narrow interval. Reassigning the energies within four particle-background groups while preserving the number in the center gives a span of 36 eV or less in one of 8,400 assignments. This test was chosen after observing the energy concentration. Among the ten assignments also putting at least five central events in one original energy bin, one is that narrow. Thus the span adds limited independent evidence once the original selection is taken into account. This test cannot establish a detector artifact or a physical shutdown.

The full event lists give **36.4 and 33.8 kiloseconds** of live time. At the fixed optical position, fitting the point response, two nearby sources and separate backgrounds in five energy bands gives 1.83 and 0.83 source counts per live kilosecond. The second rate is **46% of the first**. A common spectrum fitted to both visits gives 45%. Of 5,000 simulated pairs with a constant source, 107 differ this much or more by the likelihood statistic. Selection matters. Among 415 of these pairs with a first fitted rate at least as high as observed, 25 decline this much. Removing the lowest energies or keeping only quieter times weakens the evidence for a change.

**One detector pixel makes the second visit hard to interpret.** All six soft events on December 30 fall between 247 and 283 eV. Five land in the 251–300 eV bin. The 36 eV span is unusual even for a soft source. We noticed it after inspecting the data, so it is a warning about the model rather than a way to identify a detector effect. In six other visits in the same detector mode and filter within 30 days of December 29, this pixel had one event in that band over 116.9 kiloseconds. It recorded no soft events during the [December 29](https://heasarc.gsfc.nasa.gov/FTP/xmm/data/rev0/0740920201/PPS/) and [December 31](https://heasarc.gsfc.nasa.gov/FTP/xmm/data/rev0/0740920301/PPS/) pointings at NGC 4593. That makes a persistent detector defect unlikely. Excluding the pixel still favors a decline, but the evidence for remaining emission is weak. When we also exclude the lowest energies and the noisiest times, the best fit gives zero on December 30. The second excess also weakens in larger sky apertures. We have a hint of a change in the soft band, with no secure time of turnoff.

### Can the X-rays identify the star?

Fitting the December 28 soft photons on the original detector grid puts the best position 0.11″ east and 0.19″ south of the March event, **0.22″ away**. This separation is much smaller than the positional uncertainty. In 2,000 simulated sources placed at the event, 68% of the recovered positions fell within 1.57″. This accounts for photon statistics under the adopted response and background model. Omitting one influential pixel or changing the energy selection moves the fit by more than 1″. When we instead simulated the source at the northern neighbor, 47% of trials preferred the event position to the true one.

![XMM detector pixels and Hubble stars with simulated source position contours](../../assets/ngc-4395-hsc-23257348-nova/f17.webp)

*The contours enclose the conditional 68% and 95% regions for one X-ray source, without uncertainty in the absolute sky alignment. The right panel compares March 2014 with 2004. Spatial filtering produces the dark ring.*

The Hubble comparison helps distinguish the candidates. We searched the entire conditional 95% region after matching image profiles, including locations without a catalog entry. The largest green and red increases both fall at the event. The fitted F555W increase is 4.00 µJy there. Outside 0.25″ the largest positive response in that band is only 0.07 µJy. A smaller F814W residual at a northwestern star depends on the calibration. This comparison singles out the March optical event. An unrelated X-ray source appearing later remains possible because there is no simultaneous December Hubble image.

The timing has a close precedent. [Henze and colleagues](https://arxiv.org/pdf/1312.1241#page=37) measured very soft emission from M31N 2008-05a around day 262. The nine-month separation here is measured from one bright visit, and we have no intervening X-ray coverage to date a turn-on. Sparse photons, nearby sources and uncertain absorption make a precise temperature or total luminosity unreliable.

### Could a white dwarf produce these photons?

We tested spectra against the detector counts using the single-pixel response and the effective collecting area from a nearby source in the same exposure. We used a 12″ aperture to match the latter, so the counts differ from the 10″ measurement above. At 4 Mpc and a [foreground column assumed in earlier NGC 4395 work](https://iopscience.iop.org/article/10.1088/0004-637X/702/2/1679) of 1.6 × 10²⁰ cm⁻², one acceptable example is a 45 eV blackbody at about 522,000 K and 7.4 × 10³⁷ erg/s. It predicts 42.5 counts from 0.2 to 0.5 keV and 1.3 at higher energies through 4.5 keV. The background-subtracted data give 40.8 and 1.8. The implied emitting radius is about 11,900 km.

![An example white dwarf spectrum and the effect of gas absorption](../../assets/ngc-4395-hsc-23257348-nova/f18.webp)

*The data favor a very soft spectrum. A conventional hard power law with photon index 1.7 fits poorly. Much steeper spectra can fit as well as the blackbody. On the right, thick segments mark temperatures within 3.84 of the minimum fit statistic at each assumed column. The dashed line marks an illustrative luminosity of 2 × 10³⁸ erg/s.*

More intervening gas would absorb more of the lowest-energy photons. At a column of 10²¹ cm⁻² the simple blackbody struggles to match the counts below that illustrative luminosity. The tension weakens when we drop the lowest energy bin. Neither the true column nor the emitting spectrum is known. This establishes physical plausibility under modest absorption. It does not identify the optical counterpart.

The [WHISP map of NGC 4395](https://www.astro.rug.nl/~whisp/Database/OverviewCatalog/ListByName/U7524/u7524.html) shows roughly 10²¹ neutral hydrogen atoms per cm² through the host at this position. This estimate comes from the map color scale, averaged over hundreds of parsecs. Gas behind a star cannot absorb its light. A quarter of this column in front is compatible with the illustrative luminosity cap. For half the column, the penalty in twice negative log likelihood is 5.48 and falls to 0.75 without the lowest bin. We do not know how deep in the galaxy the source lies.

### Can the spectrum and luminosity describe the same white dwarf?

We repeated the fit with [the postNova model atmospheres distributed by HEASARC](https://github.com/HEASARC/xspec_localmodels/tree/master/sss_atm_postNova). Each model specifies a surface gravity. At an assumed distance the measured brightness also fixes a photospheric radius. Together these must give a plausible stellar mass. Several close spectral matches failed this check.

At 4 Mpc and the foreground column above, one viable example has a temperature of 500,000 K and log g of 8.014 in cgs units. An emitting radius of 11,057 km then implies 0.95 solar masses and a luminosity of 5.44 × 10³⁷ erg/s. The model gives a Poisson deviance of 8.35 across nine energy bins. Of 8,000 simulations generated from that example and refit for normalization and background, 42.5% gave at least that much discrepancy.

![X-ray counts predicted by a post-nova atmosphere and sensitivity to foreground gas](../../assets/ngc-4395-hsc-23257348-nova/f19.webp)

*The temperature is at the cool boundary of this grid. Keeping the shape, column and distance fixed, counting noise alone allows a mass of roughly 0.65–1.31 solar masses at a change in deviance of 3.84. Raising the column to 6.6 × 10²⁰ cm⁻² costs 6.76 in deviance after searching this grid with physical mass and radius limits. Dropping just the lowest energy bin reduces that penalty to 0.81. The fit establishes physical plausibility. It cannot identify which star produced the December X-rays.*

## Why a nova leads, and where the model struggles

![Testing a steady single temperature and comparing observed novae](../../assets/ngc-4395-hsc-23257348-nova/f20.webp)

*Hubble measured total light and Spitzer measured a change relative to February. The points were taken at different times. On the right, each dot represents a measurement. One nova may contribute several.*

At the [Cepheid distance of 4.0 Mpc](https://arxiv.org/abs/astro-ph/0401558) the green absolute magnitude is roughly −5.9. We compared the ultraviolet and optical brightness to the [M87 Hubble sample of 94 novae](https://arxiv.org/abs/2308.15599). Twenty novae passed within 0.35 mag in both bands under the baseline assumptions. F606W was interpolated from the two surrounding bands. Emission lines or stronger extinction can change the comparison. Similar points occur on both sides of maximum, so the match cannot date the eruption.

A single hot surface fitted to the March 27 measurements predicts only about 0.8–1.1 µJy at 3.6 µm and 0.5–0.7 at 4.5 µm across a broad extinction range. Even the smaller image-based infrared changes exceed this. Radiation from ionized ejecta is one plausible contributor in a [nova](https://arxiv.org/abs/1410.7888). Rapid evolution between visits, lines, dust or a second variable could also matter. Inferring dust formation from these measurements alone would be premature.

The main alternative is that the infrared or X-ray transient belongs to another star. A foreground accreting binary is possible, although a typical dwarf nova near maximum at this apparent brightness would be unusually far above the Galactic plane. A normal background Type Ia supernova fits the five colors poorly. An interacting supernova can come closer. The nova interpretation depends on membership in NGC 4395 and lacks a diagnostic spectrum.

### Does Hubble alone suggest glowing gas?

Hubble measured **5.42 µJy at 336 nm**. We used the neighboring filters at 275 and 438 nm to predict how much light could come from a steady mixture of hot and cool surfaces, each behind its own dust screen. For every blackbody on our grid from 2,000 to two million K and up to six magnitudes of visual extinction, the middle flux is at most 0.639 times the ultraviolet flux plus 0.521 times the blue flux, with the coefficients rounded here. Adding any number of these spectra preserves the inequality. The resulting ceiling is **4.35 µJy** for the adopted extinction law. Even taking the faintest of three independently remeasured middle exposures and the brightest of each neighboring band leaves a gap of 0.85 µJy.

Hydrogen can emit extra light just short of the Balmer edge at 365 nm as electrons recombine with protons. Lines and stellar atmospheres can also change the colors. Hubble took the exposures in sequence, leaving a 52-minute gap between the last 336 nm and first blue exposure. For a monotonically fading thermal source, at the nominal fluxes the blue light would need to fall by at least a third in the 67 minutes between the middle 336 nm and first blue exposure midpoints. Allowing each flux to shift by 5% lowers that requirement to a fifth. We did not see such a step. A model with a sudden one-third drop in every band can reproduce all 15 exposures within 8.4%. No common step in the tested grid fits all 15 within 5%.

How unusual is the ultraviolet color? We used the [LEGUS catalog](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=J/ApJS/235/23/catlegus), a separate reduction of the same images. We subtracted a weighted mean of the 275 and 438 nm Vega magnitudes (weights 0.55 and 0.45) from the 336 nm magnitude. The transient gives −0.796 mag. Of 349 other sources within 130″ matching the outer color to within 0.35 mag and with errors up to 0.10 mag per band, none had so much relative 336 nm light. Relaxing the error cut to 0.15 mag gives four of 852. These comparisons describe the field and depend on the cuts.

Real stellar spectra complicate the interpretation. Among 131 [Pickles templates](https://ssb.stsci.edu/trds/grid/pickles/dat_uvk/), an O5 dwarf spectrum with 0.7 mag of added visual extinction and Rᵥ = 3.1 matches the three bluest fluxes to within 1.6%. Its intrinsic ultraviolet slope is unusual for the sample. Three comparison spectra from [CALSPEC](https://ssb.stsci.edu/trds/calspec/) miss by at least 12%. The O5 template predicts only 2.37 of the observed 8.10 µJy at 814 nm. At up to three magnitudes of additional visual extinction no single template fits all five bands within 13%.

The earlier Hubble images tell us which light had to change. We placed 0.30 µJy artificial stars at 315 positions in each of three June 2004 ACS images and a separate reduction of one red exposure. In 0.13″ apertures, none came out as faint as the transient position, even in the tests allowing a 0.040″ displacement. These tests reuse pixels and omit additional photon noise. We took 0.30 µJy as an illustrative allowance for steady light per historical band. For 97 screened stellar templates with additional visual extinction up to 18 mag, the excess above our thermal bound is at most 0.2923 times their 2004 F435W flux. A nonnegative mixture obeys the same bound. That permits at most 0.088 of the observed 1.074 µJy excess, or 8.2%. Under these assumptions most of the unusual ultraviolet color belongs to the changing light. A steady red companion can likewise fill only 0.33 of the 5.73 µJy red shortfall in the lightly reddened example.

A changing source can do better. With 3.4 magnitudes of added visual extinction and Rᵥ = 5.5 the O5 template itself fits all five filters to within 7.65%. At 4 Mpc its inferred power before the added extinction is 3.73 × 10³⁹ erg/s over 0.2–2.4 µm alone. The fit scales an unusual spectrum freely. It identifies neither a particular stellar type nor the mechanism that changed the light. The March 25 infrared assignment remains open.

If hydrogen supplies the extra light, we can ask how much infrared radiation should accompany it. We fit only the five Hubble measurements, allowing each to move by 5%, with at most 0.1 magnitude of visual extinction and the illustrative steady ionization budget of 2 × 10³⁸ erg/s discussed below. The gas alone can supply 0.55–2.43 µJy at 3.6 µm and 0.96–3.29 µJy at 4.5 µm, with each range calculated separately. These estimates describe March 27. They cannot tell us what fraction of the infrared rise came from this source when Spitzer observed it nearly two days earlier.

### Would the optical transient itself have been bright in the infrared?

The red Hubble measurement matters as much as the ultraviolet excess here. We fitted the changing light as a mixture of blackbodies and hydrogen emission, allowing steady stars up to the historical limits above. To match the bright 814 nm point without overproducing green light, the fit can use a cool component that radiates strongly in the infrared. At 5% tolerance in each Hubble band and visual extinction up to 0.1 mag for the changing light, the smallest **sum of the 3.6 and 4.5 µm flux densities is 7.30 µJy**. Both continuum and hydrogen count. Allowing 10% gives 4.93 µJy.

This describes March 27. If those components were new and equally bright on March 25, the 5% result would require more than half of the roughly 13 µJy summed rise. Assigning 35% of both bands to the northern neighbor still works in the field calibration with the northwest star free to vary. At 10% tolerance even an equal split works. Changes over the two days, extra red lines or a different spectrum can undo the inference.

Hydrogen also predicts a bright red line at 656 nm, Hα. From Hubble alone the same 5% models give at least 6.87 µJy of variable light in the Pan-STARRS r band, including the line. The May 5 direct image differences give 1.06 µJy with 1.14 µJy local scatter, or 2.63 with 1.44 µJy scatter if the most discrepant exposure is omitted at every position. This favors fading under the gas interpretation. We have no March r measurement or spectrum. The April comparison remains independent.

We also let the spectrum change completely within this family of thermal and hydrogen models. At the same 5% tolerance and with the earlier allowance for steady stars, the variable light in March would give at least 5.97 µJy in F606W. None of the 1,118 component spectra gives more than 1.146 times as much flux density in F606W as in r. Any positive mixture inherits that bound. Even with a change of color, keeping all the March F606W light would then require at least 5.21 µJy in r on May 5. Keeping 63.1% would require at least 3.29 µJy.

We compared those predictions with direct differences of Pan-STARRS images, assuming the source was absent in the earlier reference. Among 2,208 nearby comparison positions, zero gave a residual as negative as the one required for full retention. For 63.1% retention, 102 did. After omitting the most discrepant frame at every position, those counts rose to 82 and 691. The positions overlap, and a strong emission line outside r could invalidate the bound. Some fading by May 5 looks more likely than a sustained high state. The size of the decline remains uncertain.

We found two more usable Pan-STARRS r exposures from February 21, 2010. With the same 2,038 comparison positions, May 5 minus February 2010 gives +1.195 µJy with 1.251 µJy local scatter. May 5 minus April 2013 gives +1.100 with 1.073 scatter. Combining both reference years gives +1.135 with 1.043 scatter. The choice of year makes little difference. All three estimates depend on the same May frames.

F606W is a model prediction at both epochs. A change in emission from doubly ionized oxygen near 500 nm could hide a high state in r. Allowing only this extra doublet, with the adopted line profile, retaining all the March F606W light at an illustrative May r ceiling of 3.235 µJy requires at least a fourfold increase in doublet flux. Alternatively we can hold all three measured optical bands fixed while the predicted F606W drops. At that ceiling the models then require at least 88 µJy summed over the two short Spitzer bands in May. Increasing the r allowance by just 1 µJy lowers the requirement to 18 µJy. These are conditional predictions. We lack both a spectrum and simultaneous infrared photometry.

The same ion also emits near 436 nm. Freeing the blue and green excited-level populations separately lowers the required increase in the green pair to a factor of 2.39 at 5% March tolerance. The spectrum achieving this minimum greatly exceeds the March 25 infrared differences. Treating those differences as approximate ceilings two days later would raise the requirement to 5.59. A changing infrared source or a luminous reference can invalidate those ceilings.

Could the gas brighten simply because it expanded and collisions stopped interrupting the emission? In a five-level calculation with fixed ion count and extinction, optically thin lines, thermal electrons and density falling as age to the power −3, the change per oxygen ion stays below a 1% increase for any starting density on the tested temperature grid. We allowed cooling or constant temperatures from 5,000 to 25,000 K and initial ages of 10, 28 or 60 days. Under the nominal assumptions, at most 71% of the March F606W proxy survives the May r test. Reheating can change this conclusion. One oxygen-rich model satisfies the March photometry, the first infrared ceilings and the May r benchmark while keeping synthetic F606W constant. It predicts 12.1 µJy in F438W in May versus 4.52 µJy modeled in March. We have no spectrum confirming the lines or a May measurement in that blue filter. This comparison favors fading under simple expansion and leaves room for changing excitation or ionization.

### Could rapid cooling imitate the ultraviolet excess?

**Yes, if the temperature changed quickly while Hubble was between filters.** We constructed two examples without emission lines. Each matches both March 25 infrared changes assigned to the transient and comes within 5% of all 15 March 27 Hubble exposures, using both the original and field-corrected measurements. One assigns all the infrared change near the pair to the transient, the other assigns 35% to the northern neighbor.

Each example adds three thermal components. The hottest starts cooling 30 minutes into the 52-minute gap. In the split example its temperature falls from about 9,080 to 8,180 K in just 22 minutes before Hubble starts measuring blue light, then continues falling more slowly. Its modeled blue light and the two cooler components together fall from 7.62 to 5.20 µJy during that interval. **We did not observe this drop.** The timing, cooling law and emitting areas were chosen after seeing the data. These fits assume the same initial emission on both dates and do not explain how the cooling would occur.

**Could expansion alone cool it that quickly?** Suppose the emitting material had already been moving at constant speed on March 25. We let each patch grow in area as the square of its radius and cool as fast as an expanding ideal monatomic gas, with temperature falling as the inverse square of radius. In the 67 minutes between the middle 336 nm and first blue exposures, a surface already expanding for 42 hours can grow only about 2.6% in radius. Even combining surfaces at different temperatures and allowing the historical stars, we get at most 4.76 µJy in that middle exposure, which requires at least 5.22 µJy. This allows 5% shifts in every band and uses the same extinction law as above. At 10% the discrepancy can disappear. Rapid radiative losses, a change in the visible surface or a later launch could evade the calculation.

We also asked whether the cooler surfaces could stay bright if the hot one heated them. Keeping the two original hot light curves and letting the other surfaces respond immediately after light reached them gives upper bounds of about 5.82 and 5.31 µJy in the final red exposure. The minimum needed to match both calibrations within 5% is about 7.96 µJy. Refitting the temperatures and areas changes the conclusion. With all the infrared change at the optical event, a model in which two layers absorb and reradiate the hot light fits all 15 exposures within 4.8%. It assumes immediate transfer of heat to the visible face of each layer and still requires a rapid change in the hot source. The fit neither establishes that geometry nor identifies the infrared star.

The gas interpretation has its own timing constraint. Suppose a central flash ended by the March 25 Spitzer visit. We allowed for light-travel delays and passive recombination in hydrogen ejected over the preceding weeks. For an illustrative outer speed of 1,500 km/s and age of 28 days on March 27, the upper bound for gas at fixed temperature is **about 0.039 µJy** at 336 nm. Allowing temperature changes on the grid raises that bound to about 0.20 µJy. A steady thermal continuum needs at least 0.495 µJy of additional light there at 5% tolerance, allowing the historical blends. In this example hydrogen would need fresh ionization after Spitzer. A larger emitting region, other spectra or 10% photometric shifts can remove the discrepancy. No observation in the gap identifies the infrared star.

### Could ionized gas supply all the March infrared light?

![A hydrogen spectrum normalized to Spitzer and compared with Hubble, and the power needed to maintain it](../../assets/ngc-4395-hsc-23257348-nova/f21.webp)

*The example uses 10,000 K hydrogen with 10⁸ electrons per cm³ and 0.05 mag of visual extinction. Its predicted F336W flux is 9.20 µJy versus 5.42 measured almost two days later. A smaller infrared extraction or changing emission could explain that difference.*

We tested a cloud of pure hydrogen in which Lyman photons are reabsorbed locally and longer wavelength lines escape. We used [Case B recombination data](https://doi.org/10.1093/mnras/272.1.41) and included line and continuum radiation. At 4 Mpc, assigning the entire sum of the two measured infrared changes to this cloud requires at least 1.80 × 10⁴⁹ recombinations per second in our grid. Maintaining this by steady photoionization of ground-state hydrogen costs at least **3.9 × 10³⁸ erg/s**, even if all photons are absorbed at the ionization threshold. The smaller independent extraction lowers this estimate to 2.9 × 10³⁸ erg/s.

This strains a steady source at the illustrative 2 × 10³⁸ erg/s scale. The March luminosity is unknown. Brief heating followed by recombination, shock power, a wind, dust, or another infrared variable could change this comparison. The December observation cannot establish the March energy supply.

### How does this compare with confirmed novae?

We remeasured the eight Andromeda novae imaged with IRAC in [Shafter et al. 2011](https://arxiv.org/pdf/1011.5988#page=29). Three showed large positive changes in all four bands relative to pre-eruption images. At 116–203 days their ratios of 3.6 to 4.5 µm excess were 0.59–0.70. The August ratio here is 0.72. Perturbing this ratio by nearby field residuals gives a broad central range of 0.43–1.08 for positive pairs. The resemblance alone is weak evidence. Scaling from 0.78 to 4 Mpc, those three would have been 4–11 times brighter than our August site at 4.5 µm.

![Three Andromeda comparisons, a four-band color reversal and infrared emission on day 502](../../assets/ngc-4395-hsc-23257348-nova/f22.webp)

*Top, the NGC 4395 clock starts at the March high. Actual eruption dates are uncertain. Middle, in a separate search of 42 earlier [Andromeda catalog positions](https://ashafter.sdsu.edu/m31_nova_table.html), the [optically confirmed nova M31N 2005-01a](https://iopscience.iop.org/article/10.1088/0004-637X/734/1/12) faded at the two shorter wavelengths while brightening at the two longer ones. With 2007 as reference its 8 to 4.5 µm ratio rose from 0.54 to 1.91. Bottom, a pointing at another nova caught M31N 2006-09c again on day 502. Detector profile fits recover 93 and 299 µJy there at 4.5 and 8 µm. [Henze et al., Table 5](https://www.aanda.org/articles/aa/pdf/2011/09/aa15887-10.pdf#page=13) report supersoft X-rays through day 487. The two X-ray visits bracketing the infrared observation yielded upper limits.*

These cases show that infrared emission can persist or shift toward longer wavelengths in genuine novae. Spitzer did not measure 5.8 or 8 µm here in 2014. Neither the comparison nor the two available bands uniquely identify the emitter.

### What could keep the infrared site bright for 129 days?

If the August light came from the March event, a brief pulse followed solely by passive recombination in ordinary nova ejecta looks implausible. The same grid of pure hydrogen spectra needs at least 7.0 × 10⁴⁸ recombinations per second in August. We assume constant temperature, nonincreasing density and negligible light-travel delays within the gas.

For elapsed time t and current density n, the ionized fraction is at most 1/(1 + αnt), where α is the recombination coefficient. The rate per hydrogen nucleus is at most αn/(1 + αnt)². Its maximum over density is 1/(4t). At 129 days this gives a required hydrogen mass of at least **0.26 solar masses**. Even the weaker assumption of a nonincreasing rate with no replenishment gives 0.066 solar masses. Radio estimates for nova ejecta are typically 0.00001–0.001 solar masses, with substantial systematic uncertainty ([Chomiuk, Metzger & Shen 2021, §2.3.4](https://arxiv.org/pdf/2011.08751#page=20)). A much larger pre-existing cloud, changing conditions or fresh ionization requires a different calculation.

![Conditional hydrogen and gray dust tests for the August measurements](../../assets/ngc-4395-hsc-23257348-nova/f23.webp)

*Left, the minimum passive hydrogen mass for the measured August excess at 4 Mpc. Right, the equilibrium temperature of gray grains illuminated by an illustrative flash of 2 × 10³⁸ erg/s.*

A thermal continuum fitted to the two August excesses gives 830 K for a blackbody. A light echo delayed 129 days would have to come from at least 11,168 astronomical units away, where a gray grain heated by that flash reaches only 40 K. An ongoing energy source heating nearby material, shocks, other lines and a second variable remain possible. A continuum fit to two points cannot establish dust.

### Could the white dwarf keep the gas ionized or the grains hot?

If the December atmosphere also described the source in August, it could supply at most 3.93 × 10⁴⁷ ionizing photons per second. This assigns all the luminosity outside the tabulated 70–1400 eV spectrum to photons at 13.6 eV. The hydrogen model requires 17.9 times as many, assuming one ionization per photon. Even granting each of 756 postNova spectra a 1.4 solar mass star regardless of the X-ray fit leaves at least a factor of 6.1 at 4 Mpc. Secondary ionizations would weaken this argument. The illustrative December fit also falls short in total energy by a factor of 2.8.

A thermal continuum explaining August alone requires only 7.5–9.6% of the example luminosity. But if the dust left the star after February 27, it was at most 26 days old on March 25. By August 1 freely coasting grains would be at least 155/26 times farther from the star. In a constant or fading radiation field their equilibrium temperature falls as distance to the power −2/(4 + β), for emission efficiency proportional to frequency to the power β.

![How much August emission unchanged grains could supply](../../assets/ngc-4395-hsc-23257348-nova/f24.webp)

*For fixed optically thin grains with β from 0 to 2, the August 4.5 µm flux cannot exceed 0.256 times the March 3.6 µm flux, even at arbitrarily high initial temperature. This bound follows by maximizing the ratio through both bandpasses and persists for mixtures with positive weights. At the measured March brightness that gives 1.56 µJy, or 0.71 µJy for temperatures up to 2,000 K. August gives 2.98 µJy. This test does not use the December detection.*

If the same event supplied both infrared measurements, additional emitting area, more intense heating, older material or contributions from lines merit investigation. A changing blend could also give the apparent evolution. Nothing in the two infrared epochs fixes a launch date.

### Can initially opaque dust evade the cooling limit?

**Yes. An initially opaque patch can radiate from more of its mass as it expands.** We tested this by assigning both infrared rises to the Hubble transient. We interpolated the five Hubble measurements over a 9,142 K reference spectrum after accounting for the model dust emission. This assumes the illuminating source barely changed over the 42–47 hours between the March observations. We used a 50,000 K spectrum of unknown power in August. No December X-ray constraint entered the fit.

For example, take material ejected 26 days before March 25, coasting at 673 km/s in patches covering 13% of the sky seen from the star. The observer sees the central source through a gap. For absorption proportional to frequency up to a plateau at 0.5 µm, we balanced irradiation, thermal emission and exchange between layers, including radiation from patches across the cavity. In a 64-layer calculation the radius increases from 10.1 to 60.3 AU. The 4.5 µm optical depth falls from 3.49 to 0.098 as the same mass spreads over a larger area. Central power falls from 1.20 × 10³⁸ to 5.91 × 10³⁷ erg/s. The latter happens to be near the illustrative December value. Three other infrared reductions give 0.81–1.10 × 10³⁸ erg/s in August.

![Computed temperature through an expanding patch and luminosity ratio versus shell age](../../assets/ngc-4395-hsc-23257348-nova/f25.webp)

*The curves on the right use the same observations with four different infrared measurements. The connecting lines interpolate between tested ages.*

**The launch date matters.** Across the four reductions the August-to-March power ratio is 0.49–0.91 for a shell 26 days old at the March visit. At 15 days it is 1.03–1.94 and at ten days it is 2.00–3.78. An eruption very late in March would strain this particular fading-source model if the eruption dates the ejection. Even at 26 days the hottest layer in the example reaches 1,812 K. Under constant March illumination the full column would have cooled below an illustrative 2,000 K limit only about five days before the first measurement. Rapid grain formation is an assumption.

Solving for equal March and August power places the corresponding launch on March 1, 3, 6 or 10 across the four infrared extractions. Earlier launch permits fading on this solution branch. Changing the opacity slope from 1 to 1.5 permits fading even in a ten-day example. In the twenty M87 comparisons below, just two objects have both optical and ultraviolet rises bracketed within 17 days of the matched observation using the first detection above half the matched flux and a preceding deeper upper limit. The rise of the optical light need not coincide with ejection. We retained every comparison for the April test.

**What if grains keep growing?** We tested an alternative in which condensation begins three quarters of the way from ejection to the March Spitzer visit. We kept the number of grains fixed and let their radii grow in proportion to the remaining gas density at fixed collision speed. Half the available material has condensed by that visit. In the 26-day example, the dust mass grows by a factor of 1.95 by August. The hottest layer reaches about 1,765 K along the sampled temperature history. The August-to-March power ratios across the four extractions now span 0.64–1.06. Two are close to unity. Continuing condensation can therefore change the inferred sign of the luminosity change.

For the late reference, the inferred equal-power launch shifts from around March 10 to March 6. These dates illustrate the sensitivity to the assumed dust history. The fixed-mass example reaches 1,811 K at its boundary, so it would fail a strict 1,800 K survival requirement. We have no measurement of the onset of condensation or the amount of material available.

A small reassignment of March light between the two closest sources also reverses the inferred trend. We allowed the northwest source to vary, assigned the August excess to the Hubble transient and assigned the same fraction of the March excess to the northern neighbor in both channels. With the field response and a 26-day-old shell of fixed mass, raising the northern share from 35% to 40% raises the inferred August-to-March power ratio from 0.938 to 1.041. The effective location of the two-source excess moves by only 0.013″. The weighted image fit cost increases by 0.007 on this grid, with no calibrated significance. The alternative instrumental response favors a 30% share and a ratio of 1.113. The energy budget cannot securely identify the star or date the ejection.

These are four fitted shell parameters for four infrared measurements. The apparent timing constraint is sensitive to dust properties, source evolution during the observing gap and which star supplied the March light. This example demonstrates feasibility. The earlier optically thin bound still applies to transparent grains.

## A test fixed before looking at the April images

For each of the 20 matching M87 novae we chose its closest two-band match. Seventeen had optical data 31 ± 3.5 days later. Fourteen had faded by over 0.5 mag or had limits requiring that decline. The median drop among 15 detections was 0.93 mag. A half-magnitude decline means losing about 37% of the light. The 2014 Isaac Newton Telescope images from April 27 and May 4 could test this prediction. We have no photometry from those images yet. Compare individual images against the March and faint scenes using local stars and artificial-source recovery. A sustained high state would motivate slower novae or other eruptions. The V and I filters differ from F606W.

![M87 comparison with error bars, and how a hydrogen line can change the measured decline](../../assets/ngc-4395-hsc-23257348-nova/f26.webp)

The threshold is a useful benchmark with two limitations. Only five of the 15 detections clear it by more than twice their quoted combined error. Also, Hubble F606W admits the red hydrogen line Hα, while the expected INT filters transmit little of it. As an illustration, a line with the flux of 500 Å of the surrounding continuum that disappears between visits would make a 0.50 mag F606W decline look like 0.29 in V and 0.28 in I. If that line instead appears, the declines become 0.71 and 0.72. The two filters can agree closely while both differ from F606W. No line strength is measured here. The test requires separate V and I fluxes, with the color assumption stated.

A rehearsal with Hubble images shows why the faint reference matters. We left 63.1% of the March light in a simulated image. At 1.3″ added blur the point-source fit recovered 69.3% against the 2015 F547M reference, 62.2% against 2004 F555W and 60.8% against 2004 F814W in the red. An independent aperture measurement with the 2004 F555W reference gave 61.5–62.1%. The sign of the 2015 bias depends on the extraction. Letting both neighbors vary in the fit increased the estimated noise by a factor of 3.6. We will report the blended change against both V references, then test the effect of the neighbors. No INT pixels entered this simulation. The half-magnitude prediction stands.

![Simulated fluxes with different amounts of fading and the atmospheric monitor records during the 14 INT exposures](../../assets/ngc-4395-hsc-23257348-nova/f29.webp)

A stronger version of the filter problem appears in the hydrogen models. Take the illustrative V and I fluxes of 3.31 and 5.18 µJy. Starting from one spectrum that fits March, three later spectra give **exactly those same two readings**, yet their F606W declines are 0, 0.50 and 0.75 mag. The case with no decline requires strong hydrogen emission and uses 85% of the available gas volume in this example. Each spectrum satisfies the ionizing photon budget separately. We have no evidence for a specific evolution between them.

A simultaneous r measurement could distinguish these examples. They predict 9.48, 5.53 and 4.12 µJy in r respectively. The Pan-STARRS r exposures came 1.33 days after the May 4 V sequence, leaving room for rapid changes. They were too late to settle April 27.

Two atmospheric monitors recorded better conditions in V on [May 4](https://www.not.iac.es/weather/dimm_index.php?day=03&month=05&year=2014&submit=Raw+Data) than on [April 27](https://www.not.iac.es/weather/dimm_index.php?day=27&month=04&year=2014&submit=Raw+Data). Their respective means were 0.79″ and 1.01″ in May, versus 1.41″ and 1.56″ in April. The telescope guide loop started unlocked for five of the six May exposures. Check the actual stellar images before combining them. If the source is still bright enough, fitting the position of the light left after subtracting the faint Hubble scene could help tell whether the optical transient or its neighbor supplied that light in May. This would still leave the origin of the March infrared rise open.

The optical detection already appears in [LEGUS](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/235/23/catlegus) and the X-ray detection appears in 4XMM. The possible connection between the optical, infrared and X-ray transients is the scientific lead. We have not established priority or a secure classification. This is a separate object from the fading source in NGC 253.

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST/LEGUS, Pan-STARRS, Spitzer, CFHT and XMM-Newton teams. MAST HST 9774, 13364 visit 50 and 13773. IRSA Spitzer IRAC at the listed position on 2014-02-27, 03-25 and 08-01 with 2015–19 references. HEASARC XMM-Newton 0744010101 and comparison dates. See the report for calibration and comparison samples.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/ngc-4395-hsc-23257348-nova) for the summary and all attachments.
