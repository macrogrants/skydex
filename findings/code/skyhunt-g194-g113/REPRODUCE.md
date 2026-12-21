# Check the Skyhunt G194 and G113 links

## Setup

Use Python 3.12 in a clean virtual environment with a C compiler for [ASSIST](https://assist.readthedocs.io/en/latest/installation/). The tested packages are pinned below.

```sh
python -m pip install assist==1.2.3 rebound==4.6.0 astropy==8.0.3 astropy-iers-data==0.2026.12.14.0.39.43 pyerfa==2.0.1.5 scipy==1.18.1 numpy==2.5.5
```

Save the following public files alongside `catalog.json` and `reproduce.py`, preserving each filename.

- NASA/JPL [linux_p1550p2650.440](https://ssd.jpl.nasa.gov/ftp/eph/planets/Linux/de440/linux_p1550p2650.440) and [sb441-n16.bsp](https://ssd.jpl.nasa.gov/ftp/eph/small_bodies/asteroids_de441/sb441-n16.bsp)
- Minor Planet Center [ObsCodes.html](https://minorplanetcenter.net/iau/lists/ObsCodes.html)
- Minor Planet Center [itf.txt.gz](https://minorplanetcenter.net/iau/ITF/itf.txt.gz) (required)

The compressed MPC ITF snapshot with HTTP Last-Modified 2026-12-19 04:27:40 UTC (December 18 at 20:27:40 PST) has SHA-256 `f77d6734da767808c2317a97d437f6d3c5f4a4c280d1b6e2aa668a0c0919b09b`. The file hash above records provenance only. For the changing ITF, the script verifies digests of the 99 selected 80-column records and the retained tracklet IDs. A later archive can work if these records are identical. It also checks station coordinates and both JPL kernels. Use a contemporaneous copy if the live archive has changed.

## Refit and predict

Run `python reproduce.py` in this directory. Times in the source observations are UTC. The script integrates with ASSIST and REBOUND, starting near the supplied six-dimensional solution, and uses unweighted least squares in two tangent-plane coordinates. It checks radial residuals in arcseconds and emits a heliocentric equatorial ICRF vector in au and au/day at a JD TDB epoch. The viewer uses ecliptic J2000 elements.

| Candidate | Positions in fit | RMS | Maximum | Other positions | Other RMS | Other maximum |
|---|---:|---:|---:|---:|---:|---:|
| G194 | 45 | 0.2310 | 0.5347 | 14 | 0.3396 | 0.5691 |
| G113 | 31 | 0.1775 | 0.3282 | 9 | 0.3194 | 0.4843 |

Each test refits the retained tracklets after dropping one observing season. A gap longer than 237 days starts another season. Read the maximum of the five test maxima for each object. Expect 0.558″ and 0.535″, respectively. These are sensitivity tests after selection. Even the excluded observations could have influenced which links were pursued. Formal errors in semimajor axis assume independent per-coordinate scatter of 0.30″.

The catalog IDs combine survey label, station and local night (modified Julian day using observatory longitude and a noon boundary). Only the retained lists were submitted. One separately labeled series, C1EKJ75, shares a night and station with a retained G194 series. It adds no night.

The [MPC acceptance criteria](https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/acceptance-criteria/) describe how the MPC evaluates proposals. The reproduction code runs offline after data setup and does not submit observations.
