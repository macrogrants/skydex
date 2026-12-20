# Rubin alerts (via Fink LSST) inside GRB/EP error regions, first seen 0..+10 d after the trigger (triggers since Feb 2026).
import io, time, requests, numpy as np, pandas as pd
from astropy.time import Time
T = pd.read_csv("./a1_triggers_all.csv"); T = T[(T.err_deg < 0.1) & (T.t_mjd > 61080)]
print("triggers since Feb 2026 with err<0.1 deg:", len(T), flush=True)
out = []
for r in T.itertuples():
    rad = max(r.err_deg * 3600, 10)
    q = dict(ra=r.ra, dec=r.dec, radius=min(rad, 18000), startdate=Time(r.t_mjd, format="mjd").iso, stopdate=Time(r.t_mjd + 10, format="mjd").iso,
             columns="r:diaObjectId,r:midpointMjdTai,r:psfFlux,r:band,r:ra,r:dec,f:firstDiaSourceMjdTaiFink", **{"output-format": "csv"})
    txt = None
    for k in range(3):
        try:
            x = requests.get("https://api.lsst.fink-portal.org/api/v1/conesearch", params=q, timeout=120)
            if x.status_code == 200: txt = x.text; break
        except Exception: pass
        time.sleep(10)
    if txt is None: out.append(dict(name=r.name, cat=r.cat, err_arcsec=rad, status="no answer")); continue
    if txt.strip().startswith("{") or not txt.strip(): out.append(dict(name=r.name, cat=r.cat, err_arcsec=rad, status="ok", n_alerts=0, objs="", note=txt[:80])); continue
    d = pd.read_csv(io.StringIO(txt))
    objs = d.groupby("r:diaObjectId").agg(n=("r:midpointMjdTai", "size"), first=("r:midpointMjdTai", "min")) if len(d) else pd.DataFrame()
    out.append(dict(name=r.name, cat=r.cat, err_arcsec=rad, status="ok", n_alerts=len(d), n_objects=len(objs),
                    objs=" ".join(f"{i}(n={a},+{b - r.t_mjd:.2f}d)" for i, (a, b) in objs.iterrows())))
    time.sleep(1)
O = pd.DataFrame(out); O.to_csv("./a3b_rubin_fink_coverage.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150); print(O.to_string(index=False))
