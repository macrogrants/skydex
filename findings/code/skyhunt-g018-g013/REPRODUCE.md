# Check the Skyhunt G018 and G013 links

## Setup

Use Python 3.12 in a clean virtual environment with a C compiler for [ASSIST](https://assist.readthedocs.io/en/latest/installation/). The tested packages are pinned below.

```sh
python -m pip install assist==1.2.3 rebound==4.6.0 astropy==8.0.3 astropy-iers-data==0.2026.12.14.0.39.43 pyerfa==2.0.1.5 scipy==1.18.1 numpy==2.5.5
```

Save the following public files alongside `catalog.json` and `reproduce.py`, preserving each filename.

- NASA/JPL [linux_p1550p2650.440](https://ssd.jpl.nasa.gov/ftp/eph/planets/Linux/de440/linux_p1550p2650.440) and [sb441-n16.bsp](https://ssd.jpl.nasa.gov/ftp/eph/small_bodies/asteroids_de441/sb441-n16.bsp)
- Minor Planet Center [ObsCodes.html](https://minorplanetcenter.net/iau/lists/ObsCodes.html)
- Minor Planet Center [itf.txt.gz](https://minorplanetcenter.net/iau/ITF/itf.txt.gz) if the catalog omits MPC80 observations

The compressed MPC ITF snapshot dated 2026-12-18 23:27 UTC has SHA-256 `f6c7a4cff32aee06c4ab1e282d444c53b0b92cc340e6f8415e21982aafaec363`. The archive is mutable. A newer copy works if it still contains the same 93 positions. The script checks their digests and the selected tracklets, site coordinates and both JPL kernels. Use a contemporaneous copy if the live archive has changed.

## Refit and predict

Run `python reproduce.py` in this directory. Times in the source observations are UTC. The script integrates with ASSIST and REBOUND, starting near the supplied six-dimensional solution, and uses unweighted least squares in two tangent-plane coordinates. It checks radial residuals in arcseconds and emits a heliocentric equatorial ICRF vector in au and au/day at a JD TDB epoch. The viewer uses ecliptic J2000 elements.

| Candidate | Positions in fit | RMS | Maximum | Other positions | Other RMS | Other maximum |
|---|---:|---:|---:|---:|---:|---:|
| G018 | 32 | 0.1474 | 0.3407 | 8 | 0.5544 | 0.9730 |
| G013 | 38 | 0.2251 | 0.7422 | 15 | 0.2827 | 0.4957 |

Each season test starts from the proposed set alone, removes one season and predicts the removed measurements. A gap longer than 237 days starts another season. The single-night seasons remain outside every fit. These are sensitivity tests after selection. All observations could influence which candidates were chosen. The formal semimajor-axis errors in the catalog assume independent 0.30 arcsecond scatter in each coordinate and omit correlated errors.

## Separate image check

The three CTIO images in `decam.json` were retrieved from the [NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/) by exposure name. Use CCD 8 of exposures 579490, 579491 and 579492. The table gives frame digests, UTC midpoints, Gaia DR3 reference counts, centroid pixels, measured sky coordinates and G018 predictions. For the displacement, subtract the first measured RA and declination from the last, scale the RA difference by the cosine of declination, and convert degrees to arcseconds. Repeat with the predicted positions and compare the two vectors. The images were selected using the candidate orbit. The plate fit and centroid extraction are separate from the orbit script. None of these positions entered the identification request.

The [MPC acceptance criteria](https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/acceptance-criteria/) describe how the MPC evaluates identifications. No script here contacts the MPC or transmits data.

## Tracklet labels

Each catalog ID combines the survey label, station and local night. The number after the final colon is the night in modified Julian days, computed using the observatory longitude and a noon boundary. Two Pan-STARRS 2 nights occur for both candidates. On each, the survey labels and sky positions differ. The loader checks complete IDs for uniqueness.
