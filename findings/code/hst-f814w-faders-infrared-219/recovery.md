# How often did the red light return?

Run `python3 recovery.py` here for the standard-library audit. Adding `--fit` requires NumPy and refits the monthly data for every target and control. The input tables contain derived measurements. Image calibration, extraction, matching to catalogs and source attribution are separate steps. The software tests the dates, counts and seasonal scores, without reprocessing pixels.

## What counts as a return

[The census](recovery-census.csv) uses one position per row. HSC means Hubble Source Catalog MatchID. Join tables by site. Coordinates are rounded in degrees. In [the 1,058 F814W visits](recovery-visits.csv), o identifies a Hubble observation at [MAST](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html), role b denotes the bright reference, f the previously selected faint visit and x another visit. Dates derive from the median exposure time in modified Julian days.

First check the selected faint visit using individual exposures. At least two valid exposures (ok) must vote low (nw), none high (ns), and fewer than two must be significantly negative (nb). The votes place both profile and aperture measurements on the same side of half the original aperture reference after allowing twice their error scales. Two sites had too few frames and two had inconclusive votes.

For the remaining 215 positions, compare visit medians of profile, aperture and Gaussian measurements (p, a, g) to their respective positive bright references. Require two valid exposures at both visits, registration correlation cc ≥ 0.4, at least five calibration stars and spread ≤ 0.25. A low needs all three ratios below 0.5 and nb < 2. A return needs all three above 0.5 at one visit at least 120 days after the first low following the reference. These estimates share pixels. The first low may precede f. The [forecast comparison](forecasts.md) instead starts at f.

| Earliest follow-up allowed | Eligible | Returned |
|---|---:|---:|
| 120 days | 110 | 35 |
| 180 days | 95 | 23 |
| 365 days | 76 | 18 |

At 120 days, 105 had no eligible later visit and 75 stayed below the return criterion on the dates checked. Of 35 returns, 33 met the criterion at the first eligible visit and 15 exceeded the reference in all three measures at some point. First returns occupy 15 distinct dates, or 17 counting additional qualifying high visits. Only eight had coverage another 120 days after returning. All eight faded again. Selection on the late faint state can produce this pattern, so it cannot measure recurrence rates.

![Eight positions with a return and another low](../../assets/hst-f814w-faders-infrared-219/again.webp)

## Nine returns outside M31

Of 51 eligible sites outside Andromeda, nine returned. These cases are identified by HSC. Each row lists observed dates bounding a change. Sparse sampling leaves the physical transition time uncertain.

