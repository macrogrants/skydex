# Could the early images tell us when the star would brighten again?

HSC 31470216 is site 1030 in [the parent survey](https://skydex.org/hst-f814w-faders-infrared-219). Using just the earlier optical data, our fitted cycle places Hubble near a low in 2022 and generally puts the later ZTF observations in the right order. The evidence is for a roughly **320-day** variable. A clock with an exact unchanging period would be too strong a conclusion.

![What the timing forecast got right and wrong, and a comparison with local giant stars](../../assets/m31-hsc-31470216-pulsation/timing.webp)

## What we knew at each step

The historical [POINT-AGAPE entry](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J%2FMNRAS%2F351%2F1071%2Ftable23&Seq=38613) lists log₁₀ period 2.516. Many entries share a period. Rounding and period sampling limit its precision. In field 4, we measured a systematic displacement against [Goldman et al.](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/259/41). Excluding all 110 survey locations, a local fit with 153 catalog entries inside 120″ estimates offsets of 1.73″ east and 0.22″ north. The remaining separation is 0.255″. The 90″ neighborhood gives 0.223″. The nearest Goldman candidate is 2.79″ away. [Positions](positions.csv) records the footprint flag, raw separation, neighboring catalog IDs and residual separations in arcseconds for the 110 sites. Footprints are approximate. This is a proposed association in a crowded field.

Before measuring ZTF we recorded two periods, 326.4 days from Pan-STARRS and 323.4 from Pan-STARRS plus Hubble, both with maximum 0.46 cycles after MJD 56108.8663. We also considered the historical period, annual aliases and other peaks. The 323.4-day solution included Hubble in 2022. We later added a stricter time split that omitted that point. We designed this retrospective test knowing the results of the search.

| Measurements used to set timing | Period in days | Correlation with monthly ZTF measurements |
|---|---:|---:|
| Pan-STARRS | 326.4 | +0.28 |
| Pan-STARRS and early Hubble | 323.7 | +0.58 |
| Second peak, same data | 339.9 | −0.43 |
| Annual cycle, phase fit to same data | 365.25 | −0.21 |
| Dropping Pan-STARRS i | 387.8 | +0.05 |
| Pan-STARRS and all Hubble | 323.4 | +0.61 |
| ZTF only, in sample | 316.4 | +0.74 |
| All optical, in sample | 321.7 | +0.72 |

We searched 90–800.9 days by 0.1 day and 100 equally spaced phases. Each filter gets its own mean and nonnegative amplitude. The score is the mean fraction of variance explained across filters. Changing to equal weight per measurement gives 320.8 days in the combined data. Excluding 2003 gives 320.9. The [timing table](timing.csv) lists selected peaks and fixed trial periods. Zcorr is the correlation with monthly ZTF flux, H2022 the cosine at the last Hubble visit. Only the timing was predicted. We adjusted the scale and baseline of the curve in the plot to the later data.

For the 323.7-day fit we called months with predicted cosine above +0.5 bright and below −0.5 faint. The medians differed by 8.74 µJy. Shifting the seven April–March seasons by whole multiples of 365.25 days in every possible order, 14 out of 5,040 arrangements including the original reached the observed correlation. The test partly preserves seasonal sampling. Choice of star, period search and other trials preclude inferring a discovery significance.

## What the tables contain

- [Hubble](hubble.csv) gives MAST observation IDs, counts of usable exposures, F814W profile fluxes in µJy (res) and profile, aperture and Gaussian ratios to October 28, 2003. The images quote their median (mid). Timing uses the profile values, combining October 27 and 28.
- [Pan-STARRS](panstarrs.csv) lists PS1 skycell 2159.033 warp IDs, time in modified Julian days and approximate residual flux in µJy after subtracting a Hubble scene fitted outside 4.25″. We kept field correlations above 0.19 and image widths between 0.45″ and 2″. This left 40 of 41 images on 23 nights. We used medians per filter and integer day. [Direct differences](pairs.csv) fit the target (T) with three neighbors. The January 2, 2011 and February 5, 2012 z images were brighter than July 18, 2011 by 43.7 and 28.9 µJy, with translated control scatter of 4.3 and 4.2. Both comparisons share a low chosen after inspection.
- [ZTF](ztf.csv) lists 167 accepted i exposures by field and file date fraction (exp). The monthly median uses column flux, the difference in µJy from a fitted reference. See the [image selection, group tests and 12 nearby controls per source](../hst-f814w-faders-infrared-219/recovery.md). The [source attribution test](atmosphere.md) uses a separate 163-image subset registered to Hubble and the 323.4-day solution.

Run `python3 clock.py` with the tables beside it to check the ratios, fixed timing tests, catalog offset and all season permutations. Add `--fit` with NumPy installed to search the period grid again. These scripts begin at measured fluxes and do not repeat the image reductions.
