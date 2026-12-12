# Rechecking NY Cam

Run `python3 replay.py` here or use the path in the entry from the repository root. This offline check recomputes the six measurements, comparison ranks, scatter, alternate continuum windows, field results, optical summaries, velocity fits, leave-one-out trials and stellar mass ceilings. It checks the peak table against the calculations. Use ordinary Python with assertions enabled.

Tested with Python 3.12.16, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and Astropy 8.0.3. Optional online steps use requests 2.34.2 and Pillow 13.0.0. Run those in a disposable copy of this folder. They fetch public data, cache large files and can regenerate CSVs. A failed request is an incomplete check. Keep an untouched copy for comparison.

## Infrared data

[SPHEREx DR1](https://doi.org/10.26131/IRSA678) and [Quick Release 3](https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_dr1.html) are from the NASA-funded mission operated by JPL and Caltech. Use [NASA/IPAC IRSA TAP](https://irsa.ipac.caltech.edu/TAP/) with each coordinate in measure.py. For example,

```sql
SELECT obs_id,obs_collection,energy_bandpassname,t_min,t_exptime,access_url
FROM spherex.obscore
WHERE 1=CONTAINS(POINT('ICRS',51.96762754,56.23844067),s_region)
```

Use SPHEREx-D5 DR1 and SPHEREx-D6 DR1 plus QR3. The sample is frozen in manifest.csv with zero-based row numbers and versioned paths. The additional D5 release was excluded as a whole after the overflow near the line. Do not count that pass as corroboration. The two comparison sources are AllWISE J032922.76+555418.5 and J033037.02+560443.0. They were selected after inspection as the nearest clean matches in a 3° search beyond 0.05°, with 2MASS J−Ks from 1.25 to 1.55 and W2 within 0.55 mag of 7.059.

1. Run `python3 fetch.py` to fetch both full calibration files, then remeasure all 349 small cutouts and compare wavelengths, widths, positions, epochs of observation, fluxes, formal errors and quality masks to d5.csv and d6.csv. We use bilinear CWAVE and CBAND at the fractional position in active detector pixels, following [the supplement §4.3.1](https://irsa.ipac.caltech.edu/data/SPHEREx/docs/SPHEREx_Expsupp.pdf). The display WCS wavelength is ignored. This central estimate approximates an extended instrumental response.
2. In each 0.045° cutout the nearest pixel centers the 3×3 or 5×5 box. Every pixel must be finite and free of flags except bits 21 and 12. Subtract the median valid sky 6–11 pixels away and use the local pixel solid angle to convert MJy/sr to enclosed mJy. Empty values mean invalid apertures. Errors assume independent pixel variances and a Gaussian median sky. They omit correlated noise, calibration, variability and aperture losses. The spectrum plot shows the individual measurements with these formal errors. Samples in one color can be weeks apart.
3. Split passes at MJD 61000 and 61200. For each usable measurement use its nearest neighbors in wavelength, one on either side, in the same pass with absolute time difference below two days and wavelength distance strictly between 0.020 and 0.090 μm. Interpolate linearly in wavelength. Report 100 × (flux / interpolation − 1). Propagate all three errors in quadrature. Select centers within half their tabulated width of the reference wavelengths. These cuts were exploratory. Some tests share anchors. The 15 possible pairs include the six primary pairs. Comparison scatter is 1.4826 times the median absolute deviation around the median across 26 D5 and 81 D6 comparison residuals.
4. The larger boxes retain 23 August 2025 on D5 and 26 January and 25 February 2026 on D6. The other triples lose required clean pixels. A 19-day limit instead gives 11.99% on 31 January, using a D5 anchor 10.93 days later. Run replay.py to see each timing and window trial, including the weaker 22 January sample. Times use observation starts.
5. After fetch.py run `python3 wide.py` to rebuild field-results.csv from 18 wider 0.4° cutouts. Use the same three exposures per peak, adjusting interpolation weights for each source. Require positive flux in all three clean boxes, bracketing wavelengths and room for sky. The target uses the fixed coordinates in measure.py. The table retains individual measurements before selecting clean AllWISE flags (0000), W2 below 11.5 and complete visits per detector. Rank repeatability by the smallest excess per star. Field stars can outscore NY Cam on individual visits. The brightest complete controls have W2 of 8.486 on D5 and 7.153 on D6. The tighter check requires a wavelength difference below 0.010 μm on every visit. The 144 input rows in field.csv come from IRSA TAP.

```sql
SELECT designation,ra,dec,w1mpro,w2mpro,j_m_2mass,k_m_2mass,cc_flags
FROM allwise_p3as_psd
WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',51.96762754,56.23844067,0.205))
AND w2mpro BETWEEN 5 AND 11.5
```

## Context and physical assumptions

Run `python3 lamost.py` to remeasure LAMOST MRS 1045409064 and LRS 1058304219. The October coadd and three exposures belong to one visit. The November visit has lower resolution. The default emission integral uses ±15 Å and sidebands 25–45 Å from vacuum Hα. See line.csv and low.csv for window sensitivity. Smoothing the October profile in compare.csv only approximates the instrumental response. For Hβ use positive inverse variance, finite values and zero ORMASK within 20 Å of 4862.68 Å. The velocity column in beta-pixels.csv uses an illustrative −46 km/s systemic velocity. The severe masking precludes a wing measurement.

For the optical context image use `python3 cutout.py r472174-1.fits.fz ha.webp` with [IGAPS/IPHAS exposure 472174](http://www.igapsimages.org/data/images/r472/r472174-1.fits.fz). The output has north up and east left with no baked-in marker.

For orb.csv query [ESA Gaia TAP](https://gea.esac.esa.int/tap-server/tap/). Gaia DR4 nss_masses under the same source_id also reports a model-dependent SB1_M1 result. Its assumptions may fail for interacting systems.

```sql
SELECT solution_type,significance,rv_n_good_obs_primary,period,period_error,
semi_amplitude_primary,semi_amplitude_primary_error,mass_function
FROM gaiadr4.nss_two_body_orbit WHERE source_id=448509553389134848
```

Run `python3 extract.py` to compare velocity.csv against Gaia DR4 epoch RVS spectra and solar-metallicity PHOENIX templates. Template ph denotes 4500 K and log g 2. The common mask excludes Ca triplet cores and the 8622 Å region. The four fits reuse the same spectra. The pipeline SB1 solution reports 22 good observations, while this reduction retains 28 transits. We fit a Keplerian model with a robust loss near the catalog period. For P in days, K in km/s and eccentricity e, the mass function in solar masses is 1.03615 × 10⁻⁷ P K³ (1 − e²)³ᐟ². It traces orbital motion only to the extent that the photospheric velocities trace the star’s center of mass. Template spread and omitted-transit trials measure sensitivity. Neither captures systematic line shifts.

Run `python3 grid.py` to verify age.csv from 35,311 [Geneva isochrone rows](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A%2BA/537/A146) at Z = 0.014. Radii in solar units equal √(L/L☉) × (5772 K/T)². The trial giant box is illustrative. Angular radii of 0.087–0.112 mas at 2.94–4.4 kpc would give roughly 55–106 solar radii. The wider boxes test sensitivity. At each matching age combine the minimum current giant mass with the maximum current stellar mass across both rotation grids and take sin i = 1. This maximizes M₂³ sin³ i / (M₁ + M₂)² on the sampled grid. The narrow box has 1,253 rows at 17 ages. The limit applies only to those sampled single-star tracks. Extinction, dilution, metallicity, grid spacing and past interaction can all alter the comparison.

## Prior work

On 12 December 2026 we checked [SIMBAD](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=V%2A+NY+Cam), VSX, Gaia and 6″ VizieR searches in J/A+A/638/A21, J/ApJS/280/24 and J/A+A/714/A90. We searched [Skydex](https://github.com/macrogrants/skydex/tree/9e72fe86c004342c5b7f6ee34b7e7d083c4621c2) including public PRs through #792 and checked indexed literature by aliases. We found the prior records cited in the entry. Unindexed material, alternate identifiers and information confined to images could escape these checks.
