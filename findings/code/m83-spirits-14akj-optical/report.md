# An optical counterpart candidate for SPIRITS 14akj in M83

**HSC 1304885 lost about 88% of its red optical flux between 2004 and 2016.** A very red source in Webb images lies within 0.014″ of the earlier optical peak after local registration. Spitzer saw a large change there too. This makes the eastern optical peak a strong candidate for association with the known infrared variable. It is still possible that several stars within the group changed.

Preliminary research note · not peer reviewed • Hubble site 825 • ICRS 204.264979°, −29.8492463°

![Hubble measurements with the nine subsequent ground-based dates and artificial returns](../../assets/m83-spirits-14akj-optical/f01.webp)

## Which optical star?

[Bond et al. (2022), section 8.2 and Figure 15](https://arxiv.org/pdf/2202.11040#page=25) found no significant change among three bright stars in their 2009 and 2016 comparison. We aligned their finder chart to the original Hubble images, masking the center and the plotted circle. The change lands on the eastern of three bright peaks. The authors’ exact photometric apertures are unknown. We measured the science images separately and used the printed figure only to identify the peaks.

![Eastern and western candidates and the registered Hubble difference](../../assets/m83-spirits-14akj-optical/f02.webp)

| Observation | Red point-source fit, µJy | Red aperture, µJy | Good exposures |
|---|---:|---:|---:|
| 28 July 2004 | 23.44 | 25.65 | 2 |
| 26 August 2009 | 5.92 | 6.57 | 4 |
| 21 January 2016 | 2.80 | 3.66 | 4 |

The F814W point-source fit fell by a factor of 8.36, or 2.31 magnitudes. The largest change predates the published two-epoch comparison. We find a smaller change within those two epochs too. In a separate 0.075″ radius aperture on the eastern peak, 2016 retained 55.7% of the 2009 light relative to 18 nearby comparison peaks brighter than 1 µJy in 2009. That is a 0.63 mag fade. Relative to each western peak directly, the changes are 0.63 and 0.70 mag. The drop is also present in F555W. The small apertures deliberately exclude light and have a different normalization from the table.

## Did it come back?

Nine DECam i dates in 2017–21 show residuals of −0.88 to +0.60 µJy relative to an image of the 2016 field blurred to match each exposure. Against the bright 2004 field they give −23.28 to −21.12 µJy. In a separate test comparing eight of those dates to the ninth, a 2018 reference, we recovered 19.18–20.05 µJy when we added a 20 µJy star. This tests sensitivity to a return as bright as the 2004 source. The filters differ and the ground camera blends the stars. The largest gap spans 431 days. An earlier exposure on April 9, 2013 also favors a faint blend. None of this excludes a return between observations.

## Is the infrared source the same star?

Between the combined 2004 and 2008 measurements and 2019, the site lost about 133 µJy at 3.6 µm and 187 µJy at 4.5 µm. Spitzer fits with the position free place those changes within 0.05″ of the nominal site. A steady eight-year sinusoid predicts withheld years less well than a straight line. Other forms of recurrence remain possible.

A separate [survey timing test](timing.csv) asks whether a shorter cycle predicts later infrared measurements. Across 20 dates in 2010–19, the best sinusoid has a period of 172.85 days. Fitting the first eight of thirteen observing groups gives 158.68 days. On the remaining five groups that earlier fit has 8.5% more weighted squared error than predicting the early mean each time. The apparent cycle offers no reliable forecast.

The survey series averages the central pixel residuals at 3.6 and 4.5 µm on each paired day. These are relative signals in a crowded field. They use a median reference from the whole series with local corrections for alignment and background. The timing fit searches 4,000 evenly spaced frequencies corresponding to periods from 90 to 1,600 days. Gaps longer than 55 days separate groups, each with equal total weight. Only the timing fit withheld the later dates. These measurements share observations with the other Spitzer tests and cannot identify which star varied.

The resolved F444W peak on March 6, 2023 aligns closely with the 2004 optical peak. The 0.34″ aperture contains approximately 181 µJy at 4.44 µm and only 4.7 µJy at 2 µm. To compare with Spitzer, we projected the Webb field through the responses of the sixteen 2019 Spitzer exposures. Fitting the field color freely leaves **146–149 µJy more light in 2019**. Estimating the color using two dates at a time gives 131–157 µJy extra on the omitted date. Strong features or unusual local colors could bias this comparison. A nearby northern peak fits the pooled change nearly as well and fits better on two individual dates.

The imaging establishes fading at the site. It cannot distinguish a surviving obscured star from an eruption or separate variable neighbors. The next decisive measurements are a second resolved F444W image and a new red optical image, with independent fits at the eastern peak and the northern neighbor. The near-infrared spectrum and additional pre-2004 imaging could also clarify the nature of the bright episode. This note makes no claim of priority.

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST, Spitzer/SPIRITS, DECam and JWST teams. MAST HST F814W j8ph0f, ib6w62 and ict401 from programs 9774, 11360 and 14059. IRSA Spitzer 2004–19, NOIRLab DECam i 2017–21 and MAST JWST F444W on 2023-03-06 at the listed coordinates.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/m83-spirits-14akj-optical) for the summary and all attachments.
