# Check the Skyhunt G057 link

## Setup

Use Python 3.12 in a clean virtual environment with a C compiler for [ASSIST](https://assist.readthedocs.io/en/latest/installation/). The tested packages are pinned below.

```sh
python -m pip install assist==1.2.3 rebound==4.6.0 astropy==8.0.3 astropy-iers-data==0.2026.12.14.0.39.43 pyerfa==2.0.1.5 scipy==1.18.1 numpy==2.5.5
```

Save the following public files alongside `catalog.json` and `reproduce.py`, preserving each filename.

- NASA/JPL [linux_p1550p2650.440](https://ssd.jpl.nasa.gov/ftp/eph/planets/Linux/de440/linux_p1550p2650.440) and [sb441-n16.bsp](https://ssd.jpl.nasa.gov/ftp/eph/small_bodies/asteroids_de441/sb441-n16.bsp)
- Minor Planet Center [ObsCodes.html](https://minorplanetcenter.net/iau/lists/ObsCodes.html)
- Minor Planet Center [itf.txt.gz](https://minorplanetcenter.net/iau/ITF/itf.txt.gz) (required)

The compressed ITF snapshot used here has SHA-256 `31b91bb226b7cde2031ed8bf33d7fd915bf41b0626adb514a74b16f577bba179` (HTTP Last-Modified December 21, 2026, 00:27 UTC, or December 20 at 16:27 PST). The snapshot hash records provenance. The script checks the 55 selected records, the list of retained tracklets, station coordinates and both JPL kernels. If tracklets leave the live archive, use a contemporaneous copy.

## Refit and predict

Run `python reproduce.py` in this directory with assertions enabled. The script starts near the supplied solution, integrates the orbit with ASSIST and REBOUND, then minimizes unweighted residuals in two tangent-plane coordinates. It outputs a heliocentric ICRF state in au and au/day at the given JD TDB epoch. The viewer uses ecliptic J2000 elements. The source observation times are UTC. The number at the end of each ID denotes local observing night, using observatory longitude and a noon boundary.

| Sample | Positions | Radial RMS | Largest error |
|---|---:|---:|---:|
| Submitted tracklets | 44 | 0.1869″ | 0.3759″ |
| Additional tracklets | 11 | 0.3744″ | 0.5738″ |

The additional tracklets are TEBC03F and P10hzQs from single nights in 2012 and 2015, and C9HPKX2 from a second station on September 19, 2023. They do not enter the fit or the proposal. The formal semimajor axis uncertainty in the catalog assumes independent 0.30″ errors per coordinate.

A gap longer than 237 days starts a new season. Each trial fits the other five seasons using the same starting estimate. In chronological order the six largest errors per omitted season should round to 0.353″, 0.369″, 0.363″, 0.315″, 0.457″ and 0.260″. These tests measure sensitivity after candidate selection.

## Scope of the catalog check

The separate [MPCORB](https://minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz) screen used SHA-256 `b1de1ca45ad8764643346130e0c6be084e5c041eb67ad849b21345f66a08357b`. At each catalog orbit’s epoch we kept neighbors within 0.075 au in position or 0.5° in geocentric direction. Of 1,602,447 entries, 269 reached the full comparison. None had an RMS of 60″ or better across all 44 positions or stayed within 30″ for a complete submitted tracklet. This screen uses nominal orbits and can miss uncertain matches.

The script reproduces the orbit and season tests. The original search and the catalog check are separate. The script has no submission step.
