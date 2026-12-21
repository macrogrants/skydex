Testing the three candidate associations

Run from the SkyDex checkout on Linux with a C compiler and Python 3.12.
Install numpy, scipy, astropy, astropy-iers-data, pyerfa and jplephem.
Download https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp into the checkout root.
The verifier checks the kernel SHA256 before use.
sh findings/code/mifflin-decam-subaru-links/replay.sh "$PWD/de440s.bsp"

Each folder contains positions.csv with UTC times and ICRS directions in degrees.
These are the only positions used in the fits. The MPC Isolated Tracklet File
(ITF) measurements retain the original observatory codes, identifiers and times.
reported.mpc contains previously reported observations. Do not report them again.
archive.psv contains only the DECam remeasurements and uses local tracking labels.
It is an analysis table without an MPC submission header. The catalog labels are
local references. H501461 is also one of the six identifiers in that association.

The script starts at each orbit.json barycentric state (ICRF, au and au/day).
It integrates a massless particle under the Sun and nine planetary system masses
using daily DE440s samples, a three-day RK4 step and a one-day step check. It
includes observatory displacement (MPC longitude and parallax constants, ERFA
rotation with polar motion set to zero), UTC to TDB conversion and light time.
It minimizes unweighted east and north tangent-plane residuals. Radial RMS is
sqrt(mean(east^2 + north^2)) in arcseconds. Compare the refits and the results
after dropping one UTC night at a time. These tests start from the selected
solution. They are retrospective and do not measure a false-association rate.
The orbital elements in catalog.csv are heliocentric, ecliptic J2000, with a
separate epoch in JD TDB for each row. Extra digits are for reproduction only.

Archive provenance and checks

For each DECam row see exposures.csv for the product, CCD, midtime, filter,
program, astrometric correction and local image diagnostics. Retrieve the
public calibrated product using its official_md5 at
https://astroarchive.noirlab.edu/api/retrieve/<official_md5>/ .
Use the corresponding CCD and local WCS correction. field-stars.csv lists the
Gaia DR3 references and fit residuals. Positions use an epoch-corrected local
astrometric solution and a point-spread function allowing for motion. The
supplied code replays the orbits from the measured positions. It does not
automatically repeat the pixel reductions or the original archive search.
The 86a crops are 10.5 arcsec wide, north up and east left. Each is recentered
on its measured source. Use motions.csv to compare the endpoint displacements.
Local control statistics in controls.csv and exposures.csv measure contrasts
with nearby locations. They are not global false-alarm probabilities.

comparison-only.csv lists extra comparison measurements excluded from the fits.
omissions.csv gives screening-stage leave-one-night-out diagnostics. Small
differences from the replay reflect numerical choices. alternatives.csv for
H501461 ranks the tested July 2015 combinations against the same 2016 data.
The finite list is not an exhaustive search of possible orbits. The SkyBoT
snapshots and JPL screen document selected epochs and neighbors, including
comparison epochs beyond the fitted arcs. They cannot exclude other unpublished
links, uncertain ephemerides or pending submissions.

Data and services

https://minorplanetcenter.net/  ITF, observation status and station codes
https://astroarchive.noirlab.edu/  public DECam products
https://datalab.noirlab.edu/  NOIRLab Source Catalog DR2
https://gea.esac.esa.int/archive/  ESA Gaia DR3 and DPAC
https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html  JPL Small-Body Database
https://ssp.imcce.fr/webservices/skybot/  IMCCE SkyBoT
