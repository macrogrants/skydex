# 2025 XN6: Earth quasi-satellite candidate

Python 3.11+ with `numpy`, `rebound` (5.2.4), `reboundx` (5.1.0), `jplephem` (2.24) and `matplotlib`.
Download JPL DE440s (`https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp`) and point the
`DE440S` environment variable at it (default: `../eph/de440s.bsp` relative to these scripts).

Inputs, all fetched 2026-12-15:

- Census: `https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=spkid,full_name,pdes,epoch,e,a,q,i,om,w,ma,tp,H,n_obs_used,data_arc,condition_code,first_obs,last_obs,moid,soln_date,A1,A2&sb-cdata={"AND":["a|RG|0.96|1.04"]}&full-prec=true`
  (1,568 objects; save as `sbdb_a096_104.json`).
- 2025 XN6: `https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2025%20XN6&cov=mat&full-prec=1&phys-par=1&ca-data=1&ca-body=Earth`
  (`sbdb_2025XN6.json`, JPL orbit 3, covariance epoch JD 2461028.5).
- Horizons elements for the independent check: `EPHEM_TYPE=ELEMENTS`, `CENTER='500@10'`, `REF_PLANE=ECLIPTIC`,
  1950-01-01 to 2400-01-01, 20-d steps, for `DES=2025 XN6;` and for `3` (Earth-Moon barycentre).
- MPC Isolated Tracklet File: `https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz`.

Angle used throughout: phi = lambda - lambda_EMB, heliocentric ecliptic mean longitudes (Omega + omega + M),
smoothed over one year. Libration classifier: a quasi-satellite phase is a run with |phi| < 60 deg in which phi
turns back at least once on each side of 0 deg (turning points found with a 2 deg hysteresis).

Run from an empty folder:

    mkdir -p out cl
    # census, nominal orbits, 1776-2326 (8 chunks x 2 directions), then the massless-Earth control
    for c in 0 1 2 3 4 5 6 7; do python3 screen.py sbdb_a096_104.json $c 8 1 300 out; python3 screen.py sbdb_a096_104.json $c 8 -1 250 out; done
    for c in 0 1 2 3 4 5 6 7; do python3 screen.py sbdb_a096_104.json $c 8 1 300 out massless; python3 screen.py sbdb_a096_104.json $c 8 -1 250 out massless; done
    python3 analyse_screen.py out scr_ > out/scr_eps.txt; python3 analyse_screen2.py out scr_; python3 analyse_screen2.py out scr_ml_
    python3 flag_new.py sbdb_a096_104.json out/scr_episodes2.json
    # 500 clones + nominal, 1799-2401, real and with Earth and Moon massless (4 chunks each)
    for c in 0 1 2 3; do for d in "1 2597997.25" "-1 2378482.0"; do
      python3 clones.py sbdb_2025XN6.json 500 2025 $c 4 $d cl; python3 clones.py sbdb_2025XN6.json 500 2025 $c 4 $d cl massless; done; done
    python3 analyse_clones.py cl 2025XN6 60; python3 analyse_clones.py cl 2025XN6_ml 60
    # Yarkovsky stand-in (201 clones, forward only)
    for a in -3e-12 -1e-12 1e-12 3e-12; do for c in 0 1; do python3 clones.py sbdb_2025XN6.json 200 7 $c 2 1 2597997.25 cl A2=$a; done; python3 analyse_clones.py cl 2025XN6_A2$(printf '%+.0e' $a) 60; done
    # checks and figure
    python3 check_horizons.py sbdb_2025XN6.json <horizons barycentric ecliptic vectors at a few dates>
    python3 horizons_check.py el_xn6.txt el_emb.txt
    python3 itf_match.py <horizons hourly geocentric ephemeris with 3-sigma ellipse, CSV> itf_2026-11-25_2026-12-15.txt 0.3
    python3 fig.py cl figure.png

The census takes about 5 minutes on 4 cores; each 125-clone chunk 1-2 minutes. `results.json` holds every number
in the write-up, and `census_flagged.json` every census episode found by the libration classifier, flagged
against the 2026 censuses (Alessi & Jedicke; Fenucci et al.) and the known quasi-satellites.

Note: with rebound 5.2.4, `N_active` is set before test particles are added; particle-by-particle checks against
single-particle runs agreed (e.g. 2.3471333 vs 2.3471334 au after 20 yr), and the full model matches JPL Horizons
positions of 2025 XN6 to within 4e-7 au through 2105.

AI-assisted: the census, integrations and write-up were done with an AI agent.
