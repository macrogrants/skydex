# How often does a fading star come back?

**[Read the December 25 update and illustrated review of all seven investigations](returns.md)** · The new work tests false disappearances on individual exposures, uses Webb to select variables in M74 and NGC 4258 and records predictions for NGC 300. The original survey and its selection criteria follow.

In M83, Hubble saw a bright red source in 1995, 2004 and 2010. In 2012 the source was faint. It was faint again in 2026. In the fourteen years between those last two observations, **the source brightened at least twice**.

We found the missing chapters by looking through images taken for other purposes. The case illustrates the central problem in searching for stars that disappear. A second faint image, even many years later, can catch a variable star at another minimum. The most informative observation may be buried in the interval between them.

## Two returns in M83

The source is HSC 69672763, a different position from the proposed optical counterpart of SPIRITS 14akj. The [Hubble Source Catalog](https://catalogs.mast.stsci.edu/hsc/) (HSC) numbers throughout this report identify positions in the sky. Several stars can contribute to one measurement.

At this position, the Spitzer infrared observations suggested a cycle of about 670 days. Shorter cycles could also fit parts of the record. Before inspecting the corresponding Dark Energy Camera images, we recorded the order of bright and faint seasons expected from Spitzer. We already knew the Hubble history and had a hint of a 2017 return from a spectrum. This was a test against withheld archival images.

![Changes in M83 over four observing seasons and direct subtractions of Dark Energy Camera images](../../assets/hst-f814w-faders-infrared-219/f01.webp)

Both red optical filters gave the order predicted by the longer cycle. The position was faint in 2018, brighter in 2019, faint in 2020 and brighter again in 2021. We used 58 exposures on 29 nights in the i filter and 36 on 18 nights in z. The two filters share observing conditions, and blurred images particularly affect the 2021 i result. The recurrence is more secure than the exact period or the identity of the star within the ground-based image.

## From ten million measurements to individual stars

We searched Hubble images taken through the red F814W filter, comparing the same sky positions years apart. We measured light around each peak in the earlier image and then reversed the comparison, which also finds outbursts and stars that brightened. The primary search attempted 11,484 small sky regions and produced **10.13 million forward and 9.98 million reverse peak measurements**. These counts overlap. Repeated observations, unresolved groups, foreground stars and detector defects all enter the search. Some regions lacked enough usable overlap or reference stars to compare reliably.

The 12,812 selected changes grouped into 11,171 sites. Combining two additional pairs that shared catalog identifiers left 11,169 positions for detailed checks. These cover 103 named fields, with 757 positions left unassigned. The distribution is uneven. The Andromeda field alone accounts for 4,527 positions.

We went back to calibrated detector exposures and asked whether the signal repeated in separate images. This matters because a single damaged pixel can masquerade as an extraordinarily bright star in a combined image.

![Individual Hubble exposures showing the high and low measurements for six positions](../../assets/hst-f814w-faders-infrared-219/f02.webp)

| Question | Positions |
|---|---:|
| Did the bright core repeat in separate exposures? | 8,768 |
| Did the comparison exposures also support a large change? | 5,673 |
| Did the bright visit come first? | 3,063 |
| How many of these also had an infrared flag? | 219 |
| How many of the 219 passed the faint-image check again after refining the coordinates? | 215 |
| How many of the 219 also showed repeated high and deep low states under the stricter timing test? | 8 |

For the main faint-image check, we measured the light in a small circle and fitted a stellar profile above a local background. On at least two exposures, both estimates plus twice their estimated errors had to fall below half the survey's original bright measurement. We rejected inconsistent exposures and repeated deficits indicative of background problems. The estimates share the same pixels and can share errors.

The stricter test requires high visits spanning at least ten days, deep low visits spanning at least ten days and a gap of at least ten days between the groups, with additional checks on marginal visits. It excludes many interesting sites with too few images, including the original NGC 3621 source. Even among the eight, two in M31 show optical returns. **These counts describe how we selected targets. They cannot measure how often stars die.**

[Download the 219 selected positions and Hubble measurements (CSV)](survey-sites.csv)

The table gives survey coordinates in degrees, dates in UTC and median profile flux densities in microjanskys (µJy) for the two reference visits. A negative estimate is possible after background subtraction. Field labels are provisional and do not establish galaxy membership. Andromeda accounts for 110 of the 219 positions. Visit counts use the refined coordinates and each visit can include several exposures. The final two columns record the repeated faint-image and stricter timing checks, with 1 for a pass. The visit counts refer to the Hubble selection alone.

## What infrared images add

We recovered Spitzer measurements at **10,715 of 11,169 positions**. Far fewer had the dates and image quality needed to compare 3.6 and 4.5 µm. In the initial 8,569-position sample, two reductions agreed on variability in both channels at 408 of 3,619 tested positions. A separate test for an early excess followed by quieter years selected 26 of 3,296 in both reductions. Fourteen of those 26 also faded in the forward optical search.

Moving the measurement several arcseconds away sometimes still produced an apparent early excess. Light from neighboring stars matters particularly in the quieter sample. At a putative event in M95, the mosaic excess disappeared entirely when we checked five clean detector exposures. At 3.6 µm, we measured a change of just 0.04 µJy with a standard error of 0.56 µJy.

We also checked the [SPIRITS catalog of long-period variables](https://arxiv.org/abs/1901.07179). Five survey positions fell within 0.3″ of catalog sources. Near SPIRITS 14akx in NGC 6822, the Hubble contrast between 2010 and 2025 was a factor of 30–54, depending on aperture. A known variable can produce a contrast comparable to some of the deepest apparent disappearances.

## Do optical highs line up with infrared highs?

The NGC 4395 outburst prompted a retrospective search. Of 323 eligible comparisons within ten days of an optical high, six had the highest sampled flux in both Spitzer bands. Three had centered peaks in two image registrations. The NGC 4395 event had the largest local contrast. The other two, in M101, shared one pair of visits. We checked 6,638 date comparisons at the 323 positions. Ten peaks survived the two registrations across all dates. Substituting a common alternative date for each field and day matched or exceeded the close-date count in 9.3% of 50,000 trials. Coverage changes between dates and the test was developed after seeing NGC 4395. These counts cannot tell us the probability of a chance association for any one star.

A separate [comparison of 1,344 positions](infrared-ranks.csv) used the nearest paired Spitzer date more than ten and at most sixty days from a Hubble high or low, after excluding the earlier timing sample. We could compare 1,297 of them with the opposite state on the same Spitzer day in the same field. **Optically bright positions ranked 13.3 percentile points higher in their own infrared histories** than optically faint ones. The difference was positive on 21 of 28 field-days. In 258 disjoint pairs sharing the same observations the high state won 158 times, lost 90 and tied 10. Optical and infrared variability often track each other. These observations cannot measure a universal lag.

In the table, bright and faint are HST visit identifiers. The high flag identifies the closer optical state. The gap is the Spitzer day midpoint minus the Hubble date in days. The columns meanR, aR and bR give the infrared ranks of the mean, 3.6 and 4.5 µm flux differences from 0 to 1 within each position's history. For each field and day we subtract the mean rank of the low group from the high group. We weight this difference by the product of the group sizes divided by their sum. The released script recomputes the comparison. The 13.3 points measure a difference in rank. The fractional change in flux is a separate quantity.

## Where could newer images help?

The [Rubin nightly records](https://s3df.slac.stanford.edu/data/rubin/sim-data/schedview/reports/) for 6–23 December 2026 contain 4,865 distinct visits. None had its center within 2.07° of the 34 priority positions. In the broad sample, 361 of 11,171 positions were within 1.5° of at least one center. Just three of the 219 infrared flags met that condition.

For NGC 1313, look for HSC 8812963 and 21181188 in visits 2026121400092, 2026121800047 and 2026122000036. For IC 1613, look for HSC 19808009 in visit 2026122100095. These are geometric matches only. Detector coverage, crowding and sensitivity still need checking.

## Three different histories in M74

**HSC 50340583 returned.** Its six Hubble visits give approximately 100%, 9%, 7%, 85%, 7% and 2% of the November 2003 red flux. The two exposures in 2017 independently recover 77% and 92%. Comparing only the first and last images would have missed that recovery entirely.

![Webb resolves two sources in M74 brightening together in the near infrared and changing differently at longer wavelengths](../../assets/hst-f814w-faders-infrared-219/f03.webp)

Webb resolves a second variable 2.02″ west. Between July 2022 and January 2023, the two sources brightened by 1.64 and 1.80 µJy at 2 µm. By July 2023 their changes at 10 µm went in opposite directions. A roughly 906-day cycle describes the western source well in the earlier Spitzer data. A shared cycle near 880 days is also possible if each star can have its own delay between wavelengths.

**HSC 88891857 stayed infrared-bright at the sampled dates.** It retained roughly 10–17% of its 2005 optical flux in 2019. Webb measured about 11.8 and 11.4 µJy at 10 µm in 2022 and 2024. Warm dust is plausible. We lack a comparable measurement before the optical fade and cannot tell when that dust appeared.

**HSC 17484118 looks like an outburst.** A July 2003 image was faint. Hubble caught a red source on November 20 with about 10.1 µJy in the red band. Its visible V-band flux fell by about 45% in 39 days. By July 2004 the source was faint again. A fading infrared source lies nearby. Neither the true peak nor a spectrum is available to distinguish a dusty eruption, merger or obscured supernova.

## NGC 6946 and the difficulty of identifying the source

Spitzer measured a low infrared state just **26 hours before** Hubble imaged HSC 18158318 faint in March 2019. Yet in 2010 Hubble saw a much brighter star only eleven days after a low 3.6 µm measurement. A neighbor just 0.30″ southwest could contribute to either infrared series.

![The Spitzer record of NGC 6946 and comparisons with other positions in the same images](../../assets/hst-f814w-faders-infrared-219/f04.webp)

We split the 2017–19 visits into alternating dates, measured the change on one set and used it to predict the other. A lower average across 2019 predicted the withheld measurements better than a short dip followed by recovery. Only one of 67 comparison positions matched the score for the long exposures at the Hubble position. When we let each comparison choose its best combination of dates, exposure cuts and stellar positions, eight of 67 did as well as the target. The infrared source remains unresolved.

## Other returns and open tests

- **M31.** HSC 95752247 brightened in Pan-STARRS images and rose again in combined ZTF images after its 2022 Hubble lows. HSC 87443639 also recovered optically. At HSC 103847243, the near-infrared J and H fluxes dropped by about 19 and 22 µJy in 56 days in 2021. Its optical return remains unverified.
- **M33.** HSC 86660287 dipped in 2001 and recovered in 2002. Its 2004 fade took roughly a month. Across 887 nights of Palomar observations, a proposed 1,000-day cycle fit some seasons but failed in others.
- **M101.** HSC 50608095 repeatedly rose and fell in both Spitzer bands. Spring 2019 was about 8.9 and 7.9 µJy brighter than spring 2015 at 3.6 and 4.5 µm. A separate source, HSC 60763234, showed a 31–34-fold optical fade and an infrared rebound.
- **NGC 300.** HSC 16458759 retained about a third of its earlier optical flux in both 2012 and 2026. Webb saw its 1.5 µm flux increase by 49% in 411 days.
- **NGC 4258.** At HSC 74327216, all twelve matched Webb filters brightened between March 2023 and March 2024. The median factor was 1.53. These are two observing periods, with no secure optical return to the former peak.
- **IC 10.** Correcting a local coordinate offset with ten nearby carbon stars puts HSC 3268781 just 0.080″ from [the cataloged carbon star DBL2004 366](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=%5BDBL2004%5D%20366). This likely identification rests on position.

The most useful next observation depends on the ambiguity. For a possible repeating star, choose a date when competing cycles predict opposite changes. For a crowded infrared source, repeat the same filter at higher spatial resolution. And for a star apparently absent for decades, check the years between the two faint images. In M83 those years changed the interpretation completely.

## Individual investigations

[NGC 3621 recovery test](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-recovery-and-infrared-astrometry) · [NGC 253 infrared decline](https://skydex.org/ngc-253-hsc-73317313-fade) · [NGC 4395 nova candidate](https://skydex.org/ngc-4395-hsc-23257348-nova) · [M83 and SPIRITS 14akj](https://skydex.org/m83-spirits-14akj-optical)

## Data and reproducibility

Will DePue used OpenAI Codex to search the archives, develop and run the analysis, and prepare this preliminary report. The observations come from the HST, Spitzer, JWST, DECam, ZTF and Pan-STARRS teams. MAST HST ACS/WFC and WFC3/UVIS F814W. Search by survey-sites.csv sky position and reference dates, then inspect individual detector images. Spitzer IRAC 3.6 and 4.5 µm from IRSA. Case studies also use public optical and JWST imaging.

Run [check.py](check.py) with Python 3 and the adjacent tables to verify selected numerical results. This is a check of the derived measurements. It does not repeat the image reductions. See the [Skydex entry](https://skydex.org/hst-f814w-faders-infrared-219) for the summary and all attachments.
