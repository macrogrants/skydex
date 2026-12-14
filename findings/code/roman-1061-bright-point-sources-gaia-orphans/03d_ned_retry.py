import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# NED retry: if cone_disposition shows NED NOT_CHECKED, retry the NED
# canary once; if it now passes, query only the NOT_CHECKED rows and
# patch cone_disposition.csv. If it still fails, leave as NOT CHECKED
# (honest record; attempts logged). No inferred hits.
import io, time, datetime, numpy as np, pandas as pd, requests
OUT = "work/muse_1061orphan"
HDR = {"User-Agent": "1061orphan/1.0 public-data read-only TAP"}
Q = chr(39); LOG = open(f"{OUT}/cones_log.txt", "a")
def lm(m):
    s = "[" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "] NED-RETRY " + m
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
C = pd.read_csv(f"{OUT}/cone_disposition.csv")
bad = C[C.ned_verdict.astype(str).str.startswith("NOT_CHECKED")]
lm(f"rows NOT_CHECKED: {len(bad)} of {len(C)}")
if len(bad) == 0:
    print("nothing to retry"); raise SystemExit
def tap(name, adql, url, tries=2, timeout=60):
    open(f"{OUT}/cones/{name}.adql.txt", "w").write(adql + "\n")
    last = "not attempted"
    for a in range(tries):
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, headers=HDR, timeout=timeout)
            if r.status_code != 200 or r.text.lstrip().startswith("<"):
                last = f"HTTP {r.status_code} head={r.text[:160]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(3); continue
            df = pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(f"{OUT}/cones/{name}.csv", index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last = f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(3)
    lm(f"{name} UNAVAILABLE :: {last}"); return None
NED = "https://ned.ipac.caltech.edu/tap/sync"
nd = tap("ned_canary_retry", "SELECT TOP 5 prefname, ra, dec FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, 50.673800, -37.208200, 0.010000)) = 1" % (Q, Q, Q, Q), NED)
ned_ok = bool(nd is not None and len(nd) > 0 and nd.prefname.astype(str).str.contains("NGC 1316").any())
lm(f"NED canary retry pass={ned_ok}")
if not ned_ok:
    lm("NED still unreachable; rows remain NOT CHECKED"); raise SystemExit
def sep_as(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = [np.radians(x) for x in (ra1, dec1, ra2, dec2)]
    c = np.sin(dec1) * np.sin(dec2) + np.cos(dec1) * np.cos(dec2) * np.cos(ra1 - ra2)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600)
F = pd.read_csv(f"{OUT}/finalists_pixel.csv").set_index("rid")
for idx, r in bad.iterrows():
    rid = int(r.rid); ra = float(F.loc[rid, "ra"]); dec = float(F.loc[rid, "dec"])
    adql = "SELECT TOP 10 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, %.6f, %.6f, %.6f)) = 1" % (Q, Q, Q, Q, ra, dec, 30.0 / 3600)
    ndf = tap(f"ned_rid{rid}_retry", adql, NED)
    if ndf is None:
        C.loc[idx, "ned_verdict"] = "NOT_CHECKED (NED query failed on retry)"; continue
    if len(ndf):
        ndf = ndf.assign(sep=[sep_as(ra, dec, x, y) for x, y in zip(ndf.ra, ndf.dec)]).sort_values("sep")
        nmin = float(ndf.sep.iloc[0]); nid = "; ".join(f"{m}({t},{s:.1f}as)" for m, t, s in zip(ndf.prefname, ndf.prefphytype, ndf.sep))
        nv = "HIT<2as: " + nid if nmin < 2 else "neighbour>=2as: " + nid
        C.loc[idx, "ned_n"] = len(ndf); C.loc[idx, "ned_minsep"] = nmin; C.loc[idx, "ned_verdict"] = nv
    else:
        C.loc[idx, "ned_n"] = 0; C.loc[idx, "ned_minsep"] = np.inf; C.loc[idx, "ned_verdict"] = "pass (no NED<30as)"
    time.sleep(0.4)
C.to_csv(f"{OUT}/cone_disposition.csv", index=False)
lm("NED retry patch done")
