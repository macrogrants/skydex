"""Novelty checks for the vetted sources: is there any catalogued object at the position?
Services (read-only public queries, generic client, positions only):
  SIMBAD  : TAP cone, 30 arcsec, any object (CfA mirror first, CDS second)
  NED     : TAP cone, 30 arcsec, any object
  VizieR  : cone, 2 arcsec, in Milliquas v8, unWISE, CatWISE2020, AllWISE, Pan-STARRS1, DES DR2, VHS DR5 and Gaia DR3 (CfA mirror first)
Each service is first asked for a position where the answer is known (the z = 7.08 quasar ULAS J1120+0641, 170.00617 +6.69008);
if that control fails the service is recorded as NOT CHECKED.
usage: 17_novelty.py <list.csv with cid,ra,dec> <out prefix>
output: <out>_novelty.csv (one row per source and service), <out>_novelty_log.txt"""
import sys, io, re, time, datetime, numpy as np, pandas as pd, requests
S = requests.Session(); S.headers["User-Agent"] = "python-requests"
C = pd.read_csv(sys.argv[1]); outp = sys.argv[2]
CTRL = (170.00617, 6.69008)
def tap(eps, adql, both):
    for ep in eps:
        try:
            data = dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", request="doQuery", lang="adql", format="csv", query=adql, QUERY=adql) if both else dict(request="doQuery", lang="adql", format="csv", query=adql)
            r = S.post(ep, data=data, timeout=60)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text)), ep
        except Exception: pass
    return None, None
def simbad(ra, dec, rad):
    return tap(["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"],
               "SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (ra, dec, rad / 3600), False)
def ned(ra, dec, rad):
    return tap(["https://ned.ipac.caltech.edu/tap/sync"],
               "SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.6f)) = 1" % (ra, dec, rad / 3600), True)
VIZ = "VII/294,II/363,II/365,II/328,II/349,II/371,II/367,I/355/gaiadr3"      # Milliquas v8, unWISE, CatWISE2020, AllWISE, Pan-STARRS1, DES DR2, VHS DR5, Gaia DR3
def vizier(ra, dec, rad):
    """tables among VIZ with at least one row within rad arcsec (the all-catalogue cone returns nothing from the mirror within its time limit)"""
    for host in ("https://vizier.cfa.harvard.edu", "https://vizier.cds.unistra.fr"):
        try:
            r = S.get(host + "/viz-bin/asu-tsv", params={"-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%g" % rad, "-out.max": "3", "-out": "_r", "-source": VIZ}, timeout=120)
            if r.status_code != 200 or "#INFO" not in r.text: continue
            seps = re.findall(r"^\s*(\d+\.\d+)\s*$", r.text, flags=re.M)          # one line per matched row (all listed tables merged): its distance
            return pd.DataFrame(dict(table=["row at %s arcsec" % v for v in seps])), host
        except Exception: pass
    return None, None
SERV = [("SIMBAD", simbad, 30.0, "main_id"), ("NED", ned, 30.0, "prefname"), ("VizieR (Milliquas v8, unWISE, CatWISE2020, AllWISE, Pan-STARRS1, DES DR2, VHS DR5, Gaia DR3)", vizier, 2.0, "table")]
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log = []; rows = []
for name, fn, rad, col in SERV:
    c, ep = fn(CTRL[0], CTRL[1], rad)
    ok = c is not None and len(c) > 0
    log.append("%s  UTC %s  control (ULAS J1120+0641 position, r = %g arcsec): %s" % (name, now(), rad, "FAILED -> NOT CHECKED" if not ok else "%d rows via %s: %s" % (len(c), ep, "; ".join(map(str, c[col].head(8))))))
    for t in C.itertuples():
        if not ok: rows.append(dict(cid=t.cid, service=name, radius_arcsec=rad, status="NOT CHECKED", n=np.nan, objects="")); continue
        d, ep = fn(t.ra, t.dec, rad); time.sleep(0.5)
        if d is None: rows.append(dict(cid=t.cid, service=name, radius_arcsec=rad, status="NOT CHECKED (query failed)", n=np.nan, objects="")); continue
        desc = ""
        if len(d) and "ra" in d:
            sep = 3600 * np.hypot((d.ra - t.ra) * np.cos(np.radians(t.dec)), d.dec - t.dec)
            desc = "; ".join("%s (%.1f arcsec%s)" % (a, s, ", " + str(o) if o == o else "") for a, s, o in sorted(zip(d[col], sep, d.iloc[:, 3]), key=lambda v: v[1]))
        elif len(d): desc = "; ".join(d[col])
        rows.append(dict(cid=t.cid, service=name, radius_arcsec=rad, status="checked", n=len(d), objects=desc))
    pd.DataFrame(rows).to_csv(outp + "_novelty.csv", index=False)
open(outp + "_novelty_log.txt", "w").write("\n".join(log) + "\n"); print("\n".join(log))
R = pd.DataFrame(rows); print(R.to_string(index=False, max_colwidth=150))
