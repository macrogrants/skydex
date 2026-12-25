# A March 2014 nova candidate in NGC 4395

**HSC 23257348 · Preliminary research note · not peer reviewed · 24 December 2026**

My best interpretation is a classical nova in NGC 4395. Hubble saw a bright point of light in all 15 exposures on March 27. Spitzer caught an infrared rise in the same small area two days earlier. The optical event is a plausible source of that rise, though the images cannot securely distinguish it from a nearby red star. Nine months later XMM-Newton saw a temporary source of very low-energy X-rays close by. Each signal survives checks in the individual exposures or detector records. The uncertainty is whether all three came from the same binary.

In a classical nova a white dwarf collects gas from a companion until a layer of hydrogen ignites on its surface. The eruption ejects material. As the gas thins, the still-hot white dwarf can become visible in very soft X-rays. This would explain why a source that went back to being optically faint could still be conspicuous at much higher energies. The white dwarf can survive. There is no evidence here for a star collapsing into a black hole.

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

The two dates together still favor some contribution from the optical event. After fitting a change at the northern star separately for each visit and band, all four remaining estimates at the optical position are positive. Only 3–6 of 162 trials with a rise entirely at the northern star match the combined residual, depending on the treatment of the northwest star. The positions share registration errors, so these counts depend on the assumed astrometry. We cannot assign all the infrared light to the optical event.

I repeated the fit after changing both the detector response and the estimated pointing of each exposure. With the northwest star free to vary, the preferred position in March switches from the optical transient to its northern neighbor. Requiring all steady stellar fluxes to be nonnegative switches it back. August more consistently favors the optical transient. A common origin remains possible.

![Sensitivity of the March and August infrared positions to calibration and reference visits](../../assets/ngc-4395-hsc-23257348-nova/f04.webp)

*Positive scores favor the transient. The March channels disagree after recalibration. The same images enter several reductions, so these comparisons cannot be counted as independent votes.*

### Does the rise survive removing unreliable detector pixels?

**Yes.** A 4.5 µm pixel at FITS coordinates (106, 232) in the March 25 image `SPITZER_I2_50621952_0002_0000_3_cbcd.fits` deviated from either model by 8.8 times the estimated noise. It lies 3″ from the transient, inside the patch used to estimate the background. Telescope offsets put that detector pixel on different parts of the sky. In 23 of 42 usable later exposures, it differed from its local surroundings by more than four times the noise. Only four of the 2,298 detector positions checked in that band had a rate this high. A separate estimate of local noise found excursions on six of the seven later dates with usable coverage.

We excluded pixels failing this check more than 20% of the time in 2015–19. With the corrected library response, assigning both visits to the optical transient gives March increases of **6.42 and 6.28 µJy** at 3.6 and 4.5 µm. Assigning both to the northern star gives 6.43 and 6.77 µJy. Both fits allow the northwest star to vary.

![How the fitted March and August positions depend on the assumed variability of the northwest star](../../assets/ngc-4395-hsc-23257348-nova/f05.webp)

*W is the northwest star. Positive scores favor the optical event T over the northern star N, keeping the other visit at T. Higher cost on the right means poorer agreement with the later data. Only the purple curve retains the original detector mask.*

We used 128 spatial resamplings of field stars to carry shared position and brightness errors across dates. The 2023 Webb image at 5.6 µm shows W clearly and neither close source securely. We used nearby stars’ colors to estimate how much steady infrared light each close source could contribute. This assumes roughly comparable colors and little change between the Spitzer and Webb years.

In the field-derived camera model the March score changes from −0.60 with W steady to +0.84 with W varying by 0.4 µJy rms at 3.6 µm. This example assumes changes correlated across bands and a 90-day timescale. The later images fit best with W steady but leave room for modest variation. August scores about +2.76 in both cases. These differences do not establish a unique source.

### Would a source in between work?

A second test fitted a common background to 244 Spitzer exposures and predicted each omitted 2014 exposure. We compared a brightening at the optical transient T, at the northern star N, and divided equally between them. For each option we kept whichever treatment of the northwest star W performed better. In March the equal split beats either endpoint, by 1.59 units of weighted squared prediction error with the stellar response measured from field stars and 1.48 with the corrected library response. In August T alone performs better than the split in both reductions.

