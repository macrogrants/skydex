# SKYDEX-A verification notes

Run `python findings/code/skydex-a/check.py` with NumPy to recompute the exposure count, weighted residual statistic and control summaries. Pass the path to the public JPL de440s.bsp as a positional argument for a separate implementation of the position and angular rate calculation with Astropy, jplephem and SciPy. It converts the fitted heliocentric elements back to a barycentric state, integrates the Sun and planetary perturbations and iterates light time to W84. It tests the published solution on the same observations. It does not refit the orbit, repeat the pixel search or establish independent confirmation.

## Reconstructing the input

Search the NOIRLab Astro Data Archive for the DECam EXPNUM values in measurements.json, selecting public InstCal science frames. Use the four listed raw EXPNUM and CCDNUM pairs for the provenance checks. The nightly label can precede the UTC date. Use unix_utc (seconds since Unix epoch) for the observation reference time. Positions are topocentric ICRS degrees. The 2014 and 2016 rows carry measured RA and Dec. The 2019 and 2021 rows carry tangent point coordinates and gnomonic offsets east and north in arcseconds followed by motion in arcseconds per hour. The model samples motion over one hour centered on the reference time. Covariances include adopted floors in the same component order. Residuals are observed minus calculated. The element epoch is JD TDB, with J2000 obliquity 84381.448 arcseconds as used in the fit.

The CSV lists nightly measurements with the tangent offsets converted back to sky coordinates, and marginal uncertainties only. For the full weighting use the JSON file. These are aggregate measurements. Assigning them to individual exposures in an ADES file would misrepresent them.

The 2014 and 2016 images track the fitted orbit. The 2014 control shows the median of other nights fixed on the same patch of sky. Image filenames use observing nights while captions use UTC. The 2021 grayscale cutouts show the full stack and two subsets of that stack. North is up and east is left. The native scale is 0.263 arcsec per pixel. Each 53 by 53 image uses its own outer-sky median and MAD scale, clipped from −2.5 to +6 and enlarged by nearest neighbour. Use the numbers for quantitative comparisons. The full image includes the subsets. The 2021 test vectors give the combined score, two halves and reverse motion. Per-exposure flux24 samples are relative fluxes with time offsets in hours. The 2014 controls compare the fixed predicted position separately from peaks found by searching nearby pixels. Six controls cannot quantify a survey-wide false alarm rate.

The discovery date records the earliest archived search lock containing 33_1015 in UTC. This is an internal identifier. No official designation or independent discovery priority is implied.

## Catalog checks

The MPCORB comparison uses a rectangular cut on four orbital elements at catalog epochs. Uncertain short arcs can fall outside those cuts. The MPC ITF test uses the same UTC date and station and a static 60 arcsecond cone. A counterpart at another station or outside the cone can escape this test. The W84 SkyBoT rows in catalogs.json list the precise query, count, nearest objects and any within 60 arcseconds. The columns in each returned string are number, name, RA, Dec, class, visual magnitude, positional error, distance, rates and distances to Earth and Sun. Empty responses and timeouts provide no constraint.

