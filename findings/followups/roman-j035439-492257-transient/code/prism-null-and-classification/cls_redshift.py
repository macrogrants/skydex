"""Redshift look-ups not covered by code/archives/coverage.py: NOIRLab Astro Data Lab TAP (anonymous, read-only)
  - Legacy Surveys DR10 photo-z (ls_dr10.photo_z; DECam footprint)  and DR9 photo-z (ls_dr9.photo_z; includes BASS/MzLS north)
  - DESI DR1 redshifts (desi_dr1.zpix)
usage: cls_redshift.py <positions.csv> <out.csv> [radius_arcsec=6]
Each table's query path is first run at a control position where rows must exist; a table whose control fails is reported as
'not checked' for every object.  Requests carry a generic User-Agent and only coordinates."""
import sys, io, time, numpy as np, pandas as pd, requests
TAP = "https://datalab.noirlab.edu/tap/sync"; UA = {"User-Agent": "python-requests"}
def tap(adql, timeout=180):
    for k in range(4):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), headers=UA, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text))
            import re as _re; m_ = _re.search(r"QUERY_STATUS[^>]*>(.*?)</INFO>", r.text, _re.S)
            err = "HTTP %d %s" % (r.status_code, (m_.group(1) if m_ else r.text)[:160].replace("\n", " "))
        except Exception as e: err = repr(e)[:120]
        time.sleep(3)
    raise RuntimeError(err)
Q = dict(
    ls_dr10="SELECT t.ls_id, t.ra, t.dec, t.type, t.mag_r, t.mag_z, p.z_phot_median, p.z_phot_l68, p.z_phot_u68, p.z_spec FROM ls_dr10.tractor AS t JOIN ls_dr10.photo_z AS p ON t.ls_id=p.ls_id WHERE 't'=Q3C_RADIAL_QUERY(t.ra,t.dec,%.6f,%.6f,%.6f)",
    ls_dr9="SELECT t.ls_id, t.ra, t.dec, t.type, t.mag_r, t.mag_z, p.z_phot_median, p.z_phot_l68, p.z_phot_u68, p.z_spec FROM ls_dr9.tractor AS t JOIN ls_dr9.photo_z AS p ON t.ls_id=p.ls_id WHERE 't'=Q3C_RADIAL_QUERY(t.ra,t.dec,%.6f,%.6f,%.6f)",
    desi_dr1="SELECT targetid, mean_fiber_ra AS ra, mean_fiber_dec AS dec, z, zerr, zwarn, spectype FROM desi_dr1.zpix WHERE 't'=Q3C_RADIAL_QUERY(mean_fiber_ra,mean_fiber_dec,%.6f,%.6f,%.6f)")
CTRL = dict(ls_dr10=(150.10, 2.20, 20), ls_dr9=(200.0, 50.0, 30), desi_dr1=(150.10, 2.20, 60))
if __name__ == "__main__":
    pos = pd.read_csv(sys.argv[1], dtype={"id": str}); out = sys.argv[2]; rad = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
    ok = {}
    for k, (ra, dec, r) in CTRL.items():
        try: t = tap(Q[k] % (ra, dec, r / 3600)); ok[k] = len(t) > 0; print("control %s: %d rows at %.2f %+.2f (%d arcsec)" % (k, len(t), ra, dec, r), flush=True)
        except Exception as e: ok[k] = False; print("control %s FAILED: %s" % (k, e), flush=True)
    rows = []
    for p in pos.itertuples():
        for k in Q:
            if k == "ls_dr10" and p.dec > 34: rows.append(dict(id=p.id, table=k, status="n/a (outside DECam footprint)")); continue
            if not ok[k]: rows.append(dict(id=p.id, table=k, status="not checked (control query failed)")); continue
            try:
                t = tap(Q[k] % (p.ra, p.dec, rad / 3600))
                if not len(t): rows.append(dict(id=p.id, table=k, status="none within %.0f arcsec" % rad)); continue
                t["sep"] = np.hypot((t.ra - p.ra) * np.cos(np.radians(p.dec)), t.dec - p.dec) * 3600
                for r in t.sort_values("sep").itertuples(): rows.append(dict(dict(id=p.id, table=k, status="found"), **{c: getattr(r, c) for c in t.columns}))
            except Exception as e: rows.append(dict(id=p.id, table=k, status="not checked (query failed: %s)" % str(e)[:80]))
        print(p.id, [(r["table"], r["status"], r.get("sep")) for r in rows if r["id"] == p.id][:6], flush=True)
        pd.DataFrame(rows).to_csv(out, index=False)
