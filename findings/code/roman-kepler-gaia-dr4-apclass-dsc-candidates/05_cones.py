import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Fresh SIMBAD + NED cones for pixel-PASS rows (frozen RULES.md honesty
# labels). Canaries first in the same run; canary/query failure =
# NOT CHECKED, never treated as clean. Method adapted from
# muse_bulgeapclass 05_cones.py (SIMBAD part).
import sys, io, time, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import numpy as np, pandas as pd, requests
from common import ROOT, WORK, RAW, stamp, sep_as

cones_dir = os.path.join(WORK, "cones"); os.makedirs(cones_dir, exist_ok=True)
HDR = {"User-Agent": "sky-gaiadr4kepapclass/1.0"}
Q = chr(39)
lines = []
def log(m):
    s = f"[{stamp()}] {m}"; lines.append(s); print(s, flush=True)

def tap(name, adql, url, tries=2, timeout=180):
    open(os.path.join(cones_dir, name + ".adql.txt"), "w").write(adql + "\n")
    last = "not attempted"
    for a in range(tries):
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                              headers=HDR, timeout=timeout)
            if r.status_code != 200 or r.text.lstrip().startswith("<") or r.text.lstrip().lower().startswith("<!doctype"):
                last = f"HTTP {r.status_code} head={r.text[:160]!r}"; log(f"{name} att{a+1} {last}"); time.sleep(3); continue
            df = pd.read_csv(io.StringIO(r.text), dtype=str) if r.text.strip() else pd.DataFrame()
            df.columns = [c.lower() for c in df.columns]
            df.to_csv(os.path.join(cones_dir, name + ".csv"), index=False)
            log(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last = f"{type(e).__name__}: {e}"; log(f"{name} att{a+1} FAIL {last}"); time.sleep(3)
    log(f"{name} UNAVAILABLE :: {last}"); return None

def nearest(df, ra, dec):
    if df is None or not len(df): return (np.inf, "", 0)
    ras = pd.to_numeric(df.get("ra"), errors="coerce").values
    decs = pd.to_numeric(df.get("dec"), errors="coerce").values
    sps = sep_as(ra, dec, ras, decs)
    j = int(np.nanargmin(sps))
    namec = "main_id" if "main_id" in df.columns else ("objname" if "objname" in df.columns else df.columns[0])
    typec = "otype" if "otype" in df.columns else ("type" if "type" in df.columns else None)
    lab = str(df[namec].iloc[j]) + (f" ({df[typec].iloc[j]})" if typec else "")
    return (float(sps[j]), lab, int(len(df)))

log("05_cones start")
# SIMBAD canary: Sirius field
SIM_URLS = ["https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
sim_url = None; sim_ok = False
for u in SIM_URLS:
    adql = ("SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), "
            "CIRCLE(%sICRS%s, 101.287, -16.716, 0.05)) = 1" % (Q, Q, Q, Q))
    d = tap("simbad_canary", adql, u)
    if d is not None and len(d):
        ids = " ".join(d.get("main_id", pd.Series(dtype=str)).astype(str).str.lower().tolist())
        sim_ok = ("alf cma" in ids) or ("sirius" in ids) or len(d) >= 1
        if sim_ok: sim_url = u; break
log(f"SIMBAD canary pass={sim_ok} url={sim_url}")

# NED canary: ULAS field at NEDTAP.objdir (sibling precedent:
# muse_gaiadr41061apclass 05_cones.py; prefname/prefphytype/ra/dec/z).
NED_URL = "https://ned.ipac.caltech.edu/tap/sync"
ned_ok = False
adql_n = ("SELECT TOP 10 prefname AS objname, prefphytype AS type, ra, dec, z FROM NEDTAP.objdir "
          "WHERE z > 6.3 AND CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',170.0062,6.6901,0.2)) = 1")
dn = tap("ned_canary", adql_n, NED_URL)
ned_ok = dn is not None and len(dn) >= 1
log(f"NED canary (ULAS field, NEDTAP.objdir) pass={ned_ok}")
if not ned_ok:
    log("NED NOT CHECKED for every row (canary fail; honesty labels apply)")

pix_p = os.path.join(WORK, "pixel_verdicts.csv")
if os.path.exists(os.path.join(WORK, "NOT_CHECKED.txt")) or not os.path.exists(pix_p):
    log("NOT CHECKED path: no cones")
    json.dump(dict(simbad_canary=bool(sim_ok), ned_canary=bool(ned_ok)),
              open(os.path.join(WORK, "cones_summary.json"), "w"), indent=1)
    print("DONE05_NOT_CHECKED"); sys.exit(0)

def _loadcsv(p):
    if not os.path.exists(p) or os.path.getsize(p) < 10: return pd.DataFrame()
    try: return pd.read_csv(p, dtype={"source_id": str})
    except Exception: return pd.DataFrame()
PV = _loadcsv(pix_p)
pool = _loadcsv(os.path.join(WORK, "pool_pre.csv"))
F = PV[PV.pixel_pass == True].copy() if "pixel_pass" in PV.columns else PV.iloc[:0].copy()  # noqa: E712
log(f"pixel PASS rows for fresh cones: {len(F)} (pool_pre={len(pool)})")

rows = []
for _, r in F.iterrows():
    sid = str(r.source_id); ra = float(r.ra); dec = float(r.dec)
    rec = dict(source_id=sid)
    if sim_url:
        adql = ("SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), "
                "CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1" % (Q, Q, Q, Q, ra, dec, 10/3600))
        d = tap(f"simbad_{sid}", adql, sim_url)
        smin, slab, sn = nearest(d, ra, dec) if d is not None else (np.nan, "NOT CHECKED (query failed)", -1)
    else:
        smin, slab, sn = np.nan, "NOT CHECKED (canary fail)", -1
    rec.update(simbad_n=sn, simbad_sep=smin, simbad_nearest=slab)
    if ned_ok:
        adql = ("SELECT TOP 10 prefname AS objname, prefphytype AS type, ra, dec, z FROM NEDTAP.objdir "
                f"WHERE CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{ra:.6f},{dec:.6f},{10/3600:.6f})) = 1")
        d = tap(f"ned_{sid}", adql, NED_URL)
        nmin, nlab, nn_ = nearest(d, ra, dec) if d is not None else (np.nan, "NOT CHECKED (query failed)", -1)
    else:
        nmin, nlab, nn_ = np.nan, "NOT CHECKED (canary fail)", -1
    rec.update(ned_n=nn_, ned_sep=nmin, ned_nearest=nlab)
    # honesty label (frozen)
    sim_clean = (sn == 0); ned_clean = (nn_ == 0)
    sim_hit2 = (sn > 0 and np.isfinite(smin) and smin <= 2.0)
    ned_hit2 = (nn_ > 0 and np.isfinite(nmin) and nmin <= 2.0)
    if sim_hit2 or ned_hit2:
        lab = "KNOWN-" + ("SIMBAD" if sim_hit2 else "") + ("+NED" if ned_hit2 else "")
    elif sn < 0 and nn_ < 0:
        lab = "NOT CHECKED (SIMBAD+NED)"
    elif sn < 0:
        lab = "SIMBAD-NOT-CHECKED" if ned_clean else "NOT CHECKED"
        if not ned_clean and nn_ > 0: lab = "FIELD-NEIGHBOUR-NEDonly-SIMBAD-NOT-CHECKED"
    elif nn_ < 0:
        lab = "SIMBAD-CLEAN-NED-NOT-CHECKED" if sim_clean else ("FIELD-NEIGHBOUR-SIMBAD-NED-NOT-CHECKED" if sn > 0 else "NOT CHECKED")
    elif sim_clean and ned_clean:
        lab = "UNCATALOGUED-CANDIDATE"
    elif sn > 0 or nn_ > 0:
        lab = "FIELD-NEIGHBOUR"
    else:
        lab = "NOT CHECKED"
    rec["disposition"] = lab
    rows.append(rec)
    log(f"{sid} SIMBAD n={sn} sep={smin:.1f} NED n={nn_} sep={nmin:.1f} -> {lab}")
    time.sleep(0.4)

CD = pd.DataFrame(rows)
CD.to_csv(os.path.join(WORK, "cone_disposition.csv"), index=False)

# final verdicts over pool_pre
V = pool.copy()
px = PV.set_index("source_id") if len(PV) else pd.DataFrame()
cd = CD.set_index("source_id") if len(CD) else pd.DataFrame()
def verdict(r):
    sid = str(r.source_id)
    if sid in px.index:
        if not bool(px.loc[sid, "pixel_pass"]):
            return "PIXEL-FAIL" if str(px.loc[sid, "pixel_status"]).startswith("FAIL") else "PIXEL-NOT-CHECKED"
        if sid in cd.index and str(cd.loc[sid, "disposition"]) == "UNCATALOGUED-CANDIDATE":
            return "UNKNOWN-OBJECTS"
        if sid in cd.index:
            d = str(cd.loc[sid, "disposition"])
            if d.startswith("KNOWN"): return "KNOWN-" + d.split("-")[1].split()[0].replace("+NED", "")
            return d
        return "NOT CHECKED (no cone row)"
    return "NOT-PIXEL-VETTED-CAP"
if len(V):
    V["pixel_pass"] = V.source_id.map(lambda s: bool(px.loc[s, "pixel_pass"]) if s in px.index else False)
    V["pixel_status"] = V.source_id.map(lambda s: str(px.loc[s, "pixel_status"]) if s in px.index else "NOT-PIXEL-VETTED-CAP")
    V["disposition"] = V.source_id.map(lambda s: str(cd.loc[s, "disposition"]) if s in cd.index else "NOT CHECKED (no cone)")
    V["verdict"] = V.apply(verdict, axis=1)
    unk = V[V.verdict == "UNKNOWN-OBJECTS"].copy()
    unk.to_csv(os.path.join(WORK, "unknown_objects.csv"), index=False)
    log(f"verdicts over pool_pre={len(V)}: {V.verdict.value_counts().to_dict()}")
V.to_csv(os.path.join(WORK, "verdicts_all.csv"), index=False)
json.dump(dict(stamp=stamp(), simbad_canary=bool(sim_ok), ned_canary=bool(ned_ok),
               pixel_pass_rows=int(len(F)), unknown=int((V.verdict == "UNKNOWN-OBJECTS").sum()) if len(V) else 0),
          open(os.path.join(WORK, "cones_summary.json"), "w"), indent=1)
open(os.path.join(WORK, "05_cones.log"), "w").write("\n".join(lines) + "\n")
print("DONE05")
