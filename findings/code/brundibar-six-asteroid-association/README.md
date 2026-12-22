# A reproducible test of six candidates near (79354) Brundibar

The question is whether the evidence warrants removing one specific asteroid from a list of six candidates. The candidates were chosen in an exploratory archive search. These calculations do not establish a common origin, breakup date, discovery priority or membership odds.

## Quick check

Run `python3 check.py` from this directory using Python 3 without optimization. No downloads or additional packages are required. This rebuilds the orbit links, checks the separation against the nearest listed outsider, ranks saved groups, verifies the ten earlier AstDyS pairings and recomputes the angular scores at each selected window from the orbital angles. The checker uses archived minima for each block of 100 samples to find the global minimum. The full scan of the intervals between stored windows requires the trajectories. Run `python3 phase/check.py` and, with NumPy, `python3 phase/screen_test.py` for the separate five-dimensional diagnostic.

## What the scores mean

The catalog distance is the conventional velocity-like metric. With m the pair mean of proper a in au, its square is (29784.69183²/m) times [1.25 (Δa/m)² + 2 (Δe)² + 2 (Δsin i)²]. Connect any pair within a threshold. L is the smallest threshold connecting the six by chains. G is the first outside edge. Both are metric scales in m/s, unrelated to measured ejection velocities. A scan retained every distinct isolated set of exactly six formed by 12 m/s within 2.05 < a < 3.28 au. Ranking G/L is retrospective. The reductions use overlapping observations. For a full re-enumeration using the original snapshots, run `python3 rescan.py all.syn proper_catalog24.tab`. Input hashes are enforced in the code. The faster check relies on extracted tables.

For each date, wrap each pairwise difference in longitude of the ascending node and longitude of perihelion to ±180°. Take the root mean square across both angles and all unordered pairs. A separate score measures a held-out body against five others using ten differences. Smooth each score with a centered median over 41 samples spanning about 20 kyr. Ignore incomplete edge windows. Each group chooses the minimum over the scan unless a date was fixed using the other five. A favorable omission can result from optimizing six alternatives and many dates. With all dates free there is no common epoch implied by a row of the chart.

In omissions.csv, T is a positive lookback in Myr and R is a spread. R5_at_T6 compares a five at the six-body date. holdout_at_T5 evaluates the omitted body at the date selected without it. The alternative vector score is 1,000 times the RMS pair distance of the concatenated orbit-normal and eccentricity vectors. It is dimensionless. All 10, 20, 50 and 100 kyr choices are retained. The successful alignment of angular coordinates would still leave position along the orbit, collision geometry and ejection speeds untested.

## Model key

* base12 and step10 use WHFast with Venus through Neptune and Mercury folded into the central mass. cv12, cv10 and cv8 add Ceres and Vesta at 12, 10 and 8 days. Their disagreement tests numerical sensitivity. These are Newtonian approximations with rounded masses, no general relativity, other massive asteroids omitted and massless targets.
* rev12 uses positive 12-day MERCURIUS steps after reversing velocities, then restores the velocity signs for the output. This is the preferred close-encounter calculation. hyb12 uses direct negative steps and is included for sensitivity only. In REBOUND 4.4.10 the latter has smaller switching radii. Passage logs are linear chord warnings. No encounter geometry over millions of years is verified.
* cov10 perturbs each JPL orbit by one seeded normal draw through the full covariance at the solution epoch, transporting differentials to the common epoch with IAS15. spinA and spinB pair opposite perturbations and opposite drifts, scaled by 0.0002 × 10^(0.2(H−18)) × cos(obliquity) au/Myr. A single random cosine per body is used. mix_cv10.csv and mix_spin12.csv recombine two tracks per object in all 64 ways on each shared gravity background. These repeated tracks cannot give membership probabilities.
* target12 and target10 hold all but one object nominal. The forward rates for 533837 are 0, −0.00010 and +0.00010 au/Myr. For 824553 they are 0, +0.00007 and −0.00007. The two angular discrepancies and local precession gradients suggested the signs and sizes. Velocity adjustments approximate constant drift at 1 kyr intervals starting after the initial output. Use the zero tracks in the same run to control for coordinate refresh. The two targets get different five-body dates. The shorter step repeats the test following inspection of the first result. The joint tables allow a free date and are secondary. Track numbers 2/6/7 and 5/8/9 correspond to zero/suggested/opposite.
* combined12 and combined10 use the velocity-reversed hybrid with matched zero and ±0.00010 au/Myr alternatives for 533837. draw12 repeats that comparison for one perturbed initial orbit per body, the same covariance draw as cov10. The step is 12 days for draw12. Alternates share the perturbed starting state. Coordinates and switching radii are recomputed at the 1 kyr refreshes. The other five select their own date in each background. Because even refreshes can affect the numerical history, the control is internal to each run. The original rev12 supplies the first hybrid row of the figure. The last three rows show the zero-drift controls for combined12, combined10 and draw12. combined.csv includes all three scenarios, including every possible five, and combined_windows.csv gives the fixed-date angles. These later tests followed inspection of the earlier solutions.
* ref1270, ref81291 and ref16126 use the 12-day planet plus Ceres/Vesta model for 1 Myr on six-member subsets or groups from Datura, FIN 2100 and FIN 2096. Their orbits, ages and uncertainties differ. These controls illustrate possible improvements after selecting an omission. They do not calibrate a rejection threshold.

