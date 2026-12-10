# unqueried-catalogue-crossmatch: how the tables were made

Python 3.9+, `requests`; `astropy` only for `ls10_viewer.py`. Run from the repository root.

Environment: `FASHI_CATALOG` (default `findings/code/fashi-zoa-465-galaxies/catalog.csv`), `XMATCH_WORKDIR` (default `./xmatch_work`; raw answers go to `out/raw`, `out/whole`, parsed answers to `out/res`, tables to `out/tables`).

Order used on 2026-12-10 UTC:

1. `python3 runner.py jobs1.txt idia` (and `jobs2.txt` ... `jobs6.txt`; second argument is the VizieR mirror: `idia`, `cfa` or `cds`). Each line of a job file is `table which radius_arcsec`. `CHUNK=<n>` sets positions per request. `OFFSET_ARCSEC=180` with `jobs_off.txt` / `jobs_off2.txt` reruns SDSS DR16 and APM-North at positions shifted north (chance-rate control).
2. `python3 whole.py jobsW.txt` and `jobsW2.txt`: downloads small catalogues whole and matches locally out to 600 arcsec (`MIRROR=cfa` to switch mirror).
3. `python3 ned_dl.py`, `python3 simbad.py`, `python3 gaia_dr4.py`, `python3 gaia_dr4_offset.py`.
4. `python3 ls10_viewer.py` and `python3 wxscos_filter.py` (run on a machine with room for the WISExSCOS bulk file; copy their JSON output into `out/res`).
5. `python3 lit_match.py` (expects the arXiv e-print sources of 2604.09082, 2404.07636, 2604.14699, 2609.24060 unpacked under `dl/src/<id>/`).
6. `python3 analyse.py` writes the tables in `tables/`.

A request counts as answered only if the control positions sent in the same request returned rows, the number of `#Constraint` blocks equals the number of positions sent, and no error line is present (`vz.py`). `gaia_up.py` (upload join) and `meta_probe.py` are kept for the record; the upload joins all timed out (HTTP 408).

Requests carry a generic User-Agent and no contact details.
