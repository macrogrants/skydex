# SKY-001 | Review data, 13 December 2026

Juerui Lin, Central South University. The eight identifiers belong to the surveys. SKY-001 is a local candidate linkage, with no MPC designation. AI tools assisted the search, software, analysis and preparation. The data here are for scientific review. No new MPC observation submission is included.

Archived research materials on [Zenodo](https://zenodo.org/records/25133739) (DOI [10.5281/zenodo.25133739](https://doi.org/10.5281/zenodo.25133739)).

## Offline checks

Run `python3 findings/code/sky-001/verify.py` from the repository root. Python 3.10+ needs no additional packages for this step. The script reads the distributed rows directly, checks conversion of the original ITF astrometry and computes spans, nightly counts, separations and residual statistics.

- itf.mpc contains the public 80-column rows. The ITF snapshot (12 Dec 2026 17:27:10 UTC) has SHA-256 b4f8d81e95f90d0af66a85c27fb6b5c1c61ef1d6cbd9b2296882074cfb8c7f46. Source https://minorplanetcenter.net/iau/ITF/itf.txt.gz
- positions.csv lists JD UTC, observed ICRS degrees, station and ITF-only topocentric predicted degrees. sigma_eff is the project fit weight expressed as an effective angular standard deviation per axis in arcseconds. It is separate from survey measurements. EXPNUM is blank for ITF rows. Candidate W84 positions use exposure midpoints and Gaia DR3 registration.
- orbit.json gives the 32-point v2 solution. State units are au and au/day, heliocentric ICRF. Elements are J2000 ecliptic, with angles in degrees and epoch in JD TDB. Formal uncertainties reflect the fit assumptions only. The reference force model includes DE440s, separate Earth and Moon, solar 1PN and Ceres, Pallas and Vesta.
- controls.csv records six targeted comparisons to JPL Horizons at W84 in degrees. East and north offsets are in arcseconds. Width and peak diagnostics are ancillary.

## Separate numerical refit

Install numpy, scipy, astropy, pyerfa and jplephem. Obtain [DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp). In this directory run `python3 refit.py de440s.bsp`. This separate implementation uses the published state as a seed and fits ITF positions only. It includes light time, the planets, Pluto, separate Earth and Moon, and solar 1PN. It omits the three massive asteroids, uses ERFA with UT1 approximated by UTC, and gives 0.21235 arcsec W84 prediction RMS compared to 0.21162 in the reference analysis. This tests numerical sensitivity with the same data.

## Pixels and controls

For any MD5 in frames.csv, retrieve the public product at https://astroarchive.noirlab.edu/api/retrieve/MD5/ with MD5 replaced by that value. Save each file as its MD5 followed by .fits.fz in a separate cache. To repeat the pixel checks fetch all twelve dq_md5 products and the six science_md5 products with dx_px values. Run `python3 pixels.py CACHE_DIRECTORY` with numpy, scipy, astropy and Pillow. It writes two unmarked 512-pixel WebP stamps with a common tangent-plane approximation and asinh display stretch. Originals are unsmoothed in the measurement step.

The mask test uses the nearest integer WCS location on the named chip. Pixel coordinates are zero-based. dx_px and dy_px are the local registration offsets for the six paired frames. The retrospective score uses a Gaussian kernel of 0.78 arcsec sigma minus a normalized 3–5 arcsec annulus. The same 8–22 arcsec offset is applied across frames. Scores use median absolute deviation scaling and clipping at ±6. Of 20,000 offsets, 602 fail the all-frame edge cut. Zero of 19,398 exceed the six-frame score. The November-only result is zero of 20,000. This tests local background confusion after selection, not the false-positive rate of the original search. The full discovery search and centroid pipeline are outside this package.

## Reading the figures and checking the motion

The sky reference is the first F51 position in P11eNQ2 on 2021-04-10. The orbit panel uses the ITF-only elements at JD 2459314.500800741 TDB. It marks all 44 epochs, including candidate positions from the archive. For astrometric predictions use the dynamical calculation. The 68″ cutouts are DELVE exposures 1251777 and 1251803 in the i band. North is up and east is to the left. The overlays mark the measured positions.

The November motion compares the great-circle separation of the two measured positions with the separation of the two topocentric predictions. The May cross-night comparison uses the first exposure on each night (992564 and 993769), with both May 6 residuals checked separately. The same-night shifts over 79.4 s on 3 May and 79.1 s on 6 May are respectively 1.73 and 1.85 times the quadrature sum of the two positional errors. The six other DECam nights are single detections. All twelve 11 × 11 pixel checks in the retained sample were free of flagged pixels. The three known controls were 2008 UT245, 2012 KM31 and 2023 TJ94. These were targeted checks. The project did not measure blind recovery efficiency or end-to-end completeness.

## Catalog boundaries

Checks on 2026-12-13 HKT use UTC observation times. The MPCORB.gz download (SHA-256 e90f4b0769b849b9cdb1f3f35d482f48e5ba3683a7fc1ab6e7cf9b19666ed789) matched the previous project screen byte for byte. That screen covered 1,599,096 of 1,599,111 rows, excluding 12 hyperbolic and 3 out-of-range epochs. The JPL SBDB filter used a=2.82–2.88 au, e=0.08–0.13, i=9.6–10.2°, node=172–176° and perihelion argument=127–141°. A separate control window returned Ceres. A narrow element box cannot rule out a poorly determined orbit.

MPChecker used 2021 April 10.38 UT at F51, radius 15 arcmin and V limit 26. SkyBoT used 0.3° cones at F51 on 2021-04-10 09:06:51 UTC and W84 on 2023-11-03 07:14:29 UTC. WAMO status I and null designation apply only at query time. The legacy CND screens used earlier rounded positions. No same-day CND update is claimed. Pending and private reports are outside these checks.

With the astro-datalab client, run `python3 dad.py` for the [DAD DR2](https://datalab.noirlab.edu/data/decam-asteroid-database) exposure comparison. It queries public tables and compares the orphaned rows locally. This is a same-exposure check, not a search of all DAD tracks for earlier sightings.

The public ITF scan recovered the 32 input positions and found no additional record within the adopted 15″ search radius. The threshold is specific to this search. Original ITF night counts were 1, 1, 1, 2 and 1 in 2008, 2013, 2016, 2021 and 2022. For five apparitions the [MPC criteria](https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/acceptance-criteria/) also permit a second apparition with two nights. Either route addresses only the night distribution. SARC guidance is pending on the archival measurements.

In the April 2021 field, MPChecker and SkyBoT both returned (405102) 2002 AZ43, about 101″ away. SkyBoT placed 2023 TJ94 about 56″ from the candidate at the first November epoch. A separate JPL field query timed out and provided no evidence either way. On 12 December the earlier CND checks returned no matches for the retained exposures within 60 seconds and 10″. No poorly constrained orbit or unpublished linkage can be excluded solely from these results.

DAD DR2 contains 23,622 exposure rows ending on 2018-04-22. All 2,974,302 movobs rows joined to the exposure table. Of 999,424 addobs rows, 43,207 lacked an exposure match by dataset and expid. Their nearest angular separation from any retained DECam position was 5.55 degrees. The exposure comparison tests duplicate coverage only.

## Acknowledgments

The original astrometry is credited to the contributing survey teams through the Minor Planet Center. This work uses public observations at Cerro Tololo Inter-American Observatory, a program of NSF NOIRLab operated by AURA under a cooperative agreement with NSF. The Dark Energy Camera was constructed by the Dark Energy Survey collaboration. The images shown are DELVE observations, program 2019A-0305 (Drlica-Wagner), observer Clara Martinez-Vazquez. The manifest preserves PROPOSER and OBSERVER from the archive headers for each frame. Thanks to the NOIRLab Astro Data Archive and Astro Data Lab, Gaia and DPAC, the DESI Legacy Imaging Surveys, JPL and IMCCE.
