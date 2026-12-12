"""Stage C2: exposure-level checks of stage-B survivors (artefact rejection in the pixels).
For every source and every L2 exposure/detector that is a member of a coadd covering it:
  - detector pixel position from the exposure's gwcs (_wcs.asdf, 51 kB) ; the source must fall on >= 2 distinct detector positions (> 8 px
    apart or different detectors) among the exposures of the red (detection) filters, otherwise a hot pixel / detector defect is not excluded
  - DQ flags of the L2 image within +-2 px of that position (red-filter exposures only; DQ block read by range request)
  - persistence: for the same detector, the exposures of the same program in the 40 minutes before (up to 3): number of SATURATED pixels
    within +-2 px of the same detector position (a bright star sitting there just before leaves a decaying red-only afterimage)
usage: 09_l2check.py <list.csv with cid,prog,cell,ra,dec> <out prefix> [red filters comma list = f129,f158,f184,f213] [visits tags: only the coadds used in the photometry]
outputs: <out>_exposures.csv (one row per source x member exposure), <out>_summary.csv (one row per source)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, re, glob, json, warnings, numpy as np, pandas as pd, requests, asdf
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings("ignore")
sys.path.insert(0, "code/highz")
from roman_datamodels.dqflags import pixel as DQF
B = "https://stpubdata.s3.amazonaws.com/"; S = requests.Session(); S.headers["User-Agent"] = "python-requests"
lst, outp = sys.argv[1], sys.argv[2]; REDF = (sys.argv[3] if len(sys.argv) > 3 else "f129,f158,f184,f213").split(",")
C = pd.read_csv(lst, dtype={"prog": str})
FL = {p.name: int(p.value) for p in DQF}
def get(k, tries=4):
    for t in range(tries):
        try:
            r = S.get(B + k, timeout=120)
            if r.status_code == 200: return r.content
            if r.status_code == 404: return None
        except Exception: pass
    return None
_w = {}
def wcs(prog, stem):
    k = "roman/public/%s/L2/%s_wcs.asdf" % (prog, stem)
    if k not in _w:
        raw = get(k)
        if raw is None: _w[k] = None
        else:
            af = asdf.open(io.BytesIO(raw)); m = af["roman"]["meta"]
            _w[k] = (af["roman"]["wcs_l2"], str(m["exposure"]["start_time"]), float(m["exposure"].get("effective_exposure_time", np.nan)) if hasattr(m["exposure"], "get") else np.nan)
    return _w[k]
def sky2pix(w, ra, dec):
    x, y = 2044.0, 2044.0
    for _ in range(12):
        r0, d0 = w(x, y); r1, d1 = w(x + 1, y); r2, d2 = w(x, y + 1); cd = np.cos(np.radians(dec))
        A = np.array([[(r1 - r0) * cd, (r2 - r0) * cd], [d1 - d0, d2 - d0]]); b = np.array([((ra - r0 + 180) % 360 - 180) * cd, dec - d0])
        dx, dy = np.linalg.solve(A, b); x += dx; y += dy
        if abs(dx) + abs(dy) < 1e-4: break
    return float(x), float(y)
metas = {}
def meta(prog):
    if prog not in metas:
        m = pd.concat([pd.read_csv(f, dtype={"visit": str}) for f in glob.glob("work/highz/cat/%s/meta_*.csv" % prog)], ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
        metas[prog] = {c: g for c, g in m.groupby("cell")}
    return metas[prog]
# all exposures of each program with times, for the persistence look-back (per-detector existence is checked from the key list)
_exp = {}
def exposures(prog):
    if prog not in _exp:
        p = "data/index/exposures_%s.csv" % prog
        if os.path.exists(p): e = pd.read_csv(p)[["exp", "filt", "mjd_mid", "exptime"]]
        else:
            v = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv"); v = v[v.prog == int(prog)]
            e = v.rename(columns={"exp": "exp"})[["exp", "filt", "mjd_mid", "exptime"]]
        e["filt"] = e.filt.str.lower(); _exp[prog] = e.sort_values("mjd_mid").reset_index(drop=True)
    return _exp[prog]
keys = {}
def has_key(prog, k):
    if prog not in keys:
        keys[prog] = set(l.split("\t")[0] for l in open("data/index/keys.tsv") if l.startswith("roman/public/%s/L2/" % prog) and "_cal.asdf" in l)
    return k in keys[prog]
sys.path.insert(0, "code/bulge2"); import pix as L2PIX          # another agent's read-only helper: small row-range cutouts of L2 arrays
def dq_cut(prog, stem, x, y):
    """5 x 5 DQ values around detector pixel (x, y) of an L2 exposure, by row-range request; None if the file does not exist or fails"""
    k = "roman/public/%s/L2/%s_cal.asdf" % (prog, stem)
    if not has_key(prog, k): return None
    try:
        st = L2PIX.cutout(k, x, y, half=2, names=("dq",)); q = st["dq"] if isinstance(st, dict) else st[0]
        return np.asarray(q).astype("u4")
    except Exception as e:
        return None
# optional: restrict to the coadds actually used in the photometry of each source (visits tables of 06_forced.py)
USED = None
if len(sys.argv) > 4:
    V = pd.concat([pd.read_parquet(f, columns=["cid", "filt", "visit"]) for t in sys.argv[4].split(",") for f in glob.glob("work/highz/phot/%s_*_visits.parquet" % t)], ignore_index=True)
    USED = {cid: set(zip(g.visit.astype(str), g.filt.astype(str))) for cid, g in V[V.cid.isin(C.cid)].groupby("cid")}
NT = 4                                   # concurrent requests to the bucket
MAXCO, MAXMEM = 3, 8                     # sampling: coadds per red filter, member exposures per coadd (a visit can have > 100 exposures)
rows = []; summ = []
for c in C.itertuples():
    g = meta(c.prog).get(c.cell); mem = set()
    if USED is not None: g = g[[(str(v), f) in USED.get(c.cid, ()) for v, f in zip(g.visit, g.filt)]]
    g = g[g.filt.isin(REDF)].sort_values("exptime", ascending=False).groupby("filt").head(MAXCO)          # at most MAXCO coadds per red filter
    with ThreadPoolExecutor(NT) as ex: asn = list(ex.map(get, [r.key.replace("/L4/", "/L3/").replace("_cat.parquet", "_asn.json") for r in g.itertuples()]))
    for j in asn:
        if j is None: continue
        ms = sorted(m["expname"].replace("_cal.asdf", "") for m in json.loads(j)["products"][0]["members"])
        mem.update(ms[::max(1, len(ms) // MAXMEM)][:MAXMEM])          # an evenly spaced sample of the member exposures of each coadd
    with ThreadPoolExecutor(NT) as ex: list(ex.map(lambda st: wcs(str(int(st[1:6])), st), sorted(mem)))
    mine = []
    for stem in sorted(mem):
        sp = str(int(stem[1:6]))          # program of the member exposure (1088 exposures are members of 1084-field cells)
        w = wcs(sp, stem)
        if w is None: continue
        x, y = sky2pix(w[0], c.ra, c.dec)
        if not (4 <= x < 4084 and 4 <= y < 4084): continue
        mm = re.match(r"(r\d{19}_\d{4})_wfi(\d\d)_(f\d{3})", stem); mine.append(dict(cid=c.cid, stem=stem, exp=mm.group(1), det=int(mm.group(2)), filt=mm.group(3), x=x, y=y, start=w[1], sprog=sp))
    nper = 0; nper_chk = 0; nflag = {}; jobs = []
    for m in mine:
        if m["filt"] not in REDF: continue
        E = exposures(m["sprog"]); m["_prev"] = []
        t = E.mjd_mid[E.exp == m["exp"]]
        if len(t):
            t = float(t.iloc[0]); prev = E[(E.mjd_mid < t - 1e-5) & (E.mjd_mid > t - 40.0 / 1440)].tail(3)
            m["_prev"] = ["%s_wfi%02d_%s" % (pr.exp, m["det"], pr.filt) for pr in prev.itertuples()]
        jobs += [(m["sprog"], st, m["x"], m["y"]) for st in [m["stem"]] + m["_prev"]]
    with ThreadPoolExecutor(NT) as ex: res = dict(zip(jobs, ex.map(lambda a: dq_cut(*a), jobs)))
    for m in mine:
        if m["filt"] not in REDF: rows.append(m); continue
        q = res.get((m["sprog"], m["stem"], m["x"], m["y"]))
        if q is not None:
            m["dq_or"] = int(np.bitwise_or.reduce(q.ravel())); m["dq_centre"] = int(q[q.shape[0] // 2, q.shape[1] // 2])
            for nm in ("DO_NOT_USE", "SATURATED", "JUMP_DET", "PERSISTENCE", "OUTLIER", "OTHER_BAD_PIXEL", "HOT", "DEAD"):
                if nm in FL and (m["dq_or"] & FL[nm]): m["dq_" + nm] = int(((q & FL[nm]) != 0).sum()); nflag[nm] = nflag.get(nm, 0) + 1
        per = []
        for stem_p in m.pop("_prev"):
            qq = res.get((m["sprog"], stem_p, m["x"], m["y"]))
            if qq is None: continue
            nper_chk += 1; ns = int(((qq & FL["SATURATED"]) != 0).sum())
            if ns: per.append("%s:%d" % (stem_p[-22:], ns)); nper += 1
        m["persist_prev_saturated"] = ";".join(per); rows.append(m)
    red = [m for m in mine if m["filt"] in REDF]
    pos = []
    for m in red:
        if not any(p[0] == m["det"] and abs(p[1] - m["x"]) < 8 and abs(p[2] - m["y"]) < 8 for p in pos): pos.append((m["det"], m["x"], m["y"]))
    summ.append(dict(cid=c.cid, n_exposures=len(mine), n_red_exposures=len(red), n_distinct_red_positions=len(pos), n_detectors_red=len(set(m["det"] for m in red)),
                     n_dates_red=len(set(m["start"][:10] for m in red)), dates_red=" ".join(sorted(set(m["start"][:10] for m in red))),
                     persist_checked=nper_chk, persist_hits=nper, dq_flags_red=json.dumps(nflag)))
    print(summ[-1], flush=True)
    pd.DataFrame(rows).to_csv(outp + "_exposures.csv", index=False); pd.DataFrame(summ).to_csv(outp + "_summary.csv", index=False)
