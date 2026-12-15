# 2026 RF64: an L5 Trojan of Mars outside the Eureka family

Everything quoted in `../../2026-rf64-mars-l5-trojan.md` is reproduced by `pipeline/run_all.sh`
(about 1.5 hours on 4 cores) and collected in `data/results.json`.

## Set-up

- Python 3.13 with `rebound` 5.2, `numpy`, `scipy`, `matplotlib`, `astropy`, `requests`, `pillow`.
- Run from `pipeline/`; inputs and outputs live in `../data/`.
- Network access is needed only for the optional refetch steps (JPL SBDB, JPL Horizons, MPC, Fink).

## Inputs (fetched 2026-12-15)

| file | what |
|---|---|
| `data/sbdb_a147_158.csv` | JPL SBDB orbits of all 3,188 catalogued asteroids with 1.47 < a < 1.58 au (the query's columns used here; `sbdb_to_csv.py` makes it from the raw JSON) |
| `data/planets_2461200.5.json` | Barycentric states of the Sun and the eight planet-system barycentres at JD 2461200.5 TDB (Horizons, DE441), with DE440 GMs |
| `data/sbdb_cov_followup.json` | JPL orbits and covariances of the 46 follow-up objects |
| `data/rf64_mpcorb.json` | MPC orbit and covariance of 2026 RF64 (mpc_orb, epoch MJD 61200) |
| `data/rf64_obs80.txt` | The 21 MPC observations of 2026 RF64 |
| `data/mpc_mars_trojans_2026-12-15.txt` | The MPC list of Mars Trojans as fetched |

## Steps

1. `prep_epoch.py`: brings every orbit to JD 2461200.5 TDB with IAS15.
2. `screen.py`: WHFast (4-day step), Sun and eight planet systems, all objects as test particles, ±20,000 yr,
   φ = λ − λ_Mars every 10 yr. Run again with Mars made massless (`mars_factor 0`) as the control.
3. `libration.py`, `classify2.py`: the libration test. A librating tadpole episode is a stretch where φ stays
   on one side (L4: 0-180°, L5: 180-360°) and its 150-yr running mean has at least 4 alternating turning points
   3° apart. Periods under 900 yr are treated as encounter noise (the known Trojans have 1,300-1,510 yr).
4. `classify.py`, `select_followup.py`: the first-pass cut that picked 46 objects for clones.
5. `clones.py`: 100 clones per object from the JPL covariance, plus the nominal (clone 0).
6. `clone_stats.py`, `states.py`: share of clones librating today, start and end of the present spell,
   and time spent in each 1:1 state.
7. `make_long_set.py`, `clones_mpc.py`: MPC-orbit clones and threefold-inflated JPL clones of 2026 RF64 for
   the ±200,000-yr runs.
8. `ias15_check.py`: the nominal orbit and 20 clones re-run with IAS15.
9. `horizons_check.py`: φ from JPL Horizons osculating elements, 1600-2500.
10. `fink_rf64.py`, `fink_coverage.py`: Rubin alerts along the predicted path (Fink LSST conesearch).
11. `fig.py`, `results.py`: figure and the collected numbers.

Large intermediate files (`*.npz`, about 1 GB) are not included; `run_all.sh` regenerates them.