| Field and HSC | First low → first return | Evidence and limits |
|---|---|---|
| M33 81042122 | 2018-02-20 → 2021-08-13 | 0.050″ from [Konchady et al.](https://doi.org/10.1093/mnras/stae1140) [Table A7](https://github.com/lmacri/m33sss_miras/blob/c2de193480384f9ec54c6f8052685bdff934fa16/taba07_mrt.txt) source 01333657+3030336, a 257.04-day oxygen-rich Mira candidate. The two dates are 4.94 nominal cycles apart. A fixed period cannot reliably predict these brightnesses. |
| NGC 7793 81001243 | 2014-01-18 → 2016-04-18 | About 0.67″ southwest of SPIRITS 17fe. Likely the nearby red variable described by [Bond et al., §6.2](https://arxiv.org/abs/2202.11040). Already bright before the reported transient. |
| NGC 7793 104194676 | 2014-01-18 → 2016-04-18 | Spitzer fits give about 626–630 days across training splits. The infrared source may be blended. |
| NGC 300 7822334 | 2012-07-18 → 2026-05-21 | All three red measurements exceeded 3.7 times the reference. |
| NGC 300 59914583 | 2012-07-18 → 2026-05-21 | All three exceeded the reference. The blue high-state measurement was flagged. |
| IC 10 37573653 | 2025-08-16 → 2026-01-02 | From at most 21% to at least 86% of reference. |
| WLM 63497657 | 2024-06-21 → 2025-11-02 | About 72–89% at return. |
| NGC 2403 26710996 | 2016-03-07 → 2019-08-20 | About 82–85% at return. The red and near-infrared catalog measurements at minimum have quality flags. |
| M74 50340583 | 2016-10-04 → 2017-12-04 | Another low in 2019. These dates alone do not identify a cycle. |

## Independent checks in Andromeda

Of 110 M31 positions, 59 had qualifying Hubble follow-up and 26 returned. Matching high-state Hubble positions within 0.1″ to the [Goldman giant catalog](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/259/41) gives 65 matches. These include 15/26 returns and 22/33 with follow-up below the threshold. Both samples use Hubble images. A photometric catalog match alone cannot identify what changed.

[ZTF science images](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci) were selected in i with seeing <2.45″, limiting magnitude >19.6 and exposure ≥25 s. [Image keys](recovery-images.csv) list the retrieved crops, including tile repeats of a given exposure. The dense set uses 310″ and 330″ fields centered at (11.238, 41.530) and (11.284, 41.639) degrees, with 188 distinct exposures between them. The wide set uses a 700″ crop at (11.263, 41.585) and attempted up to two good images per month. Archive transfer failures left 31 of 82 requested crops. The two sets share exposures.

Local stamps were resampled, matched to approximately 2.65″ seeing and calibrated to microjanskys. A robust local fit of a median image, its derivatives and sky plane used radii 4.3–12.5″. We retained residual scatter below 2.5 times its median, gain between 0.48 and 1.52 and correlation above 0.28. A Gaussian profile plus plane measured the difference flux. The [dense](recovery-dense.csv) and [wide](recovery-wide.csv) monthly medians give time, central flux and 12 control fluxes c0 to c11 spaced around a circle of radius 8″. Controls share pixels and can differ in brightness. The dense returns contributed 4,501 usable site measurements. The wide series span 19–22 sampled months per site.

[Seasonal tests](recovery-tests.csv) use index 0 for the target and 1–12 for controls. Hold out one season at a time, grouped by floor((MJD − 58230)/365.25). Fit a constant plus sine and cosine at periods 90 to 800 days in one-day steps on the remaining data. Predict the withheld months from the best fit. Each score is one minus total squared prediction error divided by that of the stated baseline. Require both scores strictly above 0.25. Compare an unrestricted search to a yearly sinusoid and a masked search to a constant. Exclude frequencies within one inverse time span of the first four annual harmonics, then widen that exclusion by 30%. The raw columns give a check using undifferenced profiles.

| Series | Target passes | Control passes | Wider mask, targets | Wider mask, controls |
|---|---:|---:|---:|---:|
| Dense, Hubble returns | 6/26 | 3/312 | 3/26 | 3/312 |
| Wide, other M31 sites | 14/84 | 49/1008 | 12/84 | 39/1008 |
| Wide, same 26 returns | 1/26 | 20/312 | 1/26 | 21/312 |

The reported periods use unrestricted fits to all months on a half-day grid. For all six dense passes, the normalized cosine evaluated on the first return date exceeds its value on the first low date (hst_contrast > 0). Dates are evaluated at midnight. Clustered dates and exploratory analysis limit this test. The wide results illustrate the effect of sparse sampling and do not add any Hubble returns.

[Fixed-period checks](recovery-periods.csv) refit the mean, phase and amplitude with April–March seasons and preserve the candidate periods. The first two leads below lack an eligible later Hubble visit. Their similar fitted periods could reflect seasonal sampling.

| HSC | Historical candidate | Wide fit | Center offset | Gains vs constant and annual |
|---|---|---:|---:|---:|
| 24069043 | [Palomar 51032](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/154/623), 284 days, 0.33″ away | 288.5 d | 0.07″ | 61%, 67% |
| 20477115 | [POINT-AGAPE](https://arxiv.org/abs/astro-ph/0401374) 38668, 278 days | 288 d | 0.15″ | 32%, 55% |
| 330944 | POINT-AGAPE 38831, 278 days | 265.5 d | 0.34″ | −5%, 15% |

The last case fails the screen. The offsets measure the position of the variable signal relative to Hubble. They do not establish the catalog identifications. Fixed-period gains are exploratory and depend on the chosen history.