## Full numerical rerun

Use Linux with GCC, Python 3.12, NumPy 2.5.5, SciPy 1.17.0, REBOUND 4.4.10, jplephem 2.24 and Matplotlib 3.10.8. Start in a working copy of this directory. The long integrations can take hours. Each run overwrites files bearing its label. Even small numerical changes can alter encounter sequences. Keep the supplied tables for comparison.

```bash
mkdir -p runs analysis
gcc -O3 -std=c99 -fPIC -shared -I"$(python3 -c 'import rebound,pathlib;print(pathlib.Path(rebound.__file__).parent)')" passages.c -o passages.so -lm
curl -fLsS https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp -o inputs/de440s.bsp
echo 'c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2  inputs/de440s.bsp' | sha256sum -c -
(cd inputs && python3 extended_run.py base12 12 && python3 extended_run.py step10 10 && python3 extended_run.py cv 12 && mv base12.npz step10.npz ../runs/ && mv cv.npz ../runs/cv12.npz)
python3 run.py cv10 10 errors 5000000
python3 run.py cv8 8 nominal 5000000
python3 run.py hyb12 12 hybrid 5000000
python3 run.py rev12 12 reverse 5000000
python3 run.py spin12 12 recoil 5000000
python3 run.py target12 12 target 5000000
python3 run.py target10 10 target 5000000
python3 run.py anchors 12 control 1000000
python3 combined.py combined12 12 drift 5000000
python3 combined.py combined10 10 drift 5000000
python3 combined.py draw12 12 draw 5000000
python3 measure.py
python3 second.py
python3 measure_combined.py
python3 make_lean.py
python3 check.py
python3 scorecard.py comparison.png
```

## Thermal plausibility

Run `python3 physics/thermal.py six.csv` to check whether the assumed drift rates are attainable in a linear spherical model for example physical parameters. See physics/thermal.md. Spin, size, density, surface properties and drift have not been independently measured here.

## Archives and credit

* [AstDyS](https://newton.spacedys.com/astdys/index.php?pc=5) provides [all.syn](https://newton.spacedys.com/~astdys2/propsynth/all.syn), [numb.near](https://newton.spacedys.com/~astdys2/propsynth/numb.near), its [input log](https://newton.spacedys.com/~astdys2/propsynth/numb.prta), [all.famrec](https://newton.spacedys.com/~astdys2/propsynth/all.famrec) and [osculating elements](https://newton.spacedys.com/~astdys2/catalogs/) including the MJD 61200 massive asteroid inputs. Run `python3 predecessors.py numb.near` on the July 2025 snapshot. Its sigma column is a catalog distance. The [MPC designation list](https://minorplanetcenter.net/iau/lists/NumberedMPs820001.html) links 824553 to 2017 BQ94.
* [Nesvorný HCM families PDS v2.0](https://doi.org/10.26033/5hyq-6k90) includes proper_catalog24.tab in the [archive](https://sbnarchive.psi.edu/pds4/non_mission/ast.nesvorny.families_V2_0.zip). The [young-family paper](https://arxiv.org/abs/2508.00753) §§2.2–2.4 and 3.5 explains the five-dimensional search. Also see the [pre-Rubin census](https://doi.org/10.3847/1538-4365/ae4bd4). Unavailable original Proper25 membership files limit the prior-work check.
* [JPL SBDB](https://ssd-api.jpl.nasa.gov/doc/sbdb.html) supplied orbit elements and covariances from queries with sstr set to each number, cov=mat, full-prec=true, phys-par=true and alt-des=true. Use the bundled snapshot for JD 2461200.5. New queries can return updated orbits. Starting planetary states use DE440s. [REBOUND](https://rebound.readthedocs.io/) supplies the integrators.

## Source data and reuse

The numerical inputs in `inputs/sbdb*.json` are extracts for the numbered bodies in `six.csv`. They retain the JPL orbit solution ID, common epoch, six elements with uncertainties, covariance reference epoch and elements, covariance matrix and absolute magnitude. Distances are in au, times in Julian days, and angles in degrees. Use the [SBDB query for Brundibar](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=79354&cov=mat&full-prec=true&phys-par=true&alt-des=true) as a template, replacing the number for each asteroid. The two orbit catalogs share observations. Their agreement is a robustness check.

Credit the original survey teams, the Minor Planet Center, AstDyS, NASA/JPL and the PDS Small Bodies Node as applicable. Repository licenses cover the contributions made here. Original archive records remain subject to their source terms.
