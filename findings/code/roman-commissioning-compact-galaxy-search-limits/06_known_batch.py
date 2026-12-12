import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Known-object checks for A3 passers, batched by cluster group (2026-12-12).
# Controls FIRST: SIMBAD Harvard cone on Abell 3128 (600as) and NED cone on NGC 1316
# must return rows before any box result is trusted; failures -> NOT CHECKED.
# Box queries (TOP 200000) around each passer group, then client-side 5arcsec and
# 120arcsec (cluster-type) matching. Skydex matches read from skydex_matches.csv
# (match.py --csv, query = 0-based row index in candidates_A3pass.csv).
import io, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
UA = {"User-Agent": "sky-research-client/1.0 (public-data research; read-only)"}
SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"
NED = "https://ned.ipac.caltech.edu/tap/sync"
def tap(url, q, timeout=300):
    try:
        r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=UA, timeout=timeout)
        if r.status_code != 200 or r.text.lstrip().startswith("<"):
            return None
        return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    except Exception:
        return None
log = ["2026-12-12 known-object batch queries (SIMBAD Harvard TAP, NED TAP); 1 worker"]
ctl_s = tap(SIMBAD, "SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 52.725, -52.39, %.3f)) = 1" % (600/3600))
sim_ok = ctl_s is not None and len(ctl_s) > 0
log.append("SIMBAD control Abell3128 600as cone: %s (%d rows)" % ("OK" if sim_ok else "FAILED -> SIMBAD NOT CHECKED", 0 if ctl_s is None else len(ctl_s)))
time.sleep(0.3)
ctl_n = tap(NED, "SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 50.6738, -37.2082, 0.01)) = 1")
ned_ok = ctl_n is not None and len(ctl_n) > 0 and ctl_n.prefname.astype(str).str.contains("NGC 1316").any()
log.append("NED control NGC1316 0.01deg cone: %s (%d rows)" % ("OK" if ned_ok else "FAILED -> NED NOT CHECKED", 0 if ctl_n is None else len(ctl_n)))
P = pd.read_csv("work/muse_compactgal/results/candidates_A3pass.csv", dtype={"prog": str}).reset_index(drop=True)
P["idx"] = np.arange(len(P))
def sep_as(ra1, dec1, ra2, dec2):
    dra = (np.asarray(ra1, float) - np.asarray(ra2, float)) * np.cos(np.radians(dec1))
    return np.hypot(dra, np.asarray(dec1, float) - np.asarray(dec2, float)) * 3600.0
def box_match(cat, sub, namecol, typecol, typepat):
    out = {}
    cra = cat.ra.to_numpy(float); cdec = cat.dec.to_numpy(float)
    names = cat[namecol].astype(str).to_numpy(); types = cat[typecol].astype(str).to_numpy()
    iscl = pd.Series(types).str.contains(typepat, case=False, na=False).to_numpy()
    extra = cat.z.astype(str).to_numpy() if "z" in cat.columns else np.array([""] * len(cat))
    for _, r in sub.iterrows():
        d = sep_as(float(r.ra), float(r.dec), cra, cdec)
        i5 = np.where(d <= 5.0)[0]
        icl = np.where((d <= 120.0) & iscl)[0]
        def fmt(ii):
            parts = []
            for j in ii[:8]:
                s = "%s(%s,%.1fas" % (names[j], types[j], d[j])
                if len(extra) and extra[j] not in ("", "nan"):
                    s += ",z=%s" % extra[j]
                parts.append(s + ")")
            return " | ".join(parts)
        out[int(r.idx)] = (len(i5), fmt(i5), len(icl), fmt(icl), float(d.min()) if len(d) else np.nan)
    return out
