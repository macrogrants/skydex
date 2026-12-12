#!/usr/bin/env python
"""AAVSO VSX live API cone (5 arcsec) around every object of the Skydex draft tables, one request at a time, generic client name,
coordinates only.  Control first: V1580 Her (= M13 V55) must be returned.  The API refused scripted requests (HTTP 403) on 2026-12-11
and answered on 2026-12-12.  Output: work/m13/results/xmatch_vsx_live.csv and a line in work/m13/ext/query_log_retry.txt"""
import os, sys, time, datetime, requests, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
H = {"User-Agent": "astro-catalogue-check/1.0"}; RAD = 5.0
def cone(ra, dec, rad=RAD):
    r = requests.get("https://vsx.aavso.org/index.php", params=dict(view="api.list", ra=f"{ra:.6f}", dec=f"{dec:.6f}", radius=f"{rad / 3600:.6f}", format="json"), headers=H, timeout=40)
    if r.status_code != 200: return None
    j = r.json().get("VSXObjects", {}); o = j.get("VSXObject", []) if isinstance(j, dict) else []
    return [f"{x.get('Name')} ({x.get('VariabilityType')}, P={x.get('Period')})" for x in o]
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
c = cone(250.452012, 36.437174); ok = bool(c) and any("V1580 Her" in x for x in c)
log = open(os.path.join(ROOT, "work/m13/ext/query_log_retry.txt"), "a")
log.write(f"{now()}\tAAVSO VSX live API control (V55)\t{'PASSED' if ok else 'FAILED'}: {c}\n")
if not ok: sys.exit("control failed: " + str(c))
rows = []
for f in sys.argv[1:]:
    T = pd.read_csv(f)
    for r in T.itertuples():
        try: m = cone(r.ra, r.dec)
        except Exception as ex: m = None
        rows.append(dict(table=os.path.basename(f), name=r.name, ra=r.ra, dec=r.dec, utc=now(), status="ok" if m is not None else "FAILED", n=len(m) if m is not None else -1, vsx_within_5arcsec="; ".join(m) if m else ""))
        time.sleep(0.5)
R = pd.DataFrame(rows); R.to_csv(os.path.join(ROOT, "work/m13/results/xmatch_vsx_live.csv"), index=False)
log.write(f"{now()}\tAAVSO VSX live API, {len(R)} cones of {RAD} arcsec\t{int((R.status == 'ok').sum())} answered, {int((R.n > 0).sum())} with a match\n")
print(R.groupby("table").agg(n=("name", "size"), answered=("status", lambda s: (s == "ok").sum()), matched=("n", lambda s: (s > 0).sum())))
print(R[R.n != 0][["table", "name", "status", "vsx_within_5arcsec"]].to_string())
