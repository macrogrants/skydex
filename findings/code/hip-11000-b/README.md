# HIP 11000 b

The 49 velocities span 23.1 years. A linear velocity trend with sky acceleration has the lowest BIC of the models tested. All mass and period estimates assume a single Keplerian companion. The [Zenodo report](https://doi.org/10.5281/zenodo.25624938) uses the original 14 velocities.

## Check the current fit

Use Python 3.12 with NumPy, SciPy and pandas. From this directory run the following commands. The second command also needs Matplotlib with WebP support.

    python3 analysis.py
    python3 plate.py

The first command fits the comparison models, refines the supplied transit solution locally and recomputes the velocity slope and HIRES activity test. It evaluates one stored CCD likelihood per run and reads the reported quantiles and sensitivity counts from posterior.json. It does not repeat the full nested sampling. The second command regenerates the figure using the same counts, velocities and linear trend.

The BIC comparison uses 58 transit means, two Hipparcos–Gaia proper-motion components and 49 velocities. Positive BIC(comparator) minus BIC(orbit) favors the orbit. The fit at the peak of the transit likelihood gives 25.0 years and 3.62 Jupiter masses. The 40-year and 3.3-Jupiter-mass estimates are posterior medians from a separate fit to the individual CCD measurements.

## Data

* gaia_dr4_transits.csv gives inverse-variance weighted transit means for Gaia DR4 2486984045196486784. gaia_ccd.csv contains the individual along-scan centroids and errors in mas, sine and cosine of the scan angle, and colour factor. The relative CCD indices preserve the gaps between measurements. Each CCD uses its transit time and parallax factor. Credit goes to ESA/Gaia/DPAC.
* The velocity table gives barycentric Julian dates, five instrument eras, RVs and errors in m/s, and the Ca II S index for HIRES. The final column subtracts the instrument offsets from the linear fit, with the line set to zero at 2012.0. Plotted errors include the fitted common jitter. The slope errors hold that jitter fixed. Sources are HARPS RVBank v02 (Perdelwitz et al. 2024, GJ 3155), Keck/HIRES (Teklu et al. 2025, HIP 11000) and the ESO archive (HD 14635, CORALIE K2 mask). The activity correlation uses the twelve HIRES values without detrending.
* coralie.csv records all 36 pipeline measurements with ESO product IDs. Velocities, errors and bisector spans in this table are in km/s. The September 16, 2003 measurement has a bisector span of −355 m/s. The other spans range from −109 to −5 m/s. The script refits the slope with and without this observation.
* posterior.json includes the Brandt (2021) Hipparcos–Gaia motion and its covariance inputs. The transit peak vector gives log10 period in years, log10 mass in Jupiter masses, eccentricity, argument of pericentre, cosine of inclination, node, phase at JD 2457936.874771001 and natural logs of the astrometric and velocity jitter in mas and m/s. Angles are in radians. CCD fits add a correlation parameter and a log CCD noise floor.

## Optional independent CCD fits

Install dynesty 3.2.0 and choose fresh output names. These runs can take hours. The compact summaries allow checking the reported fractions without storing large chains here.

    python3 sample.py full.npz --seed 7
    python3 sample.py second.npz --seed 8
    python3 sample.py no_hg.npz --seed 11 --no-hg
    python3 sample.py no_2019.npz --seed 41 --no-2019
    python3 analysis.py full.npz second.npz
    python3 analysis.py no_hg.npz
    python3 analysis.py no_2019.npz

The covariance for each pair of CCDs in a transit equals the product of their inflated errors times the correlation coefficient raised to their index separation, plus the shared transit jitter variance. The orbit uses a 36.0642 mas angular scale and a host mass of 0.75 solar masses. We propagate a 0.09 solar mass uncertainty from TIC 408130762 after fitting. The priors are uniform in log10 period from 0.4 to 3, log10 mass from 0 to 3, eccentricity from 0 to 0.95, cosine of inclination from −1 to 1 and angles from 0 to 2π. See model.py for all noise priors.

Runs 7 and 8 contribute equal numbers of draws to the reported medians and equal-tail intervals. For each run, the fraction below 13 Jupiter masses is below_13 divided by n. Runs 11 and 41 omit the long-baseline motion and the six Gaia transits in 2019, respectively. For reweighting to uniform period and mass, weights equal period times the fitted mass before propagating stellar-mass errors. The effective sample sizes for runs 7 and 8 fall to 261 and 161. The reweighted fractions vary from 76% to 91% over runs 1, 2, 5, 6, 7 and 8. Independent runs will differ.

## Earlier transit fit

The [earlier SkyDex analysis](https://github.com/macrogrants/skydex/pull/3760) used transit means, a different parallax scale and different priors. Its 39-year median, node tests, fixed-period profile and sensitivity estimates are retained separately in summary.json and period_profile.csv. Run python3 verify.py to check that earlier analysis against the same measurements.
