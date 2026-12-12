#!/usr/bin/env python
"""Channel B step 7: Spitzer SAGE (LMC) IRAC catalogue + archive lookup at survivor positions (IRSA TAP, read-only,
generic client name, no identifying details).  Positive control: a wide cone at the field centre must return rows,
and the brightest returned source re-queried with the small cone must come back.
  b07_sage.py list.csv out_prefix [radius_arcsec=2]     (list columns: name, ra, dec)
"""
import io, sys, time, datetime
import pandas as pd, requests
URL = "https://irsa.ipac.caltech.edu/TAP/sync"; H = {"User-Agent": "dyson-dip-check/1.0"}
TABLES = ["sagecatiracv2", "sagearciracv2"]
LOG = []


def cone(table, ra, dec, rad):
    q = f"SELECT * FROM {table} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad / 3600:.6f}))=1"
    st = "FAILED"; T = None
    for k in range(2):
        try:
            r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=120)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                T = pd.read_csv(io.StringIO(r.text)); st = "ok"; break
            st = f"FAILED HTTP {r.status_code}: {r.text[:120]!r}"
        except Exception as e:      # noqa
            st = "FAILED " + repr(e)[:120]
        time.sleep(3)
    LOG.append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), table=table, ra=round(ra, 5), dec=round(dec, 5), radius=rad, status=st, n=None if T is None else len(T)))
    return T, st


if __name__ == "__main__":
    L = pd.read_csv(sys.argv[1]); out = sys.argv[2]; rad = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    ctrl = {}
    for t in TABLES:
        W, st = cone(t, 80.5, -69.5, 30.0)
        ok = False
        if W is not None and len(W):
            b = W.iloc[0]; S, st2 = cone(t, float(b.ra), float(b.dec), rad); ok = S is not None and len(S) >= 1
        ctrl[t] = ok; print("control", t, "pass" if ok else f"FAIL ({st})", flush=True)
    rows = []
    for _, c in L.iterrows():
        row = dict(name=c["name"], ra=c.ra, dec=c.dec)
        for t in TABLES:
            if not ctrl[t]: row[t] = "NOT CHECKED: control failed"; continue
            T, st = cone(t, c.ra, c.dec, rad)
            if T is None: row[t] = st
            elif not len(T): row[t] = f"no source within {rad:g} arcsec"
            else:
                cols = [x for x in T.columns if x.lower() in ("designation", "mag3_6", "dmag3_6", "mag4_5", "dmag4_5", "mag5_8", "dmag5_8", "mag8_0", "dmag8_0", "magj", "magh", "magk")]
                row[t] = "; ".join(" ".join(f"{k}={r[k]}" for k in cols) for _, r in T.iterrows())
        rows.append(row); print(row, flush=True)
    pd.DataFrame(rows).to_csv(out + "_sage.csv", index=False); pd.DataFrame(LOG).to_csv(out + "_sage_querylog.csv", index=False)
