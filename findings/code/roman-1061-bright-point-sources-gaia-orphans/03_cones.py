import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Fresh SIMBAD + NED TAP cones (30" query radius, 2" identity radius)
# for pixel finalists; canaries first; skydex + dedupe in 03b.
# NED may be unreachable: failures recorded honestly.
import io, time, datetime, numpy as np, pandas as pd, requests
OUT = "work/muse_1061orphan"; os.makedirs(f"{OUT}/cones", exist_ok=True)
HDR = {"User-Agent": "1061orphan/1.0 public-data read-only TAP"}
Q = chr(39); LOG = open(f"{OUT}/cones_log.txt", "a")
def lm(m):
    s = "[" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "] " + m
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
def tap(name, adql, url, tries=2, timeout=120):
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
SIMS = ["https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
NED = "https://ned.ipac.caltech.edu/tap/sync"
def sim_cone(name, ra, dec, rad_as, url):
    return tap(name, "SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1" % (Q, Q, Q, Q, ra, dec, rad_as / 3600), url)
def ned_cone(name, ra, dec):
    return tap(name, "SELECT TOP 10 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, %.6f, %.6f, %.6f)) = 1" % (Q, Q, Q, Q, ra, dec, 30.0 / 3600), NED)
def sep_as(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = [np.radians(x) for x in (ra1, dec1, ra2, dec2)]
    c = np.sin(dec1) * np.sin(dec2) + np.cos(dec1) * np.cos(dec2) * np.cos(ra1 - ra2)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600)

sim_url = None
for u in SIMS:
    d = sim_cone("simbad_canary_" + u.split("/")[2].replace(".", "_"), 52.725, -52.39, 600, u)
    if d is not None and len(d) > 0:  # Amendment A2: rows-returned canary (keporphanx precedent)
        sim_url = u; break
lm(f"SIMBAD CANARY (Abell 3128 600as) pass={sim_url is not None} url={sim_url}")
nd = tap("ned_canary", "SELECT TOP 5 prefname, ra, dec FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, 50.673800, -37.208200, 0.010000)) = 1" % (Q, Q, Q, Q), NED)
ned_ok = bool(nd is not None and len(nd) > 0 and nd.prefname.astype(str).str.contains("NGC 1316").any())
lm(f"NED CANARY pass={ned_ok}")

F = pd.read_csv(f"{OUT}/finalists_pixel.csv")
rows = []
for _, r in F.iterrows():
    rid = int(r.rid); ra = float(r.ra); dec = float(r.dec)
    if sim_url:
        sdf = sim_cone(f"simbad_rid{rid}", ra, dec, 30.0, sim_url)
        if sdf is None: sv = "NOT_CHECKED (SIMBAD query failed)"; sn = None; smin = np.nan; sid = ""
        else:
            sn = len(sdf)
            if sn:
                sdf = sdf.assign(sep=[sep_as(ra, dec, x, y) for x, y in zip(sdf.ra, sdf.dec)]).sort_values("sep")
                smin = float(sdf.sep.iloc[0]); sid = "; ".join(f"{m}({o},{s:.1f}as)" for m, o, s in zip(sdf.main_id, sdf.otype, sdf.sep))
                sv = "HIT<2as: " + sid if smin < 2 else "neighbour>=2as: " + sid
            else: sv = "pass (no SIMBAD<30as)"; smin = np.inf; sid = ""
    else: sv = "NOT_CHECKED (SIMBAD canary failed)"; sn = None; smin = np.nan; sid = ""
    if ned_ok:
        ndf = ned_cone(f"ned_rid{rid}", ra, dec)
        if ndf is None: nv = "NOT_CHECKED (NED query failed)"; nn_ = None; nmin = np.nan; nid = ""
        else:
            nn_ = len(ndf)
            if nn_:
                ndf = ndf.assign(sep=[sep_as(ra, dec, x, y) for x, y in zip(ndf.ra, ndf.dec)]).sort_values("sep")
                nmin = float(ndf.sep.iloc[0]); nid = "; ".join(f"{m}({t},{s:.1f}as)" for m, t, s in zip(ndf.prefname, ndf.prefphytype, ndf.sep))
                nv = "HIT<2as: " + nid if nmin < 2 else "neighbour>=2as: " + nid
            else: nv = "pass (no NED<30as)"; nmin = np.inf; nid = ""
    else: nv = "NOT_CHECKED (NED canary failed)"; nn_ = None; nmin = np.nan; nid = ""
    rows.append(dict(rid=rid, simbad_n=sn, simbad_minsep=smin, simbad_verdict=sv, ned_n=nn_, ned_minsep=nmin, ned_verdict=nv))
    lm(f"rid{rid} SIMBAD[{smin}] {sv} | NED[{nmin}] {nv}"); time.sleep(0.4)
pd.DataFrame(rows).to_csv(f"{OUT}/cone_disposition.csv", index=False)
lm(f"CONES DONE n={len(rows)} simbay_url={sim_url} ned_ok={ned_ok}")
