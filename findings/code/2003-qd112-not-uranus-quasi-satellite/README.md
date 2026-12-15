# Uranus and Neptune quasi-satellite census: code

Python 3 with rebound 5.2, numpy, scipy, jplephem, astropy, requests and matplotlib.
Analysis was AI-assisted.

## Inputs (fetched 2026-12-15)

- `data/sbdb_U.json`, `data/sbdb_N.json`: JPL SBDB query, all small bodies with heliocentric a in 17.5-21.0 au and 28.5-31.8 au.
- `data/Distant.txt`: MPC distant-object orbit file (adds 8 MPC-only objects).
- `data/sbdb_cov/*.json`: JPL SBDB orbit and covariance (`cov=mat`, `full-prec=1`) per object (`fetch_cov.py`).
- `data/de440s.bsp`: JPL DE440s.

## Steps

1. `python3 build_list.py` - union of the SBDB and MPC lists (276 objects).
2. `python3 make_states.py` - nominal barycentric states at JD 2461200.5 TDB (IAS15 from each orbit's epoch).
3. Nominal screen: `screen.py data/states_nominal.npz runs/nom_fwd.npz 50000 5` and the same with `-50000`;
   `run_classify.py runs/nom_fwd.npz runs/nom_bwd.npz runs/nom_class.json`.
4. `python3 fetch_cov.py; python3 make_clones.py 100` - nominal + 100 clones per object from the JPL covariance (234 objects have one).
5. Clone screen (q >= 5 au, 170 objects, 16,399 orbits): `SLIM=1 CHUNK=k/4 screen.py data/clones_hiq.npz runs/cl_fwd_k.npz 40000 10`
   and `... -15000 10` for k = 0..3, then `clone_summary.py runs/clone_summary.json runs/cl_fwd_0.npz runs/cl_bwd_0.npz ...`.
   Jupiter-crossers (q < 5 au, 64 objects, nominal + 30 clones): the same with `data/clones_loq.npz`.
6. Controls: `control.py OBJ P T` runs one object's clones with all planets (`base`), the host planet massless (`host`),
   Saturn massless (`6`) and Jupiter massless (`5`); `ctrl_stats.py OBJ P` gives the statistics; `plot_ctrl.py` plots them.
7. `encounters.py` - IAS15 run of one orbit with the Sun and all 8 planets as separate bodies, optional massless planet.
8. `fig_qd112.py out/figure.png` - figure.

## Model

`screen.py`: Sun with Mercury-Mars merged into it, Jupiter, Saturn, Uranus and Neptune (DE440s, ecliptic J2000,
barycentric), test particles, TRACE (dt 0.1 yr, pericentre mode PARTIAL_BS), samples every 10 yr (5 yr for the nominal screen).
`MSCALE=7:1e-6` scales Uranus's mass by 1e-6 (8 Neptune, 6 Saturn, 5 Jupiter); the system is moved to its centre of mass
after that, so a massless planet does not leave the frame drifting. Elements are barycentric, with mu = total mass in the model.

## Classifier (`qsclass.py`)

phi = lambda - lambda_planet (mean longitudes), smoothed with a running mean of exp(i phi) over 100 yr (Uranus)
or 170 yr (Neptune). A quasi-satellite (QS) episode is a stretch in which smoothed phi never passes 180 deg and crosses
0 at least three times (2 deg hysteresis), i.e. at least one full libration cycle about 0, with mean a within 3 % of the
planet's. It runs from the first to the last zero crossing. `ctrl_stats.py` also applies the criterion of Zenodo
24554629 (|phi| < 90 deg around the present, with turning points at 8 deg hysteresis).
