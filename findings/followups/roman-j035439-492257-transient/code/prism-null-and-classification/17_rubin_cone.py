"""Rubin (LSST) alert objects within 5 arcsec of positions, from the public ALeRCE broker (anonymous, read-only).
Control: C1049_T07 (149.940998 +2.395029) must return diaObject 171303966952914962.
usage: 17_rubin_cone.py <positions.csv with id,ra,dec> <out.csv>"""
import sys, json, datetime, numpy as np, pandas as pd, requests
API = "https://api-lsst.alerce.online/object_api/list_objects"; UA = {"User-Agent": "python-requests"}
c = pd.read_csv(sys.argv[1]); rows = []
c = pd.concat([pd.DataFrame([dict(id="CONTROL_C1049_T07", ra=149.940998, dec=2.395029)]), c[["id", "ra", "dec"]]], ignore_index=True)
for r in c.itertuples():
    t = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        q = requests.get(API, params=dict(ra=r.ra, dec=r.dec, radius=5.0, survey="lsst", page_size=50, page=1), headers=UA, timeout=(15, 90)); q.raise_for_status(); it = q.json()["items"]
        if not it: rows.append(dict(id=r.id, ra=r.ra, dec=r.dec, time=t, status="OK", n=0)); continue
        for o in it:
            sep = np.hypot((o["meanra"] - r.ra) * np.cos(np.radians(r.dec)), o["meandec"] - r.dec) * 3600
            rows.append(dict(id=r.id, ra=r.ra, dec=r.dec, time=t, status="OK", n=len(it), oid=o["oid"], sep=round(sep, 2), n_det=o.get("n_det"), first_mjd=o.get("firstmjd"), last_mjd=o.get("lastmjd"), cls=o.get("class_name"), prob=o.get("probability")))
    except Exception as e:
        rows.append(dict(id=r.id, ra=r.ra, dec=r.dec, time=t, status="FAILED %s" % str(e)[:60], n=-1))
o = pd.DataFrame(rows); o.to_csv(sys.argv[2], index=False); pd.set_option("display.width", 250); print(o.to_string(index=False))