sim_res = {}; ned_res = {}
for (prog, cname), sub in P.groupby(["prog", "cluster_name"]):
    if prog == "1061":
        cra0, cdec0, hdec = 52.725, -52.39, 0.23
    else:
        cra0 = float(np.median(sub.ra)); cdec0 = float(np.median(sub.dec))
        hdec = max(0.09, (float(sub.dec.max()) - float(sub.dec.min()))/2 + 0.045)
    hra = hdec / max(np.cos(np.radians(cdec0)), 0.2)
    if sim_ok:
        q = "SELECT TOP 200000 main_id, ra, dec, otype FROM basic WHERE ra BETWEEN %.5f AND %.5f AND dec BETWEEN %.5f AND %.5f" % (cra0-hra, cra0+hra, cdec0-hdec, cdec0+hdec)
        cat = tap(SIMBAD, q); time.sleep(0.3)
        if cat is None or len(cat) == 0:
            log.append("SIMBAD box %s %s: FAILED/empty -> NOT CHECKED for group" % (prog, cname))
            for i in sub.idx: sim_res[int(i)] = ("NOT CHECKED", "", "NOT CHECKED", "", np.nan)
        else:
            log.append("SIMBAD box %s %s: %d rows" % (prog, cname, len(cat)))
            sim_res.update(box_match(cat, sub, "main_id", "otype", "ClG|CldG|GrpG|Gtow"))
    if ned_ok:
        q = "SELECT TOP 200000 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE ra BETWEEN %.5f AND %.5f AND dec BETWEEN %.5f AND %.5f" % (cra0-hra, cra0+hra, cdec0-hdec, cdec0+hdec)
        cat = tap(NED, q); time.sleep(0.3)
        if cat is None or len(cat) == 0:
            log.append("NED box %s %s: FAILED/empty -> NOT CHECKED for group" % (prog, cname))
            for i in sub.idx: ned_res[int(i)] = ("NOT CHECKED", "", "NOT CHECKED", "", np.nan)
        else:
            log.append("NED box %s %s: %d rows" % (prog, cname, len(cat)))
            ned_res.update(box_match(cat, sub, "prefname", "prefphytype", "GClstr|GGroup|GPair"))
rows = []
for _, r in P.iterrows():
    i = int(r.idx)
    s = sim_res.get(i, ("NOT CHECKED", "", "NOT CHECKED", "", np.nan))
    n = ned_res.get(i, ("NOT CHECKED", "", "NOT CHECKED", "", np.nan))
    rows.append(dict(idx=i, prog=str(r.prog), ra=float(r.ra), dec=float(r.dec), cluster=str(r.cluster_name),
                     simbad5=s[0], simbad5_names=s[1], simbad120=s[2], simbad120_names=s[3], simbad_minsep_as=s[4],
                     ned5=n[0], ned5_names=n[1], ned120=n[2], ned120_names=n[3], ned_minsep_as=n[4]))
K = pd.DataFrame(rows)
try:
    S = pd.read_csv("work/muse_compactgal/results/skydex_matches.csv", dtype={"query": str})
    sd = {}
    for _, r in S.iterrows():
        try: qi = int(float(r["query"]))
        except Exception: continue
        sd.setdefault(qi, []).append("%s(%.1fas,%s)" % (r.finding_id, float(r.sep_arcsec), r.kind))
    K["skydex5"] = K.idx.map(lambda i: len(sd.get(i, [])))
    K["skydex5_names"] = K.idx.map(lambda i: " | ".join(sd.get(i, []))[:500])
except Exception as e:
    K["skydex5"] = "NOT CHECKED"; K["skydex5_names"] = "match.py output unreadable: %s" % e
    log.append("SKYDEX join FAILED: %r" % e)
def any5(v):
    try: return int(v) > 0
    except Exception: return False
K["known5"] = K.simbad5.map(any5) | K.ned5.map(any5) | K.skydex5.map(any5)
K.to_csv("work/muse_compactgal/results/known_matches.csv", index=False)
open("work/muse_compactgal/results/known_log.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
print("rows", len(K))
print("simbad5 hits", int(K.simbad5.map(any5).sum()) if sim_ok else "NOT CHECKED")
print("ned5 hits", int(K.ned5.map(any5).sum()) if ned_ok else "NOT CHECKED")
print("skydex5 hits", int(K.skydex5.map(any5).sum()))
print("known5 any", int(K.known5.sum()))
print(K.groupby("prog").known5.agg(["sum", "count"]).to_dict())
