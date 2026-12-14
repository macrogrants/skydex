# Minimoon census: past and future temporary captures of catalogued asteroids

Python 3.11+ with `numpy`, `rebound` (5.2), `reboundx` (5.1) and `matplotlib`.

Planet and Moon states come from JPL DE421 through two old pure-Python packages that no longer
build with modern pip: download `de421-2008.1.tar.gz` and `jplephem-1.2.tar.gz` from PyPI
(`pip download --no-deps --no-binary :all: de421 jplephem==1.2`), unpack both, and copy the
`de421/` and `jplephem/` folders onto `PYTHONPATH`.

Inputs (all from the JPL SBDB API, fetched 2026-12-14):

- `orbits.txt` — current JPL orbit (epoch JD 2461200.5), arc, H and non-grav parameters of the 106
  objects with an Earth approach 1900-2200 in JPL CAD within 0.05 au at v∞ < 1.5 km/s
  (`cad.api?dist-max=0.05&date-min=1900-01-01&date-max=2200-01-01&v-inf-max=1.5`) or within
  0.15 au at v∞ < 0.8 km/s. 2020 OB7 and 2021 EN5 had no elements and are left out.
- `covel.txt` — the elements at the covariance epoch (near each object's observed arc).
- `cov.txt` — covariance matrices for the 14 objects that showed any capture.

Model: Sun, eight planets, Pluto, Earth and Moon as separate bodies (DE421 initial states),
REBOUND IAS15, Earth J2, solar GR, radial radiation pressure from JPL's A1, and optionally a
transverse drift standing in for A2. Capture test: two-body energy relative to the Earth-Moon
barycentre below zero while within 3 Hill radii (0.03 au), sampled every 0.5 d.

Run from an empty folder (outputs go to `./out/`):

    mkdir -p out
    for g in 0 1 2 3; do for d in -1 1; do python3 run_v2.py $g 4 $d; done; done   # census
    python3 summarize.py 'out/v2_*.pkl'
    python3 run_clones.py "2020 CD3" 1 200 42                    # 200 clones, A1 only
    python3 run_clones_rx.py "2006 RH120" 1 200 42               # 200 clones with A1 and A2
    python3 agg.py "2020 CD3=out/cl_2020_CD3_1.pkl" "2006 RH120=out/rx_2006_RH120_1.pkl"
    python3 run_a2fine.py "2020 CD3" 30 2484000 -2e-12,-1e-12,-5e-13,-2e-13,0,2e-13,5e-13,1e-12,2e-12
    python3 energy_detail.py "2020 CD3" 2467200 2468300          # 2044 window, nominal
    python3 energy_detail.py "2006 RH120" 2461900 2462100        # 2028 window, nominal
    python3 energy_detail.py "2024 PT5" 2460500 2460700          # reference
    python3 fig.py

Each clone run takes 5-15 minutes on one core. `results.json` lists every event in the write-up.
The capture windows were checked independently against JPL Horizons vectors (centre `500@3`,
12 h steps), which use JPL's own integrator, DE441 and the fitted non-gravitational model.

Note: with rebound 5.2.4, setting `N_active` and then adding many test particles before the first
`integrate` call mis-integrated particles past the 17th in one of our test set-ups. The scripts here
avoid that path; `run_multi` was checked particle-by-particle against single-particle runs.