![Predicting omitted Spitzer exposures with different fractions assigned to the northern star](../../assets/ngc-4395-hsc-23257348-nova/f06.webp)

*The March position depends on how much W can change. An intermediate position can arise from a single point, a blend or a small registration error.*

In 101 comparison patches with the extra March light placed only at T, an equal split gained this much in two and three cases for the respective responses. Shifting the artificial source 0.060″ north increased those counts to eight and ten. With W free, replacing the equal split by a single point halfway between T and N changes the March prediction cost by −0.24 and +0.45. **Spitzer cannot establish that two stars erupted or that a third star exists between them.** The two calibrations share the same data.

A stronger check chooses the position using only the other exposures before predicting each withheld image. With W free, learning the best position along the T–N line improves on T by just 0.59 and 0.09 units. Allowing offsets of 0.040″ to either side makes T itself better by 0.70 and 0.48 units. The apparent intermediate position is too sensitive to the fitting choices to identify a particular star.

We tested that midpoint in all 15 Hubble exposures from March 27. Fitting T, N and the midpoint simultaneously gives signed amplitudes at the midpoint of −0.058 µJy in F555W and −0.072 µJy in F814W. Both are close to the field baseline. Adding the response of a 0.50 µJy companion to the scaled comparison residuals gives no values this low in 32 green and 26 red comparisons. A separate check using opposite apertures gives two and zero. This disfavors a bright optical companion there on March 27. A redder source or one that faded during the roughly two days between the telescopes remains possible.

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
| 5 May | A Pan-STARRS red image was 3.54 µJy below a prediction based on the bright Hubble scene with 1.02 µJy local scatter. Its difference from earlier Pan-STARRS data was only +0.80 with 1.46 µJy scatter. A fainter remnant could remain. |
| 1 August | Spitzer measured a residual at the site 129 days later, clearest at 4.5 µm. Its origin remains uncertain. |
| 28 and 30 December | XMM detected a very soft source nearby on the 28th. The second visit favors a lower rate. Continued emission is uncertain. |
| 20 March 2015 | The Hubble field is faint at the target in a green filter. A weak residual is displaced from the transient. |

The best working window for reaching the March bright state is **after February 27 and by March 25–27**. The bracket assumes a comparable spectrum and one event. A fainter precursor, missed maximum or several episodes could change it. The interval between telescopes is an observing gap. It measures neither the eruption date nor a delay between infrared and optical emission.

![The five Hubble filters and individual exposures across March 27](../../assets/ngc-4395-hsc-23257348-nova/f11.webp)

*Each upper panel shows a different band. The white cross marks the northern star. Only measurements in the same color can trace changes with time directly.*

The F555W images suggest a decline of about 6–8% over 66 minutes. The stellar profiles broadened in the last exposure. A second analysis predicting the star shape from hundreds of other stars found a 6.7% decline with 4.5% comparison scatter. I would leave this out of a claim about the eruption speed.

## Was the site still bright in August?

Yes, particularly at 4.5 µm. We built a new reference from 210 long detector exposures on 15 dates from 2015 to 2019. No February or March target pixels enter the August comparison. At the optical position the August excess is **+2.14 and +2.98 µJy** at 3.6 and 4.5 µm. With the same reference March gives +6.08 and +5.37 µJy. These differ from the earlier values because the earlier comparison used February alone.

![The August excess, controls and relative positions](../../assets/ngc-4395-hsc-23257348-nova/f12.webp)

*The reference excludes all three 2014 dates. In the right panel each star symbol combines the two bands with separate amplitudes. The close northern star is marked N.*

Omitting any one August exposure leaves 2.68–3.30 µJy at 4.5 µm. None of 106 nearby comparison positions reached the measured value. One of 15 later visits exceeded the August measurement at 3.6 µm. In this reduction both dates favor the optical position. March is sensitive to which neighbors can vary. August is more consistent, although 8 of 106 simulated brightenings at the northern star gave at least this strong an August preference for the optical site. The patches overlap. Shifting the registration 0.05″ can reverse the longer-wavelength ranking. The observations do not establish a continuous decline, color evolution or a common source.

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

