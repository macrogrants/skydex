# 2019 OE31: temporary capture by Jupiter, 2094-2107

AI-assisted analysis. Python 3 with rebound 5.2, numpy, astropy and matplotlib. Network access to
`ssd-api.jpl.nasa.gov` (SBDB) and `ssd.jpl.nasa.gov` (Horizons) is needed.

`bash run_all.sh WORKDIR` runs everything below in order (about 25 minutes on 4 cores).

## Steps

1. **Catalogue.** JPL SBDB query API: every asteroid and comet with Jupiter MOID < 1 au and
   2.7 < T_J < 3.3 (`sbdb_a.json`, `sbdb_c.json`; 27,041 objects with epochs after 1950 on 2026-12-15).
2. **Screen** (`screen.py`). Planets (Sun and the eight planet-system barycentres, DE441 via
   Horizons) at the earliest orbit epoch; every orbit is added at its own epoch (two-body phase to
   the nearest 12-day output) and carried to JD 2461400.5 with WHFast (dt = 4 d). From there,
   forward to 2350 and back to 1700. Every 12 days, each object within 1.5 Hill radii of Jupiter is
   logged with its Jovicentric distance and two-body energy. `candidates.py` lists objects bound
   inside the Hill sphere; `multi.py` lists objects with two or more Jovicentric minima within 15 years.
3. **Horizons check** (`make_hzlist.py`, `hz_classify.py`). For the 86 hits with condition code
   <= 6 and an event in 1895-2150, JPL Horizons vectors relative to the Jupiter barycentre
   (500@5), 2-day steps, 1900-2150. Horizons uses JPL's integrator, perturbers and any fitted
   non-gravitational terms.
4. **Capture criteria** (`tccount.py`). An episode is a continuous stay within 3 Hill radii
   (1.06 au). It is a capture if it contains two or more Jovicentric pericentres (sign changes of
   r-dot from - to +), as in the 2024 and 2025 MNRAS papers on Jupiter's temporary captures. I also
   report the time bound (two-body Jovicentric energy < 0) inside the Hill sphere, the classic test.
5. **Clones** (`clones.py`, `clone_stats.py`). Draws from the JPL SBDB covariance (e, q, tp, node,
   peri, i) at the covariance epoch, integrated with IAS15 with the Sun and eight planets as
   separate bodies. Jovicentric r, r-dot and energy are saved every 2 days inside the window.
   `jupiter0at:JD` sets Jupiter's mass to zero at that date (the control).
6. **Non-gravitational test** (`ngtest.py`). Radial and transverse accelerations with the g(r) law and
   A1, A2 that JPL fits for 129P (R0 = 5 au), at ±1 and ±10 times.
7. **Figure** (`fig.py`).

## Results

`results/clone_stats.txt` (clone statistics), `results/hz_classify.out` and `results/hzscan2.json`
(Horizons check of the 86 objects), `results/cands.json` and `results/multi.json` (screen hits),
`results/ngtest.out`, `results/*_r_percentiles.csv` (distance from Jupiter: nominal and 5/50/95%
of clones, and the share of clones bound, every 10 days) and `results/screen.out` (run times).
Inputs for the clone runs are in `inputs/` (JPL SBDB, queried 2026-12-15).
