# 2012 YY6 as a Mars quasi-satellite: reproduction

Needs Python 3 with numpy, rebound (5.x) and jplephem. Download the JPL planetary ephemeris next to the scripts:

    curl -O https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp

Then:

    python3 clones.py "2012 YY6" M 200 1000 yy6.npz      # 200 covariance clones, 1014-3014, MERCURIUS 1-day step
    python3 qs_phase.py yy6.npz 60                       # interval with |lambda - lambda_Mars| < 60 deg

Options used for the robustness runs: `--scale 3` (covariance inflated threefold), `--moon` (Earth and Moon as separate bodies), `--dt 0.5` (half step).
`clones.py` fetches the orbit and covariance from the JPL SBDB API on first use and caches it beside the script.
