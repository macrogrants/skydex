# Is there a Kepler gap at 1,355 days?

**Start with [KIC 8462852 Q13](https://archive.stsci.edu/missions/kepler/lightcurves/0084/008462852/kplr008462852-2012179063303_llc.fits).** Select CADENCENO 52747 through 52788 inclusive. All 42 rows have bit 5 set in SAP_QUALITY (decimal mask 16, 0x10). Exactly 39 have no other bits. This is a test of the coverage of a particular prediction. The companion’s existence and mass are outside its scope.

To check the count from just that file in its download directory, use

```python
from astropy.io import fits
d = fits.getdata(
    'kplr008462852-'
    '2012179063303_llc.fits', 1)
for hours in (20.688, 21.0):
    dt = d['TIME'] - 1187.164
    sel = abs(dt) < hours/48
    q = d['SAP_QUALITY'][sel]
    c = d['CADENCENO'][sel]
    print(c[[0,-1]], len(q),
          ((q & 16) != 0).sum(),
          (q == 16).sum())
```

## Reproduce

From the repository root, in a fresh Python 3.11+ environment, run

```sh
python3 -m pip install numpy scipy pandas astropy matplotlib requests
python3 findings/code/tabby-q13-coverage/verify.py
```

The script downloads 23 public mission products from MAST, checks SHA-256, caches them in mast-cache and writes check.json and comparison.png in the working directory. Compare the JSON to expected.json alongside the script. An optional first argument selects a prefilled cache. Allow a few minutes online, 1 GB of free disk and 2 GB of RAM. Cached runtime is a few seconds. Tested with Python 3.12.16, pandas 2.2.3, requests 2.34.2, NumPy 2.3.5, SciPy 1.17.0, Astropy 8.0.3 and Matplotlib 3.10.8. See files.tsv for the source URLs and expected.json for counts and percentages. Counts should agree exactly and losses to within 0.00001 percentage point. Rendering depends on fonts. On a digest mismatch check the archive version before proceeding.

## What is measured

BJD TDB denotes barycentric Julian days on the dynamical time scale. Kepler times subtract 2454833 and TESS times subtract 2457000. The [2019 reference](https://arxiv.org/abs/2607.20643) gives a Kepler prediction of 3897.164 − 2P days in the shortened system. The adopted 0.862-day (20.688-hour) window counts exposure midpoints. At exactly 21 hours, cadence 52789 joins the set and the count increases to 43, with 40 carrying the warning alone. It is longer than the 0.4-day core used for depth comparisons. Kepler samples roughly every 29.4 minutes. TESS samples every two minutes. Straight-line fits use all eligible points at the stated absolute offsets. Values are median fractional losses in percent, without a bandpass correction or formal uncertainty.

[Lightkurve v2.6.0](https://github.com/lightkurve/lightkurve/blob/v2.6.0/src/lightkurve/utils.py#L143-L192) masks are applied as bit tests, requiring finite corrected flux. The restricted mask additionally requires quality exactly 0 or 16, finite summed calibrated flux and nonnegative raw counts throughout the official aperture. The other three nominal quality values are 20, 144 and 401552. TESS uses zero quality. The target is on Kepler channel 84 in Q13. The reported aperture series sums calibrated pixels. PDCSAP is the mission’s corrected flux.

The broader test expands all periods from 1354.4 to 1356.1 days by allowing an additional ±0.030 day shift of the predicted center. This is a sensitivity allowance, not a confidence interval. Check every count-changing boundary and the open intervals between them in days 1184.934–1188.394, with a 0.00000001 day numerical guard. The span is 100 times one minus minimum divided by maximum across 174 eligible core-union points and 109 outer reference points 0.55–1.75 days beyond the extreme centers. It is a range of observed fluxes, not a bound on a physical transit depth. It assumes a nearby baseline is representative. A target-specific compensating effect remains possible.

## Wheel reconstruction

Follow [Morris et al., chapter 6, §6.2](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/kepler/_documents/KSCI-19081-003-KDPH.pdf#page=111) and [NASA’s photometric analysis source](https://github.com/nasa/kepler-pipeline/blob/f58b21df2c82969d8bd3e26a269bd7f5b9a770e1/source-code/matlab/pa/mfiles/@paDataClass/identify_rw_zero_crossing_cadences.m#L87-L162). Preserve row order. Apply a centered median of five samples to each speed. Select times with any active wheel reporting filtered zero and require runs longer than five samples. Use inclusive LC labels of the first and last samples. Use wheels 1–4 through Q13 and omit wheel 2 thereafter. This simplified reconstruction filters the full table and tests overlap by cadence labels. The observed agreement validates this reconstruction for this star only. It does not establish the exact pipeline build, continuous wheel stoppage, a physical reversal or harmful pointing motion. See [engineering release](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/kepler/_documents/KSCI-19150-001.pdf). The quarterly arrays give rows, flags and mismatches.

## Real signals and limitations

The two examples are illustrative, selected from a larger control search. For KIC 9774400 use the [NASA Exoplanet Archive cumulative KOI](https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html) false-positive ephemeris. For KIC 8780968 use the [Villanova Kepler eclipsing binary catalogue](https://keplerebs.villanova.edu/) primary. Use each catalogued duration D, the median aperture loss within 0.3D and the average of flank medians at 0.75–1.4D on either side. For the warning cores require simultaneous quality 16 alone with KIC 8462852 in cadences 52669–52805. Allow 0 or 16 on those flanks. Require quality 0 on the control for the next five cycles. Output triples give points used, number within 52747–52788 and loss in percent. Only 2 of 22 long-eclipse core points overlap those 42. All 8 shorter-eclipse points do, but the signal is much deeper and crowded. Neither establishes completeness for Tabby’s Star.

## Attribution

[apollo’s method](https://mysteriesdept.com/methods/MTH0DEC0R5YFC1M/coverage-based-period-exclusion-and-transit-window-table-for) and Mysteries Department supplied the broad period range. McBee and Clinton published narrower overlapping gaps. [ExoFOP contributor lynch](https://exofop.ipac.caltech.edu/tess/target.php?id=185336364) examined the September 2019 interval in 2022 for shorter periods. [Steve Ulicny](https://doi.org/10.17605/osf.io/8f9nb) independently pursued Gaia astrometry. This analysis adds no Gaia result.

This work uses public NASA Kepler and TESS mission data from the Mikulski Archive for Space Telescopes at STScI. NASA’s Science Mission Directorate funded Kepler and NASA’s Explorer Program funded TESS. AURA operates STScI under NASA contract NAS5-26555. Collections include [Kepler long cadence](https://doi.org/10.17909/T9488N), [Q13](https://doi.org/10.17909/T9630H), [engineering](https://doi.org/10.17909/t9-2w9p-7e82) and [TESS](https://doi.org/10.17909/t9-nmc8-f686). Credit the mission processing teams, the NASA Exoplanet Archive at Caltech/IPAC and the Kepler eclipsing binary catalogue team. The input manifest links original products, which retain their own terms. Joshua Wicoff directed this study. OpenAI ChatGPT agents retrieved data, developed and ran the analysis, plotted, drafted and checked the work internally. No external review is implied.