At the registered optical site the exposure-corrected image analysis found **42 counts against 8.9 expected** at 0.2–0.5 keV. Across 17 other visits outside December 2014 the same measurement found 74 against 83.7 in 412.5 kiloseconds. There is no persistent excess of comparable strength. Only the pn camera covered this location during the December visits. It is a single-camera detection.

![Photon positions and time sequences for December 28 and 30](../../assets/ngc-4395-hsc-23257348-nova/f15.webp)

*Counting directly in the event lists gives 24 and 18 soft counts in the two halves of December 28. The corresponding background estimates are 5.1 and 6.3. This full-exposure test uses a different local background from the pipeline image analysis above.*

The counts span 13 physical detector pixels. The signal survives standard quality filtering and is concentrated below 0.35 keV. The [December 30](https://heasarc.gsfc.nasa.gov/FTP/xmm/data/rev0/0744010201/PPS/) exposure has heavy particle background. The cleaned image retains only about 8.9 kiloseconds, with six counts on a background of about three. A separate reduction gives a 95% interval of 0.05–1.15 for the later to earlier rate ratio. We cannot establish that the X-ray source switched off within two days.

### What changed over two days?

![Full-exposure X-ray comparison, central detector pixel in other fields, and aperture sensitivity](../../assets/ngc-4395-hsc-23257348-nova/f16.webp)

*We used the full detector exposure in both visits, splitting the background by particle rate. The gray bars show the same physical pixel when XMM was pointed at other fields. The different estimates at left share the same events.*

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

These are four fitted shell parameters for four infrared measurements. The apparent timing constraint is sensitive to dust properties, source evolution during the observing gap and which star supplied the March light. This example demonstrates feasibility. The earlier optically thin bound still applies to transparent grains.

## A test fixed before looking at the April images

For each of the 20 matching M87 novae we chose its closest two-band match. Seventeen had optical data 31 ± 3.5 days later. Fourteen had faded by over 0.5 mag or had limits requiring that decline. The median drop among 15 detections was 0.93 mag. A half-magnitude decline means losing about 37% of the light. The Isaac Newton Telescope images of April 27 and May 4, 2014 could test this prediction. We have no photometry from those images yet. Compare individual images against the March and faint scenes using local stars and artificial-source recovery. A sustained high state would motivate slower novae or other eruptions. The V and I filters differ from F606W.

![M87 comparison with error bars, and how a hydrogen line can change the measured decline](../../assets/ngc-4395-hsc-23257348-nova/f26.webp)

The threshold is a useful benchmark with two limitations. Only five of the 15 detections clear it by more than twice their quoted combined error. Also, Hubble F606W admits the red hydrogen line Hα, while the expected INT filters transmit little of it. As an illustration, a line with the flux of 500 Å of the surrounding continuum that disappears between visits would make a 0.50 mag F606W decline look like 0.29 in V and 0.28 in I. If that line instead appears, the declines become 0.71 and 0.72. The two filters can agree closely while both differ from F606W. No line strength is measured here. The test requires separate V and I fluxes, with the color assumption stated.

The optical detection already appears in [LEGUS](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/ApJS/235/23/catlegus) and the X-ray detection appears in 4XMM. The possible connection between the optical, infrared and X-ray transients is the scientific lead. We have not established priority or a secure classification. This is a separate object from the fading source in NGC 253.

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST/LEGUS, Pan-STARRS, Spitzer, CFHT and XMM-Newton teams. MAST HST 9774, 13364 visit 50 and 13773. IRSA Spitzer IRAC at the listed position on 2014-02-27, 03-25 and 08-01 with 2015–19 references. HEASARC XMM-Newton 0744010101 and comparison dates. See the report for calibration and comparison samples.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/ngc-4395-hsc-23257348-nova) for the summary and all attachments.
